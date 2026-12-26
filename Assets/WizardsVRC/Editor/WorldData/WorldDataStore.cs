using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools.WorldData
{
    /// <summary>
    /// Finds the world data assets in <see cref="Folder"/>, creating the defaults the first time. Everything you author
    /// (monsters, questlines, zones) lives there as text assets, so commit that folder (with its .meta files) to keep
    /// your work between versions. Scene rebuilds never touch it.
    /// </summary>
    public static class WorldDataStore
    {
        public const string Folder = "Assets/WizardsVRC/WorldData";
        public const string MonstersPath = Folder + "/Monsters.asset";

        public class Data
        {
            public MonsterCatalog monsters;
            public List<Questline> questlines = new List<Questline>();
            public List<ZoneDefinition> zones = new List<ZoneDefinition>();
            public List<WorldArc> worlds = new List<WorldArc>();
        }

        /// <summary>Loads everything (creating the default assets if the folder has none) .</summary>
        public static Data Load()
        {
            EnsureDefaults();
            var data = new Data();
            data.monsters = AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath);
            if (data.monsters == null) data.monsters = FindFirst<MonsterCatalog>();
            data.questlines = FindAll<Questline>();
            data.zones = FindAll<ZoneDefinition>();
            data.zones.Sort((a, b) => string.CompareOrdinal(a.zoneKey, b.zoneKey));
            data.questlines.Sort((a, b) => string.CompareOrdinal(a.name, b.name));
            data.worlds = FindAll<WorldArc>();
            data.worlds.Sort((a, b) => a.order != b.order ? a.order.CompareTo(b.order) : string.CompareOrdinal(a.name, b.name));
            return data;
        }

        [MenuItem("WizardsVRC/World Data/Open World Data Folder")]
        public static void OpenFolder()
        {
            EnsureDefaults();
            var folder = AssetDatabase.LoadAssetAtPath<Object>(Folder);
            Selection.activeObject = folder;
            EditorGUIUtility.PingObject(folder);
        }

        [MenuItem("WizardsVRC/World Data/Validate World Data")]
        public static void ValidateMenu()
        {
            var data = Load();
            var report = WorldValidator.ValidateAll(data, WorldValidator.KnownCards());
            report.Log();
            EditorUtility.DisplayDialog("World Data", report.Summary(), "OK");
        }

        [MenuItem("WizardsVRC/World Data/New Zone")]
        public static void NewZone() { CreateNew<ZoneDefinition>("Zone_New", z => { z.zoneKey = "NewZone"; z.displayName = "New Zone"; z.height = NextFreeHeight(); z.map = WorldDefaults.StarterMap; }); }

        [MenuItem("WizardsVRC/World Data/New Questline")]
        public static void NewQuestline() { CreateNew<Questline>("Questline_New", q => { }); }

        [MenuItem("WizardsVRC/World Data/New World")]
        public static void NewWorld()
        {
            int order = 1;
            foreach (var w in FindAll<WorldArc>()) order = Mathf.Max(order, w.order + 1);
            CreateNew<WorldArc>("World_New", w => { w.order = order; w.displayName = "World " + order; });
        }

        /// <summary>Bumped when the defaults gain content that older folders should receive once (see Upgrade).</summary>
        public const int CurrentVersion = 45;
        public const string VersionPath = Folder + "/WorldDataVersion.txt";

        /// <summary>
        /// Creates the default assets (from the game's original content) the first time, and upgrades a folder made by an
        /// older version once (adding the castle hub, Sunpetal Gardens and the tutorial quests) without touching your edits.
        /// </summary>
        public static void EnsureDefaults()
        {
            if (!AssetDatabase.IsValidFolder(Folder))
            {
                // CreateFolder registers the folder with the AssetDatabase straight away (a plain directory may not be).
                if (Directory.Exists(Folder)) AssetDatabase.Refresh();
                else AssetDatabase.CreateFolder("Assets/WizardsVRC", "WorldData");
            }
            bool hadData = FindAll<ZoneDefinition>().Count > 0 || FindAll<Questline>().Count > 0;
            bool created = false;
            if (AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath) == null && FindFirst<MonsterCatalog>() == null)
            {
                var m = ScriptableObject.CreateInstance<MonsterCatalog>();
                WorldDefaults.FillMonsters(m);
                AssetDatabase.CreateAsset(m, MonstersPath);
                created = true;
            }
            if (FindAll<ZoneDefinition>().Count == 0)
            {
                CreateZone("Zone_StarfallCastle", WorldDefaults.FillStarfallCastle);
                CreateZone("Zone_SunpetalGardens", WorldDefaults.FillSunpetalGardens);
                CreateZone("Zone_LanternRow", WorldDefaults.FillLanternRow);
                foreach (var nz in World1Zones) CreateZone(nz.file, nz.fill);
                foreach (var nz in World2Zones) CreateZone(nz.file, nz.fill);
                foreach (var nz in World3Zones) CreateZone(nz.file, nz.fill);
                created = true;
            }
            if (FindAll<Questline>().Count == 0)
            {
                CreateQuestline("Questline_Tutorial", WorldDefaults.FillTutorialQuests);
                CreateQuestline("Questline_SunpetalGardens", WorldDefaults.FillGardenQuests);
                CreateQuestline("Questline_LanternRow", WorldDefaults.FillLanternRowQuests);
                CreateQuestline("Questline_World1Finale", WorldDefaults.FillWorld1Finale);
                foreach (var nq in World1Questlines) CreateQuestline(nq.file, nq.fill);
                foreach (var nq in World2Questlines) CreateQuestline(nq.file, nq.fill);
                CreateQuestline("Questline_World2Finale", WorldDefaults.FillWorld2Finale);
                CreateQuestline("Questline_SchoolQuests", WorldDefaults.FillSchoolQuests);
                foreach (var nq in World3Questlines) CreateQuestline(nq.file, nq.fill);
                CreateQuestline("Questline_World3Finale", WorldDefaults.FillWorld3Finale);
                created = true;
            }
            if (FindAll<WorldArc>().Count == 0 && !hadData)
            {
                CreateWorld1();
                CreateWorld2();
                CreateWorld3();
                created = true;
            }
            int version = ReadVersion();
            if (hadData && version < CurrentVersion)
            {
                Upgrade(version);
                created = true;
            }
            if (version < CurrentVersion) WriteVersion(CurrentVersion);
            if (created)
            {
                AssetDatabase.SaveAssets();
                Debug.Log("[WizardsVRC] Created/updated default world data in " + Folder + ". Commit this folder to keep your edits.");
            }
        }

        private static void CreateZone(string file, System.Action<ZoneDefinition> fill)
        {
            var z = ScriptableObject.CreateInstance<ZoneDefinition>();
            fill(z);
            // A street with a layout of its own in WorldData/Streets is built from that; the map painted in it is what it was before.
            if (!z.isHub && !z.isTown && string.IsNullOrEmpty(z.hubPaper) && File.Exists(StreetMap.Folder + "/" + z.zoneKey + ".txt")) z.hubPaper = z.zoneKey;
            AssetDatabase.CreateAsset(z, AssetDatabase.GenerateUniqueAssetPath(Folder + "/" + file + ".asset"));
        }

        private static void CreateQuestline(string file, System.Action<Questline> fill)
        {
            var q = ScriptableObject.CreateInstance<Questline>();
            fill(q);
            AssetDatabase.CreateAsset(q, AssetDatabase.GenerateUniqueAssetPath(Folder + "/" + file + ".asset"));
        }

        private static int ReadVersion()
        {
            try { return File.Exists(VersionPath) ? int.Parse(File.ReadAllText(VersionPath).Trim()) : 1; }
            catch (System.Exception) { return 1; }
        }

        private static void WriteVersion(int v)
        {
            File.WriteAllText(VersionPath, v + "\n");
            AssetDatabase.ImportAsset(VersionPath);
        }

        /// <summary>
        /// One-time upgrade of a folder made by an older version. Adds what's missing (by zone key, quest save id and
        /// monster id) and only changes values that still hold the old defaults, so nothing you edited is overwritten.
        /// </summary>
        private static void Upgrade(int from)
        {
            if (from < 2) UpgradeTo2();
            if (from < 3) UpgradeTo3();
            if (from < 4) UpgradeTo4();
            if (from < 5) UpgradeTo5();
            if (from < 6) UpgradeTo6();
            if (from < 7) UpgradeTo7();
            if (from < 8) UpgradeTo8();
            if (from < 9) UpgradeTo9();
            if (from < 10) UpgradeTo10();
            if (from < 11) UpgradeTo11();
            if (from < 12) UpgradeTo12();
            if (from < 13) UpgradeTo13();
            if (from < 14) UpgradeTo14();
            if (from < 15) UpgradeTo15();
            if (from < 16) UpgradeTo16();
            if (from < 17) UpgradeTo17();
            if (from < 18) UpgradeTo18();
            if (from < 19) UpgradeTo19();
            if (from < 20) UpgradeTo20();
            if (from < 21) UpgradeTo21();
            if (from < 22) UpgradeTo22();
            if (from < 23) UpgradeTo23();
            if (from < 24) UpgradeTo24();
            if (from < 25) UpgradeTo25();
            if (from < 26) UpgradeTo26();
            if (from < 27) UpgradeTo27();
            if (from < 28) UpgradeTo28();
            if (from < 29) UpgradeTo29();
            if (from < 30) UpgradeTo30();
            if (from < 31) UpgradeTo31();
            if (from < 32) UpgradeTo32();
            if (from < 33) UpgradeTo33();
            if (from < 34) UpgradeTo34();
            if (from < 35) UpgradeTo35();
            if (from < 36) UpgradeTo36();
            if (from < 37) UpgradeTo37();
            if (from < 38) UpgradeTo38();
            if (from < 39) UpgradeTo39();
            if (from < 40) UpgradeTo40();
            if (from < 41) UpgradeTo41();
            if (from < 42) UpgradeTo42();
            if (from < 43) UpgradeTo43();
            if (from < 44) LayOutStreets(1, 44);
            if (from < 45) LayOutStreets(2, 45);
        }

        /// <summary>A zone as it's shipped (not an asset: only to compare with), or null if there's no such one.</summary>
        private static ZoneDefinition DefaultZone(string key)
        {
            var fills = new List<System.Action<ZoneDefinition>> { WorldDefaults.FillSunpetalGardens, WorldDefaults.FillLanternRow };
            foreach (var nz in World1Zones) fills.Add(nz.fill);
            foreach (var nz in World2Zones) fills.Add(nz.fill);
            foreach (var nz in World3Zones) fills.Add(nz.fill);
            foreach (var fill in fills)
            {
                var z = ScriptableObject.CreateInstance<ZoneDefinition>();
                fill(z);
                if (z.zoneKey == key) return z;
            }
            return null;
        }

        /// <summary>
        /// v44 (World 1) and v45 (World 2): the streets laid out free of the grid: roads that wind and climb, squares, courts, stairs
        /// and bridges, modelled in Blender (each zone's Hub Paper names its layout; what's painted in its map isn't built any more).
        /// Enemies walk on dead flat roads only, with room for a duelling ring anywhere along their beat. For everybody; a street that
        /// had been edited is kept, as text, in WorldData/Backup. Its people, quest things, fights and colours stay as they are.
        /// </summary>
        private static void LayOutStreets(int world, int version)
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || z.world != world || z.isHub || z.isTown || !string.IsNullOrEmpty(z.hubPaper)) continue;
                if (!File.Exists(StreetMap.Folder + "/" + z.zoneKey + ".txt")) continue;          // (a zone of your own)
                var was = DefaultZone(z.zoneKey);
                bool edited = was == null || Normalize(z.map) != Normalize(was.map) || Normalize(z.heightMap) != Normalize(was.heightMap);
                string kept = edited ? KeepCopy(z, "v" + (version - 1)) : null;
                z.hubPaper = z.zoneKey;
                EditorUtility.SetDirty(z);
                Debug.Log("[WizardsVRC] Upgraded world data (v" + version + "): " + z.displayName + " is laid out anew, free of the grid." +
                          (kept == null ? "" : " Yours had been edited: what it was is kept in " + kept + ". To build it again from its map, empty its Hub Paper."));
            }
        }

        /// <summary>
        /// v43: Bigdig modelled in Blender: a goblin town of cogs in the shaft of its own mine, with private rooms round the shaft's
        /// lip (Hub Paper "Bigdig"; the zone's map now only says where things are). For everybody, like v42's: if the town's map had
        /// been edited, what it was is kept, as text, in WorldData/Backup. Its people, quest things and gates stay as they are.
        /// </summary>
        private static void UpgradeTo43()
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || !z.isTown || z.zoneKey != "Bigdig" || !string.IsNullOrEmpty(z.hubPaper)) continue;
                bool edited = RowsHash(Normalize(z.map).Split('\n')) != 1343261546u || Normalize(z.heightMap).Length > 0;
                string kept = edited ? KeepCopy(z, "v42") : null;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                WorldDefaults.FillBigdig(fresh);
                z.map = fresh.map;
                z.heightMap = fresh.heightMap;
                z.heightStep = fresh.heightStep;
                z.cellSize = fresh.cellSize;
                z.hubPaper = fresh.hubPaper;
                z.hazeStart = fresh.hazeStart;
                z.hazeEnd = fresh.hazeEnd;
                EditorUtility.SetDirty(z);
                Debug.Log("[WizardsVRC] Upgraded world data (v43): " + z.displayName + " is the new town in the shaft, modelled in Blender, with private rooms round its rim." +
                          (kept == null ? "" : " Yours had been edited: what it was is kept in " + kept + "."));
            }
        }

        /// <summary>
        /// v42: you arrive at Starfall Castle on its north side, under the keep, looking south into the sun, with the key desk of
        /// the dorms beside you; the castle's new map says so. And the new castle and the new Archrock are for everybody now: v40
        /// and v41 left a hub alone if its old map had been edited, so a project like that never saw either. It gets them here.
        /// Whatever was different is kept, as text, in WorldData/Backup.
        /// </summary>
        private static void UpgradeTo42()
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null) continue;
                bool castle = z.isHub && z.zoneKey == "StarfallCastle", town = z.isTown && z.zoneKey == "Archrock";
                if (!castle && !town) continue;
                bool had = !string.IsNullOrEmpty(z.hubPaper);
                if (town && had) continue;
                if (castle && had && z.hubPaper != "Starfall") continue;           // (a castle laid out by somebody else)
                bool edited = !had || RowsHash(Normalize(z.map).Split('\n')) != 673768380u || RowsHash(Normalize(z.heightMap).Split('\n')) != 1659175994u;
                string kept = edited ? KeepCopy(z, "v41") : null;
                if (castle) ApplyDefaultHubLayout(z); else ApplyArchrock(z);
                Debug.Log("[WizardsVRC] Upgraded world data (v42): " + z.displayName + (castle ? ": you arrive under the keep now, facing the sun, beside the dorms' key desk." : " is the new canyon town, modelled in Blender.") +
                          (kept == null ? "" : " Yours had been edited: what it was is kept in " + kept + "."));
            }
        }

        /// <summary>A zone as it is now, as text (so it isn't taken for a zone itself): its settings, map and heights. Returns where.</summary>
        private static string KeepCopy(ZoneDefinition z, string tag)
        {
            string dir = Folder + "/Backup", path = dir + "/" + z.zoneKey + "_" + tag + ".txt";
            Directory.CreateDirectory(dir);
            for (int n = 2; File.Exists(path); n++) path = dir + "/" + z.zoneKey + "_" + tag + "_" + n + ".txt";
            File.WriteAllText(path, "Map\n\n" + z.map + "\n\nHeights\n\n" + z.heightMap + "\n\nEverything\n\n" + EditorJsonUtility.ToJson(z, true));
            AssetDatabase.ImportAsset(path);
            return path;
        }

        /// <summary>
        /// v41: Archrock modelled in Blender: a canyon town on three storeys round a stranded steamer, with private rooms in its
        /// cliffs (Hub Paper "Archrock"; the zone's map now only says where things are). Only if the town still has exactly the
        /// map it shipped with; its people, quest things and gates keep whatever has been changed about them.
        /// </summary>
        private static void UpgradeTo41()
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || z.zoneKey != "Archrock" || !z.isTown || !string.IsNullOrEmpty(z.hubPaper)) continue;
                if (Normalize(z.map) != Normalize(WorldDefaults.ArchrockMapV23) || !string.IsNullOrEmpty(z.heightMap))
                {
                    Debug.Log("[WizardsVRC] Your " + z.displayName + " has been edited, so the new canyon town wasn't applied and yours is still built from its map. To have " +
                              "the new one, set Hub Paper to Archrock, Height to 2900 and Height Step to 2.5, and paste in WorldDefaults.ArchrockMapV41 and ArchrockHeightsV41.");
                    continue;
                }
                ApplyArchrock(z);
                Debug.Log("[WizardsVRC] Upgraded world data (v41): " + z.displayName + " is the new canyon town, modelled in Blender, with private rooms in its cliffs.");
            }
        }

        private static void ApplyArchrock(ZoneDefinition z)
        {
            var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
            WorldDefaults.FillArchrock(fresh);
            z.map = fresh.map;
            z.heightMap = fresh.heightMap;
            z.heightStep = fresh.heightStep;
            z.cellSize = fresh.cellSize;
            z.hubPaper = fresh.hubPaper;
            z.hazeStart = fresh.hazeStart;
            z.hazeEnd = fresh.hazeEnd;
            if (Mathf.Approximately(z.height, 1200f)) z.height = fresh.height;
            EditorUtility.SetDirty(z);
        }

        /// <summary>
        /// v40: the castle modelled in Blender: a hall of welcome, the Commons round the great tree, a theatre, classrooms, shops
        /// and suites round a promenade, treetop walks, and 36 dorm rooms on the sea wall (Hub Paper "Starfall"; the zone's map
        /// now only says where things are). Only if the hub still has exactly the map and heights it shipped with.
        /// </summary>
        private static void UpgradeTo40()
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || !z.isHub || !string.IsNullOrEmpty(z.hubPaper)) continue;
                if (Normalize(z.map) != Normalize(WorldDefaults.HubMapV13) || Normalize(z.heightMap) != Normalize(WorldDefaults.HubHeightsV12))
                {
                    Debug.Log("[WizardsVRC] Your hub (" + z.displayName + ") has been edited, so the new castle wasn't applied and yours is still built from its " +
                              "map. To have the new one, set Hub Paper to Starfall and paste in WorldDefaults.HubMapV14 and HubHeightsV14.");
                    continue;
                }
                ApplyDefaultHubLayout(z);
                Debug.Log("[WizardsVRC] Upgraded world data (v40): " + z.displayName + " is the new castle, modelled in Blender, with dorms round its rim.");
            }
        }

        /// <summary>The hash a dialogue is known by in WorldDefaults.StoryPassV38: FNV-1a over its rows joined by line breaks.</summary>
        private static uint RowsHash(string[] rows)
        {
            uint h = 2166136261u;
            if (rows == null) return h;
            for (int i = 0; i < rows.Length; i++)
            {
                if (i > 0) { h ^= '\n'; h *= 16777619u; }
                foreach (char ch in rows[i] ?? "") { h ^= ch; h *= 16777619u; }
            }
            return h;
        }

        /// <summary>
        /// v38: the story pass (see WorldDefaults.StoryPassV38 and the "WizardsVRC Main Story Remaster"). Nothing about
        /// any quest changes but what is said and shown: 46 Talk steps are re-staged with a cast, 22 more steps and offers
        /// open on their chapter's title card, and twelve bosses get entrance lines. Each is taken only where the saved
        /// rows are still the ones the game shipped with (a boss's entrance lines only where it has none); edited scenes
        /// are left alone and listed in the Console. The new enemy voices join World 1's dialogue-music speakers.
        /// </summary>
        private static void UpgradeTo38()
        {
            // Every default quest as it now is, by save id, and every default zone, by key.
            var fresh = new Dictionary<int, QuestEntry>();
            foreach (System.Action<Questline> fill in new System.Action<Questline>[]
            {
                WorldDefaults.FillTutorialQuests, WorldDefaults.FillGardenQuests, WorldDefaults.FillLanternRowQuests, WorldDefaults.FillWorld1Finale,
                WorldDefaults.FillSmugglersTide, WorldDefaults.FillColdIron, WorldDefaults.FillStarsAndCiphers, WorldDefaults.FillStraightLines,
                WorldDefaults.FillQuietMerchant, WorldDefaults.FillLostName, WorldDefaults.FillHollowKing,
                WorldDefaults.FillDeputized, WorldDefaults.FillStagecoachRobberies, WorldDefaults.FillBoneDry, WorldDefaults.FillLightInTheDark,
                WorldDefaults.FillFullSteam, WorldDefaults.FillWardensTrust, WorldDefaults.FillGhostsOfLonesomeBend, WorldDefaults.FillWorld2Finale,
                WorldDefaults.FillUnderEverything, WorldDefaults.FillCompanyBusiness, WorldDefaults.FillUnionStrong, WorldDefaults.FillSmugglersRun,
                WorldDefaults.FillNeonNights, WorldDefaults.FillDeepSeamsLine, WorldDefaults.FillParley, WorldDefaults.FillAllIn, WorldDefaults.FillWorld3Finale,
            })
            {
                var ql = ScriptableObject.CreateInstance<Questline>();
                fill(ql);
                foreach (var q in ql.quests) if (q != null) fresh[q.saveId] = q;
                Object.DestroyImmediate(ql);
            }
            var was = new HashSet<ulong>();
            var listed = new HashSet<int>();
            uint[,] table = WorldDefaults.StoryPassV38;
            for (int i = 0; i < table.GetLength(0); i++)
            {
                was.Add(((ulong)table[i, 0] << 32) | table[i, 1]);
                listed.Add((int)table[i, 0]);
            }
            int scenes = 0;
            var edited = new List<string>();
            foreach (var ql in FindAll<Questline>())
            {
                if (ql == null || ql.quests == null) continue;
                bool dirty = false;
                foreach (var q in ql.quests)
                {
                    QuestEntry f;
                    if (q == null || !listed.Contains(q.saveId) || !fresh.TryGetValue(q.saveId, out f)) continue;
                    ulong id = (ulong)(uint)q.saveId << 32;
                    int taken = 0, mine = 0;
                    if (f.offerDialogue != null && q.offerDialogue != null && was.Contains(id | RowsHash(q.offerDialogue)))
                    {
                        q.offerDialogue = (string[])f.offerDialogue.Clone();
                        taken++;
                    }
                    for (int i = 0; q.steps != null && f.steps != null && i < q.steps.Count && i < f.steps.Count; i++)
                    {
                        QuestStepEntry st = q.steps[i], fs = f.steps[i];
                        if (st == null || fs == null || st.kind != QuestStepKind.Talk || fs.kind != QuestStepKind.Talk || st.npc != fs.npc || fs.dialogue == null) continue;
                        if (RowsHash(st.dialogue) == RowsHash(fs.dialogue)) continue;      // (already the new rows)
                        if (was.Contains(id | RowsHash(st.dialogue)))
                        {
                            st.dialogue = (string[])fs.dialogue.Clone();
                            taken++;
                        }
                        else mine++;
                    }
                    if (taken > 0) { dirty = true; scenes += taken; }
                    if (mine > 0) edited.Add(q.title);
                }
                if (dirty) EditorUtility.SetDirty(ql);
            }
            // Entrance lines for bosses that have none.
            var zoneFills = new Dictionary<string, System.Action<ZoneDefinition>>
            {
                { "LanternRow", WorldDefaults.FillLanternRow }, { "KilnStreet", WorldDefaults.FillKilnStreet }, { "ThornhollowGrove", WorldDefaults.FillThornhollowGrove },
                { "HollowKeep", WorldDefaults.FillHollowKeep }, { "TumbleweedRow", WorldDefaults.FillTumbleweedRow }, { "CopperbottomMine", WorldDefaults.FillCopperbottomMine },
                { "IronLineRailyard", WorldDefaults.FillIronLineRailyard }, { "LonesomeBend", WorldDefaults.FillLonesomeBend }, { "SprocketRow", WorldDefaults.FillSprocketRow },
                { "Rustworks", WorldDefaults.FillRustworks }, { "FusewickCanals", WorldDefaults.FillFusewickCanals }, { "GlimmerMile", WorldDefaults.FillGlimmerMile },
            };
            int speeches = 0;
            foreach (var z in FindAll<ZoneDefinition>())
            {
                System.Action<ZoneDefinition> fill;
                if (z == null || z.encounters == null || string.IsNullOrEmpty(z.zoneKey) || !zoneFills.TryGetValue(z.zoneKey, out fill)) continue;
                var fz = ScriptableObject.CreateInstance<ZoneDefinition>();
                fill(fz);
                bool dirty = false;
                foreach (var fe in fz.encounters)
                {
                    if (fe == null || fe.introLines == null || fe.introLines.Length == 0) continue;
                    foreach (var e in z.encounters)
                    {
                        if (e == null || e.key != fe.key || (e.introLines != null && e.introLines.Length > 0)) continue;
                        if (e.roster == null || fe.roster == null || e.roster.Count == 0 || e.roster[0] != fe.roster[0]) continue;
                        e.introLines = (string[])fe.introLines.Clone();
                        dirty = true;
                        speeches++;
                    }
                }
                Object.DestroyImmediate(fz);
                if (dirty) EditorUtility.SetDirty(z);
            }
            foreach (var w in FindAll<WorldArc>())
            {
                if (w == null || w.order != 1 || string.IsNullOrEmpty(w.dialogueMusicTrack)) continue;
                if (w.dialogueMusicSpeakers == null) w.dialogueMusicSpeakers = new List<string>();
                foreach (string who in WorldDefaults.StoryPassVoices)
                    if (!w.dialogueMusicSpeakers.Contains(who)) { w.dialogueMusicSpeakers.Add(who); EditorUtility.SetDirty(w); }
            }
            Debug.Log("[WizardsVRC] Upgraded world data (v38): the story pass. " + scenes + " scenes and offers re-staged (chapter cards, a recurring cast, questions, closing voices) and " +
                      speeches + " bosses given entrance lines." + (edited.Count > 0
                          ? " Left alone because their dialogue has been edited: " + string.Join(", ", edited) + " (the new rows are in WorldDefaults and the remaster document)."
                          : ""));
        }

        /// <summary>
        /// v39: the Storm professor is a he, Professor Zephyr Voltwind (was Zephyra). His name is renamed wherever the world
        /// data spells it out (quest text, step labels, and the speaker of his dialogue rows, which names the voice and the
        /// portrait), whether edited or not. Quests find him by school, not by name, so none of them break either way.
        /// </summary>
        private static void UpgradeTo39()
        {
            const string was = "Zephyra Voltwind", now = "Zephyr Voltwind";
            int strings = 0, assets = 0;
            foreach (string guid in AssetDatabase.FindAssets("t:ScriptableObject", new[] { Folder }))
            {
                var asset = AssetDatabase.LoadAssetAtPath<ScriptableObject>(AssetDatabase.GUIDToAssetPath(guid));
                if (asset == null) continue;
                var so = new SerializedObject(asset);
                var it = so.GetIterator();
                int here = 0;
                while (it.Next(true))
                    if (it.propertyType == SerializedPropertyType.String && it.stringValue != null && it.stringValue.Contains(was))
                    {
                        it.stringValue = it.stringValue.Replace(was, now);
                        here++;
                    }
                if (here == 0) continue;
                so.ApplyModifiedPropertiesWithoutUndo();
                EditorUtility.SetDirty(asset);
                strings += here;
                assets++;
            }
            Debug.Log("[WizardsVRC] Upgraded world data (v39): the Storm professor is Professor " + now + " (" + strings + " mentions renamed in " + assets + " assets).");
        }

        /// <summary>
        /// v37: four maps whose ground or water came out wrong when built (each fixed only where it is still as shipped):
        ///   - Coyote Gulch's height map was drawn for an earlier layout: its sunk creek bed was a rectangle that cut
        ///     through the rooms, leaving a ledge one cell wide along two walls, a step across the middle of a third, and
        ///     buildings standing in pits beside the dam plaza. It now follows the rooms.
        ///   - The Deep Seams: one column of the west gallery was two levels (6 m) lower than the rest of it.
        ///   - Tidewatch Docks: the sea stopped one cell short of the map's edge behind a row of buildings, so it was built
        ///     as a pond level with the quay. It reaches the edge again (sunk a step, running out to the horizon), and the
        ///     inner basin lies at the same level.
        ///   - The Fusewick Canals: the canals lay level with the wharves, a film of water over paving. They are sunk a step.
        /// </summary>
        private static void UpgradeTo37()
        {
            var done = new List<string>();
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null) continue;
                uint mapWas = 0u, heightsWas = 0u;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                switch (z.zoneKey)
                {
                    case "CoyoteGulch": WorldDefaults.FillCoyoteGulch(fresh); heightsWas = 0x4BE8F9AEu; break;
                    case "DeepSeams": WorldDefaults.FillDeepSeams(fresh); heightsWas = 0xE0423266u; break;
                    case "TidewatchDocks": WorldDefaults.FillTidewatchDocks(fresh); mapWas = 0x9565CB24u; break;
                    case "FusewickCanals": WorldDefaults.FillFusewickCanals(fresh); break;
                    default: Object.DestroyImmediate(fresh); continue;
                }
                bool changed = false;
                if (mapWas != 0u && MapHash(z.map) == mapWas) { z.map = fresh.map; changed = true; }
                // The new heights fit the shipped map only, and replace only the heights it shipped with (or none).
                bool shippedHeights = heightsWas != 0u ? MapHash(z.heightMap) == heightsWas : Normalize(z.heightMap).Length == 0;
                if (Normalize(z.map) == Normalize(fresh.map) && shippedHeights && Normalize(z.heightMap) != Normalize(fresh.heightMap))
                {
                    z.heightMap = fresh.heightMap;
                    changed = true;
                }
                if (changed)
                {
                    EditorUtility.SetDirty(z);
                    done.Add(z.displayName);
                }
                else if (Normalize(z.map) != Normalize(fresh.map) || Normalize(z.heightMap) != Normalize(fresh.heightMap))
                    Debug.Log("[WizardsVRC] " + z.displayName + "'s map or height map has been edited, so the v37 ground and water fixes were not " +
                              "applied to it (see WorldDefaults for the corrected map).");
                Object.DestroyImmediate(fresh);
            }
            if (done.Count > 0)
                Debug.Log("[WizardsVRC] Upgraded world data (v37): ground and water corrected in " + string.Join(", ", done) + ".");
        }

        /// <summary>
        /// v36: the other dungeons follow the Hollow Keep. Copperbottom Mine, Lonesome Bend (Calloway's drill fortress),
        /// the Deep Seams (the Siphon Works) and Highroller Heights (the Golden Seam Casino) are dungeon zones: each is
        /// entered by a sigil before its tunnel in its town, and the camp, town or street on the way to its old dungeon is
        /// part of it. Their maps are left alone: the Dungeon Start and Gate painted in them now mark the inner part (no
        /// bars, no sigil there). The quest texts that sent you to a sigil at the mine mouth, the trail's end, the seam
        /// mouth or the back lot are reworded (where still unedited).
        /// </summary>
        private static void UpgradeTo36()
        {
            var keys = new List<string> { "CopperbottomMine", "LonesomeBend", "DeepSeams", "HighrollerHeights" };
            var done = new List<string>();
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || !keys.Contains(z.zoneKey) || z.dungeonZone) continue;
                z.dungeonZone = true;
                EditorUtility.SetDirty(z);
                done.Add(z.displayName);
            }
            if (done.Count > 0)
                Debug.Log("[WizardsVRC] Upgraded world data (v36): " + string.Join(", ", done) + " are dungeon zones, entered by the sigil in their town.");
            var texts = WorldDefaults.DungeonZoneTextsV36;
            foreach (var ql in FindAll<Questline>())
            {
                if (ql == null || ql.quests == null) continue;
                bool dirty = false;
                foreach (var q in ql.quests)
                {
                    if (q == null) continue;
                    for (int i = 0; i < texts.GetLength(0); i++)
                    {
                        if (q.description == texts[i, 0]) { q.description = texts[i, 1]; dirty = true; }
                        if (q.steps == null) continue;
                        foreach (var st in q.steps)
                        {
                            if (st == null) continue;
                            if (st.objective == texts[i, 0]) { st.objective = texts[i, 1]; dirty = true; }
                            if (st.dialogue != null)
                                for (int d = 0; d < st.dialogue.Length; d++)
                                    if (st.dialogue[d] == texts[i, 0]) { st.dialogue[d] = texts[i, 1]; dirty = true; }
                        }
                    }
                }
                if (dirty) EditorUtility.SetDirty(ql);
            }
        }

        /// <summary>
        /// v35: the Hollow Keep is a dungeon zone (ZoneDefinition.dungeonZone): the whole zone is the dungeon, entered from
        /// the castle grounds, where its sigil now stands before its barred tunnel, and the party arrives together in
        /// Rhona's courtyard. The sigil, barred gate and start painted in the keep go, with the exit that stood just inside
        /// the gate, if the map is still the v34 default. An edited map keeps its cells: the zone still becomes a dungeon
        /// zone, and the builder ignores the sigil, gate and start painted on it. The quest text that sent you through
        /// the tunnel points at the sigil (where still unedited).
        /// </summary>
        private static void UpgradeTo35()
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || z.zoneKey != "HollowKeep") continue;
                z.dungeonZone = true;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                WorldDefaults.FillHollowKeep(fresh);
                bool current = Normalize(z.map) == Normalize(fresh.map);
                if (!current && MapHash(z.map) == 0x4888FDA8u)
                {
                    z.map = fresh.map;
                    if (z.landmarks != null)
                        z.landmarks.RemoveAll(l => l != null && (l.kind == LandmarkKind.DungeonSigil || l.kind == LandmarkKind.DungeonStart ||
                                                                 l.kind == LandmarkKind.DungeonGate));
                }
                else if (!current)
                    Debug.Log("[WizardsVRC] " + z.displayName + "'s map has been edited, so its cells were left as they are. It is a dungeon zone " +
                              "now all the same: its sigil stands in the castle grounds, and the Dungeon Sigil, Gate and Start painted on its map " +
                              "are ignored (replace them with road when you next edit it; see WorldDefaults.FillHollowKeep).");
                Object.DestroyImmediate(fresh);
                EditorUtility.SetDirty(z);
                Debug.Log("[WizardsVRC] Upgraded world data (v35): " + z.displayName + " is a dungeon zone, entered by the sigil in the castle grounds.");
            }
            // The two quest texts that sent you through the tunnel point at the sigil (where still unedited).
            var texts = WorldDefaults.HollowKeepTextsV35;
            foreach (var ql in FindAll<Questline>())
            {
                if (ql == null || ql.quests == null) continue;
                bool dirty = false;
                foreach (var q in ql.quests)
                {
                    if (q == null) continue;
                    for (int i = 0; i < texts.GetLength(0); i++)
                    {
                        if (q.description == texts[i, 0]) { q.description = texts[i, 1]; dirty = true; }
                        if (q.steps == null) continue;
                        foreach (var st in q.steps)
                            if (st != null && st.objective == texts[i, 0]) { st.objective = texts[i, 1]; dirty = true; }
                    }
                }
                if (dirty) EditorUtility.SetDirty(ql);
            }
        }

        /// <summary>
        /// v34: story scenes are directed (CUTSCENES.md). World 3's parley (the Moot, the Assayer, the silence and the
        /// handshake: quests 154-156), the gangs at the casino door (160) and the finale's last scene (161) gain their
        /// stage directions: a cast standing round the Deepwarden, who each line is said to, cutaways, pauses, a title
        /// card, one question for the player. A Talk step takes them only where its lines are still the old defaults
        /// (the new rows with their directions and tags taken off: WorldDefaults.Undirected); edited scenes are left alone.
        /// </summary>
        private static void UpgradeTo34()
        {
            var fresh = new Dictionary<int, QuestEntry>();
            foreach (System.Action<Questline> fill in new System.Action<Questline>[] { WorldDefaults.FillParley, WorldDefaults.FillWorld3Finale })
            {
                var ql = ScriptableObject.CreateInstance<Questline>();
                fill(ql);
                foreach (var q in ql.quests) if (q != null) fresh[q.saveId] = q;
            }
            int n = 0;
            foreach (var ql in FindAll<Questline>())
            {
                if (ql == null || ql.quests == null) continue;
                bool dirty = false;
                foreach (var q in ql.quests)
                {
                    QuestEntry d;
                    if (q == null || q.steps == null || !fresh.TryGetValue(q.saveId, out d)) continue;
                    for (int i = 0; i < q.steps.Count && i < d.steps.Count; i++)
                    {
                        QuestStepEntry st = q.steps[i], ds = d.steps[i];
                        if (st == null || ds == null || st.dialogue == null || ds.dialogue == null || st.npc != ds.npc) continue;
                        if (SameRows(st.dialogue, ds.dialogue) || !SameRows(st.dialogue, WorldDefaults.Undirected(ds.dialogue))) continue;
                        st.dialogue = (string[])ds.dialogue.Clone();
                        dirty = true;
                        n++;
                    }
                }
                if (dirty) EditorUtility.SetDirty(ql);
            }
            if (n > 0) Debug.Log("[WizardsVRC] Upgraded world data (v34): " + n + " of Bigdig's story scenes are directed (see CUTSCENES.md).");
        }

        private static bool SameRows(string[] a, string[] b)
        {
            if (a == null || b == null || a.Length != b.Length) return false;
            for (int i = 0; i < a.Length; i++) if (a[i] != b[i]) return false;
            return true;
        }

        /// <summary>World 3's town and boroughs (world data v28).</summary>
        private static readonly ZoneDefault[] World3Zones =
        {
            new ZoneDefault { file = "Zone_Bigdig", key = "Bigdig", fill = WorldDefaults.FillBigdig },
            new ZoneDefault { file = "Zone_SprocketRow", key = "SprocketRow", fill = WorldDefaults.FillSprocketRow },
            new ZoneDefault { file = "Zone_Rustworks", key = "Rustworks", fill = WorldDefaults.FillRustworks },
            new ZoneDefault { file = "Zone_FusewickCanals", key = "FusewickCanals", fill = WorldDefaults.FillFusewickCanals },
            new ZoneDefault { file = "Zone_GlimmerMile", key = "GlimmerMile", fill = WorldDefaults.FillGlimmerMile },
            new ZoneDefault { file = "Zone_DeepSeams", key = "DeepSeams", fill = WorldDefaults.FillDeepSeams },
            new ZoneDefault { file = "Zone_HighrollerHeights", key = "HighrollerHeights", fill = WorldDefaults.FillHighrollerHeights },
        };

        /// <summary>World 3's storylines (world data v28), in story order.</summary>
        private static readonly QuestlineDefault[] World3Questlines =
        {
            new QuestlineDefault { file = "Questline_UnderEverything", firstId = 130, fill = WorldDefaults.FillUnderEverything },
            new QuestlineDefault { file = "Questline_CompanyBusiness", firstId = 133, fill = WorldDefaults.FillCompanyBusiness },
            new QuestlineDefault { file = "Questline_UnionStrong", firstId = 137, fill = WorldDefaults.FillUnionStrong },
            new QuestlineDefault { file = "Questline_SmugglersRun", firstId = 141, fill = WorldDefaults.FillSmugglersRun },
            new QuestlineDefault { file = "Questline_NeonNights", firstId = 145, fill = WorldDefaults.FillNeonNights },
            new QuestlineDefault { file = "Questline_DeepSeams", firstId = 149, fill = WorldDefaults.FillDeepSeamsLine },
            new QuestlineDefault { file = "Questline_TheParley", firstId = 153, fill = WorldDefaults.FillParley },
            new QuestlineDefault { file = "Questline_HighrollerHeights", firstId = 157, fill = WorldDefaults.FillAllIn },
            new QuestlineDefault { file = "Questline_OddJobs", firstId = 162, fill = WorldDefaults.FillOddJobs },
            new QuestlineDefault { file = "Questline_LuckyStreak", firstId = 165, fill = WorldDefaults.FillLuckyStreak },
        };

        /// <summary>World 3 (Bigdig) with its goal, storylines and finale.</summary>
        private static void CreateWorld3()
        {
            var storylines = new List<Questline>();
            foreach (var nq in World3Questlines)
            {
                var ql = AssetDatabase.LoadAssetAtPath<Questline>(Folder + "/" + nq.file + ".asset");
                if (ql != null) storylines.Add(ql);
            }
            var w = ScriptableObject.CreateInstance<WorldArc>();
            WorldDefaults.FillWorld3(w, storylines);
            AssetDatabase.CreateAsset(w, AssetDatabase.GenerateUniqueAssetPath(Folder + "/World_Bigdig.asset"));
        }

        /// <summary>
        /// v28: World 3, Bigdig. Adds monsters 60-88, the town of Bigdig and its six boroughs, the ten storylines and the
        /// finale (save ids 130-166, where free) and the Bigdig world arc. Its arch in the portal room opens with Dustwind's
        /// finale (quest 77).
        /// </summary>
        /// <summary>
        /// v31: World 3's Runner Pip and Sludge-Pilot Marla had the same NPC keys as World 1's Pip and Marla the Candlemaker
        /// (so the builder skipped them). They're now RunnerPip and SludgeMarla, in Bigdig and the Fusewick Canals and in
        /// World 3's quests (save ids 130-166).
        /// </summary>
        /// <summary>
        /// v33: World 3's finale moves up to the casino roof: Marshal Brannoch's encounter in Highroller Heights is fought on the
        /// roof of the Golden Seam (Arena = Rooftop; its ring in the high-roller vault becomes the lift up), with his new
        /// opening line about the city below, and quest 161's texts point there (only where they're still the old defaults).
        /// </summary>
        private static void UpgradeTo33()
        {
            int n = 0;
            var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
            WorldDefaults.FillHighrollerHeights(fresh);
            ZoneEncounter freshBrannoch = null;
            foreach (var e in fresh.encounters) if (e != null && e.key == "MarshalBrannoch") freshBrannoch = e;
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || z.zoneKey != "HighrollerHeights" || z.encounters == null || freshBrannoch == null) continue;
                foreach (var e in z.encounters)
                {
                    if (e == null || e.key != "MarshalBrannoch" || !string.IsNullOrEmpty(e.arena)) continue;
                    e.arena = "Rooftop";
                    if (e.introLines != null && e.introLines.Length == freshBrannoch.introLines.Length - 1) e.introLines = freshBrannoch.introLines;
                    EditorUtility.SetDirty(z);
                    n++;
                }
            }
            Object.DestroyImmediate(fresh);
            var finale = WorldDefaults.World3FinaleQuest();
            foreach (var ql in FindAll<Questline>())
            {
                bool dirty = false;
                foreach (var q in ql.quests)
                {
                    if (q == null || q.saveId != 161 || q.steps == null) continue;
                    if (q.description == "With every gang in Bigdig behind you, storm the Golden Seam Casino: the Assayer on the gaming floor, Marshal Brannoch in the high-roller vault, and the Mother Lode beneath.")
                    { q.description = finale.description; dirty = true; }
                    for (int i = 0; i < q.steps.Count && i < finale.steps.Count; i++)
                        if (q.steps[i] != null && q.steps[i].objective == "Defeat Marshal Brannoch, the Iron Wall, in the high-roller vault")
                        { q.steps[i].objective = finale.steps[i].objective; dirty = true; }
                }
                if (dirty) { EditorUtility.SetDirty(ql); n++; }
            }
            if (n > 0) Debug.Log("[WizardsVRC] Upgraded world data (v33): Marshal Brannoch now fights on the Golden Seam's roof.");
        }

        /// <summary>
        /// v32: every street of Worlds 1-3 rebuilt to the level-design checklist: one long winding road that forks but never
        /// loops or comes back to the entrance, fights on the road with clear verges along the walls, no patrol near the
        /// entrance, quest spots reachable without crossing a patrol, 6-8 rings, the boss's tower at the far end, and a
        /// treasure cache (Cache landmark) or quest spot at every dead end; each street's fog and sky a little darker than
        /// the one before it. A street is replaced (map, heights, encounters, landmarks, colour script, the Kraken's bell)
        /// only if its map is still the v31 default; edited maps are left alone and say so.
        /// </summary>
        private static void UpgradeTo32()
        {
            var oldMaps = new Dictionary<string, uint>
            {
                { "SunpetalGardens", 0x303C7205u }, { "LanternRow", 0xC8FD441Du }, { "TidewatchDocks", 0xDB35EAF2u }, { "KilnStreet", 0x7E8D9412u },
                { "ThornhollowGrove", 0xC636B19Du }, { "HollowKeep", 0xE65CEC30u }, { "TumbleweedRow", 0x33B6CCAEu }, { "CoyoteGulch", 0x04B28AF7u },
                { "CopperbottomMine", 0x7C279E9Au }, { "IronLineRailyard", 0xBA569763u }, { "ThunderMesa", 0x3CBB8CFAu }, { "LonesomeBend", 0x8C6CBDDCu },
                { "SprocketRow", 0x235A9C99u }, { "Rustworks", 0x07FA4086u }, { "FusewickCanals", 0x932AD4A2u }, { "GlimmerMile", 0x0FBE596Du },
                { "DeepSeams", 0x74CEB7DAu }, { "HighrollerHeights", 0xB7329211u },
            };
            var fills = new Dictionary<string, System.Action<ZoneDefinition>>
            {
                { "SunpetalGardens", WorldDefaults.FillSunpetalGardens }, { "LanternRow", WorldDefaults.FillLanternRow },
            };
            foreach (var d in World1Zones) fills[d.key] = d.fill;
            foreach (var d in World2Zones) fills[d.key] = d.fill;
            foreach (var d in World3Zones) fills[d.key] = d.fill;
            var report = new List<string>();
            foreach (var z in FindAll<ZoneDefinition>())
            {
                uint old;
                System.Action<ZoneDefinition> fill;
                if (z == null || !oldMaps.TryGetValue(z.zoneKey, out old) || !fills.TryGetValue(z.zoneKey, out fill)) continue;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                fill(fresh);
                bool current = Normalize(z.map) == Normalize(fresh.map);
                if (!current && MapHash(z.map) != old)
                {
                    Debug.Log("[WizardsVRC] " + z.displayName + "'s map has been edited, so its new layout (the level-design checklist) wasn't applied. " +
                              "See WorldDefaults.Fill" + z.zoneKey + ".");
                    Object.DestroyImmediate(fresh);
                    continue;
                }
                z.map = fresh.map;
                z.heightMap = fresh.heightMap;
                z.heightStep = fresh.heightStep;
                z.encounters = fresh.encounters;
                z.landmarks = fresh.landmarks;
                z.fogColor = fresh.fogColor;
                z.skyTopColor = fresh.skyTopColor;
                z.skyHorizonColor = fresh.skyHorizonColor;
                if (z.secretBoss != null && z.secretBoss.enabled && fresh.secretBoss != null && fresh.secretBoss.enabled)
                    z.secretBoss.entranceSymbol = fresh.secretBoss.entranceSymbol;
                Object.DestroyImmediate(fresh);
                EditorUtility.SetDirty(z);
                report.Add(z.displayName);
            }
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data (v32): streets rebuilt to the level-design checklist (" + string.Join(", ", report) + ").");
        }

        private static void UpgradeTo31()
        {
            var rename = new Dictionary<string, string> { { "Pip", "RunnerPip" }, { "Marla", "SludgeMarla" } };
            var zoneOf = new Dictionary<string, string> { { "Pip", "Bigdig" }, { "Marla", "FusewickCanals" } };
            int n = 0;
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || z.npcs == null) continue;
                bool dirty = false;
                foreach (var npc in z.npcs)
                {
                    string to, zone;
                    if (npc == null || !rename.TryGetValue(npc.key ?? "", out to) || !zoneOf.TryGetValue(npc.key, out zone) || z.zoneKey != zone) continue;
                    npc.key = to;
                    dirty = true;
                    n++;
                }
                if (dirty) EditorUtility.SetDirty(z);
            }
            foreach (var ql in FindAll<Questline>())
            {
                bool dirty = false;
                foreach (var q in ql.quests)
                {
                    if (q == null || q.saveId < 130 || q.saveId > 166) continue;
                    string to;
                    if (rename.TryGetValue(q.giverNpc ?? "", out to)) { q.giverNpc = to; dirty = true; n++; }
                    if (q.steps == null) continue;
                    foreach (var st in q.steps)
                        if (st != null && rename.TryGetValue(st.npc ?? "", out to)) { st.npc = to; dirty = true; n++; }
                }
                if (dirty) EditorUtility.SetDirty(ql);
            }
            if (n > 0) Debug.Log("[WizardsVRC] Upgraded world data (v31): World 3's Pip and Marla renamed (RunnerPip, SludgeMarla) in " + n + " places.");
        }

        /// <summary>
        /// v30: Bigdig becomes one open world. Every World 3 borough gets a new, unique map (its entrance on the side facing
        /// the town, a boss spot for each borough boss) and its place round the town (Open World Rise); the town's lanes are
        /// re-aimed at them, its portal arch moves to the west lane, and Open World is switched on. Each zone is updated only
        /// if its map is still the v29 default; edited maps are left alone (and the town stays as it is if its map was edited).
        /// </summary>
        private static void UpgradeTo30()
        {
            var oldMaps = new Dictionary<string, uint>
            {
                { "Bigdig", 0x2CC35BBDu }, { "SprocketRow", 0x2DF8F95Cu }, { "Rustworks", 0x60EE501Bu }, { "FusewickCanals", 0x88E097BEu },
                { "GlimmerMile", 0xF23FDA02u }, { "DeepSeams", 0x0F3E3DBEu }, { "HighrollerHeights", 0xBF17A182u },
            };
            var report = new List<string>();
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null) continue;
                ZoneDefault d = null;
                foreach (var w in World3Zones) if (w.key == z.zoneKey) d = w;
                uint old;
                if (d == null || !oldMaps.TryGetValue(z.zoneKey, out old)) continue;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                d.fill(fresh);
                bool current = Normalize(z.map) == Normalize(fresh.map);
                if (!current && MapHash(z.map) != old)
                {
                    Debug.Log("[WizardsVRC] " + z.displayName + "'s map has been edited, so its new open-world layout wasn't applied. See WorldDefaults.Fill" + z.zoneKey + ".");
                    Object.DestroyImmediate(fresh);
                    continue;
                }
                z.map = fresh.map;
                z.heightMap = fresh.heightMap;
                z.heightStep = fresh.heightStep;
                z.openWorld = fresh.openWorld;
                z.openWorldGap = fresh.openWorldGap;
                z.openWorldRise = fresh.openWorldRise;
                foreach (var fe in fresh.encounters)
                {
                    bool have = false;
                    foreach (var e in z.encounters) have |= e != null && e.ringSymbol == fe.ringSymbol;
                    if (!have) z.encounters.Add(fe);
                }
                Object.DestroyImmediate(fresh);
                EditorUtility.SetDirty(z);
                report.Add(z.displayName);
            }
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data (v30): Bigdig's open world (" + string.Join(", ", report) + ").");
        }

        /// <summary>
        /// v29: Bigdig laid out afresh as a star of winding lanes round Lodestone Square (like a Wizard101 hub), with its
        /// saloon now the Gilded Rivet Hotel (LandmarkKind.Hotel) and Mags its manager. The town is replaced only if its map
        /// is still the v28 default; quest 131's step for Mags gets the new names either way.
        /// </summary>
        private static void UpgradeTo29()
        {
            const uint oldBigdig = 0x28196F68u;
            var report = new List<string>();
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || z.zoneKey != "Bigdig") continue;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                WorldDefaults.FillBigdig(fresh);
                bool current = Normalize(z.map) == Normalize(fresh.map);
                if (!current && MapHash(z.map) != oldBigdig)
                {
                    Debug.Log("[WizardsVRC] Bigdig's map has been edited, so the new layout (winding lanes round Lodestone Square, the Gilded Rivet Hotel) " +
                              "wasn't applied. See WorldDefaults.FillBigdig.");
                    Object.DestroyImmediate(fresh);
                    continue;
                }
                z.map = fresh.map;
                z.npcs = fresh.npcs;
                z.points = fresh.points;
                z.encounters = fresh.encounters;
                z.landmarks = fresh.landmarks;
                Object.DestroyImmediate(fresh);
                EditorUtility.SetDirty(z);
                report.Add("Bigdig's new layout and the Gilded Rivet Hotel");
            }
            foreach (var ql in FindAll<Questline>())
            {
                bool dirty = false;
                foreach (var q in ql.quests)
                {
                    if (q == null || q.saveId != 131 || q.steps == null) continue;
                    foreach (var st in q.steps)
                        if (st != null && st.npc == "Mags" && st.guideLabel == "Mags, Keeper of the Gilded Rivet")
                        {
                            st.objective = "Talk to Mags at the Gilded Rivet Hotel";
                            st.guideLabel = "Mags, Manager of the Gilded Rivet Hotel";
                            dirty = true;
                        }
                }
                if (dirty) { EditorUtility.SetDirty(ql); report.Add("Mags's quest step"); }
            }
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data (v29): " + string.Join(", ", report) + ".");
        }

        private static void UpgradeTo28()
        {
            var report = new List<string>();
            var cat = AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath) ?? FindFirst<MonsterCatalog>();
            if (cat != null)
            {
                int added = 0;
                foreach (var m in WorldDefaults.World3Monsters())
                    if (cat.Find(m.id) == null) { cat.monsters.Add(m); added++; }
                if (added > 0) { EditorUtility.SetDirty(cat); report.Add(added + " monsters"); }
            }
            var zones = FindAll<ZoneDefinition>();
            foreach (var nz in World3Zones)
            {
                bool have = false;
                foreach (var z in zones) have |= z != null && z.zoneKey == nz.key;
                if (have) continue;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                nz.fill(fresh);
                fresh.height = Mathf.Max(fresh.height, NextFreeHeight());
                AssetDatabase.CreateAsset(fresh, AssetDatabase.GenerateUniqueAssetPath(Folder + "/" + nz.file + ".asset"));
                report.Add(fresh.displayName);
            }
            var used = new HashSet<int>();
            foreach (var ql in FindAll<Questline>()) foreach (var q in ql.quests) if (q != null) used.Add(q.saveId);
            var newLines = new List<Questline>();
            var all = new List<QuestlineDefault>(World3Questlines);
            all.Add(new QuestlineDefault { file = "Questline_World3Finale", firstId = 160, fill = WorldDefaults.FillWorld3Finale });
            foreach (var nq in all)
            {
                var probe = ScriptableObject.CreateInstance<Questline>();
                nq.fill(probe);
                bool free = true;
                foreach (var q in probe.quests) free &= !used.Contains(q.saveId);
                if (!free) { Debug.Log("[WizardsVRC] Save ids " + nq.firstId + "+ are already used, so the " + probe.storylineName + " storyline wasn't added."); continue; }
                AssetDatabase.CreateAsset(probe, AssetDatabase.GenerateUniqueAssetPath(Folder + "/" + nq.file + ".asset"));
                if (nq.firstId != 160) newLines.Add(probe);
                report.Add(probe.storylineName);
            }
            bool haveWorld3 = false;
            foreach (var w in FindAll<WorldArc>()) haveWorld3 |= w != null && w.order == 3;
            if (!haveWorld3)
            {
                var w = ScriptableObject.CreateInstance<WorldArc>();
                WorldDefaults.FillWorld3(w, newLines);
                AssetDatabase.CreateAsset(w, AssetDatabase.GenerateUniqueAssetPath(Folder + "/World_Bigdig.asset"));
                report.Add("the Bigdig world");
            }
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data (v28): " + string.Join(", ", report) + ".");
        }

        /// <summary>
        /// v27: the school quests (save ids 90-124). Every school's spells follow one format, and the professors now send their
        /// own wizards on five school quests for the L7, 12, 18, 28 and 48 quest spells (the trial, L38, is built in). Added as
        /// the School Quests questline unless one of those save ids is already in use.
        /// </summary>
        private static void UpgradeTo27()
        {
            var used = new HashSet<int>();
            foreach (var ql in FindAll<Questline>()) foreach (var q in ql.quests) if (q != null) used.Add(q.saveId);
            var probe = ScriptableObject.CreateInstance<Questline>();
            WorldDefaults.FillSchoolQuests(probe);
            var clash = new List<int>();
            foreach (var q in probe.quests) if (used.Contains(q.saveId)) clash.Add(q.saveId);
            if (clash.Count > 0)
            {
                Object.DestroyImmediate(probe);
                Debug.LogWarning("[WizardsVRC] Save ids " + string.Join(", ", clash) + " are already used, so the School Quests questline wasn't added. " +
                                 "Free save ids " + WorldDefaults.SchoolQuestFirstId + "-" + (WorldDefaults.SchoolQuestFirstId + 34) + ", then set " + VersionPath + " to 26 to try again.");
                return;
            }
            AssetDatabase.CreateAsset(probe, AssetDatabase.GenerateUniqueAssetPath(Folder + "/Questline_SchoolQuests.asset"));
            Debug.Log("[WizardsVRC] Upgraded world data (v27): the School Quests questline (" + probe.quests.Count + " quests, save ids " +
                      WorldDefaults.SchoolQuestFirstId + "-" + (WorldDefaults.SchoolQuestFirstId + probe.quests.Count - 1) + ").");
        }

        /// <summary>
        /// v26: zone music, again. v24 set the default tracks only for the later streets, so Sunpetal Gardens and Lantern Row
        /// (the first streets most players walk) kept a blank Music Track and stayed silent. Every stock zone whose Music
        /// Track or Tower Music Track is still blank gets its default now; anything filled in is left alone.
        /// </summary>
        private static void UpgradeTo26()
        {
            var fills = new Dictionary<string, System.Action<ZoneDefinition>>
            {
                { "StarfallCastle", WorldDefaults.FillStarfallCastle },
                { "SunpetalGardens", WorldDefaults.FillSunpetalGardens },
                { "LanternRow", WorldDefaults.FillLanternRow },
            };
            foreach (var d in World1Zones) fills[d.key] = d.fill;
            foreach (var d in World2Zones) fills[d.key] = d.fill;
            var report = new List<string>();
            foreach (var z in FindAll<ZoneDefinition>())
            {
                System.Action<ZoneDefinition> fill;
                if (z == null || !fills.TryGetValue(z.zoneKey, out fill)) continue;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                fill(fresh);
                bool dirty = false;
                if (string.IsNullOrEmpty(z.musicTrack) && !string.IsNullOrEmpty(fresh.musicTrack)) { z.musicTrack = fresh.musicTrack; dirty = true; }
                if (string.IsNullOrEmpty(z.towerMusicTrack) && !string.IsNullOrEmpty(fresh.towerMusicTrack)) { z.towerMusicTrack = fresh.towerMusicTrack; dirty = true; }
                Object.DestroyImmediate(fresh);
                if (dirty) { EditorUtility.SetDirty(z); report.Add(z.displayName + " (" + z.musicTrack + ")"); }
            }
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data (v26): music tracks set for " + string.Join(", ", report) + ".");
        }

        /// <summary>
        /// v25: Ashwick the Snuffer (Lantern Row's boss) made easier: 800 health instead of 1200 (+350 per extra wizard instead
        /// of +500), and Night Leech (his 240-360 drain) is gone, so Grave Ghast is his biggest hit. Each value only if it's
        /// still the old default.
        /// </summary>
        private static void UpgradeTo25()
        {
            var cat = AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath) ?? FindFirst<MonsterCatalog>();
            var m = cat != null ? cat.Find(7) : null;
            if (m == null) return;
            var changed = new List<string>();
            if (m.health == 1200) { m.health = 800; changed.Add("800 health"); }
            if (m.healthPerExtraWizard == 500) { m.healthPerExtraWizard = 350; changed.Add("+350 per extra wizard"); }
            if (m.spells != null && m.spells.Count == 4 && m.spells[0] == 148 && m.spells[1] == 149 && m.spells[2] == 150 && m.spells[3] == 154)
            {
                m.spells.RemoveAt(3);
                changed.Add("no Night Leech");
            }
            if (changed.Count == 0)
            {
                Debug.Log("[WizardsVRC] Monster 7 (" + m.name + ") has edited stats, so they were left as you set them.");
                return;
            }
            if (m.notes != null && !m.notes.Contains("Toned down")) m.notes += " Toned down: 800 health, no Night Leech.";
            EditorUtility.SetDirty(cat);
            Debug.Log("[WizardsVRC] Upgraded world data (v25): " + m.name + " made easier (" + string.Join(", ", changed) + ").");
        }

        /// <summary>
        /// v24: music. Zones and worlds whose Music Track fields are still blank get the default tracks (Sunpetal Gardens,
        /// Lantern Row, Tidewatch Docks, Kiln Street, Thornhollow Grove, Copperbottom Mine; World 1's tower theme; the
        /// Dominion's dialogue theme and speakers). Anything already filled in is left alone.
        /// </summary>
        private static void UpgradeTo24()
        {
            var report = new List<string>();
            var fills = new Dictionary<string, System.Action<ZoneDefinition>>();
            foreach (var d in World1Zones) fills[d.key] = d.fill;
            foreach (var d in World2Zones) fills[d.key] = d.fill;
            foreach (var z in FindAll<ZoneDefinition>())
            {
                System.Action<ZoneDefinition> fill;
                if (z == null || !fills.TryGetValue(z.zoneKey, out fill)) continue;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                fill(fresh);
                bool dirty = false;
                if (string.IsNullOrEmpty(z.musicTrack) && !string.IsNullOrEmpty(fresh.musicTrack)) { z.musicTrack = fresh.musicTrack; dirty = true; }
                if (string.IsNullOrEmpty(z.towerMusicTrack) && !string.IsNullOrEmpty(fresh.towerMusicTrack)) { z.towerMusicTrack = fresh.towerMusicTrack; dirty = true; }
                Object.DestroyImmediate(fresh);
                if (dirty) { EditorUtility.SetDirty(z); report.Add(z.displayName); }
            }
            foreach (var w in FindAll<WorldArc>())
            {
                if (w == null) continue;
                var fresh = ScriptableObject.CreateInstance<WorldArc>();
                if (w.order == 1) WorldDefaults.FillWorld1(fresh, new List<Questline>());
                else if (w.order == 2) WorldDefaults.FillWorld2(fresh, new List<Questline>());
                else { Object.DestroyImmediate(fresh); continue; }
                bool dirty = false;
                if (string.IsNullOrEmpty(w.musicTrack) && !string.IsNullOrEmpty(fresh.musicTrack)) { w.musicTrack = fresh.musicTrack; dirty = true; }
                if (string.IsNullOrEmpty(w.towerMusicTrack) && !string.IsNullOrEmpty(fresh.towerMusicTrack)) { w.towerMusicTrack = fresh.towerMusicTrack; dirty = true; }
                if (string.IsNullOrEmpty(w.dialogueMusicTrack) && !string.IsNullOrEmpty(fresh.dialogueMusicTrack))
                {
                    w.dialogueMusicTrack = fresh.dialogueMusicTrack;
                    if (w.dialogueMusicSpeakers == null) w.dialogueMusicSpeakers = new List<string>();
                    foreach (var who in fresh.dialogueMusicSpeakers) if (!w.dialogueMusicSpeakers.Contains(who)) w.dialogueMusicSpeakers.Add(who);
                    dirty = true;
                }
                Object.DestroyImmediate(fresh);
                if (dirty) { EditorUtility.SetDirty(w); report.Add(w.displayName); }
            }
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data: music tracks set for " + string.Join(", ", report) + ".");
        }

        /// <summary>World 2's town and streets (world data v23).</summary>
        private static readonly ZoneDefault[] World2Zones =
        {
            new ZoneDefault { file = "Zone_Archrock", key = "Archrock", fill = WorldDefaults.FillArchrock },
            new ZoneDefault { file = "Zone_TumbleweedRow", key = "TumbleweedRow", fill = WorldDefaults.FillTumbleweedRow },
            new ZoneDefault { file = "Zone_CoyoteGulch", key = "CoyoteGulch", fill = WorldDefaults.FillCoyoteGulch },
            new ZoneDefault { file = "Zone_CopperbottomMine", key = "CopperbottomMine", fill = WorldDefaults.FillCopperbottomMine },
            new ZoneDefault { file = "Zone_IronLineRailyard", key = "IronLineRailyard", fill = WorldDefaults.FillIronLineRailyard },
            new ZoneDefault { file = "Zone_ThunderMesa", key = "ThunderMesa", fill = WorldDefaults.FillThunderMesa },
            new ZoneDefault { file = "Zone_LonesomeBend", key = "LonesomeBend", fill = WorldDefaults.FillLonesomeBend },
        };

        /// <summary>World 2's storylines (world data v23), in story order.</summary>
        private static readonly QuestlineDefault[] World2Questlines =
        {
            new QuestlineDefault { file = "Questline_Deputized", firstId = 41, fill = WorldDefaults.FillDeputized },
            new QuestlineDefault { file = "Questline_StagecoachRobberies", firstId = 44, fill = WorldDefaults.FillStagecoachRobberies },
            new QuestlineDefault { file = "Questline_BoneDry", firstId = 48, fill = WorldDefaults.FillBoneDry },
            new QuestlineDefault { file = "Questline_LightInTheDark", firstId = 52, fill = WorldDefaults.FillLightInTheDark },
            new QuestlineDefault { file = "Questline_FullSteam", firstId = 56, fill = WorldDefaults.FillFullSteam },
            new QuestlineDefault { file = "Questline_WardensTrust", firstId = 60, fill = WorldDefaults.FillWardensTrust },
            new QuestlineDefault { file = "Questline_GhostsOfLonesomeBend", firstId = 64, fill = WorldDefaults.FillGhostsOfLonesomeBend },
            new QuestlineDefault { file = "Questline_WaterForArchrock", firstId = 68, fill = WorldDefaults.FillWaterForArchrock },
            new QuestlineDefault { file = "Questline_Wanted", firstId = 71, fill = WorldDefaults.FillWanted },
            new QuestlineDefault { file = "Questline_MissingSongbook", firstId = 74, fill = WorldDefaults.FillMissingSongbook },
        };

        /// <summary>World 2 (Dustwind) with its goal, storylines and finale.</summary>
        private static void CreateWorld2()
        {
            var storylines = new List<Questline>();
            foreach (var nq in World2Questlines)
            {
                var ql = AssetDatabase.LoadAssetAtPath<Questline>(Folder + "/" + nq.file + ".asset");
                if (ql != null) storylines.Add(ql);
            }
            var w = ScriptableObject.CreateInstance<WorldArc>();
            WorldDefaults.FillWorld2(w, storylines);
            AssetDatabase.CreateAsset(w, AssetDatabase.GenerateUniqueAssetPath(Folder + "/World_Dustwind.asset"));
        }

        /// <summary>
        /// v23: World 2, Dustwind. Adds monsters 28-53, the town of Archrock and its six streets, the eleven storylines and
        /// the finale (save ids 41-85, where free) and the Dustwind world arc. Its arch in the portal room opens with
        /// Starfall Isle's finale (quest 16).
        /// </summary>
        private static void UpgradeTo23()
        {
            var report = new List<string>();
            var cat = AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath) ?? FindFirst<MonsterCatalog>();
            if (cat != null)
            {
                int added = 0;
                foreach (var m in WorldDefaults.World2Monsters())
                    if (cat.Find(m.id) == null) { cat.monsters.Add(m); added++; }
                if (added > 0) { EditorUtility.SetDirty(cat); report.Add(added + " monsters"); }
            }
            var zones = FindAll<ZoneDefinition>();
            foreach (var nz in World2Zones)
            {
                bool have = false;
                foreach (var z in zones) have |= z != null && z.zoneKey == nz.key;
                if (have) continue;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                nz.fill(fresh);
                fresh.height = Mathf.Max(fresh.height, NextFreeHeight());
                AssetDatabase.CreateAsset(fresh, AssetDatabase.GenerateUniqueAssetPath(Folder + "/" + nz.file + ".asset"));
                report.Add(fresh.displayName);
            }
            var used = new HashSet<int>();
            foreach (var ql in FindAll<Questline>()) foreach (var q in ql.quests) if (q != null) used.Add(q.saveId);
            var newLines = new List<Questline>();
            var all = new List<QuestlineDefault>(World2Questlines);
            all.Add(new QuestlineDefault { file = "Questline_World2Finale", firstId = 76, fill = WorldDefaults.FillWorld2Finale });
            foreach (var nq in all)
            {
                var probe = ScriptableObject.CreateInstance<Questline>();
                nq.fill(probe);
                bool free = true;
                foreach (var q in probe.quests) free &= !used.Contains(q.saveId);
                if (!free) { Debug.Log("[WizardsVRC] Save ids " + nq.firstId + "+ are already used, so the " + probe.storylineName + " storyline wasn't added."); continue; }
                AssetDatabase.CreateAsset(probe, AssetDatabase.GenerateUniqueAssetPath(Folder + "/" + nq.file + ".asset"));
                if (nq.firstId != 76) newLines.Add(probe);
                report.Add(probe.storylineName);
            }
            bool haveWorld2 = false;
            foreach (var w in FindAll<WorldArc>()) haveWorld2 |= w != null && w.order == 2;
            if (!haveWorld2)
            {
                var w = ScriptableObject.CreateInstance<WorldArc>();
                WorldDefaults.FillWorld2(w, newLines);
                AssetDatabase.CreateAsset(w, AssetDatabase.GenerateUniqueAssetPath(Folder + "/World_Dustwind.asset"));
                report.Add("the Dustwind world");
            }
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data (v23): " + string.Join(", ", report) + ".");
        }

        /// <summary>
        /// v22: three of Lantern Row's duel rings moved off walls and the canal (AlleyWisps' west ring, WispPack's south ring,
        /// SnatcherGang's canal ring), so each ring has open ground all round. Only if the map is still the v19 default.
        /// </summary>
        private static void UpgradeTo22()
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || z.zoneKey != "LanternRow" || MapHash(z.map) != 0xE5253DF3u) continue;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                WorldDefaults.FillLanternRow(fresh);
                z.map = fresh.map;
                Object.DestroyImmediate(fresh);
                EditorUtility.SetDirty(z);
                Debug.Log("[WizardsVRC] Upgraded world data (v22): Lantern Row's duel rings moved clear of walls.");
            }
        }

        /// <summary>
        /// v21: World 1's remade items. The Snuffer's Tower now rewards Ashwick's Lantern (the Storm-only Thunderhorn Wand
        /// is sold instead); World 1's bosses drop their own gear; monsters from level 7 drop the stronger potions. Only
        /// where the old default is still set.
        /// </summary>
        private static void UpgradeTo21()
        {
            var report = new List<string>();
            var cat = AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath) ?? FindFirst<MonsterCatalog>();
            if (cat != null)
            {
                int[] bossIds = { 15, 18, 22, 23, 25, 26 };
                int[] bossDrops = { 108, 109, 110, 111, 112, 113 };
                int[] bossPct = { 40, 40, 40, 40, 50, 40 };
                int drops = 0, potions = 0;
                for (int i = 0; i < bossIds.Length; i++)
                {
                    var m = cat.Find(bossIds[i]);
                    if (m == null || m.dropItem != 0) continue;
                    m.dropItem = bossDrops[i];
                    m.dropChance = bossPct[i];
                    drops++;
                }
                foreach (var m in cat.monsters)
                {
                    if (m == null || m.level < 7 || m.isBoss) continue;
                    if (m.dropItem == 10) { m.dropItem = 114; potions++; }
                    else if (m.dropItem == 11) { m.dropItem = 115; potions++; }
                }
                if (drops + potions > 0)
                {
                    EditorUtility.SetDirty(cat);
                    if (drops > 0) report.Add(drops + " bosses drop their own gear");
                    if (potions > 0) report.Add(potions + " monsters drop the stronger potions");
                }
            }
            foreach (var ql in FindAll<Questline>())
                foreach (var q in ql.quests)
                    if (q != null && q.saveId == 5 && q.rewardItem == 26)
                    {
                        q.rewardItem = 79;
                        EditorUtility.SetDirty(ql);
                        report.Add("The Snuffer's Tower rewards Ashwick's Lantern");
                    }
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data (v21): " + string.Join(", ", report) + ".");
        }

        /// <summary>
        /// v20: an easier Lantern Row. Gloom Wisps and Lantern Snatchers are rank 1 with less health (where still the old
        /// defaults), and no Lantern Row encounter has more than two monsters.
        /// </summary>
        private static void UpgradeTo20()
        {
            var report = new List<string>();
            var cat = AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath) ?? FindFirst<MonsterCatalog>();
            if (cat != null)
            {
                var m5 = cat.Find(5);
                var m6 = cat.Find(6);
                bool dirty = false;
                if (m5 != null) { if (m5.rank == 2) { m5.rank = 1; dirty = true; } if (m5.health == 300) { m5.health = 240; dirty = true; } }
                if (m6 != null) { if (m6.rank == 2) { m6.rank = 1; dirty = true; } if (m6.health == 400) { m6.health = 300; dirty = true; } }
                if (dirty) { EditorUtility.SetDirty(cat); report.Add("Gloom Wisp and Lantern Snatcher are rank 1"); }
            }
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || z.zoneKey != "LanternRow") continue;
                int trimmed = 0;
                foreach (var e in z.encounters)
                    if (e != null && e.roster != null && e.roster.Count > 2) { e.roster.RemoveRange(2, e.roster.Count - 2); trimmed++; }
                if (trimmed > 0) { EditorUtility.SetDirty(z); report.Add(trimmed + " Lantern Row encounters down to two monsters"); }
            }
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data (v20): " + string.Join(", ", report) + ".");
        }

        /// <summary>
        /// v19: Lantern Row remade as a street that flows (a lamplit avenue up three terraces, two cross streets, the Market
        /// square, the canal walk) with a height map. Only if its map is still the v14 default; its encounters keep your
        /// settings (patrols are never made smaller).
        /// </summary>
        private static void UpgradeTo19()
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || z.zoneKey != "LanternRow") continue;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                WorldDefaults.FillLanternRow(fresh);
                bool current = Normalize(z.map) == Normalize(fresh.map);
                if (!current && MapHash(z.map) != 0x00296E15u)
                {
                    Debug.Log("[WizardsVRC] Lantern Row's map has been edited, so the remade street (v19) wasn't applied. See WorldDefaults.FillLanternRow.");
                    Object.DestroyImmediate(fresh);
                    continue;
                }
                z.map = fresh.map;
                z.heightMap = fresh.heightMap;
                z.heightStep = fresh.heightStep;
                z.cornerRadius = fresh.cornerRadius;
                z.railings = fresh.railings;
                if (z.lampDensity < fresh.lampDensity) z.lampDensity = fresh.lampDensity;
                foreach (var fe in fresh.encounters)
                {
                    ZoneEncounter mine = null;
                    foreach (var e in z.encounters) if (e != null && e.ringSymbol == fe.ringSymbol) mine = e;
                    if (mine == null) z.encounters.Add(fe);
                    else if (mine.wanderers < fe.wanderers) mine.wanderers = fe.wanderers;
                }
                Object.DestroyImmediate(fresh);
                EditorUtility.SetDirty(z);
                Debug.Log("[WizardsVRC] Upgraded world data (v19): Lantern Row remade as a terraced street.");
            }
        }

        /// <summary>
        /// v18: the Kraken, Tidewatch Docks' secret boss: monsters 26-27, the diving bell on the docks (secret boss
        /// settings, if not set) and Fenwick's side quest 40 in Smugglers' Tide.
        /// </summary>
        private static void UpgradeTo18()
        {
            var report = new List<string>();
            var cat = AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath) ?? FindFirst<MonsterCatalog>();
            if (cat != null)
            {
                int added = 0;
                foreach (var m in WorldDefaults.KrakenMonsters())
                    if (cat.Find(m.id) == null) { cat.monsters.Add(m); added++; }
                if (added > 0) { EditorUtility.SetDirty(cat); report.Add(added + " monsters (the Kraken)"); }
            }
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || z.zoneKey != "TidewatchDocks" || (z.secretBoss != null && z.secretBoss.enabled)) continue;
                z.secretBoss = WorldDefaults.KrakenSecret();
                EditorUtility.SetDirty(z);
                report.Add("Tidewatch Docks' diving bell");
            }
            bool haveQuest = false;
            var questlines = FindAll<Questline>();
            foreach (var ql in questlines) foreach (var q in ql.quests) haveQuest |= q != null && q.saveId == 40;
            if (!haveQuest)
                foreach (var ql in questlines)
                {
                    bool has17 = false;
                    foreach (var q in ql.quests) has17 |= q != null && q.saveId == 17;
                    if (!has17) continue;
                    ql.quests.Add(WorldDefaults.KrakenQuest());
                    EditorUtility.SetDirty(ql);
                    report.Add("quest 40, Something in the Deep");
                    break;
                }
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data (v18): " + string.Join(", ", report) + ".");
        }

        private class ZoneDefault { public string file, key; public System.Action<ZoneDefinition> fill; }
        private class QuestlineDefault { public string file; public int firstId; public System.Action<Questline> fill; }

        /// <summary>World 1's later streets (world data v13).</summary>
        private static readonly ZoneDefault[] World1Zones =
        {
            new ZoneDefault { file = "Zone_TidewatchDocks", key = "TidewatchDocks", fill = WorldDefaults.FillTidewatchDocks },
            new ZoneDefault { file = "Zone_KilnStreet", key = "KilnStreet", fill = WorldDefaults.FillKilnStreet },
            new ZoneDefault { file = "Zone_ThornhollowGrove", key = "ThornhollowGrove", fill = WorldDefaults.FillThornhollowGrove },
            new ZoneDefault { file = "Zone_HollowKeep", key = "HollowKeep", fill = WorldDefaults.FillHollowKeep },
        };

        /// <summary>World 1's later storylines (world data v13), in story order.</summary>
        private static readonly QuestlineDefault[] World1Questlines =
        {
            new QuestlineDefault { file = "Questline_SmugglersTide", firstId = 17, fill = WorldDefaults.FillSmugglersTide },
            new QuestlineDefault { file = "Questline_ColdIron", firstId = 22, fill = WorldDefaults.FillColdIron },
            new QuestlineDefault { file = "Questline_StarsAndCiphers", firstId = 27, fill = WorldDefaults.FillStarsAndCiphers },
            new QuestlineDefault { file = "Questline_StraightLines", firstId = 29, fill = WorldDefaults.FillStraightLines },
            new QuestlineDefault { file = "Questline_QuietMerchant", firstId = 33, fill = WorldDefaults.FillQuietMerchant },
            new QuestlineDefault { file = "Questline_LostName", firstId = 35, fill = WorldDefaults.FillLostName },
            new QuestlineDefault { file = "Questline_HollowKing", firstId = 36, fill = WorldDefaults.FillHollowKing },
        };

        /// <summary>
        /// v13: the rest of World 1 (see the World 1 blueprint). Adds monsters 13-25, the four new streets and seven
        /// storylines (where their keys and save ids are free), puts them on World 1, opens the four new gatehouses on the
        /// round hub (if its map is still the v12 default) with Stargazer Wick, Merchant Selwyn, the herald and the new
        /// quest points, seeds the Dominion into the built quests' dialogue and extends the finale (where unedited).
        /// </summary>
        private static void UpgradeTo13()
        {
            var report = new List<string>();
            // Monsters
            var cat = AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath) ?? FindFirst<MonsterCatalog>();
            if (cat != null)
            {
                int added = 0;
                foreach (var m in WorldDefaults.World1Monsters())
                    if (cat.Find(m.id) == null) { cat.monsters.Add(m); added++; }
                if (added > 0) { EditorUtility.SetDirty(cat); report.Add(added + " monsters"); }
            }
            // Zones
            var zones = FindAll<ZoneDefinition>();
            foreach (var nz in World1Zones)
            {
                bool have = false;
                foreach (var z in zones) have |= z != null && z.zoneKey == nz.key;
                if (have) continue;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                nz.fill(fresh);
                fresh.height = Mathf.Max(fresh.height, NextFreeHeight());
                AssetDatabase.CreateAsset(fresh, AssetDatabase.GenerateUniqueAssetPath(Folder + "/" + nz.file + ".asset"));
                report.Add(fresh.displayName);
            }
            // Storylines
            var questlines = FindAll<Questline>();
            var used = new HashSet<int>();
            foreach (var ql in questlines) foreach (var q in ql.quests) if (q != null) used.Add(q.saveId);
            var newLines = new List<Questline>();
            foreach (var nq in World1Questlines)
            {
                var probe = ScriptableObject.CreateInstance<Questline>();
                nq.fill(probe);
                bool free = true;
                foreach (var q in probe.quests) free &= !used.Contains(q.saveId);
                if (!free) { Debug.Log("[WizardsVRC] Save ids " + nq.firstId + "+ are already used, so the " + probe.storylineName + " storyline wasn't added."); continue; }
                string path = AssetDatabase.GenerateUniqueAssetPath(Folder + "/" + nq.file + ".asset");
                AssetDatabase.CreateAsset(probe, path);
                newLines.Add(probe);
                report.Add(probe.storylineName);
            }
            // World 1 gets the new storylines and streets
            foreach (var w in FindAll<WorldArc>())
            {
                if (w == null || w.order != 1) continue;
                foreach (var ql in newLines) if (!w.storylines.Contains(ql)) w.storylines.Add(ql);
                foreach (var nz in World1Zones) if (!w.zones.Contains(nz.key)) w.zones.Add(nz.key);
                EditorUtility.SetDirty(w);
            }
            // The hub: gatehouses, NPCs, points
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || !z.isHub) continue;
                if (Normalize(z.map) == Normalize(WorldDefaults.HubMapV12))
                {
                    z.map = WorldDefaults.HubMapV13;
                    WorldDefaults.SyncHubLandmarks(z);
                    EditorUtility.SetDirty(z);
                    report.Add("four new gatehouses on " + z.displayName);
                }
                else if (string.IsNullOrEmpty(z.hubPaper))
                    Debug.Log("[WizardsVRC] Your hub (" + z.displayName + ") has been edited, so the World 1 gatehouses weren't added. Paint Street Gate " +
                              "landmarks for TidewatchDocks, KilnStreet, ThornhollowGrove and HollowKeep (see Zone_StarfallCastle's defaults: " +
                              "WorldDefaults.HubMapV13), and NPCs Wick, Selwyn and Herald, for the new storylines.");
                foreach (var n in z.npcs)
                    if (n != null && n.key == "Mabel" && n.defaultDialogue != null && n.defaultDialogue.Length == 2)
                    {
                        var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                        WorldDefaults.FillStarfallCastle(fresh);
                        foreach (var fn in fresh.npcs) if (fn.key == "Mabel" && fn.defaultDialogue[0] == n.defaultDialogue[0]) n.defaultDialogue = fn.defaultDialogue;
                        EditorUtility.SetDirty(z);
                    }
            }
            // Built quests: the Dominion seeded into their dialogue, and the finale, where unedited.
            var fresh8 = DefaultQuests();
            int seeded = 0;
            foreach (var ql in questlines)
            {
                bool dirty = false;
                for (int i = 0; i < ql.quests.Count; i++)
                {
                    var q = ql.quests[i];
                    if (q == null) continue;
                    QuestEntry d;
                    if (!fresh8.TryGetValue(q.saveId, out d)) continue;
                    if (q.saveId == 16)
                    {
                        // The old finale had two Talk steps (Bramwell, the Headmaster).
                        if (q.steps.Count == 2 && q.steps[0].npc == "Bramwell" && q.steps[1].npc == "Headmaster") { ql.quests[i] = d; dirty = true; seeded++; }
                        continue;
                    }
                    for (int k = 0; k < q.steps.Count && k < d.steps.Count; k++)
                    {
                        var st = q.steps[k];
                        var ds = d.steps[k];
                        if (st == null || ds == null || st.dialogue == null || ds.dialogue == null) continue;
                        // Only steps whose dialogue is the old default: the new default minus its one added line.
                        if (ds.dialogue.Length != st.dialogue.Length + 1) continue;
                        int skip = -1, j = 0;
                        bool same = true;
                        for (int m = 0; m < ds.dialogue.Length && same; m++)
                        {
                            if (j < st.dialogue.Length && st.dialogue[j] == ds.dialogue[m]) { j++; continue; }
                            if (skip < 0) { skip = m; continue; }
                            same = false;
                        }
                        if (same && j == st.dialogue.Length) { st.dialogue = (string[])ds.dialogue.Clone(); dirty = true; seeded++; }
                    }
                }
                if (dirty) EditorUtility.SetDirty(ql);
            }
            if (seeded > 0) report.Add("the Dominion seeded into " + seeded + " built quest steps");
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data (World 1): " + string.Join(", ", report) + ".");
        }

        /// <summary>v17: Moss's Tonic (quest 39, Life wizards only), added to the storyline holding quest 15 if id 39 is free.</summary>
        private static void UpgradeTo17()
        {
            var questlines = FindAll<Questline>();
            foreach (var ql in questlines) foreach (var q in ql.quests) if (q != null && q.saveId == 39) return;
            foreach (var ql in questlines)
            {
                bool has15 = false;
                foreach (var q in ql.quests) has15 |= q != null && q.saveId == 15;
                if (!has15) continue;
                ql.quests.Add(WorldDefaults.LifeCharmQuest());
                EditorUtility.SetDirty(ql);
                Debug.Log("[WizardsVRC] Upgraded world data: " + ql.StorylineName() + " gained Moss's Tonic (a Life side quest teaching Wellspring Charm).");
                return;
            }
        }

        // v14: the streets whose patrols and duel ring spots were redrawn, the hash of each one's old default map, and its defaults.
        private static readonly string[] V14Zones = { "SunpetalGardens", "LanternRow", "TidewatchDocks", "KilnStreet", "ThornhollowGrove", "HollowKeep" };
        private static readonly uint[] V14OldMaps = { 0xD9C50AF1u, 0xB65D2708u, 0x3AC985FFu, 0xE306FBE4u, 0x39B36D20u, 0x619DC702u };
        private static readonly System.Action<ZoneDefinition>[] V14Fills =
        {
            WorldDefaults.FillSunpetalGardens, WorldDefaults.FillLanternRow, WorldDefaults.FillTidewatchDocks,
            WorldDefaults.FillKilnStreet, WorldDefaults.FillThornhollowGrove, WorldDefaults.FillHollowKeep,
        };

        /// <summary>
        /// v14: long patrol routes that follow each street's lanes, many more duel ring spots along them, more patrol
        /// monsters, and new encounters to fill the empty lanes (Lantern Row, Tidewatch Docks, Kiln Street, Thornhollow
        /// Grove). Only streets whose map is still the old default get the new map; their encounters get the new patrol
        /// sizes (never fewer than you set) and any new encounters.
        /// </summary>
        private static void UpgradeTo14()
        {
            RefreshStreets(V14Zones, V14OldMaps, V14Fills, "bigger patrols and more duel ring spots");
        }

        /// <summary>v15: Tidewatch Docks loses the row of buildings along the sea edge (the harbour opens onto the sea).</summary>
        private static void UpgradeTo15()
        {
            RefreshStreets(new[] { "TidewatchDocks" }, new[] { 0x9C89451Au }, new System.Action<ZoneDefinition>[] { WorldDefaults.FillTidewatchDocks },
                "the open sea past the harbour");
            // PS1 texture sets for the default streets (only where still the default, Town).
            string[] keys = { "SunpetalGardens", "TidewatchDocks", "KilnStreet", "ThornhollowGrove", "HollowKeep" };
            ZoneTextureStyle[] styles = { ZoneTextureStyle.Garden, ZoneTextureStyle.Docks, ZoneTextureStyle.Forge, ZoneTextureStyle.Forest, ZoneTextureStyle.Keep };
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || z.textureStyle != ZoneTextureStyle.Town) continue;
                int i = System.Array.IndexOf(keys, z.zoneKey);
                if (i < 0) continue;
                z.textureStyle = styles[i];
                EditorUtility.SetDirty(z);
            }
        }

        /// <summary>v16: the Hollow Keep becomes a dungeon (sigil, barred gate, start and exits).</summary>
        private static void UpgradeTo16()
        {
            RefreshStreets(new[] { "HollowKeep" }, new[] { 0x8C3317ECu }, new System.Action<ZoneDefinition>[] { WorldDefaults.FillHollowKeep },
                "the Hollow Keep dungeon");
        }

        /// <summary>
        /// Gives each listed street the default map (and new encounters, bigger patrols, missing landmarks) if its map is
        /// still the given old default; leaves edited maps alone and says so.
        /// </summary>
        private static void RefreshStreets(string[] keys, uint[] oldMaps, System.Action<ZoneDefinition>[] fills, string what)
        {
            var report = new List<string>();
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null) continue;
                int i = System.Array.IndexOf(keys, z.zoneKey);
                if (i < 0) continue;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                fills[i](fresh);
                bool current = Normalize(z.map) == Normalize(fresh.map);
                if (!current && MapHash(z.map) != oldMaps[i])
                {
                    Debug.Log("[WizardsVRC] " + z.displayName + "'s map has been edited, so the new default map (" + what + ") wasn't applied. " +
                              "See WorldDefaults.Fill" + z.zoneKey + " for the new layout.");
                    Object.DestroyImmediate(fresh);
                    continue;
                }
                z.map = fresh.map;
                foreach (var fe in fresh.encounters)
                {
                    ZoneEncounter mine = null;
                    foreach (var e in z.encounters) if (e != null && e.ringSymbol == fe.ringSymbol) mine = e;
                    if (mine == null) z.encounters.Add(fe);
                    else if (mine.wanderers < fe.wanderers) mine.wanderers = fe.wanderers;
                }
                if (fresh.landmarks != null)
                {
                    if (z.landmarks == null) z.landmarks = new List<ZoneLandmark>();
                    foreach (var fl in fresh.landmarks)
                    {
                        bool have = false;
                        foreach (var l in z.landmarks) have |= l != null && l.symbol == fl.symbol;
                        if (!have) z.landmarks.Add(fl);
                    }
                }
                Object.DestroyImmediate(fresh);
                EditorUtility.SetDirty(z);
                if (!current) report.Add(z.displayName);
            }
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data (" + what + "): " + string.Join(", ", report) + ".");
        }

        /// <summary>FNV-1a hash of a map (after Normalize), to recognise an old default map without keeping a copy of it.</summary>
        private static uint MapHash(string map)
        {
            uint h = 2166136261u;
            foreach (char ch in Normalize(map))
            {
                h ^= ch;
                h *= 16777619u;
            }
            return h;
        }

        /// <summary>The built quests as the defaults now have them (2-16), by save id.</summary>
        private static Dictionary<int, QuestEntry> DefaultQuests()
        {
            var map = new Dictionary<int, QuestEntry>();
            foreach (System.Action<Questline> fill in new System.Action<Questline>[] { WorldDefaults.FillTutorialQuests, WorldDefaults.FillGardenQuests, WorldDefaults.FillLanternRowQuests, WorldDefaults.FillWorld1Finale })
            {
                var ql = ScriptableObject.CreateInstance<Questline>();
                fill(ql);
                foreach (var q in ql.quests) if (q != null) map[q.saveId] = q;
            }
            return map;
        }

        /// <summary>
        /// v12: tunnels instead of portal gates. The round hub's Sunpetal Gardens tunnel moves to the end of the south
        /// avenue and the Lantern Row one to the end of the west avenue (only if the hub still has the v11 layout); the
        /// quest texts that pointed at "the gate in the south wall" now point at the tunnels (only where unedited); Lantern
        /// Row gets a dusk sky and Sunpetal Gardens a bright one (if their sky colours were never changed).
        /// </summary>
        private static void UpgradeTo12()
        {
            var plain = ScriptableObject.CreateInstance<ZoneDefinition>();
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null) continue;
                if (z.isHub && Normalize(z.map) == Normalize(WorldDefaults.HubMapV11))
                {
                    z.map = WorldDefaults.HubMapV12;
                    EditorUtility.SetDirty(z);
                    Debug.Log("[WizardsVRC] Upgraded world data: " + z.displayName + " has tunnels to the streets at the ends of the south and west avenues.");
                }
                bool defaultSky = z.skyTopColor == plain.skyTopColor && z.skyHorizonColor == plain.skyHorizonColor && z.fogColor == plain.fogColor;
                if (!defaultSky || z.isHub) continue;
                var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
                if (z.zoneKey == "LanternRow") WorldDefaults.FillLanternRow(fresh);
                else if (z.zoneKey == "SunpetalGardens") WorldDefaults.FillSunpetalGardens(fresh);
                else continue;
                z.skyTopColor = fresh.skyTopColor;
                z.skyHorizonColor = fresh.skyHorizonColor;
                z.fogColor = fresh.fogColor;
                EditorUtility.SetDirty(z);
            }
            var texts = WorldDefaults.TunnelTextsV12;
            foreach (var ql in FindAll<Questline>())
            {
                if (ql == null) continue;
                bool dirty = false;
                foreach (var q in ql.quests)
                {
                    if (q == null) continue;
                    for (int i = 0; i < texts.GetLength(0); i++)
                    {
                        if (q.description == texts[i, 0]) { q.description = texts[i, 1]; dirty = true; }
                        if (q.steps == null) continue;
                        foreach (var st in q.steps)
                        {
                            if (st == null) continue;
                            if (st.objective == texts[i, 0]) { st.objective = texts[i, 1]; dirty = true; }
                            if (st.dialogue != null)
                                for (int d = 0; d < st.dialogue.Length; d++)
                                    if (st.dialogue[d] == texts[i, 0]) { st.dialogue[d] = texts[i, 1]; dirty = true; }
                        }
                    }
                }
                if (dirty) EditorUtility.SetDirty(ql);
            }
        }

        /// <summary>
        /// v11: the round hub (rings round the tavern, halls facing the centre, round curtain wall), the duelling circle,
        /// health and mana orbs, and no testing chest. Only if the hub still has exactly the v10 layout; otherwise just
        /// the chest goes.
        /// </summary>
        private static void UpgradeTo11()
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || !z.isHub) continue;
                var current = ScriptableObject.CreateInstance<ZoneDefinition>();
                WorldDefaults.FillStarfallCastle(current);
                if (Normalize(z.map) == Normalize(current.map)) continue; // already done by an earlier step
                if (Normalize(z.map) != Normalize(WorldDefaults.HubMapV10))
                {
                    if (z.landmarks != null && z.landmarks.RemoveAll(l => l != null && l.kind == LandmarkKind.BankChest) > 0) EditorUtility.SetDirty(z);
                    Debug.Log("[WizardsVRC] Your hub (" + z.displayName + ") has been edited, so the round hub wasn't applied (the practice chest " +
                              "was removed). New landmarks you can paint yourself: Duel Circle (PvP), Health Orb and Mana Orb; Door Side Centre turns " +
                              "a building to face the middle, and Round Castle gives a round island and wall.");
                    continue;
                }
                ApplyDefaultHubLayout(z);
                Debug.Log("[WizardsVRC] Upgraded world data: " + z.displayName + " is now round, with a duelling circle and health / mana orbs.");
            }
        }

        /// <summary>v10: the sunken plaza becomes a round tavern (the Crystal Tap) round a smaller Starfall fountain, with a barkeep.</summary>
        private static void UpgradeTo10()
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || !z.isHub) continue;
                var current = ScriptableObject.CreateInstance<ZoneDefinition>();
                WorldDefaults.FillStarfallCastle(current);
                if (Normalize(z.map) == Normalize(current.map)) continue; // already done by an earlier step
                if (Normalize(z.map) != Normalize(WorldDefaults.HubMapV9))
                {
                    Debug.Log("[WizardsVRC] Your hub (" + z.displayName + ") has been edited, so the round tavern wasn't added. Paint a Tavern " +
                              "landmark over a block of about 8 x 8 cells to add one.");
                    continue;
                }
                ApplyDefaultHubLayout(z);
                Debug.Log("[WizardsVRC] Upgraded world data: " + z.displayName + " has a round tavern, the Crystal Tap, in the round hub.");
            }
        }

        /// <summary>
        /// v9: a taller hub (6 m terrace with landings, hills, a deeper plaza, mounds and a sunken garden), rounded corners
        /// and railings. Only if the hub still has exactly the v8 layout.
        /// </summary>
        private static void UpgradeTo9()
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || !z.isHub) continue;
                var current = ScriptableObject.CreateInstance<ZoneDefinition>();
                WorldDefaults.FillStarfallCastle(current);
                if (Normalize(z.map) == Normalize(current.map) && Normalize(z.heightMap) == Normalize(current.heightMap)) continue; // already done by v8
                if (Normalize(z.map) != Normalize(WorldDefaults.HubMapV8) || Normalize(z.heightMap) != Normalize(WorldDefaults.HubHeightsV8))
                {
                    if (Normalize(z.map) != Normalize(WorldDefaults.HubMapV2))
                        Debug.Log("[WizardsVRC] Your hub (" + z.displayName + ") has been edited, so the taller layout wasn't applied. Corner Radius " +
                                  "and Railings are new settings on the zone; try a radius of 2.5 and Drops And Paths.");
                    continue;
                }
                ApplyDefaultHubLayout(z);
                Debug.Log("[WizardsVRC] Upgraded world data: " + z.displayName + " is taller, with rounded corners and railings.");
            }
        }

        private static void ApplyDefaultHubLayout(ZoneDefinition z)
        {
            var fresh = ScriptableObject.CreateInstance<ZoneDefinition>();
            WorldDefaults.FillStarfallCastle(fresh);
            z.map = fresh.map;
            z.heightMap = fresh.heightMap;
            z.heightStep = fresh.heightStep;
            z.cornerRadius = fresh.cornerRadius;
            z.railings = fresh.railings;
            z.cellSize = fresh.cellSize;
            z.castleStyle = fresh.castleStyle;
            z.roundCastle = fresh.roundCastle;
            z.hubPaper = fresh.hubPaper;
            z.hazeStart = fresh.hazeStart;
            z.hazeEnd = fresh.hazeEnd;
            z.lampDensity = fresh.lampDensity;
            WorldDefaults.SyncHubLandmarks(z);
            EditorUtility.SetDirty(z);
        }

        /// <summary>
        /// v8: the hub gets heights (north terrace, sunken fountain plaza, raised library / arena / garden), a waterfall and
        /// pond, defined door paths, an observatory, a gazebo and shops. Only if its map is still the old default.
        /// </summary>
        private static void UpgradeTo8()
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z == null || !z.isHub) continue;
                if (Normalize(z.map) != Normalize(WorldDefaults.HubMapV2) || !string.IsNullOrEmpty(z.heightMap))
                {
                    Debug.Log("[WizardsVRC] Your hub map (" + z.displayName + ") has been edited, so the new hub layout (terrace, waterfall, " +
                              "shops) wasn't applied. You can paint '~' water, Shop / Waterfall landmarks and a Height Map yourself.");
                    continue;
                }
                ApplyDefaultHubLayout(z);
                Debug.Log("[WizardsVRC] Upgraded world data: " + z.displayName + " now has a terrace, a waterfall, walk-in school halls and shops.");
            }
        }

        private static string Normalize(string map)
        {
            var rows = new List<string>();
            foreach (string r in (map ?? "").Replace("\r", "").Split('\n')) if (r.Trim().Length > 0) rows.Add(r.TrimEnd());
            return string.Join("\n", rows);
        }

        private const int MendId = 201;

        /// <summary>v7: a project upgraded by the earlier v5 (Briarwick with no heal at all) gets Mend back in.</summary>
        private static void UpgradeTo7()
        {
            var cat = AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath) ?? FindFirst<MonsterCatalog>();
            var m = cat != null ? cat.Find(11) : null;
            if (m == null || m.spells == null || m.spells.Count != 2 || m.spells[0] != 136 || m.spells[1] != 138) return;
            m.spells.Insert(1, MendId);
            if (m.notes != null) m.notes = m.notes.Replace("No heal: first boss for new wizards.", "Heals with Mend only: first boss for new wizards.");
            EditorUtility.SetDirty(cat);
            Debug.Log("[WizardsVRC] Upgraded world data: " + m.name + " heals with Mend.");
        }

        /// <summary>v6: monsters get a rank and creature type (shown in the duel as "Rank 2 Life Plant").</summary>
        private static void UpgradeTo6()
        {
            var cat = AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath) ?? FindFirst<MonsterCatalog>();
            if (cat == null) return;
            var defaults = ScriptableObject.CreateInstance<MonsterCatalog>();
            WorldDefaults.FillMonsters(defaults);
            int n = 0;
            foreach (var m in cat.monsters)
            {
                if (m == null || !string.IsNullOrEmpty(m.creatureType)) continue;
                // Only the default monsters still carrying their default name get the default rank and type.
                var d = defaults.Find(m.id);
                if (d == null || d.name != m.name) continue;
                if (WorldDefaults.ApplyDefaultRank(m)) n++;
            }
            if (n > 0)
            {
                EditorUtility.SetDirty(cat);
                Debug.Log("[WizardsVRC] Upgraded world data: gave " + n + " monsters a rank and creature type. Set them for your own " +
                          "monsters in Monsters.asset (Rank, Creature Type).");
            }
        }

        /// <summary>v5: Old Briarwick (first area boss) swaps Verdant Bloom for Mend (a smaller heal), if his spells are still the defaults.</summary>
        private static void UpgradeTo5()
        {
            var cat = AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath) ?? FindFirst<MonsterCatalog>();
            var m = cat != null ? cat.Find(11) : null;
            if (m == null || m.spells == null) return;
            if (m.spells.Count == 3 && m.spells[0] == 136 && m.spells[1] == 137 && m.spells[2] == 138)
            {
                m.spells[1] = MendId;
                if (m.notes != null && !m.notes.Contains("Mend")) m.notes += " Heals with Mend only: first boss for new wizards.";
                EditorUtility.SetDirty(cat);
                Debug.Log("[WizardsVRC] Upgraded world data: " + m.name + " heals with Mend instead of Verdant Bloom.");
            }
            else Debug.Log("[WizardsVRC] Monster 11 (" + m.name + ") has edited spells, so its heal was left as you set it.");
        }

        /// <summary>World 1 (Starfall Isle) with its goal, storylines and finale.</summary>
        private static void CreateWorld1()
        {
            var storylines = new List<Questline>();
            var files = new List<string> { "Questline_Tutorial", "Questline_SunpetalGardens", "Questline_LanternRow" };
            foreach (var nq in World1Questlines) files.Add(nq.file);
            foreach (string file in files)
            {
                var ql = AssetDatabase.LoadAssetAtPath<Questline>(Folder + "/" + file + ".asset");
                if (ql != null) storylines.Add(ql);
            }
            var w = ScriptableObject.CreateInstance<WorldArc>();
            WorldDefaults.FillWorld1(w, storylines);
            AssetDatabase.CreateAsset(w, AssetDatabase.GenerateUniqueAssetPath(Folder + "/World_StarfallIsle.asset"));
        }

        /// <summary>v4: worlds. Adds World 1 (its goal, storylines and finale quest 16) unless you already made a world.</summary>
        private static void UpgradeTo4()
        {
            var questlines = FindAll<Questline>();
            var used = new HashSet<int>();
            foreach (var ql in questlines) foreach (var q in ql.quests) if (q != null) used.Add(q.saveId);
            // Name the default storylines and mark where each ends (side quests come after Lantern Row's quest 5).
            foreach (var ql in questlines)
            {
                bool has2 = false, has8 = false, has13 = false;
                foreach (var q in ql.quests) if (q != null) { has2 |= q.saveId == 2; has8 |= q.saveId == 8; has13 |= q.saveId == 13; }
                if (string.IsNullOrEmpty(ql.storylineName) && ql.storylineEnd < 0)
                {
                    if (has2) { ql.storylineName = "The First Lantern"; ql.storylineEnd = 5; }
                    else if (has8) { ql.storylineName = "A Castle Tour"; ql.storylineEnd = 12; }
                    else if (has13) { ql.storylineName = "The Briar Heart"; ql.storylineEnd = 15; }
                    EditorUtility.SetDirty(ql);
                }
            }
            if (!used.Contains(16)) CreateQuestline("Questline_World1Finale", WorldDefaults.FillWorld1Finale);
            if (FindAll<WorldArc>().Count == 0)
            {
                // In story order: the castle tour (quest 8), Sunpetal Gardens (13), Lantern Row (2).
                var storylines = new List<Questline>();
                foreach (int id in new[] { 8, 13, 2 })
                    foreach (var ql in questlines)
                        foreach (var q in ql.quests)
                            if (q != null && q.saveId == id && !storylines.Contains(ql)) storylines.Add(ql);
                var w = ScriptableObject.CreateInstance<WorldArc>();
                WorldDefaults.FillWorld1(w, storylines);
                AssetDatabase.CreateAsset(w, AssetDatabase.GenerateUniqueAssetPath(Folder + "/World_StarfallIsle.asset"));
                Debug.Log("[WizardsVRC] Upgraded world data: added World 1 (Starfall Isle) with " + storylines.Count + " storylines and its finale (quest 16).");
            }
        }

        /// <summary>v3: the first areas (castle practice ring, Sunpetal Gardens) use even fights.</summary>
        private static void UpgradeTo3()
        {
            foreach (var z in FindAll<ZoneDefinition>())
            {
                if (z.zoneKey != "SunpetalGardens" && z.zoneKey != "StarfallCastle") continue;
                foreach (var e in z.encounters) if (e != null) e.evenFight = true;
                EditorUtility.SetDirty(z);
                Debug.Log("[WizardsVRC] Upgraded world data: even fights in " + z.displayName + ".");
            }
        }

        private static void UpgradeTo2()
        {
            var zones = FindAll<ZoneDefinition>();
            var questlines = FindAll<Questline>();
            var report = new List<string>();

            // Monsters: add the new ones; move the Lantern Row monsters up to Lv 4-6 if they're still the old defaults.
            var cat = AssetDatabase.LoadAssetAtPath<MonsterCatalog>(MonstersPath) ?? FindFirst<MonsterCatalog>();
            if (cat != null)
            {
                var defaults = ScriptableObject.CreateInstance<MonsterCatalog>();
                WorldDefaults.FillMonsters(defaults);
                int[] oldLevel = { 0, 0, 0, 0, 0, 1, 2, 4 }, oldHp = { 0, 0, 0, 0, 0, 180, 260, 900 };
                foreach (var d in defaults.monsters)
                {
                    var have = cat.Find(d.id);
                    if (have == null) { cat.monsters.Add(d); report.Add("monster " + d.id + " " + d.name); continue; }
                    if (d.id >= 5 && d.id <= 7 && have.level == oldLevel[d.id] && have.health == oldHp[d.id])
                    {
                        have.level = d.level;
                        have.health = d.health;
                        have.healthPerExtraWizard = d.healthPerExtraWizard;
                        have.xp = d.xp;
                        have.goldMin = d.goldMin;
                        have.goldMax = d.goldMax;
                        if (d.id == 7 && have.dropItem == 61) { have.dropItem = d.dropItem; have.notes = d.notes; }
                        report.Add(d.name + " to level " + d.level);
                    }
                }
                Object.DestroyImmediate(defaults);
                EditorUtility.SetDirty(cat);
            }

            // Zones: the castle hub (unless you already made one) and Sunpetal Gardens.
            bool hasHub = false, hasGardens = false;
            foreach (var z in zones) { hasHub |= z.isHub; hasGardens |= z.zoneKey == "SunpetalGardens"; }
            if (!hasHub) { CreateZone("Zone_StarfallCastle", WorldDefaults.FillStarfallCastle); report.Add("Starfall Castle hub map"); }
            if (!hasGardens) { CreateZone("Zone_SunpetalGardens", WorldDefaults.FillSunpetalGardens); report.Add("Sunpetal Gardens"); }
            foreach (var z in zones)
                if (z.zoneKey == "LanternRow" && z.levelRange == "Lv 1-3") { z.levelRange = "Lv 4-6"; EditorUtility.SetDirty(z); }

            // Questlines: the tutorial (8-12) and the gardens (13-15) unless those save ids are taken; Lantern Row now follows the gardens.
            var used = new HashSet<int>();
            foreach (var ql in questlines) foreach (var q in ql.quests) if (q != null) used.Add(q.saveId);
            if (!used.Contains(8) && !used.Contains(12)) { CreateQuestline("Questline_Tutorial", WorldDefaults.FillTutorialQuests); report.Add("tutorial quests 8-12"); }
            if (!used.Contains(13) && !used.Contains(15)) { CreateQuestline("Questline_SunpetalGardens", WorldDefaults.FillGardenQuests); report.Add("Sunpetal Gardens quests 13-15"); }
            int[] oldMin = { 0, 0, 1, 1, 2, 3, 1, 1 }, newMin = { 0, 0, 3, 4, 4, 5, 3, 3 };
            foreach (var ql in questlines)
            {
                bool dirty = false;
                foreach (var q in ql.quests)
                {
                    if (q == null || q.saveId < 2 || q.saveId > 7) continue;
                    if (q.minLevel == oldMin[q.saveId]) { q.minLevel = newMin[q.saveId]; dirty = true; }
                    if (q.saveId != 2) continue;
                    if (q.prerequisite == QuestManager.QUEST_PROPHECY) { q.prerequisite = 15; dirty = true; report.Add("Lantern Row now opens after Sunpetal Gardens"); }
                    if (q.description == WorldDefaults.OldLanternRowIntro) { q.description = WorldDefaults.LanternRowIntro; dirty = true; }
                    if (q.steps.Count > 0 && q.steps[0].objective == WorldDefaults.OldLanternRowIntroStep) { q.steps[0].objective = WorldDefaults.LanternRowIntroStep; dirty = true; }
                }
                if (dirty) EditorUtility.SetDirty(ql);
            }
            if (report.Count > 0) Debug.Log("[WizardsVRC] Upgraded world data: added/updated " + string.Join(", ", report) + ".");
        }

        private static float NextFreeHeight()
        {
            float h = 600f;
            foreach (var z in FindAll<ZoneDefinition>()) h = Mathf.Max(h, z.height + 100f);
            return h;
        }

        private static void CreateNew<T>(string baseName, System.Action<T> init) where T : ScriptableObject
        {
            EnsureDefaults();
            var asset = ScriptableObject.CreateInstance<T>();
            init(asset);
            string path = AssetDatabase.GenerateUniqueAssetPath(Folder + "/" + baseName + ".asset");
            AssetDatabase.CreateAsset(asset, path);
            AssetDatabase.SaveAssets();
            Selection.activeObject = asset;
            EditorGUIUtility.PingObject(asset);
        }

        public static List<T> FindAll<T>() where T : Object
        {
            var list = new List<T>();
            if (AssetDatabase.IsValidFolder(Folder))
                foreach (string guid in AssetDatabase.FindAssets("t:" + typeof(T).Name, new[] { Folder }))
                {
                    var a = AssetDatabase.LoadAssetAtPath<T>(AssetDatabase.GUIDToAssetPath(guid));
                    if (a != null && !list.Contains(a)) list.Add(a);
                }
            // Also load the files directly, in case the search index hasn't caught up with assets created just now.
            if (Directory.Exists(Folder))
                foreach (string file in Directory.GetFiles(Folder, "*.asset", SearchOption.AllDirectories))
                {
                    var a = AssetDatabase.LoadAssetAtPath<T>(file.Replace('\\', '/'));
                    if (a != null && !list.Contains(a)) list.Add(a);
                }
            return list;
        }

        private static T FindFirst<T>() where T : Object
        {
            var all = FindAll<T>();
            return all.Count > 0 ? all[0] : null;
        }
    }
}
