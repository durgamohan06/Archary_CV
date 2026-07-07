# Gesture-Controlled Virtual Archery

Gesture-Controlled Virtual Archery is a real-time computer vision game built with Python, OpenCV, MediaPipe, and NumPy. It uses a webcam to detect a single hand, recognizes a pinch gesture between the thumb and index finger, and turns that motion into a playable archery experience.

## Overview

Pinch to grab the arrow, pull back to aim, and release to fire. The shot travels with projectile motion, the arrow rotates in flight, and targets award score based on how accurately they are hit. The game is designed to run entirely from webcam input with no keyboard or mouse required during play.

## Features

- Real-time single-hand tracking
- Thumb-index pinch detection for grabbing and shooting
- Pull-back aiming with power-based launch velocity
- Projectile motion with gravity
- Arrow rotation aligned to flight direction
- Multiple targets with accuracy-based scoring
- Live score, arrow count, and round reset
- Visual bow, target, and hit-effect rendering

## Requirements

- Python 3.10 or later
- Webcam
- Python packages:
  - `opencv-python`
  - `mediapipe`
  - `numpy`

The hand-tracking model is stored at `assets/hand_landmarker.task`. If it is missing, the application downloads it automatically on first launch.

## Installation

From the project root, install the required packages:

```bash
pip install opencv-python mediapipe numpy
```

If you want to use the Python interpreter configured in this workspace:

```bash
C:/Python313/python.exe -m pip install opencv-python mediapipe numpy
```

## Run

Start the game from the project root:

```bash
python main.py
```

If your system `python` command points to a different interpreter, run:

```bash
C:/Python313/python.exe main.py
```

## Gameplay

1. Launch the application and allow webcam access.
2. Place one hand in front of the camera.
3. Bring your thumb and index finger together to grab the arrow.
4. Pull the pinched fingers back to aim and build power.
5. Release the pinch to fire the arrow.
6. Hit targets to earn points and continue through rounds.

## Controls

- Pinch thumb and index finger: grab and aim
- Release pinch: shoot
- `Esc`: exit the game

## Project Structure

- `main.py` - application entry point, rendering, scoring, and round flow
- `hand_tracker.py` - MediaPipe hand tracking and pinch detection
- `arrow.py` - arrow state, physics, and drawing
- `target.py` - target placement, collision handling, and score values
- `utils.py` - image helpers, overlays, and utility functions
- `assets/` - optional artwork and the cached hand landmarker model

## Assets

The application can operate without custom artwork, but the following files improve the presentation:

- `assets/bow.png`
- `assets/target.png`
- `assets/hand_landmarker.task`

If the model file is missing, it is downloaded automatically. The visual art files are optional and the game falls back to built-in shapes if they are not present.

## Notes

- The game is tuned for a single hand.
- Targets respawn automatically when a round ends.
- Better lighting improves tracking stability.
- Keep your hand fully visible for the most reliable results.

## Troubleshooting

- If the application fails to start, verify that the required packages are installed in the same Python environment you are using to run it.
- If webcam access fails, close other applications that may already be using the camera.
- If hand tracking is slow on first launch, the model may still be downloading.
- If tracking is unstable, increase lighting and keep your hand centered in frame.
