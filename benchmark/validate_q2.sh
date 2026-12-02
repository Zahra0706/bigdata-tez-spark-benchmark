#!/bin/bash

set -euo pipefail

VOLUME="${1:-100k}"

case "$VOLUME" in
    100k) FILE=ratings_100k.tsv ;;
    500k) FILE=ratings_500k.tsv ;;
    1m) FILE=ratings.tsv ;;
    *) echo "Invalid volume"; exit 1 ;;
esac

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BASE="/project/results/validation/q2/$VOLUME"

TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

# Independent reference
awk -F '\t' '$3 >= 4' \
    "$ROOT/data/processed/$FILE" \
    | LC_ALL=C sort > "$TMP_DIR/reference.tsv"

EXPECTED=$(wc -l < "$TMP_DIR/reference.tsv")

REFERENCE_HASH=$(sha256sum "$TMP_DIR/reference.tsv" \
    | awk '{print $1}')

echo "===== Q2 RESULT VALIDATION ====="
echo "Volume: $VOLUME"
echo "Filter: rating >= 4"
echo "Expected rows: $EXPECTED"
echo "Reference SHA256: $REFERENCE_HASH"

for engine in hive spark pig; do

    echo
    echo "===== $engine ====="

    hdfs dfs -cat "$BASE/$engine/*" \
        > "$TMP_DIR/$engine.tsv"

    ROWS=$(wc -l < "$TMP_DIR/$engine.tsv")

    INVALID=$(awk -F '\t' \
        'NF != 4 || $3 !~ /^[45]$/ {n++}
        END {print n+0}' \
        "$TMP_DIR/$engine.tsv")

    HASH=$(LC_ALL=C sort "$TMP_DIR/$engine.tsv" \
        | sha256sum | awk '{print $1}')

    echo "Rows: $ROWS"
    echo "Invalid rows: $INVALID"
    echo "SHA256: $HASH"

    if [ "$ROWS" -ne "$EXPECTED" ] \
        || [ "$INVALID" -ne 0 ] \
        || [ "$HASH" != "$REFERENCE_HASH" ]; then

        echo "Status: FAIL"
        exit 1
    fi

    echo "Status: PASS"

done

echo
echo "ALL ENGINES PRODUCE IDENTICAL Q2 RESULTS"
