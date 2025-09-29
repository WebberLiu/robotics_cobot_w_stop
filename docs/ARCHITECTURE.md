# System Architecture

## Overview

The Cobot Proximity Speed Control System is designed as a modular system with two main implementations: a single-process threaded version for development and testing, and a multi-process version for production deployment. The system provides real-time speed control based on proximity sensors and immediate emergency stop capabilities for collaborative robots.

## Design Principles

1. **Modularity**: Each functional component is implemented as a separate process or thread
2. **Real-time Responsiveness**: High-frequency control loops ensure immediate response to safety signals
3. **Fault Tolerance**: Process isolation and robust error handling with safe defaults
4. **Testability**: Comprehensive unit and integration testing
5. **Maintainability**: Clean code structure with minimal exception handling
6. **Platform Independence**: Works natively on Windows, Linux, and macOS

## System Implementations

### 1. Single-Process Demo (`src/cobot_demo.py`)

A threaded implementation suitable for development, testing, and resource-constrained environments.

**Architecture**:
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

**Communication**: Thread-safe shared variables, emergency command queues, direct function calls

### 2. Multi-Process Demo (`src/cobot_multiprocess_demo.py`)

A true multi-process implementation with process isolation and inter-process communication for production deployment.

**Architecture**:
```
🎯 MULTI-PROCESS COBOT SYSTEM
├── 🔧 Process 1: Proximity Sensor
│   ├── Scripted/Random/Static simulation
│   ├── Configurable update rate (20Hz)
│   └── IPC: Queue → Speed Control
│
├── 🚨 Process 2: Emergency Stop Monitor
│   ├── 5ms response timeout
│   ├── High-priority safety processing
│   └── IPC: Queue ← Input, Queue → Speed Control
│
├── 🎛️ Process 3: Speed Control Logic
│   ├── State machine with hysteresis
│   ├── True parallelism (no Python GIL)
│   └── IPC: Queue → Visualization
│
├── 🎬 Process 4: Auto Demo Controller
│   ├── Autonomous demonstration control
│   ├── Random emergency stop triggers
│   └── IPC: Queue → Emergency Stop
│
└── 📊 Process 5: Visualization & Logging
    ├── Real-time system display
    ├── JSON file logging
    └── Session summary reports
```

**Communication**: Inter-process queues (multiprocessing.Queue), process synchronization events, shared memory for coordination

## Modular Architecture (`src/utils/`)

The system is built around a shared utilities architecture that promotes code reuse and maintainability:

### Core Utilities Structure

```
src/utils/
├── __init__.py                      # Package initialization and exports
├── data_structures.py               # Core data types and enums
├── config_manager.py                # YAML configuration management
├── state_machine.py                 # Speed control state machine logic
├── proximity_sensor.py              # Proximity sensor simulation
├── console_visualizer.py            # Real-time console display
├── system_logger.py                 # Logging and session reports
├── proximity_sensor_process.py      # Multi-process proximity component
├── emergency_stop_process.py        # Multi-process emergency component
├── speed_control_process.py         # Multi-process control logic
├── auto_demo_process.py             # Multi-process demo controller
└── visualization_logger_process.py  # Multi-process visualization
```

### Shared Components

**Data Structures (`data_structures.py`)**:
- `SpeedState`: Enum for robot speed states (FULL_SPEED, SLOW, STOP, EMERGENCY_STOP)
- `EmergencyEvent`: Enum for emergency actions (TRIGGER, CLEAR)
- `SystemState`: Dataclass for complete system status
- `EmergencyCommand`: Dataclass for emergency commands
- `ProximityReading`: Dataclass for sensor data
- `ProcessMessage`: Dataclass for inter-process communication

**Configuration Management (`config_manager.py`)**:
- Centralized YAML configuration loading
- Section-based configuration (demo, multiprocess_demo)
- Default value fallbacks
- Environment-specific settings

**State Machine (`state_machine.py`)**:
- Hysteresis-based state transitions
- Emergency override handling
- Thread-safe state management
- Configurable thresholds

**Utilities**:
- `ProximitySensor`: Simulation with multiple modes
- `ConsoleVisualizer`: Real-time system display
- `SystemLogger`: JSON logging and session reports

### Process-Specific Components

**Multi-Process Implementations**:
- Each process component is self-contained
- Standardized IPC communication patterns
- Independent error handling and recovery
- Configurable process parameters

## System Components

### 1. Proximity Sensor Component

**Purpose**: Simulates proximity sensor readings and provides distance data.

**Key Features**:
- Multiple simulation modes (random, scripted, static)
- Configurable update rates
- Realistic sensor behavior simulation
- Process isolation (multi-process) or thread safety (single-process)

**Output**: Distance readings in millimeters

**Parameters**:
- `proximity_update_rate`: Sensor reading frequency (Hz)
- `simulation_mode`: Type of simulation ("random", "scripted", "static")
- `min_distance`, `max_distance`: Distance range limits
- `random_seed`: For reproducible simulations

### 2. Emergency Stop Component

**Purpose**: Monitors emergency stop signals from user input and manages emergency status.

**Key Features**:
- Keyboard input monitoring
- Immediate response capability
- Process/thread priority handling
- Auto-clear functionality (optional)

**Output**: Emergency stop status (boolean)

**Parameters**:
- `emergency_response_timeout`: Response timeout (seconds)
- `enable_process_priority`: Enable OS-level process priority

### 3. Speed Control Component

**Purpose**: Core decision-making component that implements speed control logic with state machine.

**Key Features**:
- State machine with hysteresis
- Emergency stop override
- High-frequency control loop
- State transition tracking
- True parallelism (multi-process) or thread-based (single-process)

**Output**: Speed commands and complete system status

**Parameters**:
- `full_speed_distance`: Threshold for full speed (mm)
- `slow_speed_distance`: Threshold for slow speed (mm)
- `hysteresis`: Hysteresis band width (mm)
- `control_rate`: Control loop frequency (Hz)

### 4. Visualization & Logging Component

**Purpose**: Provides real-time system visualization, logging, and maintains operational history.

**Key Features**:
- Real-time console visualization
- File logging with JSON format
- System statistics and analytics
- State transition tracking
- Session summary generation

**Parameters**:
- `enable_file_logging`: Enable/disable file logging
- `log_file_path`: Path for log file
- `generate_summary_report`: Generate session summary on exit

### 5. Auto Demo Controller Component

**Purpose**: Provides autonomous demonstration control for the multi-process system.

**Key Features**:
- Autonomous emergency stop triggers at random intervals
- Configurable demo duration and patterns
- System shutdown coordination
- Process lifecycle management

**Parameters**:
- `demo_duration`: Total demonstration time (seconds)
- `emergency_trigger_interval`: Average time between emergency triggers
- `auto_clear_delay`: Time before auto-clearing emergency stops

## State Machine Design

### States

1. **FULL_SPEED**: No objects within 800mm, robot operates at full speed
2. **SLOW**: Objects detected within 800-400mm range, reduced speed operation
3. **STOP**: Objects within 400mm, robot stops
4. **EMERGENCY_STOP**: Emergency condition active, immediate stop regardless of proximity

### Transitions

#### Normal Operation (Proximity-Based)
```
FULL_SPEED ←→ SLOW ←→ STOP
```

#### Emergency Override
```
Any State → EMERGENCY_STOP (immediate)
EMERGENCY_STOP → Previous appropriate state (based on current proximity)
```

### Hysteresis Implementation

Hysteresis prevents rapid state oscillation near thresholds:

- **FULL_SPEED ↔ SLOW**: 
  - Transition to SLOW: ≤ 750mm (800 - 50)
  - Transition to FULL_SPEED: ≥ 850mm (800 + 50)

- **SLOW ↔ STOP**:
  - Transition to STOP: ≤ 350mm (400 - 50)
  - Transition to SLOW: ≥ 450mm (400 + 50)

## Communication Architecture

### Single-Process Communication

```
┌─────────────────┐      Shared Variables      ┌──────────────────┐
│ Proximity       │ ──────────────────────────── │                  │
│ Sensor Thread   │                              │                  │
└─────────────────┘                              │                  │
                                                 │   Control Loop   │
┌─────────────────┐      Emergency Queue        │   (Main Thread)  │
│ Emergency Stop  │ ──────────────────────────── │                  │
│ Thread          │                              │                  │
└─────────────────┘                              └──────────────────┘
                                                          │
                                                          │ Direct Calls
                                                          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     Console Visualizer                             │
│                   • Real-time Display                              │
│                   • Optional File Logging                          │
└─────────────────────────────────────────────────────────────────────┘
```

### Multi-Process Communication

```
┌─────────────────┐      IPC Queue             ┌──────────────────┐
│ Proximity       │ ──────────────────────────── │                  │
│ Sensor Process  │                              │                  │
└─────────────────┘                              │                  │
                                                 │   Speed Control  │
┌─────────────────┐      IPC Queue              │     Process      │
│ Emergency Stop  │ ──────────────────────────── │                  │
│ Process         │                              │                  │
└─────────────────┘                              └──────────────────┘
        ▲                                                 │
        │ IPC Queue                                       │ IPC Queue
        │                                                 ▼
┌─────────────────┐                              ┌──────────────────┐
│ Auto Demo       │                              │ Visualization &  │
│ Controller      │                              │ Logging Process  │
└─────────────────┘                              └──────────────────┘
```

### Message Formats

#### Speed Command (Python Dictionary/JSON)
```python
{
  "speed_state": "SLOW",
  "timestamp": 1634567890.123,
  "proximity_distance": 600.0,
  "emergency_active": False
}
```

#### System State (Python Dictionary/JSON)
```python
{
  "speed_state": "SLOW",
  "proximity_distance": 600.0,
  "emergency_active": False,
  "timestamp": 1634567890.123,
  "state_transitions": 15,
  "state_machine_info": {
    "current_state": "SLOW",
    "emergency_active": False,
    "state_transitions": 15,
    "thresholds": {
      "full_speed": 800.0,
      "slow_speed": 400.0,
      "hysteresis": 50.0
    }
  }
}
```

## Timing and Performance

### Control Loop Frequencies

**Single-Process Demo**:
- **Control Loop**: 10 Hz (100ms cycle time)
- **Emergency Monitoring**: 100 Hz (10ms timeout)
- **Display Update**: 10 Hz (100ms cycle time)

**Multi-Process Demo**:
- **Speed Control**: 10 Hz (100ms cycle time)
- **Emergency Monitoring**: 200 Hz (5ms timeout)
- **Proximity Sensor**: 20 Hz (50ms cycle time)
- **Visualization**: 10 Hz (100ms cycle time)

### Response Times

**Single-Process Demo**:
- **Emergency Stop Response**: < 10ms (thread-based)
- **Proximity State Change**: < 100ms (main loop cycle)

**Multi-Process Demo**:
- **Emergency Stop Response**: < 5ms (dedicated process)
- **Proximity State Change**: < 50ms (process communication)
- **State Logging**: Real-time (process-based)

## Threading Priority Implementation

### Design Philosophy

The system implements a **multi-layered priority approach** for safety-critical emergency stop functionality:

#### 1. Design-Level Priority (Always Active)
```
🎯 Emergency Stop Design
├── ⚡ Non-blocking queue processing
├── 🔒 Thread-safe shared variables with locks
├── 🚀 Minimal processing (only flag setting)
└── 📤 Direct command queuing from input
```

#### 2. OS-Level Priority (Optional)
```
🖥️ Operating System Scheduling
├── 🚨 Emergency: CRITICAL priority
├── ⌨️  Input: NORMAL priority  
└── 🔄 Control: MAIN/default priority
```

### Platform Support

**Windows (Win32 API)**:
- `THREAD_PRIORITY_TIME_CRITICAL` for emergency threads
- `THREAD_PRIORITY_NORMAL` for standard threads

**Linux/macOS (POSIX)**:
- `SCHED_FIFO` with priority 99 for real-time emergency handling
- `SCHED_NORMAL` for standard scheduling

## Safety Considerations

### Emergency Stop Priority

Emergency stop signals have absolute priority over all other inputs:
1. Emergency signal bypasses all other logic
2. Immediate state transition to EMERGENCY_STOP
3. All other inputs ignored during emergency
4. Resume normal operation only after explicit clear

### Fail-Safe Behavior

- **Sensor Timeout**: Assumes object is very close (0mm distance)
- **Communication Loss**: Maintains last known safe state
- **Process/Thread Failure**: Other components continue operation with available data
- **Invalid Data**: Uses safe default values

### Process Isolation (Multi-Process)

- **Fault Tolerance**: Process crashes don't affect other processes
- **Resource Isolation**: Memory and CPU isolation between processes
- **True Parallelism**: No Python GIL limitations
- **Independent Recovery**: Failed processes can be restarted independently

### Data Validation

- Distance values clamped to valid ranges
- Timestamp validation for data freshness
- JSON parsing with error handling
- Parameter validation on startup

## Configuration Management

All system parameters are centralized in `config/cobot_params.yaml`:

### Single-Process Demo Configuration
```yaml
demo:
  enable_file_logging: true
  simulation_mode: "scripted"
  full_speed_distance: 800.0
  slow_speed_distance: 400.0
  hysteresis: 50.0
  control_rate: 10.0
  enable_thread_priority: false
```

### Multi-Process Demo Configuration
```yaml
multiprocess_demo:
  enable_file_logging: true
  simulation_mode: "scripted"
  full_speed_distance: 800.0
  slow_speed_distance: 400.0
  hysteresis: 50.0
  control_rate: 10.0
  proximity_update_rate: 20.0
  emergency_response_timeout: 0.005
  enable_process_priority: false
```

This allows easy tuning without code changes and supports different operational profiles.

## Testing Architecture

The system includes a comprehensive testing framework with 75+ tests across multiple categories:

### Test Structure

```
test/
├── run_tests.py                # Custom test runner with flexible execution
├── test_data_structures.py     # Unit tests for enums and dataclasses
├── test_config_manager.py      # Configuration management tests
├── test_state_machine.py       # State machine logic tests
├── test_proximity_sensor.py    # Proximity sensor simulation tests
└── test_integration.py         # Integration and end-to-end tests
```

### Test Categories

**Unit Tests (60+ tests)**:
- **Data Structures**: Enum validation, dataclass serialization, type checking
- **Config Manager**: YAML loading, defaults, error handling, missing files
- **State Machine**: State transitions, hysteresis behavior, emergency handling
- **Proximity Sensor**: Simulation modes, bounds checking, freeze functionality

**Integration Tests (15+ tests)**:
- **Component Interactions**: State machine + proximity sensor integration
- **End-to-End Scenarios**: Complete system workflows
- **Error Handling**: Graceful degradation and recovery
- **Performance**: Timing requirements and response validation

### Test Runner Features

**Flexible Execution**:
```bash
python test/run_tests.py                    # Run all tests
python test/run_tests.py --test unit        # Unit tests only
python test/run_tests.py --test integration # Integration tests only
python test/run_tests.py --test state_machine # Specific component
python test/run_tests.py --quick            # Quick subset
python test/run_tests.py --verbose          # Detailed output
python test/run_tests.py --quiet            # Summary only
```

**Test Discovery and Reporting**:
- Automatic test discovery across all test files
- Detailed failure reporting with context
- Performance timing for each test suite
- Comprehensive summary with pass/fail statistics

### Error Handling Tests

**Configuration Robustness**:
- Missing configuration files (graceful fallback to defaults)
- Invalid YAML syntax (error recovery with warnings)
- Empty configuration files (default value usage)
- Missing configuration sections (partial loading)

**State Machine Robustness**:
- Invalid distance values (clamping to valid ranges)
- Emergency override scenarios (immediate state transitions)
- Boundary conditions (hysteresis edge cases)
- Concurrent access patterns (thread safety validation)

### Performance Testing

**Timing Validation**:
- State transition response times
- Emergency stop response latency
- Configuration loading performance
- Memory usage patterns

**Stress Testing**:
- Rapid state changes near thresholds
- High-frequency emergency triggers
- Concurrent access to shared state
- Long-running simulation stability

## Performance Comparison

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
| **Platform Performance** | GIL-constrained | CPU-bound optimal |

## Extensibility

The modular architecture supports easy extension:

1. **Additional Sensors**: New sensor components can be added with minimal changes
2. **Advanced Control**: Speed control logic can be enhanced with more sophisticated algorithms
3. **Multiple Robots**: System can be replicated with parameter separation
4. **External Interfaces**: Additional processes can subscribe to system state for integration
5. **Advanced Visualization**: Enhanced visualization components can be added without affecting core functionality
6. **Network Distribution**: Multi-process architecture can be extended to network-distributed processes
7. **Hardware Integration**: Real sensor interfaces can replace simulation components

## Deployment Considerations

### Single-Process Demo
- **Use Cases**: Development, testing, learning, resource-constrained environments
- **Advantages**: Simple deployment, easy debugging, low resource usage
- **Limitations**: Python GIL constraints, single point of failure

### Multi-Process Demo
- **Use Cases**: Production deployment, high-performance requirements, fault tolerance needs
- **Advantages**: True parallelism, process isolation, better emergency response times
- **Considerations**: Higher memory usage, more complex debugging, IPC overhead

### Platform-Specific Notes
- **Windows**: Native support for both implementations, batch file provided
- **Linux/macOS**: Full POSIX threading support, better process priority control
- **Cross-Platform**: Code designed for maximum compatibility across platforms