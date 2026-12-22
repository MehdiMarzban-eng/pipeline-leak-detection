"""Process only the paired dynamic pressure recordings from Mendeley V1."""
import argparse
import hashlib
from pathlib import Path
import shutil
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np

URL = "https://data.mendeley.com/public-api/zip/tbrnp6vrnj/download/1"
SHA = "763823c41373312513e225bb742b8e6d01f9e47bb4e9127d7f73256ee32525f6"
RATE = 25600
SECONDS = 30
BANDS = [1, 10, 30, 100, 300, 1000, 3000, 6000, 12801]


def acquire(folder):
    folder.mkdir(exist_ok=True)
    archive = folder / "export.zip"
    if not archive.exists():
        temp = archive.with_suffix(".part")
        with urlopen(URL, timeout=180) as response, temp.open("wb") as target:
            shutil.copyfileobj(response, target)
        temp.replace(archive)
    with ZipFile(archive) as bundle:
        member, = [n for n in bundle.namelist() if n.endswith("/Dynamic Pressure Sensor.zip")]
        path = folder / "sensors.zip"
        with bundle.open(member) as source, path.open("wb") as target:
            shutil.copyfileobj(source, target)
    return path


def spectrum(samples):
    """One row per second, one log RMS amplitude per frequency band."""
    frames = samples.reshape(-1, RATE)
    windowed = (frames - frames.mean(axis=1, keepdims=True)) * np.hanning(RATE)
    power = np.abs(np.fft.rfft(windowed) / RATE) ** 2
    return np.stack([np.log(np.sqrt(power[:, lo:hi].sum(axis=1)) + 1e-12)
                     for lo, hi in zip(BANDS, BANDS[1:])], axis=1)


def read_signal(stream):
    if stream.readline().decode("utf-8-sig").strip() != "Sample,Value":
        raise ValueError("Unexpected pressure header")
    data = np.loadtxt(stream, delimiter=",", max_rows=SECONDS * RATE)
    if data.shape != (SECONDS * RATE, 2) or not np.isfinite(data).all():
        raise ValueError("Missing or invalid samples")
    if not np.allclose(data[:, 0], np.arange(len(data)) / RATE, atol=1e-5, rtol=0):
        raise ValueError(f"Unexpected time axis: {data[:2, 0]} ... {data[-1, 0]}")
    return spectrum(data[:, 1])


def prepare(path):
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != SHA:
            raise ValueError("Pressure archive checksum mismatch. Use Mendeley V1.")
    cases = {}
    with ZipFile(path) as bundle:
        for name in sorted(bundle.namelist()):
            if not name.endswith(".csv"):
                continue
            case, sensor = Path(name).stem.rsplit("_", 1)
            with bundle.open(name) as stream:
                print(case, sensor, flush=True)
                cases.setdefault(case, {})[sensor] = read_signal(stream)
    expected = {f"{net}_{kind}_{flow}" for net in ("BR", "LO")
                for kind in ("CC", "GL", "LC", "NL", "OL")
                for flow in ("ND", "0.18 LPS", "0.47 LPS", "Transient")}
    if set(cases) != expected or any(set(c) != {"P1", "P2"} for c in cases.values()):
        raise ValueError("Incomplete pressure pairs")
    ids = sorted(cases)
    x = np.stack([np.concatenate([cases[k]["P1"], cases[k]["P2"]], axis=1) for k in ids])
    Path("data").mkdir(exist_ok=True)
    np.savez_compressed("data/pressure.npz", x=x.astype("float32"), ids=ids)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, help="Local Dynamic Pressure Sensor.zip")
    args = parser.parse_args()
    prepare(args.archive or acquire(Path("data")))
