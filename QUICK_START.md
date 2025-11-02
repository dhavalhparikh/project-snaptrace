# SnapTrace Quick Start Guide

## 30-Second Quick Start

```bash
# 1. Generate profiling data
cd test_app
make
./test_app

# 2. Generate interactive visualizations
pip install -r ../snaptrace_analyzer/requirements.txt
python3 ../snaptrace_analyzer/main.py interactive \
    --data profiling_data.bin \
    --metadata metadata.json \
    --output interactive_charts/

# 3. View results
open interactive_charts/dashboard.html
```

Then explore the interactive charts in your web browser!

---

## Available Commands

### Generate Statistics Table

```bash
python3 snaptrace_analyzer/main.py stats \
    --data profiling_data.bin \
    --metadata metadata.json
```

Output: Text table showing counts, min/max/avg durations, totals

### Generate Static PNG Charts

```bash
python3 snaptrace_analyzer/main.py visualize \
    --data profiling_data.bin \
    --metadata metadata.json \
    --output visualizations/
```

Output: 4 PNG files (timeline, statistics, CPU, distribution)

### Generate Interactive HTML Dashboard

```bash
python3 snaptrace_analyzer/main.py interactive \
    --data profiling_data.bin \
    --metadata metadata.json \
    --output interactive_charts/
```

Output: 5 HTML files with zoom, pan, hover, and filtering

### Generate HTML Report

```bash
python3 snaptrace_analyzer/main.py analyze \
    --data profiling_data.bin \
    --metadata metadata.json \
    --output report.html
```

Output: Single HTML report with all analysis and charts

---

## What Each Visualization Shows

| Chart | Best For | Key Feature |
|-------|----------|------------|
| **Timeline** | Seeing execution order & timing | Zoom into specific time windows |
| **Statistics** | Comparing event metrics | Counts, durations, totals |
| **CPU Util** | System load analysis | Time slider to select periods |
| **Distribution** | Finding outliers & jitter | Histogram of durations |
| **Report** | Sharing results | PDF-friendly format |

---

## Interactive Controls Cheat Sheet

```
🔍 ZOOM
  • Drag to create zoom box
  • Scroll wheel to zoom
  • Double-click to reset

✋ PAN
  • Shift + Drag = pan left/right

👁️  TOGGLE
  • Click legend items to show/hide events
  • Double-click event to isolate it

📊 HOVER
  • Move mouse over data for details

💾 EXPORT
  • Camera icon in top-right to save as PNG

⟲ RESET
  • Double-click chart to reset view
```

---

## Directory Structure

```
test_app/
├── profiling_data.bin              # Generated binary data
├── metadata.json                   # Event mappings
├── visualizations/                 # Static PNG files
│   ├── timeline.png
│   ├── statistics.png
│   ├── cpu_utilization.png
│   └── distribution.png
└── interactive_charts/             # Interactive HTML dashboards
    ├── dashboard.html              # START HERE!
    ├── interactive_timeline.html
    ├── interactive_statistics.html
    ├── interactive_cpu_utilization.html
    └── interactive_distribution.html
```

---

## Common Workflows

### Find Slowest Events
1. Open `interactive_statistics.html`
2. Look at "Average Duration" chart
3. Scroll right to see slower events
4. Click to zoom on those events

### Check For Jitter
1. Open `interactive_distribution.html`
2. Look for event with narrow histogram = consistent
3. Look for event with wide histogram = variable
4. Zoom into histogram to see distribution details

### Analyze System Load
1. Open `interactive_cpu_utilization.html`
2. Drag range slider to focus on time period
3. Note average utilization %
4. Look for patterns (periodic, bursty, consistent)

### Debug Timing Issues
1. Open `interactive_timeline.html`
2. Zoom into problem time period
3. Toggle events in legend to isolate
4. Look for unexpected execution order
5. Check if events overlap (concurrent)

---

## Tips

- **Start with dashboard.html** - It has links to all charts
- **Zoom is your friend** - Use it to see details
- **Toggle events** - Hide clutter, focus on what matters
- **Hover often** - Get exact values on any data point
- **Save PNGs** - Use camera icon for reports/presentations

---

## Example Test Data

The included test app profiles realistic scenarios:
- 4 tasks at different periods (10ms, 50ms, 100ms, 200ms)
- 3 ISRs at different frequencies (1kHz, 100Hz, 10Hz)
- Variable workload (random duration tasks)
- Total: ~22,000 events over ~30 seconds

**Expected findings:**
- Fast ISRs dominate by count (~9500 events)
- Slow task dominates by time (~20ms duration)
- Variable task shows distribution of durations
- CPU utilization ~60-70% typical

---

## Next Steps

1. Explore the interactive charts
2. Try different zoom levels
3. Toggle events on/off
4. Look at the distributions
5. Check CPU utilization patterns

For detailed interpretation guide, see [VIEWING_RESULTS.md](VIEWING_RESULTS.md)

For integration with your own code, see [examples/README.md](examples/README.md)

For complete API documentation, see [snaptrace/README.md](snaptrace/README.md)
