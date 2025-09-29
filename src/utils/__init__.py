"""
Cobot Control System - Utilities Package

Common components shared between single-process and multi-process implementations.
"""

from .data_structures import SpeedState, EmergencyEvent, SystemState, EmergencyCommand, ProximityReading, ProcessMessage
from .config_manager import ConfigManager
from .state_machine import SpeedControlStateMachine
from .proximity_sensor import ProximitySensor
from .console_visualizer import ConsoleVisualizer
from .system_logger import SystemLogger

# Multi-process components
from .proximity_sensor_process import ProximitySensorProcess
from .emergency_stop_process import EmergencyStopProcess
from .speed_control_process import SpeedControlProcess
from .auto_demo_process import AutoDemoProcess
from .visualization_logger_process import VisualizationLoggerProcess

__all__ = [
    'SpeedState',
    'EmergencyEvent', 
    'SystemState',
    'EmergencyCommand',
    'ProximityReading',
    'ProcessMessage',
    'ConfigManager',
    'SpeedControlStateMachine',
    'ProximitySensor',
    'ConsoleVisualizer',
    'SystemLogger',
    'ProximitySensorProcess',
    'EmergencyStopProcess',
    'SpeedControlProcess',
    'AutoDemoProcess',
    'VisualizationLoggerProcess'
]
