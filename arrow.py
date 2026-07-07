import math

import cv2
import numpy as np

from utils import clamp

class Arrow:

    def __init__(self):

        self.length = 110
        self.gravity = 0.45
        self.reset()

    def reset(self, x=160, y=360):
        self.tip_x = float(x)
        self.tip_y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.angle = 0.0
        self.state = "idle"
        self.anchor_x = float(x)
        self.anchor_y = float(y)
        self.pull_distance = 0.0
        self.power = 0.0

    def start_hold(self, anchor, tip):
        self.anchor_x = float(anchor[0])
        self.anchor_y = float(anchor[1])
        self.tip_x = float(tip[0])
        self.tip_y = float(tip[1])
        self.vx = 0.0
        self.vy = 0.0
        self.state = "holding"
        self.pull_distance = 0.0
        self.power = 0.0

    def update_hold(self, tip):
        self.tip_x = float(tip[0])
        self.tip_y = float(tip[1])

        dx = self.tip_x - self.anchor_x
        dy = self.tip_y - self.anchor_y
        self.pull_distance = math.hypot(dx, dy)
        self.angle = math.atan2(dy, dx) if self.pull_distance > 0 else 0.0

    def release(self, power_scale=0.35, minimum_speed=8.0, maximum_speed=28.0):
        dx = self.tip_x - self.anchor_x
        dy = self.tip_y - self.anchor_y
        distance = math.hypot(dx, dy)

        if distance < 1.0:
            return False

        speed = clamp(distance * power_scale, minimum_speed, maximum_speed)
        unit_x = dx / distance
        unit_y = dy / distance

        self.vx = unit_x * speed
        self.vy = unit_y * speed
        self.power = speed
        self.angle = math.atan2(self.vy, self.vx)
        self.state = "flying"
        return True

    def update(self):
        if self.state != "flying":
            return

        self.tip_x += self.vx
        self.tip_y += self.vy
        self.vy += self.gravity
        self.angle = math.atan2(self.vy, self.vx)

    def tip(self):
        return int(self.tip_x), int(self.tip_y)

    def tail(self):
        dx = math.cos(self.angle) * self.length
        dy = math.sin(self.angle) * self.length
        return int(self.tip_x - dx), int(self.tip_y - dy)

    def out_of_bounds(self, width, height, margin=80):
        return (
            self.tip_x < -margin
            or self.tip_x > width + margin
            or self.tip_y < -margin
            or self.tip_y > height + margin
        )

    def draw(self, img, color=(60, 170, 255), shaft_color=(32, 32, 32)):
        if self.state == "idle":
            return img

        tip = self.tip()
        tail = self.tail()

        cv2.line(img, tail, tip, shaft_color, 7, cv2.LINE_AA)
        cv2.line(img, tail, tip, color, 2, cv2.LINE_AA)

        angle = math.atan2(tip[1] - tail[1], tip[0] - tail[0])
        head_size = 18
        left = (
            int(tip[0] - math.cos(angle) * head_size - math.sin(angle) * head_size * 0.65),
            int(tip[1] - math.sin(angle) * head_size + math.cos(angle) * head_size * 0.65),
        )
        right = (
            int(tip[0] - math.cos(angle) * head_size + math.sin(angle) * head_size * 0.65),
            int(tip[1] - math.sin(angle) * head_size - math.cos(angle) * head_size * 0.65),
        )

        cv2.fillConvexPoly(img, np.array([tip, left, right], dtype=np.int32), color)

        fletching = int(self.length * 0.22)
        rear = (
            int(tail[0] + math.cos(angle) * fletching),
            int(tail[1] + math.sin(angle) * fletching),
        )
        cv2.line(img, tail, rear, (230, 220, 200), 5, cv2.LINE_AA)

        wing_left = (
            int(tail[0] + math.cos(angle) * 8 - math.sin(angle) * 16),
            int(tail[1] + math.sin(angle) * 8 + math.cos(angle) * 16),
        )
        wing_right = (
            int(tail[0] + math.cos(angle) * 8 + math.sin(angle) * 16),
            int(tail[1] + math.sin(angle) * 8 - math.cos(angle) * 16),
        )
        cv2.line(img, tail, wing_left, (240, 180, 70), 4, cv2.LINE_AA)
        cv2.line(img, tail, wing_right, (240, 180, 70), 4, cv2.LINE_AA)

        return img