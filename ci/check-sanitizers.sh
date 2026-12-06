#!/bin/sh
#
# Builds surfit with AddressSanitizer and UndefinedBehaviorSanitizer and runs
# the Python golden traces and the Session lifetime checks against that build,
# so memory errors and undefined behaviour fail CI instead of surfacing as a
# rare crash.
#
#   ci/check-sanitizers.sh
#
# Everything happens in build-asan/, so a development build is left alone.
# The extension is loaded into the system Python, whose own interpreter is not
# instrumented: the ASan runtime has to be preloaded into the process or the
# first instrumented library aborts with "ASan runtime does not come first in
# initial library list".  LD_PRELOAD is therefore set for every command here,
# and the golden runner passes it on to its subprocesses.
#
# Environment:
#   BUILD_DIR      where to build (default: <repo>/build-asan)
#   PYBIND11_DIR   pybind11's CMake directory, if find_package cannot see it
#   PYTHON         interpreter to use (default: python3)
#   CC             compiler used to locate libasan (default: gcc)
#
set -eu

HERE=$(cd "$(dirname "$0")/.." && pwd)
BUILD=${BUILD_DIR:-$HERE/build-asan}
PYTHON=${PYTHON:-python3}
CC=${CC:-gcc}
TESTS="$HERE/src/pysurfit/tests"

if [ "$#" -gt 0 ]; then
    echo "unknown argument: $1" >&2
    exit 2
fi

fail() {
    echo "FAILED: $*" >&2
    exit 1
}

step() {
    printf '\n=== %s ===\n' "$1"
}

# The sanitizer flags are applied to both C and C++ (the build is C++ with a
# little C), and to the link steps of the executables and the shared libraries.
# RelWithDebInfo normally adds -O2 after our -O1; replace its flags so the
# requested -O1 -g is what the compiler actually sees.
SANITIZER_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer -O1 -g"
LINKER_FLAGS="-fsanitize=address,undefined"

# pybind11 is a build-time dependency: prefer a checkout next to the repository
# (this is how the local development trees are built), otherwise ask the
# interpreter that will run the tests.
if [ -z "${PYBIND11_DIR:-}" ]; then
    if [ -d "$HERE/../third_party/pybind11/share/cmake/pybind11" ]; then
        PYBIND11_DIR="$HERE/../third_party/pybind11/share/cmake/pybind11"
    else
        if ! PYBIND11_DIR=$("$PYTHON" -m pybind11 --cmakedir 2>/dev/null); then
            PYBIND11_DIR=""
        fi
        [ -n "$PYBIND11_DIR" ] || fail \
            "pybind11 was not found; install pybind11 or set PYBIND11_DIR"
    fi
fi

step "configure and build with AddressSanitizer + UBSan"
cmake -S "$HERE/src" -B "$BUILD" \
    -DCMAKE_BUILD_TYPE=RelWithDebInfo \
    -Dpybind11_DIR="$PYBIND11_DIR" \
    -DCMAKE_C_FLAGS="$SANITIZER_FLAGS" \
    -DCMAKE_CXX_FLAGS="$SANITIZER_FLAGS" \
    -DCMAKE_C_FLAGS_RELWITHDEBINFO="-O1 -g" \
    -DCMAKE_CXX_FLAGS_RELWITHDEBINFO="-O1 -g" \
    -DCMAKE_EXE_LINKER_FLAGS="$LINKER_FLAGS" \
    -DCMAKE_SHARED_LINKER_FLAGS="$LINKER_FLAGS" \
    -DCMAKE_MODULE_LINKER_FLAGS="$LINKER_FLAGS"
cmake --build "$BUILD" -j "$(nproc 2>/dev/null || echo 2)"

SURFIT_BIN="$BUILD/bin"
export SURFIT_BIN
# The preflight imports the extension; the test scripts add $SURFIT_BIN to
# sys.path themselves, the preflight does not.
PYTHONPATH="$SURFIT_BIN${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONPATH

if ! ls "$SURFIT_BIN"/surfit/_surfit*.so >/dev/null 2>&1; then
    fail "the sanitizer build has no Python extension in $SURFIT_BIN/surfit"
fi

# GCC reports the absolute path of the runtime it would link; when the file is
# missing it echoes the bare name back instead of failing, hence the check.
ASAN_LIB=$("$CC" -print-file-name=libasan.so 2>/dev/null || true)
case "$ASAN_LIB" in
    /*) ;;
    "") fail "cannot run '$CC -print-file-name=libasan.so'; set CC" ;;
    *) fail "'$CC -print-file-name=libasan.so' returned '$ASAN_LIB'" ;;
esac
[ -f "$ASAN_LIB" ] || fail "the ASan runtime $ASAN_LIB does not exist"

# The pybind11 extension loads libstdc++ after Python starts.  With only
# libasan preloaded, ASan cannot resolve the real __cxa_throw symbol and a
# C++ exception from a malformed file aborts the interpreter with an internal
# CHECK.  Keep ASan first, then expose libstdc++ to the resolver.
CXX=${CXX:-g++}
CXX_LIB=$("$CXX" -print-file-name=libstdc++.so 2>/dev/null || true)
case "$CXX_LIB" in
    /*) ;;
    *) fail "'$CXX -print-file-name=libstdc++.so' returned '$CXX_LIB'" ;;
esac
[ -f "$CXX_LIB" ] || fail "the C++ runtime $CXX_LIB does not exist"

LD_PRELOAD="$ASAN_LIB:$CXX_LIB${LD_PRELOAD:+:$LD_PRELOAD}"
export LD_PRELOAD

# Leaks are switched off because neither the system Python nor the third-party
# libraries are leak-free; the gate is about memory errors and UB.  Both
# runtimes are told to stop at the first finding and exit non-zero, so a report
# in a subprocess fails the run instead of scrolling past.
ASAN_OPTIONS="detect_leaks=0:abort_on_error=1:strict_string_checks=1"
UBSAN_OPTIONS="print_stacktrace=1:halt_on_error=1"
export ASAN_OPTIONS UBSAN_OPTIONS

step "ASan runtime preflight"
echo "libasan   : $ASAN_LIB"
echo "SURFIT_BIN: $SURFIT_BIN"
# Importing the instrumented extension is the real preflight: without the
# preload, ASan aborts here with "ASan runtime does not come first".
"$PYTHON" -c 'import surfit; print("loaded:", surfit.__file__)'

step "fuzz malformed input files under ASan/UBSan"
"$PYTHON" -u "$TESTS/fuzz_loaders.py" --cases 24

step "Python golden traces under ASan/UBSan"
"$PYTHON" -u "$TESTS/run_golden.py"

step "Session lifetime under ASan/UBSan"
"$PYTHON" -u "$TESTS/test_sessions.py"

step "thread-local engine state under ASan/UBSan"
"$PYTHON" -u "$TESTS/test_threadlocal_state.py"

step "multi-Session stress under ASan/UBSan"
"$PYTHON" -u "$TESTS/test_stress_sessions.py"

echo
echo "PASS: ASan/UBSan gate"
