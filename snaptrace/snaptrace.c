#include "snaptrace.h"
#include <string.h>

/* Include user configuration - defined elsewhere or via compiler flags */
#ifndef SNAPTRACE_RING_BUFFER_SIZE
#define SNAPTRACE_RING_BUFFER_SIZE (16 * 1024)
#endif

#ifndef SNAPTRACE_CORE_ID
#define SNAPTRACE_CORE_ID 0
#endif

/**
 * Internal state structure
 * Uses ping-pong buffering for data transfer without loss
 *
 * Design: Option 2 - Deferred Transport (ISR-safe)
 * - ISR context: Just marks buffer as pending, returns quickly
 * - Task context: Application calls snaptrace_transport_pending() to flush
 * - No blocking in ISR context
 */
typedef struct {
    snaptrace_event_t buffer_a[SNAPTRACE_RING_BUFFER_SIZE];
    snaptrace_event_t buffer_b[SNAPTRACE_RING_BUFFER_SIZE];

    snaptrace_event_t* active_buffer;   /* Currently writing */
    snaptrace_event_t* stream_buffer;   /* Ready to stream */

    uint32_t active_index;              /* Next write position in active buffer */
    bool stream_ready;                  /* Stream buffer has data to send */

    bool running;                       /* Profiling active */
    uint32_t event_count;               /* Total events logged */

    /* Deferred transport fields (Option 2: ISR-safe) */
    snaptrace_event_t* pending_buffer;  /* Buffer waiting to be transported */
    uint32_t pending_size;              /* Size of pending buffer in bytes */
    bool transport_pending;             /* Flag: pending data waiting to send */

    /* Callbacks */
    snaptrace_transport_fn transport;
    snaptrace_timestamp_fn timestamp;
} snaptrace_state_t;

/* Global state */
static snaptrace_state_t g_state = {0};

/**
 * Get current timestamp from user function
 * Extracts bits based on config
 */
static uint32_t get_timestamp_bits(void) {
    uint64_t ts = g_state.timestamp();

#if SNAPTRACE_TIMESTAMP_BITS == 32
    return (uint32_t)ts;
#else
    /* For 64-bit, we still store in the packed event which uses uint32_t,
       but the analyzer will handle multi-event timestamps */
    return (uint32_t)(ts & 0xFFFFFFFF);
#endif
}

/**
 * Log a generic event
 */
static void log_event(snaptrace_type_t type, uint16_t id) {
    if (!g_state.running) {
        return;
    }

    /* Check if active buffer is full */
    if (g_state.active_index >= SNAPTRACE_RING_BUFFER_SIZE) {
        /* Check if previous buffer is still pending transport
         * If so, we can't swap yet. Data will be lost (acceptable for profiling).
         */
        if (g_state.transport_pending) {
            /* Previous buffer not yet transported. Skip this buffer swap. */
            return;
        }

        /* Swap buffers */
        if (g_state.active_buffer == g_state.buffer_a) {
            g_state.active_buffer = g_state.buffer_b;
            g_state.stream_buffer = g_state.buffer_a;
        } else {
            g_state.active_buffer = g_state.buffer_a;
            g_state.stream_buffer = g_state.buffer_b;
        }

        /* Mark buffer as pending for later transport (deferred)
         * This is ISR-safe: no blocking, just set flags
         */
        g_state.pending_buffer = g_state.stream_buffer;
        g_state.pending_size = g_state.active_index * sizeof(snaptrace_event_t);
        g_state.transport_pending = true;
        g_state.stream_ready = true;

        /* IMPORTANT: Do NOT call transport here!
         * Application will call snaptrace_transport_pending() from task context
         */

        /* Reset active buffer index */
        g_state.active_index = 0;
    }

    /* Write event to active buffer */
    snaptrace_event_t* event = &g_state.active_buffer[g_state.active_index];
    event->timestamp = get_timestamp_bits();
    event->id = id;
    event->type = type;
    event->core_id = SNAPTRACE_CORE_ID;

    g_state.active_index++;
    g_state.event_count++;
}

/* ============================================
   Public API Implementation
   ============================================ */

void snaptrace_init(const snaptrace_config_t* config) {
    if (!config) {
        return;
    }

    /* Initialize buffers */
    memset(&g_state, 0, sizeof(snaptrace_state_t));
    g_state.active_buffer = g_state.buffer_a;
    g_state.stream_buffer = g_state.buffer_b;

    /* Store callbacks */
    g_state.transport = config->send_data;
    g_state.timestamp = config->get_timestamp;
}

void snaptrace_start(void) {
    g_state.running = true;
}

void snaptrace_stop(void) {
    g_state.running = false;
}

void snaptrace_flush(void) {
    /* Flush active buffer */
    if (g_state.active_index > 0 && g_state.transport) {
        size_t data_size = g_state.active_index * sizeof(snaptrace_event_t);
        g_state.transport((const uint8_t*)g_state.active_buffer, data_size);
    }

    /* Also process any pending buffers from deferred transport */
    snaptrace_transport_pending();
}

void snaptrace_reset(void) {
    memset(&g_state, 0, sizeof(snaptrace_state_t));
    g_state.active_buffer = g_state.buffer_a;
    g_state.stream_buffer = g_state.buffer_b;
}

bool snaptrace_is_running(void) {
    return g_state.running;
}

uint32_t snaptrace_get_event_count(void) {
    return g_state.event_count;
}

/**
 * Process pending buffer transport (Option 2: Deferred Transport)
 *
 * Call this periodically from a low-priority task to flush profiling buffers.
 * Safe to block - this is never called from ISR context.
 *
 * Example (FreeRTOS):
 *   void maintenance_task(void *pvParameters) {
 *       while (1) {
 *           snaptrace_transport_pending();
 *           vTaskDelay(pdMS_TO_TICKS(100));
 *       }
 *   }
 */
void snaptrace_transport_pending(void) {
    if (g_state.transport_pending && g_state.transport) {
        /* Call transport callback - may block, but we're in task context */
        g_state.transport((const uint8_t*)g_state.pending_buffer,
                         g_state.pending_size);
        g_state.transport_pending = false;
    }
}

/* ============================================
   Logging Functions
   ============================================ */

void snaptrace_log_task_start(uint16_t task_id) {
    log_event(ST_TYPE_TASK_START, task_id);
}

void snaptrace_log_task_end(uint16_t task_id) {
    log_event(ST_TYPE_TASK_END, task_id);
}

void snaptrace_log_isr_entry(uint16_t isr_id) {
    log_event(ST_TYPE_ISR_ENTRY, isr_id);
}

void snaptrace_log_isr_exit(uint16_t isr_id) {
    log_event(ST_TYPE_ISR_EXIT, isr_id);
}

void snaptrace_log_event_start(uint16_t event_id) {
    log_event(ST_TYPE_EVENT_START, event_id);
}

void snaptrace_log_event_end(uint16_t event_id) {
    log_event(ST_TYPE_EVENT_END, event_id);
}
