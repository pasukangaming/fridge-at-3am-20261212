#!/usr/bin/env python3
"""Draw "The Fridge at 3 A.M." — one cartoon frame of the secret night
life of leftovers, rendered with Pillow.

Scene: inside a fridge lit by its little bulb. The wall clock says 3:00.
A leftover pizza slice (wearing a tie) chairs a secret meeting around a
pickle-jar table; a milk carton stands guard with a toothpick spear and a
colander helmet; a cake with a missing slice looks guilty; eggs, cheese
and ketchup sleep through it all.

Everything is drawn in a 1024x1024 coordinate space at 2x supersampling,
then downscaled to 1024x1024 for smooth edges. Output: fridge.png
next to this script.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2                      # supersample factor
W = H = 1024               # final size
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fridge.png")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

INK = (27, 36, 54)         # thick cartoon outline
WALL = (168, 216, 234)     # cool fridge-interior blue
WALL_DARK = (116, 176, 208)
CREAM = (255, 246, 224)


def sc(v):
    """Scale a scalar or a coordinate tuple into supersampled space."""
    if isinstance(v, (tuple, list)):
        return tuple(sc(x) for x in v)
    return v * S


class Canvas:
    """Thin wrapper: all coordinates are in final 1024-space."""

    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), (13, 21, 38))
        self.d = ImageDraw.Draw(self.img, "RGBA")

    # -- primitives ------------------------------------------------------
    def rect(self, box, fill, outline=None, width=0, radius=0):
        if radius:
            self.d.rounded_rectangle(sc(box), radius=radius * S, fill=fill,
                                     outline=outline, width=width * S)
        else:
            self.d.rectangle(sc(box), fill=fill, outline=outline,
                             width=width * S)

    def ellipse(self, box, fill, outline=None, width=0):
        self.d.ellipse(sc(box), fill=fill, outline=outline, width=width * S)

    def circle(self, cx, cy, r, fill, outline=None, width=0):
        self.ellipse((cx - r, cy - r, cx + r, cy + r), fill, outline, width)

    def poly(self, pts, fill, outline=None, width=0):
        self.d.polygon([sc(p) for p in pts], fill=fill)
        if outline and width:
            self.line(pts + [pts[0]], outline, width)

    def line(self, pts, fill, width=6, joint="curve"):
        self.d.line([sc(p) for p in pts], fill=fill, width=width * S,
                    joint=joint)
        for p in (pts[0], pts[-1]):          # round caps
            self.circle(p[0], p[1], width / 2, fill)

    def arc(self, box, start, end, fill, width=6):
        self.d.arc(sc(box), start, end, fill=fill, width=width * S)

    def pieslice(self, box, start, end, fill, outline=None, width=0):
        self.d.pieslice(sc(box), start, end, fill=fill, outline=outline,
                        width=width * S)

    def text(self, xy, s, size, fill, anchor="mm", rotate=0):
        font = ImageFont.truetype(FONT, size * S)
        if not rotate:
            self.d.text(sc(xy), s, font=font, fill=fill, anchor=anchor)
            return
        pad = size * S
        layer = Image.new("RGBA", (len(s) * size * S, size * 2 * S), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.text((layer.width / 2, layer.height / 2), s, font=font,
                fill=fill, anchor="mm")
        layer = layer.rotate(rotate, expand=True, resample=Image.BICUBIC)
        self.img.paste(layer, (int(xy[0] * S - layer.width / 2),
                               int(xy[1] * S - layer.height / 2)), layer)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def glow(self, cx, cy, r, color):
        """Soft radial light, composited with blur."""
        layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse(sc((cx - r, cy - r, cx + r, cy + r)), fill=color)
        layer = layer.filter(ImageFilter.GaussianBlur(60 * S))
        self.img = Image.alpha_composite(self.img.convert("RGBA"), layer).convert("RGB")
        self.d = ImageDraw.Draw(self.img, "RGBA")


# ---------------------------------------------------------------- faces
def eyes(c, cx, cy, gap=26, r=7, style="open", look=(0, 0)):
    """Two eyes centred on (cx, cy). Styles: open, closed, sleepy, wide."""
    for sx in (-1, 1):
        ex = cx + sx * gap
        if style == "closed":                    # happy/sleeping arcs
            c.arc((ex - 13, cy - 8, ex + 13, cy + 12), 15, 165, INK, 6)
        elif style == "sleepy":                  # heavy lids, half moons
            c.circle(ex, cy, r + 3, (255, 255, 255), INK, 4)
            c.pieslice((ex - r - 3, cy - r - 3, ex + r + 3, cy + r + 3),
                       180, 360, INK)
            c.circle(ex + look[0], cy + 3 + look[1], 4, INK)
        elif style == "wide":                    # caught awake!
            c.circle(ex, cy, r + 6, (255, 255, 255), INK, 4)
            c.circle(ex + look[0], cy + look[1], 4, INK)
        else:                                    # open
            c.circle(ex, cy, r + 4, (255, 255, 255), INK, 4)
            c.circle(ex + look[0], cy + look[1], r - 2, INK)


def mouth(c, cx, cy, style="smile", w=34):
    if style == "smile":
        c.arc((cx - w / 2, cy - 14, cx + w / 2, cy + 16), 20, 160, INK, 6)
    elif style == "flat":                        # stern guard mouth
        c.line([(cx - w / 2, cy), (cx + w / 2, cy)], INK, 6)
    elif style == "o":                           # snoring / surprised
        c.ellipse((cx - 9, cy - 11, cx + 9, cy + 11), (120, 60, 60), INK, 4)
    elif style == "wobble":                      # guilty wavy mouth
        pts = [(cx - w / 2 + i * w / 8, cy + (5 if i % 2 else -5))
               for i in range(9)]
        c.line(pts, INK, 5)
    elif style == "talk":                        # open, mid-speech
        c.pieslice((cx - 16, cy - 12, cx + 16, cy + 20), 0, 180,
                   (120, 60, 60), INK, 4)
        c.line([(cx - 16, cy), (cx + 16, cy)], INK, 5)


def cheeks(c, cx, cy, gap=52):
    for sx in (-1, 1):
        c.ellipse((cx + sx * gap - 14, cy - 8, cx + sx * gap + 14, cy + 8),
                  (255, 150, 150, 130))


def brows(c, cx, cy, gap=26, style="stern"):
    for sx in (-1, 1):
        ex = cx + sx * gap
        if style == "stern":                     # angled down toward nose
            c.line([(ex - sx * 16, cy + 5), (ex + sx * 14, cy - 8)], INK, 7)
        elif style == "raised":                  # guilty / surprised
            c.arc((ex - 15, cy - 6, ex + 15, cy + 14), 200, 340, INK, 6)
        elif style == "boss":                    # one up, one down
            if sx < 0:
                c.arc((ex - 15, cy - 8, ex + 15, cy + 12), 200, 340, INK, 6)
            else:
                c.line([(ex - 15, cy - 2), (ex + 15, cy + 6)], INK, 7)


def arm(c, pts, width=11, hand_r=11, skin=(255, 220, 180)):
    c.line(pts, INK, width + 7)
    c.line(pts, skin, width)
    c.circle(pts[-1][0], pts[-1][1], hand_r, skin, INK, 4)


def zzz(c, x, y, size=34, rotate=-12):
    c.text((x, y), "Z", size, (70, 110, 170), rotate=rotate)
    c.text((x + size * 0.75, y - size * 0.7), "z", int(size * 0.72),
           (70, 110, 170), rotate=rotate)
    c.text((x + size * 1.3, y - size * 1.25), "z", int(size * 0.5),
           (70, 110, 170), rotate=rotate)


def sweat(c, x, y):
    c.poly([(x, y - 18), (x - 10, y + 6), (x + 10, y + 6)],
           (120, 200, 255), INK, 4)
    c.circle(x, y + 6, 10, (120, 200, 255))
    c.arc((x - 10, y - 4, x + 10, y + 16), 0, 180, INK, 4)


# ---------------------------------------------------------------- scene
def shelf(c, y):
    """Glass shelf slab whose top surface is at y."""
    c.rect((104, y, 920, y + 20), (232, 251, 255, 210), INK, 5, radius=9)
    c.line([(130, y + 7), (560, y + 7)], (255, 255, 255, 220), 5)


def fridge_shell(c):
    # night outside the fridge
    for i in range(64):
        t = i / 63
        col = tuple(int(a + (b - a) * t)
                    for a, b in zip((10, 16, 34), (26, 42, 78)))
        c.rect((0, i * 16, W, i * 16 + 16), col)
    # a few sleepy stars in the dark corners
    for (x, y, r) in [(28, 120, 4), (996, 200, 5), (24, 700, 4),
                      (1000, 820, 4), (40, 420, 3), (988, 520, 3)]:
        c.circle(x, y, r, (200, 220, 255, 200))
    # interior
    c.rect((58, 48, 966, 976), WALL, INK, 10, radius=42)
    c.rect((58, 48, 966, 976), None, (52, 72, 110), 26, radius=42)
    c.glow(512, 430, 430, (225, 248, 255, 110))       # bulb light pool
    # back-wall vent slits
    for i in range(4):
        c.line([(430, 92 + i * 16), (594, 92 + i * 16)], WALL_DARK, 7)
    # the little fridge bulb, top-left
    c.glow(150, 128, 90, (255, 240, 180, 160))
    c.circle(150, 128, 26, (255, 244, 190), INK, 5)
    c.line([(150, 102), (150, 84)], INK, 8)
    c.circle(141, 119, 7, (255, 255, 255))


def clock(c, cx=845, cy=142, r=68):
    """Wall clock showing exactly 3:00 — the whole joke's timestamp."""
    c.circle(cx + 6, cy + 8, r, (90, 140, 175, 120))   # soft shadow
    c.circle(cx, cy, r, (255, 255, 255), INK, 9)
    for h in range(12):
        a = math.radians(h * 30 - 90)
        big = h % 3 == 0
        r1 = r - (20 if big else 13)
        c.line([(cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                (cx + (r - 7) * math.cos(a), cy + (r - 7) * math.sin(a))],
               INK, 7 if big else 4)
    # hour hand -> 3 (pointing right), minute hand -> 12 (up)
    c.line([(cx, cy), (cx + 42, cy)], INK, 13)
    c.line([(cx, cy), (cx, cy - 62)], INK, 9)
    c.line([(cx, cy), (cx - 30, cy + 48)], (220, 60, 60), 5)   # second hand
    c.circle(cx, cy, 9, (220, 60, 60), INK, 4)
    # tiny crescent moon sticker beside the clock
    c.circle(cx - 104, cy - 44, 19, (255, 224, 130), INK, 4)
    c.circle(cx - 93, cy - 51, 16, WALL)


def eggs(c, surface):
    """Egg carton on the top shelf; three snore, one is wide awake."""
    xs = [620, 696, 772, 848]
    for i, x in enumerate(xs):
        awake = i == 2
        c.ellipse((x - 36, surface - 126, x + 36, surface - 6),
                  (255, 250, 238), INK, 6)
        if awake:
            eyes(c, x, surface - 82, gap=15, r=5, style="wide", look=(4, -3))
            mouth(c, x, surface - 56, "o", 16)
            brows(c, x, surface - 106, gap=15, style="raised")
        else:
            eyes(c, x, surface - 78, gap=15, style="closed")
            mouth(c, x, surface - 54, "o", 14)
    # carton front with scalloped top edge
    c.rect((564, surface - 44, 904, surface + 2), (150, 170, 196), INK, 6,
           radius=10)
    for x in xs:
        c.arc((x - 38, surface - 66, x + 38, surface - 24), 0, 180, INK, 5)
    c.line([(564, surface - 20), (904, surface - 20)], (110, 132, 162), 5)
    zzz(c, 586, surface - 150, 30)


def cheese(c, surface):
    """Cheese wedge fast asleep in a nightcap, top shelf left."""
    pts = [(150, surface), (472, surface), (472, surface - 112)]
    c.poly(pts, (255, 196, 64), INK, 7)
    c.poly([(472, surface - 112), (472, surface), (428, surface)],
           (240, 168, 40))                                   # rind shading
    for (x, y, r) in [(238, surface - 28, 16), (322, surface - 44, 20),
                      (282, surface - 14, 11), (438, surface - 22, 12)]:
        c.circle(x, y, r, (240, 168, 40), (214, 140, 26), 4)  # holes
    # face on the tall end
    eyes(c, 398, surface - 76, gap=23, style="closed")
    mouth(c, 398, surface - 48, "o", 18)
    cheeks(c, 398, surface - 52, gap=44)
    # floppy nightcap, tip falling toward the thin end
    c.poly([(346, surface - 102), (460, surface - 120), (406, surface - 176),
            (328, surface - 138)], (96, 140, 220), INK, 6)
    c.line([(346, surface - 102), (460, surface - 120)], (255, 255, 255), 14)
    c.circle(328, surface - 140, 17, (255, 255, 255), INK, 5)  # pompom
    zzz(c, 168, surface - 128, 32)


def milk_guard(c, surface):
    """Milk carton on guard duty: colander helmet, toothpick spear."""
    x0, x1 = 104, 214
    top = surface - 238
    # spear beside the carton, on the outer (door) side
    c.line([(x0 - 12, surface), (x0 - 12, top - 66)], (196, 150, 96), 9)
    c.poly([(x0 - 25, top - 62), (x0 + 1, top - 62), (x0 - 12, top - 112)],
           (210, 220, 232), INK, 5)
    # carton body + folded gable top
    c.rect((x0, top + 44, x1, surface), (250, 252, 255), INK, 7, radius=8)
    c.poly([(x0, top + 44), (x1, top + 44), ((x0 + x1) / 2, top - 6)],
           (235, 244, 252), INK, 7)
    c.line([((x0 + x1) / 2, top - 6), ((x0 + x1) / 2, top + 44)],
           (190, 205, 224), 5)
    # blue label band with a cow-spot
    c.rect((x0 + 4, surface - 84, x1 - 4, surface - 8), (84, 150, 230))
    c.ellipse((x0 + 18, surface - 66, x0 + 58, surface - 34),
              (255, 255, 255, 200))
    c.ellipse((x1 - 44, surface - 40, x1 - 14, surface - 16),
              (255, 255, 255, 200))
    # colander helmet
    c.pieslice((x0 + 6, top - 34, x1 - 6, top + 66), 180, 360,
               (196, 208, 222), INK, 6)
    for (hx, hy) in [(x0 + 34, top + 6), ((x0 + x1) / 2, top - 8),
                     (x1 - 34, top + 6), (x0 + 48, top - 16),
                     (x1 - 48, top - 16)]:
        c.circle(hx, hy, 5, (120, 138, 160))
    # stern face, eyes scanning sideways
    cx = (x0 + x1) / 2
    brows(c, cx, top + 74, gap=24, style="stern")
    eyes(c, cx, top + 96, gap=24, r=6, look=(5, 0))
    mouth(c, cx, top + 128, "flat", 36)
    # arm gripping the spear, other arm akimbo; little boots
    arm(c, [(x0 + 6, top + 140), (x0 - 12, top + 128)], skin=(250, 252, 255))
    arm(c, [(x1 - 6, top + 140), (x1 + 20, top + 176), (x1 - 2, top + 196)],
        skin=(250, 252, 255))
    for bx in (x0 + 26, x1 - 26):
        c.rect((bx - 20, surface - 4, bx + 24, surface + 14), INK, radius=7)


def pizza_chair(c, surface):
    """Leftover pizza slice chairing the meeting, tie and all."""
    cx = 352
    crust_y, tip_y = surface - 252, surface - 34
    # little legs + shoes under the tip
    for sx in (-1, 1):
        c.line([(cx + sx * 16, tip_y + 6), (cx + sx * 30, surface - 8)],
               INK, 12)
        c.ellipse((cx + sx * 30 - 22, surface - 14, cx + sx * 30 + 26,
                   surface + 8), (60, 60, 80), INK, 4)
    # cheese body: wide crust arc tapering to the tip
    body = [(cx - 104, crust_y + 34), (cx - 62, crust_y + 128),
            (cx - 26, tip_y - 44), (cx, tip_y), (cx + 26, tip_y - 44),
            (cx + 62, crust_y + 128), (cx + 104, crust_y + 34)]
    c.poly(body, (255, 205, 84), INK, 7)
    # cheese drips along the sides
    for (dx, dy, r) in [(-88, crust_y + 84, 15), (90, crust_y + 92, 13),
                        (-48, tip_y - 84, 12)]:
        c.circle(cx + dx, dy, r, (255, 205, 84), INK, 5)
        c.circle(cx + dx, dy, r - 6, (255, 205, 84))
    # crust
    c.arc((cx - 112, crust_y - 26, cx + 112, crust_y + 74), 180, 360,
          (222, 158, 84), 40)
    c.arc((cx - 112, crust_y - 26, cx + 112, crust_y + 74), 180, 360, INK, 6)
    c.arc((cx - 92, crust_y - 6, cx + 92, crust_y + 54), 180, 360, INK, 5)
    # pepperoni
    for (dx, dy, r) in [(-58, crust_y + 66, 21), (56, crust_y + 60, 19),
                        (38, tip_y - 62, 14)]:
        c.circle(cx + dx, dy, r, (198, 64, 56), INK, 5)
        c.circle(cx + dx - 5, dy - 5, 5, (226, 110, 96))
    # boss face
    fy = crust_y + 108
    brows(c, cx, fy - 34, gap=27, style="boss")
    eyes(c, cx, fy - 8, gap=27, r=7, look=(4, 0))
    mouth(c, cx, fy + 26, "talk", 34)
    cheeks(c, cx, fy + 16, gap=58)
    # chairman's tie
    c.poly([(cx - 13, fy + 52), (cx + 13, fy + 52), (cx, fy + 66)],
           (198, 64, 56), INK, 4)
    c.poly([(cx - 11, fy + 64), (cx + 11, fy + 64), (cx + 6, fy + 118),
            (cx, fy + 134), (cx - 6, fy + 118)], (198, 64, 56), INK, 4)
    # raised arm with a gavel (a breadstick will do), other arm pointing
    arm(c, [(cx + 78, crust_y + 116), (cx + 132, crust_y + 46)],
        skin=(255, 205, 84))
    c.line([(cx + 132, crust_y + 46), (cx + 160, crust_y + 4)],
           (196, 150, 96), 10)
    c.rect((cx + 126, crust_y - 20, cx + 192, crust_y + 12), (170, 116, 70),
           INK, 5, radius=10)
    arm(c, [(cx - 78, crust_y + 116), (cx - 118, crust_y + 150)],
        skin=(255, 205, 84))
    # speech bubble: keep it down, humans might wake
    bx, by = cx - 118, crust_y - 92
    c.rect((bx - 72, by - 38, bx + 72, by + 38), (255, 255, 255), INK, 6,
           radius=26)
    c.poly([(bx + 30, by + 32), (bx + 64, by + 32), (bx + 54, by + 68)],
           (255, 255, 255))
    c.line([(bx + 30, by + 34), (bx + 54, by + 68), (bx + 64, by + 32)],
           INK, 5)
    c.text((bx, by + 2), "shh!", 42, INK)


def pickle_table(c, surface):
    """Pickle jar moonlighting as the meeting table."""
    x0, x1 = 508, 636
    top = surface - 176
    c.rect((x0, top + 26, x1, surface), (196, 232, 200, 235), INK, 7,
           radius=16)
    # pickles snoozing inside the jar
    for (px, py, tilt) in [(x0 + 36, top + 96, -14), (x0 + 72, top + 106, 8),
                           (x0 + 104, top + 92, 18)]:
        c.ellipse((px - 17, py - 52, px + 17, py + 52), (96, 168, 84),
                  INK, 5)
        eyes(c, px, py - 8, gap=9, r=3, style="closed")
    # glass shine
    c.line([(x0 + 18, top + 44), (x0 + 18, surface - 30)],
           (255, 255, 255, 190), 9)
    # lid = tabletop, with meeting papers and a tiny mug on it
    c.ellipse((x0 - 34, top - 6, x1 + 34, top + 34), (216, 84, 72), INK, 6)
    c.ellipse((x0 - 34, top - 6, x1 + 34, top + 34), None, (255, 255, 255), 0)
    c.rect((x0 + 6, top - 22, x0 + 62, top + 2), (255, 255, 255), INK, 4)
    c.line([(x0 + 14, top - 14), (x0 + 54, top - 14)], (150, 160, 180), 4)
    c.line([(x0 + 14, top - 6), (x0 + 46, top - 6)], (150, 160, 180), 4)
    c.rect((x1 - 52, top - 30, x1 - 16, top + 2), (84, 150, 230), INK, 4,
           radius=5)
    c.arc((x1 - 22, top - 26, x1 + 2, top - 4), 270, 90, INK, 5)
    c.line([(x1 - 40, top - 44), (x1 - 36, top - 56)], (150, 170, 200), 5)
    c.line([(x1 - 26, top - 44), (x1 - 22, top - 56)], (150, 170, 200), 5)


def attendees(c, surface):
    """Meatball, broccoli and carrot, listening (mostly)."""
    # meatball, fighting sleep, notebook in hand
    mx, my, mr = 724, surface - 52, 52
    c.circle(mx, my, mr, (168, 102, 66), INK, 7)
    for (dx, dy) in [(-24, -26), (18, -34), (30, 6), (-32, 14)]:
        c.circle(mx + dx, my + dy, 7, (146, 84, 52))
    eyes(c, mx, my - 12, gap=20, style="sleepy", look=(-4, 0))
    mouth(c, mx, my + 18, "o", 16)
    c.rect((mx - 66, my + 14, mx - 6, my + 56), (255, 255, 255), INK, 4)
    c.line([(mx - 57, my + 27), (mx - 15, my + 27)], (150, 160, 180), 4)
    c.line([(mx - 57, my + 38), (mx - 24, my + 38)], (150, 160, 180), 4)
    arm(c, [(mx - 42, my + 22), (mx - 36, my + 36)], width=9, hand_r=9,
        skin=(168, 102, 66))
    # broccoli, bright-eyed, tiny bow tie
    bx = 838
    c.poly([(bx - 16, surface), (bx + 16, surface), (bx + 10, surface - 78),
            (bx - 10, surface - 78)], (150, 196, 120), INK, 6)
    for (dx, dy, r) in [(-38, -104, 34), (0, -128, 40), (38, -104, 34),
                        (-16, -88, 30), (18, -88, 30)]:
        c.circle(bx + dx, surface + dy, r, (74, 160, 84), INK, 6)
    for (dx, dy, r) in [(-38, -104, 34), (0, -128, 40), (38, -104, 34)]:
        c.circle(bx + dx, surface + dy, r - 8, (74, 160, 84))
    eyes(c, bx, surface - 58, gap=15, r=5, look=(-4, -2))
    mouth(c, bx, surface - 36, "smile", 26)
    cheeks(c, bx, surface - 40, gap=30)
    c.poly([(bx, surface - 16), (bx - 20, surface - 27),
            (bx - 20, surface - 5)], (216, 84, 72), INK, 4)
    c.poly([(bx, surface - 16), (bx + 20, surface - 27),
            (bx + 20, surface - 5)], (216, 84, 72), INK, 4)
    # carrot leaning in, whispering
    kx = 932
    c.poly([(kx - 30, surface - 150), (kx + 30, surface - 150),
            (kx + 4, surface - 6)], (244, 140, 52), INK, 7)
    for gy in (-118, -88, -58):
        c.line([(kx - 16, surface + gy), (kx + 8, surface + gy + 6)],
               (214, 108, 36), 6)
    for a in (-28, 0, 28):                       # leafy top
        ex = kx + a * 1.4
        c.line([(kx, surface - 150), (ex, surface - 196)], (74, 160, 84), 11)
        c.circle(ex, surface - 198, 13, (74, 160, 84), INK, 4)
    eyes(c, kx, surface - 122, gap=14, r=5, look=(-5, 0))
    mouth(c, kx - 4, surface - 100, "o", 14)


def guilty_cake(c, surface):
    """Cake with a slice missing, looking extremely innocent."""
    x0, x1 = 196, 520
    top = surface - 168
    # plate
    c.ellipse((x0 - 44, surface - 26, x1 + 44, surface + 16),
              (220, 234, 246), INK, 6)
    # cake body with a wedge cut out on the right
    c.rect((x0, top, x1, surface - 6), (255, 183, 197), INK, 7, radius=14)
    c.poly([(x1 - 128, top), (x1, top + 58), (x1, surface - 6),
            (x1 - 128, surface - 6)], (255, 240, 214), INK, 6)  # cut face
    for ly in (top + 52, top + 104):                          # sponge layers
        c.line([(x0 + 8, ly), (x1 - 132, ly)], (244, 150, 170), 10)
        c.line([(x1 - 124, ly), (x1 - 6, ly + 14)], (238, 206, 150), 8)
    # frosting cap with drips (stops where the slice went missing)
    c.rect((x0 - 6, top - 26, x1 - 118, top + 22), (255, 255, 255), INK, 6,
           radius=16)
    for dx in (28, 84, 140, 196):
        c.circle(x0 + dx, top + 24, 15, (255, 255, 255))
        c.arc((x0 + dx - 15, top + 9, x0 + dx + 15, top + 39), 0, 180, INK, 5)
    # lone cherry, tilted, plus crumbs where the slice was
    c.line([(x0 + 84, top - 34), (x0 + 104, top - 66)], (120, 80, 50), 6)
    c.circle(x0 + 78, top - 26, 21, (216, 44, 64), INK, 5)
    c.circle(x0 + 71, top - 33, 6, (255, 160, 170))
    for (dx, dy, r) in [(x1 - 70, surface - 16, 8), (x1 - 34, surface - 10, 6),
                        (x1 - 96, surface - 8, 5)]:
        c.circle(dx, dy, r, (255, 240, 214), INK, 3)
    # dashed outline of the slice that is definitely not missing
    ghost = [(x1 - 128, top - 24), (x1 + 2, top + 34), (x1 + 2, top - 24)]
    for (ax, ay), (bx2, by2) in zip(ghost, ghost[1:] + ghost[:1]):
        steps = 7
        for i in range(steps):
            if i % 2:
                continue
            t0, t1 = i / steps, (i + 0.62) / steps
            c.line([(ax + (bx2 - ax) * t0, ay + (by2 - ay) * t0),
                    (ax + (bx2 - ax) * t1, ay + (by2 - ay) * t1)],
                   (150, 170, 196), 5)
    # the face of a cake that definitely did not eat itself
    fx, fy = x0 + 128, top + 76
    brows(c, fx, fy - 52, gap=30, style="raised")
    eyes(c, fx, fy - 12, gap=30, r=7, look=(6, -3))     # glancing at the gap
    mouth(c, fx, fy + 24, "wobble", 44)
    cheeks(c, fx, fy + 12, gap=64)
    sweat(c, fx + 104, fy - 28)
    sweat(c, fx - 108, fy - 16)
    # frosting footprints tiptoeing away to the right
    for i, (dx, dy) in enumerate([(566, -14), (606, -4), (646, -14)]):
        c.ellipse((dx - 13, surface + dy - 7, dx + 13, surface + dy + 7),
                  (255, 255, 255, 225), (170, 190, 210), 3)


def jam_and_ketchup(c, surface):
    """Jam jar yawning; ketchup bottle asleep against the wall."""
    # jam jar
    jx0, jx1, jtop = 700, 796, surface - 150
    c.rect((jx0, jtop + 30, jx1, surface), (196, 52, 84), INK, 7, radius=16)
    c.rect((jx0 - 4, jtop, jx1 + 4, jtop + 36), (240, 200, 90), INK, 6,
           radius=10)
    for i in range(5):
        c.line([(jx0 + 12 + i * 18, jtop + 6), (jx0 + 12 + i * 18, jtop + 30)],
               (214, 168, 64), 5)
    eyes(c, (jx0 + jx1) / 2, jtop + 78, gap=20, style="closed")
    c.ellipse(((jx0 + jx1) / 2 - 14, jtop + 96, (jx0 + jx1) / 2 + 14,
               jtop + 128), (120, 40, 50), INK, 4)        # big yawn
    c.line([(jx0 + 14, jtop + 48), (jx0 + 14, surface - 24)],
           (255, 255, 255, 160), 8)
    # ketchup bottle, leaning, dreaming
    kx = 880
    c.poly([(kx - 42, surface), (kx + 42, surface), (kx + 34, surface - 150),
            (kx + 16, surface - 196), (kx - 16, surface - 196),
            (kx - 34, surface - 150)], (216, 60, 52), INK, 7)
    c.rect((kx - 20, surface - 228, kx + 20, surface - 194), (250, 250, 250),
           INK, 6, radius=7)
    c.ellipse((kx - 30, surface - 128, kx + 30, surface - 44),
              (255, 246, 224), INK, 5)                     # label
    eyes(c, kx, surface - 96, gap=16, style="closed")
    mouth(c, kx, surface - 70, "smile", 26)
    cheeks(c, kx, surface - 74, gap=34)
    zzz(c, kx - 66, surface - 210, 30)


def crisper(c):
    c.rect((150, 892, 874, 952), (196, 228, 242, 200), INK, 6, radius=18)
    c.rect((432, 908, 592, 928), (150, 190, 216), INK, 5, radius=10)
    # vague vegetables dreaming inside the drawer
    c.circle(268, 926, 20, (120, 190, 120, 160))
    c.circle(742, 924, 24, (244, 160, 90, 160))
    c.circle(806, 930, 16, (120, 190, 120, 160))


def main():
    c = Canvas()
    fridge_shell(c)
    clock(c)

    top_shelf, mid_shelf, floor = 352, 632, 862

    eggs(c, top_shelf)
    cheese(c, top_shelf)
    shelf(c, top_shelf)

    pizza_chair(c, mid_shelf)
    milk_guard(c, mid_shelf)
    pickle_table(c, mid_shelf)
    attendees(c, mid_shelf)
    shelf(c, mid_shelf)

    guilty_cake(c, floor)
    jam_and_ketchup(c, floor)
    shelf(c, floor)
    crisper(c)

    img = c.img.resize((W, H), Image.LANCZOS)
    img.save(OUT, optimize=True)
    print(f"wrote {OUT}: {img.size[0]}x{img.size[1]}, "
          f"{os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
