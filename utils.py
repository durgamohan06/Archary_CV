import math
import os

import cv2
import numpy as np


def clamp(value, minimum, maximum):
	return max(minimum, min(maximum, value))


def distance(point_a, point_b):
	return math.hypot(point_a[0] - point_b[0], point_a[1] - point_b[1])


def load_image(path, width=None, height=None):
	if not os.path.exists(path):
		return None

	image = cv2.imread(path, cv2.IMREAD_UNCHANGED)
	if image is None:
		return None

	if width is None and height is None:
		return image

	original_height, original_width = image.shape[:2]

	if width is None:
		scale = height / float(original_height)
		width = max(1, int(original_width * scale))
	elif height is None:
		scale = width / float(original_width)
		height = max(1, int(original_height * scale))

	return cv2.resize(image, (int(width), int(height)), interpolation=cv2.INTER_AREA)


def resize_keep_aspect(image, width=None, height=None):
	if image is None:
		return None

	original_height, original_width = image.shape[:2]

	if width is None and height is None:
		return image

	if width is None:
		scale = height / float(original_height)
		width = max(1, int(original_width * scale))
	elif height is None:
		scale = width / float(original_width)
		height = max(1, int(original_height * scale))

	return cv2.resize(image, (int(width), int(height)), interpolation=cv2.INTER_AREA)


def overlay_image(background, overlay, x, y):
	if overlay is None:
		return background

	background_height, background_width = background.shape[:2]
	overlay_height, overlay_width = overlay.shape[:2]

	x1 = int(x)
	y1 = int(y)
	x2 = x1 + overlay_width
	y2 = y1 + overlay_height

	if x2 <= 0 or y2 <= 0 or x1 >= background_width or y1 >= background_height:
		return background

	bg_x1 = max(0, x1)
	bg_y1 = max(0, y1)
	bg_x2 = min(background_width, x2)
	bg_y2 = min(background_height, y2)

	overlay_x1 = bg_x1 - x1
	overlay_y1 = bg_y1 - y1
	overlay_x2 = overlay_x1 + (bg_x2 - bg_x1)
	overlay_y2 = overlay_y1 + (bg_y2 - bg_y1)

	roi = background[bg_y1:bg_y2, bg_x1:bg_x2]
	sprite = overlay[overlay_y1:overlay_y2, overlay_x1:overlay_x2]

	if sprite.shape[2] == 4:
		alpha = sprite[:, :, 3] / 255.0
		alpha = alpha[..., None]
		color = sprite[:, :, :3].astype(np.float32)
		roi_float = roi.astype(np.float32)
		blended = color * alpha + roi_float * (1.0 - alpha)
		background[bg_y1:bg_y2, bg_x1:bg_x2] = blended.astype(np.uint8)
	else:
		background[bg_y1:bg_y2, bg_x1:bg_x2] = sprite[:, :, :3]

	return background


def create_background(width, height):
	top = np.array([26, 18, 40], dtype=np.float32)
	bottom = np.array([10, 10, 16], dtype=np.float32)
	gradient = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None, None]
	image = (top * (1.0 - gradient) + bottom * gradient).astype(np.uint8)
	image = np.repeat(image, width, axis=1)
	return image


def draw_glow_circle(image, center, radius, color, strength=0.3):
	overlay = image.copy()
	cv2.circle(overlay, center, radius, color, -1, cv2.LINE_AA)
	return cv2.addWeighted(overlay, strength, image, 1.0 - strength, 0.0)
