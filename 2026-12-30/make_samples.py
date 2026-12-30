"""Recreate the three unmodified flight CSVs from the UC Davis 2008 archive."""

import argparse
import bz2
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def build(archive, output):
    if output.exists():
        raise FileExistsError(f"{output} already exists. Choose a new output folder.")
    meta = json.loads((ROOT / "samples.json").read_text(encoding="utf-8"))
    source_hash = hashlib.sha256()
    with archive.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            source_hash.update(block)
    if source_hash.hexdigest() != meta["source_sha256"]:
        raise ValueError("Archive checksum mismatch. Check the UC Davis link in README.md.")

    # The verified source has one record per line. Copy bytes without re-encoding fields.
    samples = meta["samples"]
    with TemporaryDirectory(dir=output.parent) as tmp:
        staged = Path(tmp) / "samples"
        staged.mkdir()
        with bz2.open(archive, "rb") as data:
            count = -1  # exclude the header
            for sample in samples:
                goal = sample["records"]
                name = f"flights-{goal}.csv"
                target = staged / name
                digest = hashlib.sha256()
                with target.open("xb") as dest:
                    if count > 0:
                        # Each larger file starts with all of the preceding sample.
                        with previous.open("rb") as start:
                            for chunk in iter(lambda: start.read(1024 * 1024), b""):
                                dest.write(chunk)
                                digest.update(chunk)
                    while count < goal:
                        block = data.readline()
                        if not block:
                            raise ValueError(f"Unexpected end of file at record {count}")
                        dest.write(block)
                        digest.update(block)
                        count += 1
                if digest.hexdigest() != sample["sha256"] or target.stat().st_size != sample["size"]:
                    raise ValueError(f"Sample mismatch: {name}")
                print(f"Verified {name} ({sample['size']:,} bytes)")
                previous = target
        staged.rename(output)
    print(f"Created the three CSV files in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="path to the original 2008.csv.bz2")
    parser.add_argument("output", nargs="?", default=Path("samples"), type=Path,
                        help="new folder to create (default: samples)")
    args = parser.parse_args()
    build(args.archive, args.output)
