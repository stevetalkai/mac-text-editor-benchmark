"""Check the two downloads and recalculate all reported ranges, using Python 3."""

import csv
import hashlib
import statistics
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
EDITORS = {"TextEdit", "BBEdit", "CotEditor", "Sublime Text", "VS Code", "notePad++++"}
DAILY = {
    "boot": "launch_to_x_s", "single": "one_note_MB", "six": "six_notes_MB",
    "first": "10MB_first_text_s", "input": "10MB_open_to_x_s",
    "replace": "10MB_replace_all_s", "save": "10MB_save_s",
}
LARGE = {
    "first": "first_text_s", "input": "open_to_x_s", "search": "find_last_s",
    "save": "save_s", "peak": "peak_MB",
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def rows(filename):
    with (ROOT / filename).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def check_downloads():
    for line in (ROOT / "SHA256SUMS.txt").read_text().splitlines():
        digest, name = line.split("  ")
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name)
    with ZipFile(ROOT / "editor-test-results.zip") as results:
        for name in ("daily.csv", "logs.csv", "medians.csv", "methodology.txt"):
            member = "README.txt" if name == "methodology.txt" else name
            check(results.read(member) == (ROOT / name).read_bytes(), name)
    with ZipFile(ROOT / "editor-test-files.zip") as samples:
        for line in samples.read("SHA256SUMS.txt").decode().splitlines():
            digest, name = line.split("  ")
            actual = hashlib.sha256()
            with samples.open(name) as src:
                for chunk in iter(lambda: src.read(1024 * 1024), b""):
                    actual.update(chunk)
            check(actual.hexdigest() == digest, name)
        script = (ROOT / "make-1gb-log.awk").read_bytes()
        check(samples.read("optional/make-1gb-log.awk") == script, "1 GB generator")
        original = samples.read("input/checkout-10mb.log")
        check(original.count(b"status 504") == 10000, "10 MB match count")
        check(original.replace(b"status 504", b"status 502") ==
              samples.read("expected/checkout-10mb.log"), "10 MB expected copy")
        check(samples.read("input/mixed-utf8.txt").replace(b"042", b"043") ==
              samples.read("expected/mixed-utf8.txt"), "UTF-8 expected copy")


def check_statistics():
    daily, logs, reported = rows("daily.csv"), rows("logs.csv"), rows("medians.csv")
    check((len(daily), len(logs), len(reported)) == (30, 36, 102), "Row counts")
    expected = {}
    for scenario, records, fields, n in [
        ("daily", daily, DAILY, 5),
        ("100mb", [r for r in logs if r["file_bytes"] == "100000000"], LARGE, 3),
        ("1gb", [r for r in logs if r["file_bytes"] == "1000000000"], LARGE, 3),
    ]:
        for editor in EDITORS:
            runs = [r for r in records if r["editor"] == editor]
            rounds = sorted(int(r["round"]) for r in runs)
            check(rounds == list(range(1, n + 1)), (editor, scenario, rounds))
            for metric, column in fields.items():
                values = [Decimal(r[column]) for r in runs]
                unit = "MB" if column.endswith("_MB") else "s"
                expected[editor, scenario, metric] = (
                    n, unit, statistics.median(values), min(values), max(values)
                )
    for row in reported:
        key = row["editor"], row["scenario"], row["measure"]
        stats = tuple(Decimal(row[k]) for k in ("median", "min", "max"))
        check(expected.pop(key, None) == (int(row["n"]), row["unit"], *stats), key)
    check(not expected, "Missing summaries")


if __name__ == "__main__":
    check_downloads()
    check_statistics()
    print("Verified both archives, 66 runs and 102 summaries.")
