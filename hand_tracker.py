import os
import urllib.request

import cv2
import mediapipe as mp

from mediapipe.tasks.python.core.base_options import BaseOptions
from mediapipe.tasks.python.vision import HandLandmarker, HandLandmarkerOptions
from mediapipe.tasks.python.vision.core.vision_task_running_mode import VisionTaskRunningMode
from mediapipe.tasks.python.vision.core.image import Image, ImageFormat

from utils import distance


MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
MODEL_PATH = os.path.join("assets", "hand_landmarker.task")

class HandTracker:

    def __init__(self, max_num_hands=1):

        self.max_num_hands = max_num_hands
        self.model_path = self._ensure_model()
        self.hands = HandLandmarker.create_from_options(
            HandLandmarkerOptions(
                base_options=BaseOptions(model_asset_path=self.model_path),
                running_mode=VisionTaskRunningMode.VIDEO,
                num_hands=max_num_hands,
                min_hand_detection_confidence=0.7,
                min_hand_presence_confidence=0.7,
                min_tracking_confidence=0.7,
            )
        )

    def _ensure_model(self):
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

        if not os.path.exists(MODEL_PATH):
            urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)

        return MODEL_PATH

    def findHands(self, img):

        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        timestamp_ms = cv2.getTickCount() * 1000 // cv2.getTickFrequency()
        mp_image = Image(image_format=ImageFormat.SRGB, data=rgb)
        result = self.hands.detect_for_video(mp_image, int(timestamp_ms))

        lmList = []

        if result.hand_landmarks:

            hand = result.hand_landmarks[0]

            h, w, c = img.shape

            connections = [
                (0, 1), (1, 2), (2, 3), (3, 4),
                (0, 5), (5, 6), (6, 7), (7, 8),
                (5, 9), (9, 10), (10, 11), (11, 12),
                (9, 13), (13, 14), (14, 15), (15, 16),
                (13, 17), (17, 18), (18, 19), (19, 20),
                (0, 17),
            ]

            points = []
            for landmark in hand:
                cx = int(landmark.x * w)
                cy = int(landmark.y * h)
                points.append((cx, cy))
                cv2.circle(img, (cx, cy), 4, (0, 255, 255), -1, cv2.LINE_AA)

            for start, end in connections:
                if start < len(points) and end < len(points):
                    cv2.line(img, points[start], points[end], (0, 200, 120), 2, cv2.LINE_AA)

            lmList = points

        return img,lmList

    def pinch_distance(self, lmList):
        if len(lmList) <= 8:
            return None

        return distance(lmList[4], lmList[8])

    def pinch_state(self, lmList, threshold=35):
        pinch_distance = self.pinch_distance(lmList)
        if pinch_distance is None:
            return False, None

        return pinch_distance < threshold, pinch_distance