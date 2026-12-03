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
    "100k": "ratings_100k.tsv",
    "500k": "ratings_500k.tsv",
    "1m": "ratings.tsv"
}


def build_reference(filename):

    groups = defaultdict(lambda: [0, 0])

    with (DATA / filename).open(
        encoding="utf-8", newline=""
    ) as file:

        reader = csv.reader(
            file,
            delimiter="\t",
            quoting=csv.QUOTE_NONE
        )

        for row in reader:

            movie_id = int(row[1])
            rating = int(row[2])

            groups[movie_id][0] += 1
            groups[movie_id][1] += rating

    return {
        movie_id: (count, total / count)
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

        if len(row) != 3:
            invalid_rows += 1
            continue

        try:

            movie_id = int(row[0])
            count = int(row[1])
            average = float(row[2])

            if (
                movie_id <= 0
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

        results[movie_id] = (count, average)

    return results, invalid_rows, duplicates


def validate_engine(engine, volume, reference):

    path = (
        f"/project/results/validation/"
        f"q3/{volume}/{engine}"
    )

    results, invalid_rows, duplicates = (
        read_hdfs_results(path)
    )

    expected_ids = set(reference)
    actual_ids = set(results)

    missing_movies = expected_ids - actual_ids
    unexpected_movies = actual_ids - expected_ids

    count_mismatches = 0
    average_mismatches = 0
    max_average_error = 0.0

    for movie_id in expected_ids & actual_ids:

        expected_count, expected_avg = reference[movie_id]
        actual_count, actual_avg = results[movie_id]

        if expected_count != actual_count:
            count_mismatches += 1

        error = abs(expected_avg - actual_avg)

        max_average_error = max(
            max_average_error, error
        )

        if not math.isclose(
            expected_avg,
            actual_avg,
            rel_tol=0.0,
            abs_tol=TOLERANCE
        ):
            average_mismatches += 1

    expected_total = sum(
        count for count, _ in reference.values()
    )

    actual_total = sum(
        count for count, _ in results.values()
    )

    report = {
        "movie_count": len(results),
        "expected_movies": len(reference),
        "total_ratings": actual_total,
        "expected_total_ratings": expected_total,
        "invalid_rows": invalid_rows,
        "duplicate_movie_ids": duplicates,
        "missing_movies": len(missing_movies),
        "unexpected_movies": len(unexpected_movies),
        "count_mismatches": count_mismatches,
        "average_mismatches": average_mismatches,
        "max_average_error": max_average_error
    }

    report["valid"] = (
        len(results) == len(reference)
        and actual_total == expected_total
        and invalid_rows == 0
        and duplicates == 0
        and not missing_movies
        and not unexpected_movies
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

    reference = build_reference(
        DATASETS[args.volume]
    )

    total_ratings = sum(
        count for count, _ in reference.values()
    )

    print("===== Q3 AGGREGATION VALIDATION =====")
    print("Volume:", args.volume)
    print("Expected movies:", len(reference))
    print("Expected total ratings:", total_ratings)
    print("Numeric tolerance:", TOLERANCE)

    report = {
        "query": "Q3",
        "volume": args.volume,
        "tolerance": TOLERANCE,
        "expected_movies": len(reference),
        "expected_total_ratings": total_ratings,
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
        f"q3_validation_{args.volume}.json"
    )

    output.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("\nReport saved to:", output)

    if not report["valid"]:
        raise SystemExit("Q3 VALIDATION: FAILED")

    print("\nQ3 VALIDATION: SUCCESS")
    print("ALL ENGINES MATCH THE REFERENCE")


if __name__ == "__main__":
    main()
