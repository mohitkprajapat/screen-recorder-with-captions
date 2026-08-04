import cv2
from src.config import *

def review_keyframes(video_path, keyframes, fps, total_frames):
    """
    Displays each recorded key frame (a left/right click) one at a time and asks
    the user whether they'd like to add a caption, where it should sit, and how
    long the video should pause on that frame. Returns a list of decisions.
    """
    if not keyframes:
        return []

    cap = cv2.VideoCapture(video_path)
    decisions = []

    print(f"\n{len(keyframes)} key frame(s) captured. Reviewing each one now...")
    print("For each frame: type a caption and press Enter, or just press Enter to skip it.\n")

    for i, kf in enumerate(keyframes):
        idx = max(0, min(kf["frame_index"], total_frames - 1))
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        if not ok:
            continue

        window_name = f"Key frame {i + 1}/{len(keyframes)} - {kf['button']}"
        cv2.imshow(window_name, frame)
        cv2.waitKey(1)  # let the window actually render before we block on input()

        print(f"--- Key frame {i + 1}/{len(keyframes)} ({kf['button']} at {kf['pos']}) ---")
        text = input("Caption text (blank = skip this key frame): ").strip()

        if text:
            pos_choice = input("Position - [1] Top-left  [2] Bottom-center subtitle (default 2): ").strip()
            position = "top_left" if pos_choice == "1" else "bottom_center"

            dur_raw = input(
                f"Pause duration in seconds ({MIN_PAUSE_SECONDS:.0f}-{MAX_PAUSE_SECONDS:.0f}, "
                f"default {DEFAULT_PAUSE_SECONDS:.0f}): "
            ).strip()
            try:
                duration = float(dur_raw) if dur_raw else DEFAULT_PAUSE_SECONDS
            except ValueError:
                duration = DEFAULT_PAUSE_SECONDS
            duration = max(MIN_PAUSE_SECONDS, min(MAX_PAUSE_SECONDS, duration))

            decisions.append({
                "frame_index": idx,
                "text": text,
                "position": position,
                "duration": duration,
            })
            print(f"-> Will pause {duration:.1f}s with a {position.replace('_', ' ')} caption.\n")
        else:
            print("Skipped.\n")

        cv2.destroyWindow(window_name)

    cap.release()
    return decisions


# ---------------------------------------------------------------------------
# Drawing the caption box: black text on a translucent white box
# ---------------------------------------------------------------------------
def _wrap_text(text, font, font_scale, thickness, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        (tw, _), _ = cv2.getTextSize(trial, font, font_scale, thickness)
        if tw > max_width and current:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    return lines or [""]


def draw_caption(frame, text, position):
    h, w = frame.shape[:2]
    font = FONT
    font_scale = CAPTION_FONT_SCALE
    thickness = CAPTION_THICKNESS
    padding = CAPTION_PADDING

    max_text_width = int(w * 0.8) - padding * 2
    lines = _wrap_text(text, font, font_scale, thickness, max_text_width)

    line_height = cv2.getTextSize("Ag", font, font_scale, thickness)[0][1] + 14
    box_h = line_height * len(lines) + padding * 2
    box_w = max(cv2.getTextSize(line, font, font_scale, thickness)[0][0] for line in lines) + padding * 2
    box_w = min(box_w, w - 40)

    if position == "top_left":
        x0, y0 = 20, 20
    else:  # bottom_center, subtitle-style
        x0 = (w - box_w) // 2
        y0 = h - box_h - 40

    x1, y1 = x0 + box_w, y0 + box_h

    # Soft outer glow - a few expanding, increasingly-transparent rings behind the box
    glow_steps = 4
    for step in range(glow_steps, 0, -1):
        pad = int(CAPTION_GLOW_PAD * step / glow_steps)
        glow_alpha = 0.10 * (1 - (step - 1) / glow_steps)
        glow_overlay = frame.copy()
        cv2.rectangle(
            glow_overlay,
            (x0 - pad, y0 - pad),
            (x1 + pad, y1 + pad),
            CAPTION_GLOW_COLOR,
            -1,
        )
        cv2.addWeighted(glow_overlay, glow_alpha, frame, 1 - glow_alpha, 0, frame)

    overlay = frame.copy()
    cv2.rectangle(overlay, (x0, y0), (x1, y1), CAPTION_BOX_COLOR, -1)
    cv2.addWeighted(overlay, CAPTION_BOX_ALPHA, frame, 1 - CAPTION_BOX_ALPHA, 0, frame)

    # Accent border so the box visually pops against any background
    cv2.rectangle(frame, (x0, y0), (x1, y1), CAPTION_BORDER_COLOR, CAPTION_BORDER_THICKNESS, cv2.LINE_AA)

    ty = y0 + padding + line_height - 14
    for line in lines:
        (tw, _), _ = cv2.getTextSize(line, font, font_scale, thickness)
        tx = x0 + (box_w - tw) // 2
        cv2.putText(frame, line, (tx, ty), font, font_scale, CAPTION_TEXT_COLOR, thickness, cv2.LINE_AA)
        ty += line_height

    return frame