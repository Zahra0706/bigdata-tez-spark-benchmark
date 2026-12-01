import csv
import json
from pathlib import Path

# Project directories
BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed"
RESULTS = BASE / "results"

RESULTS.mkdir(parents=True, exist_ok=True)


def read_tsv(filename):
    with (DATA / filename).open(
        encoding="utf-8", newline=""
    ) as file:
        yield from csv.reader(
            file,
            delimiter="\t",
            quoting=csv.QUOTE_NONE
        )


def validate_dimension(filename, columns, expected_rows):
    ids = set()

    stats = {
        "rows": 0,
        "expected_rows": expected_rows,
        "invalid_columns": 0,
        "missing_values": 0,
        "invalid_ids": 0,
        "duplicate_ids": 0
    }

    for row in read_tsv(filename):
        stats["rows"] += 1

        if len(row) != columns:
            stats["invalid_columns"] += 1
            continue

        if any(not field.strip() for field in row):
            stats["missing_values"] += 1
            continue

        try:
            record_id = int(row[0])
            if record_id <= 0:
                raise ValueError
        except ValueError:
            stats["invalid_ids"] += 1
            continue

        if record_id in ids:
            stats["duplicate_ids"] += 1

        ids.add(record_id)

    stats["valid"] = (
        stats["rows"] == expected_rows
        and all(
            value == 0
            for key, value in stats.items()
            if key not in {"rows", "expected_rows"}
        )
    )

    return ids, stats


def validate_ratings(filename, expected_rows,
                     movie_ids, user_ids):

    stats = {
        "rows": 0,
        "expected_rows": expected_rows,
        "invalid_columns": 0,
        "missing_values": 0,
        "invalid_numeric_values": 0,
        "invalid_ratings": 0,
        "unknown_movies": 0,
        "unknown_users": 0,
        "duplicate_user_movie_pairs": 0,
        "invalid_timestamps": 0
    }

    seen = set()

    for row in read_tsv(filename):

        stats["rows"] += 1

        if len(row) != 4:
            stats["invalid_columns"] += 1
            continue

        if any(not field.strip() for field in row):
            stats["missing_values"] += 1
            continue

        try:
            user_id, movie_id, rating, timestamp = map(
                int, row
            )
        except ValueError:
            stats["invalid_numeric_values"] += 1
            continue

        if not 1 <= rating <= 5:
            stats["invalid_ratings"] += 1

        if movie_id not in movie_ids:
            stats["unknown_movies"] += 1

        if user_id not in user_ids:
            stats["unknown_users"] += 1

        if timestamp <= 0:
            stats["invalid_timestamps"] += 1

        key = (user_id, movie_id)

        if key in seen:
            stats["duplicate_user_movie_pairs"] += 1

        seen.add(key)

    stats["valid"] = (
        stats["rows"] == expected_rows
        and all(
            value == 0
            for key, value in stats.items()
            if key not in {"rows", "expected_rows"}
        )
    )

    return stats


def main():

    movie_ids, movies = validate_dimension(
        "movies.tsv", 3, 3883
    )

    user_ids, users = validate_dimension(
        "users.tsv", 5, 6040
    )

    report = {
        "dataset": "MovieLens 1M",
        "movies": movies,
        "users": users,
        "volumes": {}
    }

    datasets = {
        "100k": ("ratings_100k.tsv", 100000),
        "500k": ("ratings_500k.tsv", 500000),
        "1m": ("ratings.tsv", 1000209)
    }

    for volume, (filename, expected) in datasets.items():

        print(f"Validating ratings {volume}...")

        report["volumes"][volume] = validate_ratings(
            filename,
            expected,
            movie_ids,
            user_ids
        )

    report["valid"] = (
        movies["valid"]
        and users["valid"]
        and all(
            item["valid"]
            for item in report["volumes"].values()
        )
    )

    output = RESULTS / "data_quality.json"

    output.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print(json.dumps(report, indent=4))

    print("\nReport saved to:", output)

    if not report["valid"]:
        raise SystemExit(
            "DATA QUALITY VALIDATION: FAILED"
        )

    print("\nDATA QUALITY VALIDATION: SUCCESS")


if __name__ == "__main__":
    main()
