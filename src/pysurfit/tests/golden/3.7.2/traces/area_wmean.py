# Generated from the 3.7.2 reference run; no original front end is needed.
# The original front end is no longer needed to run this script.
import os
import surfit
os.chdir(os.path.dirname(os.path.abspath(__file__)))

surfit.clear_data()
surfit.set_map_name('map_area_wmean')
surfit.set_solver('cg')
surfit.set_tol(1e-06)
surfit.area_read('data/area1.txt', 'area1')
surfit.area_read('data/area2.txt', 'area2')
surfit.area_read('data/area3.txt', 'area3')
surfit.area_read('data/area4.txt', 'area4')
surfit.area_read('data/area5.txt', 'area5')
surfit.area_read('data/area6.txt', 'area6')
surfit.surf_load('data/func.func', 'test_func')
surfit.grid_get(-12, 12, 0.1, -12, 12, 0.1)
surfit.area(10, 'area1')
surfit.area(30, 'area3')
surfit.area('undef', 'area5')
surfit.area_wmean(30, 'area6', 'test_func')
surfit.completer(1, 1.6)
surfit.area_add(20, 0.07, 'area2')
surfit.area_add(40, 0.07, 'area4')
surfit.surfit()
surfit.surf_save('area_wmean.dat', 'map_area_wmean')
