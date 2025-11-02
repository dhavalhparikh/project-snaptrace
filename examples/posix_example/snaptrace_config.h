#ifndef SNAPTRACE_CONFIG_H
#define SNAPTRACE_CONFIG_H

/**
 * SnapTrace Configuration for POSIX-based Linux Applications
 * This example shows how to configure SnapTrace for profiling
 * multi-threaded POSIX applications on Linux.
 */

/* Core identification (single-core for now) */
#define SNAPTRACE_CORE_ID 0

/* Buffer configuration */
#define SNAPTRACE_RING_BUFFER_SIZE (32 * 1024)  /* 32K events per buffer */

/* Timestamp width: 32 or 64 bits */
#define SNAPTRACE_TIMESTAMP_BITS 64  /* Use 64-bit for longer runs */

/* Timestamp frequency in Hz */
#define SNAPTRACE_TIMESTAMP_FREQ_HZ 1000000000UL  /* 1 GHz (nanosecond precision) */

/* Enable profiling */
#define SNAPTRACE_ENABLED

/**
 * Task IDs for a typical multi-threaded application
 */
typedef enum {
    TASK_MAIN           = 0,
    TASK_WORKER_1       = 1,
    TASK_WORKER_2       = 2,
    TASK_WORKER_3       = 3,
    TASK_IO_HANDLER     = 4,
    TASK_NETWORK        = 5,
} snaptrace_task_id_t;

/**
 * ISR/Signal Handler IDs
 */
typedef enum {
    ISR_SIGTERM         = 0,
    ISR_SIGUSR1         = 1,
    ISR_TIMER           = 2,
} snaptrace_isr_id_t;

/**
 * Event IDs for common operations
 */
typedef enum {
    EVENT_MUTEX_LOCK    = 0,
    EVENT_COND_WAIT     = 1,
    EVENT_DB_QUERY      = 2,
    EVENT_CACHE_HIT     = 3,
    EVENT_CACHE_MISS    = 4,
    EVENT_DISK_IO       = 5,
    EVENT_NETWORK_IO    = 6,
} snaptrace_event_id_t;

#endif /* SNAPTRACE_CONFIG_H */
