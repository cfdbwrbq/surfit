Удаление Tcl
============

Статус
------

surfit 3.8 удаляет опциональный Tcl-фронтенд. Линия 3.7.x — последняя с Tcl.
Эта страница фиксирует, что исчезает из сборки из исходников и как перенести
задачу на Python. Пакет Python, CLI ``surfit`` и колёса это не затрагивает.

Что исчезает
------------

- Опция CMake ``SURFIT_BUILD_TCL``. Сборка из исходников больше не требует
  заголовков Tcl и SWIG.
- ``src/tclsurfit`` (SWIG-интерфейс, который порождал команды Tcl) и
  ``src/surfit_cmd`` (Tcl-интерпретатор ``surfit``).
- ``libtclsurfit``, Tcl-плагины форматов, ``globe`` и ``freeflow``, а также
  закоммиченные SWIG-обёртки ``*_wrap.cxx``.
- Примеры ``.tcl`` и Tcl-инструменты регрессии: ``run_tcl_suite.py`` и проверки
  parity, имён и команд, которым нужен ``tclsh``.
- Tcl-специфичные command wrappers и привязки интерпретатора; внутреннее
  thread-local состояние движка больше не выставлено как переменные Tcl.
  Настройки вроде ``tol`` теперь аргументы Python или атрибуты Session.

Перенос задачи
--------------

Tcl-задача становится ``surfit.Session``. Имена команд в основном сохраняются,
но часть имён методов отличается, а результат возвращается, а не печатается
Tcl-списком. Таблица ниже — отправная точка; полные сигнатуры — в
:doc:`python`.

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

Та же задача целиком:

.. code-block:: python

   import surfit

   task = surfit.Session(map_name="map_area", tol=5.01187e-006)
   task.read_areas("data/area1.txt", "area1")
   task.grid(-12, 12, 0.2, -12, 12, 0.2)
   task.area(10, "area1")
   task.completer(1, 1.6)
   task.solve()
   task.save("area.dat")

Что остаётся
------------

- Пакет Python и Python-CLI ``surfit``, включая рецепты и вывод JSON.
- Все форматы данных и численные правила.
- Имена команд, унаследованные от Tcl (``pnts_*``, ``area_*``, ``curv_*``,
  ``dem_*`` и остальные).
- Линия 3.7.x — для задач, которым всё ещё нужен Tcl-фронтенд.
- Записанные golden-трассы из 3.7.2, которые работают без ``tclsh`` и SWIG.
