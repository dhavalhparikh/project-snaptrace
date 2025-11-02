"""
Visualization for SnapTrace profiling data
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.dates import DateFormatter
import pandas as pd
from typing import List, Dict, Optional
from snaptrace_analyzer import SnapTraceAnalyzer, EventDuration
from snaptrace_parser import (
    ST_TYPE_TASK_START, ST_TYPE_ISR_ENTRY, ST_TYPE_EVENT_START
)


class SnapTraceVisualizer:
    """Creates visualizations of profiling data"""

    # Color schemes for different event types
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
        if name in SnapTraceVisualizer.TASK_COLORS:
            return SnapTraceVisualizer.TASK_COLORS[name]
        if name in SnapTraceVisualizer.ISR_COLORS:
            return SnapTraceVisualizer.ISR_COLORS[name]
        if name in SnapTraceVisualizer.EVENT_COLORS:
            return SnapTraceVisualizer.EVENT_COLORS[name]
        return '#CCCCCC'

    @staticmethod
    def plot_timeline(
        analyzer: SnapTraceAnalyzer,
        output_file: str = 'timeline.png',
        max_events: int = 10000
    ) -> None:
        """
        Create a Gantt-style timeline visualization

        Args:
            analyzer: SnapTraceAnalyzer object
            output_file: Output PNG filename
            max_events: Maximum events to plot (for performance)
        """
        if not analyzer.paired_events:
            analyzer.pair_events()

        paired = analyzer.paired_events[:max_events]

        if not paired:
            print("No paired events to visualize")
            return

        # Group events by name for y-axis
        event_groups = {}
        group_order = []
        for duration in paired:
            if duration.name not in event_groups:
                event_groups[duration.name] = []
                group_order.append(duration.name)
            event_groups[duration.name].append(duration)

        # Create figure
        fig, ax = plt.subplots(figsize=(16, max(6, len(event_groups) * 0.5)))

        # Plot bars
        y_pos = 0
        y_labels = []
        y_ticks = []

        # Convert to microseconds for readability
        min_time = min(e.start_time for e in paired) / 1000.0
        max_time = max(e.end_time for e in paired) / 1000.0

        for name in group_order:
            for duration in event_groups[name]:
                start_us = duration.start_time / 1000.0 - min_time
                width_us = duration.duration / 1000.0

                color = SnapTraceVisualizer.get_color(name)
                ax.barh(y_pos, width_us, left=start_us, height=0.8, color=color, edgecolor='black', linewidth=0.5)

                y_pos += 1

            y_ticks.append(y_pos - 1 - len(event_groups[name]) / 2)
            y_labels.append(name)

        # Configure axes
        ax.set_yticks(y_ticks)
        ax.set_yticklabels(y_labels)
        ax.set_xlabel('Time (microseconds)')
        ax.set_title('SnapTrace Timeline Visualization')
        ax.grid(True, alpha=0.3, axis='x')

        # Set x-axis limits
        ax.set_xlim(0, max_time - min_time)

        # Invert y-axis for top-to-bottom reading
        ax.invert_yaxis()

        plt.tight_layout()
        plt.savefig(output_file, dpi=100)
        print(f"Timeline saved to {output_file}")
        plt.close()

    @staticmethod
    def plot_statistics(
        analyzer: SnapTraceAnalyzer,
        output_file: str = 'statistics.png'
    ) -> None:
        """
        Create bar charts of statistics

        Args:
            analyzer: SnapTraceAnalyzer object
            output_file: Output PNG filename
        """
        if not analyzer.stats:
            analyzer.compute_statistics()

        df = analyzer.get_stats_dataframe()

        if df.empty:
            print("No statistics to visualize")
            return

        # Create subplots
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('SnapTrace Statistics', fontsize=16)

        # Plot 1: Event counts
        ax = axes[0, 0]
        colors = [SnapTraceVisualizer.get_color(name) for name in df['name']]
        ax.bar(range(len(df)), df['count'], color=colors)
        ax.set_xticks(range(len(df)))
        ax.set_xticklabels(df['name'], rotation=45, ha='right')
        ax.set_ylabel('Count')
        ax.set_title('Event Counts')
        ax.grid(True, alpha=0.3, axis='y')

        # Plot 2: Average durations
        ax = axes[0, 1]
        ax.bar(range(len(df)), df['avg_us'], color=colors)
        ax.set_xticks(range(len(df)))
        ax.set_xticklabels(df['name'], rotation=45, ha='right')
        ax.set_ylabel('Duration (µs)')
        ax.set_title('Average Duration')
        ax.grid(True, alpha=0.3, axis='y')

        # Plot 3: Min/Max ranges
        ax = axes[1, 0]
        x = range(len(df))
        ax.bar(x, df['min_us'], label='Min', color='lightblue', alpha=0.7)
        ax.bar(x, (df['max_us'] - df['min_us']), bottom=df['min_us'],
               label='Range', color='orange', alpha=0.7)
        ax.set_xticks(x)
        ax.set_xticklabels(df['name'], rotation=45, ha='right')
        ax.set_ylabel('Duration (µs)')
        ax.set_title('Min/Max Duration')
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')

        # Plot 4: Total time
        ax = axes[1, 1]
        ax.bar(range(len(df)), df['total_us'], color=colors)
        ax.set_xticks(range(len(df)))
        ax.set_xticklabels(df['name'], rotation=45, ha='right')
        ax.set_ylabel('Total Time (µs)')
        ax.set_title('Total Execution Time')
        ax.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        plt.savefig(output_file, dpi=100)
        print(f"Statistics chart saved to {output_file}")
        plt.close()

    @staticmethod
    def plot_cpu_utilization(
        analyzer: SnapTraceAnalyzer,
        output_file: str = 'cpu_utilization.png',
        time_slice_us: int = 1000
    ) -> None:
        """
        Plot CPU utilization over time

        Args:
            analyzer: SnapTraceAnalyzer object
            output_file: Output PNG filename
            time_slice_us: Time slice width in microseconds
        """
        df = analyzer.get_cpu_utilization(time_slice_us)

        if df.empty:
            print("No CPU utilization data to visualize")
            return

        fig, ax = plt.subplots(figsize=(14, 6))

        ax.plot(df['time_us'], df['utilization_percent'], linewidth=2, color='#4ECDC4')
        ax.fill_between(df['time_us'], df['utilization_percent'], alpha=0.3, color='#4ECDC4')

        ax.set_xlabel('Time (microseconds)')
        ax.set_ylabel('CPU Utilization (%)')
        ax.set_title(f'CPU Utilization (Time Slice: {time_slice_us}µs)')
        ax.set_ylim(0, 100)
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(output_file, dpi=100)
        print(f"CPU utilization chart saved to {output_file}")
        plt.close()

    @staticmethod
    def plot_distribution(
        analyzer: SnapTraceAnalyzer,
        output_file: str = 'distribution.png'
    ) -> None:
        """
        Create histograms of event duration distributions

        Args:
            analyzer: SnapTraceAnalyzer object
            output_file: Output PNG filename
        """
        if not analyzer.stats:
            analyzer.compute_statistics()

        stats = analyzer.stats
        if not stats:
            print("No statistics to visualize")
            return

        n_plots = len(stats)
        cols = 2
        rows = (n_plots + cols - 1) // cols

        fig, axes = plt.subplots(rows, cols, figsize=(14, 5 * rows))
        if n_plots == 1:
            axes = [axes]
        else:
            axes = axes.flatten()

        for idx, (name, stat) in enumerate(sorted(stats.items())):
            if idx >= len(axes):
                break

            ax = axes[idx]
            durations_us = [d / 1000.0 for d in stat.durations]

            color = SnapTraceVisualizer.get_color(name)
            ax.hist(durations_us, bins=30, color=color, edgecolor='black', alpha=0.7)
            ax.set_xlabel('Duration (µs)')
            ax.set_ylabel('Frequency')
            ax.set_title(f'Distribution: {name} (n={len(durations_us)})')
            ax.grid(True, alpha=0.3, axis='y')

        # Hide unused subplots
        for idx in range(n_plots, len(axes)):
            axes[idx].set_visible(False)

        plt.tight_layout()
        plt.savefig(output_file, dpi=100)
        print(f"Distribution histograms saved to {output_file}")
        plt.close()
