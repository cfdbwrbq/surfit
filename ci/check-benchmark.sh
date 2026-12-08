#!/bin/sh
#
# Run the baseline benchmark suite against an existing build.  This is not a
# pass/fail threshold; it writes JSON for the scheduled CI job and local
# comparison.
#
set -eu

HERE=$(cd "$(dirname "$0")/.." && pwd)
BUILD=${BUILD_DIR:-$HERE/build-ci}
PYTHON=${PYTHON:-python3}
SURFIT_BIN=${SURFIT_BIN:-$BUILD/bin}
export SURFIT_BIN
if [ ! -d "$SURFIT_BIN" ]; then
    echo "missing $SURFIT_BIN; build first or set SURFIT_BIN" >&2
    exit 2
fi
exec "$PYTHON" "$HERE/ci/benchmark.py" \
    --out "$BUILD/benchmark.json" "$@"
