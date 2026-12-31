"""The finch, drawn pixel by pixel."""

from figure import INK, KNIT, PINK, Figure, grid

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



def poses():
    return {name: finch(name) for name in FINCH}
