#ifndef SNAPTRACE_TYPES_H
#define SNAPTRACE_TYPES_H

#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>

/**
 * Event type enumeration
 */
typedef enum {
    ST_TYPE_TASK_START  = 0,
    ST_TYPE_TASK_END    = 1,
    ST_TYPE_ISR_ENTRY   = 2,
    ST_TYPE_ISR_EXIT    = 3,
    ST_TYPE_EVENT_START = 4,
    ST_TYPE_EVENT_END   = 5,
} snaptrace_type_t;

/**
 * Binary event record (packed for efficient storage)
 * Size: 8 bytes (32-bit timestamp) or 12 bytes (64-bit timestamp)
 */
typedef struct __attribute__((packed)) {
    uint32_t timestamp;      // or uint64_t based on config
    uint16_t id;             // Task/ISR/Event ID
    uint8_t  type;           // snaptrace_type_t
    uint8_t  core_id;        // Which core (compile-time constant)
} snaptrace_event_t;

/**
 * Transport layer function pointer
 * Called when data is ready to be sent (e.g., UART, USB, SPI)
 */
typedef void (*snaptrace_transport_fn)(const uint8_t* data, size_t len);

/**
 * Timestamp function pointer
 * Must be monotonic and fast (< 10 cycles overhead)
 */
typedef uint64_t (*snaptrace_timestamp_fn)(void);

/**
 * Configuration structure
 */
typedef struct {
    snaptrace_transport_fn send_data;      // Transport callback
    snaptrace_timestamp_fn get_timestamp;  // Timestamp callback
} snaptrace_config_t;

#endif // SNAPTRACE_TYPES_H
