#!/usr/bin/env python3
"""
Gimbal Control Script for Jetson Orin NX

This script demonstrates how to control the Arduino-based gimbal
system from the Jetson Orin NX using serial communication.

Requirements:
- Python 3.6+
- pyserial library (install with: pip install pyserial)
"""

import serial
import time
import argparse
from typing import Tuple, Optional


class GimbalController:
    """Class to control the Arduino-based gimbal via serial communication."""
    
    def __init__(self, port: str = "/dev/ttyACM0", baud_rate: int = 115200, timeout: float = 1.0):
        """
        Initialize the GimbalController.
        
        Args:
            port: Serial port the Arduino is connected to
            baud_rate: Baud rate for serial communication
            timeout: Serial timeout in seconds
        """
        self.port = port
        self.baud_rate = baud_rate
        self.timeout = timeout
        self.serial_conn = None
        self.connected = False
    
    def connect(self) -> bool:
        """
        Establish serial connection to the Arduino.
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            self.serial_conn = serial.Serial(
                port=self.port,
                baudrate=self.baud_rate,
                timeout=self.timeout
            )
            time.sleep(2)  # Allow time for Arduino to reset after connection
            self.connected = True
            print(f"Connected to gimbal on {self.port}")
            return True
        except serial.SerialException as e:
            print(f"Error connecting to gimbal: {e}")
            self.connected = False
            return False
    
    def disconnect(self) -> None:
        """Close the serial connection."""
        if self.connected and self.serial_conn:
            self.serial_conn.close()
            self.connected = False
            print("Disconnected from gimbal")
    
    def send_command(self, command: str) -> str:
        """
        Send a command to the gimbal and read the response.
        
        Args:
            command: Command string to send
            
        Returns:
            str: Response from the gimbal
        """
        if not self.connected or not self.serial_conn:
            return "Error: Not connected to gimbal"
        
        try:
            # Ensure command ends with newline
            if not command.endswith('\n'):
                command += '\n'
                
            # Send command
            self.serial_conn.write(command.encode('utf-8'))
            self.serial_conn.flush()
            
            # Read response (multiple lines)
            response = ""
            start_time = time.time()
            
            # Wait for a response with timeout
            while (time.time() - start_time) < self.timeout * 2:
                if self.serial_conn.in_waiting > 0:
                    line = self.serial_conn.readline().decode('utf-8').strip()
                    response += line + "\n"
                    
                    # If we've waited a bit with no new data, assume response is complete
                    if not line or "complete" in line.lower():
                        time.sleep(0.1)
                        if self.serial_conn.in_waiting == 0:
                            break
                else:
                    time.sleep(0.05)
            
            return response.strip()
        except Exception as e:
            return f"Error: {str(e)}"
    
    def home(self) -> str:
        """
        Home both axes of the gimbal.
        
        Returns:
            str: Response from the gimbal
        """
        return self.send_command("home")
    
    def move(self, pan_angle: float, tilt_angle: float) -> str:
        """
        Move the gimbal to specific pan and tilt angles.
        
        Args:
            pan_angle: Pan angle in degrees (-90 to 90)
            tilt_angle: Tilt angle in degrees (-45 to 45)
            
        Returns:
            str: Response from the gimbal
        """
        # Constrain angles to valid ranges
        pan_angle = max(-90, min(90, pan_angle))
        tilt_angle = max(-45, min(45, tilt_angle))
        
        return self.send_command(f"move {pan_angle},{tilt_angle}")
    
    def pan(self, angle: float) -> str:
        """
        Move the pan axis to a specific angle.
        
        Args:
            angle: Pan angle in degrees (-90 to 90)
            
        Returns:
            str: Response from the gimbal
        """
        # Constrain angle to valid range
        angle = max(-90, min(90, angle))
        
        return self.send_command(f"pan {angle}")
    
    def tilt(self, angle: float) -> str:
        """
        Move the tilt axis to a specific angle.
        
        Args:
            angle: Tilt angle in degrees (-45 to 45)
            
        Returns:
            str: Response from the gimbal
        """
        # Constrain angle to valid range
        angle = max(-45, min(45, angle))
        
        return self.send_command(f"tilt {angle}")
    
    def status(self) -> str:
        """
        Get the current status of the gimbal.
        
        Returns:
            str: Status information from the gimbal
        """
        return self.send_command("status")
    
    def enable_motors(self) -> str:
        """
        Enable the stepper motors.
        
        Returns:
            str: Response from the gimbal
        """
        return self.send_command("enable")
    
    def disable_motors(self) -> str:
        """
        Disable the stepper motors.
        
        Returns:
            str: Response from the gimbal
        """
        return self.send_command("disable")


def main():
    """Main function to demonstrate gimbal control from command line."""
    parser = argparse.ArgumentParser(description='Control a 2-axis camera gimbal')
    
    # Arguments for connection
    parser.add_argument('--port', type=str, default='/dev/ttyACM0',
                        help='Serial port for Arduino connection (default: /dev/ttyACM0)')
    parser.add_argument('--baud', type=int, default=115200,
                        help='Baud rate for serial connection (default: 115200)')
    
    # Command subparsers
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Home command
    subparsers.add_parser('home', help='Home both axes')
    
    # Move command (both axes)
    move_parser = subparsers.add_parser('move', help='Move both axes')
    move_parser.add_argument('pan', type=float, help='Pan angle (-90 to 90 degrees)')
    move_parser.add_argument('tilt', type=float, help='Tilt angle (-45 to 45 degrees)')
    
    # Pan command
    pan_parser = subparsers.add_parser('pan', help='Move pan axis only')
    pan_parser.add_argument('angle', type=float, help='Pan angle (-90 to 90 degrees)')
    
    # Tilt command
    tilt_parser = subparsers.add_parser('tilt', help='Move tilt axis only')
    tilt_parser.add_argument('angle', type=float, help='Tilt angle (-45 to 45 degrees)')
    
    # Status command
    subparsers.add_parser('status', help='Get gimbal status')
    
    # Enable command
    subparsers.add_parser('enable', help='Enable motors')
    
    # Disable command
    subparsers.add_parser('disable', help='Disable motors')
    
    # Interactive mode
    subparsers.add_parser('interactive', help='Enter interactive control mode')
    
    # Parse arguments
    args = parser.parse_args()
    
    # Create gimbal controller
    gimbal = GimbalController(port=args.port, baud_rate=args.baud)
    
    # Connect to gimbal
    if not gimbal.connect():
        print("Failed to connect to gimbal. Exiting.")
        return
    
    try:
        if args.command == 'home':
            print(gimbal.home())
        
        elif args.command == 'move':
            print(gimbal.move(args.pan, args.tilt))
        
        elif args.command == 'pan':
            print(gimbal.pan(args.angle))
        
        elif args.command == 'tilt':
            print(gimbal.tilt(args.angle))
        
        elif args.command == 'status':
            print(gimbal.status())
        
        elif args.command == 'enable':
            print(gimbal.enable_motors())
        
        elif args.command == 'disable':
            print(gimbal.disable_motors())
        
        elif args.command == 'interactive':
            print("Interactive Gimbal Control")
            print("Enter commands (type 'help' for list, 'exit' to quit):")
            
            while True:
                user_input = input("> ").strip()
                
                if user_input.lower() == 'exit':
                    break
                
                if user_input.lower() == 'help':
                    print("Available commands:")
                    print("  home                  - Home both axes")
                    print("  pan <angle>           - Move pan axis (-90 to 90 degrees)")
                    print("  tilt <angle>          - Move tilt axis (-45 to 45 degrees)")
                    print("  move <pan>,<tilt>     - Move both axes")
                    print("  status                - Get gimbal status")
                    print("  enable                - Enable motors")
                    print("  disable               - Disable motors")
                    print("  exit                  - Exit interactive mode")
                    continue
                
                # Parse interactive commands
                parts = user_input.split()
                if not parts:
                    continue
                
                cmd = parts[0].lower()
                
                if cmd == 'home':
                    print(gimbal.home())
                
                elif cmd == 'pan' and len(parts) > 1:
                    try:
                        angle = float(parts[1])
                        print(gimbal.pan(angle))
                    except ValueError:
                        print("Error: Invalid angle value")
                
                elif cmd == 'tilt' and len(parts) > 1:
                    try:
                        angle = float(parts[1])
                        print(gimbal.tilt(angle))
                    except ValueError:
                        print("Error: Invalid angle value")
                
                elif cmd == 'move' and len(parts) > 1:
                    try:
                        angles = parts[1].split(',')
                        if len(angles) == 2:
                            pan = float(angles[0])
                            tilt = float(angles[1])
                            print(gimbal.move(pan, tilt))
                        else:
                            print("Error: Format should be 'move <pan>,<tilt>'")
                    except ValueError:
                        print("Error: Invalid angle values")
                
                elif cmd == 'status':
                    print(gimbal.status())
                
                elif cmd == 'enable':
                    print(gimbal.enable_motors())
                
                elif cmd == 'disable':
                    print(gimbal.disable_motors())
                
                else:
                    print(f"Unknown command: {cmd}")
                    print("Type 'help' for list of commands")
        
        else:
            print("No command specified. Use --help for usage information.")
    
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
    
    finally:
        # Always disconnect at the end
        gimbal.disconnect()


if __name__ == "__main__":
    main()
