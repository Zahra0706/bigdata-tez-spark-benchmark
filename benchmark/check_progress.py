import csv
from pathlib import Path
from collections import Counter
from itertools import product

ROOT = Path(__file__).resolve().parents[1]

CSV_PATH = (
    ROOT / "results" / "benchmark" / "measurements.csv"
)

with CSV_PATH.open(newline="") as file:
    rows = list(csv.DictReader(file))

expected = set(product(
    ["hive", "spark", "pig"],
    ["q1", "q2", "q3", "q4"],
    ["100k", "500k", "1m"],
    [1, 2, 3]
))

successful = Counter()

for row in rows:

    if (
        row["status"] == "SUCCESS"
        and row["validation_status"] == "PASS"
    ):

        key = (
            row["engine"],
            row["query"],
            row["volume"],
            int(row["repetition"])
        )

        successful[key] += 1

completed = set(successful) & expected

duplicates = {
    key: count
    for key, count in successful.items()
    if count > 1
}

failed = [
    row for row in rows
    if row["status"] != "SUCCESS"
    or row["validation_status"] != "PASS"
]

print("=" * 55)
print("OFFICIAL BENCHMARK PROGRESS")
print("=" * 55)

for volume in ["100k", "500k", "1m"]:

    count = sum(
        key[2] == volume
        for key in completed
    )

    print(f"{volume:<8}: {count}/36")

print("-" * 55)

print("Total attempts:", len(rows))
print("Successful combinations:", len(completed))
print("Failed attempts:", len(failed))
print("Duplicate successes:", len(duplicates))
print("Unexpected combinations:", len(set(successful) - expected))
print("Remaining:", len(expected - completed))
print(f"Progress: {len(completed)/108*100:.2f}%")

if (
    completed == expected
    and not duplicates
    and set(successful) == expected
):
    print("\nBENCHMARK: COMPLETE")
else:
    print("\nBENCHMARK: INCOMPLETE")

for row in failed:
    print("\nFailed run:", row["run_id"])
    print("Reason:", row["error"])
