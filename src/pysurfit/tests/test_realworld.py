#!/usr/bin/env python3
"""Runs the realworld pipelines as live Python programs.

The Tcl front end is gone, but the 3.7.2 golden tree still carries the old
realworld corpora as generated Python traces.  ``run_golden.py`` runs the
same traces and compares output hashes.  This file is the separate smoke
gate for the pipelines themselves: each trace runs as its own program in a
fresh copy of its corpus, and a case passes when the program exits
successfully, writes at least one non-empty data file, and every native
``.dat`` grid it writes has a sane numeric signature (shape, defined nodes,
finite value range).  There are no fixed expected hashes here.

Run it against a build:

    SURFIT_BIN=$PWD/build/bin python3 src/pysurfit/tests/test_realworld.py

``SURFIT_BIN`` is also what the trace subprocesses use, so an installed
package can be tested instead of a checkout.
"""
import contextlib
import filecmp
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import run_golden as golden

GOLDEN = golden.GOLDEN
MANIFEST = golden.MANIFEST
ROOT = golden.ROOT
#: The traces run in their own directories, so the build path must be
#: absolute even when SURFIT_BIN was given relative to the checkout.
BIN = os.path.abspath(golden.BIN)

TRACE_NAME = "__trace__.py"

#: The realworld groups in the manifest; ``run_all`` is the aggregate.
GROUPS = ("example1", "example2", "example3", "example4",
          "poro", "seis", "volumetrics")
CASE_KEYS = tuple("%s__group" % group for group in GROUPS) + ("run_all",)
REALWORLD = "examples/surfit/realworld"

#: Extensions that make an output a data file rather than a log.
DATA_SUFFIXES = (".dat", ".grd", ".txt", ".bln")

#: Build artefacts that a trace may copy but never produces as data.
IGNORED_SUFFIXES = (".so", ".dylib", ".dll", ".pyd", ".ps")
IGNORED_NAMES = (TRACE_NAME, "surfit.log")

#: A hung pipeline must fail the gate instead of stopping CI forever.
TIMEOUT_SECONDS = 600


def _corpus(source):
    """True when a manifest source is (under) the realworld corpora."""
    return source == REALWORLD or source.startswith(REALWORLD + "/")


def discover():
    """The realworld cases, discovered from the golden trace directory.

    The manifest maps every generated trace to the corpus it runs in.
    Scanning ``traces/`` instead of hard-coding trace names keeps this gate
    in step with the golden tree; the key check catches a group that
    disappears or a new realworld case that is not accounted for.
    """
    with open(MANIFEST, encoding="utf-8") as stream:
        manifest = json.load(stream)
    by_trace = {case["trace"]: case for case in manifest["cases"]}
    traces = os.path.join(GOLDEN, "traces")
    found = []
    for name in sorted(os.listdir(traces)):
        case = by_trace.get("traces/" + name)
        if case is None or not _corpus(case["source"]):
            continue
        found.append(case)
    keys = sorted(case["key"] for case in found)
    if keys != sorted(CASE_KEYS):
        raise AssertionError("realworld cases are %s, expected %s"
                             % (keys, sorted(CASE_KEYS)))
    order = {key: position for position, key in enumerate(CASE_KEYS)}
    found.sort(key=lambda case: order[case["key"]])
    return found


def copy_source(source, directory):
    """Copies one corpus into the temporary working tree."""
    for name in os.listdir(source):
        origin = os.path.join(source, name)
        target = os.path.join(directory, name)
        if os.path.isdir(origin):
            shutil.copytree(origin, target)
        else:
            shutil.copy2(origin, target)


def _tail(data, limit=2000):
    """The last lines of a captured stream, for a failure message."""
    return data.decode(errors="replace")[-limit:]


def run_trace(trace, directory):
    """Runs one generated trace as a program in its temporary corpus."""
    shutil.copy2(trace, os.path.join(directory, TRACE_NAME))
    environment = dict(os.environ)
    environment["SURFIT_BIN"] = BIN
    environment["PYTHONPATH"] = (
        BIN + os.pathsep + environment.get("PYTHONPATH", ""))
    try:
        result = subprocess.run(
            [sys.executable, TRACE_NAME], cwd=directory, env=environment,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired as error:
        raise AssertionError(
            "timed out after %d s" % TIMEOUT_SECONDS) from error
    if result.returncode:
        raise AssertionError("exited %d\nstdout:\n%s\nstderr:\n%s"
                             % (result.returncode,
                                _tail(result.stdout), _tail(result.stderr)))


def produced_files(directory, source):
    """The files the trace wrote or changed, relative to the corpus root."""
    found = []
    for root, dirs, names in os.walk(directory):
        dirs[:] = [name for name in dirs if name != "__pycache__"]
        for name in names:
            path = os.path.join(root, name)
            if os.path.islink(path) or name in IGNORED_NAMES:
                continue
            if name.endswith(IGNORED_SUFFIXES):
                continue
            relative = os.path.relpath(path, directory)
            original = os.path.join(source, relative)
            if os.path.isfile(original) and filecmp.cmp(
                    path, original, shallow=False):
                continue
            found.append(relative)
    return sorted(found)


@contextlib.contextmanager
def quiet_native_output():
    """Silences the native loader's timestamped line while a grid is read.

    ``surf_load`` prints one log line for every file.  The signatures are
    the useful output here, so the line is sent to ``/dev/null`` and the
    real stdout is restored afterwards.  The reader's failures still reach
    the caller as exceptions and fail the case.
    """
    sys.stdout.flush()
    saved = os.dup(1)
    try:
        with open(os.devnull, "w", encoding="utf-8") as sink:
            os.dup2(sink.fileno(), 1)
            yield
    finally:
        os.dup2(saved, 1)
        os.close(saved)


def _load_surfit():
    """Imports the package from the build or install under test."""
    if BIN not in sys.path:
        sys.path.insert(0, BIN)
    import surfit
    return surfit


def numeric_signature(path):
    """Shape, defined count and value range of a native ``.dat`` grid."""
    surfit = _load_surfit()
    task = surfit.Session(map_name="realworld-smoke", tol=1e-7)
    try:
        loaded = task.surf_load(path)
    except RuntimeError as error:
        raise RuntimeError("loading %s: %s" % (path, error)) from error
    if not any(loaded):
        raise RuntimeError("loading %s: the reader returned no surface"
                           % (path,))
    values = task.values()
    defined = surfit.defined_mask(values)
    if not defined.any():
        raise RuntimeError("loading %s: every node is undefined" % (path,))
    data = values[defined]
    return {"shape": [int(size) for size in values.shape],
            "defined": int(defined.sum()),
            "min": float(data.min()),
            "max": float(data.max())}


def _check_signature(name, signature):
    """Rejects a grid whose numeric signature is missing or nonsensical."""
    shape = signature["shape"]
    defined = signature["defined"]
    if len(shape) != 2 or min(shape) < 1:
        raise AssertionError("%s: bad grid shape %s" % (name, shape))
    if not 0 < defined <= shape[0] * shape[1]:
        raise AssertionError("%s: bad defined count %d" % (name, defined))
    for edge in ("min", "max"):
        if not math.isfinite(signature[edge]):
            raise AssertionError("%s: %s is not finite" % (name, edge))
    if signature["min"] > signature["max"]:
        raise AssertionError("%s: min %r > max %r"
                             % (name, signature["min"], signature["max"]))


def check_outputs(directory, source):
    """Checks the data a trace produced and its native grids."""
    produced = produced_files(directory, source)
    data = [name for name in produced if name.endswith(DATA_SUFFIXES)]
    if not data:
        raise AssertionError("no data file produced (wrote %s)" % produced)
    empty = [name for name in data
             if os.path.getsize(os.path.join(directory, name)) == 0]
    if empty:
        raise AssertionError("empty data file: %s" % ", ".join(empty))
    grids = [name for name in data if name.endswith(".dat")]
    if not grids:
        raise AssertionError("no .dat grid produced (wrote %s)" % data)
    signatures = []
    for name in grids:
        with quiet_native_output():
            signature = numeric_signature(os.path.join(directory, name))
        _check_signature(name, signature)
        signatures.append((name, signature))
    return data, signatures


def run_case(case):
    """Runs one corpus and returns the note printed on its PASS line."""
    source = os.path.join(ROOT, case["source"])
    trace = os.path.join(GOLDEN, case["trace"])
    with tempfile.TemporaryDirectory() as directory:
        copy_source(source, directory)
        started = time.time()
        run_trace(trace, directory)
        elapsed = time.time() - started
        data, signatures = check_outputs(directory, source)
        size = sum(os.path.getsize(os.path.join(directory, name))
                   for name in data)
    return ("%d data file(s), %d grid(s), %d bytes, %.1f s"
            % (len(data), len(signatures), size, elapsed))


def main():
    if not os.path.isdir(BIN):
        print("SURFIT_BIN is not a directory: %s" % BIN)
        return 2
    try:
        _load_surfit()
    except ImportError as error:
        print("cannot import surfit from %s: %s" % (BIN, error))
        return 2
    try:
        cases = discover()
    except (AssertionError, OSError, ValueError) as error:
        print("FAIL discovery: %s" % error)
        return 1

    failures = []
    started = time.time()
    for case in cases:
        try:
            note = run_case(case)
        except (AssertionError, OSError, RuntimeError, ValueError) as error:
            failures.append(case["key"])
            print("FAIL %-18s %s"
                  % (case["key"], str(error).replace("\n", "\n     ")))
        else:
            print("PASS %-18s %s" % (case["key"], note))
        sys.stdout.flush()

    print("\n%d realworld pipeline(s), %d failed, %.1f s"
          % (len(cases), len(failures), time.time() - started))
    for key in failures:
        print("  " + key)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
