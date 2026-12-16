# AI-assisted development

This repository contains two kinds of work.

## The original engine

surfit was written by **M. V. Dmitrievsky** and **V. N. Kutrunov** between 2002
and 2015: the C++ engine, the Tcl front end, the file-format plugin and the
original examples. That code is human-authored and remains under its original
copyright and the GNU General Public License, version 2.

## The 2026 port

The Python port — pybind11 bindings, the test harness, the build and packaging
scripts, the Sphinx documentation and the text of this file — was produced with
an **AI coding agent under human direction and review**. The human maintainer
decided the scope, reviewed the changes, ran the tests and is responsible for
the result.

The port is checked against recorded references wherever possible:

- the Python golden traces replay the 3.7.2 outputs and compare hashes, without
  Tcl or SWIG;
- 54 Python examples are run as standalone programs;
- `ci/check.sh` runs the Python suite, the documentation build and the wheel
  checks;
- manylinux wheels are built and uploaded for CPython 3.9–3.13; the install
  smoke test in `ci/check.sh` runs for the local interpreter, not for every
  wheel in the matrix.

The Tcl front end and its examples were removed in 3.8; the 3.7.x line remains
available for anyone who still needs that interface.

These checks reduce the risk of mistakes; they do not eliminate it. AI-assisted
code can still contain errors, and the software is provided under GPL-2
**without warranty**, like the original.

## What this does not mean

- It does not mean the original authors used AI or endorse this port. The
  port is not their work, and they are not responsible for it.
- It does not mean there is no human authorship in the port: the direction,
  review, acceptance and integration are human work. The AI is a tool, not a
  legal author.
- It does not change the licence. The repository is distributed under
  GPL-2.0-only; the vendored CDT triangulation in
  `src/surfit/src/third_party/cdt/` keeps its MPL-2.0 notices and remains
  MPL-2.0 Covered Software. See `THIRD_PARTY_LICENSES.md`; no combined-work
  compatibility conclusion is made here.

## If you find a problem

Open an issue with the version (release tag or commit), the command, the input
and what you expected. That is the fastest way to get it fixed and, if needed,
released.
