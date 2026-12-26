# Spell animations

How every staged spell in WizardsVRC is made, and why. Every one goes through the six beats Wizard101 uses (cast, arrival,
display, attack, result, exit): that's the formula. **What fills them is each spell's own.** No two spells share a builder, a
place, a creature, a camera or an effect: each is three files of its own, with its own name on them.

## Every spell has a film of its own

| File | What it is |
|---|---|
| `Tools/blender/spells/<spell_name>.py` | Its models, every one sculpted for it, the moves of whoever's in it, and its sounds |
| `Assets/WizardsVRC/Scripts/Spells/<SpellName>.cs` | Its film: where everything is, what it does and where the camera is, at every moment from the release to the end |
| `Assets/WizardsVRC/Editor/Spells/<SpellName>Builder.cs` | Its builder: puts its models, its particles and its sounds into the scene, and picks the pose for its card |

What they have in common is tools, the way a cartoon and the next one have pencils in common: `Tools/blender/psxkit/shop.py` (clay and
paint), `keys.py` (keys on joints), `sound.py` (noise and tones), `WizardsVRCSceneBuilder.SpellShelf.cs` (put this model there, this puff
of smoke there, this sound there). None of those knows of any spell. And the parts of a turn that were designed to be the same for
all of them: the battle aura of the charge and its four tiers, the 5 second display, the blades, traps and shields that go one at a
time before the attack, and the moment the numbers land.

**The beats, as a film sees them.** `SpellCinematic` finds the film for the card being cast (`filmCards`), tells it where the middle of the
ring is and which way is ahead (`home`, `ahead`), where its targets stand (`marks`, `count`, `girth`), and the times: `tShow` (it has arrived), `tHold`
(its 5 seconds are over; it keeps itself busy while blades and shields go), `tGo` (attack), `tHit` (the results land) and `tEnd`. The film says how long
its own arrival, attack, result and exit are (`ARRIVES`, `ATTACKS`, `LANDS`, `GOES`). Every frame it is told how long it's been (`t`) and answers with a picture and a
camera (`eye`, `look`, `fov`, `roll`). It keeps no state that matters, so every player sees the same frame at the same moment. `small` is the same
spell from a minion: a second or so, from its seat, with no place and no camera.

**What makes a good one** (all of them are held to it): somebody arrives, and it's somebody; the place comes with them; the display is a little story
with a joke or a surprise in it, not a pose; the camera moves in for it; the attack is seen from somewhere you'd never stand; what it does to the target
belongs to that spell and no other; and they leave the way that person would. Everything touches something: nothing hangs in the air that couldn't.

**Making one.** `cd Tools/blender`, write the three files, then `python3 spell_bench.py out.jpg SpellName` to look at its models and moves, and
`python3 build.py spells SpellName` to put them into the game. The rebuild in Unity finds the film and the builder by themselves.

*Being moved over:* spells without a film of their own yet still use the older creatures (`Scripts/SpellStars.cs`, `Tools/blender/stars_*.py`), described
from *The creatures* on. That part goes when the last of them has its film.

## What Wizard101 does

An attack spell there runs through the same six beats, whatever it is:

1. **The cast.** The wizard draws the school's symbol in the air. It's the same length for every spell. A fizzle ends
   here.
2. **The arrival.** The view goes to the middle of the duel circle and the spell's subject (nearly always a creature)
   arrives: it rises out of the ground, drops in, climbs out of something. Bigger spells get longer arrivals and
   change the look of the circle while they play.
3. **The display.** The creature shows off before it does anything: a roar, a flourish, a pose.
4. **The attack.** It winds up, crosses to the target and strikes. Spells that hit everyone used to strike each enemy in
   turn, cutting from one to the next.
5. **The result.** The target flinches; the blades, traps and shields in play go off one by one; the number appears.
6. **The exit.** The creature leaves, often with a taunt, and the view goes back to the circle.

What players say about it, from the game's own forums (links under *Sources*):

| Finding | What we take from it |
| --- | --- |
| Length climbs with rank: "animation that are longer and longer as the difficulty to get them gets higher". | Length is a function of the spell's power, and only of that. |
| The show-off before the attack is valued: players defend the roar and the pose as part of what makes a spell feel big. | Keep a display beat before the damage. |
| Dead time is what's resented: an arrival whose extra seconds "really don't add anything", the walk from one target to the next, the taunt at the end. | Every act must add something new. The tail after the hit stays short. |
| Hitting enemies one at a time is the main complaint; spells changed to hit them all together are praised for it. | An area spell's hit lands on every target at once. |
| With the camera too close, the damage on the third and fourth enemy can't be seen. | The shot of the hit pulls back by the number of targets. |
| Repeats wear thin: the first cast "looks nice, but its getting very boring". | Waves differ from each other, and no two spells share a recipe. |
| Quick casts for shields and blades (which had taken 5 to 8 seconds each) were welcomed. | A spell that only places a charm, a shield or a trap has no animation: it just appears. |

None of those threads gives measured timings, so the lengths below are ours.

## What we make of it

The same six beats, the creature and all. Two things are ours: the caster has a beat of their own first (the battle aura), and an
area spell's hit lands on everyone together.

| Beat | In WizardsVRC |
| --- | --- |
| **Cast** | The caster vanishes from their seat, appears in the middle of the ring and charges: power streams in to them, a battle aura bursts alight round them and burns higher and wilder until the release, the school's rune draws itself under them, and the more the spell costs the bigger the aura and the more the charge is made of. |
| **Arrival** | The flare swallows the caster (they're back in their seat), the school's stage opens where they stood, and the spell's creature arrives on it its own way: it drops in, rises through the floor, gallops up, whirls out of a gust, unfolds. |
| **Display** | It shows off, for 5 seconds: a performance of its own, with a cry at its height. The long beat. |
| *(Expend)* | Every blade, trap and shield the cast uses goes, one at a time. Only when there are some. The creature waits. |
| **Attack** | It winds up and lets go: what it throws flies to the target, or it goes itself (charges, leaps, dives, flies right through). A spell of 5 pips or more whose creature stays put strikes twice: a lighter wave first, then the spell itself. |
| **Result** | The hit: the spell's own kind of impact in its school's own shapes (flames, snow, bolts, leaves, wisps, stars, runes), the numbers, the target reeling. It lands on every target at once for an area spell. |
| **Exit** | The creature turns its back on them for a taunt and leaves its own way; the stage shuts behind it. |

What happens in a beat is the spell's own (*The creatures*, below); how long it lasts is only its pip cost's.

## The formula

`P` is the spell's pip cost, from 1 to 7.

```
cast        = 0.9 s to reach the middle  +  0.1 s x (P - 1) gathering  +  the school's cast sound (2.9 to 3.8 s)
display     = 5 s, whatever the spell
the rest    R = 4.9 + 0.42 x (P - 1) seconds          4.9 s at 1 pip, 7.4 s at 7, shared out:
              arrival 29%    attack 36%    result 15%    exit 20%
expending   E = 0.4 s for each blade, trap and shield used, 2 s at most (between the display and the attack)
back        = 0.25 s

whole turn  = cast + arrival + display + E + attack + result + exit + back
```

| Pips | Tier | Cast | Arrival | Display | Attack | Strikes | Result | Exit | Whole turn | With 5 effects used |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 3.9 | 1.42 | 5.00 | 1.76 | 1 | 0.73 | 1.23 | 14.1 | 16.1 |
| 2 | 1 | 4.0 | 1.54 | 5.00 | 1.91 | 1 | 0.80 | 1.31 | 14.6 | 16.6 |
| 3 | 2 | 4.1 | 1.66 | 5.00 | 2.06 | 1 | 0.86 | 1.40 | 15.1 | 17.1 |
| 4 | 2 | 4.2 | 1.78 | 5.00 | 2.21 | 1 | 0.92 | 1.48 | 15.6 | 17.6 |
| 5 | 3 | 4.3 | 1.90 | 5.00 | 2.36 | 2 | 0.98 | 1.56 | 16.1 | 18.1 |
| 6 | 3 | 4.4 | 2.03 | 5.00 | 2.51 | 2 | 1.05 | 1.65 | 16.6 | 18.6 |
| 7 | 4 | 4.5 | 2.15 | 5.00 | 2.66 | 2 | 1.11 | 1.73 | 17.1 | 19.1 |

Seconds throughout, with a 3-second cast sound (they run from 2.9 to 3.8: a longer one makes the cast, and so the whole
turn, that much longer). Cast includes reaching the middle; exit includes going back. The shortest a spell can be is
13.9 s (1 pip, Fire, nothing used up); the longest is 19.9 s (7 pips, Ice, five blades, traps and shields used).
Everything after the cast is worked out from one number, so every client lays a spell out the same.

An arrival and an exit need time to be seen when somebody comes and goes in them, so they have more of it than when a ball of
light did (it was 19 and 13%); the way back to the seat, which had 0.8 s of its own, is hidden behind the creature's arrival.

To make every spell shorter, shorten the display (`CardDatabase.cineDisplaySeconds`) or the rest
(`BattleManager.spellRestSecondsMin` / `Max`); `Tools/spell_staging_table.py` prints what any numbers give.

**Who gets it.** Every wizard, every monster and every boss: the same formula, the same lengths. A summoned minion casts from its
seat with no staging: a small copy of the creature springs up before it and strikes.

**Which spells.** Every attack spell, the heals and the dispel. A heal goes to whoever it heals (an ally, or the caster, back in
their seat) and lands gently: no flinch, no shake, a rush of air where an attack has a boom. Spells that only place a charm, a
shield or a trap have no animation at all (below). Minions and the duel-wide bubbles keep their own short ones.

## Cast

**A battle aura.** Every staged cast is the caster powering up in the middle of the ring:

1. **Gathering** (the first half second). Sparks stream in to the caster from all round; the school's rune opens on the
   floor under them.
2. **Ignition.** The aura catches with a thump: rings of flames in the school's colour burst up round the caster, white-hot at
   the root; a ring and a spray of sparks blast out along the floor and the light jumps.
3. **Burning.** Every flame leaps and sinks back in its own time. It all grows taller and wilder as the charge builds, and swells
   with every beat of the charge (the beats come quicker and quicker). Grit lifts off the floor. The film sinks to look
   up at the caster through the flames, and shakes harder as it goes on.
4. **The flare.** In the last fifth of the charge the aura flares to half as big again, brighter and faster, until it hides them.
5. **The release.** It bursts outward as the spell goes, and the creature is there.

The flames are strips standing in rings round the caster (`WizardsVRCSceneBuilder.SpellCast.cs`, `AuraBlazeMesh`) that the
`WizardsVRC/AuraFlame` shader sets burning (`SpellCinematic.AnimateAura`): the ones between the camera and the caster are faint, so
that they're wrapped in it, not hidden. The spell's own flourish plays round it (energy streaming in, two rings on tilted axes, a
fountain of embers, a double spiral of sparks, or a column of light). The cast sound ends on the release. The aura is sized by the
pip cost, about 2.6 m tall round a wizard at 1 pip and nearly 6 m at 7, and each tier keeps everything below it and adds:

| Tier | Pips | Adds |
| ---: | --- | --- |
| 1 | 1-2 | The aura, its flames, a soft beat of rings, a little grit lifting, the hum of the charge, the rune and the flourish. |
| 2 | 3-4 | Streaks of wind rush up round the aura. More grit and motes lift off the floor. Sparks race round the rune's rim. The beat of rings spreads from the caster from one a second to three, each swelling the aura. |
| 3 | 5-6 | A second, paler ring of flames burns outside the first. Everything but the magic goes dark. Sparks spiral up round the caster. Power crackles out of them, more and more often, and the light flickers with it. They stand in a column of light for the back half. In the last half second it is all drawn in. |
| 4 | 7 | The school's rune opens in the sky over the ring, 23 m across, and light pours down from it into the aura. Both sets of rings turn round them. It fades with the release. |

## The creatures

Every staged spell has one of its own: 64 of them, and Sunfire Wyrm. They're all original. Each has six performances, one a beat (Arrive, Show,
Idle, Attack, Strike, Leave), a voice, things that come off it (flames, snow, notes, souls...), and, if it throws something, that. It
stands on its school's stage.

**Fire** (its stage: a slab of basalt split by lava, broken columns round it, flames in them)

| Spell | Its creature | How it strikes |
| --- | --- | --- |
| Ember Lance | A salamander squire with a burning lance and a shield | Charges, lance down |
| Smoldering Brand | A badger smith who beats a brand red-hot | Flings it off his hammer; it comes back round |
| Cinder Rain | A tortoise with a volcano for a shell | It erupts, and cinders come down on them |
| Pyre Hawk | A hawk of fire | Climbs, and dives |
| Stoke the Embers | A toad with a bellows on its back | Blows a wall of fire along the floor |
| Wildfire Oath | A fox with three burning tails | Whips three rings of fire off them |
| Molten Behemoth | A rhino of cooled lava | Stamps, and basalt bursts up under them |
| Phoenix Ascendant | A phoenix that rises out of its own ashes | Flies through every one of them |

**Ice** (its stage: an ice floe, crystals standing round it, snow falling on it)

| Spell | Its creature | How it strikes |
| --- | --- | --- |
| Frost Shard | A ferret juggler with three icicles | Throws them |
| Hoarfrost Gale | A walrus of a wind spirit | Blows a blizzard at them all |
| Frost Wyvern | A wyvern | Flies through its target, freezing the floor |
| Winter's Bastion | A ram with a castle on its back | A beam from the castle's crystal |
| Frozen Colossus | An ice bear as big as a hut | Leaps on them, fists first |
| Winter's Wrath | A mammoth with the northern lights for a mane | Trumpets the ice down out of the sky |
| Aurora Glacier | A whale with a glacier on its back | Leaps, and lands on them all |

**Storm** (its stage: a thundercloud with lightning rods standing in it)

| Spell | Its creature | How it strikes |
| --- | --- | --- |
| Spark Lash | A ringmaster cat with a whip of lightning | Cracks it at them |
| Thunder Hare | A hare with lightning for antlers | Zigzags in and kicks |
| Thunderclap | A raccoon in a ring of drums | Drums thunder down on them all |
| Skyfall Serpent | A horned serpent out of the clouds | Swims through its target |
| Gale Mark | A crane that dances | Fans two whirlwinds at them |
| Skyfall Leviathan | A sea dragon | Dives on them out of the storm |
| Maelstrom Eye | An octopus with a whirlpool for an eye | Throws whirlpools at them all |
| Skybreaker Roc | A roc | Flies through its target, lightning under it |

**Life** (its stage: a mound of grass, flowers and toadstools)

| Spell | Its creature | How it strikes |
| --- | --- | --- |
| Thorn Volley | A hedgehog archer | Looses four thorns; more burst up round them |
| Verdant Bloom | A dormouse asleep in a flower | Wakes, and flowers rain on whoever it heals |
| Rejuvenate | A white doe with blossom on her horns | Sends wreaths over the floor |
| Grove Stag | A stag with a grove for antlers | Charges |
| Wellspring | An otter in robes with an urn | Pours it out; drops circle them and fall |
| Bloom of Renewal | A peacock with a fan of flowers | Two of its flowers wind across |
| Wildwood Stampede | A wooden aurochs | Stamps, and its herd runs them down |
| Verdant Titan | A tree as tall as a house | Throws a boulder at them all |
| Celestial Bloom | The queen of the star moths | Stars rain on the whole side |

**Death** (its stage: a grave mound, railings, headstones, bones)

| Spell | Its creature | How it strikes |
| --- | --- | --- |
| Shade Siphon | A bat | A beam that drinks |
| Grave Ghast | A ghast trailing its chains | Goes down to its hood and glides at them, claws up |
| Soul Swarm | An owl who herds souls with a crook | Sends the flock |
| Night Leech | A leech with wings and far too many teeth | Dives and bites |
| Dark Tithe | A vulture in a top hat, with a ledger | Collects, by beam |
| Bone Dragon | A dragon of bones with a heart of ghost fire | Flies through its target |
| Requiem of Ash | A raven maestro at a pipe organ | The last chord falls on them all |
| Eclipse Wraith | A wraith carrying an eclipse, with a scythe | Vanishes, and is behind it when it falls |

**Myth** (its stage: a marble ruin with braziers)

| Spell | Its creature | How it strikes |
| --- | --- | --- |
| Mirage Dart | A jester | A dart that wanders off and comes back |
| Mirage Lancer | A lancer who is never quite where he is | Blinks across and strikes |
| Chimera's Roar | A chimera: lion, goat and snake | All three breathe |
| Stone Basilisk | A basilisk | Looks at them |
| Sundering Gaze | A stone owl idol with one eye | Opens it: a beam swept across them all |
| Riddle of Iron | A sphinx that is a puzzle box | Solves itself, leaps, and lands a cube |
| Fabled Hydra | A hydra | Its heads breathe fire, frost and storm |
| Titan of Legends | A stag in armour with a hammer | Leaps, and brings it down |

**Balance** (its stage: sand with obelisks standing in it)

| Spell | Its creature | How it strikes |
| --- | --- | --- |
| Prism Ray | A chameleon with a crest of crystal | A beam in every colour |
| Sand Djinn | A djinn with a cup in each hand | Throws two orbs |
| Sandstorm | A caracal who dances with veils | Spins off sand twisters at them all |
| Sphinx of Scales | A sphinx balancing a pair of scales | A golden weight goes in at one gate and falls out of another |
| Sandstorm Sphinx | A black winged sphinx | Dives |
| Grand Convergence | A tortoise with a planetarium over its shell | Its planets fall on them all |
| Astral Scales | A pangolin whose scales are stars | Throws them |

**General** (its stage: a round rug, books in stacks and open on lecterns, candles)

| Spell | Its creature | How it strikes |
| --- | --- | --- |
| Mend | A hummingbird with a needle for a beak | Sews |
| Second Wind | A mouse made of cloud | Blows |

**Tech** (its stage: a deck of light with pylons, and signs turning on their masts)

| Spell | Its creature | How it strikes |
| --- | --- | --- |
| Sidearm Burst | A gunslinger drone | Three shots from the hip |
| Taser Dart | A wasp | Its sting |
| Firewall Breach | A virus that is a spider | Scuttles in |
| Railgun | A tank | One shot, straight through |
| Gatling Storm | A walking mech | Both guns |
| Zero-Day Exploit | A server rack with a hydra in it | Bugs run at them all |
| Orbital Strike | A satellite | Calls it down on them all |

**How they strike.** One that *stays* throws something, and it's what it throws that travels: one of twelve deliveries (lance, helix,
volley, meteor, rain, runner, beam, orbit, zigzag, portals, wave, boomerang), the recipe's. One that *goes* does the travelling:
it charges, leaps, dives, or passes through its target and comes round over the ring.

**How big.** The taller of them stand over 4 m on the stage, the smallest about 2.5. The stage is as wide as the creature needs, 4.7 m
at 1 pip and 7.4 m at 7.

### Making one

`Tools/blender/spellkit.py` is the workshop (bodies, wings, tails, heads, what they shed), `performance.py` the moves (they come in,
roar, stomp, charge...), `stars_*.py` the creatures themselves, `stars_sets.py` the stages and what bursts out of the floor.

```
cd Tools/blender
python3 stars.py out.jpg 106 Show Attack      # look at one
python3 build.py summons 106                  # its model, its picture and its performances into Models/Summons
python3 build.py summons                      # all of them, and Art/Blender/Summons.blend
```

`Models/Summons/Stars.txt` holds the performances; `WizardsVRCSceneBuilder.SpellStars.cs` makes animations of them the first time the
world is rebuilt (kept in `Generated/Stars`), and puts the creatures in the scene. A spell with none falls back on plain light.

## Spells with staging of their own

A spell can keep the formula's six beats and their times, its charge, how its hit lands and how it leaves, and play
its arrival, display and attack on a rig of its own, filmed with its own shots (`CardDatabase.cineSpecials`, set in
`SpellSpecialTable` in `WizardsVRCSceneBuilder.SpellStyles.cs`; `SpellCinematic.SetSpecial`). Only a cinematic cast
plays it; a minion's unstaged cast falls back on the spell's recipe.

### Sunfire Wyrm

The caster summons an eastern dragon out of themselves (`Scripts/SunfireWyrm.cs`; the stage's part is
`SpellCinematic.AnimateWyrm` and `WyrmShot`), and stays: it winds itself round them. It is about ten metres long, in fire colours,
and from the moment it is out until it is gone it sheds fire. Its stage is a sun of gold and lava in black glass, with nothing on it
higher than a hand, since it lies down there.

| Beat | What it does | The film |
| --- | --- | --- |
| Arrival | It bursts out of the caster's chest, jaws wide, in a gout of flame, and swings round into its first coil. | Before the caster, off to the side it swings away from, so it comes out at the lens. |
| Display | It twirls round the caster three times, climbing; a ring of light spreads under them each time it comes round. It sweeps out and down to the floor behind them, rears up over their shoulder, and comes to rest there four fifths of the way through the display. Then it roars: the display's peak. | Close, drifting round against the twirls and climbing with them; then low beside the caster as it comes down behind and rears; then low before the caster, looking up at them both, and up into its face as it roars. |
| (Expend) | It waits behind them, swaying, while the blades, traps and shields go. | The usual side shot. |
| Attack | It draws its head back and goes: at its target and through it, jaws open (through every target in turn round the rim of the ring for a cast that hits them all; each bursts as its head goes through, and the first makes them flinch). It loops round (one target: up over them and back; several: spiralling in over the caster) and pulls up before them. For the last quarter of the attack it breathes fire on them, swept along them and back. | Wide (one target: side on, caster at one end of the picture and target at the other; several: from high behind the caster, the whole far side in view), following its head a little; then, for the fire, from beside it: its head at one side, whoever it burns at the other. |
| Result | The spell's hit lands in the middle of the fire (a nova on every target, as its recipe says) and the fire goes on pouring over them. | In on whoever it burns, shaken. |
| Exit | It rises and burns away from the tail up, its head lifting to the sky. | Before it, looking up into its face, going back as it goes. |

How it flies: every place it goes is a waypoint; the waypoints are joined by a smooth curve and walked into points
15 cm apart, each with an "up" carried along the curve so the body never flips (it rolls upright at a steady rate and
leans into its turns); the head's distance along the curve is a function of time, and each of its 24 body segments
sits a fixed distance behind the head on the same curve, swaying, facing the one ahead. The curve is laid out for
whoever is cast at (their number, where they stand, how big the caster is: a boss's dragon goes wider round it) and
worked out a little each frame through the charge.

`Tools/sunfire_wyrm_flight.py` is the same flight in Python: it prints each case's path lengths, speeds and how level
the dragon flies. The dragon itself is modelled in Blender: `Tools/blender/props_wyrm.py` (family Wyrm: its head, its jaw, a length
of body, one with legs, its tail). `Tools/make_sunfire_wyrm.py` has its measures and its pose on its card (`Editor/WyrmMeshData.cs`),
by which `WizardsVRCSceneBuilder.Wyrm.cs` puts the rig together. Its card's picture is rendered from that posed dragon, like every
creature spell's.

## Blades, traps and shields

**Used.** After the display and right before the attack, every blade, trap and shield the cast uses goes, one at a time:
the caster's blades first, then the target's traps, then its shields. Each lifts out of its orbit flickering white,
holds white, then shatters into shards with its sound (pitched high for a blade, lower for a trap, lowest for a shield)
and its bonus floating up. Each takes 0.4 s; if there are more than five they go quicker, so the lot never takes over
2 s. The film pulls back to a side shot that holds the caster's seat and the target while they go. (A dispel is the
exception: what it strips goes as it lands.)

**Placed.** A spell that only places a charm, a shield or a trap has no cast and no animation. The effect appears round
its target with a chime (pitched the same way), its words float up, and the next caster goes about a second later.

## How big the magic is

Everything else a spell shows is sized from its pip cost, and the size climbs faster than the cost: the effects treat 1 to 7
pips as 1, 2, 4, 6, 8, 10 and 13 (`SpellCinematic._vis`). On top of the sizes, cost unlocks more:

| From | Adds |
| --- | --- |
| 3 pips | Aftershocks: the hit goes on going off round the target, one burst and ring of sparks after another (one at 3 pips, five at 7), each jolting the film. |
| 4 pips | Every beat of the charge's heartbeat throws a ring of sparks along the floor. The big impact sound. |
| 5 pips | A second strike (the wave before the spell itself), and everything in tier 3. |
| 6 pips | A second, wider ring of sparks on the release. |
| 7 pips | Tier 4: the rune in the sky, 23 m across, and the light pouring from it. |

## Each spell's recipe

A spell's recipe (`Editor/WizardsVRCSceneBuilder.SpellStyles.cs`) picks the rest:

| Beat | The choices |
| --- | --- |
| Cast | The flourish: stream, rings, fountain, spiral, column. |
| Attack | The delivery (above), and how many things fly, how they lean and arc. |
| Result | The impact: burst, implosion, column, rings, spikes (basalt, ice or thorns up out of the floor), vortex, nova, shatter, rune stamp. |
| Exit | **Fade**: embers drift up as the rune closes. **Scatter**: what is left is blown apart. **Ascend**: a column of sparks winds up into the sky from the hit. **Sink**: sparks all round the rune's rim as it shuts. **Echo**: a ring of sparks from the hit, then one from the middle. |

No two spells travel and land the same way (the build checks).

## The film

Everyone else in the fight watches on the film screen from the start of the cast. The caster sees the cast with their
own eyes and the film from the release. The shots are laid out for how big the creature is and where its face is, so that the whole
of it fills about two thirds of the picture, and its head is always in it; the camera keeps clear of the seats and whoever is in them.

| Beat | Shot |
| --- | --- |
| Cast | Circling the caster, drawing in. Tier 3 and up open wide and high first; tier 4 then looks up from the floor at the rune in the sky. The shot shakes as a big one nears its release. |
| Arrival | Low before the stage as it opens, rising with what arrives. |
| Display | Three: the whole of it, the camera going round; close on its face, for its cry; from low down, looming, pushing in. |
| Expend | From the side, wide enough for the caster's seat and the target. |
| Attack | Over its shoulder at who it's for as it winds up. Then what flies: beside its path, from high over it, alongside it, from beyond who it's for, or down on the floor with it, as the delivery and the recipe have it; one that goes itself is run along beside. For an area spell, from behind and over the creature at the whole side. |
| Result | The target's face, shaken, held until the exit. For an area spell, all of them. |
| Exit | Before the creature as it turns, whoever it struck behind it; then back and up as it goes. |

## Changing it

| To change | Where |
| --- | --- |
| How long the display lasts | `CardDatabase.cineDisplaySeconds` (5 s) |
| How long the arrival, attack, result and exit get | `BattleManager.spellRestSecondsMin`, `spellRestSecondsMax` |
| A creature: its body, what it does, what comes off it | Its entry in `Tools/blender/stars_*.py`, then `build.py summons <id>` and a rebuild |
| The shots of the creatures | `SpellStars.Film`; of what flies and lands, `SpellCinematic.FlightShot`, `VolleyShot` |
| The aura's size, flames and brightness | `SpellCinematic.AnimateAura`; how it burns in `Shaders/AuraFlame.shader` |
| How long each used effect takes, and the most they take together | `BattleManager.expendSeconds`, `expendMaxSeconds` |
| The gather | `BattleManager.gatherPerPip` |
| How long a charm, shield or trap spell holds before the next caster | `BattleManager.charmSeconds` |
| Each beat's share, and when a spell strikes twice | `CardDatabase.PlanArrival`, `PlanDisplay`, `PlanAttack`, `PlanResult`, `PlanWaves` |
| Which pips are which tier | `SpellCinematic.Begin` (`_tier`) |
| What each delivery's wave is | `SpellCinematic._preludes` |
| What each school's sparks look like | `LookCells` in `WizardsVRCSceneBuilder.SpellCast.cs` (pictures in `Textures/Hub/Sprites.png`) |
| A spell's delivery, impact, flourish and way of filming | `Editor/WizardsVRCSceneBuilder.SpellStyles.cs` |
| The table above | `Tools/spell_staging_table.py` prints it from the same formula |

An attack spell added without a creature still plays: give it a pip cost and (if you want to choose them) a recipe, and the formula
stages it in plain light until it has one.

## Sources

- [Design: high level AoE spells duration](https://www.wizard101.com/forum/the-dorms/design-high-level-aoe-spells-duration-8ad6a414512444ef015155df83391303)
- [Spell animations that take too long](https://www.wizard101.com/forum/the-dorms/spell-animations-that-take-too-long-8ad6a41c3a920d1e013aafa2ccea3e3b)
- [Long boring spell animations: the fix](https://akamai.wizard101.com/forum/the-dorms/long-boring-spell-animations-the-fix-8ad6a4185124450a015136f53ec15d00)
- [Spell animation overhauls](https://www.wizard101.com/forum/the-dorms/spell-animation-overhauls-8ad6a426607332780160814a63e55aa2)
- [AoE animation change concern](https://www.wizard101.com/forum/halstons-laboratory/aoe-animation-change-concern-8ad6a42b78f3767b0178f82e58c66c11)
- [Spell animations too long?](https://www.wizard101.com/forum/the-dorms/spell-animations-too-long-8ad6a424586c66e8015881fb770946f6)
- [Very tired of spells with real long animation](https://www.wizard101.com/forum/ravenwood-commons/very-tired-of-spells-with-real-long-animation-43523)
- [About the new spell animations](https://www.wizard101.com/forum/ravenwood-commons/about-the-new-spell-animations-7923)
- [Personalize casting motions](https://www.wizard101.com/forum/the-dorms/personalize-casting-motions-8ad6a4255f529a5b015f59f4e134544a)
