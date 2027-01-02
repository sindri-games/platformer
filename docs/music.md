# Music to make

Every track the game needs, in the order worth making them, with a prompt for each.
Today's songs are placeholders, made by `tools/story_sounds.py`. A finished track takes
the place of the file named after it, in `assets/audio/`, its name goes into `RECORDED`
in `story_sounds.py`, so that the placeholder is never written over it, and it gets its ✅ here.

**Done so far:** 9 of 33, marked ✅ below. The trailer uses 1. The game uses 2 through 7 and 33.
The four parts of 14 are ready for the fight to use.
3 is to be made again, with a tune of its own; the one there is plays until then.

## Before the first one

- **Subscribe first.** Suno says that songs made on the free plan are for non-commercial
  use only, and that paying later does not change that for songs already made.
- **Download from Suno itself, while subscribed.** The terms (in force since 3 September
  2026) tie commercial use to a download within the plan's allowance. What was downloaded
  that way stays usable after the subscription ends.
- **Pro has 20 downloads a month.** Listen as much as you like, and download only the ones
  to keep. That is why the list is cut at 5, at 20 and at 33. More can be bought.
- **Do not build on other people's songs in Suno.** Remixes of those are non-commercial.
- **Steam wants to be told** about AI-made music that is in a game, and shows it on the page.
- Suno does not promise that there is any copyright in what it makes.
- The terms say nothing about games as such. Look at them again on the day:
  [pricing](https://suno.com/pricing), [terms](https://suno.com/terms),
  [songs made before subscribing](https://help.suno.com/en/articles/2425729).

## One lullaby, and where it is heard

There is one lullaby in this game, and it is only heard where it means something: 1, 2, 4, 5,
20, 31 and 32. Everywhere else has **a melody of its own**, so that it is not worn out by the time it
matters. What makes them one game is what they are played on and how they are recorded:
felt piano, cello, strings, music box, bells; close, cold and quiet, with room around it.

Each of the others has a line that says what its tune is like. Two of them should never be
mistaken for each other, and it should be possible to hum one after an hour in the place.

**Those with the lullaby** are made from a file. Upload the one that the track names, choose
*Cover*, and paste the prompt as the style:

| File | What it is | For |
|---|---|---|
| [lullaby-slow.mp3](music/lullaby-slow.mp3) | the whole tune, slowly | 1, 2, 4, 31, 32 |
| [lullaby-giant.mp3](music/lullaby-giant.mp3) | six times through, 2:50, with the build-up in it | 5 |
| [lullaby-fast.mp3](music/lullaby-fast.mp3) | the same, running | 20 |

A *Cover* comes out about as long as what it is made from: where one is too short to build up,
it needs a longer file, as the giant did. If it clings too hard to the piano, lower the audio
influence. If it loses the tune, raise it.

**All the others** start from the prompt alone: nothing is uploaded, and the word "lullaby" is
not used. Three go on from another one of them, and say which: 27, 29 and 30.

## Putting one in

- One that dies away by itself needs no loop: a breath of silence after it, and it starts again.
- As loud as the one it replaces, around -19 LUFS, so that nothing else has to be set again:
  `ffmpeg -i in.wav -map 0:a -map_metadata -1 -af "volume=-3.4dB,apad=pad_dur=1.6" -c:a libvorbis -q:a 4 out.ogg`
- `-map_metadata -1` also takes out the maker's name and the link that Suno writes into the file.
- A browser fetches and unpacks a song first when it is played, and a whole one takes about
  65 MB of memory. A fight's song is asked for as its area is come into, with `song_soon` in
  the boss's script, so that it starts on the beat.

## When Codex makes them

Codex reaches Suno itself. Then it goes like this:

- Work on the branch `codex/music`, from the latest `main`. Touch only `assets/audio/`, `RECORDED`
  in `tools/story_sounds.py`, this page, and the list in `sindri.toml` when a file is new.
- A song made before this page said so, with the lullaby in it, is only to be kept if it is one of the seven.
- Go by the numbers here, from the first one without a ✅, and then 3 again. One track is two versions to choose
  from. **Whoever owns the game listens and chooses**: a prompt cannot hear.
- **Ask before every download.** There are only so many in a month, and nothing is downloaded that has not
  been chosen. Do not buy more, and do not change the plan.
- Then put it in as it says above, and set its ✅ and the count. Measure how loud it is
  with `ffmpeg -i out.ogg -af ebur128 -f null -`, and keep the WAV out of the repository.
- Do not run the game's tests for a song. Push, say which numbers are in, and stop there.

## For every track

- Turn on *Instrumental*. Two to three minutes.
- In the box for what to leave out: `vocals, choir, electric guitar, synth, EDM, pop drum kit, epic trailer hits, fade out`
- It has to go round and round, so no big ending. The trailer and the ending are the
  exceptions. Cutting it to a loop is done here, not in Suno.
- A fight's song starts on the roar of who is fought: everything else has gone quiet by then. So it
  comes in at once, at full strength, with no quiet beginning. That goes for 14, 15, 16, 17, 25, 26 and 33.
- Take the plainest good version, not the most impressive one. It will be heard for an hour.
- Name the file after its number (`03 lamp road.wav`). WAV if there is a choice.

---

## First five: do they sound like one game?

Stop after these and listen to them in a row. If they belong together, the rest will.

### 1. The trailer ✅
Trailer only. Upload: slow. **This one does have an ending.**

> Instrumental. Starts almost silent: a worn music box plays a simple lullaby alone, with wind. Felt piano joins, then a low solo cello. Halfway through, deep slow drums far apart like enormous footsteps, low brass, strings swelling, the same lullaby now huge and aching. Then it all stops at once, and the music box finishes the melody alone. Winter, wonder, loneliness, warmth. Cinematic but intimate. Minor key, 60 bpm, 90 seconds.

### 2. Title and Keeper's House ✅
Replaces `story-house`. Upload: slow.

> Instrumental. Slow, sparse felt piano and a worn music box, low solo cello, soft wind. A simple lullaby melody of few notes, warm but lonely, a winter night by a dying fire. Intimate, close, lots of silence. No drums, no build-up, no big ending. 60 bpm, minor key.

### 3. Lamp Road ✅, and to be made again
Replaces `story-road`. The first long walk of the game.
*Its tune:* long notes that rise slowly and do not come down again, like looking along a road.

> Instrumental ambient. A wide empty road in snow at night, with the lamps out. An original slow melody on solo cello: long single notes that climb, one step at a time, and hang in the air. Sparse felt piano chords far apart beneath it, like lamp posts going by. Distant wind. Lonely, beautiful, curious, not sad all the way through. No drums, no build-up, no ending. Major and minor mixed, very slow, about 55 bpm.

### 4. A fire is lit ✅
Replaces `story-warm`. Upload: slow. Hearthwick once its fire burns, and after most bosses.

> Instrumental. The complete lullaby at last, played warmly by felt piano, music box, solo cello and a small string quartet, like people coming in from the cold and sitting down together by a fire. Tender, relieved, glowing, a little tearful. Gentle waltz in three. No drums, no triumph, no big ending. 66 bpm, minor key with warm major moments.

### 5. The giant ✅
Replaces `story-holds`. Upload: giant. Epic, tense and sad at once:
it holds the ice up so that nobody falls through, and catches whoever does. It is no villain.

> Instrumental. Live symphony orchestra, recorded in a large hall. Epic, tense and heartbreaking: a gentle giant fights what it wants to protect. Restless low cellos and double basses in 6/8, slow heavy timpani like footsteps, dark horns and trombones swelling underneath. A tender lullaby melody on solo cello, swallowed by the orchestra, then returning huge and aching in full violins over the brass. The fury keeps breaking into sorrow and rising again. Noble, tragic, colossal. Acoustic instruments only. No big ending. Minor key, 104 bpm.

Leave out, for this one: `electronic, EDM, techno, synth, synth bass, drum machine, four on the floor, sidechain, drop, riser, sub bass, electric guitar, dubstep, hybrid trailer music, vocals`

A first try as "a tense, driving boss battle" came out as techno. Name the instruments and leave the
word "boss" out; the prompts for the other fights may need the same.

---

## Up to twenty: what is met most

### 6. Bell Wood ✅
Replaces `story-wood`.
*Its tune:* three bells, high, low, middle, and the answer comes from further in among the trees.

> Instrumental ambient. A frozen forest full of hanging bells. An original motif of three bell notes, high, low, middle, and a deeper bell that answers it from far away, old and slightly out of tune. Deep, soft bowed double bass drones. Mysterious, still, enchanted, slightly uneasy. Long echoes. No drums, no build-up, no ending. Very slow, minor key.

### 7. Hearthwick, cold ✅
Replaces `story-wick`. Also Still Water and outside the school.
*Its tune:* a dance from when there were people here, and the one who played it has stopped halfway.

> Instrumental. An abandoned village at night in snow. An old village dance tune, original and simple, played slowly on a lone out-of-tune upright piano, and breaking off halfway through each phrase, as if somebody has got up and left. Only a thin held violin note goes on through the gaps. Empty rooms, long reverb, wind. Nostalgic, hushed, heartbreaking but simple. No drums, no build-up, no ending. 50 bpm, in three, minor key.

### 8. First Frost
Replaces `story-north`. Also the Crossing and Icebound Mill.
*Its tune:* a walking tune, even steps, with a little lift at the end of every other one.

> Instrumental. Walking north through deep frost. Plucked cello and low felt piano in steady even steps, and over them an original folk-like walking tune on solo nyckelharpa, plain and stubborn, with a small lift at the end of each phrase. Cold, determined, wide open. Gentle forward motion, no drums, no build-up, no ending. 72 bpm, in four, minor key.

### 9. Long Drip and Glass Hollow
Replaces `story-caves`.
*Its tune:* no tune to begin with: drops. In time it is heard that they fall in the same order.

> Instrumental ambient. An immense ice cavern. Water drops that ring like glass fall in a slow repeating pattern of seven notes, glass harmonica glowing around it, very low bowed double bass far below. Deep echo, dark, vast, beautiful, a sense of something huge asleep. No drums, no build-up, no ending. Extremely slow, no clear key.

### 10. Cold Works
Replaces `story-works`.
*Its tune:* low down and heavy, four notes going down, the way a wheel goes round.

> Instrumental. A dead factory where something still turns very slowly. Soft dull machine thuds and faint metal clanks make a slow, tired, limping rhythm in five. An original bass melody of four falling notes on prepared piano and bass clarinet, round and round like a wheel. Heavy, rusty, melancholic, hypnotic. No drum kit, no build-up, no ending. 70 bpm, 5/4, minor key.

### 11. Undercroft
Replaces `story-under`.
*Its tune:* two notes, in and out, like somebody asleep.

> Instrumental. Cellars where a whole village once slept close together through a winter. Muted violas and cellos breathe slowly in and out on two soft chords, and a single low clarinet wanders over them with an original drowsy tune that never goes far from where it began. Dull, warm, muffled, safe and eerie at once. No drums, no build-up, no ending. 46 bpm, minor key.

### 12. Where It Lay
Replaces `story-green`. The hollow where the mountain slept, still warm.
*Its tune:* skips, and is the only one of them that does.

> Instrumental. Sudden spring in the middle of winter. An original bright, skipping melody on soft wooden flute, with light plucked harp, warm cello and felt piano around it. Green grass, warm air, small birds far away. Gentle wonder, relief, innocence, a hint that it cannot last. No drums, no build-up, no ending. 76 bpm, in six, major key.

### 13. The Gorge
Replaces `story-gorge`.
*Its tune:* a call, and what comes back is not quite the same.

> Instrumental. A deep gorge with one strip of sky above it. A solo viola plays short, high, original calls, a wide leap up and a slow slide down, and each one comes back from far off on a distant horn, a little changed. Long low cello notes slide slowly downwards. Lonely, high, windy, brave. No drums, no build-up, no ending. Free slow tempo, minor key.

### 14. The Miller's Dog ✅
[Take 3](https://suno.com/song/512fca8d-eadc-4fdc-8b4e-fa939a1d865a), second Auto Split. One song for the fight in the yard, in four parts.
Start all four together and change only their volumes as the fight goes on.

Each file loops after 2,955,696 samples at 48 kHz (61.577 seconds). The cut runs from 11.839 to 73.416
seconds in the recording. It spans 168 beats, grouped in fours in this take. The four parts together
measure −19.1 LUFS and peak at −3.3 dBTP.

For the moment when the dog knows him, the voice is clear in the first six seconds,
around 17.5–26 seconds, 35–41 seconds and 55–59 seconds. It falls quiet for about 13 seconds after
41 seconds. The strings are strongest around 29.5–37 seconds.

*Its tune:* a man humming. It is what the miller hummed to his dog. At full speed it is close to a howl, and by itself, quietly, it is a tune to fall asleep to.
It is not the lullaby.

> A fight in the snow with a huge chained dog, and under it something sad. Wordless male voice, low and rough, humming a simple original melody of long notes, half hummed and half howled, no words, no lyrics, alone on top with nothing doubling it. Under it a fast running upright piano bass line, tight hand drums and wooden clicks with a rattling chain, and low scraping strings on a snapping five-note figure that never lets go. All four play from the first beat to the last, same strength throughout, dry and close. Urgent, wild, frightening. Acoustic instruments. No intro, no breaks, no build-up, no tempo changes, no ending. 166 bpm, in three, minor key.

It is not made as an instrumental, because of the voice: give it only `[wordless humming]` for lyrics. There is to be no word in it, in any language.

**What is heard when.** It is for whoever chooses, and it is how each of the four has to work by itself:

| In the fight | Drums | Bass | Strings | Voice |
|---|---|---|---|---|
| The dog lies there asleep | | very low | | |
| On the chain | all | all | | |
| It is dazed, and can be got at | | all | | |
| What was in it is out | | | all | soft: the dog is itself again |
| It goes in again | | | all | cut off in the middle of a note |
| Loose | all | all | all | |
| In the storm | only as it charges | very low | | |
| The last of it | all | all | all | comes back |
| The dog knows him | | | | alone, quiet |

So the voice has to be good enough to be heard with nothing else there at all. That is what to choose by. Next comes the strings by themselves, which have to be horrible.

**To make it:**

1. Make versions until there is one with a voice that is worth it. Whoever owns the game listens and chooses.
2. Take the chosen one apart in Suno, with *Auto Split*. It costs credits, so ask first. If the voice has the strings or the drums in it, try *Split from Mix* on the voice alone, and then another version of the song.
3. Put the parts together into four: `yard-drums` (drums, clicks, chain, whatever is struck), `yard-bass` (the piano, and whatever is low and runs), `yard-strings`, `yard-voice`.
4. Cut all four **at the same two places**, to the sample: 56 bars in three, which is a little over a minute at 166 bpm. Go by the beats that are there, not by the number. The end has to go over into the beginning
   with no gap and no click, so nothing here fades and there is no silence after it. Let what rings at the end of the voice and the strings go on over the beginning.
5. Do not make them equally loud. They keep the strength they had in the song, so that all four at once are the song, at around -19 LUFS and never over -1 dB. Lower all four by the same.
6. `ffmpeg -i in.wav -map 0:a -map_metadata -1 -ac 1 -ar 48000 -c:a libvorbis -q:a 5 assets/audio/yard-voice.ogg`, and the same for the others. **In mono**: four at once take four times the memory on a phone.
7. Check that all four are equally long, to the sample, and that the four laid over each other are the song.

The four files are in `assets/audio/` and listed in `sindri.toml`. The fight still uses `story-yard` and `story-tied` until the new parts are connected in `dog.decay`.

### 15. The Quilt
Replaces `story-covers`. Every blanket in the room gets up at once.
*Its tune:* a fairground waltz that turns too fast to dance to.

> Instrumental. A dark, frantic waltz. An original dizzy spinning melody on accordion and plucked strings, with bouncing double bass, soft thumping drums, flapping cloth and breathy sighs. Like a nursery at night where the bedclothes are alive. At full strength from the first beat. Creepy, whimsical, smothering, more intense as it goes. Acoustic instruments. No big ending. 200 bpm, in three, minor key.

### 16. The Stoker
Replaces `story-shift`. **It works in time with its song, so the beat matters:
exactly 111 bpm, in four, with no intro and no change of tempo.**
*Its tune:* a work song: one line, and the hammers answer it.

> Instrumental. A heavy work song for a furnace that will not stop. Hammer on anvil and huge low drum on a strict beat, shovels scraping, stamping low strings and brass, bass piano. An original, blunt work-song melody in low brass, one line at a time, each answered by the hammers. Grim, muscular, relentless, proud. Steady tempo from the first second, no intro, no tempo changes, no breaks, no big ending. 111 bpm, 4/4, minor key.

### 17. The bridge
Replaces `story-strung`.
*Its tune:* a fiddle tune that always slides up into the right note a moment late.

> Instrumental. A rope bridge that has come alive and is thrashing to reach the other side. Fast rattling wooden percussion like loose planks, creaking rope, running piano bass, and an original wild hardanger fiddle tune that keeps sliding up into the right note a moment late. At full strength from the first beat. Breathless, precarious, desperate. Acoustic instruments. No big ending. 200 bpm, in three, minor key.

### 18. Being the flame
Replaces `story-ashes`. When the hare is out, and only its flame flies on.
*Its tune:* hardly there; and if somebody listens for it, its last three notes are the lullaby's first. Do not worry about that in Suno: it is put in here.

> Instrumental ambient. You are a small flame drifting alone in the dark. High, soft, single notes on celesta and glass that float upward and go out one after another, strings played very quietly, a faint breath of air. Weightless, tender, free, between life and death. No bass drum, no rhythm, no build-up, no ending. 40 bpm, minor key.

### 19. Those nobody remembers
Replaces `story-forgotten`. When they blow the fire out.
*Its tune:* none. That is what is the matter with them.

> Instrumental horror ambient. Something faceless standing right behind you. Low bowed strings that begin a melody and lose it after two notes, again and again. An uneven, deep heartbeat underneath. Two very low notes grinding against each other. A cracked bell, now and then. Quiet, cold, dreadful, no jump scares. No melody, no build-up, no ending. 58 bpm, minor key.

### 20. The hand
New: it borrows other songs today. Upload: fast. The hidden last boss, made of everybody nobody remembers.

> Instrumental. The final hidden boss: a gigantic hand made of forgotten people. Begins with a deep uneven heartbeat and dissonant low strings, then grows into a slow, crushing orchestral battle with huge drums, low brass and frantic violins. Shards of a lullaby in different instruments that never quite meet. Overwhelming, sorrowful, terrifying, human. No choir, no big ending. 120 bpm, in three, minor key.

---

## Up to thirty-three: the next month

### 21. Lake Bed
Replaces `story-lake`.
*Its tune:* sinks: each time it starts a little lower.

> Instrumental ambient. On the bottom of a drained lake, under a roof of ice. An original slow sinking melody on a very distant, watery piano, each phrase beginning lower than the last, soft glass tones like lights far above, slow deep cello. Blue, weightless, silent, ancient. Very long reverb. No drums, no build-up, no ending. 52 bpm, minor key.

### 22. Buried Wood
Replaces `story-buried`. A wood that has not been told that summer is over.
*Its tune:* a summer song that only remembers its first line.

> Instrumental. An underground forest where it is still August. The first line of an original, sunny summer song on clarinet and acoustic guitar, again and again, never getting to the second. Crickets, warm strings, and a low cello that follows it slightly out of tune. Beautiful, drowsy, sweet, and something is wrong. No drums, no build-up, no ending. 63 bpm, in three, major key.

### 23. The Harbour
Replaces `story-peak` there. Everybody left this way.
*Its tune:* a sea song, rolling, for many voices, with none left to sing it.

> Instrumental. A frozen harbour that everyone sailed away from a hundred years ago. An original old rolling sea song on a worn concertina, slow swaying cello, a distant fog bell, creaking ships in ice. Longing, salt, farewell. No drums, no build-up, no ending. 60 bpm, in six, minor key.

### 24. The Core
New: it shares the Cold Works' song today.
*Its tune:* three long notes, and they glow rather than sound.

> Instrumental. Deep under the earth, glowing heat after endless cold. Low, warm pulsing strings, soft deep drum like a sleeping heart, bronze bowls that ring, and an original chant of three long notes in bass clarinet and low horns. Hypnotic, red, enormous, holy and dangerous. No build-up, no ending. 60 bpm, minor key.

### 25. The coats in the school
Replaces `story-lesson`.
*Its tune:* a counting rhyme.

> Instrumental. A playground counting game gone wrong, in an empty schoolhouse. An original brisk counting-rhyme tune as a round on toy piano and glockenspiel, knuckles tapping on desks, bouncing bassoon, and a school bell. Each time round another instrument comes in a little late. At full strength from the first beat. Mischievous, eerie, quick, precise. No children's voices, no big ending. 180 bpm, in four, minor key.

### 26. The snowman
Replaces `story-company`. It only moves when you are not looking.
*Its tune:* what children sing when they want to be let in; and one note of it is missing.

> Instrumental. Somebody is following you. An original teasing children's sing-song of four notes on an old, damaged toy piano left out in the snow, slightly out of tune with one note missing. Under it a low drone and soft, uneven footsteps in snow. Starts at once, no intro. Childish and very unsettling, quiet and tense throughout. No drums, no build-up, no ending. 166 bpm feel, in three, minor key.

### 27. It has seen you
Replaces `story-seen`. What was inside the snowman, and the lamp of the lighthouse.
*Its tune:* the snowman's. **Make it as a cover of number 26.**

> Instrumental. Fast and threatening. The same children's sing-song, spun much too quickly on cracked toy piano over pounding low drums, stabbing low strings a half step apart, and sharp ticking percussion. Being hunted by something that has just turned round. Sharp, dark, dizzying. Acoustic instruments. No big ending. 220 bpm, in three, minor key.

### 28. Under the Mountain
New: today there is only the air there. A white place, drawn from other people's memories.
*Its tune:* one note at a time, and there is time to forget it before the next.

> Instrumental ambient. A completely white, empty place where memories are fading. Single felt piano notes, very far apart, each dissolving into soft white noise and high, thin violin tones. Almost nothing there. Gentle, blank, sad, frighteningly calm. No melody to hold on to, no bass, no drums, no build-up, no ending. Very slow, no clear key.

### 29. White-out
Replaces `story-whiteout`. The end of the dog, in the middle of a storm.
*Its tune:* the dog's. **Make it as a cover of number 14.**

> Instrumental. The last stretch of the same fight, inside a blizzard. Everything stripped away but a galloping deep drum, roaring wind, huge low strings, and the long howling melody, far away and very slow above it. Blinding, immense, desperate, almost there. Acoustic instruments. No big ending. 166 bpm, in three, minor key.

### 30. The Quilt comes apart
Replaces `story-seams`. Goes straight on from number 15.
*Its tune:* that one's. **Make it as an *Extend* or a cover of number 15.**

> Instrumental. The same frantic waltz, coming apart at the seams. Tearing strings, bow noise, bigger drums, faster runs, the accordion gasping. The melody is louder and more desperate. Peak of the fight. No big ending. 208 bpm, in three, minor key.

### 31. The mountain
Replaces `story-peak`. Upload: slow. When it stirs, and when it dreams under your feet.

> Instrumental. A living mountain turns over in its sleep while you climb it. Vast, slow orchestral swells like breathing, low brass, deep toll of a great bell, rolling drums, and a lullaby rising step by step in the strings with felt piano inside. Awe, danger, tenderness, upward motion. No heroic fanfare, no big ending. 88 bpm, in three, minor key.

### 32. The ending
New: it plays number 4 today. Upload: slow. **This one does have an ending.**

> Instrumental. The end of a long winter. The lullaby is played whole one last time. Solo felt piano at first, then music box, cello and warm strings, every instrument heard before, one after the other, as people gather round the fire. It opens into a major key like the first light of morning, and ends softly on a single piano note. Peaceful, complete, happy tears. 60 bpm, 3 minutes.

### 33. What was in the dog ✅
Replaces `story-torn`. Something black has pulled itself out of the dog's mouth, and is after the hare on eight arms. **Panic**, from the first beat to the last.
*Its tune:* hardly one: three notes that climb and never arrive, faster than it is possible to breathe, and a shriek on top.

> Instrumental. Pure panic: something with too many arms is right behind you and gaining. Starts at full speed on the first beat. Frantic low strings in a limping, uneven ostinato, three short notes climbing by half steps and never arriving. Scraping col legno, skittering like claws on wood. A pounding heartbeat on a deep drum, hits that come a moment too early. Shrieking violin clusters and glissandi, growling low brass, detuned prepared piano stabs, gasping breaths between phrases. Every eight bars tighter and higher. Terrifying, relentless, claustrophobic, raw. Acoustic orchestra recorded close. No melody to hum, no heroic theme, no calm part, no ending. 184 bpm, minor key, dissonant.

---

## Left as it is

- **The wind** on the Long Watch and round the last fire (`story-wind`), and all the airs
  (`air-*`). They are sounds, not music.
- **The Digger** has no song, on purpose: there is only what the two of them can hear.
- **The Last Hearth** has only the air between number 31 and the end, also on purpose.
- When the bridge is helped across (`story-across`), number 2 will do.

## Putting them in

Whoever builds them in cuts each to a loop, brings them to the same loudness, and lines the
Stoker's first beat up with `BEAT` in `stoker.decay`. A finished one is
2 to 3 MB, and is fetched when it is first played.
