#!/bin/bash
# Setup script for Gimbal Control on Jetson Orin NX
# This script installs required dependencies and sets up the environment

set -e  # Exit on error

echo "Setting up Gimbal Control for Jetson Orin NX..."

# Update package lists
echo "Updating package lists..."
sudo apt-get update

# Install Python3 and pip if not already installed
echo "Installing Python dependencies..."
sudo apt-get install -y python3-pip python3-dev

# Install required packages for OpenCV
echo "Installing OpenCV dependencies..."
sudo apt-get install -y \
    build-essential \
    cmake \
    libatlas-base-dev \
    libhdf5-dev \
    libhdf5-serial-dev \
    libopenjp2-7-dev \
    libtiff-dev \
    gfortran \
    libgtk2.0-dev \
    libjpeg-dev \
    libpng-dev \
    libavcodec-dev \
    libavformat-dev \
    libswscale-dev \
    pkg-config

# Install Python packages using pip
echo "Installing Python packages..."
pip3 install -r requirements.txt

# Make gimbal_control.py executable
echo "Making scripts executable..."
chmod +x gimbal_control.py
chmod +x object_tracking_example.py

# Set up udev rule for Arduino serial port
echo "Setting up udev rule for Arduino serial port..."
echo 'SUBSYSTEM=="tty", ATTRS{idVendor}=="2341", ATTRS{idProduct}=="0042", SYMLINK+="ttyArduinoMega", MODE="0666"' | sudo tee /etc/udev/rules.d/99-arduino-mega.rules

# Reload udev rules
echo "Reloading udev rules..."
sudo udevadm control --reload-rules
sudo udevadm trigger

echo "Setup complete!"
echo "Your Arduino Mega should now be accessible at /dev/ttyArduinoMega"
echo ""
echo "To control the gimbal, use:"
echo "  python3 gimbal_control.py --port /dev/ttyArduinoMega [command]"
echo ""
echo "To run the object tracking example:"
echo "  python3 object_tracking_example.py --port /dev/ttyArduinoMega"
echo ""
echo "Remember to install the AccelStepper library on the Arduino IDE"
echo "and upload the GimbalController.ino sketch to your Arduino Mega."
