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

The same six beats. Two things are ours: the caster has a beat of their own first (the battle aura), and an area spell's hit lands on
everyone together.

| Beat | In WizardsVRC |
| --- | --- |
| **Cast** | The caster vanishes from their seat, appears in the middle of the ring and charges: power streams in to them, a battle aura bursts alight round them and burns higher and wilder until the release, the school's rune draws itself under them, and the more the spell costs the bigger the aura and the more the charge is made of. |
| **Arrival** | The flare swallows the caster (they're back in their seat). Where they stood there's a place, the spell's own: a boiler house, a boxing ring, a railway halt. And somebody turns up in it. A spell of machines summons nobody: the caster stays where they are and gets something out ([below](#machines-they-do-it-themselves)). |
| **Display** | 5 seconds, whatever the spell: a small story about them, with a joke or a surprise in it. |
| *(Expend)* | Every blade, trap and shield the cast uses goes, one at a time. Only when there are some. Whoever it is gets on with what they were doing. |
| **Attack** | What it was all leading up to, seen from somewhere you'd never stand. It lands exactly when the numbers do. |
| **Result** | What it does to them, that no other spell does: a stack of windows they can't shut, a sunflower, a line of light clean through them. |
| **Exit** | They leave, or pack up, or it turns out not to have been over. |

A few have a wink at something you may have met before (there's a stick that won't go in whichever way up it is, a progress bar that sticks at 99%,
somebody who doesn't look round at the explosion). Only ever as something to do or something to hold; and never in the way of the spell.

## How long each takes

```
cast        = 0.9 s to reach the middle  +  0.1 s x (pips - 1) gathering  +  the school's cast sound (2.9 to 3.8 s)
the film    = arrival + display (5 s) + attack + result + exit            the spell's own: the table
expending   = 0.4 s for each blade, trap and shield used, 2 s at most     between the display and the attack
back        = 0.25 s
```

| Card | Spell | Pips | | Arrival | Display | Attack | Result | Exit | From the release |
| ---: | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | Ember Lance | 1 | a salamander squire at his tilting yard | 1.7 | 5.0 | 2.0 | 0.9 | 1.6 | 11.2 |
| 101 | Smoldering Brand | 2 | a badger smith and his smithy | 2.0 | 5.0 | 2.1 | 1.1 | 1.5 | 11.7 |
| 104 | Cinder Rain | 3 | a volcano asleep on a tortoise | 2.0 | 5.0 | 2.6 | 1.2 | 1.6 | 12.4 |
| 106 | Pyre Hawk | 4 | the beacon and what lights it | 1.9 | 5.0 | 2.3 | 1.0 | 2.0 | 12.2 |
| 108 | Stoke the Embers | 1 | the toad who minds the boiler | 1.7 | 5.0 | 1.9 | 0.9 | 1.7 | 11.2 |
| 109 | Wildfire Oath | 3 | a fox, a shrine, three lanterns | 2.1 | 5.0 | 2.2 | 1.1 | 1.8 | 12.2 |
| 110 | Molten Behemoth | 5 | a rhinoceros of half-cooled lava | 2.1 | 5.0 | 2.7 | 1.2 | 1.7 | 12.7 |
| 112 | Frost Shard | 1 | the thinnest ice in the circus | 3.0 | 5.0 | 2.4 | 1.3 | 2.4 | 14.1 |
| 116 | Hoarfrost Gale | 3 | one breath in, one breath out | 2.8 | 5.0 | 3.0 | 1.5 | 2.6 | 14.9 |
| 118 | Frost Wyvern | 4 | something asleep in an icicle | 2.7 | 5.0 | 2.7 | 1.2 | 2.4 | 14.0 |
| 121 | Winter's Bastion | 3 | somebody's home | 2.8 | 5.0 | 2.8 | 1.3 | 2.9 | 14.8 |
| 122 | Frozen Colossus | 5 | what they dug up | 3.1 | 5.0 | 3.0 | 1.3 | 4.0 | 16.4 |
| 123 | Winter's Wrath | 7 | what the stones were put up for | 3.4 | 5.0 | 3.3 | 1.5 | 3.0 | 16.2 |
| 124 | Spark Lash | 1 | the greatest storm on earth | 2.6 | 5.0 | 2.2 | 1.2 | 2.6 | 13.6 |
| 125 | Thunder Hare | 2 | the return match | 2.6 | 5.0 | 2.3 | 1.3 | 3.0 | 14.2 |
| 128 | Thunderclap | 3 | eight drums and a belly | 3.0 | 5.0 | 2.6 | 1.7 | 3.0 | 15.3 |
| 130 | Skyfall Serpent | 4 | a street corner, in the rain | 3.0 | 5.0 | 3.2 | 1.8 | 3.4 | 16.4 |
| 132 | Gale Mark | 2 | flamenco, by a flamingo | 3.0 | 5.0 | 2.4 | 1.5 | 3.2 | 15.1 |
| 134 | Skyfall Leviathan | 5 | the lighthouse | 3.0 | 5.0 | 3.0 | 1.9 | 3.3 | 16.2 |
| 135 | Maelstrom Eye | 7 | a drowned temple, and what lives at the bottom of the plughole | 3.4 | 5.0 | 3.2 | 2.0 | 4.6 | 18.2 |
| 136 | Thorn Volley | 1 | the champion of the green | 2.7 | 5.0 | 2.6 | 1.7 | 3.7 | 15.7 |
| 137 | Verdant Bloom | 2 | a harvest mouse, and it's early | 3.2 | 5.0 | 2.6 | 2.0 | 3.5 | 16.3 |
| 140 | Rejuvenate | 3 | a spring that takes years off you | 3.0 | 5.0 | 2.6 | 2.0 | 4.1 | 16.7 |
| 142 | Grove Stag | 4 | a tree with tenants | 3.4 | 5.0 | 2.7 | 1.9 | 3.6 | 16.6 |
| 144 | Wellspring | 3 | somebody having a bath | 3.3 | 5.0 | 2.8 | 2.1 | 3.0 | 16.2 |
| 145 | Bloom of Renewal | 3 | a peacock with a rose window, and a peahen with the paper | 3.6 | 5.0 | 3.0 | 2.2 | 3.6 | 17.4 |
| 146 | Wildwood Stampede | 5 | a wood, coming through | 3.5 | 5.0 | 2.7 | 2.8 | 3.5 | 17.5 |
| 147 | Verdant Titan | 7 | a hill, and a banana for scale | 3.8 | 5.0 | 3.0 | 2.4 | 3.8 | 18.0 |
| 148 | Shade Siphon | 1 | a drink | 3.0 | 5.0 | 2.7 | 1.6 | 3.4 | 15.7 |
| 149 | Grave Ghast | 2 | a funeral, and a party | 3.5 | 5.0 | 2.6 | 1.8 | 4.0 | 16.9 |
| 152 | Soul Swarm | 3 | counting sheep | 3.3 | 5.0 | 2.9 | 2.1 | 4.1 | 17.4 |
| 154 | Night Leech | 4 | the doctor will see you now | 3.6 | 5.0 | 2.9 | 2.4 | 4.1 | 18.0 |
| 157 | Dark Tithe | 4 | a loan shark | 3.5 | 5.0 | 2.9 | 2.2 | 3.6 | 17.2 |
| 158 | Bone Dragon | 5 | please do not touch the exhibits | 3.5 | 5.0 | 3.0 | 2.4 | 4.0 | 17.9 |
| 159 | Requiem of Ash | 7 | the concert will now be concluded | 3.8 | 5.0 | 3.0 | 2.6 | 3.8 | 18.2 |
| 160 | Mirage Dart | 1 | it's a very good likeness | 3.4 | 5.0 | 2.5 | 1.6 | 3.2 | 15.7 |
| 161 | Mirage Lancer | 2 | a charge of heavy cavalry | 3.6 | 5.0 | 3.0 | 1.7 | 3.2 | 16.5 |
| 165 | Chimera's Roar | 3 | one of the three has a gift | 3.4 | 5.0 | 2.8 | 1.9 | 3.4 | 16.5 |
| 166 | Stone Basilisk | 4 | he works from life | 3.6 | 5.0 | 2.6 | 2.2 | 3.8 | 17.2 |
| 168 | Sundering Gaze | 2 | now, is it better with one, or with two | 3.7 | 5.0 | 2.6 | 1.7 | 3.4 | 16.4 |
| 169 | Riddle of Iron | 3 | three square corners, and it's a triangle | 3.4 | 5.0 | 2.8 | 2.0 | 4.1 | 17.3 |
| 170 | Fabled Hydra | 5 | once upon a time | 3.6 | 5.0 | 3.0 | 2.0 | 3.4 | 17.0 |
| 171 | Titan of Legends | 7 | your move | 3.6 | 5.0 | 3.0 | 2.2 | 4.2 | 18.0 |
| 172 | Prism Ray | 1 | somebody who's only ever been black and white | 3.4 | 5.0 | 2.3 | 1.6 | 3.4 | 15.7 |
| 173 | Sand Djinn | 2 | a cat | 3.3 | 5.0 | 3.1 | 1.7 | 4.5 | 17.6 |
| 176 | Sandstorm | 3 | a camel plays it | 3.3 | 5.0 | 2.3 | 1.8 | 3.8 | 16.2 |
| 178 | Sphinx of Scales | 4 | which is the heavier | 3.4 | 5.0 | 2.8 | 2.2 | 3.9 | 17.3 |
| 182 | Sandstorm Sphinx | 5 | what happened to the nose | 3.5 | 5.0 | 2.2 | 1.9 | 5.1 | 17.7 |
| 183 | Grand Convergence | 7 | seven plates on seven poles | 3.6 | 5.0 | 3.3 | 2.2 | 4.6 | 18.7 |
| 201 | Mend | 1 | a nurse, and what comes off the roll | 3.1 | 5.0 | 2.1 | 2.2 | 3.3 | 15.7 |
| 204 | Second Wind | 2 | between rounds | 3.2 | 5.0 | 2.1 | 2.3 | 3.4 | 16.0 |
| 230 | Phoenix Ascendant | 6 | an egg, and what it has in it | 2.4 | 5.0 | 2.8 | 1.2 | 2.3 | 13.7 |
| 231 | Aurora Glacier | 6 | a day out for three penguins | 3.2 | 5.0 | 3.3 | 1.5 | 4.0 | 17.0 |
| 232 | Skybreaker Roc | 6 | the sky's only a shell | 3.6 | 5.0 | 3.8 | 2.4 | 3.0 | 17.8 |
| 233 | Celestial Bloom | 5 | five more minutes | 4.2 | 5.0 | 3.0 | 2.4 | 3.8 | 18.4 |
| 234 | Eclipse Wraith | 6 | night-time, daytime | 3.6 | 5.0 | 2.8 | 2.5 | 3.6 | 17.4 |
| 236 | Astral Scales | 6 | stars by the pound | 3.3 | 5.0 | 3.3 | 2.1 | 4.8 | 18.5 |
| 300 | Sidearm Burst | 1 | it runs on a firefly, and the firefly's asleep | 2.6 | 5.0 | 1.6 | 1.5 | 3.4 | 14.1 |
| 301 | Taser Dart | 2 | a little red light, and nobody can leave a light like that alone | 2.4 | 5.0 | 1.7 | 1.7 | 3.6 | 14.4 |
| 304 | Firewall Breach | 2 | a computer, and it keeps on folding out | 2.8 | 5.0 | 2.4 | 2.0 | 3.6 | 15.8 |
| 306 | Railgun | 4 | a gun in three pieces, and there isn't room behind anybody's back for one of them | 3.0 | 5.0 | 1.4 | 1.9 | 4.0 | 15.3 |
| 307 | Gatling Storm | 5 | what was in the coin purse | 3.2 | 5.0 | 2.6 | 1.8 | 4.4 | 17.0 |
| 312 | Zero-Day Exploit | 3 | it doesn't go in the other way up either | 2.4 | 5.0 | 2.2 | 1.9 | 3.6 | 15.1 |
| 313 | Orbital Strike | 7 | somebody up there was asleep | 2.6 | 5.0 | 3.0 | 1.9 | 3.6 | 16.1 |
| 111 | Sunfire Wyrm | 7 | its own, older, way (below) | 2.2 | 5.0 | 2.7 | 1.1 | 1.7 | 12.7 |

`python3 Tools/spell_staging_table.py` prints it from the films themselves (`stories` after it, and what happens in each). To make every
spell shorter, shorten the display (`CardDatabase.cineDisplaySeconds`); to make one shorter, its own `ARRIVES`, `ATTACKS`, `LANDS` or `GOES`.

**Who gets it.** Every wizard, every monster and every boss: the same film, the same length. A summoned minion casts from its seat with no
staging: a second or so of the same thing (`QUICK`), small.

**Which spells.** Every attack spell, the heals and the dispel. A heal goes to whoever it heals (an ally, or the caster, back in their
seat) and lands gently: no flinch, no shake. Spells that only place a charm, a shield or a trap have no animation at all (below). Minions
and the duel-wide bubbles keep their own short ones.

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

## Machines: they do it themselves

A spell of machines (300 to 313) summons nothing. Whoever casts it stays in the middle of the ring, gets something out from somewhere there can't have been
room for it, and uses it, with their own two hands. Each is still three files of its own, like every other spell; they have another tool in common, the actor.

| Spell | What they get out, and what they do with it |
| --- | --- |
| Sidearm Burst | A pistol with a firefly in a bulb. It's asleep. They tap the glass; it's awake; three shots; and they blow on the end of it. |
| Taser Dart | Something you wind up. It has a red light, which runs about on the floor, and they go after it on all but all fours. Ahem. Then a plug on a wire. |
| Firewall Breach | A computer that folds out, and out, and out. It sticks at 99% till it's thumped. One key; a pointer a yard long; and their wall comes down. |
| Railgun | A gun in three pieces, all from behind their back. Six coils light, the gravel gets up to look, and the needle leans on the end of the dial till the glass cracks. |
| Gatling Storm | A coin purse; and out of it, tug, tug, something bigger than they are, that starts with a cord like a boat's. Afterwards it's just about hot enough for a marshmallow. |
| Zero-Day Exploit | A stick that doesn't go in. The other way up it doesn't go in either. When it does, it was full of bugs, and they bring back a blade or a shield each. |
| Orbital Strike | An aerial that goes on and on, and at the other end of it somebody who was asleep. Dark glasses; one button; and they turn their back on it and walk. |

**How a wizard does it.** What they do is worked out on a double: a body nobody ever sees, with a person's joints (`Tools/blender/double.py`; each spell writes its own moves
for it). The rebuild in Unity (`Editor/WizardsVRCSceneBuilder.SpellActor.cs`) turns the double's clips into clips for anybody's avatar and puts them on two stations nobody sees
either, one up to the release and one from there on; the caster is sat in them for as long as the spell lasts (`Scripts/SpellActor.cs`), which is the one way VRChat
lets a world move somebody's avatar. What they've got out is put in the avatar's own hands, wherever those are, at the size the avatar is. In VR your hands stay your own,
so the machine goes where you're holding it. Leave the station, or be somebody whose avatar has moves of its own that win, and the film goes on round you all the same.

**How a monster does it.** With its arms: they reach for wherever the double's hands are (`PalmL`, `PalmR` on its skeleton are where it holds things), and whatever it usually carries
(`ItemL`, `ItemR`) is put away till it's done.

## The one with staging of its own

Sunfire Wyrm came first, and flies as it was designed to: a dragon out of the caster, that winds itself round them. It is a film like the
others, but its caster stays in the middle of the ring for it (`FilmStays`), and the dragon is put together from pieces along a curve
instead of being one model.

### Sunfire Wyrm

The caster summons an eastern dragon out of themselves (`Scripts/SunfireWyrm.cs`, which flies it and films it;
built by `Editor/Spells/SunfireWyrmBuilder.cs`), and stays: it winds itself round them. It is about ten metres long, in fire colours,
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
pips as 1, 2, 4, 6, 8, 10 and 13 (`SpellCinematic._vis`). On top of the sizes, cost unlocks more of the charge:

| From | Adds |
| --- | --- |
| 4 pips | Every beat of the charge's heartbeat throws a ring of sparks along the floor. |
| 5 pips | Everything in tier 3. |
| 6 pips | A second, wider ring of sparks on the release. |
| 7 pips | Tier 4: the rune in the sky, 23 m across, and the light pouring from it. |

## Who sees what

Everyone else in the fight watches on the film screen from the start of the cast. The caster sees the cast with their own eyes and the
film from the release. The charge is filmed circling the caster and drawing in (tier 3 and up open wide and high first; tier 4 then looks up
from the floor at the rune in the sky); while blades and shields go, from the side, wide enough for the caster's seat and the target. From the
release on, every shot is the film's own. One that goes up high stays under the roof, where there is one (`SpellCinematic.UnderRoof`).

## Changing it

| To change | Where |
| --- | --- |
| Anything about one spell's animation | Its own three files |
| How long the display lasts | `CardDatabase.cineDisplaySeconds` (5 s) |
| The aura's size, flames and brightness | `SpellCinematic.AnimateAura`; how it burns in `Shaders/AuraFlame.shader` |
| How long each used effect takes, and the most they take together | `BattleManager.expendSeconds`, `expendMaxSeconds` |
| The gather | `BattleManager.gatherPerPip` |
| How long a charm, shield or trap spell holds before the next caster | `BattleManager.charmSeconds` |
| Which pips are which tier | `SpellCinematic.Begin` (`_tier`) |
| What each school's sparks look like | `LookCells` in `WizardsVRCSceneBuilder.SpellCast.cs` (pictures in `Textures/Hub/Sprites.png`) |
| The table above | `Tools/spell_staging_table.py` |

An attack spell added without a film still plays: the plain rig stages it in light (its recipe, if you want to choose one, is in
`Editor/WizardsVRCSceneBuilder.SpellStyles.cs`; its times, `BattleManager.spellRestSecondsMin` and `Max`) until it has one.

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
