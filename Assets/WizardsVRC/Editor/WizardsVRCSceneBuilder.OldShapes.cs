using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        // ------------------------------------------------------------------ meshes

        private static readonly Dictionary<string, Mesh> _dressMeshes = new Dictionary<string, Mesh>();

        /// <summary>Builds (once per editor session) and saves a dressing mesh, with the same UVs the other low-poly meshes get.</summary>
        private static Mesh DressMesh(string name, System.Func<MeshBuilder> build)
        {
            Mesh mesh;
            if (_dressMeshes.TryGetValue(name, out mesh) && mesh != null) return mesh;
            MeshBuilder mb = build();
            Directory.CreateDirectory(MeshesDir);
            string path = MeshesDir + "/" + name + ".asset";
            var uv = new List<Vector2>();
            for (int i = 0; i + 2 < mb.v.Count; i += 3)
            {
                Vector3 n = Vector3.Cross(mb.v[i + 1] - mb.v[i], mb.v[i + 2] - mb.v[i]).normalized;
                for (int k = 0; k < 3; k++)
                {
                    Vector3 v = mb.v[i + k];
                    uv.Add(Mathf.Abs(n.y) > 0.7f ? new Vector2(v.x, v.z) : new Vector2(v.x + v.z, v.y));
                }
            }
            mesh = AssetDatabase.LoadAssetAtPath<Mesh>(path);
            bool fresh = mesh == null;
            if (fresh) mesh = new Mesh { name = name };
            else mesh.Clear();
            mesh.SetVertices(mb.v);
            mesh.SetUVs(0, uv);
            mesh.SetTriangles(mb.t, 0);
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            if (fresh) AssetDatabase.CreateAsset(mesh, path);
            else EditorUtility.SetDirty(mesh);
            _dressMeshes[name] = mesh;
            return mesh;
        }

        /// <summary>
        /// A solid turned round the Y axis: 'profile' runs up its outside as (radius, height) points, starting and ending
        /// on the axis for closed ends. Faces look outwards.
        /// </summary>
        private static MeshBuilder DressLathe(Vector2[] profile, int sides)
        {
            var mb = new MeshBuilder();
            for (int i = 0; i + 1 < profile.Length; i++)
            {
                Vector2 a = profile[i], b = profile[i + 1];
                for (int s = 0; s < sides; s++)
                {
                    float mid = (s + 0.5f) / sides * Mathf.PI * 2f;
                    Vector3 radial = new Vector3(Mathf.Cos(mid), 0f, Mathf.Sin(mid));
                    // Outwards: the profile's direction turned a quarter turn away from the axis.
                    Vector3 want = radial * (b.y - a.y) + Vector3.up * (a.x - b.x);
                    Vector3 a0 = Ring(s, sides, a.x, a.y), a1 = Ring(s + 1, sides, a.x, a.y);
                    Vector3 b0 = Ring(s, sides, b.x, b.y), b1 = Ring(s + 1, sides, b.x, b.y);
                    if (a.x > 0.0001f) mb.Tri(a0, a1, b1, want);
                    if (b.x > 0.0001f) mb.Tri(a0, b1, b0, want);
                }
            }
            return mb;
        }

        private static Vector3 DressRingPoint(int i, int segs, int j, int sides, float tube)
        {
            float a = i / (float)segs * Mathf.PI * 2f, b = j / (float)sides * Mathf.PI * 2f;
            float r = 0.5f + Mathf.Cos(b) * tube;
            return new Vector3(Mathf.Cos(a) * r, Mathf.Sin(b) * tube, Mathf.Sin(a) * r);
        }

        /// <summary>A ring lying flat (radius 0.5 to the middle of its tube).</summary>
        private static MeshBuilder DressRing(float tube, int segs, int sides)
        {
            var mb = new MeshBuilder();
            for (int i = 0; i < segs; i++)
            {
                float am = (i + 0.5f) / segs * Mathf.PI * 2f;
                Vector3 core = new Vector3(Mathf.Cos(am), 0f, Mathf.Sin(am)) * 0.5f;
                for (int j = 0; j < sides; j++)
                {
                    Vector3 a = DressRingPoint(i, segs, j, sides, tube), b = DressRingPoint(i + 1, segs, j, sides, tube);
                    Vector3 c = DressRingPoint(i + 1, segs, j + 1, sides, tube), e = DressRingPoint(i, segs, j + 1, sides, tube);
                    mb.Quad(a, b, c, e, (a + b + c + e) / 4f - core);
                }
            }
            return mb;
        }

        /// <summary>Blades of grass: thin three-sided spikes fanning out from the middle, up to 1 tall.</summary>
        private static MeshBuilder DressBlades(int blades, float lean, float width, int seed)
        {
            var mb = new MeshBuilder();
            var rng = new System.Random(seed);
            for (int k = 0; k < blades; k++)
            {
                float a = (k + (float)rng.NextDouble() * 0.7f) / blades * Mathf.PI * 2f;
                Vector3 dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                Vector3 across = new Vector3(-dir.z, 0f, dir.x);
                float h = blades == 1 ? 1f : 0.55f + (float)rng.NextDouble() * 0.45f;
                Vector3 foot = blades == 1 ? Vector3.zero : dir * (0.05f + 0.12f * (float)rng.NextDouble());
                Vector3 tip = foot + dir * (lean * (0.5f + (float)rng.NextDouble())) + Vector3.up * h;
                Vector3 b0 = foot + across * width, b1 = foot - across * width, b2 = foot + dir * (width * 1.5f);
                Vector3 mid = (b0 + b1 + b2 + tip) / 4f;
                mb.Tri(b0, b1, tip, (b0 + b1 + tip) / 3f - mid);
                mb.Tri(b1, b2, tip, (b1 + b2 + tip) / 3f - mid);
                mb.Tri(b2, b0, tip, (b2 + b0 + tip) / 3f - mid);
            }
            return mb;
        }

        // radius 0.5, y 0..0.5: a mound with a flat base
        private static Mesh DressDome()
        {
            return DressMesh("PSX_DressDome", () => DressLathe(new[] { new Vector2(0f, 0f), new Vector2(0.5f, 0f), new Vector2(0.44f, 0.24f), new Vector2(0.25f, 0.43f), new Vector2(0f, 0.5f) }, 7));
        }

        // y 0..1, radius 0.4 at the ends and 0.5 at the belly
        private static Mesh DressBarrel()
        {
            return DressMesh("PSX_DressBarrel", () => DressLathe(new[] { new Vector2(0f, 0f), new Vector2(0.4f, 0f), new Vector2(0.5f, 0.5f), new Vector2(0.4f, 1f), new Vector2(0f, 1f) }, 8));
        }

        // y 0..1: a narrow foot, a belly of radius 0.5, a neck and a flared lip of radius 0.31
        private static Mesh DressUrn()
        {
            return DressMesh("PSX_DressUrn", () => DressLathe(new[] { new Vector2(0f, 0f), new Vector2(0.24f, 0f), new Vector2(0.5f, 0.42f), new Vector2(0.4f, 0.74f),
                new Vector2(0.24f, 0.86f), new Vector2(0.31f, 1f), new Vector2(0f, 1f) }, 7));
        }

        // y 0..1, radius 0.36 at the foot and 0.5 at the rim: a pot, bucket, tub or basket
        private static Mesh DressPot()
        {
            return DressMesh("PSX_DressPot", () => DressLathe(new[] { new Vector2(0f, 0f), new Vector2(0.36f, 0f), new Vector2(0.5f, 1f), new Vector2(0f, 1f) }, 8));
        }

        private static Mesh DressTorusThin() { return DressMesh("PSX_DressRingThin", () => DressRing(0.06f, 10, 4)); }
        private static Mesh DressTorusFat() { return DressMesh("PSX_DressRingFat", () => DressRing(0.14f, 8, 5)); }

        // radius 0.5 at y 0, facing up (one-sided): lily pads, puddles, lids
        private static Mesh DressDisc()
        {
            return DressMesh("PSX_DressDisc", () =>
            {
                var mb = new MeshBuilder();
                for (int s = 0; s < 8; s++) mb.Tri(Vector3.zero, Ring(s, 8, 0.5f, 0f), Ring(s + 1, 8, 0.5f, 0f), Vector3.up);
                return mb;
            });
        }

        private static Mesh DressTuft() { return DressMesh("PSX_DressTuft", () => DressBlades(6, 0.22f, 0.035f, 11)); }
        private static Mesh DressTuftWide() { return DressMesh("PSX_DressTuftWide", () => DressBlades(8, 0.5f, 0.05f, 23)); }
        private static Mesh DressTuftTall() { return DressMesh("PSX_DressTuftTall", () => DressBlades(4, 0.08f, 0.028f, 37)); }
        private static Mesh DressBlade() { return DressMesh("PSX_DressBlade", () => DressBlades(1, 0f, 0.03f, 5)); }

    }
}
