# Drawing for Tinderfoot by hand

Every picture in the game is drawn by a script, until there is one here. What is
here always wins. Nothing else has to change: put a PNG in, run the build, look.

(Codex only draws, and leaves the build to whoever takes it in: see `AGENTS.md`.)

    python3 tools/build.py --area road    # one area's ground and sky, and every other picture: while drawing
    python3 tools/build.py                # all of it: before committing, with what it writes

The build stops, and says why, if something here does not fit. Taking a picture
out again brings the drawn one back. `LIST.md` is every picture there is: how
large, how many frames, and where it is seen. The pictures as they are now are in
`assets/textures`, which is written by the build: start from a copy, and never
draw there.

Sixteen pixels are a tile, and the hare is under two tiles high to its ears. One
pixel is the same size everywhere, so do not draw something small and have it
stretched. Draw in daylight: the dark is added by the game, and only fire is warm.

## `pictures/`: in place of one there is

`pictures/lamp.png` replaces `lamp` in the list, everywhere it is seen.

- **Size.** What the list says it *keeps* has to be the same. Where that is only
  its frames, it can be larger or smaller: what stands keeps its feet where they
  were, and what hangs keeps its top.
- **Frames** are in the order the list gives, each as large as the next, with
  nothing between them.
- **What stands** stands on the bottom edge of its picture, with nothing empty
  under it. Leave what is round it clear.
- **Strips** (`-far`, `-mid`, `-near`) go round, so the left edge carries on from
  the right. `-sky` stands still.
- **Light.** If it gives light, that moves with its size. To say just where,
  put `lamp.json` beside it, in pixels of one frame from its top left:
  `{"light": [20, 19], "sparks": [20, 19]}`.
- **Relief.** `lamp_n.png`, a normal map of the same size, if firelight should
  catch on it. OpenGL's way up: green is up.
- Pictures the list says come with each other are laid one over the other, and
  have to be replaced together.

`prop-NAME-bare` is NAME where it does not snow. It is drawn separately.

## `scenery/`: something new

`scenery/pine-great.png` is a new kind of scenery. Stand it anywhere with a line
at the end of an area in `levels/`, in tiles from the bottom left:

    scenery pine-great 24 12

`{"layer": -4}` in `pine-great.json` says how far back it is. The ground is 0 and
the hare 6. Under 0 is behind the ground, and -2 is what it is if nothing says.
Keep what is in front of the hare small, and rooted in something.

## A sky of its own

`sky: NAME` at the top of an area in `levels/` gives it `NAME-sky`, `NAME-far`,
`NAME-mid` and `NAME-near` from `pictures/`, all four. Without it an area has its
region's, which others may share.

## `ground/`: what an area stands on

The ground is laid from the shape of the area in `levels/`, so it is not drawn as
one picture. Draw pieces, in a folder named for the area's `region`, or for its
`ground: NAME` if it should not share them. The build lays them along every
surface there is, and again when the shape changes. Any that are missing stay as
the script draws them, so they can be drawn one at a time.

| Piece | What it is |
|---|---|
| `rock.png` | what the ground is made of, any size, repeating both ways. `rock_n.png` is its normal map |
| `deep.png` | what it goes over to further in, repeating. Without it, darkness |
| `detail-….png` | single things in the rock here and there: a root, a bone. `{"often": 0.5}` |
| `top-….png` | what lies on it. As many as you like, all one size, laid side by side in no order, so each has to meet every other at both ends |
| `indoor-….png` | the same, under a roof: boards, flags, a rug. Draw it as deep as the floors are, since it covers `timber` as well. Without it, `top` and thinner |
| `end.png` | where a top ends at a drop, for the right-hand side: turned round for the left. `{"over": 6}` is how many pixels of it stick out |
| `wall.png` | down the right-hand face of it, repeating downwards: turned round for the left |
| `under.png` | along the underside, repeating sideways. Without it, `wall` turned on its side, and darker |
| `timber.png` | boards that are as solid as ground, repeating both ways. In Still Water it is the ice of the lake instead: from the surface down, 32 deep, and as clear as you draw it. No `top` lies on it |
| `icicle-….png` | 16×16, pointing up: turned for walls and roofs. It hurts, and has to look it |
| `back.png` | the far wall of a cave, repeating both ways |

`{"surface": 4}` beside a `top`, an `indoor` or an `end` says the ground begins 4
pixels down it, and what is above sticks up into the air: grass, or drifts. What
is stood on is always the edge of the tile, so nothing should look solid above it.

## `rooms/`: a room, painted as a whole

How they were made, and what there is left to paint: [ROOMS.md](ROOMS.md).

`rooms/AREA-KIND-back.png` and `rooms/AREA-KIND-front.png` go in place of what
`tools/cellars.py` draws for that room, at the same size: 16 pixels to a tile, with
three tiles of the ground round it on every side. After a build the drawn ones are
in `assets/textures/` as `room-AREA-KIND-back.png` and `-front.png`: start from those.

A house in the street that is an `inside` in its level can be painted too. Its back is just as
large as the inside of it, its front has two tiles of wall round that, and there is none drawn
to start from. `python3 tools/cellars.py AREA FOLDER` writes what there is of every room of an
area into a folder, houses as well, with the outline each front has to keep.

Of a room in a tree only one tile of the ground round it is shown, or it would be seen from
the wood.

- **The back** is all of the wall behind, and has no holes. It has what the room was in
  it, large. It is paler and quieter than whatever can be stood on, and nothing in it
  looks like a ledge.
- **The front** is what is solid, and nothing else: where one can be, it is empty. Each
  edge has to stay where it is, to the pixel, because that is where the hare stands. The
  tops are the brightest there is in the room, and ten or twenty pixels in it is all dark.
- Ledges, ice, lamps, beds, foes and the doors are put over it by the game. So is what
  light there is, so there is no light painted on the front.

## Before it goes in

Play the area, or take pictures of it, on a wide screen and on a phone held
upright (`sindri play run . --scene road.scene --shots DIR`). Nothing may hide
the hare, an icicle or a foe, and what hurts must stand out from what does not.

A picture can be of any point in the story. Put what has been saved first, before
anything that takes time: `assets/scripts/shell.decay` lists what there is, and
the areas are numbered there.

    --steps "save:found_dash=true save:hearth_6=true place:hare=61,6.43 wait:9 shot:lit"

## `awake/`: when they look back

The people of the memories, with faces. Everywhere they are only remembered they
stay blank: that is what is lonely about them. These are for the one night they
come to the fire and see who is there: `FRONT` and `BEHIND` in `tools/areas.py`
say who comes, and `shaders/woken.wgsl` lights them from the side the fire is on.
Greys, as ever, 56 by 66, feet on the bottom edge.

## The loading screen

What a browser shows while the game arrives is `loading/screen.html`: the hare
asleep in a cold hearth, seven coals lighting one by one, and the fire catching.
It draws with `prop-hearth-old-bare`, `house-fire`, `hare` and `cold-hare`, which
`tools/build.py` copies beside it, so a new drawing of any of them is on it too.

The page about the game is `site/home/`: the Sindri site shows it at its own
address for the game, and the game opens over it. Its drawings in `site/home/art/`
are copied from the game's by `tools/build.py`, so they are changed by changing
those. The short films, their stills and the trailer beside it were taken from the
game being played, and are not made by the build: new ones are filmed again.

## `hand/`: the people in the hand

`hand/PLACE-held.png` and `hand/PLACE-known.png`, 58×68, are one of the twenty-one the hand under
the mountain is made of: how they hold on, and who they were. The places are in `tools/people.py`, and
`python3 tools/people.py hand.png` shows the whole hand. Who is not painted is one of the others.
