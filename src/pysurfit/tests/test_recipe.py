"""Declarative recipes: JSON/YAML loading, validation and output paths.

  python3 test_recipe.py
"""

import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
BIN = os.environ.get("SURFIT_BIN",
                     os.path.join(os.path.dirname(REPO), "build-cpp", "bin"))
sys.path.insert(0, BIN)

import surfit  # noqa: E402


def _base_recipe():
    return {
        "name": "recipe-test",
        "grid": [0.0, 1.0, 0.5, 0.0, 1.0, 0.5],
        "data": [{"kind": "points", "path": "points.txt", "name": "p"}],
        "rules": [
            {"command": "points", "args": ["p"]},
            {"command": "completer", "args": [1.0, 1.6]},
        ],
    }


def _expect_error(function, error_type, expected=None):
    try:
        function()
    except error_type as error:
        if expected is not None:
            assert expected in str(error), str(error)
        return
    raise AssertionError("expected %s" % error_type.__name__)


def test_json_recipe():
    with tempfile.TemporaryDirectory() as directory:
        with open(os.path.join(directory, "points.txt"), "w",
                  encoding="ascii") as stream:
            stream.write("0 0 1\n1 0 2\n0 1 3\n1 1 4\n")
        recipe = _base_recipe()
        recipe["output"] = {"save": "result.dat"}
        recipe_path = os.path.join(directory, "task.json")
        with open(recipe_path, "w", encoding="utf-8") as stream:
            json.dump(recipe, stream)

        summary = surfit.recipe_summary(recipe_path)
        assert summary == {
            "name": "recipe-test",
            "grid": [0.0, 1.0, 0.5, 0.0, 1.0, 0.5],
            "data": ["points"],
            "rules": ["points", "completer"],
        }
        assert surfit.recipe_summary(recipe) == summary

        task = surfit.run_recipe(recipe_path)
        try:
            values = task.values()
            assert values.ndim == 2 and values.size > 0
            assert task.rule_report()["count"] == 2
            assert os.path.isfile(os.path.join(directory, "result.dat"))
        finally:
            task.close()


def test_mapping_and_grid_args():
    with tempfile.TemporaryDirectory() as directory:
        with open(os.path.join(directory, "points.txt"), "w",
                  encoding="ascii") as stream:
            stream.write("0 0 1\n1 0 2\n0 1 3\n1 1 4\n")
        recipe = _base_recipe()
        recipe["grid_args"] = recipe.pop("grid")
        task = surfit.run_recipe(recipe, base_dir=directory)
        try:
            assert task.values().ndim == 2
        finally:
            task.close()


def test_yaml_recipe():
    try:
        import yaml
    except ImportError:
        print("SKIP: PyYAML is not installed")
        return
    with tempfile.TemporaryDirectory() as directory:
        with open(os.path.join(directory, "points.txt"), "w",
                  encoding="ascii") as stream:
            stream.write("0 0 1\n1 0 2\n0 1 3\n1 1 4\n")
        recipe = _base_recipe()
        path = os.path.join(directory, "task.yaml")
        with open(path, "w", encoding="utf-8") as stream:
            yaml.safe_dump(recipe, stream)
        task = surfit.run_recipe(path)
        try:
            assert task.values().ndim == 2
        finally:
            task.close()


def test_recipe_errors():
    recipe = _base_recipe()
    _expect_error(lambda: surfit.recipe_summary(123), AttributeError)
    _expect_error(lambda: surfit.run_recipe("missing.json"), FileNotFoundError)

    broken = dict(recipe)
    broken["grid"] = None
    broken.pop("grid")
    _expect_error(lambda: surfit.run_recipe(broken), ValueError, "grid")

    with tempfile.TemporaryDirectory() as directory:
        bad_data = _base_recipe()
        bad_data["data"] = [{"kind": "unknown", "path": "x", "name": "x"}]
        _expect_error(lambda: surfit.run_recipe(bad_data, directory),
                      ValueError, "kind")
        missing_path = _base_recipe()
        missing_path["data"] = [{"kind": "points", "name": "p"}]
        _expect_error(lambda: surfit.run_recipe(missing_path, directory),
                      ValueError, "path")
        bad_rule = _base_recipe()
        bad_rule["rules"] = [{"args": []}]
        _expect_error(lambda: surfit.run_recipe(bad_rule, directory),
                      ValueError, "command")
        bad_type = _base_recipe()
        bad_type["grid"] = [0, 1]
        _expect_error(lambda: surfit.run_recipe(bad_type, directory),
                      TypeError)


def main():
    test_json_recipe()
    test_mapping_and_grid_args()
    test_yaml_recipe()
    test_recipe_errors()
    print("PASS: recipe loading, paths, summary and errors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
