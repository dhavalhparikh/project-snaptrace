"""
Binary data parser for SnapTrace profiling data
"""

import struct
import json
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass


# Event type constants (must match snaptrace_types.h)
ST_TYPE_TASK_START = 0
ST_TYPE_TASK_END = 1
ST_TYPE_ISR_ENTRY = 2
ST_TYPE_ISR_EXIT = 3
ST_TYPE_EVENT_START = 4
ST_TYPE_EVENT_END = 5

EVENT_TYPE_NAMES = {
    ST_TYPE_TASK_START: "TASK_START",
    ST_TYPE_TASK_END: "TASK_END",
    ST_TYPE_ISR_ENTRY: "ISR_ENTRY",
    ST_TYPE_ISR_EXIT: "ISR_EXIT",
    ST_TYPE_EVENT_START: "EVENT_START",
    ST_TYPE_EVENT_END: "EVENT_END",
}


@dataclass
class Event:
    """Represents a single profiling event"""
    timestamp: int      # in ns (or as configured)
    event_id: int      # Task/ISR/Event ID
    event_type: int    # ST_TYPE_*
    core_id: int       # Which core
    name: str = ""     # Friendly name (filled by analyzer)

    def type_name(self) -> str:
        return EVENT_TYPE_NAMES.get(self.event_type, "UNKNOWN")

    def __repr__(self) -> str:
        return (
            f"Event(ts={self.timestamp}, id={self.event_id}, "
            f"type={self.type_name()}, core={self.core_id}, name={self.name!r})"
        )


class SnapTraceParser:
    """Parses binary SnapTrace data"""

    def __init__(self, timestamp_bits: int = 32):
        """
        Initialize parser with timestamp configuration

        Args:
            timestamp_bits: 32 or 64 bit timestamps
        """
        self.timestamp_bits = timestamp_bits
        self.event_size = 8 if timestamp_bits == 32 else 12

    def parse_file(self, filename: str) -> List[Event]:
        """
        Parse binary profiling data from file

        Args:
            filename: Path to profiling_data.bin

        Returns:
            List of Event objects
        """
        events = []
        with open(filename, 'rb') as f:
            data = f.read()

        # Parse binary data
        for i in range(0, len(data), self.event_size):
            if i + self.event_size > len(data):
                break

            event_bytes = data[i:i + self.event_size]

            if self.timestamp_bits == 32:
                # Format: I (uint32) H (uint16) B (uint8) B (uint8)
                # timestamp(4), id(2), type(1), core_id(1)
                timestamp, event_id, event_type, core_id = struct.unpack(
                    '<IHBB', event_bytes
                )
            else:
                # Format: Q (uint64) H (uint16) B (uint8) B (uint8)
                timestamp, event_id, event_type, core_id = struct.unpack(
                    '<QHBB', event_bytes
                )

            event = Event(
                timestamp=timestamp,
                event_id=event_id,
                event_type=event_type,
                core_id=core_id
            )
            events.append(event)

        return events

    @staticmethod
    def load_metadata(filename: str) -> Dict:
        """
        Load metadata JSON configuration

        Args:
            filename: Path to metadata.json

        Returns:
            Parsed metadata dictionary
        """
        with open(filename, 'r') as f:
            return json.load(f)

    @staticmethod
    def enrich_events(events: List[Event], metadata: Dict) -> None:
        """
        Enrich events with friendly names from metadata

        Args:
            events: List of Event objects to enrich (modified in place)
            metadata: Metadata dictionary from load_metadata()
        """
        # Get core 0 mapping (single-core for now)
        core_data = metadata.get('cores', {}).get('0', {})

        tasks = core_data.get('tasks', {})
        isrs = core_data.get('isrs', {})
        event_map = core_data.get('events', {})

        for event in events:
            event_id_str = str(event.event_id)

            if event.event_type in (ST_TYPE_TASK_START, ST_TYPE_TASK_END):
                event.name = tasks.get(event_id_str, f"Task_{event.event_id}")
            elif event.event_type in (ST_TYPE_ISR_ENTRY, ST_TYPE_ISR_EXIT):
                event.name = isrs.get(event_id_str, f"ISR_{event.event_id}")
            elif event.event_type in (ST_TYPE_EVENT_START, ST_TYPE_EVENT_END):
                event.name = event_map.get(event_id_str, f"Event_{event.event_id}")


def parse_profiling_data(
    data_file: str,
    metadata_file: str,
    timestamp_bits: int = 32
) -> Tuple[List[Event], Dict]:
    """
    Convenience function to parse data and metadata together

    Args:
        data_file: Path to profiling_data.bin
        metadata_file: Path to metadata.json
        timestamp_bits: 32 or 64

    Returns:
        Tuple of (events list, metadata dict)
    """
    parser = SnapTraceParser(timestamp_bits=timestamp_bits)
    events = parser.parse_file(data_file)
    metadata = parser.load_metadata(metadata_file)

    # Validate metadata timestamp_bits matches
    core_data = metadata.get('cores', {}).get('0', {})
    if core_data.get('timestamp_bits') != timestamp_bits:
        print(f"Warning: metadata timestamp_bits ({core_data.get('timestamp_bits')}) "
              f"doesn't match parser ({timestamp_bits})")

    parser.enrich_events(events, metadata)
    return events, metadata
