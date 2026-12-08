# Changelog

Notable user-facing changes.  Older releases are listed on GitHub.

## Unreleased

- Workbench: camera presets, orthographic/perspective toggle, saved camera
  state, layer controls, X/Y/Z axes, PNG snapshot, dark theme and clipping
  plane.
- Workbench: workflow/inspector layout with a bottom cross-section dock.
- Python: `py.typed`, `surfit.__version__`, PEP 639 licence metadata, and
  incremental mypy/Ruff gates.
- Tests: pytest/JUnit adapter, coverage baseline, realworld smoke runner and
  sanitizer-backed input fuzzing.

## 3.8.1

- Removed the Apache-2.0 `portable_nth_element.hpp`; the triangulation now uses
  `std::nth_element`.
- Added a third-party licence inventory and installed the notices with the
  wheel.
- No numerical API change.

## 3.8.0

- Breaking: removed the optional Tcl front end.  The Python wheel was already
  Tcl-free; source-tree Tcl commands, wrappers, examples and parity tooling were
  removed.
- The supported interface is the Python package/CLI; 3.7.x remains the last
  line with Tcl.
- Added the source-tree SURFIT STUDIO browser workbench.

For earlier releases, see the GitHub releases and tags.
