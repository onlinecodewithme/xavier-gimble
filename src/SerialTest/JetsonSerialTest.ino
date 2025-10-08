/**
 * Serial Communication Test Sketch for Jetson Orin NX to Arduino Mega
 * 
 * This sketch demonstrates the serial communication protocol between
 * the Jetson Orin NX and Arduino for controlling the gimbal system.
 * 
 * Connect Arduino Mega to Jetson via USB and use this to test commands.
 */

#include <Arduino.h>

void setup() {
  // Initialize serial communication at 115200 baud
  Serial.begin(115200);
  Serial.setTimeout(50); // Short timeout for responsive command processing
  
  Serial.println("Jetson-Arduino Serial Test");
  Serial.println("Available commands:");
  Serial.println("  home           - Home both axes");
  Serial.println("  pan [angle]    - Move pan axis to specified angle (-90 to 90 degrees)");
  Serial.println("  tilt [angle]   - Move tilt axis to specified angle (-45 to 45 degrees)");
  Serial.println("  move [pan],[tilt] - Move both axes to specified angles");
  Serial.println("  status         - Report current status");
  Serial.println("  enable         - Enable motors");
  Serial.println("  disable        - Disable motors");
}

void loop() {
  // Echo any received data back to sender
  if (Serial.available()) {
    // Read the incoming command
    String command = Serial.readStringUntil('\n');
    command.trim();
    
    // Echo the command back
    Serial.print("Received command: ");
    Serial.println(command);
    
    // Simulate processing the command
    if (command.startsWith("pan ")) {
      float angle = command.substring(4).toFloat();
      Serial.print("Pan command to angle: ");
      Serial.println(angle);
      
      // Add simulated movement delay
      delay(500);
      Serial.println("Pan movement complete");
    }
    else if (command.startsWith("tilt ")) {
      float angle = command.substring(5).toFloat();
      Serial.print("Tilt command to angle: ");
      Serial.println(angle);
      
      // Add simulated movement delay
      delay(500);
      Serial.println("Tilt movement complete");
    }
    else if (command.startsWith("move ")) {
      String angles = command.substring(5);
      int commaIndex = angles.indexOf(',');
      
      if (commaIndex > 0) {
        float panAngle = angles.substring(0, commaIndex).toFloat();
        float tiltAngle = angles.substring(commaIndex + 1).toFloat();
        
        Serial.print("Moving pan to: ");
        Serial.print(panAngle);
        Serial.print(" and tilt to: ");
        Serial.println(tiltAngle);
        
        // Add simulated movement delay
        delay(1000);
        Serial.println("Combined movement complete");
      }
    }
    else if (command == "home") {
      Serial.println("Homing sequence started");
      delay(2000); // Simulate homing time
      Serial.println("Homing complete");
    }
    else if (command == "status") {
      Serial.println("--- Simulated Gimbal Status ---");
      Serial.println("Pan: 0.0 degrees");
      Serial.println("Tilt: 0.0 degrees");
      Serial.println("Both motors enabled");
      Serial.println("Limit switches not triggered");
    }
    else if (command == "enable") {
      Serial.println("Motors enabled");
    }
    else if (command == "disable") {
      Serial.println("Motors disabled");
    }
    else {
      Serial.println("Unknown command");
    }
  }
}
