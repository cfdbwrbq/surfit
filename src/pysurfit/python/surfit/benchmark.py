"""Benchmark layered stacks against a direct in-memory loop.

The numbers are wall-clock timings on the caller's data; this is a tool, not a
CI performance assertion.  ``direct`` solves each builder in a loop, while
``sequential`` and ``parallel`` use SurfaceStack.
"""

import statistics
import time
from collections.abc import Callable, Mapping
from typing import Any

from surfit.stack import SurfaceStack


def _timed(function: Callable[[], Any]) -> float:
    started = time.perf_counter()
    function()
    return time.perf_counter() - started


def benchmark_stack(builders: Mapping[str, Callable[[], Any]],
                    repeats: int = 3, workers: Any = None) -> dict[str, Any]:
    """Compare direct, sequential and parallel stack solves.

    ``builders`` is a mapping layer name -> callable returning a Session.
    Returns ``times`` in seconds and the median/mean per mode.  The builders
    are called repeatedly, so they must create fresh Sessions.
    """
    if not builders:
        raise ValueError("builders must not be empty")
    if repeats < 1:
        raise ValueError("repeats must be positive")
    timings: dict[str, list[float]] = {
        "direct": [], "sequential": [], "parallel": []}
    for _ in range(repeats):
        timings["direct"].append(_timed(
            lambda: [_direct(build) for build in builders.values()]))
        for mode in ("sequential", "parallel"):
            stack = SurfaceStack("benchmark")
            for name, build in builders.items():
                stack.add_layer(name, build)
            def run_current(stack: SurfaceStack = stack,
                            mode: str = mode) -> Any:
                return stack.solve(parallel=mode == "parallel", workers=workers)

            timings[mode].append(_timed(run_current))
            stack.close()
    summary: dict[str, Any] = {}
    for mode, values in timings.items():
        summary[mode] = {
            "seconds": values,
            "median": float(statistics.median(values)),
            "mean": float(statistics.mean(values)),
        }
    summary["speedup_parallel"] = (
        summary["sequential"]["median"] / summary["parallel"]["median"])
    return summary


def _direct(build: Callable[[], Any]) -> Any:
    task = build()
    task.solve()
    close = getattr(task, "close", None)
    if close is not None:
        close()
    return task
