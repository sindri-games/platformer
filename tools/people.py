"""The people in the hand, under the mountain: twenty-one of them, each with a place in it. `palm.decay` has how it goes.

Each is there three times: standing about as nobody, holding on in the hand, and as who it was. The last two are
painted, in `art/hand/`. Whoever is not painted yet is one of those who are about in the rest of the game.

    python3 tools/people.py hand.png    # the hand, put together from them, open and nearly shut, and each by itself
"""

import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import hand
from pixels import blank, outline, rgb
from props import shades

PLACES = (*(f"wrist-{k}" for k in (1, 2, 3)), *(f"palm-{k}" for k in range(1, 9)),
          *(f"{finger}-{part}" for finger in ("index", "middle", "ring", "little", "thumb") for part in ("low", "tip")))
SIZE = 58, 68
# Who is there as long as nobody is painted.
STAND_IN = ("look-up", "teacher", "ringer-stand", "shush", "baker", "walk-stick", "bucket", "lamplighter", "child-stand", "walk-bundle")
PALE = ((0, "42597f"), (70, "8ea4c4"), (125, "b4c5dc"), (165, "d8e3f0"), (205, "f3f7fc"))
WARMED = ((0, "2a1a22"), (60, "6b3a35"), (115, "a85f3f"), (160, "d8965a"), (205, "ffd9a0"))


def toned(image, tones, bright=None):
    there = image[..., 3] > 90
    bright = image[..., :3].max(axis=2) if bright is None else bright
    out = np.zeros_like(image)
    for least, tone in tones:
        out[there & (bright >= least)] = (*rgb(tone), 255)
    return out


def framed(image, line):
    """In a frame of its own, with a line round it."""
    out = blank(*SIZE)
    out[1 : 1 + image.shape[0], 1 : 1 + image.shape[1]] = image
    outline(out, rgb(line))
    return out


def around(values, most):
    """The most, or the least, there is right beside each."""
    near = np.pad(values, 1, mode="edge")
    h, w = values.shape
    return most.reduce([near[1 + a : 1 + a + h, 1 + b : 1 + b + w] for a in (-1, 0, 1) for b in (-1, 0, 1)])


def faceless(image):
    """The same one, whom nobody knows: pale, and without the small dark things a face is made of."""
    bright = np.where(image[..., 3] > 90, image[..., :3].max(axis=2), 0)
    return toned(image, PALE, around(around(bright, np.maximum), np.minimum))


def painted():
    """Those there are: by place, how they hold on and who they were."""
    there, out = {name: one.image for name, one in hand.load(hand.ART / "hand").items()}, {}
    wrong = []
    for name, image in there.items():
        place, _, what = name.rpartition("-")
        if place not in PLACES or what not in ("held", "known"):
            wrong.append(f"art/hand/{name}.png: there is no such place. It is one of {', '.join(PLACES)}, and then -held or -known")
        elif image.shape[:2] != SIZE[::-1]:
            wrong.append(f"art/hand/{name}.png: is {image.shape[1]}x{image.shape[0]}, and has to be {SIZE[0]}x{SIZE[1]}")
        elif f"{place}-{'known' if what == 'held' else 'held'}" not in there:
            wrong.append(f"art/hand/{name}.png: both are needed, {place}-held and {place}-known, or it lets go of somebody else")
        else:
            out.setdefault(place, {})[what] = image
    if wrong:
        raise hand.Misfit("\n".join(wrong))
    return out


def everybody():
    """All of them, by place: standing, holding on, and known."""
    pale = {**{f"shade-{name}": image for name, image in shades().items()}, **{name: one.image for name, one in hand.pictures().items()}}
    warm = hand.awake(STAND_IN)[0]
    ours, out = painted(), {}
    for i, place in enumerate(PLACES):
        if place in ours:
            out[place] = faceless(ours[place]["known"]), ours[place]["held"], ours[place]["known"]
            continue
        kind = STAND_IN[i % 10]
        nobody = framed(toned(pale[f"shade-{kind}"], PALE), "3b5378")
        if i % 2:
            nobody = nobody[:, ::-1]
        out[place] = nobody, nobody, framed(toned(warm[f"awake-{kind}"], WARMED), "1c1220")
    return out


def sheet():
    all_ = everybody()
    return np.vstack([np.hstack([all_[place][k] for place in PLACES]) for k in range(3)]), [f"{what}-{i}" for what in ("nobody", "held", "known") for i in range(21)]


# --- To look at -----------------------------------------------------------


def where(i, shut):
    """Where it is in the hand, in tiles from the wrist, how it is turned, and how short it is: as `put` in `palm.decay` has it."""
    if i < 3:
        return (i - 1) * 1.45, 0, 0, 1
    if i < 11:
        return (i - 4.5 - (i > 6) * 4) * 1.35, 1.45 + (i > 6) * 1.5, 0, 1
    finger, tip = divmod(i - 11, 2)
    u, v, leans, long = {0: (-2.05, 4.5, 0.27, 2.05), 1: (-0.69, 4.75, 0.09, 2.2), 2: (0.67, 4.75, -0.09, 2.2), 3: (2.03, 4.5, -0.27, 2.05), 4: (-2.5, 1.5, 0.62, 1.95)}[finger]
    q = math.cos(shut * 1.5)
    along = long * q if tip else 0
    return u - math.sin(leans) * along, v + math.cos(leans) * along, leans, math.cos(shut * 3) if tip else q


def paste_on(out, field, at):
    whole = Image.new("RGBA", out.size)
    whole.paste(field, at)
    out.alpha_composite(whole)


def together(all_, shut):
    """The hand itself, three times as large as it is drawn."""
    out = Image.new("RGBA", (640, 760), (150, 163, 190, 255))
    for i, place in enumerate(PLACES):
        u, v, turned, q = where(i, shut)
        one = Image.fromarray(all_[place][1]).resize((174, max(1, round(204 * q))), 0)
        field = Image.new("RGBA", (600, 600))
        field.paste(one, (213, 303 - one.height))
        field = field.rotate(math.degrees(turned), center=(300, 300))
        k = 48 * 1.1 / 0.86
        paste_on(out, field, (round(360 + u * k) - 300, round(730 - v * k) - 300))
    return out


def look(path):
    all_ = everybody()
    out = Image.new("RGBA", (1920, 760 + 3 * 146), (40, 48, 74, 255))
    out.paste(together(all_, 0.05), (0, 0))
    out.paste(together(all_, 0.4), (640, 0))
    # Which place is where.
    out.paste(together(all_, 0.05).convert("L").point(lambda v: v // 2 - 40).convert("RGBA"), (1280, 0))
    say = ImageDraw.Draw(out)
    large = ImageFont.load_default(17)
    k = 48 * 1.1 / 0.86
    for i, place in enumerate(PLACES):
        u, v, turned, _ = where(i, 0.05)
        u, v = u - math.sin(turned) * 1.1, v + math.cos(turned) * 1.1
        say.text((1280 + 360 + u * k, 730 - v * k), place.replace("-", "\n"), fill=(255, 214, 120, 255), anchor="mm", align="center", font=large, stroke_width=2, stroke_fill=(20, 24, 40, 255))
        for row in range(3):
            one = Image.fromarray(all_[place][row])
            out.alpha_composite(one.resize((87, 102), 0), (6 + i * 91, 770 + row * 146))
        say.text((50 + i * 91, 876), place, fill=(255, 214, 120, 255), anchor="mt")
    out.save(path)


if __name__ == "__main__":
    look(sys.argv[1])
