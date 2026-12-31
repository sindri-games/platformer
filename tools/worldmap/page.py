"""The page of the world at <game>/map: `python3 tools/worldmap/draw.py` draws the picture, and this puts what is on it over it."""
import json,re,sys
GATE_LOOK="""#gate{position:fixed;inset:0;z-index:50;display:grid;place-items:center;overflow:auto;padding:20px;background:radial-gradient(circle at 50% 38%,#1d2150,#090a1a 70%);text-align:center}
#gate[hidden]{display:none}#gate div{max-width:440px}#gate h1{font:400 38px/1.1 "IM Fell DW Pica SC",Georgia,serif;margin:0 0 12px;color:#fff}#gate p{margin:0 0 14px;color:#c9cdee;font-size:18px}
#gate button{font:700 18px "Alegreya Sans",system-ui,sans-serif;min-height:48px;padding:10px 22px;border:0;border-radius:10px;background:var(--fire);color:#1b0f05;cursor:pointer}#gate button:focus-visible,#gate a:focus-visible{outline:3px solid #fff;outline-offset:3px}
#gate a{display:inline-block;padding:14px;color:#c9cdee}#gate svg{width:54px;height:58px}body.shut>:not(#gate){visibility:hidden}
"""
GATE="""<main id="gate"><div><svg viewBox="0 0 30 32" aria-hidden="true"><path d="M15 1c2 6 11 10 11 19a11 11 0 0 1-22 0c0-5 3-7 5-11 1 3 2 4 4 5 1-5 0-9 2-13z" fill="#ff8a35"/><path d="M15 15c1 3 5 5 5 9a5 5 0 0 1-10 0c0-4 4-5 5-9z" fill="#ffe59a"/></svg>
<h1>This map spoils the game</h1><p>It shows every place in Tinderfoot, every boss, every power and what is behind every closed door. Some of it isn't in the game yet.</p><p>Finding those things yourself is most of the game.</p>
<button id="yes">Spoil it for me</button><br><a href="../">Take me back to the game</a></div></main>"""
GATE_OPENS="""document.body.classList.add('shut');
document.getElementById('yes').onclick=async e=>{const b=e.target;b.disabled=true;b.textContent='Unfolding the map';
 try{const got=await fetch('world.json');if(!got.ok)throw 0;const world=await got.json();const picture=document.querySelector('img[data-src]');picture.src=picture.dataset.src;await picture.decode();document.getElementById('gate').hidden=true;document.body.classList.remove('shut');start(world)}
 catch{b.disabled=false;b.textContent='The map did not load. Try again'}};
"""
sys.path.insert(0,sys.path[0]); from areas import A
P=sys.path[0]; sys.path.insert(1,P+"/.."); import levels; C={a.slug:dict(hearts=len(a.hearts)) for a in levels.every()}; COL=json.load(open(P+"/col.json"))
SLUG=dict(keeper="keeper",road="road",gorge="gorge",bells="bells",wick="wick",still="still",mill="mill",watch="watch",lay="lay",frost="frost",crossing="crossing",peak="peak",undercroft="undercroft",drip="drip",hollow="hollow",works="works",lakebed="lakebed",school="school",buried="buried",core="core",harbour="harbour",under="under")
TEXT={
"keeper":("Where it starts. She held a little hare up to her last fire, and it climbed in.","Under it is a burrow, shut with loose earth. The attic is still to come."),
"road":("The road the lamplighter walked every night. The bridge in the middle is broken.","Look over the edge of the bridge and you see the Gorge, long before you can go down."),
"gorge":("Under the broken bridge. The only underground place with a crack of sky over it.","Its stream was made by Where It Lay's melt, and runs all the way to the sea."),
"bells":("A wood where nobody has rung for years. The trees hang full of small bells, and one tree is big enough to live in.","Its roots are the roof of the Buried Wood. Ring a bell up here and one answers from below."),
"school":("On the hill between the wood and the village. The children went to the sea. Their coats are still at their desks, playing the game she taught them, because nobody told them it was over.","Somebody in there is counting, until you set a foot on the steps."),
"wick":("The village. Forty homes, three hearths, and everybody asleep in one room underneath.","Every house is frozen shut until there is a fire in it. In by the chimney, down through the cellars, and up in somebody else's."),
"still":("The lake the village skated on. Lower than the mill, so the stream ends here.","There is one thin place in the middle."),
"mill":("The stream froze, and the wheel stopped. The miller's dog is still tied up outside.","Barking, all the way from the lake."),
"glass":("Built on top of the Works' pipes, for the warmth. The only green place left, and it is going.","Warm air through a grating, and leaves blown down into the Works."),
"watch":("Built to watch the mountain. You can see every place you have been from here.","The telescope will show hidden places you have not found."),
"lay":("The hollow where the mountain slept for a hundred years: its ribs, and the nest it lay curled up in, with everything it kept. The ground still breathes.","The last of its breath is shut in behind ice, up by the way to First Frost. Let it out with the dash, and it carries you home over all of it."),
"core":("What the mountain slept curled up round. Everything is the other way round: your lantern fills by itself, and too much fire is what hurts you. Throw it away, or rest where it is cold.","Under the old ice in the nest. Three hungry bowls open the last door, and the hot wind takes you up again."),
"frost":("Its first step, when it got up. The forest is inside the footprint.","The first step out of the hollow where it slept. Your way back west is through the ice, with the dash you find here."),
"crossing":("The last inn, straight up and down, under the mountain. The table is laid for you.","It fills up with the people you have followed."),
"peak":("On its back, while it sleeps. Everything here keeps one breath.","The last door wants all seven hearths."),
"salt":("The way they all left: down the cliffs to the sea, with what they could carry.","You see its gate behind the Keeper's House in the first minute. The great flare opens it."),
"harbour":("Where the boats went. The light still goes round, and it is cold: the sea freezes where it falls, and it empties your lantern. Wait in the shadows.","Feed what is left of the light, and somebody across the water answers."),
"river":("The stream from the Gorge, out to the sea.","The quick way back up from the Harbour, once the light there is warm."),
"buried":("The part of the wood that went under. It is still summer there, because nobody rang the bell that says otherwise.","Whatever comes by with a light is the sun. It all turns to look at you."),
"undercroft":("Where the whole village slept in one room, the last winter, under one quilt.","The ceiling is Hearthwick's floor. Light a hearth up there and it falls through the cracks."),
"drip":("The biggest room in the game, right under the lake. Every other underground place opens off it.","The ice is its ceiling. The lamps out on the lake shine down through it."),
"lakebed":("Between the ice and the cavern. They carried every lamp in the village down here, lit.","From above it is only lights, a very long way under the ice."),
"hollow":("Where they cut the ice in summer. The walls remember who worked there.","Cold light from below, at the bottom of the Long Drip."),
"works":("Dug into the hill for the lake's water. One worker is still clocked in.","A red glow across the Long Drip, and shovelling."),
"seam":("Where the coal came from. It gave out, and they did not tell the pit pony.","A black shaft, and warm air. It is nearer the mountain than it looks."),
"under":("Where nobody remembers anything, and nothing is there unless there is light on it. Four places you know, and something small that is missing from each.","Look away from it as seldom as you can."),
}
POWERS=[ # id, name, colour, x, y, state, does, note
("flare","Flare","#ff9a45",700,585,0,"Lights things, and throws you up","Lamp Road"),
("dash","Dash","#ffe27a",2880,575,0,"Straight on, through ice","First Frost"),
("claws","Claws","#7ddc6a",1562,845,0,"Up the same wall, again and again","Undercroft"),
("coat","Coat","#c49bff",2185,1235,0,"Through bitter air","Long Drip"),
("spark","Second spark","#ff6fae",2590,860,0,"Another jump, in the air. It gets you back up to the village","Cold Works"),
("blue","Blue flame","#59b8ff",2440,975,0,"A dash through bars, needles and blows","The Cold Works, inside the Stoker"),
("hook","Lamp hook","#e8c39a",950,1030,0,"Swing from anything that once held a lamp","The Gorge"),
("burrow","Burrow","#c58a55",1150,965,0,"A dash into loose earth, and out at the other end","The Buried Wood, from Somebody Listening"),
("breath","Held breath","#63e0d0",2430,565,2,"Under water without going out","The Glasshouse"),
("throw","Ember","#ffb36b",2560,440,0,"A live coal out of the lantern: lights what you cannot reach","The Long Watch"),
("great","Great flare","#ff5f4a",1700,1095,0,"Burns all round, and opens ice so old it has gone blue","Glass Hollow"),
("ember","The mountain's ember","#ffce5c",2580,760,0,"The lantern fills by itself, slowly, anywhere","The Core"),
("flame","Wandering flame","#fff0b8",905,560,0,"Hold down by a fire to sleep, and it goes where no hare fits","The Lamp Road, from the first fire on"),
("kite","Kite","#fff3ea",330,770,2,"Down from high up, and up on warm air","The Salt Road"),
]
LOCKS=[ # needs, x, y, what is behind, state
("dash",2585,590,"Back west, through the ice under the Watch",0),("dash",1640,625,"Down Hearthwick's frozen well",0),("dash",2045,640,"Through the ice, to the Lake Bed",0),
("dash",2935,470,"The cellar of the inn",0),("dash",2262,575,"The mill yard",0),("dash",2905,500,"The upper half of First Frost",0),
("claws",2180,725,"Up over the spout the lake ran out of",0),("claws",1468,484,"Up the belfry, to the scarf round the bell",0),("claws",2345,540,"The mill's loft",0),("claws",1870,890,"On from the Undercroft",0),
("coat",1945,725,"The bitter end of the Lake Bed",0),("coat",2995,300,"Up the mountain, in the wind",0),
("spark",1905,770,"Back up to where you fell from",0),("spark",2210,770,"Out of the top of the Long Drip, to the lake",0),
("blue",2345,990,"A bed somebody made for the Stoker",0),("blue",1915,1140,"Where somebody sat and counted the drips",0),("blue",1640,1055,"Glass Hollow, behind a grate",0),("blue",610,590,"The box she kept the hare in",0),("blue",1110,540,"A farmhouse window",0),("blue",1210,600,"The ringer's cellar",0),("blue",1570,600,"The baker's oven, with a loaf in it",0),("blue",2510,560,"The Watch, behind the shutters",0),("blue",2850,590,"First Frost, under the roots",0),("blue",2945,430,"The inn's locked room",0),("blue",2275,470,"The miller's store",0),("blue",1935,695,"Where the smallest lamps were put",0),("blue",1700,900,"The ash cellar, with forty names in it",0),
("claws",925,625,"Over the edge of the broken bridge, and down",0),("hook",990,985,"Across the Gorge, to the Buried Wood",0),("hook",1310,390,"The treetops of the Bell Wood, where he hung lamps for the owls",0),("hook",1770,395,"Over the rooftops of Hearthwick, to the storks' nest",0),("hook",2050,1130,"The last lamp he ever hung, in the Long Drip, and a flask of oil",0),
("burrow",600,700,"Under the Keeper's House: the little hare's own burrow, with a heart in it",0),("burrow",1330,640,"Up out of the Buried Wood, into the children's den",0),("burrow",1480,800,"Out of the Buried Wood, at the side of the well",0),("burrow",1440,590,"Under the schoolhouse steps",2),("burrow",1500,1165,"Buried Wood to Glass Hollow",2),("burrow",2780,590,"Under the grass where it lay",2),("burrow",2060,1385,"The fallen way into the Low Seam",2),
("breath",1990,1320,"The flooded floor of the Long Drip",2),("breath",1620,770,"The flooded half of the Undercroft",2),
("dash",2808,525,"The mountain's last breath, that carries you home over Where It Lay",0),
("throw",1335,425,"A basket tied up over the Bell Wood",0),("throw",2541,430,"A basket over the Watch, on its own rope",0),("throw",2517,395,"A basket on a tie that goes through a ring",0),
("great",2900,585,"Old ice under First Frost, with a heart in it",0),("great",2988,590,"Old ice in the Crossing, with a heart in it",0),("great",1908,1010,"Old ice in the Long Drip, with a heart in it",0),("great",1728,1105,"Out of the furnace room again",0),("great",1762,640,"The cellar under the well, and a flask of oil",0),("great",2703,640,"Down to the Core, through old ice in the nest",0),("great",2585,745,"The last door: three bowls, three embers each",0),
("flame",1432,565,"In at the keyhole of the schoolhouse, and through the bolt",0),("flame",1540,610,"Down the chimney of a house under the snow",0),("flame",2865,565,"Through the ice, to those from the last cart",0),("flame",1372,590,"Between the roots, into the children's den",0),
("great",475,615,"The Salt Road's frozen gate",0),("great",2985,603,"Old ice in the floor of the Crossing, and Under the Mountain below it",0),
("kite",2540,280,"The top of the Watch",2),("kite",3075,130,"The mountain's other shoulder",2),
("fire",1610,690,"The hoist, up the well: the stove in the Undercroft",0),("fire",1685,560,"Each house's own door: its hearth, lit from the inside",0),("fire",1872,540,"The road east: every fire in Hearthwick",0),("fire",1845,470,"The great hearth: all three of Hearthwick's",0),("fire",2440,640,"Works to the surface: its furnace",0),("fire",3045,215,"The Last Hearth: all seven",0)]
BOSS=[ # name,size,x,y,text,state
("The Snowman","small",1110,575,"It only moves when you are not looking. First it just follows you, over the roof of the children's den too. Once it has, it means to keep you. Then your flare cracks it, and it is not snow in there. That one comes when you are looking. It leaves a coal: your flare reaches further. And look what it was making, and where that gets to.",0),("The Weathercock","small",1785,440,"It still turns, and wherever it points the wind goes.",2),("The Scarecrow","small",2690,560,"Left to keep things off the grass. It was very good at it.",2),("The Soup Kettle","small",2968,520,"It boils over in turns. You keep the lid on.",2),("The Counting Clock","small",2530,410,"It strikes, and you are where you were that many beats ago.",2),("The Ice Saw","small",1690,1170,"It cuts the floor you are standing on, along a line it draws first.",2),("The Pit Pony","small",2130,1480,"Blind, and pulls what you stand on. It goes by your light.",2),
("The Miller's Dog","big",2320,560,"Tied up, and then not. You give it what warmth you have.",0),("The Quilt","big",1720,800,"Forty households sewed it. It tucks you in, comes apart, and sews itself to the room.",0),("The Stoker","big",2380,1000,"A shift, then the belts, then the inside of its furnace.",0),("The Night They Come","big",2585,905,"At the fourth great hearth you light, whichever that is. They come, and look at you, and put it out. Something was standing behind them.",0),("The Great Bell","big",1290,480,"The whole tower is the bell, and you are inside it when it swings.",2),("The Gardener","big",2420,500,"It covers everything it loves against the cold. That is you, now.",2),("The Ferry","big",2010,700,"It crosses the lake bed with nobody aboard, and wants its fare.",2),("The Schoolbell and its class","big",1468,560,"One: coats. Two: hands. Three: nobody cries. What the bell strikes, they do. Get the coats home to their pegs and it hangs low enough to reach; then ring it four times.",0),("Somebody Listening","small",1215,968,"It has no eyes. It comes up wherever it last heard you, so be heard, and be somewhere else. Stand still and it cannot find you, until the wood takes hold of you. It gives you the spade.",0),("The Bridge","big",950,690,"It has been trying to reach the other side ever since it broke. You stand on it, and it holds on to you. Help it across, and it lies over the Lamp Road again.",0),
("What Holds Up the Lake","epic",1935,800,"The pillars of the Long Drip are its shins. It got in under the ice so that nobody would fall through, and nobody told it that they had gone. It wakes at the fifth great hearth, for whoever stands on one of its knees: warm those, then its hands, then climb those hands to its heart. Whoever falls, it catches. Then it sits down, and the floor of the lake comes down in pieces that can be stood on; and its hand carries you up from the bottom of the drip.",0),
("The Last Cart","epic",205,1000,"Down the whole Salt Road, on it, under it and in front of it.",2),("What Is Left of the Light","epic",125,1290,"It stops going round, and looks. Behind one of its iron panes it cannot see you, and no fire gets past one either: step out, feed it, and get back in the dark. Each time there is a pane less.",0),("The White","epic",2960,1430,"Everybody nobody remembers, standing on each other's shoulders: a hand. It takes the fire, the music, your dash and your leap, one finger each. Get out of its way, wait until it lies down, and warm the finger that glows. In the end it takes you, and there is only the flame left to find them all with.",0)]
HEARTH=[(2968,475,"The Crossing: one of the seven",0),(1590,1110,"Glass Hollow: one of the seven",0),(1905,1185,"The Long Drip: one of the seven",0),(2585,960,"The Cold Works: one of the seven",0),(2345,575,"The Icebound Mill: one of the seven",0),(2080,712,"The Lake Bed: one of the seven",0),(545,585,"The Keeper's hearth",0),(1575,590,"Hearthwick, the first",0),(1690,590,"Hearthwick, the second",0),(1765,420,"Hearthwick, up in the roofs",0),(1838,585,"The great hearth in the hall: one of the seven",0),(1770,825,"The stove in the Undercroft",0),(2560,1030,"The furnace in the Works",0),(3050,180,"The Last Hearth",0)]
KEEP=[(560,470,"Mittens",0),(1060,590,"The lamplighter's pole",0),(1232,410,"The tongue of a bell",0),(1625,430,"A recipe",0),(1663,628,"A child's drawing",0),(1800,430,"A rope",0),(1560,565,"A loaf",0),(2140,725,"A looking-glass",0),(2640,590,"One boot",0),(1640,1200,"A lantern",0),(1600,900,"A candle",0),(1665,935,"The forty names",0),(1528,600,"A box of matches",0),(2850,580,"Some knitting",0),(1385,605,"A wooden hare",0),(1180,860,"Things to do, in a child's hand",0),(1484,570,"A little bell for your coat: it rings when something hidden is near",0),(1090,570,"Lamp oil: a bar more for the lantern",0),(1945,625,"Lamp oil: a bar more for the lantern",0),(1736,650,"Lamp oil: a bar more for the lantern",0),(1804,634,"Lamp oil, with the toys, off the side of the well: a bar more for the lantern",0)]
HOUSE=[(620,500),(735,560),(800,590),(1030,560),(1140,560),(1215,520),(1330,590),(1390,520),(1495,590)]+[(1535+i%6*62,500+i//6*46) for i in range(12)]+[(1960,590),(2190,600),(2250,520),(2340,510),(2500,480),(2600,590),(2700,510),(2800,530),(2975,410),(2915,440),(1800,1110),(2400,860),(2500,860),(2630,1040),(2350,1440),(2560,1420),(290,660),(200,1090),(300,1330)]
assert len(HOUSE)==40,len(HOUSE); assert len(BOSS)==21
DROP=[(1885,925,90,"The floor ends, and the ice breaks behind you",0),(2110,655,90,"Through the thin ice, to the Lake Bed",0),(2215,745,90,"Down the spout, into the middle of the world",0),(2592,470,65,"The Watch's edge breaks off, and you with it",0),(2700,505,180,"The mountain's last breath, all the way home",0),(700,1130,155,"The river takes you to the sea",2)]
PATH=[[540,560],[700,575],[860,560],[1000,565],[1150,570],[1300,560],[1460,570],[1610,560],[1880,575],[2060,560],[2230,560],[2410,560],[2520,520],[2700,500],[2870,560]]
PATH2=[[1610,560],[1610,700],[1580,810],[1720,840],[1830,890],[1905,890]]
OPEN=[("A red glow",[[1925,890],[2250,960],[2380,940]],2175,935),("Green light",[[1925,890],[1880,1165],[1700,1130],[1500,1120],[1350,930]],1480,1050),("Ice, shining",[[1925,890],[1900,1170],[1740,1160]],1790,1160),("A dark shaft",[[1925,890],[2040,1240],[2070,1400],[2130,1470]],2060,1300),("Lamplight",[[1925,890],[2140,840],[2190,700],[2190,590]],2140,800)]
STOPS=[(560,555,"Keeper's House","You wake up in her hearth. The road starts at the door."),(800,570,"Lamp Road","The flare. You see the Gorge under the broken bridge, and cannot go down."),(1290,560,"Bell Wood","Quiet on the way in. It wakes up once the village has its first hearth."),(1650,545,"Hearthwick","Its fires. When every one of them is lit, the way east opens. The well is frozen over."),(2080,560,"Still Water","Out over the ice. Lights are shining, a very long way below you."),(2655,520,"Off the Watch","Its edge breaks and you fall into the hollow where the mountain slept. There is no climbing back."),(2850,540,"First Frost","The dash. Break the ice in the cave just west of here, and the mountain's last breath carries you home over the hollow. Then it is on through the ice, to the village."),(1660,800,"Undercroft","Down the frozen well, with no way back up it. The Quilt has the claws, and the claws are the way out, through a low, dark tunnel."),(1925,890,"The world opens","The floor ends. You fall onto a ledge in the biggest room in the game, the ice breaks behind you, and the music starts. Nothing attacks. Five ways lead on, and you can see all of them. One holds the second spark, which takes you back up the shaft to the village.")]
def names():
    at={"keeper":(585,425),"road":(930,465),"gorge":(950,1108),"bells":(1300,350),"school":(1467,422),"wick":(1700,360),"still":(2060,482),"mill":(2280,372),"glass":(2405,425),"watch":(2528,232),"lay":(2730,455),"frost":(2866,640),"crossing":(2905,318),"peak":(2990,72),"salt":(430,890),"harbour":(215,1435),"river":(600,1190),"buried":(1290,1015),"undercroft":(1700,962),"drip":(2065,1010),"lakebed":(2075,772),"hollow":(1700,1262),"works":(2490,1095),"seam":(2330,1570),"under":(2960,1210),"core":(2690,838)}
    small={"school","glass","frost","lakebed","crossing","mill","keeper"}
    return [dict(id=k,name=A[k][0] or "The river",x=at[k][0],y=at[k][1],plan=A[k][3],under=1-A[k][4],small=k in small,colour="#%02x%02x%02x"%tuple(COL[k]),box=[min(b[0] for b in A[k][5]),min(b[1] for b in A[k][5]),max(b[0]+b[2] for b in A[k][5]),max(b[1]+b[3] for b in A[k][5])],boxes=A[k][5],text=TEXT[k][0],hint=TEXT[k][1],hearts=C.get(SLUG.get(k),{}).get("hearts",0)) for k in A]
D=dict(areas=names(),powers=POWERS,locks=LOCKS,boss=BOSS,hearth=HEARTH,keep=KEEP,house=HOUSE,drop=DROP,path=PATH,path2=PATH2,open=OPEN,stops=STOPS)
# Nothing of the world is in the page itself, or asked for, until whoever is there has said that they want to know.
import pathlib
WEB=pathlib.Path(P).parent.parent/"site"/"map"
WEB.mkdir(parents=True,exist_ok=True)
page=open(P+"/page.html").read()
def put(a,b):
    global page
    assert page.count(a)==1,(a,page.count(a)); page=page.replace(a,b)
page=re.sub(r'<meta name="claude:search"[^>]*>','<meta name="robots" content="noindex">\n<link rel="icon" href="data:,">',page)
put("</style>",GATE_LOOK+"</style>")
put("<body>","<body>"+GATE)
put("<script>\n{\nconst D=/*DATA*/;","<script>\nconst start=D=>{")
put("}\n</script></body>","};\n"+GATE_OPENS+"</script></body>")
put('src="map.webp"','data-src="map.webp"')
(WEB/"index.html").write_text(page)
(WEB/"world.json").write_text(json.dumps(D,separators=(",",":")))
