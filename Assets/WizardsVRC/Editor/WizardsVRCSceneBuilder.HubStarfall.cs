using System.Collections.Generic;
using System.Linq;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDK3.Components;
using VRC.Udon;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// World 1's hub: Starfall Castle, a ring of a castle round the great tree. The place itself is modelled in Blender and
    /// laid out by Tools/blender/lay_starfall.py (its rooms, gardens, treetop walks and the dorms on the sea wall); this puts
    /// it in the scene and hangs the game on it: the way in, the tunnels to the streets, seven classrooms with their
    /// professors, the shops, the quests' people and things, the duelling circle, and everything a castle full of friends
    /// wants to play with. The other worlds' hubs have builders of their own.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Exact spots for a hub built from its paper (the map only has the cell): people by key, points by key and number.</summary>
        private sealed class HubSpots
        {
            public readonly Dictionary<string, HubMark> people = new Dictionary<string, HubMark>();
            public readonly Dictionary<string, List<HubMark>> points = new Dictionary<string, List<HubMark>>();
            public HubMark ring;
        }

        /// <summary>The hub from its paper. False = the zone names none we know.</summary>
        private static bool BuildPaperHub(Transform hubRoot, HubLayout hub, Interior interior, WorldDataStore.Data data)
        {
            string name = hub.zone.hubPaper;
            if (string.IsNullOrEmpty(name)) return false;
            var paper = ReadHubPaper(name);
            if (paper == null) return false;
            if (name == "Starfall") { StarfallHub(hubRoot, hub, interior, data, paper); return true; }
            Debug.LogError("[WizardsVRC] No builder for a hub called '" + name + "' (the zone's Hub Paper).");
            return false;
        }

        /// <summary>Bearing (degrees clockwise from north), distance and height as a place.</summary>
        private static Vector3 Rim(float r, float bearing, float y) { float a = bearing * Mathf.Deg2Rad; return new Vector3(Mathf.Sin(a) * r, y, Mathf.Cos(a) * r); }

        private const float StarHall = 6f, StarGarden = 4.5f, StarCommons = 1.5f, StarGallery = 13.5f, StarCanopy = 17f, StarNest = 38f, StarSea = -6.2f;

        private static void StarfallHub(Transform hubRoot, HubLayout hub, Interior interior, WorldDataStore.Data data, HubPaper paper)
        {
            var z = hub.zone;
            var g = hub.grid;
            _rng = new System.Random(11);
            Transform root = Child(hubRoot, "Zone_" + z.zoneKey, Vector3.zero);
            hub.root = root;
            var b = hub.behaviours;

            // ---- the place itself
            var layers = new Dictionary<string, int>();
            var stack = HubTiles(paper, DormPictures(), layers);
            var mats = HubMaterials(paper, stack);
            var made = MakeHubMeshes(paper, layers, DormModels(), (list, forms) => DormMeshes(paper, forms, list));
            RigMaterials(paper, ref mats);
            PlaceHubMeshes(root, made, mats, 88f);
            StarfallSea(root, z);
            StarfallBeam(root);

            // ---- arriving
            HubMark spawn = paper.Mark("spawn"), pad = paper.Mark("pad"), pedestal = paper.Mark("pedestal"), keep = paper.Mark("keep");
            hub.spawnPos = spawn.pos + new Vector3(0f, 0.15f, 0f);
            hub.spawnYaw = spawn.turn.y;
            hub.pedestalPos = pedestal != null ? pedestal.pos : spawn.pos + Vector3.right * 3f;
            hub.canvasPos = spawn.pos + spawn.Rot * new Vector3(-4f, 1.6f, 3f);
            hub.canvasRot = Quaternion.Euler(0f, hub.spawnYaw, 0f);
            foreach (var l in z.landmarks)
            {
                if (l == null || l.kind != LandmarkKind.ArenaPad || pad == null) continue;
                hub.padPos = pad.pos;
                // (Its face to the middle of the yard.)
                HubMark yard = paper.Marks("ring").OrderBy(r => (r.pos - pad.pos).sqrMagnitude).FirstOrDefault();
                if (yard != null) hub.padYaw = Mathf.Atan2(yard.pos.x - pad.pos.x, yard.pos.z - pad.pos.z) * Mathf.Rad2Deg;
                hub.padRequiredQuest = l.requiredQuest;
                hub.padLockedHint = l.lockedHint ?? "";
            }
            if (keep != null)
            {
                hub.keepOut = keep.Forward;
                hub.keepDoorPos = keep.pos + keep.Forward * 0.25f + new Vector3(0f, 2.5f, 0f);
                hub.keepFrontPos = keep.pos + keep.Forward * 2.6f + new Vector3(0f, 0.1f, 0f);
                hub.keepLabel = "Headmaster's Tower (click door)";
            }

            // ---- where the quests' people and things are
            var spots = new HubSpots { ring = paper.Mark("ring") };
            foreach (var m in paper.Marks("npc")) spots.people[m.Say("key")] = m;
            foreach (var m in paper.marks)
            {
                if (m.kind != "point" && m.kind != "explore") continue;
                List<HubMark> l;
                if (!spots.points.TryGetValue(m.Say("key"), out l)) spots.points[m.Say("key")] = l = new List<HubMark>();
                l.Add(m);
            }
            // The Starfall Crystal is touched from the fountain's edge, where the way in from the south meets it.
            spots.points["StarfallCrystal"] = new List<HubMark> { new HubMark { kind = "point", pos = Rim(5.7f, 180f, StarCommons), said = new Dictionary<string, string>() } };
            hub.spots = spots;
            foreach (var m in paper.Marks("orb")) hub.orbs.Add(new HubOrb { pos = m.pos, cell = CellAt(g, m.pos), mana = m.Say("mana") == "1" });

            StarfallGates(root, z, hub, data, paper);
            StarfallClasses(root, interior, paper);
            HubShops(root, paper);
            foreach (var l in z.landmarks)
                if (l != null && l.kind == LandmarkKind.DuelCircle && paper.Mark("duel") != null)
                {
                    var m = paper.Mark("duel");
                    DuelCircleAt(root, l, hub, m.pos, -new Vector3(m.pos.x, 0f, m.pos.z).normalized, DuelCircleRadius + 0.6f, PMat("Stone", new Color(0.62f, 0.56f, 0.64f), 2f),
                        PMat("Gold", new Color(1f, 0.78f, 0.2f), 1f, new Color(0.25f, 0.18f, 0f)));
                }

            // ---- everything to do
            var sounds = new List<AudioSource>();
            StarfallComforts(root, paper, b, sounds);
            HubToys(root, paper, b);
            StarfallRides(root, paper, b);
            var air = HubAir(root, paper);
            foreach (var m in paper.Marks("fire")) sounds.Add(HubFire(root, m.pos, m.Num("size", 1f)));
            foreach (var m in paper.Marks("hearth")) sounds.Add(HubFire(root, m.pos + new Vector3(0f, 0.35f, 0f), 0.9f));
            sounds.Add(AmbientPoint(root, Rim(0f, 0f, StarCommons + 1f), "Amb_Water", 0.5f, 5f, 26f));
            sounds.Add(AmbientPoint(root, new Vector3(0f, -4f, 0f), "Amb_Grotto", 0.45f, 8f, 26f));
            HubHeard(root, paper, sounds);
            for (int k = 0; k < 6; k++) sounds.Add(AmbientPoint(root, Rim(134f, 30f + 60f * k, StarHall), "Amb_Sea", 0.5f, 20f, 60f));
            HubNotices(root, paper, "Welcome to Starfall Castle",
                "Want a room of your own? The key desk by the steps gives you one in the dorms, all round the castle's rim: lock it and make it look however you like.\n\n" +
                "Down the grand stair is the great tree, the Commons and the Crystal Tap. The seven schools, the library, the shops, the theatre and the games room are round the promenade at its foot.\n\n" +
                "Up here on the gallery: the Common Room (straight across), the Den, the Sleepover, the Studio, the Sky Bar and four suites that shut.\n\n" +
                "New here? The glowing arrow shows the way to your next quest, and your spell book is on B.",
                "Built for WizardsVRC.\n\nMusic is credited on the player's screen as each track starts.\n\nEvery stone, book and teapot was modelled for this castle.\n\nThank you for coming!",
                mats, b, air, sounds);
            int seats = HubSeats(root, paper, StarfallSeats, 1, b);
            BuildDorms(root, paper, made, mats, layers, b);
            PlaceHubFolk(root, b);                                  // (what lets a prop turn its head to whoever comes by)
            PokeOut(root);

            LayFooting(root, paper);

            // ---- the edges
            Transform bounds = Child(root, "Bounds", Vector3.zero);
            for (int k = 0; k < 32; k++)
            {
                float a = k * 11.25f;
                var wall = Child(bounds, "Edge", Rim(172f, a, 40f)).gameObject.AddComponent<BoxCollider>();
                wall.transform.localRotation = Quaternion.Euler(0f, a, 0f);
                wall.size = new Vector3(35f, 160f, 1f);
            }
            float span = 4f * g.cell + 80f, W = g.width * g.cell;
            hub.cullBounds = new Bounds(new Vector3(0f, 45f, 0f), new Vector3(W + span, 210f, W + span));
            SetupHubOcclusion(root, new Bounds(root.TransformPoint(hub.cullBounds.center), hub.cullBounds.size));
            Debug.Log("[WizardsVRC] Starfall Castle: " + paper.pieces.Count + " models, " + paper.lamps.Count + " lamps, " + seats + " places to sit, " + paper.Marks("dorm").Count + " private rooms.");
        }

        /// <summary>How many of each place's seats can be sat in (HubSeats spreads them out).</summary>
        private static readonly Dictionary<string, int> StarfallSeats = new Dictionary<string, int>
        {
            { "Theatre", 72 }, { "Commons", 56 }, { "Grotto", 24 }, { "Canopy", 18 }, { "Cafe", 26 }, { "Inn", 22 }, { "SkyBar", 22 }, { "Den", 16 }, { "Studio", 12 }, { "Games", 20 }, { "Music", 10 },
            { "Library", 10 }, { "Mirrors", 8 }, { "Welcome", 10 }, { "Observatory", 8 }, { "Sleepover", 12 }, { "Suite", 5 }, { "Market", 6 }, { "Class", 5 }, { "Garden", 4 }, { "Roof", 2 }, { "Dorm", 1 },
            { "Kettle", 26 }, { "Walk", 8 }, { "Promenade", 8 }, { "Island", 8 }, { "Nest", 3 }, { "Arrival", 2 }, { "Gate", 2 }, { "Landing", 2 },
        };

        private static Vector2Int CellAt(ZoneGrid g, Vector3 p) { return new Vector2Int(Mathf.Clamp(Mathf.FloorToInt(p.x / g.cell + g.width * 0.5f), 0, g.width - 1), Mathf.Clamp(Mathf.FloorToInt(g.height * 0.5f - p.z / g.cell), 0, g.height - 1)); }

        /// <summary>The Starfall Crystal's light, which holds up the ward: down onto its fountain, and up through the great tree to the crown of the dome.</summary>
        private static void StarfallBeam(Transform root)
        {
            var glow = ShaftMat("CrystalBeamGlow", new Color(0.45f, 0.7f, 1f, 0.45f));
            var core = ShaftMat("CrystalBeamCore", new Color(0.8f, 0.92f, 1f, 0.9f));
            Vector3 crystal = new Vector3(0f, 10.7f, 0f);
            LightShaft(root, "CrystalSkyBeam", crystal + Vector3.up * 3.8f, crystal + Vector3.up * 440f, 3.6f, glow);
            LightShaft(root, "CrystalSkyBeamCore", crystal + Vector3.up * 3.8f, crystal + Vector3.up * 340f, 1.2f, core);
            LightShaft(root, "CrystalDownGlow", crystal - Vector3.up * 3.8f, new Vector3(0f, 3.2f, 0f), 2.6f, glow);
        }

        // ------------------------------------------------------------------ the sea and the way out

        /// <summary>The sea round the castle (a ring: there are caves under it), surf at the foot of its cliffs, isles and sails further off, and what fishes you out.</summary>
        private static void StarfallSea(Transform root, ZoneDefinition z)
        {
            var sea = Shape(root, "Sea", SeaRingMesh(132f, 430f, 96, 16), new Vector3(0f, StarSea, 0f), Vector3.one, StarfallSeaMat(), false, Quaternion.identity);
            sea.isStatic = false;
            var surfMat = PsxSurfMat();
            if (surfMat != null) Shape(root, "Surf", SurfRingMesh(148f, 172f, 96), new Vector3(0f, StarSea + 0.5f, 0f), Vector3.one, surfMat, false, Quaternion.identity).isStatic = false;
            Material cliff = PsxTexMat(z.zoneKey + "_Cliff", new Color(0.78f, 0.6f, 0.53f), TileTexture(TerrainTexDir + "/MountainRock.png"), 6f);
            Material leaves = PsxTexMat(z.zoneKey + "_Tree", z.treeColor, TileTexture(StreetTexDir + "/Leaves.png"), 2.2f);
            Material trunk = PsxTexMat(z.zoneKey + "_Trunk", new Color(0.3f, 0.2f, 0.13f), TileTexture(StreetTexDir + "/Bark.png"), 1.4f);
            HubBackdrop(root, 176f, StarSea, cliff, leaves, trunk, z.accentColor);

            var catcher = Child(root, "SeaCatch", Vector3.zero).gameObject;
            var c = UdonSharpEditor.UdonSharpUndo.AddComponent<SeaCatch>(catcher);
            c.level = StarSea - 1.6f;
            c.beyond = 132f;
            c.within = 200f;
            c.splash = HubSpeaker(catcher, HubSound("Splash"), 0.7f, 60f);
            c.splash.spatialBlend = 0f;
            var shores = new List<Transform>();
            Transform s = Child(root, "Shores", Vector3.zero);
            for (int k = 0; k < 24; k++)
            {
                Transform t = Child(s, "Shore" + k, Rim(125f, k * 15f + 7.5f, StarHall + 0.1f));
                t.localRotation = Quaternion.Euler(0f, k * 15f + 187.5f, 0f);
                shores.Add(t);
            }
            c.shores = shores.ToArray();
            ExtraBehaviours.Add(c);
        }

        /// <summary>The sea swell, thinning out into the sea painted on the sky (seen from up in the balloon it would end at an edge otherwise).</summary>
        private static Material StarfallSeaMat()
        {
            var m = WaterAsset("PSX_Hub_Starfall_Sea", false, w =>
            {
                w.SetColor("_DeepColor", new Color(0.03f, 0.16f, 0.5f));
                w.SetColor("_ShallowColor", new Color(0.15f, 0.5f, 0.92f));
                w.SetFloat("_TileSize", 11f);
                w.SetFloat("_WaveHeight", 0.9f);
                w.SetFloat("_WaveLength", 34f);
                w.SetFloat("_WaveSpeed", 0.9f);
                w.SetFloat("_Shimmer", 0.3f);
                w.SetFloat("_CrestFoam", 0.22f);
                w.SetFloat("_Alpha", 0.92f);
            });
            m.SetFloat("_FadeStart", 170f);
            m.SetFloat("_FadeEnd", 385f);
            m.SetFloat("_Clear", 0.7f);
            return m;
        }

        /// <summary>A flat ring of water, fine near the shore and coarse far out, for the swell to move.</summary>
        private static Mesh SeaRingMesh(float r0, float r1, int segs, int rings)
        {
            string path = MeshesDir + "/PSX_SeaRing_" + Mathf.RoundToInt(r0) + "_" + Mathf.RoundToInt(r1) + ".asset";
            var m = UnityEditor.AssetDatabase.LoadAssetAtPath<Mesh>(path);
            if (m != null) return m;
            var v = new List<Vector3>();
            var t = new List<int>();
            for (int k = 0; k <= rings; k++)
            {
                float u = k / (float)rings, r = Mathf.Lerp(r0, r1, u * u * 0.6f + u * 0.4f);
                for (int i = 0; i < segs; i++) v.Add(Rim(r, (i + (k % 2) * 0.5f) * 360f / segs, 0f));
            }
            for (int k = 0; k < rings; k++)
                for (int i = 0; i < segs; i++)
                {
                    int j = (i + 1) % segs, a = k * segs + i, b = k * segs + j, c = (k + 1) * segs + i, d = (k + 1) * segs + j;
                    if (k % 2 == 0) t.AddRange(new[] { a, c, b, b, c, d });
                    else t.AddRange(new[] { a, c, d, a, d, b });
                }
            m = new Mesh { name = System.IO.Path.GetFileNameWithoutExtension(path) };
            m.SetVertices(v);
            m.SetTriangles(t, 0);
            m.RecalculateNormals();
            m.RecalculateBounds();
            System.IO.Directory.CreateDirectory(MeshesDir);
            UnityEditor.AssetDatabase.CreateAsset(m, path);
            return m;
        }

        /// <summary>The six tunnels to the streets, each in its headland.</summary>
        private static void StarfallGates(Transform root, ZoneDefinition z, HubLayout hub, WorldDataStore.Data data, HubPaper paper)
        {
            Material gold = PMat("Gold", new Color(1f, 0.78f, 0.2f), 1f, new Color(0.25f, 0.18f, 0f));
            foreach (var l in z.landmarks)
            {
                if (l == null || l.kind != LandmarkKind.StreetGate) continue;
                var m = paper.Mark("gate", "key", l.targetZone);
                if (m == null) { Debug.LogWarning("[WizardsVRC World] The castle has no tunnel for " + l.targetZone + "."); continue; }
                HubGate gate = HubGateway(root, z, l, m.pos, m.Forward, hub, data, gold);
                if (gate != null) gate.tunnel.mountainCentre = root.TransformPoint(m.pos + m.Forward * 22f + m.Right * 5f);
            }
        }

        // ------------------------------------------------------------------ lessons and shops

        /// <summary>
        /// The seven classrooms are rooms of the castle, furnished in Blender; here each gets its professor at the front. The
        /// quests film them from the middle of the room, so each room's frame is its professor's place, its back wall behind.
        /// </summary>
        private static void StarfallClasses(Transform root, Interior interior, HubPaper paper)
        {
            foreach (var m in paper.Marks("professor"))
            {
                int s = Mathf.Clamp((int)m.Num("school"), 0, 6);
                Transform room = Child(root, "Classroom_" + SchoolLabels[s], m.pos);
                room.localRotation = Quaternion.LookRotation(-m.Forward);
                float top, face;
                interior.classrooms[s] = room;
                interior.professors[s] = NpcModel(room, "Professor" + SchoolLabels[s], Vector3.zero, 0f, ProfessorLook(s), ProfessorNames[s], "(click to talk or learn spells)", out top, out face);
            }
        }

        // ------------------------------------------------------------------ what a hangout needs

        private static void StarfallComforts(Transform root, HubPaper paper, List<UdonSharpBehaviour> b, List<AudioSource> sounds)
        {
            HubMirrors(root, paper, b);

            // ---- the theatre, and the stage in the commons
            HubMark film = paper.Mark("video", "name", "Theatre"), stage = paper.Mark("video", "name", "Commons");
            HubMark filmPanel = null, stagePanel = null;
            foreach (var m in paper.Marks("videopanel")) if (m.group == "Theatre") filmPanel = m; else stagePanel = m;
            if (film != null && filmPanel != null)
                HubScreen(root, film, filmPanel, false, "The Lantern Theatre", "Paste a YouTube link and press Play: it plays for everyone in the theatre. Mute and volume are just for you.", "",
                    Rim(103f, 45f, StarHall), Quaternion.Euler(0f, 45f, 0f), 16f, new Vector2(15f, 13.4f), 9f, b);
            if (stage != null && stagePanel != null)
                HubScreen(root, stage, stagePanel, true, "The Commons Stage", "Paste a YouTube link and press Play: it plays on the stage for everyone round the great tree. Mute and volume are just for you.", TavernDefaultSong,
                    new Vector3(0f, StarCommons, 0f), Quaternion.identity, 33f, Vector2.zero, 12f, b);

            // ---- light switches and rooms to shut
            foreach (var m in paper.Marks("lampswitch"))
            {
                string room = m.Say("group");
                HubSwitch(root, m, root.Find("HubMeshes/" + room) != null ? room : "Suite" + room, b);
            }
            var locks = new List<RoomLock>();
            foreach (var m in paper.Marks("lock")) locks.Add(StarfallLock(root, paper, m, b));
            HubSuites = locks.ToArray();

            HubMugs(root, paper, b);

            // ---- signs
            foreach (var m in paper.Marks("sign"))
            {
                bool door = m.group.StartsWith("Suite"), bare = m.Num("bare") > 0f;        // (bare: it's painted on a board that's already there)
                Text t = HubSign(root, m.pos, door ? Quaternion.LookRotation(-m.Forward) : m.Rot, m.Say("text"), m.Num("size", door ? 0.3f : 0.42f), !bare);
                Font pixel = bare ? PixelFont() : null;
                if (pixel != null) t.font = pixel;
            }
        }

        /// <summary>The rooms in the castle that shut: a lock on either side of the way in, and the curtain of starlight.</summary>
        private static RoomLock StarfallLock(Transform root, HubPaper paper, HubMark m, List<UdonSharpBehaviour> b)
        {
            string name = m.Say("group");
            bool suite = m.group.StartsWith("Suite");
            // The mark's in the middle of the doorway and looks out of the room.
            Vector3 foot = suite ? m.pos - new Vector3(0f, 1.3f, 0f) : m.pos, outward = m.Forward, right = m.Right;     // (+Z of the mark is the way out)
            Vector3 sill = foot - outward * (suite ? 0.3f : 0f);
            Transform t = Child(root, "Lock_" + name, sill);
            t.localRotation = m.Rot;
            var curtain = Child(t, "Curtain", Vector3.zero).gameObject;
            Model(curtain.transform, "Starfall/StarWard", Vector3.zero, Quaternion.identity, new Vector3(suite ? 0.93f : 1.14f, suite ? 1.02f : 1.2f, 1f), "Fabric", new Color(0.2f, 0.18f, 0.55f), "Glow", new Tint(new Color(1f, 0.9f, 0.55f), 1f));
            foreach (var tr in curtain.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
            var solid = curtain.AddComponent<BoxCollider>();
            solid.center = new Vector3(0f, 1.9f, 0f);
            solid.size = new Vector3(suite ? 2f : 2.4f, 3.8f, 0.24f);
            // A gilt moon beside the door, on the inside, across from the light switch.
            HubMark lights = paper.Mark("lampswitch", "group", name);
            float side = lights != null && Vector3.Dot(lights.pos - foot, right) > 0f ? -1f : 1f;
            var script = Child(t, "Lock", new Vector3(side * (suite ? 1.35f : 1.6f), 1.3f, suite ? -0.36f : -0.85f)).gameObject;
            var lk = HubScript<RoomLock>(HubWork(root, "Lock_" + name), b);
            HubClick(script, lk, nameof(RoomLock.Use), "Shut or open " + name, b);
            var box = script.AddComponent<BoxCollider>();
            box.size = new Vector3(0.45f, 0.45f, 0.3f);
            box.isTrigger = true;
            FxAt(script.transform, "Moon", "Mote", Vector3.zero, Vector3.one * 0.26f, PMat("LockMoon", new Color(1f, 0.85f, 0.45f), 1f, new Color(0.8f, 0.6f, 0.2f)), Quaternion.identity);
            lk.label = WorldText(script.transform, "LockLabel", new Vector3(0f, 0.3f, 0f), Quaternion.identity, new Vector2(700, 90), 0.0016f, "Shut the room", 56);
            lk.curtain = curtain;
            lk.roomName = name;
            // The room: a suite is half a bay, the Den and the Sleepover a whole one.
            float bearing = Mathf.Atan2(foot.x, foot.z) * Mathf.Rad2Deg;
            float bay = Mathf.Round(bearing / 15f) * 15f;
            Quaternion lies = Quaternion.Euler(0f, bay, 0f);
            Vector3 local = Quaternion.Inverse(lies) * foot;
            Transform mid = Child(t, "Middle", Vector3.zero);
            mid.position = root.TransformPoint(lies * new Vector3(suite ? Mathf.Sign(local.x) * 7.4f : 0f, 0f, suite ? 105.4f : 103.2f) + new Vector3(0f, StarGallery + 3.4f, 0f));
            mid.rotation = root.rotation * lies;
            lk.middle = mid;
            lk.half = new Vector3(suite ? 7.2f : 15f, 4.4f, suite ? 10.6f : 12.6f);
            lk.outside = Child(t, "Outside", new Vector3(0f, 0.1f, suite ? 1.9f : 2f));
            lk.inside = Child(t, "Inside", new Vector3(0f, 0.1f, -2f));
            lk.inside.localRotation = Quaternion.Euler(0f, 180f, 0f);
            lk.chime = HubSpeaker(script, HubSound("Curtain"), 0.6f, 12f);
            // The curtain itself: step out through it, or knock.
            HubClick(curtain, lk, nameof(RoomLock.StepThrough), "Step through (from outside: knock)", b);
            curtain.SetActive(false);
            return lk;
        }

        private static RoomLock[] HubSuites;

        // ------------------------------------------------------------------ rides

        private static void StarfallRides(Transform root, HubPaper paper, List<UdonSharpBehaviour> b)
        {
            Tint bulbs = new Tint(new Color(1f, 0.85f, 0.45f), 0.9f);
            // ---- the lifts up the great tree: the 'way' marks of each, in order
            var ways = new Dictionary<string, List<HubMark>>();
            foreach (var m in paper.Marks("way"))
            {
                List<HubMark> l;
                if (!ways.TryGetValue(m.Say("name"), out l)) ways[m.Say("name")] = l = new List<HubMark>();
                l.Add(m);
            }
            foreach (var kv in ways)
            {
                kv.Value.Sort((x, y) => x.Num("n").CompareTo(y.Num("n")));
                bool balloon = kv.Key == "Balloon";
                Transform t = Child(root, "Ride_" + kv.Key, Vector3.zero);
                var way = new List<Transform>();
                foreach (var m in kv.Value) way.Add(Child(t, "Way" + way.Count, m.pos));
                Transform car = Child(t, "Car", kv.Value[0].pos);
                var ride = HubScript<HubRide>(HubWork(root, t.name), b);
                ride.car = car;
                ride.way = way.ToArray();
                ride.seconds = kv.Value[0].Num("seconds", 14f);
                var places = new List<RidePlace>();
                if (balloon)
                {
                    Color paint = kv.Value[0].Hue("paint", new Color(0.88f, 0.38f, 0.56f));
                    Loose(Model(car, "Starfall/Balloon", Vector3.zero, Quaternion.identity, Vector3.one, "Paint", paint, "Fabric", Color.Lerp(paint, Color.white, 0.4f), "Glow", new Tint(new Color(1f, 0.6f, 0.25f), 1f)), "Balloon");
                    ride.hang = 24f;
                    ride.waits = 5f;
                    for (int k = 0; k < 4; k++)
                        places.Add(HubPlace(car, "Stand" + k, Quaternion.Euler(0f, k * 90f + 45f, 0f) * new Vector3(0f, 0.08f, 0.45f), k * 90f + 45f, false, new Vector3(0.62f, 2.2f, 0.62f), new Vector3(0f, 0.1f, 2.4f), "Get in the balloon", ride, b));
                }
                else
                {
                    Loose(Model(car, "Starfall/LiftBubble", Vector3.zero, Quaternion.identity, Vector3.one, "Glow", bulbs, "Paint", new Color(0.42f, 0.72f, 0.3f)), "Lift");
                    for (int k = 0; k < 2; k++)
                        places.Add(HubPlace(car, "Stand" + k, new Vector3(k == 0 ? -0.35f : 0.35f, 0.03f, 0f), 180f, false, new Vector3(0.66f, 2.2f, 1.2f), new Vector3(0f, 0.05f, 1.7f), "Ride to " + kv.Value[0].Say("to", "the top"), ride, b));
                    // A bell at each end to call it.
                    foreach (bool top in new[] { false, true })
                    {
                        HubMark end = kv.Value[top ? kv.Value.Count - 1 : 0];
                        Vector3 at = end.pos + Quaternion.Euler(0f, end.turn.y, 0f) * new Vector3(1.55f, 0f, 0.2f);
                        Transform post = Child(t, top ? "BellTop" : "BellFoot", at);
                        Model(post, "Room/PostLantern", Vector3.zero, 0f, 0.62f, "Glow", bulbs);
                        var click = ClickBox(post, "Call", new Vector3(0f, 1.2f, 0f), Quaternion.identity, new Vector3(0.5f, 1.1f, 0.5f));
                        HubClick(click, ride, top ? nameof(HubRide.CallUp) : nameof(HubRide.CallDown), "Call the lift", b);
                    }
                }
                foreach (var tr in car.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
                ride.places = places.ToArray();
                ride.sound = HubSpeaker(car.gameObject, HubSound(balloon ? "Burner" : "LiftBubble"), 0.5f, balloon ? 30f : 16f);
            }

            // ---- the carousel
            foreach (var m in paper.Marks("carousel"))
            {
                Transform t = Child(root, "Carousel", m.pos);
                t.localRotation = m.Rot;
                Transform top = Child(t, "Turns", Vector3.zero);
                Loose(Model(top, "Starfall/CarouselTop", Vector3.zero, Quaternion.identity, Vector3.one, "Paint", new Color(0.88f, 0.38f, 0.56f), "Glow", bulbs), "Top");
                var turner = HubScript<HubTurner>(t.gameObject, b);
                var bob = new List<Transform>();
                for (int k = 0; k < 8; k++)
                {
                    float a = k * 45f + 22.5f;
                    Transform beast = Child(top, "Beast" + k, Quaternion.Euler(0f, a, 0f) * new Vector3(0f, 0.95f, k % 2 == 0 ? 4.1f : 3.2f));
                    beast.localRotation = Quaternion.Euler(0f, a + 90f, 0f);
                    Loose(Model(beast, "Starfall/CarouselBeast" + k % 4, Vector3.zero, Quaternion.identity, Vector3.one, "Paint", Color.HSVToRGB(k / 8f, 0.6f, 0.95f)), "Beast");
                    HubPlace(beast, "Saddle", new Vector3(0f, 1.0f, 0.02f), 0f, true, new Vector3(0.7f, 1.0f, 1.5f), new Vector3(1.8f, -1.6f, 0f), "Ride", null, b);
                    bob.Add(beast);
                }
                turner.turns = top;
                turner.bob = bob.ToArray();
                turner.degreesPerSecond = 13f;
            }

            HubSwings(root, paper, b);

            // ---- swan boats, each drifting round its own stretch of the canal
            int n = 0;
            foreach (var m in paper.Marks("boat"))
            {
                float bearing = Mathf.Atan2(m.pos.x, m.pos.z) * Mathf.Rad2Deg, r = new Vector2(m.pos.x, m.pos.z).magnitude;
                float mid = Mathf.Floor(bearing / 45f) * 45f + 22.5f;       // (between two bridges)
                Transform t = Child(root, "Boat" + n, Rim(r * Mathf.Cos(7f * Mathf.Deg2Rad) - 0.1f, mid, m.pos.y));
                t.localRotation = Quaternion.Euler(0f, mid, 0f);
                Transform boat = Child(t, "Swan", Vector3.zero);
                Loose(Model(boat, "Starfall/SwanBoat", Vector3.zero, Quaternion.identity, Vector3.one, "Paint", m.Hue("paint", Color.white)), "Swan");
                var turner = HubScript<HubTurner>(t.gameObject, b);
                turner.drifts = boat;
                turner.oval = new Vector2(9.5f, 1.0f);
                turner.ovalSeconds = 96f;
                turner.phase = n * 0.27f;
                for (int k = 0; k < 2; k++)
                    HubPlace(boat, "Sit" + k, new Vector3(0f, 0.42f, k == 0 ? -0.75f : 0.25f), 0f, true, new Vector3(1.1f, 0.8f, 0.8f), new Vector3(0f, 0.9f, 0f), "Row out", null, b);
                n++;
            }
        }
    }
}
