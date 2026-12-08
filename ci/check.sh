#!/bin/sh
#
# Builds surfit and runs every check, the way continuous integration does.
#
#   ci/check.sh            build, the Python test suite, every Python example,
#                          the golden traces, the realworld pipelines, the
#                          viewer, sessions, the documentation trees, and a
#                          wheel that installs and solves on its own (about
#                          twenty minutes)
#
# Everything happens in build-ci/, so a development build is left alone:
# the documentation, when sphinx is installed, is built into build-ci/docs-html.
# Environment:
#   BUILD_DIR      where to build (default: <repo>/build-ci)
#   PYBIND11_DIR   pybind11's CMake directory, if find_package cannot see it
#   PYTHON         interpreter to use (default: python3)
#
set -eu

HERE=$(cd "$(dirname "$0")/.." && pwd)
BUILD=${BUILD_DIR:-$HERE/build-ci}
PYTHON=${PYTHON:-python3}
TESTS="$HERE/src/pysurfit/tests"

if [ "$#" -gt 0 ]; then
    echo "unknown argument: $1" >&2
    exit 2
fi

FAILED=""

step() {
    printf '\n=== %s ===\n' "$1"
}

# Runs a command, records a failure and carries on, so one broken area does not
# hide the state of the others.
run() {
    name=$1
    shift
    if "$@"; then
        return 0
    fi
    echo "FAILED: $name" >&2
    FAILED="$FAILED $name"
    return 0
}

step "configure and build"
cmake_args="-S $HERE/src -B $BUILD -DCMAKE_BUILD_TYPE=Release"
if [ -n "${PYBIND11_DIR:-}" ]; then
    cmake_args="$cmake_args -Dpybind11_DIR=$PYBIND11_DIR"
fi
# shellcheck disable=SC2086
cmake $cmake_args > /dev/null
cmake --build "$BUILD" -j "$(nproc 2>/dev/null || echo 2)" > /dev/null

SURFIT_BIN="$BUILD/bin"
export SURFIT_BIN

step "project selfcheck"
run selfcheck "$PYTHON" "$HERE/ci/selfcheck.py"

step "Python golden traces for 3.7.2"
run golden "$PYTHON" "$TESTS/run_golden.py"

step "fuzzing malformed input files"
run fuzz "$PYTHON" "$TESTS/fuzz_loaders.py" --cases 24

step "test scripts through pytest"
run pytest "$PYTHON" -m pytest -q "$HERE/ci/pytest_scripts.py" \
    --junitxml="$BUILD/junit.xml"

step "quality workflow example"
run quality-example "$PYTHON" "$HERE/examples/python/quality_workflow.py"

step "the documentation trees are in step"
run documentation "$PYTHON" "$HERE/docs/check_docs.py"

# The documentation is a deliverable, so a broken cross-reference or a page that
# stops building has to fail a run rather than wait for a manual build.  Sphinx
# is not needed to build the engine, so a tree without it reports SKIP instead
# of failing; the CI image installs docs/requirements.txt.
step "the documentation builds in both languages"
if "$PYTHON" -c "import sphinx" > /dev/null 2>&1; then
    for language in en ru; do
        run "documentation-$language" "$PYTHON" -m sphinx -q -W -b html \
            -c "$HERE/docs" -D language="$language" \
            "$HERE/docs/$language" "$BUILD/docs-html/$language"
    done
else
    echo "SKIP documentation build: sphinx is not installed"
fi

step "a wheel that installs and solves"
WHEEL_TARGET="$BUILD/wheel-install"
rm -rf "$HERE/dist" "$WHEEL_TARGET"
if "$PYTHON" -m pip wheel "$HERE" -w "$HERE/dist" --no-deps > "$BUILD/wheel.log" 2>&1; then
    if "$PYTHON" -m pip install --no-deps --target "$WHEEL_TARGET" \
            "$HERE"/dist/*.whl >> "$BUILD/wheel.log" 2>&1; then
        # No LD_LIBRARY_PATH: the wheel has to find its own libraries.
        if env -u LD_LIBRARY_PATH PYTHONPATH="$WHEEL_TARGET" \
                "$PYTHON" "$HERE/ci/wheel_smoke.py" "$WHEEL_TARGET"; then
            :
        else
            FAILED="$FAILED wheel-smoke"
        fi
    else
        echo "FAILED: wheel install" >&2
        FAILED="$FAILED wheel-install"
    fi
else
    echo "FAILED: wheel build" >&2
    FAILED="$FAILED wheel-build"
fi

printf '\n'
if [ -n "$FAILED" ]; then
    echo "FAILED:$FAILED"
    exit 1
fi
echo "all checks passed"
