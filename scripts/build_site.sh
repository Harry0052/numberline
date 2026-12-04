#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ -z "${NUMBERLINE_JAR:-}" ]; then
  ./mvnw -B -ntp -DskipTests package
  NUMBERLINE_JAR=target/numberline-0.1.0.jar
fi
mkdir -p target/site
cp demo/*.html demo/*.css demo/*.mjs demo/openapi.yaml target/site/
python3 scripts/prepare_demo.py target/site
java -jar "$NUMBERLINE_JAR" lint --document target/site/passage.md \
  --claims target/site/claims.json --format json --output target/site/report.json
python3 scripts/prepare_demo.py target/site --stamp
touch target/site/.nojekyll
