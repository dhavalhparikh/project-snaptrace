CC := gcc
CFLAGS := -Wall -Wextra -O2 -pthread -std=c99 -D_POSIX_C_SOURCE=200809L
CFLAGS += -DSNAPTRACE_ENABLED -DSNAPTRACE_CORE_ID=0 -DSNAPTRACE_RING_BUFFER_SIZE=16384
LDFLAGS := -pthread -lm

# Build directory
BUILD_DIR := build
SRCDIR := .
SNAPTRACE_DIR := ../snaptrace

TARGET := $(BUILD_DIR)/test_app
SRCS := main.c $(SNAPTRACE_DIR)/snaptrace.c
OBJS := $(patsubst %.c,$(BUILD_DIR)/%.o,$(notdir $(SRCS)))

all: $(BUILD_DIR) $(TARGET)

$(BUILD_DIR):
	@mkdir -p $(BUILD_DIR)

$(TARGET): $(OBJS)
	$(CC) $(CFLAGS) -o $@ $^ $(LDFLAGS)

$(BUILD_DIR)/main.o: main.c
	$(CC) $(CFLAGS) -c -o $@ $<

$(BUILD_DIR)/snaptrace.o: $(SNAPTRACE_DIR)/snaptrace.c
	$(CC) $(CFLAGS) -c -o $@ $<

run: $(TARGET)
	./$(TARGET)

clean:
	rm -rf $(BUILD_DIR) profiling_data.bin visualizations/ interactive_charts/

.PHONY: all run clean
