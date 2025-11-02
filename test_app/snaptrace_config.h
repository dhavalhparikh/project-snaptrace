#ifndef SNAPTRACE_CONFIG_H
#define SNAPTRACE_CONFIG_H

/* Core identification */
#define SNAPTRACE_CORE_ID                0

/* Buffer configuration */
#define SNAPTRACE_RING_BUFFER_SIZE       (16 * 1024)  /* 16K events per buffer */
#define SNAPTRACE_TIMESTAMP_BITS         32           /* 32-bit or 64-bit */
#define SNAPTRACE_TIMESTAMP_FREQ_HZ      1000000000UL /* 1GHz nominal for POSIX */

/* Enable profiling */
#define SNAPTRACE_ENABLED

/* Task IDs */
typedef enum {
    TASK_FAST       = 0,
    TASK_MEDIUM     = 1,
    TASK_SLOW       = 2,
    TASK_VARIABLE   = 3,
} snaptrace_task_id_t;

/* ISR IDs */
typedef enum {
    ISR_TIMER_FAST      = 0,
    ISR_TIMER_MEDIUM    = 1,
    ISR_TIMER_SLOW      = 2,
} snaptrace_isr_id_t;

/* Event IDs (generic profiling points) */
typedef enum {
    EVENT_SPI_TRANSFER  = 0,
    EVENT_I2C_READ      = 1,
    EVENT_CALCULATION   = 2,
} snaptrace_event_id_t;

#endif /* SNAPTRACE_CONFIG_H */
