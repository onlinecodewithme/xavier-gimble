#!/usr/bin/env python3
"""
Object Tracking with Camera Gimbal Control for Jetson Orin NX

This example demonstrates how to use a camera connected to the Jetson Orin NX
to detect objects and control the gimbal to track them.

Requirements:
- Python 3.6+
- OpenCV (pip install opencv-python)
- PySerial (pip install pyserial)
- NumPy (pip install numpy)

Connect a USB camera to the Jetson and ensure the Arduino gimbal controller
is connected via USB serial.
"""

import cv2
import numpy as np
import time
import argparse
from typing import Tuple, Optional
from gimbal_control import GimbalController


class ObjectTracker:
    """
    Tracks objects in camera feed and controls gimbal to follow them.
    Uses simple color-based tracking as a demonstration.
    """
    
    def __init__(self, 
                 camera_id: int = 0,
                 serial_port: str = "/dev/ttyACM0", 
                 baud_rate: int = 115200,
                 frame_width: int = 640,
                 frame_height: int = 480,
                 target_color: Tuple[int, int, int] = (0, 0, 255),  # Red by default
                 color_tolerance: int = 30,
                 control_interval: float = 0.1):
        """
        Initialize the object tracker.
        
        Args:
            camera_id: ID of the camera to use
            serial_port: Serial port the Arduino is connected to
            baud_rate: Baud rate for serial communication
            frame_width: Width of camera frame
            frame_height: Height of camera frame
            target_color: BGR color to track
            color_tolerance: Tolerance for color matching
            control_interval: Minimum time between gimbal commands (seconds)
        """
        self.camera_id = camera_id
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.target_color = target_color
        self.color_tolerance = color_tolerance
        self.control_interval = control_interval
        self.last_command_time = time.time()
        
        # Center of frame
        self.frame_center_x = frame_width // 2
        self.frame_center_y = frame_height // 2
        
        # Current gimbal position
        self.current_pan = 0.0
        self.current_tilt = 0.0
        
        # Initialize camera
        self.cap = cv2.VideoCapture(camera_id)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, frame_width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, frame_height)
        
        # Initialize gimbal controller
        self.gimbal = GimbalController(port=serial_port, baud_rate=baud_rate, timeout=1.0)
        
        # PID control parameters
        self.p_gain = 0.1  # Proportional gain
        self.i_gain = 0.01  # Integral gain
        self.d_gain = 0.05  # Derivative gain
        
        # Error tracking for PID
        self.pan_integral = 0.0
        self.tilt_integral = 0.0
        self.last_pan_error = 0.0
        self.last_tilt_error = 0.0
    
    def connect(self) -> bool:
        """
        Connect to the gimbal controller and home it.
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        if not self.gimbal.connect():
            print("Failed to connect to gimbal controller")
            return False
        
        # Home the gimbal
        print("Homing gimbal...")
        response = self.gimbal.home()
        print(response)
        time.sleep(2)  # Wait for homing to complete
        
        return True
    
    def disconnect(self):
        """Close connections and release resources."""
        if self.cap.isOpened():
            self.cap.release()
        
        self.gimbal.disconnect()
        cv2.destroyAllWindows()
    
    def find_target(self, frame) -> Tuple[bool, Optional[Tuple[int, int]]]:
        """
        Find the target object in the frame based on color.
        
        Args:
            frame: CV2 image frame to process
            
        Returns:
            Tuple[bool, Optional[Tuple[int, int]]]: Success flag and target center coordinates
        """
        # Convert to HSV color space for better color filtering
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Convert target BGR color to HSV
        target_hsv = cv2.cvtColor(np.uint8([[self.target_color]]), cv2.COLOR_BGR2HSV)[0][0]
        
        # Define range for target color
        lower_color = np.array([
            max(0, target_hsv[0] - self.color_tolerance),
            max(0, target_hsv[1] - self.color_tolerance),
            max(0, target_hsv[2] - self.color_tolerance)
        ])
        
        upper_color = np.array([
            min(179, target_hsv[0] + self.color_tolerance),
            min(255, target_hsv[1] + self.color_tolerance),
            min(255, target_hsv[2] + self.color_tolerance)
        ])
        
        # Create a mask for the target color
        mask = cv2.inRange(hsv, lower_color, upper_color)
        
        # Find contours in the mask
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # If contours found, find the largest one
        if contours:
            largest_contour = max(contours, key=cv2.contourArea)
            area = cv2.contourArea(largest_contour)
            
            # Only track if the contour is large enough
            if area > 100:  # Adjust this threshold as needed
                # Find center of contour
                M = cv2.moments(largest_contour)
                if M["m00"] > 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    
                    # Draw contour and center on the frame
                    cv2.drawContours(frame, [largest_contour], -1, (0, 255, 0), 2)
                    cv2.circle(frame, (cx, cy), 7, (255, 255, 255), -1)
                    cv2.putText(frame, f"Target ({cx}, {cy})", (cx - 20, cy - 20),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                    
                    return True, (cx, cy)
        
        # No suitable target found
        return False, None
    
    def update_gimbal_pid(self, target_x: int, target_y: int):
        """
        Update gimbal position using PID control to track the target.
        
        Args:
            target_x: X coordinate of the target in the frame
            target_y: Y coordinate of the target in the frame
        """
        # Calculate error (distance from frame center)
        pan_error = self.frame_center_x - target_x
        tilt_error = target_y - self.frame_center_y  # Inverted for camera orientation
        
        # Calculate integral term
        self.pan_integral += pan_error
        self.tilt_integral += tilt_error
        
        # Anti-windup: Limit the integral term
        self.pan_integral = max(-500, min(500, self.pan_integral))
        self.tilt_integral = max(-500, min(500, self.tilt_integral))
        
        # Calculate derivative term
        pan_derivative = pan_error - self.last_pan_error
        tilt_derivative = tilt_error - self.last_tilt_error
        
        # Calculate control outputs
        pan_adjustment = (
            self.p_gain * pan_error + 
            self.i_gain * self.pan_integral + 
            self.d_gain * pan_derivative
        )
        
        tilt_adjustment = (
            self.p_gain * tilt_error + 
            self.i_gain * self.tilt_integral + 
            self.d_gain * tilt_derivative
        )
        
        # Update gimbal position
        self.current_pan += pan_adjustment
        self.current_tilt += tilt_adjustment
        
        # Constrain to valid ranges
        self.current_pan = max(-90, min(90, self.current_pan))
        self.current_tilt = max(-45, min(45, self.current_tilt))
        
        # Save errors for next iteration
        self.last_pan_error = pan_error
        self.last_tilt_error = tilt_error
        
        # Only send command if enough time has passed since last command
        current_time = time.time()
        if current_time - self.last_command_time >= self.control_interval:
            self.gimbal.move(self.current_pan, self.current_tilt)
            self.last_command_time = current_time
    
    def run(self):
        """Run the object tracking loop."""
        if not self.cap.isOpened():
            print("Error: Could not open camera")
            return
        
        print("Starting object tracking. Press 'q' to quit.")
        
        while True:
            # Read frame from camera
            ret, frame = self.cap.read()
            if not ret:
                print("Failed to receive frame from camera")
                break
            
            # Find the target in the frame
            target_found, target_pos = self.find_target(frame)
            
            # Draw frame center crosshair
            cv2.line(frame, (self.frame_center_x - 20, self.frame_center_y),
                    (self.frame_center_x + 20, self.frame_center_y), (255, 0, 0), 2)
            cv2.line(frame, (self.frame_center_x, self.frame_center_y - 20),
                    (self.frame_center_x, self.frame_center_y + 20), (255, 0, 0), 2)
            
            # Display gimbal angles
            cv2.putText(frame, f"Pan: {self.current_pan:.1f}°, Tilt: {self.current_tilt:.1f}°",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            if target_found:
                self.update_gimbal_pid(target_pos[0], target_pos[1])
                
                # Draw line from center to target
                cv2.line(frame, (self.frame_center_x, self.frame_center_y), 
                         target_pos, (0, 255, 255), 2)
            else:
                cv2.putText(frame, "No target found", (10, 70), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Display the frame
            cv2.imshow("Gimbal Object Tracking", frame)
            
            # Exit on 'q' key
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break


def main():
    """Parse arguments and run the tracking system."""
    parser = argparse.ArgumentParser(description='Camera Gimbal Object Tracking')
    parser.add_argument('--camera', type=int, default=0, help='Camera device ID')
    parser.add_argument('--port', type=str, default='/dev/ttyACM0', help='Serial port for Arduino')
    parser.add_argument('--color', type=str, default='red', help='Color to track (red, green, blue, yellow)')
    args = parser.parse_args()
    
    # Define color options
    color_map = {
        'red': (0, 0, 255),
        'green': (0, 255, 0),
        'blue': (255, 0, 0),
        'yellow': (0, 255, 255)
    }
    
    # Use the specified color or default to red
    target_color = color_map.get(args.color.lower(), (0, 0, 255))
    
    # Create and run the tracker
    tracker = ObjectTracker(
        camera_id=args.camera,
        serial_port=args.port,
        target_color=target_color
    )
    
    if tracker.connect():
        try:
            tracker.run()
        except KeyboardInterrupt:
            print("\nTracking stopped by user")
        finally:
            tracker.disconnect()


if __name__ == "__main__":
    main()
