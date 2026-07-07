import random

import cv2

from utils import clamp, distance, overlay_image, resize_keep_aspect

class Target:

    def __init__(self, x, y, radius=34, points=100):

        self.x = x
        self.y = y
        self.r = radius
        self.points = points
        self.is_hit = False
        self.hit_timer = 0

    def respawn(self, bounds, forbidden_x=260):
        width, height = bounds
        self.r = random.choice([28, 32, 36, 40])
        self.points = int(160 - self.r * 1.3)
        self.x = random.randint(max(forbidden_x + 100, width // 2), width - 80)
        self.y = random.randint(110, height - 110)
        self.is_hit = False
        self.hit_timer = 0

    def update(self):
        if self.hit_timer > 0:
            self.hit_timer -= 1
            if self.hit_timer == 0:
                self.is_hit = False

    def collision(self,arrow):

        dx = self.x - arrow.tip_x
        dy = self.y - arrow.tip_y
        return (dx * dx + dy * dy) ** 0.5 <= self.r

    def hit_score(self, arrow):
        dx = self.x - arrow.tip_x
        dy = self.y - arrow.tip_y
        distance_from_center = (dx * dx + dy * dy) ** 0.5
        accuracy = 1.0 - clamp(distance_from_center / float(self.r), 0.0, 1.0)
        return max(10, int(self.points * (0.55 + accuracy * 0.45)))

    def mark_hit(self, timer=14):
        self.is_hit = True
        self.hit_timer = timer

    def draw(self, img, sprite=None):
        if sprite is not None:
            size = int(self.r * 3.4)
            scaled = resize_keep_aspect(sprite, width=size, height=size)
            overlay_image(img, scaled, int(self.x - scaled.shape[1] / 2), int(self.y - scaled.shape[0] / 2))
        else:
            cv2.circle(img, (int(self.x), int(self.y)), self.r + 18, (35, 35, 35), -1, cv2.LINE_AA)
            cv2.circle(img, (int(self.x), int(self.y)), self.r + 10, (20, 140, 240), -1, cv2.LINE_AA)
            cv2.circle(img, (int(self.x), int(self.y)), self.r, (0, 0, 220), -1, cv2.LINE_AA)
            cv2.circle(img, (int(self.x), int(self.y)), max(7, self.r // 3), (245, 245, 245), -1, cv2.LINE_AA)

        if self.is_hit:
            cv2.circle(img, (int(self.x), int(self.y)), self.r + 24, (60, 255, 255), 2, cv2.LINE_AA)

        return img