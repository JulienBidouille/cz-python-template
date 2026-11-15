"""cz.py - mini CardputerZero library (screen + keyboard), no external dependency.

- Screen   : writes a Pillow image to the framebuffer (/dev/fb0, 320x170, RGB565)
- Keyboard : reads keys through raw evdev (/dev/input/cardputer-zero-internal)
- font()   : loads a DejaVu font (or Pillow's default font)

Environment variables useful for testing elsewhere:
  CZ_FB=/path/to/file   CZ_KBD=/dev/input/eventX
"""
import os
import struct
import select

try:  # missing on Windows: only the preview (--screenshot) works there
    import fcntl
except ImportError:
    fcntl = None

import numpy as np
from PIL import Image, ImageFont

W, H = 320, 170
FB_DEV = os.environ.get("CZ_FB", "/dev/fb0")
KBD_DEV = os.environ.get("CZ_KBD", "/dev/input/cardputer-zero-internal")

# Most useful Linux key codes (input-event-codes.h)
KEY_ESC, KEY_BACKSPACE, KEY_TAB, KEY_ENTER, KEY_SPACE = 1, 14, 15, 28, 57
KEY_GRAVE = 41
KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT = 103, 108, 105, 106
KEY_SEMICOLON, KEY_DOT, KEY_COMMA, KEY_SLASH = 39, 52, 51, 53

UP_KEYS = {KEY_UP, KEY_SEMICOLON}
DOWN_KEYS = {KEY_DOWN, KEY_DOT}
LEFT_KEYS = {KEY_LEFT, KEY_COMMA}
RIGHT_KEYS = {KEY_RIGHT, KEY_SLASH}
OK_KEYS = {KEY_ENTER}
BACK_KEYS = {KEY_ESC, KEY_GRAVE, KEY_BACKSPACE}

_EV_KEY = 1
_EVENT_FMT = "llHHi"  # struct input_event on aarch64 (24 bytes)
_EVENT_SIZE = struct.calcsize(_EVENT_FMT)
_EVIOCGRAB = 0x40044590


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for d in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/dejavu/"):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


class Screen:
    """Displays a 320x170 image on the LCD."""

    def __init__(self, path=FB_DEV):
        self.fb = open(path, "r+b", buffering=0) if path else None

    def show(self, img):
        if not self.fb:
            return
        a = np.asarray(img.convert("RGB"), dtype=np.uint16)
        rgb565 = ((a[..., 0] >> 3) << 11) | ((a[..., 1] >> 2) << 5) | (a[..., 2] >> 3)
        self.fb.seek(0)
        self.fb.write(rgb565.astype("<u2").tobytes())

    def clear(self):
        self.show(Image.new("RGB", (W, H), (0, 0, 0)))

    def close(self):
        if self.fb:
            self.fb.close()
            self.fb = None


class Keyboard:
    """Reads the built-in keyboard. Grabs it exclusively (the launcher doesn't see our keys)."""

    def __init__(self, path=KBD_DEV):
        self.fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        try:
            fcntl.ioctl(self.fd, _EVIOCGRAB, 1)
            self.grabbed = True
        except OSError:
            self.grabbed = False

    def read(self, timeout=None):
        """Waits at most `timeout` seconds; returns the list of pressed/repeated key codes."""
        keys = []
        r, _, _ = select.select([self.fd], [], [], timeout)
        if not r:
            return keys
        try:
            data = os.read(self.fd, _EVENT_SIZE * 64)
        except BlockingIOError:
            return keys
        for i in range(0, len(data) - _EVENT_SIZE + 1, _EVENT_SIZE):
            _, _, etype, code, value = struct.unpack_from(_EVENT_FMT, data, i)
            if etype == _EV_KEY and value in (1, 2):  # 1=press, 2=repeat
                keys.append(code)
        return keys

    def close(self):
        if self.grabbed:
            try:
                fcntl.ioctl(self.fd, _EVIOCGRAB, 0)
            except OSError:
                pass
        os.close(self.fd)


class App:
    """App base class: override draw() and on_key(). Return False from on_key to quit."""

    fps_timeout = 1.0  # auto refresh (s) even without a key press

    def draw(self):  # -> Image 320x170
        raise NotImplementedError

    def on_key(self, code):  # -> bool (keep running?)
        return code not in BACK_KEYS

    def run(self):
        screen, kbd = Screen(), Keyboard()
        try:
            running = True
            while running:
                screen.show(self.draw())
                for code in kbd.read(self.fps_timeout):
                    if not self.on_key(code):
                        running = False
                        break
        finally:
            kbd.close()
            screen.clear()
            screen.close()
