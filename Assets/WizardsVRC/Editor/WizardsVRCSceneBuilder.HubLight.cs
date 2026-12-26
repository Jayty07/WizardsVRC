using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The light in a hub, worked out once when the hub is built and painted into its corners (vertex colours), the way a
    /// PlayStation level's was: the sun where nothing stands in its way, the sky as far as a place is open to it, and every
    /// lamp within reach that can be seen from there. In play it costs nothing: no lights, no shadows, no lightmaps.
    /// The prototype this follows (and the pictures it was tuned on) is Tools/blender's hub view: change both or neither.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>What light falls through: every sizeable triangle of the hub in a tree of boxes, to ask "can this point see that one?".</summary>
        private sealed class LightTree
        {
            private struct Node { public float lx, ly, lz, hx, hy, hz; public int a, n; }      // n > 0: n triangles from a on; otherwise its children are a and a + 1
            private struct Tri { public float x, y, z, ax, ay, az, bx, by, bz; }                // a corner, and the two edges from it

            private Tri[] _tris;
            private Node[] _nodes;
            private int _used;
            public int Count { get { return _tris.Length; } }

            /// <summary>corners: nine numbers a triangle (x, y, z of each corner).</summary>
            public LightTree(float[] corners, int count)
            {
                var order = new int[count];
                var mid = new float[count * 3];
                for (int i = 0; i < count; i++)
                {
                    order[i] = i;
                    int c = i * 9;
                    for (int k = 0; k < 3; k++) mid[i * 3 + k] = (corners[c + k] + corners[c + 3 + k] + corners[c + 6 + k]) / 3f;
                }
                _nodes = new Node[Mathf.Max(2, count * 2 + 2)];
                _used = 1;
                if (count > 0) Grow(corners, mid, order, 0, 0, count, 0);
                _tris = new Tri[count];
                for (int i = 0; i < count; i++)
                {
                    int c = order[i] * 9;
                    _tris[i] = new Tri
                    {
                        x = corners[c], y = corners[c + 1], z = corners[c + 2],
                        ax = corners[c + 3] - corners[c], ay = corners[c + 4] - corners[c + 1], az = corners[c + 5] - corners[c + 2],
                        bx = corners[c + 6] - corners[c], by = corners[c + 7] - corners[c + 1], bz = corners[c + 8] - corners[c + 2],
                    };
                }
            }

            private void Grow(float[] t, float[] mid, int[] order, int node, int a, int n, int depth)
            {
                float lx = 1e9f, ly = 1e9f, lz = 1e9f, hx = -1e9f, hy = -1e9f, hz = -1e9f;
                float cx = 1e9f, cy = 1e9f, cz = 1e9f, dx = -1e9f, dy = -1e9f, dz = -1e9f;
                for (int i = a; i < a + n; i++)
                {
                    int c = order[i] * 9, m = order[i] * 3;
                    for (int k = 0; k < 9; k += 3)
                    {
                        float x = t[c + k], y = t[c + k + 1], z = t[c + k + 2];
                        if (x < lx) lx = x; if (x > hx) hx = x;
                        if (y < ly) ly = y; if (y > hy) hy = y;
                        if (z < lz) lz = z; if (z > hz) hz = z;
                    }
                    float p = mid[m], q = mid[m + 1], r = mid[m + 2];
                    if (p < cx) cx = p; if (p > dx) dx = p;
                    if (q < cy) cy = q; if (q > dy) dy = q;
                    if (r < cz) cz = r; if (r > dz) dz = r;
                }
                var box = new Node { lx = lx, ly = ly, lz = lz, hx = hx, hy = hy, hz = hz, a = a, n = n };
                float wx = dx - cx, wy = dy - cy, wz = dz - cz, wide = Mathf.Max(wx, Mathf.Max(wy, wz));
                if (n <= 4 || wide < 1e-5f)
                {
                    _nodes[node] = box;
                    return;
                }
                int axis = wide == wx ? 0 : wide == wy ? 1 : 2, half = n / 2;
                Halve(order, mid, a, a + n - 1, a + half, axis);
                int kid = System.Threading.Interlocked.Add(ref _used, 2) - 2;
                box.a = kid;
                box.n = 0;
                _nodes[node] = box;
                if (depth < 5 && n > 20000)
                    Parallel.Invoke(() => Grow(t, mid, order, kid, a, half, depth + 1), () => Grow(t, mid, order, kid + 1, a + half, n - half, depth + 1));
                else
                {
                    Grow(t, mid, order, kid, a, half, depth + 1);
                    Grow(t, mid, order, kid + 1, a + half, n - half, depth + 1);
                }
            }

            /// <summary>Puts the k-th triangle (by its middle along an axis) in its place, the smaller before it, the larger after.</summary>
            private static void Halve(int[] order, float[] mid, int l, int r, int k, int axis)
            {
                while (l < r)
                {
                    float p = mid[order[(l + r) >> 1] * 3 + axis];
                    int i = l, j = r;
                    while (i <= j)
                    {
                        while (mid[order[i] * 3 + axis] < p) i++;
                        while (mid[order[j] * 3 + axis] > p) j--;
                        if (i <= j)
                        {
                            int t = order[i]; order[i] = order[j]; order[j] = t;
                            i++; j--;
                        }
                    }
                    if (k <= j) r = j;
                    else if (k >= i) l = i;
                    else break;
                }
            }

            /// <summary>How far under a point the first thing is (up to 'far' metres), or -1 for nothing.</summary>
            public float Below(float ox, float oy, float oz, float far, int[] stack)
            {
                float best = -1f;
                if (_tris.Length == 0) return best;
                int sp = 0;
                stack[sp++] = 0;
                while (sp > 0)
                {
                    Node n = _nodes[stack[--sp]];
                    if (ox < n.lx || ox > n.hx || oz < n.lz || oz > n.hz || oy < n.ly || oy - far > n.hy) continue;
                    if (n.n == 0) { stack[sp++] = n.a; stack[sp++] = n.a + 1; continue; }
                    for (int i = n.a; i < n.a + n.n; i++)
                    {
                        Tri t = _tris[i];
                        float det = t.ax * t.bz - t.az * t.bx;
                        if (det > -1e-12f && det < 1e-12f) continue;
                        float sx = ox - t.x, sz = oz - t.z, u = (sx * t.bz - sz * t.bx) / det, v = (t.ax * sz - t.az * sx) / det;
                        if (u < -1e-5f || v < -1e-5f || u + v > 1.00001f) continue;
                        float d = oy - (t.y + u * t.ay + v * t.by);
                        if (d >= 0f && d <= far && (best < 0f || d < best)) best = d;
                    }
                }
                return best;
            }

            /// <summary>Whether anything stands between a point and what lies 'far' metres along a direction. stack: 64 numbers of this thread's own.</summary>
            public bool Blocked(float ox, float oy, float oz, float dx, float dy, float dz, float far, int[] stack)
            {
                if (_tris.Length == 0) return false;
                float ix = 1f / (dx > -1e-9f && dx < 1e-9f ? 1e-9f : dx), iy = 1f / (dy > -1e-9f && dy < 1e-9f ? 1e-9f : dy), iz = 1f / (dz > -1e-9f && dz < 1e-9f ? 1e-9f : dz);
                int sp = 0;
                stack[sp++] = 0;
                var nodes = _nodes;
                var tris = _tris;
                while (sp > 0)
                {
                    int at = stack[--sp];
                    float a = 0f, b = far, p, q;
                    p = (nodes[at].lx - ox) * ix; q = (nodes[at].hx - ox) * ix;
                    if (p > q) { float s = p; p = q; q = s; }
                    if (p > a) a = p; if (q < b) b = q;
                    if (a > b) continue;
                    p = (nodes[at].ly - oy) * iy; q = (nodes[at].hy - oy) * iy;
                    if (p > q) { float s = p; p = q; q = s; }
                    if (p > a) a = p; if (q < b) b = q;
                    if (a > b) continue;
                    p = (nodes[at].lz - oz) * iz; q = (nodes[at].hz - oz) * iz;
                    if (p > q) { float s = p; p = q; q = s; }
                    if (p > a) a = p; if (q < b) b = q;
                    if (a > b) continue;
                    int n = nodes[at].n, first = nodes[at].a;
                    if (n == 0)
                    {
                        stack[sp++] = first;
                        stack[sp++] = first + 1;
                        continue;
                    }
                    for (int i = first; i < first + n; i++)
                    {
                        float bx = tris[i].bx, by = tris[i].by, bz = tris[i].bz, ax = tris[i].ax, ay = tris[i].ay, az = tris[i].az;
                        float px = dy * bz - dz * by, py = dz * bx - dx * bz, pz = dx * by - dy * bx;
                        float det = ax * px + ay * py + az * pz;
                        if (det > -1e-12f && det < 1e-12f) continue;
                        float f = 1f / det, sx = ox - tris[i].x, sy = oy - tris[i].y, sz = oz - tris[i].z;
                        float u = f * (sx * px + sy * py + sz * pz);
                        if (u < 0f || u > 1f) continue;
                        float qx = sy * az - sz * ay, qy = sz * ax - sx * az, qz = sx * ay - sy * ax;
                        float v = f * (dx * qx + dy * qy + dz * qz);
                        if (v < 0f || u + v > 1f) continue;
                        float h = f * (bx * qx + by * qy + bz * qz);
                        if (h > 1e-4f && h < far) return true;
                    }
                }
                return false;
            }
        }

        /// <summary>One of a hub's lamps: where it hangs, its light (linear colour times strength), how far it reaches, and whether it's a fire (which flickers).</summary>
        private struct HubLamp
        {
            public Vector3 pos;
            public float r, g, b, reach;
            public bool fire;
        }

        /// <summary>What one spot of a hub can see: the sun (or not), how much of the sky (0-1), and which lamps.</summary>
        private struct Seen
        {
            public bool sun;
            public float open;
            public int lampsFrom, lamps;        // into the spot list's own run of lamp numbers
        }

        /// <summary>The hub's sun, sky and lamps, and how they add up at a corner.</summary>
        private sealed class HubLight
        {
            private const int SkyRays = 20;
            private const float SkyReach = 9f, Enclosed = 0.56f, LampStrength = 1.3f;
            // Everything in linear light: the sun, the sky's three tones, the violet bounce of a shaded side (as in PSX.shader), and
            // a second light with no shadows of its own (an evening sky's far side). These are the castle's; a hub's paper can say others.
            private readonly Vector3 Sky = Lin(0.62f, 0.60f, 0.90f), Horizon = Lin(0.65f, 0.52f, 0.55f), Ground = Lin(0.35f, 0.28f, 0.30f);
            private readonly Vector3 SunLight = Lin(1f, 0.9f, 0.78f) * 1.1f, Bounce = Lin(0.32f, 0.24f, 0.62f) * 0.35f, Warm = new Vector3(1.08f, 0.98f, 0.90f), Fill = Vector3.zero;

            public readonly Vector3 toSun = -(Quaternion.Euler(50f, -30f, 0f) * Vector3.forward), toFill = Vector3.up;

            public HubLight(Dictionary<string, string> said = null)
            {
                if (said == null) return;
                string v;
                if (said.TryGetValue("sun", out v)) toSun = Bearing(v);
                if (said.TryGetValue("fill", out v)) toFill = Bearing(v);
                Say(said, "sky", ref Sky); Say(said, "horizon", ref Horizon); Say(said, "ground", ref Ground);
                Say(said, "sunlight", ref SunLight); Say(said, "bounce", ref Bounce); Say(said, "filllight", ref Fill);
                if (said.TryGetValue("warm", out v)) Warm = HubTrio(v);
            }

            private static void Say(Dictionary<string, string> said, string key, ref Vector3 to)
            {
                string v;
                float k;
                if (!said.TryGetValue(key, out v)) return;
                Color c = HubHue(v, out k);
                to = Lin(c.r, c.g, c.b) * (k > 0f ? k : 1f);
            }

            /// <summary>"bearing,height" in degrees, as the way to it.</summary>
            public static Vector3 Bearing(string s)
            {
                var q = s.Split(',');
                float b = HubNum(q[0]) * Mathf.Deg2Rad, e = (q.Length > 1 ? HubNum(q[1]) : 0f) * Mathf.Deg2Rad;
                return new Vector3(Mathf.Sin(b) * Mathf.Cos(e), Mathf.Sin(e), Mathf.Cos(b) * Mathf.Cos(e));
            }

            public LightTree tree;
            public HubLamp[] lamps;
            private Dictionary<long, int[]> _near;
            private const float NearCell = 12f;

            private static Vector3 Lin(float r, float g, float b) { var c = new Color(r, g, b).linear; return new Vector3(c.r, c.g, c.b); }

            /// <summary>Sorts the lamps by where their light falls, so a corner only asks the few that could reach it.</summary>
            public void Ready()
            {
                var lists = new Dictionary<long, List<int>>();
                for (int i = 0; i < lamps.Length; i++)
                {
                    Vector3 p = lamps[i].pos;
                    float r = lamps[i].reach;
                    for (int x = Mathf.FloorToInt((p.x - r) / NearCell); x <= Mathf.FloorToInt((p.x + r) / NearCell); x++)
                        for (int y = Mathf.FloorToInt((p.y - r) / NearCell); y <= Mathf.FloorToInt((p.y + r) / NearCell); y++)
                            for (int z = Mathf.FloorToInt((p.z - r) / NearCell); z <= Mathf.FloorToInt((p.z + r) / NearCell); z++)
                            {
                                List<int> l;
                                if (!lists.TryGetValue(Cell(x, y, z), out l)) lists[Cell(x, y, z)] = l = new List<int>();
                                l.Add(i);
                            }
                }
                _near = new Dictionary<long, int[]>();
                foreach (var kv in lists) _near[kv.Key] = kv.Value.ToArray();
            }

            private static long Cell(int x, int y, int z) { return ((x + 4096L) << 40) | ((y + 4096L) << 20) | (z + 4096L); }

            private static readonly int[] NoLamps = new int[0];
            private int[] Near(Vector3 p)
            {
                int[] l;
                return _near.TryGetValue(Cell(Mathf.FloorToInt(p.x / NearCell), Mathf.FloorToInt(p.y / NearCell), Mathf.FloorToInt(p.z / NearCell)), out l) ? l : NoLamps;
            }

            /// <summary>Looks round from a spot (p, facing n): lampsSeen collects the numbers of the lamps it can see.</summary>
            public Seen Look(Vector3 p, Vector3 n, List<int> lampsSeen, int[] stack)
            {
                var s = new Seen { lampsFrom = lampsSeen.Count };
                float ox = p.x + n.x * 0.035f, oy = p.y + n.y * 0.035f, oz = p.z + n.z * 0.035f;
                s.sun = n.x * toSun.x + n.y * toSun.y + n.z * toSun.z > -0.1f && !tree.Blocked(ox, oy, oz, toSun.x, toSun.y, toSun.z, 260f, stack);
                // Rays all over the half of the world it faces, thicker towards the middle.
                Vector3 t = Mathf.Abs(n.y) < 0.9f ? new Vector3(n.z, 0f, -n.x) : new Vector3(0f, -n.z, n.y);
                t = t.normalized;
                Vector3 b = Vector3.Cross(n, t);
                int open = 0;
                for (int i = 0; i < SkyRays; i++)
                {
                    float u = (i + 0.5f) / SkyRays, a = i * 2.39996323f, r = Mathf.Sqrt(u), up = Mathf.Sqrt(1f - u * 0.98f);
                    float ca = Mathf.Cos(a) * r, sa = Mathf.Sin(a) * r;
                    if (!tree.Blocked(ox, oy, oz, t.x * ca + b.x * sa + n.x * up, t.y * ca + b.y * sa + n.y * up, t.z * ca + b.z * sa + n.z * up, SkyReach, stack)) open++;
                }
                s.open = Mathf.Pow(open / (float)SkyRays, 0.75f);
                foreach (int i in Near(p))
                {
                    Vector3 d = lamps[i].pos - p;
                    float far = d.magnitude;
                    if (far >= lamps[i].reach || far < 1e-3f) continue;
                    d /= far;
                    if (n.x * d.x + n.y * d.y + n.z * d.z < -0.6f) continue;
                    if (far > 0.5f && tree.Blocked(ox, oy, oz, d.x, d.y, d.z, far - 0.45f, stack)) continue;
                    lampsSeen.Add(i);
                    s.lamps++;
                }
                return s;
            }

            /// <summary>The light on a corner at p facing n, given what the spot it belongs to can see. fire: how much of it is firelight (0-1).</summary>
            public Vector3 At(Vector3 p, Vector3 n, Seen s, List<int> lampsSeen, out float fire)
            {
                float ndl = n.x * toSun.x + n.y * toSun.y + n.z * toSun.z, open = s.open, shut = (1f - open) * Enclosed;
                Vector3 amb = n.y > 0f ? Vector3.LerpUnclamped(Horizon, Sky, n.y) : Vector3.LerpUnclamped(Horizon, Ground, -n.y);
                float back = Mathf.Clamp01(0.5f - ndl * 0.5f) * (shut + open), sun = s.sun && ndl > 0f ? ndl : 0f, far = Mathf.Max(0f, n.x * toFill.x + n.y * toFill.y + n.z * toFill.z) * open;
                float x = (amb.x * 0.35f + Horizon.x * 0.65f) * Warm.x * shut + amb.x * open + Bounce.x * back + SunLight.x * sun + Fill.x * far;
                float y = (amb.y * 0.35f + Horizon.y * 0.65f) * Warm.y * shut + amb.y * open + Bounce.y * back + SunLight.y * sun + Fill.y * far;
                float z = (amb.z * 0.35f + Horizon.z * 0.65f) * Warm.z * shut + amb.z * open + Bounce.z * back + SunLight.z * sun + Fill.z * far;
                float flames = 0f;
                for (int i = s.lampsFrom; i < s.lampsFrom + s.lamps; i++)
                {
                    HubLamp l = lamps[lampsSeen[i]];
                    float k = Falling(l, p, n) * LampStrength;
                    if (k <= 0f) continue;
                    x += l.r * k; y += l.g * k; z += l.b * k;
                    if (l.fire) flames += (l.r + l.g + l.b) * k;
                }
                fire = flames <= 0f ? 0f : flames / Mathf.Max(1e-4f, x + y + z);
                return new Vector3(x, y, z);
            }

            /// <summary>How much of a lamp's light falls on a corner (nothing about what's in the way).</summary>
            public static float Falling(HubLamp l, Vector3 p, Vector3 n)
            {
                float dx = l.pos.x - p.x, dy = l.pos.y - p.y, dz = l.pos.z - p.z, d2 = dx * dx + dy * dy + dz * dz, r2 = l.reach * l.reach;
                if (d2 >= r2 || d2 < 1e-6f) return 0f;
                float c = (n.x * dx + n.y * dy + n.z * dz) / Mathf.Sqrt(d2);
                c = (c + 0.25f) / 1.25f;
                if (c <= 0f) return 0f;
                float f = 1f - d2 / r2;
                return f * f * c;
            }
        }
    }
}
