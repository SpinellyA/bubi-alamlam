"""The kitten, a fluffy ginger tabby: every pose, and the close-up with its paws and veil.

How a piece of her is painted:
  1. `rows` fills a shape in flat ginger or cream, one row of pixels at a time.
  2. `mark` lays stripes and patches on top. It only colours fur that is already there.
  3. `light` swaps each flat colour for a lighter or darker one, so the sun stays at the upper left.
Because light comes last, a head can be turned round without the sun moving with it.
"""

import math

from figure import INK, KNIT, PINK, Figure, ball, grid, poly

GINGER, CREAM, STRIPE, DEEP = "#EE8A3C", "#FFF0DC", "#C65A22", "#8F3A1E"
FLAT = {"g": GINGER, "c": CREAM, "s": STRIPE, "d": DEEP}
LIT = {GINGER: "#FBB062", CREAM: "#FFFAF0"}
SHADED = {GINGER: "#DD7630", CREAM: "#F0CFB4", STRIPE: "#A9481F"}

BLUSH = "#F07F7A"
WINE = "#8E3A55"                    # outline of pink things, and the inside of her mouth
QUILL = "#1F6468"                   # outline of the feather
IRIS, IRIS_LIT = "#2BA3A0", "#8FE6DA"
NOODLE, NOODLE_DARK = "#FFD97A", "#D99A35"


# ---------- brushes ----------

def flipped(spans):
    """The same shape facing the other way, on the 64-pixel canvas."""
    return [(63 - right, 63 - left) for left, right in spans]


def both_sides(lefts, width=64):
    """A symmetrical shape, from its left edge alone."""
    return [(left, width - 1 - left) for left in lefts]


def moved(spans, by):
    return [(left + by, right + by) for left, right in spans]


def rows(p, top, spans, colour, inside=False):
    """Fills one stretch of pixels per row. With `inside`, only where there is fur already."""
    for y, (left, right) in enumerate(spans, top):
        for x in range(left, right + 1):
            if not inside or p.get(x, y)[3]:
                p.dot(x, y, colour)


def mark(p, x, y, picture, flip=False):
    """Stripes and patches: like `grid`, but only over fur, so nothing hangs outside her outline."""
    for j, row in enumerate(picture):
        for i, key in enumerate(row[::-1] if flip else row):
            if key in FLAT and p.get(x + i, y + j)[3]:
                p.dot(x + i, y + j, FLAT[key])


def mark_both(p, x, y, picture, width=64):
    """The same marking on both sides of her."""
    mark(p, x, y, picture)
    mark(p, width - x - len(picture[0]), y, picture, flip=True)


def light(p, cx, cy, rx, ry, clump=5):
    """Sun from the upper left. The edge of each tone is stepped, about `clump` pixels a step, like fur."""
    names = {tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)): c for c in (GINGER, CREAM, STRIPE)}
    for y in range(p.height):
        for x in range(p.width):
            colour = names.get(p.get(x, y)[:3]) if p.get(x, y)[3] else None
            if colour:
                across, down = (x + .5 - cx) / rx + .3, (y + .5 - cy) / ry + .45      # from the brightest spot
                tuft = math.atan2(down, across) * rx / clump % 1
                away = math.hypot(across, down) + .11 * tuft
                p.dot(x, y, LIT.get(colour, colour) if away < .62 else SHADED[colour] if away > 1.28 else colour)


def stroke(p, points, start, end, colour=STRIPE, width=120):
    """A stripe on the close-up, tapering from `start` to `end` pixels thick, and its twin on the other side."""
    near = [(x + (to_x - x) * i / 20, y + (to_y - y) * i / 20)
            for (x, y), (to_x, to_y) in zip(points, points[1:]) for i in range(21)]
    for i, (x, y) in enumerate(near):
        half = (start + (end - start) * i / len(near)) / 2
        for px in range(int(x - half), int(x + half) + 1):
            for py in range(int(y - half), int(y + half) + 1):
                if math.hypot(px + .5 - x, py + .5 - y) <= max(half, .6):
                    for spot in (px, width - 1 - px):
                        if p.get(spot, py)[3]:
                            p.dot(spot, py, colour)


def plume(p, spine, widths, rings, tip, swing=0):
    """A fluffy tail, shaded as one tube.

    spine: four points the tail bends towards. widths: half its thickness along the way.
    rings: where the stripes sit, from 0 (root) to 1 (tip). The cream begins at `tip`.
    swing: how far the tip has wagged. The root never moves.
    """
    steps = 90
    line = []
    for i in range(steps + 1):
        t = i / steps
        pull = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)
        line.append((sum(k * q[0] for k, q in zip(pull, spine)) + swing * t * t,
                     sum(k * q[1] for k, q in zip(pull, spine))))
    for y in range(p.height):
        for x in range(p.width):
            far, i = min((math.hypot(x + .5 - a, y + .5 - b), i) for i, (a, b) in enumerate(line))
            t = i / steps
            place = t * (len(widths) - 1)
            k = min(int(place), len(widths) - 2)
            half = widths[k] + (widths[k + 1] - widths[k]) * (place - k)
            tuft = 1.8 * (t * 5 % 1) if .2 < t < .8 else 0              # grows, then steps back in
            if far <= half + tuft:
                side = ((x + .5 - line[i][0]) + (y + .5 - line[i][1]) * .6) / max(half, 1)
                along = t + .035 * abs(side)                             # rings curve round the tube
                colour = CREAM if along > tip else STRIPE if any(abs(along - r) < .026 for r in rings) else GINGER
                p.dot(x, y, LIT.get(colour, colour) if side < -.45 else SHADED[colour] if side > .5 else colour)


# ---------- her face ----------

EYE = {"k": INK, "w": "#FFFFFF", "t": IRIS, "T": IRIS_LIT}
OPEN = [".kkkk.", "kwwkkk", "kwwkkk", "ktkktk", "kttTTk", ".kTTk."]
OPEN_FAR = [".kkk.", "kwwkk", "kwwkk", "kkktk", "ktTTk", ".kTk."]


def eye(p, x, y, mood, is_left, far=False):
    """One eye, six pixels wide from x. The far eye of a turned head is a pixel narrower."""
    pictures = {
        "open": OPEN_FAR if far else OPEN,
        "closed": ["", "", "", "k...k", ".kkk."] if far else ["", "", "", "k....k", ".kkkk."],
        "happy": ["", "", ".kkk.", "k...k"] if far else ["", "", ".kkkk.", "k....k"],
        "dizzy": [("" if is_left else ".") + row for row in (".kkk.", "k...k", "k.k.k", "k.kk.", ".k...")],
        "gigil": ["k....", ".kk..", "...kk", ".kk..", "k...."] if is_left else [".....k", "...kk.", ".kk...", "...kk.", ".....k"],
    }
    grid(p, x, y, pictures[mood], EYE)


MOUTHS = {
    "smile": (-3, ["k.kk.k", ".k..k."]),
    "meow": (-2, ["kkkk", "krrk", "kppk", ".kk."]),
    "wavy": (-3, ["", ".k..k.", "k.kk.k"]),
    "tiny": (-1, ["", "kk"]),
    "slurp": (-2, [".kk.", "krrk", ".kk."]),
}


def nose_and_mouth(p, middle, y, mouth):
    """`middle` is the column just right of the centre of her muzzle."""
    grid(p, middle - 2, y, ["pppp", ".pp."], {"p": PINK[2]})
    shift, picture = MOUTHS[mouth]
    grid(p, middle + shift, y + 2, picture, {"k": INK, "r": WINE, "p": PINK[1]})


def noodles(p, x, short):
    """Strands from her lips down to the bowl, or the last of them on the way up."""
    paths = ([[0, 0, 1, 1, 2, 3], [2, 2, 3, 4, 4, 3]] if short else
             [[0, 0, 0, 1, 1, 2, 2, 2, 3, 3, 3], [2, 2, 2, 3, 4, 4, 5, 5, 5, 6, 6], [3, 4, 4, 5, 6, 7, 7, 8, 8, 8, 9]])
    for path in paths:
        for j, step in enumerate(path):
            p.dot(x + step + 1, 33 + j, NOODLE_DARK)
        for j, step in enumerate(path):
            p.dot(x + step, 33 + j, NOODLE)


FEATHER = ["tt.....", "tTTt...", ".TtTTt.", ".tTtTTt", "..tTtTt", "...ttTt", ".....tt"]


def feather(f, x, y, flip=False):
    """The finch's feather. The bottom corner, where the quill is, is tucked into her fur."""
    picture = [row[::-1] for row in FEATHER] if flip else FEATHER
    f.part(lambda p: grid(p, x, y, picture, {"t": KNIT[1], "T": KNIT[0]}), QUILL)


# ---------- her head ----------

EAR = ["..gg........",
       ".gggg.......",
       ".gggggg.....",
       ".ggppggg....",
       ".ggpppggg...",
       "ggcppppggg..",
       "ggcpppppggg.",
       "ggccpcppgggg",
       "ggccccppgggg",
       "gggccccggggg",
       "gggggggggggg",
       "gggggggggggg"]
EAR_BEHIND = [row.replace("p", "g").replace("c", "g") for row in EAR]


def ear(f, x, y, picture=EAR, flip=False):
    def draw(p):
        grid(p, x, y, [row[::-1] for row in picture] if flip else picture, {**FLAT, "p": PINK[1]})
        light(p, 32, 26, 19, 18)
    f.part(draw)


FRONT = both_sides([26, 23, 21, 20, 19, 18, 17, 17, 16, 16, 16, 16, 16, 15,      # crown, y 13 to 26
                    15, 14, 13, 15, 14, 13, 15, 16, 17, 19, 22, 26])            # two tufts per cheek, then the chin
FRONT_CREAM = both_sides([29, 24, 21, 20, 19, 19, 19, 17, 16, 16, 16])          # y 28 to 38
LEFT = [(left + (1 if y > 13 else 0), right) for y, (left, right) in enumerate(FRONT)]
LEFT_CREAM = [(24, 29), (20, 33), (17, 36), (16, 37), (16, 38), (16, 39), (16, 40), (16, 42), (16, 44), (16, 44), (16, 44)]

M = ["s........s",
     "ss......ss",
     "sss....sss",
     "ss.s..s.ss",
     "s..ssss..s",
     "s...ss...s",
     "s........s"]
M_FROM_THE_SIDE = ["s.....s",
                   "ss...ss",
                   "sss.sss",
                   "s.sss.s",
                   "s..s..s",
                   "s.....s"]
CHEEK_BAR = ["ss...", ".ssss"]


def head(f, facing=0, mood="open", mouth="smile", ears=0, dx=0, dy=0, bars=1, slurping=None):
    """Her head from the front (0), or three quarters turned to the left (-1) or right (1)."""
    right = facing > 0
    spans = FRONT if not facing else flipped(LEFT) if right else LEFT
    cream = FRONT_CREAM if not facing else flipped(LEFT_CREAM) if right else LEFT_CREAM

    def across(x, width):                                    # where something goes once the head has turned
        return (64 - x - width if right else x) + dx

    ear(f, 17 + dx, 7 + ears + dy)
    ear(f, 35 + dx, 7 + ears + dy, flip=True)

    def fur(p):
        rows(p, 13 + dy, moved(spans, dx), GINGER)
        if slurping == "short":                             # a mouthful: her cheeks swell
            rows(p, 29, [(left - 1, right + 1) for left, right in spans[16:22]], GINGER)
        rows(p, 28 + dy, moved(cream, dx), CREAM, inside=True)
        mark(p, across(27 if not facing else 23, 10), 14 + dy, M)
        for i in range(bars):
            mark(p, 14 + dx, 26 + i * 4 + dy, CHEEK_BAR)
            mark(p, 45 + dx, 26 + i * 4 + dy, CHEEK_BAR, flip=True)
        light(p, 32 + dx, 26 + dy, 18, 13)
    f.part(fur)

    def face(p):
        if facing:
            far, near = across(18, 5), across(31, 6)
            eye(p, far, 23 + dy, mood, not right, far=True)
            eye(p, near, 23 + dy, mood, right)
        else:
            eye(p, 21 + dx, 23 + dy, mood, True)
            eye(p, 37 + dx, 23 + dy, mood, False)
    f.part(face, None)

    def lower_face(p):
        middle = (32 if not facing else 37 if right else 27) + dx
        for x in ((21, 40) if not facing else (17, 34)):
            p.rect(across(x, 3), 31 + dy, 3, 3 if slurping == "short" else 2, BLUSH)
        nose_and_mouth(p, middle, 29 + dy, mouth)
        if slurping:
            noodles(p, middle - 1, slurping == "short")
    f.part(lower_face, None)
    feather(f, 12 + dx, 13 + dy)


SIDE = [(26, 36), (23, 39), (21, 41), (20, 42), (19, 43), (18, 44), (18, 44), (17, 45), (17, 45), (17, 45),
        (17, 46), (17, 46), (17, 46), (17, 46), (16, 46), (16, 47), (15, 48), (15, 49), (16, 46), (16, 47),
        (17, 48), (18, 49), (19, 45), (21, 44), (24, 42), (28, 38)]
SIDE_CREAM = [(14, 20), (14, 22), (14, 24), (14, 25), (14, 26), (14, 27), (14, 29), (14, 32), (14, 36), (14, 38), (14, 38)]


def head_from_the_side(f, mood, kissing=False):
    """Nearly in profile, facing left. Her nose (or her pucker, when kissing) touches x = 14 on row 30."""
    dy = -3 if kissing else 0
    ear(f, 19, 8 + dy)                                      # the far ear
    ear(f, 33, 7 + dy, flip=True)
    feather(f, 14, 12 + dy)

    def fur(p):
        rows(p, 13 + dy, SIDE, GINGER)
        rows(p, 28 + dy, SIDE_CREAM, CREAM, inside=True)
        mark(p, 20, 15 + dy, M_FROM_THE_SIDE)
        mark(p, 42, 25 + dy, CHEEK_BAR, flip=True)
        light(p, 32, 26 + dy, 18, 13)
    f.part(fur)

    def face(p):
        eye(p, 17, 22 + dy, mood, True, far=True)
        eye(p, 26, 22 + dy, mood, False)
        p.rect(22, 31 + dy, 3, 2, BLUSH)
        grid(p, 14, 29 + dy, ["kpp", "kpp", ".kp"], {"k": INK, "p": PINK[2]})
        if kissing:
            grid(p, 14, 32 + dy, [".kk", "krr", ".kk"], {"k": INK, "r": PINK[2]})
        else:
            grid(p, 16, 32 + dy, ["k..", ".kk"], {"k": INK})
    f.part(face, None)


# ---------- her body ----------

TORSO = both_sides([26, 25, 24, 24, 23, 23, 22, 22, 22, 21, 21, 21, 20, 20, 19, 19, 19, 19, 19, 20, 20, 21, 22, 23])   # y 39 to 62
FLANK = ["sss..", ".ssss"]
RUFF = ["..cccccccccccccc..",
        "..cccccccccccccc..",
        "..cccccccccccccc..",
        "..cccccccccccccc..",
        ".cccccccccccccccc.",
        "..cccccccccccccc..",
        "...cccccccccccc...",
        "..ccccccccccccc...",
        "..c.cccccccccc.c..",
        "....cc.cccc.cc....",
        "....c..cccc..c....",
        "........cc........"]


def tail(f, swing=0, flip=False, root=37):
    def draw(p):
        spine = [(root, 60), (62, 65), (46, 43), (56, 38)]
        plume(p, [(64 - x, y) for x, y in spine] if flip else spine,
              [1.6, 2.2, 3.2, 3.8, 4.1, 4, 3.5, 1.7], (.4, .53, .66, .79), .89, -swing if flip else swing)
    f.part(draw)


def foot(p, x):
    ball(p, x, 60, 5, 3, (LIT[CREAM], CREAM, SHADED[CREAM]))


def foreleg(f, x):
    """x is the left edge of the leg. The paw is a pixel wider on each side."""
    def draw(p):
        rows(p, 47, [(x, x + 4)] * 10, GINGER)
        rows(p, 57, [(x, x + 4)] + [(x - 1, x + 5)] * 4 + [(x, x + 4)], CREAM)
        mark(p, x, 53, ["sss..", "..sss"])
        light(p, x + 2, 55, 5, 9)
        for toe in (x + 1, x + 3):
            p.rect(toe, 61, 1, 2, SHADED[CREAM])
    f.part(draw, STRIPE)


def scarf(f):
    def draw(p):
        rows(p, 37, both_sides([23, 22, 22, 23, 24]), PINK[1])
        rows(p, 37, [(23, 33), (22, 32), (22, 29)], PINK[0])
        rows(p, 40, [(34, 40), (30, 39)], PINK[2])
        rows(p, 41, [(37, 42), (37, 42), (37, 43), (38, 43), (38, 44), (38, 44)], PINK[1])
        rows(p, 41, [(37, 38), (37, 38), (37, 39), (38, 39), (38, 39), (38, 39)], PINK[0])
        grid(p, 38, 47, ["wwwwwww", "w.w.w.w"], {"w": "#FFFFFF"})
    f.part(draw, WINE)


def sitting(f, swing=0):
    tail(f, swing)
    f.part(lambda p: (foot(p, 22), foot(p, 42)))

    def torso(p):
        rows(p, 39, TORSO, GINGER)
        mark_both(p, 21, 47, FLANK)
        mark_both(p, 19, 53, FLANK)
        light(p, 32, 50, 13, 13)
    f.part(torso)
    foreleg(f, 33)
    foreleg(f, 26)

    def ruff(p):
        grid(p, 23, 40, RUFF, FLAT)
        light(p, 32, 48, 11, 8)
    f.part(ruff, None)
    rows(f.page, 63, [(0, 63)], INK, inside=True)
    scarf(f)


def kitten(facing=0, mood="open", mouth="smile", swing=0, ears=0, slurping=None):
    f = Figure()
    sitting(f, swing)
    head(f, facing, mood, mouth, ears, slurping=slurping)
    return f.image


def kitten_head(facing=0, mood="open", mouth="smile"):
    """Only her head, for lying in bed."""
    f = Figure()
    head(f, facing, mood, mouth, bars=2)
    return f.image


def kitten_from_the_side(mood, kissing=False, swing=0):
    f = Figure()
    sitting(f, swing)
    head_from_the_side(f, mood, kissing)
    return f.image


def kitten_back():
    f = Figure()
    f.part(lambda p: (foot(p, 22), foot(p, 42)))

    def torso(p):
        rows(p, 39, TORSO, GINGER)
        for y in (45, 50, 55):                              # ribs, curving down and away from the spine
            mark_both(p, 23, y, ["......ss", "...ssss.", "ssss...."])
        rows(p, 42, [(31, 32)] * 20, STRIPE)
        light(p, 32, 50, 13, 13)
    f.part(torso)
    tail(f, flip=True, root=33)

    def wrap(p):
        rows(p, 37, both_sides([23, 22, 22, 23, 24]), PINK[1])
        rows(p, 37, [(23, 33), (22, 32), (22, 29)], PINK[0])
        rows(p, 40, [(34, 40), (30, 39)], PINK[2])
    f.part(wrap, WINE)
    ear(f, 17, 7, EAR_BEHIND)
    ear(f, 35, 7, EAR_BEHIND, flip=True)

    def fur(p):
        rows(p, 13, FRONT, GINGER)
        rows(p, 13, [(31, 32)] * 14, STRIPE)
        mark_both(p, 25, 14, ["..s.", "..ss", ".ss.", ".ss.", ".ss.", "ss..", "ss..", "ss..", "s..."])
        mark_both(p, 14, 26, CHEEK_BAR)
        mark_both(p, 14, 30, CHEEK_BAR)
        light(p, 32, 26, 18, 13)
    f.part(fur)
    feather(f, 45, 13, flip=True)
    return f.image


HUG_TORSO = [(26, 41), (25, 42), (24, 43), (24, 43), (23, 43), (23, 44), (23, 44), (23, 44), (23, 44), (23, 44),
             (24, 44), (24, 44), (24, 44), (25, 44), (25, 43)]                                      # y 40 to 54
HUG_FAR_LEG = [(25, 30), (25, 30), (25, 30), (25, 30), (24, 30), (23, 29), (23, 28), (24, 27)]      # y 55 to 62
HUG_NEAR_LEG = [(33, 43), (34, 42), (34, 41), (35, 41), (34, 41), (33, 40), (33, 39), (34, 38)]


def kitten_hug(right=False):
    """Held up in his arms: her cheek under his chin, one paw on his sweater, her hind feet dangling."""
    f = Figure()

    def side(spans):
        return flipped(spans) if right else spans

    def at(x, width):
        return 64 - x - width if right else x

    tail(f, 1, flip=right)

    def torso(p):
        rows(p, 40, side(HUG_TORSO), GINGER)
        rows(p, 42, side([(22, 29), (22, 30), (22, 30), (22, 29), (22, 30), (22, 29), (22, 28), (22, 29), (22, 28), (22, 27),
                          (22, 28), (22, 26)]), CREAM, inside=True)
        for top, legs in ((55, HUG_FAR_LEG), (55, HUG_NEAR_LEG)):
            rows(p, top, side(legs), GINGER)
            rows(p, 59, side(legs[4:]), CREAM)
        for y in (45, 50):
            mark(p, at(39, 6), y, ["..ssss", "ssss.."], flip=right)
        mark(p, at(35, 6), 55, ["...sss", "ssss.."], flip=right)
        light(p, 33, 50, 12, 13)
    f.part(torso)

    def arm(p):                                             # low enough to show under his arm
        rows(p, 43, side([(26, 32), (24, 32), (22, 32), (20, 32), (19, 31), (18, 30), (17, 28), (15, 26), (13, 24),
                          (12, 22), (11, 20), (11, 18), (12, 17), (13, 16)]), GINGER)
        rows(p, 50, side([(11, 17), (11, 18), (11, 18), (11, 18), (11, 18), (11, 18), (11, 18)]), CREAM, inside=True)
        mark(p, at(20, 5), 47, ["ss...", ".sss.", "..sss"], flip=right)
        light(p, 24, 50, 12, 8)
    f.part(arm)

    def wrap(p):
        rows(p, 40, side([(25, 43), (24, 44), (25, 44), (27, 42)]), PINK[1])
        rows(p, 40, side([(25, 34), (24, 32)]), PINK[0])
    f.part(wrap, WINE)
    head(f, 1 if right else -1, "happy", dx=-3 if right else 3, dy=2)
    return f.image


# ---------- the close-up ----------

BIG_CROWN = [round(60 - 46 * math.sqrt(1 - ((56 - y) / 38) ** 2)) for y in range(19, 57)]
BIG_CHEEK = [14, 14, 13, 13, 12, 11, 9, 13, 13, 12, 12, 11, 10, 8, 13, 13, 13, 12, 11, 9,             # tufts, y 57 to 76
             14, 15, 16, 17, 18, 19, 20, 22, 24, 26, 28, 31, 34, 38, 42, 48]                          # chin, to y 92
BIG_HEAD = both_sides(BIG_CROWN + BIG_CHEEK, 120)
BIG_CREAM = both_sides([55, 53, 51, 49, 46, 42, 37, 32, 28, 25, 23, 21, 20, 19, 18, 18, 17] + [15] * 15, 120)   # y 61 on


def big_stripes(p):
    stroke(p, [(47, 18), (46, 28), (43, 36), (37, 43)], 5, 1.6)             # the M: its outer legs,
    stroke(p, [(47, 25), (52, 32), (59.5, 38)], 4, 3.4)                     # the dip in the middle,
    stroke(p, [(59.5, 18), (59.5, 28)], 3.4, 2)                             # and the stripe that runs up the crown
    stroke(p, [(38, 19), (35, 27), (30, 34)], 3.4, 1.4)
    stroke(p, [(10, 51), (18, 51), (26, 54)], 4, 1.4)                       # three bars per cheek, one from the eye's corner
    stroke(p, [(8, 62), (17, 61), (27, 65)], 4.4, 1.4)
    stroke(p, [(8, 72), (14, 70), (20, 71)], 4, 1.4)
    for core in ([(47, 21), (46, 28), (44, 33)], [(55, 35), (59.5, 38)], [(15, 51), (19, 51)], [(13, 62), (18, 61.5)]):
        stroke(p, core, 1.6, 1, DEEP)                                       # darker hairs down the middle of each


def big_ear(f, flip):
    def side(points):
        return [(120 - x, y) for x, y in points] if flip else points

    def draw(p):
        poly(p, side([(15, 46), (17, 14), (19, 7), (22, 5), (26, 6), (40, 14), (54, 24), (50, 48)]), GINGER)
        poly(p, side([(21, 44), (22, 15), (25, 13), (44, 24), (40, 44)]), PINK[1])
        poly(p, side([(21, 44), (22, 21), (26, 20), (38, 27), (36, 44)]), PINK[0])
        for tip in ((22, 17), (26, 20), (31, 21), (35, 24)):            # cream fur inside
            poly(p, side([(tip[0] - 4, 46), tip, (tip[0] + 5, 46)]), CREAM)
        light(p, 60, 56, 47, 45, 7)
    f.part(draw)


def big_eye(p, x, shining):
    """x is the middle of the eye; row 58 is its centre."""
    ball(p, x, 58, 10, 12, (INK, INK, INK))
    ball(p, x, 60, 8.5, 9.5, ("#1F7C80", IRIS, IRIS_LIT))
    ball(p, x, 58, 4.5, 6.5, (INK, INK, INK))
    grid(p, x - 6, 50, [".wwww."] + ["wwwwww"] * 4 + [".wwww."], {"w": "#FFFFFF"})
    p.rect(x + 3, 62, 3, 3, "#FFFFFF")
    if shining:                                             # is that the light in your eyes?
        grid(p, x - 1, 63, ["..y..", ".yyy.", "yyyyy", ".yyy.", "..y.."], {"y": "#FFD9A0"})
        grid(p, x - 7, 49, [".wwwww."] + ["wwwwwww"] * 5 + [".wwwww."], {"w": "#FFFFFF"})


def big_lid(p, x, smiling):
    for i in range(-9, 10):
        bend = round(4 * (1 - (i / 9) ** 2))
        p.rect(x + i, 62 - bend if smiling else 58 + bend, 1, 2, INK)


def lashes(p, y):
    """Two at the outer corner of each eye, growing out of the lid."""
    picture = ["k.....", "kk.k..", ".kkkk.", "..kkkk"]
    grid(p, 26, y, picture, {"k": INK})
    grid(p, 88, y, [row[::-1] for row in picture], {"k": INK})


BIG_FEATHER = ["tt..................",
               "tTTtt...............",
               ".tTTTTtt............",
               ".tTqTTTTt...........",
               "..tTqTTTTt.tt.......",
               "..tTTqqTTTtTTt......",
               "...tTTTqTTTTTTt.....",
               "....tTTTqqTTTTt.....",
               "..tttTTTTTqTTTTt....",
               "...ttTTTTTTqTTtt....",
               ".....ttttTTTqTTt....",
               ".........tttTqtt....",
               ".............tqq....",
               "...............qq..."]
FEATHER_AT = (5, 27)


def big_scarf(f):
    """Her shoulders, with the scarf wound round them: folds, a white edge, and a knot."""
    def shoulders(p):
        rows(p, 92, both_sides([24, 21, 19, 17, 16, 15, 14, 13, 12, 12, 11, 11, 10, 10, 10, 9, 9, 9, 9, 9], 120), GINGER)
        for y in (101, 107):
            stroke(p, [(8, y), (20, y + 1), (28, y + 5)], 3.4, 1.4)
        light(p, 60, 112, 52, 26, 7)
    f.part(shoulders)

    def wrap(p):
        for x in range(17, 103):
            sag = math.sqrt(1 - ((x - 59.5) / 44) ** 2)
            hem = round(94 + 15 * sag)
            for y in range(max(82, round(97 - 34 * sag)), hem + 1):
                fold = (y - 84 - 12 * sag) % 7                              # each fold: a lit ridge, then a crease
                tone = PINK[2] if fold < 1 else PINK[0] if fold < 3 and x < 84 else PINK[1]
                p.dot(x, y, "#FFFFFF" if hem - 2 <= y < hem else PINK[2] if x > 97 else tone)
    f.part(wrap, WINE)

    def loose_end(p):
        poly(p, [(83, 100), (92, 99), (98, 113), (84, 113)], PINK[1])
        poly(p, [(83, 100), (86, 100), (88, 113), (84, 113)], PINK[0])
    f.part(loose_end, WINE)

    def knot(p):
        ball(p, 87, 98, 7, 6, PINK)
        for x, y in ((81, 98), (82, 98), (83, 97), (84, 97), (92, 101), (91, 101), (90, 100), (89, 100)):
            p.dot(x, y, PINK[2])
    f.part(knot, WINE)


def big_ruff(p):
    """Cream fur from her chin, spilling over the scarf in soft, uneven locks."""
    poly(p, [(26, 82), (94, 82), (89, 90), (83, 95), (80, 92), (77, 97), (71, 102), (68, 98), (65, 103), (59, 108),
             (55, 103), (52, 98), (48, 102), (42, 100), (41, 94), (36, 95), (30, 91)], CREAM)
    light(p, 60, 92, 30, 14, 6)


def big_face(eyes, mouth="shy"):
    """The kitten filling the window. Eyes are closed, open, shining or smiling (closed, bent upwards)."""
    f = Figure(120, 112)
    big_scarf(f)
    f.part(big_ruff, WINE)
    big_ear(f, False)
    big_ear(f, True)

    def fur(p):
        rows(p, 19, BIG_HEAD, GINGER)
        rows(p, 61, BIG_CREAM, CREAM, inside=True)
        big_stripes(p)
        light(p, 60, 56, 47, 38, 7)
    f.part(fur)

    def face(p):
        for x in (39, 81):
            if eyes in ("closed", "smiling"):
                big_lid(p, x, eyes == "smiling")
            else:
                big_eye(p, x, eyes == "shining")
        if eyes in ("open", "shining"):
            lashes(p, 47)
        for x in (22, 88):
            for i in range(0, 11, 3):
                for j in range(3):
                    p.rect(x + i - j, 73 + j, 2, 1, BLUSH)
        grid(p, 56, 69, [".pppppp.", "pPPppppp", ".pppppp.", "...pp..."], {"p": PINK[2], "P": PINK[0]})
        smile = ["#.....##.....#", ".#...#..#...#.", "..###....###.."]
        if mouth == "laughing":
            smile = ["#.....##.....#", "##...####...##", ".######rr####.", "...#rrpprr#...", "....#pppp#....", ".....####....."]
        grid(p, 53, 73, smile, {"#": INK, "r": WINE, "p": PINK[1]})
    f.part(face, None)
    x, y = FEATHER_AT
    f.part(lambda p: grid(p, x, y, BIG_FEATHER, {"t": KNIT[1], "T": KNIT[0], "q": "#FFF9F4"}), QUILL)
    return f.image


FOREARM = both_sides([7, 8, 8, 9, 8, 8, 7, 10, 10, 9, 9, 8, 11, 11, 10, 10, 9, 12, 12, 11, 11, 10, 12, 12, 11, 11,
                      13, 14, 15, 17, 19], 44)                                                # y 27 to 57
PAW_EDGE = ["cccccccccccccccccccccccccccccccc"] * 6 + ["cccc.cccccc.ccccccccc.cccccc.ccc", ".cc...cccc...ccccccc...cccc..cc.",
            ".c.....cc....ccccccc....cc...c..", "..............ccccc.............", "...............ccc.............."]
ARM_BAR = ["sssss.....................sssss.", "sssssssss.............ssssssssss", "..sssssssss.........ssssssssss..", "......sssss.........sssss......."]


def big_foreleg(draw_paw):
    """A raised foreleg seen from the back: ginger with bars, a cream mitten, a tufted elbow."""
    f = Figure(44, 60)

    def fur(p):
        rows(p, 27, FOREARM, GINGER)
        for y in (38, 47):
            mark(p, 6, y, ARM_BAR)
        grid(p, 6, 26, PAW_EDGE, FLAT)
        draw_paw(p)
        light(p, 22, 27, 26, 28, 6)
    f.part(fur)
    return f


def big_paw():
    def paw(p):
        ball(p, 22, 20, 18.5, 17, (CREAM, CREAM, CREAM))
        for x, y in ((9, 10), (17.5, 6.5), (26.5, 6.5), (35, 10)):
            ball(p, x, y, 5.5, 5.5, (CREAM, CREAM, CREAM))
    f = big_foreleg(paw)
    for x, y in ((12, 8), (21, 5), (30, 8)):
        f.page.rect(x, y, 2, 9, "#DDAE97")
    return f.image


def big_paw_spread():
    """The same paw with its toes fanned out. The gap in the middle is empty, so an eye shows through."""
    def paw(p):
        ball(p, 22, 30, 15, 10.5, (CREAM, CREAM, CREAM))
        for left, right in (((5.5, 14), (13, 27)), ((12, 5.5), (15, 26))):
            for (x, y), (to_x, to_y) in ((left, right), ((44 - left[0], left[1]), (44 - right[0], right[1]))):
                for i in range(13):
                    ball(p, x + (to_x - x) * i / 12, y + (to_y - y) * i / 12, 4, 4.2, (CREAM, CREAM, CREAM))
    return big_foreleg(paw).image


VEIL_OUTER = [round(54 * math.sqrt(max(0, 1 - ((50 - y) / 46) ** 2))) if y < 50 else 54 + (y - 50) // 5 for y in range(112)]


def veil():
    """A sheer veil: every other pixel, with a lace edge and small flowers along the top.

    It lies 8 pixels wider than the face on each side, and one row lower on the page.
    """
    f = Figure(136, 112)
    p = f.page
    keep_clear = {(8 + FEATHER_AT[0] + i + a, FEATHER_AT[1] + j - 1 + b)
                  for j, row in enumerate(BIG_FEATHER) for i, key in enumerate(row) if key != "."
                  for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)}
    for y in range(4, 112):
        for x in range(136):
            across = abs(x - 67.5)
            inner = -1 if y < 25 else min(33 + (y - 25) * .6, 46 + (y - 25) * .1)
            edge = VEIL_OUTER[y] + (0, 1, 2, 2, 1, 0)[y % 6]                  # scallops
            if (x, y) in keep_clear or not inner < across < edge:
                continue
            if across > edge - 2:
                p.dot(x, y, "#FFFFFF", 235)
            elif (x + y) % 2 == 0:
                p.dot(x, y, "#FFFFFF", 175)
            elif (x + y * 3) % 14 == 1:
                p.dot(x, y, "#FFFFFF", 235)
    for i, x in enumerate(range(38, 100, 10)):
        y = 26 - round(7 * (1 - ((x - 68) / 32) ** 2))
        petals = (PINK[1], "#FFFFFF", KNIT[0])[i % 3]
        f.part(lambda q, x=x, y=y, c=petals: grid(q, x - 3, y - 3,
               [".cc.cc.", "ccccccc", "cccyccc", ".cyyyc.", "cccyccc", "ccccccc", ".cc.cc."], {"c": c, "y": "#FFD9A0"}), "#A8607C")
    return f.image


def poses():
    return {
        "kitten": kitten(),
        "kitten_blink": kitten(mood="closed"),
        "kitten_happy": kitten(mood="happy", swing=2),
        "kitten_left": kitten(-1),
        "kitten_left_blink": kitten(-1, "closed"),
        "kitten_left_happy": kitten(-1, "happy", swing=2),
        "kitten_right_happy": kitten(1, "happy", swing=2),
        "kitten_meow": kitten(-1, "happy", "meow", ears=1),
        "kitten_sniff": kitten_from_the_side("gigil", swing=2),
        "kitten_kiss": kitten_from_the_side("closed", kissing=True, swing=2),
        "kitten_noodle": kitten(0, "happy", "slurp", slurping="long"),
        "kitten_noodle_left": kitten(-1, "happy", "slurp", slurping="long"),
        "kitten_noodle_left_2": kitten(-1, "happy", "slurp", slurping="short"),
        "kitten_back": kitten_back(),
        "kitten_hug": kitten_hug(),
        "kitten_hug_right": kitten_hug(right=True),
        "kitten_dizzy": kitten(0, "dizzy", "wavy", swing=2, ears=1),
        "kitten_head_sleep": kitten_head(0, "closed", "tiny"),
        "kitten_head_wake": kitten_head(-1),
        "kitten_head_smile": kitten_head(-1, "happy"),
        "face_shy": big_face("closed"),
        "face_peek": big_face("open"),
        "face_shine": big_face("shining", "laughing"),
        "face_shine_blink": big_face("smiling", "laughing"),
        "big_paw": big_paw(),
        "big_paw_spread": big_paw_spread(),
        "veil": veil(),
    }