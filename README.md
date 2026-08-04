# screen-grab

A Python tool for recording annotated screen-capture walkthroughs on Windows.
It records your screen while tracking mouse clicks, drags, and scrolls, draws
live visual feedback (cursor marker, click rings, drag arrows) onto the
recording, then lets you review each click as a "key frame" and attach an
optional caption/pause before rendering a final, WhatsApp/browser-friendly
H.264 MP4.

## How it works

1. **Record** (`src/recorder.py`) - captures the screen via `mss` at a fixed
   FPS and writes frames with `opencv-python`, while a background listener
   (`src/event_utils.py`, via `pynput`) tracks mouse clicks/drags/scrolls and
   the live cursor position. Press **ESC** to stop recording.
2. **Annotate live** (`src/animation.py`) - each click, drag, or scroll is
   drawn as a fading overlay on top of the frames as they're captured, and
   every left/right click is also stored as a "key frame" for the next step.
3. **Review key frames** (`src/caption.py`) - after recording stops, each key
   frame is shown in a window and you're prompted (in the terminal) to
   optionally add a caption, choose its position (top-left or bottom-center
   subtitle), and set how long the video should pause on that frame.
4. **Render** (`src/render.py`) - captions are burned into the video at the
   chosen key frames with the requested pause duration, then the result is
   re-encoded to H.264/yuv420p via `ffmpeg` for broad compatibility. If
   `ffmpeg` isn't available, the raw (mp4v) output is used instead.

Output videos are written to the `Video Summary/` directory.

## Requirements

- Windows (DPI-awareness fix and `mss` monitor indexing are Windows-oriented)
- Python >= 3.11
- [`ffmpeg`](https://ffmpeg.org/) on `PATH` (optional, but recommended for
  compatible output - e.g. `winget install ffmpeg`)

Dependencies are managed with [`uv`](https://docs.astral.sh/uv/) and listed
in `pyproject.toml`: `opencv-python`, `mss`, `numpy`, `pillow`, `pyautogui`,
`pynput`, `groq`, `dotenv`.

## Setup

```bash
uv sync
```

## Usage

Run the recorder:

```bash
uv run main.py
```

- Recording starts immediately and captures monitor index 2 (see
  `record_screen(..., monitor_index=2, ...)` in [main.py](main.py)) at 12 FPS.
- Perform the actions you want to demo. Clicks, drags, and scrolls are
  annotated live on screen.
- Press **ESC** to stop recording.
- For each recorded left/right click, you'll be prompted in the terminal to
  add an optional caption, choose its placement, and set a pause duration.
- The final video is saved to `Video Summary/<name>.mp4`.

The output filename is set via the `main("content_info_update")` call at the
bottom of [main.py](main.py) - change this to name your recording.

## Configuration

Tunable constants (colors, sizes, timing thresholds, caption styling, output
directory) live in [src/config.py](src/config.py).

## Project structure

```
main.py              Entry point - wires recording, review, and rendering together
src/
  config.py           Tunable constants (colors, thresholds, output dir)
  state.py             SharedState - thread-safe state shared between recorder and listeners
  event_utils.py      pynput mouse/keyboard listeners, annotation & key-frame capture
  recorder.py          Screen capture loop (mss + OpenCV VideoWriter)
  animation.py         Drawing of live overlays (cursor, click rings, drag arrows)
  caption.py            Key-frame review UI and caption box rendering
  render.py             Assembles pauses/captions and re-encodes to H.264
  utils.py               Windows DPI-awareness helper
notebooks/            Jupyter notebook(s) used for prototyping
Video Summary/         Output directory for rendered recordings
```
