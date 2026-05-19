import mediapipe as mp
import cv2
import numpy as np


class HandTracker:
    def __init__(self, static_image_mode=False, max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.5):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=static_image_mode,
            max_num_hands=max_num_hands,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.results = None

    def get_landmarks(self, frame):
        """Return list of hand landmark dicts, or empty list if no hands detected.
        Each landmark dict has keys: id, x, y (pixel coords), nx, ny (normalized 0-1).
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(rgb)
        hands = []

        if self.results.multi_hand_landmarks:
            h, w = frame.shape[:2]
            for hand_landmarks in self.results.multi_hand_landmarks:
                landmarks = []
                for idx, lm in enumerate(hand_landmarks.landmark):
                    landmarks.append({
                        "id": idx,
                        "nx": lm.x,
                        "ny": lm.y,
                        "x": int(lm.x * w),
                        "y": int(lm.y * h),
                    })
                hands.append(landmarks)
        return hands

    def draw_landmarks(self, frame):
        """Draw hand landmarks on frame for debugging."""
        if self.results and self.results.multi_hand_landmarks:
            for hand_landmarks in self.results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS,
                    self.mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                    self.mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2),
                )
        return frame

    def close(self):
        self.hands.close()
