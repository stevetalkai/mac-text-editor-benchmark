"""Check the nine CSV runs offline and, optionally, the recreated flight files."""

import argparse
import csv
import hashlib
import io
import json
from decimal import Decimal as D
from pathlib import Path
from statistics import median
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
META = json.loads((ROOT / "samples.json").read_text(encoding="utf-8"))


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def read_csv(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as data:
        return list(csv.DictReader(data))


def verify_files():
    for line in (ROOT / "results.sha256").read_text().splitlines():
        checksum, name = line.split("  ")
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == checksum, name)
    package = ROOT / "flight-csv-results.zip"
    if package.exists():
        with ZipFile(package) as archive:
            for name in archive.namelist():
                check(archive.read(name) == (ROOT / name).read_bytes(), f"ZIP mismatch: {name}")
    sums = dict(item.split("  ")[::-1] for item in (ROOT / "SHA256SUMS").read_text().splitlines())
    expected = {f"flights-{s['records']}.csv": s["sha256"] for s in META["samples"]}
    expected["2008.csv.bz2"] = META["source_sha256"]
    check(sums == expected, "Flight file checksum list")


def verify_runs():
    runs = read_csv("flight-runs.csv")
    samples = read_csv("memory-samples.csv")
    medians = read_csv("flight-medians.csv")
    sizes = {str(s["records"]): s["size"] for s in META["samples"]}
    keys = {(size, str(i)) for size in sizes for i in (1, 2, 3)}
    check(len(runs) == 9 and {(r["records"], r["run"]) for r in runs} == keys, "Run IDs")
    check(len(medians) == 3 and {r["records"] for r in medians} == set(sizes), "Median IDs")
    check(len(samples) == 817, "Memory sample count")
    for row in runs:
        n, run = row["records"], row["run"]
        readings = [r for r in samples if (r["records"], r["run"]) == (n, run)]
        check(int(row["file_bytes"]) == sizes[n] and row["columns"] == "29", (n, run, "file"))
        check(int(row["table_ready_at_ms"]) == int(row["preview_requested_at_ms"]) +
              int(row["preview_ms"]), (n, run, "table time"))
        check(sum(r["phase"] != "baseline" for r in readings) == int(row["memory_samples"]),
              (n, run, "sample count"))
        for phase, key in [("baseline", "baseline_MB"), ("table", "browsing_MB")]:
            value = median(D(r["total_MB"]) for r in readings if r["phase"] == phase)
            # Individual readings and reported medians were rounded separately.
            check(abs(value - D(row[key])) <= D("0.01"), (n, run, key))
        peak = max(D(r["total_MB"]) for r in readings)
        check(peak == D(row["total_peak_MB"]), (n, run, "peak"))
        check(row["first_middle_last_fields_checked"] == "87" and row["scroll_checks"] == "90"
              and row["blank_checks"] == "0" and row["auto_preview"] == "1", (n, run, "checks"))
    for row in medians:
        n = row["records"]
        group = [r for r in runs if r["records"] == n]
        for metric, value in row.items():
            check(median(D(r[metric]) for r in group) == D(value), (n, metric))
        print(f"{int(n):,} rows: table {row['table_ready_at_ms']} ms, "
              f"jump {row['jump_last_ms']} ms, browsing {row['browsing_MB']} MB, "
              f"median peak {row['total_peak_MB']} MB")
    print("Verified 9 runs, 817 memory samples and all reported medians.")


def verify_sample(folder, sample):
    count = sample["records"]
    path = folder / f"flights-{count}.csv"
    expected = {0: META["header"], 1: sample["first"], count // 2: sample["middle"],
                count: sample["last"]}
    check(path.stat().st_size == sample["size"], f"File size: {path}")
    digest = hashlib.sha256()
    with path.open("rb") as data:
        for i, line in enumerate(data):
            digest.update(line)
            if i in expected:
                fields = next(csv.reader([line.decode("utf-8")]))
                check(fields == expected[i], (path, i))
    check(i == count and digest.hexdigest() == sample["sha256"], path)
    print(f"Verified all bytes, header, first, middle and last record of {path.name}.")


def check_save(folder, edited):
    original = folder / "flights-5000000.csv"
    left = original.stat().st_size - 3
    with original.open("rb") as before, edited.open("rb") as after:
        while left:
            chunk = before.read(min(1024 * 1024, left))
            check(chunk and after.read(len(chunk)) == chunk, "An earlier byte changed.")
            left -= len(chunk)
        check(before.read() == b"65\n", "Unexpected original ending")
        tail = after.read().decode("utf-8")
    fields = list(csv.reader(io.StringIO(tail, newline=""), strict=True))
    check(len(fields) == 1 and len(fields[0]) == 1 and fields[0][0] != "65",
          "Expected exactly one replacement field.")
    print(f"The first 490,072,960 bytes match. Your replacement field is {fields[0][0]!r}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=Path, help="folder created by make_samples.py")
    parser.add_argument("--edited", type=Path, help="your saved copy with just the last cell edited")
    options = parser.parse_args()
    if options.edited and not options.samples:
        parser.error("Pass --samples with --edited to compare against the unchanged original.")
    verify_files()
    verify_runs()
    if options.samples:
        for sample in META["samples"]:
            verify_sample(options.samples, sample)
    if options.edited:
        check_save(options.samples, options.edited)
