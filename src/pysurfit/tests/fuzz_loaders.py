#!/usr/bin/env python3
"""Mutates real input files and feeds them to the native loaders.

The engine's readers predate the Python API.  Golden tests prove that valid
files still produce the expected grids; this harness is the complementary
check: malformed, truncated and spliced inputs must either return a normal
result or raise a Python exception, but must never abort the process, corrupt
memory or hang.  The parent runs every case in its own interpreter so an
AddressSanitizer abort is visible as a failed case instead of killing the
whole run.

Run it against a normal or sanitizer build:

    SURFIT_BIN=$PWD/build/bin python3 src/pysurfit/tests/fuzz_loaders.py
    SURFIT_BIN=$PWD/build-asan/bin python3 src/pysurfit/tests/fuzz_loaders.py

The worker is internal; ``--worker <kind> <path>`` is used by the parent.
No Tcl or external fuzzing dependency is needed.
"""

import argparse
import os
import random
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BIN = os.path.abspath(os.environ.get(
    "SURFIT_BIN", os.path.join(os.path.dirname(ROOT), "build-cpp", "bin")))
DATA = os.path.join(ROOT, "examples", "surfit", "tests", "data")


def _cases():
    """The real seeds and their loader, as (kind, filename)."""
    return [
        ("read_points", "points.txt"),
        ("read_areas", "area1.txt"),
        ("read_curves", "spiral.xy"),
        ("read_contours", "cntr_center.xyz"),
        ("surf_load", "wave.dat"),
        ("mask_load", "mask.mask"),
    ]


def _worker(kind, path):
    """Runs one loader; malformed data is expected to raise, not crash."""
    if BIN not in sys.path:
        sys.path.insert(0, BIN)
    import surfit  # noqa: E402

    task = surfit.Session(map_name="fuzz", tol=1e-6)
    try:
        loader = getattr(task, kind)
        try:
            loader(path, "fuzz")
        except Exception:
            # A parser rejecting malformed input is a valid outcome.  The
            # point of the parent process is to distinguish this from SIGABRT.
            return 0
        return 0
    finally:
        task.close()


def _mutate(seed, rng):
    """Returns one deterministic mutation of ``seed``."""
    data = bytearray(seed)
    operation = rng.randrange(8)
    if operation == 0:
        return bytes(data[:rng.randrange(len(data) + 1)])
    if operation == 1:
        count = rng.randint(1, min(8, len(data) or 1))
        for _ in range(count):
            if not data:
                break
            pos = rng.randrange(len(data))
            data[pos] = rng.randrange(256)
        return bytes(data)
    if operation == 2:
        if not data:
            return bytes([rng.randrange(256)])
        start = rng.randrange(len(data))
        end = min(len(data), start + rng.randint(1, 32))
        del data[start:end]
        return bytes(data)
    if operation == 3:
        pos = rng.randrange(len(data) + 1)
        data[pos:pos] = bytes(rng.randrange(256) for _ in range(rng.randint(1, 16)))
        return bytes(data[:65536])
    if operation == 4:
        if not data:
            return bytes(rng.randrange(256) for _ in range(32))
        start = rng.randrange(len(data))
        end = min(len(data), start + rng.randint(1, 64))
        pos = rng.randrange(len(data) + 1)
        data[pos:pos] = data[start:end]
        return bytes(data[:65536])
    if operation == 5:
        return bytes([0]) * rng.randint(0, 64)
    if operation == 6:
        return bytes([255]) * rng.randint(1, 64)
    return bytes(rng.randrange(256) for _ in range(rng.randint(0, 256)))


def _run_case(kind, path, timeout):
    env = dict(os.environ)
    env["SURFIT_BIN"] = BIN
    if BIN not in env.get("PYTHONPATH", "").split(os.pathsep):
        env["PYTHONPATH"] = BIN + os.pathsep + env.get("PYTHONPATH", "")
    try:
        result = subprocess.run(
            [sys.executable, os.path.abspath(__file__), "--worker", kind, path],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=timeout, text=True)
    except subprocess.TimeoutExpired:
        return False, "timeout after %ss" % timeout
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip().splitlines()
        return False, "exit %s: %s" % (result.returncode, detail[-1] if detail else "")
    return True, ""


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", nargs=2, metavar=("KIND", "PATH"),
                        help=argparse.SUPPRESS)
    parser.add_argument("--cases", type=int, default=24,
                        help="mutations per input file (default: 24)")
    parser.add_argument("--seed", type=int, default=20261206,
                        help="deterministic random seed")
    parser.add_argument("--timeout", type=float, default=15.0,
                        help="per-case timeout in seconds")
    args = parser.parse_args(argv)

    if args.worker:
        return _worker(*args.worker)

    rng = random.Random(args.seed)
    failures = []
    total = 0
    started = time.time()
    with tempfile.TemporaryDirectory(prefix="surfit-fuzz-") as directory:
        for kind, filename in _cases():
            source = os.path.join(DATA, filename)
            with open(source, "rb") as stream:
                seed = stream.read()
            suffix = os.path.splitext(filename)[1]
            inputs = [seed]
            for _ in range(max(1, args.cases)):
                inputs.append(_mutate(seed, rng))
            for index, payload in enumerate(inputs):
                target = os.path.join(directory, "%s-%d%s" % (kind, index, suffix))
                with open(target, "wb") as stream:
                    stream.write(payload)
                total += 1
                ok, detail = _run_case(kind, target, args.timeout)
                if not ok:
                    failures.append("%s case %d: %s" % (filename, index, detail))
                    print("FAIL %-24s %s" % (filename, detail))
                elif index == 0:
                    print("PASS %-24s valid seed" % filename)
    elapsed = time.time() - started
    print("TOTAL %d cases, %d failed, %.1fs" % (total, len(failures), elapsed))
    if failures:
        for failure in failures:
            print("  " + failure)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
