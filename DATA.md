# Dataset selection

| Candidate | Evidence and decision |
| --- | --- |
| [Experimental water testbed, V1](https://data.mendeley.com/datasets/tbrnp6vrnj/1) | Selected. Controlled physical experiments, paired pressure channels, explicit controls, two layouts and four flow conditions. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). |
| [LeakDB](https://huggingface.co/datasets/KIOSCoE/LeakDB) | Simulated pressure, flow and leak scenarios on Net1 and Hanoi. Useful for a separate localization study. Half-hourly network readings and high-frequency pressure spectra require different inputs. Check the chosen distribution’s terms before use. |
| [Hong Kong field recordings](https://data.mendeley.com/datasets/hkn8mxcjyz/1) | Acoustic measurements before and after repair at buried water network sites. CC BY 4.0. A future acoustic study should keep all measurements from one site together. These are different sensors from the pressure pair. |

## Pressure subset

Source: Aghashahi, Sela and Banks, [Mendeley Data V1](https://doi.org/10.17632/tbrnp6vrnj.1). Use the dynamic pressure archive only. No raw recordings are in Git.

- 2 layouts × 5 leak states × 4 flows × 2 sensors = 80 CSVs. Pair by filename to obtain 40 cases. Independent repetitions within a condition are unavailable in this subset.
- BR and LO denote branched and looped layouts. CC, GL, LC and OL denote circumferential crack, gasket leak, longitudinal crack and orifice leak. NL denotes the no-leak control.
- ND denotes zero background flow. The other regimes are 0.18 L/s, 0.47 L/s and a transient with a flow shutoff at 20 seconds.
- Some files extend beyond the catalogue's 30 seconds. Use only the first 768,000 samples of each channel. The loader checks the timestamps against a 25,600 Hz grid and rejects malformed or incomplete records. It pairs cases by condition without assuming phase synchronization.
- Spectral band edges in Hz are 1, 10, 30, 100, 300, 1000, 3000, 6000 and 12800. The last band includes the Nyquist bin. The features represent relative spectral amplitudes, without physical calibration.
- These data test changes in flow on the same rig. They cannot establish performance on an unseen pipeline or recover distances from leak-type labels. Do not mix these measurements with private research files.
