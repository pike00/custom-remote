# Bill of Materials

Two BOMs: **Prototyping** covers Phase 1 (breadboard) and Phase 2 (perfboard + battery + enclosure). **Production** covers Phase 3 (custom PCB, SMT assembly, injection-style enclosure).

Prices are rough USD estimates for hobbyist quantities (AliExpress / Digi-Key / LCSC as of 2026-04). Quantities cover one complete system (one remote + one base station) unless noted.

Legend:
- **(on hand)** — already owned, no purchase needed
- **THT** — through-hole, **SMT** — surface-mount
- Links/part numbers are suggestions, not the only option

---

## Prototyping BOM

Goal: build a working breadboard remote, then transfer it to perfboard with protected battery power, direct USB-C charging, and a 3D-printed shell. The [optional charging dock](#optional-charging-dock) is not part of the prototype. Quantities err toward "buy two" for easily-lost or easily-killed parts.

### Build batches

1. **Inventory first.** Check for both devkits, a USB data cable, breadboard, jumpers, and the TV and receiver remotes. Buy only what is missing for the current batch.
2. **Phase 1: Get one button working over USB.** Start with one tactile switch, a 940 nm IR LED, the NPN driver and its 100 Ω and 1 kΩ resistors. If you still need to learn the IR codes, use a TSOP38238 or similar receiver ([Phase 1 plan, Task 5](docs/superpowers/plans/2026-04-11-custom-remote-phase1.md#task-5-ir-blaster-on-remote)); the receiver is not priced below. Once one real IR command works, add the display and remaining buttons, then verify ESP-NOW and Home Assistant with the C3 base station.
3. **Phase 2: Add battery power, then fit the enclosure.** After the bench build works, confirm the C6 devkit's power input requirements before selecting and wiring the protected battery and charging path. Verify charging and measure current before fitting the assembled hardware into the printed shell.
4. **Phase 3: Revisit the custom PCB and dock.** Validate daily use with the enclosed handheld before committing to PCB or dock parts. The dock remains optional.

### Remote (ESP32-C6)

| # | Component | Qty | Part / Spec | Est. Cost | Notes |
|---|-----------|-----|-------------|-----------|-------|
| 1 | ESP32-C6 devkit | 1 | `ESP32-C6-DevKitC-1` | (on hand) | RISC-V, ESP-NOW, 802.15.4 |
| 2 | TFT display module | 1 | 1.69" IPS 240×280 ST7789, 8-pin SPI breakout | $5 | Must have BLK backlight pin for PWM dim |
| 3 | Tactile switches | 9+2 | 6×6×5mm THT, 4-leg | $2 | 2 spares; d-pad (5) + side (2) + power + home |
| 4 | IR LED | 2 | 940nm, 5mm THT, 100mA forward | $0.40 | 1 spare; match TV remote wavelength |
| 5 | NPN transistor | 2 | 2N2222 or S8050 THT | $0.20 | IR driver |
| 6 | Resistor 1 kΩ | 5 | 1/4W 5% THT | $0.10 | Transistor base |
| 7 | Resistor 100 Ω | 5 | 1/4W 5% THT | $0.10 | IR LED current limit |
| 8 | Resistor 100 kΩ | 5 | 1/4W 5% THT | $0.10 | Battery voltage divider (2 needed) |
| 9 | Ceramic cap 100 nF | 10 | 0.1µF THT | $0.20 | Decoupling across display + ESP |
| 10 | Electrolytic cap 10 µF | 2 | 16V THT | $0.20 | Bulk decoupling |
| 11 | LiPo battery | 1 | 3.7V 1000 mAh, JST-PH 2.0 | $6 | With protection, or pair with TP4056+DW01 |
| 12 | TP4056 charge module | 1 | USB-C variant with DW01 protection | $1.50 | `TP4056-USB-C-DW01`; direct USB-C charging |
| 13 | Breadboard | 2 | Half-size solderless | $4 | 1 for layout, 1 for IR driver cluster |
| 14 | Perfboard | 1 | 70×90mm, 2.54mm pitch | $1 | Phase 2 transfer |
| 15 | Jumper wires | 1 | M-M / M-F assortment 40pc | $3 | |
| 16 | Enamel wire | 1 | 30 AWG spool, 10m | $3 | Perfboard point-to-point |
| 17 | Dupont headers | 1 | 40-pin breakaway, M + F | $2 | Display + devkit sockets |
| 18 | Heat-shrink | 1 | Assortment, 2–5mm | $2 | Battery lead strain relief |
| 19 | 3D-printed shell | 1 | PLA, own printer | ~$1 filament | Remote enclosure |

**Remote subtotal: ~$33**

### Base station (ESP32-C3)

| # | Component | Qty | Part / Spec | Est. Cost | Notes |
|---|-----------|-----|-------------|-----------|-------|
| 20 | ESP32-C3 devkit | 1 | `ESP32-C3-DevKitM-1` or SuperMini | (on hand) | WiFi + ESP-NOW, always on |
| 21 | WS2812B LED | 1 | 5mm THT or breakout | $0.50 | Optional status indicator |
| 22 | USB-C cable | 1 | USB-A → C, ≥1m | $2 | Power |
| 23 | USB power supply | 1 | 5V 1A wall adapter | (on hand) | Any spare phone charger |
| 24 | Small enclosure | 1 | 3D-printed, PLA | ~$0.50 filament | |

**Base station subtotal: ~$3**

### Prototyping grand total

| | |
|---|---|
| Remote parts | ~$33 |
| Base station parts | ~$3 |
| **Total (excluding on-hand items)** | **~$36** |

Add ~$10 buffer for shipping and consumables (solder, flux, wick) if restocking the bench.

The IR receiver for learning codes (TSOP38238 or similar) is not included in these estimates.

### Optional charging dock

Revisit this dock after the enclosed handheld passes daily-use testing. Its components and ~$3 estimate are separate from the prototyping total above.

| Component | Qty | Part / Spec | Est. Cost | Notes |
|---|---:|---|---:|---|
| Pogo pins | 2 | Spring loaded, 2.5mm | $0.60 | Gold-plated tips |
| USB-C breakout | 1 | Power-only | $1 | Feeds dock pogo pins |
| Dock cradle | 1 | FDM PLA print | $1 | Holds remote vertically |
| USB-C cable | 1 | 1m A→C | (on hand) | |

**Dock subtotal: ~$3 if added**

## Production BOM

Goal: manufactured PCB in a proper enclosure, suitable for daily use. Assumes one-off build — JLCPCB / PCBWay 5-board minimum fab. SMT passives in 0603. Prices reflect small-quantity LCSC / Digi-Key.

### Remote PCB

**MCU + RF**

| # | Component | Qty | Part / Spec | Est. Cost | Notes |
|---|-----------|-----|-------------|-----------|-------|
| 1 | ESP32-C6 module | 1 | `ESP32-C6-MINI-1-N4` | $3 | Integrated antenna, 4MB flash |
| 2 | USB-C receptacle | 1 | 16-pin SMT, power+data | $0.60 | For flashing + charging input |
| 3 | USB-ESD diode array | 1 | `USBLC6-2SC6` SOT-23-6 | $0.30 | D+/D- protection |
| 4 | CP2102N or direct UART | 0 | — | — | C6 has native USB; skip bridge |

**Power**

| # | Component | Qty | Part / Spec | Est. Cost | Notes |
|---|-----------|-----|-------------|-----------|-------|
| 5 | LiPo charge IC | 1 | `MCP73831T-2ACI/OT` SOT-23-5 | $0.60 | 500 mA programmable via 2kΩ |
| 6 | Protection IC | 1 | `DW01A` + `FS8205A` dual MOSFET | $0.30 | Over/under/short protection |
| 7 | LDO 3.3V | 1 | `TPS7A0233` or `XC6206P332MR` | $0.50 | Low-Iq for deep sleep |
| 8 | Power MOSFET (IR driver) | 1 | `AO3400A` SOT-23 N-ch | $0.15 | 30V/5.8A, replaces 2N2222 for longer IR range |
| 9 | LiPo cell | 1 | 3.7V 1200 mAh, 503450 pouch | $7 | Larger cell for final form |
| 10 | Battery connector | 1 | JST-PH 2.0 SMT | $0.40 | On PCB, mates with cell lead |

**Display + IR + sensors**

| # | Component | Qty | Part / Spec | Est. Cost | Notes |
|---|-----------|-----|-------------|-----------|-------|
| 11 | ST7789 TFT panel | 1 | 1.69" 240×280 IPS, FPC connector | $4 | Bare panel for flush enclosure mounting |
| 12 | FPC connector | 1 | 0.5mm pitch, match panel flex count | $0.80 | Check panel datasheet |
| 13 | IR LED | 1 | 940nm 5mm, wide-angle (30°) | $0.20 | |
| 14 | ADC divider resistors | 2 | 100kΩ 0603 1% | $0.02 | Battery sense |

**User input**

| # | Component | Qty | Part / Spec | Est. Cost | Notes |
|---|-----------|-----|-------------|-----------|-------|
| 15 | Tactile switch | 9 | SMT 4.8×4.8×1.6mm, rated 100k cycles | $1 | Low-profile SMT for flat board |
| 16 | Silicone keypad | 1 | Custom, molded to layout | $15 | Main cost driver; or use snap-domes + plastic caps |

**Passives + misc**

| # | Component | Qty | Part / Spec | Est. Cost | Notes |
|---|-----------|-----|-------------|-----------|-------|
| 17 | Decoupling caps | 12 | 100nF 0603 X7R | $0.20 | Each rail + each IC |
| 18 | Bulk caps | 4 | 10µF 0603 X5R | $0.20 | Power rails |
| 19 | Pull-up / divider resistors | 10 | 10kΩ / 2.2kΩ / 1kΩ 0603 | $0.15 | |
| 20 | Status LED | 2 | 0603 green + red | $0.10 | Charge / power |
| 21 | Charge contact pads | 2 | Gold-plated copper pads on PCB bottom | (PCB) | Mates with dock pogo pins |
| 22 | Programming header | 1 | 1×4 through-hole 2.54mm | $0.05 | TX/RX/GND/EN for serial fallback |

**Fabrication + enclosure**

| # | Component | Qty | Part / Spec | Est. Cost | Notes |
|---|-----------|-----|-------------|-----------|-------|
| 23 | Remote PCB fab | 1 | JLCPCB 2-layer, HASL, 5pc min | $5 | Min order is 5 boards |
| 24 | PCB assembly (optional) | 1 | JLCPCB Economic SMT | $10–25 | Skip if hand-soldering |
| 25 | Stencil | 1 | Framework SS, remote side only | $8 | Only needed for hand-paste reflow |
| 26 | Enclosure shell | 1 | Resin print, top + bottom halves | $4 resin | Or SLA service if no resin printer |
| 27 | Screws | 6 | M2×6 machine | $0.50 | Shell assembly |
| 28 | Heat inserts | 4 | M2 brass, melt-in | $0.50 | For repeatable disassembly |

**Remote PCB subtotal: ~$61 (hand-soldered) / ~$80 (with SMT assembly)**

### Base station PCB (optional — devkit is fine)

If skipping a base-station PCB, reuse the devkit from Phase 1. Otherwise:

| # | Component | Qty | Part / Spec | Est. Cost | Notes |
|---|-----------|-----|-------------|-----------|-------|
| 29 | ESP32-C3 module | 1 | `ESP32-C3-MINI-1-N4` | $2.50 | |
| 30 | USB-C receptacle | 1 | 16-pin SMT | $0.60 | Power in |
| 31 | LDO 3.3V | 1 | `AMS1117-3.3` SOT-223 | $0.20 | Always-plugged, Iq not critical |
| 32 | WS2812B | 1 | SMT 5050 | $0.30 | Status |
| 33 | Passives + caps | 1 | Assortment 0603 | $0.30 | |
| 34 | PCB fab | 1 | JLCPCB 2-layer, 5pc min | $5 | Shared order with remote saves shipping |
| 35 | Enclosure | 1 | Resin or FDM print | $1 | |

**Base station PCB subtotal: ~$10**

### Optional charging dock (Phase 3)

| # | Component | Qty | Part / Spec | Est. Cost | Notes |
|---|-----------|-----|-------------|-----------|-------|
| 36 | Pogo pins | 2 | 2.5mm spring, 8mm extended | $0.60 | Gold-plated tips |
| 37 | USB-C breakout | 1 | Power-only SMT breakout | $1 | Feeds dock pogo pins |
| 38 | Dock cradle | 1 | FDM PLA print | $1 | Holds remote vertically |
| 39 | USB-C cable | 1 | 1m A→C | (on hand) | |

**Dock subtotal: ~$3**

### Production grand total

| | Hand-soldered | With SMT assembly |
|---|---|---|
| Remote PCB | $61 | $80 |
| Base station PCB (optional) | $10 | $18 |
| **Total, single unit (no dock)** | **~$71** | **~$98** |
| **Total, skip base PCB and dock** | **~$61** | **~$80** |

---

## Notes

- **Minimum order quantities:** JLCPCB ships 5 boards minimum. The per-unit cost drops sharply if you build a small batch — the second remote is effectively half the price of the first because fab, stencil, and shipping are amortized.
- **Parts on hand:** Spare ESP32-C6 and ESP32-C3 devkits are what makes the prototyping cost trivial. The production build targets modules (not devkits) so the final remote fits a slim enclosure.
- **Silicone keypad risk:** Custom silicone keypads are the largest single line item and have long lead times. Alternatives: individual 3D-printed button caps sitting on tact switches, or off-the-shelf rubber dome kits.
- **IR driver choice:** Prototype uses 2N2222 (simple, cheap, well-known). Production uses an N-channel MOSFET (`AO3400A`) for tighter on-resistance and longer IR range — worth the swap since TV distance is the main constraint.
- **Phase 2 shell vs. Phase 3 shell:** Phase 2 prints a functional PLA shell on an FDM printer. Phase 3 uses resin for the finer detail around the screen bezel and button cutouts.
- **Skipping base station PCB:** The base station is a "hidden" always-plugged device. A devkit in a printed box is visually indistinguishable from a custom PCB and saves $10–20. Only worth doing a PCB if batching anyway.
