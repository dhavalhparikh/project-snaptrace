# SnapTrace - Design Document

**Tagline:** Lightweight profiling for embedded systems

## Overview

**SnapTrace** is a configurable and customizable profiling tool for embedded systems running RTOS (FreeRTOS, SafeRTOS, or similar) to profile execution time of tasks, ISRs, software components, and other events.

**Components:**
1. **On-target library** (C): Profiles and streams data
2. **PC analysis tool** (Python): Analyzes and visualizes profiling data

## Core Requirements

### Design Principles
- **Compile-time configuration**: No runtime enable/disable (zero RAM overhead when disabled)
- **Post-mortem analysis**: Collect data for 2-5 minutes, then analyze offline (no live streaming)
- **Single-core profiling**: Profile one core at a time
- **Application-layer only**: No kernel hooks; user instruments their own tasks/ISRs
- **Portable**: Abstract away time APIs and transport layer

## On-Target Library Architecture

### 1. Abstraction Layers

User provides implementations via function pointers:

```c
typedef void (*snaptrace_transport_fn)(const uint8_t* data, size_t len);
typedef uint64_t (*snaptrace_timestamp_fn)(void);

typedef struct {
    snaptrace_transport_fn send_data;      // UART, USB, SPI, Ethernet, etc.
    snaptrace_timestamp_fn get_timestamp;  // Cycle counter, timer, etc.
} snaptrace_config_t;
```

**Timestamp Requirements:**
- Must be monotonic (never goes backwards)
- Should be fast (< 10 cycles overhead)
- User chooses: 32-bit or 64-bit via config

**32-bit Limitation:** At high frequencies (e.g., 168MHz), overflow occurs in ~25 seconds. This is acceptable for initial use case.

### 2. Configuration Structure

User creates `snaptrace_config.h` with separate enums for each category:

```c
// snaptrace_config.h - User configuration

// Core identification
#define SNAPTRACE_CORE_ID                0

// Buffer configuration
#define SNAPTRACE_RING_BUFFER_SIZE       (16 * 1024)  // 16KB per buffer
#define SNAPTRACE_TIMESTAMP_BITS         32           // or 64
#define SNAPTRACE_TIMESTAMP_FREQ_HZ      168000000UL

// Enable profiling
#define SNAPTRACE_ENABLED

// Task IDs
typedef enum {
    TASK_MAIN       = 0,
    TASK_SENSOR     = 1,
    TASK_CONTROL    = 2,
    TASK_COMMS      = 3,
} snaptrace_task_id_t;

// ISR IDs
typedef enum {
    ISR_TIMER1      = 0,
    ISR_UART_RX     = 1,
    ISR_ADC         = 2,
} snaptrace_isr_id_t;

// Event IDs (generic profiling points)
typedef enum {
    EVENT_SPI_TRANSFER  = 0,
    EVENT_I2C_READ      = 1,
    EVENT_CALCULATION   = 2,
} snaptrace_event_id_t;
```

**Benefits of Separate Enums:**
- Clear intent (task vs ISR vs event)
- Type safety
- IDs start from 0 in each category (simpler management)
- Less error-prone

### 3. Binary Event Format

```c
typedef enum {
    ST_TYPE_TASK_START  = 0,
    ST_TYPE_TASK_END    = 1,
    ST_TYPE_ISR_ENTRY   = 2,
    ST_TYPE_ISR_EXIT    = 3,
    ST_TYPE_EVENT_START = 4,
    ST_TYPE_EVENT_END   = 5,
} snaptrace_type_t;

typedef struct __attribute__((packed)) {
    uint32_t timestamp;      // or uint64_t based on config
    uint16_t id;             // Task/ISR/Event ID
    uint8_t  type;           // snaptrace_type_t
    uint8_t  core_id;        // Which core (compile-time constant)
} snaptrace_event_t;
```

**Size:** 8 bytes (32-bit timestamp) or 12 bytes (64-bit timestamp)

### 4. Ping-Pong Buffering Strategy

To prevent data loss during streaming:

```c
typedef struct {
    snaptrace_event_t buffer_a[SNAPTRACE_RING_BUFFER_SIZE];
    snaptrace_event_t buffer_b[SNAPTRACE_RING_BUFFER_SIZE];
    
    snaptrace_event_t* active_buffer;   // Currently writing
    snaptrace_event_t* stream_buffer;   // Ready to stream
    
    uint32_t active_index;
    bool stream_ready;
} snaptrace_state_t;
```

**Flow:**
1. Write events to `active_buffer`
2. When `active_buffer` is full:
   - Swap buffers: `active_buffer ↔ stream_buffer`
   - Set `stream_ready = true`
   - Call user's transport callback with `stream_buffer`
3. While streaming, new events continue into new `active_buffer`

**Trade-off:** 2x memory usage, but eliminates data loss

### 5. Public API

```c
// Initialize SnapTrace (called once at startup)
void snaptrace_init(const snaptrace_config_t* config);

// Control functions
void snaptrace_start(void);   // Begin logging events
void snaptrace_stop(void);    // Stop logging
void snaptrace_flush(void);   // Force stream current buffer
void snaptrace_reset(void);   // Clear all buffers

// Status queries
bool snaptrace_is_running(void);
uint32_t snaptrace_get_event_count(void);

// Logging functions (called via macros)
void snaptrace_log_task_start(uint16_t task_id);
void snaptrace_log_task_end(uint16_t task_id);
void snaptrace_log_isr_entry(uint16_t isr_id);
void snaptrace_log_isr_exit(uint16_t isr_id);
void snaptrace_log_event_start(uint16_t event_id);
void snaptrace_log_event_end(uint16_t event_id);
```

### 6. User-Facing Macros

```c
#ifdef SNAPTRACE_ENABLED
    #define ST_TASK_START(id)  snaptrace_log_task_start(id)
    #define ST_TASK_END(id)    snaptrace_log_task_end(id)
    #define ST_ISR_ENTRY(id)   snaptrace_log_isr_entry(id)
    #define ST_ISR_EXIT(id)    snaptrace_log_isr_exit(id)
    #define ST_EVENT_START(id) snaptrace_log_event_start(id)
    #define ST_EVENT_END(id)   snaptrace_log_event_end(id)
#else
    #define ST_TASK_START(id)  ((void)0)
    #define ST_TASK_END(id)    ((void)0)
    #define ST_ISR_ENTRY(id)   ((void)0)
    #define ST_ISR_EXIT(id)    ((void)0)
    #define ST_EVENT_START(id) ((void)0)
    #define ST_EVENT_END(id)   ((void)0)
#endif
```

### 7. Usage Example

```c
// Application code
void sensor_task(void *params) {
    while (1) {
        ST_TASK_START(TASK_SENSOR);
        
        // Read sensor
        ST_EVENT_START(EVENT_I2C_READ);
        i2c_read_sensor(&data);
        ST_EVENT_END(EVENT_I2C_READ);
        
        // Process data
        process_sensor_data(&data);
        
        ST_TASK_END(TASK_SENSOR);
        vTaskDelay(pdMS_TO_TICKS(100));
    }
}

void timer_isr(void) {
    ST_ISR_ENTRY(ISR_TIMER1);
    
    // ISR work
    TIM1->SR &= ~TIM_SR_UIF;
    
    ST_ISR_EXIT(ISR_TIMER1);
}

int main(void) {
    // Setup SnapTrace
    snaptrace_config_t config = {
        .send_data = uart_send_data,
        .get_timestamp = get_cpu_cycles
    };
    snaptrace_init(&config);
    
    // ... create tasks, enable interrupts ...
    
    // Start profiling
    snaptrace_start();
    
    // Run for 30 seconds
    vTaskDelay(pdMS_TO_TICKS(30000));
    
    // Stop and flush
    snaptrace_stop();
    snaptrace_flush();
}
```

## PC Analysis Tool

### 1. Metadata Format

User creates `metadata.json` alongside `snaptrace_config.h`:

```json
{
    "version": "1.0",
    "cores": {
        "0": {
            "timestamp_frequency_hz": 168000000,
            "timestamp_bits": 32,
            "tasks": {
                "0": "Task_Main",
                "1": "Task_Sensor",
                "2": "Task_Control",
                "3": "Task_Comms"
            },
            "isrs": {
                "0": "ISR_Timer1",
                "1": "ISR_UART_RX",
                "2": "ISR_ADC"
            },
            "events": {
                "0": "SPI_Transfer",
                "1": "I2C_Read",
                "2": "Calculation"
            }
        }
    }
}
```

**Note:** JSON structure mirrors C header structure exactly.

**Future Enhancement:** Python script to parse `snaptrace_config.h` and auto-generate JSON.

### 2. Features (Phased Approach)

**Phase 1 (MVP):**
- Parse binary profiling data
- Load and validate metadata
- Timeline visualization (Gantt chart showing task/ISR execution)
- Basic statistics per event ID:
  - Count
  - Min/Max/Average duration
  - Total time
- Simple filtering by event ID or type
- Export to CSV

**Phase 2 (Enhanced Analysis):**
- Histogram of execution times
- CPU utilization graph over time
- Per-task/ISR statistics table
- Anomaly detection (outliers beyond N standard deviations)
- Interactive zoom/pan on timeline

**Phase 3 (Advanced):**
- Priority inversion detection (requires task priority metadata)
- Event correlation analysis
- Jitter analysis
- Compare multiple profiling runs

### 3. Analysis Techniques

**Simple Pattern Matching (Phase 1):**

- **Long-running ISRs:** Find `ISR_ENTRY → ISR_EXIT` pairs, flag if duration > threshold
- **CPU Utilization:** Sum active time per time slice, divide by slice duration
- **Per-task statistics:** Find matching `START → END` pairs, compute statistics

**Advanced (Phase 2+):**
- Requires more context and heuristics
- Build incrementally based on actual use cases

### 4. Python Tool Structure

```
snaptrace_analyzer/
├── snaptrace_parser.py      # Binary data parser
├── snaptrace_analyzer.py    # Analysis logic
├── snaptrace_visualizer.py  # Plotting and visualization
├── requirements.txt         # pandas, matplotlib, numpy
└── main.py                  # CLI entry point
```

**Usage:**
```bash
snaptrace analyze --data profiling_data.bin --metadata metadata.json --output report.html
```

## Event Pairing Strategy

**On-Target:** Keep simple, no pairing logic (reduces overhead)

**PC Tool Responsibility:**
- Match `START → END` pairs
- Detect mismatched pairs
- Handle nested events
- Report errors to user

**User Responsibility:** Correctly instrument code with matching start/end calls.

## Test Application

### Purpose
Validate the profiling library with a realistic embedded simulation.

### Design

**Simulated Tasks:**
Use timers/delays to simulate work of varying durations:

```c
// Task 1: Fast periodic (10ms period, 2ms work)
void fast_task(void *params) {
    while (1) {
        ST_TASK_START(TASK_FAST);
        simulate_work_us(2000);  // Busy loop for 2ms
        ST_TASK_END(TASK_FAST);
        vTaskDelay(pdMS_TO_TICKS(10));
    }
}

// Task 2: Medium periodic (50ms period, 5ms work)
void medium_task(void *params) {
    while (1) {
        ST_TASK_START(TASK_MEDIUM);
        
        ST_EVENT_START(EVENT_SPI_TRANSFER);
        simulate_work_us(1500);
        ST_EVENT_END(EVENT_SPI_TRANSFER);
        
        simulate_work_us(3500);
        
        ST_TASK_END(TASK_MEDIUM);
        vTaskDelay(pdMS_TO_TICKS(50));
    }
}

// Task 3: Slow periodic (200ms period, 20ms work)
void slow_task(void *params) {
    while (1) {
        ST_TASK_START(TASK_SLOW);
        simulate_work_us(20000);
        ST_TASK_END(TASK_SLOW);
        vTaskDelay(pdMS_TO_TICKS(200));
    }
}

// Task 4: Variable duration (random work 1-10ms)
void variable_task(void *params) {
    while (1) {
        ST_TASK_START(TASK_VARIABLE);
        uint32_t duration = (rand() % 9000) + 1000;  // 1-10ms
        simulate_work_us(duration);
        ST_TASK_END(TASK_VARIABLE);
        vTaskDelay(pdMS_TO_TICKS(100));
    }
}
```

**Simulated ISRs:**
Use hardware timer interrupts with varying rates:

```c
// Timer ISR 1: High frequency (1kHz), short duration (50µs)
void TIM2_IRQHandler(void) {
    ST_ISR_ENTRY(ISR_TIMER_FAST);
    simulate_work_us(50);
    TIM2->SR &= ~TIM_SR_UIF;  // Clear flag
    ST_ISR_EXIT(ISR_TIMER_FAST);
}

// Timer ISR 2: Medium frequency (100Hz), medium duration (200µs)
void TIM3_IRQHandler(void) {
    ST_ISR_ENTRY(ISR_TIMER_MEDIUM);
    simulate_work_us(200);
    TIM3->SR &= ~TIM_SR_UIF;
    ST_ISR_EXIT(ISR_TIMER_MEDIUM);
}

// Timer ISR 3: Low frequency (10Hz), longer duration (500µs)
void TIM4_IRQHandler(void) {
    ST_ISR_ENTRY(ISR_TIMER_SLOW);
    simulate_work_us(500);
    TIM4->SR &= ~TIM_SR_UIF;
    ST_ISR_EXIT(ISR_TIMER_SLOW);
}
```

**Work Simulation:**
```c
// Busy-wait for specified microseconds
static void simulate_work_us(uint32_t us) {
    uint32_t cycles = us * (SystemCoreClock / 1000000);
    uint32_t start = DWT->CYCCNT;
    while ((DWT->CYCCNT - start) < cycles) {
        __NOP();
    }
}
```

**Data Collection:**
```c
// Write to file or buffer
static uint8_t profiling_buffer[64 * 1024];  // 64KB collection buffer
static uint32_t buffer_index = 0;

void uart_send_data(const uint8_t* data, size_t len) {
    // Option 1: Write to file via semihosting/debug interface
    // Option 2: Buffer in RAM and dump via debugger after test
    // Option 3: Stream to PC via UART
    
    memcpy(&profiling_buffer[buffer_index], data, len);
    buffer_index += len;
}

void dump_profiling_data_to_file(void) {
    FILE* fp = fopen("profiling_data.bin", "wb");
    fwrite(profiling_buffer, 1, buffer_index, fp);
    fclose(fp);
}
```

**Test Scenarios:**

1. **Baseline:** All tasks running normally
2. **ISR Load:** Increase ISR frequency to stress system
3. **Task Overrun:** Make one task take longer than its period
4. **Nested Events:** Tasks calling multiple profiled functions
5. **Long Duration:** Run for 25+ seconds to test timestamp wraparound (32-bit)

**Expected Outputs:**
- Binary profiling data file (~100KB - 1MB depending on duration)
- Corresponding metadata.json
- PC tool generates timeline, statistics, and graphs

### Platform Options

**Option 1: Native Linux/POSIX Simulation**
- Use pthread for tasks
- Use timer_create() for ISRs
- Easiest to develop and test
- Output directly to file

**Option 2: QEMU ARM Simulation**
- Run actual FreeRTOS
- More realistic timing
- Can test on different architectures

**Option 3: Real Hardware (STM32, etc.)**
- Most realistic
- Requires hardware setup
- Use semihosting or UART for data output

**Recommendation:** Start with **Option 1** for rapid development, then validate on **Option 3**.

## Directory Structure

```
snaptrace/
├── snaptrace/                 # On-target library
│   ├── snaptrace.h
│   ├── snaptrace.c
│   ├── snaptrace_types.h
│   └── README.md
├── snaptrace_analyzer/        # PC analysis tool
│   ├── snaptrace_parser.py
│   ├── snaptrace_analyzer.py
│   ├── snaptrace_visualizer.py
│   ├── main.py
│   ├── requirements.txt
│   └── README.md
├── examples/                  # Example configurations
│   ├── stm32_example/
│   │   ├── snaptrace_config.h
│   │   └── metadata.json
│   └── posix_example/
│       ├── snaptrace_config.h
│       └── metadata.json
├── test_app/                  # Test application
│   ├── main.c
│   ├── snaptrace_config.h
│   ├── metadata.json
│   └── Makefile
├── docs/
│   └── SNAPTRACE_DESIGN.md    # This document
└── README.md
```

## Trade-offs Summary

| Aspect | Decision | Trade-off |
|--------|----------|-----------|
| Runtime config | Compile-time only | Zero overhead when disabled, requires recompile to change |
| Timestamp | 32-bit or 64-bit | 32-bit: 25s limit but smaller events; 64-bit: no limit but larger |
| Buffering | Ping-pong (double) | 2x memory but no data loss |
| Event pairing | PC tool only | Simpler on-target, errors detected offline |
| Metadata | Manual JSON | Flexible but manual maintenance (auto-gen later) |
| Streaming | Auto on threshold | Transparent to user, may block if transport slow |
| Core ID | Compile-time constant | Simple for single-core, easy to extend later |

## Next Steps

### Phase 1: Core Implementation
1. **On-target library:**
   - Implement snaptrace.c with ping-pong buffering
   - Create snaptrace.h public API
   - Write example snaptrace_config.h
   
2. **Test application:**
   - Create POSIX-based simulation with multiple tasks
   - Implement simulated ISRs using timers
   - Generate sample profiling data
   
3. **PC analysis tool (MVP):**
   - Binary parser for snaptrace_event_t
   - Load and validate metadata.json
   - Basic timeline visualization (Gantt chart)
   - Statistics computation (min/max/avg per event)

### Phase 2: Validation & Enhancement
1. Test on real embedded hardware (STM32, ESP32, etc.)
2. Add histogram and CPU utilization graphs
3. Implement interactive visualization
4. Create C header → JSON auto-generation script

### Phase 3: Advanced Features
1. Multi-core support with runtime core ID
2. Priority inversion detection
3. Event correlation analysis
4. Performance optimizations

## Open Questions for Future Consideration

1. **Compression:** Should we add optional timestamp delta encoding to reduce data size?
2. **Filtering:** Runtime filtering to profile only specific events?
3. **Triggers:** Start profiling on specific conditions (e.g., event X occurs)?
4. **Memory profiling:** Track heap/stack usage alongside timing?
5. **Thread safety:** If ISRs can preempt buffer writes, do we need atomic operations?

## Success Criteria

**On-Target Library:**
- ✅ Zero overhead when disabled (compile-time check)
- ✅ < 100 cycles per profiling call when enabled
- ✅ No data loss with ping-pong buffering
- ✅ Portable across different RTOSes and architectures

**PC Tool:**
- ✅ Parse binary data correctly
- ✅ Generate clear timeline visualization
- ✅ Compute accurate statistics
- ✅ Handle timestamp wraparound (32-bit)
- ✅ Easy to use CLI interface

**Test Application:**
- ✅ Simulate realistic embedded scenarios
- ✅ Generate representative profiling data
- ✅ Validate library functionality
- ✅ Serve as example for users
