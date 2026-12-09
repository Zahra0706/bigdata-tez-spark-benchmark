#!/bin/bash

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"

DATA="$ROOT/data"
RAW="$DATA/ml-1m"
ARCHIVE="$DATA/ml-1m.zip"

URL="https://files.grouplens.org/datasets/movielens/ml-1m.zip"

mkdir -p "$DATA"

echo "===== MOVIELENS EXTRACTION ====="

if [ -s "$RAW/ratings.dat" ] &&
   [ -s "$RAW/movies.dat" ] &&
   [ -s "$RAW/users.dat" ]; then

    echo "Existing MovieLens files detected."

else

    if [ ! -s "$ARCHIVE" ]; then

        echo "Downloading MovieLens 1M..."

        wget -O "${ARCHIVE}.part" "$URL"

        mv "${ARCHIVE}.part" "$ARCHIVE"

    fi

    echo "Checking archive..."

    unzip -t "$ARCHIVE"

    echo "Extracting MovieLens..."

    unzip -o "$ARCHIVE" -d "$DATA"

fi

echo "Checking source files..."

test "$(wc -l < "$RAW/movies.dat")" -eq 3883
test "$(wc -l < "$RAW/users.dat")" -eq 6040
test "$(wc -l < "$RAW/ratings.dat")" -eq 1000209

wc -l \
"$RAW/movies.dat" \
"$RAW/users.dat" \
"$RAW/ratings.dat"

echo "MOVIELENS EXTRACTION: SUCCESS"
