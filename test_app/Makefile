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

# Visualization targets (requires profiling_data.bin and metadata.json)
visualize: profiling_data.bin metadata.json
	@mkdir -p visualizations
	python3 ../snaptrace_analyzer/main.py visualize -d profiling_data.bin -m metadata.json -o visualizations
	@echo "Static visualizations created in visualizations/"

interactive: profiling_data.bin metadata.json
	@mkdir -p interactive_charts
	python3 ../snaptrace_analyzer/main.py interactive -d profiling_data.bin -m metadata.json -o interactive_charts
	@echo "Interactive dashboard created in interactive_charts/"
	@echo "Open interactive_charts/dashboard.html in your browser"

analyze: profiling_data.bin metadata.json
	python3 ../snaptrace_analyzer/main.py analyze -d profiling_data.bin -m metadata.json

# Profile and visualize (convenience target)
profile-and-visualize: run visualize interactive
	@echo "Profiling complete! Check visualizations/ and interactive_charts/"

clean:
	rm -rf $(BUILD_DIR) profiling_data.bin visualizations/ interactive_charts/

.PHONY: all run clean visualize interactive analyze profile-and-visualize
