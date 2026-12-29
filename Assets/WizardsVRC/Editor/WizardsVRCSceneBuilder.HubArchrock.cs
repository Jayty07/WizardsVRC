using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDK3.Components;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// World 2's hub: Archrock, a town built into the walls of a canyon whose river has gone, under a great arch of rock, with
    /// the steamer the river left behind for a saloon. It's modelled in Blender and laid out by Tools/blender/lay_archrock.py
    /// (its rooms, its streets on three storeys, the river's bed, the lookout, the picture house under the falls); this puts it
    /// in the scene and hangs the game on it: the tunnels to Dustwind's streets, the shops, the depot, the wanted board, High
    /// Noon, thirteen private rooms in the cliffs and four cabins that shut, lifts up the arch, a wagon under a balloon, a
    /// paddle wheel to ride, two screens, and the small games. HubTowns.cs does what every town needs; the castle has a builder
    /// of its own (HubStarfall.cs).
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const float RockBed = 0f, RockBank = 5f, RockLedge = 12.5f, RockRoost = 20f, RockRim = 34f, RockCrown = 55f;

        /// <summary>How many of each place's seats can be sat in (HubSeats spreads them out).</summary>
        private static readonly Dictionary<string, int> ArchrockSeats = new Dictionary<string, int>
        {
            { "Falls", 30 }, { "Saloon", 42 }, { "RoomLodge", 18 }, { "RoomGames", 14 }, { "RoomCards", 10 }, { "RoomBath", 20 }, { "RoomMusic", 14 }, { "RoomKitchen", 16 }, { "RoomBarn", 14 }, { "Room", 8 },
            { "TopDeck", 18 }, { "Foredeck", 4 }, { "Crown", 14 }, { "Arrive", 10 }, { "Arm", 2 }, { "Main", 7 }, { "High", 7 }, { "Roost", 7 }, { "Camp", 9 }, { "Bed", 6 }, { "Hang", 2 },
        };

        private static PaperTown ArchrockHub(HubLayout town, HubPaper paper, WorldDataStore.Data data)
        {
            var z = town.zone;
            Transform root = town.root;
            var b = town.behaviours;
            _rng = new System.Random(22);

            // ---- the place itself
            var layers = new Dictionary<string, int>();
            var stack = HubTiles(paper, DormPictures(), layers);
            var mats = HubMaterials(paper, stack);
            var made = MakeHubMeshes(paper, layers, DormModels(), (list, forms) => DormMeshes(paper, forms, list));
            RigMaterials(paper, ref mats);
            PlaceHubMeshes(root, made, mats, 84f);

            var about = new PaperTown
            {
                home = paper.Mark("home"),
                noonPost = paper.Mark("noonpost"),
                all = new Bounds(new Vector3(0f, 40f, -4f), new Vector3(190f, 120f, 300f)),
            };

            ArchrockGates(root, z, town, data);
            HubShops(root, paper);
            ArchrockLandmarks(root, z, town, paper, data);

            // ---- everything to do
            var sounds = new List<AudioSource>();
            HubMirrors(root, paper, b);
            ArchrockScreens(root, paper, b);
            foreach (var m in paper.Marks("lampswitch")) HubSwitch(root, m, m.Say("group"), b);
            var cabins = new List<RoomLock>();
            foreach (var m in paper.Marks("lock")) cabins.Add(ArchrockCabin(root, m, b));
            HubSuites = cabins.ToArray();
            HubMugs(root, paper, b);
            HubToys(root, paper, b);
            HubSwings(root, paper, b);
            ArchrockRides(root, paper, b);
            ArchrockGames(root, paper, b);
            foreach (var m in paper.Marks("sign"))
            {
                bool cabin = m.group.StartsWith("RoomCabin");
                HubSign(root, m.pos, m.Rot, m.Say("text"), m.Num("size", 0.5f), cabin || m.Num("board") > 0f);
            }

            var air = HubAir(root, paper);
            foreach (var m in paper.Marks("fire")) sounds.Add(HubFire(root, m.pos, m.Num("size", 1f)));
            foreach (var m in paper.Marks("hearth")) sounds.Add(HubFire(root, m.pos + new Vector3(0f, 0.35f, 0f), 0.8f));
            // (The river's gone; what's left of it can still be heard, down in its bed.)
            foreach (float at in new[] { -72f, -20f, 34f }) sounds.Add(AmbientPoint(root, new Vector3(0f, RockBed + 0.5f, at), "Amb_GhostRiver", 0.4f, 8f, 30f));
            sounds.Add(AmbientPoint(root, new Vector3(0f, RockCrown + 3f, 6f), "Amb_MesaStorm", 0.22f, 10f, 34f));
            HubHeard(root, paper, sounds);
            HubNotices(root, paper, "Welcome to Archrock",
                "Stairs either side of the ledge go down to the banks: the shops, the barber and the Marshal on the west; the barn, the Sidewinder's games, the Bone Room and the wardrobe on the east.\n\n" +
                "Walk round on this level for the high street: Juniper's Kitchen, the Echo, the Story Well, the Singing Cave, the Hot Spring and the depot.\n\n" +
                "One storey more and you're at the cliff rooms: take a free one, lock its door and make it look however you like.\n\n" +
                "The old steamer's the saloon. The picture house is under the falls. Lifts by the steamer go right up the arch.",
                "Built for WizardsVRC.\n\nMusic is credited on the player's screen as each track starts.\n\nEvery board, boot and cactus was modelled for this town.\n\nMind the river. It hasn't noticed it's gone.",
                mats, b, air, sounds);
            int seats = HubSeats(root, paper, ArchrockSeats, 3, b);
            BuildDorms(root, paper, made, mats, layers, b);
            ArchrockEdges(root);
            PokeOut(root);
            Debug.Log("[WizardsVRC] Archrock: " + paper.pieces.Count + " models, " + paper.lamps.Count + " lamps, " + seats + " places to sit, " + paper.Marks("dorm").Count + " private rooms in the cliffs.");
            return about;
        }

        // ------------------------------------------------------------------ the way out, and what stops you

        /// <summary>The tunnels to Dustwind's streets: where each opens in the canyon's walls, and which way it runs (Tools/blender/props_archrock.py has the same list: GATES).</summary>
        private static readonly Dictionary<string, Vector4> ArchrockMouths = new Dictionary<string, Vector4>
        {
            { "TumbleweedRow", new Vector4(-27f, RockBank, -76.5f, 270f) }, { "CoyoteGulch", new Vector4(-27f, RockBank, 50f, 270f) }, { "CopperbottomMine", new Vector4(-36f, RockLedge, 48.5f, 270f) },
            { "IronLineRailyard", new Vector4(30.2f, RockLedge, 44f, 0f) }, { "ThunderMesa", new Vector4(46f, RockRoost, 58f, 90f) }, { "LonesomeBend", new Vector4(27f, RockBank, -66f, 90f) },
        };

        private static void ArchrockGates(Transform root, ZoneDefinition z, HubLayout town, WorldDataStore.Data data)
        {
            Material gold = PMat("Gold", new Color(1f, 0.78f, 0.2f), 1f, new Color(0.25f, 0.18f, 0f));
            foreach (var l in z.landmarks)
            {
                if (l == null || l.kind != LandmarkKind.StreetGate) continue;
                Vector4 at;
                if (!ArchrockMouths.TryGetValue(l.targetZone, out at)) { Debug.LogWarning("[WizardsVRC World] Archrock has no tunnel for " + l.targetZone + "."); continue; }
                Vector3 mouth = new Vector3(at.x, at.y, at.z), outward = Quaternion.Euler(0f, at.w, 0f) * Vector3.forward;
                HubGate gate = HubGateway(root, z, l, mouth, outward, town, data, gold, true);
                if (gate != null) gate.tunnel.mountainCentre = root.TransformPoint(mouth + outward * 20f);
            }
        }

        /// <summary>Walls nobody sees along the desert's edge, and something to fetch back whoever gets past them.</summary>
        private static void ArchrockEdges(Transform root)
        {
            Transform bounds = Child(root, "Bounds", Vector3.zero);
            const int n = 40;
            var rim = new Vector3[n];
            for (int i = 0; i < n; i++)
            {
                // (The rim's own line, a little inside it: Tools/blender/props_archrock.py's OUTLINE.)
                float a = i * Mathf.PI * 2f / n, c = Mathf.Cos(a), s = Mathf.Sin(a);
                rim[i] = new Vector3(63f * Mathf.Sign(c) * Mathf.Sqrt(Mathf.Abs(c)), 0f, 4f + 124f * Mathf.Sign(s) * Mathf.Sqrt(Mathf.Abs(s)));
            }
            for (int i = 0; i < n; i++)
            {
                Vector3 p = rim[i], q = rim[(i + 1) % n], d = q - p;
                if (d.magnitude < 0.05f) continue;
                var wall = Child(bounds, "Edge", (p + q) * 0.5f + Vector3.up * (RockRim + 26f)).gameObject.AddComponent<BoxCollider>();
                wall.transform.localRotation = Quaternion.LookRotation(Vector3.Cross(Vector3.up, d.normalized));
                wall.size = new Vector3(d.magnitude + 1.2f, 60f, 0.6f);
            }
            var catcher = Child(root, "SandCatch", Vector3.zero).gameObject;
            var catch_ = UdonSharpUndo.AddComponent<SeaCatch>(catcher);
            catch_.level = root.position.y - 9f;
            catch_.beyond = 0f;
            catch_.within = 240f;
            catch_.splash = HubSpeaker(catcher, HubSound("Curtain"), 0.5f, 60f);
            catch_.splash.spatialBlend = 0f;
            var shores = new List<Transform>();
            Transform backs = Child(root, "Shores", Vector3.zero);
            foreach (var p in new[] { new Vector4(0f, RockLedge, -91f, 0f), new Vector4(-21.7f, RockBank, -45f, 0f), new Vector4(21.7f, RockBank, -45f, 0f), new Vector4(-21.7f, RockBank, 22f, 180f), new Vector4(21.7f, RockBank, 22f, 180f), new Vector4(0f, RockBed, 31f, 180f) })
            {
                Transform t = Child(backs, "Shore" + shores.Count, new Vector3(p.x, p.y + 0.15f, p.z));
                t.localRotation = Quaternion.Euler(0f, p.w, 0f);
                shores.Add(t);
            }
            catch_.shores = shores.ToArray();
            ExtraBehaviours.Add(catch_);
        }

        // ------------------------------------------------------------------ the depot, the wanted board, the noon circle

        private static void ArchrockLandmarks(Transform root, ZoneDefinition z, HubLayout town, HubPaper paper, WorldDataStore.Data data)
        {
            foreach (var l in z.landmarks)
            {
                if (l == null) continue;
                if (l.kind == LandmarkKind.TrainDepot)
                {
                    HubMark at = paper.Mark("depot"), window = paper.Mark("tickets");
                    int index = StopIndex(z, data);
                    if (at == null || index < 0) { Debug.LogWarning("[WizardsVRC World] Archrock's depot has no place on its paper, or no stop on the line."); continue; }
                    var d = Depot(index, string.IsNullOrEmpty(l.label) ? z.displayName : l.label);
                    d.arrival = Child(root, "DepotArrival", at.pos + new Vector3(0f, 0.1f, 0f));
                    d.arrival.localRotation = at.Rot;
                    if (window != null)
                    {
                        Transform t = Child(root, "TicketWindow", window.pos);
                        t.localRotation = window.Rot;
                        d.clicks.Add(ClickBox(t, "Tickets", new Vector3(0f, 1.5f, 0.1f), Quaternion.identity, new Vector3(1.9f, 1.3f, 0.7f)));
                        HubSign(t, new Vector3(0f, 3.05f, 0.35f), Quaternion.Euler(0f, 180f, 0f), "Tickets", 0.3f);
                    }
                    // And a stop board on the platform itself.
                    Transform s = Child(root, "PlatformStop", at.pos + at.Rot * new Vector3(2.6f, 0f, -0.35f));
                    s.localRotation = at.Rot;
                    d.clicks.Add(Solid(Model(s, "Sight/StopSign", Vector3.zero, 0f, 0.72f), 0.6f));
                    var words = WorldText(s, "StopSign", new Vector3(0f, 3.4f, 0.08f), Quaternion.Euler(0f, 180f, 0f), new Vector2(1100, 200), 0.0024f, (string.IsNullOrEmpty(l.label) ? z.displayName : l.label) + "\n(click to ride the train)", 48);
                    words.color = new Color(1f, 0.92f, 0.65f);
                    DressSign(words, 1000f, 190f);
                    var trigger = Child(root, "DepotTrigger", at.pos + new Vector3(0f, 1.4f, 0f)).gameObject;
                    trigger.layer = 2;
                    var box = trigger.AddComponent<BoxCollider>();
                    box.isTrigger = true;
                    box.size = new Vector3(9f, 5f, 22f);
                    d.triggers.Add(trigger);
                }
                else if (l.kind == LandmarkKind.BountyBoard)
                {
                    HubMark at = paper.Mark("bounty");
                    if (at == null) continue;
                    Transform t = Child(root, "BountyBoard", at.pos);
                    t.localRotation = at.Rot;
                    _bountyClicks.Add(ClickBox(t, "Posters", new Vector3(0f, 1.8f, 0.45f), Quaternion.identity, new Vector3(3.8f, 2.2f, 0.7f)));
                    var words = WorldText(t, "BountySign", new Vector3(0f, 3.95f, 0.2f), Quaternion.Euler(0f, 180f, 0f), new Vector2(900, 200), 0.004f, (string.IsNullOrEmpty(l.label) ? "Wanted" : l.label).ToUpperInvariant() + "\n(click the board)", 52);
                    words.color = new Color(1f, 0.88f, 0.55f);
                    DressSign(words, 850f, 190f);
                }
                else if (l.kind == LandmarkKind.DuelCircle)
                {
                    HubMark at = paper.Mark("highnoon");
                    if (at == null) continue;
                    // (Duellists step out towards the steamer.)
                    DuelCircleAt(root, l, town, at.pos, Vector3.forward, DuelCircleRadius + 0.6f, PMat("Stone", new Color(0.78f, 0.56f, 0.44f), 2f), PMat("Gold", new Color(1f, 0.78f, 0.2f), 1f, new Color(0.25f, 0.18f, 0f)));
                }
            }
        }

        // ------------------------------------------------------------------ the picture house and the saloon's stage

        private static void ArchrockScreens(Transform root, HubPaper paper, List<UdonSharpBehaviour> b)
        {
            HubMark falls = paper.Mark("video", "name", "Falls"), stage = paper.Mark("video", "name", "Saloon"), byFalls = null, byStage = null;
            foreach (var m in paper.Marks("videopanel")) if (m.group.StartsWith("Falls")) byFalls = m; else byStage = m;
            if (falls != null && byFalls != null)
                HubScreen(root, falls, byFalls, false, "The Falls", "Paste a YouTube link and press Play: it plays under the falls for everyone in the seats. Mute and volume are just for you.", "",
                    new Vector3(0f, RockBed, 86f), Quaternion.identity, 44f, new Vector2(34f, 24f), 26f, b);
            if (stage != null && byStage != null)
            {
                var jb = HubScreen(root, stage, byStage, false, "The Dusty Lantern", "Paste a YouTube link and press Play: it plays on the stage for the whole saloon. Mute and volume are just for you.", TavernDefaultSong,
                    new Vector3(0f, 2f, -8f), Quaternion.identity, 26f, new Vector2(8.2f, 16f), 11f, b);
                // The piano plays along.
                HubMark piano = paper.Mark("pianokeys");
                if (piano != null)
                {
                    Transform t = Child(root, "PianoKeys", piano.pos);
                    t.localRotation = piano.Rot;
                    t.localScale = Vector3.one * piano.Num("scale", 1f);
                    var keys = new List<Transform>();
                    for (int k = 0; k < 14; k++)
                        keys.Add(Loose(Model(t, "Sight/PianoKey" + (k % 3 == 1 ? 1 : 0), new Vector3((k + 0.5f) / 14f * 2.2f - 1.1f, 1.045f, 0.67f)), "PianoKey").transform);
                    jb.pianoKeys = keys.ToArray();
                }
            }
        }

        /// <summary>A cabin on the steamer that shuts: a curtain of starlight across its door, and a moon beside it to draw it with. The mark's in the doorway at the floor, looking out, and says where the room is.</summary>
        private static RoomLock ArchrockCabin(Transform root, HubMark m, List<UdonSharpBehaviour> b)
        {
            string name = m.Say("group");
            float w = m.Num("w", 1.3f), h = m.Num("h", 2.4f);
            Transform t = Child(root, "Lock_" + name, m.pos);
            t.localRotation = m.Rot;
            var curtain = Child(t, "Curtain", Vector3.zero).gameObject;
            Model(curtain.transform, "Starfall/StarWard", new Vector3(0f, 0f, -0.12f), Quaternion.identity, new Vector3(w / 2.1f, h / 3.75f, 1f), "Fabric", new Color(0.42f, 0.16f, 0.12f), "Glow", new Tint(new Color(1f, 0.85f, 0.5f), 1f));
            foreach (var tr in curtain.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
            var solid = curtain.AddComponent<BoxCollider>();
            solid.center = new Vector3(0f, h * 0.5f, -0.12f);
            solid.size = new Vector3(w, h, 0.2f);
            var script = Child(t, "Lock", new Vector3(-w * 0.5f - 0.32f, 1.3f, -0.34f)).gameObject;
            var lk = HubScript<RoomLock>(HubWork(root, "Lock_" + name), b);
            HubClick(script, lk, nameof(RoomLock.Use), "Shut or open " + name, b);
            var box = script.AddComponent<BoxCollider>();
            box.size = new Vector3(0.42f, 0.42f, 0.3f);
            box.isTrigger = true;
            FxAt(script.transform, "Moon", "Mote", Vector3.zero, Vector3.one * 0.24f, PMat("LockMoon", new Color(1f, 0.85f, 0.45f), 1f, new Color(0.8f, 0.6f, 0.2f)), Quaternion.identity);
            lk.label = WorldText(script.transform, "LockLabel", new Vector3(0f, 0.28f, 0f), Quaternion.identity, new Vector2(700, 90), 0.0015f, "Shut the room", 56);
            lk.curtain = curtain;
            lk.roomName = name;
            Transform mid = Child(root, "Middle_" + name, new Vector3(m.Num("x"), m.Num("y") + 2f, m.Num("z")));
            lk.middle = mid;
            lk.half = new Vector3(m.Num("hx", 3.2f), m.Num("hy", 2.2f), m.Num("hz", 3.3f));
            lk.outside = Child(t, "Outside", new Vector3(0f, 0.1f, 0.9f));
            lk.inside = Child(t, "Inside", new Vector3(0f, 0.1f, -1.3f));
            lk.inside.localRotation = Quaternion.Euler(0f, 180f, 0f);
            lk.chime = HubSpeaker(script, HubSound("Curtain"), 0.6f, 12f);
            HubClick(curtain, lk, nameof(RoomLock.StepThrough), "Step through (from outside: knock)", b);
            curtain.SetActive(false);
            return lk;
        }

        // ------------------------------------------------------------------ rides

        private static void ArchrockRides(Transform root, HubPaper paper, List<UdonSharpBehaviour> b)
        {
            Tint warm = new Tint(new Color(1f, 0.78f, 0.4f), 1f);
            // ---- the two cages up the arch, on their ropes
            foreach (string name in new[] { "West", "East" })
            {
                HubMark foot = null, top = null;
                foreach (var m in paper.Marks("way")) if (m.Say("name") == name) { if (m.Num("n") < 0.5f) foot = m; else top = m; }
                if (foot == null || top == null) continue;
                Transform t = Child(root, "Lift_" + name, Vector3.zero);
                Transform car = Child(t, "Cage", foot.pos);
                car.localRotation = top.Rot * Quaternion.Euler(0f, 180f, 0f);          // (its open side to the lookout)
                Loose(Model(car, "Archrock/LiftCage", Vector3.zero, Quaternion.identity, Vector3.one, "Glow", warm, "Paint", new Color(0.88f, 0.63f, 0.19f)), "Cage");
                var ride = HubScript<HubRide>(HubWork(root, t.name), b);
                ride.car = car;
                ride.way = new[] { Child(t, "Foot", foot.pos), Child(t, "Top", top.pos) };
                ride.seconds = foot.Num("seconds", 19f);
                ride.sway = 0.7f;
                var places = new List<RidePlace>();
                for (int k = 0; k < 3; k++)
                    places.Add(HubPlace(car, "Stand" + k, new Vector3((k - 1) * 0.55f, 0.03f, k == 1 ? 0.42f : -0.1f), 180f, false, new Vector3(0.52f, 2.1f, 1.0f), new Vector3(0f, 0.05f, 2.3f), k == 1 ? "Ride to " + foot.Say("to", "the top") : "Ride", ride, b));
                foreach (HubMark end in new[] { foot, top })
                {
                    // (Rung from the ground at the foot, from the boards at the top.)
                    Transform post = Child(t, end == foot ? "BellFoot" : "BellTop", end.pos + end.Rot * new Vector3(1.7f, 0f, end == foot ? -1.5f : -2.1f));
                    post.localRotation = end.Rot;
                    Model(post, "Archrock/SteamBell", Vector3.zero, 0f, 0.62f);
                    var click = ClickBox(post, "Call", new Vector3(0f, 0.8f, 0f), Quaternion.identity, new Vector3(0.8f, 1.3f, 0.7f));
                    HubClick(click, ride, end == foot ? nameof(HubRide.CallDown) : nameof(HubRide.CallUp), "Call the lift", b);
                }
                foreach (var tr in car.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
                ride.places = places.ToArray();
                ride.sound = HubSpeaker(car.gameObject, HubSound("LiftSteam"), 0.45f, 20f);
            }

            // ---- a wagon under a balloon, from the lookout: out over the town and back
            HubMark dock = paper.Mark("balloon");
            if (dock != null)
            {
                Transform t = Child(root, "Ride_Balloon", Vector3.zero);
                var way = new List<Transform> { Child(t, "Way0", dock.pos) };
                foreach (var p in new[] { new Vector3(0f, 58f, -12f), new Vector3(-9f, 57f, -30f), new Vector3(-15f, 47f, -52f), new Vector3(-8f, 38f, -76f), new Vector3(6f, 40f, -88f), new Vector3(16f, 50f, -66f), new Vector3(14f, 62f, -38f), new Vector3(6f, 72f, -16f) })
                    way.Add(Child(t, "Way" + way.Count, p));
                Transform car = Child(t, "Wagon", dock.pos);
                car.localRotation = dock.Rot;
                Loose(Model(car, "Archrock/WagonBalloon", Vector3.zero, Quaternion.identity, Vector3.one, "Fabric", new Color(0.91f, 0.75f, 0.38f), "Paint", new Color(0.78f, 0.29f, 0.23f), "Glow", new Tint(new Color(1f, 0.6f, 0.25f), 1f)), "Balloon");
                var ride = HubScript<HubRide>(HubWork(root, t.name), b);
                ride.car = car;
                ride.way = way.ToArray();
                ride.seconds = 66f;
                ride.hang = 6f;
                ride.waits = 6f;
                ride.sway = 1.4f;
                var places = new List<RidePlace>();
                for (int k = 0; k < 6; k++)
                {
                    var p = HubPlace(car, "Stand" + k, new Vector3(k % 2 == 0 ? -0.45f : 0.45f, 0.03f, -0.95f + 0.72f * (k / 2)), k % 2 == 0 ? 270f : 90f, false, new Vector3(0.7f, 2.0f, 0.66f), Vector3.zero, "Climb in", ride, b);
                    p.station.stationExitPlayerLocation = Child(t, "Off" + k, dock.pos + dock.Rot * new Vector3((k - 2.5f) * 0.6f, 0.1f, -3.2f));
                    places.Add(p);
                }
                foreach (var tr in car.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
                ride.places = places.ToArray();
                ride.sound = HubSpeaker(car.gameObject, HubSound("Burner"), 0.5f, 30f);
                HubSign(root, dock.pos + dock.Rot * new Vector3(-2.7f, 2.2f, -2.1f), dock.Rot * Quaternion.Euler(0f, 0f, 0f), dock.Say("name"), 0.24f);
            }

            // ---- the paddle wheel, still turning
            HubMark axle = paper.Mark("wheel");
            if (axle != null)
            {
                Transform t = Child(root, "PaddleWheel", axle.pos);
                Transform wheel = Child(t, "Turns", Vector3.zero);
                Loose(Model(wheel, "Archrock/PaddleWheel", Vector3.zero, Quaternion.identity, Vector3.one, "Paint", new Color(0.78f, 0.29f, 0.23f)), "Wheel");
                var w = HubScript<HubWheel>(t.gameObject, b);
                w.wheel = wheel;
                var seats = new List<Transform>();
                for (int k = 0; k < 6; k++)
                {
                    float side = k % 2 == 0 ? -1f : 1f;
                    Transform seat = Child(t, "Seat" + k, new Vector3(side * 3.25f, 0f, 0f));
                    Loose(Model(seat, "Archrock/WheelSeat", Vector3.zero, Quaternion.identity, Vector3.one, "Fabric", Color.HSVToRGB(k / 6f, 0.55f, 0.95f), "Paint", new Color(0.78f, 0.29f, 0.23f)), "Seat");
                    foreach (float x in new[] { -0.48f, 0.48f })
                    {
                        var p = HubPlace(seat, "Sit", new Vector3(x, -1.5f, 0.04f), 0f, true, new Vector3(0.9f, 1.0f, 0.9f), Vector3.zero, "Ride the wheel", null, b);
                        p.station.stationExitPlayerLocation = Child(t, "Off", new Vector3(side * (8.2f + x), RockBed + 0.35f - axle.pos.y, 3.4f));
                    }
                    foreach (var tr in seat.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
                    seats.Add(seat);
                }
                w.seats = seats.ToArray();
                w.radius = 3.2f;
            }

            // ---- barrel broncos
            int n = 0;
            foreach (var m in paper.Marks("bronco"))
            {
                Transform t = Child(root, "Bronco" + n++, m.pos);
                t.localRotation = m.Rot;
                Transform seat = Child(t, "Bucks", Vector3.zero);
                Loose(Model(seat, "Archrock/Bronco", Vector3.zero, Quaternion.identity, Vector3.one, "Paint", m.Hue("paint", new Color(0.78f, 0.29f, 0.23f)), "Glow", warm), "Bronco");
                var bucks = HubScript<HubSwing>(t.gameObject, b);
                bucks.seat = seat;
                bucks.idle = 0.8f;
                bucks.high = 11f;
                bucks.period = 1.15f + 0.07f * n;
                HubPlace(seat, "Saddle", new Vector3(0f, 1.42f, -0.05f), 0f, true, new Vector3(0.8f, 0.9f, 1.3f), new Vector3(1.9f, -1.35f, 0f), "Hold on tight", bucks, b);
                foreach (var tr in seat.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
            }
        }

        // ------------------------------------------------------------------ small games

        private static readonly string[] ArchrockFortunes =
        {
            "The river will come back.\nBring a towel.", "Somebody in this canyon\nis thinking about lunch.\nIt's you.", "Trust the one with\nthe crooked hat.", "A door you've walked past\nthree times will open.", "Don't draw first.\nDon't draw last, either.",
            "You will find what you lost\nin the pocket you checked.", "The tall cactus knows.\nIt isn't telling.", "Great wealth is coming.\nIt has stopped to\nask the way.", "Beware of ducks\nmade of tin.", "Your next card\nis better than you think.", "Someone you meet today\nwill save you a seat.",
            "The stars say yes.\nThe stars always say yes.", "Sleep in the cliffs.\nDream of water.", "A soldier is reading\na letter from home.\nBe kind to him.", "You've been here before.\nSo has the river.",
        };

        private static void ArchrockGames(Transform root, HubPaper paper, List<UdonSharpBehaviour> b)
        {
            // ---- the quick draw at the Sidewinder's shooting gallery
            HubMark range = paper.Mark("gallery");
            if (range != null)
            {
                Transform t = Child(root, "QuickDraw", range.pos);
                t.localRotation = range.Rot;
                var draw = HubScript<QuickDraw>(HubWork(root, "QuickDraw"), b);
                Model(t, "Room/DeskBell", new Vector3(-1.45f, 1.02f, 0.92f), 0f, 1.3f);
                var bell = ClickBox(t, "Ready", new Vector3(-1.45f, 1.18f, 0.92f), Quaternion.identity, new Vector3(0.5f, 0.45f, 0.45f));
                HubClick(bell, draw, nameof(QuickDraw.Ready), "Ready", b);
                var duck = ClickBox(t, "Target", new Vector3(0.3f, 1.75f, 0.35f), Quaternion.identity, new Vector3(3.0f, 1.1f, 0.5f));
                HubClick(duck, draw, nameof(QuickDraw.Shoot), "Shoot", b);
                draw.lamp = FxAt(t, "DrawLamp", "Burst", new Vector3(0f, 3.0f, 0.9f), Vector3.one * 0.7f, Glow("DrawLamp", new Color(1f, 0.35f, 0.2f), 1.4f), Quaternion.identity);
                draw.lamp.isStatic = false;
                draw.label = WorldText(t, "DrawLabel", new Vector3(0f, 3.55f, 0.95f), Quaternion.Euler(0f, 180f, 0f), new Vector2(1200, 260), 0.0026f, "Quick draw", 66);
                draw.label.color = new Color(1f, 0.88f, 0.5f);
                draw.best = WorldText(t, "DrawBest", new Vector3(0f, 0.55f, 1.06f), Quaternion.Euler(0f, 180f, 0f), new Vector2(1500, 110), 0.0022f, "", 56);
                draw.best.color = new Color(1f, 0.92f, 0.7f);
                draw.bell = HubSpeaker(bell, HubSound("Draw"), 0.9f, 20f);
                draw.clang = HubSpeaker(duck, HubSound("Clang"), 0.8f, 20f);
                draw.tick = HubSpeaker(t.gameObject, HubSound("Tick"), 0.6f, 10f);
            }

            // ---- the fortune machines
            int n = 0;
            foreach (var m in paper.Marks("fortune"))
            {
                Transform t = Child(root, "Fortune" + n++, m.pos);
                t.localRotation = m.Rot;
                var click = ClickBox(t, "Glass", new Vector3(0f, 1.35f, 0.1f), Quaternion.identity, new Vector3(1.1f, 1.5f, 1.0f));
                var f = HubScript<HubFortune>(click, b, "Ask for your fortune");
                f.fortunes = (string[])ArchrockFortunes.Clone();
                f.label = WorldText(t, "FortuneLabel", new Vector3(0f, 3.05f, 0.35f), Quaternion.Euler(0f, 180f, 0f), new Vector2(1000, 300), 0.0022f, "Your fortune, stranger?", 62);
                f.label.color = new Color(0.7f, 1f, 0.9f);
                f.hum = HubSpeaker(click, HubSound("Fortune"), 0.6f, 10f);
                f.hum.pitch = 0.6f;
            }

            // ---- a train as long as your hand, round the town on the depot's table
            foreach (var m in paper.Marks("toytrain"))
            {
                Transform t = Child(root, "ToyTrain", m.pos + new Vector3(0f, 0.905f, 0f));
                t.localRotation = m.Rot;
                var turner = HubScript<HubTurner>(t.gameObject, b);
                Transform engine = Child(t, "Engine", Vector3.zero);
                Loose(Model(engine, "Archrock/Engine", Vector3.zero, Quaternion.identity, Vector3.one * 0.042f, "Paint", new Color(0.23f, 0.48f, 0.35f), "Glow", new Tint(new Color(1f, 0.85f, 0.5f), 1f), "Glass", new Tint(new Color(1f, 0.85f, 0.5f), 1f)), "Engine");
                foreach (var tr in engine.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
                turner.drifts = engine;
                turner.oval = new Vector2(1.2f, 0.73f);
                turner.ovalSeconds = 17f;
                turner.near = 26f;
            }

            // ---- the steamer's whistle, from her pilot house
            foreach (var m in paper.Marks("horn"))
            {
                Transform t = Child(root, "Whistle", m.pos);
                t.localRotation = m.Rot;
                var cord = ClickBox(t, "Cord", new Vector3(0f, 1.1f, 0f), Quaternion.identity, new Vector3(1.0f, 1.6f, 0.9f));
                var w = HubScript<HubWhistle>(cord, b, "Blow her whistle");
                var steam = new List<ParticleSystem>();
                foreach (float x in new[] { -3.5f, 3.5f })
                {
                    Transform at = Child(root, "ChimneySteam", new Vector3(x, 24.6f, -25.45f));
                    var ps = StreetFx(at, new StreetFxSpec { name = "Steam", mat = ArtFxPuff(), box = new Vector3(0.7f, 0.1f, 0.7f), rate = 26f, life0 = 2.2f, life1 = 4f, size = new Vector2(1.0f, 2.4f), vel = new Vector3(0.2f, 3.4f, 0f), jitter = new Vector3(0.5f, 0.8f, 0.5f), noise = 0.5f, c0 = new Color(1f, 0.97f, 0.92f), c1 = new Color(0.9f, 0.86f, 0.9f), alpha = 0.7f }, Vector3.zero);
                    var main = ps.main;
                    main.prewarm = false;
                    main.playOnAwake = false;
                    main.loop = false;
                    main.duration = 2.6f;
                    ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
                    steam.Add(ps);
                }
                w.steam = steam.ToArray();
                var pipe = Child(root, "WhistlePipe", new Vector3(0f, 22f, -20f)).gameObject;
                w.whistle = HubSpeaker(pipe, HubSound("Whistle"), 0.75f, 170f);
                w.whistle.minDistance = 14f;
            }
        }
    }
}
