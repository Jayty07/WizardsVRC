using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;
using VRC.SDK3.Components;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// World 3's hub: Bigdig, a goblin town in the shaft of its own mine. Fourteen great cogs hang one over another in a hole a
    /// hundred and twenty metres across, round a drill that's still turning, over a lake of singing gold; the private rooms are
    /// a street of scrapyard houses round the shaft's lip, ninety metres up. It's modelled in Blender and laid out by
    /// Tools/blender/lay_bigdig.py; this puts it in the scene and hangs the game on it: the tunnels to the boroughs, the shops,
    /// the brawl pit, thirty-two rooms to take and lock, four lifts, a chair on a cable from the rim to the trams, a bath under
    /// a balloon, tubs to paddle, two screens, Bonk, and the rest. HubTowns.cs does what every town needs; Archrock and the
    /// castle have builders of their own (HubArchrock.cs, HubStarfall.cs).
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const float DigLake = -31f, DigShore = -28f, DigQuay = -20f, DigForge = -13f, DigPit = -6f, DigArrive = 3f, DigCrown = 44f, DigRim = 53f, DigNest = 57f;

        /// <summary>How many of each place's seats can be sat in (HubSeats spreads them out).</summary>
        private static readonly Dictionary<string, int> BigdigSeats = new Dictionary<string, int>
        {
            { "RoomBoiler", 44 }, { "RoomLobby", 30 }, { "RoomReading", 16 }, { "RoomCanteen", 18 }, { "RoomBilge", 14 }, { "RoomHangar", 8 }, { "RoomWelcome", 7 }, { "RoomMirrors", 6 }, { "Room", 4 },
            { "CogPit", 32 }, { "CogNeon", 22 }, { "CogSquare", 24 }, { "CogCrown", 22 }, { "CogGarden", 14 }, { "Shore", 22 }, { "CogQuay", 8 }, { "CogForge", 8 }, { "CogHotel", 8 }, { "CogLibrary", 5 },
            { "CogArrive", 9 }, { "CogDock", 6 }, { "CogNest", 7 }, { "CogYard", 4 }, { "CogWorks", 3 }, { "Airship", 8 }, { "Walk", 4 }, { "House", 1 },
        };

        private static PaperTown BigdigHub(HubLayout town, HubPaper paper, WorldDataStore.Data data)
        {
            var z = town.zone;
            Transform root = town.root;
            var b = town.behaviours;
            _rng = new System.Random(33);

            // ---- the place itself
            var layers = new Dictionary<string, int>();
            var stack = HubTiles(paper, DormPictures(), layers);
            var mats = HubMaterials(paper, stack);
            var made = MakeHubMeshes(paper, layers, DormModels(), (list, forms) => DormMeshes(paper, forms, list));
            RigMaterials(paper, ref mats);
            PlaceHubMeshes(root, made, mats, 80f);

            var about = new PaperTown
            {
                home = paper.Mark("home"),
                all = new Bounds(new Vector3(0f, 18f, 0f), new Vector3(178f, 154f, 178f)),
                outside = BigdigOutside(root),
                well = new Vector4(0f, 0f, 57f, DigRim - 5f),
            };

            BigdigGates(root, z, town, data);
            HubShops(root, paper);
            foreach (var l in z.landmarks)
            {
                HubMark at = paper.Mark("duel");
                if (l == null || l.kind != LandmarkKind.DuelCircle || at == null) continue;
                // (Duellists step out towards the stands' foot, where you come in.)
                DuelCircleAt(root, l, town, at.pos, new Vector3(-0.88f, 0f, -0.46f), DuelCircleRadius + 0.6f, PMat("Stone", new Color(0.55f, 0.45f, 0.5f), 2f), PMat("Gold", new Color(1f, 0.78f, 0.2f), 1f, new Color(0.25f, 0.18f, 0f)));
            }

            // ---- everything to do
            var sounds = new List<AudioSource>();
            HubMirrors(root, paper, b);
            BigdigScreens(root, paper, b);
            foreach (var m in paper.Marks("lampswitch")) HubSwitch(root, m, m.Say("group"), b);
            HubSuites = new RoomLock[0];
            HubMugs(root, paper, b);
            HubToys(root, paper, b);
            BigdigRides(root, paper, b);
            BigdigGames(root, paper, b);
            foreach (var m in paper.Marks("sign")) HubSign(root, m.pos, m.Rot, m.Say("text"), m.Num("size", 0.5f), m.Num("bare") < 0.5f);

            var air = HubAir(root, paper);
            foreach (var m in paper.Marks("fire")) sounds.Add(HubFire(root, m.pos, m.Num("size", 1f)));
            foreach (var m in paper.Marks("hearth")) sounds.Add(HubFire(root, m.pos + new Vector3(0f, 0.35f, 0f), 0.8f));
            // (The gold, muttering at the bottom; the works, a machine's hum up at the drill's head.)
            foreach (float a in new[] { 40f, 160f, 280f }) sounds.Add(AmbientPoint(root, Rim(26f, a, DigLake + 3f), "Amb_Gold", 0.42f, 10f, 46f));
            sounds.Add(AmbientPoint(root, new Vector3(45f, 5f, -6f), "Amb_Railyard", 0.22f, 9f, 30f));
            sounds.Add(AmbientPoint(root, new Vector3(0f, DigNest + 24f, 0f), "Amb_Mine", 0.3f, 14f, 60f));
            HubHeard(root, paper, sounds);
            HubNotices(root, paper, "Welcome to Bigdig",
                "East of the trams is Lodestone Square: the four shops, the Deep Bell, and the picture house in the old boiler. The Gilded Rivet's up the stairs to the north, and the Neon Deck over the bridge from its terrace.\n\n" +
                "Private rooms are up on the rim. The two red lifts beside the arch home go straight there, or a key desk will give you one. The chair on the cable comes back down.\n\n" +
                "The drill in the middle of the square has a lift of its own: the Crown, the Crow's Nest, the Clock Room and the airships.\n\n" +
                "Below: the Brawl Pit, the forge and its kitchen, the quay and the hot springs. Don't swim in the gold.",
                "Built for WizardsVRC.\n\nMusic is credited on the player's screen as each track starts.\n\nEvery cog, kettle and toadstool was modelled for this town.\n\nNo moles were harmed. Several were bonked.",
                mats, b, air, sounds);
            int seats = HubSeats(root, paper, BigdigSeats, 3, b);
            BuildDorms(root, paper, made, mats, layers, b);
            BigdigEdges(root);
            PokeOut(root);
            Debug.Log("[WizardsVRC] Bigdig: " + paper.pieces.Count + " models, " + paper.lamps.Count + " lamps, " + seats + " places to sit, " + paper.Marks("dorm").Count + " private rooms on the rim.");
            return about;
        }

        /// <summary>
        /// What can be seen of the town from the boroughs round it: the mountain, the houses on its lip and the derrick over them. It stands
        /// apart from the rest, so it can stay on for somebody out there while ninety metres of town they can't see is off.
        /// </summary>
        private static Transform BigdigOutside(Transform root)
        {
            var o = new GameObject(root.name + "_Outside").transform;
            o.position = root.position;
            Transform holder = Child(o, "HubMeshes", Vector3.zero), from = root.Find("HubMeshes");
            var move = new List<Transform>();
            foreach (Transform t in from)
                foreach (string s in new[] { "Far", "Derrick", "House", "Yard" })
                    if (t.name.StartsWith(s)) { move.Add(t); break; }
            foreach (var t in move) t.SetParent(holder, false);
            return o;
        }

        // ------------------------------------------------------------------ the ways out, and what stops you

        /// <summary>The tunnels to the boroughs: where each opens in the shaft's wall, and which way it runs (Tools/blender/props_bigdig.py has the same list: GATES).</summary>
        private static readonly Dictionary<string, Vector4> BigdigMouths = new Dictionary<string, Vector4>
        {
            { "GlimmerMile", BigdigMouth(54.5f, 17f) }, { "SprocketRow", BigdigMouth(97.6f, 1f) }, { "Rustworks", BigdigMouth(203f, -13f) },
            { "DeepSeams", BigdigMouth(232.7f, -28f) }, { "FusewickCanals", BigdigMouth(277f, -20f) }, { "HighrollerHeights", BigdigMouth(9.5f, 44f) },
        };

        private static Vector4 BigdigMouth(float bearing, float y) { Vector3 p = Rim(62.6f, bearing, y); return new Vector4(p.x, p.y, p.z, bearing); }

        private static void BigdigGates(Transform root, ZoneDefinition z, HubLayout town, WorldDataStore.Data data)
        {
            Material gold = PMat("Gold", new Color(1f, 0.78f, 0.2f), 1f, new Color(0.25f, 0.18f, 0f));
            foreach (var l in z.landmarks)
            {
                if (l == null || l.kind != LandmarkKind.StreetGate) continue;
                Vector4 at;
                if (!BigdigMouths.TryGetValue(l.targetZone, out at)) { Debug.LogWarning("[WizardsVRC World] Bigdig has no tunnel for " + l.targetZone + "."); continue; }
                Vector3 mouth = new Vector3(at.x, at.y, at.z), outward = Quaternion.Euler(0f, at.w, 0f) * Vector3.forward;
                HubGate gate = HubGateway(root, z, l, mouth, outward, town, data, gold, true, false);
                if (gate != null) gate.tunnel.mountainCentre = root.TransformPoint(mouth + outward * 20f);
            }
        }

        /// <summary>A wall nobody sees behind the houses on the rim, and somebody to fish you out of the gold.</summary>
        private static void BigdigEdges(Transform root)
        {
            Transform bounds = Child(root, "Bounds", Vector3.zero);
            const int n = 36;
            for (int i = 0; i < n; i++)
            {
                Vector3 p = Rim(80.4f, i * 360f / n, DigRim), q = Rim(80.4f, (i + 1) * 360f / n, DigRim), d = q - p;
                var wall = Child(bounds, "Edge", (p + q) * 0.5f + Vector3.up * 18f).gameObject.AddComponent<BoxCollider>();
                wall.transform.localRotation = Quaternion.LookRotation(Vector3.Cross(Vector3.up, d.normalized));
                wall.size = new Vector3(d.magnitude + 0.6f, 40f, 0.6f);
            }
            var catcher = Child(root, "GoldCatch", Vector3.zero).gameObject;
            var catch_ = UdonSharpUndo.AddComponent<SeaCatch>(catcher);
            catch_.level = root.position.y + DigLake + 1.5f;
            catch_.beyond = 0f;
            catch_.within = 80f;
            catch_.splash = HubSpeaker(catcher, HubSound("Splash"), 0.5f, 60f);
            catch_.splash.spatialBlend = 0f;
            var shores = new List<Transform>();
            Transform backs = Child(root, "Shores", Vector3.zero);
            // (Out of the gold you come to the hot springs, dripping; from the drill's foot, to the quay.)
            foreach (var p in new[] { new Vector3(236f, 50.5f, DigShore), new Vector3(222f, 47.5f, DigShore), new Vector3(300f, 38f, DigQuay) })
            {
                Transform t = Child(backs, "Shore" + shores.Count, Rim(p.y, p.x, p.z + 0.15f));
                t.localRotation = Quaternion.Euler(0f, p.x, 0f);
                shores.Add(t);
            }
            catch_.shores = shores.ToArray();
            ExtraBehaviours.Add(catch_);
        }

        // ------------------------------------------------------------------ the picture house and the dance floor

        private static void BigdigScreens(Transform root, HubPaper paper, List<UdonSharpBehaviour> b)
        {
            HubMark boiler = paper.Mark("video", "name", "Boiler"), neon = paper.Mark("video", "name", "Neon"), byBoiler = null, byNeon = null;
            foreach (var m in paper.Marks("videopanel")) if (m.group == "RoomBoiler") byBoiler = m; else byNeon = m;
            if (boiler != null && byBoiler != null)
                HubScreen(root, boiler, byBoiler, false, "The Boiler", "Paste a YouTube link and press Play: it plays on the big screen for everyone in the seats. Mute and volume are just for you.", "",
                    new Vector3(0f, -1f, 61.5f), Quaternion.identity, 24f, new Vector2(9.6f, 20f), 20f, b);
            if (neon != null && byNeon != null)
                HubScreen(root, neon, byNeon, false, "The Neon Deck", "Paste a YouTube link and press Play: it plays over the decks for the whole dance floor. Mute and volume are just for you.", "",
                    new Vector3(34f, 17f, 27f), Quaternion.identity, 19.5f, Vector2.zero, 13f, b);
        }

        // ------------------------------------------------------------------ rides

        private static void BigdigRides(Transform root, HubPaper paper, List<UdonSharpBehaviour> b)
        {
            Tint warm = new Tint(new Color(1f, 0.78f, 0.4f), 1f);
            Color red = new Color(0.78f, 0.29f, 0.23f), mustard = new Color(0.88f, 0.63f, 0.19f), teal = new Color(0.25f, 0.6f, 0.56f);

            // ---- the lifts, two up to the rim, one down to the quay, one up the drill; a rim lift turns round on its way, so you get in on one side and out on the other
            foreach (string name in new[] { "Rim0", "Rim1", "Quay", "Crown" })
            {
                HubMark foot = null, top = null;
                foreach (var m in paper.Marks("way")) if (m.Say("name") == name) { if (m.Num("n") < 0.5f) foot = m; else top = m; }
                if (foot == null || top == null) continue;
                Transform t = Child(root, "Lift_" + name, Vector3.zero);
                Quaternion half = Quaternion.Euler(0f, 180f, 0f);           // (the cage is open to its own -z)
                Transform car = Child(t, "Cage", foot.pos);
                car.localRotation = foot.Rot * half;
                Loose(Model(car, "Bigdig/Lift", Vector3.zero, Quaternion.identity, Vector3.one, "Glow", warm, "Paint", name == "Quay" ? teal : name == "Crown" ? mustard : red), "Cage");
                var ride = HubScript<HubRide>(HubWork(root, t.name), b);
                ride.car = car;
                Transform w0 = Child(t, "Foot", foot.pos), w1 = Child(t, "Top", top.pos);
                w0.localRotation = foot.Rot * half;
                w1.localRotation = top.Rot * half;
                ride.way = new[] { w0, w1 };
                ride.turns = true;
                ride.seconds = foot.Num("seconds", 20f);
                ride.sway = 0f;
                var places = new List<RidePlace>();
                for (int k = 0; k < 3; k++)
                    places.Add(HubPlace(car, "Stand" + k, new Vector3((k - 1) * 0.52f, 0.05f, k == 1 ? 0.42f : -0.08f), 180f, false, new Vector3(0.5f, 2.1f, 1.0f), new Vector3(0f, 0.08f, 3.1f), k == 1 ? "Ride to " + foot.Say("to", "the top") : "Ride", ride, b));
                foreach (HubMark end in new[] { foot, top })
                {
                    // (Rung from where you'd stand to wait for it.)
                    Transform post = Child(t, end == foot ? "BellFoot" : "BellTop", end.pos + end.Rot * new Vector3(1.75f, 0f, name == "Crown" ? 3.9f : 2.75f));
                    post.localRotation = end.Rot;
                    Model(post, "Archrock/SteamBell", Vector3.zero, 0f, 0.62f);
                    var click = ClickBox(post, "Call", new Vector3(0f, 0.8f, 0f), Quaternion.identity, new Vector3(0.8f, 1.3f, 0.7f));
                    HubClick(click, ride, end == foot ? nameof(HubRide.CallDown) : nameof(HubRide.CallUp), "Call the lift", b);
                }
                foreach (var tr in car.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
                ride.places = places.ToArray();
                ride.sound = HubSpeaker(car.gameObject, HubSound("LiftCage"), 0.45f, 20f);
            }

            // ---- the quick way down: a seat for two on a cable, from the rim to the trams (and back up, for the lazy)
            var zip = paper.Marks("zip");
            zip.Sort((x, y) => x.Num("n").CompareTo(y.Num("n")));
            if (zip.Count > 1)
            {
                Transform t = Child(root, "Ride_Zip", Vector3.zero);
                var way = new List<Transform>();
                foreach (var m in zip) way.Add(Child(t, "Way" + way.Count, m.pos));
                Transform car = Child(t, "Chair", zip[0].pos);
                car.localRotation = zip[0].Rot;
                Loose(Model(car, "Bigdig/ZipChair", Vector3.zero, Quaternion.identity, Vector3.one, "Glow", warm, "Paint", red, "Fabric", mustard), "Chair");
                var ride = HubScript<HubRide>(HubWork(root, t.name), b);
                ride.car = car;
                ride.way = way.ToArray();
                ride.seconds = zip[0].Num("seconds", 17f);
                ride.waits = 2f;
                ride.sway = 2.4f;
                var places = new List<RidePlace>();
                foreach (float x in new[] { -0.34f, 0.34f })
                    places.Add(HubPlace(car, "Sit", new Vector3(x, 0.47f, -0.06f), 0f, true, new Vector3(0.66f, 1.0f, 0.9f), new Vector3(1.55f - x, -0.5f, -0.6f - x), "Take the quick way", ride, b));
                foreach (HubMark end in new[] { zip[0], zip[zip.Count - 1] })
                {
                    bool high = end == zip[0];
                    Transform post = Child(t, high ? "BellTop" : "BellFoot", end.pos + end.Rot * new Vector3(high ? 2.3f : -1.9f, -0.25f, high ? -1.6f : 0.6f));
                    post.localRotation = end.Rot;
                    Model(post, "Archrock/SteamBell", Vector3.zero, 0f, 0.62f);
                    var click = ClickBox(post, "Call", new Vector3(0f, 0.8f, 0f), Quaternion.identity, new Vector3(0.8f, 1.3f, 0.7f));
                    HubClick(click, ride, high ? nameof(HubRide.CallDown) : nameof(HubRide.CallUp), "Call the chair", b);
                }
                foreach (var tr in car.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
                ride.places = places.ToArray();
                ride.sound = HubSpeaker(car.gameObject, HubSound("ZipLine"), 0.5f, 24f);
            }

            // ---- a bath under a balloon, from the dock: up over the nest, round inside the derrick, and home
            HubMark dock = paper.Mark("balloon");
            if (dock != null)
            {
                Transform t = Child(root, "Ride_Tub", Vector3.zero);
                var way = new List<Transform> { Child(t, "Way0", dock.pos) };
                foreach (var p in new[] { new Vector3(19f, 48f, 36f), new Vector3(26f, 57f, 29f), new Vector3(32f, 63f, 10f), new Vector3(27f, 65f, -14f), new Vector3(8f, 65f, -27f), new Vector3(-14f, 66f, -25f), new Vector3(-29f, 67f, -8f), new Vector3(-28f, 68f, 13f), new Vector3(-12f, 69f, 27f), new Vector3(8f, 70f, 24f) })
                    way.Add(Child(t, "Way" + way.Count, p));
                Transform car = Child(t, "Tub", dock.pos);
                car.localRotation = dock.Rot;
                Loose(Model(car, "Bigdig/SkyTub", Vector3.zero, Quaternion.identity, Vector3.one, "Fabric", new Color(1f, 0.82f, 0.44f), "Paint", red, "Glow", new Tint(new Color(1f, 0.6f, 0.25f), 1f)), "Tub");
                var ride = HubScript<HubRide>(HubWork(root, t.name), b);
                ride.car = car;
                ride.way = way.ToArray();
                ride.seconds = 62f;
                ride.hang = 5f;
                ride.waits = 6f;
                ride.sway = 1.5f;
                var places = new List<RidePlace>();
                for (int k = 0; k < 4; k++)
                {
                    var p = HubPlace(car, "Stand" + k, new Vector3(k % 2 == 0 ? -0.42f : 0.42f, 0.05f, k < 2 ? -0.55f : 0.5f), k % 2 == 0 ? 270f : 90f, false, new Vector3(0.74f, 2.0f, 0.86f), Vector3.zero, "Get in the bath", ride, b);
                    p.station.stationExitPlayerLocation = Child(t, "Off" + k, dock.pos + dock.Rot * new Vector3((k - 1.5f) * 0.55f, 0.1f, 2.9f));
                    places.Add(p);
                }
                foreach (var tr in car.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
                ride.places = places.ToArray();
                ride.sound = HubSpeaker(car.gameObject, HubSound("Burner"), 0.5f, 30f);
                HubSign(root, dock.pos + dock.Rot * new Vector3(-2.4f, 2.3f, 1.9f), dock.Rot * Quaternion.Euler(0f, 180f, 0f), dock.Say("name"), 0.24f);
            }

            // ---- tubs to paddle about in, on the quay's basin
            int n = 0;
            foreach (var m in paper.Marks("boat"))
            {
                Transform t = Child(root, "Tub" + n, new Vector3(-37f, m.pos.y, 6.7f));
                Transform boat = Child(t, "Floats", Vector3.zero);
                int look = (int)m.Num("look");
                Loose(Model(boat, "Bigdig/PaddleTub" + look, Vector3.zero, Quaternion.identity, Vector3.one, "Paint", m.Hue("paint", red), "Fabric", mustard, "Glow", warm), "Tub");
                var turner = HubScript<HubTurner>(t.gameObject, b);
                turner.drifts = boat;
                turner.oval = new Vector2(7.3f, 7.3f);
                turner.ovalSeconds = 74f;
                turner.phase = n / 3f;
                turner.near = 60f;
                for (int k = 0; k < 2; k++)
                {
                    var p = HubPlace(boat, "Sit" + k, new Vector3(0f, 0.34f, k == 0 ? -0.55f : 0.3f), 0f, true, new Vector3(1.2f, 0.9f, 0.8f), Vector3.zero, "Paddle about", null, b);
                    p.station.stationExitPlayerLocation = Child(t, "Off" + k, new Vector3(-10.9f, 0.5f, k * 1.2f - 0.6f));
                }
                foreach (var tr in boat.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
                n++;
            }
        }

        // ------------------------------------------------------------------ small games

        private static readonly string[] BigdigFortunes =
        {
            "Something will fall off today.\nIt won't be important.", "Trust the small one\nwith the spanner.", "The gold is humming\nyour favourite song.\nIt's early.", "Third bolt from the left.\nYou'll know when.", "A stranger will offer you\na biscuit. Count your\nfingers after.",
            "Great heights are\nin your future.\nHold the rail.", "What you're looking for\nis under the other\nwhat you're looking for.", "Do not pull\nthe second lever.", "Someone up on the rim\nis thinking of you.\nWave.", "Your luck is loose.\nHalf a turn clockwise.", "It isn't smoke.\nIt's ambition.",
            "The cards like you.\nThe dice are undecided.", "Tomorrow: soup.", "A door will be shut.\nThe hinges won't be.", "Whoever told you\nit couldn't be mended\nwas selling a new one.", "Beware of moles\nin hats.",
        };

        private static void BigdigGames(Transform root, HubPaper paper, List<UdonSharpBehaviour> b)
        {
            // ---- Bonk
            foreach (var m in paper.Marks("bonk"))
            {
                Transform t = Child(root, "Bonk", m.pos);
                t.localRotation = m.Rot;
                var bonk = HubScript<HubBonk>(HubWork(root, "Bonk"), b);
                var stands = new Transform[9];
                GameObject[] moles = new GameObject[9], fuses = new GameObject[9];
                for (int i = 0; i < 9; i++)
                {
                    // (Tools/blender/props_bigdig5.py's BonkBox: where its holes are.)
                    float x = -0.54f + 0.54f * (i % 3), at = 0.40f - 0.40f * (i / 3), y = 0.86f + 0.24f * (0.62f - at) / 1.24f;
                    stands[i] = Child(t, "Hole" + i, new Vector3(x, y - 0.36f, at));
                    moles[i] = Loose(Model(stands[i], "Bigdig/Bonkee0", Vector3.zero, Quaternion.identity, Vector3.one, "Paint", Color.HSVToRGB(i / 9f, 0.65f, 0.95f), "Glow", new Tint(new Color(1f, 0.85f, 0.5f), 1f), "Neon2", new Tint(new Color(1f, 0.3f, 0.6f), 1f)), "Mole");
                    fuses[i] = Loose(Model(stands[i], "Bigdig/Bonkee1", Vector3.zero, Quaternion.identity, Vector3.one, "Paint", new Color(0.78f, 0.29f, 0.23f), "Glow", new Tint(new Color(1f, 0.85f, 0.5f), 1f), "Neon2", new Tint(new Color(1f, 0.4f, 0.2f), 1f)), "Fuse");
                    foreach (var tr in stands[i].GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
                    HubClick(ClickBox(t, "Bonk" + i, new Vector3(x, y + 0.14f, at), Quaternion.identity, new Vector3(0.42f, 0.44f, 0.36f)), bonk, "Hit" + i, "Bonk", b);
                }
                bonk.stands = stands;
                bonk.moles = moles;
                bonk.fuses = fuses;
                bonk.label = WorldText(t, "BonkLabel", new Vector3(0f, 1.98f, -0.585f), Quaternion.Euler(0f, 180f, 0f), new Vector2(1000, 420), 0.0015f, "BONK!", 110);
                bonk.label.color = new Color(0.5f, 1f, 0.85f);
                bonk.best = WorldText(t, "BonkBest", new Vector3(0f, 1.52f, -0.585f), Quaternion.Euler(0f, 180f, 0f), new Vector2(1000, 120), 0.0015f, "", 62);
                bonk.best.color = new Color(1f, 0.85f, 0.45f);
                bonk.bell = HubSpeaker(t.gameObject, HubSound("Win"), 0.8f, 16f);
                bonk.clang = HubSpeaker(Child(t, "Clang", new Vector3(0f, 1f, 0f)).gameObject, HubSound("Bonk"), 0.6f, 16f);
                bonk.clang.pitch = 1.5f;
                bonk.fizz = HubSpeaker(Child(t, "Fizz", new Vector3(0f, 1f, 0f)).gameObject, HubSound("Fizz"), 0.6f, 16f);
            }

            // ---- the oracles in their glass boxes
            int n = 0;
            foreach (var m in paper.Marks("fortune"))
            {
                Transform t = Child(root, "Fortune" + n++, m.pos);
                t.localRotation = m.Rot;
                var click = ClickBox(t, "Glass", new Vector3(0f, 1.3f, -0.1f), Quaternion.identity, new Vector3(1.1f, 1.7f, 1.0f));
                var f = HubScript<HubFortune>(click, b, "Ask it something");
                f.invitation = "It knows. Ask it.";
                f.fortunes = (string[])BigdigFortunes.Clone();
                f.label = WorldText(t, "FortuneLabel", new Vector3(0f, 2.75f, 0.1f), Quaternion.Euler(0f, 180f, 0f), new Vector2(1000, 300), 0.0021f, f.invitation, 62);
                f.label.color = new Color(0.65f, 1f, 0.85f);
                f.hum = HubSpeaker(click, HubSound("Fortune"), 0.6f, 10f);
                f.hum.pitch = 0.55f;
            }

            // ---- the works' whistle: the whole town hears it, and the boiler's three stacks let go
            foreach (var m in paper.Marks("horn"))
            {
                Transform t = Child(root, "Whistle", m.pos);
                t.localRotation = m.Rot;
                var cord = ClickBox(t, "Lever", new Vector3(0f, 1.2f, 0f), Quaternion.identity, new Vector3(1.3f, 1.6f, 0.9f));
                var w = HubScript<HubWhistle>(cord, b, "Blow the works' whistle");
                var steam = new List<ParticleSystem>();
                foreach (var at in new[] { new Vector3(-3.2f, 26f, 52f), new Vector3(0.8f, 27f, 55f), new Vector3(-14f, 7.5f, -50f) })
                {
                    Transform puff = Child(root, "StackSteam", at);
                    var ps = StreetFx(puff, new StreetFxSpec { name = "Steam", mat = ArtFxPuff(), box = new Vector3(0.9f, 0.1f, 0.9f), rate = 24f, life0 = 2.2f, life1 = 4f, size = new Vector2(1.1f, 2.6f), vel = new Vector3(0.2f, 3.6f, 0f), jitter = new Vector3(0.5f, 0.8f, 0.5f), noise = 0.5f, c0 = new Color(1f, 0.9f, 0.75f), c1 = new Color(0.9f, 0.75f, 0.65f), grow = 1.7f, alpha = 0.5f }, Vector3.zero);
                    var main = ps.main;
                    main.prewarm = false;
                    main.playOnAwake = false;
                    main.loop = false;
                    main.duration = 2.6f;
                    ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
                    steam.Add(ps);
                }
                w.steam = steam.ToArray();
                var pipe = Child(root, "WhistlePipe", new Vector3(20f, 22f, 10f)).gameObject;
                w.whistle = HubSpeaker(pipe, HubSound("Whistle"), 0.7f, 150f);
                w.whistle.pitch = 0.82f;
                w.whistle.minDistance = 16f;
            }
        }
    }
}
