import cv2
from src.config import *
import numpy as np
from time import time

def draw_cursor(frame, monitor_offset, state):
    if not SHOW_CURSOR or state.cursor_pos is None:
        return frame

    ox, oy = monitor_offset
    x, y = state.cursor_pos[0] - ox, state.cursor_pos[1] - oy
    s = CURSOR_SIZE

    # Classic arrow-pointer shape, tip at (x, y)
    pts = np.array([
        [x, y],
        [x, y + int(s * 0.9)],
        [x + int(s * 0.22), y + int(s * 0.68)],
        [x + int(s * 0.38), y + int(s * 1.05)],
        [x + int(s * 0.55), y + int(s * 0.95)],
        [x + int(s * 0.38), y + int(s * 0.58)],
        [x + int(s * 0.72), y + int(s * 0.58)],
    ], dtype=np.int32)

    cv2.fillPoly(frame, [pts], CURSOR_FILL_COLOR)
    cv2.polylines(frame, [pts], isClosed=True, color=CURSOR_BORDER_COLOR, thickness=2, lineType=cv2.LINE_AA)
    return frame


def draw_annotations(frame, monitor_offset, state):
    ox, oy = monitor_offset
    now = time.time()

    with state.lock:
        alive = [a for a in state.annotations if now - a["start_time"] <= ANNOTATION_DURATION]
        state.annotations = alive
        anns = list(alive)

    for ann in anns:
        age = now - ann["start_time"]
        fade = max(0.0, 1.0 - age / ANNOTATION_DURATION)
        x, y = ann["pos"][0] - ox, ann["pos"][1] - oy

        if ann["type"] == "click":
            radius = int(CIRCLE_RADIUS * (1 + (1 - fade) * 0.6))
            overlay = frame.copy()
            cv2.circle(overlay, (x, y), radius, CIRCLE_COLOR, CIRCLE_THICKNESS)
            cv2.addWeighted(overlay, fade, frame, 1 - fade, 0, frame)
            cv2.putText(frame, ann["text"], (x + 32, y - 8), FONT, 1.0, TEXT_COLOR, 2, cv2.LINE_AA)

        elif ann["type"] == "scroll":
            alpha = fade
            overlay = frame.copy()
            cv2.putText(overlay, ann["text"], (x + 20, y), FONT, 1.1, TEXT_COLOR, 2, cv2.LINE_AA)
            cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

        elif ann["type"] == "drag":
            ex, ey = ann["end_pos"][0] - ox, ann["end_pos"][1] - oy
            overlay = frame.copy()
            cv2.circle(overlay, (x, y), CIRCLE_RADIUS, CIRCLE_COLOR, 2)
            cv2.circle(overlay, (ex, ey), CIRCLE_RADIUS, CIRCLE_COLOR, 2)
            cv2.arrowedLine(overlay, (x, y), (ex, ey), CIRCLE_COLOR, 2, tipLength=0.08)
            cv2.addWeighted(overlay, fade, frame, 1 - fade, 0, frame)
            cv2.putText(frame, ann["text"], (ex + 24, ey), FONT, 1.1, TEXT_COLOR, 2, cv2.LINE_AA)

    return frame