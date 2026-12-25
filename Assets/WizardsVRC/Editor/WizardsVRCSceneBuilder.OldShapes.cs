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
    }
}
