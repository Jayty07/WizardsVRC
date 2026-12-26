using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The creatures the spells call up (Scripts/SpellStars.cs, SPELL_ANIMATIONS.md): every staged spell's own, modelled, rigged and
    /// animated in Tools/blender/stars_*.py. A creature is Models/Summons/Spell_&lt;id&gt;; what it throws, if it throws anything, is
    /// Shot_&lt;id&gt;; the stage its school stands it on is Set_&lt;look&gt;. How they all perform is Models/Summons/Stars.txt, which this turns
    /// into animation clips and controllers (Generated/Stars; made again only when a creature's entry changes), particle systems
    /// and the tables SpellStars plays them from. To change one, change its Python and run Tools/blender/build.py summons &lt;id&gt;; or
    /// edit its model in Art/Blender/Summons.blend (keep its joints' names) and export it over its FBX.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string StarsTxt = ModelsDir + "/Summons/Stars.txt";
        private const string StarClipDir = "Assets/WizardsVRC/Generated/Stars";
        /// <summary>The stages' entries are numbered from here, by look: the seven schools, General, Tech.</summary>
        private const int StarSet = 1000;
        private static readonly string[] StarProps =
        {
            "localEulerAnglesRaw.x", "localEulerAnglesRaw.y", "localEulerAnglesRaw.z", "m_LocalPosition.x", "m_LocalPosition.y", "m_LocalPosition.z",
            "m_LocalScale.x", "m_LocalScale.y", "m_LocalScale.z",
        };

        private class StarEntry
        {
            public int id;
            public string name;
            public float tall = 2f, high = 2f, wide = 2f, pitch = 1f, cryA = -1f, cryB = -1f, call = 0.55f, card = 0.84f, see = 1f, ahead = 0f;
            public int does;
            public bool flies;
            public string voice = "Spirit";
            public string eyeAt = "", mouthAt = "", midAt = "";
            public Vector3 eye, mouth, mid;
            public string[] joints = new string[0];
            public readonly List<string[]> clips = new List<string[]>();                 // name, seconds, loops
            public readonly List<List<string[]>> curves = new List<List<string[]>>();    // by clip: joint, channel, keys
            public readonly List<string[]> sheds = new List<string[]>();
            public uint stamp = 2166136261;
            // what's been built of it
            public GameObject holder;
            public Transform root, eyeJoint, mouthJoint, midJoint;
            public Animator animator;
            public readonly List<ParticleSystem> motes = new List<ParticleSystem>();
            public readonly List<Transform> shots = new List<Transform>();
        }

        private static Dictionary<int, StarEntry> _stars;

        private static float StarNum(string s) { return float.Parse(s, CultureInfo.InvariantCulture); }

        private static float[] StarNums(string s)
        {
            var p = s.Split(',');
            var v = new float[p.Length];
            for (int i = 0; i < v.Length; i++) v[i] = StarNum(p[i]);
            return v;
        }

        private static Vector3 StarVec(string s) { var v = StarNums(s); return new Vector3(v[0], v[1], v[2]); }

        /// <summary>Stars.txt, read once a build.</summary>
        private static Dictionary<int, StarEntry> Stars()
        {
            if (_stars != null) return _stars;
            _stars = new Dictionary<int, StarEntry>();
            if (!File.Exists(StarsTxt))
            {
                Debug.LogError("[WizardsVRC] No " + StarsTxt + ": the spells have no creatures. Get it from the repo, or build it with Tools/blender/build.py summons.");
                return _stars;
            }
            StarEntry e = null;
            foreach (var line in File.ReadAllLines(StarsTxt))
            {
                if (line.Length < 2 || line[0] == '#') continue;
                var q = line.Split('|');
                if (line[0] == 's') { e = new StarEntry { id = int.Parse(q[1]), name = q[2] }; _stars[e.id] = e; }
                if (e == null) continue;
                foreach (char c in line) e.stamp = unchecked((e.stamp ^ c) * 16777619);
                switch (line[0])
                {
                    case 'a':
                        e.tall = StarNum(q[1]); e.high = StarNum(q[2]); e.wide = StarNum(q[3]) * e.tall / Mathf.Max(0.01f, e.high); e.does = int.Parse(q[4]); e.flies = q[5] == "1";
                        e.pitch = StarNum(q[6]); e.voice = q[7]; e.cryA = StarNum(q[8]); e.cryB = StarNum(q[9]); e.call = StarNum(q[10]); e.card = StarNum(q[11]);
                        if (q.Length > 12) e.see = StarNum(q[12]);
                        if (q.Length > 13) e.ahead = StarNum(q[13]);
                        break;
                    case 'p':
                        if (q[1] == "eye") { e.eyeAt = q[2]; e.eye = StarVec(q[3]); }
                        else if (q[1] == "mid") { e.midAt = q[2]; e.mid = StarVec(q[3]); }
                        else { e.mouthAt = q[2]; e.mouth = StarVec(q[3]); }
                        break;
                    case 'e': e.sheds.Add(q); break;
                    case 'j':
                        e.joints = new string[q.Length - 1];
                        for (int i = 1; i < q.Length; i++) e.joints[i - 1] = q[i];
                        break;
                    case 'c': e.clips.Add(new[] { q[1], q[2], q[3] }); e.curves.Add(new List<string[]>()); break;
                    case 'k': e.curves[e.curves.Count - 1].Add(new[] { q[1], q[2], q[3] }); break;
                }
            }
            return _stars;
        }

        private static StarEntry StarOf(int id)
        {
            StarEntry e;
            return Stars().TryGetValue(id, out e) && HasModel("Summons/" + StarModel(id)) ? e : null;
        }

        private static string StarModel(int id) { return id >= StarSet ? "Set_" + (id - StarSet) : "Spell_" + id; }

        // ================================================================== its clips

        // All of a clip's curves at once, where this Unity can (AnimationUtility.SetEditorCurves): one at a time, it works the whole clip
        // over again for each of them, and there are some twenty thousand.
        private static readonly System.Reflection.MethodInfo CurvesAtOnce = typeof(AnimationUtility).GetMethod("SetEditorCurves",
            new[] { typeof(AnimationClip), typeof(EditorCurveBinding[]), typeof(AnimationCurve[]) });

        private static void SetCurves(AnimationClip clip, List<EditorCurveBinding> where, List<AnimationCurve> curves)
        {
            if (CurvesAtOnce != null) CurvesAtOnce.Invoke(null, new object[] { clip, where.ToArray(), curves.ToArray() });
            else for (int i = 0; i < where.Count; i++) AnimationUtility.SetEditorCurve(clip, where[i], curves[i]);
        }

        /// <summary>
        /// A creature's controller: a state for each of its clips and nothing between them, since SpellStars says every frame which
        /// one it's in and how far through. Every clip sets every joint any of them moves, so none leaves another's pose behind.
        /// </summary>
        private static RuntimeAnimatorController StarController(StarEntry e, Transform rig)
        {
            string path = StarClipDir + "/" + StarModel(e.id) + "_" + e.stamp.ToString("x8") + ".controller";
            var made = AssetDatabase.LoadAssetAtPath<AnimatorController>(path);
            if (made != null) return made;
            Directory.CreateDirectory(StarClipDir);
            foreach (var old in Directory.GetFiles(StarClipDir, StarModel(e.id) + "_*.controller")) AssetDatabase.DeleteAsset(old.Replace('\\', '/'));
            var ctrl = AnimatorController.CreateAnimatorControllerAtPath(path);
            var sm = ctrl.layers[0].stateMachine;
            for (int c = 0; c < e.clips.Count; c++)
            {
                float len = StarNum(e.clips[c][1]);
                var clip = NewClip(e.clips[c][0], e.clips[c][2] == "1");
                var where = new List<EditorCurveBinding>();
                var curves = new List<AnimationCurve>();
                foreach (var k in e.curves[c])
                {
                    string joint = e.joints[int.Parse(k[0])];
                    int prop = int.Parse(k[1]);
                    // (A step is from where the joint lies at rest.)
                    float rest = 0f;
                    if (prop >= 3 && prop <= 5)
                    {
                        Transform t = rig.Find(joint);
                        if (t != null) rest = t.localPosition[prop - 3];
                    }
                    byte[] raw = System.Convert.FromBase64String(k[2]);
                    int n = raw.Length / 6;
                    var keys = new Keyframe[Mathf.Max(2, n)];
                    for (int i = 0; i < n; i++)
                    {
                        float t = Mathf.HalfToFloat(System.BitConverter.ToUInt16(raw, i * 6)), v = Mathf.HalfToFloat(System.BitConverter.ToUInt16(raw, i * 6 + 2)), m = Mathf.HalfToFloat(System.BitConverter.ToUInt16(raw, i * 6 + 4));
                        keys[i] = new Keyframe(t * len, v + rest, m / len, m / len);
                    }
                    if (n == 1)
                    {
                        keys[0] = new Keyframe(0f, keys[0].value, 0f, 0f);
                        keys[1] = new Keyframe(len, keys[0].value, 0f, 0f);
                    }
                    where.Add(EditorCurveBinding.FloatCurve(joint, typeof(Transform), StarProps[prop]));
                    curves.Add(new AnimationCurve(keys));
                }
                SetCurves(clip, where, curves);
                AssetDatabase.AddObjectToAsset(clip, ctrl);
                var st = sm.AddState(e.clips[c][0]);
                st.motion = clip;
                if (e.clips[c][0] == "Idle") sm.defaultState = st;
            }
            EditorUtility.SetDirty(ctrl);
            return ctrl;
        }

        // ================================================================== its body, and what comes off it

        private static Material MoteMat(float solid)
        {
            int s = Mathf.RoundToInt(solid * 20f);
            var shader = Shader.Find("WizardsVRC/PSX Mote");
            if (shader == null) { Debug.LogError("[WizardsVRC] Shader WizardsVRC/PSX Mote is missing; the spells' creatures shed nothing."); return null; }
            Directory.CreateDirectory(MaterialsDir);
            string path = MaterialsDir + "/PSX_Mote_" + s + ".mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(shader);
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.shader = shader;
            mat.mainTexture = PixelTexture(SpriteSheet);
            mat.SetFloat("_Solid", s / 20f);
            EditorUtility.SetDirty(mat);
            return mat;
        }

        /// <summary>
        /// A material that is one picture off the sheet, in one colour: for particles whose picture has to change with the school of
        /// whoever casts (SpellCinematic.Recolor puts another of these on them).
        /// </summary>
        private static Material LookMat(string name, int cell, Color tint, float solid)
        {
            Material plain = MoteMat(solid);
            if (plain == null) return null;
            string path = MaterialsDir + "/" + name + ".mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(plain.shader);
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.shader = plain.shader;
            mat.mainTexture = plain.mainTexture;
            mat.mainTextureScale = Vector2.one / 16f;
            mat.mainTextureOffset = new Vector2(cell % 16, 15 - cell / 16) / 16f;
            mat.SetFloat("_Solid", solid);
            mat.SetColor("_Tint", tint);
            EditorUtility.SetDirty(mat);
            return mat;
        }

        /// <summary>Particles that are pictures (LookMat): each leaning its own way and turning a little, and none ever filling the film's picture.</summary>
        private static void PictureFx(ParticleSystem ps, float lean = 0.5f)
        {
            var main = ps.main;
            main.startRotation = new ParticleSystem.MinMaxCurve(-lean, lean);
            var rot = ps.rotationOverLifetime;
            rot.enabled = true;
            rot.z = new ParticleSystem.MinMaxCurve(-1.4f, 1.4f);
            ps.GetComponent<ParticleSystemRenderer>().maxParticleSize = 0.24f;
        }

        /// <summary>
        /// Gives particles their picture off the sheet (Textures/Hub/Sprites.png, sixteen by sixteen; which is where:
        /// Tools/blender/psxkit/sprites.py). at: the cell; frames: how many; go: 0 = through them once, 1 = any one of them, 2 = round and round.
        /// </summary>
        private static void Pictures(ParticleSystem ps, int at, int frames, int go)
        {
            var tex = ps.textureSheetAnimation;
            tex.enabled = true;
            tex.mode = ParticleSystemAnimationMode.Grid;
            tex.numTilesX = 16;
            tex.numTilesY = 16;
            tex.animation = ParticleSystemAnimationType.WholeSheet;
            if (go == 1)
            {
                tex.startFrame = new ParticleSystem.MinMaxCurve((at + 0.05f) / 256f, (at + frames - 0.05f) / 256f);
                tex.frameOverTime = new ParticleSystem.MinMaxCurve(0f);
                return;
            }
            tex.startFrame = new ParticleSystem.MinMaxCurve((at + 0.5f) / 256f);
            var run = new AnimationCurve();
            int rounds = go == 2 && frames > 1 ? 2 : 1;
            for (int r = 0; r < rounds; r++)
            {
                run.AddKey(new Keyframe(r / (float)rounds + (r > 0 ? 0.001f : 0f), 0f, 0f, 0f));
                run.AddKey(new Keyframe((r + 1) / (float)rounds, (frames - 0.52f) / 256f, 0f, 0f));
            }
            for (int i = 0; i < run.length; i++)
            {
                AnimationUtility.SetKeyLeftTangentMode(run, i, AnimationUtility.TangentMode.Linear);
                AnimationUtility.SetKeyRightTangentMode(run, i, AnimationUtility.TangentMode.Linear);
            }
            tex.frameOverTime = new ParticleSystem.MinMaxCurve(1f, run);
        }

        /// <summary>What bursts off a caster of each school (by look: the seven schools, General, Tech): cell, frames, how they go, how solid.</summary>
        private static readonly float[,] LookPictures =
        {
            { 0, 8, 2, 0.7f }, { 36, 3, 1, 0.6f }, { 84, 4, 1, 0.2f }, { 39, 4, 2, 1f }, { 126, 2, 2, 0.45f }, { 104, 4, 1, 1f }, { 64, 8, 1, 0.4f }, { 20, 2, 1, 0.6f }, { 47, 1, 1, 0.4f },
        };

        private static void BurstPictures(ParticleSystem ps, int look)
        {
            int k = Mathf.Clamp(look, 0, LookPictures.GetLength(0) - 1);
            Pictures(ps, (int)LookPictures[k, 0], (int)LookPictures[k, 1], (int)LookPictures[k, 2]);
            ps.GetComponent<ParticleSystemRenderer>().sharedMaterial = MoteMat(LookPictures[k, 3]);
        }

        /// <summary>
        /// One thing that comes off a creature (spellkit.py: MOTES): a particle system on one of its joints, in the world's space so
        /// that it's left behind as the creature moves. SpellStars starts and stops it.
        /// </summary>
        private static ParticleSystem StarMote(Transform body, string[] q)
        {
            Transform joint = body.Find(q[2]);
            if (joint == null) { Debug.LogError("[WizardsVRC] " + body.parent.parent.name + ": no joint " + q[2] + " for its " + q[1] + "."); return null; }
            var go = Child(joint, "Mote_" + q[1], StarVec(q[3])).gameObject;
            float[] shape = StarNums(q[5]), sprite = StarNums(q[6]), size = StarNums(q[7]), life = StarNums(q[9]), speed = StarNums(q[10]), way = StarNums(q[11]), many = StarNums(q[12]), look = StarNums(q[13]);
            float[] c1 = StarNums(q[14]), c2 = StarNums(q[15]);
            if (q[4].Length > 0)
            {
                Vector3 to = StarVec(q[4]);
                if (to.sqrMagnitude > 0.0001f) go.transform.localRotation = Quaternion.LookRotation(to.normalized, Mathf.Abs(to.normalized.y) > 0.95f ? Vector3.forward : Vector3.up);
            }
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var main = ps.main;
            main.playOnAwake = false;
            main.loop = true;
            main.duration = 1f;
            main.startLifetime = new ParticleSystem.MinMaxCurve(life[0], life[1]);
            main.startSpeed = new ParticleSystem.MinMaxCurve(speed[0], speed[1]);
            main.startSize = new ParticleSystem.MinMaxCurve(size[0], size[1]);
            main.startColor = new ParticleSystem.MinMaxGradient(new Color(c1[0], c1[1], c1[2], look[1]), new Color(c2[0], c2[1], c2[2], look[1]));
            main.gravityModifier = way[1];
            bool local = many[3] > 0.5f;
            main.simulationSpace = local ? ParticleSystemSimulationSpace.Local : ParticleSystemSimulationSpace.World;
            main.scalingMode = ParticleSystemScalingMode.Hierarchy;
            main.maxParticles = Mathf.RoundToInt(many[1]);
            if (many[4] > 0.5f) main.startRotation = new ParticleSystem.MinMaxCurve(0f, Mathf.PI * 2f);
            else if (Mathf.Abs(way[3]) > 1f) main.startRotation = new ParticleSystem.MinMaxCurve(-Mathf.PI, Mathf.PI);
            var em = ps.emission;
            em.rateOverTime = many[0];
            var sh = ps.shape;
            sh.enabled = true;
            if (shape[1] < 0f) { sh.shapeType = ParticleSystemShapeType.Sphere; sh.radius = Mathf.Max(0.01f, shape[0]); }
            else { sh.shapeType = ParticleSystemShapeType.Cone; sh.radius = Mathf.Max(0.01f, shape[0]); sh.angle = shape[1]; }
            if (Mathf.Abs(way[0]) > 0.001f)
            {
                var vel = ps.velocityOverLifetime;
                vel.enabled = true;
                vel.space = ParticleSystemSimulationSpace.World;
                vel.x = new ParticleSystem.MinMaxCurve(0f);
                vel.y = new ParticleSystem.MinMaxCurve(way[0]);
                vel.z = new ParticleSystem.MinMaxCurve(0f);
            }
            if (way[2] > 0.001f)
            {
                var noise = ps.noise;
                noise.enabled = true;
                noise.strength = way[2];
                noise.frequency = 0.7f;
                noise.scrollSpeed = 0.4f;
            }
            if (Mathf.Abs(way[3]) > 1f)
            {
                var rot = ps.rotationOverLifetime;
                rot.enabled = true;
                rot.z = new ParticleSystem.MinMaxCurve(-way[3] * Mathf.Deg2Rad, way[3] * Mathf.Deg2Rad);
            }
            var col = ps.colorOverLifetime;
            col.enabled = true;
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                new[] { new GradientAlphaKey(many[4] > 0.5f ? 1f : 0f, 0f), new GradientAlphaKey(1f, 0.12f), new GradientAlphaKey(0.85f, 0.6f), new GradientAlphaKey(0f, 1f) });
            col.color = g;
            float grow = StarNum(q[8]);
            if (Mathf.Abs(grow - 1f) > 0.01f)
            {
                var sol = ps.sizeOverLifetime;
                sol.enabled = true;
                sol.size = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0f, 1f, 1f, grow));
            }
            Pictures(ps, Mathf.RoundToInt(sprite[0]), Mathf.RoundToInt(sprite[1]), Mathf.RoundToInt(sprite[2]));
            var pr = go.GetComponent<ParticleSystemRenderer>();
            pr.sharedMaterial = MoteMat(look[0]);
            pr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            pr.receiveShadows = false;
            if (many[2] > 0.01f)
            {
                pr.renderMode = ParticleSystemRenderMode.Stretch;
                pr.lengthScale = many[2];
                pr.velocityScale = 0.03f;
            }
            else pr.renderMode = ParticleSystemRenderMode.Billboard;
            pr.maxParticleSize = 0.24f;     // (a puff of smoke by the lens never hides the creature)
            return ps;
        }

        /// <summary>
        /// Puts a creature (or a stage) under 'body', as high as it stands on the stage, with its animator, its face and mouth
        /// marked, and everything it sheds. False if its model isn't there.
        /// </summary>
        private static bool BuildStar(Transform body, StarEntry e)
        {
            if (!RigBody(body, "Summons", StarModel(e.id))) return false;
            foreach (var smr in body.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                smr.quality = SkinQuality.Bone4;
                smr.updateWhenOffscreen = true;     // (it leaps well out of where its mesh lies at rest; there's never more than one of them about)
                // Drawn after the dark of a big spell's charge, so that it stands out of it (as Sunfire Wyrm's dragon does).
                foreach (var m in smr.sharedMaterials) if (m != null) { m.renderQueue = e.id >= StarSet ? 2994 : 2995; EditorUtility.SetDirty(m); }
            }
            body.localScale = Vector3.one * (e.id >= StarSet ? 1f : e.tall / Mathf.Max(0.05f, e.high));
            var anim = body.gameObject.AddComponent<Animator>();
            anim.runtimeAnimatorController = StarController(e, body);
            anim.applyRootMotion = false;
            anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            e.animator = anim;
            Transform head = e.eyeAt.Length > 0 ? body.Find(e.eyeAt) : null, mouth = e.mouthAt.Length > 0 ? body.Find(e.mouthAt) : null;
            e.eyeJoint = Child(head != null ? head : body, "At_Eye", head != null ? e.eye : Vector3.up * e.high * 0.8f);
            e.mouthJoint = Child(mouth != null ? mouth : body, "At_Mouth", mouth != null ? e.mouth : Vector3.up * e.high * 0.7f);
            Transform trunk = e.midAt.Length > 0 ? body.Find(e.midAt) : null;
            e.midJoint = Child(trunk != null ? trunk : body, "At_Middle", trunk != null ? e.mid : Vector3.up * e.high * 0.5f);
            e.motes.Clear();
            foreach (var q in e.sheds) e.motes.Add(StarMote(body, q));
            foreach (var t in body.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = false;
            return true;
        }

        /// <summary>What it throws: as many of its own models as its spell has bolts (Models/Summons/Shot_&lt;id&gt;).</summary>
        private static void BuildStarShots(Transform root, StarEntry e, int count)
        {
            e.shots.Clear();
            ModelShape s;
            string model = "Summons/Shot_" + e.id;
            if (!HasModel(model) || !ShapeOfModel(model, out s)) return;
            Material mat = ModelMat("Summons_Shot_" + e.id, ModelsDir + "/" + model + ".png", Color.white);
            mat.renderQueue = 2995;
            for (int i = 0; i < count; i++)
            {
                var go = Shape(root, "Shot" + i, s.mesh, Vector3.zero, Vector3.one, mat, false, Quaternion.identity);
                go.isStatic = false;
                go.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                go.SetActive(false);
                e.shots.Add(go.transform);
            }
        }

        // ================================================================== the company

        /// <summary>
        /// SpellStars, with every creature built this time (BuildSpellFx put them in their spells' animation objects) and the schools'
        /// stages, which stand by the casting rig.
        /// </summary>
        private static SpellStars BuildSpellStars(Transform root, CardDatabase db)
        {
            var holder = Child(root, "Stars", Vector3.zero);
            var stars = UdonSharpUndo.AddComponent<SpellStars>(holder.gameObject);
            var all = new List<StarEntry>();
            foreach (var kv in Stars()) if (kv.Value.id < StarSet && kv.Value.root != null) all.Add(kv.Value);
            int n = all.Count;
            stars.cards = new int[n];
            stars.holders = new GameObject[n];
            stars.roots = new Transform[n];
            stars.anims = new Animator[n];
            stars.eyes = new Transform[n];
            stars.mouths = new Transform[n];
            stars.middles = new Transform[n];
            stars.tall = new float[n];
            stars.wide = new float[n];
            stars.seen = new float[n];
            stars.ahead = new float[n];
            stars.does = new int[n];
            stars.cryA = new float[n];
            stars.cryB = new float[n];
            stars.callAt = new float[n];
            stars.calls = new AudioClip[n];
            stars.cries = new AudioClip[n];
            stars.pitches = new float[n];
            stars.shotAt = new int[n];
            stars.shotCount = new int[n];
            var motes = new List<ParticleSystem>();
            var moteOf = new List<int>();
            var when = new List<int>();
            var from = new List<float>();
            var to = new List<float>();
            var shots = new List<Transform>();
            for (int i = 0; i < n; i++)
            {
                StarEntry e = all[i];
                stars.cards[i] = e.id;
                stars.holders[i] = e.holder;
                stars.roots[i] = e.root;
                stars.anims[i] = e.animator;
                stars.eyes[i] = e.eyeJoint;
                stars.mouths[i] = e.mouthJoint;
                stars.middles[i] = e.midJoint;
                stars.tall[i] = e.tall;
                stars.wide[i] = e.wide;
                stars.seen[i] = e.see;
                stars.ahead[i] = e.ahead;
                stars.does[i] = e.does;
                stars.cryA[i] = e.cryA;
                stars.cryB[i] = e.cryB;
                stars.callAt[i] = e.call;
                AudioClip own = CreatureClip("Star_" + e.id);
                stars.calls[i] = CreatureClip("Star_" + e.id + "_Call") ?? own ?? CreatureClip(e.voice + "_Cast");
                stars.cries[i] = own ?? CreatureClip(e.voice + "_Cast");
                stars.pitches[i] = own != null ? 1f : e.pitch;
                stars.shotAt[i] = shots.Count;
                stars.shotCount[i] = e.shots.Count;
                shots.AddRange(e.shots);
                for (int k = 0; k < e.motes.Count; k++)
                {
                    if (e.motes[k] == null) continue;
                    float[] w = StarNums(e.sheds[k][16]);
                    motes.Add(e.motes[k]);
                    moteOf.Add(i);
                    when.Add(Mathf.RoundToInt(w[0]));
                    from.Add(w[1]);
                    to.Add(w[2]);
                }
            }
            stars.motes = motes.ToArray();
            stars.moteOf = moteOf.ToArray();
            stars.moteWhen = when.ToArray();
            stars.moteFrom = from.ToArray();
            stars.moteTo = to.ToArray();
            stars.shots = shots.ToArray();
            // The stages.
            // (The last is Sunfire Wyrm's own.)
            const int looks = 10;
            stars.stages = new Transform[looks];
            stars.stageAnims = new Animator[looks];
            stars.stageWide = new float[looks];
            for (int k = 0; k < looks; k++)
            {
                StarEntry e = StarOf(StarSet + k);
                if (e == null) continue;
                var stage = Child(holder, "Stage" + k, Vector3.zero);
                var body = Child(stage, "Rig", Vector3.zero);
                if (!BuildStar(body, e)) { Object.DestroyImmediate(stage.gameObject); continue; }
                foreach (var ps in e.motes) if (ps != null) { var m = ps.main; m.playOnAwake = true; }
                stage.gameObject.SetActive(false);
                stars.stages[k] = stage;
                stars.stageAnims[k] = e.animator;
                stars.stageWide[k] = e.wide * e.high / Mathf.Max(0.01f, e.tall);
            }
            var voice = Child(holder, "Voice", Vector3.zero).gameObject.AddComponent<AudioSource>();
            voice.playOnAwake = false;
            voice.loop = false;
            voice.volume = DuelVolume;
            voice.spatialBlend = 0.75f;
            voice.minDistance = 6f;
            voice.maxDistance = 50f;
            voice.rolloffMode = AudioRolloffMode.Linear;
            voice.dopplerLevel = 0f;
            stars.voice = voice;
            // Every staged spell ought to have one.
            var without = new List<string>();
            for (int i = 0; i < db.ids.Length; i++)
                if (db.cineStyles[i] != 0 && !SpellFilms().ContainsKey(db.ids[i]) && System.Array.IndexOf(stars.cards, db.ids[i]) < 0) without.Add(db.ids[i] + " " + db.names[i]);
            Debug.Log("[WizardsVRC] The spells' creatures: " + n + (without.Count > 0 ? ". Without one of their own yet (they fall back on plain light): " + string.Join(", ", without) : "") + ".");
            return stars;
        }
    }
}
