# Gimbal Circuit Schematic

Below is a simplified circuit schematic for the two-axis gimbal controller system.

```
                        +--------+
                        |        |
                        | POWER  |
                        | SUPPLY |
                        | 12-24V |
                        |        |
                        +---+----+
                            |
                            V
                            +
                            |
           +----------------+------------------+
           |                |                  |
           V                V                  |
    +------+------+  +------+------+           |
    |             |  |             |           |
    | PAN DRIVER  |  | TILT DRIVER |           |
    | (A4988/DRV) |  | (A4988/DRV) |           |
    |             |  |             |           |
    +--+--+--+----+  +--+--+--+----+           |
       |  |  |          |  |  |                |
       |  |  |          |  |  |                |
STEP --+  |  |          |  |  +-- STEP         |
DIR -----+  |          |  +---- DIR           |
ENABLE ----+          +------- ENABLE        |
                                            GND
                                             |
                                             |
    +-----------------+                      |
    |                 |                      |
    |  ARDUINO MEGA   +----------------------+
    |                 |
    +-+----+----+-----+
      |    |    |
      |    |    |
      |    |    +-------------+
      |    |                  |
      |    +------------+     |
      |                 |     |
      |                 |     |
      V                 V     V
 PAN LIMIT         TILT LIMIT GND
 SWITCH            SWITCH
    |                 |
    +--------+--------+
             |
             V
            GND
```

## Detailed Connections

### Power Supply
- Connect 12-24V to VMOT pins on both stepper drivers
- Connect GND to GND pins on both stepper drivers and Arduino

### Pan Motor Driver
- Connect STEP to Arduino pin 2
- Connect DIR to Arduino pin 3
- Connect ENABLE to Arduino pin 4
- Connect 1A, 1B, 2A, 2B to Pan NEMA 17 motor coils
- Set microstepping jumpers according to your requirements

### Tilt Motor Driver
- Connect STEP to Arduino pin 6
- Connect DIR to Arduino pin 7
- Connect ENABLE to Arduino pin 8
- Connect 1A, 1B, 2A, 2B to Tilt NEMA 17 motor coils
- Set microstepping jumpers according to your requirements

### Limit Switches
- Connect Pan limit switch between Arduino pin 5 and GND
- Connect Tilt limit switch between Arduino pin 9 and GND
- Internal pull-up resistors are enabled in software

### Additional Notes
- Use decoupling capacitors (100μF) across VMOT and GND on each driver
- Keep wires as short as possible to reduce interference
- Use shielded cables if possible for long wire runs
- Consider adding flyback diodes to protect against back-EMF
