"""
Emergency Stop Process for multi-process cobot system.
"""

import time
import os
from multiprocessing import Queue
from .data_structures import EmergencyCommand, EmergencyEvent, ProcessMessage
from .config_manager import ConfigManager


class EmergencyStopProcess:
    """🚨 Process 2: Emergency Stop Monitor"""
    
    def __init__(self, output_queue: Queue, input_queue: Queue, config: ConfigManager):
        self.output_queue = output_queue
        self.input_queue = input_queue
        self.config = config
        self.running = True
        self.emergency_active = False
    
    def run(self):
        """Main emergency stop process loop"""
        print(f"[EMERGENCY] Process [{os.getpid()}] started")
        
        try:
            while self.running:
                # Check for emergency commands from input process
                try:
                    while not self.input_queue.empty():
                        cmd = self.input_queue.get_nowait()
                        self._process_emergency_command(cmd)
                except:
                    pass
                
                # Send current emergency state
                self._send_emergency_state()
                
                time.sleep(self.config.get('emergency_response_timeout', 0.005))
                
        except KeyboardInterrupt:
            pass
        except Exception as e:
            print(f"❌ Emergency stop error: {e}")
        finally:
            print(f"[EMERGENCY] Process [{os.getpid()}] stopped")
    
    def _process_emergency_command(self, cmd: EmergencyCommand):
        """Process emergency command"""
        print(f"[EMERGENCY] Processing command: {cmd.event} from {cmd.source}")
        
        try:
            if cmd.event == EmergencyEvent.TRIGGER:
                if not self.emergency_active:
                    self.emergency_active = True
                    print(f"[EMERGENCY STOP] ✓ Activated - Source: {cmd.source}")
                else:
                    print(f"[EMERGENCY STOP] Already active - Source: {cmd.source}")
            elif cmd.event == EmergencyEvent.CLEAR:
                if self.emergency_active:
                    self.emergency_active = False
                    print(f"[EMERGENCY CLEAR] ✓ Cleared - Source: {cmd.source}")
                else:
                    print(f"[EMERGENCY CLEAR] Already clear - Source: {cmd.source}")
            elif cmd.event == EmergencyEvent.SHUTDOWN:
                print(f"[EMERGENCY] ✓ Shutdown command received - Source: {cmd.source}")
                self.running = False
            else:
                print(f"[EMERGENCY] ✗ Unknown event: {cmd.event}")
        except Exception as e:
            print(f"[EMERGENCY] ✗ Error processing command: {e}")
            # Don't crash the emergency process on errors
    
    def _send_emergency_state(self):
        """Send current emergency state"""
        state_msg = ProcessMessage(
            message_type="emergency_state",
            data={"active": self.emergency_active},
            timestamp=time.time(),
            source_process=f"emergency_stop_{os.getpid()}"
        )
        try:
            self.output_queue.put_nowait(state_msg)
        except:
            pass
