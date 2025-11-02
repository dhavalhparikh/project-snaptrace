# SnapTrace - Lightweight Profiling for Embedded Systems

SnapTrace is a configurable and customizable profiling tool for embedded systems running RTOS (FreeRTOS, SafeRTOS, or similar) to profile execution time of tasks, ISRs, software components, and other events.

## Key Features

- **Compile-time configuration**: Zero RAM overhead when disabled
- **Post-mortem analysis**: Collect data for 2-5 minutes offline
- **Single-core profiling**: Profile one core at a time efficiently
- **Application-layer instrumentation**: No kernel hooks required
- **Portable**: Abstract away time APIs and transport layer via callbacks
- **Zero-copy buffering**: Ping-pong double buffering prevents data loss
- **Lightweight**: Minimal overhead (< 100 cycles per event)

## Components

### 1. On-Target Library (C)

Lightweight embedded library for event logging with ping-pong buffering.

- **Files**: `snaptrace/snaptrace.h`, `snaptrace/snaptrace.c`
- **Features**:
  - Configurable event types (tasks, ISRs, generic events)
  - Double-buffered event ring buffer
  - User-provided transport callbacks (UART, USB, SPI, etc.)
  - User-provided timestamp callbacks (cycle counter, timer, etc.)
  - Zero overhead when disabled

**See [snaptrace/README.md](snaptrace/README.md) for detailed library documentation.**

### 2. PC Analysis Tool (Python)

Analysis and visualization of profiling data collected on-target.

- **Parser**: Binary event data → structured events
- **Analyzer**: Statistical analysis, event pairing, CPU utilization
- **Visualizer**: Gantt charts, histograms, utilization graphs
- **CLI**: Stats, visualization, and full report generation

**See [snaptrace_analyzer/README.md](snaptrace_analyzer/README.md) for detailed tool documentation.**

### 3. Test Application (C)

POSIX-based simulation that demonstrates the profiling workflow:
- Multiple simulated tasks with varying periods
- Simulated ISRs at different frequencies
- Real profiling data generation
- End-to-end workflow validation

## Quick Start

### 1. Build Test Application

```bash
cd test_app
make
./test_app
```

Output: `profiling_data.bin` (175KB) with 22,000+ events

### 2. Analyze Results

```bash
# Install Python dependencies
pip install -r snaptrace_analyzer/requirements.txt

# Print statistics
python3 snaptrace_analyzer/main.py stats \
    --data test_app/profiling_data.bin \
    --metadata test_app/metadata.json

# Generate visualizations
python3 snaptrace_analyzer/main.py visualize \
    --data test_app/profiling_data.bin \
    --metadata test_app/metadata.json \
    --output test_app/visualizations/

# Generate HTML report
python3 snaptrace_analyzer/main.py analyze \
    --data test_app/profiling_data.bin \
    --metadata test_app/metadata.json \
    --output report.html
```

### 3. View Results

- **statistics.png**: Event counts, durations, totals
- **timeline.png**: Gantt chart of execution
- **cpu_utilization.png**: CPU activity over time
- **distribution.png**: Duration histograms
- **report.html**: Complete HTML report

## Project Structure

```
snaptrace/
├── snaptrace/                          # On-target C library
│   ├── snaptrace.h                    # Public API
│   ├── snaptrace.c                    # Implementation
│   ├── snaptrace_types.h              # Type definitions
│   └── README.md                      # Library documentation
│
├── snaptrace_analyzer/                 # Python analysis tool
│   ├── main.py                        # CLI entry point
│   ├── snaptrace_parser.py            # Binary parser
│   ├── snaptrace_analyzer.py          # Analysis logic
│   ├── snaptrace_visualizer.py        # Visualization
│   ├── requirements.txt               # Dependencies
│   └── README.md                      # Tool documentation
│
├── test_app/                          # POSIX test application
│   ├── main.c                         # Simulation with tasks/ISRs
│   ├── snaptrace_config.h             # Configuration header
│   ├── metadata.json                  # Metadata for analyzer
│   ├── Makefile                       # Build rules
│   └── profiling_data.bin             # Generated profiling data
│
├── examples/                          # Example configurations
│   ├── stm32_example/                 # STM32 example
│   └── posix_example/                 # POSIX example
│
├── PROFILER_DESIGN.md                 # Complete design specification
├── README.md                          # This file
└── .gitignore
```

## Usage Example

### Instrumenting Your Code

```c
#include "snaptrace.h"
#include "snaptrace_config.h"

void sensor_task(void) {
    ST_TASK_START(TASK_SENSOR);

    ST_EVENT_START(EVENT_I2C_READ);
    i2c_read_sensor(&data);
    ST_EVENT_END(EVENT_I2C_READ);

    process_data(&data);

    ST_TASK_END(TASK_SENSOR);
}

void setup_profiling(void) {
    snaptrace_config_t config = {
        .send_data = uart_send_data,
        .get_timestamp = get_cpu_cycles
    };
    snaptrace_init(&config);
    snaptrace_start();
}
```

### Creating Metadata

Create `metadata.json` to provide friendly names for your IDs:

```json
{
    "version": "1.0",
    "cores": {
        "0": {
            "timestamp_frequency_hz": 168000000,
            "timestamp_bits": 32,
            "tasks": {
                "0": "Task_Main",
                "1": "Task_Sensor"
            },
            "isrs": {
                "0": "ISR_Timer"
            },
            "events": {
                "0": "I2C_Read"
            }
        }
    }
}
```

## Architecture Overview

### On-Target: Ping-Pong Buffering

```
Profiling Active
    |
    v
Write to Buffer A  ----buffer full--->  Swap: A<->B, stream A
    |                                         |
    +---- Continue to Buffer B (now active)   |
                                              v
                                    Transport Callback
                                    (Send B to PC)
```

### Analysis Pipeline

```
profiling_data.bin ──> Parser ──> Events list
                                      |
metadata.json ────> Enrichment        |
                        |_____________v
                              Analyzer
                              (pair events,
                               statistics)
                                  |
                        __________|__________
                       /          |          \
                      /           |           \
                   Stats    Visualizations   Report
```

## Design Principles

1. **Zero overhead when disabled**: Macros expand to no-ops
2. **Compile-time configuration**: No runtime overhead
3. **Post-mortem analysis**: Collect offline, analyze offline
4. **Application-layer only**: No kernel modifications
5. **Portable**: Callbacks for time and transport abstraction
6. **Single-core**: Simple design, extensible to multi-core

## Documentation

- **[PROFILER_DESIGN.md](PROFILER_DESIGN.md)**: Complete system design
- **[snaptrace/README.md](snaptrace/README.md)**: Library API and porting guide
- **[snaptrace_analyzer/README.md](snaptrace_analyzer/README.md)**: Analysis tool usage

## Development Status

**Phase 1: Core Implementation - COMPLETE**
- ✅ On-target C library with ping-pong buffering
- ✅ Python analysis and visualization suite
- ✅ POSIX test application for validation
- ✅ Comprehensive documentation
- ✅ End-to-end workflow tested and working

## License

MIT
