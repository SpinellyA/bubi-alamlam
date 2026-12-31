"""Draws the puppy, the kitten and the finch, and packs every pose into one sheet.

    python tools/characters.py <folder with the CC0 food sprites>

Writes art/sprites.png and js/atlas.js (where each pose sits on the sheet).
Without the food folder it reuses the food already on the sheet.
"""

import json
import math
import sys
from pathlib import Path

from PIL import Image

from pixelkit import Layer

ROOT = Path(__file__).resolve().parent.parent

INK = "#3A2238"
FUR = ("#F2C28A", "#DFA263", "#B9763F")        # puppy: light, mid, dark
EAR = ("#A86B47", "#8A5238", "#6B3B2C")
CREAM = ("#FFF9F4", "#FFEFE6", "#EBCDC4")
KNIT = ("#A9DAD5", "#5FB3B0", "#33888A")
WHITE = ("#FFFFFF", "#FFF1EE", "#EBC9CC")       # kitten
PATCH = ("#F7BFA6", "#EC9F86", "#C97868")
PINK = ("#FFC9D3", "#F29DB3", "#C9688A")
BLUSH = "#F5A3B4"
TEAL_EYE = "#2F8E90"


# ---------- shapes ----------

def ball(layer, cx, cy, rx, ry, tones):
    """An oval lit from the upper left, in three tones."""
    light, mid, dark = tones
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx, ny = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            if nx * nx + ny * ny <= 1:
                away = math.hypot(nx + .28, ny + .42)      # distance from where the light lands
                layer.dot(x, y, light if away < .62 else dark if away > 1.22 else mid)


def poly(layer, points, colour):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            inside, j = False, len(points) - 1
            for i, (xi, yi) in enumerate(points):
                xj, yj = points[j]
                if (yi > y + .5) != (yj > y + .5) and x + .5 < (xj - xi) * (y + .5 - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                layer.dot(x, y, colour)


def grid(layer, x, y, rows, colours):
    for j, row in enumerate(rows):
        for i, key in enumerate(row):
            if key in colours:
                layer.dot(x + i, y + j, colours[key])


class Figure:
    """A picture made of parts. Each part gets its own outline before it is laid down."""

    def __init__(self, width=64, height=64):
        self.page = Layer(width, height, tiles=False)

    def part(self, draw, outline=INK):
        layer = Layer(self.page.width, self.page.height, tiles=False)
        draw(layer)
        if outline:
            layer.outline(outline)
        layer.onto(self.page)

    @property
    def image(self):
        return self.page.image


# ---------- faces ----------

def eyes(p, left, right, y, mood, iris=None):
    for x in (left, right):
        if mood == "open":
            p.rect(x - 1, y - 2, 4, 5, INK)
            if iris:
                p.rect(x - 1, y + 1, 4, 2, iris)
                p.rect(x, y, 2, 2, INK)
            p.rect(x - 1, y - 2, 2, 2, "#FFFFFF")
            p.dot(x + 2, y + 1, "#FFFFFF")
        elif mood == "closed":                       # asleep: a soft dip
            grid(p, x - 2, y, ["#....#", ".####."], {"#": INK})
        elif mood == "happy":                        # smiling: a little arch
            grid(p, x - 2, y - 1, [".####.", "#....#"], {"#": INK})
        elif mood == "dizzy":                        # little spirals
            grid(p, x - 1, y - 2, [".###.", "#...#", "#.#.#", "#.##.", ".#..."], {"#": INK})
        elif mood == "gigil":                        # squeezed shut: > <
            rows = ["##..", "..##", "##.."] if x == left else ["..##", "##..", "..##"]
            grid(p, x - 1, y - 1, rows, {"#": INK})
        elif mood == "sad":
            p.rect(x - 1, y - 1, 4, 4, INK)
            p.dot(x - 1, y - 1, "#FFFFFF")
            p.dot(x - 1, y + 3, "#9FE0E6")


def puppy(mood="open", mouth="smile", turn=0, tail=0, arms="both", ears=0, lean=0, head_only=False):
    f = Figure()
    hx, hy = 32 + lean, 23

    if not head_only:
        f.part(lambda p: [ball(p, 46 + i * 1.6 + tail, 52 - i * 2.4, 3.4, 3.4, FUR) for i in range(4)])
        f.part(lambda p: (ball(p, 23.5, 58, 6, 3.6, FUR), ball(p, 40.5, 58, 6, 3.6, FUR)))

        def body(p):
            ball(p, 32, 46, 12.5, 13.5, KNIT)
            for y in range(38, 60, 3):                # knitted rows
                for x in range(20, 45, 2):
                    if p.get(x, y)[3]:
                        p.dot(x, y, KNIT[2] if x > 40 else "#4FA3A2")
            for x in range(20, 45):                   # one pink stripe
                for y in (49, 50):
                    if p.get(x, y)[3]:
                        p.dot(x, y, PINK[1] if x % 4 < 2 else PINK[0])
        f.part(body)

        def arm(x):
            def draw(p):
                ball(p, x, 48, 4, 8, KNIT)
                p.rect(x - 4, 53, 8, 2, KNIT[0])
                ball(p, x, 57, 4, 3, CREAM)
            return draw
        if arms in ("both", "right"):
            f.part(arm(39), "#1F6468")
        if arms in ("both", "left"):
            f.part(arm(25), "#1F6468")
        f.part(lambda p: ball(p, 32, 36, 9.5, 3.6, (KNIT[0], KNIT[0], KNIT[1])), "#1F6468")

    def head(p):
        ball(p, hx, hy, 16, 13.5, FUR)
        for y in range(9, 22):                       # cream blaze
            half = 1 if y < 14 else 2
            for x in range(hx + turn * 3 - half, hx + turn * 3 + half):
                if p.get(x, y)[3]:
                    p.dot(x, y, CREAM[0])
        # a scruffy tuft
        grid(p, hx - 4, 6, ["..#..#..", ".##.##..", "######.#", ".######."], {"#": FUR[0]})
    f.part(head)

    f.part(lambda p: ball(p, hx - 16 + turn * 1.5, 26 - ears, 4.6, 10, EAR))
    f.part(lambda p: ball(p, hx + 16 + turn * 1.5, 26 - ears, 4.6, 10, EAR))

    def face(p):
        t = turn * 5
        ball(p, hx + t, 29.5, 8, 5.8, CREAM)
        eyes(p, hx - 7 + turn * 4, hx + 5 + turn * 4, 22, mood)
        p.rect(hx - 10 + turn * 3, 27, 2, 2, BLUSH)
        p.rect(hx + 8 + turn * 3, 27, 2, 2, BLUSH)
        grid(p, hx - 3 + t, 25, ["######", "#o####", ".####.", "..##.."], {"#": INK, "o": "#9A7690"})
        if mouth == "smile":
            grid(p, hx - 4 + t, 29, ["#..##..#", ".##..##."], {"#": INK})
        elif mouth == "wonky":                       # a very earnest, very wrong meow
            grid(p, hx - 3 + t, 29, [".####.", "#rrr##", "#rppr#", "##pr#.", ".###.."],
                 {"#": INK, "r": "#8E3A55", "p": "#F29DB3"})
        elif mouth == "meow":
            grid(p, hx - 3 + t, 29, ["######", "#rrrr#", ".#pp#.", "..##.."],
                 {"#": INK, "r": "#8E3A55", "p": "#F29DB3"})
        elif mouth == "sniff":
            grid(p, hx - 1 + t, 30, ["##"], {"#": INK})
        elif mouth == "kiss":
            grid(p, hx - 1 + t + turn, 30, ["#.", ".#", "#."], {"#": INK})
    f.part(face, None)
    return f.image


def feather(p, x, y):
    grid(p, x, y, ["....tt", "..ttTt", ".tTTt.", "tTtt..", "Tt....", "p....."],
         {"t": KNIT[1], "T": KNIT[0], "p": PINK[1]})


def kitten(mood="open", mouth="smile", turn=0, tail=0, paws="down", noodle=False, ears=0, head_only=False):
    f = Figure()
    hx, hy = 32, 26

    if not head_only:
        def tail_shape(p):
            for i in range(9):
                angle = i / 8 * 2.4
                ball(p, 43 + math.sin(angle) * 7 + (tail if i > 4 else 0), 56 - i * 2.6, 2.8, 2.8,
                     PATCH if i > 5 else WHITE)
        f.part(tail_shape)
        f.part(lambda p: (ball(p, 25, 58.5, 5, 3, WHITE), ball(p, 39, 58.5, 5, 3, WHITE)))
        f.part(lambda p: ball(p, 32, 48, 10.5, 12, WHITE))

        up_left, up_right = {"down": (0, 0), "up": (-8, -8)}[paws]
        for x, lift in ((27.5, up_left), (36.5, up_right)):
            f.part(lambda p, x=x, lift=lift: ball(p, x, 54 + lift, 3.6, 5, WHITE), "#A8788C")

        def scarf(p):
            ball(p, 32, 38.5, 9, 3.4, PINK)
            ball(p, 38, 43, 3, 4.6, PINK)
            p.rect(36, 47, 5, 1, "#FFFFFF")
        f.part(scarf, "#8E3A55")

    def ear(points, inner):
        def draw(p):
            poly(p, points, PATCH[1] if points[0][0] > 32 else WHITE[1])
            poly(p, inner, PINK[1])
        return draw
    f.part(ear([(18, 22), (19 - ears, 7 + ears), (31, 16)], [(21, 19), (21 - ears, 12 + ears), (27, 16)]))
    f.part(ear([(46, 22), (45 + ears, 7 + ears), (33, 16)], [(43, 19), (43 + ears, 12 + ears), (37, 16)]))

    def head(p):
        ball(p, hx, hy, 15.5, 12.5, WHITE)
        for y in range(12, 28):                      # calico patch over one eye
            for x in range(34, 49):
                if p.get(x, y)[3] and math.hypot((x - 42) / 8, (y - 18) / 8) < 1:
                    p.dot(x, y, PATCH[0] if y < 17 and x < 42 else PATCH[1])
    f.part(head)

    def face(p):
        t = turn * 5
        eyes(p, hx - 8 + t, hx + 6 + t, 26, mood, TEAL_EYE)
        p.rect(hx - 12 + t + (3 if turn < 0 else 0), 30, 3, 2, BLUSH)
        p.rect(hx + 9 + t - (3 if turn > 0 else 0), 30, 3, 2, BLUSH)
        grid(p, hx - 1 + t, 29, ["pp", "pp"], {"p": PINK[2]})
        if mouth == "smile":
            grid(p, hx - 3 + t, 31, ["#.##.#", ".#..#."], {"#": INK})
        elif mouth == "meow":
            grid(p, hx - 2 + t, 31, ["####", "#rr#", "#pp#", ".##."], {"#": INK, "r": "#8E3A55", "p": "#F29DB3"})
        elif mouth == "kiss":
            grid(p, hx - 1 + t + turn, 31, ["#.", ".#", "#."], {"#": INK})
        elif mouth == "wavy":
            grid(p, hx - 3 + t, 32, [".#..#.", "#.##.#"], {"#": INK})
        elif mouth == "tiny":
            grid(p, hx - 1 + t, 32, ["##"], {"#": INK})
        if noodle:
            grid(p, hx + t, 33, ["y", "y", ".y", ".y", "y", "y"], {"y": "#F2B84B"})
        for y in (29, 31):                           # whiskers
            p.rect(14, y, 4, 1, "#D9AEB8")
            p.rect(46, y, 4, 1, "#D9AEB8")
        feather(p, 14, 14)
    f.part(face, None)
    return f.image


# ---------- from behind, for the hill ----------

def puppy_back(tail=0):
    f = Figure()

    def body(p):
        ball(p, 32, 47, 14, 14, KNIT)
        for y in range(38, 60, 3):
            for x in range(18, 47, 2):
                if p.get(x, y)[3]:
                    p.dot(x, y, "#4FA3A2")
        for x in range(18, 47):
            for y in (50, 51):
                if p.get(x, y)[3]:
                    p.dot(x, y, PINK[1] if x % 4 < 2 else PINK[0])
    f.part(body)
    f.part(lambda p: [ball(p, 36 + i * 3, 57 - i * abs(tail), 3.2, 3.2, FUR) for i in range(5)])
    f.part(lambda p: ball(p, 32, 36, 10, 3.6, (KNIT[0], KNIT[0], KNIT[1])), "#1F6468")

    def head(p):
        ball(p, 32, 23, 16, 13.5, FUR)
        grid(p, 28, 6, ["..#..#..", ".##.##..", "######.#", ".######."], {"#": FUR[0]})
    f.part(head)
    f.part(lambda p: ball(p, 16.5, 25, 4.8, 10, EAR))
    f.part(lambda p: ball(p, 47.5, 25, 4.8, 10, EAR))
    return f.image


def kitten_back():
    f = Figure()
    f.part(lambda p: (ball(p, 25, 58.5, 5, 3, WHITE), ball(p, 39, 58.5, 5, 3, WHITE)))
    f.part(lambda p: ball(p, 32, 48, 10.5, 12, WHITE))
    f.part(lambda p: [ball(p, 32 - math.sin(i / 8 * 2.4) * 7, 57 - i * 2.2, 2.8, 2.8, PATCH if i > 5 else WHITE)
                      for i in range(9)])
    f.part(lambda p: ball(p, 32, 38.5, 9, 3.4, PINK), "#8E3A55")
    f.part(lambda p: poly(p, [(18, 22), (19, 7), (31, 16)], PATCH[1]))
    f.part(lambda p: poly(p, [(46, 22), (45, 7), (33, 16)], WHITE[1]))

    def head(p):
        ball(p, 32, 26, 15.5, 12.5, WHITE)
        for y in range(12, 28):
            for x in range(15, 31):
                if p.get(x, y)[3] and math.hypot((x - 22) / 8, (y - 18) / 8) < 1:
                    p.dot(x, y, PATCH[0] if y < 17 else PATCH[1])
        feather(p, 43, 15)
    f.part(head)
    return f.image


# ---------- the finch ----------

BIRD = {"#": INK, "p": PINK[1], "P": PINK[0], "d": PINK[2], "t": KNIT[1], "T": KNIT[0], "k": KNIT[2],
        "w": "#FFF6F1", "o": "#F2B84B", "e": INK, "h": "#FFFFFF"}
FINCH = {
    "finch": ["....#####.......",
              "...#PPPPp#......",
              "..#PPPpppp#.....",
              "..#PhepppP#.....",
              "oo#PeeppPp#.....",
              ".o#wwpppppp##...",
              "..#wwwpTTTTt#...",
              "..#wwwTTttttt#..",
              "..#wwwTttttkt##.",
              "...#wwwtttkkt##k",
              "....#wwwwwkk###.",
              ".....#######....",
              "......o..o......"],
    "finch_sing": ["....#####.......",
                   "...#PPPPp#......",
                   "oo#PPPpppp#.....",
                   ".o#PhepppP#.....",
                   ".o#PeeppPp#.....",
                   "oo#wwpppppp##...",
                   "..#wwwpTTTTt#...",
                   "..#wwwTTttttt#..",
                   "..#wwwTttttkt##.",
                   "...#wwwtttkkt##k",
                   "....#wwwwwkk###.",
                   ".....#######....",
                   "......o..o......"],
    "finch_up": ["........##......",
                 ".......#TT#.....",
                 "......#TTt#.....",
                 "..####TTtt#.....",
                 ".#PPPpTttk#.....",
                 "#PhepptttkP##...",
                 "oPeeppptkppp###.",
                 "o#wwppppppppkkk#",
                 ".#wwwwpppppp###.",
                 "..##wwwwpp##....",
                 "....######......"],
    "finch_down": ["................",
                   "..####..........",
                   ".#PPPp##........",
                   "#PhepppP##......",
                   "oPeeppppppp####.",
                   "o#wwpTTTtppppkk#",
                   ".#wwwTTttkpp###.",
                   "..##wTttk##.....",
                   "....#Ttk#.......",
                   ".....#k#........",
                   "......#........."],
    "finch_sleep": ["................",
                    "....######......",
                    "...#PPPppp#.....",
                    "..#PPPppppp#....",
                    "..#PeePpppTT##..",
                    ".o#wwppTTTTtt#..",
                    "..#wwwTTttttt##.",
                    "..#wwwwtttkkt#kk",
                    "...##wwwwkk###..",
                    ".....#####......"],
}


def finch(name):
    f = Figure(16, 14)
    rows = FINCH[name]
    grid(f.page, 0, 14 - len(rows), rows, BIRD)
    return f.image


# ---------- the close-up for "peek at me" ----------

def big_face(mood):
    """The kitten filling the window. Eyes are shy, peeking or shining."""
    f = Figure(120, 112)
    f.part(lambda p: ball(p, 60, 108, 44, 30, PINK))                 # shoulders in a scarf

    def ear(points, inner, colour):
        def draw(p):
            poly(p, points, colour)
            poly(p, inner, PINK[1])
            poly(p, [(x * .5 + inner[1][0] * .5, y * .5 + inner[1][1] * .5 + 4) for x, y in inner], PINK[0])
        return draw
    f.part(ear([(17, 48), (20, 4), (56, 24)], [(25, 40), (25, 15), (46, 27)], WHITE[1]))
    f.part(ear([(103, 48), (100, 4), (64, 24)], [(95, 40), (95, 15), (74, 27)], PATCH[1]))

    def head(p):
        ball(p, 60, 56, 47, 38, WHITE)
        for y in range(16, 66):
            for x in range(62, 110):
                edge = math.hypot((x - 90) / 25, (y - 36) / 25) + .05 * math.sin(math.atan2(y - 36, x - 90) * 7)
                if p.get(x, y)[3] and edge < 1:
                    p.dot(x, y, PATCH[0] if (x - 80) + (y - 30) < -4 else PATCH[1])
    f.part(head)

    def face(p):
        for x in (39, 81):
            if mood == "shy":
                for i in range(-9, 10):
                    drop = round(4 * (1 - (i / 9) ** 2))
                    p.rect(x + i, 58 + drop, 1, 2, INK)
                for i in (-9, 9):
                    p.rect(x + i, 59, 1, 2, INK)
            else:
                ball(p, x, 58, 10, 12, (INK, INK, INK))
                ball(p, x, 60, 8, 9, ("#1F6E72", TEAL_EYE, "#7FD0CC"))
                ball(p, x, 58, 4.5, 6.5, (INK, INK, INK))
                p.rect(x - 6, 50, 5, 6, "#FFFFFF")
                p.rect(x + 3, 62, 3, 3, "#FFFFFF")
                if mood == "shine":                                  # is that the light in your eyes?
                    grid(p, x - 1, 63, ["..y..", ".yyy.", "yyyyy", ".yyy.", "..y.."], {"y": "#FFD9A0"})
                    p.rect(x - 7, 49, 7, 7, "#FFFFFF")
                p.rect(x - 11, 47, 3, 2, INK)                        # lashes
                p.rect(x + 9, 47, 3, 2, INK)
        for x in (24, 88):
            for i in range(0, 11, 3):
                for j in range(3):
                    p.rect(x + i - j, 72 + j, 2, 1, BLUSH)
        grid(p, 57, 69, ["pppppp", "pPpppp", ".pppp.", "..pp.."], {"p": PINK[2], "P": PINK[0]})
        smile = ["#.....##.....#", ".#...#..#...#.", "..###....###.."]
        if mood == "shine":
            smile = ["#.....##.....#", "##...####...##", ".######rr####.", "...#rrpprr#...", "....#pppp#....", ".....####....."]
        grid(p, 53, 73, smile, {"#": INK, "r": "#8E3A55", "p": "#F29DB3"})
        for y, tilt in ((66, -1), (71, 0), (76, 1)):
            for i in range(14):
                p.dot(4 + i, y - round(tilt * (13 - i) / 5) * -1, "#D9AEB8")
                p.dot(116 - i, y - round(tilt * (13 - i) / 5) * -1, "#D9AEB8")
        big = ["......tttt", "....ttTTTt", "...tTTTTt.", "..tTTTtt..", ".tTTtt....", "tTttt.....", "Ttt.......", "pp........"]
        big = [ch for row in big for ch in ["".join(c * 2 for c in row)] * 2]     # twice the size, in step with the close-up
        grid(p, 13, 26, big, {"t": KNIT[1], "T": KNIT[0], "p": PINK[1]})
    f.part(face, None)
    return f.image


def big_paw():
    f = Figure(44, 60)

    def paw(p):
        ball(p, 22, 40, 13, 30, WHITE)
        ball(p, 22, 20, 18, 17, WHITE)
        for x in (15, 22, 29):                                       # gaps between the toes
            p.rect(x, 4 if x == 22 else 6, 1, 9, "#C99AA8")
    f.part(paw)
    return f.image


def veil():
    """A sheer veil: every other pixel, with a lace edge and small flowers along the top."""
    f = Figure(136, 112)
    p = f.page
    for y in range(4, 112):
        for x in range(136):
            dx = abs(x - 68)
            outer = 50 + (y - 50) * .26 if y > 50 else 50 * math.sqrt(max(0, 1 - ((50 - y) / 44) ** 2))
            inner = -1 if y < 25 else min(33 + (y - 25) * .6, 44 + (y - 25) * .1)
            wave = outer + 1.5 * math.sin(y * .7)
            if inner < dx < wave:
                if dx > wave - 2:
                    p.dot(x, y, "#FFFFFF", 235)
                elif (x + y) % 2 == 0:
                    p.dot(x, y, "#FFFFFF", 175)
                elif (x + y * 3) % 14 == 1:
                    p.dot(x, y, "#FFFFFF", 235)
    for i, x in enumerate(range(38, 100, 10)):
        y = 26 - round(7 * (1 - ((x - 68) / 32) ** 2))
        colour = (PINK[1], "#FFFFFF", KNIT[0])[i % 3]
        f.part(lambda q, x=x, y=y, c=colour: grid(q, x - 3, y - 3,
               ["..cc..", ".cccc.", "ccyycc", "ccyycc", ".cccc.", "..cc.."], {"c": c, "y": "#FFD9A0"}), "#A8607C")
    return f.image


# ---------- small things ----------

def small(rows, colours, outline=None):
    f = Figure(max(map(len, rows)) + 2, len(rows) + 2)
    f.part(lambda p: grid(p, 1, 1, rows, colours), outline)
    return f.image


def cloud_bed():
    """What they sleep on in dreamland."""
    f = Figure(108, 40)

    def puffs(p):
        for x, y, r in ((16, 25, 11), (31, 19, 11), (47, 23, 12), (62, 19, 11), (78, 22, 12), (92, 26, 11)):
            ball(p, x, y, r, r * .9, ("#FFFFFF", "#FFE3E6", "#EE9FB2"))
        p.rect(14, 26, 80, 9, "#FBD0D6")
    f.part(puffs, "#A8607C")
    return f.image


def props():
    gold = {"y": "#FFD9A0", "w": "#FFFFFF", "o": "#F2B84B"}
    return {
        "star": small(["....y....", "....y....", "...yyy...", "...ywy...", "yyywwwyyy", ".yywwwyy.", "..ywwwy..",
                       "..yyyyy..", ".yyy.yyy.", ".y.....y."], gold),
        "spark": small([".y.", "ywy", ".y."], gold),
        "heart": small([".pp.pp.", "pPppppp", "ppppppp", ".ppppp.", "..ppp..", "...p..."],
                       {"p": PINK[1], "P": "#FFFFFF"}, "#8E3A55"),
        "hint": small([".ww..ww...", "wppwwppw..", "wppwwppwww", ".ww..wwppw", "...ww..ppw", "ww.wwww.w.", "wwwppppww.",
                       ".wwppppw..", "..wwppww..", "...wwww..."], {"w": "#FFFFFF", "p": PINK[1]}, INK),
        "note": small(["..ww", "..w.", "..w.", "www.", "ww.."], {"w": "#FFFFFF"}, "#33888A"),
        "sniff": small([".ww..", "wwww.", "wwwww", ".www."], {"w": "#FFFFFF"}, "#EE9FB2"),
        "puff": small(["..www...", ".wwwwww.", "wwwwwwww", "wwwwwwww", ".wwwwww.", "..ww.w.."], {"w": "#FFFFFF"}, "#F9C6D0"),
    }


FOOD = {"bread": "65_loafbread", "ramen": "87_ramen"}


def food(folder):
    if folder:
        return {name: Image.open(next(Path(folder).rglob(f"{file}.png"))).convert("RGBA") for name, file in FOOD.items()}
    old = json.loads((ROOT / "js/atlas.js").read_text().split("=", 1)[1].rstrip(";\n"))
    sheet = Image.open(ROOT / "art/sprites.png").convert("RGBA")
    return {name: sheet.crop((x, y, x + w, y + h)) for name in FOOD for x, y, w, h in [old[name]]}


def poses():
    return {
        "puppy": puppy(), "puppy_blink": puppy("closed"), "puppy_wag": puppy("happy", tail=3),
        "puppy_happy": puppy("happy"),
        "puppy_tug": puppy(arms="right", turn=-1), "puppy_tug_happy": puppy("happy", arms="right", turn=-1),
        "puppy_tug_sad": puppy("sad", "sniff", arms="right", turn=-1),
        "puppy_right": puppy(turn=1), "puppy_right_wag": puppy(turn=1, tail=3),
        "puppy_right_happy": puppy("happy", turn=1),
        "puppy_wonky": puppy("open", "wonky", 1, ears=3), "puppy_meow": puppy("happy", "meow", 1, ears=2),
        "puppy_sniff": puppy("gigil", "sniff", 1, tail=3, ears=1), "kitten_sniff": kitten("gigil", "tiny", -1, tail=2, ears=1), "puppy_kiss": puppy("closed", "kiss", 1, tail=3),
        "puppy_head_sleep": puppy("closed", head_only=True), "puppy_head_wake": puppy("happy", turn=1, head_only=True),
        "puppy_back": puppy_back(), "puppy_back_wag": puppy_back(2),
        "kitten": kitten(), "kitten_blink": kitten("closed"), "kitten_happy": kitten("happy", tail=2),
        "kitten_left": kitten(turn=-1), "kitten_left_happy": kitten("happy", turn=-1, tail=2),
        "kitten_meow": kitten("happy", "meow", -1, ears=1), "kitten_kiss": kitten("closed", "kiss", -1, tail=2),
        "kitten_noodle": kitten("happy", noodle=True), "kitten_noodle_left": kitten("happy", turn=-1, noodle=True),
        "kitten_back": kitten_back(), "kitten_hug": kitten("happy", turn=-1, paws="up", tail=2),
        "kitten_head_sleep": kitten("closed", "tiny", head_only=True),
        "kitten_head_wake": kitten("open", turn=-1, head_only=True), "kitten_head_smile": kitten("happy", turn=-1, head_only=True),
        "kitten_dizzy": kitten("dizzy", "wavy", tail=2, ears=1),
        "face_shy": big_face("shy"), "face_peek": big_face("peek"), "face_shine": big_face("shine"),
        "big_paw": big_paw(), "veil": veil(), "cloud_bed": cloud_bed(),
        **{name: finch(name) for name in FINCH},
        **props(),
    }


def main():
    pictures = {**poses(), **food(sys.argv[1] if len(sys.argv) > 1 else None)}
    width, x, y, row, atlas = 512, 0, 0, 0, {}
    ordered = sorted(pictures.items(), key=lambda item: -item[1].height)
    for name, picture in ordered:
        if x + picture.width > width:
            x, y, row = 0, y + row, 0
        atlas[name] = [x, y, picture.width, picture.height]
        x, row = x + picture.width, max(row, picture.height)
    sheet = Image.new("RGBA", (width, y + row))
    for name, picture in ordered:
        sheet.paste(picture, tuple(atlas[name][:2]))
    sheet.save(ROOT / "art/sprites.png", optimize=True)
    (ROOT / "js/atlas.js").write_text("// Made by tools/characters.py: [x, y, width, height] of each pose.\nconst ATLAS = "
                                      + json.dumps(atlas) + ";\n")
    print(sheet.size, len(atlas), "poses")


if __name__ == "__main__":
    main()
