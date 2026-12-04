#!/bin/sh
# Build the public WDI example and print the same text form used by CLI reviewers.
set -eu
cd "$(dirname "$0")/.."
./scripts/build_site.sh
java -jar "${NUMBERLINE_JAR:-target/numberline-0.1.0.jar}" lint \
  --document target/site/passage.md --claims target/site/claims.json \
  --format text --output target/demo-report.txt
grep -q 'summary: total=7 compatible=1 incompatible=5 unknown=1' target/demo-report.txt
grep -q 'WDI-01 verdict=incompatible' target/demo-report.txt
grep -q 'basis currency rule=NL-CURRENCY left="USD" right="EGP"' target/demo-report.txt
echo 'Text report: target/demo-report.txt'
echo 'Browser review: make demo'
