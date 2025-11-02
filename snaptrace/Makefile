# SnapTrace Library Makefile
# Provides easy compilation of the SnapTrace profiling library

CC := gcc
CFLAGS := -Wall -Wextra -O2 -std=c99 -D_POSIX_C_SOURCE=200809L
CFLAGS += -fPIC  # Position-independent code for shared libraries

# Build directory
BUILD_DIR := build

# Library name
LIB_STATIC := $(BUILD_DIR)/libsnaptrace.a
LIB_SHARED := $(BUILD_DIR)/libsnaptrace.so

# Source and object files
SRCS := snaptrace.c
OBJS := $(patsubst %.c,$(BUILD_DIR)/%.o,$(SRCS))

# Default target: build static library
all: $(BUILD_DIR) $(LIB_STATIC)

# Create build directory
$(BUILD_DIR):
	@mkdir -p $(BUILD_DIR)

# Compile object file
$(BUILD_DIR)/%.o: %.c
	$(CC) $(CFLAGS) -c -o $@ $<

# Build static library
$(LIB_STATIC): $(OBJS)
	ar rcs $@ $^
	@echo "Static library built: $@"

# Build shared library
shared: $(BUILD_DIR) $(LIB_SHARED)

$(LIB_SHARED): $(OBJS)
	$(CC) -shared -o $@ $^
	@echo "Shared library built: $@"

# Install library and headers (optional)
INSTALL_PREFIX ?= /usr/local

install: $(LIB_STATIC)
	@mkdir -p $(INSTALL_PREFIX)/lib
	@mkdir -p $(INSTALL_PREFIX)/include
	@cp $(LIB_STATIC) $(INSTALL_PREFIX)/lib/
	@cp snaptrace.h $(INSTALL_PREFIX)/include/
	@cp snaptrace_types.h $(INSTALL_PREFIX)/include/
	@echo "SnapTrace library installed to $(INSTALL_PREFIX)"

install-shared: $(LIB_SHARED)
	@mkdir -p $(INSTALL_PREFIX)/lib
	@mkdir -p $(INSTALL_PREFIX)/include
	@cp $(LIB_SHARED) $(INSTALL_PREFIX)/lib/
	@cp snaptrace.h $(INSTALL_PREFIX)/include/
	@cp snaptrace_types.h $(INSTALL_PREFIX)/include/
	@echo "SnapTrace shared library installed to $(INSTALL_PREFIX)"

# Clean build artifacts
clean:
	rm -rf $(BUILD_DIR)

# Help target
help:
	@echo "SnapTrace Library Build System"
	@echo "==============================="
	@echo ""
	@echo "Available targets:"
	@echo "  make              - Build static library (default)"
	@echo "  make shared       - Build shared library"
	@echo "  make install      - Install static library to /usr/local"
	@echo "  make install-shared - Install shared library to /usr/local"
	@echo "  make clean        - Remove build artifacts"
	@echo "  make help         - Show this help message"
	@echo ""
	@echo "Usage in your project:"
	@echo "  Include snaptrace.h in your code"
	@echo "  Link with -lsnaptrace or include snaptrace.c directly"
	@echo ""
	@echo "Custom prefix for install:"
	@echo "  make install INSTALL_PREFIX=/opt/snaptrace"

.PHONY: all shared install install-shared clean help
