"""
Auto Demo Process for multi-process cobot system.
"""

import time
import random
import os
from multiprocessing import Queue, Event
from .data_structures import EmergencyCommand, EmergencyEvent
from .config_manager import ConfigManager


class AutoDemoProcess:
    """🎬 Process 4: Autonomous Demo Controller"""
    
    def __init__(self, emergency_queue: Queue, shutdown_event: Event, config: ConfigManager):
        self.emergency_queue = emergency_queue
        self.shutdown_event = shutdown_event
        self.config = config
        self.running = True
        self.demo_duration = config.get('demo_duration', 30.0)  # 30 seconds default
        self.emergency_frequency = config.get('emergency_frequency', 0.2)  # 20% chance per check
    
    def run(self):
        """Main autonomous demo controller loop"""
        print(f"[DEMO] Autonomous Demo Process [{os.getpid()}] started")
        print(f"[DEMO] Running autonomous demo for {self.demo_duration} seconds")
        print(f"[DEMO] Emergency stop frequency: {self.emergency_frequency * 100:.1f}% chance per 5-second interval")
        
        try:
            start_time = time.time()
            emergency_active = False
            next_emergency_check = start_time + 5.0  # Check every 5 seconds
            last_emergency_time = 0
            emergency_count = 0
            
            while self.running and not self.shutdown_event.is_set():
                current_time = time.time()
                elapsed_time = current_time - start_time
                
                # Check if demo duration is complete
                if elapsed_time >= self.demo_duration:
                    print(f"[DEMO] Demo duration ({self.demo_duration}s) completed")
                    print(f"[DEMO] Total emergency stops triggered: {emergency_count}")
                    self._send_shutdown_command()
                    break
                
                # Random emergency stop/clear logic
                if current_time >= next_emergency_check:
                    if not emergency_active:
                        # Chance to trigger emergency stop
                        if random.random() < self.emergency_frequency:
                            print(f"[DEMO] 🚨 Triggering random emergency stop (#{emergency_count + 1})")
                            self._send_emergency_command(EmergencyEvent.TRIGGER)
                            emergency_active = True
                            emergency_count += 1
                            last_emergency_time = current_time
                    else:
                        # If emergency is active for more than 3 seconds, clear it
                        if current_time - last_emergency_time > 3.0:
                            print(f"[DEMO] ✅ Clearing emergency stop")
                            self._send_emergency_command(EmergencyEvent.CLEAR)
                            emergency_active = False
                    
                    next_emergency_check = current_time + 5.0  # Next check in 5 seconds
                
                # Show progress every 10 seconds
                if int(elapsed_time) % 10 == 0 and int(elapsed_time) > 0 and int(elapsed_time) != int(elapsed_time - 0.5):
                    remaining = self.demo_duration - elapsed_time
                    print(f"[DEMO] Progress: {elapsed_time:.0f}s elapsed, {remaining:.0f}s remaining, {emergency_count} emergencies so far")
                
                time.sleep(0.5)  # Check every 500ms
                    
        except Exception as e:
            print(f"[ERROR] Demo controller error: {e}")
        finally:
            print(f"[DEMO] Process [{os.getpid()}] stopped")
    
    def _send_emergency_command(self, event: EmergencyEvent):
        """Send an emergency command"""
        try:
            cmd = EmergencyCommand(
                event=event,
                timestamp=time.time(),
                source=f"auto_demo_{os.getpid()}"
            )
            self.emergency_queue.put_nowait(cmd)
        except Exception as e:
            print(f"[DEMO] Error sending emergency command: {e}")
    
    def _send_shutdown_command(self):
        """Send shutdown command"""
        try:
            cmd = EmergencyCommand(
                event=EmergencyEvent.SHUTDOWN,
                timestamp=time.time(),
                source=f"auto_demo_{os.getpid()}"
            )
            self.emergency_queue.put_nowait(cmd)
            self.shutdown_event.set()
            self.running = False
        except Exception as e:
            print(f"[DEMO] Error sending shutdown command: {e}")
