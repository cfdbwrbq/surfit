# The format library used by the Python bindings.
#
# libsurfit_io_core contains the file-format code and links the engine.

SET( PROJ_NAME libsurfit_io_core )

PROJECT( ${PROJ_NAME} )

FILE(GLOB_RECURSE srcs_cpp src/*.c*)
FILE(GLOB_RECURSE hdrs src/*.h*)

#
# includes
#
set (INCL_DIRS 	src
		${CMAKE_BINARY_DIR}
		../sstuff/src
		../surfit/src
)

if (JPEG_FOUND)
	set(INCL_DIRS ${INCL_DIRS} ${JPEG_INCLUDE_DIR})
endif(JPEG_FOUND)

if (NETCDF_FOUND)
	set(INCL_DIRS ${INCL_DIRS} ${NETCDF_INCLUDES})
endif(NETCDF_FOUND)


include_directories( ${INCL_DIRS} )

#
# shared libs
#

add_library(${PROJ_NAME} SHARED ${srcs_cpp} ${hdrs})

set(LINK_LIBS ${PROJ_NAME} libsstuff libsurfit)

if (JPEG_FOUND)
	set(LINK_LIBS ${LINK_LIBS} ${JPEG_LIBRARY})
endif()

if (NETCDF_FOUND)
	set(LINK_LIBS ${LINK_LIBS} ${NETCDF_LIBRARIES})
endif()

target_link_libraries(${LINK_LIBS})

set_target_properties( ${PROJ_NAME} PROPERTIES PREFIX "" )

#
# install
#

install(TARGETS ${PROJ_NAME} DESTINATION ${SURFIT_LIBDIR})
