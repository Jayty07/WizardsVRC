using System.Collections.Generic;
using System.IO;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Animated monster bodies. Every monster is a model made in Blender (Tools/blender/monsters.py, critters.py and
    /// fighters.py), in Assets/WizardsVRC/Models/Monsters as Monster_&lt;id&gt;, rigged as one of five kinds (biped, four-legged
    /// beast, floater, plant, or a special body such as the Kraken or the Juggernaut moved as a whole). Each kind has
    /// keyframed Idle, Walk, Hit, Die and Cast clips (Animator controllers in Assets/WizardsVRC/Generated/Rigs), and a
    /// voice (Audio/Creatures, by Tools/make_creature_sounds.py) for casting, getting hit and dying. A monster you add to
    /// the catalog without a model of its own borrows the body of the one most like it.
    /// Each monster's rig is saved as a prefab once per build and placed as prefab instances, so a street full of them
    /// stays light. Battle bodies stand idle and act out the round (MonsterRig); patrol bodies walk.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string RigDir = "Assets/WizardsVRC/Generated/Rigs";
        private const string CreatureSoundDir = "Assets/WizardsVRC/Audio/Creatures";
        private enum RigKind { Biped, Quadruped, Floater, Plant, Simple }

        private class RigLook
        {
            public RigKind kind;
            public string voice = "Biped";
            public bool heavy;
        }

        private static readonly Dictionary<string, GameObject> _rigPrefabs = new Dictionary<string, GameObject>();
        private static readonly Dictionary<string, RuntimeAnimatorController> _rigControllers = new Dictionary<string, RuntimeAnimatorController>();

        private static void ResetRigs()
        {
            _rigPrefabs.Clear();
            _rigControllers.Clear();
            _tentacleControllers.Clear();
            _monsterModels.Clear();
            if (AssetDatabase.IsValidFolder(RigDir)) AssetDatabase.DeleteAsset(RigDir);
        }

        // ================================================================== looks

        private static bool Has(string s, params string[] words)
        {
            foreach (var w in words) if (s.Contains(w)) return true;
            return false;
        }

        /// <summary>What kind of body a monster gets (which clips move it, how it sounds), from its creature type and name.</summary>
        private static RigLook LookFor(MonsterEntry e)
        {
            string n = (e != null ? e.name : "").ToLowerInvariant();
            string t = (e != null ? e.creatureType : "").ToLowerInvariant();
            var L = new RigLook();
            if (t == "kraken" || t == "tentacle") { L.kind = RigKind.Simple; L.voice = "Deep"; return L; }
            if (t == "locomotive" || t == "ghosttrain") { L.kind = RigKind.Simple; L.voice = "Machine"; return L; }
            if (t == "tumbleweed" || t == "cactus") { L.kind = RigKind.Simple; L.voice = "Plant"; return L; }
            if (t == "plant" || Has(n, "sprout", "briar", "thistle")) { L.kind = RigKind.Plant; L.voice = "Plant"; return L; }
            if (Has(n, "hawk", "moth", "wisp", "sprite", "devil", "ghost", "phantom") || t == "insect")
            {
                L.kind = RigKind.Floater;
                L.voice = Has(n, "hawk") ? "Beast" : "Spirit";
                return L;
            }
            if (t == "beast" || Has(n, "rat", "newt", "crab", "boar", "coyote", "scorpion")) { L.kind = RigKind.Quadruped; L.voice = "Beast"; return L; }
            L.kind = RigKind.Biped;
            L.heavy = t == "construct" || Has(n, "golem", "warden", "dummy");
            L.voice = L.heavy ? "Construct" : "Biped";
            return L;
        }

        // ================================================================== bodies

        private const string MonstersDir = ModelsDir + "/Monsters";
        private static readonly Dictionary<int, string> _monsterModels = new Dictionary<int, string>();

        /// <summary>
        /// The name of a monster's model: its own, or (for one added to the catalog without one) that of the most like it:
        /// moved by the same clips, then of the same creature type and school, then nearest in size.
        /// </summary>
        private static string MonsterModel(MonsterEntry e)
        {
            string found;
            int id = e != null ? e.id : 0;
            if (_monsterModels.TryGetValue(id, out found)) return found;
            if (id > 0 && HasModel("Monsters/Monster_" + id)) return _monsterModels[id] = "Monster_" + id;
            RigKind kind = LookFor(e).kind;
            float best = float.MaxValue;
            if (_monsterCatalog != null)
                foreach (var m in _monsterCatalog.monsters)
                {
                    if (m == null || m.id == id || LookFor(m).kind != kind || !HasModel("Monsters/Monster_" + m.id)) continue;
                    float off = e == null ? m.id : (m.creatureType != e.creatureType ? 100f : 0f) + (m.school != e.school ? 10f : 0f) + Mathf.Abs(m.bodyScale - e.bodyScale);
                    if (off < best) { best = off; found = "Monster_" + m.id; }
                }
            if (e != null && found != null) Debug.LogWarning("[WizardsVRC] " + e.name + " (monster " + id + ") has no model of its own in " + MonstersDir + ": it borrows " + found + "'s.");
            return _monsterModels[id] = found ?? "Monster_" + id;
        }

        /// <summary>
        /// Puts a rigged model's joints and skin under 'body' (an object the clips will be played from: they turn "Bob" and
        /// what's under it). False, with an error in the Console, if the model isn't there or isn't rigged that way.
        /// </summary>
        private static bool RigBody(Transform body, string family, string model)
        {
            string path = ModelsDir + "/" + family + "/" + model + ".fbx";
            GameObject file = ModelAsset(path);
            if (file == null) return false;
            var inst = (GameObject)Object.Instantiate(file);
            var smr = inst.GetComponentInChildren<SkinnedMeshRenderer>(true);
            if (smr == null || inst.transform.Find("Bob") == null)
            {
                Debug.LogError("[WizardsVRC] " + path + " isn't rigged as the game's creatures are (a skinned mesh, and a joint called Bob over the rest). Build it with Tools/blender/build.py " +
                               family.ToLowerInvariant() + " " + model + ".");
                Object.DestroyImmediate(inst);
                return false;
            }
            foreach (var a in inst.GetComponentsInChildren<Animator>(true)) Object.DestroyImmediate(a);   // (the body's own drives it)
            while (inst.transform.childCount > 0) inst.transform.GetChild(0).SetParent(body, false);
            Object.DestroyImmediate(inst);
            DressModel(body, smr, family + "_" + model, ModelsDir + "/" + family + "/" + model + ".png");
            return true;
        }

        /// <summary>The monster's animated body (a prefab instance, built once per monster and kind of use).</summary>
        private static GameObject RiggedMonster(Transform parent, MonsterEntry entry, string name, float scale, bool walking)
        {
            RigLook look = LookFor(entry);
            string model = MonsterModel(entry);
            string key = "Monster_" + (entry != null ? entry.id : 0) + (walking ? "_Walk" : "");
            if (entry != null) _monsterSpecs[entry.id.ToString("000")] = entry;
            GameObject prefab;
            if (!_rigPrefabs.TryGetValue(key, out prefab))
            {
                var temp = new GameObject(key);
                if (!RigBody(temp.transform, "Monsters", model)) Child(temp.transform, "Bob", Vector3.zero);
                SwayTentacles(temp.transform.Find("Bob"), model);
                var anim = temp.AddComponent<Animator>();
                anim.runtimeAnimatorController = RigController(look.kind, walking, look.heavy);
                anim.applyRootMotion = false;
                // Patrolling bodies only loop idle/walk, so off screen they stop entirely; fight bodies keep their clock
                // (a hit or a fall carries on while you look away) and only skip moving their parts.
                anim.cullingMode = walking ? AnimatorCullingMode.CullCompletely : AnimatorCullingMode.CullUpdateTransforms;
                if (!walking)
                {
                    var voice = temp.AddComponent<AudioSource>();
                    voice.playOnAwake = false;
                    voice.spatialBlend = 1f;
                    voice.rolloffMode = AudioRolloffMode.Linear;
                    voice.minDistance = 3f;
                    voice.maxDistance = 30f;
                    voice.dopplerLevel = 0f;
                }
                Directory.CreateDirectory(RigDir);
                prefab = PrefabUtility.SaveAsPrefabAsset(temp, RigDir + "/" + key + ".prefab");
                Object.DestroyImmediate(temp);
                _rigPrefabs[key] = prefab;
            }
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(prefab, parent);
            inst.name = name;
            inst.transform.localPosition = Vector3.zero;
            inst.transform.localRotation = Quaternion.identity;
            inst.transform.localScale = Vector3.one * scale;
            if (!walking)
            {
                var rig = UdonSharpUndo.AddComponent<MonsterRig>(inst);
                rig.animator = inst.GetComponent<Animator>();
                rig.voice = inst.GetComponent<AudioSource>();
                rig.castClip = CreatureClip(look.voice + "_Cast");
                rig.hitClip = CreatureClip(look.voice + "_Hit");
                rig.dieClip = CreatureClip(look.voice + "_Die");
                // Big monsters sound deeper, small ones higher.
                rig.pitch = Mathf.Clamp(1.25f - (scale - 0.6f) * 0.35f, 0.7f, 1.35f);
                _monsterRigs.Add(rig);
            }
            return inst;
        }

        /// <summary>Every MonsterRig made this build (they're added to the behaviours synced to Udon).</summary>
        private static readonly List<MonsterRig> _monsterRigs = new List<MonsterRig>();

        private static AudioClip CreatureClip(string name)
        {
            string path = CreatureSoundDir + "/" + name + ".wav";
            var importer = AssetImporter.GetAtPath(path) as AudioImporter;
            if (importer == null) return null;
            if (!importer.forceToMono || importer.defaultSampleSettings.loadType != AudioClipLoadType.DecompressOnLoad)
            {
                var s = importer.defaultSampleSettings;
                s.loadType = AudioClipLoadType.DecompressOnLoad;
                s.compressionFormat = AudioCompressionFormat.Vorbis;
                s.quality = 0.5f;
                importer.defaultSampleSettings = s;
                importer.forceToMono = true;
                importer.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<AudioClip>(path);
        }

        /// <summary>
        /// The Kraken's arms, and a lone tentacle, curl and sway by themselves: a wave travelling down each from its root to
        /// its tip (joints A0J0 > A0J1 > ... under Bob, another arm's A1J0 ...), on an Animator of their own under the body's.
        /// </summary>
        private static void SwayTentacles(Transform bob, string key)
        {
            if (bob == null || bob.Find("A0J0") == null) return;
            RuntimeAnimatorController rc;
            if (!_tentacleControllers.TryGetValue(key, out rc) || rc == null)
            {
                const float seconds = 3f;
                Directory.CreateDirectory(RigDir);
                var ctrl = AnimatorController.CreateAnimatorControllerAtPath(RigDir + "/Tentacles_" + key + ".controller");
                var clip = NewClip("Sway", true);
                for (int arm = 0; ; arm++)
                {
                    string path = "A" + arm + "J0";
                    Transform joint = bob.Find(path);
                    if (joint == null) break;
                    // Which way the arm leans out (a tentacle rising straight up counts as leaning forward): it curls over
                    // that way and back, and sways across it.
                    Vector3 lean = joint.localPosition;
                    lean.y = 0f;
                    lean = lean.sqrMagnitude > 0.04f ? lean.normalized : Vector3.forward;
                    for (int j = 0; joint != null; j++)
                    {
                        float curl = 2.5f + j * 1.9f, sway = 2f + j * 1.2f, phase = arm * 0.17f - j * 0.09f;
                        Wave(clip, path, "rotx", seconds, 1, 0f, curl * lean.z, phase);
                        Wave(clip, path, "rotz", seconds, 1, 0f, -curl * lean.x, phase);
                        Wave(clip, path, "roty", seconds, 1, 0f, sway, phase + 0.25f);
                        path += "/A" + arm + "J" + (j + 1);
                        joint = bob.Find(path);
                    }
                }
                AssetDatabase.AddObjectToAsset(clip, ctrl);
                ctrl.layers[0].stateMachine.AddState("Sway").motion = clip;
                _tentacleControllers[key] = rc = ctrl;
            }
            var anim = bob.gameObject.AddComponent<Animator>();
            anim.runtimeAnimatorController = rc;
            anim.applyRootMotion = false;
            anim.cullingMode = AnimatorCullingMode.CullCompletely;
        }

        private static readonly Dictionary<string, RuntimeAnimatorController> _tentacleControllers = new Dictionary<string, RuntimeAnimatorController>();

        /// <summary>A unit cube mesh (the PSX primitives' size: -0.5..0.5).</summary>
        private static Mesh BoxMesh()
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Mesh m = go.GetComponent<MeshFilter>().sharedMesh;
            Object.DestroyImmediate(go);
            return m;
        }

        // ================================================================== clips and controllers

        /// <summary>Keys on one property: pairs of (time, value). Rotations are local Euler degrees, positions metres.</summary>
        private static void Keys(AnimationClip clip, string path, string prop, params float[] tv)
        {
            // Times must rise: a key at (or before) the previous key's time replaces that key's value (AnimationCurve would
            // otherwise drop it and the tangent loop below would run past the end).
            var list = new System.Collections.Generic.List<Keyframe>();
            for (int i = 0; i + 1 < tv.Length; i += 2)
            {
                if (list.Count > 0 && tv[i] <= list[list.Count - 1].time + 0.0001f)
                {
                    var last = list[list.Count - 1];
                    list[list.Count - 1] = new Keyframe(last.time, tv[i + 1]);
                    continue;
                }
                list.Add(new Keyframe(tv[i], tv[i + 1]));
            }
            var curve = new AnimationCurve(list.ToArray());
            for (int i = 0; i < curve.length; i++)
            {
                AnimationUtility.SetKeyLeftTangentMode(curve, i, AnimationUtility.TangentMode.ClampedAuto);
                AnimationUtility.SetKeyRightTangentMode(curve, i, AnimationUtility.TangentMode.ClampedAuto);
            }
            string p = prop.StartsWith("rot") ? "localEulerAnglesRaw." + prop.Substring(3) : prop.StartsWith("pos") ? "m_LocalPosition." + prop.Substring(3) : "m_LocalScale." + prop.Substring(5);
            AnimationUtility.SetEditorCurve(clip, EditorCurveBinding.FloatCurve(path, typeof(Transform), p), curve);
        }

        /// <summary>A whole-number cycle of a sine on one property (for flaps and sways): 'cycles' over 'len' seconds.</summary>
        private static void Wave(AnimationClip clip, string path, string prop, float len, int cycles, float centre, float amp, float phase = 0f)
        {
            int steps = Mathf.Max(8, cycles * 8);
            var tv = new float[(steps + 1) * 2];
            for (int i = 0; i <= steps; i++)
            {
                float t = i / (float)steps * len;
                tv[i * 2] = t;
                tv[i * 2 + 1] = centre + amp * Mathf.Sin((t / len * cycles + phase) * Mathf.PI * 2f);
            }
            Keys(clip, path, prop, tv);
        }

        private static AnimationClip NewClip(string name, bool loop)
        {
            var clip = new AnimationClip { name = name, frameRate = 30 };
            var settings = AnimationUtility.GetAnimationClipSettings(clip);
            settings.loopTime = loop;
            AnimationUtility.SetAnimationClipSettings(clip, settings);
            return clip;
        }

        /// <summary>The five clips for a kind of rig.</summary>
        private static AnimationClip[] RigClips(RigKind kind)
        {
            var idle = NewClip("Idle", true);
            var walk = NewClip("Walk", true);
            var hit = NewClip("Hit", false);
            var cast = NewClip("Cast", false);
            var die = NewClip("Die", false);
            switch (kind)
            {
                case RigKind.Biped:
                    Wave(idle, "Bob", "posy", 2f, 1, 0.015f, 0.015f);
                    Wave(idle, "Bob/Hips/ArmL", "rotz", 2f, 1, -8f, 3f);
                    Wave(idle, "Bob/Hips/ArmR", "rotz", 2f, 1, 8f, 3f, 0.5f);
                    Keys(idle, "Bob/Hips/Head", "roty", 0, -6, 1, 6, 2, -6);
                    Wave(walk, "Bob/LegL", "rotx", 0.8f, 1, 0, 30f);
                    Wave(walk, "Bob/LegR", "rotx", 0.8f, 1, 0, 30f, 0.5f);
                    Wave(walk, "Bob/Hips/ArmL", "rotx", 0.8f, 1, 0, 25f, 0.5f);
                    Wave(walk, "Bob/Hips/ArmR", "rotx", 0.8f, 1, 0, 25f);
                    Wave(walk, "Bob", "posy", 0.8f, 2, 0.03f, 0.03f, 0.25f);
                    Keys(hit, "Bob", "rotx", 0, 0, 0.08f, -18, 0.25f, 4, 0.45f, 0);
                    Keys(hit, "Bob", "posz", 0, 0, 0.1f, -0.25f, 0.45f, 0);
                    Keys(hit, "Bob/Hips/Head", "rotx", 0, 0, 0.1f, -22, 0.45f, 0);
                    Keys(cast, "Bob/Hips/ArmR", "rotx", 0, 0, 0.3f, -160, 0.55f, -160, 0.7f, -60, 1f, 0);
                    Keys(cast, "Bob/Hips/ArmL", "rotx", 0, 0, 0.3f, -110, 0.55f, -120, 0.7f, -40, 1f, 0);
                    Keys(cast, "Bob", "rotx", 0, 0, 0.3f, -8, 0.55f, -8, 0.7f, 12, 1f, 0);
                    Keys(cast, "Bob/Hips/Head", "rotx", 0, 0, 0.3f, -15, 0.7f, 10, 1f, 0);
                    Keys(die, "Bob", "rotx", 0, 0, 0.15f, -10, 0.6f, -95, 0.75f, -86, 0.9f, -90, 1.2f, -90);
                    Keys(die, "Bob", "posy", 0, 0, 0.15f, 0.1f, 0.6f, 0.05f, 1.2f, 0.05f);
                    Keys(die, "Bob/Hips/ArmL", "rotz", 0, 0, 0.6f, -60, 1.2f, -60);
                    Keys(die, "Bob/Hips/ArmR", "rotz", 0, 0, 0.6f, 60, 1.2f, 60);
                    break;
                case RigKind.Quadruped:
                    Wave(idle, "Bob", "posy", 2f, 1, 0.01f, 0.012f);
                    Keys(idle, "Bob/Hips/Head", "rotx", 0, 0, 1, 6, 2, 0);
                    Wave(idle, "Bob/Hips/Tail", "roty", 2f, 2, 0, 15f);
                    Wave(idle, "Bob/Hips/ClawL", "roty", 2f, 2, 0, 10f);
                    Wave(idle, "Bob/Hips/ClawR", "roty", 2f, 2, 0, 10f, 0.5f);
                    Wave(walk, "Bob/LegFL", "rotx", 0.6f, 1, 0, 28f);
                    Wave(walk, "Bob/LegBR", "rotx", 0.6f, 1, 0, 28f);
                    Wave(walk, "Bob/LegFR", "rotx", 0.6f, 1, 0, 28f, 0.5f);
                    Wave(walk, "Bob/LegBL", "rotx", 0.6f, 1, 0, 28f, 0.5f);
                    Wave(walk, "Bob", "posy", 0.6f, 2, 0.03f, 0.03f);
                    Wave(walk, "Bob/Hips/Tail", "roty", 0.6f, 1, 0, 20f);
                    Keys(hit, "Bob", "rotz", 0, 0, 0.08f, 15, 0.25f, -5, 0.45f, 0);
                    Keys(hit, "Bob", "posz", 0, 0, 0.1f, -0.3f, 0.45f, 0);
                    Keys(cast, "Bob", "rotx", 0, 0, 0.35f, -25, 0.55f, -25, 0.7f, 10, 1f, 0);
                    Keys(cast, "Bob/Hips/Head", "rotx", 0, 0, 0.35f, -20, 0.55f, -20, 0.7f, 15, 1f, 0);
                    Keys(cast, "Bob", "posz", 0, 0, 0.35f, -0.2f, 0.55f, -0.2f, 0.7f, 0.8f, 1f, 0);
                    Keys(cast, "Bob/Hips/ClawL", "roty", 0, 0, 0.5f, -35, 0.7f, 20, 1f, 0);
                    Keys(cast, "Bob/Hips/ClawR", "roty", 0, 0, 0.5f, 35, 0.7f, -20, 1f, 0);
                    Keys(die, "Bob", "rotz", 0, 0, 0.15f, -10, 0.6f, 90, 0.75f, 82, 0.9f, 88, 1.2f, 88);
                    Keys(die, "Bob/Hips/Head", "rotx", 0, 0, 0.6f, 25, 1.2f, 25);
                    break;
                case RigKind.Floater:
                    Wave(idle, "Bob", "posy", 2f, 1, 0.1f, 0.12f);
                    Wave(idle, "Bob/Hips/WingL", "rotz", 2f, 8, 0, 35f);
                    Wave(idle, "Bob/Hips/WingR", "rotz", 2f, 8, 0, -35f);
                    Wave(idle, "Bob/Hips/Tail", "rotz", 2f, 2, 0, 18f);
                    Wave(walk, "Bob", "posy", 1f, 1, 0.12f, 0.1f);
                    Keys(walk, "Bob", "rotx", 0, 10, 1, 10);
                    Wave(walk, "Bob/Hips/WingL", "rotz", 1f, 6, 0, 40f);
                    Wave(walk, "Bob/Hips/WingR", "rotz", 1f, 6, 0, -40f);
                    Wave(walk, "Bob/Hips/Tail", "rotz", 1f, 2, 0, 22f);
                    Keys(hit, "Bob", "posz", 0, 0, 0.1f, -0.4f, 0.45f, 0);
                    Keys(hit, "Bob", "rotz", 0, 0, 0.1f, 20, 0.25f, -12, 0.45f, 0);
                    Keys(cast, "Bob", "scalex", 0, 1, 0.45f, 1.25f, 0.7f, 0.9f, 1f, 1);
                    Keys(cast, "Bob", "scaley", 0, 1, 0.45f, 1.25f, 0.7f, 0.9f, 1f, 1);
                    Keys(cast, "Bob", "scalez", 0, 1, 0.45f, 1.25f, 0.7f, 0.9f, 1f, 1);
                    Keys(cast, "Bob", "roty", 0, 0, 0.6f, 360, 1f, 360);
                    Keys(cast, "Bob", "posz", 0, 0, 0.6f, 0, 0.75f, 0.7f, 1f, 0);
                    Keys(die, "Bob", "posy", 0, 0.1f, 1.2f, -0.9f);
                    Keys(die, "Bob", "roty", 0, 0, 1.2f, 540);
                    Keys(die, "Bob", "scalex", 0, 1, 1.2f, 0.15f);
                    Keys(die, "Bob", "scaley", 0, 1, 1.2f, 0.15f);
                    Keys(die, "Bob", "scalez", 0, 1, 1.2f, 0.15f);
                    break;
                case RigKind.Plant:
                    Keys(idle, "Bob", "scaley", 0, 1, 1, 1.05f, 2, 1);
                    Wave(idle, "Bob/Hips/ArmL", "rotz", 2f, 1, 0, 10f);
                    Wave(idle, "Bob/Hips/ArmR", "rotz", 2f, 1, 0, -10f);
                    Keys(walk, "Bob", "posy", 0, 0, 0.3f, 0.3f, 0.6f, 0);
                    Keys(walk, "Bob", "scaley", 0, 0.88f, 0.3f, 1.1f, 0.6f, 0.88f);
                    Wave(walk, "Bob/Hips/ArmL", "rotz", 0.6f, 1, 0, 20f);
                    Wave(walk, "Bob/Hips/ArmR", "rotz", 0.6f, 1, 0, -20f);
                    Keys(hit, "Bob", "scaley", 0, 1, 0.1f, 0.8f, 0.3f, 1.05f, 0.45f, 1);
                    Keys(hit, "Bob", "rotx", 0, 0, 0.1f, -15, 0.45f, 0);
                    Keys(cast, "Bob", "scaley", 0, 1, 0.4f, 1.25f, 0.6f, 1.25f, 0.75f, 0.9f, 1f, 1);
                    Keys(cast, "Bob/Hips/ArmL", "rotz", 0, 0, 0.4f, 70, 0.75f, -10, 1f, 0);
                    Keys(cast, "Bob/Hips/ArmR", "rotz", 0, 0, 0.4f, -70, 0.75f, 10, 1f, 0);
                    Keys(die, "Bob", "rotx", 0, 0, 0.8f, 80, 1.2f, 80);
                    Keys(die, "Bob", "scaley", 0, 1, 1.2f, 0.5f);
                    break;
                default:   // Simple: the whole special body moves
                    Wave(idle, "Bob", "posy", 2f, 1, 0.04f, 0.04f);
                    Wave(walk, "Bob", "posy", 1f, 2, 0.06f, 0.06f);
                    Wave(walk, "Bob", "rotz", 1f, 1, 0, 4f);
                    Keys(hit, "Bob", "posz", 0, 0, 0.1f, -0.4f, 0.45f, 0);
                    Keys(hit, "Bob", "rotx", 0, 0, 0.1f, -8, 0.45f, 0);
                    Keys(cast, "Bob", "scalex", 0, 1, 0.4f, 1.15f, 0.7f, 1, 1f, 1);
                    Keys(cast, "Bob", "scaley", 0, 1, 0.4f, 1.15f, 0.7f, 1, 1f, 1);
                    Keys(cast, "Bob", "scalez", 0, 1, 0.4f, 1.15f, 0.7f, 1, 1f, 1);
                    Keys(cast, "Bob", "posz", 0, 0, 0.4f, -0.2f, 0.65f, 0.7f, 1f, 0);
                    Keys(die, "Bob", "posy", 0, 0, 1.2f, -1.5f);
                    Keys(die, "Bob", "rotz", 0, 0, 1.2f, 25);
                    Keys(die, "Bob", "scalex", 0, 1, 1.2f, 0.3f);
                    Keys(die, "Bob", "scaley", 0, 1, 1.2f, 0.3f);
                    Keys(die, "Bob", "scalez", 0, 1, 1.2f, 0.3f);
                    break;
            }
            var all = new[] { idle, walk, hit, cast, die };
            // Hit, Cast and Die start from the rest pose, so their first keys are the rest values.
            CompleteClips(all, new[] { 2, 3, 4, 0, 1 });
            return all;
        }

        /// <summary>
        /// Makes every clip set every property any of them animates (the ones it doesn't move held at rest). An Animator
        /// switched off and on again (a body hidden between fights) takes whatever pose it was left in as its resting pose,
        /// so without this a monster that died stayed knocked over: idle never touched the parts the fall had turned.
        /// 'order' says which clips' first keys count as the rest values, most trusted first.
        /// </summary>
        private static void CompleteClips(AnimationClip[] clips, int[] order)
        {
            var rest = new Dictionary<string, float>();
            var bindings = new Dictionary<string, EditorCurveBinding>();
            foreach (int i in order)
                foreach (var b in AnimationUtility.GetCurveBindings(clips[i]))
                {
                    string key = b.path + "|" + b.propertyName;
                    if (rest.ContainsKey(key)) continue;
                    AnimationCurve c = AnimationUtility.GetEditorCurve(clips[i], b);
                    if (c == null || c.length == 0) continue;
                    rest[key] = c.keys[0].value;
                    bindings[key] = b;
                }
            foreach (var clip in clips)
            {
                var has = new HashSet<string>();
                foreach (var b in AnimationUtility.GetCurveBindings(clip)) has.Add(b.path + "|" + b.propertyName);
                float len = Mathf.Max(clip.length, 0.1f);
                foreach (var kv in rest)
                    if (!has.Contains(kv.Key)) AnimationUtility.SetEditorCurve(clip, bindings[kv.Key], AnimationCurve.Constant(0f, len, kv.Value));
            }
        }

        /// <summary>
        /// The Animator controller for a summoned spell creature: it starts in Idle and BattleClient cues each beat of the
        /// attack with a trigger from any state: Walk (the run in), Cast (rearing up, the blow), Hit (thrown back off the
        /// target), Die, and Idle to settle. Cast and Hit go back to Idle on their own.
        /// </summary>
        private static RuntimeAnimatorController SpellRigController(RigKind kind, bool heavy)
        {
            string key = "Spell_" + kind + (heavy ? "_Heavy" : "");
            RuntimeAnimatorController rc;
            if (_rigControllers.TryGetValue(key, out rc)) return rc;
            Directory.CreateDirectory(RigDir);
            var ctrl = AnimatorController.CreateAnimatorControllerAtPath(RigDir + "/Rig_" + key + ".controller");
            var clips = RigClips(kind);
            foreach (var c in clips) AssetDatabase.AddObjectToAsset(c, ctrl);
            var sm = ctrl.layers[0].stateMachine;
            float speed = heavy ? 0.8f : 1f;
            string[] names = { "Idle", "Walk", "Hit", "Cast", "Die" };
            var states = new AnimatorState[5];
            for (int i = 0; i < 5; i++)
            {
                states[i] = sm.AddState(names[i]);
                states[i].motion = clips[i];
                states[i].speed = i == 1 ? speed * 1.6f : speed;   // a run, not a stroll
                ctrl.AddParameter(names[i], AnimatorControllerParameterType.Trigger);
                var t = sm.AddAnyStateTransition(states[i]);
                t.AddCondition(AnimatorConditionMode.If, 0, names[i]);
                t.duration = 0.06f;
                t.hasExitTime = false;
                t.canTransitionToSelf = i == 2 || i == 3;
            }
            sm.defaultState = states[0];
            foreach (int i in new[] { 2, 3 })
            {
                var back = states[i].AddTransition(states[0]);
                back.hasExitTime = true;
                back.exitTime = 0.95f;
                back.duration = 0.1f;
            }
            EditorUtility.SetDirty(ctrl);
            AssetDatabase.SaveAssets();
            _rigControllers[key] = ctrl;
            return ctrl;
        }

        /// <summary>
        /// The Animator controller for a kind of rig: battle bodies start in Idle and take the Cast, Hit and Die triggers
        /// (Hit and Cast go back to Idle; Die holds); patrol bodies only walk. Heavy constructs move a little slower.
        /// </summary>
        private static RuntimeAnimatorController RigController(RigKind kind, bool walking, bool heavy)
        {
            string key = kind + (walking ? "_Walk" : "") + (heavy ? "_Heavy" : "");
            RuntimeAnimatorController rc;
            if (_rigControllers.TryGetValue(key, out rc)) return rc;
            Directory.CreateDirectory(RigDir);
            string path = RigDir + "/Rig_" + key + ".controller";
            var ctrl = AnimatorController.CreateAnimatorControllerAtPath(path);
            var clips = RigClips(kind);
            foreach (var c in clips) AssetDatabase.AddObjectToAsset(c, ctrl);
            var sm = ctrl.layers[0].stateMachine;
            float speed = heavy ? 0.75f : 1f;
            if (walking)
            {
                var w = sm.AddState("Walk");
                w.motion = clips[1];
                w.speed = speed;
                sm.defaultState = w;
            }
            else
            {
                foreach (var p in new[] { "Cast", "Hit", "Die" }) ctrl.AddParameter(p, AnimatorControllerParameterType.Trigger);
                var idle = sm.AddState("Idle");
                idle.motion = clips[0];
                idle.speed = speed;
                var hit = sm.AddState("Hit");
                hit.motion = clips[2];
                var cast = sm.AddState("Cast");
                cast.motion = clips[3];
                cast.speed = speed;
                var die = sm.AddState("Die");
                die.motion = clips[4];
                sm.defaultState = idle;
                foreach (var from in new[] { idle, hit, cast })
                {
                    var td = from.AddTransition(die);
                    td.AddCondition(AnimatorConditionMode.If, 0, "Die");
                    td.duration = 0.05f;
                    td.hasExitTime = false;
                    var th = from.AddTransition(hit);
                    th.AddCondition(AnimatorConditionMode.If, 0, "Hit");
                    th.duration = 0.05f;
                    th.hasExitTime = false;
                    if (from != cast)
                    {
                        var tc = from.AddTransition(cast);
                        tc.AddCondition(AnimatorConditionMode.If, 0, "Cast");
                        tc.duration = 0.08f;
                        tc.hasExitTime = false;
                    }
                }
                foreach (var back in new[] { hit, cast })
                {
                    var tb = back.AddTransition(idle);
                    tb.hasExitTime = true;
                    tb.exitTime = 0.95f;
                    tb.duration = 0.1f;
                }
            }
            EditorUtility.SetDirty(ctrl);
            AssetDatabase.SaveAssets();
            _rigControllers[key] = ctrl;
            return ctrl;
        }
    }
}
