#!/bin/sh
#
# Run the executable test scripts through the pytest adapter.
# This is the reporting/filtering layer; ci/check.sh is still the full gate.
#
set -eu

HERE=$(cd "$(dirname "$0")/.." && pwd)
BUILD=${BUILD_DIR:-$HERE/build-ci}
PYTHON=${PYTHON:-python3}
SURFIT_BIN=${SURFIT_BIN:-$BUILD/bin}
export SURFIT_BIN
PYTHONPATH="$SURFIT_BIN${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONPATH

exec "$PYTHON" -m pytest --junitxml="$BUILD/junit.xml" "$HERE/ci/pytest_scripts.py" "$@"
