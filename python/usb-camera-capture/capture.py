"""
Standwell USB Camera Capture Demo
Compatible with all Standwell UVC-compliant USB camera modules.

Usage:
    python capture.py                    # Auto-detect first camera
    python capture.py --device 0         # Specify device index
    python capture.py --resolution 1280x720  # Set resolution
    python capture.py --snapshot output.jpg   # Take a single snapshot
"""

import argparse
import sys
from pathlib import Path

try:
    import cv2
    import numpy as np
except ImportError:
    sys.exit("Install dependencies: pip install opencv-python numpy")

UVC_BRIGHTNESS = 1
UVC_CONTRAST = 2
UVC_SATURATION = 3
UVC_SHARPNESS = 4
UVC_EXPOSURE = 5
UVC_FOCUS = 6


def list_cameras():
    """Enumerate all available UVC cameras."""
    cameras = []
    for i in range(8):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            w = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
            h = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
            fps = cap.get(cv2.CAP_PROP_FPS)
            cameras.append({"index": i, "width": int(w), "height": int(h), "fps": int(fps)})
            cap.release()
    return cameras


def set_camera_props(cap, props: dict):
    """Apply UVC control properties to camera."""
    prop_map = {
        "brightness": cv2.CAP_PROP_BRIGHTNESS,
        "contrast": cv2.CAP_PROP_CONTRAST,
        "saturation": cv2.CAP_PROP_SATURATION,
        "sharpness": cv2.CAP_PROP_SHARPNESS,
        "exposure": cv2.CAP_PROP_EXPOSURE,
        "focus": cv2.CAP_PROP_FOCUS,
    }
    for key, prop_id in prop_map.items():
        if key in props:
            cap.set(prop_id, props[key])
            actual = cap.get(prop_id)
            print(f"  {key}: {props[key]} (set) -> {actual:.0f} (actual)")


def capture_preview(device_index: int, resolution: str | None):
    """Open camera and show live preview. Press 's' to snapshot, 'q' to quit."""
    cap = cv2.VideoCapture(device_index)
    if not cap.isOpened():
        sys.exit(f"Cannot open camera device {device_index}")

    if resolution:
        w, h = map(int, resolution.split("x"))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)

    actual_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    actual_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)

    print(f"Standwell USB Camera (device {device_index})")
    print(f"Resolution: {actual_w}x{actual_h} @ {fps:.0f} FPS")
    print("Press 's' to save snapshot | 'q' to quit\n")

    counter = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Overlay device info
        cv2.putText(frame, f"Standwell | {actual_w}x{actual_h}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"FPS: {fps:.0f}", (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)

        cv2.imshow("Standwell USB Camera Demo", frame)
        key = cv2.waitKey(1) & 0xFF

        if key == ord("s"):
            filename = f"standwell_snapshot_{counter:03d}.jpg"
            cv2.imwrite(filename, frame)
            print(f"Snapshot saved: {filename}")
            counter += 1
        elif key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description="Standwell USB Camera Demo")
    parser.add_argument("--device", type=int, default=0, help="Camera device index")
    parser.add_argument("--resolution", type=str, help="Target resolution WxH (e.g. 1920x1080)")
    parser.add_argument("--snapshot", type=str, help="Take single snapshot and exit")
    parser.add_argument("--brightness", type=int, help="Brightness (0-255)")
    parser.add_argument("--contrast", type=int, help="Contrast (0-255)")
    parser.add_argument("--list", action="store_true", help="List all cameras")
    args = parser.parse_args()

    if args.list:
        cameras = list_cameras()
        if not cameras:
            print("No UVC cameras found.")
            return
        print("Detected cameras:")
        for cam in cameras:
            print(f"  /dev/video{cam['index']}: {cam['width']}x{cam['height']} @ {cam['fps']}fps")
        return

    if args.snapshot:
        cap = cv2.VideoCapture(args.device)
        if not cap.isOpened():
            sys.exit(f"Cannot open camera {args.device}")
        if args.resolution:
            w, h = map(int, args.resolution.split("x"))
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
        ret, frame = cap.read()
        if ret:
            cv2.imwrite(args.snapshot, frame)
            print(f"Snapshot saved: {args.snapshot}")
        else:
            print("Failed to capture frame")
        cap.release()
        return

    props = {}
    for key in ("brightness", "contrast", "saturation", "sharpness", "exposure", "focus"):
        val = getattr(args, key)
        if val is not None:
            props[key] = val

    capture_preview(args.device, args.resolution)


if __name__ == "__main__":
    main()
