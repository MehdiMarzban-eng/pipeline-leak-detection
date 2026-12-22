"""Make noisy copies of laboratory features without altering the raw recordings."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from prepare import RATE, SECONDS, SHA, spectrum


def noisy_features(samples, rng):
    # Reuse one draw at both levels to isolate the effect of noise power.
    jitter = rng.standard_normal(len(samples)) * samples.std()
    return [spectrum(samples + jitter * 10 ** (-snr / 20)) for snr in (20, 5)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path("data/sensors.zip"))
    path = parser.parse_args().archive
    with np.load("data/pressure.npz") as data:
        ids, clean = data["ids"], data["x"]
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != SHA:
            raise ValueError("Use the original V1 pressure archive")
    rng = np.random.default_rng(457)
    with ZipFile(path) as bundle:
        names = {Path(n).stem: n for n in bundle.namelist() if n.endswith(".csv")}
        results = []
        for i, case in enumerate(ids):
            channels = []
            for j in range(2):
                with bundle.open(names[f"{case}_P{j+1}"]) as f:
                    samples = np.loadtxt(f, delimiter=",", skiprows=1, usecols=1,
                                         max_rows=RATE * SECONDS)
                np.testing.assert_allclose(spectrum(samples), clean[i, :, 8*j:8*j+8], atol=1e-5)
                channels.append(noisy_features(samples, rng))
            results.append(np.concatenate(channels, axis=-1))
    x = np.asarray(results, dtype="float32")
    np.savez_compressed("data/noisy.npz", ids=ids, snr20=x[:, 0], snr5=x[:, 1])


if __name__ == "__main__":
    main()
