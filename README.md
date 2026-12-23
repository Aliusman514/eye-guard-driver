# Eye Guard for Drivers - Drowsiness Detection System

A real-time Python application that monitors driver alertness using your webcam.

## Features
- Real-time Eye Tracking using MediaPipe Face Mesh
- Eye Aspect Ratio (EAR) calculation
- Loud Multi-Sound Alarm (Sosumi + Ping + Glass + Funk + Tink)
- Face Stillness Detection (3+ seconds)
- Eye Close History Panel
- Color-coded UI: green (safe), orange (warning), red (drowsy)

## Requirements
- macOS
- Webcam
- Python 3.9+

## Installation

```bash
git clone https://github.com/Aliusman514/eye-guard-driver.git
cd eye-guard-driver
python3 -m venv .venv
source .venv/bin/activate
pip install opencv-python==4.10.0.84
pip install mediapipe --no-deps
pip install "numpy<2" "protobuf<5,>=4.25.3"
pip install matplotlib absl-py attrs flatbuffers
python3 eye_guard.py
```

## How to Use
1. Run: python3 eye_guard.py
2. Eyes closed > 1 second -> Loud alarm + WAKE UP!
3. Face still > 3 seconds -> MOVE YOUR FACE! warning
4. Right panel shows EYE CLOSE HISTORY
5. Press Q to quit

## Configuration
| Constant | Default | Description |
|----------|---------|-------------|
| EAR_THRESHOLD | 0.21 | Eyes closed if EAR < this |
| DROWSY_TIME | 1.0 | Seconds eyes closed to trigger alarm |
| FACE_STILL_TIME | 3.0 | Seconds face still to trigger warning |

## Author
Ali Usman - https://github.com/Aliusman514

---

If you like this project, give it a star!
