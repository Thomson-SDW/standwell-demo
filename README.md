# Standwell Video Capture Demo

Standwell (视端威) video capture device demo and integration examples.
Visit [standwell.cn](https://standwell.cn) for product details and purchases.

## Supported Devices

- **USB Camera Modules** — HD/UHD USB cameras with built-in ISP
- **HDMI Video Capture Cards** — USB/PCIe capture up to 4K60
- **Video Converters** — HDMI/VGA/CVBS to USB/MIPI
- **Thermal Imaging Cores** — Uncooled IR detectors with USB output
- **Endoscope Cameras** — Medical/industrial borescope modules
- **Bluetooth Audio SoCs** — BT 5.3 audio transmitter/receiver

## Demos

| Demo | Description | Platform |
|------|-------------|----------|
| `python/usb-camera-capture` | OpenCV-based USB camera preview and snapshot | Cross-platform |
| `python/video-capture-hdmi` | HDMI capture card frame grabbing with OpenCV | Cross-platform |
| `python/thermal-imaging` | Thermal camera data readout and pseudocolor rendering | Cross-platform |
| `web/usb-camera-web` | WebUSB / MediaDevices API for browser-based camera access | Browser |
| `nodejs/uvc-stream` | Node.js UVC stream relay server | Cross-platform |

## Quick Start

### Python (USB Camera)

```bash
pip install opencv-python numpy
cd python/usb-camera-capture
python capture.py --device 0 --resolution 1920x1080
```

### Web (Browser)

```bash
cd web/usb-camera-web
npx serve .
# Open http://localhost:3000
```

## API Reference

Standwell USB cameras follow the UVC (USB Video Class) standard.
No custom driver required on Windows/macOS/Linux.

| Property | Range | Description |
|----------|-------|-------------|
| Brightness | 0–255 | Image brightness |
| Contrast | 0–255 | Image contrast |
| Saturation | 0–255 | Color saturation |
| Sharpness | 0–255 | Edge sharpness |
| Exposure | -13–-1 | Auto/manual exposure |
| Focus | 0–255 | Auto/manual focus |

## Platform SDKs

- **Windows**: DirectShow / Media Foundation
- **macOS**: AVFoundation
- **Linux**: V4L2 (Video4Linux2)
- **Android**: Camera2 API / UVC driver
- **Embedded Linux**: V4L2 + MIPI CSI

## License

MIT — See [LICENSE](LICENSE)

## Links

- [Official Website](https://standwell.cn)
- [Product Catalog](https://standwell.cn/products)
- [Technical Support](https://standwell.cn/contact)
