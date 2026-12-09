import argparse
import hashlib
import math
import subprocess

from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

DATASETS = {
    "100k": "ratings_100k.tsv",
    "500k": "ratings_500k.tsv",
    "1m": "ratings.tsv"
}

TOLERANCE = 1e-9


def digest(lines):

    sha = hashlib.sha256()

    for line in sorted(lines):
        sha.update((line + "\n").encode("utf-8"))

    return sha.hexdigest()


def read_output(path):

    process = subprocess.run(
        ["hdfs", "dfs", "-cat", path + "/*"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True
    )

    return process.stdout.splitlines()


def build_reference(query, volume):

    source = DATA / DATASETS[volume]

    if query in ("q1", "q2"):

        rows = []

        with source.open(encoding="utf-8") as file:

            for line in file:

                fields = line.rstrip("\n").split("\t")

                if query == "q1":
                    rows.append("\t".join(fields[:3]))

                elif int(fields[2]) >= 4:
                    rows.append("\t".join(fields))

        return len(rows), digest(rows)

    groups = defaultdict(lambda: [0, 0])

    with source.open(encoding="utf-8") as file:

        for line in file:

            fields = line.rstrip("\n").split("\t")

            movie_id = int(fields[1])
            rating = int(fields[2])

            groups[movie_id][0] += 1
            groups[movie_id][1] += rating

    titles = {}

    if query == "q4":

        with (DATA / "movies.tsv").open(
            encoding="utf-8"
        ) as file:

            for line in file:

                fields = line.rstrip("\n").split("\t")

                titles[int(fields[0])] = fields[1]

    reference = {}

    for movie_id, (count, total) in groups.items():

        reference[movie_id] = (
            titles.get(movie_id),
            count,
            total / count
        )

    return reference


def validate_output(query, volume, path, reference=None):

    if reference is None:
        reference = build_reference(query, volume)

    rows = read_output(path)

    if query in ("q1", "q2"):

        expected_count, expected_hash = reference

        valid = (
            len(rows) == expected_count
            and digest(rows) == expected_hash
        )

        return valid, len(rows)

    seen = set()

    for line in rows:

        fields = line.split("\t")

        try:

            if query == "q3":

                if len(fields) != 3:
                    return False, len(rows)

                movie_id, count, average = fields

                title = None

            else:

                if len(fields) != 4:
                    return False, len(rows)

                movie_id, title, count, average = fields

            movie_id = int(movie_id)
            count = int(count)
            average = float(average)

            if movie_id in seen:
                return False, len(rows)

            if movie_id not in reference:
                return False, len(rows)

            expected_title, expected_count, expected_avg = (
                reference[movie_id]
            )

            if title != expected_title:
                return False, len(rows)

            if count != expected_count:
                return False, len(rows)

            if not math.isfinite(average):
                return False, len(rows)

            if not math.isclose(
                average,
                expected_avg,
                abs_tol=TOLERANCE,
                rel_tol=0.0
            ):
                return False, len(rows)

            seen.add(movie_id)

        except (ValueError, IndexError):

            return False, len(rows)

    return seen == set(reference), len(rows)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--query",
        choices=["q1", "q2", "q3", "q4"],
        required=True
    )

    parser.add_argument(
        "--volume",
        choices=DATASETS.keys(),
        required=True
    )

    parser.add_argument(
        "--path",
        required=True
    )

    args = parser.parse_args()

    valid, rows = validate_output(
        args.query,
        args.volume,
        args.path
    )

    print("Query:", args.query)
    print("Volume:", args.volume)
    print("Output rows:", rows)
    print("Status:", "PASS" if valid else "FAIL")

    raise SystemExit(0 if valid else 1)


if __name__ == "__main__":
    main()
