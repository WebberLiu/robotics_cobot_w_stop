#!/usr/bin/env python3
"""
Integration tests for the cobot control system.
Tests interactions between components.
"""

import unittest
import time
import sys
import os
import tempfile

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils import (
    SpeedState, EmergencyEvent, SystemState, EmergencyCommand,
    ConfigManager, SpeedControlStateMachine, ProximitySensor,
    ConsoleVisualizer, SystemLogger
)


class TestSystemIntegration(unittest.TestCase):
    """Test integration between system components"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.config = ConfigManager()
        self.state_machine = SpeedControlStateMachine(
            full_speed_threshold=self.config.get('full_speed_distance', 800.0),
            slow_speed_threshold=self.config.get('slow_speed_distance', 400.0),
            hysteresis=self.config.get('hysteresis', 50.0)
        )
        self.proximity_sensor = ProximitySensor(
            mode=self.config.get('simulation_mode', 'scripted')
        )
    
    def test_sensor_to_state_machine_integration(self):
        """Test integration between proximity sensor and state machine"""
        # Get sensor reading
        distance = self.proximity_sensor.get_distance()
        
        # Update state machine with sensor data
        state = self.state_machine.update(distance, emergency_active=False)
        
        # State should be valid
        self.assertIsInstance(state, SpeedState)
        
        # State should be appropriate for distance
        if distance > 850:  # Above hysteresis threshold
            self.assertEqual(state, SpeedState.FULL_SPEED)
        elif distance < 350:  # Below hysteresis threshold
            # Could be STOP or transitioning, both valid
            self.assertIn(state, [SpeedState.STOP, SpeedState.SLOW, SpeedState.FULL_SPEED])
    
    def test_emergency_command_to_state_machine(self):
        """Test emergency command processing"""
        # Normal operation
        initial_state = self.state_machine.update(600.0, emergency_active=False)
        self.assertNotEqual(initial_state, SpeedState.EMERGENCY_STOP)
        
        # Emergency command
        emergency_cmd = EmergencyCommand(
            event=EmergencyEvent.TRIGGER,
            timestamp=time.time(),
            source="test"
        )
        
        # Process emergency (simulate emergency processing)
        emergency_state = self.state_machine.update(600.0, emergency_active=True)
        self.assertEqual(emergency_state, SpeedState.EMERGENCY_STOP)
        
        # Clear emergency
        clear_cmd = EmergencyCommand(
            event=EmergencyEvent.CLEAR,
            timestamp=time.time(),
            source="test"
        )
        
        # Process clear (simulate emergency clearing)
        cleared_state = self.state_machine.update(600.0, emergency_active=False)
        self.assertNotEqual(cleared_state, SpeedState.EMERGENCY_STOP)
    
    def test_system_state_creation_from_components(self):
        """Test creating system state from component data"""
        # Get data from components
        distance = self.proximity_sensor.get_distance()
        speed_state = self.state_machine.update(distance, emergency_active=False)
        
        # Create system state
        system_state = SystemState(
            speed_state=speed_state,
            proximity_distance=distance,
            emergency_active=False,
            timestamp=time.time(),
            process_id="test_process",
            state_transitions=self.state_machine.state_transitions
        )
        
        # Validate system state
        self.assertEqual(system_state.speed_state, speed_state)
        self.assertEqual(system_state.proximity_distance, distance)
        self.assertFalse(system_state.emergency_active)
        self.assertEqual(system_state.state_transitions, self.state_machine.state_transitions)
    
    def test_freeze_behavior_integration(self):
        """Test freeze behavior between sensor and state machine"""
        # Normal operation
        distance1 = self.proximity_sensor.get_distance()
        state1 = self.state_machine.update(distance1, emergency_active=False)
        
        # Trigger emergency (which should freeze sensor)
        self.proximity_sensor.set_freeze_mode(True, distance1)
        
        # Sensor should be frozen
        frozen_distance = self.proximity_sensor.get_distance()
        self.assertEqual(frozen_distance, distance1)
        
        # State machine should handle emergency
        emergency_state = self.state_machine.update(frozen_distance, emergency_active=True)
        self.assertEqual(emergency_state, SpeedState.EMERGENCY_STOP)
        
        # Clear emergency and unfreeze
        self.proximity_sensor.set_freeze_mode(False)
        cleared_state = self.state_machine.update(frozen_distance, emergency_active=False)
        
        # Should transition to appropriate state for the distance
        self.assertNotEqual(cleared_state, SpeedState.EMERGENCY_STOP)


class TestConfigurationIntegration(unittest.TestCase):
    """Test integration with configuration system"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = os.path.join(self.temp_dir, "test_config.yaml")
    
    def tearDown(self):
        """Clean up test fixtures"""
        if os.path.exists(self.config_file):
            os.remove(self.config_file)
        os.rmdir(self.temp_dir)
    
    def test_config_driven_component_creation(self):
        """Test creating components based on configuration"""
        # Create test config
        yaml_content = """
demo:
  full_speed_distance: 900.0
  slow_speed_distance: 300.0
  hysteresis: 75.0
  simulation_mode: "static"
"""
        with open(self.config_file, 'w') as f:
            f.write(yaml_content)
        
        # Load config
        config = ConfigManager(self.config_file, "demo")
        
        # Create components with config
        state_machine = SpeedControlStateMachine(
            full_speed_threshold=config.get('full_speed_distance'),
            slow_speed_threshold=config.get('slow_speed_distance'),
            hysteresis=config.get('hysteresis')
        )
        
        proximity_sensor = ProximitySensor(
            mode=config.get('simulation_mode')
        )
        
        # Test that components use config values
        self.assertEqual(state_machine.full_speed_threshold, 900.0)
        self.assertEqual(state_machine.slow_speed_threshold, 300.0)
        self.assertEqual(state_machine.hysteresis, 75.0)
        self.assertEqual(proximity_sensor.mode, "static")
        
        # Test behavior with custom config
        distance = proximity_sensor.get_distance()
        self.assertEqual(distance, 500.0)  # Static mode
        
        # Test state machine with custom thresholds
        state = state_machine.update(500.0, emergency_active=False)
        # With 300.0 slow threshold, 500.0 should be SLOW
        self.assertEqual(state, SpeedState.SLOW)


class TestLoggingIntegration(unittest.TestCase):
    """Test integration with logging system"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.log_file = os.path.join(self.temp_dir, "test_log.json")
        
        # Create config with logging enabled
        self.config = ConfigManager()
        self.config.config['enable_file_logging'] = True
        self.config.config['log_file_path'] = self.log_file
        
        self.logger = SystemLogger(self.config)
    
    def tearDown(self):
        """Clean up test fixtures"""
        if os.path.exists(self.log_file):
            os.remove(self.log_file)
        os.rmdir(self.temp_dir)
    
    def test_system_state_logging(self):
        """Test logging of system states"""
        # Create system state
        system_state = SystemState(
            speed_state=SpeedState.SLOW,
            proximity_distance=650.0,
            emergency_active=False,
            timestamp=time.time(),
            process_id="test_process",
            state_transitions=3
        )
        
        # Log the state
        self.logger.log_state(system_state)
        
        # Check that log entry was created
        self.assertEqual(len(self.logger.log_entries), 1)
        
        # Check log entry content
        log_entry = self.logger.log_entries[0]
        self.assertEqual(log_entry['speed_state'], 'SLOW')
        self.assertEqual(log_entry['proximity_distance'], 650.0)
        self.assertFalse(log_entry['emergency_active'])
        self.assertEqual(log_entry['state_transitions'], 3)
        
        # Check that file was written
        self.assertTrue(os.path.exists(self.log_file))
    
    def test_logging_disabled(self):
        """Test behavior when logging is disabled"""
        # Disable logging
        self.config.config['enable_file_logging'] = False
        disabled_logger = SystemLogger(self.config)
        
        # Create system state
        system_state = SystemState(
            speed_state=SpeedState.FULL_SPEED,
            proximity_distance=1000.0,
            emergency_active=False,
            timestamp=time.time()
        )
        
        # Try to log (should be ignored)
        disabled_logger.log_state(system_state)
        
        # Should not create log entries
        self.assertEqual(len(disabled_logger.log_entries), 0)


class TestVisualizationIntegration(unittest.TestCase):
    """Test integration with visualization system"""
    
    def test_visualizer_creation(self):
        """Test creating visualizer with config"""
        config = ConfigManager()
        visualizer = ConsoleVisualizer(config, "TEST-SYSTEM")
        
        # Should create without errors
        self.assertIsNotNone(visualizer)
        self.assertEqual(visualizer.system_type, "TEST-SYSTEM")
    
    def test_system_state_display(self):
        """Test displaying system state (basic validation)"""
        config = ConfigManager()
        visualizer = ConsoleVisualizer(config, "TEST")
        
        # Create system state
        system_state = SystemState(
            speed_state=SpeedState.SLOW,
            proximity_distance=600.0,
            emergency_active=False,
            timestamp=time.time(),
            process_id="test_process"
        )
        
        # Should be able to display without errors
        try:
            # Note: This will clear screen and print, but shouldn't raise exceptions
            visualizer.display_state(system_state)
        except Exception as e:
            self.fail(f"Visualizer display_state raised an exception: {e}")


class TestEndToEndScenarios(unittest.TestCase):
    """Test complete end-to-end scenarios"""
    
    def setUp(self):
        """Set up complete system"""
        self.config = ConfigManager()
        self.state_machine = SpeedControlStateMachine(
            full_speed_threshold=self.config.get('full_speed_distance', 800.0),
            slow_speed_threshold=self.config.get('slow_speed_distance', 400.0),
            hysteresis=self.config.get('hysteresis', 50.0)
        )
        self.proximity_sensor = ProximitySensor(mode="static")  # Predictable for testing
        
        # Disable logging for testing
        self.config.config['enable_file_logging'] = False
        self.logger = SystemLogger(self.config)
        self.visualizer = ConsoleVisualizer(self.config, "TEST")
    
    def test_normal_operation_cycle(self):
        """Test complete normal operation cycle"""
        states = []
        
        # Simulate several control cycles
        for _ in range(5):
            # Get sensor reading
            distance = self.proximity_sensor.get_distance()
            
            # Update state machine
            speed_state = self.state_machine.update(distance, emergency_active=False)
            
            # Create system state
            system_state = SystemState(
                speed_state=speed_state,
                proximity_distance=distance,
                emergency_active=False,
                timestamp=time.time(),
                state_transitions=self.state_machine.state_transitions
            )
            
            states.append(system_state)
            
            # Log state (even if disabled, should not error)
            self.logger.log_state(system_state)
        
        # All states should be valid
        for state in states:
            self.assertIsInstance(state.speed_state, SpeedState)
            self.assertIsInstance(state.proximity_distance, float)
            self.assertIsInstance(state.emergency_active, bool)
            self.assertIsInstance(state.timestamp, float)
    
    def test_emergency_scenario(self):
        """Test complete emergency scenario"""
        # Normal operation
        distance = self.proximity_sensor.get_distance()
        normal_state = self.state_machine.update(distance, emergency_active=False)
        self.assertNotEqual(normal_state, SpeedState.EMERGENCY_STOP)
        
        # Emergency trigger
        emergency_state = self.state_machine.update(distance, emergency_active=True)
        self.assertEqual(emergency_state, SpeedState.EMERGENCY_STOP)
        
        # Freeze sensor during emergency
        self.proximity_sensor.set_freeze_mode(True, distance)
        frozen_distance = self.proximity_sensor.get_distance()
        self.assertEqual(frozen_distance, distance)
        
        # Emergency clear
        cleared_state = self.state_machine.update(distance, emergency_active=False)
        self.assertNotEqual(cleared_state, SpeedState.EMERGENCY_STOP)
        
        # Unfreeze sensor
        self.proximity_sensor.set_freeze_mode(False)
        
        # Should return to normal operation
        final_distance = self.proximity_sensor.get_distance()
        final_state = self.state_machine.update(final_distance, emergency_active=False)
        
        # Final state should be appropriate for distance
        self.assertIn(final_state, [SpeedState.FULL_SPEED, SpeedState.SLOW, SpeedState.STOP])


if __name__ == '__main__':
    unittest.main()
