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

**Phase 1 (devkit prototype):** firmware complete; not yet flashed or verified on hardware.

**Next milestone:** a battery-powered handheld prototype in a 3D-printed enclosure. Validate the devkit build and safe charging before committing to a custom PCB.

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

## Phase 2 Roadmap: Battery-Powered Enclosed Prototype

Prioritize a usable physical remote over additional UI features. Start with the [USB-powered bench build](bom.md#build-batches) before selecting battery or enclosure parts:

1. **Bring up the hardware:** configure real HA entity IDs, MAC addresses, and IR codes; verify ESP-NOW, HA actions, buttons, and IR on the devkits.
2. **Add protected battery power:** use a protected LiPo with a suitable charger, or an unprotected LiPo with a charger that provides explicit over-discharge protection (such as TP4056 + DW01). Verify the charging/power path and battery-voltage reading.
3. **Measure power and settle wake behavior:** record active and deep-sleep current and estimate runtime from measurements. Deep sleep currently wakes on GPIO0 only; confirm the intended wake-button behavior before finalizing the layout.
4. **Design and print the enclosure:** fit the actual devkits/perfboard, display, switches, and battery. Provide a secure battery pocket, accessible charging port, and clear IR path; iterate button feel and fit.
5. **Validate daily use:** test charging, wake/sleep, all controls, IR range, and HA actions in the enclosure. Fix issues and record measured battery life before moving to a custom PCB.

Defer the metrics page, per-device pages, and charging dock until the enclosed prototype is reliable. The dock is optional once the charging path is proven.

## Later: Custom PCB

- Design the remote PCB around the validated enclosure and component placement.
- Optimize the power path and wake inputs using measured current and usability results.
- Revisit the charging dock and optional metrics/device pages after the prototype passes daily-use testing.

## Known Limitations

- IR codes are NEC placeholders -- must be learned from actual Hisense TV and Vizio receiver remotes
- HA entity IDs are placeholders -- replace with your own
- First state broadcast after wake takes up to 5s (display shows zeros until then)
- No second remote support yet (ESP-NOW peer list is single-peer)

## Design Documents

- [Design spec](docs/superpowers/specs/2026-04-11-custom-remote-design.md)
- [Phase 1 implementation plan](docs/superpowers/plans/2026-04-11-custom-remote-phase1.md)
