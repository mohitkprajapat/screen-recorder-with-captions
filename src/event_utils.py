import time
from functools import partial
from pynput import mouse, keyboard
from src.config import *

def add_annotation(state, ann_type, pos, text, end_pos=None):
    with state.lock:
        state.annotations.append({
            "type": ann_type,
            "pos": pos,
            "end_pos": end_pos,
            "text": text,
            "start_time": time.time(),
        })


def add_keyframe(state, pos, label):
    """Record the (approximate) frame index at the moment of a left/right click press."""
    with state.lock:
        frame_index = state.frame_count
        state.keyframes.append({
            "frame_index": frame_index,
            "pos": pos,
            "button": label,
        })

def on_click(x, y, button, pressed, state):
    if pressed:
        state.press_pos = (int(x), int(y))
        state.press_time = time.time()
        state.press_button = button

        # Key frames only care about a left/right click *press* itself -
        # no need to wait and see whether it turns into a drag.
        if button == mouse.Button.left:
            add_keyframe(state, (int(x), int(y)), "Left Click")
        elif button == mouse.Button.right:
            add_keyframe(state, (int(x), int(y)), "Right Click")
        return

    # Button released
    if state.press_pos is None:
        return

    held_time = time.time() - state.press_time
    dx = x - state.press_pos[0]
    dy = y - state.press_pos[1]
    dist = (dx ** 2 + dy ** 2) ** 0.5

    if held_time >= DRAG_TIME_THRESHOLD and dist >= DRAG_DIST_THRESHOLD:
        add_annotation(state, "drag", state.press_pos, "Drag and Drop", end_pos=(int(x), int(y)))
    else:
        if button == mouse.Button.left:
            label = "Left Click"
        elif button == mouse.Button.right:
            label = "Right Click"
        else:
            label = "Middle Click"
        add_annotation(state, "click", (int(x), int(y)), label)

    state.press_pos = None
    state.press_time = None
    state.press_button = None


def on_scroll(x, y, dx, dy, state):
    label = "Scroll Up" if dy > 0 else "Scroll Down"
    add_annotation(state, "scroll", (int(x), int(y)), label)


def on_move(x, y, state):
    state.cursor_pos = (int(x), int(y))


def on_key_press(key, state):
    if key == keyboard.Key.esc:
        state.running = False
        return False  # stop the keyboard listener


def start_listeners(state):
    mouse_listener = mouse.Listener(
        on_click=partial(on_click, state=state),
        on_scroll=partial(on_scroll, state=state),
        on_move=partial(on_move, state=state),
    )
    keyboard_listener = keyboard.Listener(on_press=partial(on_key_press, state=state))
    mouse_listener.start()
    keyboard_listener.start()
    return mouse_listener, keyboard_listener