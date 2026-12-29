using System.Collections.Generic;
using System.IO;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor;
using UnityEngine;
using VRC.Udon;

namespace WizardsVRC.EditorTools
{
    // The Headmaster's tower inside (a set of its own, far off to the side): his study and the portal room under it, and the
    // first quests with their cutscenes. The professors teach in their halls in the castle (HubStarfall.cs).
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


        // (Lines that differ from the recorded voice clips play without voice: see Unvoice.)
        private static readonly string[] ReportLines =
        {
            "You found your professor. Good! The castle already feels a little brighter with you in it.",
            "Study hard. Morvane's shadow grows, and I fear something stands behind him. The Starfall Crystal needs a champion.",
            "Take this for your journey. Before you set foot outside the walls, find Gatekeeper Bramwell by the Starfall fountain. He will show you the castle.",
        };
        private static readonly string[] HintLines = { "Your professor waits at their school's hall in the castle grounds. Follow the guide arrow outside!" };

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
            var info = new Interior();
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
            info.hallEntry = Child(root, "HallEntry", new Vector3(0, 0.05f, -3f));   // (clear of the door, which is 1.5 m deep)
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

        // ------------------------------------------------------------ pieces

        private static void HallSign(Transform root, Vector3 pos, float yaw, string text, Material gold)
        {
            // Readable from the hall: the canvas' +Z points the way the viewer looks.
            Quaternion rot = Quaternion.Euler(0, yaw, 0);
                        var t = WorldText(root, "SignText", pos, rot, new Vector2(1000, 200), 0.004f, text, 70);
            t.color = new Color(1f, 0.85f, 0.4f);
            DressSign(t, 1050f, 220f);
        }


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
        /// <summary>...and the Headmaster's, in his study.</summary>
        private static Transform[] HeadmasterShots;
        private const string HeadmasterName = "Headmaster Greymantle";

        /// <summary>Quest manager, NPC talk relays, doors and the quest cutscenes (filmed in the real rooms).</summary>
        private static List<UdonSharpBehaviour> BuildQuests(Transform systems, Interior info, CutscenePlayer player, PlayerState playerState,
            PlayerHUD hud, Transform hubRoot, SpellTrainer trainer, InteractionMenu menu, Transform arenaPad, HubLayout hub)
        {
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
                "Find {professor} at the School of {school} in the castle grounds", "{professor}", null);
            SetStep(qm, 0, 1, QuestManager.STEP_TALK, QuestManager.NPC_HEADMASTER, 1, "Return to Headmaster Greymantle's office", "Headmaster Greymantle", null);
            SetStep(qm, 1, 0, QuestManager.STEP_TALK, QuestManager.NPC_OWN_PROFESSOR, 1, "Speak with {professor} about your trial", "{professor}", null);
            SetStep(qm, 1, 1, QuestManager.STEP_BOSS, 1, 1, "Defeat Gloomfang the Warden beyond the Trial Gate in the training yard",
                "The Trial Gate", arenaPad);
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

            Transform[] officeShots = HeadmasterShots = OfficeShots(info);
            // New recordings of the current lines go in as hm_report_w1_00... / hm_hint_w1_00 (see the World 1 voice script);
            // until then the old recordings play for the lines that haven't changed.
            bool newReport = File.Exists(VoiceDir + "/hm_report_w1_00.wav");
            qm.headmasterReport = MakeCutscene(sets, "HeadmasterReport", "Headmaster Greymantle", ReportLines,
                newReport ? "hm_report_w1" : "hm_report", officeShots);
            if (!newReport)
            {
                Unvoice(qm.headmasterReport, 2);
                Unvoice(qm.headmasterReport, 1); // reworded for the Dominion (the recording has the old line)
            }
            qm.headmasterReport.onFinished = qm;
            qm.headmasterReport.onFinishedEvent = nameof(QuestManager.OnHeadmasterFinished);
            bool newHint = File.Exists(VoiceDir + "/hm_hint_w1_00.wav");
            qm.headmasterHint = MakeCutscene(sets, "HeadmasterHint", "Headmaster Greymantle", HintLines,
                newHint ? "hm_hint_w1" : "hm_hint", new[] { officeShots[1] });
            if (!newHint) Unvoice(qm.headmasterHint, 0);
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
