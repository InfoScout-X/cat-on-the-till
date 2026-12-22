#!/usr/bin/env python3
"""One Image: A Cat Working the Night Shift at a Convenience Store.

Draws one original, completely wordless cartoon with PIL: a small
orange cat in a teal shop cap and apron sits behind the checkout
counter at 3 a.m., one paw stretched to the barcode scanner, the
other propping up its sleepy chin, shelves of snacks behind it and
a moonlit window at the side. No text, letters or labels anywhere.

Writes /output/entry.png (1024x1024). Deterministic: fixed
geometry, no randomness, no clock. Rendered at 2x and downscaled.
"""
import os

from PIL import Image, ImageDraw

S = 2
W = H = 1024

INK = (52, 40, 44)
WALL = (214, 232, 226)
WALL_D = (188, 216, 206)
FLOOR = (168, 178, 196)
FLOOR_D = (140, 152, 176)
TEAL = (32, 140, 140)
TEAL_D = (22, 106, 110)
TEAL_L = (92, 184, 178)
CREAM = (255, 246, 226)
WOOD = (196, 132, 82)
NIGHT = (30, 42, 92)
MOON = (250, 236, 180)
CAT = (244, 160, 72)
CAT_D = (214, 118, 44)
CAT_BELLY = (255, 238, 205)
PINK = (244, 130, 140)
RED = (214, 72, 72)
GOLD = (250, 196, 64)
GREEN = (96, 176, 110)
BLUE = (84, 128, 214)
PURPLE = (148, 108, 196)
WHITE = (255, 255, 255)
GREY = (150, 158, 172)
DARK = (64, 68, 88)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


class Pen:
    def __init__(self, d):
        self.d = d

    def ell(self, x0, y0, x1, y1, fill, outline=INK, w=5):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=w * S if outline else 1)

    def rrect(self, x0, y0, x1, y1, r, fill, outline=INK, w=5):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=r * S,
                                 fill=fill, outline=outline,
                                 width=w * S if outline else 1)

    def rect(self, x0, y0, x1, y1, fill, outline=None, w=4):
        self.d.rectangle(box(x0, y0, x1, y1), fill=fill,
                         outline=outline, width=w * S if outline else 1)

    def poly(self, seq, fill, outline=INK, w=5):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(seq + [seq[0]]), fill=outline,
                        width=w * S, joint="curve")

    def line(self, seq, fill=INK, w=6):
        self.d.line(pts(seq), fill=fill, width=w * S, joint="curve")
        for x, y in (seq[0], seq[-1]):
            r = w / 2
            self.d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)

    def arc(self, x0, y0, x1, y1, a0, a1, fill=INK, w=6):
        self.d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=w * S)

    def pieslice(self, x0, y0, x1, y1, a0, a1, fill, outline=INK, w=5):
        self.d.pieslice(box(x0, y0, x1, y1), a0, a1, fill=fill,
                        outline=outline, width=w * S if outline else 1)


def snack(p, x, y, w, h, colour):
    """One plain snack packet / can / bottle, no lettering."""
    p.rrect(x, y, x + w, y + h, 8, colour, w=4)
    p.rect(x + 6, y + h * 0.34, x + w - 6, y + h * 0.62, CREAM)
    p.ell(x + w / 2 - 9, y + h * 0.42, x + w / 2 + 9, y + h * 0.56,
          GOLD, outline=None)


def shelf(p, x0, x1, y, items):
    p.rect(x0, y, x1, y + 16, WOOD, INK, 4)
    step = (x1 - x0) / len(items)
    for i, colour in enumerate(items):
        snack(p, x0 + i * step + 8, y - 92, step - 16, 92, colour)


def store(p):
    p.rect(0, 0, W, H, WALL)
    for i in range(9):
        p.line([(i * 128, 0), (i * 128, 760)], WALL_D, 3)
    # floor
    p.rect(0, 880, W, H, FLOOR)
    p.line([(0, 880), (W, 880)], INK, 6)
    for i in range(7):
        p.line([(i * 170 - 60, H), (i * 150 + 40, 880)], FLOOR_D, 5)
    # window right: night, moon, stars (it is 3 a.m.)
    p.rrect(792, 70, 980, 380, 16, NIGHT, w=8)
    p.ell(884, 96, 948, 160, MOON, outline=None)
    p.ell(868, 88, 928, 152, NIGHT, outline=None)
    for x, y, r in [(830, 130, 5), (850, 230, 4), (930, 260, 5),
                    (820, 320, 4), (905, 330, 4)]:
        p.ell(x - r, y - r, x + r, y + r, WHITE, outline=None)
    p.line([(886, 70), (886, 380)], TEAL_D, 9)
    p.rrect(792, 70, 980, 380, 16, None, w=8)
    # wall clock, hands near three (no numerals)
    p.ell(96, 76, 236, 216, CREAM, w=7)
    for a in range(12):
        import math
        ang = a * math.pi / 6
        x1, y1 = 166 + 54 * math.cos(ang), 146 + 54 * math.sin(ang)
        x2, y2 = 166 + 63 * math.cos(ang), 146 + 63 * math.sin(ang)
        p.line([(x1, y1), (x2, y2)], INK, 4)
    p.line([(166, 146), (166, 104)], INK, 8)   # minute hand up
    p.line([(166, 146), (204, 146)], RED, 8)   # hour hand at three
    p.ell(158, 138, 174, 154, INK, outline=None)
    # snack shelves behind the counter, left and centre
    shelf(p, 48, 740, 300, [RED, GOLD, GREEN, BLUE, PURPLE, RED])
    shelf(p, 48, 740, 448, [BLUE, PURPLE, GOLD, RED, TEAL_L, GREEN])
    # fridge with drink rows, far left below shelves
    p.rrect(48, 500, 250, 880, 14, (196, 226, 236), w=7)
    for row, y in enumerate((560, 660, 760)):
        p.line([(60, y + 62), (238, y + 62)], GREY, 6)
        for i, c in enumerate([RED, GOLD, GREEN, BLUE]):
            snack(p, 68 + i * 44, y, 34, 62, c)
    p.line([(228, 560), (228, 700)], INK, 8)
    # hanging lamp over the counter
    p.line([(560, 0), (560, 66)], INK, 6)
    p.poly([(496, 138), (624, 138), (594, 66), (526, 66)], TEAL, w=6)
    p.ell(532, 128, 588, 166, MOON, w=4)


def counter(p):
    # checkout counter across the lower half
    p.rect(250, 700, 1024, 748, WOOD, INK, 6)
    p.rect(250, 700, 1024, 716, (222, 166, 110))
    p.rect(250, 748, 1024, 880, TEAL, INK, 6)
    for x in (450, 650, 850):
        p.line([(x, 748), (x, 880)], TEAL_D, 6)
    for x0 in (282, 482, 682, 882):
        p.rrect(x0, 776, x0 + 118, 856, 10, TEAL_L, TEAL_D, 4)
    # conveyor belt strip on top, right side
    p.rrect(700, 676, 1000, 712, 12, DARK, w=5)
    for x in range(724, 990, 44):
        p.line([(x, 680), (x, 708)], GREY, 4)
    # a tin and a noodle cup waiting on the belt
    snack(p, 742, 596, 56, 80, RED)
    p.poly([(846, 676), (858, 606), (928, 606), (940, 676)], GOLD, w=5)
    p.ell(852, 592, 934, 622, CREAM, w=4)
    p.arc(872, 584, 896, 606, 180, 360, GREY, 4)  # steam curls
    p.arc(898, 580, 922, 602, 180, 360, GREY, 4)
    # till / register, centre-right on the counter
    p.rrect(596, 560, 736, 700, 14, DARK, w=6)
    p.rrect(616, 580, 716, 640, 8, (170, 230, 200), w=4)
    for i in range(3):  # plain bars on screen, no digits
        p.rect(630, 592 + i * 16, 630 + 52 - i * 12, 602 + i * 16, TEAL_D)
    for r in range(2):
        for c in range(4):
            p.rrect(620 + c * 28, 652 + r * 22, 640 + c * 28,
                    668 + r * 22, 4, GREY, w=3)
    # receipt curling out of the till
    p.poly([(700, 560), (740, 560), (752, 486), (716, 478)], CREAM, w=4)
    for i in range(4):
        p.line([(718 + i * 2, 500 + i * 14), (742 + i * 2, 504 + i * 14)],
               GREY, 3)
    # barcode scanner, left of till, red beam ready
    p.rrect(430, 640, 540, 700, 12, DARK, w=5)
    p.rrect(452, 652, 518, 688, 8, (120, 30, 40), w=3)
    p.line([(462, 670), (508, 670)], RED, 6)


def cat(p):
    # tail curling out low from behind the counter, striped, tip up
    p.line([(336, 716), (272, 692), (256, 624), (282, 572)], CAT, 38)
    for x, y in [(276, 664), (262, 620), (270, 588)]:
        p.line([(x - 17, y + 8), (x + 15, y - 10)], CAT_D, 11)
    p.ell(258, 548, 306, 596, CAT_D, w=4)
    # body behind counter (counter front drawn after, hiding hips)
    p.ell(330, 470, 600, 780, CAT, w=7)
    # apron
    p.poly([(392, 540), (538, 540), (566, 760), (364, 760)], TEAL, w=6)
    p.rrect(428, 648, 502, 724, 10, TEAL_L, TEAL_D, 4)  # apron pocket
    snack(p, 448, 596, 36, 58, GOLD)  # snack tucked in pocket top
    p.line([(392, 540), (420, 486)], TEAL_D, 12)  # apron straps
    p.line([(538, 540), (510, 486)], TEAL_D, 12)
    # blank name tag on apron (no lettering)
    p.rrect(486, 566, 540, 596, 6, CREAM, w=4)
    p.ell(503, 574, 523, 590, GOLD, outline=None)
    # left arm: elbow on counter, paw propping the sleepy chin
    p.line([(372, 570), (330, 676)], CAT, 48)
    p.line([(330, 676), (404, 520)], CAT, 44)
    p.ell(376, 486, 448, 552, CAT, w=6)
    # right arm stretched to the scanner, paw flat on it
    p.line([(552, 580), (500, 648)], CAT, 48)
    p.ell(448, 622, 528, 684, CAT, w=6)
    for x in (472, 496, 518):
        p.arc(x - 12, 630, x + 12, 662, 300, 70, INK, 4)
    # head
    p.poly([(356, 330), (368, 226), (440, 292)], CAT, w=6)   # ear L
    p.poly([(492, 292), (562, 226), (576, 330)], CAT, w=6)   # ear R
    p.poly([(374, 312), (380, 254), (420, 294)], PINK, outline=None)
    p.poly([(514, 294), (552, 254), (558, 312)], PINK, outline=None)
    p.ell(338, 272, 596, 540, CAT, w=7)
    # forehead stripes
    for x in (436, 467, 498):
        p.line([(x, 288), (x, 322)], CAT_D, 9)
    # muzzle + nose + tiny tired mouth
    p.ell(406, 420, 532, 522, CAT_BELLY, w=4)
    p.poly([(452, 438), (486, 438), (469, 458)], PINK, w=3)
    p.arc(438, 452, 470, 486, 10, 170, INK, 5)
    p.arc(468, 452, 500, 486, 10, 170, INK, 5)
    # whiskers, drooping with tiredness
    for dy in (0, 18, 36):
        p.line([(408, 452 + dy), (322, 466 + dy)], INK, 4)
        p.line([(530, 452 + dy), (616, 466 + dy)], INK, 4)
    # heavy-lidded eyes: half open, looking at the scanner
    p.ell(392, 366, 452, 422, WHITE, w=4)
    p.ell(486, 366, 546, 422, WHITE, w=4)
    p.ell(414, 388, 440, 420, INK, outline=None)
    p.ell(508, 388, 534, 420, INK, outline=None)
    p.rect(388, 360, 456, 392, CAT, outline=None)  # lids
    p.rect(482, 360, 550, 392, CAT, outline=None)
    p.arc(390, 372, 454, 412, 0, 180, INK, 6)  # drooping lid curves
    p.arc(484, 372, 548, 412, 0, 180, INK, 6)
    # under-eye tired arcs + rosy cheeks
    p.arc(398, 408, 448, 444, 20, 160, CAT_D, 4)
    p.arc(492, 408, 542, 444, 20, 160, CAT_D, 4)
    p.ell(356, 424, 406, 462, PINK, outline=None)
    p.ell(532, 424, 582, 462, PINK, outline=None)
    # shop cap, tilted, blank badge
    p.pieslice(362, 196, 576, 372, 180, 360, TEAL, w=6)
    p.poly([(470, 292), (606, 310), (600, 338), (466, 322)], TEAL_D, w=5)
    p.ell(454, 206, 486, 234, GOLD, w=3)
    p.ell(448, 238, 492, 282, CREAM, w=4)
    p.ell(461, 250, 479, 270, GOLD, outline=None)


def draw():
    img = Image.new("RGB", (W * S, H * S), WALL)
    p = Pen(ImageDraw.Draw(img))
    store(p)
    cat(p)        # cat behind the counter
    counter(p)    # counter front + till + scanner over cat's hips/paw base
    # redraw the scanning paw on top of the scanner so it reads clearly
    p.ell(448, 622, 528, 684, CAT, w=6)
    for x in (472, 496, 518):
        p.arc(x - 12, 630, x + 12, 662, 300, 70, INK, 4)
    p.line([(462, 640), (508, 640)], RED, 5)  # scanner beam under paw
    # chin-propping paw redrawn over the cheek so the pose reads
    p.line([(344, 668), (398, 528)], CAT, 42)
    p.ell(368, 492, 440, 556, CAT, w=6)
    for x in (392, 414):
        p.arc(x - 11, 502, x + 11, 532, 300, 70, INK, 4)
    # sleepy bubbles (no letters) drifting toward the window
    for cx, cy, r in [(642, 196, 12), (682, 156, 17), (728, 110, 23)]:
        p.ell(cx - r, cy - r, cx + r, cy + r, (196, 220, 244), w=4)
    return img.resize((W, H), Image.LANCZOS)


def main():
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    draw().save(out, "PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()

# Creative note: one glance must say "cat, night shift, till" — cap
# and apron for the job, clock at three and moonlit window for the
# hour, paw on the scanner for the work, heavy lids and chin-prop
# for the comedy. Everything wordless so nothing can garble.
