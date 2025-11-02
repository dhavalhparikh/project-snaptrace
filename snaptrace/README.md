# SnapTrace On-Target Library

The on-target profiling library for embedded systems. Provides lightweight, configurable event logging with minimal overhead.

## Features

- **Zero overhead when disabled**: Macros become no-ops when `SNAPTRACE_ENABLED` is not defined
- **Ping-pong buffering**: Prevents data loss during streaming
- **Portable**: Abstracts timestamp and transport layer via callbacks
- **Compile-time configuration**: All behavior configured at build time
- **Minimal latency**: Designed for sub-microsecond overhead per logging call

## Architecture

### Core Components

- **snaptrace.h**: Public API definitions
- **snaptrace.c**: Core implementation with ping-pong buffering
- **snaptrace_types.h**: Type definitions (events, callbacks, etc.)

### Event Types

- `ST_TYPE_TASK_START` / `ST_TYPE_TASK_END`: Task execution profiling
- `ST_TYPE_ISR_ENTRY` / `ST_TYPE_ISR_EXIT`: Interrupt service routine profiling
- `ST_TYPE_EVENT_START` / `ST_TYPE_EVENT_END`: Generic software component profiling

### Event Structure

Each event is 8 bytes (32-bit timestamp) or 12 bytes (64-bit timestamp):

```c
typedef struct __attribute__((packed)) {
    uint32_t timestamp;      // or uint64_t
    uint16_t id;             // Task/ISR/Event ID
    uint8_t  type;           // snaptrace_type_t
    uint8_t  core_id;        // Which core
} snaptrace_event_t;
```

## Configuration

User creates `snaptrace_config.h` with:

```c
/* Enable profiling globally */
#define SNAPTRACE_ENABLED

/* Buffer size (number of events) */
#define SNAPTRACE_RING_BUFFER_SIZE (16 * 1024)

/* Timestamp width: 32 or 64 bits */
#define SNAPTRACE_TIMESTAMP_BITS 32

/* Timestamp frequency in Hz (for analysis tool) */
#define SNAPTRACE_TIMESTAMP_FREQ_HZ 168000000UL

/* Core ID (compile-time constant) */
#define SNAPTRACE_CORE_ID 0

/* ID enumerations for your application */
typedef enum {
    TASK_MAIN = 0,
    TASK_SENSOR = 1,
    // ...
} snaptrace_task_id_t;

typedef enum {
    ISR_TIMER = 0,
    ISR_UART = 1,
    // ...
} snaptrace_isr_id_t;

typedef enum {
    EVENT_I2C = 0,
    EVENT_SPI = 1,
    // ...
} snaptrace_event_id_t;
```

## Usage

### Initialization

```c
#include "snaptrace.h"

// Define callbacks
void uart_send(const uint8_t* data, size_t len) {
    // Send data to PC via UART, USB, etc.
}

uint64_t get_cpu_cycles(void) {
    // Return current timestamp (cycle counter, timer, etc.)
}

// Initialize at startup
int main(void) {
    snaptrace_config_t config = {
        .send_data = uart_send,
        .get_timestamp = get_cpu_cycles
    };
    snaptrace_init(&config);

    // ... setup hardware ...

    // Start profiling
    snaptrace_start();

    // ... application runs ...

    // Stop and flush
    snaptrace_stop();
    snaptrace_flush();

    return 0;
}
```

### Instrumenting Code

```c
#include "snaptrace.h"
#include "snaptrace_config.h"

void my_task(void) {
    ST_TASK_START(TASK_MAIN);

    ST_EVENT_START(EVENT_I2C);
    i2c_read_sensor();
    ST_EVENT_END(EVENT_I2C);

    ST_TASK_END(TASK_MAIN);
}

void my_isr(void) {
    ST_ISR_ENTRY(ISR_UART);
    // ISR work
    ST_ISR_EXIT(ISR_UART);
}
```

When `SNAPTRACE_ENABLED` is not defined, all macros become `((void)0)` and have zero overhead.

## Buffering Strategy

SnapTrace uses ping-pong (double) buffering:

1. Events are written to the **active buffer**
2. When full, buffers are swapped:
   - Active buffer → stream buffer
   - Stream buffer → active buffer
   - Transport callback is called with stream buffer
3. Application continues writing to new active buffer while data streams

**Trade-off**: 2x memory usage but zero data loss.

## Porting to New Platforms

To use SnapTrace on a new platform:

1. Create a new `snaptrace_config.h` with your IDs
2. Provide transport callback (UART, SPI, USB, etc.)
3. Provide timestamp callback (cycle counter, timer, etc.)
4. Call `snaptrace_init()` at startup
5. Instrument application code with ST_* macros

## API Reference

### Initialization

```c
void snaptrace_init(const snaptrace_config_t* config);
```

### Control

```c
void snaptrace_start(void);      // Begin logging
void snaptrace_stop(void);       // Stop logging
void snaptrace_flush(void);      // Flush active buffer
void snaptrace_reset(void);      // Clear all buffers
```

### Status

```c
bool snaptrace_is_running(void);
uint32_t snaptrace_get_event_count(void);
```

### Logging (use macros instead)

```c
void snaptrace_log_task_start(uint16_t task_id);
void snaptrace_log_task_end(uint16_t task_id);
void snaptrace_log_isr_entry(uint16_t isr_id);
void snaptrace_log_isr_exit(uint16_t isr_id);
void snaptrace_log_event_start(uint16_t event_id);
void snaptrace_log_event_end(uint16_t event_id);
```

### Macros

```c
ST_TASK_START(id)   // Log task start
ST_TASK_END(id)     // Log task end
ST_ISR_ENTRY(id)    // Log ISR entry
ST_ISR_EXIT(id)     // Log ISR exit
ST_EVENT_START(id)  // Log event start
ST_EVENT_END(id)    // Log event end
```

All macros become `((void)0)` when `SNAPTRACE_ENABLED` is undefined.

## Limitations

- **Single-core**: One core at a time (core ID is compile-time constant)
- **32-bit overflow**: At 168MHz, 32-bit timestamp wraps in ~25 seconds
- **Manual pairing**: Application must match START/END calls (verified by analysis tool)

## Performance

Target overhead: **< 100 cycles per logging call** when enabled

Actual overhead depends on:
- Timestamp function speed (should be < 10 cycles)
- Transport callback speed (asynchronous, doesn't block)
- Buffer fullness (swap only when buffer fills)

## Future Enhancements

- Multi-core support (runtime core ID)
- 64-bit timestamp support for longer runs
- Compression and delta encoding
- Runtime filtering
- Trigger-based profiling
