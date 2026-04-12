# Custom Remote

> **Work in progress.** Phase 1 firmware is written but has not yet been flashed or tested on hardware. Expect breakage, placeholder IR codes, and entity IDs that need replacing before anything works.

A two-device remote control system for unified IR + Home Assistant control.

- **Remote (ESP32-C6)** -- handheld, battery-powered, 4-page TFT UI, 9 buttons, IR blaster. Talks to base station via ESP-NOW.
- **Base Station (ESP32-C3)** -- always-on USB-powered bridge to Home Assistant. Executes macros, subscribes to HA entities, broadcasts state back to remote.

Architecture is split-brain: the remote owns UI and local IR, the base station owns HA integration and macro orchestration. They sync bidirectionally over ESP-NOW without the remote needing WiFi.

## Controlled Devices

| Device | Path |
|--------|------|
| Hisense TV | IR (local) |
| Vizio receiver | IR (local) |
| Ecobee thermostat | WiFi via base -> HA |
| Govee lamps x2 | WiFi via base -> HA |
| Govee TV backlight | WiFi via base -> HA |
| Shelly switch | WiFi via base -> HA |

## Project Layout

```
esphome/
  remote.yaml            # Remote firmware (ESP32-C6)
  base-station.yaml      # Base station firmware (ESP32-C3)
  common/secrets.yaml    # Credentials (gitignored)
hardware/
  remote/schematic.md    # Breadboard wiring for remote
  base-station/schematic.md
docs/superpowers/
  specs/                 # Design spec
  plans/                 # Implementation plan
```

## Status

**Phase 1 (devkit prototype):** firmware complete, pending hardware testing.

Before flashing:
1. Fill in `esphome/common/secrets.yaml` with WiFi, HA API key, OTA password, ESP-NOW key
2. Replace placeholder MAC addresses in both YAML files with actual device MACs
3. Replace HA entity IDs (e.g., `climate.ecobee_thermostat`) with your real entity IDs
4. Learn actual IR codes from your existing remotes (see plan Task 5 for instructions)
5. Wire breadboards per `hardware/*/schematic.md`

Flash:

```bash
esphome run esphome/base-station.yaml
esphome run esphome/remote.yaml
```

## Phase 2

Deferred items tracked in [the Phase 1 plan](docs/superpowers/plans/2026-04-11-custom-remote-phase1.md):

- Dedicated metrics page with trend arrows
- Individual device pages for Govee/Shelly (per-device brightness, color temp)
- Charging dock hardware (pogo pins, TP4056, 3D-printed cradle)
- Battery + LiPo charge circuit on a protoboard build
- Custom PCB with ESP32-C6 module (EAGLE schematic + board layout)
- Enclosure design
