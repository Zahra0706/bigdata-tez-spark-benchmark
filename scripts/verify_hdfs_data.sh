#!/bin/bash

set -euo pipefail

BASE="$(cd "$(dirname "$0")/.." && pwd)"
DATA="$BASE/data/processed"
HDFS="/project/processed/movielens"

check_file() {

    local local_file="$1"
    local hdfs_file="$2"

    local local_hash
    local hdfs_hash

    local_hash=$(sha256sum "$local_file" | awk '{print $1}')

    hdfs_hash=$(hdfs dfs -cat "$hdfs_file" \
        | sha256sum | awk '{print $1}')

    if [ "$local_hash" = "$hdfs_hash" ]; then
        echo "PASS: $(basename "$local_file")"
    else
        echo "FAIL: $(basename "$local_file")"
        return 1
    fi
}

echo "===== HDFS DATA INTEGRITY ====="

check_file "$DATA/movies.tsv" \
    "$HDFS/movies/movies.tsv"

check_file "$DATA/users.tsv" \
    "$HDFS/users/users.tsv"

check_file "$DATA/ratings_100k.tsv" \
    "$HDFS/ratings/100k/ratings_100k.tsv"

check_file "$DATA/ratings_500k.tsv" \
    "$HDFS/ratings/500k/ratings_500k.tsv"

check_file "$DATA/ratings.tsv" \
    "$HDFS/ratings/1m/ratings.tsv"

echo "===== ALL FILES VERIFIED ====="
