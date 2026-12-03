import argparse
import csv
import math
import json
import subprocess

from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

TOLERANCE = 1e-9

DATASETS = {
    "100k": ("ratings_100k.tsv", 100000),
    "500k": ("ratings_500k.tsv", 500000),
    "1m": ("ratings.tsv", 1000209)
}


def read_tsv(path):

    with path.open(
        encoding="utf-8", newline=""
    ) as file:

        yield from csv.reader(
            file,
            delimiter="\t",
            quoting=csv.QUOTE_NONE
        )


def build_reference(filename, expected_rows):

    movies = {}

    for row in read_tsv(DATA / "movies.tsv"):

        movie_id = int(row[0])

        if movie_id in movies:
            raise ValueError(
                f"Duplicate movie: {movie_id}"
            )

        movies[movie_id] = row[1]

    groups = defaultdict(lambda: [0, 0])

    rows = 0

    for row in read_tsv(DATA / filename):

        movie_id = int(row[1])
        rating = int(row[2])

        rows += 1

        if movie_id not in movies:
            raise ValueError(
                f"Unknown movie: {movie_id}"
            )

        groups[movie_id][0] += 1
        groups[movie_id][1] += rating

    if rows != expected_rows:
        raise ValueError(
            f"Invalid source row count: {rows}"
        )

    return {
        movie_id: (
            movies[movie_id],
            count,
            total / count
        )
        for movie_id, (count, total)
        in groups.items()
    }


def read_hdfs_results(path):

    process = subprocess.run(
        ["hdfs", "dfs", "-cat", f"{path}/*"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True
    )

    reader = csv.reader(
        process.stdout.splitlines(),
        delimiter="\t",
        quoting=csv.QUOTE_NONE
    )

    results = {}
    invalid_rows = 0
    duplicates = 0

    for row in reader:

        if len(row) != 4:
            invalid_rows += 1
            continue

        try:

            movie_id = int(row[0])
            title = row[1]
            count = int(row[2])
            average = float(row[3])

            if (
                movie_id <= 0
                or not title.strip()
                or count <= 0
                or not math.isfinite(average)
                or not 1 <= average <= 5
            ):
                raise ValueError

        except ValueError:

            invalid_rows += 1
            continue

        if movie_id in results:
            duplicates += 1

        results[movie_id] = (
            title,
            count,
            average
        )

    return results, invalid_rows, duplicates


def validate_engine(engine, volume, reference):

    path = (
        f"/project/results/validation/"
        f"q4/{volume}/{engine}"
    )

    results, invalid_rows, duplicates = (
        read_hdfs_results(path)
    )

    expected_ids = set(reference)
    actual_ids = set(results)

    missing = expected_ids - actual_ids
    unexpected = actual_ids - expected_ids

    title_mismatches = 0
    count_mismatches = 0
    average_mismatches = 0

    max_average_error = 0.0

    for movie_id in expected_ids & actual_ids:

        expected_title, expected_count, expected_avg = (
            reference[movie_id]
        )

        actual_title, actual_count, actual_avg = (
            results[movie_id]
        )

        if expected_title != actual_title:
            title_mismatches += 1

        if expected_count != actual_count:
            count_mismatches += 1

        error = abs(expected_avg - actual_avg)

        max_average_error = max(
            max_average_error,
            error
        )

        if not math.isclose(
            expected_avg,
            actual_avg,
            rel_tol=0.0,
            abs_tol=TOLERANCE
        ):
            average_mismatches += 1

    expected_total = sum(
        item[1] for item in reference.values()
    )

    actual_total = sum(
        item[1] for item in results.values()
    )

    report = {
        "movie_count": len(results),
        "expected_movies": len(reference),
        "total_ratings": actual_total,
        "expected_total_ratings": expected_total,
        "invalid_rows": invalid_rows,
        "duplicate_movie_ids": duplicates,
        "missing_movies": len(missing),
        "unexpected_movies": len(unexpected),
        "title_mismatches": title_mismatches,
        "count_mismatches": count_mismatches,
        "average_mismatches": average_mismatches,
        "max_average_error": max_average_error
    }

    report["valid"] = (
        len(results) == len(reference)
        and actual_total == expected_total
        and invalid_rows == 0
        and duplicates == 0
        and not missing
        and not unexpected
        and title_mismatches == 0
        and count_mismatches == 0
        and average_mismatches == 0
    )

    print(f"\n===== {engine.upper()} =====")

    for key, value in report.items():
        print(f"{key}: {value}")

    print(
        "Status:",
        "PASS" if report["valid"] else "FAIL"
    )

    return report


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--volume",
        required=True,
        choices=DATASETS.keys()
    )

    args = parser.parse_args()

    filename, expected_rows = DATASETS[args.volume]

    reference = build_reference(
        filename,
        expected_rows
    )

    print("===== Q4 JOIN VALIDATION =====")
    print("Volume:", args.volume)
    print("Expected movies:", len(reference))
    print("Expected total ratings:", expected_rows)
    print("Numeric tolerance:", TOLERANCE)

    report = {
        "query": "Q4",
        "volume": args.volume,
        "tolerance": TOLERANCE,
        "expected_movies": len(reference),
        "expected_total_ratings": expected_rows,
        "engines": {}
    }

    for engine in ["hive", "spark", "pig"]:

        report["engines"][engine] = (
            validate_engine(
                engine,
                args.volume,
                reference
            )
        )

    report["valid"] = all(
        result["valid"]
        for result in report["engines"].values()
    )

    RESULTS.mkdir(parents=True, exist_ok=True)

    output = (
        RESULTS /
        f"q4_validation_{args.volume}.json"
    )

    output.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("\nReport saved to:", output)

    if not report["valid"]:
        raise SystemExit("Q4 VALIDATION: FAILED")

    print("\nQ4 VALIDATION: SUCCESS")
    print("ALL ENGINES MATCH THE REFERENCE")


if __name__ == "__main__":
    main()
