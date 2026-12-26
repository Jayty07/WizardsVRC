using System.Collections.Generic;
using System.IO;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Sunfire Wyrm's dragon: an eastern dragon in fire colours (long, wingless, antlered, whiskered, a mane and a crest
    /// of flame down its back, four short legs, a tuft of flame for a tail). Original art, made for this world.
    ///
    /// It's modelled in Blender with everything else (Models/Wyrm, from Tools/blender/props_wyrm.py); where its parts go is in
    /// WyrmMeshData.cs (from Tools/make_sunfire_wyrm.py). Here they become:
    ///   - the spell's rig (BuildSunfireWyrm, Spells/SunfireWyrmBuilder.cs): a head with a jaw that opens and 24 lengths of body, which SunfireWyrm
    ///     flies through the cast; the fire it sheds, its breath, and its voice;
    ///   - the dragon posed as on its card (BuildWyrmPose): what the card's picture is rendered from, and what a
    ///     minion's unstaged cast of the spell sends along its path.
    /// It is drawn after the dark that falls for a big spell's charge (WizardsVRC/DuskVeil), so it stays as bright as
    /// the rest of the magic.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Sunfire Wyrm's card id.</summary>
        private const int SunfireWyrmCard = 111;

        /// <summary>
        /// Its skin: the model's own picture (Models/Wyrm, its flames and eyes lit by themselves), a faint glow of its own all
        /// over, and drawn after the dark of a big spell's charge (the veil is at Transparent-10; this is solid, so it still
        /// hides and is hidden by the world as usual).
        /// </summary>
        private static Material WyrmSkinMat()
        {
            Material mat = ModelMat("Wyrm", ModelsDir + "/Wyrm/Wyrm.png", Color.white);
            mat.SetColor("_EmissionColor", new Color(0.1f, 0.035f, 0.01f));
            mat.renderQueue = 2995;
            mat.enableInstancing = true;
            EditorUtility.SetDirty(mat);
            return mat;
        }

        private static GameObject WyrmPart(Transform parent, string name, Mesh mesh, Material mat)
        {
            var go = new GameObject(name);
            go.isStatic = false;
            go.transform.SetParent(parent, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            return go;
        }

        private static Vector3 WyrmVec(float[] a, int at)
        {
            return new Vector3(a[at], a[at + 1], a[at + 2]);
        }

        /// <summary>The dragon's five meshes: head, jaw, a length of body, one with legs, and the tail.</summary>
        private static Mesh[] WyrmMeshes()
        {
            var parts = new[] { "Head", "Jaw", "Segment", "SegmentLegs", "Tail" };
            var meshes = new Mesh[parts.Length];
            for (int i = 0; i < parts.Length; i++)
            {
                ModelShape s;
                if (ShapeOfModel("Wyrm/" + parts[i], out s)) meshes[i] = s.mesh;
            }
            return meshes;
        }

        /// <summary>Which of WyrmMeshes body segment i wears.</summary>
        private static Mesh WyrmSegmentMesh(Mesh[] meshes, int i)
        {
            if (i == WyrmMeshData.Segments - 1) return meshes[4];
            return System.Array.IndexOf(WyrmMeshData.LegSegments, i) >= 0 ? meshes[3] : meshes[2];
        }

        /// <summary>A flame's colours over its life: white-hot, gold, orange, red, out; 'power' is how bright it is at its start.</summary>
        private static Gradient WyrmFireRamp(float power)
        {
            var g = new Gradient();
            g.SetKeys(new[]
                {
                    new GradientColorKey(new Color(1f, 0.86f, 0.42f), 0f), new GradientColorKey(new Color(1f, 0.78f, 0.30f), 0.15f),
                    new GradientColorKey(new Color(1f, 0.50f, 0.10f), 0.4f), new GradientColorKey(new Color(0.88f, 0.22f, 0.05f), 0.75f),
                    new GradientColorKey(new Color(0.36f, 0.06f, 0.06f), 1f),
                },
                new[] { new GradientAlphaKey(power, 0f), new GradientAlphaKey(0.8f * power, 0.6f), new GradientAlphaKey(0f, 1f) });
            return g;
        }

        /// <summary>
        /// Makes one of the rig's emit-on-demand particle systems (CinePS) burn: its colours over its life, how its
        /// particles' size changes (from 'size0' to 'size1' of their own), how fast they rise whatever else they do, and
        /// how far they are drawn out along the way they move (0 = not at all).
        /// </summary>
        private static void WyrmFire(ParticleSystem ps, Gradient ramp, float size0, float size1, float rise0, float rise1, float stretch)
        {
            var col = ps.colorOverLifetime;
            col.enabled = true;
            col.color = ramp;
            var sol = ps.sizeOverLifetime;
            sol.enabled = true;
            float most = Mathf.Max(size0, size1);
            sol.size = new ParticleSystem.MinMaxCurve(most, AnimationCurve.Linear(0f, size0 / most, 1f, size1 / most));
            if (rise1 > 0f)
            {
                var vel = ps.velocityOverLifetime;
                vel.enabled = true;
                vel.space = ParticleSystemSimulationSpace.World;
                vel.x = new ParticleSystem.MinMaxCurve(0f, 0f);
                vel.y = new ParticleSystem.MinMaxCurve(rise0, rise1);
                vel.z = new ParticleSystem.MinMaxCurve(0f, 0f);
            }
            var r = ps.GetComponent<ParticleSystemRenderer>();
            r.maxParticleSize = 0.4f;
            if (stretch <= 0f) return;
            r.renderMode = ParticleSystemRenderMode.Stretch;
            r.lengthScale = stretch;
            r.velocityScale = 0.03f;
        }

        /// <summary>The flames off its back: the picture is white-hot at its heart already, so only the body of them cools as they rise.</summary>
        private static Gradient WyrmFlameRamp()
        {
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(new Color(1f, 0.56f, 0.12f), 0f), new GradientColorKey(new Color(1f, 0.34f, 0.05f), 0.5f), new GradientColorKey(new Color(0.72f, 0.10f, 0.04f), 1f) },
                new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.10f), new GradientAlphaKey(0.9f, 0.6f), new GradientAlphaKey(0f, 1f) });
            return g;
        }

        /// <summary>
        /// The dragon as a prefab to use anywhere in Unity (another spell, a scene of its own, another project by way of
        /// Assets > Export Package): a head with its jaw, and the 24 lengths of body as a chain behind it, laid out
        /// straight, with nothing driving it. Each length is a bare pivot (Body_00...) with its mesh on a child of its own
        /// (Size_00...), so a length's girth never skews the lengths behind it. Pose it by hand, or from a script the way
        /// SunfireWyrm does. The same rig for other programs, with animations, is Exports/SunfireWyrm/SunfireWyrm.glb
        /// (Tools/export_sunfire_wyrm.py).
        /// </summary>
        [MenuItem("WizardsVRC/Export/Sunfire Wyrm Rig (prefab)")]
        private static void ExportWyrmPrefab()
        {
            Material skin = WyrmSkinMat();
            Mesh[] meshes = WyrmMeshes();
            var root = new GameObject("SunfireWyrmRig");
            Transform head = WyrmPart(root.transform, "Head", meshes[0], skin).transform;
            Transform jaw = WyrmPart(head, "Jaw", meshes[1], skin).transform;
            jaw.localPosition = WyrmVec(WyrmMeshData.JawHinge, 0);
            Child(head, "MouthPoint", WyrmVec(WyrmMeshData.Mouth, 0));
            Child(head, "ManePoint", WyrmVec(WyrmMeshData.Mane, 0));
            // (SunfireWyrm's own measures: the first length 0.34 m behind the head's pivot, the rest 0.38 m apart.)
            Transform link = root.transform;
            for (int i = 0; i < WyrmMeshData.Segments; i++)
            {
                link = Child(link, "Body_" + i.ToString("00"), new Vector3(0f, 0f, i == 0 ? -0.34f : -0.38f));
                Transform size = WyrmPart(link, "Size_" + i.ToString("00"), WyrmSegmentMesh(meshes, i), skin).transform;
                size.localScale = new Vector3(WyrmMeshData.SegmentAcross[i], WyrmMeshData.SegmentAcross[i], WyrmMeshData.SegmentAlong[i]);
            }
            string dir = "Assets/WizardsVRC/Generated/Wyrm";
            Directory.CreateDirectory(dir);
            AssetDatabase.Refresh();
            string path = dir + "/SunfireWyrmRig.prefab";
            GameObject prefab = PrefabUtility.SaveAsPrefabAsset(root, path);
            Object.DestroyImmediate(root);
            AssetDatabase.SaveAssets();
            Selection.activeObject = prefab;
            EditorGUIUtility.PingObject(prefab);
            Debug.Log("[WizardsVRC] Sunfire Wyrm rig saved as " + path + " (its meshes, material and skin are in the project already).");
        }

        /// <summary>
        /// The dragon as it is on its card (WyrmMeshData.Pose*, laid out by Tools/make_sunfire_wyrm.py): reared up out of
        /// a coil, its head lunging forward with its jaws open. Facing +Z, standing on 'parent'.
        /// </summary>
        private static void BuildWyrmPose(Transform parent)
        {
            Material skin = WyrmSkinMat();
            Mesh[] meshes = WyrmMeshes();
            float[] h = WyrmMeshData.PoseHead;
            Transform head = WyrmPart(parent, "Head", meshes[0], skin).transform;
            head.localPosition = WyrmVec(h, 0);
            head.localRotation = Quaternion.LookRotation(WyrmVec(h, 3), WyrmVec(h, 6));
            head.localScale = Vector3.one * h[9];
            Transform jaw = WyrmPart(head, "Jaw", meshes[1], skin).transform;
            jaw.localPosition = WyrmVec(WyrmMeshData.JawHinge, 0);
            jaw.localRotation = Quaternion.Euler(WyrmMeshData.PoseJawDegrees, 0f, 0f);
            float[] s = WyrmMeshData.PoseSegments;
            for (int i = 0; i < WyrmMeshData.Segments && i * 10 + 9 < s.Length; i++)
            {
                int at = i * 10;
                Transform seg = WyrmPart(parent, "Segment" + i.ToString("00"), WyrmSegmentMesh(meshes, i), skin).transform;
                seg.localPosition = WyrmVec(s, at);
                seg.localRotation = Quaternion.LookRotation(WyrmVec(s, at + 3), WyrmVec(s, at + 6));
                seg.localScale = new Vector3(WyrmMeshData.SegmentAcross[i], WyrmMeshData.SegmentAcross[i], WyrmMeshData.SegmentAlong[i]) * s[at + 9];
            }
        }
    }
}
