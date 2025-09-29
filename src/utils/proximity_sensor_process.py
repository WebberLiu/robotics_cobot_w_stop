"""
Proximity Sensor Process for multi-process cobot system.
"""

import time
import random
import os
from multiprocessing import Queue
from .data_structures import ProximityReading, ProcessMessage
from .config_manager import ConfigManager


class ProximitySensorProcess:
    """🔧 Process 1: Proximity Sensor Simulation"""
    
    def __init__(self, output_queue: Queue, control_queue: Queue, config: ConfigManager):
        self.output_queue = output_queue
        self.control_queue = control_queue
        self.config = config
        self.running = True
        self.simulation_mode = config.get('simulation_mode', 'scripted')
        self.update_rate = config.get('proximity_update_rate', 20.0)
        self.emergency_frozen = False
        self.frozen_distance = 1000.0
        
    def run(self):
        """Main proximity sensor process loop"""
        print(f"[PROXIMITY] Process [{os.getpid()}] started")
        
        try:
            if self.simulation_mode == 'scripted':
                self._run_scripted_simulation()
            elif self.simulation_mode == 'random':
                self._run_random_simulation()
            else:
                self._run_static_simulation()
        except KeyboardInterrupt:
            pass
        except Exception as e:
            print(f"❌ Proximity sensor error: {e}")
        finally:
            print(f"[PROXIMITY] Process [{os.getpid()}] stopped")
    
    def _check_control_messages(self):
        """Check for control messages"""
        try:
            while not self.control_queue.empty():
                msg = self.control_queue.get_nowait()
                if msg.message_type in ["emergency_freeze", "stop_freeze"]:
                    self.emergency_frozen = True
                    self.frozen_distance = msg.data.get("distance", self.frozen_distance)
                    freeze_reason = "Emergency" if msg.message_type == "emergency_freeze" else "Stop"
                    print(f"[PROXIMITY] {freeze_reason} freeze at {self.frozen_distance:.1f}mm")
                elif msg.message_type in ["emergency_unfreeze", "stop_unfreeze"]:
                    self.emergency_frozen = False
                    unfreeze_reason = "Emergency cleared" if msg.message_type == "emergency_unfreeze" else "Stop cleared"
                    print(f"[PROXIMITY] {unfreeze_reason} - resuming simulation")
                elif msg.message_type == "shutdown":
                    self.running = False
        except:
            pass
    
    def _send_reading(self, distance: float):
        """Send proximity reading to other processes"""
        reading = ProximityReading(
            distance=distance,
            timestamp=time.time(),
            source_process=f"proximity_sensor_{os.getpid()}"
        )
        try:
            self.output_queue.put_nowait(reading)
        except:
            pass  # Queue might be full
    
    def _run_scripted_simulation(self):
        """Run scripted proximity simulation"""
        script = []
        # Generate smooth approach: 1200mm to 250mm in 10mm steps
        for distance in range(1200, 240, -10):
            script.append(distance)
        
        # Generate smooth departure: 250mm to 1200mm in 10mm steps  
        for distance in range(250, 1210, 10):
            script.append(distance)
        script_index = 0
        
        while self.running:
            self._check_control_messages()
            
            if self.emergency_frozen:
                distance = self.frozen_distance
            else:
                distance = script[script_index]
                script_index = (script_index + 1) % len(script)
            
            self._send_reading(distance)
            time.sleep(1.0 / self.update_rate)
    
    def _run_random_simulation(self):
        """Run random proximity simulation with realistic movement"""
        current_distance = 1000.0  # Start at 1000mm
        velocity = 0.0  # Current velocity (mm per update)
        
        while self.running:
            self._check_control_messages()
            
            if self.emergency_frozen:
                distance = self.frozen_distance
            else:
                # Random walk with momentum - more realistic object movement
                # Add random acceleration between -5 and +5 mm/s² (smaller, smoother)
                acceleration = random.uniform(-5, 5)
                velocity += acceleration
                
                # Apply some damping to prevent runaway velocity
                velocity *= 0.98
                
                # Limit velocity to reasonable range (smaller steps)
                velocity = max(-15, min(15, velocity))
                
                # Update position
                current_distance += velocity
                
                # Keep within reasonable bounds with soft bouncing
                if current_distance < 200:
                    current_distance = 200
                    velocity = abs(velocity) * 0.3  # Gentle bounce back
                elif current_distance > 1300:
                    current_distance = 1300
                    velocity = -abs(velocity) * 0.3  # Gentle bounce back
                
                distance = current_distance
            
            self._send_reading(distance)
            time.sleep(1.0 / self.update_rate)
    
    def _run_static_simulation(self):
        """Run static proximity simulation"""
        distance = 600.0  # Static distance - in slow speed range
        
        while self.running:
            self._check_control_messages()
            
            if self.emergency_frozen:
                distance = self.frozen_distance
            # else: distance stays the same static value
            
            self._send_reading(distance)
            time.sleep(1.0 / self.update_rate)
