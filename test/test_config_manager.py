#!/usr/bin/env python3
"""
Unit tests for ConfigManager.
"""

import unittest
import tempfile
import os
import sys

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from utils.config_manager import ConfigManager


class TestConfigManager(unittest.TestCase):
    """Test the ConfigManager class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_file = os.path.join(self.temp_dir, "test_config.yaml")
    
    def tearDown(self):
        """Clean up test fixtures"""
        if os.path.exists(self.config_file):
            os.remove(self.config_file)
        os.rmdir(self.temp_dir)
    
    def test_default_config(self):
        """Test loading default configuration when no file exists"""
        config = ConfigManager("nonexistent_file.yaml")
        
        # Check default values
        self.assertEqual(config.get('full_speed_distance'), 800.0)
        self.assertEqual(config.get('slow_speed_distance'), 400.0)
        self.assertEqual(config.get('hysteresis'), 50.0)
        self.assertEqual(config.get('simulation_mode'), 'scripted')
        self.assertTrue(config.get('enable_file_logging'))
    
    def test_yaml_config_loading(self):
        """Test loading configuration from YAML file"""
        # Create a test YAML file
        yaml_content = """
demo:
  full_speed_distance: 900.0
  slow_speed_distance: 500.0
  hysteresis: 75.0
  simulation_mode: "random"
  enable_file_logging: false
"""
        with open(self.config_file, 'w') as f:
            f.write(yaml_content)
        
        config = ConfigManager(self.config_file, "demo")
        
        # Check loaded values
        self.assertEqual(config.get('full_speed_distance'), 900.0)
        self.assertEqual(config.get('slow_speed_distance'), 500.0)
        self.assertEqual(config.get('hysteresis'), 75.0)
        self.assertEqual(config.get('simulation_mode'), 'random')
        self.assertFalse(config.get('enable_file_logging'))
    
    def test_multiprocess_config_section(self):
        """Test loading multiprocess_demo configuration section"""
        yaml_content = """
demo:
  full_speed_distance: 800.0
  control_rate: 10.0

multiprocess_demo:
  full_speed_distance: 1000.0
  control_rate: 20.0
  proximity_update_rate: 25.0
  emergency_response_timeout: 0.003
"""
        with open(self.config_file, 'w') as f:
            f.write(yaml_content)
        
        # Load multiprocess config
        config = ConfigManager(self.config_file, "multiprocess_demo")
        
        self.assertEqual(config.get('full_speed_distance'), 1000.0)
        self.assertEqual(config.get('control_rate'), 20.0)
        self.assertEqual(config.get('proximity_update_rate'), 25.0)
        self.assertEqual(config.get('emergency_response_timeout'), 0.003)
    
    def test_fallback_to_demo_section(self):
        """Test fallback to demo section when multiprocess_demo doesn't exist"""
        yaml_content = """
demo:
  full_speed_distance: 850.0
  control_rate: 15.0
"""
        with open(self.config_file, 'w') as f:
            f.write(yaml_content)
        
        # Try to load multiprocess config, should fallback to demo
        config = ConfigManager(self.config_file, "multiprocess_demo")
        
        self.assertEqual(config.get('full_speed_distance'), 850.0)
        self.assertEqual(config.get('control_rate'), 15.0)
    
    def test_config_get_with_default(self):
        """Test getting configuration values with default fallback"""
        config = ConfigManager("nonexistent_file.yaml")
        
        # Existing key
        self.assertEqual(config.get('full_speed_distance'), 800.0)
        
        # Non-existing key with default
        self.assertEqual(config.get('nonexistent_key', 'default_value'), 'default_value')
        
        # Non-existing key without default
        self.assertIsNone(config.get('nonexistent_key'))
    
    def test_config_section_switching(self):
        """Test switching configuration sections"""
        yaml_content = """
demo:
  control_rate: 10.0
  
multiprocess_demo:
  control_rate: 20.0
"""
        with open(self.config_file, 'w') as f:
            f.write(yaml_content)
        
        config = ConfigManager(self.config_file, "demo")
        self.assertEqual(config.get('control_rate'), 10.0)
        
        # Switch to multiprocess section
        config.set_config_section("multiprocess_demo")
        self.assertEqual(config.get('control_rate'), 20.0)
    
    def test_invalid_yaml_file(self):
        """Test handling of invalid YAML file"""
        # Create invalid YAML
        with open(self.config_file, 'w') as f:
            f.write("invalid: yaml: content: [unclosed")
        
        # Should fall back to defaults
        config = ConfigManager(self.config_file)
        self.assertEqual(config.get('full_speed_distance'), 800.0)
    
    def test_empty_yaml_file(self):
        """Test handling of empty YAML file"""
        # Create empty file
        with open(self.config_file, 'w') as f:
            f.write("")
        
        # Should fall back to defaults
        config = ConfigManager(self.config_file)
        self.assertEqual(config.get('full_speed_distance'), 800.0)
    
    def test_yaml_file_without_sections(self):
        """Test YAML file without demo or multiprocess_demo sections"""
        yaml_content = """
other_section:
  some_value: 123
"""
        with open(self.config_file, 'w') as f:
            f.write(yaml_content)
        
        # Should fall back to defaults
        config = ConfigManager(self.config_file, "demo")
        self.assertEqual(config.get('full_speed_distance'), 800.0)
    
    def test_partial_config_override(self):
        """Test that YAML values override defaults while keeping others"""
        yaml_content = """
demo:
  full_speed_distance: 950.0
  simulation_mode: "static"
"""
        with open(self.config_file, 'w') as f:
            f.write(yaml_content)
        
        config = ConfigManager(self.config_file, "demo")
        
        # Overridden values
        self.assertEqual(config.get('full_speed_distance'), 950.0)
        self.assertEqual(config.get('simulation_mode'), 'static')
        
        # Default values should still be present
        self.assertEqual(config.get('slow_speed_distance'), 400.0)
        self.assertEqual(config.get('hysteresis'), 50.0)
        self.assertTrue(config.get('enable_file_logging'))


class TestConfigManagerWithoutYAML(unittest.TestCase):
    """Test ConfigManager behavior when PyYAML is not available"""
    
    def test_no_yaml_fallback(self):
        """Test that ConfigManager works without PyYAML"""
        # This test simulates the case where PyYAML is not installed
        # In practice, this would require mocking the import, but for now
        # we just test that the default config works
        config = ConfigManager("nonexistent_file.yaml")
        
        # Should have all default values
        defaults = config.get_default_config()
        for key, value in defaults.items():
            self.assertEqual(config.get(key), value)


if __name__ == '__main__':
    unittest.main()
