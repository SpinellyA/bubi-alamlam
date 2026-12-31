"""Paints the six places. Every picture is 560 x 366, with the action around (320, 150).

    python tools/places.py [name ...]

Phones see a narrow strip around x = 320 and read the poem on the calm area below y = 210.
Wide screens see far to the left, and read the poem on the calm wall around x = 90 to 240.
"""

import math
import random
import sys
from pathlib import Path

from pixelkit import Layer, dither, save

ART = Path(__file__).resolve().parent.parent / "art"
W, H = 560, 366
CX = 320

MILK, SHELL, ROSE, BLUSH, BERRY = "#FFF6F1", "#FFE3E6", "#F9C6D0", "#EE9FB2", "#A83E63"
MIST, AQUA, TEAL, DEEP, INKTEAL = "#D9F0EC", "#A9DAD5", "#5FB3B0", "#17656A", "#0F4A50"
DUSK, NIGHT, PLUM, LAMP, CRUST, WOOD = "#1F5560", "#12333F", "#3A2238", "#FFD9A0", "#D99A5B", "#8A5238"


# ---------- brushes ----------

def sheet():
    return Layer(W, H, tiles=False)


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
    layer = sheet()
    draw(layer)
    if ink:
        layer.outline(ink)
    layer.onto(page)


def light(p, cx, cy, rx, ry, colour, alpha, power=1.0):
    """A dithered pool of light."""
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d < 1 and (1 - d) * power > dither(x, y):
                blend(p, x, y, colour, alpha)


def blend(p, x, y, colour, alpha):
    if not (0 <= x < W and 0 <= y < H):
        return
    r, g, b, a = p.get(x, y)
    if a:
        new = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
        p.pixels[int(x), int(y)] = tuple(round(o + (n - o) * alpha) for o, n in zip((r, g, b), new)) + (a,)


def sunbeam(p, x, y, width, length, slant, colour, alpha):
    for j in range(length):
        for i in range(width):
            blend(p, x + i + int(j * slant), y + j, colour, alpha)


def cloud(p, x, y, size, top, under):
    for dx, dy, r in ((-1.1, .15, .55), (-.4, -.25, .75), (.45, -.1, .65), (1.1, .2, .45)):
        oval(p, x + dx * size, y + dy * size, r * size, r * size * .75, top)
    for i in range(int(-1.6 * size), int(1.6 * size)):
        for j in range(int(size * .3), int(size)):
            if p.get(x + i, y + j)[:3] == tuple(int(top[k:k + 2], 16) for k in (1, 3, 5)):
                p.dot(x + i, y + j, under if j > size * .3 + (i % 3 == 0) else top)


def plant(page, x, foot, size, pot=(ROSE, BLUSH), leaves=("#7CC7BF", "#3F9896", "#23757A")):
    def leaf(angle, reach, tone):
        def draw(p):
            for i in range(reach):
                t = i / reach
                wide = 1 + 3.4 * math.sin(t * math.pi)
                px = x + math.sin(angle) * i
                py = foot - size - math.cos(angle) * i + t * t * abs(math.sin(angle)) * 10
                oval(p, px, py, wide, wide * .8, tone)
        return draw
    for n, angle in enumerate((-1.2, 1.15, -.75, .7, -.3, .35, 0)):
        thing(page, leaf(angle, int(size * (1.1 + .25 * (n % 3))), leaves[n % 3]))

    def body(p):
        for j in range(size):
            half = size * .62 - j * .16
            p.rect(x - half, foot - size + j, half * 2, 1, pot[0])
            p.rect(x + half * .35, foot - size + j, half * .65, 1, pot[1])
        p.rect(x - size * .7, foot - size, size * 1.4, 4, pot[0])
    thing(page, body)


def frame(page, x, y, w, h, wood, paper, draw=None):
    def body(p):
        p.rect(x, y, w, h, wood)
        p.rect(x + 2, y + 2, w - 4, h - 4, paper)
        if draw:
            draw(p, x + 2, y + 2, w - 4, h - 4)
    thing(page, body)


def behind_poem(x, y):
    """Where wide screens set the words: no stars here, they look like stray punctuation."""
    return 70 < x < 250 and 45 < y < 150


def curtain(page, x, y, w, h, side, tones, tie=True):
    """side -1 hangs at the left of a window and is gathered to the left; +1 mirrors it."""
    def body(p):
        for j in range(h):
            t = j / h
            gather = .42 * math.exp(-((t - .62) / .2) ** 2) if tie else 0
            width = round(w * (1 - gather)) + round(math.sin(j * .12) * .6)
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
    rng = random.Random(seed)
    for _ in range(count):
        w, h, colour = rng.randint(4, 6), rng.randint(13, 20), rng.choice(palette)

        def body(p, x=x, w=w, h=h, colour=colour):
            p.rect(x, foot - h, w, h, colour)
            p.rect(x, foot - h + 3, w, 1, MILK)
            p.rect(x, foot - 4, w, 1, MILK)
        thing(page, body)
        x += w + 1
    return x


def bunting(page, x0, x1, y, sag, colours):
    n = 0
    for x in range(x0, x1):
        t = (x - x0) / (x1 - x0)
        yy = y + round(sag * 4 * t * (1 - t))
        page.dot(x, yy, "#8E4A66")
        if (x - x0) % 16 == 4:
            colour = colours[n % len(colours)]
            n += 1
            for j in range(9):
                half = (9 - j) // 2
                page.rect(x + 4 - half, yy + 1 + j, half * 2 + 1, 1, colour)


# ---------- the hill, where he wishes ----------

def hill(name, sky, stars, far, near, grass, bloom):
    p = sheet()
    bands(p, 0, 0, W, 186, sky)
    rng = random.Random(8)
    for _ in range(stars):
        x, y = rng.randrange(W), int(rng.random() ** 1.4 * 150)
        if behind_poem(x, y):
            continue
        p.dot(x, y, rng.choice((MILK, LAMP, AQUA)))
        if rng.random() < .1:
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                blend(p, x + i, y + j, MILK, .45)

    for x in range(W):                                       # two far ranges, misted at the foot
        a = round(160 + 9 * math.sin(x / 47) + 5 * math.sin(x / 19 + 1))
        b = round(174 + 7 * math.sin(x / 61 + 2) + 3 * math.sin(x / 13))
        for y in range(a, 215):
            p.dot(x, y, far[0])
        for y in range(b, H):
            p.dot(x, y, far[1])
    for hx, hy in ((92, 178), (112, 181), (505, 177), (478, 182), (156, 180)):          # a town far away
        p.rect(hx, hy - 7, 10, 9, near[1])
        for j in range(5):
            p.rect(hx - 1 + j, hy - 8 - j, 12 - j * 2, 1, near[1])
        p.rect(hx + 4, hy - 4, 2, 2, LAMP)

    top = [round(192 + ((x - CX) / 118) ** 2 * 5 + 1.4 * math.sin(x / 17)) for x in range(W)]
    for x in range(W):
        for y in range(top[x], H):
            p.dot(x, y, grass[0] if y < top[x] + 2 else near[0])
    for _ in range(900):                                     # grass, thinning where the poem sits
        x, d = rng.randrange(W), int(rng.random() ** 2.6 * 60)
        y = top[x] + d
        tone = grass[0] if d < 9 else grass[1]
        for j in range(rng.randint(2, 4)):
            p.dot(x + (j > 1), y - j, tone)
    for _ in range(46):
        x, d = rng.randrange(W), rng.randint(2, 15)
        if abs(x - CX) < 10:
            continue
        y, c = top[x] + d, rng.choice(bloom)
        p.rect(x - 1, y, 3, 1, c)
        p.rect(x, y - 1, 1, 3, c)
        p.dot(x, y, LAMP)

    def trunk(q):                                            # one tree, to frame wide screens
        for j in range(74):
            q.rect(470 + math.sin(j / 15) * 2 - (4 if j < 6 else 0), 202 - j, 8 + (8 if j < 6 else 0), 1, near[1])
    thing(p, trunk, near[2])
    for bx, by, br in ((452, 122, 23), (494, 120, 25), (474, 100, 27), (434, 136, 14), (512, 138, 15)):
        thing(p, lambda q, bx=bx, by=by, br=br: oval(q, bx, by, br, br * .8, near[0]), near[2])
    for bx, by, br in ((452, 122, 22), (494, 120, 24), (474, 100, 26)):
        oval(p, bx, by, br, br * .78, near[0])
    for _ in range(330):
        a, r = rng.random() * 6.3, rng.random() ** .5
        x, y = 474 + math.cos(a) * r * 40, 112 + math.sin(a) * r * 27
        p.rect(x, y, 2, 1, grass[0] if y < 112 and x < 484 else rng.choice((grass[1], bloom[0])))
    save(p, ART / f"{name}.png")


def hill_night():
    hill("hill-night", ("#0C2733", NIGHT, "#17404C", DUSK, "#2F6E78", "#5C8791"), 170,
         ("#2A5F6A", "#1D4C58"), ("#103A43", "#0C2F39", "#08242D"), ("#2B7472", "#1A535A"), (BLUSH, ROSE, AQUA))


def hill_dawn():
    hill("hill-dawn", ("#12333F", "#153A46", "#17404C", DUSK, "#2A5568", "#6D6E8C", "#C98BA4", "#FFC2BE"), 50,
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
    if rain:
        for cx, cy, s in ((285, 50, 17), (330, 44, 22), (366, 56, 15)):
            cloud(p, cx, cy, s, "#8FB0B8", "#7C9FA9")
    else:
        for cx, cy, s in ((288, 66, 11), (356, 54, 13)):
            cloud(p, cx, cy, s, "#FFFFFF", SHELL)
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

    frame(p, 128, 22, 26, 32, TEAL, SHELL, lambda q, a, b, c, d: (oval(q, a + 11, b + 11, 5, 5, BLUSH), q.rect(a + 10, b + 15, 2, 11, DEEP)))
    frame(p, 164, 30, 32, 22, BLUSH, MILK, lambda q, a, b, c, d: (q.rect(a, b + 12, 28, 6, AQUA), oval(q, a + 20, b + 5, 3, 3, LAMP)))
    frame(p, 432, 60, 30, 36, TEAL, MILK, lambda q, a, b, c, d: (oval(q, a + 13, b + 20, 7, 6, ROSE), q.rect(a + 7, b + 10, 3, 6, ROSE), q.rect(a + 16, b + 10, 3, 6, ROSE)))

    p.rect(0, 176, W, 3, INKTEAL)                            # the long seat
    p.rect(0, 179, W, 16, ROSE)
    p.rect(0, 179, W, 3, SHELL)
    p.rect(0, 191, W, 4, BLUSH)
    for bx in range(20, W, 50):
        p.rect(bx, 185, 2, 2, BERRY)
    p.rect(0, 195, W, 2, INKTEAL)
    face = "#E3F1EF" if rain else "#EEF8F5"
    p.rect(0, 197, W, H - 197, face)
    p.rect(0, 197, W, 4, "#C3DEDB")
    for bx in range(70, W, 170):
        p.rect(bx, 204, 1, H, "#D6EAE7")

    def cushion(cx, a, b):
        def body(q):
            for j in range(26):
                half = 15 + 3 * math.sin(j / 25 * math.pi) - (2 if j in (0, 25) else 0)
                q.rect(cx - half, 156 + j, half * 2, 1, a if (j // 4) % 2 else b)
        return body
    thing(p, cushion(424, AQUA, MILK))
    thing(p, cushion(222, BLUSH, SHELL), "#8E4A66")
    plant(p, 470, 180, 15)
    plant(p, 88, 180, 13, (AQUA, TEAL))
    books(p, 118, 178, 3, 6, (BLUSH, TEAL, ROSE, "#88C7C2", CRUST))
    if not rain:
        sunbeam(p, 270, 70, 46, 126, .55, "#FFE9C9", .30)
        sunbeam(p, 326, 70, 34, 126, .55, "#FFE9C9", .30)
    save(p, ART / f"{name}.png")


# ---------- 2. the rug ----------

def playroom():
    p = sheet()
    p.rect(0, 0, W, 172, SHELL)
    for y in range(8, 172, 16):                              # tiny sprigs on the wallpaper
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

    bunting(p, 225, 415, 26, 14, (BLUSH, TEAL, MILK, AQUA, BERRY))
    bunting(p, 40, 225, 26, 10, (AQUA, BLUSH, MILK, TEAL))

    def shelf(q):
        q.rect(268, 112, 104, 53, AQUA)
        q.rect(272, 116, 46, 21, DEEP)
        q.rect(322, 116, 46, 21, DEEP)
        q.rect(272, 141, 46, 21, DEEP)
        q.rect(322, 141, 46, 21, DEEP)
        q.rect(266, 109, 108, 4, TEAL)
    thing(p, shelf)
    books(p, 275, 136, 5, 5, (BLUSH, ROSE, TEAL, LAMP))
    books(p, 340, 136, 9, 4, (ROSE, MILK, BLUSH, TEAL))
    books(p, 276, 161, 12, 3, (TEAL, LAMP, BLUSH))
    for bx, by, br, c in ((330, 131, 5, BLUSH), (306, 155, 6, LAMP), (334, 156, 5, ROSE), (346, 155, 6, TEAL), (358, 156, 5, BLUSH)):
        thing(p, lambda q, bx=bx, by=by, br=br, c=c: (oval(q, bx, by, br, br, c), [q.dot(bx - 3 + i, by - 2 + i // 2, MILK) for i in range(6)]))
    plant(p, 284, 109, 9)
    frame(p, 332, 82, 28, 26, BLUSH, MILK, lambda q, a, b, c, d: (oval(q, a + 8, b + 14, 5, 5, CRUST), oval(q, a + 16, b + 14, 5, 5, ROSE)))

    def lamp(q):
        q.rect(425, 92, 2, 76, WOOD)
        q.rect(418, 167, 16, 3, WOOD)
        for j in range(20):
            q.rect(416 - j * .35, 74 + j, 20 + j * .7, 1, BLUSH if j % 5 else SHELL)
    thing(p, lamp, "#8E4A66")
    plant(p, 470, 186, 18, (AQUA, TEAL))

    def rug(q):
        oval(q, CX, 194, 92, 17, TEAL)
        oval(q, CX, 194, 86, 14.5, MILK)
        oval(q, CX, 194, 82, 13, AQUA)
        oval(q, CX, 194, 60, 8.5, "#BFE5E0")
    thing(p, rug, DEEP)
    for i in range(0, 360, 6):
        a = math.radians(i)
        p.rect(CX + math.cos(a) * 94, 194 + math.sin(a) * 18.5, 2, 2, MILK)

    def basket(q):
        for j in range(22):
            q.rect(204 + j * .2, 172 + j, 34 - j * .4, 1, CRUST if (j // 3) % 2 else "#C98549")
        oval(q, 213, 170, 8, 7, BLUSH)
        oval(q, 228, 169, 8, 8, TEAL)
    thing(p, basket, WOOD)
    sunbeam(p, 60, 172, 90, 60, -.4, "#FFFFFF", .5)
    save(p, ART / "playroom.png")


# ---------- 3. the kitchen ----------

def kitchen():
    p = sheet()
    p.rect(0, 0, W, 200, "#FBD0D6")
    for x in range(0, W, 28):
        p.rect(x, 0, 14, 200, "#FACAD2")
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
    oval(p, 336, 88, 13, 13, "#FFF6DC")
    for i in range(w):
        for j in range(round(96 + 4 * math.sin(i / 11)), y + h):
            p.dot(x + i, j, "#E99B8F" if j < 104 else "#C9788A")

    def panes(q):
        for i in range(4):
            q.rect(x - 4, y - 4 + i, w + 8, 1, MILK)
            q.rect(x - 4, y + h + i, w + 8, 1, MILK)
            q.rect(x - 4 + i, y - 4, 1, h + 8, MILK)
            q.rect(x + w + i, y - 4, 1, h + 8, SHELL)
        q.rect(x + w / 2 - 1, y, 3, h, MILK)
        q.rect(x - 9, y + h + 3, w + 18, 5, MILK)
    thing(p, panes, "#8E4A66")

    def valance(q):
        for i in range(98):
            drop = 15 + round(3 * abs(math.sin(i / 98 * math.pi * 6)))
            for j in range(drop):
                q.dot(271 + i, 27 + j, TEAL if (i // 5 + j // 5) % 2 else MILK)
    thing(p, valance)

    for sx in (386, 90):                                     # shelves with jars and cups
        def board(q, sx=sx):
            q.rect(sx, 98, 92, 5, WOOD)
            q.rect(sx, 98, 92, 1, CRUST)
        if sx == 386:
            thing(p, board, PLUM)
            for i, (jar, lid) in enumerate(((AQUA, BLUSH), (LAMP, TEAL), (ROSE, WOOD), (MILK, TEAL))):
                jx = sx + 6 + i * 22
                jh = 18 + (i * 5) % 9
                thing(p, lambda q, jx=jx, jh=jh, jar=jar, lid=lid: (
                    q.rect(jx, 98 - jh, 14, jh, jar), q.rect(jx + 2, 100 - jh, 2, jh - 5, "#FFFFFF"),
                    q.rect(jx + 1, 95 - jh, 12, 3, lid)), PLUM)
    for i, c in enumerate((TEAL, MILK, BLUSH)):              # cups on hooks
        mx = 394 + i * 24
        p.rect(mx + 5, 103, 1, 4, PLUM)
        thing(p, lambda q, mx=mx, c=c: (q.rect(mx, 107, 12, 11, c), q.rect(mx + 12, 109, 3, 6, c), q.rect(mx, 109, 2, 7, "#FFFFFF")), PLUM)
    plant(p, 262, 124, 8, (AQUA, TEAL))

    light(p, CX, 100, 150, 90, "#FFE2B8", .2, .8)
    save(p, ART / "kitchen.png")

    t = sheet()                                              # the table goes in front of them
    t.rect(0, 186, W, H - 186, MILK)
    for tx in range(0, W, 8):
        for ty in range(186, 206, 5):
            across, down = tx // 8 % 2, (ty - 186) // 5 % 2
            t.rect(tx, ty, 8, 5, BLUSH if across and down else ROSE if across or down else MILK)
    t.rect(0, 185, W, 1, "#8E4A66")
    for tx in range(W):
        t.dot(tx, 206 + (abs(tx % 10 - 5) > 2), BLUSH)
        t.dot(tx, 207 + (abs(tx % 10 - 5) > 2), "#F6DCDD")
    save(t, ART / "table.png")


# ---------- 4. the sunset window ----------

def sunset():
    p = sheet()
    bands(p, 0, 0, W, 210, ("#EE9FB2", "#F4AEBB", "#F9C0C4", "#FFD0C2", "#FFDDC0", "#FFE8CB"))
    oval(p, 392, 150, 40, 40, "#FFE2BC")
    oval(p, 392, 150, 31, 31, "#FFF1D6")
    for cx, cy, s in ((430, 60, 20), (520, 96, 15), (60, 38, 17), (225, 30, 13)):
        cloud(p, cx, cy, s, "#FFD9D6", "#F6B3BE")
    for x in range(W):
        a = round(178 + 7 * math.sin(x / 41) + 3 * math.sin(x / 15))
        for y in range(a, H):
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
    p = sheet()
    wall, panel = ("#2C5F6B", "#295A66") if dawn else (DUSK, "#1C4F5A")
    p.rect(0, 0, W, 205, wall)
    for x in range(0, W, 28):
        p.rect(x, 0, 14, 205, panel)

    x, y, w, h = 272, 14, 96, 78
    bands(p, x, y, w, h, ("#8FB6C0", "#E3B0BE", "#FBC4C6", "#FFE0C8") if dawn else ("#0C2733", NIGHT, "#17404C"))
    if not dawn:
        rng = random.Random(4)
        for _ in range(26):
            p.dot(x + rng.randrange(w), y + rng.randrange(h), rng.choice((MILK, LAMP, AQUA)))

    def panes(q):
        for i in range(4):
            q.rect(x - 4, y - 4 + i, w + 8, 1, TEAL)
            q.rect(x - 4, y + h + i, w + 8, 1, TEAL)
            q.rect(x - 4 + i, y - 4, 1, h + 8, TEAL)
            q.rect(x + w + i, y - 4, 1, h + 8, "#3F9896")
        q.rect(x + w / 2 - 1, y, 3, h, TEAL)
    thing(p, panes, "#0A2630")
    curtain(p, 246, 8, 28, 100, -1, (ROSE, BLUSH, "#C97891"))
    curtain(p, 366, 8, 28, 100, 1, (ROSE, BLUSH, "#C97891"))

    p.rect(0, 205, W, H - 205, "#1B4854" if dawn else NIGHT)             # floor
    p.rect(0, 205, W, 1, "#0A2630")
    for fy in range(222, H, 16):
        p.rect(0, fy, W, 1, "#194350" if dawn else "#10303B")

    def headboard(q):
        for j in range(60):
            half = 66 - max(0, 9 - j) ** 2 * .16
            q.rect(CX - half, 106 + j, half * 2, 1, CRUST if j < 4 else "#A8693F")
        for i in range(-52, 53, 13):
            q.rect(CX + i, 114, 1, 50, WOOD)
    thing(p, headboard, PLUM)
    for px in (CX - 29, CX + 29):
        thing(p, lambda q, px=px: (oval(q, px, 146, 27, 13, MILK), oval(q, px + 3, 151, 22, 7, "#F3DDE0")), "#8E4A66")

    def table(q):
        q.rect(396, 162, 34, 44, "#A8693F")
        q.rect(394, 159, 38, 4, CRUST)
        q.rect(400, 172, 26, 12, WOOD)
        q.rect(411, 176, 4, 3, LAMP)
    thing(p, table, PLUM)

    def lamp(q):
        q.rect(411, 142, 4, 17, AQUA)
        q.rect(406, 156, 14, 3, AQUA)
        for j in range(17):
            q.rect(405 - j * .35, 126 + j, 16 + j * .7, 1, LAMP if j > 3 else "#FFEBCB")
    thing(p, lamp, PLUM)
    light(p, 413, 140, 78, 62, LAMP, .16 if dawn else .32)
    frame(p, 118, 28, 30, 24, BLUSH, SHELL, lambda q, a, b, c, d: (oval(q, a + 9, b + 11, 5, 5, CRUST), oval(q, a + 18, b + 11, 5, 5, "#FFFFFF")))
    frame(p, 158, 20, 22, 28, TEAL, NIGHT, lambda q, a, b, c, d: oval(q, a + 9, b + 9, 5, 5, LAMP))
    plant(p, 466, 214, 17, (BLUSH, "#C97891"), ("#4FA3A2", "#2A7D80", "#1C6266"))
    save(p, ART / f"{name}.png")


def quilt():
    """The quilt lies over them, so it is its own picture."""
    q = sheet()
    patches = (ROSE, AQUA, MILK, BLUSH, "#7CC4C0", SHELL)

    def body(p):
        for y in range(156, 207):
            half = 64 + (y - 156) * .18 + 1.2 * math.sin(y * .35)
            top = lambda x: 156 + round(3 * math.sin((x - CX) / 15) ** 2)
            for x in range(int(CX - half), int(CX + half)):
                if y < top(x):
                    continue
                a, b = (x - 220) // 15, (y - 152) // 13
                tone = patches[(a * 2 + b * 3 + a * b) % 6]
                if (x - 220) % 15 == 0 or (y - 152) % 13 == 0:
                    tone = "#D98BA2"
                elif (a + b) % 3 == 0 and ((x - 220) % 15 - 7) ** 2 + ((y - 152) % 13 - 6) ** 2 < 6:
                    tone = BERRY if (a + b) % 2 else DEEP
                p.dot(x, y, tone)
        for x in range(CX - 63, CX + 63):                    # the turned-down sheet
            t = 156 + round(3 * math.sin((x - CX) / 15) ** 2)
            p.rect(x, t, 1, 6, MILK)
            p.dot(x, t + 6, "#E3BFC6")
    thing(q, body, PLUM)
    save(q, ART / "quilt.png")


def dream():
    p = sheet()
    bands(p, 0, 0, W, H, ("#0C2733", NIGHT, "#1D4757", "#3B5872", "#7A6A8A", "#3B4F6A", NIGHT, NIGHT))
    rng = random.Random(21)
    for _ in range(260):
        x, y = rng.randrange(W), rng.randrange(200)
        if behind_poem(x, y):
            continue
        p.dot(x, y, rng.choice((MILK, LAMP, AQUA, ROSE)))
    for lift, tone in ((0, "#9C7FA6"), (8, "#CF9DB8"), (16, "#F3C3D0")):      # three banks of cloud
        rng = random.Random(lift + 2)
        x = -10
        while x < W + 20:
            r = rng.randint(11, 19)
            oval(p, x, 196 + lift, r, r * .8, tone)
            x += r + rng.randint(2, 7)
    for x in range(W):
        for y in range(round(206 + 1.5 * math.sin(x / 13)), H):
            p.dot(x, y, NIGHT)
    save(p, ART / "dream.png")


PLACES = {
    "hill": lambda: (hill_night(), hill_dawn()),
    "window": lambda: (window_seat("window-rain", True), window_seat("window-sun", False)),
    "playroom": playroom, "kitchen": kitchen, "sunset": sunset,
    "bedroom": lambda: (bedroom("bedroom-night", False), bedroom("bedroom-dawn", True), quilt(), dream()),
}

if __name__ == "__main__":
    for chosen in sys.argv[1:] or PLACES:
        PLACES[chosen]()
