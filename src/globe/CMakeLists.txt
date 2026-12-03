# The DEM library used by the Python bindings.
#
# libglobe_core speaks to the engine and to the log, and nothing else.

SET( PROJ_NAME libglobe_core )

PROJECT( ${PROJ_NAME} )

FILE(GLOB_RECURSE srcs_cpp src/*.c*)
FILE(GLOB_RECURSE hdrs src/*.h*)

set (INCL_DIRS src
	${CMAKE_BINARY_DIR}
	../sstuff/src
	../surfit/src
)

if (ZLIB_FOUND)
	set(INCL_DIRS ${INCL_DIRS} ${ZLIB_INCLUDE_DIR})
endif(ZLIB_FOUND)

include_directories( ${INCL_DIRS} )

add_library(${PROJ_NAME} SHARED ${srcs_cpp} ${hdrs})

target_link_libraries(${PROJ_NAME} libsstuff libsurfit)

if (ZLIB_FOUND)
	target_link_libraries(${PROJ_NAME} ${ZLIB_LIBRARIES})
endif(ZLIB_FOUND)

set_target_properties( ${PROJ_NAME} PROPERTIES PREFIX "" )

install(TARGETS ${PROJ_NAME} DESTINATION ${SURFIT_LIBDIR})
