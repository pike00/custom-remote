# Custom DIY Remote -- Design Spec

## Overview

A two-device system for unified control of IR and WiFi/HA devices from a single handheld remote:

- **Remote (ESP32-C6):** Handheld, battery-powered. Handles UI, display, button input, and IR blasting. Communicates to the base station via ESP-NOW.
- **Base Station (ESP32-C3):** Hardwired, always-on. Receives intents from the remote, proxies commands to Home Assistant, collects metrics, orchestrates macros, and pushes state back to the remote.

Architecture: **Split Brain.** Each device owns what it is best at. The remote owns the user-facing I/O and local IR. The base station owns network integration, macro logic, and metric transforms. They sync bidirectionally over ESP-NOW.

## Controlled Devices

| Device | Control Path | Actions |
|--------|-------------|---------|
| Hisense TV | IR (local from remote) | Power, input, navigation, volume |
| Vizio audio receiver | IR (local from remote) | Power, volume, input select |
| Ecobee thermostat | WiFi via base -> HA | Temp up/down, mode (heat/cool/auto), read current temp |
| Govee lamps x2 | WiFi via base -> HA | On/off, brightness, color temp |
| Govee TV backlight | WiFi via base -> HA | On/off, brightness |
| Shelly switch | WiFi via base -> HA | On/off toggle |

## Hardware -- Remote (ESP32-C6)

### MCU
- ESP32-C6 devkit for prototyping, ESP32-C6-MINI-1 or WROOM module on custom PCB for final version
- RISC-V, sufficient GPIO for all peripherals
- ESP-NOW radio only (no WiFi connection needed)

### Display
- 1.69" - 2.0" IPS TFT, ST7789 driver
- SPI interface
- 240x280 or 240x320 resolution
- Backlight with PWM dimming

### Buttons (9 GPIO)
- 5-way navigation: up, down, left, right, center/select (d-pad)
- 2x side buttons: volume up/down (double as brightness for lights context)
- 1x top button: power/macro (long-press triggers scene macros)
- 1x home button: return to main screen

### IR Blaster
- 940nm IR LED
- NPN transistor or N-channel MOSFET driver for higher current/range
- Forward-facing, single LED (sufficient for line-of-sight room use)
- ESPHome `remote_transmitter` component

### Battery
- 3.7V LiPo, 800-1200mAh
- Estimated active life: ~20 hours at ~50mA average draw
- Deep sleep standby: weeks (~10uA)

### Charge Circuit
- TP4056 with DW01 protection IC (overcharge, overdischarge, short circuit)
- USB-C input
- 500mA charge rate (~2 hours for 1000mAh cell)
- Charge status via TP4056 CHRG/STDBY pins

### Battery Monitoring
- Voltage divider on ADC pin
- Battery icon on home screen
- Low battery warning pushed to HA via base station for phone notifications

### Power Management
- Display auto-off after 15 seconds of no input (configurable)
- ESP-NOW radio sleeps between state sync intervals
- Deep sleep after 60 seconds of no input
- Wake on any button press via GPIO interrupt

### Optional Charging Dock

This is a Phase 3 option after validation of the enclosed handheld and custom board. Phase 2 charges directly over USB-C.

## Hardware -- Base Station (ESP32-C3)

- ESP32-C3 devkit for prototyping, module on custom PCB later
- USB-C powered, always on
- Headless (no display, no buttons)
- Optional WS2812B RGB LED for status (connected to HA, ESP-NOW paired, error)
- Small 3D-printed or off-the-shelf enclosure

## ESP-NOW Protocol

### Remote -> Base: Intents
```
macro:<name>                        # Execute a named macro
device:<id>:<action>                # Single device action
device:<id>:<action>:<value>        # Device action with value
request:state                       # Request full state push
```

Examples:
- `macro:movie_time`
- `device:ecobee:temp_up`
- `device:govee_lamp_1:brightness:80`

### Base -> Remote: State Updates
- Periodic broadcast every 5-10 seconds while remote is awake
- Contains current state of all controlled devices:
  - Ecobee: current temp, target temp, mode
  - Govee lamps: on/off, brightness, color temp
  - Govee backlight: on/off, brightness
  - Shelly: on/off
  - Additional HA sensors (outdoor temp, humidity, power usage, etc.)
- Intent acknowledgment message (success/failure) after receiving an intent

### Protocol Details
- ESP-NOW max payload: ~250 bytes
- Message format: packed binary struct with message type header byte, device ID byte, action byte, and optional value field. Binary keeps payloads small and parsing fast on constrained MCUs.
- Encryption: shared key configured in both ESPHome device configs
- Remote caches last-known state for display when base is unreachable
- IR commands fire immediately on the remote with no round-trip

## Macros

Macros are defined in the base station's ESPHome YAML config. The remote sends the macro name; the base orchestrates execution.

### Hybrid Execution
Macros can contain both IR and WiFi actions. The base station pushes macro definitions (including IR code sequences) to the remote during state sync. When the remote triggers a macro:
1. The remote looks up the macro's IR action list from its local cache and fires them immediately
2. The remote sends the macro intent to the base station
3. The base station executes the WiFi/HA actions

### Defined Macros

| Macro | IR Actions (remote) | WiFi Actions (base -> HA) |
|-------|---------------------|---------------------------|
| `movie_time` | TV on, receiver on, input HDMI1 | Govee lamps 20% warm, backlight on, Shelly off |
| `lights_out` | TV off, receiver off | All Govee off, Shelly off |
| `goodnight` | TV off | Ecobee sleep mode, all lights off |
| `reading` | TV off | Govee lamps 80% cool white, backlight off |

### Adding Macros
Edit the base station's ESPHome YAML and OTA flash. The base pushes available macro names to the remote during state sync, so the remote's macro page updates automatically without a remote firmware update.

## Metrics & Display

### Metric Collection (Base Station)
- Subscribes to HA entities via ESPHome `homeassistant` sensor platform
- Receives real-time state updates for all monitored entities

### Metric Manipulation (Base Station)
- **Unit conversion:** C to F, watts to kWh, etc. via ESPHome lambdas
- **Aggregation:** Combine multiple sensors into single values (e.g., average room temp)
- **Thresholds:** Flag values crossing boundaries (e.g., temp > 78 triggers warning icon)
- **Override injection:** Remote can send manual setpoint overrides that base applies to HA

### Display UI (Remote)
Rendered using ESPHome's `display` component with direct draw calls (not LVGL). Sufficient for this UI complexity, simpler firmware, lower memory usage.

**Pages (navigate with d-pad left/right):**

1. **Home screen:** Summary -- 2-3 key metrics (indoor temp, outdoor temp, time) + active device icons + battery indicator
2. **Device pages:** Per-device controls. TV: d-pad maps to navigation. Thermostat: up/down adjusts target temp, shows current/target/mode. Lights: up/down adjusts brightness.
3. **Macro page:** List of available macros, center button to launch
4. **Metrics page:** Scrollable dashboard of all collected metrics with values and trend arrows (up/down/steady)

## Development Phases

### Phase 1: Devkit Prototype
- Both ESP32 devkits on breadboards
- Validate ESP-NOW communication
- IR blaster on breadboard with transistor driver
- TFT display wired to C6 devkit
- Buttons on breadboard
- Base station ESPHome config with HA integration
- Core macro execution

### Phase 2: Battery-Powered Enclosed Prototype

Build and validate a physical handheld around the existing devkits/perfboard before designing a custom PCB:
1. Bring up hardware and verify the real HA entities, ESP-NOW link, buttons, and learned IR codes.
2. Add a protected LiPo charging/power path; verify the battery monitor and measure active and deep-sleep current.
3. Confirm wake-button behavior. The current firmware configures only GPIO0 as a deep-sleep wake pin.
4. Design and print an enclosure around the assembled components, with a secure battery pocket, accessible charging port, and clear IR path.
5. Test charging, wake/sleep, button feel, IR range, and HA actions in the enclosure; use measured runtime to guide power optimization.

The prototype must pass daily-use testing before the custom PCB. Defer the pogo-pin dock, metrics page, and individual device pages until the core handheld is reliable.

### Phase 3: Custom PCB
- Design the remote PCB around the validated component layout and enclosure
- Integrate a protected charging/power path and the required wake inputs
- Manufacture and assemble the PCB; retest charging, sleep current, and daily-use behavior
- Refine the enclosure and add the optional charging dock after the board is validated

## Bill of Materials (Estimated -- Devkit Phase)

The estimate below excludes dock parts and is not a batch-by-batch shopping list; see the [build batches](../../../bom.md#build-batches) and separate [optional dock estimate](../../../bom.md#optional-charging-dock).

| Component | Qty | Est. Cost |
|-----------|-----|-----------|
| ESP32-C6 devkit | 1 | (on hand) |
| ESP32-C3 devkit | 1 | (on hand) |
| 1.69"-2.0" ST7789 TFT | 1 | $4-6 |
| 940nm IR LED | 1 | $0.20 |
| NPN transistor (2N2222 or similar) | 1 | $0.10 |
| Tactile buttons (6mm) | 9 | $1 |
| 3.7V LiPo 1000mAh | 1 | $5-8 |
| TP4056 USB-C charge board with DW01 protection | 1 | $1-2 |
| Resistors, caps, misc | - | $1-2 |
| **Total** | | **~$12-19** |
