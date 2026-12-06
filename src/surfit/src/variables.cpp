
/*------------------------------------------------------------------------------
 *	$Id$
 *
 *	Copyright (c) 2002-2006 by M. V. Dmitrievsky and V. N. Kutrunov
 *	See COPYING file for copying and redistribution conditions.
 *
 *	This program is free software; you can redistribute it and/or modify
 *	it under the terms of the GNU General Public License as published by
 *	the Free Software Foundation; version 2 of the License.
 *
 *	This program is distributed in the hope that it will be useful,
 *	but WITHOUT ANY WARRANTY; without even the implied warranty of
 *	MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *	GNU General Public License for more details.
 *
 *	Contact info: surfit.sourceforge.net
 *----------------------------------------------------------------------------*/

#include "surfit_ie.h"

#include "interp.h"
#include "fileio.h"
#include "datafile.h"

#include "variables.h"
#include "variables_commands.h"
#include "variables_internal.h"
#include "license.h"
#include "threads.h"
#include "other_commands.h"

#include "rnd.h"
#include "data_manager.h"

#include "solvers.h"

#include "free_elements.h"
#include "surfit_data.h"
#include "functional.h"

#include <vector>
#include <float.h>

#ifdef WIN32
#include "windows.h"
#else
#include <unistd.h>
#endif

namespace surfit {

thread_local float tol = float(1e-5);
thread_local char * solver_name = NULL;
thread_local bool write_mat = false;
thread_local bool stop_execution = false;

thread_local int reproject_faults = 1;
thread_local int reproject_undef_areas = 0;
thread_local int process_isolated_areas = 1;

thread_local size_t penalty_max_iter = 99;
thread_local REAL penalty_weight = 1; //0.0001;
thread_local REAL penalty_weight_mult = 10;

thread_local REAL sor_omega = REAL(0.6);
thread_local REAL ssor_omega = REAL(0.6);

thread_local REAL undef_value = FLT_MAX;

thread_local data_manager *  surfit_data_manager = NULL;
thread_local std::vector<functional *> * functionals = NULL;

thread_local size_t penalty_iter_counter = 0;

thread_local char * map_name = NULL;

/*! \struct garbage
    \brief struct for init and deletion of different pointers (\ref user)
*/
struct garbage : public binman {
	//! init different pointers
	garbage() {
		surfit_init_all();		
	};
	
	//! removes different pointers (\ref user)
	virtual ~garbage() {
		delete surfit_data_manager;
		surfit_data_manager = NULL;
		if (functionals) {
			release_elements(functionals->begin(), functionals->end());
			delete functionals;
			functionals = NULL;
		}
		free(map_name);
		free(solver_name);
	};
};

garbage garb;

void surfit_init_all() {

	functionals = new std::vector<functional *>;

	randomize();
	reproject_faults = 1;
	reproject_undef_areas = 0;
	process_isolated_areas = 1;
	tol = float(1e-5);
	undef_value = FLT_MAX;
	write_mat = false;

	sor_omega = REAL(1.6);
	ssor_omega = REAL(1.6);

	surfit_data_manager = new data_manager;
	add_manager(new surfit_manager);

#ifdef HAVE_THREADS
#ifdef WIN32
	SYSTEM_INFO info;
	GetSystemInfo(&info);
	size_t cpu = info.dwNumberOfProcessors;
#else
#ifdef _SC_NPROCESSORS_ONLN
	cpu = sysconf(_SC_NPROCESSORS_ONLN);
#else
	cpu = 1;
#endif
	if (cpu < 1)
		cpu = 1;
#endif
	sstuff_init_threads(cpu);
#endif

};

void init_threads(int cnt) {
#ifdef HAVE_THREADS
	sstuff_init_threads(cnt);
#endif
};

int get_threads() {
#ifdef HAVE_THREADS
	return sstuff_get_threads();
#else
	return 1;
#endif

};

void surfit_init_variables() {

	print_license();
	log_open();

};


void set_tol(float val) {
	tol = val;
};

float get_tol() {
	return tol;
};

void functionals_push_back(functional * f) {
	f->set_pos(functionals->size());
	functionals->push_back(f);
};

functional * get_modifiable_functional() {
	if (functionals->size() == 0) {
		writelog(LOG_ERROR,"No gridding rule to modify!");
		return NULL;
	}
	functional * srf = *(functionals->end()-1);

	if ((srf->getType() & F_USUAL) != 0)
		return srf;

	writelog(LOG_ERROR,"\"%s\" is not modifiable rule!", srf->getName());
	return NULL;
	
};

const char * datafile_mode()
{
	if (datafile_modE == 1)
		return "datafile_new";
	if (datafile_modE == 0)
		return "datafile_append";
	return NULL;
};

const char * datafile_new()
{
	datafile_modE = 1;
	return datafile_mode();
};

const char * datafile_append()
{
	datafile_modE = 0;
	return datafile_mode();
};

}; // namespace surfit;


