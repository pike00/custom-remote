# Custom Remote

> **Work in progress.** Phase 1 firmware is complete but has not yet been flashed to hardware.

A custom handheld remote control that unifies IR devices and smart home entities in one physical device -- because the pile of remotes on my coffee table was getting out of hand, and no off-the-shelf universal remote handles Ecobee, Govee, and Shelly alongside a TV without involving a phone.

## What It Does

One remote controls everything in the living room:

- **Infrared:** Hisense TV, Vizio audio receiver
- **Smart home (via Home Assistant):** Ecobee thermostat, two Govee lamps, Govee TV backlight, Shelly switch

A small TFT screen shows live state from Home Assistant -- current and target temperature, lamp brightness, which devices are on -- so you can glance at the remote and see what the room is doing without pulling up an app.

Hold the power button, and a single press runs a scene: "Movie Time" dims the lamps, turns on the TV backlight, powers up the TV and receiver, and switches the Shelly off. All from one button, half the actions via IR and half via WiFi.

## Why It's Interesting

Most DIY smart remotes pick one path: either an IR blaster (fast, offline, but dumb) or a WiFi/MQTT pad (flexible, but depends on the network and can't beam a TV on). This project does both, on two devices, with a deliberate split of responsibilities:

- **The handheld (ESP32-C6)** owns everything latency-sensitive: button input, display rendering, IR blasting. It has no WiFi. It runs on battery.
- **The base station (ESP32-C3)** owns everything integration-heavy: Home Assistant API, macro orchestration, state aggregation. It sits on a USB cable near the router and never sleeps.

The two talk to each other over **ESP-NOW**, Espressif's peer-to-peer 2.4 GHz protocol. No router involvement, no WiFi handshake on wake, no latency between button press and IR pulse. The remote caches the last known state from the base station, so even if the base is offline, the IR blaster still works and the display still shows the last known temperature.

## Architecture

```
 ┌────────────────────┐                  ┌──────────────────────┐
 │  Remote (ESP32-C6) │                  │  Base (ESP32-C3)     │
 │  ──────────────    │                  │  ──────────────      │
 │  • TFT display     │  ◄── state ───── │  • HA integration    │   WiFi    ┌─────────┐
 │  • 9 buttons       │                  │  • Macro engine      │ ────────► │   HA    │
 │  • IR blaster      │                  │  • Metric collector  │           └─────────┘
 │  • Battery + sleep │  ── intents ───► │  • State broadcaster │
 │  • ESP-NOW only    │                  │  • ESP-NOW + WiFi    │
 └────────────────────┘                  └──────────────────────┘
          │                                         │
          └──── IR LED ────► TV, Receiver            └── HA services ──► Ecobee, Govee, Shelly
```

Each device does what it's best at. Swap in a second handheld later and the base station doesn't care.

## UI

![UI mockups of the four pages](docs/images/ui-mockups.png)

Four pages, navigated with the d-pad:

1. **Home** -- indoor/outdoor temperature, target temp, lamp brightness, device states, battery
2. **TV** -- d-pad maps to TV navigation, side buttons control receiver volume
3. **Thermostat** -- current and target temperature, mode, up/down adjusts setpoint
4. **Macros** -- cursor-selectable list of scenes, select to run

The volume buttons always control the receiver regardless of page. The power button always toggles the TV (short press) or TV + receiver (long press). Everything else is context-aware.

## Hardware

**Remote:**
- ESP32-C6 module (RISC-V, ESP-NOW, 802.15.4 radio for future Zigbee/Thread)
- 1.69"-2.0" ST7789 IPS TFT, 240×280
- 9 tactile buttons (5-way d-pad, 2 side, power, home)
- 940nm IR LED with transistor driver
- 3.7V LiPo with a charger and over-discharge protection (e.g. TP4056 + DW01)
- USB-C charging; optional pogo-pin dock after prototype validation

**Base station:**
- ESP32-C3 module
- USB-C powered, always on
- WS2812B status LED
- Headless -- no display or buttons

## Tech Stack

- **Firmware:** ESPHome (YAML + C++ lambdas), targeting ESP-IDF framework
- **Display:** Direct draw via ESPHome `display` component (not LVGL -- simpler, lower RAM)
- **Transport:** ESPHome `espnow` + `packet_transport` components
- **Integration:** Home Assistant native API via `api:` component
- **Custom PCB design:** EAGLE or KiCad (Phase 3)

## Status

Phase 1 firmware is complete but has not yet been flashed or verified on hardware. The next milestone is a battery-powered, 3D-printed handheld prototype built around the devkits/perfboard. Validate the electronics and charging path, then fit and test the enclosure before starting a custom PCB.

See [IMPLEMENTATION.md](IMPLEMENTATION.md) for the setup checklist, protocol details, flashing instructions, and prioritized roadmap.

## Links

- [Design spec](docs/superpowers/specs/2026-04-11-custom-remote-design.md)
- [Phase 1 plan](docs/superpowers/plans/2026-04-11-custom-remote-phase1.md)
- [Implementation notes](IMPLEMENTATION.md)
- [Bill of materials and build batches](bom.md#build-batches)
