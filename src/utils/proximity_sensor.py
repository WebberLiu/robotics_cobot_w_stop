"""
Proximity sensor simulation component.
"""

import random
import time


class ProximitySensor:
    """Simulates proximity sensor readings"""
    
    def __init__(self, mode="scripted"):
        self.mode = mode
        self.current_distance = 1000.0
        self.simulation_time = 0.0
        self.emergency_mode = False
        self.emergency_distance = 1000.0
        
    def set_freeze_mode(self, should_freeze: bool, current_distance: float = None):
        """Set freeze mode - freezes readings during stop or emergency"""
        if should_freeze and not self.emergency_mode:
            self.emergency_mode = True
            self.emergency_distance = current_distance if current_distance else self.current_distance
        elif not should_freeze:
            self.emergency_mode = False
        
    def get_distance(self) -> float:
        """Get current distance reading"""
        # During emergency stop, return frozen reading
        if self.emergency_mode:
            return self.emergency_distance
            
        self.simulation_time += 0.1
        
        if self.mode == "static":
            return 500.0
            
        elif self.mode == "random":
            change = random.uniform(-50.0, 50.0)
            self.current_distance += change
            self.current_distance = max(100.0, min(1200.0, self.current_distance))
            return self.current_distance
            
        elif self.mode == "scripted":
            cycle_time = 20.0
            progress = (self.simulation_time % cycle_time) / cycle_time
            
            if progress < 0.5:
                normalized = progress * 2.0
                distance = 1200.0 - (1200.0 - 100.0) * normalized
            else:
                normalized = (progress - 0.5) * 2.0
                distance = 100.0 + (1200.0 - 100.0) * normalized
                
            noise = random.uniform(-20.0, 20.0)
            self.current_distance = max(100.0, min(1200.0, distance + noise))
            return self.current_distance
        
        return 1000.0
