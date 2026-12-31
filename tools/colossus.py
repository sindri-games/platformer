"""The mountain when it is up: a body with its peak on it, a head, and four legs of two pieces. `colossus.decay` moves them.

The places are by the pixel, as they were drawn: a leg turns about its hip and its knee."""

import numpy as np

from scenes import PX, flecks, script, sprite, thing

# How big each picture is, and where it hangs by.
BODY, HEAD, THIGH, SHIN, LEG = (420, 296), (200, 208), (96, 248), (108, 250), (352, 704)
HEAD_BY, THIGH_BY, SHIN_BY = (155, 110), (40, 38), (66, 24)
KNEE = (56, 221)  # on the thigh
NECK = (49, 180)  # on the body, and the hips: near front, near rear, far front, far rear
HIPS = ((64, 231), (293, 231), (145, 213), (369, 213))
EYES = ((53, 126), (121, 126))  # on the head
TALL = 640  # all of it, standing
FAR = 0.62  # the two legs on the other side of it


def plain(size, stands=False):
    """What stands in for a picture until there is one in `art/pictures`. Only what stands on something goes down to the edge of it."""
    w, h = size
    ys, xs = np.mgrid[0:h, 0:w]
    image = np.zeros((h, w, 4), dtype=np.uint8)
    image[np.hypot((xs - w / 2) / (w / 2), (ys - h / 2) / (h / 2)) < (1 if stands else 0.85)] = (40, 52, 92, 255)
    return image


def pictures():
    return {f"mountain-{name}": plain(size, name == "leg") for name, size in (("body", BODY), ("head", HEAD), ("thigh", THIGH), ("shin", SHIN), ("leg", LEG))}, {}


def hung(name, size, by, layer, tint):
    """A picture that is where it hangs by."""
    (w, h), (x, y) = size, by
    return sprite(f"mountain-{name}.png", w * PX, h * PX, layer, ox=(w / 2 - x) * PX, oy=(y - h / 2) * PX, unlit=True, tint=tint)


def from_middle(at, size):
    return (at[0] - size[0] / 2) * PX, (size[1] / 2 - at[1]) * PX


def standing(root, layer, tint, size=1.0, turned=False, eye="eye", here=None, y=0.0, before=0):
    """All of it, by the ground under the middle of its body. It faces left, or right if it is `turned`; `here` is what else is on the root of it;
    and its head is so many layers `before` the rest.

    It is all in one layer, and which part is before which is how far off each is."""
    dark = [*(c * FAR for c in tint[:3]), tint[3]]

    def part(near, *how, **more):
        out = thing(*how, **more)
        out["transform_3d"]["position"][2] = near / 100
        return out

    out = [thing(root, here or {}, 0, y), thing("colossus", script("colossus", "Colossus"), sx=-size if turned else size, sy=size, parent=root)]
    out.append(part(4, "colossus-body", hung("body", BODY, (BODY[0] / 2, BODY[1] / 2), layer, tint), 0, (TALL - BODY[1] / 2) * PX, parent="colossus"))
    for i in (3, 2, 1, 0):
        far = i > 1
        # What hangs from the body is behind it.
        out.append(part(-3 if far else -1, f"colossus-thigh-{i}", hung("thigh", THIGH, THIGH_BY, layer, dark if far else tint), *from_middle(HIPS[i], BODY), parent="colossus-body"))
        out.append(part(-0.5, f"colossus-shin-{i}", hung("shin", SHIN, SHIN_BY, layer, dark if far else tint), (KNEE[0] - THIGH_BY[0]) * PX, (THIGH_BY[1] - KNEE[1]) * PX, parent=f"colossus-thigh-{i}"))
    out.append(part(1, "colossus-head", hung("head", HEAD, HEAD_BY, layer + before, tint), *from_middle(NECK, BODY), parent="colossus-body"))
    for i, (x, down) in enumerate(EYES):
        out.append(part(1, f"{eye}-{i}", sprite("eye-far.png", 48 * PX, 26 * PX, layer + before, unlit=True, tint=[1, 1, 1, 0]), (x - HEAD_BY[0]) * PX, (HEAD_BY[1] - down) * PX, sx=1 - 2 * i, parent="colossus-head"))
    return out


def going_by(x, ground):
    """The wood by the school, the night the great bell is rung: only its legs, right behind the trees."""
    w, h = LEG[0] * PX, LEG[1] * PX
    out = [thing("goes-by", script("colossus", "GoesBy", at_x=x, ground=ground))]
    for i in range(4):
        shade = [0.62, 0.8, 0.86, 1] if i < 2 else [0.36, 0.5, 0.56, 1]
        out.append(thing(f"goes-by-{i}", {**sprite("mountain-leg.png", w, h, -13 if i < 2 else -14, oy=h / 2, unlit=True, tint=shade), **script("colossus", "OneLeg", which=i),
                                          **flecks("speck-billow", max=220, lifetime=2.6, lifetime_spread=0.4, speed=4.2, speed_spread=0.6, direction=90, spread=165, shape="box", shape_size=[10, 0.6], offset=[0, 0.7], gravity=[0, -0.6], landing="settle", land_on=1, drag=1.6, size=1.1, size_end=3.2, turbulence=0.9, turbulence_scale=4,
                                                   layer=9, colors=[[0.4, 0.62, 0.72, 0.5], [0.4, 0.62, 0.72, 0.8], [0.26, 0.42, 0.52, 0]])}, 0, -900))
    return out
