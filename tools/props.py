"""Clouds, stars and other small things."""

import math

from figure import INK, KNIT, PINK, Figure, ball, grid

CLOUD = ("#FFFFFF", "#FFE3E6", "#EE9FB2")
PUFF = ("#FFFFFF", "#FFEDEF", "#F6BFCB")
PUFF_SIZE = (52, 60)                             # a little more than the kitten, so she can appear behind it


def lumps(p, circles, tones):
    """One cloud from many circles (x, y, radius): lit along the top left, shaded underneath."""
    light, mid, dark = tones
    inside = lambda x, y: any(math.hypot(x + .5 - cx, y + .5 - cy) <= r for cx, cy, r in circles)
    for y in range(p.height):
        for x in range(p.width):
            if not inside(x, y):
                continue
            # the front-most circle here (the last one listed) gives the fold its shape
            cx, cy, r = [c for c in circles if math.hypot(x + .5 - c[0], y + .5 - c[1]) <= c[2]][-1]
            away = math.hypot((x + .5 - cx) / r + .28, (y + .5 - cy) / r + .42)      # from where the light lands
            p.dot(x, y, dark if away > 1.24 else mid if away > .86 else light)


def cloud_bed():
    """What they sleep on in dreamland."""
    f = Figure(108, 40)
    under = [(20, 28, 8), (34, 30, 8), (49, 30, 8.5), (64, 30, 8.5), (78, 30, 8), (90, 28, 7.5)]
    top = [(14, 25, 9), (95, 25, 9), (31, 19, 11), (78, 20, 11), (62, 19, 11), (47, 22, 11.5)]
    f.part(lambda p: lumps(p, under + top, CLOUD), "#A8607C")
    return f.image


def puff_big(circles):
    """The cloud she changes in. It is solid, so nothing shows through."""
    f = Figure(*PUFF_SIZE)
    f.part(lambda p: lumps(p, circles, PUFF), "#D98CA2")
    return f.image


def small(rows, colours, outline=None):
    f = Figure(max(map(len, rows)) + 2, len(rows) + 2)
    f.part(lambda p: grid(p, 1, 1, rows, colours), outline)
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
        "puff_big_1": puff_big([(26, 37, 9), (17, 43, 8), (35, 43, 8), (26, 46, 9), (17, 51, 7.5), (35, 51, 7.5), (26, 52, 7)]),
        "puff_big_2": puff_big([(26, 13, 12), (13, 18, 11), (39, 18, 11), (26, 24, 11), (11, 31, 10), (41, 31, 10), (20, 36, 10),
                                (33, 37, 10), (12, 47, 11), (40, 47, 11), (26, 50, 9)]),
        "puff_big_3": puff_big([(14, 8, 6), (8, 13, 6.5), (16, 16, 5), (42, 13, 5), (46, 18, 4), (32, 4, 2.5), (4.5, 33, 3),
                                (44, 35, 6), (39, 40, 4.5), (7, 50, 5), (14, 53, 5.5), (45, 54, 4)]),
    }


def poses():
    return {"cloud_bed": cloud_bed(), **props()}
