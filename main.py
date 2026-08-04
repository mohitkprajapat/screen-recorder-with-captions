import os
import cv2
from src.config import *
from src.state import SharedState
from src.event_utils import start_listeners
from src.recorder import record_screen
from src.render import render_final
from src.caption import review_keyframes
from src.utils import fix_windows_dpi_awareness


def main(filename):
    fix_windows_dpi_awareness()
    state = SharedState()
    mouse_listener, keyboard_listener = start_listeners(state)

    output_dir = OUTPUT_DIR
    os.makedirs(output_dir, exist_ok=True)
    raw_path = os.path.join(output_dir, f"{filename}_raw.mp4")
    final_path = os.path.join(output_dir, f"{filename}.mp4")
    fps = 12

    try:
        record_screen(raw_path, fps, 2, state)
    finally:
        state.running = False
        mouse_listener.stop()
        keyboard_listener.stop()

    total_frames = state.frame_count
    decisions = review_keyframes(raw_path, state.keyframes, fps, total_frames)
    cv2.destroyAllWindows()
    render_final(raw_path, final_path, decisions, fps)


if __name__ == "__main__":
    main("content_info_update")