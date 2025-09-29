#!/usr/bin/env python3
"""
Unit tests for SpeedControlStateMachine.
"""

import unittest
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils.state_machine import SpeedControlStateMachine
from utils.data_structures import SpeedState


class TestSpeedControlStateMachine(unittest.TestCase):
    """Test the SpeedControlStateMachine class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.state_machine = SpeedControlStateMachine(
            full_speed_threshold=800.0,
            slow_speed_threshold=400.0,
            hysteresis=50.0
        )
    
    def test_initial_state(self):
        """Test that state machine starts in FULL_SPEED state"""
        self.assertEqual(self.state_machine.current_state, SpeedState.FULL_SPEED)
        self.assertEqual(self.state_machine.state_transitions, 0)
    
    def test_hysteresis_boundaries(self):
        """Test that hysteresis boundaries are calculated correctly"""
        self.assertEqual(self.state_machine.full_to_slow_threshold, 750.0)  # 800 - 50
        self.assertEqual(self.state_machine.slow_to_full_threshold, 850.0)  # 800 + 50
        self.assertEqual(self.state_machine.slow_to_stop_threshold, 350.0)  # 400 - 50
        self.assertEqual(self.state_machine.stop_to_slow_threshold, 450.0)  # 400 + 50
    
    def test_emergency_stop_override(self):
        """Test that emergency stop always takes priority"""
        # Start in any state
        self.state_machine.current_state = SpeedState.FULL_SPEED
        
        # Emergency should override regardless of distance
        result = self.state_machine.update(1000.0, emergency_active=True)
        self.assertEqual(result, SpeedState.EMERGENCY_STOP)
        self.assertEqual(self.state_machine.current_state, SpeedState.EMERGENCY_STOP)
        
        # Should work from any state
        self.state_machine.current_state = SpeedState.SLOW
        result = self.state_machine.update(600.0, emergency_active=True)
        self.assertEqual(result, SpeedState.EMERGENCY_STOP)
    
    def test_full_speed_to_slow_transition(self):
        """Test transition from FULL_SPEED to SLOW"""
        self.state_machine.current_state = SpeedState.FULL_SPEED
        
        # Distance above threshold - should stay FULL_SPEED
        result = self.state_machine.update(900.0, emergency_active=False)
        self.assertEqual(result, SpeedState.FULL_SPEED)
        
        # Distance at threshold - should stay FULL_SPEED (no hysteresis yet)
        result = self.state_machine.update(800.0, emergency_active=False)
        self.assertEqual(result, SpeedState.FULL_SPEED)
        
        # Distance below hysteresis threshold - should transition to SLOW
        result = self.state_machine.update(750.0, emergency_active=False)
        self.assertEqual(result, SpeedState.SLOW)
        self.assertEqual(self.state_machine.state_transitions, 1)
    
    def test_slow_to_full_speed_transition(self):
        """Test transition from SLOW to FULL_SPEED"""
        self.state_machine.current_state = SpeedState.SLOW
        self.state_machine.state_transitions = 0  # Reset counter
        
        # Distance below threshold - should stay SLOW
        result = self.state_machine.update(700.0, emergency_active=False)
        self.assertEqual(result, SpeedState.SLOW)
        
        # Distance at threshold - should stay SLOW (hysteresis)
        result = self.state_machine.update(800.0, emergency_active=False)
        self.assertEqual(result, SpeedState.SLOW)
        
        # Distance above hysteresis threshold - should transition to FULL_SPEED
        result = self.state_machine.update(850.0, emergency_active=False)
        self.assertEqual(result, SpeedState.FULL_SPEED)
        self.assertEqual(self.state_machine.state_transitions, 1)
    
    def test_slow_to_stop_transition(self):
        """Test transition from SLOW to STOP"""
        self.state_machine.current_state = SpeedState.SLOW
        self.state_machine.state_transitions = 0
        
        # Distance above threshold - should stay SLOW
        result = self.state_machine.update(500.0, emergency_active=False)
        self.assertEqual(result, SpeedState.SLOW)
        
        # Distance at threshold - should stay SLOW (no hysteresis yet)
        result = self.state_machine.update(400.0, emergency_active=False)
        self.assertEqual(result, SpeedState.SLOW)
        
        # Distance below hysteresis threshold - should transition to STOP
        result = self.state_machine.update(350.0, emergency_active=False)
        self.assertEqual(result, SpeedState.STOP)
        self.assertEqual(self.state_machine.state_transitions, 1)
    
    def test_stop_to_slow_transition(self):
        """Test transition from STOP to SLOW"""
        self.state_machine.current_state = SpeedState.STOP
        self.state_machine.state_transitions = 0
        
        # Distance below threshold - should stay STOP
        result = self.state_machine.update(300.0, emergency_active=False)
        self.assertEqual(result, SpeedState.STOP)
        
        # Distance at threshold - should stay STOP (hysteresis)
        result = self.state_machine.update(400.0, emergency_active=False)
        self.assertEqual(result, SpeedState.STOP)
        
        # Distance above hysteresis threshold - should transition to SLOW
        result = self.state_machine.update(450.0, emergency_active=False)
        self.assertEqual(result, SpeedState.SLOW)
        self.assertEqual(self.state_machine.state_transitions, 1)
    
    def test_emergency_recovery_transitions(self):
        """Test transitions when recovering from emergency stop"""
        self.state_machine.current_state = SpeedState.EMERGENCY_STOP
        self.state_machine.state_transitions = 0
        
        # Recovery to FULL_SPEED
        result = self.state_machine.update(900.0, emergency_active=False)
        self.assertEqual(result, SpeedState.FULL_SPEED)
        self.assertEqual(self.state_machine.state_transitions, 1)
        
        # Reset for next test
        self.state_machine.current_state = SpeedState.EMERGENCY_STOP
        self.state_machine.state_transitions = 0
        
        # Recovery to SLOW
        result = self.state_machine.update(600.0, emergency_active=False)
        self.assertEqual(result, SpeedState.SLOW)
        self.assertEqual(self.state_machine.state_transitions, 1)
        
        # Reset for next test
        self.state_machine.current_state = SpeedState.EMERGENCY_STOP
        self.state_machine.state_transitions = 0
        
        # Recovery to STOP
        result = self.state_machine.update(300.0, emergency_active=False)
        self.assertEqual(result, SpeedState.STOP)
        self.assertEqual(self.state_machine.state_transitions, 1)
    
    def test_hysteresis_prevents_oscillation(self):
        """Test that hysteresis prevents rapid state oscillation"""
        self.state_machine.current_state = SpeedState.FULL_SPEED
        
        # Transition to SLOW
        self.state_machine.update(750.0, emergency_active=False)
        self.assertEqual(self.state_machine.current_state, SpeedState.SLOW)
        
        # Small increase should not transition back to FULL_SPEED
        result = self.state_machine.update(800.0, emergency_active=False)
        self.assertEqual(result, SpeedState.SLOW)
        
        # Need to go above hysteresis threshold to transition back
        result = self.state_machine.update(851.0, emergency_active=False)
        self.assertEqual(result, SpeedState.FULL_SPEED)
    
    def test_state_transition_counting(self):
        """Test that state transitions are counted correctly"""
        initial_transitions = self.state_machine.state_transitions
        
        # No change - no transition
        self.state_machine.update(900.0, emergency_active=False)
        self.assertEqual(self.state_machine.state_transitions, initial_transitions)
        
        # State change - should increment
        self.state_machine.update(750.0, emergency_active=False)
        self.assertEqual(self.state_machine.state_transitions, initial_transitions + 1)
        
        # Another state change
        self.state_machine.update(350.0, emergency_active=False)
        self.assertEqual(self.state_machine.state_transitions, initial_transitions + 2)
        
        # Emergency stop
        self.state_machine.update(350.0, emergency_active=True)
        self.assertEqual(self.state_machine.state_transitions, initial_transitions + 3)
    
    def test_custom_thresholds(self):
        """Test state machine with custom thresholds"""
        custom_machine = SpeedControlStateMachine(
            full_speed_threshold=1000.0,
            slow_speed_threshold=500.0,
            hysteresis=100.0
        )
        
        # Test custom boundaries
        self.assertEqual(custom_machine.full_to_slow_threshold, 900.0)  # 1000 - 100
        self.assertEqual(custom_machine.slow_to_full_threshold, 1100.0)  # 1000 + 100
        self.assertEqual(custom_machine.slow_to_stop_threshold, 400.0)   # 500 - 100
        self.assertEqual(custom_machine.stop_to_slow_threshold, 600.0)   # 500 + 100
        
        # Test transitions with custom thresholds
        result = custom_machine.update(900.0, emergency_active=False)
        self.assertEqual(result, SpeedState.SLOW)
        
        result = custom_machine.update(400.0, emergency_active=False)
        self.assertEqual(result, SpeedState.STOP)
    
    def test_edge_case_distances(self):
        """Test state machine with edge case distances"""
        # Very small distance
        result = self.state_machine.update(0.0, emergency_active=False)
        # Should handle gracefully (likely STOP state)
        self.assertIn(result, [SpeedState.STOP, SpeedState.SLOW, SpeedState.FULL_SPEED])
        
        # Very large distance
        result = self.state_machine.update(10000.0, emergency_active=False)
        # Should handle gracefully (likely FULL_SPEED state)
        self.assertIn(result, [SpeedState.STOP, SpeedState.SLOW, SpeedState.FULL_SPEED])
        
        # Negative distance (invalid but should handle)
        result = self.state_machine.update(-100.0, emergency_active=False)
        self.assertIn(result, [SpeedState.STOP, SpeedState.SLOW, SpeedState.FULL_SPEED])


class TestStateMachineSequences(unittest.TestCase):
    """Test sequences of state machine operations"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.state_machine = SpeedControlStateMachine(
            full_speed_threshold=800.0,
            slow_speed_threshold=400.0,
            hysteresis=50.0
        )
    
    def test_complete_approach_sequence(self):
        """Test complete object approach sequence"""
        # Start far away - FULL_SPEED
        result = self.state_machine.update(1000.0, emergency_active=False)
        self.assertEqual(result, SpeedState.FULL_SPEED)
        
        # Approach to slow zone
        result = self.state_machine.update(750.0, emergency_active=False)
        self.assertEqual(result, SpeedState.SLOW)
        
        # Continue approach to stop zone
        result = self.state_machine.update(350.0, emergency_active=False)
        self.assertEqual(result, SpeedState.STOP)
        
        # Should have 2 transitions
        self.assertEqual(self.state_machine.state_transitions, 2)
    
    def test_complete_departure_sequence(self):
        """Test complete object departure sequence"""
        # Start in STOP state
        self.state_machine.current_state = SpeedState.STOP
        self.state_machine.state_transitions = 0
        
        # Move away to slow zone
        result = self.state_machine.update(450.0, emergency_active=False)
        self.assertEqual(result, SpeedState.SLOW)
        
        # Continue away to full speed zone
        result = self.state_machine.update(850.0, emergency_active=False)
        self.assertEqual(result, SpeedState.FULL_SPEED)
        
        # Should have 2 transitions
        self.assertEqual(self.state_machine.state_transitions, 2)
    
    def test_emergency_interrupt_sequence(self):
        """Test emergency interrupt during normal operation"""
        # Normal operation
        self.state_machine.update(600.0, emergency_active=False)  # SLOW
        initial_transitions = self.state_machine.state_transitions
        
        # Emergency interrupt
        result = self.state_machine.update(600.0, emergency_active=True)
        self.assertEqual(result, SpeedState.EMERGENCY_STOP)
        self.assertEqual(self.state_machine.state_transitions, initial_transitions + 1)
        
        # Emergency clear - should return to appropriate state for distance
        result = self.state_machine.update(600.0, emergency_active=False)
        self.assertEqual(result, SpeedState.SLOW)
        self.assertEqual(self.state_machine.state_transitions, initial_transitions + 2)


if __name__ == '__main__':
    unittest.main()
