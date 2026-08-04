import cv2
# ---------------------------------------------------------------------------
# Configuration (tweak as you like)
# ---------------------------------------------------------------------------
CIRCLE_COLOR = (0, 255, 255)      # BGR -> yellow
TEXT_COLOR = (0, 255, 255)        # yellow
FONT = cv2.FONT_HERSHEY_SIMPLEX
CIRCLE_RADIUS = 28
CIRCLE_THICKNESS = 3
ANNOTATION_DURATION = 1.17        # seconds an overlay stays visible (fades out)

DRAG_TIME_THRESHOLD = 0.25        # hold longer than this...
DRAG_DIST_THRESHOLD = 12          # ...and move further than this (px) = drag

SHOW_CURSOR = True                # draw a marker that follows the live cursor
CURSOR_SIZE = 18                   # size (px) of the drawn cursor pointer
CURSOR_FILL_COLOR = (255, 255, 255)   # white fill
CURSOR_BORDER_COLOR = (0, 0, 0)        # black outline for contrast on any background

# Subtitle/caption box shown when reviewing key frames afterwards
CAPTION_FONT_SCALE = 1.3
CAPTION_THICKNESS = 3
CAPTION_TEXT_COLOR = (0, 0, 0)          # black text
CAPTION_BOX_COLOR = (255, 255, 255)     # white box
CAPTION_BOX_ALPHA = 0.85                # translucency of the box
CAPTION_PADDING = 22
CAPTION_BORDER_COLOR = (0, 140, 255)    # BGR -> orange accent border, draws the eye
CAPTION_BORDER_THICKNESS = 4
CAPTION_GLOW_COLOR = (0, 140, 255)      # matches the border, used for the soft outer glow
CAPTION_GLOW_PAD = 10                   # how far the glow extends past the border
DEFAULT_PAUSE_SECONDS = 3.0
MIN_PAUSE_SECONDS = 2.0
MAX_PAUSE_SECONDS = 5.0


OUTPUT_DIR = "Video Summary"