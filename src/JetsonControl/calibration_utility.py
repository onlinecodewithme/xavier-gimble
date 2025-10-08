#!/usr/bin/env python3
"""
Gimbal Calibration Utility for Jetson Orin NX

This utility helps calibrate and test the gimbal system with an interactive
GUI interface. It allows setting motor speeds, testing ranges of motion,
and tuning the PID parameters for object tracking.

Requirements:
- Python 3.6+
- PySerial
- PyQt5 (pip install pyqt5)
- NumPy
"""

import sys
import time
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QSlider, QGroupBox, QGridLayout, 
    QLineEdit, QCheckBox, QComboBox, QSpinBox, QDoubleSpinBox
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont

from gimbal_control import GimbalController


class GimbalCalibrationApp(QMainWindow):
    """PyQt5 application for gimbal calibration and testing."""

    def __init__(self):
        super().__init__()
        
        # Initialize state variables
        self.gimbal = None
        self.is_connected = False
        self.is_homed = False
        self.current_pan = 0.0
        self.current_tilt = 0.0
        
        self.init_ui()
        
        # Update timer for refreshing status
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_status)
        
    def init_ui(self):
        """Set up the user interface."""
        self.setWindowTitle('Gimbal Calibration Utility')
        self.setGeometry(100, 100, 800, 600)
        
        # Main widget and layout
        main_widget = QWidget(self)
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        
        # Connection section
        connection_group = QGroupBox('Connection')
        connection_layout = QGridLayout()
        
        self.port_combo = QComboBox()
        # Common Arduino port names
        self.port_combo.addItems([
            '/dev/ttyACM0', 
            '/dev/ttyUSB0', 
            '/dev/ttyArduinoMega', 
            'COM3'
        ])
        self.port_combo.setEditable(True)
        
        self.baud_combo = QComboBox()
        self.baud_combo.addItems(['9600', '19200', '57600', '115200'])
        self.baud_combo.setCurrentText('115200')
        
        self.connect_button = QPushButton('Connect')
        self.connect_button.clicked.connect(self.toggle_connection)
        
        self.home_button = QPushButton('Home Gimbal')
        self.home_button.clicked.connect(self.home_gimbal)
        self.home_button.setEnabled(False)
        
        connection_layout.addWidget(QLabel('Port:'), 0, 0)
        connection_layout.addWidget(self.port_combo, 0, 1)
        connection_layout.addWidget(QLabel('Baud Rate:'), 0, 2)
        connection_layout.addWidget(self.baud_combo, 0, 3)
        connection_layout.addWidget(self.connect_button, 0, 4)
        connection_layout.addWidget(self.home_button, 0, 5)
        
        connection_group.setLayout(connection_layout)
        main_layout.addWidget(connection_group)
        
        # Manual control section
        control_group = QGroupBox('Manual Control')
        control_layout = QGridLayout()
        
        # Pan control
        self.pan_slider = QSlider(Qt.Horizontal)
        self.pan_slider.setRange(-90, 90)
        self.pan_slider.setValue(0)
        self.pan_slider.setTickPosition(QSlider.TicksBelow)
        self.pan_slider.setTickInterval(10)
        self.pan_slider.valueChanged.connect(self.pan_value_changed)
        
        self.pan_value = QDoubleSpinBox()
        self.pan_value.setRange(-90, 90)
        self.pan_value.setSingleStep(1.0)
        self.pan_value.setDecimals(1)
        self.pan_value.setValue(0.0)
        self.pan_value.valueChanged.connect(self.pan_spinbox_changed)
        
        # Tilt control
        self.tilt_slider = QSlider(Qt.Horizontal)
        self.tilt_slider.setRange(-45, 45)
        self.tilt_slider.setValue(0)
        self.tilt_slider.setTickPosition(QSlider.TicksBelow)
        self.tilt_slider.setTickInterval(5)
        self.tilt_slider.valueChanged.connect(self.tilt_value_changed)
        
        self.tilt_value = QDoubleSpinBox()
        self.tilt_value.setRange(-45, 45)
        self.tilt_value.setSingleStep(1.0)
        self.tilt_value.setDecimals(1)
        self.tilt_value.setValue(0.0)
        self.tilt_value.valueChanged.connect(self.tilt_spinbox_changed)
        
        # Move buttons
        self.move_button = QPushButton('Move To Position')
        self.move_button.clicked.connect(self.move_to_position)
        self.move_button.setEnabled(False)
        
        self.disable_motors_button = QPushButton('Disable Motors')
        self.disable_motors_button.clicked.connect(self.toggle_motors)
        self.disable_motors_button.setEnabled(False)
        
        # Add controls to layout
        control_layout.addWidget(QLabel('Pan (-90° to 90°):'), 0, 0)
        control_layout.addWidget(self.pan_slider, 0, 1, 1, 3)
        control_layout.addWidget(self.pan_value, 0, 4)
        
        control_layout.addWidget(QLabel('Tilt (-45° to 45°):'), 1, 0)
        control_layout.addWidget(self.tilt_slider, 1, 1, 1, 3)
        control_layout.addWidget(self.tilt_value, 1, 4)
        
        control_layout.addWidget(self.move_button, 2, 1)
        control_layout.addWidget(self.disable_motors_button, 2, 2)
        
        control_group.setLayout(control_layout)
        main_layout.addWidget(control_group)
        
        # Automated test section
        test_group = QGroupBox('Automated Tests')
        test_layout = QGridLayout()
        
        self.sweep_pan_button = QPushButton('Pan Sweep Test')
        self.sweep_pan_button.clicked.connect(lambda: self.start_sweep_test('pan'))
        self.sweep_pan_button.setEnabled(False)
        
        self.sweep_tilt_button = QPushButton('Tilt Sweep Test')
        self.sweep_tilt_button.clicked.connect(lambda: self.start_sweep_test('tilt'))
        self.sweep_tilt_button.setEnabled(False)
        
        self.diagonal_test_button = QPushButton('Diagonal Movement Test')
        self.diagonal_test_button.clicked.connect(self.start_diagonal_test)
        self.diagonal_test_button.setEnabled(False)
        
        self.circle_test_button = QPushButton('Circle Pattern Test')
        self.circle_test_button.clicked.connect(self.start_circle_test)
        self.circle_test_button.setEnabled(False)
        
        test_layout.addWidget(self.sweep_pan_button, 0, 0)
        test_layout.addWidget(self.sweep_tilt_button, 0, 1)
        test_layout.addWidget(self.diagonal_test_button, 0, 2)
        test_layout.addWidget(self.circle_test_button, 0, 3)
        
        test_group.setLayout(test_layout)
        main_layout.addWidget(test_group)
        
        # Motor configuration section
        config_group = QGroupBox('Motor Configuration')
        config_layout = QGridLayout()
        
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(200, 2000)
        self.speed_slider.setValue(1000)
        self.speed_slider.setTickPosition(QSlider.TicksBelow)
        self.speed_slider.setTickInterval(200)
        self.speed_slider.valueChanged.connect(lambda: self.speed_value.setValue(self.speed_slider.value()))
        
        self.speed_value = QSpinBox()
        self.speed_value.setRange(200, 2000)
        self.speed_value.setValue(1000)
        self.speed_value.valueChanged.connect(lambda: self.speed_slider.setValue(self.speed_value.value()))
        
        self.accel_slider = QSlider(Qt.Horizontal)
        self.accel_slider.setRange(100, 1000)
        self.accel_slider.setValue(500)
        self.accel_slider.setTickPosition(QSlider.TicksBelow)
        self.accel_slider.setTickInterval(100)
        self.accel_slider.valueChanged.connect(lambda: self.accel_value.setValue(self.accel_slider.value()))
        
        self.accel_value = QSpinBox()
        self.accel_value.setRange(100, 1000)
        self.accel_value.setValue(500)
        self.accel_value.valueChanged.connect(lambda: self.accel_slider.setValue(self.accel_value.value()))
        
        self.update_params_button = QPushButton('Update Parameters')
        self.update_params_button.clicked.connect(self.update_motor_params)
        self.update_params_button.setEnabled(False)
        
        config_layout.addWidget(QLabel('Max Speed (steps/sec):'), 0, 0)
        config_layout.addWidget(self.speed_slider, 0, 1, 1, 3)
        config_layout.addWidget(self.speed_value, 0, 4)
        
        config_layout.addWidget(QLabel('Acceleration (steps/sec²):'), 1, 0)
        config_layout.addWidget(self.accel_slider, 1, 1, 1, 3)
        config_layout.addWidget(self.accel_value, 1, 4)
        
        config_layout.addWidget(self.update_params_button, 2, 4)
        
        config_group.setLayout(config_layout)
        main_layout.addWidget(config_group)
        
        # Status display
        status_group = QGroupBox('Status')
        status_layout = QVBoxLayout()
        
        self.status_label = QLabel('Not connected')
        self.status_label.setAlignment(Qt.AlignCenter)
        font = QFont()
        font.setBold(True)
        self.status_label.setFont(font)
        
        status_layout.addWidget(self.status_label)
        
        status_group.setLayout(status_layout)
        main_layout.addWidget(status_group)
        
    def toggle_connection(self):
        """Connect to or disconnect from the gimbal."""
        if not self.is_connected:
            port = self.port_combo.currentText()
            baud = int(self.baud_combo.currentText())
            
            self.status_label.setText(f"Connecting to {port}...")
            QApplication.processEvents()
            
            try:
                self.gimbal = GimbalController(port=port, baud_rate=baud)
                if self.gimbal.connect():
                    self.is_connected = True
                    self.connect_button.setText('Disconnect')
                    self.status_label.setText('Connected to gimbal')
                    
                    # Enable buttons
                    self.home_button.setEnabled(True)
                    self.update_params_button.setEnabled(True)
                    self.disable_motors_button.setEnabled(True)
                    
                    # Start the status update timer
                    self.timer.start(1000)  # Update every 1 second
                else:
                    self.status_label.setText('Connection failed')
            except Exception as e:
                self.status_label.setText(f'Error: {str(e)}')
        else:
            try:
                if self.gimbal:
                    self.gimbal.disconnect()
                
                self.is_connected = False
                self.is_homed = False
                self.connect_button.setText('Connect')
                self.status_label.setText('Disconnected')
                
                # Disable buttons
                self.home_button.setEnabled(False)
                self.move_button.setEnabled(False)
                self.sweep_pan_button.setEnabled(False)
                self.sweep_tilt_button.setEnabled(False)
                self.diagonal_test_button.setEnabled(False)
                self.circle_test_button.setEnabled(False)
                self.update_params_button.setEnabled(False)
                self.disable_motors_button.setEnabled(False)
                
                # Stop timer
                self.timer.stop()
            except Exception as e:
                self.status_label.setText(f'Error during disconnect: {str(e)}')
    
    def home_gimbal(self):
        """Start the homing procedure."""
        if not self.is_connected or not self.gimbal:
            return
            
        self.status_label.setText('Homing gimbal...')
        QApplication.processEvents()
        
        try:
            response = self.gimbal.home()
            self.status_label.setText(f'Homing response: {response}')
            
            # Wait a moment for homing to complete
            time.sleep(2)
            
            # Update status and enable controls
            self.is_homed = True
            self.current_pan = 0.0
            self.current_tilt = 0.0
            self.update_status()
            
            # Set sliders to 0 (home position)
            self.pan_slider.setValue(0)
            self.tilt_slider.setValue(0)
            
            # Enable motion controls
            self.move_button.setEnabled(True)
            self.sweep_pan_button.setEnabled(True)
            self.sweep_tilt_button.setEnabled(True)
            self.diagonal_test_button.setEnabled(True)
            self.circle_test_button.setEnabled(True)
            
        except Exception as e:
            self.status_label.setText(f'Homing error: {str(e)}')
    
    def update_status(self):
        """Update the status display with current gimbal information."""
        if not self.is_connected or not self.gimbal:
            return
            
        try:
            response = self.gimbal.status()
            if response:
                self.status_label.setText(f'Status: {response}')
        except Exception as e:
            self.status_label.setText(f'Status error: {str(e)}')
    
    def pan_value_changed(self):
        """Handle changes to pan slider."""
        value = self.pan_slider.value()
        self.pan_value.setValue(float(value))
    
    def pan_spinbox_changed(self):
        """Handle changes to pan spinbox."""
        value = self.pan_value.value()
        self.pan_slider.setValue(int(value))
    
    def tilt_value_changed(self):
        """Handle changes to tilt slider."""
        value = self.tilt_slider.value()
        self.tilt_value.setValue(float(value))
    
    def tilt_spinbox_changed(self):
        """Handle changes to tilt spinbox."""
        value = self.tilt_value.value()
        self.tilt_slider.setValue(int(value))
    
    def move_to_position(self):
        """Move gimbal to the position specified by sliders."""
        if not self.is_connected or not self.gimbal or not self.is_homed:
            return
            
        pan = self.pan_value.value()
        tilt = self.tilt_value.value()
        
        self.status_label.setText(f'Moving to Pan: {pan}°, Tilt: {tilt}°...')
        QApplication.processEvents()
        
        try:
            response = self.gimbal.move(pan, tilt)
            self.status_label.setText(f'Movement response: {response}')
            
            # Update current position
            self.current_pan = pan
            self.current_tilt = tilt
        except Exception as e:
            self.status_label.setText(f'Movement error: {str(e)}')
    
    def toggle_motors(self):
        """Enable or disable the stepper motors."""
        if not self.is_connected or not self.gimbal:
            return
            
        try:
            if self.disable_motors_button.text() == 'Disable Motors':
                response = self.gimbal.disable_motors()
                self.disable_motors_button.setText('Enable Motors')
                self.status_label.setText('Motors disabled')
            else:
                response = self.gimbal.enable_motors()
                self.disable_motors_button.setText('Disable Motors')
                self.status_label.setText('Motors enabled')
        except Exception as e:
            self.status_label.setText(f'Motor toggle error: {str(e)}')
    
    def update_motor_params(self):
        """Send updated motor parameters to the gimbal controller."""
        # Note: This would require adding custom commands to the Arduino code
        # to update these parameters at runtime
        self.status_label.setText('Updating motor parameters...')
        
        # For demonstration purposes only - actual implementation would 
        # send commands to the Arduino to update these values
        speed = self.speed_value.value()
        accel = self.accel_value.value()
        
        self.status_label.setText(f'Parameters set - Speed: {speed}, Accel: {accel}')
    
    def start_sweep_test(self, axis):
        """Start a sweep test for the specified axis."""
        if not self.is_connected or not self.gimbal or not self.is_homed:
            return
            
        self.status_label.setText(f'Starting {axis} sweep test...')
        QApplication.processEvents()
        
        try:
            if axis == 'pan':
                # Move to one extreme
                self.gimbal.pan(-90)
                time.sleep(2)  # Wait for movement
                
                # Move to other extreme
                self.gimbal.pan(90)
                time.sleep(2)  # Wait for movement
                
                # Return to center
                self.gimbal.pan(0)
                
            elif axis == 'tilt':
                # Move to one extreme
                self.gimbal.tilt(-45)
                time.sleep(2)  # Wait for movement
                
                # Move to other extreme
                self.gimbal.tilt(45)
                time.sleep(2)  # Wait for movement
                
                # Return to center
                self.gimbal.tilt(0)
                
            self.status_label.setText(f'{axis.capitalize()} sweep test completed')
            
            # Update UI to reflect final position
            self.pan_slider.setValue(0 if axis == 'pan' else self.pan_slider.value())
            self.tilt_slider.setValue(0 if axis == 'tilt' else self.tilt_slider.value())
            
        except Exception as e:
            self.status_label.setText(f'Sweep test error: {str(e)}')
    
    def start_diagonal_test(self):
        """Test diagonal movements of the gimbal."""
        if not self.is_connected or not self.gimbal or not self.is_homed:
            return
            
        self.status_label.setText('Starting diagonal test...')
        QApplication.processEvents()
        
        try:
            # Move to four corners
            moves = [
                (45, 45),    # Upper right
                (-45, 45),   # Upper left
                (-45, -45),  # Lower left
                (45, -45),   # Lower right
                (0, 0)       # Center
            ]
            
            for pan, tilt in moves:
                self.gimbal.move(pan, tilt)
                self.status_label.setText(f'Moving to Pan: {pan}°, Tilt: {tilt}°...')
                QApplication.processEvents()
                time.sleep(2)  # Wait for movement
            
            self.status_label.setText('Diagonal test completed')
            
            # Update UI to reflect final position
            self.pan_slider.setValue(0)
            self.tilt_slider.setValue(0)
            
        except Exception as e:
            self.status_label.setText(f'Diagonal test error: {str(e)}')
    
    def start_circle_test(self):
        """Move the gimbal in a circular pattern."""
        if not self.is_connected or not self.gimbal or not self.is_homed:
            return
            
        self.status_label.setText('Starting circle pattern test...')
        QApplication.processEvents()
        
        try:
            # Generate points around a circle
            steps = 12  # Number of points in the circle
            radius_pan = 45  # Max pan angle for the circle
            radius_tilt = 30  # Max tilt angle for the circle
            
            import math
            for i in range(steps + 1):  # +1 to complete the circle
                angle = 2 * math.pi * i / steps
                pan = radius_pan * math.cos(angle)
                tilt = radius_tilt * math.sin(angle)
                
                self.gimbal.move(pan, tilt)
                self.status_label.setText(f'Moving to Pan: {pan:.1f}°, Tilt: {tilt:.1f}°...')
                QApplication.processEvents()
                time.sleep(0.5)  # Shorter wait for smoother circle
            
            # Return to center
            self.gimbal.move(0, 0)
            self.status_label.setText('Circle test completed')
            
            # Update UI to reflect final position
            self.pan_slider.setValue(0)
            self.tilt_slider.setValue(0)
            
        except Exception as e:
            self.status_label.setText(f'Circle test error: {str(e)}')


def main():
    """Run the application."""
    app = QApplication(sys.argv)
    window = GimbalCalibrationApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
