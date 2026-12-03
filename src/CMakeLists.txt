cmake_minimum_required(VERSION 3.10)

include(CheckIncludeFile)

project(surfit)

SET(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${PROJECT_BINARY_DIR}/bin)
SET(CMAKE_LIBRARY_OUTPUT_DIRECTORY ${PROJECT_BINARY_DIR}/bin)
SET(CMAKE_MODULE_PATH ${CMAKE_MODULE_PATH} "${CMAKE_SOURCE_DIR}/cmake/")

# ----------------------------------
# what to build
# ----------------------------------
# The Python bindings are the only front end.  A wheel wants only the engine
# and its bindings, with every shared library installed *inside* the package
# so the extension finds it through $ORIGIN.

option(SURFIT_BUILD_PYTHON "Build the Python bindings" ON)
option(SURFIT_PYTHON_WHEEL "Install for a Python wheel, inside the package" OFF)

if (SURFIT_PYTHON_WHEEL)
	set(SURFIT_LIBDIR "surfit")
else()
	set(SURFIT_LIBDIR "lib")
endif()
set(SURFIT_LIBDIR "${SURFIT_LIBDIR}" CACHE STRING
	"Install destination for the shared libraries")

find_package(ZLIB)
find_package(JPEG)
find_package(NetCDF)

# sstuff uses pthreads through the bundled ptypes library.
find_package(Threads REQUIRED)

set(HAVE_THREADS 1)

# ----------------------------------
# projects
# ----------------------------------

#config
set(VERSION "3.8.0")
CHECK_INCLUDE_FILE(string.h  HAVE_STRING_H)
CHECK_INCLUDE_FILE(stdlib.h  HAVE_STDLIB_H)
CHECK_INCLUDE_FILE(unistd.h  HAVE_UNISTD_H)

if (JPEG_FOUND)
	SET(HAVE_LIBJPEG 1)
endif (JPEG_FOUND)

if (NETCDF_FOUND)
	SET(HAVE_NETCDF 1)
endif (NETCDF_FOUND)

if (ZLIB_FOUND)
	SET(HAVE_ZLIB_H 1)
endif (ZLIB_FOUND)


configure_file(config.h.in config.h)


# Libraries
add_subdirectory(sstuff)
add_subdirectory(surfit)
add_subdirectory(surfit_io)

# The DEM and freeflow libraries, linked by the Python bindings.
add_subdirectory(globe)
add_subdirectory(freeflow)

# Python bindings; skipped automatically when pybind11 is unavailable
if (SURFIT_BUILD_PYTHON)
	add_subdirectory(pysurfit)
endif()


# uninstall target
configure_file(
    "${CMAKE_CURRENT_SOURCE_DIR}/cmake_uninstall.cmake.in"
    "${CMAKE_CURRENT_BINARY_DIR}/cmake_uninstall.cmake"
    IMMEDIATE @ONLY)

add_custom_target(uninstall
    COMMAND ${CMAKE_COMMAND} -P ${CMAKE_CURRENT_BINARY_DIR}/cmake_uninstall.cmake)
