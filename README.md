# Gesture-Controlled Virtual Archery

Real-time computer vision archery game built with Python, OpenCV, MediaPipe, and NumPy. The game tracks a single hand through the webcam, lets you pinch to grab the arrow, pull back to aim, and release to shoot at targets on the right side of the screen.

## Features

- Single-hand tracking with thumb-index pinch detection
- Pull-back shooting with projectile motion and gravity
- Rotating arrow with visual flight feedback
- Multiple targets with hit scoring based on accuracy
- Live score, arrow count, and automatic round reset
- Visual bow, targets, and particle hit effects

## Requirements

- Python 3.13 or compatible Python 3.10+
- Webcam
- Packages:
	- `opencv-python`
	- `mediapipe`
	- `numpy`

The project uses the MediaPipe hand landmarker model stored in `assets/hand_landmarker.task`. If that file is missing, the tracker will download it automatically the first time you run the app.

## Install

From the project root:

```bash
pip install opencv-python mediapipe numpy
```

If you want to use the exact interpreter configured in this workspace:

```bash
C:/Python313/python.exe -m pip install opencv-python mediapipe numpy
```

## Run

```bash
python main.py
```

If `python` points to a different interpreter on your machine, run:

```bash
C:/Python313/python.exe main.py
```

## How To Play

1. Open the app and allow webcam access.
2. Move one hand into the camera view.
3. Bring thumb and index finger close together to grab the arrow.
4. Pull the pinched fingers back to aim and build power.
5. Release the pinch to launch the arrow.
6. Hit targets to earn points and cycle through rounds.

## Controls

- Pinch thumb and index finger: grab and aim
- Release pinch: shoot
- `Esc`: exit the game

## Project Structure

- `main.py` - game loop, rendering, scoring, round logic
- `hand_tracker.py` - MediaPipe-based hand tracking and pinch detection
- `arrow.py` - arrow state, projectile motion, and drawing
- `target.py` - target spawning, collision, and score values
- `utils.py` - image helpers, overlays, and math utilities
- `assets/` - bow, arrow, target artwork, and the hand landmarker model

## Notes

- The game is designed for a single hand.
- Targets respawn automatically after a round ends.
- If the webcam fails to open, make sure no other app is using it.

## Troubleshooting

- If you see an import error, reinstall the packages with the same Python interpreter used to run the game.
- If the hand tracker takes a moment on first launch, it may be downloading the MediaPipe model.
- If the game window opens but tracking feels unstable, improve lighting and keep your hand fully visible.
