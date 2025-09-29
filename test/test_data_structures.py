#!/usr/bin/env python3
"""
Unit tests for data structures and enums.
"""

import unittest
import time
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils.data_structures import (
    SpeedState, EmergencyEvent, SystemState, EmergencyCommand,
    ProximityReading, ProcessMessage
)


class TestSpeedState(unittest.TestCase):
    """Test the SpeedState enum"""
    
    def test_speed_state_values(self):
        """Test that all speed states have correct values"""
        self.assertEqual(SpeedState.FULL_SPEED.value, "FULL_SPEED")
        self.assertEqual(SpeedState.SLOW.value, "SLOW")
        self.assertEqual(SpeedState.STOP.value, "STOP")
        self.assertEqual(SpeedState.EMERGENCY_STOP.value, "EMERGENCY_STOP")
    
    def test_speed_state_comparison(self):
        """Test speed state comparisons"""
        self.assertEqual(SpeedState.FULL_SPEED, SpeedState.FULL_SPEED)
        self.assertNotEqual(SpeedState.FULL_SPEED, SpeedState.SLOW)
    
    def test_speed_state_iteration(self):
        """Test that we can iterate over speed states"""
        states = list(SpeedState)
        self.assertEqual(len(states), 4)
        self.assertIn(SpeedState.FULL_SPEED, states)
        self.assertIn(SpeedState.SLOW, states)
        self.assertIn(SpeedState.STOP, states)
        self.assertIn(SpeedState.EMERGENCY_STOP, states)
    
    def test_speed_state_string_representation(self):
        """Test string representation of speed states"""
        self.assertEqual(str(SpeedState.FULL_SPEED), "SpeedState.FULL_SPEED")


class TestEmergencyEvent(unittest.TestCase):
    """Test the EmergencyEvent enum"""
    
    def test_emergency_event_values(self):
        """Test that all emergency events have correct values"""
        self.assertEqual(EmergencyEvent.TRIGGER.value, "TRIGGER")
        self.assertEqual(EmergencyEvent.CLEAR.value, "CLEAR")
        self.assertEqual(EmergencyEvent.SHUTDOWN.value, "SHUTDOWN")
    
    def test_emergency_event_comparison(self):
        """Test emergency event comparisons"""
        self.assertEqual(EmergencyEvent.TRIGGER, EmergencyEvent.TRIGGER)
        self.assertNotEqual(EmergencyEvent.TRIGGER, EmergencyEvent.CLEAR)


class TestSystemState(unittest.TestCase):
    """Test the SystemState dataclass"""
    
    def test_system_state_creation(self):
        """Test creating a system state"""
        timestamp = time.time()
        state = SystemState(
            speed_state=SpeedState.SLOW,
            proximity_distance=600.0,
            emergency_active=False,
            timestamp=timestamp,
            process_id="test_process",
            state_transitions=5
        )
        
        self.assertEqual(state.speed_state, SpeedState.SLOW)
        self.assertEqual(state.proximity_distance, 600.0)
        self.assertFalse(state.emergency_active)
        self.assertEqual(state.timestamp, timestamp)
        self.assertEqual(state.process_id, "test_process")
        self.assertEqual(state.state_transitions, 5)
    
    def test_system_state_defaults(self):
        """Test system state with default values"""
        timestamp = time.time()
        state = SystemState(
            speed_state=SpeedState.FULL_SPEED,
            proximity_distance=1000.0,
            emergency_active=False,
            timestamp=timestamp
        )
        
        self.assertEqual(state.process_id, "")
        self.assertEqual(state.state_transitions, 0)
    
    def test_system_state_emergency_active(self):
        """Test system state with emergency active"""
        timestamp = time.time()
        state = SystemState(
            speed_state=SpeedState.EMERGENCY_STOP,
            proximity_distance=300.0,
            emergency_active=True,
            timestamp=timestamp
        )
        
        self.assertEqual(state.speed_state, SpeedState.EMERGENCY_STOP)
        self.assertTrue(state.emergency_active)


class TestEmergencyCommand(unittest.TestCase):
    """Test the EmergencyCommand dataclass"""
    
    def test_emergency_command_creation(self):
        """Test creating an emergency command"""
        timestamp = time.time()
        command = EmergencyCommand(
            event=EmergencyEvent.TRIGGER,
            timestamp=timestamp,
            source="test_source"
        )
        
        self.assertEqual(command.event, EmergencyEvent.TRIGGER)
        self.assertEqual(command.timestamp, timestamp)
        self.assertEqual(command.source, "test_source")
    
    def test_emergency_command_clear(self):
        """Test creating a clear emergency command"""
        timestamp = time.time()
        command = EmergencyCommand(
            event=EmergencyEvent.CLEAR,
            timestamp=timestamp,
            source="keyboard"
        )
        
        self.assertEqual(command.event, EmergencyEvent.CLEAR)
        self.assertEqual(command.source, "keyboard")
    
    def test_emergency_command_shutdown(self):
        """Test creating a shutdown command"""
        timestamp = time.time()
        command = EmergencyCommand(
            event=EmergencyEvent.SHUTDOWN,
            timestamp=timestamp,
            source="auto_demo"
        )
        
        self.assertEqual(command.event, EmergencyEvent.SHUTDOWN)


class TestProximityReading(unittest.TestCase):
    """Test the ProximityReading dataclass"""
    
    def test_proximity_reading_creation(self):
        """Test creating a proximity reading"""
        timestamp = time.time()
        reading = ProximityReading(
            distance=750.5,
            timestamp=timestamp,
            source_process="proximity_sensor_123"
        )
        
        self.assertEqual(reading.distance, 750.5)
        self.assertEqual(reading.timestamp, timestamp)
        self.assertEqual(reading.source_process, "proximity_sensor_123")
    
    def test_proximity_reading_edge_values(self):
        """Test proximity reading with edge values"""
        timestamp = time.time()
        
        # Minimum distance
        reading_min = ProximityReading(
            distance=0.0,
            timestamp=timestamp,
            source_process="test"
        )
        self.assertEqual(reading_min.distance, 0.0)
        
        # Maximum distance
        reading_max = ProximityReading(
            distance=1500.0,
            timestamp=timestamp,
            source_process="test"
        )
        self.assertEqual(reading_max.distance, 1500.0)


class TestProcessMessage(unittest.TestCase):
    """Test the ProcessMessage dataclass"""
    
    def test_process_message_creation(self):
        """Test creating a process message"""
        timestamp = time.time()
        data = {"key": "value", "number": 42}
        message = ProcessMessage(
            message_type="test_message",
            data=data,
            timestamp=timestamp,
            source_process="test_process"
        )
        
        self.assertEqual(message.message_type, "test_message")
        self.assertEqual(message.data, data)
        self.assertEqual(message.timestamp, timestamp)
        self.assertEqual(message.source_process, "test_process")
    
    def test_process_message_empty_data(self):
        """Test process message with empty data"""
        timestamp = time.time()
        message = ProcessMessage(
            message_type="shutdown",
            data={},
            timestamp=timestamp,
            source_process="main"
        )
        
        self.assertEqual(message.data, {})
    
    def test_process_message_freeze_commands(self):
        """Test process messages for freeze/unfreeze commands"""
        timestamp = time.time()
        
        # Freeze message
        freeze_msg = ProcessMessage(
            message_type="emergency_freeze",
            data={"distance": 350.0},
            timestamp=timestamp,
            source_process="speed_control"
        )
        
        self.assertEqual(freeze_msg.message_type, "emergency_freeze")
        self.assertEqual(freeze_msg.data["distance"], 350.0)
        
        # Unfreeze message
        unfreeze_msg = ProcessMessage(
            message_type="emergency_unfreeze",
            data={},
            timestamp=timestamp,
            source_process="speed_control"
        )
        
        self.assertEqual(unfreeze_msg.message_type, "emergency_unfreeze")
        self.assertEqual(unfreeze_msg.data, {})


class TestDataStructureInteractions(unittest.TestCase):
    """Test interactions between different data structures"""
    
    def test_system_state_with_emergency_command(self):
        """Test system state changes based on emergency commands"""
        timestamp = time.time()
        
        # Normal state
        normal_state = SystemState(
            speed_state=SpeedState.SLOW,
            proximity_distance=600.0,
            emergency_active=False,
            timestamp=timestamp
        )
        
        # Emergency command
        emergency_cmd = EmergencyCommand(
            event=EmergencyEvent.TRIGGER,
            timestamp=timestamp + 1,
            source="test"
        )
        
        # Emergency state (would be created after processing command)
        emergency_state = SystemState(
            speed_state=SpeedState.EMERGENCY_STOP,
            proximity_distance=600.0,
            emergency_active=True,
            timestamp=timestamp + 1,
            state_transitions=normal_state.state_transitions + 1
        )
        
        self.assertNotEqual(normal_state.speed_state, emergency_state.speed_state)
        self.assertNotEqual(normal_state.emergency_active, emergency_state.emergency_active)
        self.assertEqual(emergency_state.state_transitions, 1)
    
    def test_proximity_reading_to_system_state(self):
        """Test converting proximity reading to system state"""
        timestamp = time.time()
        
        reading = ProximityReading(
            distance=450.0,
            timestamp=timestamp,
            source_process="proximity_sensor"
        )
        
        # System state based on reading
        state = SystemState(
            speed_state=SpeedState.SLOW,  # 450mm would be in slow range
            proximity_distance=reading.distance,
            emergency_active=False,
            timestamp=reading.timestamp
        )
        
        self.assertEqual(state.proximity_distance, reading.distance)
        self.assertEqual(state.timestamp, reading.timestamp)


if __name__ == '__main__':
    unittest.main()
