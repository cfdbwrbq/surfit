Development
===========

Repository layout
-----------------

.. list-table::
   :header-rows: 1
   :widths: 26 74

   * - Path
     - Contents
   * - ``src/sstuff``
     - utility library: vectors, containers, logging, file IO, threads
   * - ``src/surfit``
     - the engine: data types, functionals, matrix operators, solvers
   * - ``src/surfit_io``
     - the file format plugin
   * - ``src/globe``, ``src/freeflow``
     - the DEM and flow core libraries linked into the Python bindings
   * - ``src/pysurfit``
     - the Python bindings and their tests
   * - ``examples``
     - Python examples, data and the regression corpus
   * - ``doc``
     - the original Doxygen sources; ``docs`` is this Sphinx documentation

How the bindings work
---------------------

The public API of the engine is a set of free C++ functions.  The Python
bindings call those functions directly through pybind11; there is no generated
wrapper layer between them.  A ``Session`` owns a task and translates Python
arguments into the engine's calling conventions, so the binding stays thin — the
work is in argument and result conventions, not in reimplementing behaviour.

pybind11 was chosen because the binding needs to hand numpy buffers across and
to raise Python exceptions instead of returning integer status codes.

Some care is needed where the engine and the plugin meet. ``libsurfit`` and
``libsurfit_io`` both define helper structs, and two of them used to share a
name. Since both libraries are now linked into one module, such a collision is
resolved silently by the dynamic linker and the wrong implementation is called;
the plugin's copies are therefore suffixed with ``_io``. Before linking another
library in, compare the exported symbols:

.. code-block:: bash

   nm -DC --defined-only bin/libsurfit.so | sed 's/^[0-9a-f]* [A-Za-z] //' | sort -u > /tmp/a
   nm -DC --defined-only bin/libsurfit_io.so | sed 's/^[0-9a-f]* [A-Za-z] //' | sort -u > /tmp/b
   comm -12 /tmp/a /tmp/b

Inline methods from shared headers appear in both lists and are harmless, since
their definitions are identical. A plain type name that appears in both is not.

The two plugin libraries follow the same split as the formats. ``libglobe_core``
and ``libfreeflow_core`` hold the code.  Python links the core libraries, so a
wheel carries them and ``import surfit`` registers their data managers.  Compare
their exported symbols with the engine's before linking them together; the check
above applies unchanged.

Testing
-------

.. list-table::
   :header-rows: 1
   :widths: 34 66

   * - Command
     - What it establishes
   * - ``python3 src/pysurfit/tests/test_examples.py``
     - every Python example in ``examples/python`` runs as the reader runs it
       and writes the files its docstring describes; a failing example fails the
       check
   * - ``python3 src/pysurfit/tests/test_parity.py``
     - the values returned by the bindings match the coefficient block in the
       saved file, and a numpy array survives registration and read-back
   * - ``python3 src/pysurfit/tests/test_robust.py``
     - four outer IRLS iterations down-weight a 100-among-zeros outlier and
       move the cell from 4.76 to about 1.43
   * - ``python3 src/pysurfit/tests/test_uncertainty.py``
     - ensemble mean/spread on two fields, then four real bootstrap surfaces
       from resampled points
   * - ``python3 src/pysurfit/tests/test_cross_validation.py``
     - four rotating held-out folds predict every point from a surface that
       did not see it; the mean RMSE is checked against the field span
   * - ``python3 src/pysurfit/tests/test_cross_validation_api.py``
     - spatial CV folds do not overlap; block folds stay together; metrics are
       JSON-ready
   * - ``python3 src/pysurfit/tests/test_metadata.py``
     - CRS/units/source survive on the task and in the JSON sidecar
   * - ``python3 src/pysurfit/tests/test_diagnostic_geometry.py``
     - typed point codes, GeoJSON/CSV output and Session wrappers
   * - ``python3 src/pysurfit/tests/test_padding.py``
     - collar extent and crop preserve the node spacing
   * - ``python3 examples/python/quality_workflow.py``
     - the runnable end-to-end quality example: residuals, spatial CV,
       variogram, support, diagnostics and provenance
   * - ``python3 src/pysurfit/tests/test_psf.py``
     - impulse-response half-width and Gaussian sigma recover a known PSF
   * - ``python3 src/pysurfit/tests/test_resolution.py``
     - Nyquist/support report and the fine-grid warning
   * - ``python3 src/pysurfit/tests/test_smoothing.py``
     - spatial CV selects a candidate smoothing parameter
   * - ``python3 src/pysurfit/tests/test_crs.py``
     - optional pyproj point/extent helpers (SKIP without pyproj)
   * - ``python3 src/pysurfit/tests/test_variogram.py``
     - spherical fit, experimental/directional variogram and the anisotropy
       suggestion
   * - ``python3 src/pysurfit/tests/test_spatial_diagnostics.py``
     - Moran's I, residual variogram and error by distance/group
   * - ``python3 src/pysurfit/tests/test_block_bootstrap.py``
     - block bootstrap samples complete blocks; block labels and auto labels
       agree
   * - ``python3 src/pysurfit/tests/test_voronoi_weights.py``
     - 2D polygonal declustering: known cell areas, duplicate splitting,
       collinearity and bounds errors (SKIP without scipy)
   * - ``python3 src/pysurfit/tests/test_quality_attributes.py``
     - per-cell support arrays and the report coverage; declustering methods
       reduce blocks while preserving the total weight
   * - ``python3 src/pysurfit/tests/test_file_errors.py``
     - a missing or malformed file reports a warning instead of an empty task
   * - ``python3 src/pysurfit/tests/test_diagnostics.py``
     - residuals, MAD outlier, Huber/Tukey and the JSON quality report
   * - ``python3 src/pysurfit/tests/test_tiled_geometry.py``
     - generic tiled driver solves curve, contour and area rules against a full
       solve; tile geometry and halo are checked
   * - ``python3 src/pysurfit/tests/test_tiled.py``
     - a 41x41 synthetic field is solved in nine overlapping tiles and written
       to a memmap; the mosaic has no undefined inner nodes
   * - ``python3 src/pysurfit/tests/test_array_ingest.py``
     - points, curves, areas and contours can be registered from numpy arrays
   * - ``python3 src/pysurfit/tests/test_stack.py``
     - ordered layers share a grid; crossings, thickness, pinch-outs,
       validation, provenance, streaming and intervals are checked
   * - ``python3 src/pysurfit/tests/test_calibration.py``
     - split-conformal quantile and calibrated interval
   * - ``python3 src/pysurfit/tests/test_benchmark.py``
     - direct/sequential/parallel stack timings are returned (no speed gate)
   * - ``python3 src/pysurfit/tests/test_extensions.py``
     - volumes, sections, rule report, regression and optional integrations
   * - ``python3 src/pysurfit/tests/test_geotiff.py``
     - GeoTIFF values, reader, multi-band, COG and fallback paths
   * - ``python3 src/pysurfit/tests/test_strict.py``
     - opt-in strict mode turns an empty area match into a ValueError
   * - ``python3 src/pysurfit/tests/test_serial.py``
     - serial mode forces this task's pool to one worker and restores it
   * - ``python3 ci/selfcheck.py``
     - skills have valid frontmatter and local links, the docs trees are in
       step, and the public Python surface imports
   * - ``python3 src/pysurfit/tests/test_sstuff_state.py``
     - worker pool, log, file search, datafile mode and RNG are per task
   * - ``python3 src/pysurfit/tests/test_plugin_state.py``
     - globe/freeflow state is per task; two Sessions may use different DEMs
       under one name without mixing
   * - ``python3 src/pysurfit/tests/test_context.py``
     - each Session owns its data manager; clear_data in one does not touch the
       other, and grid_auto uses the task's own manager
   * - ``python3 src/pysurfit/tests/test_threadlocal_state.py``
     - two real solves in two threads give the solo hashes, overlap in time,
       and keep their DEMs; a task released by one thread is safe in another
   * - ``python3 src/pysurfit/tests/fuzz_loaders.py``
     - six native loaders are fed deterministic truncated, spliced and
       byte-flipped inputs in isolated processes; a case passes on a normal
       result or a Python exception, but a crash or timeout fails the gate
   * - ``python3 src/pysurfit/tests/test_realworld.py``
     - seven realworld corpora plus the aggregate ``run_all`` case run as live
       Python traces in temporary directories; no Tcl, no fixed golden hashes,
       numeric output is checked
   * - ``python3 src/pysurfit/tests/test_stress_sessions.py``
     - four Sessions solve repeatedly in a four-thread pool, keep distinct
       results, can be closed independently, and leave no worker state behind
   * - ``python3 src/pysurfit/tests/test_weights.py``
     - per-point weights change the cell average; a zero weight drops a point
       and a short vector is rejected
   * - ``python3 src/pysurfit/tests/test_synthetic.py``
     - a plane, a Gaussian and a sinusoid are sampled, solved and compared with
       the known truth, including a held-out 30% of the points; this is an
       accuracy/bias check, not a parity check

Name matching
-------------

Objects are selected by name with wildcards, and the engine implements the
matching itself.  It used to call ``Tcl_StringMatch``; the local rules were read
off that function so that existing name patterns kept working:

* ``*`` and ``?`` behave as expected;
* a range matches either way round, so ``[c-a]`` matches ``a``, ``b`` and ``c``;
* a ``]`` straight after ``[`` closes the set, so ``[]]`` is an empty set;
* ``!`` and ``^`` are ordinary members — there is no negation;
* there is no escaping inside a set: a backslash is a member like any other.

An **unterminated** ``[`` is defined deterministically: the set runs to the end
of the pattern.  Tcl's answer there depended on the memory after the string
(``string match {a[b} {ab}`` returned 1 on its own and 0 once another string had
been allocated after it), so the local matcher does not copy that behaviour.

Pytest adapter
--------------

``ci/pytest_scripts.py`` collects every executable ``test_*.py`` script and
runs it in its own subprocess.  The scripts remain standalone programs; pytest
adds filtering, markers (``slow``, ``integration``, ``optional``), durations
and a JUnit report, without importing the test modules.  Use
``ci/check-pytest.sh`` for the report and ``ci/check.sh`` for the authoritative
full gate.  The adapter writes ``build-ci/junit.xml``; CI uploads it as an
artifact.

``ci/check-coverage.sh`` runs the same adapter under ``coverage`` with
subprocess startup enabled and writes ``build-ci/coverage.xml``.  This is a
baseline, not a threshold: the baseline is around **78–79%** line coverage of
the Python package.  The C++ core and the pybind11 extension are outside
coverage's reach, so a coverage percentage must not be presented as whole-engine
coverage.  CI installs coverage and publishes both reports.

Continuous integration
----------------------

``ci/check.sh`` builds in ``build-ci`` and runs every check: the
Python test suite, the golden traces, the eight live realworld Python corpora,
the Python examples, the physics and invariance checks, the multi-Session
stress test, the viewer, the documentation (the two trees against each other and
a warning-free Sphinx build of each, when Sphinx is installed), and a wheel that
installs into an isolated directory and solves there without
``LD_LIBRARY_PATH``.  It needs no Tcl or SWIG.

The separate ``ci/check-sanitizers.sh`` builds ``build-asan`` with
AddressSanitizer and UndefinedBehaviorSanitizer and runs the malformed-input
fuzzer, the golden traces, the Session state tests and the stress test under
those runtimes.  Any sanitizer report fails the gate.  The ASan process also
preloads libstdc++ after libasan so C++ exceptions from rejected inputs do not
trip ASan's ``__cxa_throw`` interceptor.  This is not a per-push gate: the
sanitizer workflow runs nightly, manually, and on pull requests labeled
``sanitizer``; the fast suite stays in ``ci/check.sh``.  TSan is not part of CI:
the system Python is not instrumented, and on current kernels it needs a separate build with ASLR
disabled (``setarch -R``); it is a manual diagnostic, not a stable gate.

Benchmarks
----------

``ci/benchmark.py`` measures grid construction, point loading, point/area
solves and a four-fold cross-validation.  It runs in-process, takes medians,
and records the commit, CPU, Python/numpy versions, thread count and input
hash.  ``ci/check-benchmark.sh`` writes ``benchmark.json``; ``--baseline``
prints report-only ratios.

This is deliberately not a PR gate.  GitHub-hosted runner noise is larger than
the changes worth blocking, so the benchmark runs in the scheduled
``benchmark`` workflow (weekly and manual dispatch) and uploads the JSON as an
artifact.  A hard threshold should only be considered after several stable
runner-class baselines exist.  The C++ core is measured via its Python entry
points; ASan builds are not used for timing.

Python lint is a separate, fast job: Ruff with the narrow rule set
``E4,E7,E9,F,B`` from ``pyproject.toml``.  It checks the Python package and the
documentation helpers; ``workbench``, ``examples/python`` and the test scripts
are excluded because they are separate applications or deliberately
script-style.  The facade's dynamic re-exports are covered by
``test_public_api.py`` rather than by Ruff's undefined-name/false-positive
rules.  Run it with ``ruff check .``.

Mypy target Python 3.9.  Every module in ``src/pysurfit/python/surfit`` has
``check_untyped_defs`` and ``disallow_untyped_defs`` enabled; the facade
``__init__.py`` additionally disables undefined-name and extension-attribute
diagnostics because its command surface is assembled dynamically, and
``test_public_api.py`` covers that contract.  pybind11 types are deliberately
``Any``; the extension itself still has no stub.  Run the gate with
``mypy src/pysurfit/python/surfit``.

GitHub Actions calls exactly this script, so what runs on a push is what you can
run locally. Windows and MSVC are not covered.

Documentation figures
---------------------

The maps under *Runnable examples* are real output, committed as SVG so that building the documentation needs neither node
nor a browser. They are drawn by the same ``surfit/viewer.js`` the page uses, so
a figure cannot drift from what ``save_viewer()`` produces. Regenerate them with
``docs/make_images.py`` after changing the viewer or an example; it needs node,
d3 and jsdom.

Command reference
-----------------

The page under *Command reference* is a static reference, not generated. Its
entries come from the engine's C++ functions and the Doxygen comments in the
headers, and the same entries appear in both languages. When a command or its
arguments change, update the page by hand and keep :doc:`python` in step; there
is no generator to fall back on.

Why byte equality
-----------------

A wrong result does not always raise an error. During the Python port, a missing
backslash substitution made a loader misread its columns; the solve then
produced a surface of ``nan`` values, with no error, no warning, and an output
file of exactly the right size. Comparing against the reference byte for byte is
what caught it. The project kept that discipline after the Tcl front end was
removed: ``src/pysurfit/tests/golden/3.7.2`` stores traces and output hashes,
and ``run_golden.py`` compares them without ``tclsh`` or SWIG.

Why the solver stays in C++
----------------------------

A separate prototype reimplemented the core problem in numpy/scipy: the same
``d1·D1 + d2·D2`` system, the same five-point and fourth-order stencils, the
same grid ladder, direct and conjugate-gradient solvers. It is a measurement
tool, not a second engine.

The formulation reproduces. Seven points and a completer agree with the engine
to ``4·10⁻⁵`` of the value range at ``tol=1e-8``, a surface used as data agrees
to ``10⁻¹⁵``, and the ``.dat`` writer round-trips byte for byte. The speed does
not: the direct solve is competitive only up to about 160x160 (81x81: 0.15 s
against 0.31 s; 161x161: 1.0 s against 0.68 s), at 321x321 it is 6.7 s against
1.4 s, and at 641x641 the sparse factorisation does not fit while the engine
takes 2.2 s. Conjugate gradients in numpy/scipy is 20-130 times slower (about
10 ms per iteration against 0.1 ms at 321x321; 290 s against 2.2 s at
641x641). The penalty loops (``mean``, ``wmean``, ``ineq``) stop on a change of
the solution norm, not on a residual, and at the examples' ``tol=1e-6`` leave
14-21% of the range; at ``1e-10`` they agree with the exact penalty solution.

So the prototype stays a reference and a playground, not a replacement.
Reimplementing 35 functional classes, CMOFS and the data managers would create
a second semantics to keep in sync, for no speed. The measurements are useful
for the engine itself: ``tol`` is a step of the CG, not an error bound (see the
known issues below), and the penalty loops need a stopping rule tied to the
residual.

Parallelism and OpenMP
----------------------

The solver already has a thread pool.  ``matr::mult``, ``axpy``, ``xpay`` and
the scalar products use ``sstuff_get_threads``; independent Sessions and stack
layers can run in parallel.  OpenMP was evaluated and not adopted.

Measurements on 8 vCPUs, Release ``-O3``, synthetic 20% scattered points plus
``completer``:

.. list-table::
   :header-rows: 1
   :widths: 20 20 20 20

   * - grid
     - 1 worker
     - 4 workers
     - 8 workers
   * - 512²
     - 2.450 s
     - 1.141 s (2.15×)
     - 0.924 s (2.65×)
   * - 1024²
     - 8.394 s
     - 4.312 s (1.95×)
     - 3.833 s (2.19×)

At 8 workers the CPU utilisation was about 328% (3.3 cores), not 800%.  A
temporary clock split on 512² gave 0.883 s in the linear solve and 0.293 s in
assembly (25% assembly); on 1024², 2.415 s and 1.091 s (31% assembly).

OpenMP was not adopted because:

- the dominant matvec is already threaded; adding OpenMP would create a second
  thread pool and nested-parallelism risk;
- the limit is memory bandwidth and synchronisation, not a missing compiler
  pragma;
- assembly is mostly serial, but even perfect parallel assembly would only
  remove about 25–31% of the measured time;
- small grids get slower with 8 workers than with 4 (64²: 0.034 s vs 0.028 s),
  so more parallelism is not automatically better.

If this area is revisited, the order is: reduce ``do_jobs``/batching, parallel
assembly, then a single OpenMP path only for the measured serial hotspot.  SSOR
stays sequential.

Parallel CV and bootstrap benchmark
-----------------------------------

On 8 vCPU, 240 random points, a 128×128 grid, four CV folds and eight bootstrap
replicates:

.. list-table::
   :header-rows: 1
   :widths: 24 16 16 16

   * - operation
     - 1 worker
     - 2 workers
     - 4 workers
   * - ``cross_validate``
     - 1.276 s
     - 0.848 s
     - 0.783 s
   * - ``bootstrap_uncertainty``
     - 7.326 s
     - 6.061 s
     - 6.091 s

CV scales because folds are independent solves.  Bootstrap is close to flat:
the C++ call boundary and Python-side state dominate.  ``n_jobs`` is an
API for independent Sessions, not a promise of linear speedup.

Galerkin V-cycle prototype
--------------------------

A standalone geometric V-cycle for the cell-centred 2D Poisson operator uses
bilinear interpolation, a Galerkin coarse operator and red-black Gauss-Seidel.
Residual norms for the unit right-hand side:

.. list-table::
   :header-rows: 1
   :widths: 20 80

   * - grid
     - residual after each of five cycles
   * - 32²
     - 27.51 → 3.03 → 0.278 → 0.0399 → 0.00608
   * - 64²
     - 100.41 → 16.81 → 3.52 → 1.23 → 0.376 → 0.0844

This is a feasibility baseline, not an integrated surfit solver: the CMOFS
matrix is not exposed as a hierarchy, and no speedup against ``cg`` is claimed.
The prototype is ``surfit.poisson_vcycle`` and has a regression test.

Deferred work
-------------

Some proposed extensions are not implemented:

- **OpenMP** — the existing matvec pool already covers the hot loop.  On
  8 vCPU the 512² and 1024² cases reached 2.65× and 2.19×, CPU use was about
  328%, and assembly was 25–31% of the time.
- **Diagonal-preconditioned CG** — available as ``pcg``.  It matches CG
  numerically, but on 512² it took 1.316 s against 0.889 s for ``cg``; CG
  remains the default.
- **3D Voronoi declustering** — ``voronoi_weights`` is 2D because ``z`` is the
  measured value of the surface, not a third spatial coordinate.  True 3D
  samples need a separate helper.
- **Variable grid spacing, spatially varying anisotropy, drainage enforcement,
  C++ contouring, stochastic simulation, lazy Dask, incremental recompute and
  coupled cross-layer solve** — these need a different data model, a separate
  validation set or a different solver contract; none has a benchmark yet.
- **FlatGeobuf** — the Python package has a reader but no writer, so a
  read-only adapter would be asymmetric.
- **GCV** — CMOFS/penalty/multilevel do not expose one linear influence
  matrix.  The holdout L-curve is a heuristic, not GCV.
- **IC(0) preconditioner** — a prototype was removed.  The matrix is
  symmetric (measured asymmetry 0), but IC(0) hit a negative pivot at row 41
  (``a_ii=28``, six lower entries) on the 8×8 completer phase.  A diagonal
  fallback would duplicate ``pcg``; this needs a diagonal shift or reordering
  before another attempt.


Golden Python traces
~~~~~~~~~~~~~~~~~~~~

``src/pysurfit/tests/golden/3.7.2`` contains one generated Python trace per
reference group and a SHA-256 manifest of the files that group produces.  The
traces were generated from the 3.7.2 reference run; ``run_golden.py`` runs them
without ``tclsh`` or SWIG and compares output hashes.  The 35 unit cases are
strict.  The realworld outputs first try a byte-identical hash, then compare a
portable numeric signature: shape, defined count, min, max and mean for
``.dat``/``.grd`` grids, and numeric-only ``.txt`` files.  Grids use
``rtol=1e-3``/``atol=1e-6``; histogram-style numeric text uses
``rtol=5e-3``/``atol=1e-3``.  Six realworld groups are strict;
``example3__group`` keeps a textual ``faults.bln`` file and remains a WARN gate;
``run_all`` is strict.
The large reference directories are not stored in the repository.

Known issues
------------

* **Per-thread library state is not freed at thread exit.** The globals and the
  installed task are thread-local, so every thread that uses a Session gets its
  own library state (the state module-level commands run on).  A worker thread
  that exits leaves that small state behind; a thread pool therefore costs one
  state per thread, not one per task.
* **Module-level commands belong to their thread.** ``surfit.area(...)`` and the
  other module functions use the calling thread's library state, so two threads
  calling them at the same time still share nothing but the process.  Use a
  Session in each thread for parallel work.
* **A task released by another thread loses that thread's globals.** Releasing
  clears the released task out of every thread's active slot, and the next
  Session call in that thread installs its own state; a module-level command
  called before that would still see the freed task's globals.
* **The plugin is linked whole.** ``libsurfit_io`` should be built with hidden
  visibility and export only its public API, instead of relying on the helper
  names not colliding.
* ``surf_plot`` writes PostScript through CreEPS but has no Python binding; the
  viewer covers output.
* **``tol`` is not an error bound.** The CG stops on ``max|alpha·p|``, so at
  ``tol=1e-6`` the result can be off by about 0.7% of the value range; the
  penalty loops (``mean``, ``wmean``, ``ineq``) stop on a change of the norm and
  can leave 14-21% at the same tolerance. Compare solutions by the residual, or
  use a tolerance well below the accuracy that is needed.
* **Slope/curvature conditions trade data fit.** ``slope_max`` and
  ``curvature_max`` are penalty conditions, not projections; they must be added
  before ``completer``.  The mask path is exercised, but the numeric bound test
  uses an area, so review a site-specific mask.
* **PCG is a prototype.** ``set_solver("pcg")`` is diagonal-preconditioned CG;
  it matches CG numerically but was slower on the 512² benchmark.  CG remains
  the default.
* **L-curve is a heuristic.** ``select_parameter_lcurve`` uses one holdout
  split and one extra solve per candidate; it is not GCV.  GCV is not
  implemented because the solver does not expose one linear influence matrix.
* **GeoParquet is optional and exterior-only for polygons.** It needs
  ``pyarrow`` and ``shapely``; MultiPolygon interiors/holes are not preserved.
  FlatGeobuf is not included because the Python package has no writer.
* **Mesh export is visualisation, not CAD.** glTF uses one embedded base64
  buffer, OBJ has object groups, STL takes one layer; no CAD topology, normals
  or material export.  PyVista is optional.

Working on the project
----------------------

The project keeps a catalogue of mistakes and the rules derived from them in
the local project notes, together with the practice that produces it.  Those
notes are not part of the published repository.  Read them before working on a
subsystem they cover, and add to them after any non-trivial failure.

License
-------

surfit is free software under the GNU General Public License, version 2.

The triangulation code is CDT (Constrained Delaunay Triangulation), vendored in
``src/surfit/src/third_party/cdt/`` under the Mozilla Public License 2.0. Its
files keep their MPL notices; unlike Triangle, there is no commercial-use
restriction. The rest of the engine remains GPL-2.
