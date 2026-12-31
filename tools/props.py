"""Clouds, stars and other small things."""

from figure import INK, KNIT, PINK, Figure, ball, grid


def cloud_bed():
    """What they sleep on in dreamland."""
    f = Figure(108, 40)

    def puffs(p):
        for x, y, r in ((16, 25, 11), (31, 19, 11), (47, 23, 12), (62, 19, 11), (78, 22, 12), (92, 26, 11)):
            ball(p, x, y, r, r * .9, ("#FFFFFF", "#FFE3E6", "#EE9FB2"))
        p.rect(14, 26, 80, 9, "#FBD0D6")
    f.part(puffs, "#A8607C")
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
    }



def poses():
    return {"cloud_bed": cloud_bed(), **props()}
