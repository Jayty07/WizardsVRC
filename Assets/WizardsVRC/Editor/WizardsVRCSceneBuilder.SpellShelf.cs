using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UdonSharp;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// What the spells' own builders are handed (SPELL_ANIMATIONS.md). Every staged spell is three files of its own and shares none of them with any other:
    ///   Tools/blender/spells/ember_lance.py          its creature, its set, what it throws, how it all moves (build.py spells EmberLance)
    ///   Scripts/Spells/EmberLance.cs                 its film: every moment of it, and where the camera is
    ///   Editor/Spells/EmberLanceBuilder.cs           BuildEmberLance, which puts the two together in the scene
    /// In here are only the tools they reach for (a model off the shelf, a clip of keys, a particle system from a line of settings, a voice), and the
    /// list of who there is, which is made by looking: a script in Scripts/Spells with a CARD is that card's film. Nothing about how any spell looks or moves.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string SpellModels = "Spells/";
        private const string SpellClipsDir = "Assets/WizardsVRC/Generated/Spells";
        private const string SpellSounds = "Assets/WizardsVRC/Audio/Spells/";
        private const string SpriteSheet = TexturesDir + "/Hub/Sprites.png";

        /// <summary>One spell with a film of its own, and what's been built of it.</summary>
        private class SpellFilm
        {
            public int card;
            public string name;
            public System.Type type;
            public float arrives, attacks, lands, goes, quick;
            public bool stays;
            public GameObject root;
            public UdonSharpBehaviour film;
            /// <summary>Whoever casts it, if it's they who do it all (Actor, in WizardsVRCSceneBuilder.SpellActor.cs).</summary>
            public SpellActor actor;
            // For its card's picture: who's on it, the clip and the moment of it, and which way it's turned.
            public Transform star;
            public string pose;
            public float moment, turn = 28f;
        }

        private static SortedDictionary<int, SpellFilm> _spellFilms;

        /// <summary>Every spell that has a film, by card.</summary>
        private static SortedDictionary<int, SpellFilm> SpellFilms()
        {
            if (_spellFilms != null) return _spellFilms;
            _spellFilms = new SortedDictionary<int, SpellFilm>();
            foreach (var type in typeof(SpellCinematic).Assembly.GetTypes())
            {
                var card = type.GetField("CARD");
                if (card == null || !typeof(UdonSharpBehaviour).IsAssignableFrom(type)) continue;
                System.Func<string, float> secs = n => { var f = type.GetField(n); return f != null ? System.Convert.ToSingle(f.GetValue(null)) : 1.2f; };
                var s = new SpellFilm { card = (int)card.GetValue(null), name = type.Name, type = type, arrives = secs("ARRIVES"), attacks = secs("ATTACKS"), lands = secs("LANDS"), goes = secs("GOES"), quick = secs("QUICK"), stays = type.GetField("STAYS") != null && (bool)type.GetField("STAYS").GetValue(null) };
                if (_spellFilms.ContainsKey(s.card)) Debug.LogError("[WizardsVRC] " + s.name + " and " + _spellFilms[s.card].name + " are both the film of card " + s.card + ".");
                _spellFilms[s.card] = s;
            }
            return _spellFilms;
        }

        /// <summary>
        /// Builds every spell's show under one root of their own (shared by every duel circle, never culled), and copies how long each says its beats
        /// are to the card database, by which every client times the fight.
        /// </summary>
        private static void BuildSpellFilms(CardDatabase db)
        {
            _spellFilms = null;
            var all = new GameObject("Spells").transform;
            int n = db.ids.Length;
            db.filmArrives = new float[n];
            db.filmAttacks = new float[n];
            db.filmLands = new float[n];
            db.filmGoes = new float[n];
            db.filmQuick = new float[n];
            db.filmStays = new bool[n];
            foreach (var s in SpellFilms().Values)
            {
                int i = System.Array.IndexOf(db.ids, s.card);
                if (i < 0) { Debug.LogError("[WizardsVRC] " + s.name + " is the film of card " + s.card + ", and there's no such card."); continue; }
                if (BuildSpellFilm(all, s) == null || s.film == null) continue;
                ExtraBehaviours.Add(s.film);
                db.filmArrives[i] = s.arrives;
                db.filmAttacks[i] = s.attacks;
                db.filmLands[i] = s.lands;
                db.filmGoes[i] = s.goes;
                db.filmQuick[i] = s.quick;
                db.filmStays[i] = s.stays;
            }
        }

        /// <summary>Tells the caster's own stage (SpellCinematic) whose film is whose.</summary>
        private static void HandOutFilms(SpellCinematic cine)
        {
            var films = new List<UdonSharpBehaviour>();
            var cards = new List<int>();
            var actors = new List<SpellActor>();
            foreach (var s in SpellFilms().Values) if (s.film != null) { films.Add(s.film); cards.Add(s.card); actors.Add(s.actor); }
            cine.films = films.ToArray();
            cine.filmCards = cards.ToArray();
            cine.actors = actors.ToArray();
        }

        /// <summary>Puts a spell's whole show under 'parent', by its own builder: Build and its name.</summary>
        private static SpellFilm BuildSpellFilm(Transform parent, SpellFilm s)
        {
            var make = typeof(WizardsVRCSceneBuilder).GetMethod("Build" + s.name, System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static);
            if (make == null) { Debug.LogError("[WizardsVRC] " + s.name + " has a film but no builder (Editor/Spells/" + s.name + "Builder.cs)."); return null; }
            var root = Child(parent, s.name, Vector3.zero);
            s.root = root.gameObject;
            s.film = (UdonSharpBehaviour)make.Invoke(null, new object[] { root, s });
            foreach (var r in root.GetComponentsInChildren<Renderer>(true)) { r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; }
            foreach (var t in root.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = false;
            return s;
        }

        // ================================================================== models

        /// <summary>
        /// A model with joints (Models/Spells/&lt;spell&gt;/&lt;model&gt;.fbx) under 'parent', its joints moved by the film itself, or by its clips (Acts).
        /// queue: when it's drawn (2995: after the dark a big spell brings down).
        /// </summary>
        private static Transform Puppet(Transform parent, SpellFilm s, string model, int queue = 2995)
        {
            var body = Child(parent, model, Vector3.zero);
            string path = ModelsDir + "/" + SpellModels + s.name + "/" + model;
            GameObject file = ModelAsset(path + ".fbx");
            if (file == null) return body;
            var inst = (GameObject)Object.Instantiate(file);
            var smr = inst.GetComponentInChildren<SkinnedMeshRenderer>(true);
            if (smr == null) { Debug.LogError("[WizardsVRC] " + path + ".fbx has no joints: put it out with Thing, not Puppet."); Object.DestroyImmediate(inst); return body; }
            foreach (var a in inst.GetComponentsInChildren<Animator>(true)) Object.DestroyImmediate(a);
            while (inst.transform.childCount > 0) inst.transform.GetChild(0).SetParent(body, false);
            Object.DestroyImmediate(inst);
            DressModel(body, smr, "Spell_" + s.name + "_" + model, path + ".png");
            smr.quality = SkinQuality.Bone4;
            smr.updateWhenOffscreen = true;     // (its joints go well outside where its mesh lies at rest; there's only ever one spell about)
            foreach (var m in smr.sharedMaterials) if (m != null) { m.renderQueue = queue; EditorUtility.SetDirty(m); }
            return body;
        }

        /// <summary>A plain model without joints.</summary>
        private static Transform Thing(Transform parent, SpellFilm s, string model, string name = null, int queue = 2995)
        {
            ModelShape shape;
            string path = SpellModels + s.name + "/" + model;
            if (!HasModel(path) || !ShapeOfModel(path, out shape)) return Child(parent, name ?? model, Vector3.zero);
            Material mat = ModelMat("Spell_" + s.name + "_" + model, ModelsDir + "/" + path + ".png", Color.white);
            mat.renderQueue = queue;
            return Shape(parent, name ?? model, shape.mesh, Vector3.zero, Vector3.one, mat, false, Quaternion.identity).transform;
        }

        /// <summary>A joint of a puppet, by name, wherever it is in it.</summary>
        private static Transform Joint(Transform puppet, string name)
        {
            foreach (var t in puppet.GetComponentsInChildren<Transform>(true)) if (t.name == name) return t;
            Debug.LogError("[WizardsVRC] " + puppet.parent.name + "'s " + puppet.name + " has no joint " + name + ".");
            return puppet;
        }

        /// <summary>Joints in a row: name and 0, 1, 2...</summary>
        private static Transform[] Joints(Transform puppet, string name, int count, int first = 0)
        {
            var list = new Transform[count];
            for (int i = 0; i < count; i++) list[i] = Joint(puppet, name + (i + first));
            return list;
        }

        // ================================================================== clips

        /// <summary>
        /// Its keys (Models/Spells/&lt;spell&gt;/&lt;model&gt;.txt, written beside it) as an animator with a state for each clip and nothing between them: the
        /// film says every frame which one it's in and how far through. Every clip sets every joint any of them moves, so none leaves another's pose behind.
        /// </summary>
        private static Animator Acts(Transform puppet, SpellFilm s)
        {
            var anim = puppet.gameObject.AddComponent<Animator>();
            anim.applyRootMotion = false;
            anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            string txt = ModelsDir + "/" + SpellModels + s.name + "/" + puppet.name + ".txt";
            if (!File.Exists(txt)) { Debug.LogError("[WizardsVRC] No " + txt + ": it has no clips. Get it from the repo, or build it with Tools/blender/build.py spells " + s.name + "."); return anim; }
            var lines = File.ReadAllLines(txt);
            uint stamp = 2166136261;
            foreach (var line in lines) foreach (char c in line) stamp = unchecked((stamp ^ c) * 16777619);
            string who = s.name + "_" + puppet.name, path = SpellClipsDir + "/" + who + "_" + stamp.ToString("x8") + ".controller";
            var ctrl = AssetDatabase.LoadAssetAtPath<AnimatorController>(path);
            if (ctrl == null)
            {
                Directory.CreateDirectory(SpellClipsDir);
                foreach (var old in Directory.GetFiles(SpellClipsDir, who + "_*.controller")) AssetDatabase.DeleteAsset(old.Replace('\\', '/'));
                ctrl = AnimatorController.CreateAnimatorControllerAtPath(path);
                Cut(ctrl, lines, puppet);
                EditorUtility.SetDirty(ctrl);
            }
            anim.runtimeAnimatorController = ctrl;
            return anim;
        }

        private static readonly string[] KeyProps =
        {
            "localEulerAnglesRaw.x", "localEulerAnglesRaw.y", "localEulerAnglesRaw.z", "m_LocalPosition.x", "m_LocalPosition.y", "m_LocalPosition.z", "m_LocalScale.x", "m_LocalScale.y", "m_LocalScale.z",
        };

        // All of a clip's curves at once, where this Unity can (AnimationUtility.SetEditorCurves): one at a time, it works the whole clip over again for each.
        private static readonly System.Reflection.MethodInfo KeysAtOnce = typeof(AnimationUtility).GetMethod("SetEditorCurves", new[] { typeof(AnimationClip), typeof(EditorCurveBinding[]), typeof(AnimationCurve[]) });

        private static float Num(string s) { return float.Parse(s, CultureInfo.InvariantCulture); }

        /// <summary>The clips written in 'lines' (j: the joints that move; c: a clip, its seconds, whether it goes round; k: a joint, a property, its keys).</summary>
        private static void Cut(AnimatorController ctrl, string[] lines, Transform rig)
        {
            var sm = ctrl.layers[0].stateMachine;
            string[] joints = null;
            AnimationClip clip = null;
            float len = 1f;
            var where = new List<EditorCurveBinding>();
            var curves = new List<AnimationCurve>();
            System.Action done = () =>
            {
                if (clip == null) return;
                if (KeysAtOnce != null) KeysAtOnce.Invoke(null, new object[] { clip, where.ToArray(), curves.ToArray() });
                else for (int i = 0; i < where.Count; i++) AnimationUtility.SetEditorCurve(clip, where[i], curves[i]);
                AssetDatabase.AddObjectToAsset(clip, ctrl);
                var st = sm.AddState(clip.name);
                st.motion = clip;
                if (sm.defaultState == null) sm.defaultState = st;
                where.Clear();
                curves.Clear();
            };
            foreach (var line in lines)
            {
                if (line.Length < 2 || line[0] == '#') continue;
                var q = line.Split('|');
                if (line[0] == 'j') { joints = new string[q.Length - 1]; System.Array.Copy(q, 1, joints, 0, joints.Length); }
                else if (line[0] == 'c') { done(); len = Num(q[2]); clip = NewClip(q[1], q[3] == "1"); }
                else if (line[0] == 'k')
                {
                    string joint = joints[int.Parse(q[1])];
                    int prop = int.Parse(q[2]);
                    // (A step is from where the joint lies at rest.)
                    float rest = 0f;
                    if (prop >= 3 && prop <= 5) { Transform t = rig.Find(joint); if (t != null) rest = t.localPosition[prop - 3]; }
                    byte[] raw = System.Convert.FromBase64String(q[3]);
                    int n = raw.Length / 6;
                    var keys = new Keyframe[Mathf.Max(2, n)];
                    for (int i = 0; i < n; i++)
                    {
                        float at = Mathf.HalfToFloat(System.BitConverter.ToUInt16(raw, i * 6)), v = Mathf.HalfToFloat(System.BitConverter.ToUInt16(raw, i * 6 + 2)), m = Mathf.HalfToFloat(System.BitConverter.ToUInt16(raw, i * 6 + 4));
                        keys[i] = new Keyframe(at * len, v + rest, m / len, m / len);
                    }
                    if (n == 1) { keys[0] = new Keyframe(0f, keys[0].value, 0f, 0f); keys[1] = new Keyframe(len, keys[0].value, 0f, 0f); }
                    where.Add(EditorCurveBinding.FloatCurve(joint, typeof(Transform), KeyProps[prop]));
                    curves.Add(new AnimationCurve(keys));
                }
            }
            done();
        }

        // ================================================================== particles

        // The pictures on the sheet (Textures/Hub/Sprites.png, sixteen by sixteen; drawn by Tools/blender/psxkit/sprites.py): cell, frames, and how they go:
        // 0 through them once, 1 any one of them, 2 round and round.
        private static readonly Dictionary<string, int[]> SpriteCells = new Dictionary<string, int[]>
        {
            { "flame", new[] { 0, 8, 2 } }, { "smoke", new[] { 8, 4, 1 } }, { "steam", new[] { 12, 4, 1 } }, { "spark", new[] { 16, 4, 0 } }, { "star", new[] { 20, 2, 1 } }, { "heart", new[] { 22, 2, 1 } }, { "note", new[] { 24, 3, 1 } },
            { "zzz", new[] { 27, 1, 1 } }, { "bubble", new[] { 28, 2, 1 } }, { "drop", new[] { 30, 2, 1 } }, { "splash", new[] { 32, 4, 0 } }, { "snow", new[] { 36, 3, 1 } }, { "leaf", new[] { 39, 4, 2 } }, { "petal", new[] { 43, 4, 2 } },
            { "dot", new[] { 47, 1, 1 } }, { "feather", new[] { 48, 4, 2 } }, { "moth", new[] { 52, 4, 2 } }, { "bee", new[] { 56, 2, 2 } }, { "bird", new[] { 58, 4, 2 } }, { "fish", new[] { 62, 2, 2 } }, { "rune", new[] { 64, 8, 1 } },
            { "coin", new[] { 72, 4, 2 } }, { "confetti", new[] { 76, 4, 2 } }, { "page", new[] { 80, 4, 2 } }, { "bolt", new[] { 84, 4, 1 } }, { "swirl", new[] { 88, 4, 2 } }, { "eye", new[] { 92, 4, 2 } }, { "halo", new[] { 96, 1, 1 } },
            { "ring", new[] { 97, 1, 1 } }, { "ray", new[] { 98, 1, 1 } }, { "bang", new[] { 99, 1, 1 } }, { "what", new[] { 100, 1, 1 } }, { "paw", new[] { 101, 1, 1 } }, { "moon", new[] { 102, 1, 1 } }, { "sun", new[] { 103, 1, 1 } },
            { "suit", new[] { 104, 4, 1 } }, { "crumb", new[] { 108, 1, 1 } }, { "ember", new[] { 109, 2, 1 } }, { "web", new[] { 111, 1, 1 } }, { "ghost", new[] { 112, 4, 2 } }, { "pop", new[] { 116, 4, 0 } }, { "gear", new[] { 120, 2, 1 } },
            { "crown", new[] { 122, 1, 1 } }, { "key", new[] { 123, 1, 1 } }, { "shell", new[] { 124, 1, 1 } }, { "tear", new[] { 125, 1, 1 } }, { "wisp", new[] { 126, 2, 2 } },
        };

        /// <summary>
        /// Particles from a line of settings: the picture's name, then any of
        ///   size a b      life a b (seconds)      speed a b      rate n (a second; 0: only what the film emits)      most n
        ///   grow k (how big it ends, of how it began)      up v (metres a second)      gravity g      waver w      spin d (degrees a second)      turned (any way up)
        ///   ball r (out from a ball) or cone r a (along its own Z, a degrees wide)      stretch k (drawn out along its way)      solid s (how much it covers, 0-1)
        ///   alpha a      once / any / round (how its frames go)      here (it goes along with what it's on)
        /// from, to: its two colours. It's off until the film plays it or emits some.
        /// </summary>
        private static ParticleSystem Fx(Transform on, string name, Vector3 at, string settings, Color from, Color to)
        {
            var go = Child(on, name, at).gameObject;
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var w = settings.Split(new[] { ' ' }, System.StringSplitOptions.RemoveEmptyEntries);
            float size0 = 0.1f, size1 = 0.2f, life0 = 0.5f, life1 = 1f, speed0 = 0.2f, speed1 = 0.8f, rate = 0f, most = 200f, grow = 1f, up = 0f, gravity = 0f, waver = 0f, spin = 0f, ball = 0.05f, cone = -1f, stretch = 0f, solid = 0.4f, alpha = 1f;
            bool turned = false, here = false;
            int[] cell;
            if (!SpriteCells.TryGetValue(w[0], out cell)) { Debug.LogError("[WizardsVRC] " + name + ": there's no picture called " + w[0] + " on the sheet."); cell = SpriteCells["dot"]; }
            int go_ = cell[2];
            for (int i = 1; i < w.Length; i++)
            {
                switch (w[i])
                {
                    case "size": size0 = Num(w[++i]); size1 = Num(w[++i]); break;
                    case "life": life0 = Num(w[++i]); life1 = Num(w[++i]); break;
                    case "speed": speed0 = Num(w[++i]); speed1 = Num(w[++i]); break;
                    case "rate": rate = Num(w[++i]); break;
                    case "most": most = Num(w[++i]); break;
                    case "grow": grow = Num(w[++i]); break;
                    case "up": up = Num(w[++i]); break;
                    case "gravity": gravity = Num(w[++i]); break;
                    case "waver": waver = Num(w[++i]); break;
                    case "spin": spin = Num(w[++i]); break;
                    case "ball": ball = Num(w[++i]); break;
                    case "cone": ball = Num(w[++i]); cone = Num(w[++i]); break;
                    case "stretch": stretch = Num(w[++i]); break;
                    case "solid": solid = Num(w[++i]); break;
                    case "alpha": alpha = Num(w[++i]); break;
                    case "turned": turned = true; break;
                    case "here": here = true; break;
                    case "once": go_ = 0; break;
                    case "any": go_ = 1; break;
                    case "round": go_ = 2; break;
                    default: Debug.LogError("[WizardsVRC] " + name + ": particles have no '" + w[i] + "'."); break;
                }
            }
            var main = ps.main;
            main.playOnAwake = false;
            main.loop = true;
            main.duration = 1f;
            main.startLifetime = new ParticleSystem.MinMaxCurve(life0, life1);
            main.startSpeed = new ParticleSystem.MinMaxCurve(speed0, speed1);
            main.startSize = new ParticleSystem.MinMaxCurve(size0, size1);
            from.a = alpha;
            to.a = alpha;
            main.startColor = new ParticleSystem.MinMaxGradient(from, to);
            main.gravityModifier = gravity;
            main.simulationSpace = here ? ParticleSystemSimulationSpace.Local : ParticleSystemSimulationSpace.World;
            main.scalingMode = ParticleSystemScalingMode.Hierarchy;
            main.maxParticles = Mathf.RoundToInt(most);
            if (turned) main.startRotation = new ParticleSystem.MinMaxCurve(0f, Mathf.PI * 2f);
            else if (spin > 1f) main.startRotation = new ParticleSystem.MinMaxCurve(-Mathf.PI, Mathf.PI);
            var em = ps.emission;
            em.rateOverTime = rate;
            var sh = ps.shape;
            sh.enabled = true;
            sh.shapeType = cone < 0f ? ParticleSystemShapeType.Sphere : ParticleSystemShapeType.Cone;
            sh.radius = Mathf.Max(0.01f, ball);
            if (cone >= 0f) sh.angle = cone;
            if (Mathf.Abs(up) > 0.001f)
            {
                var vel = ps.velocityOverLifetime;
                vel.enabled = true;
                vel.space = ParticleSystemSimulationSpace.World;
                vel.x = new ParticleSystem.MinMaxCurve(0f);
                vel.y = new ParticleSystem.MinMaxCurve(up);
                vel.z = new ParticleSystem.MinMaxCurve(0f);
            }
            if (waver > 0.001f)
            {
                var noise = ps.noise;
                noise.enabled = true;
                noise.strength = waver;
                noise.frequency = 0.7f;
                noise.scrollSpeed = 0.4f;
            }
            if (spin > 1f)
            {
                var rot = ps.rotationOverLifetime;
                rot.enabled = true;
                rot.z = new ParticleSystem.MinMaxCurve(-spin * Mathf.Deg2Rad, spin * Mathf.Deg2Rad);
            }
            var col = ps.colorOverLifetime;
            col.enabled = true;
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                new[] { new GradientAlphaKey(turned ? 1f : 0f, 0f), new GradientAlphaKey(1f, 0.12f), new GradientAlphaKey(0.85f, 0.6f), new GradientAlphaKey(0f, 1f) });
            col.color = g;
            if (Mathf.Abs(grow - 1f) > 0.01f)
            {
                var sol = ps.sizeOverLifetime;
                sol.enabled = true;
                sol.size = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0f, 1f, 1f, grow));
            }
            Pictures(ps, cell[0], cell[1], go_);
            var pr = go.GetComponent<ParticleSystemRenderer>();
            pr.sharedMaterial = MoteMat(solid);
            pr.renderMode = stretch > 0.01f ? ParticleSystemRenderMode.Stretch : ParticleSystemRenderMode.Billboard;
            if (stretch > 0.01f) { pr.lengthScale = stretch; pr.velocityScale = 0.03f; }
            pr.maxParticleSize = 0.24f;     // (a puff of smoke by the lens never hides everything else)
            return ps;
        }

        /// <summary>
        /// A dark for a spell to have all round it (night, deep water, a storm): everything but the spell itself is dimmed by its colour's alpha, which the
        /// film sets (its material's _Color). For whoever is inside it: it goes round the ring, as wide as asked.
        /// </summary>
        private static Renderer Night(Transform parent, SpellFilm s, float across = 90f)
        {
            string path = MaterialsDir + "/Spell_" + s.name + "_Night.mat";
            var shader = Shader.Find("WizardsVRC/DuskVeil");
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null) { Directory.CreateDirectory(MaterialsDir); mat = new Material(shader); AssetDatabase.CreateAsset(mat, path); }
            mat.shader = shader;
            mat.SetColor("_Color", new Color(0f, 0f, 0f, 0f));
            EditorUtility.SetDirty(mat);
            var ball = Child(parent, "Night", Vector3.zero);
            ball.localScale = Vector3.one * across;
            ball.gameObject.AddComponent<MeshFilter>().sharedMesh = InsideSphereMesh();
            var r = ball.gameObject.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            return r;
        }

        /// <summary>A colour as it's written on the web: "#ff8020".</summary>
        private static Color Hue(string hex) { Color c; ColorUtility.TryParseHtmlString(hex, out c); return c; }

        // ================================================================== sound

        /// <summary>What a spell is heard from: moved about by its film, so an object of its own.</summary>
        private static AudioSource Speaker(Transform parent)
        {
            var v = Child(parent, "Sound", Vector3.zero).gameObject.AddComponent<AudioSource>();
            v.playOnAwake = false;
            v.loop = false;
            v.volume = DuelVolume;
            v.spatialBlend = 0.75f;
            v.minDistance = 6f;
            v.maxDistance = 50f;
            v.rolloffMode = AudioRolloffMode.Linear;
            v.dopplerLevel = 0f;
            return v;
        }

        /// <summary>One of a spell's own sounds (Audio/Spells/&lt;spell&gt;_&lt;what&gt;).</summary>
        private static AudioClip Heard(SpellFilm s, string what)
        {
            foreach (var ext in new[] { ".mp3", ".wav", ".ogg" })
            {
                var c = AssetDatabase.LoadAssetAtPath<AudioClip>(SpellSounds + s.name + "_" + what + ext);
                if (c != null) return c;
            }
            Debug.LogWarning("[WizardsVRC] No sound " + SpellSounds + s.name + "_" + what + ": " + s.name + " goes without it.");
            return null;
        }
    }
}
