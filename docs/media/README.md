# Media Assets

This directory contains real captures from the running Gesture Control application.

## Files

| File | Description | Capture Method |
|------|-------------|----------------|
| `preview_screenshot.png` | Single frame from preview HUD showing hand landmarks, gesture label, FPS | `python -m gesture_control` debug capture (see below) |
| `preview_demo.gif` | 60-frame animation (~3s) of live tracking with landmarks and telemetry | Same capture script, saved as animated GIF |

## Capture Steps

```bash
# 1. Ensure dependencies and model are present
pip install -r requirements-gesture.txt
# Download hand_landmarker.task to repo root (one level up from gesture_control/)
wget -O ../hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task

# 2. Run capture script (saves screenshot after 10 frames)
python -c "
import sys; sys.path.insert(0, '.')
import importlib.util
spec = importlib.util.spec_from_file_location('gesture_control', './__init__.py')
module = importlib.util.module_from_spec(spec)
sys.modules['gesture_control'] = module
spec.loader.exec_module(module)
from gesture_control.engine import GestureEngine, _HAND_CONNECTIONS
import cv2, numpy as np, time
engine = GestureEngine(); engine.start()
while not engine.is_camera_ok(): time.sleep(0.1)
for i in range(20):
    snap, frame = engine.get_frame_bundle()
    if frame is not None:
        pts = snap.pixel_landmarks
        if pts:
            for a,b in _HAND_CONNECTIONS: cv2.line(frame, pts[a], pts[b], (102,255,51), 2)
            for x,y in pts: cv2.circle(frame, (x,y), 3, (0,176,255), -1)
        cv2.putText(frame, f'SIG:{snap.legacy_gesture(time.monotonic()) or \"---\"}', (10,30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,176,255), 2)
        cv2.putText(frame, f'FPS:{snap.fps:.0f}', (10,60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (216,224,215), 1)
        if i == 10: cv2.imwrite('docs/media/preview_screenshot.png', frame); break
    time.sleep(0.05)
engine.stop()
"

# 3. For GIF (captures 60 frames ~3s at 20fps)
python -c "
import sys; sys.path.insert(0, '.')
import importlib.util
spec = importlib.util.spec_from_file_location('gesture_control', './__init__.py')
module = importlib.util.module_from_spec(spec)
sys.modules['gesture_control'] = module
spec.loader.exec_module(module)
from gesture_control.engine import GestureEngine, _HAND_CONNECTIONS
import cv2, numpy as np, time
from PIL import Image
engine = GestureEngine(); engine.start()
while not engine.is_camera_ok(): time.sleep(0.1)
frames = []
for i in range(60):
    snap, frame = engine.get_frame_bundle()
    if frame is not None:
        pts = snap.pixel_landmarks
        if pts:
            for a,b in _HAND_CONNECTIONS: cv2.line(frame, pts[a], pts[b], (102,255,51), 2)
            for x,y in pts: cv2.circle(frame, (x,y), 3, (0,176,255), -1)
        cv2.putText(frame, f'SIG:{snap.legacy_gesture(time.monotonic()) or \"---\"}', (10,30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,176,255), 2)
        cv2.putText(frame, f'FPS:{snap.fps:.0f}', (10,60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (216,224,215), 1)
        frames.append(Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)))
    time.sleep(0.05)
engine.stop()
if frames: frames[0].save('docs/media/preview_demo.gif', save_all=True, append_images=frames[1:], duration=50, loop=0)
"
```

## Notes

- Captures require a working webcam (camera index 0)
- The model file `hand_landmarker.task` must be in the parent directory of `gesture_control/`
- Screenshots show the "debug" visual style (phosphor green landmarks, amber gesture readout)
- The full app (`python main.py`) uses the "Navi Eyego // WIRED" HUD with CRT scanlines, void-black bars, and corner brackets