"""Stress only held-out cases. No model sees degraded training data."""
import json
from pathlib import Path

import numpy as np
import torch

from benchmark import folds, predict, pressure_cases, summarize, write_csv


def conditions(train, test, noisy):
    yield "Original", test
    yield from noisy.items()
    fill = train.mean(axis=(0, 1))
    for name, section in [("P1 offline", slice(0, 8)), ("P2 offline", slice(8, 16))]:
        masked = test.copy()
        masked[:, :, section] = fill[section]
        yield name, masked
    gap = test.copy()
    gap[:, 15:25] = fill
    yield "10 s gap", gap


def run():
    torch.set_num_threads(1)
    x, ids, y, groups = pressure_cases()
    rows = []
    with np.load("data/noisy.npz") as noise:
        np.testing.assert_array_equal(ids, noise["ids"])
        for flow, train, test in folds(groups):
            noisy = {"20 dB": noise["snr20"][test], "5 dB": noise["snr5"][test]}
            variants = dict(conditions(x[train], x[test], noisy))
            # One model fit per fold for all six variants.
            batch = np.concatenate([x[train], *variants.values()])
            fit = np.arange(len(batch)) < train.sum()
            labels = np.concatenate([y[train], np.tile(y[test], len(variants))])
            for name, scores, alarms in predict(batch, labels, fit, ~fit):
                for condition, values, flags in zip(variants, np.split(scores, len(variants)),
                                                    np.split(alarms, len(variants)), strict=True):
                    for case, truth, value, alarm in zip(ids[test], y[test], values, flags, strict=True):
                        rows.append(dict(condition=condition, model=name, held_out=flow, case=case,
                                         leak=int(truth), score=float(value), alarm=int(alarm)))
    summary = []
    for condition in variants:
        metrics = summarize([r for r in rows if r["condition"] == condition])
        summary.extend(dict(condition=condition, **m) for m in metrics)
    write_csv(Path("results/stress_cases.csv"), rows)
    write_csv(Path("results/stress.csv"), summary)
    Path("docs/lab.js").write_text("const labResults = " + json.dumps(summary, indent=2) + ";\n",
                                  encoding="utf-8")


if __name__ == "__main__":
    run()
