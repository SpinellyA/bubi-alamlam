"""Paints the six places. Every picture is 560 x 366, with the action around (320, 150).

    python tools/places.py [name ...]

Phones see a narrow strip around x = 320 and read the poem on the calm area below y = 210.
Wide screens see far to the left, and read the poem on the calm wall around x = 70 to 250.
Light comes from the upper left, so shadows fall a little to the right.
"""

import math
import random
import sys
from pathlib import Path

from PIL import Image

from pixelkit import Layer, dither

ART = Path(__file__).resolve().parent.parent / "art"
W, H = 560, 366
CX = 320

MILK, SHELL, ROSE, BLUSH, BERRY = "#FFF6F1", "#FFE3E6", "#F9C6D0", "#EE9FB2", "#A83E63"
MIST, AQUA, TEAL, DEEP, INKTEAL = "#D9F0EC", "#A9DAD5", "#5FB3B0", "#17656A", "#0F4A50"
DUSK, NIGHT, PLUM, LAMP, CRUST, WOOD = "#1F5560", "#12333F", "#3A2238", "#FFD9A0", "#D99A5B", "#8A5238"
SEAM = "#D98BA2"                                             # stitching and folds in pink cloth
LEAVES = ("#7CC7BF", "#3F9896", "#23757A")                   # lit side, shaded side, edge


# ---------- brushes ----------

def sheet():
    return Layer(W, H, tiles=False)


def save(layer, path):
    """A palette PNG that keeps every colour exactly. (Pillow's own palette turned white clouds mint.)"""
    colours = sorted({pixel for pixel in layer.image.getdata()}, key=lambda c: c[3])
    if len(colours) > 256:
        raise ValueError(f"{path.name} has {len(colours)} colours; a palette holds 256")
    number = {colour: i for i, colour in enumerate(colours)}
    picture = Image.new("P", layer.image.size)
    picture.putdata([number[pixel] for pixel in layer.image.getdata()])
    picture.putpalette([part for colour in colours for part in colour[:3]])
    clear = {"transparency": 0} if colours[0][3] == 0 else {}
    picture.save(path, optimize=True, **clear)


def bands(p, x, y, w, h, colours):
    """A sky: flat colours that dither into each other."""
    for j in range(h):
        spot = j / h * (len(colours) - 1)
        i = min(int(spot), len(colours) - 2)
        part = max(0, min(1, (spot - i - .5) * 2.4 + .5))
        for k in range(w):
            p.dot(x + k, y + j, colours[i + 1] if part > dither(x + k, y + j) else colours[i])


def oval(p, cx, cy, rx, ry, colour):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                p.dot(x, y, colour)


def thing(page, draw, ink=INKTEAL):
    """Something with an outline: drawn on its own sheet, outlined, then laid on the page."""
    layer = sheet()
    draw(layer)
    if ink:
        layer.outline(ink)
    layer.onto(page)


def light(p, cx, cy, rx, ry, colour, alpha, steps=(.9, .55)):
    """A pool of light in flat steps, dithered only where one step meets the next."""
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            for edge in steps:
                if (edge - d) / .2 + .5 > dither(x, y):
                    blend(p, x, y, colour, alpha)


def blend(p, x, y, colour, alpha):
    if not (0 <= x < W and 0 <= y < H):
        return
    r, g, b, a = p.get(x, y)
    if a:
        new = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
        p.pixels[int(x), int(y)] = tuple(round(o + (n - o) * alpha) for o, n in zip((r, g, b), new)) + (a,)


def pane_light(p, spans, top, bottom, slant, colour, alpha):
    """Sun through a window, lying on a flat surface: one leaning patch for each pane."""
    for y in range(top, bottom):
        shift = round((y - top) * slant)
        for left, right in spans:
            for x in range(left, right):
                blend(p, x + shift, y, colour, alpha)


def contact(p, x, foot, w, colour, alpha=.45):
    """The small shadow under something that stands on a surface, falling to the right."""
    for i in range(round(w) + 3):
        blend(p, round(x) + 1 + i, foot, colour, alpha)
        if i > 1 and i % 2:
            blend(p, round(x) + 1 + i, foot + 1, colour, alpha)


def cloud(p, x, y, size, top, under):
    """Round on top, nearly flat underneath, with its shade along the bottom of each puff."""
    puffs = ((-1.1, .2, .5), (-.4, -.2, .75), (.45, -.05, .62), (1.1, .25, .42))
    base = round(y + size * .38)
    body = set()
    for py in range(round(y - size), base + 1):
        for px in range(round(x - size * 2), round(x + size * 2) + 1):
            if any(math.hypot(px + .5 - x - dx * size, (py + .5 - y - dy * size) / .8) <= r * size for dx, dy, r in puffs):
                body.add((px, py))
    body -= {(px, py) for px, py in body if py == base and not {(px - 2, py), (px + 2, py)} <= body}
    depth = max(2, round(size * .28))
    for px, py in body:
        shaded = (px + 1, py + depth) not in body
        p.dot(px, py, under if shaded else top)


def plant(page, x, foot, size, pot=(ROSE, BLUSH), leaves=LEAVES):
    """A potted plant with arching, pointed leaves. Each leaf has a lit half and a shaded half."""
    lit, shaded, edge = leaves

    def leaf(p, angle, reach, grow):
        for step in range(reach * 2):
            t = step / (reach * 2 - 1)
            half = size * .17 * min(.5 + t * 1.5, (1 - t) * 1.5)       # widest a third of the way, then to a point
            px = x + math.sin(angle) * t * reach
            py = foot - size - math.cos(angle) * t * reach + t * t * abs(math.sin(angle)) * reach * .75
            for k in range(-int(half * 2) - grow * 2, int(half * 2) + grow * 2 + 1):
                side = k / 2
                p.dot(round(px + math.cos(angle) * side), round(py + math.sin(angle) * side),
                      edge if grow else lit if side < .3 else shaded)

    def foliage(p):
        for angle, reach in ((-1.2, 1.3), (1.15, 1.25), (-.7, 1.55), (.72, 1.5), (.08, 1.6), (-.3, 1.75), (.4, 1.3)):
            leaf(p, angle, round(size * reach), 1)
            leaf(p, angle, round(size * reach), 0)
    thing(page, foliage)

    def body(p):
        for j in range(size):
            half = round(size * .56 - j * .16)
            p.rect(x - half, foot - size + j, half * 2, 1, pot[0])
            p.rect(x + round(half * .35), foot - size + j, half - round(half * .35), 1, pot[1])
        rim = round(size * .68)
        p.rect(x - rim, foot - size, rim * 2, 3, pot[0])
        p.rect(x + round(rim * .4), foot - size, rim - round(rim * .4), 3, pot[1])
        p.rect(x - round(size * .5), foot - size + 3, size, 1, pot[1])
    thing(page, body)


def frame(page, x, y, w, h, wood, paper, draw=None):
    def body(p):
        p.rect(x, y, w, h, wood)
        p.rect(x + 2, y + 2, w - 4, h - 4, paper)
        if draw:
            draw(p, x + 2, y + 2, w - 4, h - 4)
    thing(page, body)


def ball(page, x, y, r, tones, strand=True):
    """A ball of wool: shade on the lower right, and a few strands wound round it."""
    def body(p):
        oval(p, x, y, r, r, tones[1])
        oval(p, x - r * .22, y - r * .22, r * .78, r * .78, tones[0])
        if strand:
            for i in range(-r + 2, r - 1):
                for lower in (-3, 1):
                    if math.hypot(i, i * .45 + lower) < r - 1:
                        p.dot(x + i, y + round(i * .45 + lower), tones[1])
    thing(page, body)


def behind_poem(x, y):
    """Where wide screens set the words: no stars here, they look like stray punctuation."""
    return 62 < x < 256 and 34 < y < 166


def starfield(p, dice, count, width, height, colours, avoid, left=0, top=0):
    """Scattered stars, never two close enough to look like one smudge. Returns where they are."""
    stars = []
    for _ in range(count):
        x, y = left + dice.randrange(width), top + int(dice.random() ** 1.2 * height)
        colour = dice.choice(colours)
        if avoid(x, y) or any(math.dist((x, y), star) < 6 for star in stars):
            continue
        stars.append((x, y))
        p.dot(x, y, colour)
    return stars


def curtain(page, x, y, w, h, side, tones, tie=True):
    """side -1 hangs at the left of a window and is gathered to the left; +1 mirrors it."""
    def body(p):
        for j in range(h):
            t = j / h
            gather = .42 * math.exp(-((t - .62) / .2) ** 2) if tie else 0
            width = round(w * (1 - gather))
            for i in range(width):
                fold = math.sin(i / max(1, width) * math.pi * 5)
                tone = tones[0] if fold > .45 else tones[2] if fold < -.55 else tones[1]
                p.dot(x + i if side < 0 else x + w - 1 - i, y + j, tone)
        if tie:
            ty = y + round(h * .62)
            for i in range(round(w * .6) + 1):
                p.rect(x + i if side < 0 else x + w - 1 - i, ty - 1, 1, 3, LAMP)
    thing(page, body, "#8E4A66")


def books(page, x, foot, seed, count, palette):
    """A row of books that never puts two of the same colour side by side."""
    rng = random.Random(seed)
    last = None
    for _ in range(count):
        w, h = rng.randint(4, 6), rng.randint(13, 18)
        last = colour = rng.choice([c for c in palette if c != last])

        def body(p, x=x, w=w, h=h, colour=colour):
            p.rect(x, foot - h, w, h, colour)
            p.rect(x, foot - h + 3, w, 1, MILK if colour != MILK else BLUSH)
            p.rect(x, foot - 4, w, 1, MILK if colour != MILK else BLUSH)
        thing(page, body)
        x += w + 1
    return x


def bunting(page, x0, x1, y, sag, colours):
    n = 0
    for x in range(x0, x1):
        t = (x - x0) / (x1 - x0)
        yy = y + round(sag * 4 * t * (1 - t))
        page.dot(x, yy, "#8E4A66")
        if (x - x0) % 16 == 4 and x + 9 < x1:
            colour = colours[n % len(colours)]
            n += 1
            for j in range(9):
                half = (9 - j) // 2
                page.rect(x + 4 - half, yy + 1 + j, half * 2 + 1, 1, colour)


# ---------- the hill, where he wishes ----------

WISHING_STAR = (320, 96)


def hill(name, sky, stars, far, near, grass, bloom):
    """Night and dawn share every shape. Each kind of thing has its own dice, so changing
    the number of stars never moves a flower."""
    p = sheet()
    bands(p, 0, 0, W, 190, sky)

    def kept_clear(x, y):                                    # the words, the wishing star, the puppy's head
        return behind_poem(x, y) or math.dist((x, y), WISHING_STAR) < 16 or (abs(x - CX) < 28 and y > 128)
    for n, (x, y) in enumerate(starfield(p, random.Random(8), stars, W, 150, (MILK, LAMP, AQUA), kept_clear)):
        if n % 9 == 4:                                       # a few twinkle
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                blend(p, x + i, y + j, MILK, .45)

    ridge = [round(174 + 7 * math.sin(x / 61 + 2) + 3 * math.sin(x / 13)) for x in range(W)]
    for x in range(W):                                       # two far ranges
        for y in range(round(165 + 9 * math.sin(x / 47) + 5 * math.sin(x / 19 + 1)), 215):
            p.dot(x, y, far[0])
        for y in range(ridge[x], H):
            p.dot(x, y, far[1])
    for hx in (90, 104, 158, 430, 528):                      # a town far away, standing on the ridge
        ground = max(ridge[hx:hx + 10]) + 2
        p.rect(hx, ground - 8, 10, 9, near[1])
        for j in range(5):
            p.rect(hx - 1 + j, ground - 9 - j, 12 - j * 2, 1, near[1])
        p.rect(hx + 4, ground - 5, 2, 2, LAMP)

    top = [round(192 + ((x - CX) / 118) ** 2 * 5 + 1.4 * math.sin(x / 17)) for x in range(W)]
    for x in range(W):
        for y in range(top[x], H):
            p.dot(x, y, grass[0] if y < top[x] + 2 else near[0])
    dice = random.Random(81)
    for _ in range(900):                                     # grass, thinning where the poem sits
        x, d = dice.randrange(W), int(dice.random() ** 2.6 * 60)
        y = top[x] + d
        tone = grass[0] if d < 9 else grass[1]
        for j in range(dice.randint(2, 4)):
            p.dot(x + (j > 1), y - j, tone)
    dice = random.Random(82)
    planted = []
    for _ in range(90):                                      # flowers, never touching each other
        x, d, c = dice.randrange(W), dice.randint(3, 15), dice.choice(bloom)
        y = top[x] + d
        if abs(x - CX) < 10 or any(abs(x - a) < 8 and abs(y - b) < 6 for a, b in planted):
            continue
        planted.append((x, y))
        p.rect(x - 1, y, 3, 1, c)
        p.rect(x, y - 1, 1, 3, c)
        p.dot(x, y, LAMP if c != LAMP else BLUSH)

    def trunk(q):                                            # one tree, to frame wide screens
        for j in range(78):
            flare = max(0, 6 - j) ** 1.4 * .6                # roots spread into the grass
            left = 470 + math.sin(j / 15) * 2 - flare
            q.rect(left, 204 - j, 9 + flare * 2, 1, near[1])
        for j in range(16):                                  # two boughs
            q.rect(469 - j, 146 - j, 4, 2, near[1])
            q.rect(476 + j, 142 - j, 4, 2, near[1])
    thing(p, trunk, near[2])
    clumps = ((440, 133, 15), (510, 134, 16), (452, 119, 21), (496, 117, 22), (474, 101, 25), (476, 128, 18))

    def leaves(q):
        for bx, by, br in clumps:
            oval(q, bx, by, br, br * .8, near[0])
    thing(p, leaves, near[2])
    dice = random.Random(83)
    for bx, by, br in clumps:                                # each clump is lit from the upper left
        for y in range(round(by - br), round(by + br)):
            for x in range(bx - br, bx + br):
                d = math.hypot((x - bx + br * .3) / br, (y - by + br * .28) / (br * .8))
                if (.62 - d) * 1.6 > dither(x, y):
                    p.dot(x, y, grass[1])
        for _ in range(br):                                  # leaf flecks, and a little blossom
            a, r = dice.random() * 6.3, dice.random() ** .5 * .82
            x, y, blossom = bx + math.cos(a) * r * br, by + math.sin(a) * r * br * .8, dice.random() < .3
            p.rect(x, y, 2, 2 if blossom else 1, bloom[0] if blossom else grass[0])
    save(p, ART / f"{name}.png")


def hill_night():
    hill("hill-night", ("#0C2733", NIGHT, "#17404C", DUSK, "#2F6E78", "#5C8791"), 170,
         ("#2A5F6A", "#1D4C58"), ("#103A43", "#0C2F39", "#08242D"), ("#2B7472", "#1A535A"), (BLUSH, ROSE, AQUA))


def hill_dawn():
    hill("hill-dawn", ("#12333F", "#153A46", "#17404C", "#1B4B56", DUSK, "#2A5568", "#6A6B89", "#C98BA4", "#FFC2BE"), 50,
         ("#DE9BAF", "#96738F"), ("#1C525A", "#174750", "#0F3740"), ("#5FB3A6", "#2C6F72"), (ROSE, SHELL, LAMP))


# ---------- 1. the window seat ----------

def window_seat(name, rain):
    p = sheet()
    wall, stripe = ("#CFE6E4", "#C6E0DE") if rain else (MIST, "#CFEBE6")
    p.rect(0, 0, W, 190, wall)
    for x in range(0, W, 24):
        p.rect(x, 0, 12, 190, stripe)

    x, y, w, h = 262, 34, 116, 128                           # the view
    bands(p, x, y, w, h, ("#7FA9B2", "#93B9BF", "#A9C8CB") if rain else ("#9ED9D8", "#C5E9E4", SHELL, "#FFD9D0"))
    for cx, cy, s in ((291, 69, 12), (350, 75, 12)):    # the same clouds, grey then white
        cloud(p, cx, cy, s, *(("#A3C0C6", "#7C9FA9") if rain else ("#FFFFFF", ROSE)))
    roofs = ((258, 128, 24, "#E79AAE"), (284, 136, 20, "#6BB5B2"), (306, 124, 26, "#D98BA2"), (334, 134, 18, "#88C7C2"), (354, 126, 28, "#EFA9B8"))
    for rx, ry, rw, colour in roofs:
        def house(q, rx=rx, ry=ry, rw=rw, colour=colour):
            q.rect(rx, ry, rw, 162 - ry, "#BFD3D3" if rain else MILK)
            for j in range(9):
                q.rect(rx - 2 + j, ry - 1 - j, rw + 4 - j * 2, 1, colour)
            for k in range(2):
                q.rect(rx + 4 + k * (rw - 13), ry + 7, 5, 6, LAMP if rain else "#8CCFCB")
        thing(p, house, "#5E8E95" if rain else "#7FB5B5")
    p.rect(x, 162, w, H - 162, wall)

    def panes(q):
        for i in range(5):
            q.rect(x - 5, y - 5 + i, w + 10, 1, TEAL)
            q.rect(x - 5 + i, y - 5, 1, h + 10, TEAL)
            q.rect(x + w + i, y - 5, 1, h + 10, "#3F9896")
        q.rect(x + w / 2 - 2, y, 4, h, TEAL)
        q.rect(x, y + 50, w, 3, TEAL)
        q.rect(x - 12, y + h, w + 24, 7, AQUA)
    thing(p, panes)
    p.rect(248, 27, 144, 3, WOOD)
    curtain(p, 236, 29, 34, 142, -1, (SHELL, ROSE, BLUSH))
    curtain(p, 370, 29, 34, 142, 1, (SHELL, ROSE, BLUSH))
    frame(p, 446, 60, 30, 36, TEAL, MILK, lambda q, a, b, c, d: (oval(q, a + 13, b + 20, 7, 6, ROSE), q.rect(a + 7, b + 10, 3, 6, ROSE), q.rect(a + 16, b + 10, 3, 6, ROSE)))

    p.rect(0, 176, W, 3, INKTEAL)                            # the long seat
    p.rect(0, 179, W, 16, ROSE)
    p.rect(0, 179, W, 3, SHELL)
    p.rect(0, 191, W, 4, BLUSH)
    if not rain:                                             # sun through the two panes, on the seat only
        pane_light(p, ((280, 316), (322, 358)), 179, 191, 1.5, "#FFF3D6", .75)
    for bx in range(45, W, 50):
        p.rect(bx, 188, 2, 2, BERRY)
    p.rect(0, 195, W, 2, INKTEAL)
    face = "#E3F1EF" if rain else "#EEF8F5"
    p.rect(0, 197, W, H - 197, face)
    p.rect(0, 197, W, 4, "#C3DEDB")
    for bx in range(70, W, 170):
        p.rect(bx, 204, 1, H, "#D6EAE7")

    def cushion(cx, a, b):
        def body(q):
            for j in range(28):
                half = 15 + 3 * math.sin(j / 27 * math.pi) - (2 if j in (0, 27) else 0)
                q.rect(cx - half, 156 + j, half * 2, 1, a if (j // 4) % 2 else b)
        return body
    for left, foot, wide in ((407, 185, 34), (205, 185, 34), (462, 185, 15), (82, 185, 11), (117, 185, 36), (160, 185, 27)):
        contact(p, left, foot, wide, BERRY)
    thing(p, cushion(424, AQUA, MILK))
    thing(p, cushion(222, BLUSH, SHELL), "#8E4A66")
    plant(p, 470, 184, 15)
    plant(p, 88, 184, 11, (AQUA, TEAL))
    books(p, 118, 184, 3, 6, (BLUSH, TEAL, ROSE, "#88C7C2", CRUST))
    # a little picture leaning on the wall: on the wall itself, short screens cut it in half
    frame(p, 161, 157, 25, 27, TEAL, SHELL, lambda q, a, b, c, d: (
        q.rect(a + 10, b + 11, 1, 10, DEEP), oval(q, a + 10.5, b + 8, 5, 5, BLUSH), oval(q, a + 10.5, b + 8, 2, 2, LAMP)))
    save(p, ART / f"{name}.png")


# ---------- 2. the rug ----------

def playroom():
    p = sheet()
    p.rect(0, 0, W, 172, SHELL)
    for y in range(8, 164, 16):                              # tiny sprigs on the wallpaper
        for x in range((y // 16 % 2) * 12, W, 24):
            p.dot(x, y, ROSE)
            p.dot(x + 1, y - 1, ROSE)
            p.dot(x - 1, y - 1, ROSE)
    p.rect(0, 164, W, 8, MILK)
    p.rect(0, 171, W, 1, BLUSH)
    p.rect(0, 172, W, H - 172, "#FFF0EC")                    # floorboards, very quiet
    for y in range(184, H, 14):
        p.rect(0, y, W, 1, "#FBE2DF")
        for x in range((y * 37) % 90, W, 90):
            p.rect(x, y, 1, 14, "#FBE2DF")

    bunting(p, 232, 424, 24, 7, (BLUSH, TEAL, MILK, AQUA, BERRY))
    bunting(p, 40, 232, 24, 7, (AQUA, BLUSH, MILK, TEAL))

    def shelf(q):
        q.rect(268, 112, 104, 59, AQUA)
        for left in (272, 322):
            for top, high in ((116, 21), (141, 25)):
                q.rect(left, top, 46, high, DEEP)
                q.rect(left, top, 46, 2, INKTEAL)            # the board above shades each opening
        q.rect(371, 113, 1, 58, TEAL)
        q.rect(266, 109, 108, 4, TEAL)
        for left in (270, 362):
            q.rect(left, 171, 8, 3, TEAL)
    contact(p, 268, 175, 104, SEAM, .4)
    thing(p, shelf)
    p.rect(279, 172, 82, 2, "#F3CFD0")                       # shade under it, between its feet
    books(p, 275, 136, 5, 5, (BLUSH, ROSE, TEAL, LAMP))
    books(p, 342, 136, 9, 4, (ROSE, MILK, BLUSH, TEAL))
    ball(p, 332, 131, 5, (LAMP, CRUST), strand=False)
    plant(p, 284, 108, 9)
    frame(p, 332, 82, 28, 26, BLUSH, MILK, lambda q, a, b, c, d: (oval(q, a + 8, b + 14, 5, 5, CRUST), oval(q, a + 16, b + 14, 5, 5, ROSE)))

    def lamp(q):
        q.rect(406, 92, 2, 82, WOOD)
        q.rect(400, 174, 14, 2, WOOD)
        for j in range(20):
            half = round(9 + j * .25)
            q.rect(407 - half, 74 + j, half * 2, 1, BLUSH if j % 5 else SHELL)
    contact(p, 400, 177, 14, SEAM, .4)
    thing(p, lamp, "#8E4A66")
    contact(p, 460, 187, 20, SEAM, .4)
    plant(p, 470, 186, 18, (AQUA, TEAL))

    for y in range(184, 205, 2):                             # the fringe goes down first, the rug on top of it
        edge = round(92 * math.sqrt(1 - ((y - 194) / 17) ** 2))
        p.rect(CX - edge - 5, y, 12, 1, TEAL)
        p.rect(CX + edge - 7, y, 12, 1, TEAL)

    def rug(q):
        oval(q, CX, 194, 92, 17, TEAL)
        oval(q, CX, 194, 86, 14.5, MILK)
        oval(q, CX, 194, 82, 13, AQUA)
        oval(q, CX, 194, 60, 8.5, "#BFE5E0")
    thing(p, rug, DEEP)

    ball(p, 192, 170, 8, (BLUSH, "#D97C95"))
    ball(p, 206, 169, 8, (TEAL, "#3F9896"))

    def basket(q):
        for j in range(22):
            half = 17 - j // 5
            for i in range(-half, half):
                q.dot(200 + i, 172 + j, CRUST if (i // 4 + j // 3) % 2 else "#C98549")
        q.rect(182, 172, 36, 3, CRUST)
    contact(p, 187, 195, 26, SEAM, .4)
    thing(p, basket, WOOD)
    save(p, ART / "playroom.png")


# ---------- 3. the kitchen ----------

def kitchen():
    p = sheet()
    p.rect(0, 0, W, 200, "#FBD0D6")
    for x in range(0, W, 28):
        p.rect(x, 0, 14, 200, "#FACAD2")
    light(p, CX, 74, 96, 62, "#FFE2B8", .22)             # warm wall round the window, before anything covers it
    for y in range(128, 186, 12):                            # teal tiles behind the table
        for x in range(0, W, 12):
            tone = "#8CCFCB" if (x // 12 * 7 + y // 12 * 5) % 6 else AQUA
            p.rect(x, y, 11, 11, tone)
            p.rect(x, y, 11, 1, "#B9E4DF")
            p.rect(x + 11, y, 1, 12, "#6DBBB8")
        p.rect(0, y + 11, W, 1, "#6DBBB8")
    p.rect(0, 124, W, 4, MILK)
    p.rect(0, 127, W, 1, TEAL)

    x, y, w, h = 280, 34, 80, 78                             # late sun outside
    bands(p, x, y, w, h, ("#FFC59B", "#FFD3A6", "#FFE2B8", "#FFEBD0"))
    oval(p, 340, 86, 12, 12, "#FFF6DC")
    for i in range(w):
        near = round(104 + 2 * math.sin(i / 9 + 2))
        for j in range(round(96 + 4 * math.sin(i / 11)), y + h):
            p.dot(x + i, j, "#E99B8F" if j < near else "#C9788A")

    def panes(q):
        for i in range(4):
            q.rect(x - 4, y - 4 + i, w + 8, 1, MILK)
            q.rect(x - 4, y + h + i, w + 8, 1, MILK)
            q.rect(x - 4 + i, y - 4, 1, h + 8, MILK)
            q.rect(x + w + i, y - 4, 1, h + 8, SHELL)
        q.rect(x + w / 2 - 1, y, 3, h, MILK)
        q.rect(x - 9, y + h + 3, w + 18, 5, MILK)
        q.rect(x - 9, y + h + 7, w + 18, 1, ROSE)
    thing(p, panes, "#8E4A66")
    plant(p, 291, 115, 8, (AQUA, TEAL))                      # on the sill

    def valance(q):
        for i in range(98):
            drop = 15 + round(3 * abs(math.sin(i / 98 * math.pi * 6)))
            for j in range(drop):
                q.dot(271 + i, 27 + j, TEAL if (i // 5 + j // 5) % 2 else MILK)
    thing(p, valance)

    shelf = 396                                              # a shelf of jars, with cups on hooks
    thing(p, lambda q: (q.rect(shelf, 98, 92, 5, WOOD), q.rect(shelf, 98, 92, 1, CRUST)), PLUM)
    for i, (jar, lid) in enumerate(((AQUA, BLUSH), (LAMP, TEAL), (ROSE, WOOD), (MILK, TEAL))):
        jx, jh = shelf + 6 + i * 22, 18 + (i * 5) % 9
        thing(p, lambda q, jx=jx, jh=jh, jar=jar, lid=lid: (
            q.rect(jx, 97 - jh, 14, jh, jar), q.rect(jx + 2, 99 - jh, 2, jh - 5, "#FFFFFF"),
            q.rect(jx + 1, 94 - jh, 12, 3, lid)), PLUM)
    for i, c in enumerate((TEAL, MILK, BLUSH)):
        mx = shelf + 7 + i * 24
        thing(p, lambda q, mx=mx, c=c: (
            q.rect(mx, 108, 11, 10, c), q.rect(mx + 1, 118, 9, 1, c), q.rect(mx + 1, 109, 2, 7, "#FFFFFF"),
            q.rect(mx + 11, 109, 3, 1, c), q.rect(mx + 13, 110, 1, 4, c), q.rect(mx + 11, 114, 3, 1, c)), PLUM)
        p.rect(mx + 5, 104, 1, 3, PLUM)
    save(p, ART / "kitchen.png")
    table()


TABLE_ROWS = (186, 189, 193, 198, 204)                       # squares get taller as they come nearer


def table():
    """The table goes in front of them: a top seen from above, then the cloth hanging down."""
    t = sheet()
    checks = (MILK, ROSE, BLUSH)
    hanging = ("#F9E6E4", "#F0B4C1", "#E08CA2")
    t.rect(0, 185, W, 1, "#8E4A66")
    for y in range(186, 204):
        row = sum(y >= edge for edge in TABLE_ROWS)
        spread = .96 + .04 * (y - 186) / 17                  # the checks lean in towards the far edge
        for x in range(W):
            t.dot(x, y, checks[math.floor((x + .5 - CX) / (10 * spread)) % 2 + row % 2])
    for x in range(W):
        column = math.floor((x + .5 - CX) / 10) % 2
        t.dot(x, 204, SEAM)                                  # the edge, where the cloth turns down
        for y in range(205, 211 + (x % 10 not in (0, 9))):
            t.dot(x, y, hanging[column + (y < 209)])
    for x in range(W):
        for y in range(211, H):
            if not t.get(x, y)[3]:
                t.dot(x, y, "#EFD3D3" if y < 213 else MILK)
    save(t, ART / "table.png")


# ---------- 4. the sunset window ----------

def sunset():
    p = sheet()
    bands(p, 0, 0, W, 210, ("#EE9FB2", "#F4AEBB", "#F9C0C4", "#FFD0C2", "#FFDDC0", "#FFE8CB"))
    oval(p, 276, 141, 42, 42, "#FFE2BC")                     # low on her left, the side her face is lit from
    oval(p, 276, 141, 33, 33, "#FFF1D6")
    for cx, cy, s in ((407, 84, 9), (520, 96, 15), (60, 166, 9), (178, 164, 11)):
        cloud(p, cx, cy, s, "#FFE6DC", "#F6B3BE")
    for x in range(W):                                       # two ranges of hills
        for y in range(round(172 + 5 * math.sin(x / 33 + 2) + 2 * math.sin(x / 11)), H):
            p.dot(x, y, "#EFA9B4")
        for y in range(round(181 + 6 * math.sin(x / 41) + 3 * math.sin(x / 15)), H):
            p.dot(x, y, "#E08FA6")
    curtain(p, 505, 0, 55, 300, 1, ("#CDEBE7", AQUA, "#7CC4C0"), tie=False)
    curtain(p, 0, 0, 38, 300, -1, ("#CDEBE7", AQUA, "#7CC4C0"), tie=False)

    p.rect(0, 200, W, H - 200, ROSE)                         # a knitted blanket over the sill
    p.rect(0, 199, W, 1, "#8E3A55")
    p.rect(0, 200, W, 3, SHELL)
    for y in range(206, H, 6):
        for x in range(0, W, 6):
            p.dot(x, y, "#F5BAC6")
            p.dot(x + 1, y + 1, "#F5BAC6")
            p.dot(x + 5, y + 1, "#F5BAC6")
    save(p, ART / "sunset.png")


# ---------- 5. the bed, and the sky she winds ----------

def bedroom(name, dawn):
    """Night and dawn share every shape; only the colours, the stars and the lamp change."""
    p = sheet()
    wall, panel = ("#3F7A80", "#3A737A") if dawn else (DUSK, "#1C4F5A")
    p.rect(0, 0, W, 205, wall)
    for x in range(0, W, 28):
        p.rect(x, 0, 14, 205, panel)
    if not dawn:                                             # lamplight, on the wall only
        light(p, 408, 136, 62, 52, LAMP, .13)

    x, y, w, h = 272, 14, 96, 78
    bands(p, x, y, w, h, ("#A9CDD0", "#F0C0C6", "#FFD3C8", "#FFEBCB") if dawn else ("#0C2733", NIGHT, "#17404C"))
    if not dawn:
        starfield(p, random.Random(4), 30, w, h, (MILK, LAMP, AQUA), lambda *spot: False, x, y)

    def panes(q):
        for i in range(4):
            q.rect(x - 4, y - 4 + i, w + 8, 1, TEAL)
            q.rect(x - 4, y + h + i, w + 8, 1, TEAL)
            q.rect(x - 4 + i, y - 4, 1, h + 8, TEAL)
            q.rect(x + w + i, y - 4, 1, h + 8, "#3F9896")
        q.rect(x + w / 2 - 1, y, 3, h, TEAL)
    thing(p, panes, "#0A2630")
    cloth = (SHELL, ROSE, BLUSH) if dawn else (ROSE, BLUSH, "#C97891")
    curtain(p, 246, 8, 28, 100, -1, cloth)
    curtain(p, 366, 8, 28, 100, 1, cloth)

    p.rect(0, 205, W, H - 205, "#1D4E5A" if dawn else NIGHT)             # floor
    p.rect(0, 205, W, 1, "#0A2630")
    for fy in range(222, H, 16):
        p.rect(0, fy, W, 1, "#1A4854" if dawn else "#10303B")

    rail, board, groove = ("#F0B878", "#C98A55", "#A5683F") if dawn else (CRUST, "#A8693F", WOOD)

    def headboard(q):
        for j in range(60):
            half = 66 - max(0, 9 - j) ** 2 * .16
            q.rect(CX - half, 106 + j, half * 2, 1, rail if j < 4 else board)
        for i in range(-52, 53, 13):
            q.rect(CX + i, 114, 1, 50, groove)
    thing(p, headboard, PLUM)
    pillow, fold = ("#FFF8E8", "#FFE0CC") if dawn else (MILK, "#F3DDE0")
    for px in (CX - 29, CX + 29):
        thing(p, lambda q, px=px: (oval(q, px, 146, 27, 13, pillow), oval(q, px + 3, 151, 22, 7, fold)), "#8E4A66")

    def table_by_the_bed(q):
        q.rect(397, 162, 23, 42, board)
        q.rect(395, 159, 27, 4, rail)
        q.rect(400, 169, 17, 11, groove)
        q.rect(407, 173, 3, 3, LAMP)
        q.rect(397, 204, 4, 5, groove)
        q.rect(416, 204, 4, 5, groove)
    thing(p, table_by_the_bed, PLUM)

    shade, shade_top = ("#E3CDBB", "#F0E0D0") if dawn else (LAMP, "#FFEBCB")

    def lamp(q):
        q.rect(407, 142, 3, 14, AQUA)
        q.rect(402, 155, 13, 3, AQUA)
        for j in range(17):
            half = round(7 + j * .3)
            q.rect(408 - half, 126 + j, half * 2 + 1, 1, shade if j > 3 else shade_top)
    thing(p, lamp, PLUM)
    frame(p, 400, 70, 17, 24, BLUSH, NIGHT if not dawn else DUSK, lambda q, a, b, c, d: (oval(q, a + 6.5, b + 8, 4, 4, LAMP), q.rect(a, b + 15, c, 5, TEAL)))
    plant(p, 466, 214, 17, (BLUSH, "#C97891"), ("#4FA3A2", "#2A7D80", "#1C6266"))
    save(p, ART / f"{name}.png")


PATCHES = (ROSE, AQUA, MILK, BLUSH, "#7CC4C0", SHELL)
FOLD = 182                                                   # where the quilt turns down over the edge of the bed
HEM = 207
DROP_ROWS = (183, 194, 205)


def patch(column, row):
    return PATCHES[(column * 2 + row * 3 + column * row) % 6]


def shaded(colour, amount):
    """A little darker and pinker, for cloth that hangs out of the light."""
    parts = zip((colour[1:3], colour[3:5], colour[5:7]), ("B0", "6A", "8C"))
    return "#" + "".join(f"{round(int(c, 16) * (1 - amount) + int(s, 16) * amount):02X}" for c, s in parts)


def quilt_drop(p):
    """The part that hangs over the front of the bed. Both quilts share it, pixel for pixel."""
    for y in range(FOLD, HEM):
        half = round(68 + (y - FOLD) * .16)
        row = sum(y >= edge for edge in DROP_ROWS)
        for x in range(CX - half, CX + half):
            column, along = divmod(x - CX, 15)
            tone = shaded(patch(column, (0, 3, 5, 5)[row]), .1)
            if along == 0 or y in DROP_ROWS:
                tone = SEAM
            elif (column + row) % 3 == 0 and row < 3 and -5 < column < 4 and (along - 7.5) ** 2 + (y - DROP_ROWS[row - 1] - 5.5) ** 2 < 4:
                tone = BERRY if (column + row) % 2 else DEEP
            if y == FOLD:
                tone = MILK                                  # light catches the fold
            elif y > DROP_ROWS[-1]:
                tone = shaded(BLUSH, .1)                     # the binding along the hem
            p.dot(x, y, tone)


def quilt():
    """The quilt lies over them, so it is its own picture."""
    q = sheet()

    def wave(x):
        return 156 + round(3 * math.sin((x - CX) / 15) ** 2)

    def body(p):
        quilt_drop(p)
        for y in range(156, FOLD):
            half = round(64 + (y - 156) * 4 / (FOLD - 156))
            for x in range(CX - half, CX + half):
                top = wave(x)
                if y < top:
                    continue
                column, along = divmod(x - CX, 15)
                row = y >= 171
                tone = patch(column, row)
                if along == 0 or y == 171:
                    tone = SEAM
                elif (column + row) % 3 == 0 and (along - 7.5) ** 2 + (y - 176.5) ** 2 < 4:
                    tone = BERRY if (column + row) % 2 else DEEP
                if y < top + 6:
                    tone = MILK                              # the turned-down sheet, right out to both edges
                elif y == top + 6:
                    tone = "#E3BFC6"
                p.dot(x, y, tone)
    thing(q, body, PLUM)
    save(q, ART / "quilt.png")


MADE_TOP = 159
MADE_ROWS = (165, 169, 175)


def quilt_made():
    """The bed when they are up: the quilt pulled flat, with a top they can stand on."""
    q = sheet()

    def body(p):
        quilt_drop(p)
        for y in range(MADE_TOP, FOLD):
            near = (y - MADE_TOP) / (FOLD - MADE_TOP)
            spread = .9 + .1 * near                          # everything leans in towards the pillows
            half = round(68 * spread)
            row = sum(y >= edge for edge in MADE_ROWS)
            for x in range(CX - half, CX + half):
                column, along = divmod((x - CX) / spread, 15)
                tone = patch(int(column), row - 1)
                if along < 1 or y in MADE_ROWS[1:]:
                    tone = SEAM
                if y < MADE_ROWS[0] - 1:
                    tone = MILK                              # the turned-down sheet
                elif y == MADE_ROWS[0] - 1:
                    tone = "#E3BFC6"
                p.dot(x, y, tone)
    thing(q, body, PLUM)
    save(q, ART / "quilt-made.png")


MOON = (352, 84)


def dream():
    p = sheet()
    bands(p, 0, 0, W, H, ("#0C2733", NIGHT, "#1D4757", "#3B5872", "#6C6286", "#3B4F6A", NIGHT, NIGHT))
    starfield(p, random.Random(21), 230, W, 168, (MILK, LAMP, AQUA, ROSE),
              lambda x, y: behind_poem(x, y) or math.dist((x, y), MOON) < 24)

    mx, my = MOON                                            # a crescent, lit from the upper left
    light(p, mx, my, 24, 24, LAMP, .12, (.8,))
    for y in range(my - 12, my + 13):
        for x in range(mx - 12, mx + 13):
            if math.hypot(x - mx, y - my) > 11.4:
                continue
            bite = math.hypot(x - mx - 6, y - my - 4)
            p.dot(x, y, "#2C4E63" if bite < 10 else LAMP if bite < 11.5 else "#FFF3D6")

    for lift, tone, rim in ((0, "#8E759E", "#A98BB2"), (8, "#C28FB0", "#DBAAC2"), (16, "#EDB9CB", "#FBD6DD")):
        dice = random.Random(lift + 2)                       # three banks of cloud, each with a lit rim
        puffs, x = [], -10
        while x < W + 20:
            r = dice.randint(11, 19)
            puffs.append((x, r))
            x += r + dice.randint(2, 7)
        for shrink, colour in ((0, rim), (2, tone)):
            for x, r in puffs:
                oval(p, x + shrink / 2, 190 + lift + shrink, r - shrink / 2, r * .8, colour)
        for x, r in puffs:
            p.rect(x - r, 191 + lift, r * 2, 22, tone)
    sinking = (None, "#8E759E", "#3B4F6A", NIGHT)            # they sink into the night under the poem
    for y in range(194, H):
        for x in range(W):
            depth = min(3, int((y - 194) / 18 * 3 + dither(x, y)))
            if depth:
                p.dot(x, y, sinking[depth])
    save(p, ART / "dream.png")


PLACES = {
    "hill": lambda: (hill_night(), hill_dawn()),
    "window": lambda: (window_seat("window-rain", True), window_seat("window-sun", False)),
    "playroom": playroom, "kitchen": kitchen, "sunset": sunset,
    "bedroom": lambda: (bedroom("bedroom-night", False), bedroom("bedroom-dawn", True), quilt(), quilt_made(), dream()),
}

if __name__ == "__main__":
    for chosen in sys.argv[1:] or PLACES:
        PLACES[chosen]()
