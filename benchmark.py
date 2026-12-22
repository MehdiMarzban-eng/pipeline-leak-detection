"""Leave one flow regime out. Each pair of sensors contributes one prediction."""
import csv
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, roc_auc_score
import torch
from torch import nn

SEED = 457


def folds(groups):
    for group in np.unique(groups):
        yield group, groups != group, groups == group


def standardize(train, test):
    center = train.mean(axis=(0, 1))
    scale = train.std(axis=(0, 1)).clip(1e-6)
    return (train - center) / scale, (test - center) / scale


def threshold_scores(train, labels, test):
    # Choose the log-amplitude cutoff solely on training cases.
    energy = train.mean(axis=(1, 2))
    candidates = np.r_[-np.inf, np.unique(energy), np.inf]
    predicted = energy[:, None] > candidates
    score = predicted[labels == 1].mean(0) - predicted[labels == 0].mean(0)
    cutoff = candidates[score.argmax()]
    values = test.mean(axis=(1, 2))
    return values, values > cutoff


class Detector(nn.Module):
    def __init__(self, channels, recurrent):
        super().__init__()
        self.recurrent = recurrent
        if recurrent:
            self.encoder = nn.LSTM(channels, 16, batch_first=True)
        else:
            self.encoder = nn.Sequential(nn.Conv1d(channels, 16, 3, padding=1), nn.ReLU(),
                                         nn.Conv1d(16, 16, 3, padding=1), nn.ReLU())
        self.head = nn.Linear(16, 1)

    def forward(self, x):
        if self.recurrent:
            features = self.encoder(x)[0].mean(dim=1)
        else:
            features = self.encoder(x.transpose(1, 2)).mean(dim=2)
        return self.head(features).squeeze(-1)


def neural_scores(train, labels, test, recurrent):
    torch.manual_seed(SEED)
    model = Detector(train.shape[2], recurrent)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.005)
    target = torch.tensor(labels, dtype=torch.float32)
    weight = (1 - target).sum() / target.sum()
    loss = nn.BCEWithLogitsLoss(pos_weight=weight)
    inputs = torch.tensor(train, dtype=torch.float32)
    for _ in range(60):
        optimizer.zero_grad()
        loss(model(inputs), target).backward()
        optimizer.step()
    model.eval()
    with torch.no_grad():
        return model(torch.tensor(test, dtype=torch.float32)).sigmoid().numpy()


def features(x):
    return np.concatenate([x.mean(1), x.std(1), x.min(1), x.max(1)], axis=1)


def predict(x, y, train, test):
    labels = y[train]
    yield "Threshold", *threshold_scores(x[train], labels, x[test])
    forest = RandomForestClassifier(n_estimators=150, class_weight="balanced", random_state=SEED)
    forest.fit(features(x[train]), labels)
    score = forest.predict_proba(features(x[test]))[:, 1]
    yield "Random forest", score, score >= 0.5
    a, b = standardize(x[train], x[test])
    for recurrent, name in [(False, "1D CNN"), (True, "LSTM")]:
        score = neural_scores(a, labels, b, recurrent)
        yield name, score, score >= 0.5


def pressure_cases():
    with np.load("data/pressure.npz") as data:
        x, ids = data["x"], data["ids"]
    parts = [key.split("_") for key in ids]
    y = np.array([int(kind != "NL") for _, kind, _ in parts])
    groups = np.array([flow for _, _, flow in parts])
    return x, ids, y, groups


def evaluate(x, ids, y, groups):
    rows = []
    for group, train, test in folds(groups):
        for name, scores, decisions in predict(x, y, train, test):
            for key, truth, score, alarm in zip(ids[test], y[test], scores, decisions, strict=True):
                rows.append(dict(model=name, held_out=group, case=key, leak=int(truth),
                                 score=float(score), alarm=int(alarm)))
    return rows


def summarize(rows):
    for name in dict.fromkeys(r["model"] for r in rows):
        subset = [r for r in rows if r["model"] == name]
        tn, fp, fn, tp = confusion_matrix([r["leak"] for r in subset],
                                         [r["alarm"] for r in subset], labels=[0, 1]).ravel()
        aucs = []
        for group in sorted({r["held_out"] for r in subset}):
            fold = [r for r in subset if r["held_out"] == group]
            aucs.append(roc_auc_score([r["leak"] for r in fold], [r["score"] for r in fold]))
        yield dict(model=name, hits=int(tp), misses=int(fn), false_alarms=int(fp), correct_controls=int(tn),
                   balanced_accuracy=round(float((tp / (tp + fn) + tn / (tn + fp)) / 2), 4),
                   mean_fold_auc=round(float(np.mean(aucs)), 4))


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    torch.set_num_threads(1)
    results = evaluate(*pressure_cases())
    summary = list(summarize(results))
    write_csv(Path("results/predictions.csv"), results)
    write_csv(Path("results/summary.csv"), summary)
    for row in summary:
        print(row)
