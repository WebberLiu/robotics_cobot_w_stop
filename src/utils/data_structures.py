"""
Data structures and enums used throughout the cobot control system.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict, Any


class SpeedState(Enum):
    """Speed states for the cobot"""
    FULL_SPEED = "FULL_SPEED"
    SLOW = "SLOW" 
    STOP = "STOP"
    EMERGENCY_STOP = "EMERGENCY_STOP"


class EmergencyEvent(Enum):
    """Emergency stop events"""
    TRIGGER = "TRIGGER"
    CLEAR = "CLEAR"
    SHUTDOWN = "SHUTDOWN"


@dataclass
class SystemState:
    """System state representation"""
    speed_state: SpeedState
    proximity_distance: float
    emergency_active: bool
    timestamp: float
    process_id: str = ""
    state_transitions: int = 0


@dataclass
class EmergencyCommand:
    """Emergency command message"""
    event: EmergencyEvent
    timestamp: float
    source: str


@dataclass
class ProximityReading:
    """Proximity sensor reading"""
    distance: float
    timestamp: float
    source_process: str


@dataclass
class ProcessMessage:
    """Generic inter-process message"""
    message_type: str
    data: Dict[Any, Any]
    timestamp: float
    source_process: str
