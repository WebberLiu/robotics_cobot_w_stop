#!/usr/bin/env python3
"""
Cobot Control System - Multi-Process Demo
True multi-process implementation with inter-process communication
"""

import time
import os
import sys
import multiprocessing as mp
from multiprocessing import Process, Queue, Event
import signal

# Add utils to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils import (
    ConfigManager, ProcessMessage,
    ProximitySensorProcess, EmergencyStopProcess, SpeedControlProcess,
    AutoDemoProcess, VisualizationLoggerProcess
)

# Windows console encoding fix
import platform
if platform.system() == "Windows":
    import codecs
    import locale
    # Try to set UTF-8 encoding for console output
    try:
        # For Python 3.7+
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, OSError):
        # Fallback for older Python or restricted environments
        pass


# Top-level functions for multiprocessing (must be picklable)
def _run_proximity_sensor(output_queue, control_queue, config):
    """Run proximity sensor process"""
    sensor = ProximitySensorProcess(output_queue, control_queue, config)
    sensor.run()

def _run_emergency_stop(output_queue, input_queue, config):
    """Run emergency stop process"""
    emergency = EmergencyStopProcess(output_queue, input_queue, config)
    emergency.run()

def _run_speed_control(proximity_queue, emergency_queue, output_queue, control_queue, config):
    """Run speed control process"""
    control = SpeedControlProcess(proximity_queue, emergency_queue, output_queue, control_queue, config)
    control.run()

def _run_auto_demo(emergency_queue, shutdown_event, config):
    """Run autonomous demo process"""
    demo = AutoDemoProcess(emergency_queue, shutdown_event, config)
    demo.run()

def _run_visualization(system_state_queue, shutdown_event, config):
    """Run visualization process"""
    viz = VisualizationLoggerProcess(system_state_queue, shutdown_event, config)
    viz.run()


class MultiProcessCobotSystem:
    """🎯 Main Multi-Process Cobot Control System"""
    
    def __init__(self, config_path="config/cobot_params.yaml"):
        self.config = ConfigManager(config_path, "multiprocess_demo")
        
        # Inter-process communication
        self.proximity_readings_queue = Queue(maxsize=100)
        self.emergency_commands_queue = Queue(maxsize=50)
        self.emergency_state_queue = Queue(maxsize=50)
        self.system_state_queue = Queue(maxsize=50)
        self.proximity_control_queue = Queue(maxsize=10)
        
        # Process synchronization
        self.shutdown_event = Event()
        
        # Process references
        self.processes = []
    
    def run(self):
        """Run the multi-process system"""
        print("COBOT Multi-Process Control System")
        print("=" * 50)
        print("Starting processes...")
        
        try:
            # Start all processes
            self._start_processes()
            
            print("[OK] All processes started successfully!")
            print("🎬 Autonomous demonstration running...")
            print("📊 Real-time visualization will appear shortly...")
            print("🚨 Emergency stops will be triggered randomly during demo...")
            print("⏱️  Demo will automatically complete and shut down...")
            
            # Monitor processes while running
            while not self.shutdown_event.is_set():
                # Check if any critical processes have died
                dead_processes = []
                for process in self.processes:
                    if not process.is_alive():
                        dead_processes.append(process.name)
                
                if dead_processes:
                    print(f"[ERROR] Processes died: {dead_processes}")
                    self.shutdown_event.set()
                    break
                
                # Brief pause
                time.sleep(0.5)
            
        except KeyboardInterrupt:
            print("\n[INTERRUPT] System interrupted")
            self.shutdown_event.set()
        except Exception as e:
            print(f"[ERROR] System error: {e}")
            self.shutdown_event.set()
        finally:
            self._cleanup_processes()
            print("[SHUTDOWN] System shutdown complete")
    
    def _start_processes(self):
        """Start all system processes"""
        # Process 1: Proximity Sensor
        proximity_process = Process(
            target=_run_proximity_sensor,
            args=(self.proximity_readings_queue, self.proximity_control_queue, self.config),
            name="ProximitySensor"
        )
        proximity_process.start()
        self.processes.append(proximity_process)
        
        # Process 2: Emergency Stop Monitor
        emergency_process = Process(
            target=_run_emergency_stop,
            args=(self.emergency_state_queue, self.emergency_commands_queue, self.config),
            name="EmergencyStop"
        )
        emergency_process.start()
        self.processes.append(emergency_process)
        
        # Process 3: Speed Control Logic
        control_process = Process(
            target=_run_speed_control,
            args=(self.proximity_readings_queue, self.emergency_state_queue, 
                  self.system_state_queue, self.proximity_control_queue, self.config),
            name="SpeedControl"
        )
        control_process.start()
        self.processes.append(control_process)
        
        # Process 4: Autonomous Demo Controller
        demo_process = Process(
            target=_run_auto_demo,
            args=(self.emergency_commands_queue, self.shutdown_event, self.config),
            name="AutoDemo"
        )
        demo_process.start()
        self.processes.append(demo_process)
        
        # Process 5: Visualization and Logging
        viz_process = Process(
            target=_run_visualization,
            args=(self.system_state_queue, self.shutdown_event, self.config),
            name="Visualization"
        )
        viz_process.start()
        self.processes.append(viz_process)
        
        time.sleep(1)  # Let processes initialize
    
    def _cleanup_processes(self):
        """Clean up all processes"""
        print("[CLEANUP] Cleaning up processes...")
        
        # Signal shutdown to all processes
        for _ in range(10):  # Send multiple shutdown signals
            try:
                shutdown_msg = ProcessMessage(
                    message_type="shutdown",
                    data={},
                    timestamp=time.time(),
                    source_process="main"
                )
                self.proximity_control_queue.put_nowait(shutdown_msg)
            except:
                pass
        
        # Wait for processes to finish gracefully
        for process in self.processes:
            if process.is_alive():
                process.join(timeout=2.0)
                if process.is_alive():
                    print(f"[WARN] Force terminating {process.name}")
                    process.terminate()
                    process.join(timeout=1.0)


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Cobot Multi-Process Control System")
    parser.add_argument("--config", default="config/cobot_params.yaml", 
                       help="Configuration file path")
    parser.add_argument("--no-logging", action="store_true",
                       help="Disable file logging")
    
    args = parser.parse_args()
    
    # Override logging setting if specified
    if args.no_logging:
        # Create temporary config manager to disable logging
        config = ConfigManager(args.config, "multiprocess_demo")
        config.config['enable_file_logging'] = False
    
    try:
        system = MultiProcessCobotSystem(args.config)
        system.run()
    except Exception as e:
        print(f"[ERROR] Failed to start system: {e}")
        sys.exit(1)


if __name__ == "__main__":
    # Required for Windows multiprocessing
    mp.freeze_support()
    main()
