"""Draws the small ones that belong to one place each. What they do is in
`foes.decay`."""

import math

from pixels import blank, ellipse, line, outline, put, rect, rgb, strip

W, L, M, B, D = (rgb(c) for c in ("f4fdff", "c4ecf7", "86c9e6", "4f8fc4", "335f9a"))
INK = rgb("1d2450")
LOOK = {  # kind: one frame's size, and its frames, by what it is doing
    "heap": ((30, 26), dict(heap=1, wake=2, leap=1, pant=2)),
    "hanger": ((16, 26), dict(hang=1, wake=1)),
    "clinker": ((30, 20), dict(walk=4, ring=1, rush=2, over=2)),
    "sack": ((24, 26), dict(slump=1, hop=1, lit=2)),
    "owl": ((34, 26), dict(sit=1, hark=1, alert=1, fly=4)),
    "cat": ((30, 22), dict(wash=2, creep=2, crouch=1, pounce=1)),
    "kite": ((24, 44), dict(fly=2)),
    "coat": ((44, 44), dict(hang=1, stir=2, hug=1, warm=1)),
    "goat": ((40, 34), dict(stand=1, paw=2, charge=2, skid=1)),
    "hill": ((48, 34), dict(lie=1, wake=2, walk=4, curl=2)),
    "skates": ((26, 20), dict(glide=2, dip=1, leap=1)),
    "drop": ((12, 40), dict(swell=1, fall=1, stand=1)),
    "snuffer": ((26, 44), dict(hang=1, aim=1, clap=1, down=1)),
    "bellows": ((38, 26), dict(rest=1, draw=2, blow=2)),
    "satchel": ((30, 24), dict(shut=1, rattle=2, snap=1, gape=2)),
    "paper": ((26, 22), dict(hang=2, crackle=1, dive=1, up=2)),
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


def clinker(doing, i):
    image = blank(30, 20)
    flip = doing == "over"
    step = [0, 1, 0, -1][i % 4] if doing == "walk" else (1 if i else -1) if doing == "rush" else 0
    for k, x in enumerate((6, 11, 17, 22)):
        rect(image, x + (step if k % 2 else -step), 15, 2, 4, IRON[2])
    for y in range(3, 16):
        half = 11 * math.sqrt(max(0, 1 - ((15 - y) / 12.5) ** 2))
        for x in range(math.floor(14 - half), math.ceil(14 + half)):
            put(image, x, y, IRON[0] if y < 6 and x < 17 else IRON[1] if y < 11 else IRON[2])
    for x in (8, 14, 20):  # rivets
        put(image, x, 8, IRON[0])
        put(image, x, 9, IRON[3])
    line(image, 5, 12, 23, 12, IRON[3], 1)
    rect(image, 5, 15, 19, 1, GLOW[2])
    for x in range(6, 23, 3):
        put(image, x, 15, GLOW[1])
    rect(image, 23, 10, 5, 4, IRON[1])  # its face, and what it looks out by
    rect(image, 25, 11, 2, 1, GLOW[0] if doing != "ring" else W)
    rect(image, 27, 6 if doing in ("ring", "rush") else 12, 2, 5, IRON[0])
    if flip:
        image = image[::-1].copy()
        image[-4:] = 0
        rect(image, 7, 3, 15, 3, GLOW[1])
        rect(image, 9 + i, 4, 10, 1, GLOW[0])
        moved = blank(30, 20)
        moved[4:] = image[:-4]
        image = moved
    return outline(image, rgb("17172b"))


def sack(doing, i):
    image = blank(24, 26)
    cloth = [rgb(c) for c in ("f0e3c8", "d3bf9c", "a48d75", "77625c")]
    low = 0 if doing != "hop" else -3
    for y in range(7, 25 + low):
        t = (y - 7) / (17 + low)
        half = 5 + 5 * math.sin(min(1, t * 1.25) * math.pi / 2) - (1.5 if t > 0.92 else 0)
        for x in range(math.floor(12 - half), math.ceil(12 + half)):
            fold = math.sin(x * 0.9 + y * 0.35) * 0.18
            t2 = (x - 12) / half + fold
            put(image, x, y, cloth[0] if t2 < -0.25 else cloth[1] if t2 < 0.5 else cloth[2])
    rect(image, 8, 5, 8, 2, rgb("8a5a3c"))  # tied
    for x in (8, 11, 14):
        line(image, x + 1, 4, x - 1 + (x - 8), 1, cloth[1], 2)
    rect(image, 9, 15, 6, 1, cloth[3])  # the mill's mark: a wheel
    rect(image, 11, 13, 1, 5, cloth[3])
    for x in (8, 14):
        rect(image, x, 10, 2, 2 if doing != "lit" else 3, INK)
    if doing == "lit":
        for x, y in ((6 + i, 21), (12, 23 - i), (17 - i, 20)):
            rect(image, x, y, 2, 2, GLOW[0])
    return outline(image, rgb("33263a"))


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


def kite(doing, i):
    image = blank(24, 44)
    red, pale = rgb("c9546a"), rgb("f3dcc0")
    for y in range(2, 24):
        half = (y - 1) * 1.0 if y < 11 else (24 - y) * 0.75
        for x in range(math.floor(12 - half), math.ceil(12 + half)):
            put(image, x, y, (red if (x < 12) == (y < 11) else pale))
    line(image, 12, 2, 12, 23, rgb("7a4a3c"), 1)
    line(image, 3, 11, 21, 11, rgb("7a4a3c"), 1)
    for x in (8, 15):
        rect(image, x, 7, 2, 2, INK)
    for y in range(24, 43):  # its tail, tied with rags
        x = 12 + math.sin(y * 0.42 + i * math.pi) * 3
        put(image, round(x), y, pale)
        if y % 5 == 0:
            rect(image, round(x) - 2, y, 5, 2, red if y % 2 else L)
    return outline(image, rgb("33263a"))


def coat(doing, i):
    image = blank(44, 44)
    cloth, light_, dark = (rgb(c) for c in ("4f5b80", "7380a8", "343c5c"))
    if doing == "warm":
        cloth, light_, dark = (rgb(c) for c in ("8a5648", "b67a5c", "5e3a3a"))
    rect(image, 21, 0, 2, 4, rgb("8d7460"))
    out_ = dict(hang=0, stir=2, hug=1, warm=0)[doing]
    for y in range(4, 41):
        half = 5 + (y - 4) * 0.16 + (out_ if y > 26 else 0)
        for x in range(math.floor(22 - half), math.ceil(22 + half)):
            u = (x - 22) / half
            fold = math.sin(x * 1.3) * 0.2
            put(image, x, y, light_ if u + fold < -0.45 else cloth if u + fold < 0.45 else dark)
    line(image, 22, 8, 22, 40, dark, 1)
    for y in (12, 18, 24):
        put(image, 24, y, rgb("d9c08a"))
    rect(image, 17, 4, 10, 3, dark)
    for side in (-1, 1):
        if doing == "hug":
            line(image, 22 + side * 5, 9, 22 + side * 18, 16, cloth, 6)
            rect(image, 22 + side * 18 - 2, 14, 4, 6, light_)
        elif doing == "stir":
            line(image, 22 + side * 6, 9, 22 + side * 12, 20 - i * 2, cloth, 5)
        else:
            line(image, 22 + side * 6, 9, 22 + side * 8, 27, dark if side > 0 else light_, 4)
    if doing in ("stir", "hug"):
        rect(image, 18, 8, 3, 2, W)
        rect(image, 24, 8, 3, 2, W)
    return outline(image, rgb("17172b"))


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


def skates(doing, i):
    image = blank(26, 20)
    leather, dark, steel = rgb("8d5f52"), rgb("5b3d44"), rgb("dcecff")
    down = dict(glide=0, dip=3, leap=0)[doing]
    for k, x in enumerate((2, 13)):
        lift = (3 if (k == i) else 0) if doing == "glide" else 0
        if doing == "leap":
            lift = 2 if k else 5
        colour = dark if k == 0 else leather
        top = 4 + down - lift + 3
        rect(image, x + 1, top, 5, 13 - lift - top + 0 if 13 - lift > top else 1, colour)
        rect(image, x + 1, 12 - lift, 9, 4, colour)
        rect(image, x + 1, top, 5, 2, W)
        for y in range(top + 3, 13 - lift, 2):
            put(image, x + 5, y, W)
        rect(image, x, 17 - lift, 11, 1, steel)
        put(image, x + 11, 16 - lift, steel)
        rect(image, x + 2, 16 - lift, 1, 1, B)
        rect(image, x + 8, 16 - lift, 1, 1, B)
    return outline(image, rgb("23264e"))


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


def snuffer(doing, i):
    image = blank(26, 44)
    brass, pale, dark = rgb("c99a4e"), rgb("f3d791"), rgb("7c5638")
    rect(image, 12, 0, 2, 26, rgb("5d4a52"))  # its pole, and nobody at the end
    rect(image, 11, 2, 4, 2, brass)
    open_ = dict(hang=0, aim=2, clap=1, down=0)[doing]
    for y in range(24, 42):
        half = 2 + (y - 24) * (0.44 + open_ * 0.03)
        for x in range(math.floor(13 - half), math.ceil(13 + half)):
            u = (x - 13) / half
            put(image, x, y, pale if -0.65 < u < -0.3 else brass if u < 0.35 else dark)
    rect(image, 4 if open_ else 5, 41, 18 if open_ else 16, 2, dark)
    ellipse(image, 13, 24, 2.6, 2.6, pale)
    line(image, 14, 27, 20, 21 if doing != "hang" else 23, dark, 2)  # the arm that lifts
    if doing == "aim":
        rect(image, 9, 34, 2, 3, INK)
        rect(image, 15, 34, 2, 3, INK)
    elif doing == "down":
        rect(image, 9, 35, 3, 1, INK)
        rect(image, 15, 35, 3, 1, INK)
    else:
        rect(image, 9, 34, 2, 2, INK)
        rect(image, 15, 34, 2, 2, INK)
    return outline(image, rgb("2a1f33"))


def bellows(doing, i):
    image = blank(38, 26)
    wood, light_, hide, fold = rgb("8a5c48"), rgb("b98560"), rgb("6c3f49"), rgb("472c3b")
    full = dict(rest=5, draw=8 + i * 2, blow=8 - i * 4)[doing]
    for y in range(-full, full + 1):  # the leather between its two boards
        for x in range(4, 24):
            if abs(y) <= full * min(1, (26 - x) / 12):
                put(image, x, 14 + y, fold if (x + abs(y)) % 5 == 0 else hide)
    for side in (-1, 1):
        for x in range(2, 27):
            y = 14 + side * full * min(1, (28 - x) / 14)
            rect(image, x, round(y) - (1 if side < 0 else 0), 1, 2, light_ if side < 0 else wood)
    rect(image, 0, 14 - full - 1, 4, 3, light_)
    rect(image, 26, 12, 4, 5, rgb("6d6f82"))
    rect(image, 30, 13, 6, 3, rgb("9fa3b8"))  # its snout
    if doing == "rest":
        rect(image, 19, 12, 4, 1, W)
    else:
        rect(image, 19, 11, 3, 3, W)
        rect(image, 21, 12, 1, 1, INK)
    rect(image, 6, 23, 3, 3, wood)
    rect(image, 20, 21, 3, 5, wood)
    rect(image, 6, 14 + full, 3, max(1, 11 - full), wood)
    return outline(image, rgb("21172a"))


def satchel(doing, i):
    """Leather, two straps, and nothing in it but teeth somebody drew on the flap."""
    image = blank(30, 24)
    hide, strap = [rgb(c) for c in ("4a2a22", "7a4a32", "a06c44")], rgb("d8b26a")
    lift = 1 + i if doing == "rattle" else 4 if doing == "snap" else 0
    wide = dict(shut=0, rattle=2 + i, snap=9, gape=7 - i)[doing]
    foot = 23 - lift
    rect(image, 4, foot - 9, 20, 9, hide[1])
    rect(image, 4, foot - 9, 3, 9, hide[2])
    rect(image, 4, foot - 1, 20, 1, hide[0])
    if wide:
        rect(image, 5, foot - 9 - wide, 19, wide + 1, rgb("120b18"))
        for k in range(5):  # a pencil, a ruler; all that sticks up
            rect(image, 7 + k * 4, foot - 10, 2, 2 + k % 2, rgb("f4ecd8"))
    for x in range(4, 26):  # the flap
        dip = 1 if x % 5 < 2 else 0
        rect(image, x, foot - 12 - wide, 1, 4 + dip, hide[2 if x < 9 else 1])
        if wide:
            rect(image, x, foot - 8 - wide, 1, 1 + dip, rgb("f4ecd8"))
    for x in (9, 18):
        rect(image, x, foot - 12 - wide, 2, 5, hide[0])
        rect(image, x, foot - 6 - (3 if wide else 0), 2, 3, strap)
    rect(image, 22, foot - 10 - wide, 2, 1, rgb("fff0c8"))
    return outline(image, INK)


def paper(doing, i):
    """A page of sums, folded. It was thrown a long time ago and has not come down."""
    image = blank(26, 22)
    p, q, r = rgb("f4ecd8"), rgb("cfc6b4"), rgb("9a93a0")
    if doing in ("hang", "up"):
        rise = (i * 4) if doing == "hang" else (6 - i * 9)
        line(image, 4, 13, 22, 11, q, 4)
        line(image, 12, 12, 4, 9 - rise, p, 4)
        line(image, 13, 12, 19, 7 - rise, q, 4)
    elif doing == "crackle":
        ellipse(image, 13, 12, 6, 5, q)
        line(image, 8, 14, 18, 8, p, 3)
        line(image, 9, 8, 17, 15, r, 1)
    else:
        line(image, 3, 6, 21, 15, p, 5)
        line(image, 4, 12, 20, 16, q, 3)
        line(image, 6, 5, 22, 16, r, 1)
    for k in range(3):
        put(image, 9 + k * 3, 12, rgb("6d74b0"))
    if doing != "crackle":  # a beak
        rect(image, 22, 11 if doing != "dive" else 16, 2, 1, rgb("e0843c"))
    return outline(image, INK)


DRAWN = dict(satchel=satchel, paper=paper, hill=hill, skates=skates, drop=drop, snuffer=snuffer, bellows=bellows, cat=cat, kite=kite, coat=coat, goat=goat, heap=heap, hanger=hanger, clinker=clinker, sack=sack, owl=owl, pike=pike)


def names(kind):
    return [f"{doing}-{i}" for doing, many in LOOK[kind][1].items() for i in range(many)]


def pictures():
    """Each kind's sheet, and what its frames are called."""
    return {kind: (strip([DRAWN[kind](*(n.rsplit("-", 1)[0], int(n.rsplit("-", 1)[1]))) for n in names(kind)]), names(kind)) for kind in LOOK}


__all__ = ["LOOK", "PACE", "names", "pictures"]
