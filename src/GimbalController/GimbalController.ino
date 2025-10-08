/**
 * Two-Axis Gimbal Controller for Arduino Mega
 * 
 * Controls two NEMA 17 stepper motors for pan/tilt gimbal functionality
 * Uses limit switches for homing and preventing over-rotation
 * Receives commands via Serial from Jetson Orin NX
 * 
 * Hardware:
 * - Arduino Mega
 * - 2x NEMA 17 stepper motors
 * - 2x A4988/DRV8825/TMC2208 stepper drivers
 * - 2x limit switches for homing
 * - Jetson Orin NX (sends serial commands)
 */

#include <Arduino.h>
#include <AccelStepper.h>

// Motor definitions - Using A4988/DRV8825/TMC2208 driver
#define MOTOR_INTERFACE_TYPE 1

// Pin definitions for Pan Motor (X-axis)
#define PAN_STEP_PIN 2
#define PAN_DIR_PIN 3
#define PAN_ENABLE_PIN 4
#define PAN_LIMIT_SWITCH_PIN 5

// Pin definitions for Tilt Motor (Y-axis)
#define TILT_STEP_PIN 6
#define TILT_DIR_PIN 7
#define TILT_ENABLE_PIN 8
#define TILT_LIMIT_SWITCH_PIN 9

// Motor settings
#define MAX_SPEED 2000        // Maximum speed in steps per second
#define MAX_ACCELERATION 1000  // Maximum acceleration in steps per second per second
#define INITIAL_SPEED 500     // Initial homing speed

// Define the full steps per revolution for NEMA 17 (typically 200 steps)
#define STEPS_PER_REVOLUTION 200

// If using microstepping, adjust this value accordingly
// For example, with 1/16 microstepping: MICROSTEPS = 16
#define MICROSTEPS 16

// Convert degrees to steps
#define DEG_TO_STEPS(deg) ((deg) * STEPS_PER_REVOLUTION * MICROSTEPS / 360.0)

// Movement limits in degrees
#define PAN_MIN_DEG -360.0
#define PAN_MAX_DEG 360.0
#define TILT_MIN_DEG -360.0
#define TILT_MAX_DEG 360.0

// Current position in degrees
float panCurrentDeg = 0.0;
float tiltCurrentDeg = 0.0;

// Initialize steppers
AccelStepper panStepper(MOTOR_INTERFACE_TYPE, PAN_STEP_PIN, PAN_DIR_PIN);
AccelStepper tiltStepper(MOTOR_INTERFACE_TYPE, TILT_STEP_PIN, TILT_DIR_PIN);

// Serial communication
#define SERIAL_BAUD 115200
#define MAX_COMMAND_LENGTH 32
char commandBuffer[MAX_COMMAND_LENGTH];
int commandIndex = 0;

// System state
bool isHomed = false;
bool isPanHomed = false;
bool isTiltHomed = false;

void setup() {
  // Initialize serial communication
  Serial.begin(SERIAL_BAUD);
  Serial.println("Gimbal Controller Initializing");
  
  // Configure motors
  setupMotors();
  
  // Configure limit switches
  pinMode(PAN_LIMIT_SWITCH_PIN, INPUT_PULLUP);
  pinMode(TILT_LIMIT_SWITCH_PIN, INPUT_PULLUP);
  
  Serial.println("Initialization complete. Please send 'home' command before operation.");
}

void loop() {
  // Check for incoming commands
  readSerialCommands();
  
  // Update stepper motions
  panStepper.run();
  tiltStepper.run();
  
  // Check limit switches during movement to prevent damage
  checkLimitSwitches();
}

void setupMotors() {
  // Configure pan motor
  panStepper.setMaxSpeed(MAX_SPEED);
  panStepper.setAcceleration(MAX_ACCELERATION);
  pinMode(PAN_ENABLE_PIN, OUTPUT);
  
  // Configure tilt motor
  tiltStepper.setMaxSpeed(MAX_SPEED);
  tiltStepper.setAcceleration(MAX_ACCELERATION);
  pinMode(TILT_ENABLE_PIN, OUTPUT);
  
  // Enable motors (LOW enables most stepper drivers)
  digitalWrite(PAN_ENABLE_PIN, LOW);
  digitalWrite(TILT_ENABLE_PIN, LOW);
}

void readSerialCommands() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    
    // Process command on newline
    if (c == '\n') {
      commandBuffer[commandIndex] = '\0'; // Null-terminate the string
      processCommand(commandBuffer);
      commandIndex = 0; // Reset for next command
    } 
    else if (commandIndex < MAX_COMMAND_LENGTH - 1) {
      commandBuffer[commandIndex++] = c;
    }
  }
}

void processCommand(char* command) {
  // Log the received command
  Serial.print("Command received: ");
  Serial.println(command);

  // Parse command
  if (strcmp(command, "home") == 0) {
    homeGimbal();
  }
  else if (strncmp(command, "pan ", 4) == 0) {
    float panAngle = atof(command + 4);
    movePan(panAngle);
  }
  else if (strncmp(command, "tilt ", 5) == 0) {
    float tiltAngle = atof(command + 5);
    moveTilt(tiltAngle);
  }
  else if (strncmp(command, "move ", 5) == 0) {
    // Extract pan and tilt angles (format: "move pan_angle,tilt_angle")
    char* panStr = command + 5;
    char* tiltStr = strchr(panStr, ',');
    
    if (tiltStr != NULL) {
      *tiltStr = '\0'; // Null-terminate the pan string
      tiltStr++; // Move past the comma
      
      float panAngle = atof(panStr);
      float tiltAngle = atof(tiltStr);
      
      // Move both axes
      movePan(panAngle);
      moveTilt(tiltAngle);
    }
  }
  else if (strcmp(command, "status") == 0) {
    reportStatus();
  }
  else if (strcmp(command, "disable") == 0) {
    disableMotors();
    Serial.println("Motors disabled");
  }
  else if (strcmp(command, "enable") == 0) {
    enableMotors();
    Serial.println("Motors enabled");
  }
  else {
    Serial.println("Unknown command");
  }
}

void homeGimbal() {
  if (!isHomed) {
    Serial.println("Homing sequence started");
    
    // Home both axes
    isPanHomed = false;
    isTiltHomed = false;
    homePanAxis();
    homeTiltAxis();
    
    isHomed = isPanHomed && isTiltHomed;
    
    if (isHomed) {
      Serial.println("Homing complete");
      panCurrentDeg = 0.0;
      tiltCurrentDeg = 0.0;
    } else {
      Serial.println("Homing failed");
    }
  } else {
    Serial.println("Gimbal is already homed");
  }
}

void homePanAxis() {
  Serial.println("Homing pan axis...");
  
  // Set lower speed for homing
  panStepper.setSpeed(-INITIAL_SPEED); // Negative direction toward limit switch
  
  // Move until limit switch is triggered
  while (digitalRead(PAN_LIMIT_SWITCH_PIN) == HIGH) {
    panStepper.runSpeed();
  }
  
  // Stop motor
  panStepper.stop();
  delay(500);
  
  // Set this position as zero
  panStepper.setCurrentPosition(0);
  
  // Move slightly away from limit switch
  int offsetSteps = DEG_TO_STEPS(5);
  panStepper.moveTo(offsetSteps);
  while (panStepper.distanceToGo() != 0) {
    panStepper.run();
  }
  
  // Set this as the new zero position
  panStepper.setCurrentPosition(0);
  isPanHomed = true;
  Serial.println("Pan axis homed");
}

void homeTiltAxis() {
  Serial.println("Homing tilt axis...");
  
  // Set lower speed for homing
  tiltStepper.setSpeed(-INITIAL_SPEED); // Negative direction toward limit switch
  
  // Move until limit switch is triggered
  while (digitalRead(TILT_LIMIT_SWITCH_PIN) == HIGH) {
    tiltStepper.runSpeed();
  }
  
  // Stop motor
  tiltStepper.stop();
  delay(500);
  
  // Set this position as zero
  tiltStepper.setCurrentPosition(0);
  
  // Move slightly away from limit switch
  int offsetSteps = DEG_TO_STEPS(5);
  tiltStepper.moveTo(offsetSteps);
  while (tiltStepper.distanceToGo() != 0) {
    tiltStepper.run();
  }
  
  // Set this as the new zero position
  tiltStepper.setCurrentPosition(0);
  isTiltHomed = true;
  Serial.println("Tilt axis homed");
}

// Global flags to track limit switch states
bool panLimitHit = false;
bool tiltLimitHit = false;

void movePan(float angle) {
  if (!isHomed) {
    Serial.println("Error: Gimbal must be homed before movement");
    return;
  }
  
  // Constrain the angle to the valid range
  if (angle < PAN_MIN_DEG) angle = PAN_MIN_DEG;
  if (angle > PAN_MAX_DEG) angle = PAN_MAX_DEG;
  
  // Calculate target steps
  long newSteps = DEG_TO_STEPS(angle);
  long currentSteps = panStepper.currentPosition();
  
  // Check limit switch
  bool limitSwitchTriggered = (digitalRead(PAN_LIMIT_SWITCH_PIN) == LOW);
  
  if (limitSwitchTriggered) {
    // If limit switch is hit, only allow movement in one direction - away from the switch
    // This assumes the limit switch is at the negative end of travel
    if (newSteps < currentSteps) {
      Serial.println("Error: Cannot move pan axis further toward limit switch");
      return;
    }
    panLimitHit = true;  // Set the flag
  } else {
    panLimitHit = false; // Clear the flag if the limit switch is not triggered
  }
  
  // Move to position
  panStepper.moveTo(newSteps);
  panCurrentDeg = angle;
  
  Serial.print("Pan moving to: ");
  Serial.print(angle);
  Serial.println(" degrees");
}

void moveTilt(float angle) {
  if (!isHomed) {
    Serial.println("Error: Gimbal must be homed before movement");
    return;
  }
  
  // Constrain the angle to the valid range
  if (angle < TILT_MIN_DEG) angle = TILT_MIN_DEG;
  if (angle > TILT_MAX_DEG) angle = TILT_MAX_DEG;
  
  // Calculate target steps
  long newSteps = DEG_TO_STEPS(angle);
  long currentSteps = tiltStepper.currentPosition();
  
  // Check limit switch
  bool limitSwitchTriggered = (digitalRead(TILT_LIMIT_SWITCH_PIN) == LOW);
  
  if (limitSwitchTriggered) {
    // If limit switch is hit, only allow movement in one direction - away from the switch
    // This assumes the limit switch is at the negative end of travel
    if (newSteps < currentSteps) {
      Serial.println("Error: Cannot move tilt axis further toward limit switch");
      return;
    }
    tiltLimitHit = true;  // Set the flag
  } else {
    tiltLimitHit = false; // Clear the flag if the limit switch is not triggered
  }
  
  // Move to position
  tiltStepper.moveTo(newSteps);
  tiltCurrentDeg = angle;
  
  Serial.print("Tilt moving to: ");
  Serial.print(angle);
  Serial.println(" degrees");
}

void checkLimitSwitches() {
  // Check pan limit switch
  if (digitalRead(PAN_LIMIT_SWITCH_PIN) == LOW) {
    // Limit switch is triggered
    if (!panLimitHit) {
      // First detection of limit switch hit
      panLimitHit = true;
      panStepper.stop(); // Emergency stop
      Serial.println("WARNING: Pan limit switch triggered - emergency stop");
    }
    
    // Get motion direction
    long moveDirection = (panStepper.distanceToGo() > 0) ? 1 : -1;
    
    // If moving toward limit switch (negative direction), prevent further movement
    if (moveDirection < 0) {
      panStepper.stop();
      // Set current position as target to stop movement
      panStepper.moveTo(panStepper.currentPosition());
    }
  } else {
    // Limit switch not triggered
    panLimitHit = false;
  }
  
  // Check tilt limit switch
  if (digitalRead(TILT_LIMIT_SWITCH_PIN) == LOW) {
    // Limit switch is triggered
    if (!tiltLimitHit) {
      // First detection of limit switch hit
      tiltLimitHit = true;
      tiltStepper.stop(); // Emergency stop
      Serial.println("WARNING: Tilt limit switch triggered - emergency stop");
    }
    
    // Get motion direction
    long moveDirection = (tiltStepper.distanceToGo() > 0) ? 1 : -1;
    
    // If moving toward limit switch (negative direction), prevent further movement
    if (moveDirection < 0) {
      tiltStepper.stop();
      // Set current position as target to stop movement
      tiltStepper.moveTo(tiltStepper.currentPosition());
    }
  } else {
    // Limit switch not triggered
    tiltLimitHit = false;
  }
}

void reportStatus() {
  Serial.println("--- Gimbal Status ---");
  Serial.print("Homed: ");
  Serial.println(isHomed ? "Yes" : "No");
  
  Serial.print("Pan: ");
  Serial.print(panCurrentDeg);
  Serial.print(" degrees, Steps: ");
  Serial.println(panStepper.currentPosition());
  
  Serial.print("Tilt: ");
  Serial.print(tiltCurrentDeg);
  Serial.print(" degrees, Steps: ");
  Serial.println(tiltStepper.currentPosition());
  
  Serial.print("Pan Limit Switch: ");
  Serial.println(digitalRead(PAN_LIMIT_SWITCH_PIN) == LOW ? "Triggered" : "Not Triggered");
  
  Serial.print("Tilt Limit Switch: ");
  Serial.println(digitalRead(TILT_LIMIT_SWITCH_PIN) == LOW ? "Triggered" : "Not Triggered");
  
  Serial.print("Motors: ");
  Serial.println(
    (digitalRead(PAN_ENABLE_PIN) == LOW && digitalRead(TILT_ENABLE_PIN) == LOW) ? 
    "Enabled" : "Disabled"
  );
}

void enableMotors() {
  digitalWrite(PAN_ENABLE_PIN, LOW);   // LOW enables most stepper drivers
  digitalWrite(TILT_ENABLE_PIN, LOW);
}

void disableMotors() {
  digitalWrite(PAN_ENABLE_PIN, HIGH);  // HIGH disables most stepper drivers
  digitalWrite(TILT_ENABLE_PIN, HIGH);
}
