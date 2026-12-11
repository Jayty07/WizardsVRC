# Building the world yourself

Everything that makes up the explorable world is **data you edit in the Unity Inspector**. Nothing is hard-coded anymore:

| What | Asset | Holds |
| --- | --- | --- |
| Monsters | `Monsters.asset` (Monster Catalog) | id, name, school, level, **rank**, **elite** / boss flag (shown in the duel as "Rank 2 <school icon>", plus "Elite" or "Boss"), creature type, health, **spell list**, XP, gold, drops, body size/colour |
| Zones | `Zone_*.asset` (Zone) | the layout as a text map, **battle ring spots**, **patrol routes**, NPCs, quest points, **landmarks** (school halls, gates, shops...), colours. One zone is the **castle hub**. |
| Quests | `Questline_*.asset` (Questline) | quests with steps, rewards, prerequisites, givers and dialogue; each questline is a **storyline** |
| Worlds | `World_*.asset` (World) | a world's **goal**, the quest that sets it out, its **10+ storylines** and its **finale** |

All of them live in **`Assets/WizardsVRC/WorldData/`**. They are plain text files, so git versions them like code.
Rebuilding the scene never touches them.

## Saving your work between versions

1. Edit the assets in the Inspector. Unity saves them when you press **Ctrl+S** (or File > Save Project).
2. Commit the folder, **including the `.meta` files**:
   ```
   git add Assets/WizardsVRC/WorldData Assets/WizardsVRC/WorldData.meta
   git commit -m "Add Tidewatch Docks"
   git push
   ```
3. On another computer (or after pulling), run **WizardsVRC > Rebuild MainWorld Scene** and your world is rebuilt from the data.

The first rebuild creates the folder with the defaults: the monsters, the **Starfall Castle hub**, **Sunpetal Gardens**
(the gentle first street), the maze-style **Lantern Row**, and their questlines. Commit it once so it's in the repo from
then on.

A folder made by an older version is **upgraded once** on the next rebuild: the hub, Sunpetal Gardens, the tutorial
questline and the new monsters are added, and Lantern Row moves later in the story (Lv 4-6). Only values that still hold
the old defaults are changed, so your edits are kept (a hub still on the previous default layout becomes the round
hub; an edited one keeps its map and just loses the old testing chest). `WorldDataVersion.txt` records that the upgrade
ran; commit it too.

## The workflow

1. **WizardsVRC > World Data > Open World Data Folder** and click an asset to edit it.
2. Each inspector shows live checks (red = will break, yellow = probably a mistake).
3. **Rebuild MainWorld Scene** (button at the bottom of every inspector, or the WizardsVRC menu).
4. Press Play (ClientSim) or Build & Test to walk around.

Menu items: **WizardsVRC > World Data > New Zone / New Questline / Validate World Data**.

## Zones (streets, dungeons)

A zone is drawn as a **text map**. Each character is one square cell (`Cell Size` metres, 8 by default). North is the top.
In the inspector you can **paint** on the coloured map preview with a brush, or open *Edit map as text*.

```
#  building (solid, random height, lit windows)   =  low wall (solid)   ^  tree (solid)   ~  water (solid)
.  road                                           ,  grass / courtyard  S  entrance (spawn + door back to the castle)
1-9  battle ring spot for encounter 1-9
a-i  patrol route for encounter 1-9 (a = 1, b = 2 ...)
any other symbol: an NPC, point or landmark from the zone's lists
```

Rules the checks enforce:

- Exactly one `S`. Every open cell should be reachable from it.
- **Ring spots need open space**: a duel ring is about 19 m across, so keep the 8 cells around a ring digit open
  (a 3x3 plaza). The check tells you which wall is in the way.
- A **patrol route** is a 1-cell-wide **line** (monsters walk to the end and back) or **loop** (they walk round and round)
  of its letter. Make it pass close to its ring.
- The outer edge should be `#`. It also gets an invisible wall.

Roads and plazas are cobbled with a kerb where they meet lawn, lawns are grassy, and the ground textures tile at a fixed
size whatever the cell size. The zone's **Texture Style** picks a set of 64x64 PS1-style textures for its paving, lawns,
walls, buildings, roofs, low walls and trees: *Town* (cobbles, timber-framed plaster), *Garden* (flagstones, hedges),
*Docks* (board-walled sheds), *Forge* (brick), *Forest* (dirt paths, leaf litter, hedges) or *Keep* (flagstones, big stone
blocks). The zone colours tint them. They're made by `Tools/make_street_textures.py` (`Textures/Terrain`, `Textures/Street`):
change a function there and run it again to repaint them.

Water that reaches the map's edge carries on to the horizon (a sea past that edge), so a harbour or lake shore can open
onto the water: put `~` right up to the edge instead of `#`.

### Heights (terraces, sunken plazas, ponds)

Each zone has a **Height Map** under the map (*Edit map and height map as text*; *Start a flat height map* makes one): one
character per map cell, **0** = ground, **1-9** = raised that many steps, **a-e** = sunk 1-5 steps. **Height Step** is the
size of a step (1.5 m by default). The builder then:

- raises or lowers every cell, with **stone retaining walls** wherever the ground changes height;
- adds **stairs** (with stone cheeks) wherever two *paved* cells (road, plaza, an NPC's or point's cell...) meet at different
  heights, up to **2 steps** apart. Lawns, trees and water never get stairs, so a raised lawn is a wall you can't climb;
- caps every drop with a **coping** stone, or a waist-high **parapet** along paths more than 2.5 m above the ground below;
- fills **water** (`~`) a little below its lowest rim, with a railing (or an invisible fence) round it. Paint the
  water's cells lower than the ground round it for a proper pond. Water painted at more than one height (a stream
  down a hillside) is filled a level at a time, with a sheet of falling water down each step; a deeper middle with no
  lower bank is simply filled to the level of the water round it;
- carries water that reaches the **map's edge** on out to the horizon at its own level. If more than 30% of a side's
  outermost row is water, that side is *on the sea*: no land is built beyond it and the sea runs the whole length of
  it, behind the buildings on the rest of that edge too. So a harbour wants its water painted right up to the edge,
  not fenced in by a row of `#`;
- closes the map's **outer edge** with a plain wall from the ground down to the slab under the map.

**Corner Radius** (metres, 0 = square) rounds the map's corners: outer corners of raised ground are rounded off, inner
corners (a sunken plaza's corners, a pond's banks) curve in, and so do the corners where paths meet lawns, with the
kerbs, copings and railings following the curves. Corners right next to stairs stay square.

**Railings**: *Drops* puts iron railings (solid) along paths at the top of a drop and round ponds, and handrails on every
staircase. *Drops And Paths* also lines paths with low railings where they meet lawns (you can walk through these).
*None* leaves just the copings.

Lawns up on a hill or down in a sunken garden can be pure scenery (nothing has to reach them); only paths, NPCs and points
must be reachable from `S`.

Keep buildings, fountains and battle-ring plazas on one height each (the checks warn otherwise). The checks also warn
about a **strip one cell wide at a height of its own** (three or more walkable cells with a step along both sides):
it is nearly always a height map that no longer matches the map above it, and it builds as a ledge along a wall or a
trench across a room. The map preview shades
cells by height, with white edges where stairs join and black edges where walls drop; red tint still means "can't be
reached from S".

### Making it feel like Wizard101

Every default street follows the checklist in the *WizardsVRC Level Design Guide*:

- **One long road that winds and forks but never loops.** The street is a spine of 4-5 legs, 5 cells wide, bending at
  right angles from the entrance to the boss at the far end, 300-450 m of walking (about two to four minutes). One or two
  side branches fork off it and end in dead ends. No road comes back round a block to meet itself, and nothing leads back
  to the tunnel: the end and every dead end are well away from the entrance.
- **Fights on the road, sidewalks along the walls.** Put each encounter's ring digit on the road's centre line and its
  patrol (a 1-cell line of its letter) on along the centre line from 2 cells past the ring, so the cell either side of the
  patrol (the verge along the walls) stays clear. No patrol cell may touch a wall, even diagonally, and nothing fights
  within 3 cells of the entrance. Extra ring spots in a street only form near patrols and painted rings, so a fight never
  starts on the verge.
- **Every quest spot reachable without crossing a patrol or a ring's plaza.** NPCs, quest points and caches go on the
  verges, in little alcoves off them, or in the side branches.
- **About 6 to 8 rings** (one painted digit per encounter), each street's monsters one family, each street a little
  darker and moodier than the one before it in its world (fog and sky).
- **The boss behind a door at the end.** The boss's ring digit goes in the plaza at the end of the spine; its tower
  stands there (see *Boss towers*), tall enough to see from the entrance.
- **Every dead end pays off**: a quest NPC or point, an Explore point, a minor boss's ring, or a treasure cache (the Cache
  landmark, usually `$`).
- **A dungeon is its own place.** It gets a *Dungeon Look* instead of street dressing: one theme and one twist nothing
  else in its world shares, its own landmark, and a set piece behind the last boss (see *Dungeon looks* under
  *Dungeons*).

### Battle rings (where fights happen)

Each **Encounter** in the zone's list links a ring digit to a fight:

| Field | Meaning |
| --- | --- |
| Ring Symbol | `1`-`9`. Put the digit on the map once, or several times for several possible spots. |
| Roster | monster ids in the fight; the first takes the boss seat (max 4) |
| Wanderers | how many monsters walk the patrol route (`a` for ring 1, `b` for ring 2...), up to 10, spread evenly along it |
| Patrol Speed | walking speed in m/s |
| Respawn Seconds | how long the patrol is gone after a fight |
| Scale With Party | spawn only the first monster plus one per wizard (bosses with adds) |
| Max Fights | how many duels the group can have going at once, each in its own ring (1-4, default 2) |
| Even Fight | for new players' areas: the fight starts with **only the monster that was touched**. Each extra wizard who joins lets one more patrol monster join when it reaches the circle (or, with no patrol monster left, the next roster monster at once); any other patrol monster that reaches the circle **fades away** until it respawns. The rest keep patrolling during the fight. On in the castle practice ring and all of Sunpetal Gardens |

Rings aren't tied to an encounter: the digit is the encounter's home (its patrol letter, and what it circles with no
route), and every ring spot in the street is shared. When a monster comes within reach of a wizard, the fight forms at
the **free ring spot nearest the wizard** (one no other encounter is fighting on; in a dungeon, a spot inside it), like
Wizard101's duel circles: the monster walks over to its seat, nearby wizards are pulled in, and the first round waits
about 3 seconds (`BattleManager.startGraceSeconds`) so everyone starts together. A wizard who walks into a fight later
sits out the round they arrive in and can't be targeted until they're in. **A fight starts with only the monster you ran
into** (run into two at once and both come). Only it leaves its patrol (it comes back *Respawn Seconds* after the fight);
the rest keep walking. A patrol monster that wanders into the circle during the fight takes a free monster seat and joins
from the start of the next round. The fight's limit is the encounter's roster size **plus one for every extra wizard**
(four seats at most): Lantern Row's two-monster groups can grow to three monsters for two wizards, four for three. With
no seat free it walks on through, out of sight. **Boss fights** (the encounter's first monster is a boss) go by party
size instead: a solo wizard fights the boss alone, two wizards fight the boss and one follower, and so on (followers
repeat if the roster runs out, never a second boss); a wizard who walks in mid-fight brings one more follower. This holds everywhere there's a boss: the
streets, the boss towers' top floors, the Kraken and the boss arena. Running into one of them
while the group is fighting pulls you into the group's fight if its ring is close (about 30 m) and has a free seat, and
the monster you ran into joins that fight with you (if a monster seat is free; in an even fight, if a wizard is
unmatched). Otherwise you start a new duel with it at the nearest free ring, up to *Max Fights* at once. Other players
can also walk into a circle and fill free seats, even mid-fight. After a fight you
stay where you are; defeated wizards go back to the zone's entrance.

### NPCs

| Field | Meaning |
| --- | --- |
| Symbol | map character (one cell) |
| Key | name quests use (`Tilda`) |
| Display Name, colours, beard | how they look |
| Facing | degrees (0 = north), or -1 to face the road |
| Default Dialogue | what they say when no quest needs them (one line per row) |
| Voice Prefix | optional voice clips `Audio/Voice/<prefix>_00.wav`, `_01`...; left empty, idle lines use `npc_<key>_NN.wav` (quest steps: `q<quest>_s<step>_NN.wav`, offers: `q<quest>_offer_NN.wav`) |
| Show From Quest | only there once this quest is started or done (-1 = always), e.g. the Herald who arrives for the finale |
| Hide After Quest | gone once this quest is done (-1 = never), e.g. Selwyn the spy after he flees |

NPCs show a floating **!** when they have a quest for you and **?** when one of your quests wants you to talk to them.

### Points (quest objects)

| Kind | What it does |
| --- | --- |
| Interact | click it; advances *Interact* steps with this key (relight a lamp, pick up a cog) |
| Explore | walk into it; advances *Explore* steps (reach the tower, find the cat). *Trigger Size Cells* sets how big |
| Decoration | scenery, and a guide-arrow target |

Looks: StreetLamp (lights up when used), GlowingItem (disappears when picked up), Crate, Signpost, None, and Dustwind's
props (mostly for Decoration points): Barrel, Wagon (a cattle car), Stagecoach, OreCart, WaterTower, Windmill, Rails,
Gravestone, StandingStone, DrillRig, Locomotive and WaterPump. **Rails** lay track toward every neighbouring cell with the
same symbol (straight runs, corners and junctions); a Wagon or Locomotive next to rails lines up with them and sits on
track.
Several cells with the same symbol make several of them (3 lamps = 3 `L`s); a step's count says how many are needed.

### Landmarks

Buildings and fixtures, mostly for the hub. Add one to the zone's **Landmarks** list with a map symbol, then paint it.
Buildings fill the block of cells you paint and put their door on the side facing the map's centre (at their own height),
or on the side you pick with **Door Side**; fixtures take one cell. **Door Side Centre** turns the building to face the
map's centre (for buildings round a circle): it is as big as fits in its block at that angle, so paint the cells it
stands on (a rotated square) and the paths up to its door.

| Kind | Where | What it builds |
| --- | --- | --- |
| School Hall | hub | a walk-in hall in the school's colours with a full **classroom** inside (desks, chalkboard, banners, the school's props) and its **professor** (Talk / Learn Spells) at the front. One per school. |
| Keep | hub | the Headmaster's tower; its door leads to the Headmaster's office (where new characters start) |
| Fountain | any | basin with the Starfall Crystal (solid) |
| Library, Tower, Statue | any | scenery buildings (Library and halls are solid blocks with a door) |
| Shop Stall | any | a market stall per cell |
| Gazebo | any | a walk-in gazebo |
| Shop | any | a timber-framed shop or house filling its block: door, striped awning, shop windows, a hanging sign and its **Label** over the door (scenery) |
| Waterfall | any | paint it on the high side of a drop with water (`~`) below: a stone spring, a channel, the falling water (PSX waterfall shader), foam and spray |
| Tavern | any | a **round, walk-in tavern** filling the circle inside the block you paint (about 8 x 8 cells; a fountain, NPCs and points may stand inside the block). Doors north, west and south; inside a curved bar to the east with stools, taps, bottle shelves, kegs and a **bell that brings every mug back**, round tables with stools and candles, a **stage** (curtains, coloured lights, instruments) with a **jukebox**: a synced video player whose screen hangs over the curtains and whose music is **only heard inside the tavern** (it fades as you walk out of a door). It starts the default song (`TavernDefaultSong` in `WizardsVRCSceneBuilder.Jukebox.cs`) when an instance opens; on the lectern at the stage's west end anyone can paste a YouTube link and press Play (it plays for everyone), go back to the default song or pause, and each player can mute it or change its volume for themselves, a **hearth** with log seats, a **mirror** each player switches on for themselves, hanging lanterns, and a conical roof open over the middle. Every seat is a VRCStation (click to sit); the mugs are pickups synced for everyone. Paint an NPC anywhere in the tavern's block and they stand behind the bar as its barkeep. |
| Street Gate | hub, town | a **tunnel** to **Target Zone** (no portals): a stone mouth (on a round castle, a gatehouse in the curtain wall at the cell's bearing; otherwise at the back of the cell) leading into **mountains**, with a sign; with **Required Quest** its portcullis stays down (showing **Locked Hint**) until that quest is done. The street gets the matching tunnel behind its `S`. See *Travel and the sky* |
| Arena Pad | hub | the boss arena teleporter (also lockable with Required Quest) |
| Backpack Pedestal, Notice Board | hub | the book pedestal, and the Change Character / Backpack board (Bank Chest, the old testing chest, is no longer built) |
| Duel Circle | hub, town | the **duelling circle** for PvP: paint a round block about 6-7 cells across, all at one height. A mosaic floor, Blue and Red team banners, braziers and a sign with the countdown. Stepping in starts a 15 s countdown; everyone inside when it ends duels in two teams (see the README) |
| Saloon | town | Dustwind's **Western saloon** filling its block (about 4 x 5 cells of 6 m or more): a long two-storey timber hall with a painted false front, a porch with hitching rails and a trough, batwing doors, a long bar with a brass foot rail, stools, sarsaparilla mugs and the **mug bell**, bottle shelves and the **mirror** behind the bar, checker tables, a stage with a **player piano** (its keys move while the jukebox plays) and the **jukebox** screen on the back wall (Big screen drops it down; heard only inside), a pot-belly stove with the stylized **fire** and log seats, wagon-wheel chandeliers, and balcony galleries up a staircase with benches looking down on the stage. NPCs painted in its block stand behind the bar |
| Train Depot | town | a platform and ticket booth with the station's sign: click the window for the railroad timetable (see the README). Streets of World 2 on get a **whistle stop** by their `S` automatically |
| Bounty Board | town | the wanted-poster board (Dustwind's bounties, from level 17) |
| Cache | streets | a **treasure cache**: a chest on a plinth with its back to the wall and a glint over it (one per painted cell). Click it for some gold (about two or three of the street's fights' worth); it's empty only for you and fills again after 20 minutes. Put one at the end of each side branch. **Label** = its name (blank = picked for the street's world) |
| Health Orb, Mana Orb | any | a floating red / blue orb **starts** on every cell you paint and then drifts round the area on its own wandering loop (to a few random places within about 10 cells and back, along walkable ground). Streets also get about one of each kind per 110 walkable cells without painting any. Walking into one restores 25% of your health / mana (at least 10) if you need it; it vanishes for you only and comes back after 30 s, further along its loop |

### The castle hub

Tick **Is Hub** on one zone and it becomes Starfall Castle: it's built at the castle's place (Height is ignored), `S` is
where players arrive, and its **Street Gates** are the way into the other zones (so those zones need no door position).
**Castle Style** turns the map's edge into castle walls with towers on an island in the sea; with **Round Castle** the
island and the curtain wall are round (the wall runs a cell and a half inside the map edge: paint `#` from about there
outwards; the map's corners past the circle are left out). When the hub has a School
Hall for all seven schools, every hall is a walk-in classroom with its professor inside and the keep interior is just the
Headmaster's office; otherwise the old indoor Hall of Schools is used. Without a hub zone the old hand-made castle is built.

The default hub (72 x 72 cells of 4 m) is laid out in rings round the middle, like Wizard101's Ravenwood:

```
                           OBSERVATORY HILL (+4)   HEADMASTER'S TOWER on the north terrace (+3, landing +2)
                                                   X waterfall into the pond (0), cards and pets shops
     Bazaar: stalls, Pell,           Library  |  Storm
     hats / wands / potions    Death          |          Ice
                         ======== inner ring road, gardens (+1) ========
  R  west avenue (School Green)   SUNKEN ROUND PLAZA (0): the Crystal Tap   east avenue: Training Grounds
                                  round the Starfall fountain, Mabel the     (H, ring 1, patrol a), Z arena pad
                                  barkeep; S arrival, P, N and A outside
     inn, bakery,              Fire           |          Life
     GAZEBO GARDEN (+2)              Myth     |     Balance        DUELLING CIRCLE (+2, &)
                         ===== outer ring road (+1), red + / blue * orbs on both ring roads =====
                                       south avenue to G
```
R and G are the tunnels to Lantern Row (end of the west avenue, past the Bazaar) and Sunpetal Gardens (end of the
south avenue), each through a gatehouse in the curtain wall into a pair of snowy peaks.
Ground level is 1 (1.5 m); every hall, the library and every shop faces the centre (Door Side Centre). Corner Radius
1.8 m, Railings *Drops And Paths*, Round Castle on.

The story order the defaults set up (nothing with real monsters until the castle tour is done):

| Save id | Quest | Teaches / unlocks |
| --- | --- | --- |
| 0 | The Prophecy (built in) | meet your professor at their school hall, report to the Headmaster |
| 8 | Finding Your Way | Gatekeeper Bramwell: explore the School Green, Bazaar and Training Grounds |
| 9 | Tools of the Trade | Quartermaster Pell: the backpack, equipment, potions (reward: healing potion) |
| 10 | The Spellbook | Librarian Wren: cards, pips, accuracy, the deck page (reward: mana draught) |
| 11 | First Duel | Duel Master Holloway: the practice ring against training dummies that never attack. **Opens the Sunpetal Gardens gate.** |
| 12 | Out Into the World | Bramwell sends you to Gardener Moss |
| 13-15 | Weeds in the Garden, Pest Control, The Briar Heart | Sunpetal Gardens (Lv 1-3), boss Old Briarwick (attack, blade, and Mend as his only heal). **15 opens the Lantern Row gate and the boss arena.** |
| 2-7 | Lantern Row | now Lv 4-6, after the gardens |

### Placement

Each street zone is built at its own **Height** (600, 700, 800...; at least 100 apart) so zones never overlap the castle
or each other. When the hub has a Street Gate for a zone, its tunnel is the way in. Otherwise (not recommended) a **door
in the castle** is placed with *Hub Door Position / Yaw* (Hub-local coordinates; select `Hub` in the built scene to find
a spot), and *Hub Return Position* is where you appear when you come back.

### Travel and the sky

Nothing is a portal any more. Every street is reached on foot through a **tunnel**: from the castle's gate (a gatehouse
in the curtain wall) it bores into a pair of snowy **mountains** with a pass between them, turns twice, and comes out of
an identical tunnel in another mountainside right behind the street's `S`. Out of sight between the two bends you are
moved from one tunnel to the other (`TunnelPassage`, same spot, turned round), so you just walk on. The castle end has
a portcullis that stays down until the gate's quest is done. The street's houses keep clear of its tunnel and the map's
edge opens for it.

The world is laid out from the tunnels: the castle sits in the middle of the sea, and each street lies out along the
line of its tunnel from the castle's middle, **Horizon Distance** away (Zone > Sky), turned so its own tunnel points
home. Every area gets a skybox (`Materials/Sky_<zone>.mat`, PSX shader `PSXSkyline`) with a pixel-art skyline painted
on every rebuild (`Textures/Sky/Skyline_<zone>.png`) that shows the others **where they really are**: from the castle,
Sunpetal Gardens' flower hills over the southern pass and Lantern Row's lamplit rooftops over the western one; from a
street, the castle (round wall, towers, the halls' roofs, the keep, the tavern's cone and the Starfall Crystal's beam)
behind its mountains. A mostly green map is drawn as a garden isle (giant flowers in its Accent Colour), a built-up one as
a town (lit windows, a lantern tower). Far islands, the sea and clouds fill the rest. Each zone's **Sky Top / Horizon
Colour** and **Fog Colour** are swapped in as you arrive (Lantern Row is at dusk, Sunpetal Gardens in morning light).

**World 1's sun.** Every World 1 zone's sky has the great pixel-art sun and its solar winds (README, *The sun and the
solar winds*). You don't place it: it stands where the scene's light comes from, and takes its colours from the zone's
**Sky Horizon Colour** (a warm horizon gives a golden sun, a grey one a pale silver sun, a violet one a lilac sun).
**Sun Strength** (Zone > Sky) turns it down for a zone, or off at 0. Zones in other worlds don't have it.

Round the castle the sea rolls with long swells and whitecaps (`Materials/PSX_SeaSwell`) and surf breaks against the
island (`PSXSurf` shader, `Materials/PSX_Surf`).

### Music

Each zone can have its own background music. Put the file (`.mp3`, `.ogg` or `.wav`) in `Assets/WizardsVRC/Audio/Music`
and type its name without the extension into the zone's **Music Track** (Zone > *Music*), e.g. `Music_LanternRow`. Leave
it blank to use its World's **Music Track** (World > *Music*), or none. The track fades in over 2 s as you step out of
the tunnel into the zone's box and the old one fades out over 1.2 s, the same crossfade as the castle and combat themes.
It keeps playing in the zone's secret boss place, stops for the combat theme in a duel, and comes back where it left
off afterwards (tick **Music Restarts** to start it from the top each time instead). The zone's boss tower plays its
**Tower Music Track** instead (else the World's **Tower Music Track**, else the zone's own music), crossfading as you
step through the sigil and back; **Tower Music Restarts** starts it over on each visit. Zones that name the same file
share one track, so it carries on across them. The hub zone's Music Track replaces the castle theme (`Music_Hub_Temp`).
A World's **Dialogue Music Track** plays while one of its **Dialogue Music Speakers** is talking (the speaker name over a
cutscene line, or a tower leader's greeting), then the area's music comes back; World 1 and 2 use it for the Dominion
(`Music_Dialogue_Dominion`). Combat beats dialogue, dialogue beats the area. The rebuild log says how many tracks it
found; a missing file is a yellow warning naming it.

**Crediting a track.** While a track plays, a small line over the HUD, on the book's map and on the title stage says
which game it's from and what it's called. Add a line for each new file to `Assets/WizardsVRC/Audio/Music/MusicCredits.txt`:

```
Music_Zone_LanternRow = WildStar OST - The Weave
```

(the file's name without its extension, `=`, then the words to show). A track with no line plays uncredited, and the
rebuild log lists those.

Defaults as shipped: Sunpetal Gardens, Lantern Row, Tidewatch Docks, Kiln Street, Thornhollow Grove and Copperbottom Mine
each have a `Music_Zone_<Key>` track, World 1's towers share `Music_Tower_World1`, and the Dominion has its theme. Existing
world data folders get these on the v24 upgrade wherever the field is still blank.

### Performance (culling)

Every zone is culled on each player's own client automatically, so you don't have to do anything when you add one:

- **Areas you're not in are switched off.** The hub, the boss arena and every street zone are deactivated locally
  unless you're inside them: no rendering, no physics, no scripts. Teleports switch the destination on just before you
  arrive (`AreaCuller` in `Systems`). The Headmaster's office and the cutscene sets always stay on.
- **Nothing past the fog is drawn.** The camera's far clip is the fog end + 50 m (220 m by default).
- **Small props drop out with distance.** Lamps, windows, flowers, stalls, merlons and other props up to 3.5 m are grouped
  into 32 m chunks that stop drawing beyond the zone's **Detail Distance** (80 m by default, in the zone's *Performance*
  section). Big buildings, walls and trees stay until the fog. Anything scripts use (patrols, rings, NPCs, quest points,
  gates) is never grouped.
- **What's hidden behind buildings isn't drawn (hub).** The rebuild sets an Occlusion Area over the hub and bakes Unity's
  occlusion culling at the end (re-bake on its own with **WizardsVRC > Bake Hub Occlusion**; turn the automatic bake off
  with `BakeOcclusionOnRebuild` in `WizardsVRCSceneBuilder.Magic.cs`). Only big solid pieces (walls, roofs, rocks) hide
  things; glass, leaves, curtains and small props are occludees only. Classrooms, the tavern and everything behind a hall
  stop drawing when they're out of view.
- **Floating decorations cost no script time.** The hub's hovering crystals, gems and classroom curios run on Unity's
  own Animation component (shared clips in `Animations/Float`), set to stop while off screen; classroom motes pause off
  screen too, and the hearth fire only flickers while you're within 35 m of it.

- **Street dressing merges and culls like everything else.** The foliage, props and particles the builder scatters
  along a street (see below) are static pieces on shared materials: merged per 32 m chunk, hidden beyond Detail
  Distance, their particle emitters paused off screen and culled in chunks of their own.

Tips: keep zones at least 100 m apart in height (the checks enforce it), lower Detail Distance for dense mazes, and
lower `Lamp Density` if a zone has lots of lamps. The rebuild log says how many props were chunked per zone.

### The zone builder (a 3D editor outside Unity)

`Tools/zone_builder/zone_builder.html` is a page you open in a browser. It holds every default zone and lets you
paint its layout, raise and lower its terrain, mark the dungeon's parts and stand set pieces, watching a 3D block-out
beside the 2D map. It runs the main rules above as you paint (rings open and flat, everything reachable from `S`,
walls where stairs cannot go, one-cell strips, sides on the sea, the boss ring).

- **Copy map text** and **Copy height map text** paste straight into a zone's *Edit map as text* and *Height Map*.
- **Copy zone brief for Claude** copies everything, set pieces and notes included, to hand over for the art pass.
  Set pieces are requests in the brief; the game's builders do not read them by themselves.
- The 3D view is a block-out (boxes for buildings, steps for stairs, flat water), not the built scene.
- It keeps your work in that browser. **Reset zone** goes back to the game's version.

After changing the default maps, run `python3 Tools/make_zone_builder.py` to rebuild the page from them.

### The geometry audit

The last step of a rebuild, just before the scenery is merged, looks over everything that was built
(`WizardsVRCSceneBuilder.Audit.cs`) and writes one Console entry that starts `[WizardsVRC Audit]`. It covers every
zone, your own edits to the world data included, but not objects in **My Changes**.

| It finds | What it does | In the log |
| --- | --- | --- |
| **Z-fighting**: two blocks of different materials with a face each in the same plane, overlapping, so the surfaces flicker through each other | moves the smaller block 1 cm out along that face | `z-fight: <object> at (x, y, z) lay in one plane with <other> over N m2 (facing up); moved out.` |
| **Buried signs**: an upright banner, flag, sign, poster, plaque, emblem, window or slit (a thin block or a quad) whose face is inside a solid block or an upright tower or pillar | moves it out through the nearer face onto the surface; deeper than 1.2 m it is left and reported | `buried: <object> had its face inside <solid>; moved N cm out to (x, y, z).` |
| **Floating scenery**: a group of static pieces, one of them 8 m3 or more, that touches neither the ground, water, a floor nor anything standing on those | nothing: it lists them, largest first | `floating: <object> at (x, y, z), W x H x D m, with N other piece(s): its foot is at Y m...` |

The first line gives the totals, including what it left alone on purpose: pairs of the same material (they shade
alike), undersides (nearly always blocks standing side by side on the ground) and very large blocks. Each kind lists
its first 40 objects by path (`Zone_X/Layout/House/Window`), which is enough to find them in the Hierarchy before the
merge, or in the builder by name.

What to do with it: nothing, if the numbers are small, because the mends are already in the scene. If the same object
turns up in every rebuild it is worth putting right where it is built (move the block or the sign by the distance
the log gives). The floating list is for looking at: some things are meant to hang in the air and their names are not
all known to the audit (it skips clouds, stars, chandeliers, beams of light and the like).

What it cannot see: rounded shapes and terrain meshes (for the first two checks), and whether anyone can see the face
at all. Sudden drops and water at the wrong height come from the maps: the height checks above cover those.

### Street dressing (foliage, props, particles)

You don't place these: every rebuild scatters them for you, the same way each time, to suit the zone's Texture Style.
What you control is the zone's **Street Dressing** (under *Look*): 0 leaves the street bare, 1 is the usual amount, 2
is twice as thick. The log line `dressed with N props and plants` says what a zone got.

What the map gives it to work with:

| On the map | What grows or gathers there |
| --- | --- |
| `#` next to road or lawn | Props against the wall, things on its face (ivy, lanterns, flower boxes under windows), a bigger piece where two walls meet in a corner, a string of lanterns or pennants where two buildings face each other across one or two cells |
| `,` lawn | Grass tufts, flowers, bushes, rocks; a flower border where it meets a path |
| `^` tree | A fuller crown, roots, plants round the trunk, leaves or petals drifting down |
| `=` low wall | Rounded mounds and planting along the top, greenery spilling down the side, props at its foot |
| `~` water | Reeds and rocks at the banks, lily pads, mist; mooring posts, fenders and buoys at the docks |

So to make a corner feel busier, give it walls to lean things on: a courtyard of `#` round a patch of `,` with a `^`
fills up on its own. It never puts anything on or beside `S`, an NPC, a point or a landmark, on stairs, on a doorstep or
in a dungeon, and near a ring spot it sticks to low greenery and the walls, so you don't need to leave room for it.

### Items (World 1)

World 1's gear, potions and decks are generated by `Tools/make_items.py` into `ItemDatabase.cs`. Every gear stat comes
from one budget: what a full set of the seven gear slots adds at a level, split between the slots by what each is for.

| Full set at | Health | Mana | Damage | Resist | Accuracy | Critical | Block | Pierce | Power Pip |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lv 1 | +60 | +7 | +3% | +3% | +2% | +2% | +2% | +2% | +0% |
| Lv 4 | +110 | +10 | +6% | +4% | +4% | +3% | +2% | +1% | +4% |
| Lv 8 | +200 | +16 | +11% | +7% | +6% | +5% | +4% | +2% | +9% |
| Lv 12 | +320 | +24 | +17% | +10% | +8% | +8% | +6% | +3% | +15% |

- **Slots:** robes carry the most health, mana, damage and power pip; hats critical and accuracy; boots resist and block;
  wands damage, accuracy and pierce; athames pierce and block; amulets power pip and critical; rings block and resist.
- **School gear** (a wand at Lv 4, a hat at Lv 6 and a robe at Lv 7 for every school) leans into its school: Fire hits
  harder with less health, Ice is tougher, Storm hits hardest, Life has more mana and accuracy, Death pierces, Myth
  gets more power pips, Balance is even with more resist.
- **Quest rewards** are 12% above a shop item of their level and **boss drops** 25% above; both are unique (never sold,
  never random loot). Every World 1 boss drops its own piece.
- **Random loot** after a win (30%) is a shop item from 4 levels below you up to your level, or a potion of your tier.
- Item ids never change (they're in saves); rerun the tool after changing a budget.

| Id | Item | Slot | Lv | School | Stats | From |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | Apprentice Hat | Hat | 1 | Any | +10 Health, +1 Mana, +1 Resist %, +1 Accuracy %, +1 Critical % | Starter kit |
| 2 | Apprentice Robe | Robe | 1 | Any | +20 Health, +3 Mana, +1 Damage %, +1 Resist % | Starter kit |
| 4 | Apprentice Boots | Boots | 1 | Any | +15 Health, +1 Resist %, +1 Block % | Starter kit |
| 1 | Training Staff | Wand | 1 | Any | +1 Damage %, +1 Accuracy %, +1 Pierce % | Starter kit |
| 30 | Bone Athame | Athame | 1 | Any | +5 Health, +1 Damage %, +1 Block %, +1 Pierce % | Quest: First Duel |
| 50 | Copper Ring | Ring | 1 | Any | +5 Health, +2 Mana, +1 Resist %, +1 Block % | Quest: Weeds in the Garden |
| 60 | Apprentice Deck | Deck | 1 | Any | 20 spells, 4 copies | Starter kit |
| 10 | Minor Healing Potion | Potion | 1 | Any | +150 health | Shops, random loot |
| 11 | Mana Draught | Potion | 1 | Any | +12 mana | Shops, random loot |
| 40 | Moonstone Amulet | Amulet | 2 | Any | +15 Health, +2 Mana, +1 Critical %, +1 Power Pip % | Quest: Pest Control |
| 23 | Scholar's Hat | Hat | 3 | Any | +20 Health, +2 Mana, +1 Resist %, +1 Accuracy %, +1 Critical % | Shops, random loot |
| 25 | Silkweave Robe | Robe | 3 | Any | +30 Health, +4 Mana, +2 Damage %, +1 Resist %, +1 Accuracy %, +1 Power Pip % | Shops; Gloomfang (60%) |
| 24 | Traveler's Boots | Boots | 3 | Any | +25 Health, +1 Damage %, +1 Resist %, +1 Block % | Shops, random loot |
| 20 | Oakwood Wand | Wand | 3 | Any | +2 Damage %, +1 Accuracy %, +1 Critical %, +1 Pierce % | Shops, random loot |
| 51 | Ring of Warding | Ring | 3 | Any | +5 Health, +2 Mana, +1 Resist %, +1 Accuracy %, +1 Block % | Shops, random loot |
| 61 | Scholar's Deck | Deck | 3 | Any | 25 spells, 4 copies | Old Briarwick (40%) |
| 21 | Ember Wand | Wand | 4 | Fire | +2 Damage %, +1 Accuracy %, +1 Critical %, +1 Pierce % | Shops, random loot |
| 22 | Frost-Etched Wand | Wand | 4 | Ice | +1 Damage %, +1 Accuracy %, +1 Critical %, +1 Pierce % | Shops, random loot |
| 26 | Thunderhorn Wand | Wand | 4 | Storm | +3 Damage %, +1 Accuracy %, +1 Critical %, +1 Pierce % | Shops, random loot |
| 80 | Thornbriar Wand | Wand | 4 | Life | +2 Damage %, +2 Accuracy %, +1 Critical %, +1 Pierce % | Shops, random loot |
| 81 | Gravebone Wand | Wand | 4 | Death | +2 Damage %, +1 Accuracy %, +1 Critical %, +1 Pierce % | Shops, random loot |
| 82 | Fablewood Wand | Wand | 4 | Myth | +2 Damage %, +1 Accuracy %, +1 Critical %, +1 Pierce % | Shops, random loot |
| 83 | Sandglass Wand | Wand | 4 | Balance | +2 Damage %, +1 Accuracy %, +1 Critical %, +1 Pierce % | Shops, random loot |
| 31 | Silver Athame | Athame | 4 | Any | +5 Health, +1 Damage %, +1 Block %, +1 Pierce % | Quest: The Briar Heart |
| 41 | Sunstone Amulet | Amulet | 4 | Any | +15 Health, +2 Mana, +1 Critical %, +2 Power Pip % | Shops, random loot |
| 79 | Ashwick's Lantern | Amulet | 5 | Any | +20 Health, +3 Mana, +1 Critical %, +3 Power Pip % | Quest: The Snuffer's Tower |
| 117 | Traveler's Deck | Deck | 5 | Any | 27 spells, 4 copies | Shops, random loot |
| 28 | Gravewarden Cowl | Hat | 6 | Death | +30 Health, +3 Mana, +1 Resist %, +2 Accuracy %, +2 Critical % | Shops, random loot |
| 84 | Flamewarden Hood | Hat | 6 | Fire | +25 Health, +3 Mana, +1 Resist %, +2 Accuracy %, +3 Critical % | Shops, random loot |
| 85 | Rimeguard Hood | Hat | 6 | Ice | +40 Health, +3 Mana, +2 Resist %, +2 Accuracy %, +2 Critical % | Shops, random loot |
| 86 | Stormcaller Hat | Hat | 6 | Storm | +25 Health, +3 Mana, +1 Resist %, +1 Accuracy %, +2 Critical % | Shops, random loot |
| 87 | Briarleaf Hat | Hat | 6 | Life | +35 Health, +3 Mana, +1 Resist %, +2 Accuracy %, +2 Critical % | Shops, random loot |
| 88 | Fabler's Cap | Hat | 6 | Myth | +30 Health, +3 Mana, +1 Resist %, +2 Accuracy %, +2 Critical % | Shops, random loot |
| 89 | Equinox Hat | Hat | 6 | Balance | +30 Health, +3 Mana, +1 Resist %, +2 Accuracy %, +2 Critical % | Shops, random loot |
| 62 | Ironbound Deck | Deck | 6 | Any | 30 spells, 5 copies | Ashwick the Snuffer (40%) |
| 114 | Healing Potion | Potion | 6 | Any | +300 health | Shops, random loot |
| 115 | Mana Tonic | Potion | 6 | Any | +24 mana | Shops, random loot |
| 27 | Verdant Vestments | Robe | 7 | Life | +60 Health, +8 Mana, +3 Damage %, +1 Resist %, +1 Accuracy %, +4 Power Pip % | Shops, random loot |
| 90 | Emberweave Robe | Robe | 7 | Fire | +45 Health, +6 Mana, +4 Damage %, +1 Resist %, +1 Accuracy %, +4 Power Pip % | Shops, random loot |
| 91 | Frostmantle Robe | Robe | 7 | Ice | +65 Health, +6 Mana, +3 Damage %, +2 Resist %, +1 Accuracy %, +4 Power Pip % | Shops, random loot |
| 92 | Tempest Robe | Robe | 7 | Storm | +45 Health, +6 Mana, +5 Damage %, +1 Resist %, +1 Accuracy %, +4 Power Pip % | Shops, random loot |
| 93 | Gloamshroud Robe | Robe | 7 | Death | +50 Health, +6 Mana, +4 Damage %, +1 Resist %, +1 Accuracy %, +4 Power Pip % | Shops, random loot |
| 94 | Legendweave Robe | Robe | 7 | Myth | +50 Health, +6 Mana, +4 Damage %, +1 Resist %, +1 Accuracy %, +5 Power Pip % | Shops, random loot |
| 95 | Meridian Robe | Robe | 7 | Balance | +55 Health, +6 Mana, +3 Damage %, +2 Resist %, +1 Accuracy %, +4 Power Pip % | Shops, random loot |
| 97 | Kilnstone Boots | Boots | 7 | Any | +45 Health, +1 Damage %, +3 Resist %, +1 Block % | Shops, random loot |
| 101 | Ashwood Wand | Wand | 7 | Any | +3 Damage %, +2 Accuracy %, +1 Critical %, +1 Pierce % | Shops, random loot |
| 96 | Tidecaller Athame | Athame | 7 | Any | +10 Health, +2 Damage %, +1 Block %, +1 Pierce % | Shops, random loot |
| 100 | Lamplight Pendant | Amulet | 7 | Any | +25 Health, +3 Mana, +1 Critical %, +4 Power Pip % | Shops, random loot |
| 98 | Brass Signet | Ring | 7 | Any | +10 Health, +3 Mana, +1 Resist %, +1 Accuracy %, +1 Block % | Shops, random loot |
| 108 | Grell's Tricorn | Hat | 8 | Any | +50 Health, +4 Mana, +2 Resist %, +2 Accuracy %, +3 Critical % | Captain Marrow Grell (40%) |
| 71 | Sea-Grey Boots | Boots | 8 | Any | +55 Health, +2 Damage %, +3 Resist %, +1 Block % | Quest: Night Shipment |
| 74 | Starglass Amulet | Amulet | 8 | Any | +35 Health, +4 Mana, +2 Critical %, +5 Power Pip % | Quest: Reading the Stars |
| 70 | Harbormaster's Ring | Ring | 8 | Any | +10 Health, +4 Mana, +2 Resist %, +1 Accuracy %, +2 Block % | Quest: The Coded Ledger |
| 118 | Seafarer's Deck | Deck | 8 | Any | 33 spells, 5 copies | Shops, random loot |
| 72 | Forgewarden's Cap | Hat | 9 | Any | +50 Health, +4 Mana, +2 Resist %, +2 Accuracy %, +3 Critical % | Quest: Odd Orders |
| 75 | Grove Warden Robe | Robe | 10 | Any | +85 Health, +9 Mana, +5 Damage %, +2 Resist %, +2 Accuracy %, +7 Power Pip % | Quest: Cut Lines |
| 73 | Kilnfire Wand | Wand | 10 | Any | +5 Damage %, +2 Accuracy %, +1 Critical %, +1 Pierce % | Quest: The Lantern Corps |
| 109 | Corps Lantern-Blade | Athame | 10 | Any | +15 Health, +4 Damage %, +2 Block %, +2 Pierce % | Captain Vesper (40%) |
| 113 | Kraken-Eye Ring | Ring | 10 | Any | +15 Health, +5 Mana, +2 Resist %, +2 Accuracy %, +3 Block % | The Kraken (40%) |
| 63 | Starfall Deck | Deck | 10 | Any | 40 spells, 6 copies | Quest: The Sergeant's Camp |
| 106 | Archivist's Hat | Hat | 11 | Any | +60 Health, +4 Mana, +2 Resist %, +2 Accuracy %, +4 Critical % | Shops, random loot |
| 107 | Starweave Robe | Robe | 11 | Any | +85 Health, +9 Mana, +5 Damage %, +2 Resist %, +2 Accuracy %, +7 Power Pip % | Shops, random loot |
| 76 | Lightfoot Boots | Boots | 11 | Any | +80 Health, +3 Damage %, +4 Resist %, +2 Block % | Quest: The Quiet Merchant |
| 104 | Keepwatch Boots | Boots | 11 | Any | +70 Health, +2 Damage %, +4 Resist %, +2 Block % | Shops, random loot |
| 105 | Crystalline Wand | Wand | 11 | Any | +5 Damage %, +2 Accuracy %, +1 Critical %, +1 Pierce % | Shops, random loot |
| 102 | Wardsteel Athame | Athame | 11 | Any | +15 Health, +3 Damage %, +2 Block %, +1 Pierce % | Shops, random loot |
| 111 | Cipher Locket | Amulet | 11 | Any | +55 Health, +6 Mana, +3 Critical %, +8 Power Pip % | Merchant Selwyn (40%) |
| 116 | Starlight Locket | Amulet | 11 | Any | +45 Health, +4 Mana, +2 Critical %, +7 Power Pip % | Shops, random loot |
| 103 | Starfall Signet | Ring | 11 | Any | +15 Health, +4 Mana, +2 Resist %, +2 Accuracy %, +2 Block % | Shops, random loot |
| 110 | Legion Bulwark Ring | Ring | 11 | Any | +20 Health, +6 Mana, +2 Resist %, +2 Accuracy %, +3 Block % | Sergeant Halvek Roan (40%) |
| 77 | Hollowbane Amulet | Amulet | 12 | Any | +55 Health, +5 Mana, +3 Critical %, +8 Power Pip % | Quest: The Hall of Lanterns |
| 119 | Warden's Deck | Deck | 12 | Any | 38 spells, 6 copies | Shops, random loot |
| 78 | Hollow Crown | Hat | 13 | Any | +80 Health, +6 Mana, +2 Resist %, +3 Accuracy %, +5 Critical % | Quest: Morvane's Fall |
| 112 | Hollow King's Mantle | Robe | 13 | Any | +130 Health, +13 Mana, +8 Damage %, +3 Resist %, +2 Accuracy %, +10 Power Pip % | Morvane the Hollow King (50%) |

### Boss towers

Every street whose encounters include a **boss** (a monster with *Is Boss* ticked in the Monster Catalog) gets a boss
tower automatically: the boss waiting behind a door, like Wizard101's street bosses. Nothing to paint but the boss's ring:

- **The boss lives in its tower**, not out in the street: the encounter(s) with the tower's boss aren't built. On the
  boss's ring (paint it in the plaza at the far end of the street) stands a **real tower** about 28 m tall, well over the
  roofs so you can steer by it from the entrance (stone with lit window slits, its door, a banner in the boss's school
  colour, battlements, a pointed roof or, in the desert, a sandstone lookout, and the school's crystal on top), and in
  front of it the way in. Quest arrows for the boss lead there. A boss whose ring is inside the street's dungeon (Morvane,
  Calloway, the Deep Seams and the casino) stays there instead, and gets no tower: the dungeon is its door.
- **The door** is a four-pad sigil with a rune obelisk. It stays **sealed until the story reaches the boss**: it opens
  for a wizard who has started (or finished) any quest with a step against that boss, and its sign says so until then.
  Then it works like a dungeon sigil (see *Dungeons*): click a pad or the obelisk and you're pulled onto a free pad,
  others join during the 10 second countdown, and the party goes in together; the tower is theirs until they've all
  left. A tower is one boss fight, so its sigil doesn't ask "are you sure?" the way a dungeon's does.
- **Inside** is one round, closed stone chamber (a solid floor, a beamed ceiling, night through the window slits) with a
  duel ring, lit by torches and four braziers, and the boss walking the far side. As you arrive it speaks: its
  encounter's **Intro Lines** if it has any (`Name|words` lines are other speakers'), otherwise a taunt. Run into it and
  the fight starts; the boss fights a solo wizard alone and brings one follower per extra wizard. Flee and you stay in the
  chamber to try again; lose and you're back out by the door.
- **The top**: beat the boss and you come out on the roof (a chest, a view over the clouds, a veil home). Your wizard
  is marked as having cleared that tower (the *Tower Climber* title) and gets Starshards (double the first time).
  The chamber has a veil to give up and leave.
- `TowerWaves` in `WizardsVRCSceneBuilder.Towers.cs` (0) can put floors of the street's own monsters back under the boss's.

Towers are built far from everything (`TowerOrigin`), each its own culled area.

### Secret bosses

A street's **Secret Boss** settings (on the zone asset) add a hidden boss reached from it. Tidewatch Docks has one:
**the Kraken**. A diving bell hangs from a crane at the water's edge (placed automatically: the walkable spot beside
the water farthest along the street from its start, clear of the duel rings). It stays chained shut until you've
started its side quest (*Something in the Deep*, quest 40: Net-mender Fenwick offers it from level 8); click it to go
down to a sunken platform beneath the waves (sea floor, kelp, coral, a wreck, rising bubbles). The Kraken lurks at the
platform's edge and speaks as you arrive; step into the ring to face it and its tentacles (they scale with the party).
Beat it for the *Krakenbane* title (bit 30 of the tower record) and Starshards; a bubble of air takes you back up.
Lose and you're back on the dock. Settings: the entrance's name, the quest that opens it, the locked hint, the roster
(first = the boss), the greeting and the record bit.

On a desert street there's no water, so set **Entrance Symbol** and paint it where the way in should stand. Lonesome
Bend's is the old station's bell (`Q`): ring it once *The Midnight Express* (quest 85) is started and you're on a ghost
train, duelling the Midnight Express and its conductors on an open flatbed car with the desert streaming past (scenery on
looping native animations); a pale door takes you back to the platform.

### Dungeons

A **dungeon** is a place one party has to itself, like Wizard101's. Its sigil always stands outside it, in the place you
come from: you click the pads there, the countdown runs, and only then are you taken in. There are two sizes.

**Part of a street.** The street is an ordinary zone you walk into; the dungeon is a walled-off part of it. Add these
landmarks:

| Landmark | Paint | What it does |
| --- | --- | --- |
| Dungeon Sigil | one cell outside, in front of the way in | a rune sigil with four pads round a rune stone. Click a pad or the stone, answer its warning, and you're pulled onto a free pad; a 15 second countdown starts and others can click to take the free pads; when it ends everyone on a pad is taken inside together. Its label is the dungeon's name |
| Dungeon Gate | right across the way in | iron bars, for good: the sigil is the only way in |
| Dungeon Start | one cell inside | where the party arrives, and where wizards defeated inside go back to |
| Dungeon Exit | any cells inside | a glowing doorway: click it to leave (back out by the sigil) |

The inside is everything you can walk to from the start without crossing the gate. While a party is inside, the sigil
says so and nobody else can enter; it opens again once they've all left (by an exit, by going home, or by leaving the
instance). One party at a time per dungeon. None of the default zones is built this way any more (see below), but it
still works for a zone of your own.

**A whole zone.** Tick **Dungeon Zone** on the zone asset and nobody walks into the zone at all:

- Its sigil stands in the area **before** it (the castle, or a world's town), five metres out from the mouth of the
  zone's Street Gate tunnel there. That tunnel's portcullis stays down for good, and its sign says the sigil is the way in.
- The party that takes the pads arrives together at the zone's entrance (`S`) and has the whole zone to itself. Wizards
  defeated inside go back to `S`.
- The way out is the tunnel at `S`: walk into it and you come out beside the sigil. Any **Dungeon Exit** cells painted
  in the zone work too. Going home or leaving the instance also counts as leaving.
- It is sealed the way the street's gate was: until the gate's *Required Quest* is finished, or you have started one
  of the zone's own quests. The gate's *Locked Hint* shows on the sigil's sign until then.
- **An inner part.** A Dungeon Start and Dungeon Gate painted in a dungeon zone mark its inner part (the mine past the
  camp, the fortress past the ghost town): everything you can walk to from the start without crossing the gate cells.
  Nothing is built for them, no bars and no second sigil, so you walk straight in. The inner part has its own look
  (*Dungeon looks*, below) instead of street dressing, and a wizard defeated there goes back to its start, not all the
  way to `S`. A Dungeon Sigil painted in a dungeon zone is ignored.
- No boss tower stands in a dungeon zone: a boss is fought on its ring, and the zone is its door.
- No whistle stop either (Dustwind): the train would carry a wizard in without a party, so the zone isn't on the
  timetable. A secret boss reached from inside (the Midnight Express) counts as inside for the party.
- The zone needs a Street Gate leading to it; without one it is built as an ordinary zone, with a warning.

All five default dungeons are dungeon zones:

| Zone | Sigil stands in | The party arrives | Inner part |
| --- | --- | --- | --- |
| The Hollow Keep (world data v35) | the castle grounds, before the tunnel past the observatory hill | in Watch-Captain Rhona's courtyard | none: the keep is one part |
| Copperbottom Mine (v36) | Archrock | at the mining camp | the mine |
| Lonesome Bend (v36) | Archrock | at the edge of the ghost town | Calloway's drill fortress |
| The Deep Seams (v36) | Bigdig | at the seam camp | the Siphon Works |
| Highroller Heights (v36) | Bigdig | on the strip | the Golden Seam Casino (its roof counts as inside) |

The v36 upgrade leaves the four maps alone (their painted Start and Gate become the inner part) and rewords the quest
text that sent you to a sigil at the mine mouth, the trail's end, the seam mouth or the back lot, where it was unedited.
Because each of these is now one party at a time for the whole zone, untick **Dungeon Zone** on any zone you would
rather keep as a shared street with a dungeon inside it (its painted sigil and bars come back).

#### Dungeon looks

A dungeon is built and dressed by its **Dungeon Look** (on the zone asset, under *Dungeon Zone*), not by the street
dressing. The look covers the dungeon's inner part if a Dungeon Start is painted, otherwise the whole of a dungeon
zone. There are five, and each is a builder of its own (`WizardsVRCSceneBuilder.DungeonArt.*.cs`) that lays the place
out a different way and shares no set piece with the others. That follows the *Level Design Guide*: one theme and one
twist that nothing else in the world shares, a landmark you can see from the entrance, the boss at the far end with
something behind them, and a colour script of its own.

| Look | Theme and twist | Laid out from | What it builds | Seen from the way in |
| --- | --- | --- | --- | --- |
| **Ruined Keep** | A royal castle with its roofs gone, violet dusk. Twist: haunted and open to the sky | Its walls and its long axis | The buildings round it become battlemented curtain walls (merlons, arrow slits, lit lancets) with round turrets where a wall turns a corner. A pointed arch rib stands across every passage up to three cells wide. A violet carpet runs from the way in to the throne: an apse cut into the wall behind the last boss, with a dais, a crowned throne and a rose window. Statues of hollow kings, tattered banners, violet sconces and braziers along the walls; wisps and low mist | The gatehouse turrets and the ribs of the nave beyond them |
| **Timber Mine** | A working copper mine. Twist: the only dungeon truly underground | The ways through it | A rock roof 13.5 m up over the mine and the rock round it, with stalactites (from the camp it is a mesa). A narrow-gauge railway from the mouth to the last boss, with a branch to every other ring. Round timber stulls across the galleries with a lantern hung under each. A timber portal with the mine's name; a headframe with sheave wheels on the mesa above it. A smelter cut into the end wall: a tipped crucible, a pour, a trough, a flue smoking on top. Copper and verdigris veins, raking shores, ore heaps; grit and drips | The headframe and its lantern over the mouth |
| **Iron Fortress** | A military railhead bolted to the rock. Twist: its wall is a train | Its outline | The buildings round it become 9 m armour-plate bastions with rivet bands, a hazard-striped foot and spikes. The longest straight wall is a raised track bed with a locomotive and armoured cars on it, nose to the drill. Behind the last boss, bare rock with glowing veins and a derrick 46 m high, the bit sunk into the stone, an engine deck with smoking stacks, a beacon. Watchtowers near the four corners; a signal gantry with the name across the way in. A yellow line round the yard, Dominion banners, crates, sandbags, drums, red lamps | The derrick, from anywhere in the zone |
| **Siphon Works** | A bottling plant for stolen gold. Twist: everything in it runs to one machine | The distance to the last boss's ring | Over that ring, a brass bell (rim 11 m up), a neck and a banded tank on chains, gold motes rising into it. Vats of gold along the walls; from each, a glowing channel in the floor to the ring and a pipe up the wall and out overhead to the tank, so the mains fan out like spokes. A bottling line with a catwalk over it along the longest free wall. Three runs of pipe on every wall, gauges, valve wheels, red lamps; steam | The tank and its fan of mains |
| **Gilded Casino** | Velvet, gold leaf and neon. Twist: the only dungeon that is all surface | Cell by cell | Carpet on every cell, velvet between gold skirting and cornice on every wall, neon, pilasters, chandeliers. A round vault door on the wall behind the last boss; a wheel of fortune on the wall nearest the other boss; giant dice and bowls of coins in the corners and along the walls; a gold canopy with a sign in lights over the way in; the tower and searchlights on its face to the city | The canopy and its sign; from the city, the tower |

**Auto** (the default) picks by the zone's *Texture Style*: Keep gives Ruined Keep, Mine gives Timber Mine, Boomtown or
Desert gives Iron Fortress, Undercity gives Gilded Casino if the dungeon's name has "Casino" in it and Siphon Works if
not. Any other style, or **Plain**, builds no dungeon scenery (a dungeon zone with a Plain look and no inner part is
dressed like a street). You can set any look on any zone.

All five keep the same rules so nothing gets in the way of play:

- Anything standing on the floor keeps within 2.4 m of a wall. A duel ring needs the 3x3 cells round it open, so its
  circle never comes nearer a wall than 2.7 m. Bigger pieces (the throne, the smelter, the train, the drill, the
  towers) stand on the buildings round the dungeon, never on the floor.
- Things lying on the floor (carpet, rails, channels, the yard line) are 7 cm high at most, so a duel ring's dais (14 cm)
  sits over them.
- Things overhead are 9.6 m up or more wherever a ring could be (the casino's chandeliers always were).
- Nothing stands on, or next to, a cell with an NPC, a quest point, a landmark or the way in, and the build leaves out
  street lamps inside a dungeon that has a look.

What a look reads from the map: the last boss is the encounter with *Scale With Party* farthest on foot from the way
in, and the wall straight behind them (away from the way in) is where the throne, the smelter, the drill or the vault
door goes; so paint the boss's ring with a building a few cells behind it. Passages one to three cells wide between
buildings get the keep's ribs; one to five, the mine's stulls. The fortress wants one long straight wall with the yard
all along it for the train (five cells or more).

**Taking a pad** (both kinds of sigil, `DungeonSigil`, built by `WizardsVRCSceneBuilder.Sigils.cs`):

- **Click, don't step.** Each pad has a thin plate you can click from up to 4 m away, and so has the rune stone (or a
  tower's obelisk) in the middle. Clicking a pad takes that pad if it's free, otherwise the free pad nearest you; the
  stone gives you the nearest free pad. You are pulled onto it, facing the middle. Walking over a pad does nothing.
- **Walk off to change your mind.** Step more than half a metre past your pad's edge and you give it up; if you were
  the only one there, the countdown stops.
- **The countdown** hangs over the sigil as a big number, held out toward whoever is looking so the stone is never in
  front of it. It turns red for the last five seconds, and each of those seconds sounds a warning tick at the sigil
  (`Audio/UI/Sigil_Warn.wav`, made by `Tools/make_sigil_sounds.py`), a little higher each time. Towers count 10 seconds,
  dungeons 15 (`TowerCountdown`, `DungeonCountdown`).
- **Large dungeons ask first.** A dungeon painted on a street runs longer and hits harder than a street fight, so its
  sigil opens a confirmation box before it takes you: *"You are about to enter a dungeon, these usually last longer
  than your average encounter and feature harder enemies. Would you still like to continue?"* with **Enter** and
  **Not now** (`DungeonWarning`; the box is `ConfirmPrompt`, one for the whole world). Boss towers don't ask.

## Monsters

Open `Monsters.asset`. Each monster has:

- **id** (1+): what rosters and quests use. Don't change it once quests refer to it.
- school, level, **health**, boss flag (+ extra health per extra wizard)
- **Spells**: up to 6, picked by name from the drop-down (open `MainWorld.unity` once so the list loads). The AI heals a
  hurt ally, sometimes blades/shields itself, and otherwise casts its biggest affordable attack. Monsters resist their
  own school and are weak to the opposite one.
- XP, gold range, a drop item + chance (deck items 60-63 make good boss drops), body size and colour.
- **Model Prefab** (optional): drag in a prefab and it's used for that monster on patrol and in its ring seat (feet at the
  pivot, facing +Z; Body Scale scales it; colliders are removed). Without one you get a coloured placeholder. Each ring
  seat always holds the same roster entry, so the model in a seat is always the monster really sitting there.

## Worlds

A world works like one of Wizard101's: its **goal** is set out in the area (for World 1, the Headmaster in The Prophecy:
the Starfall Crystal is fading), **at least ten storylines** build toward it, and a **finale** wraps it up. Players move
on to the next world only after the finale.

| Field | Meaning |
| --- | --- |
| Order | 1 = first world, 2 = next... |
| Goal | one or two sentences; the quest log shows it with "Storylines finished 3 / 10" |
| Goal Quest | save id of the quest where the goal is set out in the area. Every storyline should come after it |
| Finale Quest | save id of the world's last quest. **It automatically needs the end of every storyline**, so it can't start until they're all done |
| Storylines | the questlines leading up to the goal (10 or more). Each one counts as finished at its **Storyline End** quest (set on the questline; -1 = its last quest). Side quests can live in the same questline after or beside the end |
| Zones | the world's areas, for the checks |

The checks (in the World inspector and Validate World Data) warn when a world has fewer than 10 storylines, when a
storyline doesn't follow from the goal quest, and stop you when the next world's storylines or gates could be played
before the previous world's finale.

A later world's **town** (a zone with **Is Town** and its **World** number, e.g. Archrock for World 2) plays the castle's
part: you reach it through its arch in the portal room (the arch's Quest Gate opens with the world before's finale and
then teleports you to the town's `S`, where a sandstone arch brings you home), its **Street Gates** are tunnels to its
world's streets (those streets' tunnels home come back to the town), and duelling circles work there. One town per world.
Every zone has a **World** number: skylines only show their own world's areas, shops stock their world's gear, and a
desert-style or World 2+ zone gets the desert look (sand flats and buttes past its edges instead of the sea).

The default **World 2, Dustwind** (Lv 13-25), added by world data v23 where the zone keys and save ids are free:

| Storyline | Questline | Quests | Where |
| --- | --- | --- | --- |
| Deputized | `Questline_Deputized` | 41-43 | Archrock (through the arch; Marshal Quickwater; the goal quest is 43) |
| The Stagecoach Robberies | `Questline_StagecoachRobberies` | 44-47 | Tumbleweed Row (Lv 13-14) |
| Bone Dry | `Questline_BoneDry` | 48-51 (+ school quests 78, 81) | Coyote Gulch (Lv 14-16) |
| Light in the Dark | `Questline_LightInTheDark` | 52-55 (+ 83, 84) | Copperbottom Mine (Lv 16-18, a dungeon) |
| Full Steam | `Questline_FullSteam` | 56-59 (+ 80) | Iron Line Railyard (Lv 18-20) |
| The Wardens' Trust | `Questline_WardensTrust` | 60-63 (+ 79) | Thunder Mesa (Lv 20-22) |
| Ghosts of Lonesome Bend | `Questline_GhostsOfLonesomeBend` | 64-67 (+ 82, the Midnight Express 85) | Lonesome Bend (Lv 22-25) |
| Water for Archrock | `Questline_WaterForArchrock` | 68-70 | the pump, with parts from three streets |
| Wanted | `Questline_Wanted` | 71-73 | bounties for Marshal Quickwater |
| The Missing Songbook | `Questline_MissingSongbook` | 74-75 | the Dusty Lantern Saloon |

The finale, `Questline_World2Finale` (*Gather the Posse* 76 and *Last Spike* 77), is fought in Calloway's drill fortress
at the top of Lonesome Bend. Archrock's trails open in story order (43, 47, 51, 55, 59, 63). Monsters 28-53 (regulars
rank 4-5, elites 5-6, bosses 5-7); the tumbleweeds, cacti, the Juggernaut and the Midnight Express have their own bodies
(creature types Tumbleweed, Cactus, Locomotive and GhostTrain).

Save ids go up to **511** (save format v8), so there's room for 10+ storylines of several quests in every world.

The default World 1 (Starfall Isle, Lv 1-13) has all ten storylines and its finale, quest 16 *Rekindle the Starfall
Crystal* (4 steps: Bramwell, the crystal, the Dominion Herald, the Headmaster):

| Storyline | Questline | Quests | Where |
| --- | --- | --- | --- |
| A Castle Tour | `Questline_Tutorial` | 8-12 | the castle |
| The Briar Heart | `Questline_SunpetalGardens` | 13-15 | Sunpetal Gardens (Lv 1-3) |
| The First Lantern | `Questline_LanternRow` | 2-7 | Lantern Row (Lv 4-6) |
| Smuggler's Tide | `Questline_SmugglersTide` | 17-21 | Tidewatch Docks (Lv 7-9) |
| Cold Iron | `Questline_ColdIron` | 22-26 | Kiln Street (Lv 8-10) |
| Stars and Ciphers | `Questline_StarsAndCiphers` | 27-28 | the castle (Librarian's lens and cipher wheel) |
| Straight Lines | `Questline_StraightLines` | 29-32 | Thornhollow Grove (Lv 10-11) |
| The Quiet Merchant | `Questline_QuietMerchant` | 33-34 | the bazaar and the docks (Selwyn the spy) |
| A Lost Name | `Questline_LostName` | 35 | the castle (Wren's old roster) |
| The Hollow King | `Questline_HollowKing` | 36-38 | Hollow Keep (Lv 11-13) |

New monsters are ids 13-25 (elites 21 and 24; bosses 15, 18, 22, 23 and 25) and new items 70-78. Projects made
before this version are upgraded on open (data version 13): the new zones, questlines and monsters are added if their
save ids are free, the hub map gains the four new tunnel gates (if you never changed it; otherwise the console says
what to add) and the old two-step finale is replaced.

The **portal room** (through the west door of the Headmaster's study) has five arches; the World 2 arch is a Quest Gate
on quest 16 that takes you to World 2's town (and World 3's opens with quest 77, once World 3 has a town).

## Questlines

A Questline is a list of quests. Make one per street plus side quests, or put everything in one; all are loaded.

| Field | Meaning |
| --- | --- |
| **Save Id** | 2-511, unique across all questlines. Player progress is stored under this number, so **never change or reuse it** once people have played the quest. 0 and 1 are the built-in tutorial and trial. |
| Starts Automatically | on = starts once the prerequisite and level are met; off = talk to the **Giver Npc** |
| Offer Dialogue | what the giver says when offering it |
| Prerequisite | save id of the quest that must be finished first (-1 none, 0 = The Prophecy) |
| Also Requires | more quests that must all be finished first |
| Min Level, XP, Gold, Reward Item, Reward Spell | rewards (`-1` spell = the player's own school quest spell) |
| Steps | up to 8, in order |

Step kinds:

| Kind | Uses | Example |
| --- | --- | --- |
| Talk | `npc` key (zone NPC, `Headmaster`, `OwnProfessor`, or a school name for that professor) + optional `dialogue` | "Return to Watchwoman Tilda" |
| Defeat | `monsterId`, `count` | "Defeat Gloom Wisps" x3 |
| Collect | `monsterId`, `count` (drops 60% per kill, guaranteed on the last one) | "Recover lamp-flames" x4 |
| Interact | `point` key, `count` | "Relight the lamps" x3 |
| Explore | `point` key | "Reach the tower" |
| Boss | `monsterId` | "Defeat Ashwick the Snuffer" |

The Questline inspector lists every NPC key, point key, monster id and the next free save id, so you don't have to look
them up. The guide arrow and HUD tracker work automatically from the step's target.

## The default Sunpetal Gardens

```
#############################
#=,,,,,,,,,,,=###############
#=,.........,^###############
#^,.........,=###############
#=,....4....,=###############
#=,.........,^###############
#^,.........,=###############
#=,,,,,,,,,,,=###############
#=^=,...,=^===###############
###=,.e.,==============^#####
###^,.e.,==,,,,,,,,,,,$=#####
###=,...,=^,,,.......,,=#####
###=,.5..==,,,..Y....,,^#####
###^,....==,,,X......,,=#####
###=,...,=^,,,.......,,=#####
###=,.c.,==,,,,,,,,,,,,^#####
###^,.c.,===^==^,,,==^==#####
###=,.c.,=#####^,,,=#########
###=,...,=#####^,,,=#########
###=,.3.,=======,,,====^==###
###=,...,,,,,,,,,,,,,,,,,^###
###^,,,,........,,,.....,=###
###=,,,,..bbbb.2,,,ffff.,=###
###=,,,,........,,,.....,^###
###^,,.,,,,,,,,,,,,,,.6.,=###
#==^=,,,============,...,^###
#^,,,,,,,,==^==^==^=,...,=###
#=,,,,,,,,^=,,,,,,,,,.a.,=###
#=,,,,,,,,^=,.........a.,=###
#=,,,,,,,,^=,......1.aa.,=###
#=$,,,,~~~^=,...........,=###
#=,,,,,~~~==M...,,,,,,,,,^###
#^~~~~~~~~#=,...,=^==^==^=###
###########=,.S.,=###########
#############################
```

The first street, built to the checklist: from the gate (S) east along the sprout beds, north up the rose walk, west along
the long border and north up the west walk into the Briar Court, where Old Briarwick's tower stands (ring 4). Lawn verges
(`,`) run along the hedges either side of the paved walk, and each patrol walks the middle of the walk past its ring:
1 Thistle Sprouts, 6 Border Newts, 2 Puddle Newts, 3 Mischief Moths, 5 Sprout Beds. The forks: the old gazebo garden
(Y, with the Explore point X and a cache) and the lily pond (a cache). M = Gardener Moss by the gate.

## The default Lantern Row (Lv 4-6)

```
###############################
###############################
###############################
######...........^#############
#####^.....4.....##############
######...........##############
######...........##############
######...........^#############
#####^#^#.....#################
########^..f..........L^#######
#########..f..........^########
#########..ff.6..eee..#########
########^..........e..#########
#########..........e..^########
#########^#^#^#^#.....#########
#################..5..######~~#
############^#^#^.....######~~#
###^#^#^#^#^#K##L.....######~~#
###^...............g..^#^#^#~~#
####...............g.......#~~#
####..bbb..3.cc..7.g.......^~~#
###^..b....................#~~#
##^#..................#^J..#~~#
##^L..2..^#^#^#^#^#^#^#^...#~~#
##^#........G...X######^...#~~#
####............$^######...^~~#
###^.....###############..G^~~#
###^..a...........^#####...#~~#
####..a...........######...#~~#
####..aaa.1.......#####^...#~~#
####..............######...^~~#
###^..............^#####...#~~#
#############T....^#####...#~~#
############^.....######$^C#~~#
############^..S..##########~~#
###############################
```

Three terraces climbing north (height map): Wick Street, Tallow Steps, the Row, Chandlers' Climb and the Snuffer's Court
at the top, where Ashwick's tower stands (ring 4). Rings 1, 2, 3, 7, 5 and 6 sit on the road's centre line with their
patrols, the lamps (L) and Marla (K) in alcoves off the verges. The forks: the back alley behind the Row (the tower
doorstep X, a cog and a cache) and the canal quay (Pip, a cog, Whiskers the cat C and a cache). T = Tilda by the tunnel.
