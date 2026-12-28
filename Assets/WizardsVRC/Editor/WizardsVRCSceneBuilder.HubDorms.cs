using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using VRC.Udon;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// A hub's private rooms: one on each floor of every house on the castle's sea wall, a row of them in Archrock's cliffs (the
    /// 'dorm' marks on the hub's paper; the houses themselves are part of it). What's in a room is modelled once in eight styles (Models/Dorm,
    /// Tools/blender/props_dorm.py), lit here in the room's own frame, and swapped about by its owner: DormRoom and
    /// DormKeeper do the rest. To add a wallpaper, a floor or a colour, add a line to the lists below.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static DormKeeper _dormKeeper;      // the hub's being built just now

        private static readonly string[] DormThings = { "Bed", "Desk", "Store", "Hearth", "Sofa", "Lamp", "Art", "Pet", "Rug", "Drape" };
        private static readonly string[] DormStyles = { "Scholar", "Meadow", "Tide", "Starlit", "Ember", "Frost", "Gloam", "Clockwork" };

        /// <summary>A wallpaper, a floor or a ceiling: its name, picture, metres a tile and colour.</summary>
        private struct DormSurface
        {
            public string name, picture;
            public float metres;
            public Color tint;
            public DormSurface(string n, string p, float m, string c) { name = n; picture = p; metres = m; float g; tint = HubHue(c, out g); }
        }

        private static readonly DormSurface[] DormWalls =
        {
            new DormSurface("Library damask", "Hub/Damask", 3.6f, "#ffffff"), new DormSurface("Climbing ivy", "Hub/Ivy", 4f, "#ffffff"), new DormSurface("Ship's timbers", "Street/Timber", 1.6f, "#cf9a6c"),
            new DormSurface("Night sky", "Hub/StarPaper", 4f, "#ffffff"), new DormSurface("Sooty brick", "Hub/SootBrick", 3f, "#e8b0a0"), new DormSurface("Blocks of ice", "Hub/Marble", 3.4f, "#a8e4ff"),
            new DormSurface("Plum damask", "Hub/Damask", 3.6f, "#b070a0"), new DormSurface("Brass pipes", "Hub/Pipework", 3.4f, "#ffffff"), new DormSurface("Cream plaster", "Street/Stucco", 4f, "#f6e4c8"),
            new DormSurface("Castle stone", "Hub/CastleStone", 4.2f, "#f0e0e8"), new DormSurface("Mermaid scales", "Hub/FishScale", 3f, "#5ab0c8"), new DormSurface("Rose damask", "Hub/Damask", 3f, "#ffb0c0"),
            new DormSurface("Painted tiles", "Hub/PaintedTile", 2.4f, "#ffffff"), new DormSurface("Woven hangings", "Hub/Woven", 3f, "#ffffff"), new DormSurface("Warm brick", "Hub/Herringbone", 2.6f, "#ffc8a8"),
            new DormSurface("Woven reeds", "Hub/Reed", 3f, "#ffffff"), new DormSurface("Beaten brass", "Hub/Rivet", 2.2f, "#ffd078"), new DormSurface("Patched tin", "Hub/PatchTin", 3.4f, "#ffffff"),
            // (the castle's own rooms' papers: Tools/make_rooms.py)
            new DormSurface("Strawberry stripes", "Rooms/BerryPaper", 3.2f, "#ffffff"), new DormSurface("Sleeping moons", "Rooms/HushPaper", 3.6f, "#ffffff"), new DormSurface("Counting sheep", "Rooms/SheepPaper", 4.2f, "#ffffff"),
            new DormSurface("Roses on a trellis", "Rooms/RosePaper", 3.6f, "#ffffff"), new DormSurface("Sea shells", "Rooms/ShellPaper", 3.8f, "#ffffff"), new DormSurface("Swans", "Rooms/SwanPaper", 4f, "#ffffff"),
            new DormSurface("Crowns", "Rooms/CrestPaper", 3.6f, "#ffffff"), new DormSurface("Old charts", "Rooms/MapPaper", 5f, "#ffffff"), new DormSurface("Moths and keys", "Rooms/QuillPaper", 3.6f, "#ffffff"),
            new DormSurface("Ferns and acorns", "Rooms/FernPaper", 4f, "#ffffff"), new DormSurface("Little storms", "Rooms/BoltPaper", 4f, "#ffffff"), new DormSurface("Friendly ghosts", "Rooms/GhostPaper", 3.6f, "#ffffff"),
            new DormSurface("Sunny stripes", "Rooms/PeachStripe", 3.6f, "#ffffff"), new DormSurface("Harlequin", "Rooms/FeatherPaper", 3.6f, "#ffffff"),
        };

        private static readonly DormSurface[] DormFloors =
        {
            new DormSurface("Parquet", "Hub/Parquet", 3.2f, "#f0c8a0"), new DormSurface("Oak planks", "Hub/Decking", 3f, "#e2b48a"), new DormSurface("Scrubbed boards", "Hub/Decking", 2.6f, "#d4d4cc"),
            new DormSurface("Midnight stars", "Hub/StarPaper", 4.2f, "#8a7ad0"), new DormSurface("Dark flagstones", "Terrain/Flagstone", 3.6f, "#c09a88"), new DormSurface("Fresh snow", "Terrain/MountainSnow", 4f, "#e6f2ff"),
            new DormSurface("Chequered marble", "Hub/Chequer", 3f, "#ffffff"), new DormSurface("Riveted copper", "Hub/Rivet", 2.2f, "#f0a070"), new DormSurface("Brick", "Hub/Herringbone", 2.2f, "#ffffff"),
            new DormSurface("Grass", "Terrain/Grass", 3.4f, "#b0cc88"), new DormSurface("Pale marble", "Hub/Marble", 3.4f, "#fbe6cc"), new DormSurface("Wall-to-wall carpet", "Hub/Woven", 2.4f, "#ffd8f0"),
            new DormSurface("Beach sand", "Terrain/DesertSand", 3f, "#f0d8a0"), new DormSurface("Star mosaic", "Hub/StarMosaic", 4f, "#ffffff"),
            new DormSurface("Copper hexagons", "Hub/HexGrate", 2.2f, "#f0b878"), new DormSurface("Party carpet", "Hub/NeonCarpet", 2.8f, "#ffffff"),
            new DormSurface("Teacup tiles", "Rooms/TeaTiles", 2.7f, "#ffffff"), new DormSurface("Sweetshop tiles", "Rooms/BerryTiles", 2.8f, "#ffffff"), new DormSurface("Old oak, pegged", "Rooms/InnBoards", 2.2f, "#ffffff"),
            new DormSurface("Autumn leaves", "Rooms/LeafFloor", 3.6f, "#ffffff"), new DormSurface("Suits of cards", "Rooms/SuitFloor", 3.6f, "#ffffff"), new DormSurface("Sheet music", "Rooms/StaveFloor", 4.4f, "#ffffff"),
            new DormSurface("A carpet of books", "Rooms/BookCarpet", 4f, "#ffffff"), new DormSurface("Sun and moon tiles", "Rooms/SunMoonTiles", 3f, "#ffffff"), new DormSurface("Dragon scales", "Rooms/ScaleMosaic", 3.2f, "#ffffff"),
            new DormSurface("Star chart", "Rooms/StarChart", 5f, "#ffffff"), new DormSurface("Night under glass", "Rooms/HexGlass", 3.4f, "#ffffff"), new DormSurface("Clouds to lie on", "Rooms/DreamCarpet", 4.4f, "#ffffff"),
            new DormSurface("Painter's boards", "Rooms/SplashBoards", 3.6f, "#ffffff"),
        };

        private static readonly DormSurface[] DormCeilings =
        {
            new DormSurface("Boards", "Hub/Decking", 3f, "#d8ac84"), new DormSurface("Leaves", "Hub/Foliage", 3f, "#8fd860"), new DormSurface("Deck beams", "Street/Timber", 1.6f, "#b8a898"),
            new DormSurface("Night sky", "Hub/StarPaper", 4f, "#ffffff"), new DormSurface("Sooty brick", "Hub/SootBrick", 3f, "#e8b0a0"), new DormSurface("Ice", "Hub/Marble", 3.4f, "#a8e4ff"),
            new DormSurface("Cave rock", "Terrain/MountainRock", 5f, "#8a78b0"), new DormSurface("Dark beams", "Street/Timber", 1.6f, "#cf9a6c"), new DormSurface("White plaster", "Street/Stucco", 4f, "#fff4e0"),
            new DormSurface("Blossom", "Hub/Foliage", 4f, "#ffa6cc"),
            new DormSurface("Painted dawn", "Rooms/DawnSky", 7f, "#ffffff"), new DormSurface("Drawn-up velvet", "Rooms/PleatSky", 4f, "#ffffff"), new DormSurface("Northern lights", "Rooms/Aurora", 8f, "#ffffff"),
        };

        // Each thing in the eight styles, as the stylist's board calls it.
        private static readonly string[][] DormNames =
        {
            new[] { "Four-poster", "Toadstool bed", "Rowing boat", "Crescent moon", "Dragon posts", "Ice sleigh", "Bat-winged velvet", "Brass and cogs" },
            new[] { "Roll-top and owl", "Tree stump", "Chart table", "Star table", "Anvil and slab", "Block of ice", "Desk on claws", "Workbench" },
            new[] { "Bookcase and ladder", "Hollow tree", "Half a boat", "Moon-door cabinet", "Smith's rack", "Ice cupboard", "Three coffins", "Porthole lockers" },
            new[] { "Stone, with a clock", "Clay oven", "Ship's stove", "Moon and star", "Dragon's mouth", "Hearth of ice", "Gargoyles", "Boiler" },
            new[] { "Buttoned leather", "Mossy logs", "Barrel chairs", "Cloud seats", "Iron and hide", "Snow and fur", "Velvet wings", "Riveted armchairs" },
            new[] { "Wheel of candles", "Jars of fireflies", "Ship's lantern", "Moon and stars", "Fire baskets", "Snowflake", "Bat candelabrum", "Bulbs on pipes" },
            new[] { "Scholar's portraits", "Pressed leaves", "The sea's", "The sky's", "Smith's shields", "Winter's", "A family of bats", "Plans and clocks", "Bare walls" },
            new[] { "Owl", "Hedgehog and rabbit", "Octopus", "Starry cat", "Baby dragon", "Two penguins", "Black cat", "Clockwork dog", "Nobody" },
            new[] { "Sun and moon", "Leaf", "Scallop shell", "Star", "Flames", "White fur", "Bat", "Cog", "None" },
            new[] { "Tied-back curtains", "Vines", "Reefed sail", "Starry gauze", "Chain and iron", "Icicles and fur", "Velvet swags", "Blind on cogs", "None" },
        };

        private static readonly string[] DormClothNames = { "Royal blue", "Poppy", "Sea blue", "Violet", "Brick red", "Ice blue", "Plum", "Teal", "Rose", "Gold", "Green", "Cream", "Ink", "Pink", "Lilac", "Amber" };
        private static readonly string[] DormCloth = { "#5a6ad0", "#e8704c", "#3a9ad0", "#8a5cf0", "#c84a30", "#8fd0ff", "#8a2a5a", "#3a9a92", "#c84a72", "#ffd070", "#6fc04a", "#f0e8e0", "#3a3a4a", "#ff9ac8", "#b08aff", "#e8a04c" };
        private static readonly string[] DormWoodNames = { "Oak", "Walnut", "Driftwood", "Midnight", "Charred", "Frosted", "Ebony", "Cherry", "Birch", "White", "Mossy", "Red lacquer" };
        private static readonly string[] DormWood = { "#a06a40", "#8a5c38", "#7a8a9a", "#5a5a9a", "#5a3a30", "#d8e8f8", "#3a2838", "#9a6a48", "#d8b078", "#f0ece4", "#6a8a5a", "#c84a4a" };
        private static readonly string[] DormLightNames = { "Candle", "Firefly", "Lantern", "Starlight", "Ember", "Frost", "Violet", "Filament", "White", "Rose", "Sea green", "Red" };
        private static readonly string[] DormLights = { "#ffd890", "#d8ff90", "#fff0c0", "#ffe890", "#ffb050", "#a8e8ff", "#c090ff", "#ffc870", "#ffffff", "#ff9ac8", "#80ffd0", "#ff8060" };
        private static readonly string[] DormBrightNames = { "Cosy", "Bright", "Low", "Night" };
        private static readonly float[] DormBright = { 1f, 1.35f, 0.5f, 0.12f };
        private static readonly string[] DormCrestNames = { "Owl", "Leaf", "Shell", "Star", "Flame", "Snowflake", "Bat", "Cog" };
        private static readonly string[] DormMagicNames = { "None", "Golden motes", "Petals", "Snow", "Bubbles", "Embers", "Fireflies", "Falling stars" };
        private static readonly string[] DormChoiceNames = { "Walls", "Floor", "Ceiling", "Bed", "Desk", "Shelves", "Hearth", "Seats", "Lamps", "Pictures", "Companion", "Rug", "Curtains", "Cloth", "Wood", "Lamplight", "Brightness", "Crest", "Magic" };
        private static readonly int[] DormThemeMagic = { 1, 2, 4, 7, 5, 3, 6, 1 };

        private static IEnumerable<string> DormPictures()
        {
            foreach (var l in new[] { DormWalls, DormFloors, DormCeilings }) foreach (var s in l) yield return s.picture;
        }

        /// <summary>Every model a dorm room may hold.</summary>
        private static List<string> DormModels()
        {
            var l = new List<string>();
            foreach (string s in new[] { "Walls", "Floor", "Ceil", "Trim", "Door", "Plate", "Board", "Mirror", "Fire" }) l.Add("Dorm/Dorm" + s);
            foreach (string t in DormThings) for (int k = 0; k < 8; k++) l.Add("Dorm/Dorm" + t + k);
            for (int k = 0; k < 8; k++) l.Add("Dorm/DormCrest" + k);
            return l;
        }

        // ------------------------------------------------------------------ their light

        /// <summary>
        /// The room's things as meshes of their own, lit in the room's frame: each corner keeps how much daylight, lamplight and
        /// firelight reaches it, and whose colour it wears, so the owner can change the colours without anything being worked
        /// out again. Every style is lit with its own furniture round it.
        /// </summary>
        private static void DormMeshes(HubPaper paper, Dictionary<string, HubForm> forms, List<Mesh> made)
        {
            var pieces = new Dictionary<string, HubPiece>();
            foreach (string m in DormModels())
            {
                var q = new HubPiece { model = m, name = "", flags = "", group = "Dorm", pos = Vector3.zero, turn = Vector3.zero, scale = Vector3.one, slots = new Dictionary<string, string>() };
                Settle(q, FormOf(m, forms));
                if (q.form != null) pieces[m.Substring(5)] = q;
            }
            var lamps = new[]
            {
                new HubLamp { pos = new Vector3(1.5f, 3.4f, 3f), r = 1.05f, reach = 9.5f }, new HubLamp { pos = new Vector3(-3.6f, 2.6f, 6.6f), r = 0.7f, reach = 6f },
                new HubLamp { pos = new Vector3(4.1f, 0.9f, 2.9f), r = 0.85f, reach = 6f, fire = true }, new HubLamp { pos = new Vector3(0f, 2.7f, 8.5f), r = 0.7f, reach = 8f },
            };
            var lights = new HubLight[8];
            for (int k = 0; k < 8; k++)
            {
                var parts = new List<float[]>();
                foreach (string s in new[] { "DormWalls", "DormFloor", "DormCeil", "DormBed" + k, "DormDesk" + k, "DormStore" + k, "DormHearth" + k, "DormSofa" + k })
                    if (pieces.ContainsKey(s)) parts.Add(ShadeOf(pieces[s], null, 0.12f));
                int n = 0;
                foreach (var p in parts) n += p.Length;
                var all = new float[n];
                n = 0;
                foreach (var p in parts) { System.Array.Copy(p, 0, all, n, p.Length); n += p.Length; }
                lights[k] = new HubLight { lamps = lamps, tree = new LightTree(all, n / 9) };
                lights[k].Ready();
            }
            // What they do by themselves: a sheet of numbers for the lot (HubRigs.cs), every hub's its own.
            var sheet = new RigSheet();
            foreach (var q in pieces.Values)
            {
                q.rig = RigOf(q.model);
                if (q.rig != null) sheet.Add(q);
            }
            Vector4 start;
            AssetDatabase.DeleteAsset(DormRigsPath(paper.name));
            AssetDatabase.CreateAsset(sheet.Numbers(paper.name + "_DormRigs", out start), DormRigsPath(paper.name));
            HubPaper dorm = DormPaper();
            var names = new List<string>(pieces.Keys);
            var done = new HubPart[names.Count];
            var shine = new bool[names.Count][];
            for (int i = 0; i < names.Count; i++)
            {
                // (Asks for the hub's picture the first time, which has to be done on this thread.)
                var f = pieces[names[i]].form;
                shine[i] = new bool[f.wears.Length];
                for (int p = 0; p < f.wears.Length; p++)
                {
                    Vector4 page;
                    string w = f.wears[p];
                    int cut = w.IndexOf("__");
                    if (cut > 0 && dorm.pages.TryGetValue(w.Substring(0, cut), out page)) shine[i][p] = Shines(dorm, f, p, page);
                    if (w[0] != '@' && !dorm.pages.ContainsKey(cut > 0 ? w.Substring(0, cut) : w)) Debug.LogError("[WizardsVRC] The dorms' picture has no page for " + names[i] + " (" + w + ").");
                }
            }
            System.Threading.Tasks.Parallel.For(0, names.Count, () => new HubScratch(), (i, loop, s) =>
            {
                char last = names[i][names[i].Length - 1];
                bool outside = names[i] == "DormDoor" || names[i] == "DormPlate" || names[i].StartsWith("DormCrest");
                done[i] = DormPart(paper, dorm, pieces[names[i]], names[i], lights[char.IsDigit(last) ? last - '0' : 0], shine[i], outside, s);
                return s;
            }, s => { });
            foreach (var p in done)
            {
                if (p.tile.Count > 0) { made.Add(PackCorners(p.name, p.tile.ToArray(), p.triangles, TileLayout)); continue; }
                Mesh m = PackCorners(p.name, p.room.ToArray(), p.triangles, RoomLayout, p.second);
                m.bounds = new Bounds(m.bounds.center, m.bounds.size + Vector3.one * (p.triangles.Count > p.second ? 1.6f : 0.8f));     // (what moves may reach a little further than where it stood)
                made.Add(m);
            }
            // What each can be bumped into by (the room's up a step from z 5.5 on).
            foreach (string n in names)
            {
                bool solid = n == "DormTrim" || n == "DormBoard" || n == "DormMirror";
                foreach (string t in DormSolids) solid |= n.StartsWith("Dorm" + t);
                if (!solid) continue;
                var q = pieces[n];
                var at = new List<Vector3>();
                var tris = new List<int>();
                foreach (var b in BodyOf(q.form, q, p => p.z > 5.5f ? 0.5f : 0f, 0.13f))
                {
                    int from = at.Count;
                    for (int i = 0; i < 8; i++) at.Add(b.center + new Vector3(((i & 1) == 0 ? -0.5f : 0.5f) * b.size.x, ((i & 2) == 0 ? -0.5f : 0.5f) * b.size.y, ((i & 4) == 0 ? -0.5f : 0.5f) * b.size.z));
                    for (int i = 0; i < HubBoxFaces.Length; i += 4)
                    {
                        tris.AddRange(new[] { from + HubBoxFaces[i], from + HubBoxFaces[i + 1], from + HubBoxFaces[i + 2] });
                        tris.AddRange(new[] { from + HubBoxFaces[i], from + HubBoxFaces[i + 2], from + HubBoxFaces[i + 3] });
                    }
                }
                if (at.Count == 0) continue;
                var m = new Mesh { name = "Dorm|" + n + DormBody };
                m.SetVertices(at);
                m.SetTriangles(tris, 0);
                m.RecalculateBounds();
                made.Add(m);
            }
        }

        /// <summary>The things in a dorm you'd walk into, and what their bodies' names end with.</summary>
        private static readonly string[] DormSolids = { "Bed", "Desk", "Store", "Hearth", "Sofa", "Lamp", "Pet" };
        private const string DormBody = " body";

        private static HubPart DormPart(HubPaper paper, HubPaper dorm, HubPiece q, string name, HubLight light, bool[] shines, bool outside, HubScratch s)
        {
            var f = q.form;
            LightPiece(q, light, s);
            var to = new HubPart { name = "Dorm|" + name };
            int n = f.corners.Length;
            bool joints = q.rig != null && f.jointA != null;
            for (int part = 0; part < f.triangles.Length; part++)
            {
                string w = f.wears[part];
                bool tiled = w[0] == '@';
                int cut = w.IndexOf("__");
                string slot = tiled ? "" : cut > 0 ? w.Substring(cut + 2) : "";
                Vector4 page = Vector4.zero;
                if (!tiled) dorm.pages.TryGetValue(cut > 0 ? w.Substring(0, cut) : w, out page);
                // Whose colour: its own (plain, or its own but shining), the cloth's, the wood's, the lamps'.
                byte whose = 0, glow = 0;
                Color own = Color.white;
                if (slot == "Fabric") whose = 85;
                else if (slot == "Timber") whose = 170;
                else if (slot == "Glow" && name != "DormFire") { whose = 255; glow = shines[part] ? (byte)228 : (byte)110; }
                else if (slot.Length > 0)
                {
                    string said;
                    float g = 0f;
                    if (name == "DormFire") { own = new Color(1f, 0.62f, 0.22f); g = 1f; }
                    else if (paper.wear.TryGetValue(slot, out said)) own = HubHue(said, out g);
                    if (g > 0f || shines[part]) { whose = 30; glow = 228; }
                }
                Color ol = own.linear;
                Roomy(ref s.map, n);
                for (int i = 0; i < n; i++) s.map[i] = -1;
                foreach (int v in f.triangles[part])
                {
                    int at = s.map[v];
                    if (at < 0)
                    {
                        s.map[v] = at = tiled ? to.tile.Count : to.room.Count;
                        Seen e = s.seen[s.spotOf[v]];
                        Vector3 p = s.at[v], face = s.face[v];
                        float day, lamp = 0f, fire = 0f;
                        if (outside) { day = 0.95f + 0.25f * face.y; lamp = 0.35f; }
                        else
                        {
                            day = (1f - e.open) * 0.56f * (0.94f + 0.08f * face.y) + e.open;
                            for (int k = e.lampsFrom; k < e.lampsFrom + e.lamps; k++)
                            {
                                HubLamp l = light.lamps[s.lampsSeen[k]];
                                float fall = HubLight.Falling(l, p, face) * l.r * 1.3f;
                                if (l.fire) fire += fall;
                                else if (l.pos.z > 8f) day += fall;
                                else lamp += fall;
                            }
                        }
                        if (f.shade != null) { float dark = Mathf.Lerp(1f, f.shade[v].grayscale, f.shade[v].a); day *= dark; lamp *= dark; fire *= dark; }
                        Vector2 uv = f.uvs[v];
                        var kept = new Color32(Kept(day), Kept(lamp), Kept(fire), glow);
                        if (tiled) to.tile.Add(new TileCorner { at = p, light = kept, u = Mathf.FloatToHalf(uv.x), v = Mathf.FloatToHalf(uv.y) });
                        else
                            to.room.Add(new RoomCorner
                            {
                                at = p, light = kept, u = Sixteen(page.x + uv.x * page.z), v = Sixteen(page.y + uv.y * page.w),
                                r = Sixteen(Mathf.Sqrt(ol.r)), g = Sixteen(Mathf.Sqrt(ol.g)), b = Sixteen(Mathf.Sqrt(ol.b)), whose = (ushort)(whose * 257),
                                jointA = joints ? JointOf(q, f.jointA[v]) : (ushort)0, jointB = joints ? JointOf(q, f.jointB[v]) : (ushort)0, pull = joints ? Sixteen(f.pull[v]) : (ushort)0,
                            });
                    }
                    to.triangles.Add(at);
                }
            }
            to.second = to.triangles.Count;
            if (q.rig == null || to.tile.Count > 0) return to;
            // What comes off it (steam, sparks, snoring): cards, drawn in the renderer's second material.
            var cards = new HubPart();
            AddEffects(q, cards, paper);
            int first = to.room.Count;
            foreach (var c in cards.fx) to.room.Add(new RoomCorner { at = c.at, light = c.light, u = c.u, v = c.v, r = c.a, g = c.b, b = c.c, whose = c.d });
            foreach (int t in cards.triangles) to.triangles.Add(first + t);
            return to;
        }

        // ------------------------------------------------------------------ the rooms

        private static string DormTheme(int k)
        {
            string s = "";
            for (int i = 0; i < DormKeeper.CHOICES; i++)
            {
                int v = i == DormKeeper.BRIGHT ? 0 : i == DormKeeper.MAGIC ? DormThemeMagic[k] : k;
                s += DormKeeper.LETTERS[v];
            }
            return s;
        }

        /// <summary>fx: what the things' effects are drawn in (none on walls and floors).</summary>
        private static GameObject DormPiece(Transform parent, string name, Mesh m, Material mat, Material fx = null)
        {
            var go = Child(parent, name, Vector3.zero).gameObject;
            go.AddComponent<MeshFilter>().sharedMesh = m;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterials = fx != null ? new[] { mat, fx } : new[] { mat };
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off;
            r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
            return go;
        }

        private static void BuildDorms(Transform root, HubPaper paper, HubMeshes made, HubMats mats, Dictionary<string, int> layers, List<UdonSharpBehaviour> b)
        {
            _dormKeeper = null;
            var marks = paper.Marks("dorm");
            if (marks.Count == 0) return;
            var mesh = new Dictionary<string, Mesh>();
            foreach (var m in made.meshes) if (m.name.StartsWith("Dorm|")) mesh[m.name.Substring(5)] = m;
            System.Func<string, Mesh> get = n =>
            {
                Mesh m;
                if (!mesh.TryGetValue(n, out m)) Debug.LogError("[WizardsVRC] The dorms have no " + n + ".");
                return m;
            };
            // Indoors by day: soft violet; the outside of a door a good deal brighter.
            mats.room.SetColor("_Day", new Color(0.76f, 0.7f, 0.82f));
            mats.roomTiles.SetColor("_Day", new Color(0.76f, 0.7f, 0.82f));
            foreach (var m in new[] { mats.room, mats.roomTiles }) m.SetColor("_Fire", new Color(1f, 0.68f, 0.36f));
            Material front = HubMat(paper.name + "_DormFront", "HUB_ROOM HUB_RIG");
            front.mainTexture = mats.room.mainTexture;
            front.SetTexture("_Rigs", mats.room.GetTexture("_Rigs"));
            front.SetVector("_RigsAt", mats.room.GetVector("_RigsAt"));
            front.SetFloat("_GlowAlpha", 1f);
            front.SetColor("_Day", new Color(1f, 0.95f, 0.98f));

            Transform holder = Child(root, "Dorms", Vector3.zero);
            var keeper = HubScript<DormKeeper>(HubWork(root, "DormKeeper"), b);
            _dormKeeper = keeper;

            // ---- what there is to choose from
            var surfaces = new[] { DormWalls, DormFloors, DormCeilings };
            var layer = new List<int>();
            var metres = new List<float>();
            var tint = new List<Color>();
            var names = new List<string>();
            var counts = new List<int>();
            foreach (var l in surfaces)
            {
                counts.Add(l.Length);
                foreach (var s in l)
                {
                    int at;
                    if (!layers.TryGetValue(s.picture, out at)) Debug.LogError("[WizardsVRC] The dorms' " + s.name + " has no picture " + s.picture + ".");
                    float gain = TexGain(s.picture.Substring(s.picture.LastIndexOf('/') + 1));
                    layer.Add(at);
                    metres.Add(s.metres);
                    tint.Add(new Color(Mathf.Clamp01(s.tint.r * gain), Mathf.Clamp01(s.tint.g * gain), Mathf.Clamp01(s.tint.b * gain)));
                    names.Add(s.name);
                }
            }
            foreach (var l in new[] { DormNames[0], DormNames[1], DormNames[2], DormNames[3], DormNames[4], DormNames[5], DormNames[6], DormNames[7], DormNames[8], DormNames[9], DormClothNames, DormWoodNames, DormLightNames, DormBrightNames, DormCrestNames, DormMagicNames })
            {
                counts.Add(l.Length);
                names.AddRange(l);
            }
            keeper.counts = counts.ToArray();
            keeper.names = names.ToArray();
            keeper.choiceNames = (string[])DormChoiceNames.Clone();
            keeper.surfaceLayer = layer.ToArray();
            keeper.surfaceMetres = metres.ToArray();
            keeper.surfaceTint = tint.ToArray();
            var things = new List<Mesh>();
            foreach (string t in DormThings) for (int k = 0; k < 8; k++) things.Add(get("Dorm" + t + k));
            keeper.things = things.ToArray();
            var bodies = new List<Mesh>();
            foreach (string t in DormThings)
                for (int k = 0; k < 8; k++)
                {
                    Mesh body;
                    bodies.Add(mesh.TryGetValue("Dorm" + t + k + DormBody, out body) ? body : null);
                }
            keeper.bodies = bodies.ToArray();
            keeper.styles = 8;
            keeper.crests = new Mesh[8];
            for (int k = 0; k < 8; k++) keeper.crests[k] = get("DormCrest" + k);
            System.Func<string[], Color[]> hues = l => { var c = new Color[l.Length]; float g; for (int i = 0; i < c.Length; i++) c[i] = HubHue(l[i], out g); return c; };
            keeper.cloths = hues(DormCloth);
            keeper.woods = hues(DormWood);
            keeper.lights = hues(DormLights);
            keeper.brightness = (float[])DormBright.Clone();
            keeper.themes = new string[8];
            for (int k = 0; k < 8; k++) keeper.themes[k] = DormTheme(k);
            keeper.themeNames = (string[])DormStyles.Clone();
            keeper.suites = HubSuites;

            // ---- the rooms themselves
            var rooms = new DormRoom[marks.Count];
            keeper.houseAt = new int[24];
            for (int i = 0; i < 24; i++) keeper.houseAt[i] = -1;
            if (!DormsRoundRim(marks)) DormPlan(root, keeper, marks);
            foreach (var m in marks)
            {
                int n = (int)m.Num("n");
                int bay = Mathf.RoundToInt(Mathf.Repeat(Mathf.Atan2(m.pos.x, m.pos.z) * Mathf.Rad2Deg, 360f) / 15f) % 24;
                keeper.houseAt[bay] = (int)m.Num("house");          // (only the rim's keeper asks)
                rooms[n] = DormRoomAt(root, holder, m, n, get, mesh, mats, front, keeper, b);
            }
            keeper.rooms = rooms;
            DormKit(holder, keeper, b);
            HubDesks(root, paper, keeper, marks, b);
            Debug.Log("[WizardsVRC] Dorms: " + rooms.Length + " rooms, " + names.Count + " things to choose from in each.");
        }

        /// <summary>
        /// The key desks (the paper's 'desk' marks, each the middle of a board's slate): a picture of the place from straight above
        /// (Textures/Hub/Plan*.png, drawn by Tools/make_hub_plans.py) with a light on it for every room, green while it's free; a
        /// button that gives you a room and takes you to it; and who has which.
        /// </summary>
        private static void HubDesks(Transform root, HubPaper paper, DormKeeper keeper, List<HubMark> marks, List<UdonSharpBehaviour> b)
        {
            var desks = paper.Marks("desk");
            if (desks.Count == 0) return;
            const float side = 1430f, left = -430f, down = -58f, right = 738f, wide = 820f;       // (pixels, a thousand to a metre)
            bool stairs = false;                    // (rooms over rooms: side by side on the plan)
            foreach (var m in marks) if (m.Num("floor") > 0f) stairs = true;
            Texture2D plan = TileTexture("Assets/WizardsVRC/Textures/Hub/Plan" + paper.name + ".png");
            Color gold = new Color(1f, 0.82f, 0.45f), pale = new Color(0.95f, 0.9f, 0.8f), dark = new Color(0.1f, 0.07f, 0.13f, 0.98f);
            keeper.freeColour = new Color(0.36f, 0.78f, 0.34f);
            keeper.myColour = new Color(1f, 0.8f, 0.28f);
            keeper.takenColour = new Color(0.36f, 0.6f, 1f);
            keeper.lockedColour = new Color(0.9f, 0.32f, 0.3f);
            keeper.keys = HubSpeaker(HubWork(root, "DormKeys"), HubSound("Keys"), 0.7f, 30f);
            keeper.keys.spatialBlend = 0f;
            UdonBehaviour target = UdonSharpEditorUtility.GetBackingUdonBehaviour(keeper);
            var lights = new Image[desks.Count * marks.Count];
            Text[] news = new Text[desks.Count], who = new Text[desks.Count], button = new Text[desks.Count];
            var giveUp = new GameObject[desks.Count];
            for (int d = 0; d < desks.Count; d++)
            {
                HubMark at = desks[d];
                float across = at.Num("across", 320f);          // how many metres the picture shows
                Vector3 middle = new Vector3(at.Num("atx"), 0f, at.Num("atz"));
                var rt = HubBoard(root, "KeyDesk" + d, at.pos + at.Forward * 0.02f, Quaternion.LookRotation(-at.Forward), new Vector2(2.36f, 1.74f), dark);
                HubWords(rt, "Title", new Vector2(0f, 768f), new Vector2(2300f, 130f), "A room of your own", 104, TextAnchor.MiddleCenter, gold);

                // ---- the plan, and a light on it for every room
                var raw = Rect(rt, "Plan", new Vector2(left, down), new Vector2(side, side)).gameObject.AddComponent<RawImage>();
                raw.texture = plan;
                raw.raycastTarget = false;
                System.Func<Vector3, Vector2> on = p => new Vector2(left + (p.x - middle.x) / across * side, down + (p.z - middle.z) / across * side);
                foreach (var m in marks)
                {
                    int n = (int)m.Num("n");
                    float aside = !stairs ? 0f : m.Num("floor") > 0f ? 8.6f : -8.6f;
                    var light = Button(rt, "Room" + n, on(m.pos + m.Rot * new Vector3(aside, 0f, 4.5f)), new Vector2(72f, 72f), (n + 1).ToString(), keeper.freeColour, UdonSharpEditorUtility.GetBackingUdonBehaviour(keeper.rooms[n]), nameof(DormRoom.Visit));
                    SetUiSprite(light.GetComponent<Image>(), UiSprite("KeyRoom"), 3f);
                    var number = light.GetComponentInChildren<Text>();
                    number.fontSize = 34;
                    number.color = new Color(0.08f, 0.06f, 0.1f);
                    number.rectTransform.offsetMin = Vector2.zero;
                    number.rectTransform.offsetMax = new Vector2(0f, -26f);        // (on its walls, under the roof)
                    lights[d * marks.Count + n] = light.GetComponent<Image>();
                }
                UiImage(rt, "YouAreHere", on(at.pos), new Vector2(96f, 96f), "HereStar", Color.white, 3f);
                HubWords(rt, "Hint", new Vector2(left, -812f), new Vector2(side, 80f), "Press a house to go to its door. The star is where you are.", 44, TextAnchor.MiddleCenter, pale);

                // ---- beside it: the key, and who's in
                news[d] = HubWords(rt, "News", new Vector2(right, 598f), new Vector2(wide, 130f), "", 52, TextAnchor.MiddleCenter, pale);
                var big = Button(rt, "GiveMeARoom", new Vector2(right, 420f), new Vector2(wide, 200f), "Give me a room", new Color(0.25f, 0.5f, 0.2f), target, nameof(DormKeeper.DeskRoom));
                button[d] = big.GetComponentInChildren<Text>();
                button[d].fontSize = 74;
                giveUp[d] = Button(rt, "GiveUp", new Vector2(right, 262f), new Vector2(wide, 90f), "Hand back the key", new Color(0.42f, 0.18f, 0.16f), target, nameof(DormKeeper.DeskGiveUp));
                giveUp[d].GetComponentInChildren<Text>().fontSize = 46;
                giveUp[d].SetActive(false);
                HubWords(rt, "WhoTitle", new Vector2(right, 158f), new Vector2(wide, 80f), "Who's in", 56, TextAnchor.MiddleLeft, gold);
                who[d] = HubWords(rt, "Who", new Vector2(right, -258f), new Vector2(wide, 740f), "", 40, TextAnchor.UpperLeft, pale);
                who[d].verticalOverflow = VerticalWrapMode.Truncate;
                string[] says = { "free", "yours", "come in", "locked" };
                Color[] shows = { keeper.freeColour, keeper.myColour, keeper.takenColour, keeper.lockedColour };
                for (int k = 0; k < 4; k++)
                {
                    float x = right - wide * 0.5f + 36f + 420f * (k % 2), y = -700f - 88f * (k / 2);
                    UiImage(rt, "Means" + k, new Vector2(x, y), new Vector2(72f, 72f), "KeyRoom", shows[k], 3f);
                    HubWords(rt, "MeansSays" + k, new Vector2(x + 210f, y - 6f), new Vector2(320f, 80f), says[k], 46, TextAnchor.MiddleLeft, pale);
                }
            }
            keeper.deskLights = lights;
            keeper.deskNews = news;
            keeper.deskWho = who;
            keeper.deskButton = button;
            keeper.deskGiveUp = giveUp;
        }

        /// <summary>Whether they stand round the castle's rim (found by their bearing) or anywhere else (found on a plan).</summary>
        private static bool DormsRoundRim(List<HubMark> marks)
        {
            foreach (var m in marks) { float r = new Vector2(m.pos.x, m.pos.z).magnitude; if (r < 130f || r > 150f) return false; }
            return true;
        }

        /// <summary>A plan of where the rooms are, a metre to a cell, so the keeper needn't ask every room whether somebody's in it.</summary>
        private static void DormPlan(Transform root, DormKeeper keeper, List<HubMark> marks)
        {
            Vector3 lo = Vector3.one * 1e9f, hi = -lo;
            System.Func<HubMark, Vector3, Vector3> at = (m, p) => root.TransformPoint(m.pos + m.Rot * p);
            Vector3 a0 = new Vector3(-5.5f, -0.7f, -0.1f), b0 = new Vector3(5.5f, 5f, 9.4f);
            var corners = new[] { a0, b0, new Vector3(a0.x, b0.y, b0.z), new Vector3(b0.x, a0.y, a0.z) };
            foreach (var m in marks)
                foreach (var p in corners) { lo = Vector3.Min(lo, at(m, p)); hi = Vector3.Max(hi, at(m, p)); }
            float high = hi.y - lo.y > 8f ? 1f : hi.y - lo.y + 0.01f;          // (rooms at one height need only one storey of plan)
            keeper.planFrom = lo;
            keeper.planCell = new Vector3(1f, high, 1f);
            keeper.planWide = Mathf.CeilToInt(hi.x - lo.x);
            keeper.planDeep = Mathf.CeilToInt(hi.z - lo.z);
            keeper.planHigh = Mathf.CeilToInt((hi.y - lo.y) / high);
            var plan = new int[keeper.planWide * keeper.planDeep * keeper.planHigh];
            var gap = new float[plan.Length];
            for (int i = 0; i < plan.Length; i++) { plan[i] = -1; gap[i] = 0.8f; }
            foreach (var m in marks)
            {
                Vector3 l = Vector3.one * 1e9f, h = -l;
                foreach (var p in corners) { l = Vector3.Min(l, at(m, p) - lo); h = Vector3.Max(h, at(m, p) - lo); }
                Quaternion back = Quaternion.Inverse(root.rotation * m.Rot);
                for (int y = Mathf.Max(0, Mathf.FloorToInt(l.y / high)); y <= Mathf.Min(keeper.planHigh - 1, Mathf.FloorToInt(h.y / high)); y++)
                    for (int z = Mathf.Max(0, Mathf.FloorToInt(l.z)); z <= Mathf.Min(keeper.planDeep - 1, Mathf.FloorToInt(h.z)); z++)
                        for (int x = Mathf.Max(0, Mathf.FloorToInt(l.x)); x <= Mathf.Min(keeper.planWide - 1, Mathf.FloorToInt(h.x)); x++)
                        {
                            // (A room may stand at any angle: the cell's whichever room's it's deepest in, or nearest to.)
                            Vector3 p = back * (lo + new Vector3(x + 0.5f, 0f, z + 0.5f) - root.TransformPoint(m.pos));
                            float d = Mathf.Max(Mathf.Max(a0.x - p.x, p.x - b0.x), Mathf.Max(a0.z - p.z, p.z - b0.z));
                            int i = (y * keeper.planDeep + z) * keeper.planWide + x;
                            if (d >= gap[i]) continue;
                            gap[i] = d;
                            plan[i] = (int)m.Num("n");
                        }
            }
            keeper.plan = plan;
        }

        private static DormRoom DormRoomAt(Transform root, Transform holder, HubMark m, int n, System.Func<string, Mesh> get, Dictionary<string, Mesh> mesh, HubMats mats, Material front, DormKeeper keeper, List<UdonSharpBehaviour> b)
        {
            Transform t = Child(holder, "Room" + n, m.pos);
            t.localRotation = m.Rot;
            var room = HubScript<DormRoom>(HubWork(root, "DormRoom" + n), b);
            room.keeper = keeper;
            room.number = n;
            room.frame = t;
            room.first = DormTheme((n * 3 + n / 8) % 8);

            // ---- the door, its crest, the plate beside it
            Transform hinge = Child(t, "Door", new Vector3(-3.85f, 0f, -0.05f));
            var leaf = DormPiece(hinge, "Leaf", get("DormDoor"), front, mats.roomFx);
            HubClick(ClickBox(hinge, "Handle", new Vector3(0.93f, 1.42f, 0f), Quaternion.identity, new Vector3(1.86f, 2.8f, 0.34f)), room, nameof(DormRoom.DoorClicked), "Door", b);
            var crest = DormPiece(hinge, "Crest", get("DormCrest0"), front, mats.roomFx);
            crest.transform.localPosition = new Vector3(0.93f, 2.02f, -0.075f);
            crest.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);
            room.door = hinge;
            room.crest = crest.GetComponent<MeshFilter>();
            var stop = Child(t, "DoorShut", new Vector3(-2.9f, 1.45f, -0.1f)).gameObject;
            stop.AddComponent<BoxCollider>().size = new Vector3(1.9f, 2.9f, 0.16f);
            room.doorway = stop;
            var plate = DormPiece(t, "Plate", get("DormPlate"), front, mats.roomFx);
            plate.transform.localPosition = new Vector3(-0.12f, 2.36f, -0.33f);
            plate.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);
            plate.transform.localScale = Vector3.one * 1.12f;
            room.plate = WorldText(t, "PlateName", new Vector3(-0.12f, 2.34f, -0.47f), Quaternion.identity, new Vector2(520, 300), 0.0019f, "Free room", 54);
            room.plate.color = HubInk;
            Font pixel = PixelFont();
            if (pixel != null) room.plate.font = pixel;
            HubClick(ClickBox(t, "PlateClick", new Vector3(-0.12f, 2.3f, -0.42f), Quaternion.identity, new Vector3(1.2f, 0.9f, 0.3f)), room, nameof(DormRoom.PlateClicked), "Take, lock or knock", b);
            room.outside = Child(t, "Outside", new Vector3(-2.9f, 0.08f, -1.5f));
            room.outside.localRotation = Quaternion.Euler(0f, 180f, 0f);
            room.within = Child(t, "Within", new Vector3(-2.6f, 0.08f, 1.5f));
            room.knock = HubSpeaker(leaf, HubSound("Knock"), 0.9f, 16f);
            room.knock.minDistance = 2f;

            // ---- what's inside
            Transform inside = Child(t, "Inside", Vector3.zero);
            room.inside = inside.gameObject;
            room.walls = DormPiece(inside, "Walls", get("DormWalls"), mats.roomTiles).GetComponent<Renderer>();
            room.floors = DormPiece(inside, "Floor", get("DormFloor"), mats.roomTiles).GetComponent<Renderer>();
            room.ceiling = DormPiece(inside, "Ceiling", get("DormCeil"), mats.roomTiles).GetComponent<Renderer>();
            var painted = new List<Renderer>();
            painted.Add(DormPiece(inside, "Woodwork", get("DormTrim"), mats.room, mats.roomFx).GetComponent<Renderer>());
            var board = DormPiece(inside, "Board", get("DormBoard"), mats.room, mats.roomFx);
            board.transform.localPosition = new Vector3(-0.45f, 1.6f, 0.02f);
            painted.Add(board.GetComponent<Renderer>());
            var mirror = DormPiece(inside, "MirrorFrame", get("DormMirror"), mats.room, mats.roomFx);
            mirror.transform.localPosition = new Vector3(2.3f, 0.12f, 0.02f);
            painted.Add(mirror.GetComponent<Renderer>());
            painted.Add(DormPiece(inside, "Fire", get("DormFire"), mats.room, mats.roomFx).GetComponent<Renderer>());
            DormFlames(inside, new Vector3(4.74f, 0.34f, 2.9f));
            foreach (string n2 in new[] { "Trim", "Board", "Mirror" })
            {
                Mesh body;
                if (!mesh.TryGetValue("Dorm" + n2 + DormBody, out body)) continue;
                var g = Child(inside, n2 + "Body", n2 == "Board" ? board.transform.localPosition : n2 == "Mirror" ? mirror.transform.localPosition : Vector3.zero).gameObject;
                g.AddComponent<MeshCollider>().sharedMesh = body;
            }
            room.pens = DormPens(inside, b);
            room.bodies = new MeshCollider[DormThings.Length];
            for (int i = 0; i < DormThings.Length; i++)
            {
                Mesh body;
                if (System.Array.IndexOf(DormSolids, DormThings[i]) < 0) continue;
                room.bodies[i] = Child(inside, DormThings[i] + "Body", Vector3.zero).gameObject.AddComponent<MeshCollider>();
                if (mesh.TryGetValue("Dorm" + DormThings[i] + 0 + DormBody, out body)) room.bodies[i].sharedMesh = body;
            }
            room.things = new MeshFilter[DormThings.Length];
            for (int i = 0; i < DormThings.Length; i++)
            {
                var go = DormPiece(inside, DormThings[i], get("Dorm" + DormThings[i] + 0), mats.room, mats.roomFx);
                room.things[i] = go.GetComponent<MeshFilter>();
                painted.Add(go.GetComponent<Renderer>());
            }
            room.painted = painted.ToArray();
            room.fronts = new[] { leaf.GetComponent<Renderer>(), plate.GetComponent<Renderer>(), crest.GetComponent<Renderer>() };
            inside.gameObject.SetActive(false);

            // ---- somewhere to sit (always there, so everyone sees you sitting)
            Transform seats = Child(t, "Seats", Vector3.zero);
            // (What you point at to sit goes all round the seat, back and arms too, a little outside its body: a body in the way can't be pointed through.)
            DormSeat(seats, "Settee0", new Vector3(0.12f, 0f, 2.49f), 90f, 0.46f, new Vector3(-0.58f, 0.02f, -0.58f), new Vector3(0.41f, 1.10f, 0.46f), 0.80f, b);
            DormSeat(seats, "Settee1", new Vector3(0.12f, 0f, 3.31f), 90f, 0.46f, new Vector3(-0.41f, 0.02f, -0.58f), new Vector3(0.58f, 1.10f, 0.46f), 0.80f, b);
            DormSeat(seats, "ArmChair", new Vector3(1.6f, 0f, 1.30f), 0f, 0.46f, new Vector3(-0.56f, 0.02f, -0.58f), new Vector3(0.56f, 1.10f, 0.46f), 0.80f, b);
            DormSeat(seats, "DeskChair", new Vector3(4.0f, 0.5f, 7.3f), 90f, 0.48f, new Vector3(-0.38f, 0.02f, -0.42f), new Vector3(0.38f, 1.25f, 0.30f), -0.85f, b);
            DormSeat(seats, "Window", new Vector3(0f, 0.5f, 8.62f), 180f, 0.5f, new Vector3(-0.60f, 0.02f, -0.30f), new Vector3(0.60f, 0.80f, 0.50f), 0.95f, b);
            return room;
        }

        /// <summary>Somewhere to sit in a dorm: low, high = the box you point at, in the seat's own frame; out = how far in front of it you stand up (behind it, if it's less than nothing).</summary>
        private static void DormSeat(Transform seats, string name, Vector3 at, float turn, float height, Vector3 low, Vector3 high, float outward, List<UdonSharpBehaviour> b)
        {
            var seat = HubSeat(seats, name, at, Quaternion.Euler(0f, turn, 0f), height, b, false);
            var box = seat.GetComponent<BoxCollider>();
            box.center = (low + high) * 0.5f;
            box.size = high - low;
            seat.transform.Find("StandHere").localPosition = new Vector3(0f, 0.08f, outward);
        }

        /// <summary>A dorm's fire: tongues of flame that lick and flicker, sparks off them, its crackle.</summary>
        private static void DormFlames(Transform inside, Vector3 at)
        {
            var flames = Fx(inside, "Flames", at + new Vector3(0f, 0.16f, 0f), "flame size .30 .52 grow .30 life .45 .85 speed .02 .12 up .62 rate 17 most 26 ball .15 waver .10 solid .95 round", new Color(1f, 0.86f, 0.46f), new Color(1f, 0.55f, 0.18f));
            var shape = flames.shape;
            shape.scale = new Vector3(0.7f, 0.4f, 1.7f);         // (as wide as the logs are long)
            var sparks = Fx(inside, "Sparks", at + new Vector3(0f, 0.25f, 0f), "ember size .025 .055 life .7 1.5 speed .05 .3 up .75 rate 5 most 12 ball .16 waver .35 solid .8", new Color(1f, 0.75f, 0.35f), new Color(1f, 0.45f, 0.15f));
            foreach (var p in new[] { flames, sparks }) { var main = p.main; main.playOnAwake = true; main.prewarm = true; }
            AmbientPoint(inside, at + new Vector3(0f, 0.2f, 0f), "Amb_Fire", 0.45f, 1.2f, 7f);
        }

        /// <summary>The three pens in the cups of the tray under a dorm's board (Tools/blender/props_dorm_board.py says where), and the tray, which wipes what they've drawn and calls them back.</summary>
        private static StarPen[] DormPens(Transform inside, List<UdonSharpBehaviour> b)
        {
            Color[] inks = { new Color(1f, 0.95f, 0.85f), new Color(0.35f, 0.75f, 1f), new Color(1f, 0.42f, 0.55f) };
            var pens = new StarPen[inks.Length];
            for (int k = 0; k < inks.Length; k++)
            {
                pens[k] = MakeStarPen(inside, new Vector3(-0.45f + 0.32f * (k - 1), 0.54f, 0.16f), inks[k], b);
                pens[k].transform.localScale = Vector3.one * 0.62f;
                pens[k].line.widthMultiplier = 1f;
            }
            var tray = ClickBox(inside, "PenTray", new Vector3(-0.45f, 0.44f, 0.20f), Quaternion.identity, new Vector3(1.2f, 0.16f, 0.26f));
            HubScript<PenStand>(tray, b, "Wipe the drawings and fetch the pens").pens = pens;
            return pens;
        }

        /// <summary>What goes with you from room to room: the stylist's board, the mirror's glass, a lamp for your avatar, whatever's drifting about.</summary>
        private static void DormKit(Transform holder, DormKeeper keeper, List<UdonSharpBehaviour> b)
        {
            Transform kit = Child(holder, "Kit", Vector3.zero);
            keeper.kit = kit;
            HubMirror(kit, "DormGlass", new Vector3(2.3f, 1.4f, 0.12f), Quaternion.Euler(0f, 180f, 0f), 2.12f, 2.36f, new Vector3(1.42f, 0.15f, -0.22f), b, 12f);
            var lamp = Child(kit, "Lamp", new Vector3(0.6f, 3.3f, 3.4f)).gameObject.AddComponent<Light>();
            lamp.type = LightType.Point;
            lamp.range = 9f;
            lamp.intensity = 0.9f;
            lamp.shadows = LightShadows.None;
            keeper.lamp = lamp;

            // ---- magic
            var box = new Vector3(9.4f, 0.3f, 8f);
            Vector3 low = new Vector3(0f, 0.8f, 4.4f), high = new Vector3(0f, 4.4f, 4.4f), mid = new Vector3(0f, 2.3f, 4.4f);
            System.Func<string, StreetFxSpec, Vector3, GameObject> air = (name, s, at) => { s.name = name; var g = StreetFx(kit, s, at).gameObject; g.SetActive(false); return g; };
            keeper.magic = new[]
            {
                air("Motes", new StreetFxSpec { mat = ArtFxGlow(), box = new Vector3(9.4f, 3f, 8f), rate = 9f, life0 = 4f, life1 = 8f, size = new Vector2(0.04f, 0.09f), vel = new Vector3(0f, 0.08f, 0f), jitter = new Vector3(0.1f, 0.06f, 0.1f), noise = 0.25f, c0 = new Color(1f, 0.85f, 0.5f), c1 = new Color(1f, 0.95f, 0.8f) }, mid),
                air("Petals", new StreetFxSpec { mat = StreetFxMat("StreetFxPetal", StreetFxDir + "/Petal.png", false), box = box, rate = 5f, life0 = 6f, life1 = 8f, size = new Vector2(0.09f, 0.17f), vel = new Vector3(0.08f, -0.55f, 0f), jitter = new Vector3(0.2f, 0.08f, 0.2f), noise = 0.35f, spin = 90f, c0 = new Color(1f, 0.7f, 0.85f), c1 = new Color(1f, 0.92f, 0.96f) }, high),
                air("Snow", new StreetFxSpec { mat = ArtFxDot(), box = box, rate = 18f, life0 = 5f, life1 = 7f, size = new Vector2(0.04f, 0.08f), vel = new Vector3(0.05f, -0.65f, 0f), jitter = new Vector3(0.15f, 0.12f, 0.15f), noise = 0.25f, c0 = Color.white, c1 = new Color(0.8f, 0.92f, 1f) }, high),
                air("Bubbles", new StreetFxSpec { mat = StreetFxMat("StreetFxBubble", StreetFxDir + "/Bubble.png", false), box = box, rate = 5f, life0 = 5f, life1 = 8f, size = new Vector2(0.1f, 0.28f), vel = new Vector3(0f, 0.42f, 0f), jitter = new Vector3(0.12f, 0.12f, 0.12f), noise = 0.3f, alpha = 0.85f, c0 = new Color(0.8f, 0.95f, 1f), c1 = new Color(1f, 0.9f, 1f) }, low),
                air("Embers", new StreetFxSpec { mat = ArtFxGlow(), box = box, rate = 9f, life0 = 2.5f, life1 = 5f, size = new Vector2(0.03f, 0.08f), vel = new Vector3(0f, 0.6f, 0f), jitter = new Vector3(0.18f, 0.2f, 0.18f), noise = 0.5f, c0 = new Color(1f, 0.5f, 0.12f), c1 = new Color(1f, 0.8f, 0.35f) }, low),
                air("Fireflies", new StreetFxSpec { mat = ArtFxGlow(), box = new Vector3(9f, 2.6f, 7.6f), rate = 3.5f, life0 = 4f, life1 = 7f, size = new Vector2(0.07f, 0.13f), jitter = new Vector3(0.22f, 0.12f, 0.22f), noise = 0.6f, c0 = new Color(0.85f, 1f, 0.45f), c1 = new Color(1f, 0.9f, 0.4f) }, mid),
                air("Stars", new StreetFxSpec { mat = ArtFxSpark(), box = box, rate = 6f, life0 = 4f, life1 = 6f, size = new Vector2(0.09f, 0.2f), vel = new Vector3(0.05f, -0.7f, 0f), jitter = new Vector3(0.12f, 0.12f, 0.12f), noise = 0.2f, spin = 120f, c0 = new Color(1f, 0.95f, 0.7f), c1 = new Color(0.75f, 0.85f, 1f) }, high),
            };

            // ---- the stylist's board, on the easel by the door
            var rt = HubBoard(kit, "StylistBoard", new Vector3(-0.45f, 1.6f, 0.13f), Quaternion.Euler(0f, 180f, 0f), new Vector2(1.86f, 1.62f), new Color(0.16f, 0.1f, 0.09f, 0.97f));
            keeper.board = rt.gameObject;
            keeper.click = HubSpeaker(rt.gameObject, HubSound("Switch"), 0.4f, 6f);
            UdonBehaviour target = UdonSharpEditorUtility.GetBackingUdonBehaviour(keeper);
            Color gold = new Color(1f, 0.82f, 0.45f), wood = new Color(0.36f, 0.2f, 0.12f), pale = new Color(0.95f, 0.9f, 0.8f);
            keeper.heading = HubWords(rt, "Heading", new Vector2(0f, 742f), new Vector2(1780f, 90f), "Your room", 66, TextAnchor.MiddleCenter, gold);
            keeper.news = HubWords(rt, "News", new Vector2(0f, 672f), new Vector2(1780f, 60f), "", 34, TextAnchor.MiddleCenter, pale);

            var rows = Rect(rt, "Stylist", Vector2.zero, new Vector2(1860f, 1500f));
            keeper.stylist = rows.gameObject;
            for (int k = 0; k < 8; k++)
            {
                var button = Button(rows, "Theme" + k, new Vector2(-783f + 223.7f * k, 585f), new Vector2(212f, 76f), DormStyles[k], new Color(0.4f, 0.22f, 0.36f), target, "Theme" + k);
                button.GetComponentInChildren<Text>().fontSize = 34;
            }
            keeper.values = new Text[DormKeeper.CHOICES];
            for (int i = 0; i < DormKeeper.CHOICES; i++)
            {
                float x = i < 10 ? -462f : 462f, y = 490f - (i % 10) * 92f;
                HubWords(rows, "What" + i, new Vector2(x - 335f, y), new Vector2(230f, 80f), DormChoiceNames[i], 38, TextAnchor.MiddleLeft, gold);
                Button(rows, "Less" + i, new Vector2(x - 165f, y), new Vector2(84f, 78f), "<", wood, target, "Less" + i).GetComponentInChildren<Text>().fontSize = 48;
                keeper.values[i] = HubWords(rows, "Value" + i, new Vector2(x + 128f, y), new Vector2(480f, 80f), "", 38, TextAnchor.MiddleCenter, pale);
                Button(rows, "More" + i, new Vector2(x + 412f, y), new Vector2(84f, 78f), ">", wood, target, "More" + i).GetComponentInChildren<Text>().fontSize = 48;
            }
            var surprise = Button(rows, "Surprise", new Vector2(462f, 490f - 9f * 92f), new Vector2(620f, 78f), "Surprise me", new Color(0.3f, 0.3f, 0.55f), target, nameof(DormKeeper.Surprise));
            surprise.GetComponentInChildren<Text>().fontSize = 40;

            System.Func<string, Vector2, Vector2, string, Color, string, GameObject> press = (name, at, size, text, c, ev) =>
            {
                var g = Button(rt, name, at, size, text, c, target, ev);
                g.GetComponentInChildren<Text>().fontSize = 40;
                return g;
            };
            keeper.takeButton = press("Take", new Vector2(0f, 120f), new Vector2(900f, 190f), "Make this room mine", new Color(0.25f, 0.45f, 0.2f), nameof(DormKeeper.TakeThis));
            keeper.takeButton.GetComponentInChildren<Text>().fontSize = 62;
            keeper.lockButton = press("Lock", new Vector2(-690f, -520f), new Vector2(430f, 96f), "Lock the door", new Color(0.55f, 0.38f, 0.12f), nameof(DormKeeper.LockRoom));
            keeper.lockLabel = keeper.lockButton.GetComponentInChildren<Text>();
            keeper.outButton = press("Out", new Vector2(-230f, -520f), new Vector2(430f, 96f), "Show everyone out", wood, nameof(DormKeeper.EveryoneOut));
            keeper.leaveButton = press("Leave", new Vector2(230f, -520f), new Vector2(430f, 96f), "Give up the room", new Color(0.5f, 0.18f, 0.16f), nameof(DormKeeper.LeaveRoom));
            keeper.stepOutButton = press("StepOut", new Vector2(690f, -520f), new Vector2(430f, 96f), "Step outside", wood, nameof(DormKeeper.StepOut));
            keeper.letInButton = press("LetIn", new Vector2(0f, -650f), new Vector2(1100f, 110f), "Let them in", new Color(0.25f, 0.45f, 0.2f), nameof(DormKeeper.LetIn));
            keeper.letInLabel = keeper.letInButton.GetComponentInChildren<Text>();
            keeper.letInButton.SetActive(false);
        }
    }
}
