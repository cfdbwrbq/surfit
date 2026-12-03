Installation
============

Requirements
------------

Building the engine needs:

* CMake 3.10 or newer
* a C++ compiler

That is all. The Tcl front end was removed in 3.8, so neither Tcl development
files nor SWIG are needed; see :doc:`migration`.

These are optional and enable extra features:

* ``zlib`` — zipped SRTM tiles for the ``globe`` module (``dem_load_hgt_zip``;
  without it the command reports "zlib not detected")
* ``libjpeg`` — JPEG grids
* ``netcdf`` — GMT and netCDF grids

Python
------

The package drives the engine and needs numpy.  Building the extension also
needs pybind11, which CMake looks for itself:

.. code-block:: bash

   pip install .

The same command works from a checkout. It builds the engine and the bindings.
The wheel carries every shared library inside the package, so nothing needs to
be on ``LD_LIBRARY_PATH``.

From source
-----------

.. code-block:: bash

   mkdir -p build && cd build
   cmake ../src
   make -j"$(nproc)"
   export LD_LIBRARY_PATH="$PWD/bin:$LD_LIBRARY_PATH"

That produces the engine libraries, the format library
``libsurfit_io_core.so``, the DEM and freeflow libraries ``libglobe_core.so``
and ``libfreeflow_core.so``, and — when pybind11 is available — the Python
extension inside ``bin/surfit/``.

To install into a prefix, ``make install`` puts the shared libraries in ``lib``
(or inside the ``surfit`` package for a wheel). There is no RPATH, so ``lib``
has to be on the loader path; that is why the commands above use
``LD_LIBRARY_PATH``.

Build options
-------------

.. list-table::
   :header-rows: 1
   :widths: 28 12 60

   * - Option
     - Default
     - Meaning
   * - ``SURFIT_BUILD_PYTHON``
     - ``ON``
     - Build the Python extension. Skipped with a message when pybind11 is
       missing; the libraries are still built.
   * - ``SURFIT_PYTHON_WHEEL``
     - ``OFF``
     - Install every shared library inside the ``surfit`` package instead of
       ``lib``. Set by the wheel build.
   * - ``SURFIT_LIBDIR``
     - ``lib``
     - Where the shared libraries are installed. Becomes ``surfit`` for a
       wheel.

For example, a libraries-only build:

.. code-block:: bash

   cmake -DSURFIT_BUILD_PYTHON=OFF ../src

The ``SURFIT_BUILD_TCL`` option no longer exists; see :doc:`migration`.

Documentation
-------------

The documentation is built with Sphinx in both English and Russian:

.. code-block:: bash

   pip install -r docs/requirements.txt
   docs/build.sh

The result is ``docs/_build/html/index.html``, which redirects to the English
tree; the Russian one is one click away through the switcher at the bottom of
every page.
