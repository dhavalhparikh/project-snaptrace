# SnapTrace Analyzer

Python-based analysis and visualization tool for SnapTrace profiling data.

## Components

- **snaptrace_parser.py**: Binary data parser and metadata loader
- **snaptrace_analyzer.py**: Event pairing and statistical analysis
- **snaptrace_visualizer.py**: Matplotlib-based visualization generation
- **main.py**: Command-line interface

## Installation

```bash
pip install -r requirements.txt
```

### Requirements

- pandas >= 1.3.0
- matplotlib >= 3.4.0
- numpy >= 1.21.0
- Jinja2 >= 3.0.0

## Usage

### 1. Stats Command

Display summary statistics from profiling data:

```bash
python3 main.py stats \
    --data profiling_data.bin \
    --metadata metadata.json \
    [--csv stats.csv]
```

Output:
- Event counts
- Min/max/average durations
- Total execution time per event
- Optional CSV export

Example:
```
================================================================================
SnapTrace Statistics Summary
================================================================================
            name  count    min_us    max_us       avg_us   total_us
  ISR_Timer_Fast   9516     6.137  3146.509    54.025512 514106.768
       Task_Fast    299     8.063  3306.370  1887.506177 564364.347
...
```

### 2. Visualize Command

Generate visualization charts:

```bash
python3 main.py visualize \
    --data profiling_data.bin \
    --metadata metadata.json \
    [--output ./output_dir] \
    [--timeline] [--no-timeline] \
    [--statistics] [--no-statistics] \
    [--cpu-util] [--no-cpu-util] \
    [--distribution] [--no-distribution]
```

Generates:
- **timeline.png**: Gantt chart of event execution
- **statistics.png**: Bar charts of counts, durations, etc.
- **cpu_utilization.png**: CPU utilization over time
- **distribution.png**: Histograms of event durations

### 3. Analyze Command

Generate a complete HTML report with all analysis and visualizations:

```bash
python3 main.py analyze \
    --data profiling_data.bin \
    --metadata metadata.json \
    [--output report.html]
```

Produces:
- HTML report with embedded statistics table
- All visualization PNGs

## Metadata Format

Create `metadata.json` alongside your profiling data:

```json
{
    "version": "1.0",
    "cores": {
        "0": {
            "timestamp_frequency_hz": 1000000000,
            "timestamp_bits": 32,
            "tasks": {
                "0": "Task_Main",
                "1": "Task_Sensor"
            },
            "isrs": {
                "0": "ISR_Timer",
                "1": "ISR_UART"
            },
            "events": {
                "0": "I2C_Read",
                "1": "SPI_Transfer"
            }
        }
    }
}
```

**Note**: JSON structure mirrors `snaptrace_config.h` enumerations exactly.

## API Usage

### Parse Binary Data

```python
from snaptrace_parser import parse_profiling_data

events, metadata = parse_profiling_data(
    'profiling_data.bin',
    'metadata.json',
    timestamp_bits=32
)

# events: List[Event]
# metadata: Dict
```

### Analyze Events

```python
from snaptrace_analyzer import SnapTraceAnalyzer

analyzer = SnapTraceAnalyzer(events, metadata)

# Pair START/END events
paired = analyzer.pair_events()

# Get statistics
stats = analyzer.compute_statistics()

# Export to DataFrame
df = analyzer.get_stats_dataframe()
analyzer.export_csv('stats.csv')

# Get CPU utilization
cpu_df = analyzer.get_cpu_utilization(time_slice_us=1000)

# Find long-running events
long_events = analyzer.detect_long_running_events(threshold_us=1000)
```

### Generate Visualizations

```python
from snaptrace_visualizer import SnapTraceVisualizer

analyzer = SnapTraceAnalyzer(events, metadata)

# Timeline (Gantt chart)
SnapTraceVisualizer.plot_timeline(analyzer, 'timeline.png')

# Statistics charts
SnapTraceVisualizer.plot_statistics(analyzer, 'stats.png')

# CPU utilization
SnapTraceVisualizer.plot_cpu_utilization(analyzer, 'cpu.png')

# Distribution histograms
SnapTraceVisualizer.plot_distribution(analyzer, 'dist.png')
```

## Analysis Features

### Event Pairing

Matches START → END event pairs and detects mismatches:
- Nested events supported
- Unmatched pairs reported as warnings
- Duration computed in nanoseconds (or configured units)

### Statistics

For each unique event:
- Count (number of occurrences)
- Min/max/average duration
- Total execution time
- Duration distribution

### CPU Utilization

Calculates percentage of time the system is active over configurable time slices.

Formula: `(active_ns / slice_ns) * 100%`

### Anomaly Detection

```python
# Find events exceeding threshold
long_events = analyzer.detect_long_running_events(threshold_us=1000)
for event in long_events:
    print(f"{event.name}: {event.duration_us():.2f} µs")
```

## Visualization Details

### Timeline (Gantt Chart)

- Horizontal bars represent event duration
- Y-axis shows event names
- X-axis shows time (microseconds)
- Color-coded by event type
- Supports up to 10,000 events (configurable)

### Statistics Charts

Four subplots:
1. **Event Counts**: Bar chart of occurrence frequency
2. **Average Duration**: Average execution time per event
3. **Min/Max Range**: Duration range visualization
4. **Total Time**: Cumulative execution time

### CPU Utilization

Line plot of CPU activity percentage over time, useful for:
- Identifying idle periods
- Detecting load variations
- Analyzing duty cycle

### Distribution Histograms

Frequency histograms for each event type, useful for:
- Identifying jitter in execution times
- Detecting bimodal distributions
- Checking for outliers

## Timestamp Handling

### 32-bit Timestamps

- **Range**: 0 to 2^32 - 1
- **Overflow**: Wraps around after (2^32 / freq_hz) seconds
  - At 168 MHz: ~25 seconds
  - At 1 GHz: ~4 seconds
- **Handling**: Analyzer detects and handles wraparound

### 64-bit Timestamps

- **Range**: 0 to 2^64 - 1
- **Overflow**: Practically infinite
- **Storage**: 4 extra bytes per event
- **Use**: For longer profiling sessions

## Tips and Tricks

1. **Export statistics for further analysis**:
   ```bash
   python3 main.py stats --data profiling_data.bin --metadata metadata.json --csv results.csv
   ```

2. **Skip unwanted visualizations for faster processing**:
   ```bash
   python3 main.py visualize --data profiling_data.bin --metadata metadata.json \
       --no-timeline --no-distribution
   ```

3. **Analyze CPU utilization at different granularities**:
   ```python
   # 1ms slices (default)
   df = analyzer.get_cpu_utilization(time_slice_us=1000)

   # 10ms slices (more zoomed out)
   df = analyzer.get_cpu_utilization(time_slice_us=10000)
   ```

4. **Find longest-running events**:
   ```python
   longest = sorted(analyzer.paired_events, key=lambda e: e.duration, reverse=True)[:10]
   for event in longest:
       print(f"{event.name}: {event.duration_us():.2f} µs")
   ```

## Troubleshooting

### "Unmatched START/END events"

This warning indicates an imbalance in profiling calls. Common causes:
- Profiling was stopped before events completed
- Application crashed mid-event
- Incorrect pairing of IDs
- Missing complementary calls

To find unmatched events, look at the end of the timeline.

### Timestamp wraparound

If you see sudden jumps backward in time:
- This is normal for 32-bit timestamps
- Analyzer detects and handles this
- Consider using 64-bit timestamps for longer runs

### Memory issues with large data files

If processing large profiling data:
```python
# Process events in chunks instead of loading all at once
# (Future enhancement to implement chunked processing)
```

## Performance Notes

- Parser: Linear in number of events (~100K events/second)
- Analyzer: Linear in number of paired events
- Visualizer: Linear in number of unique event names
- Large timelines (>50K events) may be slow to render

## Future Enhancements

- [ ] Interactive visualizations (Plotly, Dash)
- [ ] Auto-generate metadata from C header
- [ ] Multicore analysis support
- [ ] Priority inversion detection
- [ ] Event correlation analysis
- [ ] Jitter analysis
- [ ] Compare multiple profiling runs
- [ ] Real-time streaming analysis
