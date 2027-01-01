# Fighting: what Hollow Knight does, and what we could

A study, and a plan that has come out of it. **Points 1, 2, 3, 5 and 6 are built for the heap, the frostling and the wisp
only**, to be played and felt before the rest get them: `meets` and `thawed_by` in `foes.decay`, and `thawed.wgsl`.
What is built for everybody is taken out of here and goes into [the-game.md](the-game.md).

## How it is with us today

- There are 115 small ones in the world, and nearly all of them are gone after one flare, or after being
  landed on once. So none of them is ever fought: it is there, and then it is not.
- A flare can come every 0.3 seconds, which is quick. With one hit to each, nobody notices.
- 85 of the 115 are by themselves, with no other within twelve tiles.
- What there is for a hit is good already (`blow.decay`): a stop of 0.045 s, white, a mark, a shake, a sound.
  But it is seen once for each of them, and it is the last thing seen of them.
- Hitting something small does not push the hare. Only the big ones do.

## What Hollow Knight does

**Nothing that fights back goes in one hit.** The nail does 5 at first, and the smallest have 8. So:

| Who | Health | Hits with the first nail |
|---|---|---|
| Crawlid, Tiktik, Vengefly: they only walk or fly at you | 8 | 2 |
| Mosscreep, Squit, Obble | 10 | 2 |
| The husks, Aspid Hunter, Baldur: each has one attack | 15 | 3 |
| Mantis Warrior | 20 | 4 |
| Winged and Lance Sentry | 25 | 5 |
| Moss Knight: shield, lunge, spit, hop back | 50 | 10 |
| Husk Guard, a small boss in a doorway | 70 | 14 |
| The first bosses | 90 to 255 | 18 and up |

The nail goes 5, 9, 13, 17, 21, and hardly any small one gets more health for it. So the same husk takes three
hits at first, two later, and then one. It is *earned* to do it in one.

**Every hit pushes both of them apart.** One writes that it guarantees you will not trade hits with what hurts to
touch. It breaks into what the enemy was doing, it makes room for the next one, and by an edge it is a danger.
This is the thing most often praised.

**A hit is short and plain.** A flash, a push, a sound. What is *big* is being hit oneself: everything stops,
the sound goes dull, and one is thrown a good way, and then left alone for a moment. The one thing one must
notice is the one thing that is made much of.

**A hit pays.** 11 soul each, and 33 mend one mask. So three hits are one mending, and mending takes
over a second of standing still. Whoever is hurt has to go *in*, not away.

**They do one thing each, and show it first.** Hornhead puts its head down and runs. The warrior holds up a shield, strikes
three times, and then can be hit. Most let you have one hit for each time they try, and that is the rhythm of it: wait,
hit, get away.

**The big ones get dazed after enough hits**, sooner if the hits come close together.

**What its critics say**, for us to do better: there are many that are the same one in other clothes, and few of them do more than
one thing.

**Each of the big ones begins in its own way, and all of them in the same.** One drops through the roof, one is asleep in its
chair, one only turns round. But then nobody can move, it roars, there is its name, and the song begins. Ours go by
that (`opening.decay`): something sets it off, it goes quiet and the way out shuts, the hare stands and cannot be hurt, whoever it is
gets up in its own way, and roars. Whoever has met it before gets the roar and no more.

| Who | What sets it off |
|---|---|
| The dog | Somebody is within reach of its chain |
| What is in it | The hare comes by the gate, the first time. It is not fought, only run from, and has no name |
| And again | The dog has been warmed a third of the way. There it is fought, until it has enough of it, and the dog breaks its chain |
| The Quilt | It hung among the washing, and then it does not. It comes along the roof behind the hare, and what was lit goes out. At the last lamp it comes down |
| The snowman | There is a track where it stood. It comes along behind, only when nobody looks, and gets as far as the hare |
| The bell | It has been rung, and fell through two floors. They all stand up for it |
| The bridge | The hare is out over the middle |
| The stoker | It hands over a shovelful, as it does to everybody, and the hare takes it |
| The digger | The hare has hold of its spade |
| The light | It goes round, and stops, and stays on the hare |
| The giant | The hare is on its knee, and it opens its eyes |
| The hand | The fire goes out, and everything is white |

What could not be found is how long its stops and pushes are, to the frame. Nobody gives a source for it. Those of ours have
to be found by trying them.

## What we could do

What is ours is that nobody is struck down. The cold lets go of somebody. That is better for this than health is, because it
can be *seen*: each flare thaws some of it.

1. **They take more than one.** A plain flare thaws 2, a kindled one (after the Snowman) 3, a thrown one 2, a great one all
   of it. So what is found makes the early ones quick, and it is earned.

   | | Thaws at | Plain | Kindled |
   |---|---|---|---|
   | What only falls or flies by: drop, hanger, snapper, crow | 2 | 1 | 1 |
   | Frostling, wisp, heap, cat, hands, ooze, veil | 4 | 2 | 2 |
   | Curl, owl, shreds, crawler, swollen, folded, one like you, mouths, fox | 6 | 3 | 2 |
   | Stag, stilts | 10 | 5 | 4 |
   | Goat, pike, bear | 12 | 6 | 4 |

   The bulge only comes down, and the hill is not fought.
2. **It is seen how far it has come.** Frost over all of it, then half, then hardly any, with bits flying off at each. No bars,
   and no numbers.
3. **Both are pushed.** The small one goes back a good bit and has to begin again with what it was doing. The hare goes back a little, less
   in the air, and never off an edge it was standing on.
4. **It answers.** After the first hit it knows who did it: it turns round, and is quicker to begin. The one thing it does is shown
   as plainly as before.
5. **Landing on one is a bounce**, and thaws 1. It is a way over, and not a way to be rid of it.
6. **Each hit gives back fire**, one for each, and one more for the last. Today it is two for each of them.
7. **Being hit is the big one.** A longer stop, the song goes dull for a second, and the hare is thrown further than now.
8. **They do not just go.** Once it is warm, the cat washes, the owl flies off, the coat folds itself up and lies there until one comes back.
   That is what a dead body does in the other game: it says *this was you*.
9. **Two together.** One that walks and one that flies is a fight, where one of either is an errand. Thirty or so of the 85 get company.

**In this order:** first the heap, the frostling and the wisp, to be played and felt. Then all of them. Then 4 and 7. Then
8, which wants a few drawings. Then 9, place by place.

**What to look out for:** the recorded ways have them asleep, so they still go through; the tests in
`the_small_ones.rs` count on one hit and have to be written again. Small ones by narrow ledges have to have somewhere to be pushed to.

## Where it is from

- [Damage values and enemy health](https://hollowknight.wiki/w/Damage_Values_and_Enemy_Health_(Hollow_Knight)),
  [Nail](https://hollowknight.wiki/w/Nail), [Combat](https://hollowknight.wiki/w/Combat_(Hollow_Knight)),
  [Focus](https://hollowknight.wiki/w/Focus), [Soul](https://hollowknight.fandom.com/wiki/Soul), and the pages of
  [Husk Hornhead](https://hollowknight.wiki/w/Husk_Hornhead), [Husk Warrior](https://hollowknight.wiki/w/Husk_Warrior),
  [Moss Knight](https://hollowknight.wiki/w/Moss_Knight) and [Husk Guard](https://hollowknight.wiki/w/Husk_Guard).
- [Critical Points: Hollow Knight review](https://critpoints.net/2017/06/22/hollow-knight-review/): both are pushed, being hit, and what it lacks.
- [Hollow Knight & Knockback](https://atomicbobomb.home.blog/2019/02/05/hollow-knight-knockback/).
- [Hollow Knight Design Critique](https://www.gamedev.net/articles/game-design/game-design-and-theory/hollow-knight-design-critique-r4996/): flash, push and sound; mending makes one go in.
- [Jason de Heras on stops](https://threadreaderapp.com/thread/1385104062157254660): it stops when one is hit oneself.
