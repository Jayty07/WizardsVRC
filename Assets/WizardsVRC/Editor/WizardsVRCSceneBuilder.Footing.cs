using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Nobody gets stuck, and nobody loses their way. There are always places you can step off into (behind a row of houses, down a bank, on somebody's
    /// roof) and then not walk out of: nobody in VR jumps, and a step up of a third of a metre is the most anyone can take.
    ///   - WizardsVRC > Walk Every Zone goes everywhere a player could get to in the open scene, zone by zone, and writes what
    ///     it finds to WorldData/Footing/(zone).txt. A ledge low enough gets a ramp nobody sees; the rest are boxes ("snares").
    ///     The same file has the ways through the zone, for the quest guide (WizardsVRCSceneBuilder.Ways.cs).
    ///   - Building the world reads those files: the ramps are laid (LayFooting), and the boxes go to the LocationKeeper,
    ///     which carries you back to where you last stood well if you've stood in one for a few seconds.
    /// A file is only good for the layout it was made from (its first line is that layout's fingerprint): after laying a zone
    /// out again, build the world, run the menu, and build once more.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string FootingDir = "Assets/WizardsVRC/WorldData/Footing";
        private const float MostStep = 0.36f;           // how high anyone can step up
        private const float MostRamp = 0.95f;           // a ledge higher than this gets no ramp
        /// <summary>Every zone's boxes, in the world's own metres, with the zone they're in (WireArrival gives them to the LocationKeeper).</summary>
        private static readonly List<KeyValuePair<Transform, Bounds>> _snares = new List<KeyValuePair<Transform, Bounds>>();

        private static Vector3 Trio(string s)
        {
            string[] f = s.Split(',');
            return new Vector3(float.Parse(f[0], CultureInfo.InvariantCulture), float.Parse(f[1], CultureInfo.InvariantCulture), float.Parse(f[2], CultureInfo.InvariantCulture));
        }

        private static string Say3(Vector3 v) { return string.Format(CultureInfo.InvariantCulture, "{0:0.##},{1:0.##},{2:0.##}", v.x, v.y, v.z); }

        /// <summary>A layout's fingerprint (however its lines end).</summary>
        internal static string Fingerprint(string text)
        {
            ulong h = 14695981039346656037UL;
            foreach (char c in text)
                if (c != '\r') h = (h ^ c) * 1099511628211UL;
            return h.ToString("x16");
        }

        /// <summary>Lays a zone's unseen ramps and notes its boxes, if they were worked out from the very layout it has now.</summary>
        private static void LayFooting(Transform root, HubPaper paper) { LayFooting(root, paper.name, paper.text); }

        internal static void LayFooting(Transform root, string name, string layout)
        {
            string path = FootingDir + "/" + name + ".txt";
            if (!File.Exists(path)) return;
            string[] lines = File.ReadAllLines(path);
            string print = Fingerprint(layout);
            if (!lines.Any(l => l == "h|" + print))
            {
                Debug.LogWarning("[WizardsVRC] " + name + " has been laid out again since it was last walked: its unseen ramps, its places with no way back and its ways (the quest arrow points straight at things there) are left out. Once the world is built, run WizardsVRC > Walk Every Zone and build again.");
                return;
            }
            Transform t = null;
            var ways = new ZoneWays { name = name, roads = layout.Contains("\nr|") };
            foreach (string l in lines)
            {
                string[] f = l.Split('|');
                if (f.Length < 3) continue;
                if (f[0] == "s")
                {
                    int i = ways.spots.Count;
                    ways.spots.Add(root.TransformPoint(Trio(f[1])));
                    while (ways.links.Count <= i) ways.links.Add(new List<KeyValuePair<int, float>>());
                    foreach (string n in f[2].Split(new[] { ',' }, System.StringSplitOptions.RemoveEmptyEntries))
                    {
                        string[] to = n.Split('*');
                        int j = int.Parse(to[0], CultureInfo.InvariantCulture);
                        float counts = to.Length > 1 ? float.Parse(to[1], CultureInfo.InvariantCulture) : 1f;
                        while (ways.links.Count <= j) ways.links.Add(new List<KeyValuePair<int, float>>());
                        ways.links[i].Add(new KeyValuePair<int, float>(j, counts));
                        ways.links[j].Add(new KeyValuePair<int, float>(i, counts));
                    }
                    continue;
                }
                Vector3 a = Trio(f[1]), b = Trio(f[2]);
                if (f[0] == "b") _snares.Add(new KeyValuePair<Transform, Bounds>(root, new Bounds(root.TransformPoint((a + b) * 0.5f), b - a)));
                if (f[0] != "r") continue;
                if (t == null) t = Child(root, "Footing", Vector3.zero);
                Transform ramp = Child(t, "LedgeRamp", (a + b) * 0.5f);
                ramp.localRotation = Quaternion.LookRotation(b - a);
                ramp.localPosition -= ramp.localRotation * new Vector3(0f, 0.05f, 0f);
                ramp.gameObject.AddComponent<BoxCollider>().size = new Vector3(1f, 0.1f, (b - a).magnitude);
            }
            if (ways.spots.Count > 0) _ways.Add(ways);
        }

        /// <summary>The boxes, zone by zone.</summary>
        internal static void WireSnares(LocationKeeper keeper)
        {
            var min = new List<Vector3>();
            var max = new List<Vector3>();
            var from = new List<int> { 0 };
            var low = new List<Vector3>();
            var high = new List<Vector3>();
            foreach (var zone in _snares.GroupBy(s => s.Key))
            {
                Bounds all = zone.First().Value;
                foreach (var s in zone)
                {
                    min.Add(s.Value.min);
                    max.Add(s.Value.max);
                    all.Encapsulate(s.Value);
                }
                from.Add(min.Count);
                low.Add(all.min);
                high.Add(all.max);
            }
            keeper.snareMin = min.ToArray();
            keeper.snareMax = max.ToArray();
            keeper.snareFrom = from.ToArray();
            keeper.snareLow = low.ToArray();
            keeper.snareHigh = high.ToArray();
            if (min.Count > 0) Debug.Log("[WizardsVRC] " + min.Count + " boxes nobody could walk out of, in " + low.Count + " zones: whoever gets into one is carried back.");
            _snares.Clear();
            foreach (var s in Object.FindObjectsOfType<Seat>(true)) s.keeper = keeper;
            foreach (var r in Object.FindObjectsOfType<RidePlace>(true)) r.keeper = keeper;
        }

        /// <summary>An area stays on as far out as its boxes reach, or the ground would go from under somebody's feet before they're carried back.</summary>
        private static void ReachSnares(List<GameObject> areas, List<Bounds> bounds)
        {
            foreach (var s in _snares)
                for (int i = 0; i < areas.Count; i++)
                {
                    if (areas[i] == null || areas[i].transform.root != s.Key.root) continue;
                    Bounds b = bounds[i];
                    b.Encapsulate(s.Value.min - new Vector3(3f, 3f, 3f));
                    b.Encapsulate(s.Value.max + new Vector3(3f, 6f, 3f));
                    bounds[i] = b;
                }
        }

        // ------------------------------------------------------------------ finding them

        /// <summary>Walks everywhere somebody could get to from a zone's way in, and sees whether they could walk back.</summary>
        internal sealed partial class SnareHunt
        {
            /// <summary>The floor's height under a place, looked for from so far over it to so far under it (NaN: none).</summary>
            public System.Func<Vector3, float, float, float> floor;
            /// <summary>Is something solid where somebody standing here would be (above what they can step over)?</summary>
            public System.Func<Vector3, bool> blocked;
            public Transform root;
            public string name;
            /// <summary>Where players come in (the world's own metres), and how far apart the places looked at are.</summary>
            public Vector3 start;
            public float cell = 0.5f;
            /// <summary>Boxes the scene has already: whoever is in one is carried back, so it counts as a way out.</summary>
            public List<Bounds> known = new List<Bounds>();

            public readonly List<Vector3[]> ramps = new List<Vector3[]>();
            public readonly List<Bounds> boxes = new List<Bounds>();
            public readonly List<string> report = new List<string>();
            public int places, stuck, uncovered;
            /// <summary>Told everywhere it got to, and from which of those places there's a way back (for anybody who wants to know).</summary>
            public System.Action<List<Vector3>, bool[]> walked;

            // Every place looked at: where it is, its square, the (up to four) places next to it that can be stepped to, and a
            // chain of those it can be reached from. The places over one another in a square are a chain too.
            private List<Vector3> _at = new List<Vector3>();
            private List<Vector2Int> _key = new List<Vector2Int>();
            private List<int> _to = new List<int>(), _from = new List<int>(), _next = new List<int>(), _who = new List<int>(), _over = new List<int>();
            private Dictionary<Vector2Int, int> _column = new Dictionary<Vector2Int, int>();
            private bool[] _ok;
            private static readonly Vector2Int[] Ways = { new Vector2Int(1, 0), new Vector2Int(-1, 0), new Vector2Int(0, 1), new Vector2Int(0, -1) };

            private int Place(Vector2Int c, float y)
            {
                int first;
                if (!_column.TryGetValue(c, out first)) first = -1;
                for (int k = first; k >= 0; k = _over[k]) if (Mathf.Abs(_at[k].y - y) < 0.3f) return k;
                int n = _at.Count;
                _column[c] = n;
                _over.Add(first);
                _at.Add(new Vector3(start.x + c.x * cell, y, start.z + c.y * cell));
                _key.Add(c);
                _from.Add(-1);
                for (int k = 0; k < 4; k++) _to.Add(-1);
                return n;
            }

            private int Top(Vector2Int c) { int k; return _column.TryGetValue(c, out k) ? k : -1; }

            /// <summary>Goes from a to over b a hand's breadth at a time, up steps no higher than anyone can take and down as far as it goes. NaN: can't.</summary>
            private float Step(Vector3 a, Vector3 b)
            {
                int n = Mathf.Max(1, Mathf.CeilToInt(cell / 0.1f));
                float y = a.y;
                for (int i = 1; i <= n; i++)
                {
                    Vector3 q = Vector3.Lerp(a, b, (float)i / n);
                    float was = y;
                    y = floor(new Vector3(q.x, y, q.z), MostStep, 45f);
                    // (somebody's feet are wider than a crack: over one, they stand on what's either side of it)
                    if (float.IsNaN(y) || y < was - MostStep)
                        foreach (var w in Ways)
                        {
                            float f = floor(new Vector3(q.x + w.x * 0.13f, was, q.z + w.y * 0.13f), MostStep, MostStep);
                            if (!float.IsNaN(f) && (float.IsNaN(y) || f > y)) y = f;
                        }
                    if (float.IsNaN(y)) return y;
                }
                return y;
            }

            private readonly List<BoxCollider> _passages = new List<BoxCollider>();

            /// <summary>Is this where a tunnel's passage takes you to its other end? (Nobody gets any further in, whatever's behind.)</summary>
            private bool Whisked(Vector3 p)
            {
                foreach (var b in _passages)
                {
                    Vector3 l = b.transform.InverseTransformPoint(p + Vector3.up) - b.center, h = b.size * 0.5f;
                    if (Mathf.Abs(l.x) < h.x && Mathf.Abs(l.y) < h.y && Mathf.Abs(l.z) < h.z) return true;
                }
                return false;
            }

            public void Run()
            {
                foreach (var t in root.root.GetComponentsInChildren<TunnelPassage>(true)) { var b = t.GetComponent<BoxCollider>(); if (b != null) _passages.Add(b); }
                float y = floor(start, 1.5f, 4f);
                if (float.IsNaN(y)) { report.Add("nothing to stand on where players come in"); return; }
                float bottom = root.position.y - 60f;
                Place(Vector2Int.zero, y);
                for (int i = 0; i < _at.Count && i < 1500000; i++)          // (it grows as it goes)
                {
                    Vector3 p = _at[i];
                    Vector2Int c = _key[i];
                    for (int d = 0; d < 4; d++)
                    {
                        Vector2Int w = Ways[d];
                        var g = new Vector3(start.x + (c.x + w.x) * cell, p.y, start.z + (c.y + w.y) * cell);
                        y = Step(p, g);
                        if (float.IsNaN(y) || y < bottom) continue;
                        g.y = y;
                        if (blocked(g) || Whisked(g)) continue;
                        Vector3 m = (p + g) * 0.5f;
                        m.y = Mathf.Max(p.y, g.y);
                        if (blocked(m)) continue;
                        int j = Place(c + w, y);
                        _to[i * 4 + d] = j;
                        _who.Add(i);
                        _next.Add(_from[j]);
                        _from[j] = _who.Count - 1;
                    }
                }
                places = _at.Count;
                _ok = new bool[places];
                Reaches(0);
                for (int i = 0; i < places; i++) if (!_ok[i]) stuck++;
                Tell();
                Ramps();
                Boxes();
                for (int i = 0; i < places; i++) if (!_ok[i] && !known.Any(b => b.Contains(_at[i] + Vector3.up * 0.02f))) uncovered++;
                _from = _next = _who = null;          // (it's a lot)
                _lo = _hi = Local(_at[0]);
                for (int i = 0; i < places; i++) if (_ok[i]) { _lo = Vector3.Min(_lo, Local(_at[i])); _hi = Vector3.Max(_hi, Local(_at[i])); }
                Spots();
                if (walked != null) walked(_at, _ok);
                _at = null; _key = null; _to = _over = null; _column = null; _ok = null;
            }

            // From where to where you can walk (the zone's own metres).
            private Vector3 _lo, _hi;

            /// <summary>Everywhere this place can be walked to from has a way back, if this one has.</summary>
            private void Reaches(int i)
            {
                if (_ok[i]) return;
                var q = new Queue<int>();
                _ok[i] = true;
                q.Enqueue(i);
                while (q.Count > 0)
                    for (int e = _from[q.Dequeue()]; e >= 0; e = _next[e])
                        if (!_ok[_who[e]]) { _ok[_who[e]] = true; q.Enqueue(_who[e]); }
            }

            private Vector3 Local(Vector3 v) { return root.InverseTransformPoint(v); }

            /// <summary>What there is, biggest first, and where people get into it.</summary>
            private void Tell()
            {
                var seen = new bool[places];
                var lots = new List<List<int>>();
                for (int s = 0; s < places; s++)
                {
                    if (_ok[s] || seen[s]) continue;
                    var lot = new List<int> { s };
                    seen[s] = true;
                    for (int k = 0; k < lot.Count; k++)
                    {
                        for (int d = 0; d < 4; d++) { int j = _to[lot[k] * 4 + d]; if (j >= 0 && !_ok[j] && !seen[j]) { seen[j] = true; lot.Add(j); } }
                        for (int e = _from[lot[k]]; e >= 0; e = _next[e]) { int j = _who[e]; if (!_ok[j] && !seen[j]) { seen[j] = true; lot.Add(j); } }
                    }
                    lots.Add(lot);
                }
                foreach (var lot in lots.OrderByDescending(l => l.Count).Take(24))
                {
                    if (lot.Count * cell * cell < 1.2f) break;
                    Vector3 lo = Local(_at[lot[0]]), hi = lo;
                    foreach (int i in lot) { lo = Vector3.Min(lo, Local(_at[i])); hi = Vector3.Max(hi, Local(_at[i])); }
                    var ins = new List<Vector3[]>();
                    foreach (int i in lot)
                        for (int k = _from[i]; k >= 0; k = _next[k])
                        {
                            Vector3 by = _at[_who[k]];
                            if (_ok[_who[k]] && !ins.Any(e => (e[0] - by).sqrMagnitude < 9f)) ins.Add(new[] { by, _at[i] });
                        }
                    report.Add((lot.Count * cell * cell).ToString("0") + " m2 at " + Say3(lo) + " to " + Say3(hi) + "; people get in at " +
                               string.Join(" and ", ins.OrderBy(e => e[1].y - e[0].y).Take(4).Select(e => Say3(Local(e[0])) + " (down " + (e[0].y - e[1].y).ToString("0.0", CultureInfo.InvariantCulture) + ")")) + (ins.Count > 4 ? " and " + (ins.Count - 4) + " more places" : ""));
                }
            }

            // ---- ledges low enough for a ramp
            private void Ramps()
            {
                while (true)
                {
                    var ledges = new List<KeyValuePair<float, int[]>>();
                    for (int i = 0; i < places; i++)
                    {
                        if (_ok[i]) continue;
                        foreach (var w in Ways)
                        {
                            for (int j = Top(_key[i] + w); j >= 0; j = _over[j])
                            {
                                float up = _at[j].y - _at[i].y;
                                if (_ok[j] && up > 0.2f && up <= MostRamp) ledges.Add(new KeyValuePair<float, int[]>(up, new[] { i, j }));
                            }
                        }
                    }
                    bool any = false;
                    foreach (var e in ledges.OrderBy(q => q.Key))
                    {
                        if (_ok[e.Value[0]] || !Ramp(_at[e.Value[0]], _at[e.Value[1]])) continue;
                        Reaches(e.Value[0]);
                        any = true;
                    }
                    if (!any) return;
                }
            }

            /// <summary>How far along d from the top the ledge is (NaN: there isn't one there, from this height to that).</summary>
            private float Edge(Vector3 top, Vector3 d, float low)
            {
                float edge = float.NaN;
                for (float s = 0.05f; s < cell + 0.36f; s += 0.05f)
                {
                    float y = floor(top + d * s, 0.2f, 1.4f);
                    if (float.IsNaN(y)) return float.NaN;
                    if (Mathf.Abs(y - top.y) < 0.12f) { edge = s; continue; }
                    return Mathf.Abs(y - low) < 0.15f ? (float.IsNaN(edge) ? 0f : edge) : float.NaN;
                }
                return float.NaN;
            }

            private bool Ramp(Vector3 low, Vector3 high)
            {
                Vector3 d = new Vector3(low.x - high.x, 0f, low.z - high.z).normalized, side = new Vector3(d.z, 0f, -d.x);
                float e = Edge(high, d, low.y);
                if (float.IsNaN(e)) return false;
                // (square to the ledge, whichever way it runs)
                float l = Edge(high - side * 0.25f, d, low.y), r = Edge(high + side * 0.25f, d, low.y);
                if (!float.IsNaN(l) && !float.IsNaN(r) && Mathf.Abs(l - r) > 0.04f)
                {
                    Vector3 turned = (d * 0.5f - side * (r - l)).normalized;
                    float q = Edge(high, turned, low.y);
                    if (!float.IsNaN(q)) { d = turned; e = q; }
                }
                float up = high.y - low.y, run = Mathf.Max(0.35f, up * 1.35f);
                Vector3 top = high + d * (e - 0.06f), foot = high + d * (e + run);
                foot.y = low.y;
                float at = floor(foot, 0.3f, 0.5f);
                if (float.IsNaN(at) || Mathf.Abs(at - low.y) > 0.16f || blocked(foot)) return false;
                foot.y = at;
                for (int k = 1; k < 4; k++)
                {
                    Vector3 m = Vector3.Lerp(foot, top, k / 4f);
                    if (blocked(m)) return false;
                    float g = floor(m, 0.5f, 1.4f);
                    if (float.IsNaN(g) || g > m.y + 0.2f) return false;
                }
                ramps.Add(new[] { Local(foot), Local(top) });
                return true;
            }

            // ---- boxes round the rest
            /// <summary>Is nobody's good floor in these squares, from this height to that? And how many have a stuck place in them.</summary>
            private bool Free(Vector2Int a, Vector2Int b, float y0, float y1, out int some)
            {
                some = 0;
                for (int x = a.x; x <= b.x; x++)
                    for (int z = a.y; z <= b.y; z++)
                    {
                        bool here = false;
                        for (int k = Top(new Vector2Int(x, z)); k >= 0; k = _over[k])
                        {
                            float y = _at[k].y;
                            if (y < y0 - 0.1f || y > y1 + 0.1f) continue;
                            if (_ok[k]) return false;
                            here = true;
                        }
                        if (here) some++;
                    }
                return true;
            }

            private void Boxes()
            {
                var done = new bool[places];
                for (int i = 0; i < places; i++)
                {
                    if (_ok[i] || done[i]) continue;
                    Vector2Int a = _key[i], b = a;
                    // From just under their feet to knee height, and no higher: a carriage may go by overhead.
                    float y0 = _at[i].y - 0.35f, y1 = _at[i].y + 0.6f;
                    int some;
                    for (bool grew = true; grew;)
                    {
                        grew = false;
                        foreach (var w in Ways)
                        {
                            Vector2Int na = new Vector2Int(Mathf.Min(a.x, a.x + w.x), Mathf.Min(a.y, a.y + w.y)), nb = new Vector2Int(Mathf.Max(b.x, b.x + w.x), Mathf.Max(b.y, b.y + w.y));
                            if (nb.x - na.x > 60 || nb.y - na.y > 60) continue;
                            // The new row of squares, and how high and low the stuck places in it lie.
                            Vector2Int sa = w.x > 0 ? new Vector2Int(nb.x, na.y) : w.x < 0 ? na : w.y > 0 ? new Vector2Int(na.x, nb.y) : na;
                            Vector2Int sb = w.x > 0 ? nb : w.x < 0 ? new Vector2Int(na.x, nb.y) : w.y > 0 ? nb : new Vector2Int(nb.x, na.y);
                            float n0 = y0, n1 = y1;
                            for (int x = sa.x; x <= sb.x; x++)
                                for (int z = sa.y; z <= sb.y; z++)
                                {
                                    for (int k = Top(new Vector2Int(x, z)); k >= 0; k = _over[k])
                                        if (!_ok[k] && _at[k].y > y0 - 0.5f && _at[k].y < y1 + 0.5f) { n0 = Mathf.Min(n0, _at[k].y - 0.35f); n1 = Mathf.Max(n1, _at[k].y + 0.6f); }
                                }
                            if (n1 - n0 > 3.2f) continue;
                            int all;
                            if (!Free(sa, sb, n0, n1, out some) || some * 5 < (sb.x - sa.x + 1) * (sb.y - sa.y + 1)) continue;
                            if ((n0 < y0 || n1 > y1) && !Free(na, nb, n0, n1, out all)) continue;
                            a = na;
                            b = nb;
                            y0 = n0;
                            y1 = n1;
                            grew = true;
                        }
                    }
                    for (int x = a.x; x <= b.x; x++)
                        for (int z = a.y; z <= b.y; z++)
                        {
                            for (int k = Top(new Vector2Int(x, z)); k >= 0; k = _over[k]) if (!_ok[k] && _at[k].y > y0 + 0.05f && _at[k].y < y1 - 0.05f) done[k] = true;
                        }
                    done[i] = true;
                    // (Half a square past the last places in it; but no further than those themselves on a side where there's good floor next to it.)
                    float[] past = { 0.5f, 0.5f, 0.5f, 0.5f };
                    var next = new[] { new[] { new Vector2Int(a.x - 1, a.y), new Vector2Int(a.x - 1, b.y) }, new[] { new Vector2Int(a.x, a.y - 1), new Vector2Int(b.x, a.y - 1) },
                                       new[] { new Vector2Int(b.x + 1, a.y), new Vector2Int(b.x + 1, b.y) }, new[] { new Vector2Int(a.x, b.y + 1), new Vector2Int(b.x, b.y + 1) } };
                    for (int side = 0; side < 4; side++) if (!Free(next[side][0], next[side][1], y0 - 0.3f, y1 + 0.3f, out some)) past[side] = 0.1f;
                    var box = new Bounds();
                    box.SetMinMax(Local(new Vector3(start.x + (a.x - past[0]) * cell, y0, start.z + (a.y - past[1]) * cell)), Local(new Vector3(start.x + (b.x + past[2]) * cell, y1, start.z + (b.y + past[3]) * cell)));
                    boxes.Add(box);
                }
            }

            public string Paper(string print)
            {
                var s = new StringBuilder();
                s.Append("# Where somebody could get into in " + name + " and not walk out of again, and what's done about it: r a ramp nobody sees (foot, top), b a box whoever stands in is carried back from (two corners). From where to where you can walk: e. And the ways through it: s a spot to walk by, and the later ones it's a straight walk to (*1.3: which counts for that much longer than it is, being off the road).\n");
                s.Append("# Written by WizardsVRC > Walk Every Zone. It's only good for the layout with this fingerprint:\n");
                s.Append("h|" + print + "\n");
                s.Append("e|" + Say3(_lo) + "|" + Say3(_hi) + "\n");
                foreach (var r in ramps) s.Append("r|" + Say3(r[0]) + "|" + Say3(r[1]) + "\n");
                foreach (var b in boxes) s.Append("b|" + Say3(b.min) + "|" + Say3(b.max) + "\n");
                var to = new List<string>[spots.Count];
                for (int i = 0; i < links.Count; i++)
                    (to[links[i][0]] ?? (to[links[i][0]] = new List<string>())).Add(links[i][1] + (counts[i] < 1.04f ? "" : "*" + counts[i].ToString("0.0#", CultureInfo.InvariantCulture)));
                for (int i = 0; i < spots.Count; i++) s.Append("s|" + Say3(Local(spots[i])) + "|" + (to[i] == null ? "" : string.Join(",", to[i])) + "\n");
                return s.ToString();
            }
        }

        /// <summary>The zones laid out on paper that are in the open scene: their name, folder, root and the place players come in at.</summary>
        internal static List<KeyValuePair<string[], KeyValuePair<Transform, Vector3>>> PaperZonesInScene(IEnumerable<GameObject> roots)
        {
            var found = new List<KeyValuePair<string[], KeyValuePair<Transform, Vector3>>>();
            foreach (var g in roots)
            {
                Transform z = g.name == "Hub" ? g.transform.Find("Zone_StarfallCastle") : g.name.StartsWith("Zone_") ? g.transform : null;
                if (z == null) continue;
                string n = z.name == "Zone_StarfallCastle" ? "Starfall" : z.name.Substring(5);
                if (File.Exists(HubPaperDir + "/" + n + ".txt"))
                {
                    Vector3 at = n == "Starfall" ? new Vector3(0f, 13.5f, 85f) : n == "Archrock" ? new Vector3(0f, 12.5f, -91.5f) : new Vector3(-51.6f, 3f, -3f);
                    found.Add(new KeyValuePair<string[], KeyValuePair<Transform, Vector3>>(new[] { n, HubPaperDir, "0.4" }, new KeyValuePair<Transform, Vector3>(z, z.TransformPoint(at))));
                    continue;
                }
                if (!File.Exists(StreetPaperDir + "/" + n + ".txt")) continue;
                foreach (var t in z.GetComponentsInChildren<Transform>(true))
                    if (t.name == "TunnelFront" && t.parent != null && t.parent.name == "Gate_Tunnel_Home")
                    {
                        found.Add(new KeyValuePair<string[], KeyValuePair<Transform, Vector3>>(new[] { n, StreetPaperDir, "0.5" }, new KeyValuePair<Transform, Vector3>(z, t.position)));
                        break;
                    }
            }
            return found;
        }

        [MenuItem("WizardsVRC/Walk Every Zone")]
        private static void WalkEveryZone()
        {
            var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
            var keeper = Object.FindObjectOfType<LocationKeeper>(true);
            var zones = PaperZonesInScene(scene.GetRootGameObjects());
            if (zones.Count == 0) { EditorUtility.DisplayDialog("Walk Every Zone", "There's no world in this scene. Build it first (WizardsVRC > Rebuild MainWorld Scene).", "OK"); return; }
            Directory.CreateDirectory(FootingDir);
            var said = new StringBuilder();
            var was = scene.GetRootGameObjects().ToDictionary(g => g, g => g.activeSelf);
            var on = new List<GameObject>();
            var off = new List<Collider>();
            try
            {
                foreach (var g in was.Keys) g.SetActive(false);
                for (int i = 0; i < zones.Count; i++)
                {
                    string n = zones[i].Key[0];
                    if (EditorUtility.DisplayCancelableProgressBar("Walk Every Zone", "Walking round " + n + " (" + (i + 1) + " of " + zones.Count + ")", (float)i / zones.Count)) break;
                    Transform root = zones[i].Value.Key;
                    root.root.gameObject.SetActive(true);
                    foreach (var t in root.GetComponentsInChildren<Transform>(true))
                    {
                        if ((t.name == "Within" || t.name == "HubMeshes") && !t.gameObject.activeSelf) { t.gameObject.SetActive(true); on.Add(t.gameObject); }
                        // (what's shut on purpose, who walks about, and the ramps there are already: they're found afresh)
                        if (t.name != "Portcullis" && t.name != "Footing" && !t.name.StartsWith("QuestGate") && !t.name.StartsWith("Npc_") && !t.name.StartsWith("NPC_") && !t.name.StartsWith("Enemy")) continue;
                        foreach (var c in t.GetComponentsInChildren<Collider>(true)) if (c.enabled) { c.enabled = false; off.Add(c); }
                    }
                    Physics.SyncTransforms();
                    RaycastHit hit;
                    var hunt = new SnareHunt
                    {
                        name = n, root = root, layout = File.ReadAllText(zones[i].Key[1] + "/" + n + ".txt"), start = zones[i].Value.Value, cell = float.Parse(zones[i].Key[2], CultureInfo.InvariantCulture),
                        floor = (p, up, down) => Physics.Raycast(p + Vector3.up * up, Vector3.down, out hit, up + down, ~(1 << 2), QueryTriggerInteraction.Ignore) ? hit.point.y : float.NaN,
                        blocked = p => Physics.CheckCapsule(p + Vector3.up * (MostStep + 0.2f), p + Vector3.up * 1.45f, 0.2f, ~(1 << 2), QueryTriggerInteraction.Ignore),
                    };
                    if (keeper != null && keeper.snareMin != null)
                        for (int k = 0; k < keeper.snareMin.Length; k++) { var b = new Bounds(); b.SetMinMax(keeper.snareMin[k], keeper.snareMax[k]); hunt.known.Add(b); }
                    hunt.Run();
                    File.WriteAllText(FootingDir + "/" + n + ".txt", hunt.Paper(Fingerprint(File.ReadAllText(zones[i].Key[1] + "/" + n + ".txt"))));
                    said.Append(n + ": " + hunt.places + " places, " + hunt.stuck + " with no way back; " + hunt.ramps.Count + " ramps, " + hunt.boxes.Count + " boxes; " + hunt.spots.Count + " spots and " + hunt.links.Count + " straight walks between them for the guide\n" + string.Join("", hunt.report.Select(l => "    " + l + "\n")));
                    root.root.gameObject.SetActive(false);
                }
            }
            finally
            {
                foreach (var c in off) if (c != null) c.enabled = true;
                foreach (var g in on) if (g != null) g.SetActive(false);
                foreach (var kv in was) if (kv.Key != null) kv.Key.SetActive(kv.Value);
                EditorUtility.ClearProgressBar();
            }
            AssetDatabase.Refresh();
            Debug.Log("[WizardsVRC] Every zone walked (WorldData/Footing). Build the world again to put its places with no way back right and to give the guide its ways.\n" + said);
        }
    }
}
