"""
Interactive visualization and analysis using Plotly and Dash
Provides zooming, panning, and time-slice based filtering
"""

import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import List, Dict, Tuple, Optional
from snaptrace_analyzer import SnapTraceAnalyzer, EventDuration
from snaptrace_parser import (
    ST_TYPE_TASK_START, ST_TYPE_ISR_ENTRY, ST_TYPE_EVENT_START
)


class InteractiveVisualizer:
    """Create interactive Plotly visualizations with zoom and filtering"""

    # Color schemes (same as static visualizer for consistency)
    TASK_COLORS = {
        'Task_Fast': '#FF6B6B',
        'Task_Medium': '#4ECDC4',
        'Task_Slow': '#45B7D1',
        'Task_Variable': '#FFA07A',
    }

    ISR_COLORS = {
        'ISR_Timer_Fast': '#F08080',
        'ISR_Timer_Medium': '#FFB6C1',
        'ISR_Timer_Slow': '#DDA0DD',
    }

    EVENT_COLORS = {
        'SPI_Transfer': '#98D8C8',
        'I2C_Read': '#FFE66D',
        'Calculation': '#95E1D3',
    }

    @staticmethod
    def get_color(name: str) -> str:
        """Get color for an event by name"""
        if name in InteractiveVisualizer.TASK_COLORS:
            return InteractiveVisualizer.TASK_COLORS[name]
        if name in InteractiveVisualizer.ISR_COLORS:
            return InteractiveVisualizer.ISR_COLORS[name]
        if name in InteractiveVisualizer.EVENT_COLORS:
            return InteractiveVisualizer.EVENT_COLORS[name]
        return '#CCCCCC'

    @staticmethod
    def create_interactive_timeline(
        analyzer: SnapTraceAnalyzer,
        output_file: str = 'interactive_timeline.html',
        max_events: int = 50000
    ) -> None:
        """
        Create interactive Gantt chart with zoom/pan capabilities

        Features:
        - Hover to see event details
        - Click legend to show/hide event types
        - Drag to pan
        - Scroll to zoom
        - Double-click to reset view

        Args:
            analyzer: SnapTraceAnalyzer object
            output_file: Output HTML filename
            max_events: Maximum events to display
        """
        if not analyzer.paired_events:
            analyzer.pair_events()

        paired = analyzer.paired_events[:max_events]

        if not paired:
            print("No paired events to visualize")
            return

        # Find time range
        min_time = min(e.start_time for e in paired) / 1000.0  # Convert to µs
        max_time = max(e.end_time for e in paired) / 1000.0

        # Create figure
        fig = go.Figure()

        # Group events by name
        event_groups = {}
        for duration in paired:
            if duration.name not in event_groups:
                event_groups[duration.name] = []
            event_groups[duration.name].append(duration)

        # Add bars for each event
        y_pos = 0
        y_labels = []
        y_ticks = []
        color_map = {}

        for event_name in sorted(event_groups.keys()):
            events = event_groups[event_name]
            color = InteractiveVisualizer.get_color(event_name)
            color_map[event_name] = color

            start_times = []
            durations = []
            hover_texts = []

            for event in events:
                start_us = event.start_time / 1000.0 - min_time
                duration_us = event.duration / 1000.0

                start_times.append(start_us)
                durations.append(duration_us)
                hover_texts.append(
                    f"<b>{event.name}</b><br>"
                    f"Start: {event.start_time / 1000.0:.2f} µs<br>"
                    f"Duration: {duration_us:.2f} µs<br>"
                    f"ID: {event.event_id}"
                )

            fig.add_trace(go.Bar(
                x=durations,
                y=[event_name] * len(events),
                orientation='h',
                name=event_name,
                marker=dict(color=color, line=dict(color='rgba(0,0,0,0.2)', width=0.5)),
                base=start_times,
                hovertext=hover_texts,
                hoverinfo='text',
                showlegend=True,
                legendgroup=event_name,
            ))

            y_ticks.append(y_pos)
            y_labels.append(event_name)
            y_pos += 1

        # Update layout with interactive features
        fig.update_layout(
            title={
                'text': 'SnapTrace Interactive Timeline (Zoom/Pan Enabled)',
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis=dict(
                title='Time (microseconds)',
                type='linear',
                showgrid=True,
                gridwidth=1,
                gridcolor='rgba(128, 128, 128, 0.2)',
                zeroline=False,
            ),
            yaxis=dict(
                title='Events',
                showgrid=True,
                gridwidth=1,
                gridcolor='rgba(128, 128, 128, 0.2)',
            ),
            barmode='overlay',
            height=max(600, len(event_groups) * 80),
            width=1400,
            hovermode='closest',
            plot_bgcolor='rgba(240, 240, 240, 0.5)',
        )

        fig.write_html(output_file)
        print(f"Interactive timeline saved to {output_file}")

    @staticmethod
    def create_interactive_statistics(
        analyzer: SnapTraceAnalyzer,
        output_file: str = 'interactive_statistics.html'
    ) -> None:
        """
        Create interactive statistics dashboard with synchronized updates

        Features:
        - Hover for exact values
        - Click legend to toggle series
        - Zoom and pan on any subplot
        - Double-click to reset

        Args:
            analyzer: SnapTraceAnalyzer object
            output_file: Output HTML filename
        """
        if not analyzer.stats:
            analyzer.compute_statistics()

        df = analyzer.get_stats_dataframe()

        if df.empty:
            print("No statistics to visualize")
            return

        # Create subplot figure with 4 panels
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=(
                'Event Counts',
                'Average Duration (µs)',
                'Min/Max Duration (µs)',
                'Total Execution Time (µs)'
            )
        )

        # Plot 1: Event counts
        colors = [InteractiveVisualizer.get_color(name) for name in df['name']]
        fig.add_trace(
            go.Bar(
                x=df['name'],
                y=df['count'],
                marker=dict(color=colors),
                name='Count',
                hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>',
                showlegend=True
            ),
            row=1, col=1
        )

        # Plot 2: Average durations
        fig.add_trace(
            go.Bar(
                x=df['name'],
                y=df['avg_us'],
                marker=dict(color=colors),
                name='Avg Duration',
                hovertemplate='<b>%{x}</b><br>Avg: %{y:.2f} µs<extra></extra>',
                showlegend=False
            ),
            row=1, col=2
        )

        # Plot 3: Min/Max ranges
        fig.add_trace(
            go.Bar(
                x=df['name'],
                y=df['min_us'],
                marker=dict(color=colors, opacity=0.6),
                name='Min',
                hovertemplate='<b>%{x}</b><br>Min: %{y:.2f} µs<extra></extra>',
                showlegend=True
            ),
            row=2, col=1
        )

        fig.add_trace(
            go.Bar(
                x=df['name'],
                y=(df['max_us'] - df['min_us']),
                base=df['min_us'],
                marker=dict(color=colors, opacity=1.0),
                name='Range',
                hovertemplate='<b>%{x}</b><br>Max: %{customdata:.2f} µs<extra></extra>',
                customdata=df['max_us'],
                showlegend=False
            ),
            row=2, col=1
        )

        # Plot 4: Total times
        fig.add_trace(
            go.Bar(
                x=df['name'],
                y=df['total_us'],
                marker=dict(color=colors),
                name='Total Time',
                hovertemplate='<b>%{x}</b><br>Total: %{y:.2f} µs<extra></extra>',
                showlegend=False
            ),
            row=2, col=2
        )

        # Update axes labels
        fig.update_xaxes(title_text='Event Name', row=1, col=1)
        fig.update_yaxes(title_text='Count', row=1, col=1)

        fig.update_xaxes(title_text='Event Name', row=1, col=2)
        fig.update_yaxes(title_text='Duration (µs)', row=1, col=2)

        fig.update_xaxes(title_text='Event Name', row=2, col=1)
        fig.update_yaxes(title_text='Duration (µs)', row=2, col=1)

        fig.update_xaxes(title_text='Event Name', row=2, col=2)
        fig.update_yaxes(title_text='Duration (µs)', row=2, col=2)

        # Update layout
        fig.update_layout(
            title_text='SnapTrace Interactive Statistics Dashboard',
            height=900,
            width=1400,
            hovermode='closest',
            plot_bgcolor='rgba(240, 240, 240, 0.5)',
            showlegend=True,
        )

        fig.write_html(output_file)
        print(f"Interactive statistics saved to {output_file}")

    @staticmethod
    def create_interactive_cpu_utilization(
        analyzer: SnapTraceAnalyzer,
        output_file: str = 'interactive_cpu_utilization.html',
        time_slice_us: int = 1000
    ) -> None:
        """
        Create interactive CPU utilization graph with time selection

        Features:
        - Hover to see utilization at specific time
        - Select time ranges by dragging
        - Zoom to analyze specific periods
        - Pan across timeline

        Args:
            analyzer: SnapTraceAnalyzer object
            output_file: Output HTML filename
            time_slice_us: Time slice width in microseconds
        """
        df = analyzer.get_cpu_utilization(time_slice_us)

        if df.empty:
            print("No CPU utilization data to visualize")
            return

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=df['time_us'],
            y=df['utilization_percent'],
            mode='lines',
            name='CPU Utilization',
            line=dict(color='#4ECDC4', width=2),
            fill='tozeroy',
            fillcolor='rgba(78, 205, 196, 0.2)',
            hovertemplate='<b>Time: %{x:.2f} µs</b><br>Utilization: %{y:.1f}%<extra></extra>',
        ))

        fig.update_layout(
            title={
                'text': f'CPU Utilization (Time Slice: {time_slice_us}µs)',
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis=dict(
                title='Time (microseconds)',
                showgrid=True,
                gridwidth=1,
                gridcolor='rgba(128, 128, 128, 0.2)',
            ),
            yaxis=dict(
                title='CPU Utilization (%)',
                range=[0, 100],
                showgrid=True,
                gridwidth=1,
                gridcolor='rgba(128, 128, 128, 0.2)',
            ),
            hovermode='x unified',
            height=500,
            width=1400,
            plot_bgcolor='rgba(240, 240, 240, 0.5)',
        )

        # Add range slider for time selection
        fig.update_xaxes(
            rangeslider=dict(visible=True, thickness=0.05),
            type='linear'
        )

        fig.write_html(output_file)
        print(f"Interactive CPU utilization saved to {output_file}")

    @staticmethod
    def create_interactive_distribution(
        analyzer: SnapTraceAnalyzer,
        output_file: str = 'interactive_distribution.html'
    ) -> None:
        """
        Create interactive distribution histograms

        Features:
        - Hover for bin statistics
        - Zoom to specific ranges
        - Pan across histogram
        - Toggle between events

        Args:
            analyzer: SnapTraceAnalyzer object
            output_file: Output HTML filename
        """
        if not analyzer.stats:
            analyzer.compute_statistics()

        stats = analyzer.stats
        if not stats:
            print("No statistics to visualize")
            return

        fig = go.Figure()

        for name, stat in sorted(stats.items()):
            durations_us = [d / 1000.0 for d in stat.durations]

            color = InteractiveVisualizer.get_color(name)

            fig.add_trace(go.Histogram(
                x=durations_us,
                name=name,
                marker=dict(color=color, opacity=0.7),
                nbinsx=30,
                hovertemplate='<b>%{fullData.name}</b><br>Duration: %{x:.2f} µs<br>Count: %{y}<extra></extra>',
                visible=True
            ))

        fig.update_layout(
            title={
                'text': 'Event Duration Distribution (Interactive)',
                'x': 0.5,
                'xanchor': 'center'
            },
            xaxis=dict(
                title='Duration (microseconds)',
                showgrid=True,
                gridwidth=1,
                gridcolor='rgba(128, 128, 128, 0.2)',
            ),
            yaxis=dict(
                title='Frequency',
                showgrid=True,
                gridwidth=1,
                gridcolor='rgba(128, 128, 128, 0.2)',
            ),
            barmode='overlay',
            hovermode='x unified',
            height=600,
            width=1400,
            plot_bgcolor='rgba(240, 240, 240, 0.5)',
            legend=dict(
                x=1.02,
                y=1,
                xanchor='left',
                yanchor='top'
            )
        )

        fig.write_html(output_file)
        print(f"Interactive distribution saved to {output_file}")

    @staticmethod
    def generate_interactive_dashboard(
        analyzer: SnapTraceAnalyzer,
        output_file: str = 'dashboard.html',
        time_slice_us: int = 1000
    ) -> None:
        """
        Generate complete interactive dashboard with all charts

        Args:
            analyzer: SnapTraceAnalyzer object
            output_file: Output HTML filename
            time_slice_us: Time slice for CPU utilization
        """
        analyzer.pair_events()
        analyzer.compute_statistics()

        print(f"Generating interactive dashboard: {output_file}")

        InteractiveVisualizer.create_interactive_timeline(analyzer)
        InteractiveVisualizer.create_interactive_statistics(analyzer)
        InteractiveVisualizer.create_interactive_cpu_utilization(analyzer, time_slice_us=time_slice_us)
        InteractiveVisualizer.create_interactive_distribution(analyzer)

        # Create main dashboard HTML that links to all charts
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SnapTrace Interactive Dashboard</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
        }}
        .header p {{
            margin: 10px 0 0 0;
            font-size: 1.1em;
            opacity: 0.9;
        }}
        .container {{
            max-width: 1500px;
            margin: 0 auto;
        }}
        .chart-section {{
            background: white;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .chart-section h2 {{
            color: #333;
            margin-top: 0;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }}
        .chart-link {{
            display: inline-block;
            margin-top: 10px;
            padding: 12px 24px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            transition: background 0.3s;
        }}
        .chart-link:hover {{
            background: #764ba2;
        }}
        .info {{
            background: #e3f2fd;
            border-left: 4px solid #2196F3;
            padding: 15px;
            border-radius: 4px;
            margin-bottom: 20px;
        }}
        .info strong {{
            color: #1976D2;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>SnapTrace Interactive Dashboard</h1>
            <p>Zoom, pan, and explore profiling data in real-time</p>
        </div>

        <div class="chart-section">
            <h2>🎯 Interactive Features</h2>
            <div class="info">
                <strong>💡 Tips:</strong>
                <ul>
                    <li><strong>Zoom:</strong> Scroll wheel or drag to select area</li>
                    <li><strong>Pan:</strong> Click and drag on the chart</li>
                    <li><strong>Filter:</strong> Click legend items to show/hide events</li>
                    <li><strong>Reset:</strong> Double-click to reset zoom</li>
                    <li><strong>Hover:</strong> Move mouse over data for details</li>
                </ul>
            </div>
        </div>

        <div class="chart-section">
            <h2>📊 Timeline Visualization</h2>
            <p>Gantt chart showing event execution over time. Hover for details, zoom into specific time ranges.</p>
            <a href="interactive_timeline.html" class="chart-link">📈 Open Interactive Timeline</a>
        </div>

        <div class="chart-section">
            <h2>📉 Statistics Dashboard</h2>
            <p>Four synchronized charts showing counts, durations, ranges, and totals. Zoom on any subplot.</p>
            <a href="interactive_statistics.html" class="chart-link">📊 Open Statistics Dashboard</a>
        </div>

        <div class="chart-section">
            <h2>⚡ CPU Utilization</h2>
            <p>Time-series plot of CPU activity. Use the range slider to focus on specific time windows.</p>
            <a href="interactive_cpu_utilization.html" class="chart-link">⚙️ Open CPU Utilization</a>
        </div>

        <div class="chart-section">
            <h2>📋 Duration Distribution</h2>
            <p>Histograms of event durations. Toggle events to compare distributions.</p>
            <a href="interactive_distribution.html" class="chart-link">📌 Open Distribution</a>
        </div>

        <div class="chart-section">
            <h2>ℹ️ About This Dashboard</h2>
            <p>
                This interactive dashboard is powered by <strong>Plotly</strong>, providing rich interactivity
                including zooming, panning, filtering, and hover details. All visualizations support standard
                Plotly interactions:
            </p>
            <ul>
                <li>🔍 <strong>Zoom:</strong> Drag to create zoom box, or use scroll wheel</li>
                <li>✋ <strong>Pan:</strong> Hold Shift and drag to pan</li>
                <li>👁️ <strong>Toggle Series:</strong> Click legend items</li>
                <li>⟲ <strong>Reset:</strong> Double-click plot area</li>
                <li>💾 <strong>Download:</strong> Camera icon in top-right</li>
            </ul>
        </div>
    </div>
</body>
</html>
"""

        with open(output_file, 'w') as f:
            f.write(html)

        print(f"Interactive dashboard index created: {output_file}")
