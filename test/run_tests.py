#!/usr/bin/env python3
"""
Comprehensive test runner for the cobot control system.
Runs all tests and generates detailed test reports.
"""

import unittest
import sys
import os
import time
from io import StringIO
import argparse

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# Import all test modules
from test_data_structures import *
from test_config_manager import *
from test_state_machine import *
from test_proximity_sensor import *
from test_integration import *


class CobotTestRunner:
    """Custom test runner with detailed reporting"""
    
    def __init__(self):
        self.test_results = {}
        self.start_time = None
        self.end_time = None
    
    def run_all_tests(self, verbose=True):
        """Run all unit tests and collect results"""
        self.start_time = time.time()
        
        # Test suites to run
        test_suites = [
            ('Data Structures', [
                TestSpeedState,
                TestEmergencyEvent,
                TestSystemState,
                TestEmergencyCommand,
                TestProximityReading,
                TestProcessMessage,
                TestDataStructureInteractions
            ]),
            ('Configuration Manager', [
                TestConfigManager,
                TestConfigManagerWithoutYAML
            ]),
            ('State Machine', [
                TestSpeedControlStateMachine,
                TestStateMachineSequences
            ]),
            ('Proximity Sensor', [
                TestProximitySensor,
                TestProximitySensorModes,
                TestProximitySensorFreezeBehavior
            ]),
            ('Integration Tests', [
                TestSystemIntegration,
                TestConfigurationIntegration,
                TestLoggingIntegration,
                TestVisualizationIntegration,
                TestEndToEndScenarios
            ])
        ]
        
        total_tests = 0
        total_failures = 0
        total_errors = 0
        
        print("=" * 80)
        print("              COBOT CONTROL SYSTEM - COMPREHENSIVE TEST REPORT")
        print("=" * 80)
        print()
        
        for suite_name, test_classes in test_suites:
            print(f"Running {suite_name} Tests...")
            print("-" * 50)
            
            suite_tests = 0
            suite_failures = 0
            suite_errors = 0
            
            for test_class in test_classes:
                # Create test suite
                suite = unittest.TestLoader().loadTestsFromTestCase(test_class)
                
                # Run tests with custom result collector
                stream = StringIO()
                runner = unittest.TextTestRunner(
                    stream=stream,
                    verbosity=2 if verbose else 1
                )
                result = runner.run(suite)
                
                # Collect results
                class_tests = result.testsRun
                class_failures = len(result.failures)
                class_errors = len(result.errors)
                
                suite_tests += class_tests
                suite_failures += class_failures
                suite_errors += class_errors
                
                # Print class results
                status = "PASS"
                if class_failures > 0 or class_errors > 0:
                    status = "FAIL"
                
                print(f"  {test_class.__name__:35} {class_tests:3d} tests  {status}")
                
                # Print failures and errors if any
                if verbose and (class_failures > 0 or class_errors > 0):
                    for failure in result.failures:
                        print(f"    FAILURE: {failure[0]}")
                        if verbose:
                            print(f"      {failure[1].strip()}")
                    for error in result.errors:
                        print(f"    ERROR: {error[0]}")
                        if verbose:
                            print(f"      {error[1].strip()}")
            
            # Suite summary
            total_tests += suite_tests
            total_failures += suite_failures
            total_errors += suite_errors
            
            suite_status = "PASS" if (suite_failures == 0 and suite_errors == 0) else "FAIL"
            print(f"\n{suite_name} Summary: {suite_tests} tests, {suite_failures} failures, {suite_errors} errors - {suite_status}")
            print()
        
        self.end_time = time.time()
        
        # Overall summary
        print("=" * 80)
        print("                        OVERALL RESULTS")
        print("=" * 80)
        print(f"Total Tests:     {total_tests}")
        print(f"Failures:        {total_failures}")
        print(f"Errors:          {total_errors}")
        print(f"Success Rate:    {((total_tests - total_failures - total_errors) / total_tests * 100):.1f}%")
        print(f"Execution Time:  {(self.end_time - self.start_time):.2f} seconds")
        
        overall_status = "PASS" if (total_failures == 0 and total_errors == 0) else "FAIL"
        print(f"Overall Status:  {overall_status}")
        print("=" * 80)
        
        # Generate test coverage summary
        self._print_coverage_summary()
        
        return total_failures == 0 and total_errors == 0
    
    def _print_coverage_summary(self):
        """Print a summary of test coverage"""
        print("\n📊 TEST COVERAGE SUMMARY")
        print("-" * 40)
        
        coverage_areas = [
            ("✅ Data Structures", "All enums and dataclasses"),
            ("✅ Configuration Management", "YAML loading, defaults, sections"),
            ("✅ State Machine Logic", "Transitions, hysteresis, emergency handling"),
            ("✅ Proximity Sensor", "All simulation modes, freeze behavior"),
            ("✅ System Integration", "Component interactions"),
            ("✅ End-to-End Scenarios", "Complete operation cycles"),
            ("✅ Error Handling", "Invalid inputs, missing files"),
            ("✅ Configuration Driven", "Component creation from config")
        ]
        
        for area, description in coverage_areas:
            print(f"  {area:25} {description}")
        
        print("\n🎯 TESTING BEST PRACTICES IMPLEMENTED")
        print("-" * 40)
        
        practices = [
            "✅ Unit Tests - Individual component testing",
            "✅ Integration Tests - Component interaction testing", 
            "✅ End-to-End Tests - Complete scenario testing",
            "✅ Configuration Tests - Config-driven behavior",
            "✅ Error Handling Tests - Invalid input handling",
            "✅ Edge Case Tests - Boundary condition testing",
            "✅ State Machine Tests - Comprehensive state transition testing",
            "✅ Simulation Tests - All sensor simulation modes"
        ]
        
        for practice in practices:
            print(f"  {practice}")
    
    def run_specific_test(self, test_name):
        """Run a specific test suite by name"""
        # Map test names to classes
        test_map = {
            'data_structures': [
                TestSpeedState, TestEmergencyEvent, TestSystemState,
                TestEmergencyCommand, TestProximityReading, TestProcessMessage,
                TestDataStructureInteractions
            ],
            'config': [TestConfigManager, TestConfigManagerWithoutYAML],
            'state_machine': [TestSpeedControlStateMachine, TestStateMachineSequences],
            'proximity_sensor': [
                TestProximitySensor, TestProximitySensorModes,
                TestProximitySensorFreezeBehavior
            ],
            'integration': [
                TestSystemIntegration, TestConfigurationIntegration,
                TestLoggingIntegration, TestVisualizationIntegration,
                TestEndToEndScenarios
            ],
            'unit': [  # All unit tests
                TestSpeedState, TestEmergencyEvent, TestSystemState,
                TestEmergencyCommand, TestProximityReading, TestProcessMessage,
                TestConfigManager, TestSpeedControlStateMachine,
                TestProximitySensor, TestProximitySensorModes
            ],
            'e2e': [TestEndToEndScenarios]  # End-to-end tests only
        }
        
        if test_name not in test_map:
            print(f"Unknown test suite: {test_name}")
            print(f"Available test suites: {', '.join(test_map.keys())}")
            return False
        
        test_classes = test_map[test_name]
        
        print(f"Running {test_name} tests...")
        print("=" * 50)
        
        total_tests = 0
        total_failures = 0
        total_errors = 0
        
        for test_class in test_classes:
            suite = unittest.TestLoader().loadTestsFromTestCase(test_class)
            runner = unittest.TextTestRunner(verbosity=2)
            result = runner.run(suite)
            
            total_tests += result.testsRun
            total_failures += len(result.failures)
            total_errors += len(result.errors)
        
        success = total_failures == 0 and total_errors == 0
        print(f"\nResults: {total_tests} tests, {total_failures} failures, {total_errors} errors")
        print(f"Status: {'PASS' if success else 'FAIL'}")
        
        return success
    
    def run_quick_test(self):
        """Run a quick subset of tests for rapid feedback"""
        print("🚀 RUNNING QUICK TEST SUITE")
        print("=" * 40)
        
        # Quick test classes (most important functionality)
        quick_tests = [
            TestSpeedState,
            TestSystemState,
            TestConfigManager,
            TestSpeedControlStateMachine,
            TestProximitySensor,
            TestSystemIntegration
        ]
        
        total_tests = 0
        total_failures = 0
        total_errors = 0
        
        for test_class in quick_tests:
            suite = unittest.TestLoader().loadTestsFromTestCase(test_class)
            runner = unittest.TextTestRunner(verbosity=1)
            result = runner.run(suite)
            
            total_tests += result.testsRun
            total_failures += len(result.failures)
            total_errors += len(result.errors)
        
        success = total_failures == 0 and total_errors == 0
        print(f"\n🎯 Quick Test Results: {total_tests} tests, {total_failures} failures, {total_errors} errors")
        print(f"Status: {'✅ PASS' if success else '❌ FAIL'}")
        
        return success


def main():
    """Main entry point for test runner"""
    parser = argparse.ArgumentParser(
        description='Run cobot control system tests',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_tests.py                    # Run all tests
  python run_tests.py --test unit        # Run unit tests only
  python run_tests.py --test integration # Run integration tests only
  python run_tests.py --quick            # Run quick test suite
  python run_tests.py --verbose          # Run with verbose output
  python run_tests.py --quiet            # Run with minimal output
        """
    )
    
    parser.add_argument('--test', '-t', 
                       help='Run specific test suite (data_structures, config, state_machine, proximity_sensor, integration, unit, e2e)')
    parser.add_argument('--verbose', '-v', action='store_true', 
                       help='Verbose output with detailed failure information')
    parser.add_argument('--quiet', '-q', action='store_true', 
                       help='Quiet output with minimal information')
    parser.add_argument('--quick', action='store_true',
                       help='Run quick test suite for rapid feedback')
    
    args = parser.parse_args()
    
    runner = CobotTestRunner()
    
    if args.quick:
        success = runner.run_quick_test()
    elif args.test:
        success = runner.run_specific_test(args.test)
    else:
        success = runner.run_all_tests(verbose=args.verbose and not args.quiet)
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()