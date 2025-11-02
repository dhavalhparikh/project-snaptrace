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

# Generate static PNG visualizations
python3 snaptrace_analyzer/main.py visualize \
    --data test_app/profiling_data.bin \
    --metadata test_app/metadata.json \
    --output test_app/visualizations/

# Generate interactive Plotly dashboard
python3 snaptrace_analyzer/main.py interactive \
    --data test_app/profiling_data.bin \
    --metadata test_app/metadata.json \
    --output test_app/interactive_charts/

# Generate comprehensive HTML report
python3 snaptrace_analyzer/main.py analyze \
    --data test_app/profiling_data.bin \
    --metadata test_app/metadata.json \
    --output report.html
```

### 3. View Results

**Static Visualizations (PNG):**
- **statistics.png**: Event counts, durations, totals
- **timeline.png**: Gantt chart of execution
- **cpu_utilization.png**: CPU activity over time
- **distribution.png**: Duration histograms

**Interactive Visualizations (HTML):**
- **dashboard.html**: Main dashboard with links to all charts
- **interactive_timeline.html**: Zoomable/pannable Gantt chart
- **interactive_statistics.html**: Synchronized 4-panel dashboard
- **interactive_cpu_utilization.html**: Time-series with range slider
- **interactive_distribution.html**: Histogram toggle and zoom
- **report.html**: Comprehensive HTML report with embedded stats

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
│   ├── README.md                      # Examples documentation
│   ├── stm32_example/                 # STM32 FreeRTOS example
│   │   ├── snaptrace_config.h        # Configuration for STM32F4
│   │   └── metadata.json             # Metadata mapping
│   └── posix_example/                 # POSIX multi-threaded example
│       ├── snaptrace_config.h        # Configuration for Linux
│       └── metadata.json             # Metadata mapping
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

## Interactive Visualizations

SnapTrace includes **interactive Plotly-based visualizations** with rich features:

### Interactive Dashboard Features

- **🔍 Zoom**: Drag to create zoom box, scroll wheel, or box select
- **✋ Pan**: Shift+drag to pan across data
- **👁️ Toggle Series**: Click legend items to show/hide events
- **⟲ Reset**: Double-click to reset zoom and pan
- **💾 Download**: Camera icon to save individual charts as PNG
- **📊 Hover**: Move mouse for detailed values and statistics

### Interactive Chart Types

1. **Interactive Timeline (Gantt Chart)**
   - Zoomable event timeline
   - Hover for event details (duration, ID, name)
   - Zoom into specific time ranges
   - Color-coded by event type

2. **Statistics Dashboard (4-panel)**
   - Event counts
   - Average durations
   - Min/max duration ranges
   - Total execution time
   - All synchronized - zoom one, affects all

3. **CPU Utilization Graph**
   - Time-series plot with range slider
   - Select specific time windows
   - Visualize system load patterns

4. **Duration Distribution Histograms**
   - Toggle individual event distributions
   - Identify outliers and jitter
   - Compare event duration patterns

### Usage

```bash
# Generate interactive HTML dashboard
python3 snaptrace_analyzer/main.py interactive \
    --data profiling_data.bin \
    --metadata metadata.json \
    --output ./charts/

# Open dashboard.html in web browser
open ./charts/dashboard.html
```

All interactive charts support standard Plotly controls:
- Box select, lasso select, zoom, pan, reset
- Hover tooltips with full event details
- Legend toggling and double-click isolation
- Camera button for PNG export

## Design Principles

1. **Zero overhead when disabled**: Macros expand to no-ops
2. **Compile-time configuration**: No runtime overhead
3. **Post-mortem analysis**: Collect offline, analyze offline
4. **Application-layer only**: No kernel modifications
5. **Portable**: Callbacks for time and transport abstraction
6. **Single-core**: Simple design, extensible to multi-core

## Examples & Porting

The `examples/` directory contains ready-to-use configurations for different platforms:

- **[examples/stm32_example/](examples/stm32_example/)**: STM32F4 with FreeRTOS
  - DWT cycle counter for timestamps
  - 8 ISR events, 7 tasks, 10 events
  - Perfect for embedded systems

- **[examples/posix_example/](examples/posix_example/)**: Linux/POSIX applications
  - POSIX clock_gettime for timestamps
  - 6 tasks, 3 signals, 7 events
  - Great for multi-threaded profiling

See [examples/README.md](examples/README.md) for detailed porting guide and usage instructions.

## Documentation

- **[PROFILER_DESIGN.md](PROFILER_DESIGN.md)**: Complete system design
- **[examples/README.md](examples/README.md)**: Porting guide and examples
- **[snaptrace/README.md](snaptrace/README.md)**: Library API and porting guide
- **[snaptrace_analyzer/README.md](snaptrace_analyzer/README.md)**: Analysis tool usage

## Development Status

**Phase 1: Core Implementation - COMPLETE**
- ✅ On-target C library with ping-pong buffering
- ✅ Static PNG visualizations (matplotlib)
- ✅ Interactive HTML dashboard (Plotly)
- ✅ POSIX test application for validation
- ✅ Platform examples (STM32, POSIX)
- ✅ Comprehensive documentation
- ✅ End-to-end workflow tested and working

**Phase 2: Enhanced Analysis - IN PROGRESS**
- ✅ Interactive zoom/pan/reset on all charts
- ✅ Time-slice based analysis with range slider
- ✅ Interactive timeline with event filtering
- 🔄 Priority inversion detection (planned)
- 🔄 Event correlation analysis (planned)
- 🔄 Multi-core support (planned)

## License

MIT
