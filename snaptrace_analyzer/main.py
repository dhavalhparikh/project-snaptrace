#!/usr/bin/env python3
"""
SnapTrace Analyzer - Main CLI entry point
"""

import argparse
import sys
from pathlib import Path

from snaptrace_parser import parse_profiling_data
from snaptrace_analyzer import SnapTraceAnalyzer
from snaptrace_visualizer import SnapTraceVisualizer
from snaptrace_interactive import InteractiveVisualizer


def main():
    parser = argparse.ArgumentParser(
        description='SnapTrace Profiling Data Analyzer'
    )

    subparsers = parser.add_subparsers(dest='command', help='Commands')

    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze profiling data')
    analyze_parser.add_argument(
        '--data', '-d',
        required=True,
        help='Path to profiling_data.bin'
    )
    analyze_parser.add_argument(
        '--metadata', '-m',
        required=True,
        help='Path to metadata.json'
    )
    analyze_parser.add_argument(
        '--output', '-o',
        default='report.html',
        help='Output report filename (default: report.html)'
    )
    analyze_parser.add_argument(
        '--timestamp-bits',
        type=int,
        default=32,
        choices=[32, 64],
        help='Timestamp width (default: 32)'
    )

    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Print statistics')
    stats_parser.add_argument(
        '--data', '-d',
        required=True,
        help='Path to profiling_data.bin'
    )
    stats_parser.add_argument(
        '--metadata', '-m',
        required=True,
        help='Path to metadata.json'
    )
    stats_parser.add_argument(
        '--csv',
        help='Export to CSV file'
    )
    stats_parser.add_argument(
        '--timestamp-bits',
        type=int,
        default=32,
        choices=[32, 64],
        help='Timestamp width (default: 32)'
    )

    # Visualize command
    viz_parser = subparsers.add_parser('visualize', help='Create visualizations')
    viz_parser.add_argument(
        '--data', '-d',
        required=True,
        help='Path to profiling_data.bin'
    )
    viz_parser.add_argument(
        '--metadata', '-m',
        required=True,
        help='Path to metadata.json'
    )
    viz_parser.add_argument(
        '--output', '-o',
        default='.',
        help='Output directory (default: current directory)'
    )
    viz_parser.add_argument(
        '--timeline',
        action='store_true',
        default=True,
        help='Generate timeline (default: True)'
    )
    viz_parser.add_argument(
        '--no-timeline',
        action='store_false',
        dest='timeline',
        help='Skip timeline'
    )
    viz_parser.add_argument(
        '--statistics',
        action='store_true',
        default=True,
        help='Generate statistics charts (default: True)'
    )
    viz_parser.add_argument(
        '--no-statistics',
        action='store_false',
        dest='statistics',
        help='Skip statistics'
    )
    viz_parser.add_argument(
        '--cpu-util',
        action='store_true',
        default=True,
        help='Generate CPU utilization (default: True)'
    )
    viz_parser.add_argument(
        '--no-cpu-util',
        action='store_false',
        dest='cpu_util',
        help='Skip CPU utilization'
    )
    viz_parser.add_argument(
        '--distribution',
        action='store_true',
        default=True,
        help='Generate distribution histograms (default: True)'
    )
    viz_parser.add_argument(
        '--no-distribution',
        action='store_false',
        dest='distribution',
        help='Skip distribution histograms'
    )
    viz_parser.add_argument(
        '--timestamp-bits',
        type=int,
        default=32,
        choices=[32, 64],
        help='Timestamp width (default: 32)'
    )

    # Interactive command
    interactive_parser = subparsers.add_parser('interactive', help='Generate interactive Plotly visualizations')
    interactive_parser.add_argument(
        '--data', '-d',
        required=True,
        help='Path to profiling_data.bin'
    )
    interactive_parser.add_argument(
        '--metadata', '-m',
        required=True,
        help='Path to metadata.json'
    )
    interactive_parser.add_argument(
        '--output', '-o',
        default='.',
        help='Output directory for interactive charts (default: current directory)'
    )
    interactive_parser.add_argument(
        '--timestamp-bits',
        type=int,
        default=32,
        choices=[32, 64],
        help='Timestamp width (default: 32)'
    )
    interactive_parser.add_argument(
        '--time-slice',
        type=int,
        default=1000,
        help='Time slice width in microseconds for CPU utilization (default: 1000)'
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    try:
        if args.command == 'analyze':
            return cmd_analyze(args)
        elif args.command == 'stats':
            return cmd_stats(args)
        elif args.command == 'visualize':
            return cmd_visualize(args)
        elif args.command == 'interactive':
            return cmd_interactive(args)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    return 0


def cmd_stats(args):
    """Execute stats command"""
    print(f"Loading data from {args.data}...")
    events, metadata = parse_profiling_data(
        args.data,
        args.metadata,
        timestamp_bits=args.timestamp_bits
    )

    analyzer = SnapTraceAnalyzer(events, metadata)
    analyzer.compute_statistics()

    # Print statistics table
    df = analyzer.get_stats_dataframe()
    print("\n" + "="*80)
    print("SnapTrace Statistics Summary")
    print("="*80)
    print(df.to_string(index=False))
    print("="*80)

    # Export to CSV if requested
    if args.csv:
        analyzer.export_csv(args.csv)

    print(f"\nTotal events processed: {len(events)}")
    print(f"Paired event pairs: {len(analyzer.paired_events)}")

    return 0


def cmd_visualize(args):
    """Execute visualize command"""
    print(f"Loading data from {args.data}...")
    events, metadata = parse_profiling_data(
        args.data,
        args.metadata,
        timestamp_bits=args.timestamp_bits
    )

    analyzer = SnapTraceAnalyzer(events, metadata)

    # Create output directory if needed
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Generating visualizations in {output_dir}/...")

    if args.timeline:
        analyzer.pair_events()
        SnapTraceVisualizer.plot_timeline(
            analyzer,
            output_file=str(output_dir / 'timeline.png')
        )

    if args.statistics:
        analyzer.compute_statistics()
        SnapTraceVisualizer.plot_statistics(
            analyzer,
            output_file=str(output_dir / 'statistics.png')
        )

    if args.cpu_util:
        SnapTraceVisualizer.plot_cpu_utilization(
            analyzer,
            output_file=str(output_dir / 'cpu_utilization.png'),
            time_slice_us=1000
        )

    if args.distribution:
        analyzer.compute_statistics()
        SnapTraceVisualizer.plot_distribution(
            analyzer,
            output_file=str(output_dir / 'distribution.png')
        )

    print(f"\nVisualization complete!")
    print(f"Files saved to {output_dir}/")

    return 0


def cmd_analyze(args):
    """Execute analyze command (full report)"""
    print(f"Loading data from {args.data}...")
    events, metadata = parse_profiling_data(
        args.data,
        args.metadata,
        timestamp_bits=args.timestamp_bits
    )

    analyzer = SnapTraceAnalyzer(events, metadata)

    print("Analyzing...")
    analyzer.pair_events()
    analyzer.compute_statistics()

    # Generate all visualizations
    output_dir = Path(args.output).parent
    output_basename = Path(args.output).stem

    SnapTraceVisualizer.plot_timeline(
        analyzer,
        output_file=str(output_dir / f'{output_basename}_timeline.png')
    )
    SnapTraceVisualizer.plot_statistics(
        analyzer,
        output_file=str(output_dir / f'{output_basename}_statistics.png')
    )
    SnapTraceVisualizer.plot_cpu_utilization(
        analyzer,
        output_file=str(output_dir / f'{output_basename}_cpu_utilization.png')
    )
    SnapTraceVisualizer.plot_distribution(
        analyzer,
        output_file=str(output_dir / f'{output_basename}_distribution.png')
    )

    # Generate HTML report
    html = generate_html_report(analyzer, metadata)
    with open(args.output, 'w') as f:
        f.write(html)

    print(f"Report generated: {args.output}")
    return 0


def generate_html_report(analyzer: SnapTraceAnalyzer, metadata: dict) -> str:
    """Generate HTML report"""
    df = analyzer.get_stats_dataframe()

    html_table = df.to_html(index=False, float_format=lambda x: f'{x:.2f}')

    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>SnapTrace Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        h1 {{ color: #333; }}
        h2 {{ color: #666; margin-top: 30px; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        th {{ background-color: #4ECDC4; color: white; }}
        tr:nth-child(even) {{ background-color: #f9f9f9; }}
        .summary {{ background-color: #f0f0f0; padding: 15px; border-radius: 5px; }}
    </style>
</head>
<body>
    <h1>SnapTrace Profiling Report</h1>

    <div class="summary">
        <h2>Summary</h2>
        <p>Total Events: {len(analyzer.events)}</p>
        <p>Paired Events: {len(analyzer.paired_events)}</p>
        <p>Unique Event Types: {len(analyzer.stats)}</p>
    </div>

    <h2>Statistics</h2>
    {html_table}

    <h2>Visualizations</h2>
    <ul>
        <li><img src="./profiling_report_timeline.png" alt="Timeline" style="max-width: 100%; margin: 20px 0;"></li>
        <li><img src="./profiling_report_statistics.png" alt="Statistics" style="max-width: 100%; margin: 20px 0;"></li>
        <li><img src="./profiling_report_cpu_utilization.png" alt="CPU Utilization" style="max-width: 100%; margin: 20px 0;"></li>
        <li><img src="./profiling_report_distribution.png" alt="Distribution" style="max-width: 100%; margin: 20px 0;"></li>
    </ul>

</body>
</html>
"""
    return html


def cmd_interactive(args):
    """Execute interactive command"""
    print(f"Loading data from {args.data}...")
    events, metadata = parse_profiling_data(
        args.data,
        args.metadata,
        timestamp_bits=args.timestamp_bits
    )

    analyzer = SnapTraceAnalyzer(events, metadata)

    # Create output directory if needed
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Generating interactive visualizations in {output_dir}/...")

    # Generate interactive charts
    import os
    original_cwd = os.getcwd()
    os.chdir(output_dir)

    try:
        InteractiveVisualizer.generate_interactive_dashboard(
            analyzer,
            output_file='dashboard.html',
            time_slice_us=args.time_slice
        )
    finally:
        os.chdir(original_cwd)

    print(f"\nInteractive visualization complete!")
    print(f"Open '{output_dir}/dashboard.html' in your web browser to explore the data.")
    print(f"\nGenerated files:")
    print(f"  - dashboard.html (main dashboard index)")
    print(f"  - interactive_timeline.html (zoomable Gantt chart)")
    print(f"  - interactive_statistics.html (synchronized charts)")
    print(f"  - interactive_cpu_utilization.html (time-series with range slider)")
    print(f"  - interactive_distribution.html (histograms)")

    return 0


if __name__ == '__main__':
    sys.exit(main())
