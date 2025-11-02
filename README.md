# SnapTrace - Lightweight Profiling for Embedded Systems

SnapTrace is a configurable and customizable profiling tool for embedded systems running RTOS (FreeRTOS, SafeRTOS, or similar) to profile execution time of tasks, ISRs, software components, and other events.

## Components

- **On-target library** (C): Profiles and streams data with minimal overhead
- **PC analysis tool** (Python): Analyzes and visualizes profiling data

## Key Features

- **Compile-time configuration**: Zero RAM overhead when disabled
- **Post-mortem analysis**: Collect data for 2-5 minutes, then analyze offline
- **Single-core profiling**: Profile one core at a time
- **Application-layer instrumentation**: No kernel hooks required
- **Portable**: Abstract away time APIs and transport layer

## Getting Started

See [PROFILER_DESIGN.md](PROFILER_DESIGN.md) for the complete design specification.

### Project Structure

```
snaptrace/
├── snaptrace/                 # On-target library
├── snaptrace_analyzer/        # PC analysis tool
├── examples/                  # Example configurations
├── test_app/                  # Test application
├── docs/                      # Documentation
└── README.md
```

## Development Status

Phase 1: Core Implementation (In Progress)

## License

MIT
