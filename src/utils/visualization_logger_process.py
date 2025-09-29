"""
Visualization and Logger Process for multi-process cobot system.
"""

import time
import os
from multiprocessing import Queue, Event
from .data_structures import SpeedState, SystemState
from .config_manager import ConfigManager
from .console_visualizer import ConsoleVisualizer
from .system_logger import SystemLogger


class VisualizationLoggerProcess:
    """📊 Process 5: Visualization and Logging"""
    
    def __init__(self, system_state_queue: Queue, shutdown_event: Event, config: ConfigManager):
        self.system_state_queue = system_state_queue
        self.shutdown_event = shutdown_event
        self.config = config
        self.running = True
        self.enable_logging = config.get('enable_file_logging', True)
        
        # Use the shared visualizer and logger
        self.visualizer = ConsoleVisualizer(config, "MULTI-PROCESS")
        self.logger = SystemLogger(config)
        
    def run(self):
        """Main visualization and logging process loop"""
        print(f"[VISUAL] Process [{os.getpid()}] started")
        print(f"Logging: {'Enabled' if self.enable_logging else 'Disabled'}")
        
        # Initialize display
        latest_state = SystemState(
            speed_state=SpeedState.FULL_SPEED,
            proximity_distance=1000.0,
            emergency_active=False,
            timestamp=time.time(),
            process_id="visual_init",
            state_transitions=0
        )
        
        try:
            # Keep the visualization running
            while self.running and not self.shutdown_event.is_set():
                # Get latest system state
                new_state = None
                try:
                    # Get the most recent state
                    while not self.system_state_queue.empty():
                        new_state = self.system_state_queue.get_nowait()
                except:
                    pass
                
                # Update display with new state or keep showing last state
                if new_state:
                    latest_state = new_state
                
                # Always update display (even if no new data)
                self.visualizer.display_state(latest_state)
                
                # Log if enabled and we have new data
                if new_state and self.enable_logging:
                    self.logger.log_state(new_state)
                
                # Update every 100ms for smooth display
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\n[VISUAL] Visualization interrupted")
        except Exception as e:
            print(f"\n[ERROR] Visualization error: {e}")
        finally:
            if self.enable_logging and self.logger.log_entries:
                report = self.logger.generate_summary_report()
                print(report)
            print(f"\n[VISUAL] Process [{os.getpid()}] stopped")
