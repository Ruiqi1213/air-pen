import cv2
import numpy as np
from hand_tracker import HandTracker
from gesture_recognizer import GestureRecognizer, GestureState
from drawing_engine import DrawingEngine
from ui_renderer import UIRenderer


def draw_cursor(frame, x, y, color, size=8):
    """Draw a pulsing cursor ring at the drawing position."""
    cv2.circle(frame, (x, y), size, color, 2)
    cv2.circle(frame, (x, y), size // 2, color, 2)
    cv2.line(frame, (x - size - 4, y), (x + size + 4, y), color, 1)
    cv2.line(frame, (x, y - size - 4), (x, y + size + 4), color, 1)


def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Cannot open webcam.")
        return

    tracker = HandTracker(max_num_hands=1, min_detection_confidence=0.7)
    recognizer = GestureRecognizer()
    ui = UIRenderer()

    frame_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    engine = DrawingEngine(frame_w, frame_h)

    cv2.namedWindow("AirPen")
    cv2.setMouseCallback("AirPen", lambda event, x, y, *_: ui.handle_click(x, y) if event == cv2.EVENT_LBUTTONDOWN else None)

    prev_state = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)

        hands = tracker.get_landmarks(frame)

        # Canvas: dark background
        canvas = np.zeros((frame_h, frame_w, 3), dtype=np.uint8)

        # Determine gesture state
        state = GestureState.HOVER
        index_tip = None

        if hands:
            landmarks = hands[0]
            state = recognizer.classify(landmarks)
            index_tip = (landmarks[8]["x"], landmarks[8]["y"])

        # Handle state transitions & drawing
        if state == GestureState.CLEAR:
            if prev_state != GestureState.CLEAR:
                engine.clear()
                print("[AirPen] Canvas cleared.")

        elif state == GestureState.DRAW:
            if prev_state != GestureState.DRAW:
                engine.start_stroke(ui.current_color, ui.brush_size)
            if index_tip:
                engine.add_point(index_tip[0], index_tip[1])

        else:  # HOVER
            if prev_state == GestureState.DRAW:
                engine.end_stroke()

        prev_state = state

        # Render strokes onto canvas
        engine.render(canvas)

        # Blend canvas with camera feed (30% camera, 70% canvas)
        alpha = 0.3
        blended = cv2.addWeighted(frame, alpha, canvas, 1 - alpha, 0)
        # Draw full-opacity canvas on the non-toolbar area
        bar_h = ui.bar_height
        blended[bar_h:, :] = cv2.addWeighted(frame[bar_h:, :], alpha, canvas[bar_h:, :], 1 - alpha, 0)

        # Draw cursor
        if index_tip and state == GestureState.DRAW:
            draw_cursor(blended, index_tip[0], index_tip[1], ui.current_color)

        # Render UI toolbar
        ui.render(blended)

        # Status label
        status_text = f"State: {state.upper()}"
        status_color = (0, 255, 0) if state == GestureState.DRAW else (200, 200, 200)
        cv2.putText(blended, status_text, (12, ui.bar_height + 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, status_color, 1)

        cv2.imshow("AirPen", blended)

        key = cv2.waitKey(1) & 0xFF
        if key == 27:  # ESC
            break
        result = ui.handle_key(key)
        if result == "clear":
            engine.clear()
            print("[AirPen] Canvas cleared.")

    cap.release()
    cv2.destroyAllWindows()
    tracker.close()


if __name__ == "__main__":
    main()
