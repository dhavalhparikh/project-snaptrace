# SnapTrace Examples

This directory contains example configurations for different platforms and use cases.

## Directory Structure

```
examples/
├── posix_example/         # Linux/POSIX multi-threaded application
│   ├── snaptrace_config.h # Configuration header
│   └── metadata.json      # Metadata mapping
└── stm32_example/         # STM32 microcontroller with FreeRTOS
    ├── snaptrace_config.h # Configuration header
    └── metadata.json      # Metadata mapping
```

## POSIX Example

For profiling multi-threaded applications on Linux/POSIX systems.

### Features
- 64-bit timestamps (nanosecond precision)
- 6 example tasks (main, worker threads, I/O handler, network)
- 3 signal handler events
- 7 software component events (mutex, database, cache, I/O)

### Use Cases
- Profile concurrent C/C++ applications
- Analyze thread contention
- Identify I/O bottlenecks
- Track synchronization overhead

### Key Configuration
```c
#define SNAPTRACE_TIMESTAMP_BITS 64  /* Longer profiling sessions */
#define SNAPTRACE_TIMESTAMP_FREQ_HZ 1000000000UL  /* Nanosecond precision */
```

### Integration Steps
1. Copy `snaptrace_config.h` to your project
2. Define callbacks for `get_timestamp()` (use POSIX clock_gettime)
3. Define transport callback (write to file or pipe)
4. Instrument your code with ST_* macros
5. Generate profiling data
6. Analyze with Python tool

### Example Timestamp Function (POSIX)
```c
#include <time.h>

uint64_t get_timestamp_ns(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000000000UL + ts.tv_nsec;
}
```

### Example Transport Function (POSIX)
```c
#include <stdio.h>

void uart_send_data(const uint8_t* data, size_t len) {
    static FILE* fp = NULL;
    if (!fp) {
        fp = fopen("profiling_data.bin", "wb");
    }
    fwrite(data, 1, len, fp);
    fflush(fp);
}
```

## STM32 Example

For profiling embedded applications on STM32 microcontrollers running FreeRTOS.

### Features
- 32-bit timestamps (cycle counter via DWT)
- STM32F4 @ 168 MHz assumed
- 7 example FreeRTOS tasks
- 8 hardware ISR events
- 10 software component events (sensors, UART, SPI, I2C, ADC, control)

### Use Cases
- Profile FreeRTOS task execution
- Analyze interrupt latency
- Identify task preemption patterns
- Optimize real-time control loops
- Profile peripheral I/O operations

### Key Configuration
```c
#define SNAPTRACE_TIMESTAMP_FREQ_HZ 168000000UL  /* STM32F4 @ 168 MHz */
#define SNAPTRACE_RING_BUFFER_SIZE (16 * 1024)   /* RAM constraint */
```

### Integration Steps
1. Copy `snaptrace_config.h` to your FreeRTOS project
2. Implement `get_cpu_cycles()` using DWT (Data Watchpoint & Trace)
3. Implement transport callback (UART, SPI, Ethernet, etc.)
4. Call `snaptrace_init()` in main before task creation
5. Call `snaptrace_start()` when ready to profile
6. Instrument FreeRTOS hooks and your code
7. Stream/save profiling data
8. Analyze on PC with Python tool

### Example Timestamp Function (STM32F4)

Using ARM Cortex-M4 Data Watchpoint and Trace (DWT):

```c
/* Initialize DWT cycle counter (call once) */
void init_dwt(void) {
    CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
    DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
}

/* Get current cycle count */
uint64_t get_cpu_cycles(void) {
    return DWT->CYCCNT;
}
```

### Example Transport Function (STM32F4 via UART)

```c
#include "stm32f4xx_hal.h"

extern UART_HandleTypeDef huart1;

void uart_send_data(const uint8_t* data, size_t len) {
    HAL_UART_Transmit(&huart1, (uint8_t*)data, len, HAL_MAX_DELAY);
}
```

### Alternative: Buffer to RAM, Dump Via Debugger

```c
#define PROFILING_BUFFER_SIZE (256 * 1024)
static uint8_t profiling_buffer[PROFILING_BUFFER_SIZE];
static uint32_t buffer_index = 0;

void uart_send_data(const uint8_t* data, size_t len) {
    if (buffer_index + len <= PROFILING_BUFFER_SIZE) {
        memcpy(&profiling_buffer[buffer_index], data, len);
        buffer_index += len;
    }
}

/* Call this after profiling stops */
void save_profiling_data(void) {
    /* Use debugger/semihosting to read profiling_buffer */
}
```

## Creating Your Own Configuration

### 1. Identify Your Components

Create enumerations for:
- **Tasks**: All concurrent tasks or threads
- **ISRs**: Hardware interrupts or signal handlers
- **Events**: Critical sections, I/O operations, etc.

### 2. Determine Timestamp Properties

- **Frequency**: CPU clock speed or timer frequency
- **Bits**: 32-bit OK for ~25 seconds at 168 MHz; use 64-bit for longer
- **Source**: Cycle counter, timer, clock_gettime(), etc.

### 3. Choose Buffer Size

```
RAM per buffer = RING_BUFFER_SIZE * sizeof(snaptrace_event_t)
Total RAM = 2 * buffer per buffer  (ping-pong)

Example:
  16K events * 8 bytes = 128 KB per buffer
  Total = 256 KB (acceptable for most systems)
```

### 4. Write snaptrace_config.h

```c
#define SNAPTRACE_CORE_ID 0
#define SNAPTRACE_RING_BUFFER_SIZE (16 * 1024)
#define SNAPTRACE_TIMESTAMP_BITS 32
#define SNAPTRACE_TIMESTAMP_FREQ_HZ <YOUR_FREQ>
#define SNAPTRACE_ENABLED

typedef enum { /* your tasks */ } snaptrace_task_id_t;
typedef enum { /* your isrs */ } snaptrace_isr_id_t;
typedef enum { /* your events */ } snaptrace_event_id_t;
```

### 5. Create metadata.json

```json
{
    "version": "1.0",
    "cores": {
        "0": {
            "timestamp_frequency_hz": <YOUR_FREQ>,
            "timestamp_bits": <32 or 64>,
            "tasks": { "0": "Name", ... },
            "isrs": { "0": "Name", ... },
            "events": { "0": "Name", ... }
        }
    }
}
```

### 6. Implement Callbacks

- `get_timestamp()`: Return current timestamp
- `send_data()`: Stream data to PC or buffer

### 7. Instrument Code

```c
#include "snaptrace.h"
#include "snaptrace_config.h"

void my_task(void) {
    ST_TASK_START(TASK_MY_TASK);
    // ... work ...
    ST_TASK_END(TASK_MY_TASK);
}

void my_isr(void) {
    ST_ISR_ENTRY(ISR_MY_ISR);
    // ... isr work ...
    ST_ISR_EXIT(ISR_MY_ISR);
}
```

### 8. Collect and Analyze

```bash
python3 snaptrace_analyzer/main.py stats --data profiling_data.bin --metadata metadata.json
python3 snaptrace_analyzer/main.py visualize --data profiling_data.bin --metadata metadata.json
```

## Tips & Best Practices

1. **Buffer Size**: Start with 16K events, increase if you see truncation
2. **Timestamp Frequency**: Match your actual clock speed or timer
3. **Data Transport**: Choose based on your hardware (UART, SPI, USB, Ethernet)
4. **Event IDs**: Keep ranges small (0-255 is plenty for most systems)
5. **Profiling Duration**: 2-5 minutes is ideal for post-mortem analysis
6. **Metadata**: Keep JSON in sync with your config header
7. **Callbacks**: Keep lightweight - they're called frequently

## Further Reading

- See [../snaptrace/README.md](../snaptrace/README.md) for library API
- See [../snaptrace_analyzer/README.md](../snaptrace_analyzer/README.md) for analysis tool
- See [../PROFILER_DESIGN.md](../PROFILER_DESIGN.md) for full design details
