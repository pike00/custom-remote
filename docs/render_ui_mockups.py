# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""Render UI mockups of the remote's 4 pages to match esphome/remote.yaml draw code."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 240, 280
GAP = 24
LABEL_H = 28
BORDER = 2

BG = (13, 13, 26)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
PAGE_BG = (30, 30, 35)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
def font(sz): return ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", sz)
FL, FM, FS = font(24), font(16), font(12)
FLABEL = font(14)

def text(d, xy, s, f, color, align="left"):
    x, y = xy
    if align != "left":
        bbox = d.textbbox((0, 0), s, font=f)
        w = bbox[2] - bbox[0]
        if align == "center": x -= w // 2
        elif align == "right": x -= w
    d.text((x, y), s, font=f, fill=color)

def page_dots(d, current):
    for i in range(4):
        c = WHITE if i == current else GRAY
        cx = 100 + i * 14
        d.ellipse((cx - 3, 268 - 3, cx + 3, 268 + 3), fill=c)

# Mock state values
ECO_CUR = 70.3
ECO_TGT = 72
ECO_MODE = "auto"
OUTDOOR = 58.7
L1, L2 = 40, 65
BKLT, SHELLY = True, False
BATT = 87
MACRO_CURSOR = 0

def draw_home():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    text(d, (120, 10), "Home", FL, WHITE, "center")
    text(d, (120, 50), f"Indoor: {ECO_CUR:.1f} F", FM, GREEN, "center")
    text(d, (120, 75), f"Outdoor: {OUTDOOR:.1f} F", FM, BLUE, "center")
    text(d, (120, 100), f"Target: {ECO_TGT:.0f} F  Mode: {ECO_MODE}", FS, GRAY, "center")
    text(d, (30, 140), f"Lamp1: {L1}%", FS, WHITE)
    text(d, (130, 140), f"Lamp2: {L2}%", FS, WHITE)
    text(d, (30, 160), f"BkLt: {'ON' if BKLT else 'OFF'}", FS, WHITE)
    text(d, (130, 160), f"Shelly: {'ON' if SHELLY else 'OFF'}", FS, WHITE)
    batt_color = GREEN if BATT > 20 else RED
    text(d, (230, 5), f"{BATT}%", FS, batt_color, "right")
    page_dots(d, 0)
    return img

def draw_tv():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    text(d, (120, 10), "TV", FL, WHITE, "center")
    text(d, (120, 50), "D-pad: navigate", FS, GRAY, "center")
    text(d, (120, 70), "Select: OK", FS, GRAY, "center")
    text(d, (120, 90), "Side btns: volume", FS, GRAY, "center")
    text(d, (120, 120), "Power: TV power", FS, GRAY, "center")
    page_dots(d, 1)
    return img

def draw_thermo():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    text(d, (120, 10), "Thermo", FL, WHITE, "center")
    text(d, (120, 60), f"{ECO_CUR:.1f} F", FL, GREEN, "center")
    text(d, (120, 95), "current", FS, GRAY, "center")
    text(d, (120, 130), f"{ECO_TGT:.0f} F", FL, BLUE, "center")
    text(d, (120, 165), "target (up/down to adjust)", FS, GRAY, "center")
    text(d, (120, 200), f"Mode: {ECO_MODE}", FM, WHITE, "center")
    page_dots(d, 2)
    return img

def draw_macros():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    text(d, (120, 10), "Macros", FL, WHITE, "center")
    names = ["Movie Time", "Lights Out", "Goodnight", "Reading"]
    for i, name in enumerate(names):
        c = GREEN if i == MACRO_CURSOR else GRAY
        prefix = "> " if i == MACRO_CURSOR else "  "
        text(d, (60, 60 + i * 30), f"{prefix}{name}", FM, c)
    text(d, (120, 200), "Up/Down to select, OK to run", FS, GRAY, "center")
    page_dots(d, 3)
    return img

def compose(pages, labels):
    total_w = len(pages) * W + (len(pages) + 1) * GAP
    total_h = H + GAP * 2 + LABEL_H
    canvas = Image.new("RGB", (total_w, total_h), PAGE_BG)
    d = ImageDraw.Draw(canvas)
    for i, (page, label) in enumerate(zip(pages, labels)):
        x = GAP + i * (W + GAP)
        y = GAP
        d.rectangle((x - BORDER, y - BORDER, x + W + BORDER - 1, y + H + BORDER - 1),
                    outline=GRAY, width=BORDER)
        canvas.paste(page, (x, y))
        text(d, (x + W // 2, y + H + 6), label, FLABEL, WHITE, "center")
    return canvas

def main():
    pages = [draw_home(), draw_tv(), draw_thermo(), draw_macros()]
    labels = ["Home", "TV", "Thermostat", "Macros"]
    out_dir = Path(__file__).parent / "images"
    out_dir.mkdir(exist_ok=True)
    composite = compose(pages, labels)
    composite.save(out_dir / "ui-mockups.png")
    print(f"Wrote {out_dir / 'ui-mockups.png'} ({composite.size[0]}x{composite.size[1]})")

if __name__ == "__main__":
    main()
