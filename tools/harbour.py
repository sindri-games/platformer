"""What the light at the harbour can get to."""
import numpy as np

from art import ICE, blank, rgb
from scenes import box, flecks, script, sprite, thing

FINE = 4  # to a tile


def lit(level):
    """Everywhere the lamp sees: from each place towards it, until there is something in between."""
    lamp_x, lamp_y, _ = level.beacon
    solid = np.kron(np.array([[c in "#%|=:" for c in row.ljust(level.width)[: level.width]] for row in level.rows]), np.ones((FINE, FINE), bool))
    tall, wide = solid.shape
    ys, xs = np.mgrid[0:tall, 0:wide]
    at_x, at_y = lamp_x * FINE, (level.height - lamp_y) * FINE
    dx, dy = at_x - xs - 0.5, at_y - ys - 0.5
    far = np.hypot(dx, dy)
    seen = np.ones(solid.shape)
    # It stands in its own way, but not for this. The faces of things are lit, and not what is in them.
    for step in np.arange(2.5, far.max(), 0.8):
        on = far - step > 9 * FINE
        if not on.any():
            break
        x = np.clip((xs + 0.5 + dx / far * step).astype(int), 0, wide - 1)
        y = np.clip((ys + 0.5 + dy / far * step).astype(int), 0, tall - 1)
        seen[on & solid[y, x]] = 0
    out = blank(wide, tall)
    out[..., :3] = 255
    out[..., 3] = (seen * 255).astype(np.uint8)
    return out


def floe():
    """Two tiles of new ice: white on top, and blue where it is still going down into the water."""
    out, rng = blank(32, 16), np.random.default_rng(4)
    deep = (9 + 3 * np.sin(np.arange(32) * 2 * np.pi / 32 * 2 + 1) + rng.random(32) * 2).astype(int)
    for x in range(32):
        for y in range(deep[x]):
            tone = "w" if y < 2 else "l" if y < 4 else "m" if y < deep[x] - 2 else "b"
            out[y, x] = (*ICE[tone], 255 if y < deep[x] - 2 else 190)
    for x, y in ((5, 4), (6, 5), (7, 5), (8, 6), (19, 3), (20, 4), (20, 5), (21, 6), (26, 5), (27, 4)):
        out[y, x] = (*ICE["w"], 255)
    return out


# What is solid of a ship and of the lighthouse, in tiles from the bottom left of their
# pictures: `levels/harbour.txt` has the same, and the light goes by that. The pictures
# lie over it, in front of the ground and behind the hare.
SHIP = dict(size=(22, 44), hull=(3.5, 0, 15, 12), cabin=(3.5, 16, 6, 6), door=(3.5, 12, 6, 4), water=6)
TOWER = dict(size=(27, 92), wide=(2, 0, 23, 62), narrow=(7, 62, 13, 12), inside=((4, 0, 19, 60), (9, 62, 9, 10), (11, 60, 5, 2), (11, 72, 5, 2)), door=(23, 0, 2, 4), lamp=(13, 88))


def lay(image, box, tone):
    x, y, w, h = (int(v * 16) for v in box)
    tall = image.shape[0]
    image[tall - y - h : tall - y, x : x + w] = (*rgb(tone), 255) if tone else (0, 0, 0, 0)


def ship(which):
    """Frozen where it lay. A plain one, until somebody draws them."""
    w, h = SHIP["size"]
    out, rng = blank(w * 16, h * 16), np.random.default_rng(20 + which)
    paint = ("6b3a3c", "35506a", "4d5b45")[which]
    lay(out, SHIP["hull"], paint)
    lay(out, (3.5, 0, 15, 5), "2c2430")
    lay(out, SHIP["cabin"], "5a4639")
    lay(out, SHIP["door"], "1c1722")
    for x, tall in ((13 + which, 27 - which * 5), (16.5, 0 if which != 1 else 16)):
        lay(out, (x, 12, 0.4, tall), "3a2b2c")
        if tall:
            lay(out, (x - 3, 12 + tall * 0.72, 6.4, 0.3), "3a2b2c")
    ys = np.arange(h * 16)
    lined = (ys % 9 == 0)[:, None] & (out[..., 3] > 0)
    out[lined, :3] = (out[lined, :3] * 0.72).astype(np.uint8)
    # Snow on whatever is up.
    solid = out[..., 3] > 0
    top = solid & ~np.vstack([np.zeros((1, w * 16), bool), solid[:-1]])
    for y, x in zip(*np.nonzero(top)):
        out[y : y + 2 + int(rng.integers(0, 3)), x] = (*rgb("dfeaf6"), 255)
    return out


def lighthouse():
    """Its walls, cut open; what is in there is seen through them. A plain one, too."""
    w, h = TOWER["size"]
    out = blank(w * 16, h * 16)
    lay(out, TOWER["wide"], "8a90a4")
    lay(out, TOWER["narrow"], "8a90a4")
    ys, xs = np.mgrid[0 : h * 16, 0 : w * 16]
    bands = (out[..., 3] > 0) & ((h * 16 - ys) // 240 % 2 == 1)
    out[bands, :3] = rgb("8c4448")
    joints = (out[..., 3] > 0) & ((ys % 12 == 0) | ((xs + (ys // 12 % 2) * 13) % 26 == 0))
    out[joints, :3] = (out[joints, :3] * 0.75).astype(np.uint8)
    for box in TOWER["inside"]:
        lay(out, box, None)
    lay(out, TOWER["door"], None)
    for box in ((8, 74, 0.4, 14), (18.6, 74, 0.4, 14), (7, 76, 13, 0.25), (7, 88, 13, 1), (9, 89, 9, 1.4)):
        lay(out, box, "363548")
    return out


def lamp():
    """What goes round up there: once cold, and four times warm."""
    out = blank(64 * 5, 64)
    ys, xs = np.mgrid[0:64, 0:64]
    for k in range(5):
        far = np.hypot(xs - 31.5, (ys - 31.5) * (1 if k == 0 else 0.95 + 0.04 * (k % 2)))
        for reach, cold, warm in ((27, "26314a", "4a2a2c"), (24, "6f9cc0", "c4501c"), (18, "b8e0f2", "ff8a3d"), (11, "f4fdff", "fff3c4")):
            out[:, k * 64 : k * 64 + 64][far < reach] = (*rgb(warm if k else cold), 255)
    return out


def pane():
    """One of the iron panes that go round it, bent as its way is; it goes by below the lamp."""
    out = blank(72, 28)
    ys, xs = np.mgrid[0:28, 0:72]
    far = np.hypot(xs - 35.5, ys + 5.5 * 16 - 14)
    way = np.arctan2(xs - 35.5, ys + 5.5 * 16 - 14)
    on = (abs(way) < 0.36) & (abs(far - 88) < 6)
    out[on] = (*rgb("2b2a3c"), 255)
    out[on & (far < 84)] = (*rgb("a9cfe2"), 255)
    out[on & (far > 91)] = (*rgb("171624"), 255)
    out[on & ((abs(way) > 0.33) | (abs(abs(way) - 0.12) < 0.012))] = (*rgb("5d5a72"), 255)
    return out


def eye():
    out = blank(24, 24)
    ys, xs = np.mgrid[0:24, 0:24]
    far = np.hypot(xs - 11.5, ys - 11.5)
    out[far < 10] = (*rgb("2c5674"), 190)
    out[far < 8] = (*rgb("06070f"), 255)
    return out


def wall():
    """The cold, as it comes up round the gallery."""
    out, rng = blank(48, 448), np.random.default_rng(5)
    for x in range(48):
        near = 1 - abs(x - 23.5) / 24
        top = int(rng.integers(0, 26) + (1 - near) * 90)
        tone = "e8f7ff" if x % 9 == 0 else "a9d3ea" if x % 9 < 5 else "6f9dc4"
        out[top:, x] = (*rgb(tone), int(150 + 90 * near))
    return out


# Where somebody answers from: the islands in `harbour-far`, from the middle of it. One of them
# is always in sight.
FROM = ((-10.6, -2.75), (25.6, -2.6), (-31, -2.5))


def answers():
    return [thing(f"harbour-answer-{i}", {**sprite("halo.png", 1.7, 1.7, -32, unlit=True, tint=[1, 0.76, 0.4, 0]), **script("light", "Answer", after=i * 2.4)}, x, y, parent="far") for i, (x, y) in enumerate(FROM)]


def the_light(level, name):
    if not level.harbour_light:
        return []
    x, y, _ = level.beacon
    out = [thing("harbour-light", {**sprite("white.png", 40, 40, 7, unlit=True, shader="shaders/looks.wgsl", shader_params=[0, 0, 0, 0]), **script("light", "HarbourLight")}, x, y),
           thing("harbour-eye", sprite("harbour-eye.png", 1.8, 1.8, 9, unlit=True, tint=[1, 1, 1, 0]), x, y), *name]
    for i in range(3):
        out.append(thing(f"harbour-pane-{i}", {**sprite("harbour-pane.png", 4.5, 1.75, 8),
                                               **flecks("speck-shard", max=90, speed=9, lifetime=1, shape="box", shape_size=[3.5, 0.6], gravity=[0, -20], size=0.45, size_end=0.15, colors=[[0.85, 0.96, 1, 1], [0.4, 0.45, 0.6, 1], [0.2, 0.2, 0.35, 0]])}, x, y - 5.5))
    for i, at in enumerate((18.2, 43.8)):
        out.append(thing(f"harbour-wall-{i}", {**sprite("harbour-wall.png", 3, 28, 6, unlit=False), "sindri.physics2d.collider": {"pieces": [box(0, 0, 1, 28)]},
                                               "sindri.physics2d.rigid_body": {"kind": "kinematic_velocity", "pose": {"position": [0, 0], "rotation": 0}, "linear_velocity": [0, 0], "angular_velocity": 0, "gravity_scale": 0, "linear_damping": 0, "angular_damping": 0, "lock_rotation": True, "continuous_collision": False},
                                               **flecks("speck-shard", max=200, speed=7, lifetime=1.2, shape="box", shape_size=[1, 26], gravity=[0, -16], size=0.4, size_end=0.12, colors=[[0.9, 0.98, 1, 1], [0.5, 0.75, 0.95, 0.9], [0.3, 0.5, 0.8, 0]])}, at, 120.0))
    return out


def pictures(all_levels):
    return {"harbour-pane": pane(), "harbour-eye": eye(), "harbour-wall": wall(), "floe": floe(), "lighthouse": lighthouse(), **{f"ship-{i}": ship(i) for i in range(3)}, **{f"{level.slug}-lit": lit(level) for level in all_levels if level.beacon}}, {"harbour-lamp": (lamp(), ["cold", *(f"warm-{k}" for k in range(4))])}
