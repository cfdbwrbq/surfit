Tcl removal
===========

Status
------

surfit 3.8 removes the optional Tcl front end.  The 3.7.x line is the last
Tcl-capable line.  This page records what disappears from a source build and how
to move a task to Python.  The Python package, the ``surfit`` CLI and the wheels
are not affected.

What disappears
---------------

- The ``SURFIT_BUILD_TCL`` CMake option.  A source build no longer needs Tcl
  development files or SWIG.
- ``src/tclsurfit`` (the SWIG interface that generated the Tcl commands) and
  ``src/surfit_cmd`` (the Tcl ``surfit`` interpreter).
- ``libtclsurfit``, the Tcl plugin modules for formats, ``globe`` and
  ``freeflow``, and the checked-in ``*_wrap.cxx`` SWIG wrappers.
- The ``.tcl`` examples and the Tcl-only regression tools:
  ``run_tcl_suite.py`` and the parity, name-matching and command checks that
  needed ``tclsh``.
- The Tcl-specific command wrappers and interpreter bindings; internal
  thread-local engine state is no longer exposed as Tcl variables. Settings
  such as ``tol`` are Python arguments or Session attributes.

Moving a script
---------------

A Tcl task becomes a ``surfit.Session``.  Command names mostly carry over, but
some method names differ and results are returned rather than printed as Tcl
lists.  The mapping below is the starting point; :doc:`python` has the full
signatures.

.. list-table::
   :header-rows: 1
   :widths: 38 62

   * - Tcl
     - Python
   * - ``grid_get -12 12 0.2 -12 12 0.2``
     - ``task.grid(-12, 12, 0.2, -12, 12, 0.2)``
   * - ``area_read "data/area1.txt" "area1"``
     - ``task.read_areas("data/area1.txt", "area1")``
   * - ``area 10 "area1"``
     - ``task.area(10, "area1")``
   * - ``completer 1 1.6``
     - ``task.completer(1, 1.6)``
   * - ``surfit``
     - ``task.solve()``
   * - ``surf_save "area.dat" "map_area"``
     - ``task.save("area.dat")``

The same task, end to end:

.. code-block:: python

   import surfit

   task = surfit.Session(map_name="map_area", tol=5.01187e-006)
   task.read_areas("data/area1.txt", "area1")
   task.grid(-12, 12, 0.2, -12, 12, 0.2)
   task.area(10, "area1")
   task.completer(1, 1.6)
   task.solve()
   task.save("area.dat")

What stays
----------

- The Python package and the Python ``surfit`` CLI, including recipes and JSON
  output.
- All data formats and numerical rules.
- The command names inherited from Tcl (``pnts_*``, ``area_*``, ``curv_*``,
  ``dem_*`` and the rest).
- The 3.7.x line, for tasks that still need the Tcl front end.
- The recorded golden traces from 3.7.2, which run without ``tclsh`` or SWIG.
