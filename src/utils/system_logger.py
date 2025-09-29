"""
System logging and reporting component.
"""

import json
from datetime import datetime, timezone, timedelta
from .data_structures import SystemState
from .config_manager import ConfigManager


class SystemLogger:
    """Handles system logging and reporting"""
    
    def __init__(self, config: ConfigManager):
        self.config = config
        self.enabled = config.get('enable_file_logging', False)
        self.log_file_path = config.get('log_file_path', 'cobot_system_log.json')
        self.generate_report = config.get('generate_summary_report', True)
        self.log_entries = []
        
        if self.enabled:
            # Clear previous log
            with open(self.log_file_path, 'w') as f:
                f.write("")
            print(f"📝 Logging enabled to: {self.log_file_path}")
    
    def log_state(self, state: SystemState):
        """Log current state"""
        if not self.enabled:
            return
            
        log_entry = {
            "timestamp": datetime.fromtimestamp(state.timestamp, tz=timezone(timedelta(hours=-5))).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + " EST",
            "speed_state": state.speed_state.value,
            "proximity_distance": state.proximity_distance,
            "emergency_active": state.emergency_active,
            "state_transitions": state.state_transitions
        }
        
        # Add process ID if available
        if state.process_id:
            log_entry["process_id"] = state.process_id
        
        # Write to file immediately
        with open(self.log_file_path, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
        
        self.log_entries.append(log_entry)
    
    def save_log_entries(self, entries):
        """Save a batch of log entries to file (for multi-process use)"""
        if not self.enabled:
            return
            
        try:
            with open(self.log_file_path, 'w') as f:
                for entry in entries:
                    f.write(json.dumps(entry) + '\n')
            print(f"💾 Saved {len(entries)} log entries to {self.log_file_path}")
        except Exception as e:
            print(f"❌ Error saving log file: {e}")
    
    def generate_summary_report(self) -> str:
        """Generate session summary report"""
        if not self.enabled or not self.generate_report or not self.log_entries:
            return "No log data available"
        
        # Since timestamps are now strings, we can't calculate duration easily
        # Just show entry count and first/last timestamps
        first_time = self.log_entries[0]["timestamp"]
        last_time = self.log_entries[-1]["timestamp"]
        
        # Count states and events
        state_counts = {}
        emergency_events = 0
        last_emergency = False
        
        for entry in self.log_entries:
            state = entry["speed_state"]
            state_counts[state] = state_counts.get(state, 0) + 1
            
            if entry["emergency_active"] and not last_emergency:
                emergency_events += 1
            last_emergency = entry["emergency_active"]
        
        report = f"""
=== COBOT SYSTEM SESSION REPORT ===
Start Time: {first_time}
End Time: {last_time}
Total Log Entries: {len(self.log_entries)}
Total State Transitions: {self.log_entries[-1]["state_transitions"]}
Emergency Events: {emergency_events}

State Distribution:
"""
        
        for state, count in state_counts.items():
            percentage = (count / len(self.log_entries)) * 100
            report += f"  {state}: {count} entries ({percentage:.1f}%)\n"
        
        # Save report to file
        if self.generate_report:
            report_file = "cobot_session_report.txt"
            with open(report_file, "w") as f:
                f.write(report)
            report += f"\n📁 Report saved to: {report_file}"
        
        return report
