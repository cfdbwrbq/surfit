#!/bin/sh
#
# Run the pytest adapter with coverage in the parent and in every Python
# subprocess.  This is a baseline report, not a threshold gate yet: the tests
# are subprocess programs and the C++ core is outside coverage's reach.
#
set -eu

HERE=$(cd "$(dirname "$0")/.." && pwd)
BUILD=${BUILD_DIR:-$HERE/build-ci}
PYTHON=${PYTHON:-python3}
SURFIT_BIN=${SURFIT_BIN:-$BUILD/bin}
COVERAGE_FILE=${COVERAGE_FILE:-$BUILD/.coverage}
export SURFIT_BIN COVERAGE_FILE
export COVERAGE_PROCESS_START="$HERE/.coveragerc"
if ! "$PYTHON" -m coverage --version >/dev/null 2>&1; then
    echo "SKIP coverage: coverage is not installed; run pytest without it"
    exec "$PYTHON" -m pytest -q "$HERE/ci/pytest_scripts.py" \
        --junitxml="$BUILD/junit.xml"
fi

PYTHONPATH="$HERE/ci/coverage_sitecustomize:$SURFIT_BIN${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONPATH

"$PYTHON" -m coverage erase
"$PYTHON" -m coverage run --parallel-mode -m pytest -q \
    "$HERE/ci/pytest_scripts.py" --junitxml="$BUILD/junit.xml"
"$PYTHON" -m coverage combine
"$PYTHON" -m coverage report --include='*/surfit/*.py'
"$PYTHON" -m coverage xml -o "$BUILD/coverage.xml"
