# Making Tinderfoot

Tinderfoot is the platformer showcase of the
[Sindri engine](https://github.com/vardirhq/sindri-engine). All of it, rules, menus
and map, is written in Decay in `assets/scripts`. [AGENTS.md](../AGENTS.md) has the
rules for changing it, and [the-game.md](the-game.md) what it is meant to do.

## How it is made

- `levels/*.txt` are the areas, drawn in letters. `tools/levels.py` explains
  them and checks that every way out meets its way in.
- `python3 tools/build.py` draws every picture and makes every scene from them:
  `tools/land.py` the ground and skies, `tools/props.py` what stands in them and
  who used to, `tools/alive.py` what moves of itself and what the fires
  change, `tools/areas.py` the areas' scenes and `tools/pages.py` the title,
  the map and the other pages.
- `art/` is for pictures drawn by hand, which go over the drawn ones, and for
  ground laid from pieces: see [art/README.md](../art/README.md).
- `tools/recorded_sounds.py` makes what is heard out of recordings of real
  things, and `tools/black_sounds.py` does it for those nobody remembers: see
  [sounds.md](sounds.md) and [enemies.md](enemies.md). `tools/story_sounds.py`
  makes the music that is not recorded yet: see [music.md](music.md).
- `src/sim.rs` is the hare's rules a second time, fast enough to search.
  `cargo run --release --bin solve` finds a way through the whole game with it,
  as `tests/routes/journey.txt` lays it out, checking every step against the
  engine. `cargo test` then plays those ways, key by key.
- `python3 tools/worldmap/draw.py` draws the map at `/map`, and
  `python3 tools/worldmap/page.py` puts what is on it over it, into `site/`,
  which goes up beside the game.
- `cargo run --release --bin solve -- gates` looks for ways round: past each gate
  in `tests/routes/gates.txt` without what is meant to open it.

## Running it

With the engine checked out beside this at the commit in `.sindri-engine`, open
it in the editor and press play:

```sh
cd ../sindri-engine
cargo editor ../tinderfoot
```

`docs/export.md` there says how to put it in a page, and `docs/packaging.md` how
to make it a program. CI makes both, for every pull request, and starts the
programs with `tools/starts.py`; the zips are under *downloads* on its run.

A merge is not checked twice. When main did not move after a pull request's
last run, it becomes the very files that run found nothing wrong with, so main
only puts them together and deploys (`tools/already_checked.py`).

`cargo nextest run` runs all the tests at once and is done in half the time of
`cargo test`; CI uses it.

## The workshop

A hidden page for whoever makes the game, behind the title and the pause screen.
It starts at any place and any fight, with what the hare would have by then, gives and takes each gift, and can stop anything from hurting.
There are three ways in:

- five quick taps or clicks on the name at the top of the screen
- both triggers of a controller, held for a second and a half
- typing `HARE`

The first page leads to the others: the places in the snow, the places down
below, the bosses, what else happens, and what the hare can do. On each of them
there is a picture of every one, in the order they are come to. A start begins a
new save, and asks first if there is a real one to lose.

They are `PAGES` in `tools/pages.py`, the rest is `workshop.decay`, and
`tests/the_workshop.rs` starts at every one and sees to it that each fight begins
there by itself. A new fight or a new area gets a place there, and
`python3 tools/workshop.py bosses-3` takes its picture out of the game.
