import threading
class SharedState:
    def __init__(self):
        self.lock = threading.Lock()
        self.annotations = []       # active overlays to draw (visual feedback while recording)
        self.press_pos = None
        self.press_time = None
        self.press_button = None
        self.running = True
        self.cursor_pos = None       # latest known (x, y) of the live cursor
        self.frame_count = 0         # number of frames written so far
        self.keyframes = []          # frames where a left/right click happened