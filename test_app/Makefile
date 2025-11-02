CC := gcc
CFLAGS := -Wall -Wextra -O2 -pthread -std=c99 -D_POSIX_C_SOURCE=200809L
CFLAGS += -DSNAPTRACE_ENABLED -DSNAPTRACE_CORE_ID=0 -DSNAPTRACE_RING_BUFFER_SIZE=16384
LDFLAGS := -pthread -lm

TARGET := test_app
SRCS := main.c ../snaptrace/snaptrace.c
OBJS := $(SRCS:.c=.o)

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CC) $(CFLAGS) -o $@ $^ $(LDFLAGS)

%.o: %.c
	$(CC) $(CFLAGS) -c -o $@ $<

run: $(TARGET)
	./$(TARGET)

clean:
	rm -f $(OBJS) $(TARGET) profiling_data.bin

.PHONY: all run clean
