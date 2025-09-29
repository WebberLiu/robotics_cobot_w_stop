#!/usr/bin/env python3
"""
Cobot Control System - Unified Demo
Configuration-driven standalone demonstration with optional logging
"""

import time
import threading
import os
import sys
import queue
import platform
from typing import Optional

# Add utils to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils import (
    SpeedState, EmergencyEvent, SystemState, EmergencyCommand,
    ConfigManager, SpeedControlStateMachine, ProximitySensor,
    ConsoleVisualizer, SystemLogger
)

class CobotControlSystem:
    """Main cobot control system"""
    
    def __init__(self, config_path="config/cobot_params.yaml"):
        self.config = ConfigManager(config_path)
        
        # Initialize components with config values
        self.state_machine = SpeedControlStateMachine(
            full_speed_threshold=self.config.get('full_speed_distance', 800.0),
            slow_speed_threshold=self.config.get('slow_speed_distance', 400.0),
            hysteresis=self.config.get('hysteresis', 50.0)
        )
        
        self.proximity_sensor = ProximitySensor(
            mode=self.config.get('simulation_mode', 'scripted')
        )
        
        self.visualizer = ConsoleVisualizer(self.config, "SINGLE-PROCESS")
        self.logger = SystemLogger(self.config)
        
        # Emergency stop system with dedicated threading
        self.emergency_active = False
        self.emergency_queue = queue.Queue(maxsize=100)
        self.emergency_lock = threading.Lock()
        
        self.running = False
        self.control_rate = self.config.get('control_rate', 10.0)
        
        # Thread references
        self.emergency_thread = None
        self.input_thread = None
        
        # Priority settings
        self.enable_thread_priority = self.config.get('enable_thread_priority', False)
    
    def _set_thread_priority(self, thread, priority_level="normal"):
        """Set OS-level thread priority (platform-dependent)"""
        if not self.enable_thread_priority:
            return
            
        try:
            if platform.system() == "Windows":
                import ctypes
                from ctypes import wintypes
                
                # Windows thread priority constants
                THREAD_PRIORITY_MAP = {
                    "critical": 15,      # THREAD_PRIORITY_TIME_CRITICAL
                    "highest": 2,        # THREAD_PRIORITY_HIGHEST  
                    "above_normal": 1,   # THREAD_PRIORITY_ABOVE_NORMAL
                    "normal": 0,         # THREAD_PRIORITY_NORMAL
                    "below_normal": -1,  # THREAD_PRIORITY_BELOW_NORMAL
                    "lowest": -2         # THREAD_PRIORITY_LOWEST
                }
                
                if priority_level in THREAD_PRIORITY_MAP:
                    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
                    handle = kernel32.OpenThread(
                        0x0002,  # THREAD_SET_INFORMATION
                        False,
                        thread.ident
                    )
                    if handle:
                        kernel32.SetThreadPriority(handle, THREAD_PRIORITY_MAP[priority_level])
                        kernel32.CloseHandle(handle)
                        print(f"🔧 Set {thread.name} priority to {priority_level}")
                        
            elif platform.system() in ["Linux", "Darwin"]:  # Linux/macOS
                import ctypes
                libc = ctypes.CDLL("libc.so.6" if platform.system() == "Linux" else "libc.dylib")
                
                # POSIX thread priority (requires root on most systems)
                SCHED_FIFO = 1
                SCHED_RR = 2
                
                if priority_level == "critical":
                    # Real-time priority (requires root)
                    sched_param = ctypes.c_int(99)  # Max RT priority
                    libc.pthread_setschedparam(thread.ident, SCHED_FIFO, ctypes.byref(sched_param))
                    print(f"🔧 Set {thread.name} to real-time priority")
                    
        except Exception as e:
            print(f"⚠️  Could not set thread priority for {thread.name}: {e}")
            print("   (This is normal on most systems without admin rights)")
        
        # Initialize system state
        self.current_state = SystemState(
            speed_state=SpeedState.FULL_SPEED,
            proximity_distance=1000.0,
            emergency_active=False,
            timestamp=time.time()
        )
    
    def emergency_stop_monitor(self):
        """🧵 Dedicated Emergency Stop Thread - HIGHEST PRIORITY"""
        while self.running:
            try:
                # Non-blocking emergency queue check with short timeout
                command = self.emergency_queue.get(timeout=0.01)
                
                with self.emergency_lock:
                    if command.event == EmergencyEvent.TRIGGER:
                        if not self.emergency_active:
                            self.emergency_active = True
                            print(f"🚨 EMERGENCY STOP - Source: {command.source}")
                    
                    elif command.event == EmergencyEvent.CLEAR:
                        if self.emergency_active:
                            self.emergency_active = False
                            print(f"✅ Emergency cleared - Source: {command.source}")
                
                self.emergency_queue.task_done()
                
            except queue.Empty:
                # No emergency commands - continue monitoring
                continue
            except Exception as e:
                print(f"Emergency thread error: {e}")

    def input_monitor(self):
        """🧵 General Input Thread - NORMAL PRIORITY"""
        while self.running:
            try:
                cmd = input().strip().lower()
                timestamp = time.time()
                
                if cmd == 'e':
                    # HIGH PRIORITY: Emergency stop
                    emergency_cmd = EmergencyCommand(
                        event=EmergencyEvent.TRIGGER,
                        timestamp=timestamp,
                        source="keyboard"
                    )
                    try:
                        self.emergency_queue.put_nowait(emergency_cmd)
                    except queue.Full:
                        print("⚠️  Emergency queue full!")
                
                elif cmd == 'c':
                    # NORMAL PRIORITY: Clear emergency
                    clear_cmd = EmergencyCommand(
                        event=EmergencyEvent.CLEAR,
                        timestamp=timestamp,
                        source="keyboard"
                    )
                    try:
                        self.emergency_queue.put_nowait(clear_cmd)
                    except queue.Full:
                        print("⚠️  Emergency queue full!")
                
                elif cmd == 'q':
                    print("🛑 Shutdown requested")
                    self.running = False
                    break
                    
            except (EOFError, KeyboardInterrupt):
                self.running = False
                break
    
    def control_loop(self):
        """Main control loop"""
        last_emergency_state = False
        last_speed_state = SpeedState.FULL_SPEED
        
        while self.running:
            # Get sensor reading first
            proximity = self.proximity_sensor.get_distance()
            
            # Thread-safe emergency state read
            with self.emergency_lock:
                emergency_state = self.emergency_active
            
            # Update state machine
            speed_state = self.state_machine.update(proximity, emergency_state)
            
            # Handle freeze state changes (freeze during STOP or EMERGENCY_STOP)
            should_freeze = speed_state in [SpeedState.STOP, SpeedState.EMERGENCY_STOP]
            
            if (emergency_state != last_emergency_state or 
                speed_state != last_speed_state):
                self.proximity_sensor.set_freeze_mode(should_freeze, proximity)
                last_emergency_state = emergency_state
                last_speed_state = speed_state
            
            # Update system state
            # Ensure emergency_active matches the actual state
            actual_emergency_active = (speed_state == SpeedState.EMERGENCY_STOP)
            
            self.current_state = SystemState(
                speed_state=speed_state,
                proximity_distance=proximity,
                emergency_active=actual_emergency_active,
                timestamp=time.time(),
                state_transitions=self.state_machine.state_transitions
            )
            
            # Log the state
            self.logger.log_state(self.current_state)
            
            # Update display
            self.visualizer.display_state(self.current_state)
            
            time.sleep(1.0 / self.control_rate)
    
    def run(self):
        """Run the system"""
        print("COBOT Single-Process Control System")
        print("=" * 50)
        print("Starting single-threaded demo...")
        print("🎬 Interactive controls available...")
        print("📊 Real-time visualization with console display...")
        print("⌨️  Controls: Type 'e' + ENTER for emergency, 'c' + ENTER to clear, 'q' + ENTER to quit")
        print(f"Logging: {'Enabled' if self.logger.enabled else 'Disabled'}")
        print("Starting in 3 seconds...")
        time.sleep(3)
        
        self.running = True
        
        # Start emergency stop monitoring thread - HIGHEST PRIORITY
        self.emergency_thread = threading.Thread(
            target=self.emergency_stop_monitor,
            name="EmergencyStop",
            daemon=True
        )
        self.emergency_thread.start()
        self._set_thread_priority(self.emergency_thread, "critical")
        
        # Start input monitoring thread - NORMAL PRIORITY  
        self.input_thread = threading.Thread(
            target=self.input_monitor,
            name="InputMonitor", 
            daemon=True
        )
        self.input_thread.start()
        self._set_thread_priority(self.input_thread, "normal")
        
        try:
            self.control_loop()
        except KeyboardInterrupt:
            print("\nSystem interrupted")
        finally:
            self.running = False
            
            # Generate final report
            if self.logger.enabled:
                report = self.logger.generate_summary_report()
                print("\n" + report)
                print(f"\n📁 Log file: {self.logger.log_file_path}")
            
            print("\nSystem shutdown complete.")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Cobot Control System Demo')
    parser.add_argument('--config', '-c', default='config/cobot_params.yaml',
                      help='Configuration file path')
    parser.add_argument('--no-logging', action='store_true',
                      help='Disable logging regardless of config')
    
    args = parser.parse_args()
    
    system = CobotControlSystem(args.config)
    
    # Override logging if requested
    if args.no_logging:
        system.logger.enabled = False
        print("🚫 Logging disabled by command line argument")
    
    system.run()


if __name__ == '__main__':
    main()
