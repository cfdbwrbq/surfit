"""Pytest adapter for the repository's executable test scripts.

Each ``src/pysurfit/tests/test_*.py`` file stays a standalone program and is
run in its own subprocess, preserving the isolation the custom runner relies
on.  Pytest contributes filtering, markers, durations and a JUnit report; it
does not import the test modules or rewrite them.

    SURFIT_BIN=$PWD/build/bin python3 -m pytest ci/pytest_scripts.py

The custom ``ci/check.sh`` remains the authoritative full gate.
"""

import os
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "src" / "pysurfit" / "tests"
BIN = Path(os.environ.get("SURFIT_BIN", ROOT / "build-ci" / "bin")).resolve()

SLOW = {
    "test_benchmark.py",
    "test_examples.py",
    "test_realworld.py",
    "test_solver_benchmark.py",
    "test_stack.py",
    "test_stress_sessions.py",
    "test_tiled.py",
    "test_tiled_geometry.py",
}
INTEGRATION = {
    "test_geoparquet.py",
    "test_geotiff.py",
    "test_optional_integrations.py",
    "test_postgis.py",
}
OPTIONAL = INTEGRATION | {
    "test_crs.py",
    "test_extensions.py",
    "test_pyvista.py",
    "test_viewer.py",
}
TIMEOUT_SECONDS = 1800


def _marks(name):
    marks = []
    if name in SLOW:
        marks.append(pytest.mark.slow)
    if name in INTEGRATION:
        marks.append(pytest.mark.integration)
    if name in OPTIONAL:
        marks.append(pytest.mark.optional)
    return marks


def _cases():
    scripts = sorted(TESTS.glob("test_*.py"))
    if not scripts:
        raise RuntimeError("no test scripts under %s" % (TESTS,))
    return [
        pytest.param(script, marks=_marks(script.name), id=script.stem)
        for script in scripts
    ]


@pytest.mark.parametrize("script", _cases())
def test_script(script):
    if not BIN.is_dir():
        pytest.fail("SURFIT_BIN is not a directory: %s" % (BIN,))
    env = dict(os.environ)
    env["SURFIT_BIN"] = str(BIN)
    env["PYTHONPATH"] = str(BIN) + os.pathsep + env.get("PYTHONPATH", "")
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=TIMEOUT_SECONDS,
    )
    output = (result.stdout or "").strip()
    lines = output.splitlines()
    if result.returncode == 0 and lines and lines[0].startswith("SKIP:"):
        # Scripts self-skip when an optional dependency is absent.  Do not let
        # that look like a covered run in JUnit.
        pytest.skip(lines[0])
    if result.returncode != 0:
        tail = "\n".join(lines[-40:])
        pytest.fail("%s exited %s\n%s" % (script.name, result.returncode, tail))
