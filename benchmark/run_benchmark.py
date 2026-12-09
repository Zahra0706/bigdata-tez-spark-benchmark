import argparse
import csv
import os
import re
import shutil
import subprocess
import time
import uuid

from datetime import datetime, timezone
from pathlib import Path

from validate_run import (
    build_reference,
    validate_output
)

ROOT = Path(__file__).resolve().parents[1]

RESULTS = ROOT / "results" / "benchmark"
LOGS = ROOT / "logs" / "benchmark"

SCRIPTS = {
    "q1": "q1_projection",
    "q2": "q2_filter",
    "q3": "q3_aggregation",
    "q4": "q4_join"
}

VOLUMES = {
    "100k": 100000,
    "500k": 500000,
    "1m": 1000209
}

ORDERS = [
    ["hive", "spark", "pig"],
    ["spark", "pig", "hive"],
    ["pig", "hive", "spark"]
]

FIELDS = [
    "run_id",
    "timestamp_utc",
    "mode",
    "engine",
    "query",
    "volume",
    "repetition",
    "input_rows",
    "output_rows",
    "output_bytes",
    "duration_seconds",
    "throughput_rows_s",
    "yarn_application_ids",
    "application_count",
    "return_code",
    "validation_status",
    "status",
    "log_file",
    "output_path",
    "error"
]


def command(args):

    return subprocess.run(
        args,
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True
    ).stdout


def yarn_applications():

    output = command([
        "yarn", "application",
        "-list", "-appStates", "ALL"
    ])

    return set(re.findall(
        r"\bapplication_\d+_\d+\b",
        output
    ))



def wait_for_yarn_application(app_id, timeout=120, interval=3):

    deadline = time.monotonic() + timeout

    while True:

        report = command([
            "yarn", "application",
            "-status", app_id
        ])

        state_match = re.search(
            r"^\s*State\s*:\s*(\w+)",
            report,
            re.MULTILINE
        )

        final_match = re.search(
            r"^\s*Final-State\s*:\s*(\w+)",
            report,
            re.MULTILINE
        )

        state = (
            state_match.group(1)
            if state_match else "UNKNOWN"
        )

        final_state = (
            final_match.group(1)
            if final_match else "UNKNOWN"
        )

        if state in ("FINISHED", "FAILED", "KILLED"):

            if final_state != "UNDEFINED":
                return report

        if time.monotonic() >= deadline:

            raise RuntimeError(
                f"YARN finalization timeout: {app_id} "
                f"({state}/{final_state})"
            )

        print(
            f"Waiting for YARN: {app_id} "
            f"({state}/{final_state})",
            flush=True
        )

        time.sleep(interval)


def output_size(path):

    output = command([
        "hdfs", "dfs", "-du", "-s", path
    ])

    return int(output.strip().split()[0])


def engine_command(engine, query, volume, output):

    script = SCRIPTS[query]

    if engine == "hive":

        return [
            str(Path(os.environ["HIVE_HOME"]) /
                "bin" / "beeline"),
            "-u", "jdbc:hive2:///",
            "-n", os.environ["USER"],
            "--hivevar", f"volume={volume}",
            "--hivevar", f"output={output}",
            "-f", str(ROOT / "hive" / f"{script}.hql")
        ]

    if engine == "spark":

        return [
            "spark-submit",
            "--master", "yarn",
            "--deploy-mode", "client",
            str(ROOT / "spark" / f"{script}.py"),
            "--volume", volume,
            "--output", "hdfs://" + output
        ]

    return [
        "pig", "-x", "mapreduce",
        "-param", f"volume={volume}",
        "-param", f"output={output}",
        "-f", str(ROOT / "pig" / f"{script}.pig")
    ]


def completed_runs(csv_path):

    if not csv_path.exists():
        return set()

    with csv_path.open(newline="") as file:

        return {
            (
                row["engine"],
                row["query"],
                row["volume"],
                int(row["repetition"])
            )
            for row in csv.DictReader(file)
            if row["status"] == "SUCCESS"
        }


def save_result(csv_path, row):

    new_file = not csv_path.exists()

    with csv_path.open("a", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FIELDS
        )

        if new_file:
            writer.writeheader()

        writer.writerow(row)

        file.flush()

        os.fsync(file.fileno())


def check_disk():

    free = shutil.disk_usage("/mnt/c").free

    if free < 10 * 1024**3:

        raise RuntimeError(
            "Windows free disk space below 10 GiB"
        )


def run_one(engine, query, volume,
            repetition, mode, csv_path):

    check_disk()

    run_id = (
        f"{query}_{volume}_{engine}_"
        f"r{repetition}_{uuid.uuid4().hex[:8]}"
    )

    output = (
        f"/project/results/benchmark/{mode}/{run_id}"
    )

    log = LOGS / f"{mode}_{run_id}.log"

    row = {
        field: "" for field in FIELDS
    }

    row.update({
        "run_id": run_id,
        "timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "mode": mode,
        "engine": engine,
        "query": query,
        "volume": volume,
        "repetition": repetition,
        "input_rows": VOLUMES[volume],
        "validation_status": "NOT_RUN",
        "status": "FAILED",
        "log_file": str(log.relative_to(ROOT)),
        "output_path": output
    })

    print("\n========================================")
    print("RUN:", run_id, flush=True)

    try:

        # Preparation outside measured duration

        reference = build_reference(query, volume)

        command([
            "hdfs", "dfs", "-mkdir", "-p",
            output.rsplit("/", 1)[0]
        ])

        before = yarn_applications()

        cmd = engine_command(
            engine, query, volume, output
        )

        with log.open("w", encoding="utf-8") as file:

            file.write("COMMAND: " + " ".join(cmd) + "\n")
            file.flush()

            # Measured interval

            start = time.perf_counter()

            process = subprocess.run(
                cmd,
                cwd=ROOT,
                stdout=file,
                stderr=subprocess.STDOUT
            )

            duration = time.perf_counter() - start

        # End of measured interval

        row["duration_seconds"] = round(duration, 6)
        row["return_code"] = process.returncode

        after = yarn_applications()

        applications = sorted(after - before)

        row["yarn_application_ids"] = ";".join(applications)
        row["application_count"] = len(applications)

        if process.returncode != 0:
            raise RuntimeError(
                f"Engine exit code: {process.returncode}"
            )

        for app_id in applications:

            report = wait_for_yarn_application(app_id)

            with log.open("a", encoding="utf-8") as file:

                file.write("\n" + report + "\n")

            if not re.search(
                r"Final-State\s*:\s*SUCCEEDED\b",
                report
            ):
                raise RuntimeError(
                    f"YARN application not successful: {app_id}"
                )

        if not applications:
            raise RuntimeError(
                "No new YARN application detected"
            )

        valid, output_rows = validate_output(
            query, volume, output, reference
        )

        row["output_rows"] = output_rows

        row["output_bytes"] = output_size(output)

        row["validation_status"] = (
            "PASS" if valid else "FAIL"
        )

        if not valid:
            raise RuntimeError(
                "Output validation failed"
            )

        row["throughput_rows_s"] = round(
            VOLUMES[volume] / duration, 2
        )

        row["status"] = "SUCCESS"

    except Exception as error:

        row["error"] = str(error)

    # Save evidence before deleting output

    save_result(csv_path, row)

    print("Duration:", row["duration_seconds"], "s")
    print("Output rows:", row["output_rows"])
    print("Applications:", row["application_count"])
    print("Validation:", row["validation_status"])
    print("Status:", row["status"], flush=True)

    if row["status"] != "SUCCESS":

        print("Error:", row["error"])
        print("Log:", log)
        print("Output preserved:", output)

        return False

    # Remove only this successful experimental output

    command([
        "hdfs", "dfs", "-rm",
        "-r", "-skipTrash", output
    ])

    print("Temporary output removed", flush=True)

    return True


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["pilot", "official"],
        required=True
    )

    parser.add_argument(
        "--queries",
        nargs="+",
        choices=SCRIPTS.keys()
    )

    parser.add_argument(
        "--volumes",
        nargs="+",
        choices=VOLUMES.keys()
    )

    parser.add_argument(
        "--repetitions",
        type=int
    )

    args = parser.parse_args()

    RESULTS.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)

    if args.mode == "pilot":

        queries = args.queries or ["q1", "q4"]
        volumes = args.volumes or ["100k"]
        repetitions = args.repetitions or 1

        csv_path = RESULTS / "pilot.csv"

    else:

        queries = args.queries or list(SCRIPTS)
        volumes = args.volumes or list(VOLUMES)
        repetitions = args.repetitions or 3

        csv_path = RESULTS / "measurements.csv"

    if repetitions <= 0:
        parser.error("Repetitions must be positive")

    completed = completed_runs(csv_path)

    total = len(queries) * len(volumes) * repetitions * 3

    print("BENCHMARK MODE:", args.mode)
    print("Planned runs:", total)
    print("Results:", csv_path, flush=True)

    for volume in volumes:

        for query in queries:

            for repetition in range(1, repetitions + 1):

                order = ORDERS[(repetition - 1) % 3]

                for engine in order:

                    key = (
                        engine,
                        query,
                        volume,
                        repetition
                    )

                    if key in completed:

                        print("SKIP completed:", key)

                        continue

                    success = run_one(
                        engine,
                        query,
                        volume,
                        repetition,
                        args.mode,
                        csv_path
                    )

                    if not success:

                        raise SystemExit(
                            "BENCHMARK STOPPED ON FAILURE"
                        )

                    completed.add(key)

    print("\nBENCHMARK COMPLETED SUCCESSFULLY")
    print("Results:", csv_path)


if __name__ == "__main__":
    main()
