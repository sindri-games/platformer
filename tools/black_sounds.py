#!/usr/bin/env python3
"""Those nobody remembers, and whoever they have got into: what is heard of each.

    python3 tools/black_sounds.py           # all of it; needs ffmpeg
    python3 tools/black_sounds.py shriek    # just these

It is always the same four things laid over each other, and all of them recorded: goo, joints, a throat, and what it is
standing on. How that is done is in `recorded_sounds.py`. What tells of something is as long as there is to get away
from it, and that is in the scripts: change the one and change the other.
"""

import json
import sys

import numpy as np

from recorded_sounds import FROM, OUT, RATE, cut, hare, leveled, mix, save

# Porridge on the boil, and a sink that is not well.
POTS = ((415893, 1.0), (415893, 6.5), (411761, 2.3), (415893, 11.5), (50755, 12.2))
SLAPS = ((361030, 0.0, 0.27), (335760, 0.66, 0.2), (411034, 0.0, 0.24), (148972, 0.18, 0.26), (402402, 0.02, 0.24), (335760, 1.43, 0.16))
# Bones, knuckles and carrots.
JOINTS = ((249811, 3.6, 0.17), (379343, 0.08, 0.17), (269117, 2.27, 0.12), (249811, 3.93, 0.14), (379343, 1.2, 0.12), (249811, 0.8, 0.12), (395423, 0.08, 0.2), (379343, 4.42, 0.1))


def goo(seconds, gain=1.0, at=0.0, pot=0, steps=-3.0, grows=False):
    """It is under all of it, and never over it."""
    number, start = POTS[pot]
    return cut(number, start, seconds, gain, steps, 90, at=at, rise=seconds * 0.9 if grows else 0.01, fall=0.02 if grows else seconds * 0.7)


def slap(which, gain=1.0, steps=-2.0, at=0.0):
    return cut(*SLAPS[which], gain, steps, 70, at=at)


def joint(which, gain=1.0, steps=-3.0, at=0.0):
    return cut(*JOINTS[which % len(JOINTS)], gain, steps, 90, at=at)


def joints(seed, many, over, steps=-3.0, gain=0.7, at=0.0, grows=0.0):
    """As many of them, here and there. With GROWS the last ones are the loud ones."""
    pick = np.random.default_rng(seed)
    when = np.sort(pick.uniform(0, over, many))
    return [joint(int(pick.integers(len(JOINTS))), gain * (1 - grows + grows * t / over) * pick.uniform(0.5, 1), steps + pick.uniform(-3, 3), at + t) for t in when]


def weight(gain=1.0, steps=-4.0, at=0.0, seconds=0.45):
    return cut(346692, 0.46, seconds, gain, steps, at=at)


def skin(seconds, gain=1.0, steps=-4.0, at=0.0, start=0.2, grows=False):
    """What it has for one, over an edge."""
    return cut(172892, start, seconds, gain, steps, 120, at=at, rise=seconds * (0.9 if grows else 0.3), fall=0.02 if grows else seconds * 0.4)


def breath(seconds, gain=1.0, steps=-2.0, at=0.0, start=0.3, grows=False, high=None):
    return cut(426229, start, seconds, gain, steps, 120, high, at=at, rise=seconds * (0.9 if grows else 0.15), fall=0.02 if grows else seconds * 0.5)


def drone(seconds, gain=1.0, steps=-4.0, at=0.0, start=2.0, grows=False):
    """Somebody who can sing two notes at once, and is a good way down."""
    return cut(220058, start, seconds, gain, steps, 50, at=at, rise=seconds * (0.9 if grows else 0.25), fall=0.02 if grows else seconds * 0.4)


def near(seconds, *parts, room=0.12, drive=0.4):
    """Close by, and over when it is over: SECONDS, and what the room has of it."""
    out = mix(*parts, room=room, drive=drive)[: int((seconds + 0.12) * RATE)]
    last = min(len(out), int(0.12 * RATE))
    out[-last:] *= np.linspace(1, 0, last)
    return out


def the_one_in_the_dog():
    """It was the first of them to be heard, and it is the measure for the others."""

    def hand(i):
        # One of them put down, with somebody's weight behind it.
        nails = [cut(406270 if k % 2 else 406274, 0, 0.05, 0.25 + 0.05 * k, 6 + (k * 3 + i) % 5, 400, at=0.012 + k * 0.016) for k in range(5)]
        return near(0.6, slap((0, 1, 5)[i], 1, -3 - i), weight(0.9, -3 - i), *nails, goo(0.35, 0.4, 0.03, i), room=0.25)

    def claws(i, under=False):
        # Three or four of its hands, on wood. No two times are alike.
        pick, parts, at = np.random.default_rng(70 + i), [], 0.0
        for _ in range(3 + i % 2):
            parts.append(cut(395282, (1.18, 0.85, 1.56)[int(pick.integers(3))], 0.09, pick.uniform(0.4, 0.8), pick.uniform(-4, 2), at=at))
            for k in range(int(pick.integers(2, 5))):
                parts.append(cut(406270 if k % 2 else 406274, 0, 0.05, pick.uniform(0.3, 0.9), pick.uniform(4, 10), 400, at=at + k * pick.uniform(0.008, 0.016)))
            at += pick.uniform(0.035, 0.07)
        whole = mix(*parts, cut(346692, 0.47, 0.15, 0.3, 0))[: int(0.34 * RATE)]
        whole[-600:] *= np.linspace(1, 0, 600)
        return dulled(whole, 620) if under else whole

    def jaw():
        # And then it goes further than a jaw does.
        cracks = [joint(k, gain, steps, at) for k, (at, gain, steps) in enumerate(((0.18, 0.35, -2), (0.33, 0.5, -4), (0.53, 1.2, -8), (0.57, 1, -5), (0.64, 1, -6), (0.78, 0.5, -3), (0.9, 0.3, -2)))]
        return near(1.4, cut(273466, 0.3, 0.55, 0.45, -5, rise=0.45, fall=0.03), *cracks, weight(0.8, -5, 0.53), goo(0.7, 0.5, 0.55, 0), room=0.25)

    def strands():
        # What it still hung by.
        parts = []
        for k, (at, steps) in enumerate(((0, -5), (0.13, -2), (0.2, -7), (0.34, 0))):
            parts += [cut(428569, 1.34, 0.2, 0.5, steps, 150, at=at), joint(6, 0.7, steps, at), slap(k % 5, 0.4, steps + 2, at + 0.04)]
        return near(0.9, *parts, goo(0.5, 0.3, 0.1, 1), room=0.25)

    def shriek():
        # Everybody it ever was, and none of them together. Under it there is something very large.
        return near(2.4, cut(222584, 0.1, 2.1, 0.8, -5, 200, rise=0.03, fall=1.2), cut(233152, 0.36, 2.0, 0.8, -3, 150, at=0.02, rise=0.02, fall=1), cut(104029, 0.14, 2.0, 0.8, -4, 150, at=0.04, rise=0.03, fall=0.9), cut(275295, 0.4, 2.3, 0.6, -3, fall=1.2), goo(1.6, 0.25, 0.2, 2), room=0.45, drive=0.9)

    def shriek_short():
        return near(1.1, cut(233155, 0.4, 0.95, 0.9, 0, 150, rise=0.02, fall=0.5), cut(222584, 1.6, 0.9, 0.6, -3, 200, rise=0.02, fall=0.5), cut(104032, 0.23, 0.9, 0.7, -2, 150, at=0.02, fall=0.5), goo(0.7, 0.3, 0.1, 2), room=0.4, drive=0.9)

    def falling():
        # And away.
        return near(2.9, cut(395736, 0.69, 2.3, 0.9, -4, 150, rise=0.03, fall=2.0), cut(233152, 0.36, 2.3, 0.6, -6, 150, at=0.05, fall=2.0), cut(275295, 0.4, 2.6, 0.5, -4, fall=2.0), room=0.9, drive=0.5)

    def bursts():
        # Up through it, both of them.
        return near(1.15, cut(386224, 0, 0.4, 1, -4), cut(349265, 0.36, 0.35, 0.8, -3, at=0.02), cut(430977, 0, 1, 0.8, 0, fall=0.8), slap(0, 0.9, -5, 0.02), breath(0.5, 0.5, 2, 0.02), *joints(57, 5, 0.3, -4, 0.5, 0.05), goo(0.8, 0.5, 0.05, 1), room=0.3, drive=0.6)

    def looms():
        # All of them find somewhere to stand, and it goes up, and up.
        hands = [(0.3 + k * 0.06 + at, x * 0.5) for k in range(7) for at, x in (slap(k % 6, 1, -4), weight(0.8, -4, seconds=0.25))]
        return near(1.85, drone(1.5, 1, -6), cut(275295, 0.4, 1.6, 0.6, -7, rise=0.4, fall=0.5), *hands, *joints(58, 14, 0.9, -5, 0.8, 0.35), skin(1.2, 0.3, -6), room=0.3, drive=0.8)

    def slams():
        # Everything there is of it, at once.
        return near(1.65, cut(430977, 0, 1.6, 1, -3, fall=1.3), weight(1, -7), cut(164587, 0, 0.5, 0.9, -4), cut(349265, 0.36, 0.5, 0.7, -5, at=0.03), slap(0, 1, -6, 0.01), *joints(59, 7, 0.3, -5, 0.6, 0.02), goo(1.1, 0.5, 0.08, 0), room=0.35, drive=0.9)

    def gives_way():
        # It held a hare. First it says so; then a splinter at a time; and then all five.
        pick = np.random.default_rng(61)
        breaks = ((386224, 0, 0.3), (144890, 1.01, 0.2), (386223, 0, 0.35), (164472, 0.16, 0.15), (82802, 0.04, 0.3))
        splinters = [cut(*breaks[int(pick.integers(5))], pick.uniform(0.15, 0.5), pick.uniform(-3, 5), 200, at=0.3 + 1.5 * pick.uniform(0, 1) ** 2) for _ in range(20)]
        booms = [cut(*(164587, 0, 0.45) if k % 2 else (349265, 0.36, 0.4), gain, steps, at=0.28 + at) for k, (at, gain, steps) in enumerate(((0, 1, -5), (0.07, 0.8, -3), (0.15, 0.9, -5), (0.24, 0.7, -1), (0.41, 0.6, -4), (0.62, 0.4, -2), (0.9, 0.3, -3)))]
        return near(2.45, cut(273466, 0.3, 0.3, 0.7, 0, rise=0.1, fall=0.02), *splinters, *booms, cut(430977, 0, 1.6, 0.9, -2, at=0.28, fall=1.2), room=0.35, drive=0.9)

    def lands():
        # A good while after. It is a long way down, and the hills have it for longer.
        dry = mix(cut(430977, 0, 1.8, 1, -5, high=700, fall=1.4), weight(0.9, -8), slap(0, 0.4, -7, 0.01), cut(349265, 0.36, 0.5, 0.5, -7, high=900, at=0.05))
        return near(3.1, (0, dry), *[(after, dulled(dry, 420) * gain) for after, gain in ((0.34, 0.45), (0.71, 0.28), (1.2, 0.16))], room=0.5, drive=0.3)

    out = {
        # It tries to get it up. It is a big dog, and there is something in the way.
        "gag-0": lambda: near(1.1, cut(370710, 0.75, 0.75, 1, -5, 70, rise=0.03), goo(0.6, 0.4, 0.3, 0), weight(0.4, -4, 0.4), room=0.25),
        "gag-1": lambda: near(1.35, cut(370710, 6.16, 0.5, 0.8, -6, 70, rise=0.03), cut(370710, 4.1, 0.6, 1, -5, 70, at=0.42, rise=0.03), goo(0.7, 0.4, 0.5, 2), weight(0.4, -5, 0.6), room=0.25),
        "jaw": jaw,
        # As long as the dog is, and then some. It is wet all the way.
        "slithers": lambda: near(1.4, skin(1.2, 1, -3), cut(167454, 1.2, 1.2, 0.7, -5, 100, rise=0.3, fall=0.5), *joints(51, 6, 1.0, -3, 0.4, 0.1), goo(1.2, 0.5, 0, 3), room=0.2),
        # A head, through where a head does not go; and then it is through.
        "squeezes": lambda: near(1.9, skin(1.15, 0.7, -7, grows=True), drone(1.15, 0.8, -5, grows=True), goo(1.15, 0.6, 0, 2, grows=True), slap(3, 1, -5, 1.13), cut(418853, 0.97, 0.3, 1, -5, at=1.12), slap(0, 0.8, -4, 1.16), goo(0.6, 0.6, 1.18, 0), room=0.25, drive=0.6),
        "strands": strands,
        # It has no face. It opens one.
        "splits": lambda: near(1.15, cut(397449, 0.29, 0.62, 1, -5, 100, rise=0.3, fall=0.05), *joints(54, 9, 0.6, -4, 0.8, 0, 0.8), breath(0.7, 0.6, 0, 0.2), goo(0.6, 0.4, 0.3, 1), room=0.25),
        "shriek": shriek,
        "shriek-short": shriek_short,
        "falling": falling,
        # It lets itself through between the boards.
        "pours": lambda: near(1.3, cut(222879, 10.4, 1.0, 1, -3, 70, rise=0.03, fall=0.5), skin(0.8, 0.4, -5), goo(1.1, 0.6, 0.05, 0), room=0.2),
        # There, where it is going black. It is exactly as long as there is to get away.
        "seethes": lambda: near(0.56, goo(0.62, 1, 0, 1, -1, grows=True), drone(0.62, 0.7, -2, grows=True), skin(0.62, 0.4, -3, grows=True), room=0.05),
        "bursts": bursts,
        "looms": looms,
        "slams": slams,
        "gives-way": gives_way,
        "lands": lands,
        # At the back of the neck.
        "rattles": lambda: near(0.8, cut(377337, 6.3, 0.85, 1, -3, 100, rise=0.15, fall=0.3), *joints(63, 5, 0.6, 0, 0.25, 0.1)),
        # Of whoever is being run after. It is heard from the inside.
        "beats": lambda: near(0.4, cut(345440, 0.01, 0.3, 1, -4, high=400), cut(345440, 0.01, 0.3, 0.7, -6, high=400, at=0.16), room=0.05, drive=0.2),
    }
    out.update({f"hand-{i}": lambda i=i: hand(i) for i in range(3)})
    out.update({f"claws-{i}": lambda i=i: claws(i) for i in range(4)})
    out.update({f"under-{i}": lambda i=i: claws(i + 20, True) for i in range(3)})
    return out


def dulled(x, high):
    """The same, from behind something."""
    spectrum, hz = np.fft.rfft(x, len(x) + RATE // 5), np.fft.rfftfreq(len(x) + RATE // 5, 1 / RATE)
    return np.fft.irfft(spectrum / np.sqrt(1 + (hz / high) ** 6), len(x) + RATE // 5)[: len(x)]


def the_others():
    """They are smaller, and they are close by. Each has one sound nobody else has."""

    def turning():
        # Its head comes round, and goes on coming round. It is 0.5 s before it lets go.
        turns = ((0, 0.5, -1), (0.07, 0.4, 1), (0.15, 0.7, -3), (0.21, 0.5, 0), (0.3, 0.9, -4), (0.34, 0.6, -2), (0.44, 1.2, -7))
        return near(0.55, *[joint(k, gain, steps, at) for k, (at, gain, steps) in enumerate(turns)], breath(0.5, 0.35, 2, grows=True))

    def smothers():
        # From inside it. Somebody else is in here, with their mouth to one's ear.
        return near(1.3, breath(0.55, 1, -2, start=0.4, high=1900), breath(0.6, 0.9, -1, 0.68, 2.6, high=1900), cut(234044, 2.8, 0.6, 0.4, -3, 100, 1600, at=0.1), cut(234044, 0.7, 0.5, 0.35, -5, 100, 1400, at=0.75), goo(1.2, 0.25, 0, 3), room=0.05, drive=0.2)

    def calls():
        # A good many of them, and a mouth is all they have. They do not know any words. It is 1.3 s.
        those = ((0.3, -9, 0), (1.6, -7, 0.05), (2.9, -12, 0.02), (4.1, -4, 0.1), (5.2, -5, 0.14), (6.3, -14, 0))
        return near(1.35, *[cut(223848, start, 1.35 - at, 0.6, steps, 90, at=at, rise=0.55, fall=0.06) for start, steps, at in those], cut(324895, 0.83, 1.2, 0.3, -5, at=0.1, rise=0.9, fall=0.05), goo(1.3, 0.2, 0, 2), room=0.35, drive=0.3)

    out = {
        # There is somebody there again, and the rest of it has nothing to hold on to.
        "drains": lambda: near(0.95, cut(256309, 0.1, 0.9, 1, -2, 90, fall=0.5), breath(0.8, 0.6, 0), slap(1, 0.6, -4)),
        "splats-0": lambda: near(0.4, slap(0, 1, -2), goo(0.35, 0.4, 0.04, 0)),
        "splats-1": lambda: near(0.4, slap(0, 0.8, 1), slap(4, 0.8, -1, 0.02), goo(0.35, 0.4, 0.04, 1)),
        # All of it goes in to the middle, and that is how long there is: 0.55 s.
        "gathers": lambda: near(0.55, cut(167454, 1.4, 0.55, 1, -2, 90, rise=0.45, fall=0.02), drone(0.55, 0.6, -1, grows=True), goo(0.55, 0.6, 0, 0, grows=True)),
        # Its back, from the neck down; and out of there comes whatever there is room for.
        "opens": lambda: near(1.15, cut(397449, 0.29, 0.5, 1, -4, 100, rise=0.2, fall=0.03), *joints(215, 8, 0.45, -3, 0.8, 0, 0.6), joint(6, 1.2, -8, 0.4), weight(0.8, -5, 0.4), *[slap(k, 0.5, -2 - k % 3, 0.43 + k * 0.05) for k in range(5)], goo(0.7, 0.6, 0.42, 0), room=0.2, drive=0.6),
        # As many arms as there are, and all of them at once.
        "lashes": lambda: near(0.48, cut(402196, 0.06, 0.24, 0.9, 1), *[slap(k, 0.9 - k * 0.1, 1 - k, 0.15 + k * 0.024) for k in range(5)], weight(0.6, -2, 0.15, 0.25), goo(0.28, 0.3, 0.17, 1)),
        # Along the floor, and there is always some of it that comes after.
        "oozes-0": lambda: near(0.56, skin(0.52, 1, -4), goo(0.52, 0.7, 0, 0)),
        "oozes-1": lambda: near(0.56, skin(0.52, 1, -6, start=1.6), goo(0.52, 0.7, 0, 4)),
        # And then it has bones, after all.
        "spikes": lambda: near(0.45, *[joint(k, 1 - k * 0.07, 2 + (k * 5) % 7 - 3, k * 0.014) for k in range(8)], slap(4, 0.7, 1), weight(0.6, 0, 0, 0.25), goo(0.35, 0.3, 0.06, 1), drive=0.6),
        "cricks": turning,
        # With all there is of it out in front.
        "drops": lambda: near(0.4, cut(252257, 0.05, 0.36, 1, -4, 100, rise=0.02, fall=0.15), *joints(224, 4, 0.25, 0, 0.5), cut(402196, 0.06, 0.34, 0.5, -3)),
        # What goes in, and nothing comes out. It has no mouth to do it with.
        "draws-in": lambda: near(0.7, cut(394732, 0.4, 0.68, 1, 0, 120, rise=0.55, fall=0.02), drone(0.68, 0.5, 0, grows=True), room=0.25),
        # An arm, and then more of it, and then more of it than there is.
        "reaches": lambda: near(0.44, *[joint(k, 0.5 + 0.15 * k, -2 - k, k * 0.05) for k in range(4)], skin(0.24, 0.7, -2), slap(1, 0.9, -2, 0.2), weight(0.6, -3, 0.2, 0.25)),
        # Up through the floor, and they feel about. 0.42 s.
        "gropes": lambda: near(0.46, *joints(227, 9, 0.4, 2, 0.8, 0, 0.5), goo(0.42, 0.6, 0, 1, grows=True), cut(59878, 0.5, 0.42, 0.3, 0, 300, rise=0.1)),
        "grips": lambda: near(0.55, *[slap(k, 0.8, -2 - k % 3, k * 0.024) for k in range(5)], weight(0.7, -4), cut(273466, 0.9, 0.36, 0.5, -4, at=0.1, rise=0.03), goo(0.3, 0.3, 0.05, 3)),
        # Dry, these. It is what is left when something has burnt.
        "flutters-0": lambda: near(0.38, cut(274693, 0.05, 0.36, 1, 0, 200), cut(59878, 0.6, 0.3, 0.5, 2, 400)),
        "flutters-1": lambda: near(0.38, cut(274693, 0.3, 0.36, 1, -3, 200), cut(59878, 1.5, 0.3, 0.5, 0, 400)),
        # All at once, and through. There is somebody whispering in there, and it is not one.
        "flocks": lambda: near(0.66, cut(138029, 2.0, 0.62, 0.9, 3, 200, rise=0.25, fall=0.3), cut(274693, 0.05, 0.6, 0.7, 2, 200, rise=0.2), cut(193812, 2.6, 0.62, 0.8, -2, 200, rise=0.25, fall=0.3), cut(59878, 2.0, 0.6, 0.4, 2, 400, rise=0.2)),
        # A foot, or what it has for one, with all of that on top.
        "wallows-0": lambda: near(0.38, slap(1, 1, -7), weight(0.8, -6), cut(418853, 1.96, 0.2, 0.4, -5, at=0.12), goo(0.3, 0.3, 0.03, 0)),
        "wallows-1": lambda: near(0.38, slap(5, 1, -6), weight(0.8, -7), cut(418853, 4.82, 0.18, 0.4, -6, at=0.12), goo(0.3, 0.3, 0.03, 3)),
        # It has to come up. 0.6 s, and it does not want to.
        "heaves": lambda: near(0.62, cut(370710, 2.56, 0.6, 1, -4, 70, rise=0.35, fall=0.03), goo(0.6, 0.6, 0, 0, grows=True), drive=0.6),
        "spews": lambda: near(0.55, cut(370710, 4.1, 0.45, 1, -2, 70, rise=0.01), slap(4, 0.7, -2, 0.1), slap(0, 0.6, -3, 0.16), goo(0.45, 0.5, 0.05, 2), drive=0.6),
        # Now there is no more room in it. 0.95 s to be somewhere else.
        "fills": lambda: near(0.95, skin(0.95, 0.7, -1, grows=True), drone(0.95, 0.8, 2, grows=True), cut(395280, 2.1, 0.95, 0.7, 2, rise=0.85, fall=0.02), goo(0.95, 0.5, 0, 1, grows=True)),
        # All of it.
        "pops": lambda: near(1.2, slap(0, 1, -6), slap(3, 0.9, -3, 0.01), cut(430977, 0, 1, 0.7, 0, fall=0.8), joint(6, 0.8, -7), goo(1.0, 0.5, 0.03, 0), *[slap((k * 2) % 6, 0.45 - k * 0.04, k % 5, 0.25 + k * 0.085 + 0.03 * (k % 3)) for k in range(9)], room=0.2, drive=0.7),
        # One joint and then the next, and there are more than there should be. 0.5 s.
        "unfolds": lambda: near(0.58, *[joint(k, 0.45 + 0.07 * k, 2 - k, 0.5 * (k / 9) ** 0.8) for k in range(10)], cut(273466, 0.3, 0.5, 0.3, -1, rise=0.2, fall=0.1)),
        "slashes": lambda: near(0.4, cut(402196, 0.06, 0.24, 1, 3), *[cut(406270, 0, 0.05, 0.6, 8 + k, 400, at=0.15 + k * 0.014) for k in range(4)], slap(1, 0.8, 0, 0.15), weight(0.5, -1, 0.15, 0.2)),
        # Somebody breathes in, the wrong way round, and it is whoever is there that breathes.
        "turns-round": lambda: near(0.75, breath(0.7, 0.8, 3, start=6.0, grows=True), cut(344415, 0.12, 0.35, 0.7, 2, 150, at=0.36, back=True, rise=0.25, fall=0.02), goo(0.7, 0.5, 0, 2, grows=True), room=0.25),
        # What the hare did, a little while ago, from in under something.
        "like-jump": lambda: near(0.26, (0, dulled(hare()["jump"](), 1300)), goo(0.22, 0.25, 0.02, 1)),
        "like-lands": lambda: near(0.26, (0, dulled(hare()["land"](), 1300)), goo(0.22, 0.25, 0.01, 0)),
        # A leg as high as a room, and it has not been moved for a while.
        "strides": lambda: near(0.55, cut(273466, 0.3, 0.45, 1, -7, rise=0.1, fall=0.12), joint(6, 0.6, -6, 0.02), joint(0, 0.6, -7, 0.36), weight(0.3, -8, 0.3), room=0.2),
        # It is thin as a stick, and everything there is of it stands on that.
        "stamps": lambda: near(0.6, cut(164587, 0, 0.45, 1, -2), weight(0.9, -6), slap(1, 0.5, -3), cut(82802, 0.04, 0.35, 0.3, 2, 200, at=0.03), room=0.2, drive=0.7),
        # Both of the knees.
        "topples": lambda: near(0.55, joint(6, 1, -7), joint(0, 0.8, -5, 0.09), joint(3, 1, -7, 0.2), joint(1, 0.6, -3, 0.27), cut(252257, 0.05, 0.34, 0.5, -9, 80, rise=0.06, fall=0.2), cut(402238, 0.28, 0.45, 0.4, -4), room=0.2),
        # A sheet, and there is no wind. 0.5 s.
        "stirs": lambda: near(0.5, cut(280205, 3.9, 0.5, 1, 1, 200, rise=0.3, fall=0.03), breath(0.5, 0.4, 1, grows=True)),
        "smothers": smothers,
        "calls": calls,
    }
    # It is warm, and that hurts. Nobody has touched it for a long time.
    for i, (start, steps) in enumerate(((0.45, 1), (1.3, -2), (2.1, 3))):
        out[f"stung-{i}"] = lambda i=i, start=start, steps=steps: near(0.34, cut(233155, start, 0.24 + 0.03 * i, 0.9, steps, 150, rise=0.01, fall=0.12), slap(4, 0.5, 1), cut(405755, 1.45, 0.3, 0.5, 0, 500, fall=0.25), joint(i, 0.4, -2, 0.03))
    return out


def worn():
    """Whoever they have got into: what it always said, and somebody else saying it, lower and a little late."""

    def said(seconds, what, lower=-7.0, pot=0, wet=0.45, **more):
        number, start, long_, steps = what
        more = {"rise": 0.02, "fall": long_ * 0.4, **more}
        return near(seconds, cut(number, start, long_, 1, steps, 70, **more), cut(number, start, long_, 0.6, steps + lower, 60, at=0.035, **more), goo(seconds, wet, 0, pot), room=0.15, drive=0.5)

    return {
        "worn-growl": lambda: said(1.0, (434049, 5.65, 0.95, -5), rise=0.1),
        "worn-bark": lambda: said(0.35, (277058, 0, 0.33, -4), wet=0.35),
        "worn-hurts": lambda: said(0.5, (118970, 0.22, 0.45, -3), -5, 2, 0.25),
        "worn-bellow": lambda: said(1.0, (233146, 0.47, 0.95, -5), rise=0.06),
        "worn-roar": lambda: said(1.35, (261336, 0.34, 1.3, -2), -5, 1, rise=0.08),
        "worn-breath": lambda: said(0.6, (426229, 0.3, 0.55, -4), -5, 0, rise=0.45, fall=0.04),
        "worn-hiss": lambda: said(0.5, (252227, 0.05, 0.45, 0), -7, 1, 0.25, rise=0.05),
        "worn-yap": lambda: said(0.29, (277058, 0, 0.26, 3), -8, 1, 0.25),
        "worn-caw": lambda: said(0.45, (54973, 0, 0.42, -1), -8, 2, 0.35),
    }


def sounds():
    return {**the_one_in_the_dog(), **the_others(), **worn()}


def main():
    levels = json.loads((FROM / "levels.json").read_text())
    wanted = sys.argv[1:]
    for name, make in sounds().items():
        if not wanted or name in wanted:
            save(OUT / f"{name}.wav", leveled(make(), levels[name]))


if __name__ == "__main__":
    main()
