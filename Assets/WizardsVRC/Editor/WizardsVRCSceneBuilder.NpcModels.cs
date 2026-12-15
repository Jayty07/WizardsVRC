using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// NPC bodies from model files (NpcLook.modelPath: a rigged FBX in Assets/WizardsVRC/Models, made PSX-style by
    /// Tools/psx_model/psxify.py), in place of a built body. Everything else about the NPC stays as it is: the crate it
    /// stands on, its name tag and click box, the story scenes' stand-ins, and the same Animator states and triggers as a
    /// built body (idle, Attend, Talk and every emote), so QuestNpc, NpcInteractions and CutscenePlayer drive it unchanged.
    ///
    /// The model is turned to face -Z like a built body, scaled to NpcLook.modelHeight, given the PSX shader with its own
    /// texture, and its arms brought down from the file's T-pose (to rest a little out from the body, clear of a robe).
    /// The built bodies' clips are then carried over onto its skeleton: each joint of a built body (hips, spine, neck,
    /// head, the two shoulders) has a bone it maps to, and a joint's turn, about the body's own axes, becomes the same turn
    /// of that bone about the same axes (the bones' own axes differ from file to file, so this is worked out from where
    /// the bones stand at rest). The hips' bob carries over too; the spine's breathing stretch and a tail's swish don't.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Built body joint (clip path) -> the model's bone. Humanoid names as Tripo and VRM rigs use them.</summary>
        private static readonly string[,] ModelBoneMap =
        {
            { "Hips", "Hips" },
            { "Hips/Spine", "Spine" },
            { "Hips/Spine/Neck", "Neck" },
            { NpcHead, "Head" },
            { NpcArmL, "Left_UpperArm" },
            { NpcArmR, "Right_UpperArm" },
        };

        /// <summary>How far the arms come down from a T-pose to rest (degrees), and how much the elbows bend forward.</summary>
        private const float ModelArmDrop = 40f, ModelElbowBend = 22f;

        private class ModelBone
        {
            public string path;          // from the Animator's object (the body's Model pivot)
            public Quaternion baseLocal; // its local turn at rest (arms down)
            public Quaternion parentRest; // its parent's turn at rest, in the Model pivot's frame
            public Vector3 basePos;      // (the hips) local position at rest
            public Transform t;
        }

        /// <summary>
        /// Builds the body from L.modelPath under 'model' (a built body's Model pivot). Returns false, building nothing,
        /// if the file can't be had or isn't a rigged humanoid, so the built body is used instead. 'height' is how tall it
        /// stands, 'face' how high its eyes are.
        /// </summary>
        private static bool ImportedNpcBody(Transform model, NpcLook L, string name, out float height, out float face)
        {
            height = 0f;
            face = 0f;
            var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(L.modelPath);
            if (prefab == null)
            {
                Debug.LogWarning("[WizardsVRC] NPC model " + L.modelPath + " is missing: " + name + " gets a built body.");
                return false;
            }
            var inst = (GameObject)Object.Instantiate(prefab);
            inst.name = "Rig";
            var smr = inst.GetComponentInChildren<SkinnedMeshRenderer>();
            var bones = new Dictionary<string, Transform>();
            foreach (var t in inst.GetComponentsInChildren<Transform>(true)) if (!bones.ContainsKey(t.name)) bones[t.name] = t;
            for (int i = 0; i < ModelBoneMap.GetLength(0); i++)
                if (!bones.ContainsKey(ModelBoneMap[i, 1]) || smr == null)
                {
                    Debug.LogWarning("[WizardsVRC] NPC model " + L.modelPath + " has no skinned mesh or no '" + ModelBoneMap[i, 1] + "' bone: " + name + " gets a built body.");
                    Object.DestroyImmediate(inst);
                    return false;
                }
            foreach (var a in inst.GetComponentsInChildren<Animator>(true)) Object.DestroyImmediate(a);   // (the body's own Animator drives it)

            // Its height, from the mesh as it stands in the file.
            Bounds mb = smr.sharedMesh.bounds;
            float lo = float.MaxValue, hi = float.MinValue;
            for (int c = 0; c < 8; c++)
            {
                var corner = new Vector3((c & 1) == 0 ? mb.min.x : mb.max.x, (c & 2) == 0 ? mb.min.y : mb.max.y, (c & 4) == 0 ? mb.min.z : mb.max.z);
                float y = inst.transform.InverseTransformPoint(smr.transform.TransformPoint(corner)).y;
                lo = Mathf.Min(lo, y); hi = Mathf.Max(hi, y);
            }
            float fileHeight = Mathf.Max(0.05f, hi - lo);
            float scale = L.modelHeight / fileHeight;

            model.localScale = Vector3.one;
            inst.transform.SetParent(model, false);
            inst.transform.localPosition = new Vector3(0f, -lo * scale, 0f);
            inst.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);     // the file faces +Z; a body faces -Z
            inst.transform.localScale = Vector3.one * scale;
            height = L.modelHeight;

            // The PSX shader, wearing the model's own texture (point filtered).
            string texPath = L.modelPath.Substring(0, L.modelPath.Length - 4) + "_PSX.png";
            var imp = AssetImporter.GetAtPath(texPath) as TextureImporter;
            if (imp != null && (imp.filterMode != FilterMode.Point || imp.mipmapEnabled || imp.textureCompression != TextureImporterCompression.Uncompressed))
            {
                imp.filterMode = FilterMode.Point;
                imp.mipmapEnabled = false;
                imp.textureCompression = TextureImporterCompression.Uncompressed;
                imp.SaveAndReimport();
            }
            Material mat = PMatBase("NpcModel_" + System.IO.Path.GetFileNameWithoutExtension(L.modelPath), Color.white, 1f, default(Color));
            mat.mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>(texPath);
            mat.mainTextureScale = Vector2.one;
            mat.SetFloat("_WorldUV", 0f);
            if (mat.HasProperty("_VertexPaint")) mat.SetFloat("_VertexPaint", 0f);   // (the file's colours are all in its texture)
            EditorUtility.SetDirty(mat);
            foreach (var r in inst.GetComponentsInChildren<Renderer>(true))
            {
                var mats = r.sharedMaterials;
                for (int i = 0; i < mats.Length; i++) mats[i] = mat;
                r.sharedMaterials = mats;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            smr.updateWhenOffscreen = false;
            foreach (var t in inst.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = false;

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
            face = Mathf.Clamp(headY + (height - headY) * 0.4f, height * 0.5f, height);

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
            int idle = L.idle >= 0 ? L.idle : Mathf.Abs(name.GetHashCode()) % 3;
            if (idle == 3 || idle == 4) idle = 1;   // (the float and the slouch are built bodies' own)
            float restY = NpcRestPose(idle, false).y;
            Transform hips = map["Hips"].t;
            // The hips' bob is in the body's own units: a built body's hips stand at restY; this one's where they are.
            float hipsScale = Mathf.Max(0.2f, model.InverseTransformPoint(hips.position).y / restY);
            System.Func<AnimationClip, AnimationClip> retarget = src => RetargetClip(src, map, model, hips, restY, hipsScale);
            var anim = model.gameObject.AddComponent<Animator>();
            anim.runtimeAnimatorController = NpcController(idle, false, System.IO.Path.GetFileNameWithoutExtension(L.modelPath), retarget);
            anim.applyRootMotion = false;
            anim.cullingMode = AnimatorCullingMode.CullCompletely;
            return true;
        }

        /// <summary>Turns a bone about the body's own axes (through the bone's joint), keeping its children with it.</summary>
        private static void TurnAboutBody(Transform body, Transform bone, Quaternion turn)
        {
            Quaternion br = body.rotation;
            bone.rotation = br * turn * Quaternion.Inverse(br) * bone.rotation;
        }

        /// <summary>
        /// A built body's clip carried over onto a model's bones (see the class comment): sampled 30 times a second, each
        /// mapped joint's turn (Euler degrees about the body's axes) made into the bone's local turn, and the hips' bob
        /// into their position. Curves for joints the model hasn't got (tail, wings) and the spine's stretch are dropped.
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
