using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// What you bump into in the hubs. A layout can say how a piece is solid (its own shape, or a box so fat); anything it says
    /// nothing about gets a body worked out from its shape: boxes round whatever of it stands between ankle and head height, so
    /// you walk round a tree's trunk and under its leaves, between a pavilion's posts, and not through a chair. Small and flat things,
    /// things overhead, and soft ones (flowers, grass, curtains) you go through.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>What you bump into, a mesh a group: pieces in their own shape, boxes round the plainer ones, and the unseen ramps and kerbs.</summary>
        private static List<Mesh> HubSolids(HubPaper paper)
        {
            var at = new Dictionary<string, List<Vector3>>();
            var tris = new Dictionary<string, List<int>>();
            var weld = new Dictionary<string, Dictionary<Vector3Int, int>>();
            System.Action<string, Vector3, Vector3, Vector3> add = (group, a, b, c) =>
            {
                List<Vector3> v;
                if (!at.TryGetValue(group, out v))
                {
                    at[group] = v = new List<Vector3>();
                    tris[group] = new List<int>();
                    weld[group] = new Dictionary<Vector3Int, int>();
                }
                var w = weld[group];
                int[] k = new int[3];
                for (int i = 0; i < 3; i++)
                {
                    Vector3 p = i == 0 ? a : i == 1 ? b : c;
                    var key = new Vector3Int(Mathf.RoundToInt(p.x * 400f), Mathf.RoundToInt(p.y * 400f), Mathf.RoundToInt(p.z * 400f));
                    if (!w.TryGetValue(key, out k[i])) { w[key] = k[i] = v.Count; v.Add(p); }
                }
                if (k[0] == k[1] || k[1] == k[2] || k[0] == k[2]) return;
                tris[group].AddRange(k);
            };
            System.Action<string, Vector3, Quaternion, Vector3> box = (group, p, r, size) =>
            {
                var c = new Vector3[8];
                for (int i = 0; i < 8; i++) c[i] = p + r * new Vector3(((i & 1) == 0 ? -0.5f : 0.5f) * size.x, ((i & 2) == 0 ? -0.5f : 0.5f) * size.y, ((i & 4) == 0 ? -0.5f : 0.5f) * size.z);
                for (int i = 0; i < HubBoxFaces.Length; i += 4)
                {
                    add(group, c[HubBoxFaces[i]], c[HubBoxFaces[i + 1]], c[HubBoxFaces[i + 2]]);
                    add(group, c[HubBoxFaces[i]], c[HubBoxFaces[i + 2]], c[HubBoxFaces[i + 3]]);
                }
            };
            var ground = new HubGround(paper);
            foreach (var q in paper.pieces)
            {
                if (q.form == null) continue;
                HubForm form = q.whole ?? q.form;
                Quaternion r = Quaternion.Euler(q.turn);
                string group = q.size > 60f ? q.group + "." + q.model.Substring(q.model.IndexOf('/') + 1) : q.group;
                if (q.Solid)
                {
                    bool flip = q.scale.x * q.scale.y * q.scale.z < 0f;
                    var p = new Vector3[form.corners.Length];
                    for (int i = 0; i < p.Length; i++) p[i] = q.pos + r * Vector3.Scale(form.corners[i], q.scale);
                    for (int s = 0; s < form.triangles.Length; s++)
                    {
                        if (form.wears[s] == "@Water") continue;
                        int[] t = form.triangles[s];
                        for (int i = 0; i + 2 < t.Length; i += 3) add(group, p[t[i]], p[t[i + (flip ? 2 : 1)]], p[t[i + (flip ? 1 : 2)]]);
                    }
                }
                else if (q.Box > 0f)
                {
                    // Its paper says it's solid; its shape says best where. A box of so much of the whole of it is only for what that finds nothing of.
                    Bounds b = q.form.bounds;
                    float wide = Mathf.Max(Mathf.Abs(b.size.x * q.scale.x), Mathf.Abs(b.size.z * q.scale.z));
                    List<Bounds> body = q.Loose || wide >= 15f || Mathf.Abs(q.turn.x) >= 30f || Mathf.Abs(Mathf.DeltaAngle(q.turn.z, 0f)) >= 30f ? null : BodyOf(form, q, p => ground.Under(p, 0.4f));
                    if (body != null && body.Count > 0) foreach (var c in body) box(group, q.pos + r * Vector3.Scale(c.center, q.scale), r, Vector3.Scale(c.size, q.scale));
                    else box(group, q.pos + r * Vector3.Scale(b.center, q.scale), r, Vector3.Scale(new Vector3(b.size.x * q.Box, b.size.y, b.size.z * q.Box), q.scale));
                }
                // And what nobody said anything about: whatever of it there is between your ankles and the top of your head.
                else if (!q.Loose && Bumps(q) && !Groundwork(paper, q)) foreach (var b in BodyOf(form, q, p => ground.Under(p, 0.4f))) box(group, q.pos + r * Vector3.Scale(b.center, q.scale), r, Vector3.Scale(b.size, q.scale));
            }
            foreach (var b in paper.blocks) box(b.group, b.pos, Quaternion.Euler(b.turn), b.size);
            var made = new List<Mesh>();
            foreach (var kv in at)
            {
                var m = new Mesh { name = kv.Key + "|Solid", indexFormat = kv.Value.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
                m.SetVertices(kv.Value);
                m.SetTriangles(tris[kv.Key], 0);
                m.RecalculateBounds();
                made.Add(m);
            }
            return made;
        }

        // A box's six sides, facing out (corner i: +x if bit 0, +y if bit 1, +z if bit 2).
        private static readonly int[] HubBoxFaces = { 0, 2, 3, 1, 5, 7, 6, 4, 4, 6, 2, 0, 1, 3, 7, 5, 2, 6, 7, 3, 4, 0, 1, 5 };

        /// <summary>You walk through these: what grows low, hangs loose, lies flat or is only light or water.</summary>
        private static readonly string[] SoftThings =
        {
            "Meadow", "Tuft", "Flowers", "Fern", "Lilies", "LilyPads", "Reed", "Moss", "Sage", "Scrub", "Shrooms", "GlowCaps", "FairyRing", "Rug", "Mat", "Litter", "Swag", "Festoon", "LanternString", "PaperLights", "Laundry", "WashLine",
            "Water", "Pool", "Falls", "Lake", "River", "Spill", "Veil", "Beam", "Bough", "Bulbs", "Cable", "Dangle", "Curtain", "Drape", "Banner", "Backdrop", "Desert", "Massif", "Butte", "RuneRing", "Petal", "Vine", "Ivy", "Candles", "ZipLine",
            "RopeBridge", "RailRun", "Runner", "Track", "Floor", "Stair", "SnowDrift", "Chain", "Belts", "GoldFall", "Leaves", "Clover", "Garland", "Bunting", "Puddle", "Window", "Shaft",
            "Mouth", "RopeRail",          // (what frames a tunnel, and the ropes along an edge: their layouts have blocks for them)
        };

        /// <summary>But not these, whatever else they're called.</summary>
        private static readonly string[] HardThings =
        {
            "Table", "Chair", "Seat", "Bench", "Stool", "Lamp", "Post", "Cabinet", "Shelf", "Case", "Statue", "Crate", "Barrel", "Cart", "Tree", "Pot", "Urn", "Desk", "Bed", "Sofa", "Couch", "Stand", "Stall", "Throne", "Pouf",
        };

        /// <summary>A street's own ground, banks, water and bridges (its name, a letter, a number): its layout says itself where those are solid.</summary>
        private static bool Groundwork(HubPaper paper, HubPiece q)
        {
            int n = paper.name.Length + 1;
            if (q.model.Length <= n || q.model[n - 1] != '/' || !q.model.StartsWith(paper.name, System.StringComparison.Ordinal) || !char.IsUpper(q.model[n])) return false;
            for (int i = n + 1; i < q.model.Length; i++) if (!char.IsDigit(q.model[i])) return false;
            return true;
        }

        private static bool Bumps(HubPiece q)
        {
            string n = q.model.Substring(q.model.IndexOf('/') + 1);
            bool hard = false;
            foreach (string w in HardThings) hard |= n.IndexOf(w, System.StringComparison.Ordinal) >= 0;
            if (!hard) foreach (string w in SoftThings) if (n.IndexOf(w, System.StringComparison.Ordinal) >= 0) return false;
            Vector3 size = Vector3.Scale(q.form.bounds.size, q.scale);
            float wide = Mathf.Max(Mathf.Abs(size.x), Mathf.Abs(size.z)), thin = Mathf.Min(Mathf.Abs(size.x), Mathf.Abs(size.z));
            return wide > 0.24f && wide < 15f && thin > 0.07f && Mathf.Abs(size.y) > 0.24f && Mathf.Abs(q.turn.x) < 30f && Mathf.Abs(Mathf.DeltaAngle(q.turn.z, 0f)) < 30f;
        }

        /// <summary>How high the floor is under a place: every face that looks up of what's solid by its own shape, and of the unseen blocks.</summary>
        private sealed class HubGround
        {
            private const float Cell = 2f;
            private readonly Dictionary<long, List<int>> _in = new Dictionary<long, List<int>>();
            private readonly List<Vector3> _at = new List<Vector3>();

            public HubGround(HubPaper paper)
            {
                foreach (var q in paper.pieces)
                {
                    HubForm form = q.whole ?? q.form;
                    if (form == null || !q.Solid) continue;
                    Quaternion r = Quaternion.Euler(q.turn);
                    bool flip = q.scale.x * q.scale.y * q.scale.z < 0f;
                    var p = new Vector3[form.corners.Length];
                    for (int i = 0; i < p.Length; i++) p[i] = q.pos + r * Vector3.Scale(form.corners[i], q.scale);
                    for (int s = 0; s < form.triangles.Length; s++)
                    {
                        if (form.wears[s] == "@Water") continue;
                        int[] t = form.triangles[s];
                        for (int i = 0; i + 2 < t.Length; i += 3) Add(p[t[i]], p[t[i + (flip ? 2 : 1)]], p[t[i + (flip ? 1 : 2)]]);
                    }
                }
                foreach (var b in paper.blocks)
                {
                    Quaternion r = Quaternion.Euler(b.turn);
                    Vector3 x = r * new Vector3(b.size.x * 0.5f, 0f, 0f), y = r * new Vector3(0f, b.size.y * 0.5f, 0f), z = r * new Vector3(0f, 0f, b.size.z * 0.5f), c = b.pos + (y.y < 0f ? -y : y);
                    Add(c - x - z, c - x + z, c + x + z);
                    Add(c - x - z, c + x + z, c + x - z);
                }
            }

            private void Add(Vector3 a, Vector3 b, Vector3 c)
            {
                Vector3 n = Vector3.Cross(b - a, c - a);
                if (n.y <= 0.6f * n.magnitude) return;
                int k = _at.Count;
                _at.Add(a); _at.Add(b); _at.Add(c);
                int x0 = Mathf.FloorToInt(Mathf.Min(a.x, Mathf.Min(b.x, c.x)) / Cell), x1 = Mathf.FloorToInt(Mathf.Max(a.x, Mathf.Max(b.x, c.x)) / Cell);
                int z0 = Mathf.FloorToInt(Mathf.Min(a.z, Mathf.Min(b.z, c.z)) / Cell), z1 = Mathf.FloorToInt(Mathf.Max(a.z, Mathf.Max(b.z, c.z)) / Cell);
                for (int x = x0; x <= x1; x++)
                    for (int z = z0; z <= z1; z++)
                    {
                        long key = ((long)x << 32) ^ (uint)z;
                        List<int> l;
                        if (!_in.TryGetValue(key, out l)) _in[key] = l = new List<int>();
                        l.Add(k);
                    }
            }

            /// <summary>The highest floor no more than 'over' above 'p' (minus a thousand kilometres if there's none).</summary>
            public float Under(Vector3 p, float over)
            {
                float best = -1e6f;
                List<int> l;
                if (!_in.TryGetValue(((long)Mathf.FloorToInt(p.x / Cell) << 32) ^ (uint)Mathf.FloorToInt(p.z / Cell), out l)) return best;
                foreach (int k in l)
                {
                    Vector3 a = _at[k], b = _at[k + 1], c = _at[k + 2];
                    float d = (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z);
                    if (Mathf.Abs(d) < 1e-9f) continue;
                    float u = ((b.z - c.z) * (p.x - c.x) + (c.x - b.x) * (p.z - c.z)) / d, v = ((c.z - a.z) * (p.x - c.x) + (a.x - c.x) * (p.z - c.z)) / d;
                    if (u < -0.001f || v < -0.001f || u + v > 1.001f) continue;
                    float y = u * a.y + v * b.y + (1f - u - v) * c.y;
                    if (y > best && y <= p.y + over) best = y;
                }
                return best;
            }
        }

        /// <summary>A model seen from above, in squares: which of 64 slices of its height (5 cm each, from its foot; all that's higher counts as the last) has anything in it.</summary>
        private sealed class HubPlan
        {
            public float cell, slice;
            public Vector3 from;
            public int nx, nz;
            public ulong[] at;
        }

        private static readonly Dictionary<HubForm, HubPlan> _plans = new Dictionary<HubForm, HubPlan>();

        private static HubPlan PlanOf(HubForm f, float square = 0f)
        {
            HubPlan p;
            if (_plans.TryGetValue(f, out p)) return p;
            Vector3 lo = Vector3.one * 1e9f, hi = -lo;
            foreach (var c in f.corners) { lo = Vector3.Min(lo, c); hi = Vector3.Max(hi, c); }
            Vector3 size = hi - lo;
            if (lo.y < -0.35f && hi.y > 0.8f) lo.y = -0.35f;            // (its roots and foundations are nobody's business)
            p = new HubPlan { from = lo, cell = square > 0f ? square : Mathf.Clamp(Mathf.Max(size.x, size.z) / 20f, 0.09f, 0.6f), slice = 0.05f };
            p.nx = Mathf.Max(1, Mathf.CeilToInt(size.x / p.cell));
            p.nz = Mathf.Max(1, Mathf.CeilToInt(size.z / p.cell));
            p.at = new ulong[p.nx * p.nz];
            float gap = p.cell * 0.55f;
            for (int s = 0; s < f.triangles.Length; s++)
            {
                if (f.wears[s] == "@Water") continue;
                int[] t = f.triangles[s];
                for (int i = 0; i + 2 < t.Length; i += 3)
                {
                    Vector3 a = f.corners[t[i]] - lo, u = f.corners[t[i + 1]] - lo - a, v = f.corners[t[i + 2]] - lo - a;
                    int n = Mathf.Clamp(Mathf.CeilToInt(Mathf.Max(u.magnitude, Mathf.Max(v.magnitude, (u - v).magnitude)) / Mathf.Min(gap, p.slice * 6f + 0.02f)), 1, 60);
                    for (int j = 0; j <= n; j++)
                        for (int k = 0; k <= n - j; k++)
                        {
                            Vector3 q = a + u * (j / (float)n) + v * (k / (float)n);
                            int x = Mathf.Clamp((int)(q.x / p.cell), 0, p.nx - 1), z = Mathf.Clamp((int)(q.z / p.cell), 0, p.nz - 1);
                            p.at[z * p.nx + x] |= 1ul << Mathf.Clamp((int)(q.y / p.slice), 0, 63);
                        }
                }
            }
            _plans[f] = p;
            return p;
        }

        /// <summary>What's low and broad (a dais, a step, a boardwalk) you walk on, not through: boxes over it, a height at a time.</summary>
        private static void Steps(List<Bounds> body, HubPlan p, int[] low, float tall, float foot, float floor, float flat)
        {
            int nx = p.nx + 2, nz = p.nz + 2, some = 0, least = Mathf.CeilToInt((floor + 0.05f - foot) / tall / p.slice);
            for (int i = 0; i < low.Length; i++) { if (low[i] <= least) low[i] = 0; if (low[i] > 0) some++; }
            if (some * p.cell * p.cell * flat < 1.5f) return;
            int made = 0;
            for (int z = 1; z < nz - 1; z++)
                for (int x = 1; x < nx - 1; x++)
                {
                    int h = low[z * nx + x];
                    if (h == 0) continue;
                    int bx = x, bz = z;
                    while (bx < nx - 2 && low[z * nx + bx + 1] == h) bx++;
                    bool more = true;
                    while (more && bz < nz - 2)
                    {
                        for (int k = x; k <= bx; k++) if (low[(bz + 1) * nx + k] != h) { more = false; break; }
                        if (more) bz++;
                    }
                    for (int c = z; c <= bz; c++) for (int k = x; k <= bx; k++) low[c * nx + k] = 0;
                    if ((bx - x + 1) * (bz - z + 1) * p.cell * p.cell * flat < 0.12f || ++made > 40) continue;
                    // (Its top at the middle of its slice: a hand's breadth either way is nothing to a foot.)
                    float top = p.from.y + (h - 0.5f) * p.slice, X0 = p.from.x + (x - 1) * p.cell, X1 = p.from.x + bx * p.cell, Z0 = p.from.z + (z - 1) * p.cell, Z1 = p.from.z + bz * p.cell;
                    body.Add(new Bounds(new Vector3((X0 + X1) * 0.5f, (p.from.y + top) * 0.5f, (Z0 + Z1) * 0.5f), new Vector3(X1 - X0, Mathf.Max(0.05f, top - p.from.y), Z1 - Z0)));
                }
        }

        /// <summary>
        /// The boxes that make up what of a piece you'd walk into, in its own space (none, if it's all overhead or underfoot). floorUnder: how high
        /// the floor is at a place; square: how finely it's looked at (0: by its size).
        /// </summary>
        private static List<Bounds> BodyOf(HubForm form, HubPiece q, System.Func<Vector3, float> floorUnder, float square = 0f)
        {
            var body = new List<Bounds>();
            HubPlan p = PlanOf(form, square);
            float tall = Mathf.Max(0.01f, Mathf.Abs(q.scale.y)), foot = q.pos.y + p.from.y * tall;
            Vector3 mid = q.pos + Quaternion.Euler(q.turn) * Vector3.Scale(new Vector3(p.from.x + p.nx * p.cell * 0.5f, 0f, p.from.z + p.nz * p.cell * 0.5f), q.scale);
            float floor = floorUnder(new Vector3(mid.x, foot, mid.z));
            if (floor < foot - 6f) floor = foot;            // (nothing under it that we know of: it stands on something)
            if (foot > floor + 1.25f) return body;          // up a wall, on a shelf, or overhead
            float low = Mathf.Max(foot, floor + 0.12f), high = floor + 1.9f;
            int b0 = Mathf.Clamp((int)((low - foot) / tall / p.slice), 0, 63), b1 = Mathf.Clamp((int)((high - foot) / tall / p.slice), 0, 63);
            if ((b1 - b0 + 1) * p.slice * tall < 0.1f) return body;
            ulong band = (b1 == 63 ? ulong.MaxValue : (1ul << (b1 + 1)) - 1ul) & ~((1ul << b0) - 1ul);
            int over = Mathf.CeilToInt((floor + 0.37f - foot) / tall / p.slice) - 1;            // (what's lower than this you step over, or onto: it's in nobody's way)
            var low_ = new int[(p.nx + 2) * (p.nz + 2)];
            // Which squares it stands in, and those it shuts in.
            int nx = p.nx + 2, nz = p.nz + 2;
            var on = new int[nx * nz];          // 0 nothing, 1 something, 2 outside
            var lo = new int[nx * nz];
            var hi = new int[nx * nz];
            int count = 0;
            for (int z = 0; z < p.nz; z++)
                for (int x = 0; x < p.nx; x++)
                {
                    ulong m = p.at[z * p.nx + x] & band;
                    if (m == 0) continue;
                    int a = b0, b = b1, i = (z + 1) * nx + x + 1;
                    while ((m & (1ul << a)) == 0) a++;
                    while ((m & (1ul << b)) == 0) b--;
                    if (b < over) { low_[i] = b + 1; continue; }
                    on[i] = 1;
                    lo[i] = a;
                    hi[i] = b;
                    count++;
                }
            Steps(body, p, low_, tall, foot, floor, Mathf.Abs(q.scale.x * q.scale.z));
            if (count == 0) return body;
            var todo = new Stack<int>();
            on[0] = 2;
            todo.Push(0);
            while (todo.Count > 0)
            {
                int i = todo.Pop(), x = i % nx, z = i / nx;
                if (x > 0 && on[i - 1] == 0) { on[i - 1] = 2; todo.Push(i - 1); }
                if (x < nx - 1 && on[i + 1] == 0) { on[i + 1] = 2; todo.Push(i + 1); }
                if (z > 0 && on[i - nx] == 0) { on[i - nx] = 2; todo.Push(i - nx); }
                if (z < nz - 1 && on[i + nx] == 0) { on[i + nx] = 2; todo.Push(i + nx); }
            }
            // (What a wall or a fence goes all the way round is a place to be, not a lump.)
            int most = Mathf.CeilToInt(2.5f / Mathf.Max(0.0001f, p.cell * p.cell * Mathf.Abs(q.scale.x * q.scale.z)));
            var hole = new List<int>();
            for (int s = 0; s < on.Length; s++)
            {
                if (on[s] != 0) continue;
                hole.Clear();
                on[s] = 4;
                todo.Push(s);
                while (todo.Count > 0)
                {
                    int i = todo.Pop();
                    hole.Add(i);
                    foreach (int k in new[] { i - 1, i + 1, i - nx, i + nx }) if (on[k] == 0) { on[k] = 4; todo.Push(k); }
                }
                foreach (int i in hole) on[i] = hole.Count > most ? 2 : 5;
            }
            int x0 = nx, x1 = 0, z0 = nz, z1 = 0, topmost = 0, lowest = 63;
            for (int i = 0; i < on.Length; i++)
            {
                if (on[i] == 1) { topmost = Mathf.Max(topmost, hi[i]); lowest = Mathf.Min(lowest, lo[i]); }
            }
            count = 0;
            for (int i = 0; i < on.Length; i++)
            {
                if (on[i] == 2) continue;
                if (on[i] == 5) { on[i] = 1; lo[i] = lowest; hi[i] = topmost; }
                count++;
                x0 = Mathf.Min(x0, i % nx); x1 = Mathf.Max(x1, i % nx); z0 = Mathf.Min(z0, i / nx); z1 = Mathf.Max(z1, i / nx);
            }
            int steps = body.Count;
            System.Action<int, int, int, int, int, int> add = (ax, az, bx, bz, l, h) =>
            {
                // (Half a square in from its outer edges: it's never quite as wide as its squares.)
                float px = p.cell * 0.3f, X0 = p.from.x + (ax - 1) * p.cell + px, X1 = p.from.x + bx * p.cell - px, Z0 = p.from.z + (az - 1) * p.cell + px, Z1 = p.from.z + bz * p.cell - px;
                float Y1 = p.from.y + (h + 1) * p.slice, Y0 = p.from.y + l * p.slice;
                // Low enough to trip on: down to the ground.
                if ((Y0 - p.from.y) * tall + foot < floor + 0.8f) Y0 = p.from.y;
                body.Add(new Bounds(new Vector3((X0 + X1) * 0.5f, (Y0 + Y1) * 0.5f, (Z0 + Z1) * 0.5f), new Vector3(Mathf.Max(0.05f, X1 - X0), Mathf.Max(0.05f, Y1 - Y0), Mathf.Max(0.05f, Z1 - Z0))));
            };
            // How much its squares differ in height: a chair's seat is no wall, for all that its back is one.
            int bit = Mathf.Max(1, Mathf.RoundToInt(0.3f / tall / p.slice)), lower = 0;
            for (int i = 0; i < on.Length; i++) if (on[i] == 1 && hi[i] < topmost - bit) lower++;
            bool whole = count >= 0.66f * (x1 - x0 + 1) * (z1 - z0 + 1), level = lower < 0.22f * count;
            if (whole && level) { add(x0, z0, x1, z1, lowest, topmost); return body; }
            // Not a simple shape: as few boxes as go over its squares (those of a height together, unless that makes too many).
            var free = (int[])on.Clone();
            for (int go = level ? 1 : 0; go < 2; go++)
            {
                body.RemoveRange(steps, body.Count - steps);
                System.Array.Copy(free, on, on.Length);
                int near = go == 0 ? bit : 64;
                if (go == 1 && whole) { add(x0, z0, x1, z1, lowest, topmost); break; }
                for (int z = z0; z <= z1; z++)
                    for (int x = x0; x <= x1; x++)
                    {
                        int i = z * nx + x;
                        if (on[i] != 1) continue;
                        int bx = x, bz = z, l = lo[i], h = hi[i], h0 = h;
                        while (bx < x1 && on[z * nx + bx + 1] == 1 && Mathf.Abs(hi[z * nx + bx + 1] - h0) <= near) { bx++; l = Mathf.Min(l, lo[z * nx + bx]); h = Mathf.Max(h, hi[z * nx + bx]); }
                        bool more = true;
                        while (more && bz < z1)
                        {
                            for (int k = x; k <= bx; k++) if (on[(bz + 1) * nx + k] != 1 || Mathf.Abs(hi[(bz + 1) * nx + k] - h0) > near) { more = false; break; }
                            if (!more) break;
                            bz++;
                            for (int k = x; k <= bx; k++) { l = Mathf.Min(l, lo[bz * nx + k]); h = Mathf.Max(h, hi[bz * nx + k]); }
                        }
                        for (int c = z; c <= bz; c++) for (int k = x; k <= bx; k++) on[c * nx + k] = 3;
                        add(x, z, bx, bz, l, h);
                    }
                if (body.Count - steps <= 14) break;
            }
            return body;
        }
    }
}
