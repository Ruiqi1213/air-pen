import cv2
import numpy as np


class Stroke:
    def __init__(self, color, thickness):
        self.color = color  # BGR tuple
        self.thickness = thickness
        self.points = []  # list of (x, y)


class DrawingEngine:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.strokes = []
        self._current_stroke = None
        self._ema_point = None  # smoothed point for EMA
        self._ema_alpha = 0.3

    def start_stroke(self, color, thickness):
        self._current_stroke = Stroke(color, thickness)
        self._ema_point = None

    def add_point(self, x, y):
        if self._ema_point is None:
            self._ema_point = (float(x), float(y))
        else:
            self._ema_point = (
                self._ema_alpha * x + (1 - self._ema_alpha) * self._ema_point[0],
                self._ema_alpha * y + (1 - self._ema_alpha) * self._ema_point[1],
            )
        if self._current_stroke is not None:
            self._current_stroke.points.append(self._ema_point)

    def end_stroke(self):
        if self._current_stroke is not None and len(self._current_stroke.points) > 1:
            self.strokes.append(self._current_stroke)
        self._current_stroke = None
        self._ema_point = None

    def clear(self):
        self.strokes.clear()
        self._current_stroke = None
        self._ema_point = None

    def render(self, canvas):
        """Draw all strokes onto the canvas (BGR numpy array)."""
        for stroke in self.strokes:
            pts = stroke.points
            if len(pts) < 2:
                continue
            for i in range(1, len(pts)):
                cv2.line(canvas,
                         (int(pts[i - 1][0]), int(pts[i - 1][1])),
                         (int(pts[i][0]), int(pts[i][1])),
                         stroke.color, stroke.thickness, cv2.LINE_AA)
