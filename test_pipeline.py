import unittest
from pathlib import Path

import numpy as np
import torch

from benchmark import Detector, folds, pressure_cases, standardize, summarize, threshold_scores
from prepare import RATE, spectrum


class PipelineTests(unittest.TestCase):
    def test_bands(self):
        time = np.arange(RATE) / RATE
        signal = np.sin(2 * np.pi * 500 * time)
        features = spectrum(signal)
        self.assertEqual(features.shape, (1, 8))
        self.assertEqual(features.argmax(), 4)
        np.testing.assert_allclose(features, spectrum(signal + 30), atol=0.002)

    def test_zero_signal(self):
        self.assertTrue(np.isfinite(spectrum(np.zeros(RATE))).all())

    def test_disjoint_folds(self):
        groups = np.repeat(["low", "high", "off", "transient"], 10)
        counts = np.zeros(len(groups), dtype=int)
        for flow, train, test in folds(groups):
            self.assertNotIn(flow, groups[train])
            self.assertFalse((train & test).any())
            counts += test
        np.testing.assert_array_equal(counts, 1)

    def test_scaling_excludes_test_cases(self):
        train, test = standardize(np.array([[[0.]], [[2.]]]), np.array([[[1000.]]]))
        self.assertEqual(train.mean(), 0)
        self.assertEqual(test.item(), 999)

    def test_threshold(self):
        _, detected = threshold_scores(np.arange(4).reshape(-1, 1, 1), np.array([0, 0, 1, 1]),
                                       np.array([0, 3]).reshape(-1, 1, 1))
        self.assertEqual(detected.tolist(), [False, True])

    def test_detector_shapes(self):
        for recurrent in (True, False):
            net = Detector(16, recurrent)
            self.assertEqual(net(torch.zeros(2, 30, 16)).shape, (2,))

    def test_majority_predictor(self):
        rows = [dict(model="always", held_out="A", leak=int(i > 0), score=1, alarm=1) for i in range(5)]
        metrics, = summarize(rows)
        self.assertEqual(metrics["balanced_accuracy"], 0.5)
        self.assertEqual(metrics["false_alarms"], 1)

    @unittest.skipUnless(Path("data/pressure.npz").exists(), "optional public data")
    def test_real_pairs(self):
        x, ids, y, groups = pressure_cases()
        self.assertEqual(x.shape, (40, 30, 16))
        self.assertTrue(np.isfinite(x).all())
        self.assertEqual(len(set(ids)), 40)
        for _, train, test in folds(groups):
            self.assertEqual((train.sum(), test.sum(), y[test].sum()), (30, 10, 8))
