# How to View SnapTrace Analysis Results

After running the analyzer, you'll have several types of visualizations available. Here's a complete guide to viewing them.

## Quick Start

### View Interactive Visualizations (Recommended)

```bash
cd test_app

# Open the main dashboard in your web browser
open interactive_charts/dashboard.html
# or on Linux:
xdg-open interactive_charts/dashboard.html
```

The dashboard will open showing links to all interactive charts!

### View Static Visualizations

```bash
# Open the PNG visualizations
open visualizations/timeline.png
open visualizations/statistics.png
open visualizations/cpu_utilization.png
open visualizations/distribution.png
```

---

## Understanding the Results

### 1. Interactive Timeline (`interactive_timeline.html`)

**What it shows:** Gantt chart of all profiled events over time

**How to interact:**
- 🔍 **Zoom in**: Drag a box around the time period you want to zoom into
- ✋ **Pan**: Hold Shift and drag to move left/right
- 👁️ **Toggle events**: Click event names in legend to show/hide them
- ⟲ **Reset**: Double-click chart to reset zoom
- 📊 **Hover**: Move mouse over events to see details
  - Event name
  - Duration in microseconds
  - Start time
  - Event ID

**Typical insights:**
- Which events are taking the most time?
- Are there periodic patterns?
- Do tasks overlap (concurrent execution)?
- What's the overall timeline?

**Example:** Zoom into a 1-second window to see fine-grained task execution patterns.

---

### 2. Statistics Dashboard (`interactive_statistics.html`)

**What it shows:** Four synchronized charts:

1. **Event Counts** (top-left)
   - How many times each event occurred
   - Shows frequency of execution

2. **Average Duration** (top-right)
   - Mean execution time for each event
   - Good for understanding typical performance

3. **Min/Max Range** (bottom-left)
   - Range bars showing min/max durations
   - Identifies outliers and variability
   - Wider bar = more variation

4. **Total Execution Time** (bottom-right)
   - Sum of all execution times
   - Shows which events dominate the CPU

**How to interact:**
- All charts are synchronized
- Zoom on one chart affects all
- Click legend to toggle events
- Hover for exact values

**Typical insights:**
- Which events are most frequent?
- Which events are slowest on average?
- Which events have the most jitter (variability)?
- What's the total CPU time per event?

**Example:**
- If "ISR_Timer_Fast" appears 9500 times but takes little time each
- While "Task_Slow" appears only 14 times but takes 20ms each
- You can see the CPU is dominated by fast frequent events, with occasional slow tasks

---

### 3. CPU Utilization (`interactive_cpu_utilization.html`)

**What it shows:** Percentage of time system is actively executing profiled events

**How to interact:**
- 📊 **Range slider** at bottom: Drag to select specific time window
- 🔍 **Zoom**: Scroll wheel to zoom into specific times
- ✋ **Pan**: Shift+drag to move across timeline
- 👁️ **Hover**: Shows utilization % at any point in time

**What the graph means:**
- **High utilization** (near 100%): System is busy
- **Low utilization**: System is idle/sleeping
- **Sawtooth pattern**: Periodic tasks starting/stopping
- **Flat high line**: Continuous work (no idle time)

**Typical insights:**
- When is the system busiest?
- Are there idle periods for power saving?
- What's the average utilization?
- Do you have consistent load or bursty?

**Example:**
- If you see 70% utilization, 70% of the profiling window had active execution
- Spikes up to 100% mean all profiled work is active
- Dips down mean waiting for I/O or sleeping

---

### 4. Distribution Histograms (`interactive_distribution.html`)

**What it shows:** Duration distribution for each event type

**How to interact:**
- 👁️ **Toggle events**: Click legend to show/hide individual event types
- 🔍 **Zoom**: Drag on histogram to zoom into specific duration ranges
- ✋ **Pan**: Shift+drag to pan across durations
- 📊 **Hover**: Shows count in each bin
- ⟲ **Reset**: Double-click to reset zoom

**What the histogram means:**
- **Narrow bell curve** = Consistent duration (good, predictable)
- **Wide/flat** = Variable duration (may indicate jitter)
- **Multiple peaks** = Different execution paths
- **Long tail to the right** = Some outliers taking longer

**Typical insights:**
- Is execution time consistent?
- How much jitter/variance is there?
- Are there outliers exceeding expected time?
- Do different events have different patterns?

**Example:**
```
If ISR_Timer_Fast histogram is:
  50-55µs: ████████████████ (100 events)
  55-60µs: ██████ (30 events)
  200-250µs: █ (1 event) <- outlier, maybe cache miss?

This shows mostly consistent ~50µs, but one anomaly
```

---

### 5. Static PNG Charts

If you prefer traditional static visualizations, the PNG files are also available:

- `visualizations/timeline.png`: Non-interactive Gantt chart
- `visualizations/statistics.png`: 4-panel static charts
- `visualizations/cpu_utilization.png`: Static utilization line
- `visualizations/distribution.png`: Static histograms

Good for:
- Printing or embedding in reports
- Sharing with team members who can't use HTML
- Quick reference (no interaction needed)
- Including in presentations

---

## Workflow Examples

### Example 1: Find Performance Bottleneck

```
1. Open interactive_statistics.html
2. Look for events with high "Total Execution Time"
3. Click that event in legend to isolate it
4. Go to interactive_distribution.html
5. Check if duration is consistent or varies
6. Go to interactive_timeline.html
7. Zoom into timeline to see where it appears
8. Identify if correlated with other events
```

### Example 2: Analyze Real-Time Compliance

```
1. Open interactive_distribution.html
2. Look for "Task_X" histogram
3. Check if all durations are within spec
4. If outliers exist, note the times
5. Go to interactive_timeline.html
6. Zoom to those specific times
7. Check what else was running (contention?)
```

### Example 3: Optimize System Load

```
1. Open interactive_cpu_utilization.html
2. Check overall average utilization
3. Look for periods of idle (waste)
4. Note busy periods
5. Go to statistics.html
6. See which events dominate
7. Consider offloading or optimizing
```

### Example 4: Verify Task Scheduling

```
1. Open interactive_timeline.html
2. Zoom into 100-200ms window
3. Check task execution order
4. Verify no priority inversions
5. Look for unexpected blocking
```

---

## Interpreting Test App Results

The test application generates realistic data with:

- **Task_Fast**: 299 occurrences, 2ms work, 10ms period
- **Task_Medium**: 59 occurrences, 5ms work, 50ms period
- **Task_Slow**: 14 occurrences, 20ms work, 200ms period
- **Task_Variable**: 99 occurrences, 1-10ms random work, 100ms period
- **ISR_Timer_Fast**: 9516 occurrences, 50µs work, 1kHz
- **ISR_Timer_Medium**: 1027 occurrences, 200µs work, 100Hz
- **ISR_Timer_Slow**: 105 occurrences, 500µs work, 10Hz

**Expected observations:**
1. ISR_Timer_Fast should dominate by count but not time
2. Task_Slow should be visible as long horizontal bars
3. Total execution shows Task_Fast and Task_Variable taking most time
4. CPU utilization should be relatively consistent
5. Distribution should show tight clustering for deterministic tasks

---

## File Locations

After running analysis, check these directories:

```
test_app/
├── visualizations/           # Static PNG charts
│   ├── timeline.png         # Gantt chart
│   ├── statistics.png       # 4-panel stats
│   ├── cpu_utilization.png  # Utilization line
│   └── distribution.png     # Histograms
│
└── interactive_charts/       # Interactive Plotly dashboards
    ├── dashboard.html       # Main index (START HERE!)
    ├── interactive_timeline.html
    ├── interactive_statistics.html
    ├── interactive_cpu_utilization.html
    └── interactive_distribution.html
```

---

## Troubleshooting

### "Can't open HTML file in browser"

Try these approaches:
```bash
# On macOS
open test_app/interactive_charts/dashboard.html

# On Linux
xdg-open test_app/interactive_charts/dashboard.html

# On Windows (PowerShell)
start test_app/interactive_charts/dashboard.html

# Or just drag the HTML file into your browser
```

### "Chart is blank or shows error"

- Make sure you've generated the data: `cd test_app && ./test_app`
- Make sure you've run the analyzer: `python3 ../snaptrace_analyzer/main.py interactive ...`
- Check file sizes aren't 0 bytes
- Try a different browser (Chrome, Firefox, Safari all work)

### "Can't see details when hovering"

- Make sure you're hovering over the actual data points (bars, lines, etc.)
- Try zooming in to see more detail
- Check browser console for errors (F12 Dev Tools)

### "Files are too large (~5MB each)"

This is normal - Plotly embeds all data in the HTML file. Benefits:
- No external dependencies
- Can be emailed or shared easily
- Works offline
- Self-contained

If file size is an issue, use the static PNG files instead.

---

## Using Results in Reports

### For Management
- Use the CPU Utilization chart to show system efficiency
- Use Statistics chart to highlight slowest/most frequent events
- Use Timeline to show typical execution pattern

### For Engineers
- Use Distribution to validate timing consistency
- Use Timeline to diagnose race conditions
- Use Statistics to identify optimization targets

### For Documentation
- Export individual charts as PNG (camera icon in toolbar)
- Include benchmark results
- Show before/after comparisons
- Document configuration and system details

---

## Next Steps

1. **Explore the data** - Open each HTML file and zoom around
2. **Identify bottlenecks** - Look for slow or frequent events
3. **Validate assumptions** - Check if system behaves as expected
4. **Optimize** - Make changes and re-profile
5. **Compare** - Run analyzer again and compare results

See the main [README.md](README.md) and [examples/README.md](examples/README.md) for more information about profiling your own applications.
