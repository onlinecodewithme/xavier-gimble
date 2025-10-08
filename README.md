# Two-Axis Gimbal Controller for NEMA 17 Stepper Motors

This project implements a two-axis (pan and tilt) gimbal controller using an Arduino Mega and NEMA 17 stepper motors. The system is designed to be controlled from a Jetson Orin NX via serial communication.

## Project Overview

The gimbal system consists of:

- Arduino Mega as the microcontroller for precise motor control
- Two NEMA 17 stepper motors for pan (x-axis) and tilt (y-axis) movement
- Limit switches for homing and preventing over-rotation
- Serial communication interface for control from Jetson Orin NX

![Gimbal System](https://i.imgur.com/example-image.jpg)

## Features

- Precise control of pan (-90° to 90°) and tilt (-45° to 45°) axes
- Automatic homing sequence using limit switches
- Configurable motor speeds and acceleration
- Simple command-based serial interface
- Python control library for the Jetson Orin NX
- Status reporting and motor enable/disable functions

## Directory Structure

```
xavier-gimble/
├── src/
│   ├── GimbalController/
│   │   ├── GimbalController.ino      # Main Arduino sketch
│   │   └── WIRING_GUIDE.md           # Wiring instructions
│   ├── SerialTest/
│   │   └── JetsonSerialTest.ino      # Test sketch for serial communication
│   └── JetsonControl/
│       ├── gimbal_control.py         # Python control library for Jetson
│       ├── object_tracking_example.py # Object tracking example
│       ├── calibration_utility.py    # GUI calibration tool
│       ├── requirements.txt          # Python dependencies
│       └── setup_jetson.sh           # Setup script for Jetson
└── README.md                         # This file
```

## Hardware Requirements

- Arduino Mega 2560
- 2× NEMA 17 stepper motors
- 2× Stepper motor drivers (A4988, DRV8825, or TMC2208/TMC2209)
- 2× Limit switches
- 12-24V power supply (suitable for your stepper motors)
- USB cable (for Arduino programming and communication)
- Jumper wires, connectors
- Mechanical gimbal frame/mount for the motors

## Software Requirements

### Arduino:
- [Arduino IDE](https://www.arduino.cc/en/software)
- [AccelStepper Library](https://www.arduino.cc/reference/en/libraries/accelstepper/)

### Jetson Orin NX:
- Python 3.6 or higher
- PySerial library (`pip install pyserial`)

## Installation

### 1. Arduino Setup

1. Install the Arduino IDE if you haven't already
2. Install the AccelStepper library:
   - Open Arduino IDE
   - Go to Sketch > Include Library > Manage Libraries
   - Search for "AccelStepper" and install it
3. Connect your Arduino Mega to your computer
4. Open `GimbalController.ino` in the Arduino IDE
5. Select your board (Tools > Board > Arduino Mega 2560)
6. Select the correct port (Tools > Port)
7. Upload the sketch to the Arduino

### 2. Hardware Assembly

Follow the detailed instructions in `WIRING_GUIDE.md` to connect the:
- Arduino Mega to stepper drivers
- Stepper drivers to NEMA 17 motors
- Limit switches to Arduino
- Power supply to stepper drivers

### 3. Jetson Orin NX Setup

1. Install the required Python package:
   ```
   pip install pyserial
   ```

2. Copy the `JetsonControl` directory to your Jetson Orin NX
3. Make the Python script executable:
   ```
   chmod +x gimbal_control.py
   ```

## Usage

### Testing with Arduino Serial Monitor

1. Connect the Arduino to your computer
2. Open the Arduino IDE
3. Open the Serial Monitor (Tools > Serial Monitor)
4. Set the baud rate to 115200
5. Send commands to test the gimbal:
   - `home` - Home both axes
   - `pan 45` - Move pan axis to 45 degrees
   - `tilt 30` - Move tilt axis to 30 degrees
   - `move 45,30` - Move to pan=45°, tilt=30°
   - `status` - Report current status
   - `enable` - Enable motors
   - `disable` - Disable motors

### Controlling from Jetson Orin NX

The Python script provides several ways to control the gimbal:

#### Command Line Interface

```bash
# Home the gimbal
python gimbal_control.py --port /dev/ttyACM0 home

# Move to specific position
python gimbal_control.py --port /dev/ttyACM0 move 45 30

# Move just the pan axis
python gimbal_control.py --port /dev/ttyACM0 pan 45

# Move just the tilt axis
python gimbal_control.py --port /dev/ttyACM0 tilt 30

# Get status
python gimbal_control.py --port /dev/ttyACM0 status

# Enable/disable motors
python gimbal_control.py --port /dev/ttyACM0 enable
python gimbal_control.py --port /dev/ttyACM0 disable

# Interactive mode
python gimbal_control.py --port /dev/ttyACM0 interactive
```

#### Python API

```python
from gimbal_control import GimbalController

# Create controller instance
gimbal = GimbalController(port="/dev/ttyACM0", baud_rate=115200)
gimbal.connect()

# Home the gimbal
gimbal.home()

# Move to position
gimbal.move(pan_angle=45, tilt_angle=30)

# Get status
status = gimbal.status()
print(status)

# Clean up
gimbal.disconnect()
```

## Customization

### Motor Speed and Acceleration

To adjust the motor speed and acceleration, modify these values in `GimbalController.ino`:

```cpp
#define MAX_SPEED 1000        // Maximum speed in steps per second
#define MAX_ACCELERATION 500  // Maximum acceleration in steps per second per second
```

### Microstepping Configuration

If you're using microstepping with your stepper drivers, adjust the `MICROSTEPS` value:

```cpp
#define MICROSTEPS 16  // Change to match your driver configuration
```

### Angular Range

The default ranges are:
- Pan: -90° to 90°
- Tilt: -45° to 45°

To change these limits, modify:

```cpp
#define PAN_MIN_DEG -90.0
#define PAN_MAX_DEG 90.0
#define TILT_MIN_DEG -45.0
#define TILT_MAX_DEG 45.0
```

## Troubleshooting

### Motors Not Moving
- Check power connections
- Ensure the motor enable pins are active (LOW)
- Verify stepper driver configurations
- Check serial communication is working

### Erratic Movement
- Check for proper grounding
- Ensure power supply can handle current demands
- Reduce speed or acceleration
- Add decoupling capacitors to motor power lines

### Communication Issues
- Verify the correct serial port is selected
- Ensure baud rates match (115200)
- Check USB cable connections

## License

This project is released under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
