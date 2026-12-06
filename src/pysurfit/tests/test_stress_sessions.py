"""Four Sessions, solved over and over from a thread pool, stay independent.

test_sessions.py checks two tasks and test_threadlocal_state.py checks the
thread-local machinery.  This is the same claim under load: four Sessions with
different inputs live in one process, a four-thread pool solves each of them
several times, and every result is compared with the hash the same task
produces in a fresh process.  The configurations are checked to be distinct, so
a state leak between two Sessions cannot hide behind equal-looking grids.

Closing a Session must leave the remaining ones readable, and a Session built,
solved and closed entirely inside a worker thread must leave nothing behind.

  python3 test_stress_sessions.py
"""

import hashlib
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BIN = os.environ.get("SURFIT_BIN",
                     os.path.join(os.path.dirname(REPO), "build-cpp", "bin"))
DATA = os.path.join(REPO, "examples", "surfit", "tests", "data")

AREAS = ("area1", "area2", "area3", "area4", "area5")

# One Session per configuration; area1 gets a different value in each, which
# is what makes the four resulting grids different.
CONFIGS = (
    ("stress_a", 10),
    ("stress_b", 99),
    ("stress_c", 7),
    ("stress_d", 55),
)
ROUNDS = 3

sys.path.insert(0, BIN)

import surfit  # noqa: E402


def build_area(map_name, first_area_value):
    """The area example used by test_sessions.py and test_threadlocal_state.py."""
    task = surfit.Session(map_name=map_name, tol=5.01187e-006)
    for name in AREAS:
        task.read_areas(os.path.join(DATA, name + ".txt"), name)
    task.grid(-12, 12, 0.2, -12, 12, 0.2)
    task.area(first_area_value, "area1")
    task.area(30, "area3")
    task.area("undef", "area5")
    task.completer(1, 1.6)
    task.area_add(20, 0.07, "area2")
    task.area_add(40, 0.07, "area4")
    return task


def digest(grid):
    return hashlib.sha256(
        np.ascontiguousarray(grid, dtype="<f8").tobytes()).hexdigest()


def solve_and_digest(task):
    """Solves one Session and reads its grid back; the caller owns the task."""
    task.solve()
    return digest(task.values())


def run_solo(index):
    """Solved alone in a fresh process: the reference result of one task."""
    map_name, value = CONFIGS[index]
    task = build_area(map_name, value)
    try:
        print(solve_and_digest(task))
    finally:
        task.close()


def solo_digests():
    """Each configuration solved by itself in a process of its own."""
    digests = []
    for index in range(len(CONFIGS)):
        result = subprocess.run(
            [sys.executable, os.path.abspath(__file__), "--solo", str(index)],
            capture_output=True, env=dict(os.environ, SURFIT_BIN=BIN))
        if result.returncode != 0:
            raise AssertionError(
                "solo task %d failed with exit %d:\n%s" % (
                    index, result.returncode,
                    result.stderr.decode(errors="replace")[-2000:]))
        digests.append(result.stdout.decode().strip().split()[-1])
    return digests


def expect(reference, got, note):
    if got != reference:
        raise AssertionError("%s:\n  want %r\n  got  %r" % (note, reference, got))


def test_repeated_solves_in_pool(solo):
    """Four Sessions, solved as a pool, over and over, in every worker."""
    tasks = [build_area(name, value) for name, value in CONFIGS]
    try:
        with ThreadPoolExecutor(max_workers=len(CONFIGS)) as pool:
            for round_index in range(ROUNDS):
                solved = list(pool.map(solve_and_digest, tasks))
                expect(solo, solved,
                       "round %d changed a result in the thread pool"
                       % (round_index + 1))
                # The main thread never solved these tasks; read the grids back
                # here so the stored state has to survive the thread boundary.
                readback = [digest(task.values()) for task in tasks]
                expect(solo, readback,
                       "round %d lost a result on readback"
                       % (round_index + 1))
    finally:
        for task in tasks:
            task.close()
    print("PASS: %d Sessions solved %d times in a %d-thread pool keep their "
          "solo results" % (len(tasks), ROUNDS, len(CONFIGS)))


def test_close_leaves_neighbours_readable(solo):
    """Closing one Session at a time leaves every other result readable."""
    tasks = [build_area(name, value) for name, value in CONFIGS]
    try:
        with ThreadPoolExecutor(max_workers=len(CONFIGS)) as pool:
            solved = list(pool.map(solve_and_digest, tasks))
        expect(solo, solved, "one solve of each Session changed a result")

        closed = []
        while tasks:
            gone = tasks.pop(0)
            gone.close()
            closed.append(gone)
            for task, expected in zip(tasks, solo[len(closed):]):
                got = digest(task.values())
                if got != expected:
                    raise AssertionError(
                        "closing %r changed a neighbouring Session's result:\n"
                        "  want %s\n  got  %s"
                        % (closed[-1].map_name, expected, got))
    finally:
        for task in tasks:
            task.close()

    fresh = surfit.Session("after_stress_close")
    try:
        if fresh.surf_names():
            raise AssertionError(
                "a closed Session left surfaces in the next one: %r"
                % (fresh.surf_names(),))
    finally:
        fresh.close()
    print("PASS: closing each Session in turn left the others readable")


def build_solve_close(config):
    """One Session created, solved and closed inside a worker thread."""
    task = build_area(config[0], config[1])
    try:
        return solve_and_digest(task)
    finally:
        task.close()


def test_worker_owned_sessions(solo):
    """Sessions that never leave their worker thread still match solo runs."""
    for round_index in range(ROUNDS):
        with ThreadPoolExecutor(max_workers=len(CONFIGS)) as pool:
            threaded = list(pool.map(build_solve_close, CONFIGS))
        expect(solo, threaded,
               "round %d of worker-owned Sessions changed a result"
               % (round_index + 1))

    probe = surfit.Session("worker_stress_probe")
    try:
        if probe.surf_names():
            raise AssertionError(
                "worker-owned Sessions left surfaces behind: %r"
                % (probe.surf_names(),))
    finally:
        probe.close()
    if surfit.dem_size() != 0:
        raise AssertionError("worker-owned Sessions left DEMs behind")
    print("PASS: %d worker-owned Sessions in %d rounds left nothing behind"
          % (len(CONFIGS), ROUNDS))


def main():
    solo = solo_digests()
    if len(set(solo)) != len(solo):
        raise AssertionError(
            "the stress configurations do not produce distinct grids: %r"
            % (solo,))
    print("reference :", solo)
    test_repeated_solves_in_pool(solo)
    test_close_leaves_neighbours_readable(solo)
    test_worker_owned_sessions(solo)
    print("PASS: multi-Session stress")
    return 0


if __name__ == "__main__":
    if "--solo" in sys.argv:
        run_solo(int(sys.argv[sys.argv.index("--solo") + 1]))
        sys.exit(0)
    sys.exit(main())
