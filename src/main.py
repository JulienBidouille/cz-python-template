#!/usr/bin/env python3
"""Point d'entree de l'appli. Remplace ce contenu par ton appli.

Exemple : un ecran avec un compteur (haut/bas) et la derniere touche appuyee.
Echap pour quitter (retour au lanceur).

Apercu sans Cardputer :  python3 src/main.py --screenshot apercu.png
"""
import sys
import time

from PIL import Image, ImageDraw

import cz

BG = (12, 14, 24)
FG = (230, 232, 240)
DIM = (120, 126, 150)
ACCENT = (255, 140, 40)

F_TITLE = cz.font(18, bold=True)
F_BIG = cz.font(40, bold=True)
F_SMALL = cz.font(12)


class MyApp(cz.App):
    def __init__(self):
        self.count = 0
        self.last = None

    def draw(self):
        img = Image.new("RGB", (cz.W, cz.H), BG)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, cz.W, 24], fill=(24, 28, 44))
        d.text((8, 3), "Mon App", font=F_TITLE, fill=ACCENT)
        d.text((cz.W - 8, 6), time.strftime("%H:%M"), font=F_SMALL, fill=DIM, anchor="ra")
        d.text((cz.W // 2, 80), str(self.count), font=F_BIG, fill=FG, anchor="mm")
        last = f"derniere touche : {self.last}" if self.last is not None else "appuie sur une touche"
        d.text((cz.W // 2, 125), last, font=F_SMALL, fill=DIM, anchor="mm")
        d.text((cz.W // 2, cz.H - 4), "haut/bas  compteur    Echap  quitter",
               font=F_SMALL, fill=DIM, anchor="ms")
        return img

    def on_key(self, code):
        self.last = code
        if code in cz.UP_KEYS:
            self.count += 1
        elif code in cz.DOWN_KEYS:
            self.count -= 1
        elif code in cz.BACK_KEYS:
            return False
        return True


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--screenshot":
        MyApp().draw().save(sys.argv[2])
    else:
        MyApp().run()
