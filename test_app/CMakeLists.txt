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

# Custom targets for convenience
# Run the profiler
add_custom_target(run
    COMMAND ${CMAKE_BINARY_DIR}/test_app
    DEPENDS test_app
    WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
    COMMENT "Running profiler..."
)

# Generate static visualizations (requires profiling_data.bin)
add_custom_target(visualize
    COMMAND mkdir -p visualizations
    COMMAND python3 ../snaptrace_analyzer/main.py visualize -d profiling_data.bin -m metadata.json -o visualizations
    WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
    COMMENT "Generating static visualizations..."
)

# Generate interactive visualizations (requires profiling_data.bin)
add_custom_target(interactive
    COMMAND mkdir -p interactive_charts
    COMMAND python3 ../snaptrace_analyzer/main.py interactive -d profiling_data.bin -m metadata.json -o interactive_charts
    WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
    COMMENT "Generating interactive visualizations..."
)

# Print statistical analysis (requires profiling_data.bin)
add_custom_target(analyze
    COMMAND python3 ../snaptrace_analyzer/main.py analyze -d profiling_data.bin -m metadata.json
    WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
    COMMENT "Running statistical analysis..."
)

# Profile and visualize (one-shot)
add_custom_target(profile-and-visualize
    COMMAND ${CMAKE_BINARY_DIR}/test_app && mkdir -p visualizations && python3 ../snaptrace_analyzer/main.py visualize -d profiling_data.bin -m metadata.json -o visualizations && mkdir -p interactive_charts && python3 ../snaptrace_analyzer/main.py interactive -d profiling_data.bin -m metadata.json -o interactive_charts
    DEPENDS test_app
    WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
    COMMENT "Profiling and generating visualizations..."
)
