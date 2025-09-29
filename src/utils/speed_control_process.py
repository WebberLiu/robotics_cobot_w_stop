"""
Speed Control Process for multi-process cobot system.
"""

import time
import os
from multiprocessing import Queue
from .data_structures import SpeedState, SystemState, ProcessMessage
from .config_manager import ConfigManager


class SpeedControlProcess:
    """🎛️ Process 3: Speed Control Logic"""
    
    def __init__(self, proximity_queue: Queue, emergency_queue: Queue, output_queue: Queue, 
                 proximity_control_queue: Queue, config: ConfigManager):
        self.proximity_queue = proximity_queue
        self.emergency_queue = emergency_queue
        self.output_queue = output_queue
        self.proximity_control_queue = proximity_control_queue
        self.config = config
        self.running = True
        
        # State machine parameters
        self.full_speed_distance = config.get('full_speed_distance', 800.0)
        self.slow_speed_distance = config.get('slow_speed_distance', 400.0)
        self.hysteresis = config.get('hysteresis', 50.0)
        
        # Current state
        self.current_speed_state = SpeedState.FULL_SPEED
        self.emergency_active = False
        self.last_proximity = 1000.0
        self.state_transitions = 0
    
    def run(self):
        """Main speed control process loop"""
        print(f"[CONTROL] Process [{os.getpid()}] started")
        
        try:
            while self.running:
                # Get latest data
                proximity = self._get_latest_proximity()
                emergency = self._get_latest_emergency_state()
                
                # Update state machine
                new_state = self._update_state_machine(proximity, emergency)
                
                # Handle state changes
                if new_state != self.current_speed_state:
                    print(f"[CONTROL] State transition: {self.current_speed_state.value} → {new_state.value} (distance: {proximity:.1f}mm)")
                    self._handle_state_change(new_state, proximity)
                    self.current_speed_state = new_state
                    self.state_transitions += 1
                
                # Send system state
                self._send_system_state(proximity)
                
                time.sleep(1.0 / self.config.get('control_rate', 10.0))
                
        except KeyboardInterrupt:
            pass
        except Exception as e:
            print(f"❌ Speed control error: {e}")
        finally:
            print(f"[CONTROL] Process [{os.getpid()}] stopped")
    
    def _get_latest_proximity(self):
        """Get latest proximity reading"""
        latest_distance = self.last_proximity
        try:
            while not self.proximity_queue.empty():
                reading = self.proximity_queue.get_nowait()
                latest_distance = reading.distance
        except:
            pass
        self.last_proximity = latest_distance
        return latest_distance
    
    def _get_latest_emergency_state(self):
        """Get latest emergency state"""
        try:
            while not self.emergency_queue.empty():
                msg = self.emergency_queue.get_nowait()
                if msg.message_type == "emergency_state":
                    self.emergency_active = msg.data.get("active", False)
        except:
            pass
        return self.emergency_active
    
    def _update_state_machine(self, proximity: float, emergency: bool):
        """Update speed control state machine"""
        if emergency:
            return SpeedState.EMERGENCY_STOP
        
        # Determine state based on proximity with hysteresis
        if self.current_speed_state == SpeedState.FULL_SPEED:
            if proximity <= self.full_speed_distance - self.hysteresis:
                return SpeedState.SLOW
        elif self.current_speed_state == SpeedState.SLOW:
            if proximity >= self.full_speed_distance + self.hysteresis:
                return SpeedState.FULL_SPEED
            elif proximity <= self.slow_speed_distance - self.hysteresis:
                return SpeedState.STOP
        elif self.current_speed_state == SpeedState.STOP:
            if proximity >= self.slow_speed_distance + self.hysteresis:
                return SpeedState.SLOW
        elif self.current_speed_state == SpeedState.EMERGENCY_STOP:
            # When emergency clears, re-evaluate based on current proximity
            if proximity >= self.full_speed_distance + self.hysteresis:
                return SpeedState.FULL_SPEED
            elif proximity >= self.slow_speed_distance + self.hysteresis:
                return SpeedState.SLOW
            else:
                return SpeedState.STOP
        
        return self.current_speed_state
    
    def _handle_state_change(self, new_state: SpeedState, proximity: float):
        """Handle state changes and send control messages"""
        # Freeze proximity during both STOP and EMERGENCY_STOP states
        # This is realistic: when cobot stops, there's no relative movement
        should_freeze = new_state in [SpeedState.STOP, SpeedState.EMERGENCY_STOP]
        was_frozen = self.current_speed_state in [SpeedState.STOP, SpeedState.EMERGENCY_STOP]
        
        if should_freeze and not was_frozen:
            # Entering stop state - freeze proximity
            freeze_type = "emergency_freeze" if new_state == SpeedState.EMERGENCY_STOP else "stop_freeze"
            freeze_msg = ProcessMessage(
                message_type=freeze_type,
                data={"distance": proximity},
                timestamp=time.time(),
                source_process=f"speed_control_{os.getpid()}"
            )
            try:
                self.proximity_control_queue.put_nowait(freeze_msg)
            except:
                pass
        elif was_frozen and not should_freeze:
            # Leaving stop state - unfreeze proximity
            unfreeze_type = "emergency_unfreeze" if self.current_speed_state == SpeedState.EMERGENCY_STOP else "stop_unfreeze"
            unfreeze_msg = ProcessMessage(
                message_type=unfreeze_type,
                data={},
                timestamp=time.time(),
                source_process=f"speed_control_{os.getpid()}"
            )
            try:
                self.proximity_control_queue.put_nowait(unfreeze_msg)
            except:
                pass
    
    def _send_system_state(self, proximity: float):
        """Send current system state"""
        system_state = SystemState(
            speed_state=self.current_speed_state,
            proximity_distance=proximity,
            emergency_active=self.emergency_active,
            timestamp=time.time(),
            process_id=f"speed_control_{os.getpid()}",
            state_transitions=self.state_transitions
        )
        
        try:
            self.output_queue.put_nowait(system_state)
        except:
            pass
