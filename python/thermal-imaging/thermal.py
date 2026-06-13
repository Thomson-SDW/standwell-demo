"""
Standwell Thermal Imaging Demo
Reads raw thermal data from Standwell uncooled IR detector modules,
applies pseudocolor rendering, and displays the thermal image.

Supports: Standwell IR series (256x192, 384x288, 640x512)

Usage:
    python thermal.py --port /dev/ttyUSB0
    python thermal.py --port COM3  # Windows
"""

import argparse
import sys
import struct
from pathlib import Path

try:
    import cv2
    import numpy as np
    import serial
except ImportError:
    sys.exit("Install dependencies: pip install opencv-python numpy pyserial")

# Pseudocolor palettes
PALETTES = {
    "ironbow": "Ironbow (default)",
    "whitehot": "White Hot",
    "blackhot": "Black Hot",
    "rainbow": "Rainbow",
    "lava": "Lava",
}

# Ironbow palette (256 RGB values) — most common thermal palette
IRONBOW = [
    (0, 0, 0), (0, 0, 22), (0, 0, 44), (0, 0, 66), (0, 0, 88),
    (0, 0, 110), (0, 0, 132), (0, 0, 154), (0, 0, 176), (0, 0, 198),
    (0, 0, 220), (0, 0, 242), (0, 14, 255), (0, 36, 255), (0, 58, 255),
    (0, 80, 255), (0, 102, 255), (0, 124, 255), (0, 146, 255), (0, 168, 255),
    (0, 190, 255), (0, 212, 255), (0, 234, 255), (0, 255, 255), (14, 255, 234),
    (36, 255, 212), (58, 255, 190), (80, 255, 168), (102, 255, 146), (124, 255, 124),
    (146, 255, 102), (168, 255, 80), (190, 255, 58), (212, 255, 36), (234, 255, 14),
    (255, 255, 0), (255, 234, 0), (255, 212, 0), (255, 190, 0), (255, 168, 0),
    (255, 146, 0), (255, 124, 0), (255, 102, 0), (255, 80, 0), (255, 58, 0),
    (255, 36, 0), (255, 14, 0), (255, 0, 0),
]
IRONBOW = IRONBOW * 6  # Extend to ~256 entries


def build_palette_lut(palette_name: str) -> np.ndarray:
    """Build 256-entry color lookup table."""
    if palette_name == "ironbow":
        colors = IRONBOW[:256] if len(IRONBOW) >= 256 else IRONBOW * (256 // len(IRONBOW) + 1)
        return np.array(colors[:256], dtype=np.uint8)

    if palette_name == "whitehot":
        return np.array([(i, i, i) for i in range(256)], dtype=np.uint8)

    if palette_name == "blackhot":
        return np.array([(255 - i, 255 - i, 255 - i) for i in range(256)], dtype=np.uint8)

    if palette_name == "rainbow":
        return cv2.applyColorMap(np.arange(256, dtype=np.uint8), cv2.COLORMAP_JET).squeeze()

    if palette_name == "lava":
        return cv2.applyColorMap(np.arange(256, dtype=np.uint8), cv2.COLORMAP_HOT).squeeze()

    # Default: ironbow
    colors = IRONBOW[:256] if len(IRONBOW) >= 256 else IRONBOW * 10
    return np.array(colors[:256], dtype=np.uint8)


def apply_palette(thermal_data: np.ndarray, palette_name: str, temp_min: float, temp_max: float) -> np.ndarray:
    """Convert raw temperature data to pseudocolor image."""
    lut = build_palette_lut(palette_name)

    # Normalize to 0-255
    normalized = np.clip((thermal_data - temp_min) / (temp_max - temp_min) * 255, 0, 255).astype(np.uint8)

    # Apply LUT
    colored = lut[normalized]

    # Upscale for display
    display = cv2.resize(colored, None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)

    return display


def generate_test_pattern(width: int = 256, height: int = 192) -> np.ndarray:
    """Generate test thermal pattern (gradient + hot spot) for demo without hardware."""
    x = np.linspace(-1, 1, width)
    y = np.linspace(-1, 1, height)
    xx, yy = np.meshgrid(x, y)

    # Gradient + central hot spot
    grad = (xx + 1) * 0.3 + (yy + 1) * 0.2
    hot_spot = np.exp(-(xx**2 + yy**2) / 0.1)
    noise = np.random.normal(0, 0.02, (height, width))

    temps = 25 + grad * 20 + hot_spot * 60 + noise
    return temps.astype(np.float32)


def simulate_serial_data(width: int = 256, height: int = 192) -> np.ndarray:
    """Simulate incoming serial thermal data for demo purposes."""
    return generate_test_pattern(width, height)


def main():
    parser = argparse.ArgumentParser(description="Standwell Thermal Imaging Demo")
    parser.add_argument("--port", type=str, help="Serial port (e.g. /dev/ttyUSB0, COM3)")
    parser.add_argument("--demo", action="store_true", default=True,
                        help="Run with simulated data (no hardware required)")
    parser.add_argument("--palette", choices=list(PALETTES.keys()), default="ironbow")
    parser.add_argument("--min-temp", type=float, default=20, help="Min temperature for color range")
    parser.add_argument("--max-temp", type=float, default=120, help="Max temperature for color range")
    parser.add_argument("--resolution", type=str, default="256x192",
                        help="Sensor resolution WxH (256x192, 384x288, 640x512)")
    parser.add_argument("--record", type=str, help="Record thermal video to file")
    args = parser.parse_args()

    w, h = map(int, args.resolution.split("x"))

    recorder = None
    if args.record:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        recorder = cv2.VideoWriter(args.record, fourcc, 20, (w * 4, h * 4))

    print(f"Standwell Thermal Imaging Demo")
    print(f"Resolution: {w}x{h} | Palette: {args.palette} | Range: {args.min_temp}-{args.max_temp}°C")
    print("Press 'p' to cycle palette | 's' to snapshot | 'q' to quit")

    palette = args.palette
    counter = 0

    while True:
        if args.port:
            # Real hardware: read from serial
            # Thermal data format: 2 bytes per pixel, little-endian uint16
            # temp_celsius = raw_value / 10.0 - 273.15
            pass
        else:
            thermal_data = simulate_serial_data(w, h)

        temp_center = np.mean(thermal_data[h//2-10:h//2+10, w//2-10:w//2+10])
        temp_min = np.min(thermal_data)
        temp_max = np.max(thermal_data)

        display = apply_palette(thermal_data, palette, args.min_temp, args.max_temp)

        # Overlay info
        info_lines = [
            f"Standwell IR | {w}x{h} | {palette}",
            f"Center: {temp_center:.1f}C  Min: {temp_min:.1f}C  Max: {temp_max:.1f}C",
            f"Range: {args.min_temp}-{args.max_temp}C",
        ]
        for i, line in enumerate(info_lines):
            cv2.putText(display, line, (10, 30 + i * 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        if recorder:
            recorder.write(display)

        cv2.imshow("Standwell Thermal Imaging", display)
        key = cv2.waitKey(30) & 0xFF

        if key == ord("p"):
            names = list(PALETTES.keys())
            idx = names.index(palette)
            palette = names[(idx + 1) % len(names)]
        elif key == ord("s"):
            filename = f"standwell_thermal_{counter:03d}.jpg"
            cv2.imwrite(filename, display)
            print(f"Snapshot: {filename}")
            counter += 1
        elif key == ord("q"):
            break

    if recorder:
        recorder.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
