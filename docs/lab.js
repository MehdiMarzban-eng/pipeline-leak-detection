const labResults = [
  {
    "condition": "Original",
    "model": "Threshold",
    "hits": 25,
    "misses": 7,
    "false_alarms": 4,
    "correct_controls": 4,
    "balanced_accuracy": 0.6406,
    "mean_fold_auc": 0.5938
  },
  {
    "condition": "Original",
    "model": "Random forest",
    "hits": 31,
    "misses": 1,
    "false_alarms": 6,
    "correct_controls": 2,
    "balanced_accuracy": 0.6094,
    "mean_fold_auc": 0.7812
  },
  {
    "condition": "Original",
    "model": "1D CNN",
    "hits": 28,
    "misses": 4,
    "false_alarms": 3,
    "correct_controls": 5,
    "balanced_accuracy": 0.75,
    "mean_fold_auc": 0.8281
  },
  {
    "condition": "Original",
    "model": "LSTM",
    "hits": 26,
    "misses": 6,
    "false_alarms": 2,
    "correct_controls": 6,
    "balanced_accuracy": 0.7812,
    "mean_fold_auc": 0.7969
  },
  {
    "condition": "20 dB",
    "model": "Threshold",
    "hits": 30,
    "misses": 2,
    "false_alarms": 7,
    "correct_controls": 1,
    "balanced_accuracy": 0.5312,
    "mean_fold_auc": 0.6719
  },
  {
    "condition": "20 dB",
    "model": "Random forest",
    "hits": 32,
    "misses": 0,
    "false_alarms": 6,
    "correct_controls": 2,
    "balanced_accuracy": 0.625,
    "mean_fold_auc": 0.7891
  },
  {
    "condition": "20 dB",
    "model": "1D CNN",
    "hits": 24,
    "misses": 8,
    "false_alarms": 5,
    "correct_controls": 3,
    "balanced_accuracy": 0.5625,
    "mean_fold_auc": 0.5625
  },
  {
    "condition": "20 dB",
    "model": "LSTM",
    "hits": 22,
    "misses": 10,
    "false_alarms": 5,
    "correct_controls": 3,
    "balanced_accuracy": 0.5312,
    "mean_fold_auc": 0.4531
  },
  {
    "condition": "5 dB",
    "model": "Threshold",
    "hits": 32,
    "misses": 0,
    "false_alarms": 7,
    "correct_controls": 1,
    "balanced_accuracy": 0.5625,
    "mean_fold_auc": 0.6562
  },
  {
    "condition": "5 dB",
    "model": "Random forest",
    "hits": 31,
    "misses": 1,
    "false_alarms": 5,
    "correct_controls": 3,
    "balanced_accuracy": 0.6719,
    "mean_fold_auc": 0.7422
  },
  {
    "condition": "5 dB",
    "model": "1D CNN",
    "hits": 24,
    "misses": 8,
    "false_alarms": 6,
    "correct_controls": 2,
    "balanced_accuracy": 0.5,
    "mean_fold_auc": 0.5
  },
  {
    "condition": "5 dB",
    "model": "LSTM",
    "hits": 24,
    "misses": 8,
    "false_alarms": 6,
    "correct_controls": 2,
    "balanced_accuracy": 0.5,
    "mean_fold_auc": 0.3594
  },
  {
    "condition": "P1 offline",
    "model": "Threshold",
    "hits": 23,
    "misses": 9,
    "false_alarms": 3,
    "correct_controls": 5,
    "balanced_accuracy": 0.6719,
    "mean_fold_auc": 0.625
  },
  {
    "condition": "P1 offline",
    "model": "Random forest",
    "hits": 28,
    "misses": 4,
    "false_alarms": 7,
    "correct_controls": 1,
    "balanced_accuracy": 0.5,
    "mean_fold_auc": 0.6797
  },
  {
    "condition": "P1 offline",
    "model": "1D CNN",
    "hits": 25,
    "misses": 7,
    "false_alarms": 3,
    "correct_controls": 5,
    "balanced_accuracy": 0.7031,
    "mean_fold_auc": 0.75
  },
  {
    "condition": "P1 offline",
    "model": "LSTM",
    "hits": 23,
    "misses": 9,
    "false_alarms": 2,
    "correct_controls": 6,
    "balanced_accuracy": 0.7344,
    "mean_fold_auc": 0.7812
  },
  {
    "condition": "P2 offline",
    "model": "Threshold",
    "hits": 28,
    "misses": 4,
    "false_alarms": 7,
    "correct_controls": 1,
    "balanced_accuracy": 0.5,
    "mean_fold_auc": 0.5781
  },
  {
    "condition": "P2 offline",
    "model": "Random forest",
    "hits": 26,
    "misses": 6,
    "false_alarms": 5,
    "correct_controls": 3,
    "balanced_accuracy": 0.5938,
    "mean_fold_auc": 0.7188
  },
  {
    "condition": "P2 offline",
    "model": "1D CNN",
    "hits": 27,
    "misses": 5,
    "false_alarms": 4,
    "correct_controls": 4,
    "balanced_accuracy": 0.6719,
    "mean_fold_auc": 0.7734
  },
  {
    "condition": "P2 offline",
    "model": "LSTM",
    "hits": 23,
    "misses": 9,
    "false_alarms": 5,
    "correct_controls": 3,
    "balanced_accuracy": 0.5469,
    "mean_fold_auc": 0.5312
  },
  {
    "condition": "10 s gap",
    "model": "Threshold",
    "hits": 25,
    "misses": 7,
    "false_alarms": 5,
    "correct_controls": 3,
    "balanced_accuracy": 0.5781,
    "mean_fold_auc": 0.625
  },
  {
    "condition": "10 s gap",
    "model": "Random forest",
    "hits": 20,
    "misses": 12,
    "false_alarms": 2,
    "correct_controls": 6,
    "balanced_accuracy": 0.6875,
    "mean_fold_auc": 0.7578
  },
  {
    "condition": "10 s gap",
    "model": "1D CNN",
    "hits": 28,
    "misses": 4,
    "false_alarms": 2,
    "correct_controls": 6,
    "balanced_accuracy": 0.8125,
    "mean_fold_auc": 0.8281
  },
  {
    "condition": "10 s gap",
    "model": "LSTM",
    "hits": 24,
    "misses": 8,
    "false_alarms": 2,
    "correct_controls": 6,
    "balanced_accuracy": 0.75,
    "mean_fold_auc": 0.7812
  }
];
