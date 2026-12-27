using System.Collections.Generic;
using System.IO;
using UdonSharpEditor;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// What a caster does with their own two hands (Scripts/SpellActor.cs). It's worked out on a double, a person's joints and nothing else, whose clips come
    /// with the spell like any puppet's (Models/Spells/&lt;spell&gt;/Double.fbx and .txt). Here those are put the way Unity keeps people's moves, as how far each muscle
    /// is drawn, so that any avatar can make them, tall or small; and into two stations nobody sees, which is how VRChat lets a world move somebody.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string WornVersion = "1";
        private const float WornRate = 24f;             // looks a second

        // The double's joints, and what Unity calls those of a person.
        private static readonly string[] DoubleBones =
        {
            "Hips", "Hips", "Spine", "Spine", "Chest", "Chest", "Neck", "Neck", "Head", "Head",
            "ShoulderL", "LeftShoulder", "ArmL", "LeftUpperArm", "ForeL", "LeftLowerArm", "HandL", "LeftHand", "LegL", "LeftUpperLeg", "ShinL", "LeftLowerLeg", "FootL", "LeftFoot", "ToeL", "LeftToes",
            "ShoulderR", "RightShoulder", "ArmR", "RightUpperArm", "ForeR", "RightLowerArm", "HandR", "RightHand", "LegR", "RightUpperLeg", "ShinR", "RightLowerLeg", "FootR", "RightFoot", "ToeR", "RightToes",
        };

        /// <summary>
        /// Somebody to do a spell themselves. until: what they do from the release to the end of the display; wait: what they go on with for as long as their
        /// blades and traps take to go; then: from there to the end.
        /// </summary>
        private static SpellActor Actor(Transform root, Transform line, SpellFilm s, string until, string wait, string then)
        {
            var body = Puppet(line, s, "Double");
            foreach (var r in body.GetComponentsInChildren<Renderer>(true)) Object.DestroyImmediate(r.gameObject == body.gameObject ? (Object)r : r.gameObject);      // (it's nobody: all of it that's wanted is its joints)
            var a = UdonSharpUndo.AddComponent<SpellActor>(Child(root, "Caster", Vector3.zero).gameObject);
            a.body = body;
            a.moves = Acts(body, s);
            a.moves.speed = 0f;
            a.head = Joint(body, "Head");
            a.chest = Joint(body, "Chest");
            a.hips = Joint(body, "Hips");
            a.hands = new[] { Joint(body, "HandL"), Joint(body, "HandR") };
            a.holds = new[] { Joint(body, "ToolL"), Joint(body, "ToolR") };
            var clips = new Dictionary<string, AnimationClip>();
            var its = a.moves.runtimeAnimatorController as AnimatorController;
            if (its != null) foreach (var st in its.layers[0].stateMachine.states) { var c = st.state.motion as AnimationClip; if (c != null) clips[c.name] = c; }
            foreach (string c in new[] { until, wait, then }) if (!clips.ContainsKey(c)) Debug.LogError("[WizardsVRC] " + s.name + "'s caster has no clip " + c + ".");
            a.first = Unseen(a, 1, Worn(s, body, clips, "First", until, wait));
            a.second = Unseen(a, 2, Worn(s, body, clips, "Second", then, null));
            ExtraBehaviours.Add(a);
            body.gameObject.SetActive(false);
            s.actor = a;
            return a;
        }

        private static VRC.SDK3.Components.VRCStation Unseen(SpellActor a, int number, RuntimeAnimatorController moves)
        {
            var go = Child(a.transform, "Stand" + number, Vector3.zero).gameObject;
            // (VRChat gives a station that has none a box to click on: this one's there so that it doesn't, and it's off.)
            var shut = go.AddComponent<BoxCollider>();
            shut.isTrigger = true;
            shut.size = Vector3.one * 0.01f;
            shut.enabled = false;
            var station = go.AddComponent<VRC.SDK3.Components.VRCStation>();
            station.PlayerMobility = VRC.SDKBase.VRCStation.Mobility.Immobilize;
            station.canUseStationFromStation = true;
            station.disableStationExit = true;
            station.seated = false;
            station.stationEnterPlayerLocation = go.transform;
            station.stationExitPlayerLocation = go.transform;
            station.animatorController = moves;
            var stand = UdonSharpUndo.AddComponent<SpellStand>(go);
            stand.actor = a;
            stand.number = number;
            ExtraBehaviours.Add(stand);
            return station;
        }

        /// <summary>A controller for a station: the one clip, and then (if there is one) the other round and round.</summary>
        private static RuntimeAnimatorController Worn(SpellFilm s, Transform body, Dictionary<string, AnimationClip> clips, string name, string play, string wait)
        {
            string txt = ModelsDir + "/" + SpellModels + s.name + "/Double.txt";
            if (!clips.ContainsKey(play) || !File.Exists(txt)) return null;
            uint stamp = 2166136261;
            foreach (char c in WornVersion + play + wait + File.ReadAllText(txt)) stamp = unchecked((stamp ^ c) * 16777619);
            string who = s.name + "_Caster" + name, path = SpellClipsDir + "/" + who + "_" + stamp.ToString("x8") + ".controller";
            var ctrl = AssetDatabase.LoadAssetAtPath<AnimatorController>(path);
            if (ctrl != null) return ctrl;
            var made = new List<AnimationClip>();
            var rig = Skeleton(body);
            Avatar person = null;
            try
            {
                person = PersonOf(rig);
                if (person == null || !person.isValid || !person.isHuman)
                {
                    Debug.LogWarning("[WizardsVRC] Unity couldn't make a person of " + s.name + "'s double: whoever casts it will stand still, with its machine in their hand.");
                    return null;
                }
                made.Add(Wear(clips[play], rig, person, false));
                if (wait != null && clips.ContainsKey(wait)) made.Add(Wear(clips[wait], rig, person, true));
            }
            finally
            {
                if (person != null) Object.DestroyImmediate(person);
                Object.DestroyImmediate(rig.gameObject);
            }
            Directory.CreateDirectory(SpellClipsDir);
            foreach (var old in Directory.GetFiles(SpellClipsDir, who + "_*.controller")) AssetDatabase.DeleteAsset(old.Replace('\\', '/'));
            ctrl = AnimatorController.CreateAnimatorControllerAtPath(path);
            var sm = ctrl.layers[0].stateMachine;
            AnimatorState before = null;
            foreach (var clip in made)
            {
                AssetDatabase.AddObjectToAsset(clip, ctrl);
                var st = sm.AddState(clip.name);
                st.motion = clip;
                st.writeDefaultValues = false;
                if (before == null) sm.defaultState = st;
                else
                {
                    var on = before.AddTransition(st);
                    on.hasExitTime = true;
                    on.exitTime = 1f;
                    on.hasFixedDuration = true;
                    on.duration = 0.1f;
                }
                before = st;
            }
            EditorUtility.SetDirty(ctrl);
            return ctrl;
        }

        /// <summary>The double's joints by themselves, lying as they do at rest (its arms straight out), standing where the world begins.</summary>
        private static Transform Skeleton(Transform body)
        {
            var rig = new GameObject("DoubleRig").transform;
            System.Action<Transform, Transform> copy = null;
            copy = (from, to) =>
            {
                for (int i = 0; i < from.childCount; i++)
                {
                    Transform c = from.GetChild(i), n = new GameObject(c.name).transform;
                    n.SetParent(to, false);
                    n.localPosition = c.localPosition;
                    n.localRotation = Quaternion.identity;
                    copy(c, n);
                }
            };
            copy(body, rig);
            return rig;
        }

        private static Avatar PersonOf(Transform rig)
        {
            var skeleton = new List<SkeletonBone>();
            foreach (var t in rig.GetComponentsInChildren<Transform>(true)) skeleton.Add(new SkeletonBone { name = t.name, position = t.localPosition, rotation = t.localRotation, scale = Vector3.one });
            var human = new List<HumanBone>();
            for (int i = 0; i < DoubleBones.Length; i += 2)
            {
                var bone = new HumanBone { boneName = DoubleBones[i], humanName = DoubleBones[i + 1] };
                bone.limit.useDefaultValues = true;
                human.Add(bone);
            }
            var d = new HumanDescription
            {
                skeleton = skeleton.ToArray(), human = human.ToArray(), upperArmTwist = 0.5f, lowerArmTwist = 0.5f, upperLegTwist = 0.5f, lowerLegTwist = 0.5f, armStretch = 0.05f, legStretch = 0.05f, feetSpacing = 0f,
                hasTranslationDoF = false,
            };
            return AvatarBuilder.BuildHumanAvatar(rig.gameObject, d);
        }

        /// <summary>One of the double's clips, as a person's.</summary>
        private static AnimationClip Wear(AnimationClip clip, Transform rig, Avatar person, bool loops)
        {
            var at = new Dictionary<string, Transform>();
            var rest = new Dictionary<string, Vector3>();
            foreach (var t in rig.GetComponentsInChildren<Transform>(true)) { string p = AnimationUtility.CalculateTransformPath(t, rig); at[p] = t; rest[p] = t.localPosition; }
            // How each joint turns and steps, kept by joint: x, y, z of its turn, then of its place.
            var keys = new Dictionary<string, AnimationCurve[]>();
            foreach (var b in AnimationUtility.GetCurveBindings(clip))
            {
                int k = System.Array.IndexOf(KeyProps, b.propertyName);
                if (k < 0 || k > 5 || !at.ContainsKey(b.path)) continue;
                AnimationCurve[] c;
                if (!keys.TryGetValue(b.path, out c)) keys[b.path] = c = new AnimationCurve[6];
                c[k] = AnimationUtility.GetEditorCurve(clip, b);
            }
            string[] muscles = HumanTrait.MuscleName;
            float len = Mathf.Max(0.05f, clip.length);
            int n = Mathf.Max(2, Mathf.CeilToInt(len * WornRate) + 1);
            var v = new float[muscles.Length + 7][];
            for (int m = 0; m < v.Length; m++) v[m] = new float[n];
            Transform fistL = rig.Find("Hips/Spine/Chest/ShoulderL/ArmL/ForeL/HandL/FistL"), fistR = rig.Find("Hips/Spine/Chest/ShoulderR/ArmR/ForeR/HandR/FistR");
            Vector3 openL = fistL != null ? fistL.localPosition : Vector3.zero, openR = fistR != null ? fistR.localPosition : Vector3.zero;
            var pose = new HumanPose();
            using (var look = new HumanPoseHandler(person, rig))
            {
                Quaternion last = Quaternion.identity;
                for (int f = 0; f < n; f++)
                {
                    float time = len * f / (n - 1);
                    foreach (var kv in keys)
                    {
                        Transform t = at[kv.Key];
                        AnimationCurve[] c = kv.Value;
                        t.localRotation = Quaternion.Euler(c[0] != null ? c[0].Evaluate(time) : 0f, c[1] != null ? c[1].Evaluate(time) : 0f, c[2] != null ? c[2].Evaluate(time) : 0f);
                        Vector3 p = rest[kv.Key];
                        t.localPosition = new Vector3(c[3] != null ? c[3].Evaluate(time) : p.x, c[4] != null ? c[4].Evaluate(time) : p.y, c[5] != null ? c[5].Evaluate(time) : p.z);
                    }
                    look.GetHumanPose(ref pose);
                    for (int m = 0; m < muscles.Length && m < pose.muscles.Length; m++) v[m][f] = pose.muscles[m];
                    // Its fingers, which it hasn't got: how far its hand is shut (x), and whether it's pointing (y).
                    for (int m = 0; m < muscles.Length; m++)
                    {
                        bool left = muscles[m].StartsWith("Left ");
                        if (!left && !muscles[m].StartsWith("Right ")) continue;
                        bool thumb = muscles[m].Contains(" Thumb "), index = muscles[m].Contains(" Index ");
                        if (!thumb && !index && !muscles[m].Contains(" Middle ") && !muscles[m].Contains(" Ring ") && !muscles[m].Contains(" Little ")) continue;
                        Transform fist = left ? fistL : fistR;
                        Vector3 d = fist != null ? fist.localPosition - (left ? openL : openR) : Vector3.zero;
                        float shut = Mathf.Clamp01(d.x);
                        if (index) shut *= 1f - Mathf.Clamp01(d.y);
                        v[m][f] = muscles[m].EndsWith("Stretched") ? (thumb ? Mathf.Lerp(0.3f, -0.5f, shut) : Mathf.Lerp(0.45f, -0.8f, shut)) : 0f;
                    }
                    Quaternion q = pose.bodyRotation;
                    if (Quaternion.Dot(q, last) < 0f) q = new Quaternion(-q.x, -q.y, -q.z, -q.w);
                    last = q;
                    int o = muscles.Length;
                    v[o][f] = pose.bodyPosition.x; v[o + 1][f] = pose.bodyPosition.y; v[o + 2][f] = pose.bodyPosition.z;
                    v[o + 3][f] = q.x; v[o + 4][f] = q.y; v[o + 5][f] = q.z; v[o + 6][f] = q.w;
                }
            }
            foreach (var kv in at) { kv.Value.localRotation = Quaternion.identity; kv.Value.localPosition = rest[kv.Key]; }

            var worn = new AnimationClip { name = clip.name, frameRate = 60f };
            var where = new List<EditorCurveBinding>();
            var curves = new List<AnimationCurve>();
            string[] roots = { "RootT.x", "RootT.y", "RootT.z", "RootQ.x", "RootQ.y", "RootQ.z", "RootQ.w" };
            for (int m = 0; m < v.Length; m++)
            {
                where.Add(EditorCurveBinding.FloatCurve("", typeof(Animator), m < muscles.Length ? MuscleProperty(muscles[m]) : roots[m - muscles.Length]));
                curves.Add(Drawn(v[m], len));
            }
            if (KeysAtOnce != null) KeysAtOnce.Invoke(null, new object[] { worn, where.ToArray(), curves.ToArray() });
            else for (int i = 0; i < where.Count; i++) AnimationUtility.SetEditorCurve(worn, where[i], curves[i]);
            // (Where they are and which way they face is part of the pose: nothing walks off with them.)
            var set = AnimationUtility.GetAnimationClipSettings(worn);
            set.loopTime = loops;
            set.loopBlendOrientation = true;
            set.loopBlendPositionY = true;
            set.loopBlendPositionXZ = true;
            set.keepOriginalOrientation = true;
            set.keepOriginalPositionY = true;
            set.keepOriginalPositionXZ = true;
            AnimationUtility.SetAnimationClipSettings(worn, set);
            return worn;
        }

        /// <summary>Looks at even times, as a curve through all of them (or two keys, if it never moves).</summary>
        private static AnimationCurve Drawn(float[] v, float len)
        {
            float lo = v[0], hi = v[0];
            foreach (float x in v) { lo = Mathf.Min(lo, x); hi = Mathf.Max(hi, x); }
            if (hi - lo < 0.0005f) return new AnimationCurve(new Keyframe(0f, v[0], 0f, 0f), new Keyframe(len, v[0], 0f, 0f));
            float step = len / (v.Length - 1);
            var keys = new Keyframe[v.Length];
            for (int i = 0; i < v.Length; i++)
            {
                int a = Mathf.Max(0, i - 1), b = Mathf.Min(v.Length - 1, i + 1);
                float m = (v[b] - v[a]) / ((b - a) * step);
                keys[i] = new Keyframe(i * step, v[i], m, m);
            }
            return new AnimationCurve(keys);
        }

        /// <summary>What a clip calls a muscle: the fingers go by other names there ("Left Index 1 Stretched" is LeftHand.Index.1 Stretched).</summary>
        private static string MuscleProperty(string muscle)
        {
            foreach (string finger in new[] { "Thumb", "Index", "Middle", "Ring", "Little" })
            {
                if (muscle.StartsWith("Left " + finger + " ")) return "LeftHand." + finger + "." + muscle.Substring(6 + finger.Length);
                if (muscle.StartsWith("Right " + finger + " ")) return "RightHand." + finger + "." + muscle.Substring(7 + finger.Length);
            }
            return muscle;
        }
    }
}
