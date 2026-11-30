<div align="center">

# Gesture Control

Real-time hand tracking and gesture recognition for desktop control. Built with MediaPipe and OpenCV.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-1.2.3-orange?logo=google&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5.1+-green?logo=opencv&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow)

[Architecture Diagram](docs/architecture.html) · [Media](docs/media/) · [Changelog](CHANGELOG.md)

</div>

## Features

- 21 hand landmarks tracked at 30+ FPS via MediaPipe HandLandmarker
- Discrete gestures: swipe (4 directions), pinch, point, fist, open palm, thumbs up
- Continuous mouse control via pinch gesture (index-thumb distance)
- Dual-hand modes: volume, zoom, tab switching via paired gestures
- Custom gesture recorder with JSON profiles
- Target application binding (Alt+Tab, Ctrl+Shift shortcuts)
- System volume control (Win32 API)
- Voice wake/stop phrases (background listener)
- Live preview HUD with CRT aesthetic

## Requirements

- Python 3.11+
- Webcam (tested on Windows 10/11, Linux V4L2)
- MediaPipe `hand_landmarker.task` model (auto-download on first run)

## Install

```bash
# Clone and enter
git clone https://github.com/Eli-Mira/gesture-control.git
cd gesture-control

# Create venv and install dependencies
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS
pip install -r requirements-gesture.txt

# Download MediaPipe model (one-time, ~8 MB)
wget -O ../hand_landmarker.task \
  https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
# Or use the provided script:
# .venv\Scripts\python -c "import urllib.request; urllib.request.urlretrieve('https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task', '../hand_landmarker.task')"
```

## Run

```bash
# Main app (Tkinter settings + OpenCV preview)
.venv\Scripts\python main.py

# Debug preview only (no UI, no voice)
.venv\Scripts\python -m gesture_control debug

# Windows launcher (activates venv automatically)
launch_gesture_preview.bat
```

### Controls (preview window)

| Key | Action |
|-----|--------|
| `q` | Quit |
| `Esc` | Exit fullscreen / quit |
| `f` | Toggle fullscreen |
| `a` | Toggle always-on-top |
| `Ctrl+Shift+F11` | Bind foreground app as target |
| `Ctrl+Shift+F12` | Emergency pause (disable OS control) |

## Architecture

```mermaid
flowchart LR
    subgraph HW[Hardware]
        CAM[Webcam\nindex 0-4]
    end

    subgraph ML[MediaPipe / ML]
        HL[HandLandmarker\nVIDEO mode\n21 landmarks × 2 hands]
    end

    subgraph ENG[Core Engine]
        GE[GestureEngine\nbackground thread]
        HG[HandGate\nacceptance]
        RT[RoleTracker\ndual-hand]
        SD[SwipeDetector]
        TS[TipSmoother\nEMA α=0.5]
    end

    subgraph STATE[Immutable State]
        FS[FrameSnapshot\nper-frame metadata]
        HO[HandObservation\nlandmarks + handedness]
        AI[ActionIntent\ninert proposals]
    end

    subgraph CTRL[Control & Arbitration]
        GA[GestureApp\nmain loop]
        MC[MouseControl\npinch→cursor]
        PG[PointingGate\npose filter]
        PM[PairedModes\n2-hand actions]
        CG[CustomRecognizer\nuser poses]
        FG[FocusGuard\ntarget app]
        SE[ShortcutExecutor]
        SV[SystemVolume\nWin32]
        VL[VoiceListener\nbg thread]
    end

    subgraph OS[OS Integration]
        PA[pyautogui\nmouse/keys]
        CW[ctypes Win32\nvolume, window]
    end

    subgraph UI[Frontend / Visualization]
        TK[Tkinter Panel\nsettings + mapping]
        PV[Preview HUD\nOpenCV window]
    end

    CAM --> HL
    HL --> GE
    GE --> HG & RT & SD & TS
    HG --> FS
    RT --> FS
    SD --> FS
    TS --> FS
    FS --> GA
    FS -.-> PV
    GA --> MC & PG & PM & CG & FG & SE & SV & VL
    MC --> PA
    SV --> CW
    FG --> CW
    SE --> PA
    GA --> TK
    GA --> PV

    style HW fill:#1e293b,stroke:#94a3b8,stroke-dasharray: 8 4
    style ML fill:#78350f,stroke:#fbbf24,stroke-dasharray: 8 4
    style ENG fill:#064e3b,stroke:#34d399,stroke-dasharray: 8 4
    style STATE fill:#4c1d95,stroke:#a78bfa,stroke-dasharray: 8 4
    style CTRL fill:#064e3b,stroke:#34d399,stroke-dasharray: 8 4
    style OS fill:#78350f,stroke:#fbbf24,stroke-dasharray: 8 4
    style UI fill:#083344,stroke:#22d3ee,stroke-dasharray: 8 4
```

> **Full interactive diagram:** [docs/architecture.html](docs/architecture.html) (dark theme, hoverable components, legend)

### Component Summary

| Layer | Components | Responsibility |
|-------|------------|----------------|
| Capture | `Webcam`, `HandLandmarker` | 480×480 frames → 21 3D landmarks × 2 hands @ 30 FPS |
| Engine | `GestureEngine`, `HandGate`, `RoleTracker` | Background thread; acceptance gating, dual-hand identity, swipe detection, tip smoothing |
| State | `FrameSnapshot`, `HandObservation`, `ActionIntent` | Immutable per-frame projections; no mutable arrays escape the engine lock |
| Control | `GestureApp`, `MouseControl`, `PointingGate`, `PairedModes`, `CustomRecognizer` | Main-thread arbitration; pinch→cursor, pose-gated input, 2-hand macros, user poses |
| OS | `pyautogui`, `ctypes Win32` | Mouse move/click, key combos, system volume, window management |
| Frontend | `Tkinter` panel, `OpenCV` HUD | Live tuning, gesture mapping, camera select; CRT-scanline preview with telemetry |

## Configuration

Edit `settings.py` (or use the Tkinter panel at runtime) to customize:

```python
# Camera
camera_index = 0              # 0-4, auto-discovers on failure
dual_hand = False             # Enable 2-hand tracking

# Gesture → Action mapping
gesture_map = {
    "volume_up": "none",       # swipe_up, swipe_down, fist, open_palm, thumbs_up, pinch, point, none
    "volume_down": "none",
    "window_prev": "none",
    "window_next": "none",
}

# Sensitivity
cooldown_seconds = 0.8        # Min interval between discrete triggers
require_pointing_pose = False # Gate cursor on index-extended pose
pinch_max_ratio = 0.45        # Thumb-index distance / hand scale
swipe_min_travel = 0.16       # Normalized palm travel to register swipe

# Preview
camera_mode = "window"        # "window" or "fullscreen"
camera_always_on_top = True

# Voice
wake_phrase = "navi"
stop_phrase = "sleep"

# Custom gestures
custom_profile = "portal"     # JSON profile name
```

Settings persist to `settings.json` (gitignored).

## Project Structure

```
gesture-control/
├── main.py                 # Entry point (Tk + preview thread)
├── engine.py               # GestureEngine: capture + MediaPipe + gating
├── contracts.py            # FrameSnapshot, HandObservation, ActionIntent
├── acceptance.py           # HandGate: conservative acceptance logic
├── features.py             # Landmark geometry → pose classification
├── temporal.py             # Swipe detection, tip smoothing (EMA)
├── roles.py                # RoleTracker: stable primary/secondary identity
├── actions.py              # MouseControl, SystemVolume, ListeningFlag, switch_window
├── pointing.py             # PointingGate: pose-gated cursor enable
├── paired_modes.py         # PairedModes: 2-hand volume/zoom/tabs
├── custom_gestures.py      # CustomRecognizer: record/recognize user poses
├── target_app.py           # FocusGuard, ShortcutExecutor: target binding
├── settings.py             # Load/save/validate settings (32 keys)
├── ui.py                   # Tkinter settings panel
├── display.py              # Virtual screen bounds for fullscreen
├── voice.py                # Background voice listener (speech_recognition)
├── lain_theme.py           # HUD color constants (phosphor, amber, void)
├── diagnostics.py          # Opt-in JSONL diagnostics (size-bounded)
├── replay.py               # FrameSnapshot replay utility
├── debug_gesture.py        # Standalone debug visualizer
├── requirements-gesture.txt
├── setup.py / pyproject.toml
├── docs/
│   ├── architecture.html   # Interactive dark-theme SVG diagram
│   └── media/              # Real screenshots/GIFs from live capture
└── LICENSE
```

## Development

```bash
# Syntax check
.venv\Scripts\python -m py_compile *.py

# Import smoke test
.venv\Scripts\python -c "
import sys; sys.path.insert(0, '.')
import importlib.util
spec = importlib.util.spec_from_file_location('gesture_control', './__init__.py')
m = importlib.util.module_from_spec(spec)
sys.modules['gesture_control'] = m
spec.loader.exec_module(m)
from gesture_control import engine, contracts, acceptance, features, actions
print('All modules OK')
"

# Run debug visualizer (no Tk, no voice)
.venv\Scripts\python debug_gesture.py
```

## Media

| Preview | Description |
|---------|-------------|
| ![Preview screenshot](docs/media/preview_screenshot.png) | Single-frame capture: landmarks, gesture label, FPS |
| ![Preview demo](docs/media/preview_demo.gif) | 3-second GIF: live tracking with telemetry |

See [docs/media/README.md](docs/media/README.md) for exact capture commands.

## License

MIT License — see [LICENSE](LICENSE)