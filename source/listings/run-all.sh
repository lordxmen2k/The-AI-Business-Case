#!/bin/sh
# Run every workbook script and keep its printed transcript.
set -e
cd "$(dirname "$0")/.."
mkdir -p code/output
for script in unit_cost tco holdout did redeploy spend_watch decide; do
  python3 "code/$script.py" > "code/output/$script.txt"
  echo "wrote code/output/$script.txt"
done
