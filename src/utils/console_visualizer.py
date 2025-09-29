"""
Console-based visualization component.
"""

import os
from datetime import datetime, timezone, timedelta
from .data_structures import SpeedState, SystemState
from .config_manager import ConfigManager


class ConsoleVisualizer:
    """Console-based visualization"""
    
    def __init__(self, config: ConfigManager, system_type="SINGLE-PROCESS"):
        self.config = config
        self.system_type = system_type
    
    def clear_screen(self):
        """Clear console screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_state(self, state: SystemState):
        """Display current system state"""
        self.clear_screen()
        
        print("=" * 60)
        print(f"🤖 COBOT {self.system_type} CONTROL SYSTEM")
        print("=" * 60)
        
        # Speed state with visual indicator
        state_indicators = {
            SpeedState.FULL_SPEED: "🟢 FULL_SPEED",
            SpeedState.SLOW: "🟡 SLOW",
            SpeedState.STOP: "🔴 STOP",
            SpeedState.EMERGENCY_STOP: "🚨 EMERGENCY_STOP"
        }
        
        print(f"📊 Speed State: {state_indicators.get(state.speed_state, str(state.speed_state))}")
        freeze_indicator = " (FROZEN)" if state.speed_state in [SpeedState.STOP, SpeedState.EMERGENCY_STOP] else " (LIVE)"
        print(f"📏 Proximity: {state.proximity_distance:.1f} mm{freeze_indicator}")
        print(f"🚨 Emergency: {'ACTIVE' if state.emergency_active else 'CLEAR'}")
        print(f"🔄 Transitions: {state.state_transitions}")
        
        # Show process ID if available
        if state.process_id:
            print(f"🆔 Process ID: {state.process_id}")
        else:
            print(f"🆔 Process ID: single_process")
            
        est_time = datetime.fromtimestamp(state.timestamp, tz=timezone(timedelta(hours=-5)))
        print(f"⏰ Timestamp: {est_time.strftime('%H:%M:%S.%f')[:-3]} EST")
        
        # Visual proximity bar
        max_distance = 1300
        bar_length = 40
        filled_length = int(bar_length * min(state.proximity_distance / max_distance, 1.0))
        bar = "█" * filled_length + "░" * (bar_length - filled_length)
        print(f"📊 Distance: |{bar}| {state.proximity_distance:.1f}mm")
        
        # Thresholds with hysteresis bands
        full_speed_threshold = self.config.get('full_speed_distance', 800)
        slow_speed_threshold = self.config.get('slow_speed_distance', 400)
        hysteresis = self.config.get('hysteresis', 50)
        
        print(f"\n🎯 Thresholds (with {hysteresis}mm hysteresis):")
        print(f"   🟢 → 🟡: {full_speed_threshold - hysteresis}mm (Full → Slow)")
        print(f"   🟡 → 🟢: {full_speed_threshold + hysteresis}mm (Slow → Full)")
        print(f"   🟡 → 🔴: {slow_speed_threshold - hysteresis}mm (Slow → Stop)")
        print(f"   🔴 → 🟡: {slow_speed_threshold + hysteresis}mm (Stop → Slow)")
        
        # Show current range
        current_distance = state.proximity_distance
        if current_distance >= full_speed_threshold + hysteresis:
            range_info = "🟢 Full speed range"
        elif current_distance <= full_speed_threshold - hysteresis and current_distance >= slow_speed_threshold + hysteresis:
            range_info = "🟡 Slow speed range"  
        elif current_distance <= slow_speed_threshold - hysteresis:
            range_info = "🔴 Stop range"
        elif current_distance > full_speed_threshold - hysteresis and current_distance < full_speed_threshold + hysteresis:
            range_info = "🟢 Full/Slow transition zone"
        elif current_distance > slow_speed_threshold - hysteresis and current_distance < slow_speed_threshold + hysteresis:
            range_info = "🟡 Slow/Stop transition zone"
        else:
            range_info = "🟡 Slow speed range"
        
        print(f"   Current: {range_info}")
        
        # Show appropriate controls based on system type
        if self.system_type == "SINGLE-PROCESS":
            print("\n⌨️  Controls: 'e'=emergency, 'c'=clear, 'q'=quit")
        else:
            print("\n🎬 Autonomous demo running...")
            
        print("=" * 60)
