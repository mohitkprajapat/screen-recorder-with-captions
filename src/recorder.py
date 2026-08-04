import mss
import cv2
import numpy as np
from time import time
from src.animation import draw_annotations, draw_cursor


def record_screen(output_path, fps, monitor_index, state):
    with mss.MSS() as sct:
        monitor = sct.monitors[monitor_index]
        width, height = monitor["width"], monitor["height"]
        offset = (monitor["left"], monitor["top"])

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        if not writer.isOpened():
            raise RuntimeError("Could not open video writer. Try a different output extension (.avi/.mp4).")

        frame_interval = 1.0 / fps
        print(f"Recording -> {output_path}  ({width}x{height} @ {fps}fps)")
        print("Press ESC to stop (or Ctrl+C in this terminal).")

        try:
            while state.running:
                loop_start = time.time()

                sct_img = sct.grab(monitor)
                frame = np.array(sct_img)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

                frame = draw_annotations(frame, offset, state)
                frame = draw_cursor(frame, offset, state)
                writer.write(frame)

                with state.lock:
                    state.frame_count += 1

                elapsed = time.time() - loop_start
                remaining = frame_interval - elapsed
                if remaining > 0:
                    time.sleep(remaining)
        except KeyboardInterrupt:
            pass
        finally:
            writer.release()
            print("Recording saved.")