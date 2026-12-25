# Tinderfoot

The fires of the valley have gone out. One hare still has embers for feet.

A platformer in one connected world: seven areas, six cold hearths, twenty-one
hearts, and four things to find that open the way on. Play it at
<https://sindri-games.github.io/platformer/>.

Beside it is the first chapter of something larger: **The Last Ember**, from the
title screen. The same hare wakes in a cold hearth, with nothing to find but
what happened here. There are no powers and no foes in it: lamps to light on an
empty road, a wood hung with bells, a village under the snow, and people who
can only be seen by the light of the hare. Stand still and it reaches further.
It keeps its own save.

It is the platformer genre showcase of the
[Sindri engine](https://github.com/vardirhq/sindri-engine), and all of it,
rules, menus and map, is written in Decay in `assets/scripts`.

## Playing

| | Keyboard | Controller | Touch |
| --- | --- | --- | --- |
| Run | Arrows or A D | Left stick or D-pad | Left thumb |
| Jump | Space | South button | Larger button |
| Dash, once found | X, J or Shift | West button or right shoulder | Smaller button |
| Drop through a ledge | Down + jump | Down + jump | Thumb down + jump |
| Map | M | Select | The map button |
| Pause | Escape | Start | The pause button |

Braziers are where the hare gets up again; each it rests at saves the game and
warms it through. A lit hearth is also a way to any other: look up at it.

Touching ice spikes, cold water or a foe costs warmth. Out of warmth, it is back
to the last fire, with everything found still found. Every three hearts is one
more warmth, and ten cinders bring one back.

What the feet do, for the curious: a jump is higher the longer it is held; it
still counts a moment after the edge, and is remembered if pressed a moment
before landing; the hare rounds corners it only just clips; falls are softer at
the top of a held jump; and a spent dash comes back with the ground.
`tests/the_hare_handles_well.rs` measures these.

## How it is made

- `levels/*.txt` are the areas, drawn in letters. `tools/levels.py` explains
  them and checks that every way out meets its way in.
- `python3 tools/build.py` draws every picture and makes every scene from them.
  `tools/sounds.py` makes the sounds; the songs' `.sindrisong` sources are beside
  them in `assets/audio`.
- The Last Ember's areas say `story: yes`. `tools/story_art.py` draws their
  ground and skies, `tools/story_props.py` what stands in them and who used to,
  `tools/story_scenes.py` makes their scenes, and `tools/story_sounds.py` their
  sounds and music. What they do is in `story.decay` and `shades.decay`.
- `src/sim.rs` is the hare's rules a second time, fast enough to search.
  `cargo run --release --bin solve` finds a way through the whole game with it,
  as `tests/routes/journey.txt` lays it out, checking every step against the
  engine. `cargo test` then plays those ways, key by key.
- `cargo run --release --bin solve -- gates` looks for ways round: past each gate
  in `tests/routes/gates.txt` without what is meant to open it.

## Running it

With the engine checked out beside this at the commit in `.sindri-engine`, open
it in the editor and press play:

```sh
cd ../sindri-engine
cargo editor ../platformer
```

`docs/export.md` there says how to put it in a page.

The two fonts are under the SIL Open Font License; see `assets/fonts`.
