#!/usr/bin/env python3
"""Run the small, deterministic performance suite and write JSON.

This is a baseline/reporting tool, not a PR gate.  It runs in-process against
the build named by SURFIT_BIN, uses medians rather than single wall-clock
samples, and records enough environment metadata to compare runs on the same
runner class.

    SURFIT_BIN=$PWD/build-ci/bin python3 ci/benchmark.py \
        --out build-ci/benchmark.json
"""

import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent.parent
BIN = Path(os.environ.get("SURFIT_BIN", HERE / "build-ci" / "bin")).resolve()
DATA = HERE / "examples" / "surfit" / "tests" / "data"
if not BIN.is_dir():
    raise SystemExit("SURFIT_BIN is not a directory: %s" % (BIN,))
sys.path.insert(0, str(BIN))

import numpy as np  # noqa: E402
import surfit  # noqa: E402


def _close(task):
    close = getattr(task, "close", None)
    if close is not None:
        close()


def grid_512():
    task = surfit.Session(map_name="bench-grid")
    try:
        task.grid(-1.0, 1.0, 4.0 / 511.0, -1.0, 1.0, 4.0 / 511.0)
    finally:
        _close(task)


def load_points():
    task = surfit.Session(map_name="bench-load-points")
    try:
        assert all(task.read_points(str(DATA / "points.txt"), "bench"))
    finally:
        _close(task)


def solve_points():
    task = surfit.Session(map_name="bench-solve-points")
    try:
        assert all(task.read_points(str(DATA / "points.txt"), "bench"))
        task.grid(-1.0, 1.0, 0.01, -1.0, 1.0, 0.01)
        task.points("bench")
        task.completer(1.0, 1.6)
        task.solve()
    finally:
        _close(task)


def solve_area():
    task = surfit.Session(map_name="bench-solve-area",
                          tol=5.01187e-06)
    try:
        for name in ("area1", "area2", "area3", "area4", "area5"):
            assert all(task.read_areas(str(DATA / (name + ".txt")), name))
        task.grid(-12.0, 12.0, 0.2, -12.0, 12.0, 0.2)
        task.area(10.0, "area1")
        task.area(20.0, "area2")
        task.area(30.0, "area3")
        task.area(40.0, "area4")
        task.area("undef", "area5")
        task.completer(1.0, 1.6)
        task.solve()
    finally:
        _close(task)


_POINTS_X = np.linspace(0.0, 1.0, 36)
_POINTS_Y = np.tile(np.linspace(0.0, 1.0, 6), 6)
_POINTS_Z = 1.0 + 2.0 * _POINTS_X + 3.0 * _POINTS_Y


def _cross_validate_build(train, _train_weights):
    task = surfit.Session(map_name="bench-cv", tol=1e-7)
    try:
        task.add_points(_POINTS_X[train], _POINTS_Y[train],
                        _POINTS_Z[train], name="p")
        task.grid(0.0, 1.0, 0.1, 0.0, 1.0, 0.1)
        task.points("p")
        task.completer(1.0, 1.6)
        task.solve()
        return task.values(), {
            "min_x": 0.0, "max_x": 1.0, "min_y": 0.0, "max_y": 1.0,
            "step_x": 0.1, "step_y": 0.1, "count_x": 10, "count_y": 10,
        }
    finally:
        _close(task)


def cross_validate():
    surfit.cross_validate(
        _cross_validate_build, _POINTS_X, _POINTS_Y, _POINTS_Z,
        folds=4, mode="random", seed=0, n_jobs=1)


CASES = (
    ("grid_512", grid_512),
    ("load_points", load_points),
    ("solve_points", solve_points),
    ("solve_area", solve_area),
    ("cross_validate_4fold", cross_validate),
)


def _measure(function, repeats):
    function()
    samples = []
    for _ in range(repeats):
        started = time.perf_counter()
        function()
        samples.append(time.perf_counter() - started)
    return samples


def _version():
    try:
        return importlib.metadata.version("surfit")
    except importlib.metadata.PackageNotFoundError:
        return "unknown"


def _commit():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(HERE), text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def _inputs_digest():
    digest = hashlib.sha256()
    for name in ("points.txt", "area1.txt", "area2.txt", "area3.txt",
                 "area4.txt", "area5.txt"):
        digest.update((DATA / name).read_bytes())
    return digest.hexdigest()


def _threads():
    getter = getattr(surfit, "get_threads", None)
    if getter is None:
        return None
    try:
        return int(getter())
    except (TypeError, ValueError):
        return None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat", type=int, default=5,
                        help="measured samples per case (default: 5)")
    parser.add_argument("--out", type=Path,
                        default=HERE / "build-ci" / "benchmark.json")
    parser.add_argument("--baseline", type=Path,
                        help="optional previous JSON for a report-only delta")
    args = parser.parse_args(argv)
    if args.repeat < 1:
        raise SystemExit("--repeat must be positive")

    results = {}
    for name, function in CASES:
        samples = _measure(function, args.repeat)
        results[name] = {
            "samples_seconds": [round(value, 9) for value in samples],
            "median_seconds": round(statistics.median(samples), 9),
            "min_seconds": round(min(samples), 9),
            "max_seconds": round(max(samples), 9),
        }
        print("%-24s median %.6fs" % (name, results[name]["median_seconds"]))

    document = {
        "schema": 1,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "commit": _commit(),
        "surfit_version": _version(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "platform": platform.platform(),
        "cpu": platform.processor() or platform.machine(),
        "threads": _threads(),
        "bin": str(BIN),
        "inputs_sha256": _inputs_digest(),
        "repeat": args.repeat,
        "benchmarks": results,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n",
                        encoding="utf-8")
    print("wrote", args.out)

    if args.baseline:
        previous = json.loads(args.baseline.read_text(encoding="utf-8"))
        print("baseline:", args.baseline)
        for name, current in results.items():
            old = previous.get("benchmarks", {}).get(name, {}).get(
                "median_seconds")
            if old is None:
                continue
            ratio = current["median_seconds"] / old
            print("%-24s ratio %.3f" % (name, ratio))
    return 0


if __name__ == "__main__":
    sys.exit(main())
