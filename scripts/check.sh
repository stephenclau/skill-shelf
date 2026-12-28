#!/usr/bin/env bash
# Run the tests and the traceability check. CI runs this same script.
# Other languages: write JUnit XML into reports/ before traceability.py runs.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
mkdir -p reports
rm -f reports/*.xml
status=0
python3 -m pytest -q --junitxml=reports/pytest.xml \
  --cov --cov-report=term --cov-report=xml:reports/coverage.xml || status=1
python3 scripts/traceability.py || status=1
exit "$status"
