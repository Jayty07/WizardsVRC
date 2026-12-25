using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Lamplight in the dungeons, laid on once when the world is built, the way a PlayStation level's was: a dungeon is dim
    /// ('gloom'), and every lamp, fire, lit window and glowing crack in it (Lamp, below) throws its colour on whatever
    /// stands near it and in its sight. It ends up as a second colour on each corner of the combined scenery (the PSX
    /// shader adds it), so in play it costs nothing: no lights, no shadows, no lightmaps. Big flat faces near a lamp (the
    /// paving, above all) are cut into pieces first, or there'd be no corner for the light to fall on.
    /// Runs inside the merge pass (WizardsVRCSceneBuilder.Merge.cs), after the scenery's combined and before it's packed.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>A dungeon with lamps of its own: which cells it's dim in, how dim, and the lamps (where they are in the world).</summary>
        private sealed class LampPlace
        {
            public Transform root;
            public ZoneGrid g;
            /// <summary>The cells it's dim in; null = the whole zone.</summary>
            public HashSet<Vector2Int> cells;
            public Color gloom;
            public readonly List<HubLamp> lamps = new List<HubLamp>();

            private Matrix4x4 _toLocal;
            private Dictionary<long, int[]> _near;
            private const float NearCell = 12f;
            private static readonly int[] NoLamps = new int[0];

            /// <summary>Sorts the lamps by where their light falls.</summary>
            public void Ready()
            {
                _toLocal = root.worldToLocalMatrix;
                var lists = new Dictionary<long, List<int>>();
                for (int i = 0; i < lamps.Count; i++)
                {
                    Vector3 p = lamps[i].pos;
                    float r = lamps[i].reach;
                    for (int x = Mathf.FloorToInt((p.x - r) / NearCell); x <= Mathf.FloorToInt((p.x + r) / NearCell); x++)
                        for (int y = Mathf.FloorToInt((p.y - r) / NearCell); y <= Mathf.FloorToInt((p.y + r) / NearCell); y++)
                            for (int z = Mathf.FloorToInt((p.z - r) / NearCell); z <= Mathf.FloorToInt((p.z + r) / NearCell); z++)
                            {
                                List<int> l;
                                if (!lists.TryGetValue(Key(x, y, z), out l)) lists[Key(x, y, z)] = l = new List<int>();
                                l.Add(i);
                            }
                }
                _near = new Dictionary<long, int[]>();
                foreach (var kv in lists) _near[kv.Key] = kv.Value.ToArray();
            }

            private static long Key(int x, int y, int z) { return ((x + 65536L) << 40) | ((y + 65536L) << 20) | (z + 65536L); }

            public int[] Near(Vector3 p)
            {
                int[] l;
                return _near.TryGetValue(Key(Mathf.FloorToInt(p.x / NearCell), Mathf.FloorToInt(p.y / NearCell), Mathf.FloorToInt(p.z / NearCell)), out l) ? l : NoLamps;
            }

            /// <summary>Whether any lamp's light could reach the point.</summary>
            public bool Reached(Vector3 p)
            {
                foreach (int i in Near(p)) if ((lamps[i].pos - p).sqrMagnitude < lamps[i].reach * lamps[i].reach) return true;
                return false;
            }

            /// <summary>Its roof, if it has one (the height over a spot, both in the zone's own frame): what's above that is out in the daylight.</summary>
            public System.Func<float, float, float> roof;

            /// <summary>How much the point is in the dungeon: 1 inside and in its walls, fading to 0 seven metres out where it opens on the rest of a street.</summary>
            public float Dim(Vector3 world)
            {
                Vector3 p = _toLocal.MultiplyPoint3x4(world);
                if (g == null) return roof != null && p.y > roof(p.x, p.z) + 1.2f ? 0f : 1f;       // (a place of its own, with no map: a tower, the casino's roof)
                float x = p.x / g.cell + g.width * 0.5f - 0.5f, y = g.height * 0.5f - 0.5f - p.z / g.cell, w = 1f;
                if (cells == null) { if (x < -3f || y < -3f || x > g.width + 2f || y > g.height + 2f) return 0f; }
                else
                {
                    int cx = Mathf.RoundToInt(x), cy = Mathf.RoundToInt(y);
                    if (!cells.Contains(new Vector2Int(cx, cy)))
                    {
                        float near = 9f;
                        for (int dy = -1; dy <= 1; dy++)
                            for (int dx = -1; dx <= 1; dx++)
                                if (cells.Contains(new Vector2Int(cx + dx, cy + dy)))
                                {
                                    float ex = Mathf.Max(0f, Mathf.Abs(x - cx - dx) - 0.5f) * g.cell, ey = Mathf.Max(0f, Mathf.Abs(y - cy - dy) - 0.5f) * g.cell;
                                    near = Mathf.Min(near, Mathf.Sqrt(ex * ex + ey * ey));
                                }
                        w = Mathf.Clamp01((7f - near) / 2.8f);
                    }
                }
                return w > 0f && roof != null && p.y > roof(p.x, p.z) + 1.2f ? 0f : w;
            }
        }

        private static readonly List<LampPlace> _lampPlaces = new List<LampPlace>();
        private static readonly Dictionary<Mesh, Color32[]> _lampLaid = new Dictionary<Mesh, Color32[]>();
        /// <summary>The dungeon being built (null outside one: a lamp there throws no light).</summary>
        private static LampPlace _lampsHere;

        /// <summary>A lamp: where it hangs under 'holder', its colour, how strong it is, how far its light goes, and whether it's a fire.</summary>
        private static void Lamp(Transform holder, Vector3 at, Color c, float strength, float reach, bool fire = true)
        {
            if (_lampsHere == null) return;
            Color l = c.linear;
            _lampsHere.lamps.Add(new HubLamp { pos = holder.TransformPoint(at), r = l.r * strength, g = l.g * strength, b = l.b * strength, reach = reach, fire = fire });
        }

        /// <summary>Whether something stands in a dungeon with lamps (not in the hills far behind it: no lamp reaches those).</summary>
        private static bool InLampPlace(Transform t)
        {
            foreach (var p in _lampPlaces)
            {
                if (p.root == null || !t.IsChildOf(p.root)) continue;
                Transform back = p.root.Find("Backdrop");
                return back == null || !t.IsChildOf(back);
            }
            return false;
        }

        private const float LampStep = 3f;          // no edge near a lamp is longer than this
        private const float LampFull = 2.4f;        // the brightest a corner can be (the shader's own number)

        private static void LayLamplight()
        {
            foreach (var place in _lampPlaces)
            {
                if (place.root == null) continue;
                place.Ready();
                Transform back = place.root.Find("Backdrop");
                var here = new List<MeshFilter>();
                foreach (var mf in place.root.GetComponentsInChildren<MeshFilter>(true))
                {
                    if (mf.sharedMesh == null || !_combined.Contains(mf.sharedMesh) || mf.sharedMesh.subMeshCount != 1) continue;
                    if (back != null && mf.transform.IsChildOf(back)) continue;
                    here.Add(mf);
                }
                // What light can't pass: everything here that's bigger than a hand.
                var walls = new List<float>();
                var world = new Vector3[here.Count][];
                for (int k = 0; k < here.Count; k++)
                {
                    Mesh m = here[k].sharedMesh;
                    Matrix4x4 to = here[k].transform.localToWorldMatrix;
                    Vector3[] at = m.vertices;
                    for (int i = 0; i < at.Length; i++) at[i] = to.MultiplyPoint3x4(at[i]);
                    int[] t = m.GetTriangles(0);
                    for (int i = 0; i < t.Length; i += 3)
                    {
                        Vector3 a = at[t[i]], b = at[t[i + 1]], c = at[t[i + 2]];
                        if (Vector3.Cross(b - a, c - a).sqrMagnitude < 0.003f || !place.Reached((a + b + c) / 3f)) continue;
                        walls.Add(a.x); walls.Add(a.y); walls.Add(a.z); walls.Add(b.x); walls.Add(b.y); walls.Add(b.z); walls.Add(c.x); walls.Add(c.y); walls.Add(c.z);
                    }
                    world[k] = at;
                }
                var tree = new LightTree(walls.ToArray(), walls.Count / 9);
                int corners = 0, cut = 0;
                for (int k = 0; k < here.Count; k++)
                {
                    Mesh m = here[k].sharedMesh;
                    int before = world[k].Length;
                    Vector3[] at = CutForLamps(m, world[k], place);
                    cut += at.Length - before;
                    corners += at.Length;
                    Matrix4x4 turn = here[k].transform.localToWorldMatrix;
                    Vector3[] n = m.normals;
                    Color[] c = m.colors;
                    bool painted = c.Length == at.Length;
                    if (!painted) c = new Color[at.Length];
                    var lamp = new Color32[at.Length];
                    if (n.Length != at.Length) continue;
                    var lamps = place.lamps;
                    Color gloom = place.gloom;
                    Parallel.For(0, (at.Length + 511) / 512, block =>
                    {
                        var stack = new int[64];
                        for (int i = block * 512; i < Mathf.Min(at.Length, block * 512 + 512); i++)
                        {
                            Color own = painted ? c[i] : Color.white;
                            float w = painted ? own.a : 0f, dim = place.Dim(at[i]);
                            float ar = 1f + (own.r - 1f) * w, ag = 1f + (own.g - 1f) * w, ab = 1f + (own.b - 1f) * w;
                            c[i] = new Color(ar * (1f + (gloom.r - 1f) * dim), ag * (1f + (gloom.g - 1f) * dim), ab * (1f + (gloom.b - 1f) * dim), 1f);
                            Vector3 p = at[i], q = turn.MultiplyVector(n[i]).normalized;
                            float r = 0f, g = 0f, b = 0f, fire = 0f;
                            foreach (int j in place.Near(p))
                            {
                                HubLamp l = lamps[j];
                                float k2 = HubLight.Falling(l, p, q);
                                if (k2 <= 0.004f) continue;
                                Vector3 d = l.pos - p;
                                float far = d.magnitude;
                                if (far > 0.8f && tree.Blocked(p.x + q.x * 0.04f, p.y + q.y * 0.04f, p.z + q.z * 0.04f, d.x / far, d.y / far, d.z / far, far - 0.75f, stack)) continue;
                                r += l.r * k2; g += l.g * k2; b += l.b * k2;
                                if (l.fire) fire += (l.r + l.g + l.b) * k2;
                            }
                            float all = r + g + b;
                            lamp[i] = new Color32(Root(r * ar), Root(g * ag), Root(b * ab), all <= 0f ? (byte)0 : (byte)Mathf.RoundToInt(Mathf.Clamp01(fire / all) * 127f));
                        }
                    });
                    m.SetColors(new List<Color>(c));
                    _lampLaid[m] = lamp;
                }
                Debug.Log("[WizardsVRC] Lamplight in " + place.root.name + ": " + place.lamps.Count + " lamps over " + here.Count + " meshes (" + (corners / 1000) + "k corners, " + (cut / 1000) +
                          "k of them new; " + tree.Count / 1000 + "k triangles in the way).");
            }
        }

        private static byte Root(float x) { return (byte)Mathf.RoundToInt(Mathf.Sqrt(Mathf.Clamp01(x / LampFull)) * 255f); }

        /// <summary>
        /// Cuts whatever's long and near a lamp in halves until no edge is longer than LampStep. An edge is cut or not by
        /// where it is alone, so two faces that share one always agree, whichever mesh they're in. Returns the corners' places in the world.
        /// </summary>
        private static Vector3[] CutForLamps(Mesh m, Vector3[] world, LampPlace place)
        {
            int[] first = m.GetTriangles(0);
            bool any = false;
            for (int i = 0; i < first.Length && !any; i += 3)
                any = LongEdge(world[first[i]], world[first[i + 1]], place) || LongEdge(world[first[i + 1]], world[first[i + 2]], place) || LongEdge(world[first[i + 2]], world[first[i]], place);
            if (!any) return world;
            var at = new List<Vector3>(world);
            var own = new List<Vector3>(m.vertices);
            var n = new List<Vector3>(m.normals);
            var uv = new List<Vector2>(m.uv);
            var c = new List<Color>(m.colors);
            var t = new List<int>(first);
            for (int pass = 0; pass < 6; pass++)
            {
                var middles = new Dictionary<long, int>();
                var next = new List<int>(t.Count * 2);
                bool cut = false;
                System.Func<int, int, int> middle = (a, b) =>
                {
                    if (!LongEdge(at[a], at[b], place)) return -1;
                    long key = a < b ? ((long)a << 32) | (uint)b : ((long)b << 32) | (uint)a;
                    int k;
                    if (middles.TryGetValue(key, out k)) return k;
                    middles[key] = k = at.Count;
                    at.Add((at[a] + at[b]) * 0.5f);
                    own.Add((own[a] + own[b]) * 0.5f);
                    if (n.Count == k) n.Add((n[a] + n[b]).normalized);
                    if (uv.Count == k) uv.Add((uv[a] + uv[b]) * 0.5f);
                    if (c.Count == k) c.Add((c[a] + c[b]) * 0.5f);
                    return k;
                };
                for (int i = 0; i < t.Count; i += 3)
                {
                    int a = t[i], b = t[i + 1], d = t[i + 2], ab = middle(a, b), bd = middle(b, d), da = middle(d, a);
                    int cuts = (ab >= 0 ? 1 : 0) + (bd >= 0 ? 1 : 0) + (da >= 0 ? 1 : 0);
                    if (cuts == 0) { next.Add(a); next.Add(b); next.Add(d); continue; }
                    cut = true;
                    if (cuts == 3)
                    {
                        next.AddRange(new[] { a, ab, da, ab, b, bd, da, bd, d, ab, bd, da });
                        continue;
                    }
                    // Turned so that the first edge is cut (and, with two, the second as well).
                    while (ab < 0 || (cuts == 2 && bd < 0)) { int s = a; a = b; b = d; d = s; s = ab; ab = bd; bd = da; da = s; }
                    if (cuts == 1) next.AddRange(new[] { a, ab, d, ab, b, d });
                    else if ((at[a] - at[bd]).sqrMagnitude < (at[ab] - at[d]).sqrMagnitude) next.AddRange(new[] { ab, b, bd, a, ab, bd, a, bd, d });
                    else next.AddRange(new[] { ab, b, bd, a, ab, d, ab, bd, d });
                }
                t = next;
                if (!cut) break;
            }
            if (at.Count > 65000) m.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            m.SetVertices(own);
            if (n.Count == at.Count) m.SetNormals(n);
            if (uv.Count == at.Count) m.SetUVs(0, uv);
            if (c.Count == at.Count) m.SetColors(c);
            m.SetTriangles(t, 0);
            return at.ToArray();
        }

        private static bool LongEdge(Vector3 a, Vector3 b, LampPlace place)
        {
            return (a - b).sqrMagnitude > LampStep * LampStep && place.Reached((a + b) * 0.5f);
        }
    }
}
