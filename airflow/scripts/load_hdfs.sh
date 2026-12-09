#!/bin/bash

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"

DATA="$ROOT/data/processed"

HDFS_BASE="/project/processed/movielens"

echo "===== HDFS DATA LOADING ====="

load_file() {

    local source="$1"
    local destination="$2"

    echo
    echo "Source: $source"
    echo "Destination: $destination"

    if [ ! -s "$source" ]; then
        echo "ERROR: Missing local source."
        return 1
    fi

    hdfs dfs -mkdir -p "$(dirname "$destination")"

    if hdfs dfs -test -e "$destination"; then

        local local_hash
        local hdfs_hash

        local_hash=$(sha256sum "$source" | awk '{print $1}')

        hdfs_hash=$(hdfs dfs -cat "$destination" \
            | sha256sum | awk '{print $1}')

        if [ "$local_hash" = "$hdfs_hash" ]; then

            echo "SKIP: Existing HDFS file is identical."

            return 0

        else

            echo "ERROR: Existing HDFS file differs."
            echo "Automatic overwrite refused."

            return 1

        fi

    fi

    hdfs dfs -put "$source" "$destination"

    local local_hash
    local hdfs_hash

    local_hash=$(sha256sum "$source" | awk '{print $1}')

    hdfs_hash=$(hdfs dfs -cat "$destination" \
        | sha256sum | awk '{print $1}')

    if [ "$local_hash" != "$hdfs_hash" ]; then

        echo "ERROR: Integrity verification failed."

        return 1

    fi

    echo "UPLOAD: SUCCESS"

}

load_file \
"$DATA/movies.tsv" \
"$HDFS_BASE/movies/movies.tsv"

load_file \
"$DATA/users.tsv" \
"$HDFS_BASE/users/users.tsv"

load_file \
"$DATA/ratings_100k.tsv" \
"$HDFS_BASE/ratings/100k/ratings_100k.tsv"

load_file \
"$DATA/ratings_500k.tsv" \
"$HDFS_BASE/ratings/500k/ratings_500k.tsv"

load_file \
"$DATA/ratings.tsv" \
"$HDFS_BASE/ratings/1m/ratings.tsv"

echo
echo "HDFS LOADING: SUCCESS"
