# Contributing

surfit is a C++ gridding engine with a Python API and a source-tree browser
workbench.  Keep changes small and validate them with the full gate; the
recorded golden traces are the numerical reference.

## Setup

Build dependencies are CMake, a C++ compiler, Python 3.9+, numpy, pybind11 and
scikit-build-core.  A local development build:

```bash
cmake -S src -B build -DCMAKE_BUILD_TYPE=Release \
    -Dpybind11_DIR=/path/to/pybind11/share/cmake/pybind11
cmake --build build -j
```

The test scripts use `SURFIT_BIN`:

```bash
SURFIT_BIN=$PWD/build/bin python3 src/pysurfit/tests/test_crs.py
```

## Checks

Run the complete gate before opening a pull request:

```bash
ci/check.sh
```

Useful narrower commands:

```bash
ci/selfcheck.py                 # repository/docs/API sanity
ci/check-pytest.sh              # pytest/JUnit adapter for the test scripts
ci/check-coverage.sh            # same run plus coverage.xml
ci/check-sanitizers.sh          # ASan/UBSan (separate build)
ci/check-benchmark.sh           # report-only benchmark JSON
python3 docs/check_docs.py      # English/Russian documentation parity
```

Ruff and mypy are the static checks:

```bash
ruff check .
mypy src/pysurfit/python/surfit
```

Coverage is a baseline, not a merge threshold yet.  C++ code and the pybind11
extension are outside coverage.

## Changes

- Do not change numerical behaviour without a golden-trace explanation.
- Add a focused test for a bug fix and keep the existing subprocess isolation.
- Update `docs/en/` and `docs/ru/` together; `docs/check_docs.py` enforces
  structure, not prose identity.
- Do not commit build output, local virtualenvs, generated screenshots, or
  machine-specific benchmark results.
- Do not push, tag, or publish a release unless the maintainer explicitly asks.

## License

By contributing, you agree that your contribution is distributed under
GPL-2.0-only, the project licence.  Third-party notices are tracked in
`THIRD_PARTY_LICENSES.md`.
