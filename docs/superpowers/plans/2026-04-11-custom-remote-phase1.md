# Custom DIY Remote - Phase 1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a working devkit prototype of the split-brain remote system -- ESP32-C6 handheld remote with IR blaster, display, and buttons communicating over ESP-NOW to an ESP32-C3 base station that proxies commands to Home Assistant.

**Architecture:** Two ESP32 devices communicating via ESP-NOW. The remote (C6) handles UI rendering, button input, IR blasting, and sends intents to the base station (C3). The base station connects to Home Assistant via WiFi, executes macros, collects metrics, and pushes state back to the remote. ESPHome firmware on both devices.

**Tech Stack:** ESPHome (YAML + lambdas), ESP-NOW (`espnow` + `packet_transport` components), ST7789V display, `remote_transmitter` for IR, Home Assistant API

---

## File Structure

```
custom-remote/
  esphome/
    remote.yaml            # Remote (C6) ESPHome config -- display, buttons, IR, ESP-NOW
    base-station.yaml      # Base station (C3) ESPHome config -- WiFi, HA API, ESP-NOW
    common/
      secrets.yaml         # WiFi password, HA API key, ESP-NOW encryption key
  hardware/
    remote/
      schematic.md         # Devkit wiring guide for remote (breadboard)
    base-station/
      schematic.md         # Devkit wiring guide for base station (breadboard)
  docs/
    superpowers/
      specs/               # (already exists)
      plans/               # (this file)
```

**Responsibility breakdown:**
- `remote.yaml`: All remote-side firmware -- display rendering, button GPIO config, IR transmitter, ESP-NOW send/receive, deep sleep, battery ADC
- `base-station.yaml`: All base-side firmware -- WiFi, HA entity subscriptions, macro definitions, ESP-NOW send/receive, metric transforms, status LED
- `secrets.yaml`: Shared secrets referenced by both configs
- `hardware/*.md`: Pin assignments and breadboard wiring instructions for each devkit

---

### Task 1: Project Setup

**Files:**
- Create: `esphome/common/secrets.yaml`
- Create: `hardware/remote/schematic.md`
- Create: `hardware/base-station/schematic.md`
- Create: `.gitignore`

- [ ] **Step 1: Initialize git repo**

```bash
cd ~/custom-remote
git init
```

- [ ] **Step 2: Create .gitignore**

```
# ESPHome build artifacts
esphome/.esphome/
esphome/**/.pioenvs/
esphome/**/.piolibdeps/

# Secrets (tracked separately or encrypted)
esphome/common/secrets.yaml

# Visual companion artifacts
.superpowers/
```

- [ ] **Step 3: Create secrets template**

Create `esphome/common/secrets.yaml`:

```yaml
wifi_ssid: "YOUR_WIFI_SSID"
wifi_password: "YOUR_WIFI_PASSWORD"
ha_api_key: "YOUR_HA_API_ENCRYPTION_KEY"
ota_password: "YOUR_OTA_PASSWORD"
espnow_encryption_key: "MySecretKey12345"
```

> **Note:** Replace placeholder values with your actual credentials. This file is gitignored.

- [ ] **Step 4: Create remote wiring guide**

Create `hardware/remote/schematic.md`:

```markdown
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
| Voltage divider midpoint | GPIO4 | ADC -- shares with center button via resistor network, or use GPIO18 if available |

> **Note:** Verify available GPIOs on your specific C6 devkit. Some pins may be reserved for USB/JTAG/flash. Adjust as needed after checking the devkit pinout diagram.
```

- [ ] **Step 5: Create base station wiring guide**

Create `hardware/base-station/schematic.md`:

```markdown
# Base Station (ESP32-C3 Devkit) - Breadboard Wiring

## Pin Assignments

### Status LED (WS2812B, optional)
| LED Pin      | C3 GPIO | Notes |
|-------------|---------|-------|
| DIN          | GPIO8   | Data in |
| VCC          | 5V      | From USB |
| GND          | GND     | |

No other external components needed. The C3 devkit runs headless -- powered by USB-C, communicates over WiFi and ESP-NOW.
```

- [ ] **Step 6: Commit**

```bash
git add .gitignore hardware/ esphome/common/
git commit -m "feat: project setup with wiring guides and secrets template"
```

---

### Task 2: Base Station - Minimal ESPHome Config with WiFi

**Files:**
- Create: `esphome/base-station.yaml`

- [ ] **Step 1: Create base station config with WiFi and HA API**

Create `esphome/base-station.yaml`:

```yaml
esphome:
  name: remote-base-station
  friendly_name: "Remote Base Station"

esp32:
  board: esp32-c3-devkitm-1
  framework:
    type: esp-idf

wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
  ap:
    ssid: "Remote-Base-Fallback"
    password: !secret ota_password

logger:
  level: DEBUG

api:
  encryption:
    key: !secret ha_api_key

ota:
  - platform: esphome
    password: !secret ota_password

# Status LED
light:
  - platform: esp32_rmt_led_strip
    id: status_led
    pin: GPIO8
    num_leds: 1
    rmt_channel: 0
    chipset: WS2812
    rgb_order: GRB
    name: "Base Station Status"
```

- [ ] **Step 2: Verify config compiles**

```bash
cd ~/custom-remote/esphome
esphome compile base-station.yaml
```

Expected: Compilation succeeds with no errors. Do not flash yet.

- [ ] **Step 3: Flash to C3 devkit and verify**

```bash
esphome run base-station.yaml
```

Expected: Device boots, connects to WiFi, shows up in ESPHome dashboard. Serial log shows `[wifi:...] Connected to 'YOUR_SSID'`.

- [ ] **Step 4: Verify HA integration**

In Home Assistant, go to Settings > Devices & Services > ESPHome. The base station should auto-discover or be added manually via its IP. Confirm the status LED entity appears.

- [ ] **Step 5: Commit**

```bash
git add esphome/base-station.yaml
git commit -m "feat: base station ESPHome config with WiFi and HA API"
```

---

### Task 3: Remote - Minimal ESPHome Config (No WiFi)

**Files:**
- Create: `esphome/remote.yaml`

- [ ] **Step 1: Create remote config without WiFi**

Create `esphome/remote.yaml`:

```yaml
esphome:
  name: custom-remote
  friendly_name: "Custom Remote"

esp32:
  board: esp32-c6-devkitc-1
  framework:
    type: esp-idf

# No wifi component -- this device uses ESP-NOW only

logger:
  level: DEBUG

ota:
  - platform: esphome
    password: !secret ota_password
```

- [ ] **Step 2: Verify config compiles**

```bash
esphome compile remote.yaml
```

Expected: Compilation succeeds. Note: without WiFi, OTA will only work over serial until we add ESP-NOW OTA support (future phase).

- [ ] **Step 3: Flash to C6 devkit via serial**

```bash
esphome run remote.yaml
```

Expected: Device boots successfully. Serial log shows ESPHome banner and `[app:...] Running...`.

- [ ] **Step 4: Commit**

```bash
git add esphome/remote.yaml
git commit -m "feat: remote ESPHome config (no WiFi, serial flash only)"
```

---

### Task 4: ESP-NOW Communication

**Files:**
- Modify: `esphome/base-station.yaml`
- Modify: `esphome/remote.yaml`

This task establishes bidirectional ESP-NOW between the two devices. We use the `espnow` component with `packet_transport` for structured data exchange.

- [ ] **Step 1: Get MAC addresses of both devices**

Flash both devices and check serial logs for their MAC addresses. Look for a line like:
```
[espnow:...] MAC Address: AA:BB:CC:DD:EE:FF
```

Alternatively, the MAC is printed during boot. Note both down -- you'll need them for peer configuration.

- [ ] **Step 2: Add ESP-NOW to base station**

Add to `esphome/base-station.yaml`, after the `ota:` section:

```yaml
espnow:
  peers:
    - "REMOTE_MAC_ADDRESS_HERE"

# ESP-NOW receive handler -- log incoming intents
# We'll expand this with actual macro/device handlers in later tasks
script:
  - id: handle_intent
    parameters:
      intent: string
    then:
      - logger.log:
          format: "Received intent: %s"
          args: ['intent.c_str()']
      - light.turn_on:
          id: status_led
          red: 0%
          green: 100%
          blue: 0%
          brightness: 50%
      - delay: 500ms
      - light.turn_off: status_led
```

- [ ] **Step 3: Add ESP-NOW to remote**

Add to `esphome/remote.yaml`, after the `ota:` section:

```yaml
espnow:
  peers:
    - "BASE_STATION_MAC_ADDRESS_HERE"
```

- [ ] **Step 4: Add test broadcast from remote**

Add to `esphome/remote.yaml`:

```yaml
# Temporary test: broadcast a message every 10 seconds
interval:
  - interval: 10s
    then:
      - espnow.broadcast:
          data: "ping:test"
      - logger.log: "Sent ESP-NOW ping"
```

- [ ] **Step 5: Flash both devices and verify ESP-NOW**

Flash base station first, then remote:

```bash
esphome run base-station.yaml
# In another terminal:
esphome run remote.yaml
```

Expected: Remote serial log shows `Sent ESP-NOW ping` every 10s. Base station serial log shows `Received intent: ping:test` and status LED blinks green.

- [ ] **Step 6: Remove test interval from remote**

Remove the `interval:` block from `esphome/remote.yaml` -- it was only for testing ESP-NOW connectivity.

- [ ] **Step 7: Commit**

```bash
git add esphome/base-station.yaml esphome/remote.yaml
git commit -m "feat: ESP-NOW bidirectional communication between remote and base"
```

---

### Task 5: IR Blaster on Remote

**Files:**
- Modify: `esphome/remote.yaml`

- [ ] **Step 1: Add remote_transmitter to remote config**

Add to `esphome/remote.yaml`:

```yaml
remote_transmitter:
  pin: GPIO5
  carrier_duty_percent: 50%
```

- [ ] **Step 2: Add test IR actions**

We need the actual IR codes for the Hisense TV and Vizio receiver. The easiest way is to learn them from an existing remote using an IR receiver, or use known protocol codes. For now, add Hisense NEC codes (most Hisense TVs use NEC protocol):

Add to `esphome/remote.yaml`:

```yaml
button:
  - platform: template
    name: "TV Power"
    id: btn_tv_power
    on_press:
      - remote_transmitter.transmit_nec:
          address: 0x04FB
          command: 0x40BF
      - logger.log: "IR: TV Power sent"

  - platform: template
    name: "TV Volume Up"
    id: btn_tv_vol_up
    on_press:
      - remote_transmitter.transmit_nec:
          address: 0x04FB
          command: 0x02FD
      - logger.log: "IR: TV Vol Up sent"

  - platform: template
    name: "TV Volume Down"
    id: btn_tv_vol_down
    on_press:
      - remote_transmitter.transmit_nec:
          address: 0x04FB
          command: 0x827D
      - logger.log: "IR: TV Vol Down sent"

  - platform: template
    name: "Receiver Power"
    id: btn_receiver_power
    on_press:
      - remote_transmitter.transmit_nec:
          address: 0x20DF
          command: 0x10EF
      - logger.log: "IR: Receiver Power sent"
```

> **Important:** These NEC codes are common Hisense/Vizio defaults but may not match your specific models. You'll need to verify and update them. To learn codes from your existing remotes, add a `remote_receiver` temporarily to capture the raw codes.

- [ ] **Step 3: Flash remote and test IR**

```bash
esphome run remote.yaml
```

Point the remote's IR LED at the TV. Use the ESPHome dashboard or HA to trigger the "TV Power" button entity. The TV should respond.

If codes are wrong, add a temporary `remote_receiver` to learn the correct codes:

```yaml
# Temporary -- add to learn codes from existing remote
remote_receiver:
  pin:
    number: GPIO18  # Use a free GPIO, wire an IR receiver (e.g., TSOP38238) to it
    inverted: true
  dump: all
```

Point your existing Hisense/Vizio remotes at the IR receiver and press buttons. The serial log will show the protocol, address, and command for each button press. Update the `remote_transmitter` actions with the correct codes.

- [ ] **Step 4: Commit**

```bash
git add esphome/remote.yaml
git commit -m "feat: IR blaster with Hisense TV and Vizio receiver codes"
```

---

### Task 6: Display on Remote

**Files:**
- Modify: `esphome/remote.yaml`

- [ ] **Step 1: Add SPI bus and ST7789V display**

Add to `esphome/remote.yaml`:

```yaml
spi:
  clk_pin: GPIO6
  mosi_pin: GPIO7

font:
  - file: "gfonts://Roboto"
    id: font_large
    size: 24
  - file: "gfonts://Roboto"
    id: font_medium
    size: 16
  - file: "gfonts://Roboto"
    id: font_small
    size: 12

color:
  - id: color_white
    white: 100%
  - id: color_green
    green: 100%
  - id: color_red
    red: 100%
  - id: color_blue
    blue: 100%
  - id: color_gray
    white: 50%
  - id: color_bg
    red: 5%
    green: 5%
    blue: 10%

display:
  - platform: st7789v
    id: tft_display
    model: Custom
    height: 280
    width: 240
    offset_height: 20
    offset_width: 0
    cs_pin: GPIO10
    dc_pin: GPIO11
    reset_pin: GPIO12
    backlight_pin:
      number: GPIO13
    eightbitcolor: false
    update_interval: 1s
    lambda: |-
      // Home screen placeholder
      it.fill(id(color_bg));
      it.print(120, 20, id(font_large), id(color_white), TextAlign::TOP_CENTER, "Remote");
      it.print(120, 60, id(font_medium), id(color_green), TextAlign::TOP_CENTER, "Connected");
      it.print(120, 140, id(font_medium), id(color_white), TextAlign::TOP_CENTER, "Ready");
```

> **Note:** The `model: Custom` with explicit height/width/offset works for generic ST7789 modules. If your specific display module has different dimensions (e.g., 240x320, 240x240), adjust `height`, `width`, and offsets accordingly.

- [ ] **Step 2: Flash and verify display**

```bash
esphome run remote.yaml
```

Expected: Display shows "Remote" in large text, "Connected" in green, and "Ready" centered. If the display is blank or garbled, check SPI wiring and try adjusting `offset_height`/`offset_width`.

- [ ] **Step 3: Commit**

```bash
git add esphome/remote.yaml
git commit -m "feat: ST7789 TFT display with placeholder home screen"
```

---

### Task 7: Button Input on Remote

**Files:**
- Modify: `esphome/remote.yaml`

- [ ] **Step 1: Add GPIO binary sensors for all buttons**

Add to `esphome/remote.yaml`:

```yaml
binary_sensor:
  - platform: gpio
    id: btn_up
    pin:
      number: GPIO0
      mode: INPUT_PULLUP
      inverted: true
    filters:
      - delayed_on: 30ms
    on_press:
      - logger.log: "Button: UP"

  - platform: gpio
    id: btn_down
    pin:
      number: GPIO1
      mode: INPUT_PULLUP
      inverted: true
    filters:
      - delayed_on: 30ms
    on_press:
      - logger.log: "Button: DOWN"

  - platform: gpio
    id: btn_left
    pin:
      number: GPIO2
      mode: INPUT_PULLUP
      inverted: true
    filters:
      - delayed_on: 30ms
    on_press:
      - logger.log: "Button: LEFT"

  - platform: gpio
    id: btn_right
    pin:
      number: GPIO3
      mode: INPUT_PULLUP
      inverted: true
    filters:
      - delayed_on: 30ms
    on_press:
      - logger.log: "Button: RIGHT"

  - platform: gpio
    id: btn_select
    pin:
      number: GPIO4
      mode: INPUT_PULLUP
      inverted: true
    filters:
      - delayed_on: 30ms
    on_press:
      - logger.log: "Button: SELECT"

  - platform: gpio
    id: btn_vol_up
    pin:
      number: GPIO8
      mode: INPUT_PULLUP
      inverted: true
    filters:
      - delayed_on: 30ms
    on_press:
      - logger.log: "Button: VOL_UP"

  - platform: gpio
    id: btn_vol_down
    pin:
      number: GPIO9
      mode: INPUT_PULLUP
      inverted: true
    filters:
      - delayed_on: 30ms
    on_press:
      - logger.log: "Button: VOL_DOWN"

  - platform: gpio
    id: btn_power
    pin:
      number: GPIO14
      mode: INPUT_PULLUP
      inverted: true
    filters:
      - delayed_on: 30ms
    on_press:
      - logger.log: "Button: POWER (short press)"
    on_click:
      min_length: 1000ms
      max_length: 5000ms
      then:
        - logger.log: "Button: POWER (long press -- macro trigger)"

  - platform: gpio
    id: btn_home
    pin:
      number: GPIO15
      mode: INPUT_PULLUP
      inverted: true
    filters:
      - delayed_on: 30ms
    on_press:
      - logger.log: "Button: HOME"
```

- [ ] **Step 2: Flash and verify buttons**

```bash
esphome run remote.yaml
```

Press each button on the breadboard and verify the serial log shows the correct button name. Test the power button long-press (hold > 1 second).

Expected: Each button logs its name. Power button logs "short press" on tap, "long press -- macro trigger" when held.

- [ ] **Step 3: Commit**

```bash
git add esphome/remote.yaml
git commit -m "feat: 9 button inputs with debounce and power long-press"
```

---

### Task 8: UI Page Navigation

**Files:**
- Modify: `esphome/remote.yaml`

- [ ] **Step 1: Add page state global and navigation logic**

Add to `esphome/remote.yaml` (before the `display:` section):

```yaml
globals:
  - id: current_page
    type: int
    initial_value: "0"
  - id: page_count
    type: int
    initial_value: "4"
  # Cached state from base station (populated via ESP-NOW later)
  - id: ecobee_current_temp
    type: float
    initial_value: "0.0"
  - id: ecobee_target_temp
    type: float
    initial_value: "72.0"
  - id: ecobee_mode
    type: std::string
    initial_value: '"auto"'
  - id: govee_lamp1_brightness
    type: int
    initial_value: "0"
  - id: govee_lamp2_brightness
    type: int
    initial_value: "0"
  - id: govee_backlight_on
    type: bool
    initial_value: "false"
  - id: shelly_on
    type: bool
    initial_value: "false"
  - id: outdoor_temp
    type: float
    initial_value: "0.0"
```

- [ ] **Step 2: Update button handlers for navigation**

Replace the `on_press` actions for LEFT, RIGHT, and HOME buttons:

```yaml
  # btn_left on_press:
    on_press:
      - lambda: |-
          id(current_page) = (id(current_page) - 1 + id(page_count)) % id(page_count);
      - component.update: tft_display
      - logger.log:
          format: "Page: %d"
          args: ['id(current_page)']

  # btn_right on_press:
    on_press:
      - lambda: |-
          id(current_page) = (id(current_page) + 1) % id(page_count);
      - component.update: tft_display
      - logger.log:
          format: "Page: %d"
          args: ['id(current_page)']

  # btn_home on_press:
    on_press:
      - lambda: |-
          id(current_page) = 0;
      - component.update: tft_display
      - logger.log: "Page: HOME"
```

- [ ] **Step 3: Replace display lambda with multi-page rendering**

Replace the `lambda:` in the `display:` section:

```yaml
    lambda: |-
      it.fill(id(color_bg));

      // Page indicator dots at bottom
      for (int i = 0; i < id(page_count); i++) {
        auto dot_color = (i == id(current_page)) ? id(color_white) : id(color_gray);
        it.filled_circle(100 + i * 14, 268, 3, dot_color);
      }

      switch (id(current_page)) {
        case 0: {
          // HOME SCREEN
          it.print(120, 10, id(font_large), id(color_white), TextAlign::TOP_CENTER, "Home");

          // Indoor temp
          it.printf(120, 50, id(font_medium), id(color_green), TextAlign::TOP_CENTER,
                    "Indoor: %.1f°F", id(ecobee_current_temp));

          // Outdoor temp
          it.printf(120, 75, id(font_medium), id(color_blue), TextAlign::TOP_CENTER,
                    "Outdoor: %.1f°F", id(outdoor_temp));

          // Target temp
          it.printf(120, 100, id(font_small), id(color_gray), TextAlign::TOP_CENTER,
                    "Target: %.0f°F  Mode: %s", id(ecobee_target_temp), id(ecobee_mode).c_str());

          // Device status row
          it.printf(30, 140, id(font_small), id(color_white), TextAlign::TOP_LEFT,
                    "Lamp1: %d%%", id(govee_lamp1_brightness));
          it.printf(130, 140, id(font_small), id(color_white), TextAlign::TOP_LEFT,
                    "Lamp2: %d%%", id(govee_lamp2_brightness));
          it.printf(30, 160, id(font_small), id(color_white), TextAlign::TOP_LEFT,
                    "BkLt: %s", id(govee_backlight_on) ? "ON" : "OFF");
          it.printf(130, 160, id(font_small), id(color_white), TextAlign::TOP_LEFT,
                    "Shelly: %s", id(shelly_on) ? "ON" : "OFF");
          break;
        }

        case 1: {
          // TV / RECEIVER CONTROLS
          it.print(120, 10, id(font_large), id(color_white), TextAlign::TOP_CENTER, "TV");
          it.print(120, 50, id(font_small), id(color_gray), TextAlign::TOP_CENTER,
                   "D-pad: navigate");
          it.print(120, 70, id(font_small), id(color_gray), TextAlign::TOP_CENTER,
                   "Select: OK");
          it.print(120, 90, id(font_small), id(color_gray), TextAlign::TOP_CENTER,
                   "Side btns: volume");
          it.print(120, 120, id(font_small), id(color_gray), TextAlign::TOP_CENTER,
                   "Power: TV power");
          break;
        }

        case 2: {
          // THERMOSTAT
          it.print(120, 10, id(font_large), id(color_white), TextAlign::TOP_CENTER, "Thermo");
          it.printf(120, 60, id(font_large), id(color_green), TextAlign::TOP_CENTER,
                    "%.1f°F", id(ecobee_current_temp));
          it.print(120, 95, id(font_small), id(color_gray), TextAlign::TOP_CENTER, "current");
          it.printf(120, 130, id(font_large), id(color_blue), TextAlign::TOP_CENTER,
                    "%.0f°F", id(ecobee_target_temp));
          it.print(120, 165, id(font_small), id(color_gray), TextAlign::TOP_CENTER,
                   "target (up/down to adjust)");
          it.printf(120, 200, id(font_medium), id(color_white), TextAlign::TOP_CENTER,
                    "Mode: %s", id(ecobee_mode).c_str());
          break;
        }

        case 3: {
          // MACROS
          it.print(120, 10, id(font_large), id(color_white), TextAlign::TOP_CENTER, "Macros");
          it.print(120, 60, id(font_medium), id(color_white), TextAlign::TOP_CENTER,
                   "> Movie Time");
          it.print(120, 90, id(font_medium), id(color_gray), TextAlign::TOP_CENTER,
                   "  Lights Out");
          it.print(120, 120, id(font_medium), id(color_gray), TextAlign::TOP_CENTER,
                   "  Goodnight");
          it.print(120, 150, id(font_medium), id(color_gray), TextAlign::TOP_CENTER,
                   "  Reading");
          it.print(120, 200, id(font_small), id(color_gray), TextAlign::TOP_CENTER,
                   "Up/Down to select, OK to run");
          break;
        }
      }
```

- [ ] **Step 4: Flash and verify page navigation**

```bash
esphome run remote.yaml
```

Press LEFT/RIGHT buttons to cycle through pages: Home -> TV -> Thermostat -> Macros -> (wraps to Home). Press HOME to jump back to page 0. Verify page indicator dots update.

- [ ] **Step 5: Commit**

```bash
git add esphome/remote.yaml
git commit -m "feat: 4-page UI with home, TV, thermostat, macros"
```

---

### Task 9: Wire Buttons to Actions

**Files:**
- Modify: `esphome/remote.yaml`

This task connects button presses to actual IR commands and ESP-NOW intents based on the current page.

- [ ] **Step 1: Add page-aware button dispatch**

Update the button `on_press` handlers. Replace the existing `on_press` for UP, DOWN, SELECT, VOL_UP, VOL_DOWN, and POWER buttons:

```yaml
  # btn_up on_press:
    on_press:
      - lambda: |-
          switch (id(current_page)) {
            case 1:  // TV -- send IR up
              id(btn_tv_nav_up).press();
              break;
            case 2:  // Thermostat -- temp up
              id(ecobee_target_temp) += 1;
              break;
            case 3:  // Macros -- selection up (future: cursor state)
              break;
          }
      - component.update: tft_display

  # btn_down on_press:
    on_press:
      - lambda: |-
          switch (id(current_page)) {
            case 1:  // TV -- send IR down
              id(btn_tv_nav_down).press();
              break;
            case 2:  // Thermostat -- temp down
              id(ecobee_target_temp) -= 1;
              break;
            case 3:  // Macros -- selection down
              break;
          }
      - component.update: tft_display

  # btn_select on_press:
    on_press:
      - lambda: |-
          switch (id(current_page)) {
            case 1:  // TV -- send IR OK/select
              id(btn_tv_ok).press();
              break;
            case 2:  // Thermostat -- send target temp to base
              break;
            case 3:  // Macros -- execute selected macro
              break;
          }
      - component.update: tft_display

  # btn_vol_up on_press:
    on_press:
      - lambda: |-
          // Volume up always goes to receiver (IR), regardless of page
          id(btn_receiver_vol_up).press();

  # btn_vol_down on_press:
    on_press:
      - lambda: |-
          // Volume down always goes to receiver (IR), regardless of page
          id(btn_receiver_vol_down).press();

  # btn_power on_press (short):
    on_press:
      - lambda: |-
          switch (id(current_page)) {
            case 1:  // TV page -- toggle TV power
              id(btn_tv_power).press();
              break;
            default:  // Other pages -- toggle TV power too (most common action)
              id(btn_tv_power).press();
              break;
          }
```

- [ ] **Step 2: Add missing IR button templates**

Add additional IR button templates for TV navigation and receiver volume:

```yaml
  - platform: template
    id: btn_tv_nav_up
    on_press:
      - remote_transmitter.transmit_nec:
          address: 0x04FB
          command: 0xA05F

  - platform: template
    id: btn_tv_nav_down
    on_press:
      - remote_transmitter.transmit_nec:
          address: 0x04FB
          command: 0x00FF

  - platform: template
    id: btn_tv_ok
    on_press:
      - remote_transmitter.transmit_nec:
          address: 0x04FB
          command: 0x20DF

  - platform: template
    id: btn_receiver_vol_up
    on_press:
      - remote_transmitter.transmit_nec:
          address: 0x20DF
          command: 0x40BF

  - platform: template
    id: btn_receiver_vol_down
    on_press:
      - remote_transmitter.transmit_nec:
          address: 0x20DF
          command: 0xC03F
```

> **Note:** All NEC codes above are placeholders. Use `remote_receiver` (Task 5 Step 3) to learn correct codes from your existing remotes.

- [ ] **Step 3: Flash and verify page-aware buttons**

```bash
esphome run remote.yaml
```

Test:
- On TV page: d-pad sends IR nav codes, vol buttons control receiver
- On Thermostat page: up/down adjusts target temp on display
- Home/Power: TV power toggle from any page
- Volume buttons work from any page

- [ ] **Step 4: Commit**

```bash
git add esphome/remote.yaml
git commit -m "feat: page-aware button dispatch with IR commands"
```

---

### Task 10: Base Station HA Entity Subscriptions

**Files:**
- Modify: `esphome/base-station.yaml`

- [ ] **Step 1: Add HA sensor subscriptions**

Add to `esphome/base-station.yaml`:

```yaml
sensor:
  - platform: homeassistant
    id: ha_ecobee_current_temp
    entity_id: climate.ecobee_thermostat
    attribute: current_temperature
    on_value:
      - logger.log:
          format: "Ecobee current temp: %.1f"
          args: ['x']

  - platform: homeassistant
    id: ha_ecobee_target_temp
    entity_id: climate.ecobee_thermostat
    attribute: temperature
    on_value:
      - logger.log:
          format: "Ecobee target temp: %.1f"
          args: ['x']

  - platform: homeassistant
    id: ha_outdoor_temp
    entity_id: weather.home
    attribute: temperature
    on_value:
      - logger.log:
          format: "Outdoor temp: %.1f"
          args: ['x']

  - platform: homeassistant
    id: ha_govee_lamp1_brightness
    entity_id: light.govee_lamp_1
    attribute: brightness
    on_value:
      - logger.log:
          format: "Govee lamp 1 brightness: %.0f"
          args: ['x']

  - platform: homeassistant
    id: ha_govee_lamp2_brightness
    entity_id: light.govee_lamp_2
    attribute: brightness
    on_value:
      - logger.log:
          format: "Govee lamp 2 brightness: %.0f"
          args: ['x']

text_sensor:
  - platform: homeassistant
    id: ha_ecobee_mode
    entity_id: climate.ecobee_thermostat
    attribute: hvac_action
    on_value:
      - logger.log:
          format: "Ecobee mode: %s"
          args: ['x.c_str()']

  - platform: homeassistant
    id: ha_shelly_state
    entity_id: switch.shelly_switch
    on_value:
      - logger.log:
          format: "Shelly state: %s"
          args: ['x.c_str()']

  - platform: homeassistant
    id: ha_govee_backlight_state
    entity_id: light.govee_tv_backlight
    on_value:
      - logger.log:
          format: "Govee backlight: %s"
          args: ['x.c_str()']
```

> **Important:** Replace `climate.ecobee_thermostat`, `light.govee_lamp_1`, `switch.shelly_switch`, etc. with your actual HA entity IDs. Check Home Assistant > Developer Tools > States to find the correct entity IDs.

- [ ] **Step 2: Flash and verify HA entity tracking**

```bash
esphome run base-station.yaml
```

Expected: Serial log shows current values for all subscribed entities. Change a value in HA (e.g., toggle Shelly switch) and verify the base station logs the change.

- [ ] **Step 3: Commit**

```bash
git add esphome/base-station.yaml
git commit -m "feat: base station subscribes to HA entities (Ecobee, Govee, Shelly)"
```

---

### Task 11: State Broadcast from Base to Remote

**Files:**
- Modify: `esphome/base-station.yaml`
- Modify: `esphome/remote.yaml`

This task implements the periodic state push from base station to remote over ESP-NOW, and the remote parsing + caching that state.

- [ ] **Step 1: Add state broadcast interval to base station**

Add to `esphome/base-station.yaml`:

```yaml
interval:
  - interval: 5s
    then:
      - lambda: |-
          // Pack state into a broadcast message
          // Format: "state:<ecobee_curr>:<ecobee_target>:<ecobee_mode>:<lamp1_brt>:<lamp2_brt>:<backlight>:<shelly>:<outdoor>"
          char buf[200];
          float ecobee_curr = id(ha_ecobee_current_temp).state;
          float ecobee_tgt = id(ha_ecobee_target_temp).state;
          std::string mode = id(ha_ecobee_mode).state;
          float lamp1 = id(ha_govee_lamp1_brightness).state;
          float lamp2 = id(ha_govee_lamp2_brightness).state;
          std::string backlight = id(ha_govee_backlight_state).state;
          std::string shelly = id(ha_shelly_state).state;
          float outdoor = id(ha_outdoor_temp).state;

          snprintf(buf, sizeof(buf), "state:%.1f:%.0f:%s:%.0f:%.0f:%s:%s:%.1f",
                   ecobee_curr, ecobee_tgt, mode.c_str(),
                   lamp1, lamp2,
                   backlight.c_str(), shelly.c_str(),
                   outdoor);

          // Convert to vector for ESP-NOW
          std::vector<uint8_t> data(buf, buf + strlen(buf));
      - espnow.broadcast:
          data: !lambda |-
            char buf[200];
            snprintf(buf, sizeof(buf), "state:%.1f:%.0f:%s:%.0f:%.0f:%s:%s:%.1f",
                     id(ha_ecobee_current_temp).state,
                     id(ha_ecobee_target_temp).state,
                     id(ha_ecobee_mode).state.c_str(),
                     id(ha_govee_lamp1_brightness).state,
                     id(ha_govee_lamp2_brightness).state,
                     id(ha_govee_backlight_state).state.c_str(),
                     id(ha_shelly_state).state.c_str(),
                     id(ha_outdoor_temp).state);
            return std::vector<uint8_t>(buf, buf + strlen(buf));
```

- [ ] **Step 2: Add state receive handler to remote**

Add to `esphome/remote.yaml`:

```yaml
espnow:
  peers:
    - "BASE_STATION_MAC_ADDRESS_HERE"
  on_receive:
    then:
      - lambda: |-
          // Parse incoming state message
          std::string msg(data.begin(), data.end());
          if (msg.substr(0, 6) != "state:") return;

          // Parse colon-delimited fields
          std::string payload = msg.substr(6);
          size_t pos = 0;
          std::vector<std::string> fields;
          while ((pos = payload.find(':')) != std::string::npos) {
            fields.push_back(payload.substr(0, pos));
            payload.erase(0, pos + 1);
          }
          fields.push_back(payload);  // last field

          if (fields.size() >= 8) {
            id(ecobee_current_temp) = std::stof(fields[0]);
            id(ecobee_target_temp) = std::stof(fields[1]);
            id(ecobee_mode) = fields[2];
            id(govee_lamp1_brightness) = std::stoi(fields[3]);
            id(govee_lamp2_brightness) = std::stoi(fields[4]);
            id(govee_backlight_on) = (fields[5] == "on");
            id(shelly_on) = (fields[6] == "on");
            id(outdoor_temp) = std::stof(fields[7]);
          }

          ESP_LOGD("remote", "State received: ecobee=%.1f/%.0f, outdoor=%.1f",
                   id(ecobee_current_temp), id(ecobee_target_temp), id(outdoor_temp));
      - component.update: tft_display
```

- [ ] **Step 3: Flash both devices and verify state sync**

Flash base station first, then remote:

```bash
esphome run base-station.yaml
# Then:
esphome run remote.yaml
```

Expected: The remote's home screen updates with real values from HA every 5 seconds. Change the Ecobee target temp in HA and watch it update on the remote's display within 5-10 seconds.

- [ ] **Step 4: Commit**

```bash
git add esphome/base-station.yaml esphome/remote.yaml
git commit -m "feat: base station broadcasts HA state to remote over ESP-NOW"
```

---

### Task 12: Intent Sending from Remote to Base

**Files:**
- Modify: `esphome/remote.yaml`
- Modify: `esphome/base-station.yaml`

- [ ] **Step 1: Add intent send helper to remote**

Add to `esphome/remote.yaml`:

```yaml
script:
  - id: send_intent
    parameters:
      intent: string
    then:
      - espnow.broadcast:
          data: !lambda |-
            return std::vector<uint8_t>(intent.begin(), intent.end());
      - logger.log:
          format: "Sent intent: %s"
          args: ['intent.c_str()']
```

- [ ] **Step 2: Wire thermostat select button to send intent**

Update the `btn_select` handler, case 2 (thermostat page):

```yaml
            case 2:  // Thermostat -- send target temp to base
              {
                char buf[50];
                snprintf(buf, sizeof(buf), "device:ecobee:set_temp:%.0f", id(ecobee_target_temp));
                id(send_intent).execute(std::string(buf));
              }
              break;
```

- [ ] **Step 3: Wire macro page select button**

Add a macro cursor global and update the macro page logic:

```yaml
# Add to globals:
  - id: macro_cursor
    type: int
    initial_value: "0"
```

Update `btn_up` case 3 and `btn_down` case 3:

```yaml
            case 3:  // Macros -- selection up
              id(macro_cursor) = (id(macro_cursor) - 1 + 4) % 4;
              break;
```

```yaml
            case 3:  // Macros -- selection down
              id(macro_cursor) = (id(macro_cursor) + 1) % 4;
              break;
```

Update `btn_select` case 3:

```yaml
            case 3: {  // Macros -- execute selected macro
              const char* macros[] = {"movie_time", "lights_out", "goodnight", "reading"};
              char buf[50];
              snprintf(buf, sizeof(buf), "macro:%s", macros[id(macro_cursor)]);
              id(send_intent).execute(std::string(buf));
              break;
            }
```

Update the macro page display rendering (case 3 in display lambda) to show the cursor:

```cpp
        case 3: {
          // MACROS
          it.print(120, 10, id(font_large), id(color_white), TextAlign::TOP_CENTER, "Macros");
          const char* macro_names[] = {"Movie Time", "Lights Out", "Goodnight", "Reading"};
          for (int i = 0; i < 4; i++) {
            auto c = (i == id(macro_cursor)) ? id(color_green) : id(color_gray);
            const char* prefix = (i == id(macro_cursor)) ? "> " : "  ";
            it.printf(60, 60 + i * 30, id(font_medium), c, TextAlign::TOP_LEFT,
                      "%s%s", prefix, macro_names[i]);
          }
          it.print(120, 200, id(font_small), id(color_gray), TextAlign::TOP_CENTER,
                   "Up/Down to select, OK to run");
          break;
        }
```

- [ ] **Step 4: Handle intents on base station**

Update the `espnow:` section of `esphome/base-station.yaml` to add a receive handler:

```yaml
espnow:
  peers:
    - "REMOTE_MAC_ADDRESS_HERE"
  on_receive:
    then:
      - lambda: |-
          std::string msg(data.begin(), data.end());
          ESP_LOGI("base", "Intent received: %s", msg.c_str());

          if (msg.substr(0, 6) == "macro:") {
            std::string macro_name = msg.substr(6);
            if (macro_name == "movie_time") {
              id(run_macro_movie_time).execute();
            } else if (macro_name == "lights_out") {
              id(run_macro_lights_out).execute();
            } else if (macro_name == "goodnight") {
              id(run_macro_goodnight).execute();
            } else if (macro_name == "reading") {
              id(run_macro_reading).execute();
            }
          } else if (msg.substr(0, 7) == "device:") {
            std::string rest = msg.substr(7);
            // Parse device:id:action:value
            size_t p1 = rest.find(':');
            if (p1 == std::string::npos) return;
            std::string device = rest.substr(0, p1);
            std::string action_val = rest.substr(p1 + 1);

            if (device == "ecobee" && action_val.substr(0, 9) == "set_temp:") {
              float temp = std::stof(action_val.substr(9));
              // Call HA service to set Ecobee temperature
              auto call = id(ha_ecobee_climate).make_call();
              call.set_target_temperature(temp);
              call.perform();
            }
          }
      - light.turn_on:
          id: status_led
          red: 0%
          green: 100%
          blue: 0%
          brightness: 50%
      - delay: 300ms
      - light.turn_off: status_led
```

- [ ] **Step 5: Add HA climate entity for Ecobee control**

Add to `esphome/base-station.yaml`:

```yaml
climate:
  - platform: homeassistant
    id: ha_ecobee_climate
    entity_id: climate.ecobee_thermostat
```

> **Note:** Replace `climate.ecobee_thermostat` with your actual HA entity ID.

- [ ] **Step 6: Flash both and verify intent flow**

```bash
esphome run base-station.yaml
# Then:
esphome run remote.yaml
```

Test:
1. Navigate to Thermostat page, adjust temp with up/down, press SELECT -- base station log should show `Intent received: device:ecobee:set_temp:73` and Ecobee target should change in HA.
2. Navigate to Macros page, select "Movie Time", press SELECT -- base station log should show `Intent received: macro:movie_time`.

- [ ] **Step 7: Commit**

```bash
git add esphome/remote.yaml esphome/base-station.yaml
git commit -m "feat: remote sends intents to base, base executes HA commands"
```

---

### Task 13: Macro Execution on Base Station

**Files:**
- Modify: `esphome/base-station.yaml`

- [ ] **Step 1: Add macro scripts**

Add to `esphome/base-station.yaml`:

```yaml
script:
  - id: run_macro_movie_time
    then:
      - logger.log: "Macro: Movie Time"
      - homeassistant.service:
          service: light.turn_on
          data:
            entity_id: light.govee_lamp_1
            brightness_pct: "20"
            color_temp_kelvin: "2700"
      - homeassistant.service:
          service: light.turn_on
          data:
            entity_id: light.govee_lamp_2
            brightness_pct: "20"
            color_temp_kelvin: "2700"
      - homeassistant.service:
          service: light.turn_on
          data:
            entity_id: light.govee_tv_backlight
      - homeassistant.service:
          service: switch.turn_off
          data:
            entity_id: switch.shelly_switch

  - id: run_macro_lights_out
    then:
      - logger.log: "Macro: Lights Out"
      - homeassistant.service:
          service: light.turn_off
          data:
            entity_id: light.govee_lamp_1
      - homeassistant.service:
          service: light.turn_off
          data:
            entity_id: light.govee_lamp_2
      - homeassistant.service:
          service: light.turn_off
          data:
            entity_id: light.govee_tv_backlight
      - homeassistant.service:
          service: switch.turn_off
          data:
            entity_id: switch.shelly_switch

  - id: run_macro_goodnight
    then:
      - logger.log: "Macro: Goodnight"
      - homeassistant.service:
          service: climate.set_preset_mode
          data:
            entity_id: climate.ecobee_thermostat
            preset_mode: sleep
      - homeassistant.service:
          service: light.turn_off
          data:
            entity_id: light.govee_lamp_1
      - homeassistant.service:
          service: light.turn_off
          data:
            entity_id: light.govee_lamp_2
      - homeassistant.service:
          service: light.turn_off
          data:
            entity_id: light.govee_tv_backlight
      - homeassistant.service:
          service: switch.turn_off
          data:
            entity_id: switch.shelly_switch

  - id: run_macro_reading
    then:
      - logger.log: "Macro: Reading"
      - homeassistant.service:
          service: light.turn_on
          data:
            entity_id: light.govee_lamp_1
            brightness_pct: "80"
            color_temp_kelvin: "5000"
      - homeassistant.service:
          service: light.turn_on
          data:
            entity_id: light.govee_lamp_2
            brightness_pct: "80"
            color_temp_kelvin: "5000"
      - homeassistant.service:
          service: light.turn_off
          data:
            entity_id: light.govee_tv_backlight
```

> **Important:** Replace all entity IDs with your actual HA entity IDs. The macro for "movie_time" and "lights_out" also need IR commands (TV power, receiver power) which fire locally on the remote -- the remote handles those before sending the macro intent.

- [ ] **Step 2: Add IR macro actions to remote**

The remote needs to fire IR commands as part of hybrid macros. Update the macro select handler in `esphome/remote.yaml`:

```yaml
            case 3: {  // Macros -- execute selected macro
              const char* macros[] = {"movie_time", "lights_out", "goodnight", "reading"};
              int cursor = id(macro_cursor);

              // Fire local IR actions first
              if (cursor == 0) {  // movie_time: TV on, receiver on, HDMI1
                id(btn_tv_power).press();
                id(btn_receiver_power).press();
                // Add HDMI1 input select if you have the code
              } else if (cursor == 1) {  // lights_out: TV off, receiver off
                id(btn_tv_power).press();
                id(btn_receiver_power).press();
              } else if (cursor == 2) {  // goodnight: TV off
                id(btn_tv_power).press();
              }
              // reading: no IR actions

              // Send macro intent to base for WiFi actions
              char buf[50];
              snprintf(buf, sizeof(buf), "macro:%s", macros[cursor]);
              id(send_intent).execute(std::string(buf));
              break;
            }
```

- [ ] **Step 3: Flash both and test macros end-to-end**

```bash
esphome run base-station.yaml
# Then:
esphome run remote.yaml
```

Test "Movie Time" macro:
1. Navigate to Macros page on remote
2. Select "Movie Time", press SELECT
3. Verify: IR LED fires (point at TV), base station logs `Macro: Movie Time`, Govee lamps dim to 20% warm in HA, backlight turns on, Shelly turns off

- [ ] **Step 4: Commit**

```bash
git add esphome/base-station.yaml esphome/remote.yaml
git commit -m "feat: macro scripts on base station with hybrid IR+WiFi execution"
```

---

### Task 14: Battery Monitoring

**Files:**
- Modify: `esphome/remote.yaml`

- [ ] **Step 1: Add battery ADC sensor**

Add to `esphome/remote.yaml`:

```yaml
sensor:
  - platform: adc
    id: battery_voltage
    pin: GPIO18
    name: "Battery Voltage"
    update_interval: 30s
    attenuation: 12db
    filters:
      - multiply: 2.0  # Voltage divider ratio (2x 100k resistors)
      - sliding_window_moving_average:
          window_size: 5
          send_every: 3

  - platform: template
    id: battery_percent
    name: "Battery Percentage"
    unit_of_measurement: "%"
    update_interval: 30s
    lambda: |-
      float v = id(battery_voltage).state;
      // LiPo voltage to percentage (3.0V = 0%, 4.2V = 100%)
      float pct = (v - 3.0) / (4.2 - 3.0) * 100.0;
      if (pct > 100.0) pct = 100.0;
      if (pct < 0.0) pct = 0.0;
      return pct;
```

- [ ] **Step 2: Add battery icon to home screen display**

Update the home screen (case 0) in the display lambda, add at the end of the case block:

```cpp
          // Battery indicator (top right)
          float batt = id(battery_percent).state;
          auto batt_color = (batt > 20) ? id(color_green) : id(color_red);
          it.printf(230, 5, id(font_small), batt_color, TextAlign::TOP_RIGHT, "%.0f%%", batt);
```

- [ ] **Step 3: Add low battery notification to base station**

Add to the remote's state broadcast parsing, or add a separate intent. Simpler approach -- include battery in a periodic ping from remote to base. Add to `esphome/remote.yaml`:

```yaml
interval:
  - interval: 60s
    then:
      - lambda: |-
          char buf[30];
          snprintf(buf, sizeof(buf), "battery:%.0f", id(battery_percent).state);
          id(send_intent).execute(std::string(buf));
```

Add battery handling to the base station's `on_receive` lambda in `esphome/base-station.yaml`:

```cpp
          } else if (msg.substr(0, 8) == "battery:") {
            float batt = std::stof(msg.substr(8));
            ESP_LOGI("base", "Remote battery: %.0f%%", batt);
            if (batt < 15.0) {
              // Send notification via HA
              // This uses the persistent_notification service
            }
          }
```

- [ ] **Step 4: Flash and verify battery reading**

```bash
esphome run remote.yaml
```

Expected: Home screen shows battery percentage in top right. Serial log shows ADC readings every 30s. If running on USB power without a battery, the ADC will read either 0 or a floating value -- connect the voltage divider to a 3.7V supply to test real readings.

- [ ] **Step 5: Commit**

```bash
git add esphome/remote.yaml esphome/base-station.yaml
git commit -m "feat: battery voltage monitoring with display indicator and low battery alert"
```

---

### Task 15: Deep Sleep and Power Management

**Files:**
- Modify: `esphome/remote.yaml`

- [ ] **Step 1: Add backlight PWM output**

Replace the `backlight_pin` in the display config with a PWM output for dimming control:

```yaml
output:
  - platform: ledc
    id: backlight_pwm
    pin: GPIO13
    frequency: 1000Hz

light:
  - platform: monochromatic
    id: backlight
    output: backlight_pwm
    name: "Display Backlight"
    default_transition_length: 300ms
```

Update the display config to remove `backlight_pin` (the ledc output now controls it):

```yaml
display:
  - platform: st7789v
    id: tft_display
    # Remove backlight_pin -- controlled via ledc output above
    # ... rest of config stays the same
```

- [ ] **Step 2: Add idle timer and display auto-off**

Add to `esphome/remote.yaml`:

```yaml
globals:
  - id: idle_seconds
    type: int
    initial_value: "0"
  - id: display_on
    type: bool
    initial_value: "true"

interval:
  - interval: 1s
    then:
      - lambda: |-
          id(idle_seconds) += 1;

          // Display off after 15s
          if (id(idle_seconds) >= 15 && id(display_on)) {
            id(display_on) = false;
            auto call = id(backlight).turn_off();
            call.perform();
          }
```

- [ ] **Step 3: Add wake-on-button-press logic**

Add a helper script that resets the idle timer and turns on the display. Call this from every button handler:

```yaml
script:
  - id: wake_display
    then:
      - lambda: |-
          id(idle_seconds) = 0;
          if (!id(display_on)) {
            id(display_on) = true;
            auto call = id(backlight).turn_on();
            call.set_brightness(1.0);
            call.perform();
          }
```

Add `- script.execute: wake_display` as the first action in every button `on_press` handler.

Example for btn_up:

```yaml
  - platform: gpio
    id: btn_up
    pin:
      number: GPIO0
      mode: INPUT_PULLUP
      inverted: true
    filters:
      - delayed_on: 30ms
    on_press:
      - script.execute: wake_display
      - lambda: |-
          # ... existing page-aware handler
```

- [ ] **Step 4: Add deep sleep**

Add to `esphome/remote.yaml`:

```yaml
deep_sleep:
  id: deep_sleep_control
  run_duration: 60s
  wakeup_pin:
    number: GPIO0
    allow_other_uses: true
  wakeup_pin_mode: KEEP_AWAKE
```

> **Note:** Deep sleep with multiple wakeup pins on C6 may require `esp32_ext1_wakeup`. For the devkit prototype, using a single wakeup pin (d-pad UP / GPIO0) is sufficient to prove the concept. The final PCB can wire all buttons through a diode-OR to a single wakeup pin.

Update the idle timer to trigger deep sleep after 60s:

```yaml
          // Deep sleep after 60s idle
          if (id(idle_seconds) >= 60) {
            id(deep_sleep_control).begin_sleep();
          }
```

- [ ] **Step 5: Flash and verify power management**

```bash
esphome run remote.yaml
```

Test sequence:
1. Press a button -- display turns on, shows UI
2. Wait 15s -- display backlight fades off
3. Press a button -- display turns back on immediately
4. Wait 60s without pressing anything -- device enters deep sleep (serial log stops)
5. Press the wakeup button (GPIO0 / UP) -- device reboots and display shows home screen

- [ ] **Step 6: Commit**

```bash
git add esphome/remote.yaml
git commit -m "feat: display auto-off at 15s, deep sleep at 60s, wake on button press"
```

---

## Deferred to Phase 2

The following spec items are intentionally deferred from Phase 1 to keep the devkit prototype focused:

- **Dedicated metrics page** with scrollable sensor dashboard and trend arrows (up/down/steady). Phase 1 shows key metrics on the home screen only.
- **Metric manipulation lambdas** -- unit conversion, aggregation, threshold alerts. HA already provides values in correct units; transforms can be added to the base station config when needed.
- **Individual Govee/Shelly device pages** -- currently controlled via macros only. Per-device brightness/color temp pages for lights need additional UI work.
- **Lights context for volume buttons** -- spec says vol buttons double as brightness when on a lights page. Deferred until per-device light pages exist.
- **Charging dock hardware** -- pogo pins, cradle, TP4056 circuit. Phase 2 hardware task.
- **Multiple wakeup pins** -- Phase 1 uses a single GPIO for deep sleep wakeup. Final PCB will diode-OR all buttons to a single wakeup line.

## Post-Implementation Verification

After completing all tasks, verify the full system end-to-end:

1. **Base station** is powered on, connected to WiFi, showing up in HA
2. **Remote** boots, displays home screen with real sensor values from HA
3. **Page navigation** works: Home -> TV -> Thermostat -> Macros -> Home
4. **IR blasting** works: TV and receiver respond to power/volume/nav buttons
5. **Thermostat control** works: adjust temp on remote, press SELECT, Ecobee updates in HA
6. **Macros** work: select "Movie Time", IR fires + HA devices change state
7. **Battery** percentage shows on home screen
8. **Power management** works: display dims after 15s, deep sleep after 60s, wake on button
9. **State sync** works: change a device in HA, remote display updates within 5-10s
