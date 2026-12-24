using System;
using System.Collections.Generic;
using UnityEngine;

namespace WizardsVRC.EditorTools.WorldData
{
    public enum ZonePointKind
    {
        /// <summary>Click it: advances Interact quest steps with this point's key.</summary>
        Interact,
        /// <summary>Walk into it: advances Explore quest steps with this point's key.</summary>
        Explore,
        /// <summary>Just scenery (and a guide-arrow target if a quest step names it).</summary>
        Decoration,
    }

    /// <summary>
    /// How a point looks. Dustwind's dressing (Barrel on) is mostly for Decoration points: Rails lay track along a line of
    /// cells with the same symbol, the rest stand on their cell.
    /// </summary>
    public enum ZonePointLook
    {
        StreetLamp, GlowingItem, Crate, Signpost, None,
        Barrel, Wagon, Stagecoach, OreCart, WaterTower, Windmill, Rails, Gravestone, StandingStone, DrillRig, Locomotive, WaterPump,
        // Bigdig (World 3): a neon sign on a post, a striped blasting barrel, a heap of gold, and the casino's slot machine, card table and roulette wheel.
        NeonSign, BlastBarrel, GoldPile, SlotMachine, CardTable, Roulette,
    }

    /// <summary>Buildings and fixtures a map can place (mostly for the hub). The first group are solid buildings.</summary>
    public enum LandmarkKind
    {
        /// <summary>A school's hall; its professor (Talk / Learn Spells) stands at the door. One per school.</summary>
        SchoolHall,
        /// <summary>The Headmaster's tower; its door leads to the Headmaster's office.</summary>
        Keep,
        /// <summary>A fountain with the Starfall Crystal.</summary>
        Fountain,
        Library,
        /// <summary>A market stall (one cell).</summary>
        ShopStall,
        Tower,
        Statue,
        /// <summary>A gate to another zone (Target Zone), optionally locked until a quest is finished.</summary>
        StreetGate,
        /// <summary>The Training Yard boss arena teleporter pad.</summary>
        ArenaPad,
        /// <summary>No longer built (it was a testing chest); kept so older world data still loads.</summary>
        BankChest,
        /// <summary>A pedestal that opens the book.</summary>
        BackpackPedestal,
        /// <summary>Notice board with Change Character / Backpack buttons.</summary>
        NoticeBoard,
        Gazebo,
        /// <summary>A small shop or house (fills its block, door + awning + hanging sign with the label). Scenery.</summary>
        Shop,
        /// <summary>A waterfall pouring off this cell (paint it on the high side, next to water '~' below).</summary>
        Waterfall,
        /// <summary>
        /// A round, walk-in tavern for hanging out, filling the circle inside its block (paint the whole block; NPCs and
        /// a fountain may sit inside it): curved bar, round tables, stage, hearth, mirror, seats you can sit in and mugs
        /// you can pick up. Doors on the north, west and south sides; the bar is to the east.
        /// </summary>
        Tavern,
        /// <summary>
        /// A floating red orb (one per cell): walking through it restores some health. Only you see it vanish; it comes
        /// back after a while. Paint it on paths.
        /// </summary>
        HealthOrb,
        /// <summary>A floating blue orb (one per cell): walking through it restores some mana.</summary>
        ManaOrb,
        /// <summary>
        /// The duelling circle for PvP (paint a round block about 7 cells across, all at one height): step in and a 15
        /// second countdown starts; everyone inside when it ends duels, split into two teams. Nothing is won or lost.
        /// </summary>
        DuelCircle,
        /// <summary>
        /// A Wizard101-style dungeon entrance (streets): a rune sigil with four pads, outside the dungeon. Click a pad (or
        /// its rune stone): it warns you that a dungeon is longer and harder than a street fight, then pulls you onto a free
        /// pad and a countdown starts; everyone on a pad when it ends goes in together, and nobody else can until they've all
        /// come out. Needs a Dungeon Start cell inside and Dungeon Gate cells barring the way in. Label = the dungeon's name.
        /// </summary>
        DungeonSigil,
        /// <summary>Inside a dungeon: where the party arrives (and where wizards defeated inside go back to).</summary>
        DungeonStart,
        /// <summary>Inside a dungeon: a glowing doorway; click it to leave (back out to the sigil).</summary>
        DungeonExit,
        /// <summary>Paint right across a dungeon's way in: barred for good (the sigil is the only way in).</summary>
        DungeonGate,
        /// <summary>
        /// A Western saloon (Dustwind's towns), filling its block (paint the whole block; NPCs painted inside stand behind
        /// the bar): a two-storey timber hall with a false front, a porch and batwing doors on its door side, a long bar
        /// with stools and a mirror behind it, checker tables, a stage with a player piano and the jukebox, a pot-belly
        /// stove with seats round it, and balcony galleries upstairs along both sides with benches. Works like the Tavern.
        /// </summary>
        Saloon,
        /// <summary>
        /// A railroad depot (one cell, on a road): a platform, a station sign and a ticket window where you ride the
        /// train to any depot you've already reached (see Railroad). Label = the depot's name.
        /// </summary>
        TrainDepot,
        /// <summary>The bounty board (one cell): wanted posters for three bounties at a time (see BountyBoard).</summary>
        BountyBoard,
        /// <summary>
        /// A kobold hotel (Bigdig's), filling its block (paint the whole block; NPCs painted inside work the front desk): a
        /// walk-in, three-storey lobby atrium with a marquee canopy, neon signs, the front desk and key cubbies, a lounge bar
        /// with the mirror, a fireplace with armchairs, galleries of numbered room doors and a cage lift. Works like the
        /// Tavern (jukebox, the desk bell for fresh mugs, seats). About 36 m by 30 m.
        /// </summary>
        Hotel,
        /// <summary>
        /// A treasure cache (one cell, best at the end of a side alley: the payoff for a dead end). Click it for some gold;
        /// it's empty only for you, and fills again after a while. Paint it several times for several caches. Label = its
        /// name (blank = picked for the street's look).
        /// </summary>
        Cache,
    }

    /// <summary>
    /// Which side a building's door is on (Auto = the open side facing the map centre). Centre: the building turns to
    /// face the map's centre (for buildings round a circle), filling as much of its block as it can.
    /// </summary>
    public enum DoorSide { Auto, North, East, South, West, Centre }

    /// <summary>
    /// Railings the builder adds. Drops: iron railings (solid) along paths at the edge of a drop, round ponds, and
    /// handrails on stairs. Drops And Paths: also low decorative railings where paths meet lawns.
    /// </summary>
    public enum RailingMode { None, Drops, DropsAndPaths }

    /// <summary>A dungeon's own scenery (WizardsVRCSceneBuilder.DungeonArt*.cs): five looks, each built its own way.</summary>
    public enum DungeonLook
    {
        Auto,          // by the zone's Texture Style
        Plain,         // no dungeon scenery
        RuinedKeep,    // a roofless royal ruin: battlemented curtain walls and turrets, standing arch ribs, a throne under a rose window
        TimberMine,    // under a rock roof: a mine railway, timber stulls and lanterns, copper veins, a headframe and a smelter
        IronFortress,  // a railhead bolted to the rock: armour-plate bastions, watchtowers, a war train for a wall, a great drill
        SiphonWorks,   // a brass bottling plant: floor channels running to one great siphon, glass vats, overhead mains
        GildedCasino,  // velvet, gold and neon: carpet, chandeliers, a wheel of fortune, a vault door, a tower over the city
    }

    /// <summary>Which set of PS1 textures a street uses (Textures/Terrain and Textures/Street; the zone colours tint them).</summary>
    public enum ZoneTextureStyle
    {
        Town,    // cobbles, lawns, timber-framed plaster houses, tiled roofs
        Garden,  // flagstone paths, lawns, plaster houses, hedges for low walls
        Docks,   // cobbles, board-walled sheds and warehouses
        Forge,   // cobbles, brick buildings and walls
        Forest,  // dirt paths, leaf litter, hedges
        Keep,    // flagstones, big stone blocks everywhere
        Desert,  // packed sand, red rock walls, adobe houses, cactus instead of trees (Dustwind's trails)
        Boomtown,// dirt streets with boardwalks, weathered board buildings, shingle roofs (Dustwind's towns)
        Mine,    // rough rock floors, timber-propped rock walls, ore veins
        Undercity, // Bigdig: soot-dark flagstones and iron grating, riveted brick and brass buildings hung with neon, under a cavern roof
    }

    /// <summary>
    /// One explorable area (a street, a dungeon...). The layout is a text map: each character is one square cell
    /// (see the legend in the inspector). Saved as a text asset in Assets/WizardsVRC/WorldData so it is versioned
    /// with the repo; the scene builder generates the whole zone from it on every rebuild.
    /// </summary>
    [CreateAssetMenu(fileName = "Zone", menuName = "WizardsVRC/Zone")]
    public class ZoneDefinition : ScriptableObject
    {
        public const string Legend =
            "#  building (solid)        =  low wall (solid)       ^  tree (solid)          ~  water (solid)\n" +
            ".  road                    ,  grass / courtyard      S  entrance (spawn; the tunnel home opens behind it)\n" +
            "1-9  battle ring spot for encounter 1-9 (needs a 3x3 open plaza)\n" +
            "a-i  patrol route of encounter 1-9 (a = 1, b = 2...): a 1-cell-wide line or loop of letters\n" +
            "Other letters/symbols: NPCs, points and landmarks from the lists below. NPCs and points stand on road;\n" +
            "buildings (school hall, keep, library...) fill the block of cells you paint and open their door to the side facing the map's centre\n" +
            "(Door Side Centre: they turn to face the centre).";

        [Tooltip("Unique key, used in names and by quests.")]
        public string zoneKey = "NewZone";
        public string displayName = "New Zone";
        public string levelRange = "Lv 1-3";
        [Tooltip("Untick to leave this zone out of the build.")]
        public bool includeInBuild = true;
        [Tooltip("The castle hub: built at the castle's place (height is ignored), always visible, S is where players arrive, " +
                 "and Street Gate landmarks are the doors to the other zones. Only one zone can be the hub.")]
        public bool isHub;
        [Tooltip("Castle look: the map edge becomes castle walls with towers, on an island in the sea, with leafy trees.")]
        public bool castleStyle;
        [Tooltip("Castle look only: a round island with a round curtain wall just inside the map edge (paint '#' outside the " +
                 "circle). Cells past the circle's edge are left out.")]
        public bool roundCastle;
        [Tooltip("The hub only: the name of a hub modelled in Blender (its layout is Models/Hubs/<name>.txt, made by Tools/blender/lay_<name>.py). " +
                 "The castle is then built from that and the map only says where things are, for the arrows, the book's map and the skylines. " +
                 "Empty: the hub is built from its map, as painted.")]
        public string hubPaper = "";

        [Header("World")]
        [Tooltip("Which world this area is in (1 = Starfall Isle, 2 = Dustwind...). Skylines show only their own world's areas, " +
                 "and shops stock their world's gear.")]
        [Min(1)] public int world = 1;
        [Tooltip("A world's town (World 2 on): you arrive through the portal room's arch for its world (the arch back is at S), " +
                 "its Street Gates are tunnels to that world's streets, and duelling circles work here. One per world.")]
        public bool isTown;
        [Tooltip("The whole zone is a dungeon, entered from the area before it: its four-pad sigil stands in front of its " +
                 "Street Gate there (the castle or a town), whose tunnel stays barred. A party clicks the pads, the countdown " +
                 "runs, and only then are they taken in, arriving at S; the zone is theirs until they've all left, by the " +
                 "tunnel at S or a Dungeon Exit. A Dungeon Start and Gate painted in such a zone mark its inner part (nothing " +
                 "is built for them); a Dungeon Sigil painted there is ignored.")]
        public bool dungeonZone;
        [Tooltip("How this zone's dungeon is built and dressed (its inner part if a Dungeon Start is painted, else the whole of a " +
                 "Dungeon Zone). Each look is its own builder with its own set pieces. Auto picks by Texture Style: Keep = Ruined " +
                 "Keep, Mine = Timber Mine, Boomtown or Desert = Iron Fortress, Undercity = Gilded Casino if the dungeon's name " +
                 "has 'Casino' in it, else Siphon Works. Plain builds no dungeon scenery.")]
        public DungeonLook dungeonLook = DungeonLook.Auto;

        [Header("Placement")]
        [Tooltip("Height the zone is built at, far from the castle (0), keep interior (200) and arena (400). " +
                 "Give every zone its own height at least 100 apart: 600, 700, 800...")]
        public float height = 600f;
        [Tooltip("Town only: build every street its Street Gates lead to beside it, all in one space (one open world: World 3's " +
                 "Bigdig), instead of each on its own island at its own Height. Each street stands just past its gate's tunnel, its " +
                 "entrance facing the town (paint its S on that side); the tunnels still carry you from one to the next, and the " +
                 "districts round you stay in view. A street's Height is then ignored.")]
        public bool openWorld;
        [Tooltip("Open world (town): metres of rock between a town gate's tunnel mouth and its street's tunnel mouth.")]
        public float openWorldGap = 50f;
        [Tooltip("Open world (street): metres above (+) or below (-) the town it stands round.")]
        public float openWorldRise;
        [Tooltip("Size of one map cell in metres. 8 makes 1-cell roads 8 m wide and 3x3 ring plazas 24 m across.")]
        [Range(4f, 16f)] public float cellSize = 8f;

        [Header("Layout")]
        [TextArea(12, 60)] public string map = "#####\n#.S.#\n#####";

        public const string HeightLegend =
            "Height map: one character per map cell (same rows and columns as the map).\n" +
            "0 = ground, 1-9 = raised that many steps, a-e = sunk 1-5 steps. Blank / missing = 0.\n" +
            "Where two paved cells (road, plaza, NPC...) meet at different heights (at most 2 steps) the builder adds stairs;\n" +
            "everywhere else a stone retaining wall. Lawns, trees and water need no stairs. Keep battle-ring plazas flat.";
        [Tooltip(HeightLegend)]
        [TextArea(6, 60)] public string heightMap = "";
        [Tooltip("Height of one step in the height map, in metres.")]
        [Range(0.5f, 4f)] public float heightStep = 1.5f;
        [Tooltip("Rounded corners, in metres (0 = square). Rounds the outer and inner corners of terraces, sunken areas, ponds and " +
                 "the edges where paths meet lawns. Corners next to stairs stay square.")]
        [Range(0f, 3f)] public float cornerRadius = 0f;
        [Tooltip("Railings: along paths at drops and round ponds (solid, with handrails on stairs), and optionally low ones where paths meet lawns.")]
        public RailingMode railings = RailingMode.Drops;

        [Header("Look")]
        [Tooltip("The set of PS1 textures for the ground, walls, buildings, roofs and trees (the colours below tint them).")]
        public ZoneTextureStyle textureStyle = ZoneTextureStyle.Town;
        public Color groundColor = new Color(0.13f, 0.16f, 0.13f);
        public Color roadColor = new Color(0.24f, 0.22f, 0.27f);
        public Color grassColor = new Color(0.18f, 0.24f, 0.16f);
        public Color buildingColor = new Color(0.33f, 0.27f, 0.36f);
        public Color roofColor = new Color(0.16f, 0.1f, 0.2f);
        public Color lowWallColor = new Color(0.3f, 0.28f, 0.3f);
        public Color treeColor = new Color(0.12f, 0.25f, 0.14f);
        [Tooltip("Lamp glow and other accents.")]
        public Color accentColor = new Color(1f, 0.7f, 0.35f);
        [Tooltip("Random building height range (metres).")]
        public Vector2 buildingHeight = new Vector2(7f, 14f);
        [Tooltip("Decorative street lamps along the roads (0 = none, 1 = lots).")]
        [Range(0f, 1f)] public float lampDensity = 0.25f;
        [Tooltip("Street dressing: the foliage, rounded props (barrels, jars, planters, carts, wells...) and drifting particles (smoke, " +
                 "leaves, butterflies, mist, dust...) the builder scatters to make the street feel lived in. 0 = none, 1 = the usual amount, " +
                 "2 = twice as thick. It never stands in the way of NPCs, quest points, stairs, tunnels or duel rings.")]
        [Range(0f, 2f)] public float streetDressing = 1f;

        [Header("Sky")]
        [Tooltip("Sky colour overhead in this zone.")]
        public Color skyTopColor = new Color(0.28f, 0.33f, 0.9f);
        [Tooltip("Sky colour at the horizon (distant islands on the skyline fade toward it).")]
        public Color skyHorizonColor = new Color(1f, 0.68f, 0.52f);
        [Tooltip("Fog colour while you're in this zone.")]
        public Color fogColor = new Color(0.9f, 0.66f, 0.68f);
        [Tooltip("How far off the haze starts, and where it hides everything (metres). 0 = as everywhere else (60 to 260). " +
                 "The camera draws to the furthest of these, so keep it as short as the place allows.")]
        [Min(0f)] public float hazeStart;
        [Min(0f)] public float hazeEnd;
        [Tooltip("World 1 only: how much of the great sun and its solar winds this zone's sky shows (0 = none, 1 = all of it). " +
                 "Their colours follow the sky's horizon colour above.")]
        [Range(0f, 1f)] public float sunStrength = 1f;
        [Tooltip("How far from the castle this zone lies, in metres, along the line of its tunnel. Each area's skyline shows " +
                 "the others where they lie (the castle, the other streets), so it decides how big and hazy it looks.")]
        [Range(400f, 4000f)] public float horizonDistance = 1100f;

        [Header("Music")]
        [Tooltip("Background music while you're in this zone (and its boss tower / secret boss place): the file name in " +
                 "Assets/WizardsVRC/Audio/Music without its extension, e.g. Music_LanternRow. It crossfades in as you arrive and out " +
                 "as you leave, like the hub and combat themes. Blank = its world's Music Track, or none. The hub's own track replaces " +
                 "the castle theme.")]
        public string musicTrack = "";
        [Tooltip("Start this track from the top each time you come back (otherwise it carries on where it left off).")]
        public bool musicRestarts;
        [Tooltip("Background music inside this zone's boss tower instead of the zone's track (file name in Audio/Music, no " +
                 "extension). Blank = its world's Tower Music Track, else the zone's own music. Duels still switch to the combat theme.")]
        public string towerMusicTrack = "";
        [Tooltip("Start the tower track from the top each time you enter the tower.")]
        public bool towerMusicRestarts;

        [Header("Performance")]
        [Tooltip("Small props (lamps, windows, flowers, stalls, merlons...) stop drawing beyond about this many metres. " +
                 "The whole zone is also switched off for a player who isn't in it, and nothing past the fog is drawn.")]
        [Range(30f, 200f)] public float detailDistance = 80f;

        [Header("Door from the castle")]
        [Tooltip("Door position in the castle (Hub-local coordinates).")]
        public Vector3 hubDoorPosition = new Vector3(0f, 2.5f, -81f);
        public float hubDoorYaw;
        [Tooltip("Where you appear in the castle when you come back (Hub-local).")]
        public Vector3 hubReturnPosition = new Vector3(0f, 0.1f, -72f);
        public float hubReturnYaw = 180f;

        [Header("Contents")]
        public List<ZoneNpc> npcs = new List<ZoneNpc>();
        public List<ZonePoint> points = new List<ZonePoint>();
        public List<ZoneEncounter> encounters = new List<ZoneEncounter>();
        public List<ZoneLandmark> landmarks = new List<ZoneLandmark>();
        [Tooltip("A secret boss reached from this street (e.g. the Kraken under Tidewatch Docks): a way down by the water " +
                 "that opens with a side quest, leading to its own arena.")]
        public ZoneSecretBoss secretBoss = new ZoneSecretBoss();

        /// <summary>Map rows, padded to the same width with '#'.</summary>
        public string[] Rows()
        {
            string[] raw = (map ?? "").Replace("\r", "").Split('\n');
            var rows = new List<string>();
            foreach (string r in raw) if (r.Trim().Length > 0) rows.Add(r.TrimEnd());
            int w = 0;
            foreach (string r in rows) w = Mathf.Max(w, r.Length);
            for (int i = 0; i < rows.Count; i++) rows[i] = rows[i].PadRight(w, '#');
            return rows.ToArray();
        }

        /// <summary>Height-map rows (may be shorter or fewer than the map; missing cells are level 0).</summary>
        public string[] HeightRows()
        {
            if (string.IsNullOrEmpty(heightMap)) return new string[0];
            var rows = new List<string>();
            foreach (string r in heightMap.Replace("\r", "").Split('\n')) if (r.Trim().Length > 0) rows.Add(r.TrimEnd());
            return rows.ToArray();
        }

        /// <summary>Level for a height-map character ('0'-'9' up, 'a'-'e' down), or int.MinValue if it isn't one.</summary>
        public static int LevelOf(char c)
        {
            if (c >= '0' && c <= '9') return c - '0';
            if (c >= 'a' && c <= 'e') return -(c - 'a' + 1);
            if (c == ' ' || c == '.') return 0;
            return int.MinValue;
        }

        public ZoneNpc FindNpc(char c)
        {
            foreach (var n in npcs) if (n != null && n.Symbol == c) return n;
            return null;
        }

        public ZonePoint FindPoint(char c)
        {
            foreach (var p in points) if (p != null && p.Symbol == c) return p;
            return null;
        }

        public ZoneLandmark FindLandmark(char c)
        {
            if (landmarks == null) return null;
            foreach (var l in landmarks) if (l != null && l.Symbol == c) return l;
            return null;
        }

        public ZoneEncounter FindEncounter(char ringDigit)
        {
            foreach (var e in encounters) if (e != null && e.Symbol == ringDigit) return e;
            return null;
        }
    }

    [Serializable]
    public class ZoneNpc
    {
        [Tooltip("Map character that places this NPC (one cell).")]
        public string symbol = "T";
        [Tooltip("Key quests use for Talk steps and givers, e.g. Tilda.")]
        public string key = "NewNpc";
        public string displayName = "New NPC";
        public Color robeColor = new Color(0.3f, 0.3f, 0.5f);
        public Color hatColor = new Color(0.15f, 0.15f, 0.3f);
        public bool beard;
        [Tooltip("Facing in degrees (0 = north/up the map). -1 = face the nearest road.")]
        public float facing = -1f;
        [TextArea(1, 4)]
        [Tooltip("What they say when no quest needs them, one line per row (rows can also be stage directions: see CUTSCENES.md).")]
        public string[] defaultDialogue = new[] { "Hello there, young wizard." };
        [Tooltip("Optional voice clips: Audio/Voice/<prefix>_00.wav, _01... (blank = none).")]
        public string voicePrefix = "";
        [Tooltip("Only appears once this quest is started (-1 = always there), e.g. a herald who arrives for the finale.")]
        public int showFromQuest = -1;
        [Tooltip("Leaves once this quest is done (-1 = never), e.g. a spy who flees.")]
        public int hideAfterQuest = -1;

        public char Symbol { get { return string.IsNullOrEmpty(symbol) ? '\0' : symbol[0]; } }
    }

    [Serializable]
    public class ZonePoint
    {
        [Tooltip("Map character that places this point. Several cells with the same character = several of them.")]
        public string symbol = "L";
        [Tooltip("Key quests use for Interact / Explore steps, e.g. Lamp.")]
        public string key = "NewPoint";
        public ZonePointKind kind = ZonePointKind.Interact;
        public ZonePointLook look = ZonePointLook.GlowingItem;
        [Tooltip("Text floating over it (blank = none).")]
        public string label = "";
        [Tooltip("Explore triggers: size in cells (1 = one cell).")]
        [Min(0.25f)] public float triggerSizeCells = 1f;

        public char Symbol { get { return string.IsNullOrEmpty(symbol) ? '\0' : symbol[0]; } }
    }

    [Serializable]
    public class ZoneSecretBoss
    {
        public bool enabled;
        [Tooltip("Its name (titles, signs, the notice when you beat it).")]
        public string displayName = "The Kraken";
        [Tooltip("The way down, placed automatically at the water's edge as far along the street as it can be.")]
        public string entranceLabel = "Diving Bell";
        [Tooltip("Side quest (save id) that opens the way down: open while it's started, and for good once it's done.")]
        public int questId = -1;
        [Tooltip("Shown on the way down while it's shut.")]
        public string lockedHint = "Chained shut. Someone on the docks might know why.";
        [Tooltip("The fight: the first monster is the boss.")]
        public List<int> roster = new List<int>();
        [TextArea(1, 3)] public string greeting = "";
        [Tooltip("Map character where the way in stands (e.g. a station bell). Blank = at the water's edge, as far along the street as it can be.")]
        public string entranceSymbol = "";
        [Tooltip("Bit of CharacterData.towersCleared set when it's beaten (titles; 30 = the Kraken).")]
        [Range(1, 30)] public int clearBit = 30;
    }

    [Serializable]
    public class ZoneEncounter
    {
        [Tooltip("Ring digit 1-9 in the map. Its patrol route uses the matching letter (1 = a, 2 = b ... 9 = i).")]
        public string ringSymbol = "1";
        [Tooltip("Unique name for this encounter.")]
        public string key = "Encounter";
        [Tooltip("Monster ids in the fight. The first takes the boss seat.")]
        public List<int> roster = new List<int> { 1 };
        [Tooltip("How many monsters walk the patrol route.")]
        [Range(0, 10)] public int wanderers = 2;
        [Tooltip("Patrol walking speed (m/s).")]
        public float patrolSpeed = 1.4f;
        [Tooltip("Seconds after a fight before the patrol comes back.")]
        public int respawnSeconds = 20;
        [Tooltip("Non-boss queue fights only (towers): one monster plus one per wizard. Boss fights (first monster a boss) " +
                 "always go by party size: the boss alone for a solo wizard, plus one follower per extra wizard. Street fights " +
                 "start with only the monster that was run into; more join as they're run into or wander into the circle, up " +
                 "to the roster's size plus one per extra wizard (four at most), but only while none of the fight's " +
                 "monsters has been defeated: a defeated monster is never replaced.")]
        public bool scaleWithParty;
        [Tooltip("Even fight, for new players' areas: at most one monster per wizard. Patrol monsters that reach the circle " +
                 "join only while a wizard is unmatched; others fade away. (Overrides Scale With Party.)")]
        public bool evenFight;
        [Tooltip("How many duels this group can have going at once (each is its own ring). Wizards who run into one of its " +
                 "monsters join a fight of the group's nearby with a free seat, or start another at the nearest free ring.")]
        [Range(1, 4)] public int maxFights = 2;
        [Tooltip("Optional: a cutscene that plays when you walk up to this fight's ring (bosses). One line each; \"Name|words\" is spoken " +
                 "by Name, \"!Name|words\" by an enemy (red); a line without a name is the first monster's. It plays on its two placed " +
                 "shots; of the stage directions in CUTSCENES.md, waits, fades, cards and questions work here.")]
        [TextArea(1, 3)] public string[] introLines;
        [Tooltip("Fought somewhere of its own instead of at its ring: Rooftop = on the roof of the building round the ring (World 3's casino), " +
                 "high over the city. Its ring (inside a dungeon) becomes the lift up; win and you come back down beside it. Blank = at its ring.")]
        public string arena = "";

        public char Symbol { get { return string.IsNullOrEmpty(ringSymbol) ? '\0' : ringSymbol[0]; } }
        public char PatrolSymbol { get { char d = Symbol; return d >= '1' && d <= '9' ? (char)('a' + (d - '1')) : '\0'; } }
    }
}

namespace WizardsVRC.EditorTools.WorldData
{
    [Serializable]
    public class ZoneLandmark
    {
        [Tooltip("Map character. Buildings: paint a block of cells with it (the footprint). Fixtures: one cell.")]
        public string symbol = "F";
        public LandmarkKind kind = LandmarkKind.SchoolHall;
        [Tooltip("School Hall: which school.")]
        public School school = School.Fire;
        [Tooltip("Sign text (blank = picked for you).")]
        public string label = "";
        [Tooltip("Street Gate: zone key of the zone it leads to.")]
        public string targetZone = "";
        [Tooltip("Street Gate / Arena Pad: save id of the quest that must be finished first (-1 = always open).")]
        public int requiredQuest = -1;
        [Tooltip("Street Gate / Arena Pad: shown while locked, e.g. \"Finish the Training Grounds first\".")]
        public string lockedHint = "";
        [Tooltip("School halls, the keep, the library and shops: which side the door is on (Auto = the open side facing the map's centre; " +
                 "Centre = the building turns to face the map's centre).")]
        public DoorSide doorSide = DoorSide.Auto;

        public char Symbol { get { return string.IsNullOrEmpty(symbol) ? '\0' : symbol[0]; } }

        /// <summary>Buildings block movement; fixtures (gates, pads, chests...) stand on walkable cells.</summary>
        public bool Solid
        {
            get
            {
                return kind == LandmarkKind.SchoolHall || kind == LandmarkKind.Keep || kind == LandmarkKind.Fountain || kind == LandmarkKind.Library ||
                       kind == LandmarkKind.ShopStall || kind == LandmarkKind.Tower || kind == LandmarkKind.Statue || kind == LandmarkKind.Shop ||
                       kind == LandmarkKind.Waterfall;
            }
        }

        /// <summary>Buildings that fill a block of cells and get a door.</summary>
        public bool IsBuilding
        {
            get { return kind == LandmarkKind.SchoolHall || kind == LandmarkKind.Keep || kind == LandmarkKind.Library || kind == LandmarkKind.Shop; }
        }
    }
}
