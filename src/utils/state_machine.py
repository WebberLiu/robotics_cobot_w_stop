"""
State machine for speed control with hysteresis.
"""

from .data_structures import SpeedState


class SpeedControlStateMachine:
    """State machine for speed control with hysteresis"""
    
    def __init__(self, full_speed_threshold=800.0, slow_speed_threshold=400.0, hysteresis=50.0):
        self.full_speed_threshold = full_speed_threshold
        self.slow_speed_threshold = slow_speed_threshold
        self.hysteresis = hysteresis
        
        self.current_state = SpeedState.FULL_SPEED
        self.state_transitions = 0
        
        # Hysteresis boundaries
        self.full_to_slow_threshold = self.full_speed_threshold - self.hysteresis
        self.slow_to_full_threshold = self.full_speed_threshold + self.hysteresis
        self.slow_to_stop_threshold = self.slow_speed_threshold - self.hysteresis
        self.stop_to_slow_threshold = self.slow_speed_threshold + self.hysteresis
    
    def update(self, proximity_distance: float, emergency_active: bool) -> SpeedState:
        """Update state machine and return new state"""
        previous_state = self.current_state
        
        # Emergency stop always takes priority
        if emergency_active:
            self.current_state = SpeedState.EMERGENCY_STOP
        else:
            # Normal proximity-based state transitions when not in emergency
            self.current_state = self._determine_proximity_state(proximity_distance)
        
        # Count state transitions
        if previous_state != self.current_state:
            self.state_transitions += 1
            
        return self.current_state
    
    def _determine_proximity_state(self, distance: float) -> SpeedState:
        """Determine state based on proximity with hysteresis"""
        current = self.current_state
        
        # If coming from emergency state, determine initial state based on distance thresholds
        if current == SpeedState.EMERGENCY_STOP:
            if distance >= self.full_speed_threshold:
                return SpeedState.FULL_SPEED
            elif distance >= self.slow_speed_threshold:
                return SpeedState.SLOW
            else:
                return SpeedState.STOP
        
        # Normal hysteresis logic for other states
        if current == SpeedState.FULL_SPEED:
            if distance <= self.full_to_slow_threshold:
                return SpeedState.SLOW
            return SpeedState.FULL_SPEED
            
        elif current == SpeedState.SLOW:
            if distance >= self.slow_to_full_threshold:
                return SpeedState.FULL_SPEED
            elif distance <= self.slow_to_stop_threshold:
                return SpeedState.STOP
            return SpeedState.SLOW
            
        elif current == SpeedState.STOP:
            if distance >= self.stop_to_slow_threshold:
                return SpeedState.SLOW
            return SpeedState.STOP
            
        return current
