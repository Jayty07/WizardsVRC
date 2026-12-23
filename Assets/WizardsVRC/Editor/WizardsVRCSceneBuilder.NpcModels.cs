using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Bodies for the world's people: every one a rigged model made in Blender (Tools/blender/people.py, from the looks in
    /// NpcLooks.cs), in Assets/WizardsVRC/Models/People under its look's name, with one 256 px, 64-colour texture.
    ///
    /// Those models' joints are named and placed as the game's clips expect (Hips, Spine, Neck, Head, ShoulderL/ArmL,
    /// ShoulderR/ArmR, Tail, wings) and rest unturned, so every NPC shares the same few Animator controllers. Two more
    /// joints only mark places: Eyes (where cameras look) and Crown (the top of the head or hat, for the name tag).
    ///
    /// A model from elsewhere (NpcLook.modelPath: the storm professor's, Tripo's and VRM's joint names) stands in a T-pose
    /// with joints turned every which way: it is turned to face -Z, scaled to NpcLook.modelHeight, its arms brought down,
    /// and each clip carried over onto its bones (a joint's turn, about the body's own axes, becomes the same turn of the
    /// bone it maps to about the same axes; the hips' bob carries over too, the spine's stretch and a tail's swish don't).
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string PeopleDir = ModelsDir + "/People";
        private const float PersonHipHeight = 1.05f;   // where the clips hold the hips

        /// <summary>The clips' joints -> an outside model's bones.</summary>
        private static readonly string[,] ModelBoneMap =
        {
            { "Hips", "Hips" },
            { "Hips/Spine", "Spine" },
            { "Hips/Spine/Neck", "Neck" },
            { NpcHead, "Head" },
            { NpcArmL, "Left_UpperArm" },
            { NpcArmR, "Right_UpperArm" },
        };

        /// <summary>How far an outside model's arms come down from its T-pose (degrees), and how much the elbows bend forward.</summary>
        private const float ModelArmDrop = 40f, ModelElbowBend = 22f;

        private class ModelBone
        {
            public string path;           // from the Animator's object (the body's Model pivot)
            public Quaternion baseLocal;  // its local turn at rest (arms down)
            public Quaternion parentRest; // its parent's turn at rest, in the Model pivot's frame
            public Vector3 basePos;       // (the hips) local position at rest
            public Transform t;
        }

        /// <summary>
        /// Puts a person's body under 'model' and gives it its Animator. 'tall': how high its head or hat reaches; 'face': how
        /// high its eyes are (both in model's parent's space). False (and an error in the Console) if there's no model for it.
        /// </summary>
        private static bool PersonBody(Transform model, NpcLook L, string key, out float tall, out float face)
        {
            tall = 2f; face = 1.6f;
            if (!string.IsNullOrEmpty(L.modelPath)) return OutsideBody(model, L, key, out tall, out face);
            string path = PeopleDir + "/" + key + ".fbx";
            GameObject prefab = ModelAsset(path);
            if (prefab == null) return false;
            var inst = (GameObject)Object.Instantiate(prefab);
            var smr = inst.GetComponentInChildren<SkinnedMeshRenderer>(true);
            Transform hips = inst.transform.Find("Hips");
            if (smr == null || hips == null || Quaternion.Angle(hips.localRotation, Quaternion.identity) > 1f || Mathf.Abs(hips.localPosition.y - PersonHipHeight) > 0.05f)
            {
                Debug.LogError("[WizardsVRC] " + path + " isn't rigged as the game's people are (a skinned mesh, and a joint called Hips, unturned, " + PersonHipHeight +
                               " m up). Build it with Tools/blender/build.py people " + key + ".");
                Object.DestroyImmediate(inst);
                return false;
            }
            foreach (var a in inst.GetComponentsInChildren<Animator>(true)) Object.DestroyImmediate(a);   // (the body's own, below, drives it)
            while (inst.transform.childCount > 0) inst.transform.GetChild(0).SetParent(model, false);     // Model/Hips/Spine/..., as the clips say
            Object.DestroyImmediate(inst);
            DressModel(model, smr, "Person_" + key, PeopleDir + "/" + key + ".png");
            Transform eyes = model.Find(NpcHead + "/Eyes"), crown = model.Find(NpcHead + "/Crown");
            float k = model.localScale.y, up = model.localPosition.y;
            if (crown != null) tall = model.InverseTransformPoint(crown.position).y * k + up;
            if (eyes != null) face = model.InverseTransformPoint(eyes.position).y * k + up;
            AnimatePerson(model, NpcController(NpcIdle(L, key)));
            return true;
        }

        private static int NpcIdle(NpcLook L, string key)
        {
            return L.ghost ? 3 : (L.idle >= 0 ? L.idle : StableSeed("idle_" + key) % 3);
        }

        private static void AnimatePerson(Transform model, RuntimeAnimatorController controller)
        {
            var anim = model.gameObject.AddComponent<Animator>();
            anim.runtimeAnimatorController = controller;
            anim.applyRootMotion = false;
            anim.cullingMode = AnimatorCullingMode.CullCompletely;
        }

        /// <summary>The PSX shader wearing the model's own texture, on a moving body: no shadows, nothing static.</summary>
        private static void DressModel(Transform body, SkinnedMeshRenderer smr, string matName, string texPath)
        {
            Material mat = ModelMat(matName, texPath, Color.white);
            var mats = smr.sharedMaterials;
            for (int i = 0; i < mats.Length; i++) mats[i] = mat;
            smr.sharedMaterials = mats;
            smr.updateWhenOffscreen = false;
            smr.quality = SkinQuality.Bone2;
            smr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            foreach (var t in body.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = false;
        }

        // ================================================================== a model from elsewhere

        private static bool OutsideBody(Transform model, NpcLook L, string key, out float tall, out float face)
        {
            tall = L.modelHeight + model.localPosition.y;
            face = tall * 0.8f;
            GameObject prefab = ModelAsset(L.modelPath);
            if (prefab == null) return false;
            var inst = (GameObject)Object.Instantiate(prefab);
            inst.name = "Rig";
            var smr = inst.GetComponentInChildren<SkinnedMeshRenderer>(true);
            var bones = new Dictionary<string, Transform>();
            foreach (var t in inst.GetComponentsInChildren<Transform>(true)) if (!bones.ContainsKey(t.name)) bones[t.name] = t;
            for (int i = 0; i < ModelBoneMap.GetLength(0); i++)
                if (!bones.ContainsKey(ModelBoneMap[i, 1]) || smr == null)
                {
                    Debug.LogError("[WizardsVRC] " + L.modelPath + " has no skinned mesh, or no '" + ModelBoneMap[i, 1] + "' bone: " + key + " has no body.");
                    Object.DestroyImmediate(inst);
                    return false;
                }
            foreach (var a in inst.GetComponentsInChildren<Animator>(true)) Object.DestroyImmediate(a);

            // Its height, from the mesh as it stands in the file.
            Bounds mb = smr.sharedMesh.bounds;
            float lo = float.MaxValue, hi = float.MinValue;
            for (int c = 0; c < 8; c++)
            {
                var corner = new Vector3((c & 1) == 0 ? mb.min.x : mb.max.x, (c & 2) == 0 ? mb.min.y : mb.max.y, (c & 4) == 0 ? mb.min.z : mb.max.z);
                float y = inst.transform.InverseTransformPoint(smr.transform.TransformPoint(corner)).y;
                lo = Mathf.Min(lo, y); hi = Mathf.Max(hi, y);
            }
            float scale = L.modelHeight / Mathf.Max(0.05f, hi - lo);
            model.localScale = Vector3.one;
            inst.transform.SetParent(model, false);
            inst.transform.localPosition = new Vector3(0f, -lo * scale, 0f);
            inst.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);     // the file faces +Z; a body faces -Z
            inst.transform.localScale = Vector3.one * scale;
            DressModel(model, smr, "Person_" + key, L.modelPath.Substring(0, L.modelPath.Length - 4) + "_PSX.png");

            // Arms down from the T-pose (about the body's forward axis), elbows bent a little forward.
            foreach (string side in new[] { "Left", "Right" })
            {
                Transform upper = bones[side + "_UpperArm"];
                float x = model.InverseTransformPoint(upper.position).x;
                TurnAboutBody(model, upper, Quaternion.Euler(0f, 0f, x > 0f ? -ModelArmDrop : ModelArmDrop));
                Transform lower;
                if (bones.TryGetValue(side + "_LowerArm", out lower)) TurnAboutBody(model, lower, Quaternion.Euler(ModelElbowBend, 0f, 0f));
            }

            // The eyes: a little up the head from its joint (the story scenes' cameras aim here).
            float headY = model.InverseTransformPoint(bones["Head"].position).y;
            face = Mathf.Clamp(headY + (L.modelHeight - headY) * 0.4f, L.modelHeight * 0.5f, L.modelHeight) + model.localPosition.y;

            // Where each mapped bone stands at rest, for carrying the clips over.
            var map = new Dictionary<string, ModelBone>();
            for (int i = 0; i < ModelBoneMap.GetLength(0); i++)
            {
                Transform b = bones[ModelBoneMap[i, 1]];
                map[ModelBoneMap[i, 0]] = new ModelBone
                {
                    path = AnimationUtility.CalculateTransformPath(b, model), t = b, baseLocal = b.localRotation, basePos = b.localPosition,
                    parentRest = Quaternion.Inverse(model.rotation) * b.parent.rotation,
                };
            }
            int idle = NpcIdle(L, key);
            if (idle == 3 || idle == 4) idle = 1;   // (the float and the slouch are the game's own bodies')
            float restY = NpcRestPose(idle, false).y;
            Transform hips = map["Hips"].t;
            // The hips' bob is in the clips' own units, their hips at restY; this one's are where they are.
            float hipsScale = Mathf.Max(0.2f, model.InverseTransformPoint(hips.position).y / restY);
            System.Func<AnimationClip, AnimationClip> retarget = src => RetargetClip(src, map, model, hips, restY, hipsScale);
            AnimatePerson(model, NpcController(idle, false, System.IO.Path.GetFileNameWithoutExtension(L.modelPath), retarget));
            return true;
        }

        /// <summary>Turns a bone about the body's own axes (through the bone's joint), keeping its children with it.</summary>
        private static void TurnAboutBody(Transform body, Transform bone, Quaternion turn)
        {
            Quaternion br = body.rotation;
            bone.rotation = br * turn * Quaternion.Inverse(br) * bone.rotation;
        }

        /// <summary>
        /// A clip carried over onto an outside model's bones (see the class comment): sampled 30 times a second, each mapped
        /// joint's turn (Euler degrees about the body's axes) made into the bone's local turn, and the hips' bob into their
        /// position. Curves for joints the model hasn't got (tail, wings) and the spine's stretch are dropped.
        /// </summary>
        private static AnimationClip RetargetClip(AnimationClip src, Dictionary<string, ModelBone> map, Transform model, Transform hips, float restY, float hipsScale)
        {
            var dst = NewClip(src.name, AnimationUtility.GetAnimationClipSettings(src).loopTime);
            var curves = new Dictionary<string, AnimationCurve>();
            foreach (var b in AnimationUtility.GetCurveBindings(src)) curves[b.path + "|" + b.propertyName] = AnimationUtility.GetEditorCurve(src, b);
            float len = Mathf.Max(src.length, 1f / 30f);
            int n = Mathf.Max(2, Mathf.CeilToInt(len * 30f) + 1);
            foreach (var kv in map)
            {
                string p = kv.Key;
                ModelBone mb = kv.Value;
                AnimationCurve cx, cy, cz;
                curves.TryGetValue(p + "|localEulerAnglesRaw.x", out cx);
                curves.TryGetValue(p + "|localEulerAnglesRaw.y", out cy);
                curves.TryGetValue(p + "|localEulerAnglesRaw.z", out cz);
                if (cx != null || cy != null || cz != null)
                {
                    var keys = new Keyframe[4][];
                    for (int k = 0; k < 4; k++) keys[k] = new Keyframe[n];
                    Quaternion prev = mb.baseLocal;
                    Quaternion pinv = Quaternion.Inverse(mb.parentRest);
                    for (int i = 0; i < n; i++)
                    {
                        float t = Mathf.Min(len, i / 30f);
                        Quaternion turn = Quaternion.Euler(cx != null ? cx.Evaluate(t) : 0f, cy != null ? cy.Evaluate(t) : 0f, cz != null ? cz.Evaluate(t) : 0f);
                        Quaternion q = pinv * turn * mb.parentRest * mb.baseLocal;
                        if (Quaternion.Dot(q, prev) < 0f) q = new Quaternion(-q.x, -q.y, -q.z, -q.w);   // (no sudden flips between keys)
                        prev = q;
                        keys[0][i] = new Keyframe(t, q.x); keys[1][i] = new Keyframe(t, q.y); keys[2][i] = new Keyframe(t, q.z); keys[3][i] = new Keyframe(t, q.w);
                    }
                    string[] props = { "m_LocalRotation.x", "m_LocalRotation.y", "m_LocalRotation.z", "m_LocalRotation.w" };
                    for (int k = 0; k < 4; k++)
                        AnimationUtility.SetEditorCurve(dst, EditorCurveBinding.FloatCurve(mb.path, typeof(Transform), props[k]), new AnimationCurve(keys[k]));
                }
                AnimationCurve py;
                if (p == "Hips" && curves.TryGetValue(p + "|m_LocalPosition.y", out py))
                {
                    var keys = new Keyframe[3][];
                    for (int k = 0; k < 3; k++) keys[k] = new Keyframe[n];
                    for (int i = 0; i < n; i++)
                    {
                        float t = Mathf.Min(len, i / 30f);
                        Vector3 offset = hips.parent.InverseTransformVector(model.TransformVector(new Vector3(0f, (py.Evaluate(t) - restY) * hipsScale, 0f)));
                        Vector3 pos = mb.basePos + offset;
                        keys[0][i] = new Keyframe(t, pos.x); keys[1][i] = new Keyframe(t, pos.y); keys[2][i] = new Keyframe(t, pos.z);
                    }
                    string[] props = { "m_LocalPosition.x", "m_LocalPosition.y", "m_LocalPosition.z" };
                    for (int k = 0; k < 3; k++)
                        AnimationUtility.SetEditorCurve(dst, EditorCurveBinding.FloatCurve(mb.path, typeof(Transform), props[k]), new AnimationCurve(keys[k]));
                }
            }
            return dst;
        }
    }
}
