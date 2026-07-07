import math
import random
import time

import cv2

from arrow import Arrow
from hand_tracker import HandTracker
from target import Target
from utils import create_background, draw_glow_circle, load_image, overlay_image, resize_keep_aspect


class Particle:

    def __init__(self, x, y, color, velocity):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(velocity[0])
        self.vy = float(velocity[1])
        self.color = color
        self.life = random.randint(16, 30)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.96
        self.vy *= 0.96
        self.vy += 0.18
        self.life -= 1

    def draw(self, img):
        if self.life > 0:
            cv2.circle(img, (int(self.x), int(self.y)), 3, self.color, -1, cv2.LINE_AA)

    @property
    def alive(self):
        return self.life > 0


class ArcheryGame:

    def __init__(self):
        self.cap = cv2.VideoCapture(0)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        self.tracker = HandTracker()
        self.arrow = Arrow()

        self.frame_width = 1280
        self.frame_height = 720
        self.bow_anchor = (180, 365)

        self.total_arrows = 5
        self.arrows_remaining = self.total_arrows
        self.score = 0
        self.round_number = 1
        self.round_reset_at = None

        self.is_pinch = False
        self.holding = False

        self.particles = []

        assets_dir = "assets"
        self.bow_sprite = load_image(f"{assets_dir}/bow.png")
        self.target_sprite = load_image(f"{assets_dir}/target.png")

        self.targets = [
            Target(900, 180, radius=36, points=100),
            Target(1080, 360, radius=32, points=120),
            Target(930, 560, radius=40, points=90),
        ]

    def reset_round(self):
        for target in self.targets:
            target.respawn((self.frame_width, self.frame_height), forbidden_x=260)

        self.arrows_remaining = self.total_arrows
        self.round_number += 1
        self.round_reset_at = None
        self.arrow.reset(*self.bow_anchor)
        self.holding = False
        self.is_pinch = False

    def spawn_hit_effect(self, x, y, amount=16):
        for _ in range(amount):
            angle = random.uniform(0.0, math.tau)
            speed = random.uniform(1.5, 6.0)
            velocity = (math.cos(angle) * speed, math.sin(angle) * speed)
            color = random.choice([
                (0, 255, 255),
                (0, 170, 255),
                (255, 255, 255),
                (80, 220, 255),
            ])
            self.particles.append(Particle(x, y, color, velocity))

    def update_particles(self, frame):
        next_particles = []
        for particle in self.particles:
            particle.update()
            particle.draw(frame)
            if particle.alive:
                next_particles.append(particle)
        self.particles = next_particles

    def draw_hud(self, frame):
        cv2.rectangle(frame, (18, 16), (360, 128), (0, 0, 0), -1)
        cv2.rectangle(frame, (18, 16), (360, 128), (255, 255, 255), 1)

        cv2.putText(frame, f"Score: {self.score}", (34, 52), cv2.FONT_HERSHEY_SIMPLEX, 0.95, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.putText(frame, f"Arrows: {self.arrows_remaining}", (34, 86), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (0, 220, 255), 2, cv2.LINE_AA)
        cv2.putText(frame, f"Round: {self.round_number}", (34, 116), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 190, 90), 2, cv2.LINE_AA)

    def draw_bow(self, frame):
        if self.bow_sprite is not None:
            bow = resize_keep_aspect(self.bow_sprite, height=360)
            overlay_image(frame, bow, 24, int(self.bow_anchor[1] - bow.shape[0] / 2))
        else:
            cv2.ellipse(frame, self.bow_anchor, (130, 210), 0, -35, 35, (120, 80, 40), 18, cv2.LINE_AA)

        cv2.circle(frame, self.bow_anchor, 12, (20, 20, 20), -1, cv2.LINE_AA)
        cv2.circle(frame, self.bow_anchor, 8, (0, 220, 255), -1, cv2.LINE_AA)

    def draw_string(self, frame, index_point):
        cv2.line(frame, self.bow_anchor, index_point, (220, 220, 220), 2, cv2.LINE_AA)
        mid_x = int((self.bow_anchor[0] + index_point[0]) / 2)
        mid_y = int((self.bow_anchor[1] + index_point[1]) / 2)
        cv2.line(frame, self.bow_anchor, (mid_x, mid_y), (240, 240, 240), 1, cv2.LINE_AA)

    def run(self):
        while True:
            success, frame = self.cap.read()
            if not success:
                frame = create_background(self.frame_width, self.frame_height)
            else:
                frame = cv2.flip(frame, 1)
                frame = cv2.resize(frame, (self.frame_width, self.frame_height))

            frame, landmarks = self.tracker.findHands(frame)

            pinch_detected = False
            pinch_distance = None
            index_point = None

            if landmarks:
                pinch_detected, pinch_distance = self.tracker.pinch_state(landmarks, threshold=34)
                index_point = landmarks[8]

                if pinch_detected and not self.is_pinch and self.arrows_remaining > 0 and self.arrow.state != "flying":
                    self.holding = True
                    self.arrow.start_hold(self.bow_anchor, index_point)

                if pinch_detected and self.holding:
                    self.arrow.update_hold(index_point)

                if not pinch_detected and self.is_pinch and self.holding:
                    launched = self.arrow.release(power_scale=0.36, minimum_speed=8.0, maximum_speed=30.0)
                    self.holding = False
                    if launched:
                        self.arrows_remaining = max(0, self.arrows_remaining - 1)
                    if self.arrows_remaining == 0 and self.arrow.state != "flying":
                        self.round_reset_at = time.time()

            self.is_pinch = pinch_detected

            if self.arrow.state == "flying":
                self.arrow.update()

                for target in self.targets:
                    if target.collision(self.arrow):
                        hit_points = target.hit_score(self.arrow)
                        self.score += hit_points
                        target.mark_hit()
                        self.spawn_hit_effect(target.x, target.y, amount=18)

                        self.arrow.reset(*self.bow_anchor)
                        self.arrow.state = "idle"
                        break

                if self.arrow.state == "flying" and self.arrow.out_of_bounds(self.frame_width, self.frame_height):
                    self.arrow.reset(*self.bow_anchor)
                    self.arrow.state = "idle"

                if self.arrows_remaining == 0 and self.arrow.state != "flying" and self.round_reset_at is None:
                    self.round_reset_at = time.time()

            for target in self.targets:
                target.update()

            if self.round_reset_at is not None and time.time() - self.round_reset_at > 2.0:
                self.reset_round()

            frame = draw_glow_circle(frame, self.bow_anchor, 240, (40, 30, 120), strength=0.16)
            self.draw_bow(frame)

            for target in self.targets:
                target.draw(frame, self.target_sprite)

            if self.holding and index_point is not None:
                self.draw_string(frame, index_point)

            if self.arrow.state in ("holding", "flying"):
                self.arrow.draw(frame)

            self.update_particles(frame)
            self.draw_hud(frame)

            if pinch_distance is not None:
                cv2.putText(frame, f"Pinch: {int(pinch_distance)}", (34, 154), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (200, 200, 200), 2, cv2.LINE_AA)

            if self.arrows_remaining == 0 and self.arrow.state != "flying":
                cv2.putText(frame, "Round complete - resetting", (430, 56), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)

            cv2.imshow("Gesture Archery", frame)

            if cv2.waitKey(1) & 255 == 27:
                break

        self.cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    ArcheryGame().run()