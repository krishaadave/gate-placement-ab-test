#!/usr/bin/env bash
# Fetch the Cookie Cats dataset and check it is the file this repo was built on.
set -euo pipefail
cd "$(dirname "$0")"
URL="https://raw.githubusercontent.com/sevvalnrdede/AB-Test-Analysis-Mobile-Game-Gate-Placement/main/cookie_cats.csv"
EXPECTED="9f53027065840672e77303281289988371d4a6b67c7dcd3bd4e6306a2a263dc8"
curl -sSL "$URL" -o cookie_cats.csv
ACTUAL=$(sha256sum cookie_cats.csv | cut -d' ' -f1)
if [ "$ACTUAL" != "$EXPECTED" ]; then
  echo "checksum mismatch: got $ACTUAL, expected $EXPECTED" >&2
  exit 1
fi
echo "ok: $(wc -l < cookie_cats.csv) lines, sha256 $ACTUAL"
