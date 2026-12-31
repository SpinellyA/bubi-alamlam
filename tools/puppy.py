"""The puppy in the knitted sweater: every pose."""

import math

from figure import BLUSH, CREAM, INK, KNIT, PINK, Figure, ball, grid, poly

FUR = ("#F2C28A", "#DFA263", "#B9763F")
EAR = ("#A86B47", "#8A5238", "#6B3B2C")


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



def poses():
    return {
        "puppy": puppy(),
        "puppy_blink": puppy("closed"),
        "puppy_wag": puppy("happy", tail=3),
        "puppy_happy": puppy("happy"),
        "puppy_tug": puppy(arms="right", turn=-1),
        "puppy_tug_happy": puppy("happy", arms="right", turn=-1),
        "puppy_tug_sad": puppy("sad", "sniff", arms="right", turn=-1),
        "puppy_right": puppy(turn=1),
        "puppy_right_wag": puppy(turn=1, tail=3),
        "puppy_right_happy": puppy("happy", turn=1),
        "puppy_wonky": puppy("open", "wonky", 1, ears=3),
        "puppy_meow": puppy("happy", "meow", 1, ears=2),
        "puppy_sniff": puppy("gigil", "sniff", 1, tail=3, ears=1),
        "puppy_kiss": puppy("closed", "kiss", 1, tail=3),
        "puppy_head_sleep": puppy("closed", head_only=True),
        "puppy_head_wake": puppy("happy", turn=1, head_only=True),
        "puppy_back": puppy_back(),
        "puppy_back_wag": puppy_back(2),
    }
