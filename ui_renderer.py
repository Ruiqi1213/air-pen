import cv2
import numpy as np


class UIRenderer:
    """Toolbar overlay rendered on top of the output frame."""

    COLORS = {
        "1": ((0, 0, 255), "Red"),
        "2": ((0, 255, 0), "Green"),
        "3": ((255, 0, 0), "Blue"),
        "4": ((0, 0, 0), "Black"),
        "5": ((255, 255, 255), "White"),
    }

    def __init__(self):
        self.current_color = (0, 0, 255)  # BGR Red by default
        self.brush_size = 4
        self._bar_height = 60
        self._color_swatches = []  # list of (x1, y1, x2, y2, color_tuple)

    @property
    def bar_height(self):
        return self._bar_height

    def handle_click(self, x, y):
        """Process mouse click at (x, y). Return True if handled."""
        for (sx1, sy1, sx2, sy2, color) in self._color_swatches:
            if sx1 <= x <= sx2 and sy1 <= y <= sy2:
                self.current_color = color
                return True
        return False

    def handle_key(self, key):
        """Process keyboard input. Return True if handled."""
        key_char = chr(key & 0xFF).lower() if key != -1 else ""
        if key_char in self.COLORS:
            self.current_color = self.COLORS[key_char][0]
            return True
        if key_char == "c":
            return "clear"
        if key_char in ("=", "+"):
            self.brush_size = min(20, self.brush_size + 1)
            return True
        if key_char == "-":
            self.brush_size = max(1, self.brush_size - 1)
            return True
        return False

    def render(self, frame):
        """Draw toolbar onto the frame in-place."""
        h, w = frame.shape[:2]
        bar = self._bar_height

        # Background bar
        cv2.rectangle(frame, (0, 0), (w, bar), (50, 50, 50), -1)
        cv2.line(frame, (0, bar), (w, bar), (80, 80, 80), 1)

        # Color swatches
        self._color_swatches.clear()
        x0 = 12
        for key, (color, name) in self.COLORS.items():
            y0 = 10
            size = 36
            x1, y1, x2, y2 = x0, y0, x0 + size, y0 + size
            self._color_swatches.append((x1, y1, x2, y2, color))
            # Draw swatch
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, -1)
            if color == self.current_color:
                cv2.rectangle(frame, (x1 - 2, y1 - 2), (x2 + 2, y2 + 2), (255, 255, 255), 2)
            cv2.putText(frame, key, (x1 + 14, y1 + 56), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
            x0 = x2 + 10

        # Brush size controls
        bx = x0 + 20
        cv2.putText(frame, f"Brush: {self.brush_size}", (bx, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (220, 220, 220), 1)
        cv2.putText(frame, "[-]/[+]", (bx, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (150, 150, 150), 1)

        # Clear button
        cx = w - 100
        cv2.rectangle(frame, (cx, 12), (cx + 80, 44), (60, 60, 150), -1)
        cv2.putText(frame, "CLEAR (C)", (cx + 4, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        # Current gesture hint
        cv2.putText(frame, "DRAW: point  |  HOVER: open hand  |  CLEAR: fist",
                    (12, h - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (180, 180, 180), 1)
