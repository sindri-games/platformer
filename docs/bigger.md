# A bigger world, from the inside

Not more areas: deeper ones. Most areas are one room that is walked through from end
to end, and seen in one go. Each is to be a few sections that share its art, its
music and its weather, the way a crossroads is many small rooms and one place.

**A section is a room of its own**, not a tunnel dug into the area. The hare goes through a
door, a hatch or a gap, and what is seen slides over to where it has come. The camera
keeps to that room, so that nothing of the next one is seen from it, and the room can be
as small as one screen. The labyrinth is in how the rooms join: several doors to a room,
ways that come round to a room from another side, doors that open from one side only, and
two rooms that turn out to be next to each other. On the map a room is only rock until it
has been in.

**The way on is often down.** Up on top there are hills, too steep or too icy to get up yet,
and the way past them is through what is under them. The hill is seen from the first day,
with something on it worth getting to, and it is plain what is wrong with it: a face of
ice, a cornice that hangs out over the way up. Later there is a power for it, and then
the top is the quick way, and has its own things to find. So the walk along the top is
broken up without anything being moved on the map. The Lamp Road has the first: two crags
and a frozen shaft, with the snowman up between them, and the cellars underneath.

Not everything is to be small. Big open places are wanted as well, and are bigger for
coming out into from small ones. What a place is decides it: a village is houses, a
factory is halls and shafts, a lake is wide open.

The cellars under the Lamp Road are the first of it: nine rooms, two of them only to be
found through a hatch. A room is a `chamber` in the area's file. A secret one is a chamber
behind something that breaks: from outside it is only more rock.

## How a room is made

The first try at the cellars was boxes of the same blue stone, with nothing to say where one
ended or where to go. A room is held to this:

1. **It was something before the snow**, and has a shape of its own for that, and one thing
   it is remembered by: the store has every lamp there was, the well has its wheel, the oil
   is in casks as big as houses, the wicks hang from the roof by the hundred.
2. **Every way out of it is seen.** A door has a post, a lintel and a small lamp, and the
   light of the next room comes in at it: warm, or cold where there is ice in it. A hatch has
   light in it. `tools/cellars.py` finds the doors where two chambers meet, and does this for
   all of them; nobody has to put them there.
3. **What is solid is dark with a bright rim, and what is behind is paler and quieter.** From
   a glance on a phone it has to be plain what can be stood on.
4. **It is painted as a whole**, not laid from the pieces the ground outside is laid from: a
   back and a front, by the KIND at the end of its `chamber`. Those that are drawn by
   `tools/cellars.py` stand in for painted ones: see `rooms/` in [art/README.md](../art/README.md).
5. **It is looked at**, every room of it, at the size of a phone, before anybody else has to.

The cellars of the Lamp Road were the sample, and those under Hearthwick came after: the
flour, the apples, what was dug from house to house, the lane with the snow for a roof, the
cobbler, the weaver, the clocks, where the toys were put, and up under the roof of the school.
Then those of the Cold Works: where they were paid, slept, washed, ate and hung their boots,
the pipes over their heads and what shuts the flue, and the bed that was made up for the
stoker, with all forty of them drawn on the wall round it. The old way to the coal is theirs as well: the
props, the shaft with two cages on one chain, and where it was weighed. Then the tree in the Bell Wood: the
wheel that every rope comes to, and where the ringer lived over it, and near by the bells that
cracked and the den under the roots. The winter way to school goes from there, through three areas: in under the
roots, the rope with a bell at every turn, where the coal was kept, the way with seven loops, and up by the apples. And the whole of the Undercroft, where all of Hearthwick
hid: the ladders that do not reach, the number off every door, the washing, the hands of
whoever could climb, where they slept and what hung there, the windows somebody painted, what
the village stands on, what the children were told was a lake, and where forty fires were
carried down in buckets.

Where an area is mostly under the sky, the few small rooms in it are made the same way: what
turned the stones of the mill, and the good flour over from it; the last night the watch drew,
and what they had laid in for a winter; the moons the burners slept by, and the five toes over
those who hid in First Frost; the soup at the Crossing; the drips that were counted; the
blocks that were cut, and the glass that was blown. Further on: at the Harbour, where thirty
slept round one lamp, the sheets they let down, and the eleven marks; in the Buried Wood, the
room nobody came to live in and the way she meant to dig; the small lamps under the lake; and
in the Last Hearth, how it dreams of them.

The floors of the keeper's house, the school, the net-house and the lighthouse are each an `inside`, to be painted as a whole.
Rooms that are not of a KIND are still laid from the ground's pieces, and are to be made over
in the order they are come to.

A house that is seen from the street as if cut open is not a chamber, and keeps its shape. It
is an `inside` as well as a `room`, and is painted as a whole in the same way; until it is, it
looks as it did.

What a section is held to:

- Nothing is a straight line. There are two ways to go before there is one, they come
  round and meet, and some of them end, with something at the end.
- The way through an area is short. What is off it is where the time goes.
- Each has one thing in it: a climb, a chase, something to work out, something that
  knows the hare is there, or a quiet place with a fire.
- At least one in every area is shut until a later power, and can be seen to be.
- One of them ends up as a quicker way back.
- There is a reason for it to be there, and what it tells is told by what is in it.

In this order:

1. **The Lamp Road.** The lamplighter's cellars, under it: the store, the ladder well
   and the oil cellar behind the ice, which comes up by the Bell Wood. *Built, in rooms.* Then
   the crowns of the trees; and the flat of the road cut down, which moves all there
   is to the east of it.
2. **Hearthwick.** Houses, attics, cellars and a lane that went under the snow. Each house is
   frozen shut until there is a fire in it, so the way through the village is not along the
   street but in by the chimneys and up out of the cellars, and the doors are the quick way
   once the fires burn. *Built, in rooms.*
3. **The Cold Works.** Its flue is shut half way up, so the way to the mill is through where
   they lived: the boots, the wash house, the bunks in a hall of their own, the pipes over
   it, and what shuts the flue. That opens for a flame, and then the flue is the quick way.
   Where they were paid is behind the ice. *Built, in rooms.*
4. **The Bell Wood.** The great bell stands on a tree there is room in, and the way over the
   lake is up through that: the ropes, and over them where the ringer slept. The floor is at
   the foot of it, with a bell that fell, and the way out to that is behind ice, so it is the
   quick way later. In the crowns is where the owls were fed. *Built, in rooms.*

New areas only where they are like nothing there is: the Core, the Harbour and
Under the Mountain, which are built. The Glasshouse, the Low Seam and the Salt Road become sections.

What else is to come is in [plans.md](plans.md).
