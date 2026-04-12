# Implementation Notes

Technical details, setup checklist, and roadmap for the custom remote.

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

## Before Flashing

1. Fill in `esphome/common/secrets.yaml` with WiFi, HA API key, OTA password, ESP-NOW key
2. Replace placeholder MAC addresses in both YAML files with actual device MACs
3. Replace HA entity IDs (e.g., `climate.ecobee_thermostat`) with your real entity IDs
4. Learn actual IR codes from your existing remotes (see plan Task 5 for instructions)
5. Wire breadboards per `hardware/*/schematic.md`

## Flashing

```bash
esphome run esphome/base-station.yaml
esphome run esphome/remote.yaml
```

The base station flashes OTA after the first serial flash. The remote has no WiFi, so it is always flashed via USB serial.

## ESP-NOW Protocol

**Remote -> Base (intents):**
- `macro:<name>` -- execute a named macro (`movie_time`, `lights_out`, `goodnight`, `reading`)
- `device:<id>:<action>:<value>` -- single device action (`device:ecobee:set_temp:73`)
- `battery:<pct>` -- periodic battery level report

**Base -> Remote (state broadcast, every 5s):**
- `state:<ecobee_current>:<ecobee_target>:<ecobee_mode>:<lamp1>:<lamp2>:<backlight>:<shelly>:<outdoor>`
- Colon-delimited ASCII, parsed into cached globals on the remote

Encrypted via shared ESP-NOW key in both configs.

## Hybrid Macro Execution

Macros can mix IR and WiFi actions. The remote fires local IR codes before sending the macro intent to the base station:

| Macro | Remote (IR) | Base (HA) |
|-------|-------------|-----------|
| movie_time | TV on, receiver on | Lamps 20% warm, backlight on, Shelly off |
| lights_out | TV off, receiver off | All Govee off, Shelly off |
| goodnight | TV off | Ecobee sleep, all lights off |
| reading | -- | Lamps 80% cool, backlight off |

## Power Management

- Display backlight off after 15s idle
- Deep sleep after 60s idle
- Wake on GPIO0 (d-pad up button)
- Target active battery life ~20 hours at ~50mA average draw
- Standby life weeks (~10uA deep sleep)

## Phase 2 Roadmap

- Dedicated metrics page with trend arrows (up/down/steady)
- Individual device pages for Govee lamps and Shelly (per-device brightness, color temp)
- Charging dock hardware (pogo pins, TP4056 charge circuit, 3D-printed cradle)
- LiPo battery integration on a protoboard build
- Custom PCB with ESP32-C6 module (EAGLE or KiCad schematic + board layout)
- Enclosure design (3D-printed for prototype, injection-molded for final)
- Multi-pin deep sleep wakeup via diode-OR to a single wakeup line
- Metric manipulation lambdas (unit conversion, aggregation, thresholds)

## Known Limitations

- IR codes are NEC placeholders -- must be learned from actual Hisense TV and Vizio receiver remotes
- HA entity IDs are placeholders -- replace with your own
- First state broadcast after wake takes up to 5s (display shows zeros until then)
- No second remote support yet (ESP-NOW peer list is single-peer)

## Design Documents

- [Design spec](docs/superpowers/specs/2026-04-11-custom-remote-design.md)
- [Phase 1 implementation plan](docs/superpowers/plans/2026-04-11-custom-remote-phase1.md)
