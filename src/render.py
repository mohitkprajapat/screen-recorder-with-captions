import cv2
from src.caption import draw_caption
import shutil
import os
import subprocess

def _assemble_with_pauses(raw_path, assembled_path, decisions, fps):
    """
    Writes an intermediate video (still mp4v, since that's what OpenCV's
    VideoWriter can reliably produce cross-platform) with captions burned in
    and key frames held for their chosen pause duration.
    """
    cap = cv2.VideoCapture(raw_path)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(assembled_path, fourcc, fps, (width, height))

    decisions_by_frame = {d["frame_index"]: d for d in decisions}

    print("\nAssembling video with pauses...")
    idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break

        writer.write(frame)

        decision = decisions_by_frame.get(idx)
        if decision is not None:
            captioned = draw_caption(frame.copy(), decision["text"], decision["position"])
            pause_frames = max(1, int(round(decision["duration"] * fps)))
            for _ in range(pause_frames):
                writer.write(captioned)

        idx += 1

    cap.release()
    writer.release()


def _reencode_to_h264(input_path, output_path):
    """
    Re-encodes input_path to H.264/yuv420p using ffmpeg, which is the codec
    WhatsApp, browsers, and most phones actually support (unlike the mp4v
    codec OpenCV's VideoWriter produces on Windows). Requires ffmpeg to be
    installed and on PATH. Returns True on success.
    """
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path is None:
        print(
            "\nWARNING: ffmpeg not found on PATH - could not convert to H.264.\n"
            "Install it (e.g. 'winget install ffmpeg') and re-run, or the output "
            "video may not upload to WhatsApp and similar apps.\n"
            "Falling back to the unconverted (mp4v) file."
        )
        return False

    cmd = [
        ffmpeg_path, "-y",
        "-i", input_path,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", "20",
        "-c:a", "aac",
        output_path,
    ]
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        return True
    except subprocess.CalledProcessError as exc:
        print(f"\nWARNING: ffmpeg re-encode failed:\n{exc.stderr}")
        return False


def render_final(raw_path, final_path, decisions, fps):
    assembled_path = final_path + ".assembled.mp4"

    if not decisions:
        # Nothing to insert, so we only need to re-encode the raw recording.
        assembled_path = raw_path
    else:
        _assemble_with_pauses(raw_path, assembled_path, decisions, fps)

    print("Converting to H.264 for maximum compatibility (WhatsApp, phones, browsers)...")
    converted = _reencode_to_h264(assembled_path, final_path)

    if not converted:
        # ffmpeg unavailable or failed - fall back to the assembled mp4v file
        # so the user still gets a playable video.
        shutil.copyfile(assembled_path, final_path)

    if assembled_path != raw_path and os.path.exists(assembled_path):
        os.remove(assembled_path)

    print(f"Final video saved -> {final_path}")