#!/usr/bin/env python3
"""
Unit tests for ProximitySensor.
"""

import unittest
import time
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils.proximity_sensor import ProximitySensor


class TestProximitySensor(unittest.TestCase):
    """Test the ProximitySensor class"""
    
    def test_static_mode(self):
        """Test static simulation mode"""
        sensor = ProximitySensor(mode="static")
        
        # Static mode should always return 500.0
        distance1 = sensor.get_distance()
        distance2 = sensor.get_distance()
        distance3 = sensor.get_distance()
        
        self.assertEqual(distance1, 500.0)
        self.assertEqual(distance2, 500.0)
        self.assertEqual(distance3, 500.0)
    
    def test_random_mode_bounds(self):
        """Test that random mode stays within bounds"""
        sensor = ProximitySensor(mode="random")
        
        # Test multiple readings to check bounds
        for _ in range(50):
            distance = sensor.get_distance()
            self.assertGreaterEqual(distance, 100.0)
            self.assertLessEqual(distance, 1200.0)
    
    def test_random_mode_changes(self):
        """Test that random mode produces changing values"""
        sensor = ProximitySensor(mode="random")
        
        distances = []
        for _ in range(10):
            distances.append(sensor.get_distance())
        
        # Should have some variation (not all identical)
        unique_distances = set(distances)
        self.assertGreater(len(unique_distances), 1)
    
    def test_scripted_mode_cycle(self):
        """Test scripted mode produces a predictable cycle"""
        sensor = ProximitySensor(mode="scripted")
        
        # Get several readings
        distances = []
        for _ in range(20):
            distances.append(sensor.get_distance())
        
        # Should have variation and stay within reasonable bounds
        self.assertGreater(max(distances), min(distances))
        for distance in distances:
            self.assertGreaterEqual(distance, 80.0)  # Allow for noise
            self.assertLessEqual(distance, 1220.0)   # Allow for noise
    
    def test_freeze_mode_activation(self):
        """Test freeze mode activation"""
        sensor = ProximitySensor(mode="random")
        
        # Get initial reading
        initial_distance = sensor.get_distance()
        
        # Activate freeze mode
        sensor.set_freeze_mode(True, initial_distance)
        
        # Subsequent readings should return frozen distance
        frozen_distance1 = sensor.get_distance()
        frozen_distance2 = sensor.get_distance()
        
        self.assertEqual(frozen_distance1, initial_distance)
        self.assertEqual(frozen_distance2, initial_distance)
    
    def test_freeze_mode_deactivation(self):
        """Test freeze mode deactivation"""
        sensor = ProximitySensor(mode="static")
        
        # Activate freeze mode with custom distance
        sensor.set_freeze_mode(True, 300.0)
        frozen_reading = sensor.get_distance()
        self.assertEqual(frozen_reading, 300.0)
        
        # Deactivate freeze mode
        sensor.set_freeze_mode(False)
        
        # Should return to normal operation (static = 500.0)
        normal_reading = sensor.get_distance()
        self.assertEqual(normal_reading, 500.0)
    
    def test_freeze_mode_without_distance(self):
        """Test freeze mode activation without specifying distance"""
        sensor = ProximitySensor(mode="static")
        
        # Get current distance first
        current_distance = sensor.get_distance()  # Should be 500.0 for static
        
        # Activate freeze without specifying distance (should use current_distance)
        sensor.set_freeze_mode(True)
        
        # Should freeze at the sensor's current_distance (which is 1000.0 initially)
        frozen_reading = sensor.get_distance()
        self.assertEqual(frozen_reading, sensor.emergency_distance)
    
    def test_freeze_mode_prevents_reactivation(self):
        """Test that freeze mode doesn't reactivate if already active"""
        sensor = ProximitySensor(mode="static")
        
        # Activate freeze mode
        sensor.set_freeze_mode(True, 200.0)
        first_frozen = sensor.get_distance()
        self.assertEqual(first_frozen, 200.0)
        
        # Try to activate again with different distance
        sensor.set_freeze_mode(True, 800.0)
        
        # Should still be frozen at original distance
        still_frozen = sensor.get_distance()
        self.assertEqual(still_frozen, 200.0)
    
    def test_simulation_time_progression(self):
        """Test that simulation time progresses"""
        sensor = ProximitySensor(mode="scripted")
        
        initial_time = sensor.simulation_time
        
        # Get some readings to advance time
        for _ in range(5):
            sensor.get_distance()
        
        # Time should have advanced
        self.assertGreater(sensor.simulation_time, initial_time)
    
    def test_default_mode(self):
        """Test default mode behavior"""
        sensor = ProximitySensor()  # No mode specified
        
        # Default should be "scripted"
        self.assertEqual(sensor.mode, "scripted")
        
        # Should produce valid readings
        distance = sensor.get_distance()
        self.assertIsInstance(distance, float)
        self.assertGreater(distance, 0)
    
    def test_invalid_mode_fallback(self):
        """Test behavior with invalid mode"""
        sensor = ProximitySensor(mode="invalid_mode")
        
        # Should fall back to default behavior (return 1000.0)
        distance = sensor.get_distance()
        self.assertEqual(distance, 1000.0)
    
    def test_initial_values(self):
        """Test initial sensor values"""
        sensor = ProximitySensor(mode="random")
        
        # Check initial state
        self.assertEqual(sensor.current_distance, 1000.0)
        self.assertEqual(sensor.simulation_time, 0.0)
        self.assertFalse(sensor.emergency_mode)
        self.assertEqual(sensor.emergency_distance, 1000.0)


class TestProximitySensorModes(unittest.TestCase):
    """Test specific behaviors of different sensor modes"""
    
    def test_scripted_mode_deterministic(self):
        """Test that scripted mode is deterministic"""
        sensor1 = ProximitySensor(mode="scripted")
        sensor2 = ProximitySensor(mode="scripted")
        
        # Both sensors should produce the same sequence
        distances1 = [sensor1.get_distance() for _ in range(10)]
        distances2 = [sensor2.get_distance() for _ in range(10)]
        
        # Should be similar (allowing for small random noise)
        for d1, d2 in zip(distances1, distances2):
            self.assertAlmostEqual(d1, d2, delta=50.0)  # Allow for noise
    
    def test_random_mode_different_instances(self):
        """Test that different random sensor instances produce different sequences"""
        sensor1 = ProximitySensor(mode="random")
        sensor2 = ProximitySensor(mode="random")
        
        # Let them evolve differently
        for _ in range(5):
            sensor1.get_distance()
        
        for _ in range(3):
            sensor2.get_distance()
        
        # Now they should be different
        distance1 = sensor1.get_distance()
        distance2 = sensor2.get_distance()
        
        # Very unlikely to be exactly the same
        self.assertNotEqual(distance1, distance2)
    
    def test_scripted_mode_cycle_behavior(self):
        """Test that scripted mode follows expected cycle pattern"""
        sensor = ProximitySensor(mode="scripted")
        
        distances = []
        for _ in range(100):  # Get enough readings to see pattern
            distances.append(sensor.get_distance())
        
        # Should see both high and low values in the cycle
        min_distance = min(distances)
        max_distance = max(distances)
        
        self.assertLess(min_distance, 500.0)  # Should go below middle
        self.assertGreater(max_distance, 700.0)  # Should go above middle
    
    def test_random_mode_velocity_limits(self):
        """Test that random mode respects velocity limits"""
        sensor = ProximitySensor(mode="random")
        
        # Get initial position
        prev_distance = sensor.get_distance()
        
        # Check that changes are reasonable (not too large jumps)
        for _ in range(20):
            current_distance = sensor.get_distance()
            change = abs(current_distance - prev_distance)
            
            # Should not have huge jumps (velocity is limited)
            self.assertLess(change, 100.0)  # Reasonable velocity limit
            
            prev_distance = current_distance


class TestProximitySensorFreezeBehavior(unittest.TestCase):
    """Test freeze behavior in different scenarios"""
    
    def test_freeze_during_scripted_simulation(self):
        """Test freezing during scripted simulation"""
        sensor = ProximitySensor(mode="scripted")
        
        # Let it run for a bit
        for _ in range(5):
            sensor.get_distance()
        
        # Freeze at current position
        freeze_distance = sensor.get_distance()
        sensor.set_freeze_mode(True, freeze_distance)
        
        # Should stay frozen
        for _ in range(10):
            distance = sensor.get_distance()
            self.assertEqual(distance, freeze_distance)
    
    def test_freeze_during_random_simulation(self):
        """Test freezing during random simulation"""
        sensor = ProximitySensor(mode="random")
        
        # Let it evolve
        for _ in range(10):
            sensor.get_distance()
        
        # Freeze
        freeze_distance = 350.0
        sensor.set_freeze_mode(True, freeze_distance)
        
        # Should stay frozen regardless of internal state changes
        for _ in range(15):
            distance = sensor.get_distance()
            self.assertEqual(distance, freeze_distance)
    
    def test_unfreeze_resumes_simulation(self):
        """Test that unfreezing resumes the simulation properly"""
        sensor = ProximitySensor(mode="static")
        
        # Freeze
        sensor.set_freeze_mode(True, 250.0)
        self.assertEqual(sensor.get_distance(), 250.0)
        
        # Unfreeze
        sensor.set_freeze_mode(False)
        
        # Should resume normal operation
        distance = sensor.get_distance()
        self.assertEqual(distance, 500.0)  # Static mode returns 500.0


if __name__ == '__main__':
    unittest.main()
