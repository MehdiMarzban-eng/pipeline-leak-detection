import csv
import json
from pathlib import Path
import unittest

import numpy as np

from benchmark import summarize
from noise import noisy_features
from prepare import RATE
from robustness import conditions


def read_results(name):
    with (Path("results") / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


class StressTests(unittest.TestCase):
    def test_imputation(self):
        train = np.arange(960.).reshape(2, 30, 16)
        test = np.full((1, 30, 16), -100.)
        variants = dict(conditions(train, test, {}))
        for name, span, bands in [("P1 offline", slice(None), slice(8)),
                                  ("P2 offline", slice(None), slice(8, 16)),
                                  ("10 s gap", slice(15, 25), slice(None))]:
            expected = np.full_like(test, -100.)
            expected[:, span, bands] = train.mean(axis=(0, 1))[bands]
            np.testing.assert_array_equal(variants[name], expected)
        np.testing.assert_array_equal(test, -100.)

    def test_noise(self):
        signal = np.sin(2 * np.pi * 500 * np.arange(RATE) / RATE)
        low, high = noisy_features(signal, np.random.default_rng(457))
        self.assertGreater(high[0, -1], low[0, -1])
        np.testing.assert_array_equal([low, high], noisy_features(signal, np.random.default_rng(457)))

    def test_report_matches_predictions(self):
        cases = read_results("stress_cases.csv")
        baseline = read_results("predictions.csv")
        key = lambda r: (r["model"], r["case"], r["held_out"], r["leak"])
        self.assertEqual(len(set(map(key, baseline))), 160)
        summary = []
        for condition in ("Original", "20 dB", "5 dB", "P1 offline", "P2 offline", "10 s gap"):
            subset = [r for r in cases if r["condition"] == condition]
            self.assertCountEqual(map(key, subset), map(key, baseline))
            if condition == "Original":
                self.assertEqual({key(r): r["alarm"] for r in subset},
                                 {key(r): r["alarm"] for r in baseline})
            for r in subset:
                r.update(leak=int(r["leak"]), alarm=int(r["alarm"]), score=float(r["score"]))
            summary.extend(dict(condition=condition, **row) for row in summarize(subset))
        self.assertEqual(len(cases), 960)
        self.assertEqual([{k: str(v) for k, v in r.items()} for r in summary], read_results("stress.csv"))
        script = Path("docs/lab.js").read_text(encoding="utf-8").strip()
        self.assertEqual(json.loads(script.removeprefix("const labResults = ").removesuffix(";")), summary)
