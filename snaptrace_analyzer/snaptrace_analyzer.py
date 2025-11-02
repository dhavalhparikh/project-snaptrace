"""
Analysis and statistics for SnapTrace profiling data
"""

import pandas as pd
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, field
from collections import defaultdict
from snaptrace_parser import (
    Event, ST_TYPE_TASK_START, ST_TYPE_TASK_END,
    ST_TYPE_ISR_ENTRY, ST_TYPE_ISR_EXIT,
    ST_TYPE_EVENT_START, ST_TYPE_EVENT_END
)


@dataclass
class EventDuration:
    """Represents duration of a matched start/end event pair"""
    name: str
    start_time: int
    end_time: int
    duration: int  # in same units as timestamps (ns)
    event_id: int

    def duration_us(self) -> float:
        """Convert duration to microseconds (assumes ns timestamps)"""
        return self.duration / 1000.0


@dataclass
class Statistics:
    """Statistics for a category of events"""
    name: str
    count: int = 0
    total_duration: int = 0
    min_duration: int = 2**31 - 1
    max_duration: int = 0
    durations: List[int] = field(default_factory=list)

    def get_avg(self) -> float:
        return self.total_duration / self.count if self.count > 0 else 0

    def get_min_us(self) -> float:
        return self.min_duration / 1000.0 if self.count > 0 else 0

    def get_max_us(self) -> float:
        return self.max_duration / 1000.0

    def get_avg_us(self) -> float:
        return self.get_avg() / 1000.0

    def get_total_us(self) -> float:
        return self.total_duration / 1000.0


class SnapTraceAnalyzer:
    """Analyzes profiling events"""

    def __init__(self, events: List[Event], metadata: Dict):
        """
        Initialize analyzer

        Args:
            events: List of Event objects
            metadata: Metadata dictionary
        """
        self.events = events
        self.metadata = metadata
        self.paired_events: List[EventDuration] = []
        self.stats: Dict[str, Statistics] = {}

    def pair_events(self) -> List[EventDuration]:
        """
        Match START/END event pairs

        Returns:
            List of EventDuration objects
        """
        self.paired_events = []
        stack: Dict[int, List[Event]] = defaultdict(list)  # id -> stack of start events

        for event in self.events:
            if event.event_type in (ST_TYPE_TASK_START, ST_TYPE_ISR_ENTRY, ST_TYPE_EVENT_START):
                # Push start event
                stack[event.event_id].append(event)
            elif event.event_type in (ST_TYPE_TASK_END, ST_TYPE_ISR_EXIT, ST_TYPE_EVENT_END):
                # Pop matching start event
                if event.event_id in stack and stack[event.event_id]:
                    start_event = stack[event.event_id].pop()
                    duration = EventDuration(
                        name=event.name,
                        start_time=start_event.timestamp,
                        end_time=event.timestamp,
                        duration=event.timestamp - start_event.timestamp,
                        event_id=event.event_id
                    )
                    self.paired_events.append(duration)
                else:
                    print(f"Warning: Unmatched END event for {event.name} (id={event.event_id})")

        # Report unpaired START events
        for event_id, starts in stack.items():
            for start in starts:
                print(f"Warning: Unmatched START event for {start.name} (id={event_id})")

        return self.paired_events

    def compute_statistics(self) -> Dict[str, Statistics]:
        """
        Compute statistics from paired events

        Returns:
            Dictionary of name -> Statistics
        """
        if not self.paired_events:
            self.pair_events()

        self.stats = {}

        for duration in self.paired_events:
            if duration.name not in self.stats:
                self.stats[duration.name] = Statistics(name=duration.name)

            stats = self.stats[duration.name]
            stats.count += 1
            stats.total_duration += duration.duration
            stats.min_duration = min(stats.min_duration, duration.duration)
            stats.max_duration = max(stats.max_duration, duration.duration)
            stats.durations.append(duration.duration)

        return self.stats

    def get_cpu_utilization(self, time_slice_us: int = 1000) -> pd.DataFrame:
        """
        Calculate CPU utilization over time in slices

        Args:
            time_slice_us: Width of each time slice in microseconds

        Returns:
            DataFrame with time and utilization
        """
        if not self.paired_events:
            self.pair_events()

        if not self.paired_events:
            return pd.DataFrame()

        # Find time range
        min_time = min(e.start_time for e in self.paired_events)
        max_time = max(e.end_time for e in self.paired_events)
        time_slice_ns = time_slice_us * 1000

        slices = {}
        for duration in self.paired_events:
            start_slice = (duration.start_time - min_time) // time_slice_ns
            end_slice = (duration.end_time - min_time) // time_slice_ns

            for slice_idx in range(start_slice, end_slice + 1):
                if slice_idx not in slices:
                    slices[slice_idx] = 0

                # Calculate how much of this duration overlaps this slice
                slice_start = min_time + slice_idx * time_slice_ns
                slice_end = slice_start + time_slice_ns

                overlap_start = max(duration.start_time, slice_start)
                overlap_end = min(duration.end_time, slice_end)
                overlap = max(0, overlap_end - overlap_start)

                slices[slice_idx] += overlap

        # Convert to DataFrame
        rows = []
        for slice_idx in sorted(slices.keys()):
            time_us = (min_time / 1000.0) + (slice_idx * time_slice_us)
            active_ns = slices[slice_idx]
            utilization = (active_ns / time_slice_ns) * 100.0
            rows.append({
                'time_us': time_us,
                'utilization_percent': utilization
            })

        return pd.DataFrame(rows)

    def detect_long_running_events(self, threshold_us: float = 1000) -> List[EventDuration]:
        """
        Find events that exceed a duration threshold

        Args:
            threshold_us: Threshold in microseconds

        Returns:
            List of EventDuration objects exceeding threshold
        """
        if not self.paired_events:
            self.pair_events()

        threshold_ns = threshold_us * 1000
        return [e for e in self.paired_events if e.duration > threshold_ns]

    def get_stats_dataframe(self) -> pd.DataFrame:
        """
        Get statistics as a pandas DataFrame

        Returns:
            DataFrame with columns: name, count, min_us, max_us, avg_us, total_us
        """
        if not self.stats:
            self.compute_statistics()

        rows = []
        for name, stats in sorted(self.stats.items()):
            rows.append({
                'name': name,
                'count': stats.count,
                'min_us': stats.get_min_us(),
                'max_us': stats.get_max_us(),
                'avg_us': stats.get_avg_us(),
                'total_us': stats.get_total_us()
            })

        return pd.DataFrame(rows)

    def export_csv(self, filename: str) -> None:
        """
        Export statistics to CSV

        Args:
            filename: Output CSV filename
        """
        df = self.get_stats_dataframe()
        df.to_csv(filename, index=False)
        print(f"Statistics exported to {filename}")
