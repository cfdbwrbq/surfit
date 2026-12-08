"""The public import surface and the command-method contract stay stable.

The engine commands are re-exported dynamically and Session delegates unknown
names to them, so a refactor can silently remove a name that users import.
This test pins a representative set of module-level names and Session command
methods without solving anything.

  python3 test_public_api.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BIN = os.environ.get("SURFIT_BIN",
                     os.path.join(os.path.dirname(REPO), "build-cpp", "bin"))

sys.path.insert(0, BIN)

import surfit  # noqa: E402

MODULE_NAMES = (
    "Session", "SurfaceStack", "defined_mask", "serial_threads",
    "surf_names", "surf_index", "values", "progress",
    "read_postgis", "run_recipe", "recipe_summary",
    "quality_report", "volume_between", "stack_volume",
)

COMMAND_NAMES = (
    "read_points", "read_areas", "read_curves", "read_contours",
    "surf_load", "mask_load", "grid", "grid_auto", "add_points",
    "add_curves", "add_areas", "add_contours", "add_surface",
    "points", "area", "completer", "solve", "values", "save",
    "surf_names", "set_tol", "get_tol",
)


def main():
    missing = [name for name in MODULE_NAMES if not hasattr(surfit, name)]
    if missing:
        raise AssertionError("missing module-level API names: %r" % (missing,))
    if not isinstance(surfit.__version__, str) or not surfit.__version__:
        raise AssertionError("surfit.__version__ is not a non-empty string")

    task = surfit.Session(map_name="public-api")
    try:
        missing = [name for name in COMMAND_NAMES if not hasattr(task, name)]
    finally:
        task.close()
    if missing:
        raise AssertionError("missing Session command methods: %r" % (missing,))

    print("PASS: public API (%d module names, %d Session commands)"
          % (len(MODULE_NAMES), len(COMMAND_NAMES)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
