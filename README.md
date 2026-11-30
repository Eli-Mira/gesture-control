# Gesture Control

**Real-time hand-tracking desktop control** — MediaPipe + OpenCV. Control your OS with gestures: click, scroll, drag, virtual keyboard. 21 landmarks at 30+ FPS on CPU.

---

## What this actually does

Point a webcam at your hand. Pinch to click. Spread fingers to scroll. Make a fist to drag. Peace sign for right-click. Type with gestures using the virtual keyboard overlay. Switch target apps with a gesture. It's desktop control without touching a mouse or keyboard.

Built because I wanted to control my machine while standing back from the screen — presentations, coding demos, or just not being glued to the desk.

---

## Architecture

![Gesture Control Architecture](docs/architecture.html)

<details>
<summary>Open architecture diagram (opens in browser)</summary>

[View full interactive diagram →](docs/architecture.html)

</details>

---

## Gesture Map (Default)

| Gesture | Action | Fingers |
|---|---|---|
| **Pinch** | Left click | Thumb + Index |
| **Spread** | Scroll | All 5 extended |
| **Fist** | Drag | All 5 closed |
| **Peace** | Right click | Index + Middle |

Custom gestures defined in `custom_gestures.py` — JSON config, hot-reload supported.

---

## Requirements

- **Python 3.11+**
- **Webcam** (any UVC camera works)
- **Windows** (primary) / Linux
- Dependencies: `mediapipe`, `opencv-python`, `pyautogui`, `numpy`, `pynput`

---

## Install

```bash
# Create venv
python -m venv .venv
.venv\Scripts\activate

# Install deps
pip install -r requirements-gesture.txt
```

Or use the Windows launcher:
```bat
launch_gesture_preview.bat
```

---

## Run

```bash
# Main gesture control app
python main.py

# Debug overlay (landmarks + FPS + gesture state)
python debug_gesture.py

# System diagnostics
python diagnostics.py

# Automated acceptance test
python acceptance.py
```

---

## Configuration

Edit `settings.py` to customize:

- **Gesture sensitivity thresholds** — pinch distance, spread angle, fist closure
- **Target application mappings** — per-app gesture overrides
- **Camera device index** — multi-camera support
- **Smoothing/interpolation params** — EMA alpha, jitter reduction
- **Cooldowns & debounce** — prevent accidental triggers

---

## Project Structure

```
gesture-control/
├── main.py                    # Entry point
├── engine.py                  # Core tracking pipeline orchestration
├── features.py                # Geometric feature extraction (angles, distances)
├── gestures.py                # Built-in gesture definitions
├── custom_gestures.py         # User-defined gestures (JSON, hot-reload)
├── actions.py                 # Mouse/keyboard execution (PyAutoGUI + ctypes)
├── mousedriver.py             # Virtual keyboard overlay (dwell/swipe)
├── gesture_state.py           # State machine: IDLE→TRACKING→GESTURE→COOLDOWN
├── contracts.py               # Type contracts / interfaces
├── paired_modes.py            # Multi-app targeting, per-app gesture maps
├── settings.py                # All configurable thresholds
├── lain_theme.py              # Dark UI, debug overlay, FPS, landmark viz
├── diagnostics.py             # System health check
├── acceptance.py              # Automated verification
├── launch_gesture_preview.bat # Windows launcher
├── release.py                 # Build executable
├── requirements-gesture.txt
├── LICENSE
└── README.md
```

---

## Evidence & Verification

This isn't a "trust me" project. Evidence folder contains:

- `PHASE1_EVIDENCE.md` / `PHASE3_EVIDENCE.md` — Phase delivery proofs
- `MANUAL_ACCEPTANCE_CHECKLIST.md` — Step-by-step manual verification
- `acceptance.py` — Automated verification script
- `diagnostics.py` — System health check (camera, MediaPipe, permissions)

Run verification:
```bash
python acceptance.py
# Should pass all checks: camera access, MediaPipe init, gesture detection, action execution
```

---

## Debug & Visualization

- `debug_gesture.py` — Real-time landmark visualization + gesture state + FPS
- `lain_theme.py` — Dark debug overlay (toggle with `D` key)
- Press `Q` to quit any visualization

---

## License

MIT License — see [LICENSE](LICENSE)

---

*Egypt (UTC+3) • Python 3.11+ • MediaPipe • OpenCV • PyAutoGUI • Built on Mira (ASUS TUF A16)*