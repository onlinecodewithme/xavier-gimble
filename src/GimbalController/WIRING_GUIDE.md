# Gimbal System Wiring Guide

This guide provides detailed instructions for connecting your Arduino Mega to NEMA 17 stepper motors, stepper drivers, and limit switches for the two-axis gimbal system.

## Components Required

- Arduino Mega 2560
- 2× NEMA 17 stepper motors
- 2× Stepper motor drivers (A4988, DRV8825, or TMC2208/TMC2209)
- 2× Limit switches
- 12V-24V power supply (suitable for your stepper motors)
- Jumper wires, connectors, and mounting hardware
- Breadboard or PCB for connections
- Capacitors (100μF recommended for motor power supply)

## Wiring Diagram Overview

```
                                  ┌────────────────┐
                                  │                │
                                  │  ARDUINO MEGA  │
                                  │                │
                                  └─┬─┬─┬─┬─┬─┬─┬──┘
                                    │ │ │ │ │ │ │
         PAN MOTOR DRIVER           │ │ │ │ │ │ │            TILT MOTOR DRIVER
┌─────────────────────────────┐     │ │ │ │ │ │ │     ┌─────────────────────────────┐
│                             │     │ │ │ │ │ │ │     │                             │
│ ┌──────┐ ┌──────┐ ┌───────┐│     │ │ │ │ │ │ │     │┌───────┐ ┌──────┐ ┌──────┐ │
│ │VMOT  │ │STEP  │ │DIR    ││     │ │ │ │ │ │ │     ││DIR    │ │STEP  │ │VMOT  │ │
│ └──┬───┘ └──┬───┘ └───┬───┘│     │ │ │ │ │ │ │     │└───┬───┘ └──┬───┘ └──┬───┘ │
│    │        │         │    │     │ │ │ │ │ │ │     │    │        │        │     │
│ ┌──┴───┐ ┌──┴───┐ ┌───┴───┐│     │ │ │ │ │ │ │     │┌───┴───┐ ┌──┴───┐ ┌──┴───┐ │
│ │GND   │ │GND   │ │GND    ││     │ │ │ │ │ │ │     ││GND    │ │GND   │ │GND   │ │
│ └──────┘ └──────┘ └───────┘│     │ │ │ │ │ │ │     │└───────┘ └──────┘ └──────┘ │
│                             │     │ │ │ │ │ │ │     │                             │
│ ┌──────┐                    │     │ │ │ │ │ │ │     │                    ┌──────┐ │
│ │ENABLE│                    │     │ │ │ │ │ │ │     │                    │ENABLE│ │
│ └──┬───┘                    │     │ │ │ │ │ │ │     │                    └──┬───┘ │
│    │                        │     │ │ │ │ │ │ │     │                       │     │
└────┼────────────┼───────────┘     │ │ │ │ │ │ │     └───────────┼───────────┼─────┘
     │            │                 │ │ │ │ │ │ │                 │           │
     │            │                 │ │ │ │ │ │ │                 │           │
     │            │                 │ │ │ │ │ │ │                 │           │
     │   ┌────────┼─────────────────┘ │ │ │ │ │ └─────────────────┼────────┐ │
     │   │        │                   │ │ │ │ │                   │        │ │
     │   │        │   ┌───────────────┘ │ │ │ └───────────────┐   │        │ │
     │   │        │   │                 │ │ │                 │   │        │ │
     │   │        │   │                 │ │ │                 │   │        │ │
     │   │        │   │                 │ │ │                 │   │        │ │
     │   │        │   │                 │ │ │                 │   │        │ │
     ▼   ▼        ▼   ▼                 ▼ ▼ ▼                 ▼   ▼        ▼ ▼
     4   2        3   5                 9 6 7                 8   6        8 4
  ENABLE STEP    DIR LIMIT           LIMIT S D              ENABLE STEP    E D
     │   │        │   SWITCH         SWITCH T I               │   │        N I
     │   │        │    │              │    E R               │   │        A R
     │   │        │    │              │    P                 │   │        B 
     │   │        │    │              │                      │   │        L 
     │   │        │    │              │                      │   │        E 
     │   │        │    │              │                      │   │          
     │   │        │    │              │                      │   │          
┌────┴───┴────────┴────┴──────────────┴──────────────────────┴───┴──────────┐
│                                                                            │
│                             NEMA 17 STEPPER MOTORS                         │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘
```

## Pin Connections

### Arduino Mega to Pan Motor Driver
- Digital Pin 2 → STEP pin
- Digital Pin 3 → DIR pin
- Digital Pin 4 → ENABLE pin
- Digital Pin 5 → Pan Limit Switch

### Arduino Mega to Tilt Motor Driver
- Digital Pin 6 → STEP pin
- Digital Pin 7 → DIR pin
- Digital Pin 8 → ENABLE pin
- Digital Pin 9 → Tilt Limit Switch

### Stepper Driver Configuration

#### For A4988/DRV8825 Drivers:
- Connect VDD to Arduino 5V
- Connect GND to Arduino GND
- Connect VMOT to your 12-24V power supply (match your stepper motor voltage)
- Connect GND (next to VMOT) to power supply ground
- Connect motor outputs (1A, 1B, 2A, 2B) to your stepper motor leads
- Set microstepping jumpers as needed (MS1, MS2, MS3)

Typical microstepping configurations:
```
| Microsteps | MS1  | MS2  | MS3  |
|------------|------|------|------|
| Full Step  | Low  | Low  | Low  |
| Half Step  | High | Low  | Low  |
| 1/4 Step   | Low  | High | Low  |
| 1/8 Step   | High | High | Low  |
| 1/16 Step  | High | High | High |
```

#### For TMC2208/TMC2209 Drivers:
- Connect VIO to Arduino 5V
- Connect GND to Arduino GND
- Connect VM to your 12-24V power supply
- Connect GND (next to VM) to power supply ground
- Connect motor outputs (1A, 1B, 2A, 2B) to your stepper motor leads

### Limit Switch Connections
- Connect one terminal of each limit switch to GND
- Connect the other terminal to the corresponding Arduino digital pin
- The Arduino code uses internal pull-up resistors (INPUT_PULLUP)

## Power Supply Considerations

1. **Separate Power**: Use separate power supplies for the Arduino and stepper motors
   - Arduino: Use USB connection or 7-12V DC power supply
   - Stepper motors: Use 12-24V DC power supply (check your motor specifications)

2. **Common Ground**: Ensure all grounds are connected together (Arduino, motor drivers, power supply)

3. **Capacitor**: Add a 100μF electrolytic capacitor across VMOT and GND on each driver board to reduce noise

## Safety Notes

1. Always disconnect power before making any wiring changes
2. Double-check all connections before powering on
3. Start with low speed and acceleration values to test the system
4. Ensure the mechanical assembly allows free movement of the gimbal

## Troubleshooting

- **Motors not moving**: Check power connections, enable pins, and driver configuration
- **Erratic movement**: Check wiring, ensure sufficient power supply, verify microstepping settings
- **Motor overheating**: Reduce current limiting on drivers or check for wiring issues
- **Limit switches not responding**: Check connections and pullup configuration

## Motor Current Adjustment

Most stepper drivers have a potentiometer for adjusting the current limit:

1. Start with a low current setting (turn potentiometer counter-clockwise)
2. Gradually increase current until motors operate smoothly
3. Avoid setting current too high as it can damage motors or drivers
