cmake_minimum_required(VERSION 3.10)
project(snaptrace_test C)

# Set C standard to C99
set(CMAKE_C_STANDARD 99)
set(CMAKE_C_STANDARD_REQUIRED ON)

# Find pthreads
find_package(Threads REQUIRED)

# Compiler flags
set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -Wall -Wextra -O2 -pthread")
set(CMAKE_C_FLAGS "${CMAKE_C_FLAGS} -D_POSIX_C_SOURCE=200809L")

# SnapTrace configuration flags
add_compile_definitions(
    SNAPTRACE_ENABLED
    SNAPTRACE_CORE_ID=0
    SNAPTRACE_RING_BUFFER_SIZE=16384
)

# Include directories
include_directories(${CMAKE_SOURCE_DIR})
include_directories(${CMAKE_SOURCE_DIR}/../snaptrace)

# Source files
set(SRCS
    main.c
    ${CMAKE_SOURCE_DIR}/../snaptrace/snaptrace.c
)

# Create executable
add_executable(test_app ${SRCS})

# Link libraries
target_link_libraries(test_app PRIVATE Threads::Threads m)

# Set output directory
set_target_properties(test_app PROPERTIES
    RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/build
)
