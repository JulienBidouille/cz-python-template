"""cz.py - mini bibliotheque CardputerZero (ecran + clavier), sans dependance externe.

- Screen   : ecrit une image Pillow dans le framebuffer (/dev/fb0, 320x170, RGB565)
- Keyboard : lit les touches via evdev brut (/dev/input/cardputer-zero-internal)
- font()   : charge une police DejaVu (ou la police par defaut de Pillow)

Variables d'environnement utiles pour tester ailleurs :
  CZ_FB=/chemin/vers/fichier   CZ_KBD=/dev/input/eventX
"""
import os
import struct
import select

try:  # absent sous Windows : seul l'apercu (--screenshot) y fonctionne
    import fcntl
except ImportError:
    fcntl = None

import numpy as np
from PIL import Image, ImageFont

W, H = 320, 170
FB_DEV = os.environ.get("CZ_FB", "/dev/fb0")
KBD_DEV = os.environ.get("CZ_KBD", "/dev/input/cardputer-zero-internal")

# Codes touches Linux (input-event-codes.h) les plus utiles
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
_EVENT_FMT = "llHHi"  # struct input_event sur aarch64 (24 octets)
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
    """Affiche une image 320x170 sur l'ecran LCD."""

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
    """Lit le clavier interne. Prend l'exclusivite (le lanceur ne voit pas nos touches)."""

    def __init__(self, path=KBD_DEV):
        self.fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        try:
            fcntl.ioctl(self.fd, _EVIOCGRAB, 1)
            self.grabbed = True
        except OSError:
            self.grabbed = False

    def read(self, timeout=None):
        """Attend au plus `timeout` secondes; renvoie la liste des codes appuyes/repetes."""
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
            if etype == _EV_KEY and value in (1, 2):  # 1=appui, 2=repetition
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
    """Base d'appli : surcharge draw() et on_key(). Retourne False dans on_key pour quitter."""

    fps_timeout = 1.0  # rafraichissement auto (s) meme sans touche

    def draw(self):  # -> Image 320x170
        raise NotImplementedError

    def on_key(self, code):  # -> bool (continuer ?)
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
