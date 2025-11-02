#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include <pthread.h>
#include <signal.h>
#include <time.h>
#include <unistd.h>
#include <math.h>
#include <sys/time.h>

#include "snaptrace_config.h"
#include "../snaptrace/snaptrace.h"

/* ============================================
   Profiling Data Capture
   ============================================ */

#define PROFILING_BUFFER_SIZE (512 * 1024)  /* 512KB to capture plenty of data */
static uint8_t profiling_buffer[PROFILING_BUFFER_SIZE];
static uint32_t buffer_index = 0;
static pthread_mutex_t buffer_lock = PTHREAD_MUTEX_INITIALIZER;

void transport_callback(const uint8_t* data, size_t len) {
    pthread_mutex_lock(&buffer_lock);
    if (buffer_index + len <= PROFILING_BUFFER_SIZE) {
        memcpy(&profiling_buffer[buffer_index], data, len);
        buffer_index += len;
    }
    pthread_mutex_unlock(&buffer_lock);
}

/* ============================================
   Timestamp Function (POSIX)
   ============================================ */

static uint64_t clock_ns_start = 0;

uint64_t get_timestamp_ns(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    uint64_t ns = (uint64_t)ts.tv_sec * 1000000000UL + ts.tv_nsec;

    if (clock_ns_start == 0) {
        clock_ns_start = ns;
    }

    /* Return nanoseconds as the timestamp */
    return ns - clock_ns_start;
}

/* ============================================
   Work Simulation
   ============================================ */

void busy_wait_us(uint32_t us) {
    uint64_t target = get_timestamp_ns() + (uint64_t)us * 1000UL;
    while (get_timestamp_ns() < target) {
        /* Busy wait */
    }
}

/* ============================================
   Task Simulation
   ============================================ */

void* task_fast(void* arg) {
    (void)arg;

    for (int i = 0; i < 300; i++) {  /* Run 300 times */
        ST_TASK_START(TASK_FAST);
        busy_wait_us(2000);  /* 2ms work */
        ST_TASK_END(TASK_FAST);

        usleep(10000);  /* 10ms period */
    }

    return NULL;
}

void* task_medium(void* arg) {
    (void)arg;

    for (int i = 0; i < 60; i++) {  /* Run 60 times */
        ST_TASK_START(TASK_MEDIUM);

        ST_EVENT_START(EVENT_SPI_TRANSFER);
        busy_wait_us(1500);  /* 1.5ms SPI transfer */
        ST_EVENT_END(EVENT_SPI_TRANSFER);

        busy_wait_us(3500);  /* 3.5ms other work */

        ST_TASK_END(TASK_MEDIUM);

        usleep(50000);  /* 50ms period */
    }

    return NULL;
}

void* task_slow(void* arg) {
    (void)arg;

    for (int i = 0; i < 15; i++) {  /* Run 15 times */
        ST_TASK_START(TASK_SLOW);
        busy_wait_us(20000);  /* 20ms work */
        ST_TASK_END(TASK_SLOW);

        usleep(200000);  /* 200ms period */
    }

    return NULL;
}

void* task_variable(void* arg) {
    (void)arg;

    srand(time(NULL) + (uintptr_t)pthread_self());

    for (int i = 0; i < 100; i++) {  /* Run 100 times */
        ST_TASK_START(TASK_VARIABLE);

        uint32_t duration = 1000 + (rand() % 9000);  /* 1-10ms random */
        busy_wait_us(duration);

        ST_TASK_END(TASK_VARIABLE);

        usleep(100000);  /* 100ms period */
    }

    return NULL;
}

/* ============================================
   ISR Simulation (via timer threads)
   ============================================ */

volatile bool running = true;

void* isr_fast_simulator(void* arg) {
    (void)arg;

    while (running) {
        ST_ISR_ENTRY(ISR_TIMER_FAST);
        busy_wait_us(50);  /* 50µs work */
        ST_ISR_EXIT(ISR_TIMER_FAST);

        usleep(1000);  /* 1kHz rate = 1000µs period */
    }

    return NULL;
}

void* isr_medium_simulator(void* arg) {
    (void)arg;

    while (running) {
        ST_ISR_ENTRY(ISR_TIMER_MEDIUM);
        busy_wait_us(200);  /* 200µs work */
        ST_ISR_EXIT(ISR_TIMER_MEDIUM);

        usleep(10000);  /* 100Hz rate = 10000µs period */
    }

    return NULL;
}

void* isr_slow_simulator(void* arg) {
    (void)arg;

    while (running) {
        ST_ISR_ENTRY(ISR_TIMER_SLOW);
        busy_wait_us(500);  /* 500µs work */
        ST_ISR_EXIT(ISR_TIMER_SLOW);

        usleep(100000);  /* 10Hz rate = 100000µs period */
    }

    return NULL;
}

/* ============================================
   File Output
   ============================================ */

void dump_profiling_data(void) {
    FILE* fp = fopen("profiling_data.bin", "wb");
    if (!fp) {
        perror("Failed to open profiling_data.bin");
        return;
    }

    size_t written = fwrite(profiling_buffer, 1, buffer_index, fp);
    fclose(fp);

    printf("Dumped %zu bytes to profiling_data.bin\n", written);
}

/* ============================================
   Maintenance Thread (Option 2: Deferred Transport)
   ============================================ */

/**
 * Maintenance thread that periodically flushes pending profiling buffers.
 * This demonstrates Option 2 (Deferred Transport) design:
 * - ISR simulators and tasks mark buffers as pending (fast)
 * - This thread flushes them when called (slower, but in task context)
 * - No blocking happens in ISR context
 */
void* maintenance_thread(void* arg) {
    (void)arg;

    while (running) {
        /* Flush any pending profiling buffers (Option 2: ISR-safe) */
        snaptrace_transport_pending();

        /* Sleep 100ms before checking again */
        usleep(100000);
    }

    /* Final flush when shutting down */
    snaptrace_transport_pending();

    return NULL;
}

/* ============================================
   Main
   ============================================ */

int main(void) {
    printf("SnapTrace Test Application - POSIX Simulation\n");
    printf("==============================================\n\n");
    printf("Design: Option 2 - Deferred Transport (ISR-Safe)\n");
    printf("ISRs and tasks mark buffers as pending.\n");
    printf("Maintenance thread flushes them periodically.\n\n");

    /* Initialize SnapTrace */
    snaptrace_config_t config = {
        .send_data = transport_callback,
        .get_timestamp = get_timestamp_ns
    };
    snaptrace_init(&config);

    /* Create task threads */
    pthread_t threads[8];  /* +1 for maintenance thread */

    printf("Starting profiling threads...\n");
    pthread_create(&threads[0], NULL, task_fast, NULL);
    pthread_create(&threads[1], NULL, task_medium, NULL);
    pthread_create(&threads[2], NULL, task_slow, NULL);
    pthread_create(&threads[3], NULL, task_variable, NULL);
    pthread_create(&threads[4], NULL, isr_fast_simulator, NULL);
    pthread_create(&threads[5], NULL, isr_medium_simulator, NULL);
    pthread_create(&threads[6], NULL, isr_slow_simulator, NULL);

    /* Create maintenance thread (low priority equivalent in POSIX) */
    printf("Starting maintenance thread for deferred transport...\n");
    pthread_create(&threads[7], NULL, maintenance_thread, NULL);

    /* Start profiling */
    snaptrace_start();
    printf("Profiling started.\n");

    /* Wait for task threads to complete */
    printf("Running profiling for ~300 seconds...\n");
    for (int i = 0; i < 4; i++) {
        pthread_join(threads[i], NULL);
    }

    /* Stop the ISR simulators */
    printf("Stopping ISR simulators...\n");
    running = false;
    for (int i = 4; i < 7; i++) {
        pthread_join(threads[i], NULL);
    }

    /* Wait for maintenance thread to finish final flush */
    pthread_join(threads[7], NULL);

    /* Stop and flush profiling */
    snaptrace_stop();
    snaptrace_flush();
    printf("Profiling stopped.\n");

    /* Dump data */
    dump_profiling_data();

    printf("Total events logged: %u\n", snaptrace_get_event_count());
    printf("\nTest completed successfully!\n");

    return 0;
}
