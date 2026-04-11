# Remote (ESP32-C6 Devkit) - Breadboard Wiring

## Pin Assignments

### Display (ST7789 1.69" TFT, SPI)
| Display Pin | C6 GPIO | Notes |
|-------------|---------|-------|
| SCL/SCK     | GPIO6   | SPI clock |
| SDA/MOSI    | GPIO7   | SPI data |
| CS           | GPIO10  | Chip select |
| DC/RS        | GPIO11  | Data/command |
| RST          | GPIO12  | Reset |
| BLK          | GPIO13  | Backlight (PWM) |
| VCC          | 3.3V    | Power |
| GND          | GND     | Ground |

### IR Blaster
| Component    | C6 GPIO | Notes |
|-------------|---------|-------|
| IR LED anode | GPIO5   | Via NPN transistor base (1k resistor) |
| NPN collector | IR LED cathode | 2N2222 or equivalent |
| NPN emitter  | GND     | |

### Buttons (active LOW with internal pullup)
| Button       | C6 GPIO | Notes |
|-------------|---------|-------|
| D-pad Up     | GPIO0   | |
| D-pad Down   | GPIO1   | |
| D-pad Left   | GPIO2   | |
| D-pad Right  | GPIO3   | |
| D-pad Center | GPIO4   | Select/confirm |
| Vol Up       | GPIO8   | Side button |
| Vol Down     | GPIO9   | Side button |
| Power/Macro  | GPIO14  | Top, long-press for macro |
| Home         | GPIO15  | Return to main screen |

### Battery Monitoring
| Component    | C6 GPIO | Notes |
|-------------|---------|-------|
| Voltage divider midpoint | GPIO18 | ADC |

> **Note:** Verify available GPIOs on your specific C6 devkit. Some pins may be reserved for USB/JTAG/flash. Adjust as needed after checking the devkit pinout diagram.
