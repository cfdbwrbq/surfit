#!/usr/bin/env python3
"""Acceptance checks for the Python bindings.

The bindings must return exactly the surface they solved and stored: the
``values()`` array is compared with the coefficient block of the ``.dat`` file
the same run wrote, in row-major ``(count_y, count_x)`` order.

A second check registers a numpy array as a surface and reads it back.

Environment:
  SURFIT_BIN  directory holding the built packages and libraries
              (default: <repo>/../build-cpp/bin)

Usage: python3 test_parity.py
"""
import os
import sys
import tempfile

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))
BIN = os.environ.get("SURFIT_BIN",
                     os.path.join(os.path.dirname(REPO), "build-cpp", "bin"))
TESTS = os.path.join(REPO, "examples", "surfit", "tests")

sys.path.insert(0, BIN)

import surfit  # noqa: E402

AREAS = ["area1", "area2", "area3", "area4", "area5"]

# The coefficient block is a "coeff" tag, a NUL, a 4-byte element count, then
# the doubles.  The tag is searched for, so a version string in the header does
# not move the offsets.
COEFF_TAG = b"coeff\x00"


def solve(directory):
    """Mirrors the area example; returns its values and saved data file."""
    surfit.clear_data()
    surfit.set_map_name("map_area")
    surfit.set_tol(5.01187e-006)

    for name in AREAS:
        assert all(surfit.area_read(
            os.path.join(TESTS, "data", "%s.txt" % name), name)), name

    surfit.grid_get(-12, 12, 0.2, -12, 12, 0.2)

    surfit.area("10", "area1")
    surfit.area("30", "area3")
    surfit.area("undef", "area5")
    surfit.completer(1, 1.6)
    surfit.area_add(20, 0.07, "area2")
    surfit.area_add(40, 0.07, "area4")

    surfit.surfit()

    assert surfit.surf_count() == 1, surfit.surf_count()
    assert surfit.surf_names() == ["map_area"], surfit.surf_names()
    path = os.path.join(directory, "area.dat")
    assert all(surfit.surf_save(path, "map_area"))
    return surfit.values("map_area"), path


def coeff_from_file(path):
    """Reads the coefficient block back out of a surfit data file."""
    with open(path, "rb") as handle:
        raw = handle.read()
    tag_at = raw.find(COEFF_TAG)
    if tag_at < 0:
        raise ValueError("no coefficient block in %s" % path)
    count_at = tag_at + len(COEFF_TAG)
    count = int.from_bytes(raw[count_at:count_at + 4], "little")
    data_at = count_at + 4
    return np.frombuffer(raw, dtype="<f8", count=count, offset=data_at)


def check_values(failures):
    """The solved array must match the coefficients stored next to it."""
    with tempfile.TemporaryDirectory() as directory:
        values, path = solve(directory)
        flat = coeff_from_file(path)
        if values.shape != (121, 121):
            failures.append("unexpected array shape %s" % (values.shape,))
        elif np.array_equal(values, flat.reshape(values.shape)):
            print("OK   values() matches the stored coefficients "
                  "(%d values, %s)" % (flat.size, values.shape))
        else:
            failures.append("values() does not match the stored coefficients")

        defined = surfit.defined_mask(values)
        print("     %d/%d nodes defined, min=%.6f max=%.6f mean=%.6f" % (
            defined.sum(), values.size, values[defined].min(),
            values[defined].max(), values[defined].mean()))


def check_numpy_roundtrip(failures):
    """A numpy array must survive a trip through add_surface()/values()."""
    surfit.clear_data()

    count_x, count_y = 7, 5
    source = (np.arange(count_x * count_y, dtype="float64")
              .reshape(count_y, count_x) * 1.5)

    surfit.add_surface(source, start_x=-1.0, step_x=0.5,
                       start_y=10.0, step_y=2.0, name="trend")

    pos = surfit.surf_index("trend")
    if pos < 0:
        failures.append("add_surface() did not register the surface")
        return

    back = surfit.surf_values(pos)
    if back.shape == source.shape and np.array_equal(back, source):
        print("OK   numpy round-trip through add_surface() (%s)" % (back.shape,))
    else:
        failures.append("numpy round-trip mismatch: %s vs %s"
                        % (back.shape, source.shape))


def main():
    failures = []
    check_values(failures)
    check_numpy_roundtrip(failures)

    if failures:
        for line in failures:
            print("FAIL " + line)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
