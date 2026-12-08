# surfit

**English** | [Русский](README.ru.md) | [中文](README.zh.md)

## Your data. Your rules.

**A surface you can explain — and verify.**

[![CI](https://github.com/cfdbwrbq/surfit/actions/workflows/ci.yml/badge.svg)](https://github.com/cfdbwrbq/surfit/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/cfdbwrbq/surfit)](https://github.com/cfdbwrbq/surfit/releases)

![A faulted surface with eleven wells and four fault lines, isometric view](docs/_static/author-surface.svg)

*Eleven wells, four faults, one regular grid. The faults are explicit breaks in
the grid, not a smoothed trend through the data; the wells stay tied to their
measurements. Isometric view, z exaggerated for legibility.*

surfit builds a regular 2.5D surface from wells, curves, contours, polygons,
trends and faults. The rules you set stay visible in the result.
Cross-validation, bootstrap ensembles and calibrated intervals show where the
surface is supported by the data, and where it is not.

## Who it is for

- **Geologist.** Wells, faults, horizons and structural maps: the surface steps
  across a fault and stays tied to the wells.
- **Geophysicist.** Seismic picks, contour maps and fault traces on a regular
  grid, with explicit rules instead of one global smoothing trend.
- **Reservoir / development geologist.** Thickness, volumes, stacked horizons,
  pinch-outs and calibrated uncertainty.
- **Geographer / GIS specialist.** CRS-aware exchange through GeoTIFF,
  GeoParquet, shapefile, BLN, glTF and OBJ.

The Python API and CLI are the agent-facing interface; the C++ core is the
implementation under `Under the hood`.

## One engine. Two ways in.

**Humans get SURFIT STUDIO. Agents get a deterministic Python and JSON surface.**
Same engine, same rules, same files.

| | For people | For agents |
|---|---|---|
| Interface | SURFIT STUDIO, local browser workbench | Python API, `surfit run` |
| What you see | map, 3D surface, rule report | JSON result, native files |
| Style | interactive | scriptable, reproducible |

### SURFIT STUDIO — for people

**SURFIT STUDIO** is the local browser workbench. Drop wells, contours, faults
and polygons, set rules, preview the map, solve, inspect the surface in 3D and
save the project. No build step, no cloud, no account.

[Open the SURFIT STUDIO guide](workbench/README.md).

SURFIT STUDIO lives in `workbench/` in the source repository; it is not a
wheel dependency. From a checkout:

```bash
git clone https://github.com/cfdbwrbq/surfit.git
cd surfit/workbench
./bootstrap.sh
./run.sh
```

It binds to localhost by default. For a trusted LAN use
`HOST=0.0.0.0 PORT=8000 ./run.sh`; there is no authentication, so do not expose
it to an untrusted network.

![Workbench: source files, grid settings and the faulted 3D result](docs/_static/workbench.png)

*The same eleven wells and four faults as the hero image, now inside the
workbench: sources and rules on the left; the faulted surface, quality report
and grid metrics on the right.*

### Python and JSON recipes — for agents

**Agent-ready interface:** no browser automation and no hidden GUI state.
Install the wheel, call the Python API, or run a declarative recipe:

```bash
surfit run recipe.json --summary --json
surfit run recipe.json --result-json result.json
```

The result document contains shape, defined/undefined counts, min, max and
mean.  With `--result-json`, failures return `{"ok": false, "error": ...}` and
a non-zero exit code.
Use the Python API when the agent needs cross-validation, ensembles or custom
rules.

The wheel is the runtime; `.agents/skills/surfit/SKILL.md` is the operating
brief. The agent calls Python/CLI to do the work; the skill keeps it from
improvising the conventions.

## Install

Linux x86_64 wheels (CPython 3.9–3.13) are attached to each
[release](https://github.com/cfdbwrbq/surfit/releases). Pick the wheel for your
interpreter, for example CPython 3.12:

```bash
pip install https://github.com/cfdbwrbq/surfit/releases/download/v3.8.1/surfit-3.8.1-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.whl
```

From source, with CMake and a C++ compiler:

```bash
pip install .
```

Optional extras:

```bash
pip install ".[geoparquet]"   # pyarrow + shapely
pip install ".[mesh]"         # PyVista
```

## Quick start

```python
import surfit
import numpy as np

x = np.array([0.0, 1.0, 0.0, 1.0, 0.5])
y = np.array([0.0, 0.0, 1.0, 1.0, 0.5])
z = np.array([1.0, 2.0, 3.0, 4.0, 2.5])

task = surfit.Session(map_name="demo", tol=1e-7)
task.add_points(x, y, z, name="wells")
task.grid(0, 1, 0.05, 0, 1, 0.05)
task.points("wells")
task.completer(1, 1.6)
task.solve()

grid = task.values()          # (count_y, count_x), row 0 is min_y
print(grid.shape, np.nanmin(grid), np.nanmax(grid))
```

Undefined nodes are stored as `surfit.UNDEF_VALUE` (`FLT_MAX`); use
`surfit.defined_mask(grid)` to select the solved nodes.

Faults, bounds and areas use the same task: read the data, add the rule, solve.
The [Python guide](docs/en/python.rst) has a fault-aware example.

## Capabilities

### What you give it

Wells, curves, contours, polygon boundaries, surfaces, trends, masks and fault
lines. You say what each one means:

- this well is a measurement;
- this fault is a break;
- this polygon is a constant;
- this bound must hold;
- this area must stay smooth.

### What you get

A regular surface on the grid you asked for. Not a smoothed cloud: the rules
remain visible in the result.

- **Faults.** The surface can jump across a fault line instead of averaging
  through it.
- **Data.** Wells and curves stay tied to their values; approximations carry
  their own weight.
- **Limits.** Values can be held above, below or between bounds inside
  polygons and masks.
- **Layers.** `SurfaceStack` checks thickness, ordering and pinch-outs across
  several horizons.
- **Uncertainty.** Cross-validation, bootstrap ensembles and calibrated
  intervals describe what the data supports, and what it does not.
- **Exchange.** GeoTIFF (including rotated grids) and GeoParquet; Surfer, GMT,
  Grass, ArcGIS, xyz, shapefile and BLN; glTF/OBJ/STL for viewing; JSON/YAML
  recipes for repeatable runs.

### The rules stay visible

| ![Points and inequality bounds](docs/_static/map-points-ineq.svg) | ![A 3-D surface built from five polygonal areas](docs/_static/map-area-3d.svg) |
|---|---|
| **Data and limits.** Wells tie to measurements; bounds hold where you put them. | **Many rules, one surface.** Five polygons in one solve: two constants, two weighted areas, and a hole that stays `undef` by design. |

## Workbench

The repository also contains a local browser workbench for interactive grids:
drop points, contours or faults, preview the sources on a map, solve and
inspect the surface in 3D.  It is a separate companion app, not part of the
wheel and not required to use the Python API.

- [Workbench guide](workbench/README.md)
- run from a checkout: `cd workbench && ./bootstrap.sh && ./run.sh`

## Documentation

- [English guide](https://cfdbwrbq.github.io/surfit/en/)
- [Russian guide](https://cfdbwrbq.github.io/surfit/ru/)
- [Capabilities, English](CAPABILITIES.en.md)
- [Capabilities, Russian](CAPABILITIES.md)
- [Python guide](docs/en/python.rst)
- [How the solver works](docs/en/how_it_works.rst)
- [Python examples](examples/python)

The docs are built with Sphinx from `docs/en` and `docs/ru`; the two trees are
checked for structural parity by `docs/check_docs.py`.

## What it will not do

- It is a 2.5D surface engine, not a 3D voxel model or a CAD editor.
- It will not invent a geological interpretation: you still choose the faults,
  bounds and rules.
- It will not hide a bad input. Missing files, unmatched names and impossible
  bounds are reported.
- It does not claim GCV, kriging or a posterior. The uncertainty tools say what
  they measure.
- GeoParquet polygons keep the exterior ring only; 3D mesh export is for
  viewing, not CAD.

## Under the hood

The C++ engine (2002–2015) is driven by the Python package. It uses CMOFS:
ordered functionals, a penalty loop for constraints, and an 8×8 multilevel
ladder. The solver is `cg`, `jcg`, `rf`, `jacobi` or `ssor`; `tol` is a step
tolerance, not a guaranteed error bound.

The test suite runs the Python tests and the Python examples, checks results
against recorded golden traces from 3.7.2, including the real-world cases, and
includes a physics/invariance set: translation, rotation, linear fields, point
order and degenerate inputs. The optional Tcl front end was removed in 3.8;
3.7.x remains the last line that shipped it.

```bash
# Fast self-check: docs, skills, Python API
python3 ci/selfcheck.py

# Full gate: pytest adapter, realworld traces, examples, docs, wheel smoke test
ci/check.sh

# Performance baseline (report only, not a PR gate)
ci/check-benchmark.sh

# Pytest/JUnit report over the executable test scripts
ci/check-pytest.sh

# Same run with coverage.xml / junit.xml (coverage baseline)
ci/check-coverage.sh

# ASan + UBSan in a separate build
ci/check-sanitizers.sh

# Python lint and the incremental type-check scaffold
ruff check .
mypy src/pysurfit/python/surfit
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the local build and the full gate.
Release notes are in [CHANGELOG.md](CHANGELOG.md).

## License

GNU General Public License, version 2. See [LICENSE](LICENSE),
[THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) and
[AI_DISCLOSURE.md](AI_DISCLOSURE.md).

The original engine and its Tcl front end are by M. V. Dmitrievsky and
V. N. Kutrunov (2002–2015). The 2026 Python port was written by AI coding
agents under human direction; the maintainer is responsible for the result.
The vendored CDT triangulation is MPL-2.0; the other third-party notices are
collected in `THIRD_PARTY_LICENSES.md`.
