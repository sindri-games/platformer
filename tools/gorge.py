"""The Gorge: what the lamplighter hung there, the hook they did it with, and
what became of the bridge."""

import math

import numpy as np

from art import NIGHT
from pixels import blank, ellipse, outline, paste, rect, rgb
from levels import LEDGE_THICK
from scenes import DUST, FROST, LEDGE_BIT, PALE, PX, WARM, box, clips, flecks, light, one_way, script, sprite, thing, words

LAMP = (28, 34)


def swing_lamp(lit):
    """A lamp on a chain, with a ring under it that it was put up by. The ring is what is held on to."""
    w, h = LAMP
    image = blank(w, h)
    dark, iron, bright = rgb("2b2d49"), rgb("484c70"), rgb("8c93b8")
    rect(image, 13, 0, 2, 3, iron)
    rect(image, 11, 2, 6, 2, bright)
    for y, half in ((4, 4), (5, 6), (6, 8), (7, 9)):  # its roof, with snow long gone off it
        rect(image, 14 - half, y, half * 2, 1, iron if y > 4 else bright)
    rect(image, 5, 8, 18, 1, dark)
    for y in range(9, 23):
        half = 8 - (y - 9) // 5
        rect(image, 14 - half, y, half * 2, 1, rgb("ffb44e") if lit else rgb("232a50"))
        for x in (14 - half, 13 + half, 13):
            rect(image, x, y, 1, 1, iron)
    if lit:
        rect(image, 9, 12, 10, 9, rgb("ffd883"))
        rect(image, 11, 13, 6, 8, rgb("fff3cf"))
        rect(image, 13, 9, 1, 14, rgb("c98a45"))
    else:
        for k in range(5):
            rect(image, 9 + k // 2, 18 - k, 1, 1, rgb("5a689c"))
    rect(image, 7, 23, 14, 2, iron)
    rect(image, 9, 25, 10, 1, dark)
    rect(image, 12, 26, 4, 1, bright)  # and the ring
    rect(image, 10, 27, 2, 4, bright)
    rect(image, 16, 27, 2, 4, bright)
    rect(image, 12, 31, 4, 1, bright)
    return outline(image, NIGHT)


def chain(tall):
    """So many tiles of it."""
    tall = round(tall * 16)
    image = blank(8, tall)
    dark, iron, bright = rgb("20223c"), rgb("3d4163"), rgb("6d7398")
    for y in range(0, tall, 8):
        rect(image, 2, y, 4, 5, iron)
        rect(image, 3, y + 1, 2, 3, dark)
        rect(image, 2, y, 1, 4, bright)
        rect(image, 3, y + 5, 2, 3, iron)
        rect(image, 3, y + 5, 1, 3, bright)
    return image


def line(x0, y0, x1, y1, sag, *posts):
    """A rope from post to post, over the roofs; and where its picture goes."""
    edge, left, high = 44, min(x0, x1), max(y0, y1)
    low = min(y0 - posts[0], y1 - posts[1])
    w, h = round(abs(x1 - x0) * 16) + edge * 2, round((high - low) * 16) + edge
    image = blank(w, h)
    for x, y, tall in ((x0, y0, posts[0]), (x1, y1, posts[1])):
        a, b = edge + round((x - left) * 16) - 3, edge + round((high - y) * 16) - 6
        for k, tone in enumerate("dmmllh"):
            rect(image, a + k, b, 1, min(round(tall * 16) + 6, h - b), rgb(WOOD[tone]))
        for k in range(20, round(tall * 16), 37):
            rect(image, a + 1, b + k, 4, 1, rgb(WOOD["d"]))
        rect(image, a - 1, b - 1, 8, 2, rgb("dfeaff"))
    steps = round(abs(x1 - x0) * 16)
    rope(image, [(edge + (x0 + (x1 - x0) * k / steps - left) * 16, edge + (high - (y0 + (y1 - y0) * k / steps) + sag * 4 * k / steps * (1 - k / steps)) * 16) for k in range(steps + 1)])
    # And on the far one, a cartwheel laid flat, four tiles down, with all that storks bring.
    rng = np.random.default_rng(3)
    a, b = edge + round((x1 - left) * 16), edge + round((high - y1 + 4) * 16)
    for k in range(150):
        x, turn = a + round(rng.normal(0, 17)), rng.normal(0, 0.5)
        for u in range(-7, 8):
            c, d = x + round(u * math.cos(turn)), b - 3 - k // 26 + round(u * math.sin(turn))
            if abs(c - a) < 40 and 0 <= c < w and 0 <= d < h:
                image[d, c] = (*rgb(("6b4a3f", "8a6650", "4a3340")[k % 3])[:3], 255)
    for reach in range(-38, 39):
        c = a + reach
        if 0 <= c < w:
            rect(image, c, b + 2, 1, 3, rgb(WOOD["h" if reach % 13 == 0 else "m"]))
    return outline(image, NIGHT), (left + abs(x1 - x0) / 2, high + edge * PX - h * PX / 2)


def pole():
    """Between the hare and what it hangs from: ash wood, and stretched to fit."""
    image = blank(16, 3)
    rect(image, 0, 0, 16, 1, rgb("d9ab74"))
    rect(image, 0, 1, 16, 1, rgb("a06f47"))
    rect(image, 0, 2, 16, 1, rgb("3a2430"))
    return image


def claw():
    """The hook at the end of it, the way it is held up."""
    image = blank(12, 14)
    brass, shine, deep = rgb("e8c39a"), rgb("fff0cd"), rgb("9b6a45")
    rect(image, 5, 7, 3, 6, deep)
    rect(image, 5, 7, 1, 6, brass)
    for x, y in ((6, 6), (7, 5), (8, 4), (8, 3), (7, 2), (6, 1), (5, 1), (4, 1), (3, 2), (2, 3), (2, 4), (2, 5)):
        rect(image, x, y, 2, 2, brass)
        rect(image, x, y, 1, 1, shine)
    return outline(image, NIGHT)


WOOD = {"d": "2f2136", "m": "543c48", "l": "7d5a58", "h": "a67c6c"}
ROPE = ("4a4258", "85768a")


def plank(image, x, y, turn, long, thick=4, cold=0.5, rng=None):
    """One board of it, by its middle."""
    c, s = math.cos(turn), math.sin(turn)
    h, w = image.shape[:2]
    for u in range(-long // 2, long // 2):
        for v in range(thick):
            a, b = round(x + u * c + v * s), round(y - u * s + v * c)
            if not (0 <= a < w and 0 <= b < h):
                continue
            tone = "h" if v == 0 else "d" if v == thick - 1 or u in (-long // 2, long // 2 - 1) else "l" if v == 1 and (u * 7) % 5 else "m"
            image[b, a] = (*rgb("cfe0ff" if v == 0 and rng is not None and rng.random() < cold else WOOD[tone])[:3], 255)


def rope(image, points, up=0):
    for k, (x, y) in enumerate(points):
        for d in range(2):
            a, b = round(x), round(y) - up + d
            if 0 <= a < image.shape[1] and 0 <= b < image.shape[0]:
                image[b, a] = (*rgb(ROPE[0] if d or (k // 3) % 2 else ROPE[1])[:3], 255)


def strung(x0, y0, x1, y1, sag):
    """A piece of it, tied where it could be; and where its picture goes."""
    rng = np.random.default_rng(int(x0 * 7 + y0 * 13 + x1 * 17 + y1))
    edge = 14
    low, left = min(y0, y1) - sag * 0.3, min(x0, x1)
    w, h = round(abs(x1 - x0) * 16) + edge * 2, round((max(y0, y1) - low + sag) * 16) + edge * 2
    image = blank(w, h)
    top = max(y0, y1)
    steps = max(8, round(math.dist((x0, y0), (x1, y1)) * 16))
    points = []
    for k in range(steps + 1):
        t = k / steps
        points.append((edge + (x0 + (x1 - x0) * t - left) * 16, edge + (top - (y0 + (y1 - y0) * t) + sag * 4 * t * (1 - t)) * 16))
    rope(image, points)
    rope(image, points[5:-5], 11)
    for k in range(9, steps - 4, 11):
        if rng.random() < 0.24:  # some of it is missing, and some of it only holds on by one end
            continue
        (ax, ay), (bx, by) = points[k - 4], points[min(steps, k + 4)]
        turn = math.atan2(ay - by, bx - ax)
        loose = rng.random() < 0.16
        x, y = points[k]
        plank(image, x, y + (4 if loose else 0), turn + (1.2 if loose else (rng.random() - 0.5) * 0.12), 9, 4, 0.45, rng)
        if k % 33 == 9:
            rope(image, [(x, y - j) for j in range(11)])
    for x, y in (points[0], points[-1]):  # and the knots it is held by
        rect(image, round(x) - 3, round(y) - 3, 6, 6, rgb(ROPE[1]))
        rect(image, round(x) - 2, round(y) - 1, 4, 1, rgb(ROPE[0]))
    return outline(image, NIGHT), (left - edge / 16 + w / 32, top + edge / 16 - h / 32)


def loose_end(tall):
    """A rope with two of its boards still on it, and a knot at the end like a fist."""
    image = blank(20, tall * 16)
    rng = np.random.default_rng(tall)
    rope(image, [(10 + math.sin(y / 9) * 1.2, y) for y in range(tall * 16 - 6)])
    for y in (tall * 16 - 34, tall * 16 - 20):
        plank(image, 10, y, (rng.random() - 0.5) * 0.5, 16, 4, 0.4, rng)
    rect(image, 7, tall * 16 - 10, 6, 7, rgb(ROPE[1]))
    for y in (tall * 16 - 9, tall * 16 - 6):
        rect(image, 7, y, 6, 1, rgb(ROPE[0]))
    return outline(image, NIGHT)


# --- The bridge itself ----------------------------------------------------

COLD = ("2b4d8f", "5f9be0", "c9ecff")


def board(whole):
    """One of its boards, walked on along the middle of the picture, and the rope that is its rail."""
    image = blank(28, 32)
    if whole:
        rect(image, 2, 16, 24, 5, rgb(WOOD["m"]))
        rect(image, 1, 15, 26, 2, rgb("dfeaff"))
        rect(image, 2, 17, 24, 1, rgb(WOOD["h"]))
        rect(image, 2, 20, 24, 1, rgb(WOOD["d"]))
        for x, y in ((8, 18), (15, 19), (20, 18)):
            rect(image, x, y, 4, 1, rgb(WOOD["d"]))
        for x in (5, 22):
            rect(image, x, 17, 1, 1, rgb("e3d4c4"))
        rect(image, 3, 6, 2, 10, rgb(WOOD["l"]))
        rect(image, 3, 6, 1, 10, rgb(WOOD["h"]))
    for x in range(28):
        for y in ((21,) if whole else (17,)):
            rect(image, x, y, 1, 2, rgb(ROPE[(x // 3) % 2]))
        rect(image, x, 6 + round(1.6 * math.sin(x / 27 * math.pi)), 1, 1, rgb(ROPE[(x // 3) % 2]))
    return outline(image, NIGHT)


def fingers(open_):
    """The end of it: a fist of rope, or as much of a hand as a bridge can make."""
    image = blank(56, 56)
    rng = np.random.default_rng(4 + open_)
    for k in range(5):  # what it is made of comes in from the left
        rope(image, [(x, 28 + (k - 2) * 2.6 + math.sin(x / 5 + k) * 1.2) for x in range(0, 26)])
    spread = (-1.15, -0.5, 0.05, 0.62, 1.3) if open_ else (-1.9, -0.9, 0.0, 0.9, 1.9)
    long = 24 if open_ else 12
    for k, turn in enumerate(spread):
        points, x, y, way = [], 25.0, 28 + (k - 2) * 2.2, turn
        for step in range(long - abs(k - 2) * (3 if open_ else 1)):
            points.append((x, y))
            way += (-0.05 if open_ else -0.24) * (1 if turn > 0 else -1 if turn < 0 else 0)
            x, y = x + math.cos(way), y + math.sin(way)
        for up in (-1, 1):
            rope(image, points, up)
        plank(image, x, y - 2, -way + (rng.random() - 0.5), 9 if open_ else 7, 3)
    ellipse(image, 25, 28, 7, 7, rgb(ROPE[0]))
    ellipse(image, 25, 28, 5, 5, rgb(COLD[0]))
    ellipse(image, 26, 27, 3, 3, rgb(COLD[1]))
    rect(image, 26, 26, 2, 2, rgb(COLD[2]))
    return outline(image, NIGHT)


def knot():
    """What it holds on by: the one thing about it that is colder than the rest."""
    image = blank(32, 32)
    ellipse(image, 16, 16, 12, 10, rgb(ROPE[0]))
    for k in range(5):
        rope(image, [(16 + math.cos(a / 14 + k * 1.25) * (11 - k), 16 + math.sin(a / 14 * 1.4 + k) * (8 - k * 0.7)) for a in range(48)])
    ellipse(image, 16, 16, 6, 5, rgb(COLD[0]))
    ellipse(image, 16, 15, 4, 4, rgb(COLD[1]))
    ellipse(image, 17, 14, 2, 2, rgb(COLD[2]))
    return outline(image, NIGHT)


def knot_ropes():
    image = blank(160, 288)
    rope(image, [(80 + math.sin(y / 23) * 1.4, y) for y in range(0, 134)])
    for way in (-1, 1):
        rope(image, [(80 + way * (y / 134) ** 1.4 * 66, 152 + y) for y in range(0, 134)])
    return outline(image, NIGHT)


def grab():
    """What fell off it, all the way down into the dark."""
    image = blank(48, 256)
    hand = np.rot90(fingers(True))[:40, 4:52]
    paste(image, hand, 0, 0)
    rng = np.random.default_rng(9)
    for k in range(3):
        rope(image, [(24 + math.sin(y / 11 + k * 2) * 4, y) for y in range(36, 256)])
    for y in range(52, 250, 21):
        plank(image, 24 + (rng.random() - 0.5) * 6, y, (rng.random() - 0.5) * 1.3, 16 + int(rng.random() * 8), 4, 0.3, rng)
    return outline(image, NIGHT)


def laid(wide):
    """So much of it, from post to post, where it always should have been."""
    image = blank(wide * 16, 40)
    rng = np.random.default_rng(wide)
    for x in range(0, wide * 16, 9):
        plank(image, x + 4, 20 + round(rng.random()), 0, 9, 5, 0.8, rng)
    last = wide * 16 - 1
    for y, sag in ((25, 0), (6, 3)):
        rope(image, [(x, y + sag * math.sin(x / last * math.pi * max(1, wide // 6)) ** 2) for x in range(last + 1)])
    for x in range(2, wide * 16, 36):
        rect(image, x, 5, 3, 16, rgb(WOOD["l"]))
        rect(image, x, 5, 1, 16, rgb(WOOD["h"]))
    return outline(image, NIGHT)


def dark():
    """What there is to be seen of a long way down: less and less."""
    image = blank(16, 64)
    for y in range(64):
        image[y] = (10, 11, 30, int(255 * min(1, (y / 46) ** 1.6)))
    return image


def pictures(levels):
    out = {"deep-dark": dark(), "bridge-knot": knot(), "bridge-knot-ropes": knot_ropes(), "bridge-grab": grab(), **{f"laid-{w}": laid(w) for level in levels for _, _, w in level.mended}, "hook-pole": pole(), "hook-claw": claw()}
    for tall in {long for level in levels for _, _, long in level.swings}:
        out[f"lamp-chain-{tall}"] = chain(tall)
    for level in levels:
        for i, piece in enumerate(level.lines):
            out[f"line-{level.number}-{i}"] = line(*piece)[0]
        for i, piece in enumerate(level.strung):
            out[f"strung-{level.number}-{i}"] = strung(*piece)[0]
        out.update({f"loose-end-{tall}": loose_end(tall) for _, _, tall in level.reaches})
    side = lambda *frames: np.concatenate(frames, axis=1)  # noqa: E731
    return out, {"bridge-board": (side(board(True), board(False)), ["board", "rope"]), "bridge-hand": (side(fingers(False), fingers(True)), ["fist", "open"]),
                 "swing-lamp": (np.concatenate([swing_lamp(False), swing_lamp(True)], axis=1), ["dead", "lit"])}


def bridge(level, road):
    """All that is left of it, across the widest part; and where the road is, for when it goes home."""
    out = []
    for i, (x, y, wide) in enumerate(level.mended):
        out.append(thing(f"laid-{i}", {**sprite(f"laid-{wide}.png", wide, 40 * PX, 1), "sindri.physics2d.collider": {"pieces": [box(0, -LEDGE_THICK / 2, wide - 0.02, LEDGE_THICK, LEDGE_BIT)]}, **one_way(), "sindri.tags": {"tags": ["ledge"]},
                                       **flecks("speck-puff", max=50, speed=3, lifetime=0.7, direction=90, spread=120, shape="box", shape_size=[wide, 0.2], gravity=[0, -8], size=0.26, colors=DUST), **script("bridge", "LaidBridge", number=i)}, x + wide / 2, y))
    if not level.bridge:
        return out
    left, right, y = level.bridge
    cold, middle = (0.5, 0.78, 1.0), (left + right) / 2
    cloth = dict(color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]})
    splinters = flecks("speck-puff", max=60, speed=6, lifetime=0.8, shape_size=[0.6, 0.6], gravity=[0, -16], size=0.26, size_end=0.14, colors=[[0.62, 0.45, 0.42, 1], [0.35, 0.25, 0.3, 0]])
    home = next(piece for piece in road.mended if piece[2] == max(p[2] for p in road.mended))
    out.append(thing("bridge", script("bridge", "Bridge", left=left, right=right, floor_y=y, road=road.number, road_x=home[0] + home[2] / 2, road_y=home[1] + 0.43), middle, y))
    for i in range(23):
        out.append(thing(f"board-{i}", {**sprite("bridge-board.png#board", 28 * PX, 32 * PX, 2, **cloth), **clips("board", board=(["board"], 1), rope=(["rope"], 1)), **splinters, **script("bridge", "BridgeBoard", number=i)}, middle, y))
    out += [thing("bridge-hand", {**sprite("bridge-hand.png#fist", 3.5, 3.5, 7, ox=0.4), **clips("fist", fist=(["fist"], 1), open=(["open"], 1)), **light(cold, 0.3, 6), **splinters, **script("bridge", "BridgeHand")}, right, y),
            thing("bridge-knot", {**sprite("bridge-knot.png", 2.6, 2.6, 8, unlit=True, tint=[1, 1, 1, 0]), **light(cold, 0, 5.5), **flecks(glow=True, max=90, speed=6, lifetime=0.9, gravity=[0, -3], size=0.26), **script("bridge", "BridgeKnot")}, left, y),
            thing("bridge-knot-ropes", sprite("bridge-knot-ropes.png", 10, 18, -4, tint=[1, 1, 1, 0]), left, y),
            thing("bridge-grab", {**sprite("bridge-grab.png", 3, 16, 5, oy=-8), **light(cold, 0, 5), **flecks("speck-shard", max=40, speed=4, lifetime=0.5, gravity=[0, -9], size=0.24, colors=FROST), **script("bridge", "BridgeGrab")}, middle, -400),
            words("foe-name", "WHAT THEY CUT LOOSE", 0.09, 0, 0.46, PALE, off=True)]
    return out


def pieces(level):
    """What it has hung about the place."""
    out = []
    for i, piece in enumerate(level.lines):
        image, at = line(*piece)
        out.append(thing(f"line-{i}", sprite(f"line-{level.number}-{i}.png", image.shape[1] * PX, image.shape[0] * PX, -5), *at))
    for i, piece in enumerate(level.strung):
        image, at = strung(*piece)
        out.append(thing(f"strung-{i}", sprite(f"strung-{level.number}-{i}.png", image.shape[1] * PX, image.shape[0] * PX, -5), *at))
    for i, (x, y, tall) in enumerate(level.reaches):
        out.append(thing(f"reaches-{i}", {**sprite(f"loose-end-{tall}.png", 20 * PX, tall, -2, oy=-tall / 2), **script("bridge", "Reaches", long=tall, phase=i * 0.37)}, x, y))
    return out


def swings(level):
    out = []
    w, h = LAMP
    for i, (x, y, long) in enumerate(level.swings):
        name = f"swing-{i}"
        out.append(thing(name, {**sprite("swing-lamp.png#dead", w * PX, h * PX, -1, oy=(h / 2 - 4) * PX, color_transform={"multiply": [1, 1, 1, 1], "offset": [0, 0, 0, 0]}), **clips("dead", dead=(["dead"], 1), lit=(["lit"], 1)), **light(WARM, 0, 6.4, 1.0, 1.6),
                                **script("hook", "SwingLamp", key=f"swing_{level.number}_{i}", long=long + h * PX), **flecks(glow=True, speed=2.6, offset=[0, 1], lifetime=0.8, gravity=[0, -3], size=0.24)}, x, y))
        out.append(thing(f"{name}-chain", sprite(f"lamp-chain-{long}.png", 0.5, long, -3), 0, (h - 5) * PX + long / 2, parent=name))
    return out
