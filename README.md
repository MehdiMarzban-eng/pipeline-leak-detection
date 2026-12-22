# Pipeline leak detection

Can a detector distinguish a leak from a change in water flow it never saw during training? This experiment compares four approaches on paired pressure recordings from a laboratory water network.

![Case-level results for four detectors across four held-out flow conditions](results/comparison.svg)

**[Try the interactive demo](https://mehdimarzban-eng.github.io/pipeline-leak-detection/)** · Move the leak, turn off a sensor or try a run without a leak. Switch to **Lab results** to explore recorded model performance.

To run offline, download or clone this repository and open [docs/index.html](docs/index.html) in a browser. No installation or dataset download is required.

## Detection on laboratory recordings

Each detector saw 30 training cases and 10 test cases per fold. Each of four flow conditions served as the test set once. The table combines the resulting 40 predictions per model.

| Detector | Leaks found / 32 | Missed | False alarms / 8 controls | Balanced accuracy |
| --- | ---: | ---: | ---: | ---: |
| Pressure amplitude threshold | 25 | 7 | 4 | 64.1% |
| Random forest | 31 | 1 | 6 | 60.9% |
| 1D CNN | 28 | 4 | 3 | 75.0% |
| LSTM | 26 | 6 | 2 | 78.1% |

The forest missed just one leak but raised alarms on six of eight controls. The CNN caught two more leaks than the LSTM, at the cost of one extra false alarm. Both neural models missed two cracks in the branched network at 0.18 L/s and two leaks in the looped network at 0.47 L/s.

An always-alarm detector would get 80% ordinary accuracy here. Balanced accuracy averages leak recall and control specificity, giving that detector 50%. One extra false alarm moves balanced accuracy by 6.25 percentage points, more than the gap between the neural models. These are exploratory results from one rig and one training seed.

[Individual predictions](results/predictions.csv) · [Summary including mean within-fold ROC AUC](results/summary.csv) · [Dataset selection](DATA.md)

## What happens when sensors fail?

The LSTM scored highest on the original recordings. At 5 dB signal-to-noise ratio, both neural models missed eight leaks and triggered six false alarms. The forest caught 31 leaks under the same noise but still raised five false alarms.

| Balanced accuracy | Original | 20 dB | 5 dB | P1 offline | P2 offline | 10 s gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Threshold | 64.1% | 53.1% | 56.3% | 67.2% | 50.0% | 57.8% |
| Random forest | 60.9% | 62.5% | 67.2% | 50.0% | 59.4% | 68.8% |
| 1D CNN | 75.0% | 56.3% | 50.0% | 70.3% | 67.2% | 81.3% |
| LSTM | 78.1% | 53.1% | 50.0% | 73.4% | 54.7% | 75.0% |

Each fold uses one fit on clean data. Only the held-out inputs change. The noise tests add the same seeded Gaussian draw at two strengths to each channel before feature extraction. Outages replace one sensor or seconds 15–24 of both sensors with training-set feature means. The CNN's apparent gain during the gap comes from one fewer false alarm.

[Stress results](results/stress.csv) · [All 960 decisions](results/stress_cases.csv)

## Locating a simulated leak

The lab experiment tests whether a leak is present. A separate [simulator](docs/engine.js) tests how accurately five sensors can locate a leak along a 1 km pipe. It generates two minutes of readings with a shared demand change, random sensor gains and a delayed pressure drop that weakens with distance.

The detector compares the first and last 25 seconds at each sensor, removes the common change and scores candidate positions every 10 m. It raises an alarm if the best normalized projection reaches 1. The detector assumes a 300 m decay length while the simulator varies it from 225 to 375 m. Both use exponential decay, so their shared assumptions make localization easier.

| Drop / noise | Offline | Leaks found | False alarms | Median error on detections | Located within 50 m |
| --- | --- | ---: | ---: | ---: | ---: |
| 5 / 1 | None | 200/200 | 1/200 | 17.5 m | 188/200 |
| 5 / 1 | S3 | 195/200 | 0/200 | 22.5 m | 167/200 |
| 2 / 2 | None | 151/200 | 47/200 | 47.5 m | 76/200 |

Drop and noise standard deviation use arbitrary pressure units. Each condition pairs 200 evenly spaced leak locations with matching no-leak controls. Conditions reuse seeds and controls. The last column counts misses as failures. Run `node synthetic.cjs` to test the simulator and regenerate [all 18 conditions](results/synthetic.csv).

## Reproduce the lab comparison

Use Python 3.11 or 3.12 in a virtual environment. The models train on CPU. No API keys or pretrained weights are needed.

```sh
python -m pip install -r requirements.txt
python prepare.py
python benchmark.py
python report.py
python noise.py
python robustness.py
python -m unittest -v
```

The first run of [prepare.py](prepare.py) downloads the provider's full export (about 1.08 GB) and saves the pressure archive separately (563 MB). Allow at least 2 GB for the data. If automatic download fails, get **Dynamic Pressure Sensor.zip** from [Mendeley Data](https://data.mendeley.com/datasets/tbrnp6vrnj/1) and run `python prepare.py --archive "path/to/Dynamic Pressure Sensor.zip"`. The script checks its SHA-256 digest before reading it. Run the remaining commands from the repository root.

For a manual download, pass the same `--archive` argument to [noise.py](noise.py). [robustness.py](robustness.py) writes the stress tables and the demo's lab results. [report.py](report.py) can regenerate the chart from the included predictions without the recordings. The tests skip the real-data check when features are absent.

The reference run used Windows, Python 3.12, NumPy 2.5.5, scikit-learn 1.10.0, SciPy 1.18.1 and PyTorch 2.16.0. Two runs produced identical prediction CSVs in that environment. Results may vary across library versions and hardware.

## Method

- A case combines P1 and P2 for the same layout, leak type and flow. The filename supplies labels and split groups only. No time windows from the same case cross folds.
- Each channel contributes 30 one-second frames. Subtract the frame mean, apply a Hann window, compute a real FFT and aggregate log spectral amplitudes across eight bands. Each case has shape **30 × 16**.
- The baseline fits an amplitude cutoff on training data to maximize sensitivity minus false positive rate. The forest uses per-channel summary statistics and 150 trees with class weighting.
- The CNN applies two temporal convolutions. The LSTM reads the same sequence in order. Both average over time before classification, use training-only normalization and train for 60 epochs with weighted binary cross-entropy. The forest and neural models use a fixed 0.5 decision threshold. Scores are uncalibrated and model-specific.
- Seed 457 is fixed. There is no separate final validation site. Changing the model after inspecting these results would require a fresh evaluation for an independent claim.

## Scope and attribution

This AI-assisted implementation is inspired by [Mehdi Marzban’s MSc thesis](https://hdl.handle.net/1880/124003). It uses an independent public dataset and new code. It includes no university solver, private data or original model weights. Location estimates apply only to the synthetic pipe. Neither experiment establishes field reliability or transfer to gas pipelines.

Data credit: Mohsen Aghashahi, Lina Sela and M. Katherine Banks (2022), [Dataset of Leak Simulations in Experimental Testbed Water Distribution System, V1](https://doi.org/10.17632/tbrnp6vrnj.1), Mendeley Data, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Pressure traces were truncated and transformed as described above. The predictions and chart are new derived results.
