# Generated from the 3.7.2 reference run; no original front end is needed.
# The original front end is no longer needed to run this script.
import os
import surfit
os.chdir(os.path.dirname(os.path.abspath(__file__)))

surfit.clear_data()
surfit.set_map_name('map_faults_approx')
surfit.set_solver('cg')
surfit.set_tol(1e-05)
surfit.pnts_read('data/11points.txt', '11points')
surfit.curv_read('data/flt_line1.txt', 'flt_line1')
surfit.curv_read('data/flt_line2.txt', 'flt_line2')
surfit.curv_read('data/flt_line3.txt', 'flt_line3')
surfit.curv_read('data/flt_line4.txt', 'flt_line4')
surfit.grid_get(1, 99, 1, -50, 50, 1)
surfit.fault('flt_line1')
surfit.fault('flt_line2')
surfit.fault('flt_line3')
surfit.fault('flt_line4')
surfit.completer(0.5, 2)
surfit.points_add(1, '11points')
surfit.surfit()
surfit.surf_save('fault_approx.dat', 'map_faults_approx')
