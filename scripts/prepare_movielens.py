from pathlib import Path
from itertools import islice
import csv

BASE = Path.home() / "bigdata-project" / "data"

RAW = BASE / "ml-1m"
OUTPUT = BASE / "processed"

OUTPUT.mkdir(parents=True, exist_ok=True)

schemas = {
    "ratings": 4,
    "movies": 3,
    "users": 5
}

for name, expected_columns in schemas.items():

    source = RAW / f"{name}.dat"
    destination = OUTPUT / f"{name}.tsv"

    total = 0

    with source.open(
        "r", encoding="latin-1"
    ) as src, destination.open(
        "w", encoding="utf-8", newline=""
    ) as dst:

        writer = csv.writer(
            dst,
            delimiter="\t",
            lineterminator="\n",
            quoting=csv.QUOTE_NONE
        )

        for line in src:
            fields = line.rstrip("\r\n").split("::")

            if len(fields) != expected_columns:
                raise ValueError(
                    f"Invalid row in {name}: {line}"
                )

            writer.writerow(fields)
            total += 1

    print(f"{name}.tsv: {total} rows")

# Creation des volumes pour le benchmark
source = OUTPUT / "ratings.tsv"

volumes = {
    "100k": 100_000,
    "500k": 500_000
}

for label, size in volumes.items():

    destination = OUTPUT / f"ratings_{label}.tsv"

    with source.open(
        "r", encoding="utf-8"
    ) as src, destination.open(
        "w", encoding="utf-8"
    ) as dst:

        dst.writelines(islice(src, size))

    print(f"ratings_{label}.tsv: {size} rows")

print("Data preparation completed successfully.")
