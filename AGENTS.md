# Tinderfoot

Sindri's platformer genre showcase: a hare with embers for feet explores one
connected winter world, finds what opens it, and lights its seven hearths and
the last one. It is the proof of the plain 2D platformer path. Read `docs/the-game.md`
for how it plays and `docs/making.md` for how it is made. README.md is the shop window: no
spoilers and nothing technical in it, but keep its counts, controls and pictures true.
What is decided and not built yet, and the rules for it, is in `docs/plans.md`. The music still
to be made is in `docs/music.md`, one prompt for each track.

- All gameplay lives in Decay, scenes in `assets/`. The Rust crate is only the
  headless harness, and holds no rules a player meets. `src/sim.rs` is the
  hare's rules written a second time, for the solver to search with: the game
  is right and the copy is wrong when they differ.
- Pictures and scenes are generated: areas are drawn as text in `levels/`, and
  `python3 tools/build.py` makes every picture and scene. Change the source and
  run it again rather than editing its output: anything drawn straight into
  `assets/textures` is lost the next time.
- Pictures drawn by hand go in `art/`, and always win over the drawn ones there.
  Read `art/README.md` before drawing any; `art/LIST.md` is every picture there
  is. Drawing one there is never a reason to change the script that drew it, a
  level's shape, or anything in `src/` or `assets/scripts/`.
- It is one world and one save. What is saved is listed at the top of
  `shell.decay`; `join_saves` there carries over saves from when there were two
  games, and must keep doing so. The opening has nothing to fight and few words, and is
  judged by how it looks and feels: take pictures with
  `sindri play run . --scene road.scene --shots DIR`.
- The mountain is not evil, it is cold. What is written follows from that, says
  little, and never explains.
- Whatever is hit shows it, at once and the same way everywhere: `blow.decay`.
  A flare that lands calls `gives_back` (or `struck` or `struck_small`), which
  stops everything for a moment and leaves a mark; what was hit goes white
  (`struck_white`, or `struck_red` if it is white already) and gives way
  (`gives_way`). A small one is handed to `Blows.takes`, so that it is seen to
  be hit before it is gone. A flare that is no use calls `glanced`, and nothing
  stops. Whatever moves in a fight waits while `Blow.hold` is above nothing: the
  hare cannot get out of the way of it then.
- What is fought is not evil either: it froze while it was still doing what it
  loved. It is warmed, not killed, and is somewhere in the world afterwards.
  Everything it does is told by how it stands before it comes, and by a sound. A
  fight has parts, and each part changes what the place is: the dog is tied, then
  loose, then only its eyes in a storm; the quilt is whole, then forty patches
  that make things of themselves, then the room (`quilt.decay` says when,
  `patches.decay` how); the stoker works its shift in time with the song, then
  pulls the lever and the hall works too, then it is climbed from the inside
  (`stoker.decay`, `hall.decay`, and `Shift` for what they share). What has been broken stays broken through a fall, and is
  saved for that: `dog_loose`, `quilt_apart`, `belts_on`, `been_swallowed`. It is hard by what comes together, never
  by taking longer. There is something of it before, seen or heard, and after it
  the music stops and the place stays as it was left. `tests/the_dog.rs`,
  `the_quilt.rs`, `the_stoker.rs`, `the_snowman.rs`, `the_schoolbell.rs` and
  `the_bridge.rs` play them by watching, as a person would.
  The school's class does what the bell strikes and nothing else: `Class` in
  `school.decay` is the order everybody there is following, and what each does is
  the same every time. It is read off the board, heard as strokes and seen as the
  bell swings, so that no one of them is needed.
  The bridge (`bridge.decay`) is the floor of its own fight: it is a chain of
  points that sags, waves and has holes in it, and the hare is held up by
  `boards_at` in `hare.decay`, which the solver knows nothing about. Nothing it
  does takes a board away without showing it first.
  The snowman is a small one, beside the way and not in it: it goes by where the
  hare is facing, `looked_at` in `snowman.decay`, and what it leaves is a kindling,
  something the flare is better for. `the_fall.rs`
  watches the mountain go over the lookout, and falls with it.
  When the mountain is up it is in pieces: `tools/colossus.py` has where each hangs, by
  the pixel, and `colossus.decay` bends the legs so that the feet are where they should be.
  The mountain is never a fight. The Last Hearth is climbed while it sleeps:
  everything there keeps one breath, `BREATH` in `tools/levels.py`, `BREATHS` in
  `peak.decay` and again in `src/sim.rs`, and each of the three helpers has a
  way round for whoever left them frozen. `journey.txt` goes up both ways.
- **A fight begins with `opens`** (`opening.decay`), whoever it is: what sets it off and how it gets up are its own, and
  the stop, the dark edges, the roar, the name and the song are the same for all of them. `tests/the_opening.rs` holds it to that.
- **Every button has one job.** The flare warms creatures, and lights things. The
  dash gets the hare somewhere, and through ice. Neither does the other's: ice
  only steams at a flare, and a plain dash into a creature hurts. The blue dash
  goes through both, and warms nobody. Only the great flare and a hare that is a
  flame do more. A new creature goes through `met_with` in `foes.decay`; the same
  rules are `flare` and `met` in `src/sim.rs`.
- **The hook is in three places too**: `hook.decay` says where the lamps are,
  `hare.decay` and `src/sim.rs` how it catches, swings and lets go, and
  `tests/the_hook.rs` holds the two together. `swing X Y LONG` hangs a lamp and
  `line` a rope to hang them from. Leave no two further apart than it forgives.
- **What listens under the wood goes by noise and nothing else.** `listen` in
  `digger.decay` is all that it hears, and each of those is seen as a ring. It never
  comes up without the ground saying so first, and it does not know where the hare
  is; a new thing it does has to go by `Digger.heard_x` too.
- **What holds up the lake is looked at, stood on and hit in three different ways.**
  `giant.decay` has where all of it is: the knees are the tops of the two pillars in
  `levels/drip.txt`, the hands and what falls are told by the script, and only
  `GiantPalm` can be stood on. A picture of any of it may be anything that keeps to
  those places. Whoever drops is caught, never lost, and it has no other way to end it.
  `SLABS` in `tools/giant.py` is what comes down after it: ledges and never ground, so
  that nothing in the area can be shut off by them, and out of the way of the hand.
- **A room is found by its doors.** `chamber` in `levels/*.txt`; `tools/cellars.py`
  frames and lights every place where two of them meet, and paints those that are of a
  KIND as one picture each; `rooms.decay` slides from one to the next. What a room is
  held to is in `docs/bigger.md`. Look at it at the size of a phone.
- **Loose earth is ground, but for a hare with the spade.** `:` in `levels/*.txt`.
  A dash into it does not end until the hare is out: `dig` in `hare.decay` and in
  `src/sim.rs`, and `Loose` in `buried.decay` lets go of it for as long as the hare
  is under. A leaf (`leaf X Y W FOOT`) is in both as well, and lies open for `LIES`.
  `tests/the_buried_wood.rs` holds them together. A plug of earth keeps three tiles
  from an edge of its area, or whoever arrives there arrives inside it.
- **What a sign says to press follows what is in the hands**: `Run.touch`,
  `Run.pad`, or else a keyboard. A new hint needs all three.
- **Under the mountain, things are only there while there is light on them.** `drawn` in
  `levels/under.txt`, `Drawn` in `under.decay`. The solver knows nothing of it, so
  `tests/under_the_mountain.rs` plays all four places through, and has to when one is moved. Whoever covers the
  lantern (down, on the ground) must never be shut inside what comes back, and `White` takes
  everything but what the hare stands on. A place is saved as `whole_` and its name, and all four as `places_whole`.
- **What is hidden can be heard**, by whoever has the little bell: `Hidden` in
  `school.decay` is put by everything in `put_away` in `tools/areas.py`, which is
  every heart, keepsake, flask of oil and small lamp. A new kind of thing to
  find goes in there.
- **What is only for the blue flame has bars.** A dash that is all flame goes
  through `bars` and through blows; nothing else does, and the first dash saves
  nobody from spikes or needles. `bars` in `levels/*.txt`, `Bars` in
  `gates.decay`, and `pass_ahead` in `src/sim.rs` are the same rule three times.
- **Each place has its own small enemies.** `assets/scripts/foes.decay` is what
  they do, `tools/foes.py` their pictures, `foe` in `levels/*.txt` where they are.
  Each was doing something when it froze, tells what it is about to do before it
  does it, and is warmed, never killed. Recorded routes are walked with them
  asleep (`Small.asleep`), so every new kind needs its own test in
  `tests/the_small_ones.rs`: that it warns, and that it can be passed or warmed.
  Never one where the hare comes in or sits down, which `tools/test_levels.py`
  looks after.
- **Nobody is told the story for going past.** It is in the things that are
  there, and the people: `look` in `levels/*.txt`, `assets/scripts/look.decay`.
  They glint, and whoever stops and looks up gets a page. What only says what
  can be seen anyway is left out. `Voice` is for a door that will not give, and
  for nothing else.
- **The people of the memories have no faces**, but for one night: at the fourth
  great hearth, whichever that is, they come, and look back, and put it out
  (`assets/scripts/vigil.decay`, `vigil` in `tools/areas.py`). Their faces are
  `art/awake/`. Nobody has one before that. What is left standing behind them
  has none at all, and is what is left when nobody remembers who it was: the
  first that is seen of the White. It is not warmed, it is known again. The hand
  they make (`assets/scripts/palm.decay`) has no picture of its own: it is 21 people, put
  where they go from the wrist out by `put`, and whatever it does is only where the wrist is, how it is
  turned and how far the fingers are apart and shut. Who they are is
  `tools/people.py` and `art/hand/`, which has the same places: change both together. `tests/the_white.rs` plays it through.
- **There are three endings**, and the game never says so, nor how many people there are still to find:
  `assets/scripts/ending.decay` and `tools/endings.py`. None of it is to be seen in anything public: not in
  the trailer, the README, or the page about the game.
- Between two kinds of place there is a stretch that is neither, laid across the
  border: `meets` in `levels/`, said on both sides. It goes from all of one to all
  of the other, half and half at the way through, in one pattern. A way up or
  down is a hole in something, never open sky. `tools/test_levels.py` holds the
  world to both. What is far behind goes over too, wherever it is to be seen at a
  way to the side: `Beyond` in `sights.decay`. A new sky with a moon in it needs
  its place in `MOON` in `tools/areas.py`, or there will be two.
- **Where a place is has to make sense.** `at` in `levels/*.txt` puts them all in
  one world. What has land over it is underground and has a roof; what has a sky
  has nothing over it. `docs/the-game.md` says how they lie. When a place, a gate, a
  power or a fight moves, or there is a new one, or something new to find or a
  new way through, it goes into `tools/worldmap/page.py` in the same change, and run it:
  that is the map at `/map`, and nothing of it may load before the warning on it
  has been accepted.
- A way that shuts behind the hare has a fire near it, and a way out that needs
  nothing the hare has not got yet: `journey.txt` goes that way, and `gates.txt`
  tries every other.
- The world never just stops. Where there is no way on there is something to see
  that says why, mostly `|`, a cliff under a frozen fall that nothing can hold on
  to, and where there is only sky there is no wall. `cargo run --release --bin solve -- tops`
  looks for ways out over the top of an area and should print nothing.
- **Nobody walks the same long way twice.** Where a new power sends the hare back
  the way it came, that power opens a quicker way there: the breath over Where It
  Lay, `stream` in `levels/*.txt`. And no wall it has to climb takes more than a
  jump, unless it is a gate and in `gates.txt`.
- Where It Lay is a place, not a dream: the bed of the mountain, wet, dark and
  green under the same night as everywhere else.
- What is far away keeps still. The strips of a sky give a little up and down
  and never slide when the camera sees more; `tests/the_distance_keeps_still.rs`
  measures it over whole climbs.
- What is said has to be there to be seen. If a line names a wheel, there is a
  wheel; if a fire is lit, something nearby shows it (`smoke`, `bird … FLAG`,
  `later` in `levels/`). `tests/the_world_answers.rs` holds it to that.
- Embers lie where there was a fire, not in rows to be collected. First Frost is
  the pattern: its ground is the mountain's footprints, and what is found there
  is what its feet uncovered or went round.
- Nothing that is only there to be looked at may use `Random`: the fights are
  thrown with the same dice. `chance` in `alive.decay` is for that.
- What is lit changes the place it is in: the stove in the undercroft
  drops the gratings and starts the hoist, and the furnace in the works
  turns every cold vent into a way up. A fire that opens a short way
  home is worth more than another gift.
- After a change to `hare.decay` or to an area, run
  `cargo run --release --bin solve` to find the ways through again (name visits
  by number to do only those), and `cargo run --release --bin solve -- gates` to
  see that nothing can be passed without what opens it.
- An area's rules must not rest on which script runs first: a scene that is
  loaded again is not given the same order.
- Build against the engine commit in `.sindri-engine`. Move it only with
  `python3 tools/pin_engine.py <commit>`, which updates Cargo.toml too.
- Before pushing, run `cargo fmt --check`, `cargo clippy --all-targets`,
  `cargo test`, `python3 -m unittest discover -s tools`, `python3 tools/build.py --check`, and with the engine's tools
  at the pinned commit, `decay-lsp --check .` and `sindri project check .`.
- **Whoever only draws, or only makes songs, runs none of it.** That is Codex, on a `codex/` branch with nothing changed but
  `art/`, or the songs and what `docs/music.md` says goes with them. Look at the picture, commit, push, and go on to the next. No build, no
  tests, no checks, and nothing in the commit that the build writes. The build, the
  tests and the pull request are done by whoever takes it in, who says so if something does not fit.
- When whoever takes it in has only pictures, that is `art/`, `scenery` lines in `levels/`
  and what the build writes, these are enough before pushing: a whole
  `python3 tools/build.py`, then `python3 tools/build.py --check`,
  `python3 -m unittest discover -s tools` and `sindri project check .`. Look at
  it on a screen as wide as a phone on its side too. The rest is run in review and by
  CI, before it is merged. Anything else changed, and it is all of them.
- For engine behaviour, Decay and the scene format, read the engine's
  `AGENTS.md`, `docs/scripting.md` and `decay/LANGUAGE.md` at the pinned commit.
- A gap the game hits is closed in vardirhq/sindri-engine as a general
  capability, never shaped around this game. Then move the pin.
- The code is open and the content is not: LICENSE.md says which is which. Bring in
  nothing made by somebody else, a picture, a sound or a font, unless its licence
  lets the game be sold, and keep that licence beside it.
