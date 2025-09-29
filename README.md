# Cobot Proximity Speed Control System

A modular control system for collaborative robots that adjusts speed based on proximity input and responds immediately to emergency stop signals.

> **Note**: This project was developed with assistance from AI code generation tools (Claude 3.5 Sonnet) for parts of implementation, testing, and documentation. 

## Features

- **Proximity-based Speed Control**: Adjusts cobot speed based on object distance
  - FULL_SPEED: No object within 800mm
  - SLOW: Object within 800-400mm  
  - STOP: Object within 400mm
- **Emergency Stop**: Immediate stop capability with system resume
- **Modular Architecture**: Separate processes/threads for each concern
- **Hysteresis**: Prevents rapid state toggling
- **State Machine**: Clean transition management
- **Real-time Visualization**: State logging and monitoring

## Architecture

The system is available in two implementations:

### 1. Single-Process Demo (src/cobot_demo.py)
A single-process, multi-threaded implementation for immediate testing:

```
🎯 COBOT DEMO PROCESS
├── 🧵 Emergency Stop Monitor (HIGHEST PRIORITY)
│   ├── Emergency queue processing
│   ├── Thread-safe state management
│   └── Sub-millisecond safety response
│
├── 🧵 Input Monitor (NORMAL PRIORITY)
│   ├── User command processing
│   ├── Emergency trigger/clear commands
│   └── System shutdown commands
│
└── 🧵 Control Loop (MAIN THREAD)
    ├── Proximity sensor simulation
    ├── State machine with hysteresis
    ├── System state logging
    └── Real-time visualization
```

### 2. Multi-Process Demo (src/cobot_multiprocess_demo.py)
A true multi-process implementation with inter-process communication:

```
🎯 MULTI-PROCESS COBOT SYSTEM
├── 🔧 Process 1: Proximity Sensor (PID: 1234)
│   ├── Scripted/Random/Static simulation
│   ├── Configurable update rate (20Hz)
│   └── IPC: Queue → Speed Control
│
├── 🚨 Process 2: Emergency Stop Monitor (PID: 1235)
│   ├── 5ms response timeout
│   ├── High-priority safety processing
│   └── IPC: Queue ← Input, Queue → Speed Control
│
├── 🎛️ Process 3: Speed Control Logic (PID: 1236)
│   ├── State machine with hysteresis
│   ├── True parallelism (no Python GIL)
│   └── IPC: Queue → Visualization
│
├── ⌨️ Process 4: Input Monitor (PID: 1237)
│   ├── Keyboard command processing
│   ├── Emergency trigger/clear/shutdown
│   └── IPC: Queue → Emergency Stop
│
└── 📊 Process 5: Visualization & Logging (PID: 1238)
    ├── Real-time system display
    ├── JSON file logging
    └── Session summary reports
```

### Components

All components are now organized in the `src/utils/` directory for better modularity:

**Core Utilities (src/utils/):**
- **SpeedState, EmergencyEvent, SystemState**: Data structures and enums
- **ConfigManager**: YAML configuration management
- **SpeedControlStateMachine**: State machine with hysteresis logic
- **ProximitySensor**: Proximity sensor simulation
- **ConsoleVisualizer**: Real-time system display
- **SystemLogger**: File logging and session reports

**Single-Process Demo Components:**
- Uses shared utilities with threading for concurrent execution
- Emergency stop monitoring via dedicated thread
- Thread-safe communication using queues and locks

**Multi-Process Demo Components:**
- **ProximitySensorProcess**: Isolated proximity simulation process
- **EmergencyStopProcess**: Dedicated emergency safety process
- **SpeedControlProcess**: Core logic process with true parallelism
- **AutoDemoProcess**: Autonomous demo control process
- **VisualizationLoggerProcess**: Display and logging process

### Communication

**Single-Process Demo:**
- Thread-safe shared variables
- Emergency command queue
- Direct function calls

**Multi-Process Demo:**
- Inter-process queues (multiprocessing.Queue)
- Process synchronization events
- Shared memory for coordination

## Threading Priority Implementation

### Design Philosophy

The system implements a **multi-layered priority approach** for safety-critical emergency stop functionality:

#### 1. Design-Level Priority (Always Active)
```
🎯 Emergency Stop Thread Design
├── ⚡ Non-blocking queue processing (10ms timeout)
├── 🔒 Thread-safe shared variables with locks
├── 🚀 Minimal processing (only flag setting)
└── 📤 Direct command queuing from input thread
```

#### 2. OS-Level Priority (Optional)
```
🖥️ Operating System Thread Scheduling
├── 🚨 Emergency Thread: CRITICAL priority
├── ⌨️  Input Thread: NORMAL priority  
└── 🔄 Control Loop: MAIN thread (default)
```

### Priority Levels

| Thread | Design Priority | OS Priority | Timeout | Purpose |
|--------|----------------|-------------|---------|---------|
| **Emergency Stop** | 🔴 CRITICAL | `THREAD_PRIORITY_TIME_CRITICAL` | 10ms | Safety response |
| **Input Monitor** | 🟡 NORMAL | `THREAD_PRIORITY_NORMAL` | Blocking | User commands |
| **Control Loop** | 🟢 MAIN | Default | 100ms | State machine |

### Platform Support

**Windows (Win32 API):**
```python
THREAD_PRIORITY_TIME_CRITICAL = 15    # Emergency stop
THREAD_PRIORITY_HIGHEST = 2           # High priority tasks
THREAD_PRIORITY_NORMAL = 0            # Standard threads
```

**Linux/macOS (POSIX):**
```python
SCHED_FIFO with priority 99           # Real-time emergency
SCHED_NORMAL                          # Standard scheduling
```

### Configuration

Enable OS-level thread priority in `config/cobot_params.yaml`:

```yaml
demo:
  enable_thread_priority: true        # Requires admin rights on most systems
```

### Limitations

- **Python GIL**: Global Interpreter Lock limits true parallelism
- **Admin Rights**: Real-time priority often requires elevated privileges  
- **Platform Dependent**: Different APIs across operating systems
- **System Impact**: Very high priority can affect system responsiveness

### Safety Design

Even without OS-level priority, the system maintains safety through:

1. **Queue Architecture**: Emergency commands bypass normal processing
2. **Short Timeouts**: 10ms response time for emergency detection  
3. **Atomic Operations**: Thread-safe flag setting with locks
4. **Dedicated Thread**: Emergency monitoring runs independently

## Requirements

- Python 3.8+
- PyYAML for configuration
- Standard Python libraries (threading, multiprocessing, queue)

## Installation

```bash
# Clone repository
git clone <repository_url>
cd cobot_control

# Install dependencies
pip install PyYAML

# No additional build steps required
```

## Usage

### Single-Process Demo (Quick Start)
```bash
# Run interactive demo with logging
python src/cobot_demo.py

# Run without logging
python src/cobot_demo.py --no-logging

# Use custom configuration
python src/cobot_demo.py --config my_config.yaml
```

### Multi-Process Demo (True Parallelism)
```bash
# Run multi-process demo with logging
python src/cobot_multiprocess_demo.py

# Run without logging
python src/cobot_multiprocess_demo.py --no-logging

# Use custom configuration
python src/cobot_multiprocess_demo.py --config my_config.yaml

# Windows users can create a batch file for convenience:
# echo python src/cobot_multiprocess_demo.py > run_demo.bat
```

**Controls (Both Demos):**
- Type `e` + ENTER: Trigger emergency stop
- Type `c` + ENTER: Clear emergency stop  
- Type `q` + ENTER: Exit system

## Testing

### Unit and Integration Testing

The project includes comprehensive unit and integration tests:

```bash
# Run all tests with detailed output
python test/run_tests.py

# Run only unit tests
python test/run_tests.py --test unit

# Run only integration tests
python test/run_tests.py --test integration

# Run specific test suite
python test/run_tests.py --test state_machine
python test/run_tests.py --test config_manager
python test/run_tests.py --test proximity_sensor

# Quick test run (subset of tests)
python test/run_tests.py --quick

# Silent output (only show summary)
python test/run_tests.py --quiet
```

**Test Coverage:**
- **Unit Tests**: Data structures, config management, state machine, proximity sensor
- **Integration Tests**: Component interactions, end-to-end scenarios
- **Error Handling**: Missing configs, invalid inputs, edge cases
- **Performance**: State transitions, timing requirements

### Demo Testing

**Single-Process Demo:**
```bash
# Test basic functionality
python src/cobot_demo.py --no-logging

# Test with thread priority (may require admin rights)
# Edit config/cobot_params.yaml: enable_thread_priority: true
python src/cobot_demo.py

# Test different simulation modes
# Edit config/cobot_params.yaml: simulation_mode: "random"/"scripted"/"static"
python src/cobot_demo.py
```

**Multi-Process Demo:**
```bash
# Test multi-process functionality
python src/cobot_multiprocess_demo.py --no-logging

# Test with process monitoring
# Watch processes in task manager or htop
python src/cobot_multiprocess_demo.py

# Test emergency stop responsiveness
# Use 'e' and 'c' commands rapidly during operation
python src/cobot_multiprocess_demo.py
```

### Thread Priority Verification

When `enable_thread_priority: true`, you should see:
```
🔧 Set EmergencyStop priority to critical
🔧 Set InputMonitor priority to normal
```

If you see warnings like:
```
⚠️  Could not set thread priority for EmergencyStop: Access denied
   (This is normal on most systems without admin rights)
```

This is expected on systems without elevated privileges. The system will still function safely using design-level priority.

## Configuration

System parameters can be configured in `config/cobot_params.yaml`:

### Single-Process Demo Configuration
```yaml
demo:
  enable_file_logging: true              # Enable JSON log file output
  log_file_path: "cobot_system_log.json" # Log file location
  generate_summary_report: true          # Generate session summary on exit
  simulation_mode: "scripted"            # Proximity simulation: random/scripted/static
  full_speed_distance: 800.0             # mm - threshold for full speed
  slow_speed_distance: 400.0             # mm - threshold for slow speed  
  hysteresis: 50.0                       # mm - hysteresis band
  control_rate: 10.0                     # Hz - display update rate
  enable_thread_priority: false          # Enable OS-level thread priority (⚠️ requires admin)
```

### Multi-Process Demo Configuration
```yaml
multiprocess_demo:
  enable_file_logging: true                 # Enable JSON log file output
  log_file_path: "cobot_multiprocess_log.json" # Log file location
  generate_summary_report: true             # Generate session summary on exit
  simulation_mode: "scripted"               # Proximity simulation: random/scripted/static
  full_speed_distance: 800.0                # mm - threshold for full speed
  slow_speed_distance: 400.0                # mm - threshold for slow speed  
  hysteresis: 50.0                          # mm - hysteresis band
  control_rate: 10.0                        # Hz - main control loop rate
  proximity_update_rate: 20.0               # Hz - proximity sensor update rate
  emergency_response_timeout: 0.005         # seconds - emergency response timeout (5ms)
  enable_process_priority: false            # Enable OS-level process priority (⚠️ requires admin)
```

### Thread Priority Options

⚠️ **Admin Rights Required**: OS-level thread priority typically requires elevated privileges.

```yaml
demo:
  enable_thread_priority: true   # Enable real thread priority
```

**Available Priority Levels:**
- `critical`: Maximum priority (emergency stop thread)
- `highest`: High priority  
- `above_normal`: Above normal priority
- `normal`: Standard priority (input thread, default)
- `below_normal`: Below normal priority
- `lowest`: Minimum priority

## Design Decisions

- **Modular Architecture**: Chosen for modularity, testability, and real-world applicability
- **State Machine**: Ensures clean state transitions and prevents invalid states
- **Hysteresis**: Prevents oscillation between states when proximity readings are near thresholds
- **Event-driven Design**: Reactive system responding to sensor inputs and emergency signals
- **Multi-Implementation**: Both single-process and multi-process versions for different use cases

## AI-Assisted Development

This project was developed with assistance from AI code generation tools (Claude 3.5 Sonnet) for system architecture, testing framework, and documentation. All safety-critical logic including emergency stop timing, thread safety, and fail-safe behavior was manually designed and validated by human developers.

## Development Notes

### Threading Priority Deep Dive

The threading priority system demonstrates both **design-level** and **OS-level** priority implementation:

**Design Priority (Always Active):**
- Emergency commands bypass normal flow via dedicated queue
- 10ms timeout ensures rapid response even without OS priority
- Minimal processing in emergency thread (flag setting only)
- Lock-free reads in performance-critical control loop

**OS Priority (Optional):**
- Windows: `SetThreadPriority()` with `THREAD_PRIORITY_TIME_CRITICAL`
- Linux: `pthread_setschedparam()` with `SCHED_FIFO` and priority 99
- Cross-platform compatibility with graceful fallback
- Configuration-driven to avoid requiring admin rights by default

This demonstrates how safety-critical systems can maintain reliability through **layered priority design** rather than relying solely on OS-level preemption.

## Implementation Comparison

| Feature | Single-Process | Multi-Process |
|---------|----------------|---------------|
| **Processes** | 1 Python process | 5 Python processes |
| **Parallelism** | Threading (GIL limited) | True parallelism |
| **Communication** | Shared variables + queues | IPC queues + events |
| **Emergency Response** | 10ms (threaded) | 5ms (dedicated process) |
| **Fault Tolerance** | ❌ Single point of failure | ✅ Process isolation |
| **Resource Usage** | Low memory | Medium memory |
| **Setup Complexity** | ✅ Minimal | ✅ Minimal |
| **Debugging** | ✅ Easy | 🟡 Moderate |
| **Production Ready** | Demo only | ✅ Yes |
| **Windows Support** | ✅ Native | ✅ Native |
| **Platform Performance** | GIL-constrained | CPU-bound optimal |

### When to Use Which Implementation

**🧵 Single-Process Demo (`cobot_demo.py`):**
- Quick testing and development
- Learning the system architecture
- Resource-constrained environments
- Simple deployment scenarios

**⚡ Multi-Process Demo (`cobot_multiprocess_demo.py`):**
- Production deployment
- CPU-intensive applications
- Maximum emergency stop responsiveness  
- Fault tolerance requirements
- Windows production environments

## Log Analysis

The system generates detailed JSON logs for analysis:

```bash
# Logs are automatically generated in:
# - src/cobot_system_log.json (single-process demo)
# - src/cobot_multiprocess_log.json (multi-process demo)

# View logs manually or use any JSON viewer/parser
# Example with Python:
python -c "import json; print(json.dumps(json.load(open('src/cobot_system_log.json')), indent=2))"
```

## Files and Structure

```
cobot_control/
├── src/                              # Source code directory
│   ├── cobot_demo.py                # Single-process threaded implementation
│   ├── cobot_multiprocess_demo.py   # Multi-process implementation
│   └── utils/                       # Shared utilities and components
│       ├── __init__.py             # Package initialization
│       ├── data_structures.py      # Core data types and enums
│       ├── config_manager.py       # YAML configuration management
│       ├── state_machine.py        # Speed control state machine
│       ├── proximity_sensor.py     # Proximity sensor simulation
│       ├── console_visualizer.py   # Real-time display
│       ├── system_logger.py        # Logging and reporting
│       ├── proximity_sensor_process.py    # Multi-process proximity
│       ├── emergency_stop_process.py      # Multi-process emergency
│       ├── speed_control_process.py       # Multi-process control
│       ├── auto_demo_process.py           # Multi-process demo
│       └── visualization_logger_process.py # Multi-process visualization
├── config/
│   └── cobot_params.yaml           # System configuration
├── test/                            # Comprehensive test suite
│   ├── run_tests.py                # Custom test runner
│   ├── test_data_structures.py     # Unit tests for data types
│   ├── test_config_manager.py      # Unit tests for configuration
│   ├── test_state_machine.py       # Unit tests for state machine
│   ├── test_proximity_sensor.py    # Unit tests for sensor simulation
│   └── test_integration.py         # Integration and end-to-end tests
├── docs/                            # Detailed documentation
│   ├── ARCHITECTURE.md             # System architecture details
│   └── TESTING.md                  # Testing methodology
└── README.md                        # This file
```