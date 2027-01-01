# Music to make

Every track the game needs, in the order worth making them, with a prompt for each.
Today's songs are placeholders, made by `tools/story_sounds.py`. A finished track takes
the place of the file named after it, in `assets/audio/`, its name goes into `RECORDED`
in `story_sounds.py`, so that the placeholder is never written over it, and it gets its ✅ here.

**Done so far:** 4 of 32, marked ✅ below. 1 is in the trailer; 2, 3 and 5 are in the game.

## Before the first one

- **Subscribe first.** Suno says that songs made on the free plan are for non-commercial
  use only, and that paying later does not change that for songs already made.
- **Download from Suno itself, while subscribed.** The terms (in force since 3 September
  2026) tie commercial use to a download within the plan's allowance. What was downloaded
  that way stays usable after the subscription ends.
- **Pro has 20 downloads a month.** Listen as much as you like, and download only the ones
  to keep. That is why the list is cut at 5, at 20 and at 32. More can be bought.
- **Do not build on other people's songs in Suno.** Remixes of those are non-commercial.
- **Steam wants to be told** about AI-made music that is in a game, and shows it on the page.
- Suno does not promise that there is any copyright in what it makes.
- The terms say nothing about games as such. Look at them again on the day:
  [pricing](https://suno.com/pricing), [terms](https://suno.com/terms),
  [songs made before subscribing](https://help.suno.com/en/articles/2425729).

## One melody

The whole game is one lullaby, and what each place still remembers of it. It belongs to the
game, so it can be uploaded to Suno and built on:

| File | What it is | For |
|---|---|---|
| [lullaby-slow.mp3](music/lullaby-slow.mp3) | the whole tune, slowly | places and quiet moments |
| [lullaby-fast.mp3](music/lullaby-fast.mp3) | the same, running | bosses |
| [lullaby-summer.mp3](music/lullaby-summer.mp3) | the same, in the major | the two green places |
| [lullaby-giant.mp3](music/lullaby-giant.mp3) | six times through, 2:50, with the build-up in it | the giant |

A *Cover* comes out about as long as what it is made from: where one is too short to build up,
it needs a longer file, as the giant did.

Upload the file the track names, choose *Cover*, and paste the prompt as the style. If it
clings too hard to the piano, lower the audio influence. If it loses the tune, raise it.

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
  in `tools/story_sounds.py`, and this page.
- Go by the numbers here, from the first one without a ✅. One track is two versions to choose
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
  comes in at once, at full strength, with no quiet beginning. That goes for 14, 15, 16, 17, 25 and 26.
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

### 3. Lamp Road ✅
Replaces `story-road`. Upload: slow. The first long walk of the game.

> Instrumental ambient. A wide empty road in snow at night. Fragments of a lullaby on felt piano, only a few notes at a time, with long pauses between them. Very low held cello notes underneath, distant wind. Lonely, beautiful, curious, not sad all the way through. No drums, no build-up, no ending. Minor key, very slow, about 55 bpm.

### 4. A fire is lit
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

### 6. Bell Wood
Replaces `story-wood`. Upload: slow.

> Instrumental ambient. A frozen forest full of hanging bells. Small and large old bells ring now and then, far apart and slightly out of tune, picking out notes of a lullaby. Deep, soft bowed double bass drones. Mysterious, still, enchanted, slightly uneasy. Long echoes. No drums, no build-up, no ending. Very slow, minor key.

### 7. Hearthwick, cold
Replaces `story-wick`. Upload: slow. Also Still Water and outside the school.

> Instrumental. An abandoned village at night in snow. A lullaby on a lone felt piano with some of the notes missing, as if somebody has stopped playing halfway. No bass notes under it, only a thin held cello. Empty rooms, long reverb, wind. Nostalgic, hushed, heartbreaking but simple. No drums, no build-up, no ending. 50 bpm, minor key.

### 8. First Frost
Replaces `story-north`. Upload: slow. Also the Crossing and Icebound Mill.

> Instrumental. Walking north through deep frost. A steady, slow left hand on felt piano like footsteps, plucked cello, and now and then a high, distant music box with a bit of a lullaby. Cold, determined, wide open. Gentle forward motion, no drums, no build-up, no ending. 65 bpm, in three, minor key.

### 9. Long Drip and Glass Hollow
Replaces `story-caves`. Upload: slow.

> Instrumental ambient. An immense ice cavern. Water drops that ring like glass, glass harmonica, very low bowed double bass, and a few single piano notes of a lullaby with long gaps. Deep echo, dark, vast, beautiful, a sense of something huge asleep. No drums, no build-up, no ending. Extremely slow, minor key.

### 10. Cold Works
Replaces `story-works`. Upload: slow.

> Instrumental. A dead factory where something still turns very slowly. Soft dull machine thuds and faint metal clanks make a slow, tired rhythm in three. Low prepared piano and cello play a lullaby deep down in the bass. Heavy, rusty, melancholic, hypnotic. No drum kit, no build-up, no ending. 70 bpm, minor key.

### 11. Undercroft
Replaces `story-under`. Upload: slow.

> Instrumental. Cellars where a whole village once slept close together through a winter. A lullaby hummed very low by muted cellos and violas, soft and close, like breathing in the dark. Dull, warm, muffled, safe and eerie at once. No drums, no build-up, no ending. 46 bpm, minor key.

### 12. Where It Lay
Replaces `story-green`. Upload: summer. The hollow where the mountain slept, still warm.

> Instrumental. Sudden spring in the middle of winter. A lullaby in a major key on felt piano, with light plucked harp, warm cello and a soft wooden flute. Green grass, warm air, small birds far away. Gentle wonder, relief, innocence, a hint that it cannot last. No drums, no build-up, no ending. 70 bpm, in three, major key.

### 13. The Gorge
Replaces `story-gorge`. Upload: slow.

> Instrumental. A deep gorge with one strip of sky above it. A solo viola plays short phrases of a lullaby, and each one is answered from far off by a faint echo on a small bell. Long low cello notes slide slowly downwards. Lonely, high, windy, brave. No drums, no build-up, no ending. 60 bpm, minor key.

### 14. The Miller's Dog
Replaces `story-yard`. A quiet cut of it replaces `story-tied`. Upload: fast. The dog, and the chase on the road.

> Instrumental. A chase through snow with a huge dog behind you. Running piano bass line, fast low strings, tight hand drums and wooden clicks, a rattling chain. At full speed from the first beat, tense and pacing under it, and wilder as it goes. A lullaby melody on cello and tubular bells over it at half speed. Urgent, wild, playful and frightening. No big ending. 166 bpm, in three, minor key.

### 15. The Quilt
Replaces `story-covers`. Upload: fast. Every blanket in the room gets up at once.

> Instrumental. A dark, frantic waltz. A music box wound far too fast plays a lullaby, with plucked strings, bouncing double bass, soft thumping drums and breathy sighs. Like a nursery at night where the bedclothes are alive. Creepy, whimsical, dizzy, smothering, more intense as it goes. No big ending. 200 bpm, in three, minor key.

### 16. The Stoker
Replaces `story-shift`. Upload: fast. **It works in time with its song, so the beat matters:
exactly 111 bpm, in four, with no intro and no change of tempo.**

> Instrumental. A heavy work song for a furnace that will not stop. Hammer on anvil and huge low drum on a strict beat, shovels scraping, stamping low strings and brass, bass piano. A lullaby melody hammered out over it by bells and cello. Grim, muscular, relentless, proud. Steady tempo from the first second, no intro, no tempo changes, no breaks, no big ending. 111 bpm, 4/4, minor key.

### 17. The bridge
Replaces `story-strung`. Upload: fast.

> Instrumental. A rope bridge that has come alive and is thrashing to reach the other side. Fast rattling wooden percussion like loose planks, creaking rope, running piano bass, scraping fiddle that always slides up into the right note a moment late. A lullaby melody fights to get through. Breathless, precarious, desperate. No big ending. 200 bpm, in three, minor key.

### 18. Being the flame
Replaces `story-ashes`. Upload: slow. When the hare is out, and only its flame flies on.

> Instrumental ambient. You are a small flame drifting alone in the dark. High, soft, single notes of a lullaby on celesta and glass, floating strings played very quietly, a faint breath of air. Weightless, tender, free, between life and death. No bass drum, no rhythm, no build-up, no ending. 40 bpm, minor key.

### 19. Those nobody remembers
Replaces `story-forgotten`. Upload: slow. When they blow the fire out.

> Instrumental horror ambient. A lullaby played backwards by low bowed strings, most of its notes missing. An uneven, deep heartbeat underneath. Two very low notes grinding against each other. A cracked bell, now and then. Something faceless standing right behind you. Quiet, cold, dreadful, no jump scares. No build-up, no ending. 58 bpm, minor key.

### 20. The hand
New: it borrows other songs today. Upload: fast. The hidden last boss, made of everybody nobody remembers.

> Instrumental. The final hidden boss: a gigantic hand made of forgotten people. Begins with a deep uneven heartbeat and dissonant low strings, then grows into a slow, crushing orchestral battle with huge drums, low brass and frantic violins. Shards of a lullaby in different instruments that never quite meet. Overwhelming, sorrowful, terrifying, human. No choir, no big ending. 120 bpm, in three, minor key.

---

## Up to thirty-two: the next month

### 21. Lake Bed
Replaces `story-lake`. Upload: slow.

> Instrumental ambient. On the bottom of a drained lake, under a roof of ice. A lullaby on a very distant, watery piano, soft glass tones like lights far above, slow deep cello. Blue, weightless, silent, ancient. Very long reverb. No drums, no build-up, no ending. 52 bpm, minor key.

### 22. Buried Wood
Replaces `story-buried`. Upload: summer. A wood that has not been told that summer is over.

> Instrumental. An underground forest where it is still August. The first half of a lullaby in a major key on felt piano, again and again, never finishing. Crickets, warm strings, and a low cello that follows it slightly out of tune. Beautiful, drowsy, sweet, and something is wrong. No drums, no build-up, no ending. 63 bpm, in three, major key.

### 23. The Harbour
Replaces `story-peak` there. Upload: slow. Everybody left this way.

> Instrumental. A frozen harbour that everyone sailed away from a hundred years ago. A lullaby like an old sea song on a worn concertina and felt piano, slow swaying cello, a distant fog bell, creaking ships in ice. Longing, salt, farewell. No drums, no build-up, no ending. 60 bpm, slow waltz, minor key.

### 24. The Core
New: it shares the Cold Works' song today. Upload: slow.

> Instrumental. Deep under the earth, glowing heat after endless cold. Low, warm pulsing strings, bass clarinet, soft deep drum like a sleeping heart, bronze bowls that ring, a lullaby melody slowly in the cellos. Hypnotic, red, enormous, holy and dangerous. No build-up, no ending. 60 bpm, minor key.

### 25. The coats in the school
Replaces `story-lesson`. Upload: fast.

> Instrumental. A playground counting game gone wrong, in an empty schoolhouse. A lullaby as a brisk children's round on toy piano and glockenspiel, knuckles tapping on desks, bouncing piano bass, and a school bell. Each time round another instrument comes in a little late. Mischievous, eerie, quick, precise. No children's voices, no big ending. 180 bpm, in three, minor key.

### 26. The snowman
Replaces `story-company`. Upload: fast. It only moves when you are not looking.

> Instrumental. An old, damaged music box left out in the snow plays a lullaby, slightly out of tune with one note missing. Under it a low drone and soft, uneven footsteps in snow. Childish and very unsettling, somebody is following you. Quiet and tense throughout. No drums, no build-up, no ending. 166 bpm feel, in three, minor key.

### 27. It has seen you
Replaces `story-seen`. Upload: fast. What was inside the snowman, and the lamp of the lighthouse.

> Instrumental. Fast, threatening boss fight. A cracked music box spins a lullaby much too quickly over pounding low drums, stabbing low strings a half step apart, and sharp ticking percussion. Being hunted by something that has just turned round. Sharp, dark, dizzying. No big ending. 220 bpm, in three, minor key.

### 28. Under the Mountain
New: today there is only the air there. Upload: slow. A white place, drawn from other people's memories.

> Instrumental ambient. A completely white, empty place where memories are fading. One note at a time of a lullaby on felt piano, each dissolving into soft white noise and high, thin violin tones. Almost nothing there. Gentle, blank, sad, frighteningly calm. No bass, no drums, no build-up, no ending. Very slow, minor key.

### 29. White-out
Replaces `story-whiteout`. Upload: fast. The end of the chase and of the dog, in the middle of a storm.

> Instrumental. The last stretch of a chase inside a blizzard. Everything stripped away but a galloping deep drum, roaring wind, huge low strings, and a lullaby on bells very far away and very slow above it. Blinding, immense, desperate, almost there. No big ending. 166 bpm, in three, minor key.

### 30. The Quilt comes apart
Replaces `story-seams`. Upload: fast. Goes straight on from number 15, so make it as an *Extend* or cover of that one.

> Instrumental. The same frantic music-box waltz, coming apart at the seams. Tearing strings, bow noise, bigger drums, faster runs, the music box skipping. The lullaby is louder and more desperate. Peak of the fight. No big ending. 208 bpm, in three, minor key.

### 31. The mountain
Replaces `story-peak`. Upload: slow. When it stirs, and when it dreams under your feet.

> Instrumental. A living mountain turns over in its sleep while you climb it. Vast, slow orchestral swells like breathing, low brass, deep toll of a great bell, rolling drums, and a lullaby rising step by step in the strings with felt piano inside. Awe, danger, tenderness, upward motion. No heroic fanfare, no big ending. 88 bpm, in three, minor key.

### 32. The ending
New: it plays number 4 today. Upload: slow. **This one does have an ending.**

> Instrumental. The end of a long winter. The lullaby is played whole one last time. Solo felt piano at first, then music box, cello and warm strings, every instrument heard before, one after the other, as people gather round the fire. It opens into a major key like the first light of morning, and ends softly on a single piano note. Peaceful, complete, happy tears. 60 bpm, 3 minutes.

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
