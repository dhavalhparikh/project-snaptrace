cmake_minimum_required(VERSION 3.10)
project(snaptrace C)

# Set C standard to C99
set(CMAKE_C_STANDARD 99)
set(CMAKE_C_STANDARD_REQUIRED ON)

# Set output directory (binaries go directly to binary dir)
# When using "cmake -B build", this puts them in build/
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR})
set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR})

# Compiler flags
set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -Wall -Wextra -O2")
set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -D_POSIX_C_SOURCE=200809L")

# Position-independent code for shared libraries
set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -fPIC")

# Source files
set(SNAPTRACE_SOURCES snaptrace.c)
set(SNAPTRACE_HEADERS snaptrace.h snaptrace_types.h)

# Static library
add_library(snaptrace STATIC ${SNAPTRACE_SOURCES})
target_include_directories(snaptrace PUBLIC
    $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}>
    $<INSTALL_INTERFACE:include>
)

# Shared library (optional)
add_library(snaptrace_shared SHARED ${SNAPTRACE_SOURCES})
set_target_properties(snaptrace_shared PROPERTIES OUTPUT_NAME snaptrace)
target_include_directories(snaptrace_shared PUBLIC
    $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}>
    $<INSTALL_INTERFACE:include>
)

# Installation
install(TARGETS snaptrace snaptrace_shared
    LIBRARY DESTINATION lib
    ARCHIVE DESTINATION lib
)

install(FILES ${SNAPTRACE_HEADERS}
    DESTINATION include
)
