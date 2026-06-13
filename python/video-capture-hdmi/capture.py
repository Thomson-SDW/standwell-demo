"""
Standwell HDMI Video Capture Demo
Grabs frames from Standwell HDMI capture cards via OpenCV.

Supports: USB 3.0 Capture, PCIe Capture, M.2 Capture
Max input: 4K60 HDMI

Usage:
    python capture.py                    # Auto-detect capture device
    python capture.py --device 0         # Specify device
    python capture.py --record output.mp4  # Record video
"""

import argparse
import sys
import time
from datetime import datetime

try:
    import cv2
    import numpy as np
except ImportError:
    sys.exit("Install dependencies: pip install opencv-python numpy")


def find_capture_device(max_devices=8):
    """Find first available capture device."""
    for i in range(max_devices):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            # Check if it can actually grab frames
            ret, _ = cap.read()
            if ret:
                w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                fps = cap.get(cv2.CAP_PROP_FPS)
                cap.release()
                return i, w, h, fps
            cap.release()
    return None, 0, 0, 0


def record_video(device_index: int, output_file: str, duration: float = 0, resolution: str | None = None):
    """Record video from HDMI capture device."""
    cap = cv2.VideoCapture(device_index)
    if not cap.isOpened():
        sys.exit(f"Cannot open device {device_index}")

    if resolution:
        w, h = map(int, resolution.split("x"))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 30

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_file, fourcc, fps, (w, h))

    print(f"Standwell HDMI Capture | {w}x{h} @ {fps:.0f} FPS")
    print(f"Recording to: {output_file}")

    start = time.time()
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        out.write(frame)
        frame_count += 1

        elapsed = time.time() - start
        if duration > 0 and elapsed >= duration:
            break

        cv2.putText(frame, f"REC {elapsed:.0f}s | {frame_count} frames", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        cv2.imshow("Standwell HDMI Capture", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    out.release()
    cap.release()
    cv2.destroyAllWindows()

    actual_fps = frame_count / (time.time() - start)
    print(f"\nDone. {frame_count} frames in {elapsed:.1f}s ({actual_fps:.1f} FPS)")
    print(f"Output: {output_file}")


def live_preview(device_index: int, resolution: str | None = None):
    """Live preview from HDMI capture device."""
    cap = cv2.VideoCapture(device_index)
    if not cap.isOpened():
        sys.exit(f"Cannot open device {device_index}")

    if resolution:
        w, h = map(int, resolution.split("x"))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)

    print(f"Standwell HDMI Capture | {w}x{h} @ {fps:.0f} FPS")
    print("Press 's' to snapshot | 'q' to quit")

    counter = 0
    frame_times = []
    while True:
        t0 = time.time()
        ret, frame = cap.read()
        if not ret:
            break

        frame_times.append(time.time() - t0)
        if len(frame_times) > 30:
            frame_times.pop(0)
        real_fps = 1.0 / (sum(frame_times) / len(frame_times)) if frame_times else 0

        cv2.putText(frame, f"Standwell HDMI | {w}x{h} | {real_fps:.0f} FPS", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        cv2.imshow("Standwell HDMI Capture", frame)
        key = cv2.waitKey(1) & 0xFF

        if key == ord("s"):
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"standwell_hdmi_{ts}.jpg"
            cv2.imwrite(filename, frame)
            print(f"Snapshot: {filename}")
            counter += 1
        elif key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description="Standwell HDMI Capture Demo")
    parser.add_argument("--device", type=int, help="Capture device index (auto-detect if omitted)")
    parser.add_argument("--resolution", type=str, help="Target resolution WxH (e.g. 1920x1080)")
    parser.add_argument("--record", type=str, help="Record to MP4 file")
    parser.add_argument("--duration", type=float, help="Recording duration in seconds")
    args = parser.parse_args()

    device = args.device
    if device is None:
        device, w, h, fps = find_capture_device()
        if device is None:
            sys.exit("No HDMI capture device found. Connect a Standwell capture card and try again.")
        print(f"Auto-detected device {device}: {w}x{h} @ {fps:.0f}fps")

    if args.record:
        record_video(device, args.record, args.duration or 0, args.resolution)
    else:
        live_preview(device, args.resolution)


if __name__ == "__main__":
    main()
