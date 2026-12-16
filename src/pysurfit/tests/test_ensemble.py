"""Coherent surface ensembles: validation, arithmetic and volumes.

  python3 test_ensemble.py
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BIN = os.environ.get("SURFIT_BIN",
                     os.path.join(os.path.dirname(REPO), "build-cpp", "bin"))
sys.path.insert(0, BIN)

import surfit  # noqa: E402

EXTENT = {
    "min_x": 0.0, "max_x": 1.0, "min_y": 0.0, "max_y": 1.0,
    "step_x": 0.5, "step_y": 0.5, "count_x": 3, "count_y": 3,
}


def _expect_error(function, error_type, expected=None):
    try:
        function()
    except error_type as error:
        if expected is not None:
            assert expected in str(error), str(error)
        return
    raise AssertionError("expected %s" % error_type.__name__)


def _layer(value):
    task = surfit.Session(map_name="ensemble", tol=1e-7)
    assert all(task.add_points([0, 1, 0, 1], [0, 0, 1, 1],
                               [value] * 4, name="p"))
    task.grid(0, 1, 0.5, 0, 1, 0.5)
    task.points("p")
    task.completer(1.0, 1.6)
    return task


def _stack(value):
    stack = surfit.SurfaceStack("ensemble-stack")
    stack.add_layer("top", lambda: _layer(value))
    stack.add_layer("bottom", lambda: _layer(value / 2.0))
    stack.solve()
    return stack


def test_construction_and_accessors():
    a = np.ones((2, 2))
    ensemble = surfit.SurfaceEnsemble(
        [{"top": a, "bottom": a * 2}, {"top": a * 3, "bottom": a * 4}],
        extent={"step_x": 1.0, "step_y": 2.0}, name="test")
    assert ensemble.size == 2
    assert ensemble.name == "test"
    assert set(ensemble.layers) == {"top", "bottom"}
    assert np.allclose(ensemble["top"][1], 3.0)
    assert ensemble.extent == {"step_x": 1.0, "step_y": 2.0}
    assert np.allclose(ensemble.percentiles((50,))["p50"]["top"], 2.0)
    assert np.allclose(ensemble.mean()["top"], 2.0)
    assert np.allclose(ensemble.std()["top"], 1.0)

    _expect_error(lambda: surfit.SurfaceEnsemble([]), ValueError, "one")
    _expect_error(lambda: surfit.SurfaceEnsemble([a]), TypeError, "mapping")
    _expect_error(
        lambda: surfit.SurfaceEnsemble([{"top": a}, {"top": a[:1]}],
                                       extent={"step_x": 1, "step_y": 1}),
        ValueError, "shape")
    _expect_error(lambda: ensemble.percentiles((-1,)), ValueError, "between")


def test_arithmetic():
    first = surfit.SurfaceEnsemble(
        [{"top": np.ones((2, 2))}, {"top": np.ones((2, 2)) * 3.0}],
        extent={"step_x": 1.0, "step_y": 1.0})
    second = surfit.SurfaceEnsemble(
        [{"top": np.zeros((2, 2))}, {"top": np.ones((2, 2))}],
        extent={"step_x": 1.0, "step_y": 1.0})
    combined = first + second
    assert np.allclose(combined["top"], [[[1, 1], [1, 1]],
                                         [[4, 4], [4, 4]]])
    assert np.allclose((first - second)["top"][1], 2.0)
    assert np.allclose((first * 2)["top"][0], 2.0)
    assert np.allclose((first / 2)["top"][1], 1.5)

    other_layers = surfit.SurfaceEnsemble(
        [{"other": np.ones((2, 2))}, {"other": np.ones((2, 2))}],
        extent={"step_x": 1.0, "step_y": 1.0})
    _expect_error(lambda: first + other_layers, ValueError, "layers")
    bigger = surfit.SurfaceEnsemble(
        [{"top": np.ones((2, 2))}] * 3,
        extent={"step_x": 1.0, "step_y": 1.0})
    _expect_error(lambda: first + bigger, ValueError, "size")


def test_volumes_and_isochores():
    ensemble = surfit.SurfaceEnsemble(
        [{"top": np.full((2, 2), 4.0)}, {"top": np.full((2, 2), 6.0)}],
        extent={"step_x": 1.0, "step_y": 2.0})
    lower = surfit.SurfaceEnsemble(
        [{"top": np.ones((2, 2))}, {"top": np.ones((2, 2)) * 2.0}],
        extent={"step_x": 1.0, "step_y": 2.0})
    volumes = ensemble.volume_between(lower, {"step_x": 1.0, "step_y": 2.0})
    assert np.allclose(volumes["top"], [4 * 3 * 2, 4 * 4 * 2])
    scalar_volumes = ensemble.volume_between(
        1.0, {"step_x": 1.0, "step_y": 2.0}, mask=np.array([[True, False],
                                                            [True, True]]))
    assert np.allclose(scalar_volumes["top"], [3 * 3 * 2, 3 * 5 * 2])

    above = ensemble.isochore(5.0, {"step_x": 1.0, "step_y": 2.0})
    assert np.allclose(above["top"]["area"], [0.0, 4 * 2.0])
    assert np.allclose(above["top"]["volume"], [0.0, 4 * 1.0 * 2.0])
    below = ensemble.isochore(5.0, {"step_x": 1.0, "step_y": 2.0},
                              above=False)
    assert np.allclose(below["top"]["area"], [4 * 2.0, 0.0])
    assert np.allclose(below["top"]["volume"], [4 * 1.0 * 2.0, 0.0])


def test_stacks_and_builders():
    stacks = [_stack(10.0), _stack(14.0)]
    try:
        ensemble = surfit.SurfaceEnsemble.from_stacks(stacks)
        assert ensemble.size == 2
        assert set(ensemble.layers) == {"top", "bottom"}
        assert np.allclose(ensemble["top"][0], stacks[0].values("top"))
        assert np.allclose(ensemble["bottom"][1], stacks[1].values("bottom"))
        assert ensemble.extent == stacks[0].extent()
    finally:
        for stack in stacks:
            stack.close()

    built = surfit.SurfaceEnsemble.from_builders(
        [lambda: _stack(10.0), lambda: _stack(12.0)], workers=1, name="built")
    assert built.size == 2
    assert built.name == "built"
    _expect_error(lambda: surfit.SurfaceEnsemble.from_builders([]),
                  ValueError, "builder")
    _expect_error(
        lambda: surfit.SurfaceEnsemble.from_builders([lambda: _stack(1.0)],
                                                     workers=0),
        ValueError, "workers")
    _expect_error(lambda: surfit.SurfaceEnsemble.from_stacks([]),
                  ValueError, "stack")


def main():
    test_construction_and_accessors()
    test_arithmetic()
    test_volumes_and_isochores()
    test_stacks_and_builders()
    print("PASS: ensemble validation, arithmetic, volumes and builders")
    return 0


if __name__ == "__main__":
    sys.exit(main())
