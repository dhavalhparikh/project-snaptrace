#ifndef SNAPTRACE_H
#define SNAPTRACE_H

#include "snaptrace_types.h"

/**
 * Initialize SnapTrace (called once at startup)
 * Must be called before any profiling functions.
 */
void snaptrace_init(const snaptrace_config_t* config);

/**
 * Start profiling. Events will be logged to buffers.
 */
void snaptrace_start(void);

/**
 * Stop profiling. No new events will be logged.
 */
void snaptrace_stop(void);

/**
 * Flush the current buffer. Forces streaming of active buffer
 * and triggers transport callback.
 */
void snaptrace_flush(void);

/**
 * Reset all buffers and clear state.
 */
void snaptrace_reset(void);

/**
 * Query if profiling is currently active
 */
bool snaptrace_is_running(void);

/**
 * Get total count of logged events
 */
uint32_t snaptrace_get_event_count(void);

/* ============================================
   Low-level logging functions (use macros instead)
   ============================================ */

/**
 * Log task start event
 */
void snaptrace_log_task_start(uint16_t task_id);

/**
 * Log task end event
 */
void snaptrace_log_task_end(uint16_t task_id);

/**
 * Log ISR entry event
 */
void snaptrace_log_isr_entry(uint16_t isr_id);

/**
 * Log ISR exit event
 */
void snaptrace_log_isr_exit(uint16_t isr_id);

/**
 * Log generic event start
 */
void snaptrace_log_event_start(uint16_t event_id);

/**
 * Log generic event end
 */
void snaptrace_log_event_end(uint16_t event_id);

/* ============================================
   User-facing macros (compile-time controlled)
   ============================================ */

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

#endif // SNAPTRACE_H
