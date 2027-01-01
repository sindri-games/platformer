"""Draws the small ones that belong to one place each. What they do is in
`foes.decay`."""

import math

from pixels import blank, ellipse, line, outline, put, rect, rgb, strip

W, L, M, B, D = (rgb(c) for c in ("f4fdff", "c4ecf7", "86c9e6", "4f8fc4", "335f9a"))
INK = rgb("1d2450")
LOOK = {  # kind: one frame's size, and its frames, by what it is doing
    "heap": ((30, 26), dict(heap=1, wake=2, leap=1, pant=2)),
    "hanger": ((16, 26), dict(hang=1, wake=1)),
    "owl": ((34, 26), dict(sit=1, hark=1, alert=1, fly=4)),
    "cat": ((30, 22), dict(wash=2, creep=2, crouch=1, pounce=1)),
    "goat": ((40, 34), dict(stand=1, paw=2, charge=2, skid=1)),
    "hill": ((48, 34), dict(lie=1, wake=2, walk=4, curl=2)),
    "drop": ((12, 40), dict(swell=1, fall=1, stand=1)),
    "pike": ((28, 52), dict(swim=2, leap=1)),
}
PACE = dict(rattle=0.07, gape=0.16, hang=0.4, up=0.09, curl=1.1, wake=0.09, pant=0.22, walk=0.13, rush=0.06, over=0.18, lit=0.08, fly=0.09, swim=0.3, wash=0.35, creep=0.12, stir=0.1, paw=0.14, charge=0.1, glide=0.28, draw=0.4, blow=0.2)


def heap(doing, i):
    image = blank(30, 26)
    if doing == "heap":
        for x in range(3, 27):
            tall = 9 * math.sin((x - 2) / 25 * math.pi) ** 0.7 + 1.2 * math.sin(x * 1.7)
            for k in range(math.ceil(tall)):
                put(image, x, 25 - k, W if k > tall - 3 else L if k > 2 else M)
        rect(image, 11, 20, 1, 1, INK)
        rect(image, 16, 20, 1, 1, INK)
        return outline(image, D)
    lift = dict(wake=3 + i, leap=8, pant=1 - i)[doing]
    rx, ry = dict(wake=(9.5, 8), leap=(11, 7), pant=(10.5 + i * 0.5, 7.5 - i * 0.5))[doing]
    cx, cy = 14, 24 - ry - lift * 0.4
    for x in (8, 18):  # paws
        rect(image, x + (4 if doing == "leap" else 0), 22 if doing != "leap" else 19, 4, 3, M)
    ellipse(image, cx, cy, rx, ry, L)
    ellipse(image, cx - 1, cy - 1.5, rx - 1.5, ry - 2, W)
    for x, side in ((8, -1), (17, 1)):  # tufts
        line(image, x, cy - ry + 1, x + side * 2, cy - ry - 1, L, 3)
    rect(image, 15, round(cy) - 2, 2, 3, INK)
    rect(image, 21, round(cy) - 2, 2, 3, INK)
    rect(image, 18, round(cy) + 1, 2, 1, INK)
    if doing != "wake":  # its tongue is out
        rect(image, 18, round(cy) + 2, 2, 3, rgb("5b8fd8"))
    return outline(image, D)


def hill(doing, i):
    """A hill with a hare's idea of how big a hill is. What is up on it is grass, and what is under that is rock."""
    image = blank(48, 34)
    rock = [rgb(c) for c in ("191a24", "262633", "353442", "474553")]
    moss = [rgb(c) for c in ("2c3f2a", "42592f", "63793a", "8a9a4c")]
    up = dict(lie=0, wake=2 + i * 3, walk=6 + (i % 2), curl=0)[doing]
    lean = dict(lie=0, wake=0, walk=2, curl=-2)[doing]
    tops = {}
    for x in range(3, 45):
        u = (x - 3) / 41
        back = math.sin(u * math.pi) ** 0.62 * (19 if doing != "curl" else 16)
        head = (3 + up * 0.5) * math.exp(-(((x - 36) / 6.5) ** 2))  # it is only a bump, until it looks up
        tops[x] = back + head + (1.3 * math.sin(x * 1.1) + 0.9 * math.sin(x * 2.7 + 1)) * 0.6
    foot = 33 - up
    for x, tall in tops.items():
        for k in range(math.ceil(tall)):
            y = foot - k
            depth = tall - k
            if depth < 3.4 + 1.4 * math.sin(x * 0.9):
                tone = moss[3 if depth < 1.2 and x % 3 else 2 if depth < 2.4 else 1 if depth < 3.6 else 0]
            else:
                chip = math.sin(x * 0.55 + (y // 4) * 2.1) + math.sin(y * 0.8 + x * 0.15)
                tone = rock[3 if chip > 1.25 and depth < 11 else 2 if chip > 0.2 else 1]
                if k < 3:
                    tone = rock[0]
            put(image, x, y, tone)
    for x in range(5, 44, 4):  # what grows on it
        high = foot - math.ceil(tops[x])
        for j in range(1 + (x * 7) % 3):
            put(image, x + lean * j // 3, high - j, moss[3 if j else 2])
    if up:  # four feet, like four stones
        for n, x in enumerate((8, 16, 29, 37)):
            step = (1 if (n + i) % 2 else -1) if doing == "walk" else 0
            lifted = 2 if doing == "walk" and (n + i) % 4 == 0 else 0
            rect(image, x + step, foot - 1, 6, 34 - foot - lifted, rock[1])
            rect(image, x + step + 1, foot - 1, 3, max(1, 32 - foot - lifted), rock[2])
    high = foot - 12
    if doing in ("wake", "walk"):  # the same eyes as the big one, and as cold
        for x in (32, 39):
            tall = 1 if doing == "wake" and i == 0 else 3
            rect(image, x - 1, high - 1, 5, tall + 2, rock[0])
            rect(image, x, high, 3, tall, rgb("8fc4e8"))
            rect(image, x + 1, high, 2, max(1, tall - 1), rgb("eaf8ff"))
    elif doing == "curl":  # shut, and pleased about it
        for x in (31, 38):
            rect(image, x, high + 2, 4, 1, rock[0])
            put(image, x - 1, high + 1, rock[0])
            put(image, x + 4, high + 1, rock[0])
        if i:
            rect(image, 20, foot - math.ceil(tops[20]) - 1, 3, 1, moss[3])
    return outline(image, rgb("0f1018"))


def hanger(doing, _):
    image = blank(16, 26)
    for x, tall in ((3, 7), (7, 4), (11, 8)):  # the ice it holds on by
        for k in range(tall):
            rect(image, x - 1 + k // 4, k, max(1, 4 - k // 2), 1, L if k < 3 else M)
    wide = 5 if doing == "wake" else 3.6
    for y in range(5, 25):
        half = wide * math.sin((y - 3) / 22 * math.pi) ** 0.8 * (1 if y < 15 else 1 - (y - 15) / 12)
        for x in range(math.floor(8 - half), math.ceil(8 + half)):
            put(image, x, y, W if x < 7 else L if x < 9 else M)
    if doing == "wake":
        for side in (-1, 1):
            line(image, 8 + side * 4, 11, 8 + side * 7, 6, B, 2)
        rect(image, 5, 15, 2, 3, INK)
        rect(image, 10, 15, 2, 3, INK)
    else:
        rect(image, 5, 16, 2, 1, INK)
        rect(image, 10, 16, 2, 1, INK)
    return outline(image, D)


IRON = [rgb(c) for c in ("8d93ad", "5f6482", "42445f", "2b2b44")]
GLOW = [rgb(c) for c in ("ffd06a", "f07a2c", "a63a28")]


def owl(doing, i):
    image = blank(34, 26)
    feather = [rgb(c) for c in ("eef3ff", "b9c4e6", "7f8cbc", "4e5788")]
    if doing == "fly":
        lift = (-7, -2, 5, 0)[i]
        for side in (-1, 1):
            for k in range(13):
                x, y = 17 + side * (4 + k), 13 + lift * (k / 12) ** 0.8
                rect(image, x, round(y), 1, 5 - k // 4, feather[1] if k < 8 else feather[2])
        ellipse(image, 17, 14, 5, 6, feather[0])
        head = 10
    else:
        ellipse(image, 17, 17, 6.5, 8, feather[1])
        ellipse(image, 17, 18, 4.2, 6, feather[0])
        for y in (15, 18, 21):
            for x in (15, 18):
                put(image, x + y % 2, y, feather[2])
        rect(image, 13, 23, 3, 2, rgb("6c5a4a"))
        rect(image, 18, 23, 3, 2, rgb("6c5a4a"))
        head = 9 if doing != "alert" else 8
    ellipse(image, 17, head, 6.5, 5, feather[0])
    up = 4 if doing in ("hark", "alert") else 1
    for x, side in ((12, -1), (21, 1)):
        line(image, x, head - 3, x + side, head - 3 - up, feather[2], 2)
    for x in (13, 18):
        if doing in ("sit", "hark"):
            rect(image, x, head, 3, 1, feather[3])
        else:
            rect(image, x, head - 1, 3, 3, rgb("ffd98a"))
            put(image, x + 1, head, INK)
    rect(image, 16, head + 2, 2, 2, rgb("8b7a68"))
    return outline(image, rgb("262b52"))


def bough():
    """What an owl sits on: broken off short, and snowed on."""
    image = blank(34, 10)
    line(image, 2, 6, 31, 4, rgb("4a4058"), 3)
    line(image, 22, 5, 27, 8, rgb("4a4058"), 2)
    line(image, 4, 4, 29, 2, rgb("dfeafc"), 2)
    return outline(image, rgb("1d1d38"))


def pike(doing, i):
    image = blank(28, 52)
    if doing == "swim":  # only the shadow of it, from above
        for x in range(28):
            half = 3.4 * math.sin((x + 1) / 29 * math.pi) ** 0.7
            sway = math.sin(x * 0.35 + i * math.pi) * 0.8
            for y in range(math.floor(-half), math.ceil(half)):
                put(image, x, round(26 + y + sway), rgb("16264f"), 190)
        rect(image, 22, 25, 2, 1, rgb("a9f0ff"))
        return image
    back, side_, belly = rgb("3f78a8"), rgb("86c9e6"), rgb("f0fbff")
    for y in range(4, 46):  # straight up out of it
        t = (y - 4) / 42
        half = 6.5 * math.sin(min(1, t * 1.7 + 0.12) * math.pi / 2) * (1 - max(0, t - 0.55) * 1.7)
        for x in range(math.floor(14 - half), math.ceil(14 + half)):
            u = (x - 14) / max(half, 1)
            put(image, x, y, back if u < -0.3 else side_ if u < 0.35 else belly)
    for k in range(6):  # its tail
        rect(image, 13 - k, 45 + k, 2, 2, back)
        rect(image, 14 + k, 45 + k, 2, 2, back)
    line(image, 7, 22, 3, 29, back, 3)
    line(image, 20, 22, 24, 29, back, 3)
    line(image, 14, 3, 14, 13, INK, 1)
    for y in (6, 9, 12):
        put(image, 13, y, belly)
        put(image, 15, y, belly)
    rect(image, 9, 14, 2, 3, W)
    put(image, 10, 15, INK)
    return outline(image, INK)


def cat(doing, i):
    image = blank(30, 22)
    fur, dark, pale = rgb("a9c3e8"), rgb("6d88ba"), rgb("f0f7ff")
    if doing in ("wash", "hold"):
        ellipse(image, 13, 15, 6, 6.5, fur)
        ellipse(image, 15, 17, 3.4, 4, pale)
        line(image, 8, 19, 2, 16 - i, dark, 2)
        hx, hy = 16, 7
        rect(image, 19, 9 - i, 3, 6, fur)
    else:
        low = dict(creep=0, crouch=3, pounce=-2)[doing]
        ellipse(image, 13, 13 + low, 8.5, 4.2, fur)
        ellipse(image, 13, 11.5 + low, 7, 2.2, pale)
        for k, x in enumerate((6, 9, 16, 19)):
            step = (1 if (k + i) % 2 else -1) if doing == "creep" else 0
            if doing == "pounce":
                line(image, x, 13, x + (6 if k > 1 else -5), 17, dark if k % 2 else fur, 2)
            else:
                rect(image, x + step, 15 + low // 2, 2, 6 - low // 2, dark if k % 2 else fur)
        line(image, 5, 11 + low, 1, 5 + i, dark, 2)
        hx, hy = 22, 9 + low
    ellipse(image, hx, hy, 4.6, 4, fur)
    for x in (hx - 3, hx + 2):
        line(image, x, hy - 3, x + (0 if x < hx else 1), hy - 6, dark, 2)
    if doing == "wash":
        rect(image, hx - 1, hy, 2, 1, INK)
        rect(image, hx + 2, hy, 2, 1, INK)
    else:
        rect(image, hx - 1, hy - 1, 2, 2, rgb("ffe08a"))
        rect(image, hx + 2, hy - 1, 2, 2, rgb("ffe08a"))
    return outline(image, rgb("23305e"))


def goat(doing, i):
    image = blank(40, 34)
    wool, shade, pale = rgb("dfe8f6"), rgb("93a4cb"), rgb("ffffff")
    down = dict(stand=0, paw=4, charge=6, skid=-2)[doing]
    for k, x in enumerate((8, 12, 22, 26)):
        dx = 0
        if doing == "charge":
            dx = (-5, 4, -4, 5)[k] * (1 if i else -1)
        if doing == "paw" and k == 3:
            dx = 3 if i else -1
        if doing == "skid":
            dx = 4
        line(image, x, 20, x + dx, 31, shade if k % 2 else wool, 3)
        rect(image, x + dx - 1, 31, 4, 2, INK)
    ellipse(image, 17, 17, 12, 7, wool)
    ellipse(image, 16, 14.5, 10, 4, pale)
    for x in range(6, 29, 3):
        line(image, x, 21, x - 1, 24 + x % 2, shade, 2)
    hx, hy = 31, 10 + down
    line(image, 25, 14, hx - 2, hy, wool, 7)
    ellipse(image, hx, hy, 5, 4, wool)
    rect(image, hx + 2, hy, 5, 4, pale)
    line(image, hx + 1, hy + 4, hx - 1, hy + 9, pale, 2)  # its beard
    for k in range(9):  # horns, back and round
        a = -1.9 + k * 0.33
        rect(image, round(hx - 4 + math.cos(a) * 6), round(hy - 3 + math.sin(a) * 6), 3, 3, L if k % 2 else B)
    rect(image, hx + 1, hy - 1, 2, 2, INK if doing != "skid" else D)
    return outline(image, rgb("23305e"))


def drop(doing, i):
    whole = blank(12, 40)  # stands in the upper half, and hangs in the lower
    image = blank(12, 20)
    if doing == "stand":
        for y in range(2, 20):
            half = 0.6 + (y - 2) * 0.23
            for x in range(math.floor(6 - half), math.ceil(6 + half)):
                put(image, x, y, W if x < 6 - half * 0.2 else L if x < 6 + half * 0.5 else M)
        whole[:20] = outline(image, B)
        return whole
    long = 11 if doing == "swell" else 8
    for y in range(long + 1):  # hangs from the top of its picture
        half = 0.5 + 2.6 * (y / long) ** 1.6
        for x in range(math.floor(6 - half), math.ceil(6 + half)):
            put(image, x, y, W if x < 6 - half * 0.1 else L)
    rect(image, 4, long + 1, 4, 1, M)
    whole[20:] = outline(image, B)
    return whole


DRAWN = dict(hill=hill, drop=drop, cat=cat, goat=goat, heap=heap, hanger=hanger, owl=owl, pike=pike)


def names(kind):
    return [f"{doing}-{i}" for doing, many in LOOK[kind][1].items() for i in range(many)]


def pictures():
    """Each kind's sheet, and what its frames are called."""
    return {kind: (strip([DRAWN[kind](*(n.rsplit("-", 1)[0], int(n.rsplit("-", 1)[1]))) for n in names(kind)]), names(kind)) for kind in LOOK}


__all__ = ["LOOK", "PACE", "names", "pictures"]
