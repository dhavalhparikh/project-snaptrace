#ifndef SNAPTRACE_CONFIG_H
#define SNAPTRACE_CONFIG_H

/**
 * SnapTrace Configuration for STM32 Microcontroller
 * This example shows how to configure SnapTrace for profiling
 * FreeRTOS applications on STM32F4xx microcontroller.
 *
 * Typical STM32F4 characteristics:
 * - 168 MHz ARM Cortex-M4
 * - DWT (Data Watchpoint and Trace) for cycle counting
 * - UART for data streaming
 */

/* Core identification */
#define SNAPTRACE_CORE_ID 0

/* Buffer configuration - adjust based on available RAM */
#define SNAPTRACE_RING_BUFFER_SIZE (16 * 1024)  /* 16K events = ~128KB per buffer */

/* Timestamp width: 32-bit is sufficient for most cases */
#define SNAPTRACE_TIMESTAMP_BITS 32

/* STM32F4 system clock is typically 168 MHz */
#define SNAPTRACE_TIMESTAMP_FREQ_HZ 168000000UL

/* Enable profiling globally */
#define SNAPTRACE_ENABLED

/**
 * FreeRTOS Task IDs
 * Customize based on your actual task configuration
 */
typedef enum {
    TASK_IDLE               = 0,
    TASK_HIGH_PRIORITY      = 1,
    TASK_MEDIUM_PRIORITY    = 2,
    TASK_LOW_PRIORITY       = 3,
    TASK_SENSOR_READER      = 4,
    TASK_CONTROL_LOOP       = 5,
    TASK_COMMUNICATION      = 6,
} snaptrace_task_id_t;

/**
 * Hardware ISR IDs
 * Map to actual STM32F4 interrupts
 */
typedef enum {
    ISR_UART1               = 0,
    ISR_UART2               = 1,
    ISR_SPI1                = 2,
    ISR_I2C1                = 3,
    ISR_ADC                 = 4,
    ISR_DMA                 = 5,
    ISR_TIMER1              = 6,
    ISR_EXTI                = 7,
} snaptrace_isr_id_t;

/**
 * Software Component Events
 * Profile critical sections, I/O operations, etc.
 */
typedef enum {
    EVENT_SENSOR_READ       = 0,
    EVENT_SENSOR_PROCESS    = 1,
    EVENT_UART_TRANSMIT     = 2,
    EVENT_UART_RECEIVE      = 3,
    EVENT_SPI_TRANSFER      = 4,
    EVENT_I2C_READ          = 5,
    EVENT_I2C_WRITE         = 6,
    EVENT_CONTROL_CALC      = 7,
    EVENT_PWM_UPDATE        = 8,
    EVENT_ADC_CONVERT       = 9,
} snaptrace_event_id_t;

#endif /* SNAPTRACE_CONFIG_H */
