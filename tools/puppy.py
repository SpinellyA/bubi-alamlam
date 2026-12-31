"""The puppy in the knitted sweater: every pose.

Each pose is built back to front: tail, feet, sweater, arms, collar, head.
Every sitting pose has its lowest inked row on y = 63, and middle x = 32.
"Right" and "left" are the way he faces, as the viewer sees it. The left-facing
poses are drawn that way round, not mirrored, so the light stays at the upper left.
"""

import math

from figure import BLUSH, CREAM, INK, KNIT, PINK, Figure, ball, grid
from pixelkit import rgba

FUR = ("#F2C28A", "#DFA263", "#B9763F")
EAR = ("#A86B47", "#8A5238", "#6B3B2C")
STITCH = "#4FA3A2"
KNIT_EDGE = "#1F6468"                            # the outline between one bit of sweater and another
PAW_EDGE = "#7A4A4C"                             # a softer outline round the cream paws

STRIPE_ROWS = (50, 51)                           # the pink stripe, front and back
SHOULDER_Y, CUFF_Y, PAW_Y = 49, 55, 59           # the resting arm, from the top down
LEFT_ARM_X, RIGHT_ARM_X = 24, 40

EYES = {                                         # every eye is a little stamp, middle on its middle
    "open": [".###.", "#ww##", "#w###", "#####", "###w#", ".###."],
    "sad": [".###.", "#w###", "#####", ".###.", ".t..."],
    "closed": ["#...#", ".###."],
    "happy": [".###.", "#...#"],
    "dizzy": [".###.", "#...#", "#.#.#", "#.##.", ".#..."],
    "gigil": ["##..", "..##", "##.."],           # squeezed shut: > and, turned round, <
}
MOUTHS = {
    "smile": ["#..##..#", ".##..##."],
    "wonky": [".####.", "#rrr##", "#rppr#", "##pr#.", ".###.."],      # a very earnest, very wrong meow
    "meow": ["######", "#rrrr#", ".#pp#.", "..##.."],
    "sniff": ["##"],
}
FACE_COLOURS = {"#": INK, "w": "#FFFFFF", "t": "#9FE0E6", "r": "#8E3A55", "p": "#F29DB3"}


# ---------- brushes ----------

def stamp(p, middle, y, rows, colours=FACE_COLOURS, mirrored=False):
    """Lays a small grid down with its middle column on `middle`."""
    rows = [row[::-1] for row in rows] if mirrored else rows
    grid(p, round(middle - len(rows[0]) / 2), y, rows, colours)


def tube(p, path, thick, tones):
    """A soft tube along a curved path, lit from the upper left as one piece.

    path   three points: where it starts, where it is pulled towards, where it ends
    thick  the half-width at the start and at the end
    """
    light, mid, dark = tones
    (x0, y0), (x1, y1), (x2, y2) = path
    beads = []
    for step in range(61):
        t = step / 60
        a, b, c = (1 - t) ** 2, 2 * t * (1 - t), t * t
        beads.append((a * x0 + b * x1 + c * x2, a * y0 + b * y1 + c * y2, thick[0] + (thick[1] - thick[0]) * t))
    for y in range(p.height):
        for x in range(p.width):
            # the bead this pixel sits deepest inside, and which side of it the pixel is on
            deep, dx, dy = min((math.hypot(x + .5 - bx, y + .5 - by) / r, (x + .5 - bx) / r, (y + .5 - by) / r)
                               for bx, by, r in beads)
            if deep <= 1:
                shade = dx * .55 + dy * .83
                p.dot(x, y, light if shade < -.3 else dark if shade > .55 else mid)


def inked(f):
    """The finished picture, with the dark ink all the way round him.

    Sleeves and paws have softer outlines against his own body. Where those face
    the open air they would melt into a teal wall, so there they turn to ink.
    """
    page = f.page
    soft = (rgba(KNIT_EDGE), rgba(PAW_EDGE))
    outer = [(x, y) for x in range(page.width) for y in range(page.height) if page.get(x, y) in soft
             and any(not page.get(x + i, y + j)[3] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for x, y in outer:
        page.dot(x, y, INK)
    return page.image


# ---------- the parts he is made of ----------

def tail(f, path, root=3.2):
    f.part(lambda p: tube(p, path, (root, 3.5), FUR))


def front_tail(f, wag=0):
    """Behind him on the viewer's right. The root stays put and the tip swings furthest."""
    tail(f, [(41, 57), (49 + wag * .4, 57), (51 + wag, 45 + wag * .4)])


def hind_feet(f, *middles):
    for x in middles:
        f.part(lambda p, x=x: ball(p, x, 59.4, 6, 3.6, FUR))


def sweater(f, middle=32, wide=12.5, hem=None):
    """hem: the row where it ends in a ribbed edge, if that shows."""
    def draw(p):
        ball(p, middle, 47, wide, 14, KNIT)
        left, right = int(middle - wide), int(middle + wide) + 1
        for x in range(left, right):
            for y in range(39, 61, 3):                       # knitted rows
                if p.get(x, y)[3] and x % 2 == 0:
                    p.dot(x, y, KNIT[2] if x > middle + wide * .65 else STITCH)
            for y in STRIPE_ROWS:
                if p.get(x, y)[3]:
                    p.dot(x, y, PINK[1] if x % 4 < 2 else PINK[0])
            for y in range(hem or p.height, p.height):
                if p.get(x, y)[3]:
                    p.pixels[x, y] = (0, 0, 0, 0)            # nothing below the hem
            if hem:
                for y in (hem - 2, hem - 1):
                    if p.get(x, y)[3]:
                        p.dot(x, y, KNIT[1] if x % 2 else KNIT[0])
    f.part(draw)


def collar(f, middle=32):
    f.part(lambda p: ball(p, middle, 36, 9.5, 3.6, (KNIT[0], KNIT[0], KNIT[1])), KNIT_EDGE)


def cuff_and_paw(f, x):
    f.part(lambda p: (ball(p, x, PAW_Y, 4, 3, CREAM), p.dot(x - 2, PAW_Y + 1, CREAM[2]), p.dot(x + 1, PAW_Y + 1, CREAM[2])),
           PAW_EDGE)

    def cuff(p):
        p.rect(x - 4, CUFF_Y - 1, 8, 2, KNIT[0])
        for rib in range(x - 3, x + 4, 2):
            p.dot(rib, CUFF_Y, KNIT[1])
    f.part(cuff, KNIT_EDGE)


def resting_arm(f, x):
    f.part(lambda p: ball(p, x, SHOULDER_Y, 4, 7.6, KNIT), KNIT_EDGE)
    cuff_and_paw(f, x)


def reaching_arm(f, path):
    """An arm held out along a curve: the paw, the sleeve, then the cuff as a band across its end."""
    (_, _), (bend_x, bend_y), (x, y) = path
    ahead = math.atan2(y - bend_y, x - bend_x)
    ax, ay = math.cos(ahead), math.sin(ahead)
    f.part(lambda p: ball(p, round(x + ax * 5.6), round(y + ay * 5.6), 4, 4, CREAM), PAW_EDGE)
    f.part(lambda p: tube(p, path, (4.8, 3.6), KNIT), KNIT_EDGE)

    def cuff(p):
        for py in range(p.height):
            for px in range(p.width):
                dx, dy = px + .5 - x, py + .5 - y
                along, across = dx * ax + dy * ay, dx * ay - dy * ax
                if 1 <= along <= 3.6 and abs(across) <= 4.2:
                    p.dot(px, py, KNIT[0])
    f.part(cuff, KNIT_EDGE)


def ear(f, x, y, wide=4.6, tall=10):
    f.part(lambda p: ball(p, x, y, wide, tall, EAR))


def tuft(p, x, y):
    grid(p, x - 4, y, ["..#..#..", ".##.##..", "######.#", ".######."], {"#": FUR[0]})


def blaze(p, top, bottom):
    """The cream stripe down his forehead, widening until it runs into the muzzle."""
    (x0, y0), (x1, y1) = top, bottom
    for y in range(y0, y1 + 1):
        t = (y - y0) / (y1 - y0)
        half = 1 if t < .3 else 2 if t < .8 else 3
        middle = round(x0 + (x1 - x0) * t)
        for x in range(middle - half, middle + half):
            if p.get(x, y)[3]:
                p.dot(x, y, CREAM[0])


def eyes(p, left, right, y, mood):
    rows = EYES[mood]
    top = y - {"open": 3, "sad": 2, "dizzy": 2, "gigil": 1}.get(mood, 0)
    stamp(p, left, top, rows)
    stamp(p, right, top, rows, mirrored=mood == "gigil")


def head(f, mood="open", mouth="smile", turn=0, x=32, y=23, perk=0):
    """His head. turn: -1 looks left, 0 at us, 1 right. perk lifts the ears."""
    ear_y = y + 3 - perk
    if turn:
        ear(f, x + turn * 15.5, ear_y - 1, 4.2, 9)           # the far ear hangs behind his cheek
    else:
        ear(f, x - 16, ear_y)
        ear(f, x + 16, ear_y)

    def skull(p):
        ball(p, x, y, 16, 13.5, FUR)
        blaze(p, (x + turn * 4, y - 14), (x + turn * 5, y + 2))
        tuft(p, x, y - 17)
    f.part(skull)

    def face(p):
        middle = x + turn * 5
        ball(p, middle, y + 6.5, 8, 5.8, CREAM)
        eyes(p, x - 6.5 + turn * 4, x + 6.5 + turn * 4, y - 1, mood)
        p.rect(x - 10 + turn * 3, y + 4, 2, 2, BLUSH)
        p.rect(x + 8 + turn * 3, y + 4, 2, 2, BLUSH)
        stamp(p, middle, y + 2, ["######", "#o####", ".####.", "..##.."], {"#": INK, "o": "#9A7690"})
        stamp(p, middle, y + (7 if mouth == "sniff" else 6), MOUTHS[mouth])
    f.part(face, None)

    if turn:
        ear(f, x - turn * 14.5, ear_y)
    else:
        ear(f, x - 16, ear_y)
        ear(f, x + 16, ear_y)


def profile_head(f, mood, kissing):
    """Leaning in to the right. The tip of his lips (or of his nose, sniffing) is at (50, 30)."""
    x, y = 31, 23 if kissing else 25
    ear(f, x + 13.2, y - 1, 4, 9)

    def skull_and_muzzle(p):
        ball(p, x, y, 15, 13.5, FUR)
        blaze(p, (x + 5, y - 14), (x + 8, y + 3))
        tuft(p, x, y - 17)
        ball(p, 41.5, y + 6.5, 7.5, 5.5, CREAM)
        if kissing:
            stamp(p, 47, 25, [".###", "#o##", ".##."], {"#": INK, "o": "#9A7690"})
            p.rect(48, 29, 2, 3, PINK[1])                    # puckered up
            p.dot(48, 30, PINK[2])
        else:
            stamp(p, 48, 29, ["####", "#o##", ".###"], {"#": INK, "o": "#9A7690"})
    f.part(skull_and_muzzle)

    def face(p):
        eyes(p, x + 2.5, x + 11.5, y - 2, mood)
        p.rect(x - 1, y + 4, 3, 2, BLUSH)
        if not kissing:
            p.rect(46, y + 9, 2, 1, INK)                     # lips pressed together
    f.part(face, None)
    ear(f, x - 10, y + 3)


# ---------- whole poses ----------

def puppy(mood="open", mouth="smile", turn=0, wag=0, left_arm=True, perk=0):
    """Sitting, facing us, looking at us or to one side."""
    f = Figure()
    front_tail(f, wag)
    hind_feet(f, 23.5, 40.5)
    sweater(f)
    resting_arm(f, RIGHT_ARM_X)
    if left_arm:
        resting_arm(f, LEFT_ARM_X)
    collar(f)
    head(f, mood, mouth, turn, perk=perk)
    return inked(f)


def puppy_head(mood, turn=0):
    """Only his head, for the bed."""
    f = Figure()
    head(f, mood, turn=turn)
    return f.image


def leaning_in(mood, kissing):
    """Sitting as in puppy(), with his face stretched out towards her."""
    f = Figure()
    front_tail(f, 2)
    hind_feet(f, 23.5, 40.5)
    sweater(f)
    resting_arm(f, RIGHT_ARM_X)
    resting_arm(f, LEFT_ARM_X)
    collar(f)
    profile_head(f, mood, kissing)
    return inked(f)


def turned_body(f, side, far_arm=None):
    """His body turned towards her: side 1 is the viewer's right, -1 the left. The tail is behind him."""
    across = lambda x: 32 + side * x
    tail(f, [(across(-9), 57), (across(-17), 57), (across(-19), 46)])
    hind_feet(f, across(-6), across(7))
    if far_arm:
        reaching_arm(f, far_arm)
    sweater(f, 32, 12)


def puppy_hug(side):
    """Holding her, chin up beside her cheek. His near arm is its own picture, laid over her back."""
    f = Figure()
    turned_body(f, side)
    collar(f, 32 - side)
    head(f, "happy", turn=side, x=32 - side * 5, y=22)
    return inked(f)


def puppy_hug_arm(side):
    """From his shoulder across her back, on the same canvas as puppy_hug."""
    f = Figure()
    across = lambda x: 32 + side * x
    reaching_arm(f, [(across(-1), 45), (across(9), 51), (across(20), 48)])
    return f.image


def puppy_catch():
    """Facing left with his far arm out under her back. She leans in front of it."""
    f = Figure()
    turned_body(f, -1, far_arm=[(27, 49), (18, 54), (10, 52)])
    collar(f, 34)
    head(f, "happy", turn=-1, x=38, y=22)
    return inked(f)


def puppy_catch_arm():
    """His near arm, over her side, on the same canvas as puppy_catch."""
    f = Figure()
    reaching_arm(f, [(34, 46), (22, 55), (11, 52)])
    return f.image


def puppy_back(wag=0):
    """From behind. The tail grows from under the sweater and curls to the viewer's left."""
    f = Figure()
    f.part(lambda p: ball(p, 32, 55.5, 14, 7, FUR))          # his seat
    for x in (21, 43):                                       # his feet, either side
        f.part(lambda p, x=x: ball(p, x, 60, 5, 3, FUR), PAW_EDGE)
    tail(f, [(33, 54), (13 - wag, 63 - wag * .5), (11 - wag, 46 - wag * .3)], root=2.4)
    sweater(f, hem=57)
    for x in (20, 44):                                       # sleeves, with the paws out of sight in front
        f.part(lambda p, x=x: ball(p, x, SHOULDER_Y - .5, 3.6, 7.2, KNIT), KNIT_EDGE)
    collar(f)

    def skull(p):
        ball(p, 32, 23, 16, 13.5, FUR)
        tuft(p, 32, 6)
    f.part(skull)
    ear(f, 16, 26)
    ear(f, 48, 26)
    return inked(f)


def puppy_arm():
    """The left arm alone, lifted straight off puppy(), so laying it over a puppy_tug pose fits exactly."""
    f = Figure()
    resting_arm(f, LEFT_ARM_X)
    whole, arm = puppy().load(), f.page
    for x in range(arm.width):
        for y in range(arm.height):
            if arm.get(x, y)[3]:
                arm.pixels[x, y] = whole[x, y]
    return f.image


def puppy_cuff():
    """The end of that arm. The middle of the cuff is the middle of the canvas."""
    end = puppy_arm()
    end.paste((0, 0, 0, 0), (0, 0, end.width, CUFF_Y - 2))       # only cuff and paw
    return end.crop((LEFT_ARM_X - 6, CUFF_Y - 9, LEFT_ARM_X + 6, CUFF_Y + 9))


def poses():
    return {
        "puppy": puppy(),
        "puppy_blink": puppy("closed"),
        "puppy_wag": puppy("happy", wag=3),
        "puppy_happy": puppy("happy"),
        "puppy_tug": puppy(turn=-1, left_arm=False),
        "puppy_tug_happy": puppy("happy", turn=-1, left_arm=False),
        "puppy_tug_sad": puppy("sad", "sniff", turn=-1, left_arm=False),
        "puppy_arm": puppy_arm(),
        "puppy_cuff": puppy_cuff(),
        "puppy_right": puppy(turn=1),
        "puppy_right_blink": puppy("closed", turn=1),
        "puppy_right_wag": puppy(turn=1, wag=3),
        "puppy_right_happy": puppy("happy", turn=1),
        "puppy_right_happy_wag": puppy("happy", turn=1, wag=3),
        "puppy_left_happy": puppy("happy", turn=-1),
        "puppy_wonky": puppy("open", "wonky", 1, perk=3),
        "puppy_meow": puppy("happy", "meow", 1, perk=2),
        "puppy_sniff": leaning_in("gigil", kissing=False),
        "puppy_kiss": leaning_in("closed", kissing=True),
        "puppy_hug": puppy_hug(1),
        "puppy_hug_arm": puppy_hug_arm(1),
        "puppy_hug_left": puppy_hug(-1),
        "puppy_hug_arm_left": puppy_hug_arm(-1),
        "puppy_catch": puppy_catch(),
        "puppy_catch_arm": puppy_catch_arm(),
        "puppy_back": puppy_back(),
        "puppy_back_wag": puppy_back(3),
        "puppy_head_sleep": puppy_head("closed"),
        "puppy_head_wake": puppy_head("happy", turn=1),
    }
