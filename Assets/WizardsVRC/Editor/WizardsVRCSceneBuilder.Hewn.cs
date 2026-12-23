using System.Collections.Generic;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The plain structure round the modelled pieces (a floor, a wall, a beam: anything whose size depends on the map) is
    /// hewn, not made of Unity's cubes: every block has its edges knocked off by a few centimetres and its corners a little
    /// out of true, with the light worn into its edges and gathering dark towards its foot, painted in vertex colours the
    /// way the models are. What you bump into stays a true box.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static readonly Dictionary<Vector4, Mesh> _hewn = new Dictionary<Vector4, Mesh>();

        /// <summary>A block 'scale' metres each way as a mesh in a 1 m box (scaled up by the object), its chamfers true to size.</summary>
        private static Mesh HewnMesh(Vector3 scale)
        {
            float x = Mathf.Abs(scale.x), y = Mathf.Abs(scale.y), z = Mathf.Abs(scale.z);
            float least = Mathf.Max(0.004f, Mathf.Min(x, Mathf.Min(y, z)));
            // Knocked off by up to 5 cm, never more than a fifth of its thinnest side; in steps, so blocks can share meshes.
            float cut = Mathf.Clamp(least * 0.2f, 0.0008f, 0.05f);
            System.Func<float, float> frac = side => Mathf.Clamp(Mathf.Ceil(cut / Mathf.Max(0.004f, side) * 100f) / 100f, 0.002f, 0.24f);
            int kind = Mathf.Abs(Mathf.RoundToInt((x * 3f + y * 7f + z * 13f) * 10f)) % 4;
            var key = new Vector4(frac(x), frac(y), frac(z), kind + (y > 1.2f ? 10 : 0));
            Mesh mesh;
            if (_hewn.TryGetValue(key, out mesh) && mesh != null) return mesh;

            // Each of the eight corners becomes three points, one on each face it belongs to.
            Vector3 c = new Vector3(key.x, key.y, key.z);
            var corner = new Vector3[8, 3];
            var rng = new System.Random(911 + kind * 37);
            for (int i = 0; i < 8; i++)
            {
                var s = new Vector3((i & 1) != 0 ? 1f : -1f, (i & 2) != 0 ? 1f : -1f, (i & 4) != 0 ? 1f : -1f);
                var j = new Vector3(0.7f + (float)rng.NextDouble() * 0.6f, 0.7f + (float)rng.NextDouble() * 0.6f, 0.7f + (float)rng.NextDouble() * 0.6f);
                Vector3 inn = new Vector3(0.5f - c.x * j.x, 0.5f - c.y * j.y, 0.5f - c.z * j.z);
                corner[i, 0] = Vector3.Scale(s, new Vector3(0.5f, inn.y, inn.z));
                corner[i, 1] = Vector3.Scale(s, new Vector3(inn.x, 0.5f, inn.z));
                corner[i, 2] = Vector3.Scale(s, new Vector3(inn.x, inn.y, 0.5f));
            }
            var v = new List<Vector3>();
            var n = new List<Vector3>();
            var col = new List<Color>();
            var t = new List<int>();
            float footShade = y > 1.2f ? 0.8f : 0.9f;
            System.Action<Vector3[], bool> face = (p, edge) =>
            {
                Vector3 mid = Vector3.zero;
                foreach (var q in p) mid += q;
                Vector3 normal = Vector3.Cross(p[1] - p[0], p[2] - p[0]);
                if (Vector3.Dot(normal, mid) < 0f) { System.Array.Reverse(p); normal = -normal; }
                int at = v.Count;
                foreach (var q in p)
                {
                    v.Add(q);
                    n.Add(normal.normalized);
                    float shade = (edge ? 1f : 0.93f) * Mathf.Lerp(footShade, 1f, Mathf.Clamp01((q.y + 0.5f) * 2.4f));
                    col.Add(new Color(shade, shade, shade, 1f));
                }
                for (int k = 1; k + 1 < p.Length; k++) { t.Add(at); t.Add(at + k); t.Add(at + k + 1); }
            };
            for (int axis = 0; axis < 3; axis++)
            {
                int a = 1 << axis, u = 1 << ((axis + 1) % 3), w = 1 << ((axis + 2) % 3), ua = (axis + 1) % 3, wa = (axis + 2) % 3;
                for (int side = 0; side < 2; side++)
                {
                    int b = side * a;
                    face(new[] { corner[b, axis], corner[b | u, axis], corner[b | u | w, axis], corner[b | w, axis] }, false);
                }
                // The four edges that run along this axis.
                for (int e = 0; e < 4; e++)
                {
                    int b = ((e & 1) != 0 ? u : 0) | ((e & 2) != 0 ? w : 0);
                    face(new[] { corner[b, ua], corner[b | a, ua], corner[b | a, wa], corner[b, wa] }, true);
                }
            }
            for (int i = 0; i < 8; i++) face(new[] { corner[i, 0], corner[i, 1], corner[i, 2] }, true);
            mesh = new Mesh { name = "Hewn_" + _hewn.Count };
            mesh.SetVertices(v);
            mesh.SetNormals(n);
            mesh.SetColors(col);
            mesh.SetTriangles(t, 0);
            mesh.RecalculateBounds();
            _hewn[key] = mesh;
            return mesh;
        }

        /// <summary>A hewn block (see the class comment), static; solid = with a box to bump into.</summary>
        private static GameObject Hewn(Transform parent, string name, Vector3 localPos, Vector3 scale, Material mat, Quaternion rot, bool solid)
        {
            var go = new GameObject(name);
            go.isStatic = true;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = localPos;
            go.transform.localRotation = rot;
            go.transform.localScale = scale;
            go.AddComponent<MeshFilter>().sharedMesh = HewnMesh(scale);
            go.AddComponent<MeshRenderer>().sharedMaterial = mat;
            if (solid) go.AddComponent<BoxCollider>();
            return go;
        }

        private static void Block(Transform parent, string name, Vector3 localPos, Vector3 scale, Material mat)
        {
            Hewn(parent, name, localPos, scale, mat, Quaternion.identity, true);
        }

        private static void Block(Transform parent, string name, Vector3 localPos, Vector3 scale, Material mat, Quaternion rot)
        {
            Hewn(parent, name, localPos, scale, mat, rot, true);
        }

        /// <summary>Only what you bump into: a box with nothing to see.</summary>
        private static GameObject SolidBox(Transform parent, string name, Vector3 localPos, Vector3 size, Quaternion rot)
        {
            var go = Child(parent, name, localPos).gameObject;
            go.isStatic = true;
            go.transform.localRotation = rot;
            go.AddComponent<BoxCollider>().size = size;
            return go;
        }

        /// <summary>A flat picture's card, 1 x 1 m, its face to -Z, no collider (Models/Fx/Card).</summary>
        private static GameObject PictureCard()
        {
            var go = new GameObject("Picture");
            go.AddComponent<MeshFilter>().sharedMesh = Fx("Card");
            go.AddComponent<MeshRenderer>();
            return go;
        }
    }
}
