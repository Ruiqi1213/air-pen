import numpy as np


class GestureState:
    DRAW = "draw"
    HOVER = "hover"
    CLEAR = "clear"


def _is_finger_extended(landmarks, tip_id, pip_id, wrist_id=0):
    """A finger is extended if tip is farther from wrist than pip is."""
    tip = np.array([landmarks[tip_id]["x"], landmarks[tip_id]["y"]])
    pip = np.array([landmarks[pip_id]["x"], landmarks[pip_id]["y"]])
    wrist = np.array([landmarks[wrist_id]["x"], landmarks[wrist_id]["y"]])
    tip_dist = np.linalg.norm(tip - wrist)
    pip_dist = np.linalg.norm(pip - wrist)
    return tip_dist > pip_dist * 1.1


class GestureRecognizer:
    """Classifies hand pose into DRAW, HOVER, or CLEAR."""

    def __init__(self):
        self._clear_frames = 0
        self._clear_threshold = 5

    def classify(self, landmarks):
        """Return gesture state string for a single hand's landmarks."""
        index_ext = _is_finger_extended(landmarks, 8, 6)   # index tip=8, pip=6
        middle_ext = _is_finger_extended(landmarks, 12, 10)  # middle tip=12, pip=10
        ring_ext = _is_finger_extended(landmarks, 16, 14)    # ring tip=16, pip=14
        pinky_ext = _is_finger_extended(landmarks, 20, 18)   # pinky tip=20, pip=18
        thumb_ext = _is_finger_extended(landmarks, 4, 2)     # thumb tip=4, ip=2

        extended_count = sum([index_ext, middle_ext, ring_ext, pinky_ext, thumb_ext])

        if extended_count <= 1:
            self._clear_frames += 1
            if self._clear_frames >= self._clear_threshold:
                return GestureState.CLEAR
            return GestureState.HOVER
        else:
            self._clear_frames = 0

        if index_ext and extended_count <= 3:
            return GestureState.DRAW

        return GestureState.HOVER
