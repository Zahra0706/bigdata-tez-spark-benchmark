import csv
import json
import math
import statistics as stats

from collections import defaultdict, Counter
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "benchmark"

SOURCE = RESULTS / "measurements.csv"
SUMMARY = RESULTS / "summary.csv"

ENGINES = ["hive", "spark", "pig"]
QUERIES = ["q1", "q2", "q3", "q4"]
VOLUMES = ["100k", "500k", "1m"]

INPUT_ROWS = {
    "100k": 100000,
    "500k": 500000,
    "1m": 1000209
}

EXPECTED = set(product(
    ENGINES,
    QUERIES,
    VOLUMES,
    [1, 2, 3]
))


def write_csv(path, rows):

    with path.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)


def main():

    with SOURCE.open(
        newline="", encoding="utf-8"
    ) as file:

        attempts = list(csv.DictReader(file))

    successful = [
        row for row in attempts
        if row["mode"] == "official"
        and row["status"] == "SUCCESS"
        and row["validation_status"] == "PASS"
    ]

    keys = Counter(
        (
            row["engine"],
            row["query"],
            row["volume"],
            int(row["repetition"])
        )
        for row in successful
    )

    if (
        set(keys) != EXPECTED
        or any(count != 1 for count in keys.values())
    ):
        raise ValueError(
            "Missing, duplicate or unexpected measurements"
        )

    groups = defaultdict(list)

    for row in successful:

        duration = float(row["duration_seconds"])

        if not math.isfinite(duration) or duration <= 0:
            raise ValueError("Invalid duration")

        if int(row["return_code"]) != 0:
            raise ValueError("Invalid return code")

        if int(row["input_rows"]) != INPUT_ROWS[row["volume"]]:
            raise ValueError("Invalid input row count")

        key = (
            row["engine"],
            row["query"],
            row["volume"]
        )

        groups[key].append(row)

    means = {
        key: stats.mean(
            float(r["duration_seconds"])
            for r in rows
        )
        for key, rows in groups.items()
    }

    summary = []

    for volume in VOLUMES:

        for query in QUERIES:

            baseline = means[("hive", query, volume)]

            best_time = min(
                means[(engine, query, volume)]
                for engine in ENGINES
            )

            for engine in ENGINES:

                rows = groups[(engine, query, volume)]

                durations = [
                    float(r["duration_seconds"])
                    for r in rows
                ]

                output_rows = {
                    int(r["output_rows"])
                    for r in rows
                }

                if len(output_rows) != 1:
                    raise ValueError(
                        "Inconsistent output row count"
                    )

                mean = stats.mean(durations)
                median = stats.median(durations)
                deviation = stats.stdev(durations)

                throughput = stats.mean(
                    int(r["input_rows"])
                    / float(r["duration_seconds"])
                    for r in rows
                )

                applications = stats.mean(
                    int(r["application_count"])
                    for r in rows
                )

                summary.append({
                    "engine": engine,
                    "query": query,
                    "volume": volume,
                    "repetitions": len(rows),
                    "input_rows": INPUT_ROWS[volume],
                    "output_rows": next(iter(output_rows)),
                    "mean_seconds": round(mean, 6),
                    "median_seconds": round(median, 6),
                    "min_seconds": round(min(durations), 6),
                    "max_seconds": round(max(durations), 6),
                    "std_seconds": round(deviation, 6),
                    "cv_percent": round(
                        deviation / mean * 100, 4
                    ),
                    "mean_throughput_rows_s": round(
                        throughput, 2
                    ),
                    "mean_output_bytes": round(
                        stats.mean(
                            int(r["output_bytes"])
                            for r in rows
                        ), 2
                    ),
                    "mean_application_count": applications,
                    "speedup_vs_hive": round(
                        baseline / mean, 6
                    ),
                    "time_reduction_vs_hive_percent": round(
                        (1 - mean / baseline) * 100, 4
                    ),
                    "best_engine": mean == best_time
                })

    # Check output row counts across engines

    for volume in VOLUMES:

        for query in QUERIES:

            counts = {
                row["output_rows"]
                for row in summary
                if row["query"] == query
                and row["volume"] == volume
            }

            if len(counts) != 1:
                raise ValueError(
                    "Output mismatch across engines"
                )

    write_csv(SUMMARY, summary)

    winners = Counter(
        row["engine"]
        for row in summary
        if row["best_engine"]
    )

    report = {
        "total_attempts": len(attempts),
        "successful_runs": len(successful),
        "excluded_attempts": len(attempts) - len(successful),
        "statistical_groups": len(summary),
        "repetitions_per_group": 3,
        "baseline": "hive",
        "wins": {
            engine: winners[engine]
            for engine in ENGINES
        },
        "valid": True
    }

    (RESULTS / "analysis_report.json").write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("=" * 80)
    print("BENCHMARK STATISTICAL ANALYSIS")
    print("=" * 80)

    print("Successful runs:", len(successful))
    print("Excluded attempts:", report["excluded_attempts"])
    print("Statistical groups:", len(summary))

    print()

    print(
        f"{'Volume':<8}"
        f"{'Query':<7}"
        f"{'Engine':<10}"
        f"{'Mean(s)':>12}"
        f"{'Median(s)':>12}"
        f"{'Std(s)':>12}"
        f"{'Speedup':>12}"
    )

    for row in summary:

        print(
            f"{row['volume']:<8}"
            f"{row['query']:<7}"
            f"{row['engine']:<10}"
            f"{row['mean_seconds']:>12.2f}"
            f"{row['median_seconds']:>12.2f}"
            f"{row['std_seconds']:>12.2f}"
            f"{row['speedup_vs_hive']:>12.3f}"
        )

    print("\nBest mean execution times:")

    for engine in ENGINES:
        print(f"{engine}: {winners[engine]}/12")

    print("\nSummary saved:", SUMMARY)
    print("ANALYSIS: SUCCESS")


if __name__ == "__main__":
    main()
