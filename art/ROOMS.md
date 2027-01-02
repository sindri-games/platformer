# What to paint

**The first group below is what comes next. Stop after it, and show it, before you go on to the second.**

This is the only list there is, and what is to be done is at the top of it. Whatever was said in an
earlier brief is in here, or is done.

**How to go about it.** Start from the latest `main`, on a new branch `codex/` and what it is about. Take the first group
below with boxes that are not ticked. Paint it, look at it, tick it here, push, and go on to the next
for as long as there is time. Then say which ones are painted.

**Only draw.** Run neither the build nor any tests or checks, and commit only what is in `art/`. They take many minutes each
time, and they are run again anyway when it is taken in. Keep to the sizes here; if something does not fit,
you are told. Where a command is given to see it in the game, that is for when you cannot do without, and not for each picture.

## To do: nine rooms under the ground

Nine rooms have been dug since the last time, and are drawn by a program until they are painted. The rules are under "Done: the rooms", and each
has its lines further down, in the list of its own place. Branch: `codex/winter-way`. The first group is one way from end to end, so paint it in
this order, as what one sees of it goes on from one to the next:

1. The children's winter way to school: `bells-roots`, `bells-line`, `school-lumps`, `school-loops`, `wick-steps`.
2. The old way to the coal: `frost-heel`, `works-props`, `works-cages`, `works-weigh`.

A back and a front for each, in `art/rooms/`. What they look like now, and where they are solid, is in `assets/textures/room-NAME-back.png` and
`-front.png`: start from copies of those.

## Done: who rings the school bell

For two parts of the fight in the schoolhouse it is a bell, and it gives the orders. Then it stops in the middle of a stroke. What everybody took for its
clapper lets itself down out of it on a long neck, slowly, and turns round, and it has a face. It has hung in there by its feet all along, and rung it with its head.
All of that plays as it should, but it is drawn by a program.
**This job is yours: what it looks like, and how it is painted.** Branch: `codex/who-rings-the-bell`.

**What it is.** It is of the same kind as what was in the dog, and has the same hands, which are yours and are right. But that one was folded up and starved, and came after
somebody. This one has hung in the dark for years and waited, and has become longer than anybody is. It is all neck and arms. Everything about it hangs: hair,
what it drips, its arms when it does not use them. It is patient, and it listens. Nobody knows who it was, so nothing about it is to hint at that.

The moment that matters most is when the iron ball turns round. Until then nobody is to guess it, and after that nobody is to be able to see it as a clapper again.
So the ball and the back of its head are the same shape.

- [x] `clapper`: its head, ten of them. `ball` is a clapper, cold iron, and nothing else, and belongs with the bell. `turn` in two: what is iron comes round the one side, and white the
      other. `shut`: smooth, white and round, and its face is upside down, since it hangs by its feet. It listens. `open` in three: round, as the mouth of a bell is from under it, with teeth all
      the way round. `scream` in three, which go round and round: as far open as there is face
- [x] `clapper-knuckle`: one joint of its neck. Seven are laid one over the other, and drawn out long when it has far to go, so each has to go into the next
- [x] `clapper-upper`, `clapper-lower`: its arms, much too long, and with one joint too many in them
- [x] `school-bell`, four of them: `tied`, with her red scarf round the clapper; `cold`; `warm`, gold, and only a bell; and `empty`, as `cold`, but with nobody in it and nothing under
      it. It is old, as big as two children, and had to be heard from the last house. A child has cut a mountain in it, low down, where a child could reach

What has to fit, in pixels:

| Picture | One of them | What holds it together |
|---|---|---|
| `clapper` | 48×48 | Turned about its middle, which is the middle of the ball. The ball is 27 across, as is the face. The neck goes in at the middle of the top edge, and what hangs from it may go down to the bottom one |
| `clapper-knuckle` | 18×16 | Up and down, and turned about its middle |
| `clapper-upper` | 100×16 | Lies along. Shoulder 4 in from the left, elbow 4 in from the right, and both at half the height |
| `clapper-lower` | 110×14 | The same: elbow, and then wrist, where `husk-hand` is put on |
| `school-bell` | 56×64 | It hangs from the middle of the top edge. The edge of its mouth is 54 down, and the clapper under it to 63. The outline is the same in all four |

The rules:

- A picture is a strip in `art/pictures/NAME.png`, with the frames in the order `art/LIST.md` has them. There may be more of `scream`: how many is in `FRAMES` in `tools/clapper.py`,
  and who asks for them in `who_rings` in `tools/areas.py`. The others are asked for one at a time, by name, so there are as many as there are.
- The sizes stay, and so does everything about how it moves and what can be hit: that is Claude's, in `assets/scripts/clapper.decay`. If something there is in the way of a better picture, say so.
- The arms are turned every way there is, so the light on them cannot come from one side.
- The face is seen clearly in the dark, and everything else of it only just. Look at it in front of the blackboard and of the large map, where there is little light.
- The dark red in its mouth is the only red there is on it. Nothing on it is orange.
- `husk-hand` is not to be changed in this one.

To see it come out, without playing there:

    python3 tools/build.py --area school
    sindri play run . --scene workshop-bosses.scene --size 1280x720 --shots DIR --steps "wait:0.3 click:start-4 wait:6 set:Class.part=2 set:Class.gone=6 set:Class.warmed=3.5 hold:D wait:1.3 release:D wait:9.5 hold:D wait:0.95 release:D key:C wait:0.1 key:C wait:2.6 shot:ball wait:2 shot:turns wait:0.3 shot:shut wait:0.7 shot:screams wait:2.5 shot:reaches wait:2.9 shot:looks"

To play it: The Workshop on the title screen, the page with the fights, and "The Schoolbell". It comes out after the second part.

## To do: what was in the dog

It is the first of those nobody remembers that anybody sees, and it is the one all the others are measured by. It pulls itself out of
the miller's dog, by the mouth, and comes after the hare up a shaft and along a trough, over it and under it; later it comes out
again, in the fight with the dog. All of that plays as it should. But it is drawn by a program: flat black, and arms like pipes.
**This job is yours all the way: what it looks like, how it moves, how many pictures it takes.** Branch: `codex/what-it-leaves`.

**What it is.** What it says under "those who are out there" further down holds for this one more than for any of them, and the ones you have
painted are its relatives: `folded`, `turned` and the plates are right. This is the worst of them. It has been folded up inside a dog. It is starved
and long, wet from where it has been, and it has more arms than it knows what to do with. It has a smooth white face that is shut, and
that is the frightening part, until it opens down the middle and there are teeth along both edges, and nothing behind them. From twenty tiles away it has to be seen
at once what it is and which way it is looking. It is never funny, and not a spider: it is somebody.

- [x] `husk-body`: shoulders, ribs, next to no waist, and what it trails behind it. `go` runs, `low` is flat along the ground, `high` is
      drawn up and about to come down, `limp` falls. More pictures of `go` would do the most of anything here
- [x] `husk-head`: `shut`, `split` in three steps, `scream`. It is seen large, in the middle of the screen, when it screams
- [x] `husk-upper`, `husk-lower`, and `husk-far-upper`, `husk-far-lower` for the four arms behind: skin over bone, elbows, something loose that hangs.
      They are turned every way there is, so the light on them cannot come from one side
- [x] `husk-hand`: `plant` on the ground by its fingertips, `reach`, and `grip`. Two or three of each, if it makes them alive
- [x] `dog-torn`: the dog while it comes up: `gag`, and `wide`, its head thrown back and its jaws further apart than they go. It is horrible for
      the dog too, and it is to be felt for. It has to be the same dog as `dog`, to the pixel where the feet are

**It is right, and the rest is to follow it.** The face that is shut is the best of it. Next, in this order:

- [ ] `husk-hand`, `reach` only: it is a fist, and it is the first that is seen of it, straight up out of the dog's mouth with nothing behind it but sky.
      Open, every finger apart and too long, feeling for something. 36×28 may be too little for that: all of `husk-hand` may be 52×40 instead, with the fingertips and the wrist of each where they are now from the middle of the bottom edge
- [ ] `husk-strand`, the threads it hangs by while it comes out; `husk-stain`, the boards when it is about to come up through them
- [ ] `husk-closing-left` and `-right`: the dark that comes in from the side it is on, when it is close. Soft, and alive at the edge
- [ ] `black-hand` and `black-tracks`: the marks it has left all the way from the Bell Wood to the dog. They have to be marks of *that*
      hand. `still` is wet and runs, `dry` is from long ago. `black-pool` and `black-drips` with them
- [ ] `flume`, `flume-trestle`, `flume-pole`: the old trough it chases the hare along. Rotten wood, iron bands, ice where the water stood. The four
      of `flume` go from whole to all but gone, and the trestles stand one on top of the other

What has to fit, in pixels:

| Picture | One of them | What holds it together |
|---|---|---|
| `husk-body` | 104×72 | It is turned about its middle. The arms are put on at 24, 22, 14, 11, −3, −8, −27 and −30 from the middle, forward being plus, and no more than 8 over or under it. The neck starts 25 forward |
| `husk-upper` | 56×14 | Lies along. Shoulder 4 in from the left, elbow 4 in from the right, and both at half the height |
| `husk-lower` | 64×12 | The same: elbow, and then wrist. It is also its neck |
| `husk-hand` | 36×28 | The fingertips of `plant` are on the bottom edge, in the middle. The wrist is 9 over them |
| `husk-head` | 64×64 | Turned about its middle, which is between the eyes |
| `dog-torn` | 96×80 | The dog of 64×48 is in the lower middle of it: 16 in from the left, and the feet on the bottom edge |
| `black-hand`, `black-tracks` | 36×52, 96×15 | Six that run, and the seventh is dry |

The rules:

- A picture is a strip in `art/pictures/NAME.png`. How many there are of each, and how fast they go, are in `SHEETS` and `PACE` in
  `tools/husk.py`, and `BLACK` in `tools/forgotten.py` has the marks. **Both can be changed.** The names of what it does stay, since `chase.decay` asks for them.
- Larger pictures are fine for the body and the head, if the joints are where they were from the middle, and the sizes in `what_was_in_it` in `tools/areas.py` go with them.
  No sheet over 2048 either way.
- What can be hit, and what hurts, is in the scripts and stays as it is. So does the way it moves: that is Claude's, in `assets/scripts/chase.decay`. If something
  about it is in the way of a better picture, say so.
- The inside of its face may be the dark red it is now: it is the only red there is on any of them. Nothing on it is orange.
- It faces right. The game turns it, and hangs it upside down.
- It is seen against a dark sky, and against snow. Look at it in both.

To see it come out, without playing there:

    python3 tools/build.py --area mill
    sindri play run . --scene mill.scene --size 1280x720 --shots DIR --steps "save:found_flare=true place:hare=9,5.43 wait:2.7 shot:gags wait:1 shot:arms wait:1 shot:head wait:1 shot:stands wait:0.9 shot:screams wait:1.8 shot:near"

To play it: The Workshop on the title screen, and "The Miller's Dog".

## To do: who it was

When the dog is warm all through, what was in it comes out once more, and it is seen who it was. It is the miller. He tied the dog there, and told it to
stay, and only meant until morning; he was on his way back to it. Nobody remembers him, but the dog does. **It is the saddest thing there is in the game, and the
warmest, and it takes fourteen seconds without a word in it.** It all plays as it should, and two small pictures stand in for what there should be. Branch: `codex/the-miller`.

- [x] `miller-dark`: what is left of him when he comes out. It is the same as `husk` and the tall ones, and there is next to nothing left of it: as tall as a child, thin,
      bent, wet, and it shakes with cold. It had hold of the whole yard, and now it is to be felt for. The face is white and smooth, and shut. `rises`: up out of a pool, in four, the first
      hardly more than the pool. `shakes`: it stands, and holds on to itself. `shrinks`: the dog comes up to it with its head down, and it thinks it will be bitten
- [x] `awake-miller`: himself. An old man in a long coat, with flour on his cap. It is the same man who stands by the wheel at the mill with his hand out to it
      (`art/awake/shade-baker.png`), and he has to be known again by the cap. `stand`, and `kneel`: down on one knee, with his hand on the head of the dog

What has to fit, in pixels:

| Picture | One of them | What holds it together |
|---|---|---|
| `miller-dark` | 48×53 | It stands on the bottom edge, in the middle. In `rises` the pool is already there, under it |
| `awake-miller` | 56×66 | It stands on the bottom edge, as all in `art/awake` do. Greys only: the game lights him, by the dog |

The dog sits in front of him, 40 from the middle of him to the middle of it, and is `warm-sit` in `dog`, 64×48, turned to him. So its head is about 20 in front of the middle of him and 30
over the ground, and his hand has to come there. Draw the two of them together first, and then take the dog away.

The rules:

- A picture is a strip in `art/pictures/NAME.png`. How many there are of each, and how fast they go, are in `MILLER` and `PACE` in `tools/husk.py`, and **both can be changed**: a hand that
  strokes, in two or three, would do the most of anything here. The names of what he does stay, since `miller.decay` asks for them. So do the sizes.
- He faces right, and the game turns him.
- What is dark is laid over what he is, and goes away a grain at a time while he comes. So the feet are to be in the same place.
- It is seen from close by, against snow and a dark sky.

To see it, without playing there: on "The Miller's Dog" in The Workshop it is what comes after the last flare. In the pictures, by themselves and next to the dog, is enough; Claude films it.

## Done: those who are out there, 1. Four of them, to find out what they are

There are 30 kinds of enemies now, and they all play as they should. But they are drawn by a program, and it shows: flat
black, straight arms, a white box for an eye. **This job is yours all the way: what they look like, how
they move, how many pictures it takes.** What they are and do is in [docs/enemies.md](../docs/enemies.md). Branch: `codex/enemies`.

**What it is.** Those nobody remembers. They are not after anybody, and they are not evil. They are cold, and they crawl in where it is
warm, and that is what makes them horrible: they press themselves against whoever has any warmth left, and get in under the skin of them.
Black, wet, disgusting, and never still. It runs, it swells, it drips, something turns over in under it. Arms that are too long and
have one joint too many, or none. Ends that come to a point and curl. Now and then, in the middle of it, something that was somebody
once: fingers, a row of teeth, half a face pushed up against it from inside, a white plate with no face on it. It is never funny,
and never a cartoon ghost. Blue light on the wet of it, so that it can be seen against a dark wall; no red, and no orange: those are ours.

**These four first**, since everything after them is made of what is found out here:

- [x] `ooze`: a pool that slides in under somebody, draws itself in, comes up as spikes, and sags
- [x] `crawler`: on its hands along the roof, its head the wrong way round; and then it lets go
- [x] `wolf`: a wolf with it run down over the back and the eyes gone white. At half its life the back bursts open and what comes out is arms,
      alive, as many as there is room for. This is the one that has to be best: all the others that somebody has got into follow from it
- [x] `stilts`, `stilt-leg`, `stilt-foot`: two legs as high as a room, and not much on top. The leg is one length of it, used four times, and bent at the knee

Then stop, push, and show a picture of each of them in the game, where it is met, next to the hare.

## Done: those who are out there, 2. The rest of them

Painted, and in the game.

- [x] `hands`, `shred`, `swollen`, `goo`, `bulge`, `folded`, `veil`, `mouths`, and the tall one, `forgotten`, if what was found out above asks for it
- [x] `turned`: what a crow is for as long as it dives. The crow itself is as it should be
- [x] The one that is like whoever is there has no picture: it is the hare's own, in black. It should have one, `likeyou`, with the hare's own movements
- [x] `stag`, `bear`, `fox`: as the wolf. The bear and the stag burst open, the fox does not
- [x] `owl`, `cat`, `goat`, `pike`, `heap`: these have it run down over them by `worn.wgsl`, and nothing else. Better ones of them, and the black of them too if that is better drawn

What is only the winter (frostling, wisp, drop, hanger, hill, snapper, curl) has nobody in it, and is to stay white and blue.

The rules:

- A picture is a strip, or rows of one, in `art/pictures/NAME.png`, and each kind's size, what it does, and how many pictures of each are in `LOOK` beside its drawing, in
  `tools/dark.py`, `shades.py` and `worse.py`; how fast they go is in `PACE`. **Both can be changed.** More pictures of a thing is better
  than larger ones. The names of what it does stay, since the scripts ask for them.
- What can be hit, and what hurts, is in the scripts, and stays as it is. So it has to stand as high and as wide as now, more or less, and have its feet where they are.
- What it is about to do has to be seen *before* it does it, in the shape of it, from a phone.
- No sheet over 2048 in either direction: `DOWN` in `tools/dark.py` is how many rows there are of one.
- It faces right. The game turns it.

## To do: the screens, 1. The title, and what the rest is made of

The world is painted, and what is put over it is not: flat blue boxes with orange ones among them, as in
a first draft. It is to look as if it came out of the same valley. **This job is yours all the way:
the pictures, and also where things are put, how large they are, and how they move.** You have a free
hand in what it should look like. Branch: `codex/screens`.

Now the title is two dead lamps, a hare and two boxes in the middle. It is the first thing anyone
sees of the game, and it should be one picture that one would want to stay in for a while: large, cold and
quiet, with one small warm thing in it. How, is up to you.

- [x] **The title screen**, all of it: what it is a picture of, the name, the line under it, and the buttons
- [x] **The name itself**, `logo.png`: snow on the letters, and fire in them, is right. Do it as well as it can be done
- [x] **A button**: at rest, chosen, and pressed. Chosen has to be seen at once, from a sofa, with no pointer on the screen
- [x] **A panel**, for everything that has to have something behind it

Then stop, push, and show a picture of the title and of the settings screen with the new panel in it, both wide and
as on a phone. That is where it is decided whether the rest is to be made this way.

## To do: the screens, 2. All the rest of them

- [ ] **Settings**: the two sliders with a knob that can be seen, and a switch for what is only on or off
- [ ] **Pause**: the game is right behind it, and it is a rest
- [ ] **The map's surroundings**: heading, tally, what the hare can do, the buttons. Not the map's own rooms and colours
- [ ] **What is over the game**: warmth, the lantern, the two small buttons in the corner, and the name of a place when one comes to it
- [ ] **What is found**: the panel for a gift and the one for a keepsake. These are moments, not messages
- [ ] **The thumb buttons** on a phone: they have to be seen over snow and over the dark, and hide as little as they can

Where it all is:

| What | Where |
|---|---|
| The title, settings, pause, the map | `title`, `settings`, `pause`, `map_page` in `tools/pages.py` |
| Buttons, panels, sliders, words, thumb buttons | the second half of `tools/scenes.py` |
| What is over the game, gifts and keepsakes | `hud`, `gift_panel`, `keep_panel` in `tools/areas.py` |
| What they do | `Button`, `Title`, `Settings`, `Pause` in `assets/scripts/shell.decay`, `map.decay`, `hud.decay` |
| The pictures | `art/pictures/`, as ever. Which ones can be cut in nine and stretched: `BORDERS` in `tools/build.py` |

The rules:

- Scenes are made by the tools: change those, and never a `.scene` by hand.
- Every `id` stays what it is, since the scripts and the tests ask for them by it. New ones may be added.
- Words are written by the game, with its fonts, and not painted: a button is a button without its word.
  Only the name of the game is a picture. What the words say stays as it is.
- It has to work on a wide screen, on 16:10, and on a phone on its side (about 1000x461), with fingers: nothing that is to be
  pressed gets smaller than it is today. And with only a stick or the arrow keys, where one always sees which is chosen.
- Fire colours mean warmth here. What is warm is what can be chosen or what has been found. The rest is cold.
- Movement is slow and small, and stops when "screen shake" is off.
- Nothing in it may give away the end: no face in the mountain, no giant, no hand.
- Leave the last page, `ending`, `go_home` in `hud.decay`, and "The Workshop" alone: Claude is working in the
  first two now. They get the new buttons and panels by themselves.

To see one: `python3 tools/build.py --area road`, then `sindri play run . --scene title.scene --shots DIR`.

## Done: the people in the hand

Under the mountain, all those whom nobody remembers climb on top of each other, and what that comes to is
one enormous hand. It is the boss there, and it is made of twenty-one people. They were ten
drawings of somebody standing straight up, and it looked like a pile. It is to be a HAND first, from far
off, and only then does one see what it is made of. That is the horror of it, and it is sad: they only
want to hold on to something.

`python3 tools/people.py hand.png` puts the hand together from what there is, open and nearly shut, and
says which place is where. Under it is everybody by themselves. It takes a few seconds: look at it after
every picture.

Each place has two pictures, 58x68, with nothing behind them, in `art/hand/`:

- **`PLACE-held.png`**: how they hold on to the others. Pale, with NO FACE at all. Bent, stretched, arms
  round the one below, or reaching up for the one above. As much of the picture can be filled as is
  needed. What is at the bottom, in the middle, is what they turn about, and the way they reach is up.
- **`PLACE-known.png`**: the same person, once somebody has remembered them. Warm, with a face, standing
  on the bottom edge with only the line round them under their feet, looking to the right. The clothes and
  what they carry have to be the same as in the hand, so one knows them again. They look like the people in
  `art/awake/`, but smaller things can be seen here: who they were, and one thing each that was only theirs.

The rules:

- Colours as they are now, with a line round each of one pixel. Held: `3b5378` for the line, then `42597f`
  `8ea4c4` `b4c5dc` `d8e3f0` `f3f7fc`. Known: `1c1220` for the line, then `2a1a22` `6b3a35` `a85f3f`
  `d8965a` `ffd9a0`. No other colours: the game makes them glow.
- The palm and the wrist are one shape: they overlap, and there are no holes to be seen through. They
  need to be broad, thirty pixels at the least, with shoulders and backs.
- A finger is two people, one holding the other up. They are long and narrow. The one at the tip reaches,
  and with the head or the hands it ends as a finger does.
- When the hand shuts, the fingers are made shorter, and the whole of it is turned round when it is the
  other hand. Nothing in them may only look right one way up.
- Twenty-one different people: old and young, large and small, two or three children. No hoods, scythes
  or skulls: they are villagers. The keeper with her lamp and her bun is not one of them.
- The pale one who is standing about before there is a hand is made from the known one by the build.
- Both pictures of a place are needed, or the build stops.

The groups. Look at the whole hand after each:

- [x] **The thumb**: `thumb-low`, `thumb-tip`
- [x] **The palm**: `palm-1` to `palm-8`. 1 to 4 are the lower row, from the thumb outwards, and 5 to 8
  the upper, which is in front of it.
- [x] **The wrist**: `wrist-1`, `wrist-2`, `wrist-3`. Behind the palm, and they stand on the ground.
- [x] **The four fingers**: `index`, `middle`, `ring` and `little`, each `-low` and `-tip`. They are in
  front of the palm.

To see it put together: `python3 tools/people.py hand.png`.

Change nothing outside `art/`, and leave `hand.png` out of it.

## Done: the rooms

All sixty-three are painted. This is how they were made, for the next ones there are.

**The outlines.** `python3 tools/cellars.py AREA SOME_FOLDER` writes `AREA-NAME-back.png` and
`AREA-NAME-front.png` for every room of an area. Paint over them, and save them in `art/rooms/` with
the same names and at the same sizes. The sizes below are of the backs; the fronts of houses are larger.

**The rules for rooms**

- Back: the wall behind. No holes. What the room was, drawn large. Quieter and duller than anything
  one can stand on, and nothing in it looks like a ledge.
- Front: only what is solid. Empty where the hare can be. Every edge stays where it is, to the pixel.
  Tops are the brightest, and it is all dark ten to twenty pixels in.
- The game adds ledges, lamps, doors, furniture, steam, ice, people and light.
- Each room has its own colour, and one thing it is remembered by.
- Change nothing outside `art/`.

When it is taken in, the build stops if a size is wrong, if something is painted where the hare can be, or if an edge has
holes. Look at each room at the size of a phone.

## The rooms

### Three windows in Hearthwick (`wick`)

These are under the snow, but their windows show a night sky. Paint snow pressed against the glass:
pale blue, packed, dark at the bottom, a bit of frost. No sky, no stars, no moon. Only the glass is
changed. The hall, the bell tower, the classroom and the attic are above the snow, and stay as they are.

- [x] `wick-bakery`
- [x] `wick-cloakroom`
- [x] `wick-home`

- [ ] `wick-steps` 304x288. Where the winter way comes up, next to the apples: green-grey cellar wall, a tongue of snow as far in as it
  got, and seven low hooks. On six of them are mittens, still wet, each its own colour. The seventh is empty.

### The Cold Works (`works`)

A huge ironworks that went out. Forty people lived and worked here. It is cold now, but it was kind:
they looked after each other, and after the stoker, the furnace that walks. Iron, rivets, copper and
brick, but homely, never a horror factory.

- [x] `works-pay` 336x208. The pay office. A barred window in the wall and a row of pigeonholes, all
  empty. The game hangs the cards and a clock on the wall. Dark green, brass.
- [x] `works-sleepers` 672x448. Where they slept. One great iron stove in the middle, its pipe going up
  through the roof, warm once and out now. Names chalked along the wall over where the beds stand. Night
  blue. The largest room, so give it time.
- [x] `works-wash` 480x352. The wash-house. Three enormous copper boilers joined by pipes, on teal
  tiles.
- [x] `works-boots` 512x256. One hot pipe going back and forth across the whole wall, and boots hung on
  it to dry. Exactly one hook is empty. Rust and orange.
- [x] `works-pipes` 1072x304. Over their heads: large pipes the whole length of it, some wrapped in old
  blankets to keep the warm in. Plum and copper. Very wide, so make its two ends look different.
- [x] `works-damper` 464x304. A round iron lid as high as the room, with rivets and a red wheel in the
  middle. It is SHUT, and that is the story. Cold steel.
- [x] `works-mess` 480x240. Where they ate. Two rows of hooks with a mug on each, forty in all, no two
  quite alike. Mustard and cream.
- [ ] `works-props` 704x272. The old way to the coal. Pit props in a long row, every one with a wedge over it, and on some of them
  the mark of whoever looked after it. Rock in beds, and a black seam that slopes. One in the row is not a prop: the game puts that there,
  so paint yours plain.
- [ ] `works-cages` 448x896. The shaft: a great iron wheel at the very top, one chain over it, and guides and crossbeams all the way down. The
  chain hangs at 168 and at 296 from the left, and two cages that the game moves ride on it, so keep it there. Somebody has
  kept count up the wall in chalk.
- [ ] `works-weigh` 432x288. Where every tub was weighed. Two big windows high up, down to a yard full of chimneys in the snow, and not one of them is smoking; but
  low down in each is one small red light. The dial of the scales on the wall at the right. Warm wood.
- [x] `works-kept` 400x192. The heart of the place. A small dark room where they made up a bed for the
  stoker. On the wall, in chalk, they drew it: a square furnace with a kind face and a warm orange
  belly, and all of them holding hands on both sides. Drawn by people who can't draw. Nearly nothing
  else.

### The keeper's house (`keeper`)

The first thing anybody sees. A warm old wooden house, empty for years, snow outside. Night at the
windows is right here. The four floors lie on top of each other, so the beams between them must match.

- [x] `keeper-hearth` 704x144. The kitchen. Smoke-dark wall round the fireplace at the left. Red-brown.
- [x] `keeper-beds` 704x144. The bedroom. Faded flowered paper, paler where pictures hung. Dusk blue.
- [x] `keeper-lamps` 704x144. Her workroom: a hook and a painted number for each of the 23 lamps on the
  road. Ochre.
- [x] `keeper-cradle` 704x240. The attic, under the roof. One round window at the right with a big moon.
  Grey-green.

### The school (`school`)

It stands above the snow, so night at the windows is right.

- [x] `school-coats` 192x96. Pegs for the smallest at the height of a hare.
- [x] `school-landing` 192x224. The stairs up. Heights of children marked on the wall.
- [x] `school-lessons` 544x192. The classroom. A very large map of the valley. The game hangs the
  blackboard on the right half: leave room.
- [x] `school-teacher` 192x192. Her room. Pressed flowers in frames.
- [x] `school-loft` 224x128. Where the scenery from the winter play was put: a big paper moon and paper
  trees.
- [ ] `school-lumps` 1072x400. Under the school: where the coal was kept. Six small buckets on six hooks, each its own colour, and hung as
  low as whoever carried it. Black on the wall, as high as the coal once lay. Chalk marks for the mornings, where the chute comes down at the right. The
  game puts the lumps and the ice there. Cold dark stone.
- [ ] `school-loops` 1184x368. The way they walked when the snow was over the doors: dug through packed snow, blue, with the marks of the
  spades in it and holes where candles stood. ONE red rope all the way along, and in the low hall in the middle there are seven loops in
  it. Six children stand there in the light of a flare, one under each of the last six, 2.4 tiles between them, and the first one is empty. Keep the rope and the loops where they are
  to the pixel. Don't paint anybody.
- [x] `school-upstairs` 368x128. The upper classroom. A paper chain, half fallen down.

### The Bell Wood (`bells`)

- [x] `bells-ropes` 368x400. In the foot of a hollow tree: ONE great wheel, and a rope from it to every
  bough. Warm brown wood, grain running upwards. No bricks.
- [x] `bells-ringer` 368x384. The ringer's home above it. A huge round window where a branch used to be,
  the misty green wood and the moon outside. Rosy brown wood.
- [x] `bells-cracked` 368x224. Shelves of cracked bells, each with its own blanket. Cold green stone.
- [x] `bells-den` 368x176. The children's den under the roots. A chalk hare drawn by a child, small
  things hung on strings. Earth and roots.
- [ ] `bells-roots` 384x288. In under the foot of the big tree: a low way through earth and roots at the top of the picture, and a yellow rope
  that somebody led along it. Under it is only earth, and a hole in that. It is the mouth of the children's winter way to school. Brown, a little warmer than the earth.
- [ ] `bells-line` 672x368. The rope goes on, and there is a bell at every turn of it. Three of them hang in the middle of
  the picture, and the game puts those there, so leave out the bells and keep the cords they hang by: at 224, 312 and 400 from the
  left. Great roots, all of them going the way the hare does, up to the right. The rope is pulled tight.
- [x] `bells-owls` 176x112. A hut on a tree. Owls carved in the boards.

### The Undercroft (`undercroft`)

Vaults under the village. All of Hearthwick hid here one winter without a fire, and tried to make it a
home. Sad and kind, never a dungeon.

- [x] `undercroft-hoist` 480x928. The well they came down. Every ladder from forty houses tied end to
  end, and none of them reach the top. Indigo.
- [x] `undercroft-numbers` 384x224. The number off every door, 1 to 40, nailed up in rows. Ochre.
- [x] `undercroft-washing` 960x320. Vaults hung with long pale sheets. Grey-blue.
- [x] `undercroft-hands` 320x240. Handprints in soot and ash, large and small. Red earth.
- [x] `undercroft-dormitory` 992x336. Where they slept, and a boss room. Pegs along the wall where the
  great quilt hung, and the paler patch it left. Violet. Very quiet: the fight has to be easy to see.
- [x] `undercroft-supper` 800x272. No windows down here, so somebody painted some: sun, a house, a tree,
  flowers. Clumsy and cheerful. Moss green.
- [x] `undercroft-footings` 1024x576. The village from below: the undersides of its houses, each with a
  lamp let down on a rope. Midnight blue.
- [x] `undercroft-cistern` 928x352. They told the children it was a lake. Old waterlines, and fish
  painted on the wall. Teal.
- [x] `undercroft-ashes` 320x304. Forty fires carried down: heaps of ash, a name over each. Grey.
- [x] `undercroft-buckets` 352x352. One great wheel hung with buckets. Brown.
- [x] `undercroft-ember` 272x288. One heap is still warm. The glow on the wall, and the shadows of those
  who stood close. The only hot colours in the Undercroft.
- [x] `undercroft-unlit` 704x288. Everybody in the village, hand in hand, dark on the wall, round a
  great pyre that was built and never lit. They still go round it. Cold grey; no fire anywhere. A coat
  that comes alive hangs in front, so keep it quiet.

### The den by the Lamp Road (`road`)

The road's other rooms are painted already, and stay as they are.

- [x] `road-four` 336x144. A den dug by three small children: paper snowflakes hung on threads. Bright
  blue, and cosy. Leave the wall plain at x 175-235: a chalk drawing goes there in the game.

### Icebound Mill (`mill`)

These are small finds. Many can only be reached as a flame, so each is a reward for being curious.

- [x] `mill-stones` 304x192. Under the mill: the great wooden cogwheel that turned the millstones,
  stopped. Slate blue.
- [x] `mill-sacks` 384x176. The good flour: sacks piled to the ceiling, each with a chimney chalked on
  it, so nobody would sell it. Wheat.

### The Long Watch (`watch`)

- [x] `watch-chimneys` 320x224. The lookout. Strokes for every night, and above them the last night,
  drawn in chalk: all the chimneys of the village and nothing coming out of them. Violet.
- [x] `watch-winter` 1152x208. A long tunnel of jars, enough for four people for a winter. Full shelves
  at the left, nearly empty at the right. Blue.

### First Frost (`frost`)

- [ ] `frost-heel` 384x288. An old pit under the snow, where the heel of the mountain came through the roof.
  The round of the heel, blue and cold, hangs down in the middle of the picture, cracks run out from it, and the props under it
  have snapped like matches. Behind it are beds of rock with a seam of coal between them. One prop, at the left, still stands. There is a hole
  up through the heel at 208 to 272 from the left: keep that dark and plain.
- [x] `frost-turns` 352x192. Where the charcoal burners slept in turns: the phases of the moon drawn in
  charcoal in an arch, the full one in the middle. Soot brown.
- [x] `frost-underfoot` 368x192. A family hid here while the mountain stepped over them. Five huge toes
  press down through the roof, and nothing fell in. Eerie and gentle. Ice blue.

### The Crossing (`crossing`)

- [x] `crossing-soup` 336x224. One enormous pot of soup, for whoever comes. Terracotta.

### Long Drip (`drip`)

- [x] `drip-drips` 320x192. Somebody counted the drips: the whole wall is strokes, nine thousand of
  them. Teal.

### Glass Hollow (`hollow`)

- [x] `hollow-blocks` 352x192. Blocks of ice from the lake, stacked. A fish in one, a leaf in another, a
  hare scratched into one. Glacier.
- [x] `hollow-glass` 464x208. Where every lamp in the valley was blown: coloured glass hung from the
  ceiling. The game puts the furnace in the middle. Lilac.

### Buried Wood (`buried`)

- [x] `buried-nobody` 464x192. Under a green summer wood. The roots have grown into a room: a window, an
  armchair, a door. Nobody has come to live in it. Moss and olive. The game puts flowers in.
- [x] `buried-plan` 512x208. A girl's den. Her chalk drawing of how she will dig from her house to the
  sea, with a boat at the end. Earth.

### Lake Bed (`lakebed`)

- [x] `lakebed-afloat` 320x192. Small lamps set afloat in paper boats, rows of them, painted on the
  wall. Deep blue, little gold lights.

### The Last Hearth (`peak`)

- [x] `peak-held` 496x240. How the mountain dreams: a huge gentle hand, holding a tiny house with its
  windows lit. A goat is fought here, so keep it quiet. Violet, and gold only in the windows.

### The Harbour (`harbour`)

`thirty`, `knots` and `marks` are in the cliff. `nets`, `loft` and `lists` are the three floors of the
net-house, and `coal`, `register`, `bedside` and `light` the four floors of the lighthouse, which has
round stone walls. In both of those night at the windows is right.

- [x] `harbour-thirty` 528x336. Thirty people slept here round one lamp: its glow on the wall, and all
  their shadows. Sea green.
- [x] `harbour-knots` 192x512. A shaft down: every sheet they had, knotted together.
- [x] `harbour-marks` 656x288. Eleven big chalk strokes, and then a sun. Grey, and the sun is the only
  warm thing.
- [x] `harbour-nets` 352x144. Nets drying from the beams.
- [x] `harbour-loft` 352x128. Where sails were mended.
- [x] `harbour-lists` 352x128. The office. A chart of the coast on the wall.
- [x] `harbour-coal` 304x288. The coal room. Soot rising up the wall.
- [x] `harbour-register` 304x304. Shelves of logbooks. Every night he wrote LIT.
- [x] `harbour-bedside` 304x304. His bedroom. A window on the dark sea by the bed.
- [x] `harbour-light` 144x160. The lamp room. Glass all round, and it is dark.
