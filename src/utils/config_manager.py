"""
Configuration management for the cobot control system.
"""

import os
from typing import Dict, Any

try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


class ConfigManager:
    """Manages configuration from YAML file with fallback defaults"""
    
    def __init__(self, config_path="config/cobot_params.yaml", config_section="demo"):
        self.config_path = config_path
        self.config_section = config_section
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        if not YAML_AVAILABLE:
            print("⚠️  PyYAML not installed. Using built-in configuration.")
            return self.get_default_config()
            
        try:
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f)
                
                # Try to get the specific section first
                if self.config_section in config:
                    return {**self.get_default_config(), **config[self.config_section]}
                # Fallback to 'demo' section if multiprocess_demo not found
                elif 'demo' in config:
                    return {**self.get_default_config(), **config['demo']}
                else:
                    print(f"⚠️  No '{self.config_section}' or 'demo' section found in config")
                    return self.get_default_config()
                    
        except FileNotFoundError:
            print(f"⚠️  Config file not found: {self.config_path}")
            print("Using default configuration")
            return self.get_default_config()
        except Exception as e:
            print(f"⚠️  Error loading config: {e}")
            print("Using default configuration")
            return self.get_default_config()
    
    def get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'enable_file_logging': True,
            'log_file_path': 'cobot_system_log.json',
            'generate_summary_report': True,
            'simulation_mode': 'scripted',
            'full_speed_distance': 800.0,
            'slow_speed_distance': 400.0,
            'hysteresis': 50.0,
            'control_rate': 10.0,
            'enable_thread_priority': False,
            'proximity_update_rate': 20.0,
            'emergency_response_timeout': 0.005
        }
    
    def get(self, key: str, default=None):
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set_config_section(self, section: str):
        """Set the configuration section to use"""
        self.config_section = section
        self.config = self.load_config()
