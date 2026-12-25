using System.Collections.Generic;
using System.IO;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor;
using UnityEngine;
using VRC.Udon;

namespace WizardsVRC.EditorTools
{
    // Keep interior (a separate walkable set above the island): Headmaster's office (spawn), the Hall of Schools and one
    // themed classroom + professor per school. Doors on the keep and in the hall teleport between it and the castle.
    // When the hub map has a hall for every school, only the office is built and the professors stand outdoors.
    public static partial class WizardsVRCSceneBuilder
    {
        // Far off to the side (well past the draw distance), so the Headmaster's office and the portal room never show
        // floating in the sky over the castle. Its height band (200 m) still tells the quest guide you're inside.
        private static readonly Vector3 InteriorOrigin = new Vector3(2400f, 200f, -2400f);

        private class Interior
        {
            public Transform root, office, officeSpawn, hallEntry, headmaster;
            public Transform[] classrooms = new Transform[7];
            public Transform[] professors = new Transform[7];
            public Transform exitDoor;
            public Canvas selectCanvas;
            /// <summary>Professors stand at their school halls in the hub; the keep interior is just the office.</summary>
            public bool outdoorSchools;
        }

        private static readonly string[] ProfessorNames =
        {
            "Professor Ignatia Embercrest", "Professor Halvard Rimeholt", "Professor Zephyr Voltwind", "Professor Briar Meadowsong",
            "Professor Mortimer Gloamsby", "Professor Orsolya Fablewright", "Professor Sahra Dunewise",
        };

        private static readonly string[] ProfessorIntro =
        {
            "Fire is the magic of passion. Our spells strike hard and fast, but a careless flame burns its own caster.",
            "Ice is the magic of endurance. We outlast every storm, and our wards still stand when others fall.",
            "Storm magic is raw power! Our spells hit harder than any other school's, if they hit at all.",
            "Life magic heals what is broken and helps green things grow. Every ally is stronger with us beside them.",
            "Death magic is nothing to fear. We take strength from our foes and turn it into our own.",
            "Myth magic gives shape to stories. Our spells call forth creatures from legends long told.",
            "Balance magic draws on every school at once. We are steady, patient, and ready for anything.",
        };

        private static string[] ProfessorLines(int s)
        {
            return new[]
            {
                "Welcome to the School of " + SchoolLabels[s] + "! I am " + ProfessorNames[s] + ".",
                ProfessorIntro[s],
                "Whatever school you follow, my classroom door is always open. Now run along: the Headmaster will want to know you found us.",
            };
        }


        private static readonly string[] ReportLines =
        {
            "You found your professor. Good! The castle already feels a little brighter with you in it.",
            "Study hard. Morvane's shadow grows, and I fear something stands behind him. The Starfall Crystal needs a champion.",
            "Take this for your journey. Explore the castle, and when you are ready, the Training Yard will test your spells.",
        };
        private static readonly string[] HintLines = { "Your professor awaits in the Hall of Schools, just beyond my door. Go on!" };

        // Outdoor-schools versions (the hub map has a quarter for every school). Lines that differ from the recorded
        // voice clips play without voice (see Unvoice).
        private static readonly string[] ReportLinesOutdoor =
        {
            ReportLines[0], ReportLines[1],
            "Take this for your journey. Before you set foot outside the walls, find Gatekeeper Bramwell by the Starfall fountain. He will show you the castle.",
        };
        private static readonly string[] HintLinesOutdoor = { "Your professor waits at their school's hall in the castle grounds. Follow the guide arrow outside!" };

        /// <summary>Drops the recorded voice from lines whose text no longer matches the recording.</summary>
        private static void Unvoice(Cutscene cs, params int[] lines)
        {
            if (cs == null || cs.voices == null) return;
            foreach (int i in lines) if (i >= 0 && i < cs.voices.Length) cs.voices[i] = null;
        }
        private static readonly string[] IdleLines = { "The prophecy chose well. Keep training, young wizard; Morvane will not wait forever." };

        // ------------------------------------------------------------ geometry

        private static Interior BuildInterior()
        {
            if (_rng == null) _rng = new System.Random(7);
            var info = new Interior { outdoorSchools = true };
            var root = new GameObject("KeepInterior").transform;
            root.position = InteriorOrigin;
            info.root = root;

            var gold = PMat("Gold", new Color(1f, 0.78f, 0.2f), 1f, new Color(0.25f, 0.18f, 0f));
            var wood = PMat("Wood", new Color(0.55f, 0.34f, 0.18f), 2f);
            var window = PMat("Window", new Color(1f, 0.85f, 0.4f), 1f, new Color(0.9f, 0.7f, 0.25f));
            const float roomH = 7f;
            // (Dim, but for its fires and its windows; the portal room is under the same roof.)
            _keepLamps = _lampsHere = new LampPlace { root = root, g = null, gloom = new Color(0.56f, 0.5f, 0.58f) };
            _lampPlaces.Add(_keepLamps);

            BuildOffice(info, root, gold, wood, window, roomH);
            _lampsHere = null;
            return info;
        }

        /// <summary>The lamps of the study and the portal room below it (one roof, one gloom).</summary>
        private static LampPlace _keepLamps;

        /// <summary>Headmaster's office: x[-7,7] z[-12,0] in the interior (spawn room, select canvas on the east wall).</summary>
        private static void BuildOfficeRoom(Interior info, Transform root, Material gold, Material wood, Material window, float roomH)
        {
            var office = Child(root, "HeadmasterOffice", new Vector3(0, 0, -6));
            info.office = office;
            // Parquet, panelling, damask, a ceiling of stars between black beams, three east windows (Models/Place/OfficeShell).
            Model(office, "Place/OfficeShell", Vector3.zero, Quaternion.identity, Vector3.one,
                "Wall", PsxTexMat("OfficeDamask", new Color(0.62f, 0.44f, 0.44f), TileTexture(HubTilesDir + "/Damask.png"), 2.6f),
                "Floor", PsxTexMat("OfficeParquet", new Color(0.78f, 0.56f, 0.4f), TileTexture(HubTilesDir + "/Parquet.png"), 2.4f),
                "Night", new Tint(new Color(1f, 0.88f, 0.62f), 0.7f), "Charm", new Tint(new Color(0.6f, 0.8f, 1f), 0.8f), "Glow", new Tint(new Color(1f, 0.78f, 0.44f), 0.9f));
            SolidBox(office, "OfficeFloor", new Vector3(0, -0.25f, 0), new Vector3(14f, 0.5f, 12f), Quaternion.identity);
            SolidBox(office, "OfficeCeiling", new Vector3(0, roomH + 0.25f, 0), new Vector3(14f, 0.5f, 12f), Quaternion.identity);
            foreach (float s in new[] { -1f, 1f })
            {
                SolidBox(office, "OfficeWall", new Vector3(0, roomH / 2f, s * 6f), new Vector3(14.4f, roomH, 0.4f), Quaternion.identity);
                SolidBox(office, "OfficeWall", new Vector3(s * 7f, roomH / 2f, 0), new Vector3(0.4f, roomH, 12.4f), Quaternion.identity);
            }
            SolidBox(office, "WindowSeat", new Vector3(6.4f, 0.4f, 0), new Vector3(0.9f, 0.8f, 5.9f), Quaternion.identity);
            TrunkCollider(office, new Vector3(5f, 0, 3f), 0.45f, 1.7f);
            foreach (float zz in new[] { -1.95f, 0f, 1.95f }) Lamp(office, new Vector3(5.6f, 3.6f, zz), new Color(1f, 0.92f, 0.76f), 1.5f, 8f, false);
            Lamp(office, new Vector3(0, 3.6f, -4.6f), new Color(1f, 0.92f, 0.76f), 1.8f, 8f, false);
            Lamp(office, new Vector3(-5.7f, 1.3f, 2f), new Color(1f, 0.55f, 0.24f), 3f, 9f);
            Lamp(office, new Vector3(0, 5f, -0.5f), new Color(1f, 0.82f, 0.52f), 2.4f, 10f);
            Lamp(office, new Vector3(1.4f, 1.8f, -2.4f), new Color(1f, 0.78f, 0.46f), 1.5f, 5f);
            // Bookcases, the desk and its clutter, the fireplace, the owl and the cat... (WizardsVRCSceneBuilder.Office.cs).
            FurnishOffice(office, gold, roomH);
            PointLight(office, new Vector3(0, 5.5f, -1f), new Color(1f, 0.85f, 0.65f), 16f, 1.5f);
            float hmTop, hmFace;
            info.headmaster = NpcModel(office, "Headmaster", new Vector3(0, 0, -3.6f), 180f, HeadmasterLook(), "Headmaster Greymantle", "(click to talk)", out hmTop, out hmFace);
            info.officeSpawn = Child(office, "OfficeSpawn", new Vector3(0, 0.05f, 2.5f));
            info.officeSpawn.rotation = Quaternion.Euler(0, 180f, 0);
            // The character select panel: made here, then moved onto the title stage (TitleSelect, WizardsVRCSceneBuilder.Title.cs).
            var canvasGo = new GameObject("SelectCanvas", typeof(RectTransform));
            canvasGo.transform.SetParent(office, false);
            info.selectCanvas = MakeWorldCanvas(canvasGo, new Vector2(1600, 900), new Vector3(6.75f, 3.2f, 0), 0.0055f);
            canvasGo.transform.localRotation = Quaternion.Euler(0, 90f, 0);
        }

        /// <summary>Office only (the schools are outdoors): a closed north wall with the door out to the castle grounds.</summary>
        private static Interior BuildOffice(Interior info, Transform root, Material gold, Material wood, Material window, float roomH)
        {
            BuildOfficeRoom(info, root, gold, wood, window, roomH);
            Model(root, "Room/HearthRug0", new Vector3(0, 0, -1.7f), Quaternion.identity, new Vector3(1.3f, 1f, 0.92f));
            info.exitDoor = WayOut(root, new Vector3(0, 0, -0.2f), 180f, gold);
            HallSign(root, new Vector3(0, 4.4f, -0.36f), 0f, "To the Castle Grounds (click door)", gold);
            info.hallEntry = Child(root, "HallEntry", new Vector3(0, 0.05f, -1.8f));
            info.hallEntry.rotation = Quaternion.Euler(0, 180f, 0);
            return info;
        }

        /// <summary>The door out of the keep on a wall at 'at' (its floor), facing 'yaw': 2.5 m wide, 3.6 tall, to be clicked.</summary>
        private static Transform WayOut(Transform root, Vector3 at, float yaw, Material gold)
        {
            var door = Solid(Model(root, "Castle/DoorShut", at, Quaternion.Euler(0f, yaw, 0f), new Vector3(0.72f, 0.72f, 0.8f), "Stone",
                PsxTexMat("CastleTrim", new Color(0.62f, 0.56f, 0.62f), TileTexture(TerrainTexDir + "/StoneWall.png"), 1.6f), "Gold", gold));
            door.name = "ExitDoor";
            return door.transform;
        }

        /// <summary>
        /// A school's classroom in a room W x D x h centred on 'room' (local +Z = the back wall, the way in at -Z; W and D
        /// are the clear space between the walls' inner faces, which the board and the banners hang on): rug,
        /// chalkboard, lectern, rows of desks sized to the room, banners, the school's theme props and the professor at
        /// the front facing the door. Returns the professor.
        /// </summary>
        private static Transform FurnishClassroom(Transform room, int s, float W, float D, float h, Material trim, Material wood)
        {
            float back = D / 2f;
            Color col = SchoolColors[s];
            var bright = PMat("School" + SchoolLabels[s] + "Glow", col, 1f, col * 0.6f);

            // The school's carpet and the aisle runner up to it from the door (WizardsVRCSceneBuilder.Classroom.cs).
            ClassroomCarpet(room, s, W, D);
            float boardW = Mathf.Clamp(W * 0.42f, 6f, 10f);
            // The board hangs on the back wall in its carved frame, a ledge of chalk under it; a professor's desk stands before it.
            Model(room, "Room/ChalkBoard", new Vector3(0, 3.5f, back), Quaternion.Euler(0f, 180f, 0f), new Vector3(boardW / 8f, 1f, 1f));
            Solid(Model(room, "Room/TeachersDesk", new Vector3(0, 0, back - 3.4f)), 0.9f);
            // Desks fill the middle of the room in rows facing the board, leaving an aisle down the middle to the door.
            ClassroomDesks(room, s, W, D);
            // School banners with the school's symbol down both side walls.
            ClassroomBanners(room, s, W, D);
            PointLight(room, new Vector3(0, h - 1.2f, 0), Color.Lerp(col, Color.white, 0.4f), Mathf.Max(14f, Mathf.Max(W, D) * 0.9f), 1.6f);
            ThemeProps(room, s, W, D, h, col, bright, trim);
            // Motes in the air and curios hovering over the desks (WizardsVRCSceneBuilder.Magic.cs).
            ClassroomMagic(room, s, W, D, h, col);

            float top, face;
            return NpcModel(room, "Professor" + SchoolLabels[s], new Vector3(0, 0, back - 2.2f), 0f, ProfessorLook(s), ProfessorNames[s], "(click to talk or learn spells)", out top, out face);
        }

        private static void ThemeProps(Transform room, int s, float W, float D, float h, Color col, Material bright, Material trim)
        {
            float cx = W / 2f - 1.3f, back = D / 2f;
            Vector3[] corners = { new Vector3(-cx, 0, back - 1.3f), new Vector3(cx, 0, back - 1.3f), new Vector3(-cx, 0, -back + 2.5f), new Vector3(cx, 0, -back + 2.5f) };
            switch (s)
            {
                case 0: // Fire: braziers and a lava channel
                    foreach (var p in corners) Brazier(room, p, 1.35f);
                    Model(room, "Room/LavaTrough", new Vector3(0, 0, back - 1.2f), Quaternion.identity, new Vector3((W - 4f) / 4f, 1f, 1f));
                    break;
                case 1: // Ice: crystals, snow drifts, icicles
                    for (int i = 0; i < 4; i++)
                    {
                        Model(room, "Room/SnowDrift", corners[i], i * 95f, 1f);
                        Crystal(room, corners[i] + new Vector3(0, 0.9f, 0), 1.3f, new Color(0.62f, 0.85f, 1f));
                    }
                    for (int i = 0; i < 10; i++)
                        Model(room, "Room/Icicles" + i % 2, new Vector3(R(-W / 2f + 1, W / 2f - 1), h, R(-D / 2f + 1, D / 2f - 1)), R(0, 360), 1f, "Crystal", new Tint(new Color(0.75f, 0.92f, 1f), 0.25f));
                    break;
                case 2: // Storm: lightning rods and floating clouds
                    foreach (var p in corners)
                    {
                        Model(room, "Room/StormRod", p, p.x * 20f);
                        TrunkCollider(room, p, 0.35f, 3f);
                        FxAt(room, "RodSpark", "Rune2", p + new Vector3(0, 3.1f, 0), Vector3.one * 0.55f, PMat("Spark", new Color(1f, 0.95f, 0.4f), 1f, new Color(0.9f, 0.85f, 0.3f)), Quaternion.identity);
                    }
                    for (int i = 0; i < 5; i++)
                    {
                        var cloud = Model(room, "Room/Cloud", new Vector3(R(-W / 2f + 2, W / 2f - 2), h - 1.4f, R(-D / 2f + 2, D / 2f - 2)), R(0, 360), 1f, "Paint", new Color(0.5f, 0.47f, 0.66f));
                        cloud.name = "Cloud";
                        cloud.isStatic = false;
                    }
                    break;
                case 3: // Life: a little indoor garden
                    Tree(room, corners[0], 0.6f);
                    Tree(room, corners[1], 0.6f);
                    FlowerBed(room, corners[2], new Vector2(2f, 2f));
                    FlowerBed(room, corners[3], new Vector2(2f, 2f));
                    Mushroom(room, new Vector3(-cx, 0, 0.5f), 0.4f);
                    Mushroom(room, new Vector3(cx, 0, 0.5f), 0.4f);
                    for (int i = 0; i < 6; i++) Vine(room, new Vector3(-W / 2f + 1f + i * (W - 2f) / 5f, h, back - 0.4f), R(1.5f, 3f));
                    break;
                case 4: // Death: gravestones, candles, ghostly glow
                    var ghost = PMat("GhostGlow", new Color(0.5f, 1f, 0.7f), 1f, new Color(0.3f, 0.8f, 0.5f));
                    for (int i = 0; i < 4; i++)
                    {
                        Solid(Model(room, "Street/Headstone" + i % 2, corners[i], corners[i].x > 0f ? -90f : 90f, 1.2f));
                        FxAt(room, "Wisp", "Flame0", corners[i] + new Vector3(0.6f, 2.1f, 0), new Vector3(0.45f, 0.6f, 0.45f), ghost, Quaternion.identity);
                    }
                    for (int i = 0; i < 6; i++)
                        Model(room, "Street/Candles" + i % 2, new Vector3(-W / 2f + 1.4f + i * (W - 2.8f) / 5f, 0, back - 0.7f), i * 67f, 1.4f, "Flame", new Tint(new Color(1f, 0.7f, 0.3f), 0.8f));
                    break;
                case 5: // Myth: beast statues on plinths and floating books
                    foreach (var p in corners)
                        Solid(Model(room, "Room/BeastStatue", p, p.x > 0f ? -90f : 90f, 1f, "Glow", new Tint(new Color(1f, 0.95f, 0.6f), 0.6f)));
                    for (int i = 0; i < 6; i++)
                    {
                        var book = Model(room, "Room/Tome", new Vector3(R(-W / 2f + 2, W / 2f - 2), R(3.5f, 5.5f), R(-D / 2f + 2, D / 2f - 2)), Quaternion.Euler(R(-20, 20), R(0, 360), R(-20, 20)), Vector3.one * 0.8f,
                            "Paint", new Color(0.3f, 0.42f, 0.9f));
                        book.name = "FloatingBook";
                        book.isStatic = false;
                    }
                    break;
                default: // Balance: sand round the carpet, pyramids, hourglass
                    var sand = PMat("Sand", new Color(0.9f, 0.78f, 0.52f), 8f);
                    ClassroomSand(room, W, D, sand);
                    foreach (var p in corners) Solid(Model(room, "Room/SandTemple", p, p.x > 0f ? -90f : 90f));
                    Solid(Model(room, "Room/GiantHourglass", new Vector3(0, 0, back - 0.9f), 0f, 1f, "Glow", new Tint(Color.Lerp(col, Color.white, 0.2f), 0.3f)));
                    break;
            }
        }

        // ------------------------------------------------------------ pieces

        private static void HallSign(Transform root, Vector3 pos, float yaw, string text, Material gold)
        {
            // Readable from the hall: the canvas' +Z points the way the viewer looks.
            Quaternion rot = Quaternion.Euler(0, yaw, 0);
                        var t = WorldText(root, "SignText", pos, rot, new Vector2(1000, 200), 0.004f, text, 70);
            t.color = new Color(1f, 0.85f, 0.4f);
            DressSign(t, 1050f, 220f);
        }

        private const float WallThick = 0.4f;

        private static List<Vector2> Segments(float a, float b, float[] gaps, float gapW)
        {
            var list = new List<Vector2>();
            var sorted = new List<float>(gaps);
            sorted.Sort();
            float start = a;
            foreach (float g in sorted)
            {
                if (g - gapW / 2f > start) list.Add(new Vector2(start, g - gapW / 2f));
                start = g + gapW / 2f;
            }
            if (b > start) list.Add(new Vector2(start, b));
            return list;
        }

        private static void PointLight(Transform parent, Vector3 pos, Color c, float range, float intensity)
        {
            var l = Child(parent, "Light", pos).gameObject.AddComponent<Light>();
            l.type = LightType.Point;
            // Per-vertex (Gouraud) like a PS1: the PSX shader lights its vertices with the four nearest of these.
            l.renderMode = LightRenderMode.ForceVertex;
            l.color = c;
            l.range = range;
            l.intensity = intensity;
        }

        // ------------------------------------------------------------ quests

        /// <summary>Each professor's camera shots (by School), so the school quests' dialogue is filmed in their hall too.</summary>
        private static readonly Transform[][] ProfessorShots = new Transform[7][];

        /// <summary>Quest manager, NPC talk relays, doors and the quest cutscenes (filmed in the real rooms).</summary>
        private static List<UdonSharpBehaviour> BuildQuests(Transform systems, Interior info, CutscenePlayer player, PlayerState playerState,
            PlayerHUD hud, Transform hubRoot, SpellTrainer trainer, InteractionMenu menu, Transform arenaPad, HubLayout hub)
        {
            bool outdoor = info.outdoorSchools;
            var list = new List<UdonSharpBehaviour>();
            var qm = UdonSharpUndo.AddComponent<QuestManager>(Child(systems, "QuestManager", Vector3.zero).gameObject);
            qm.playerState = playerState;
            qm.cutscenePlayer = player;
            qm.hud = hud;
            qm.schoolNames = (string[])SchoolLabels.Clone();
            qm.professorNames = (string[])ProfessorNames.Clone();
            // Quest tables. Steps are flattened as quest * MAX_STEPS + step; {professor} / {school} are filled in at runtime.
            int MS = QuestManager.MAX_STEPS;
            qm.questTitles = new[] { "The Prophecy", "Trial of the School" };
            qm.questDescriptions = new[]
            {
                "Headmaster Greymantle says an old prophecy foretold your arrival. The Starfall Crystal is fading, and Morvane the Hollow King "
                + "stirs in the north. Before you can help, you must meet the professor of your chosen school.",
                "You have grown strong enough for your school's trial. Prove yourself in battle and your professor will teach you "
                + "a spell that is never taught in the classroom.",
            };
            qm.questRewards = new[] { "100 XP, 50 gold", "Your school's trial spell (level " + QuestManager.TRIAL_LEVEL + ")" };
            qm.questXp = new[] { 100, 400 };
            qm.questGold = new[] { 50, 200 };
            qm.questItems = new[] { 0, 0 };
            qm.questSpells = new[] { 0, QuestManager.SPELL_OWN_SCHOOL_QUEST };
            qm.questPrereqs = new[] { -1, 0 };
            qm.questMinLevels = new[] { 1, QuestManager.TRIAL_LEVEL };
            qm.questSchools = new[] { -1, -1 };
            qm.questAutoStart = new[] { 1, 1 };
            qm.questGivers = new[] { QuestManager.NPC_HEADMASTER, QuestManager.NPC_OWN_PROFESSOR };
            qm.questStepCounts = new[] { 2, 3 };
            int nq = qm.questTitles.Length;
            qm.stepTypes = new int[nq * MS];
            qm.stepParams = new int[nq * MS];
            qm.stepCounts = new int[nq * MS];
            qm.stepTexts = new string[nq * MS];
            qm.stepTargetNames = new string[nq * MS];
            qm.stepTargets = new Transform[nq * MS];
            for (int i = 0; i < nq * MS; i++) { qm.stepCounts[i] = 1; qm.stepTexts[i] = ""; qm.stepTargetNames[i] = ""; }
            SetStep(qm, 0, 0, QuestManager.STEP_TALK, QuestManager.NPC_OWN_PROFESSOR, 1,
                outdoor ? "Find {professor} at the School of {school} in the castle grounds" : "Find {professor} in the {school} classroom (Hall of Schools)", "{professor}", null);
            SetStep(qm, 0, 1, QuestManager.STEP_TALK, QuestManager.NPC_HEADMASTER, 1, "Return to Headmaster Greymantle's office", "Headmaster Greymantle", null);
            SetStep(qm, 1, 0, QuestManager.STEP_TALK, QuestManager.NPC_OWN_PROFESSOR, 1, "Speak with {professor} about your trial", "{professor}", null);
            SetStep(qm, 1, 1, QuestManager.STEP_BOSS, 1, 1, outdoor ? "Defeat Gloomfang the Warden in the arena (Training Grounds)" : "Defeat Gloomfang the Warden in the arena (Training Yard)",
                "Arena teleporter", arenaPad);
            SetStep(qm, 1, 2, QuestManager.STEP_TALK, QuestManager.NPC_OWN_PROFESSOR, 1, "Return to {professor}", "{professor}", null);
            qm.professorTargets = (Transform[])info.professors.Clone();
            qm.headmasterTarget = info.headmaster;
            list.Add(qm);

            var sets = Child(systems, "QuestCutscenes", Vector3.zero);
            qm.professorCutscenes = new Cutscene[7];
            for (int s = 0; s < 7; s++)
            {
                Transform room = info.classrooms[s];
                Vector3 face = info.professors[s].localPosition + new Vector3(0, 2f, 0);
                float back = face.z;
                var shots = new[]
                {
                    Shot(room, "ShotWide", new Vector3(-4f, 3f, back - 6.5f), face + new Vector3(0, -0.4f, 0)),
                    Shot(room, "ShotMedium", new Vector3(1.4f, 2.1f, back - 4.6f), face),
                    Shot(room, "ShotClose", new Vector3(0, 2.05f, back - 3.4f), face),
                };
                ProfessorShots[s] = shots;
                var cs = MakeCutscene(sets, "Professor" + SchoolLabels[s], ProfessorNames[s], ProfessorLines(s), "prof_" + SchoolLabels[s].ToLowerInvariant(), shots);
                cs.onFinished = qm;
                cs.onFinishedEvent = nameof(QuestManager.OnProfessorFinished);
                qm.professorCutscenes[s] = cs;
                list.Add(cs);
                list.Add(Interactions(info.professors[s].gameObject, ProfessorNames[s], menu,
                    new[] { "Talk", "Learn Spells" },
                    new UdonSharpBehaviour[] { qm, trainer },
                    new[] { "Talk" + SchoolLabels[s], "Open" + SchoolLabels[s] }));
            }

            Transform[] officeShots = OfficeShots(info);
            // New recordings of the current lines go in as hm_report_w1_00... / hm_hint_w1_00 (see the World 1 voice script);
            // until then the old recordings play for the lines that haven't changed.
            bool newReport = outdoor && File.Exists(VoiceDir + "/hm_report_w1_00.wav");
            qm.headmasterReport = MakeCutscene(sets, "HeadmasterReport", "Headmaster Greymantle", outdoor ? ReportLinesOutdoor : ReportLines,
                newReport ? "hm_report_w1" : "hm_report", officeShots);
            if (!newReport)
            {
                if (outdoor) Unvoice(qm.headmasterReport, 2);
                Unvoice(qm.headmasterReport, 1); // reworded for the Dominion (the recording has the old line)
            }
            qm.headmasterReport.onFinished = qm;
            qm.headmasterReport.onFinishedEvent = nameof(QuestManager.OnHeadmasterFinished);
            bool newHint = outdoor && File.Exists(VoiceDir + "/hm_hint_w1_00.wav");
            qm.headmasterHint = MakeCutscene(sets, "HeadmasterHint", "Headmaster Greymantle", outdoor ? HintLinesOutdoor : HintLines,
                newHint ? "hm_hint_w1" : "hm_hint", new[] { officeShots[1] });
            if (outdoor && !newHint) Unvoice(qm.headmasterHint, 0);
            qm.headmasterHint.onFinished = qm;
            qm.headmasterHint.onFinishedEvent = nameof(QuestManager.OnHeadmasterFinished);
            qm.headmasterIdle = MakeCutscene(sets, "HeadmasterIdle", "Headmaster Greymantle", IdleLines, "hm_idle", new[] { officeShots[2] });
            qm.headmasterIdle.onFinished = qm;
            qm.headmasterIdle.onFinishedEvent = nameof(QuestManager.OnHeadmasterFinished);
            list.Add(qm.headmasterReport);
            list.Add(qm.headmasterHint);
            list.Add(qm.headmasterIdle);
            list.Add(Relay(info.headmaster.gameObject, qm, nameof(QuestManager.TalkHeadmaster)));

            // Doors: hall (or office) -> castle grounds in front of the keep, keep door -> hall (or office).
            Transform keepFront = Child(hubRoot, "KeepFrontSpawn", hub.keepFrontPos);
            keepFront.localRotation = Quaternion.LookRotation(hub.keepOut);
            var exit = UdonSharpUndo.AddComponent<TeleportHelper>(info.exitDoor.gameObject);
            exit.defaultTarget = keepFront;
            list.Add(exit);

            // (The keep's door itself is part of its front: this is what you click.)
            var keepDoor = SolidBox(hubRoot, "KeepEntrance", hub.keepDoorPos, new Vector3(4f, 5f, 0.4f), Quaternion.LookRotation(hub.keepOut));
            var enter = UdonSharpUndo.AddComponent<TeleportHelper>(keepDoor);
            enter.defaultTarget = info.hallEntry;
            list.Add(enter);
            WorldText(hubRoot, "KeepEntranceLabel", hub.keepDoorPos + new Vector3(0, 3.1f, 0) + hub.keepOut * 0.15f, Quaternion.LookRotation(-hub.keepOut), new Vector2(1200, 160), 0.004f,
                hub.keepLabel, 70).color = new Color(1f, 0.85f, 0.4f);
            return list;
        }

        private static void SetStep(QuestManager qm, int quest, int step, int type, int param, int count, string text, string targetName, Transform target)
        {
            int i = quest * QuestManager.MAX_STEPS + step;
            qm.questStepCounts[quest] = Mathf.Max(qm.questStepCounts[quest], step + 1);
            qm.stepTypes[i] = type;
            qm.stepParams[i] = param;
            qm.stepCounts[i] = count;
            qm.stepTexts[i] = text;
            qm.stepTargetNames[i] = targetName;
            qm.stepTargets[i] = target;
        }

        private static Transform[] OfficeShots(Interior info)
        {
            Transform office = info.office;
            Vector3 face = info.headmaster.localPosition + new Vector3(0, 2f, 0);
            return new[]
            {
                Shot(office, "ShotWide", new Vector3(4.5f, 3f, -0.5f), face + new Vector3(0, -0.4f, 0)),
                Shot(office, "ShotMedium", new Vector3(-1.1f, 2.0f, -0.4f), face),
                Shot(office, "ShotClose", new Vector3(0, 2.05f, -1.9f), face),
                Shot(office, "ShotCloseLow", new Vector3(0.6f, 1.6f, -2.0f), face),
            };
        }

        private static EventRelay Relay(GameObject go, UdonSharpBehaviour target, string eventName)
        {
            var relay = UdonSharpUndo.AddComponent<EventRelay>(go);
            relay.target = target;
            relay.eventName = eventName;
            UdonBehaviour backing = UdonSharpEditorUtility.GetBackingUdonBehaviour(relay);
            if (backing != null) backing.interactText = "Talk";
            return relay;
        }
    }
}
