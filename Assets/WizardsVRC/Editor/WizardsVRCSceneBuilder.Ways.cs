using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The ways: how the quest guide knows to lead you along the road, up the stairs and over the bridges instead of pointing
    /// through the houses. While WizardsVRC > Walk Every Zone goes everywhere in a zone (WizardsVRCSceneBuilder.Footing.cs), it
    /// also picks a few hundred "spots": down the middle of the roads first (a street's own map says where those are), then
    /// wherever else you can get to, so that from anywhere you can walk straight to one of them; and it notes which of them you
    /// can walk between in a straight line, and how much of that is off the road. They're written to the zone's file in
    /// WorldData/Footing (s lines) and end up in the scene's WayFinder.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>A zone's spots, in the world's own metres, and the spots each one leads to.</summary>
        private sealed class ZoneWays
        {
            public string name;
            /// <summary>Has it a map that says where its roads are (the hubs haven't)?</summary>
            public bool roads;
            public readonly List<Vector3> spots = new List<Vector3>();
            /// <summary>...and how long the walk counts for: more than it is where it's off the road (1.4 = 40% more).</summary>
            public readonly List<List<KeyValuePair<int, float>>> links = new List<List<KeyValuePair<int, float>>>();
        }

        /// <summary>What a street's own map (the squares in its WorldData/Streets file) says is underfoot.</summary>
        internal sealed class RoadMap
        {
            public const int Road = 0, Pavement = 1, Off = 2;
            /// <summary>How much longer a metre of each counts for the guide: it keeps to the road unless that's a real detour.</summary>
            public static readonly float[] Counts = { 1f, 1.3f, 2.2f };

            private float _cell = 2f, _step = 0.5f;
            private readonly List<string> _rows = new List<string>();
            private readonly List<int[]> _high = new List<int[]>();
            private readonly List<KeyValuePair<float, Vector3[]>> _bridges = new List<KeyValuePair<float, Vector3[]>>();

            /// <summary>Null when the layout has no such map (the hubs: they're all for walking about in).</summary>
            public static RoadMap Read(string layout)
            {
                var map = new RoadMap();
                foreach (string line in layout.Split('\n'))
                {
                    if (line.Length < 2 || line[1] != '|') continue;
                    string l = line.TrimEnd('\r');
                    if (l[0] == 'r') map._rows.Add(l.Substring(2));
                    else if (l[0] == 'h') map._high.Add(l.Substring(2).Split(' ').Select(v => int.Parse(v, CultureInfo.InvariantCulture)).ToArray());
                    else if (l[0] == 'q')
                    {
                        string[] f = l.Split('|');
                        map._cell = float.Parse(f[1], CultureInfo.InvariantCulture);
                        map._step = float.Parse(f[2], CultureInfo.InvariantCulture);
                    }
                    else if (l.StartsWith("o|b|"))
                    {
                        string[] f = l.Split('|');
                        map._bridges.Add(new KeyValuePair<float, Vector3[]>(float.Parse(f[2], CultureInfo.InvariantCulture), f[3].Split('/').Select(Trio).ToArray()));
                    }
                }
                return map._rows.Count > 0 && map._rows.Count == map._high.Count ? map : null;
            }

            /// <summary>Road (stairs and bridges too), pavement (or a court, or another level the map doesn't show), or neither.</summary>
            public int At(Vector3 p)
            {
                foreach (var b in _bridges)
                    for (int i = 0; i + 1 < b.Value.Length; i++)
                    {
                        Vector3 a = b.Value[i], d = b.Value[i + 1] - a;
                        float t = Mathf.Clamp01(((p.x - a.x) * d.x + (p.z - a.z) * d.z) / Mathf.Max(0.01f, d.x * d.x + d.z * d.z));
                        Vector3 at = a + d * t;
                        if (Mathf.Abs(p.y - at.y) < 1.2f && new Vector2(p.x - at.x, p.z - at.z).magnitude < b.Key * 0.5f + 0.4f) return Road;
                    }
                int row = Mathf.FloorToInt((_rows.Count * _cell * 0.5f - p.z) / _cell);
                if (row < 0 || row >= _rows.Count) return Off;
                int col = Mathf.FloorToInt((_rows[row].Length * _cell * 0.5f + p.x) / _cell);
                if (col < 0 || col >= _rows[row].Length || col >= _high[row].Length) return Off;
                if (Mathf.Abs(p.y - _high[row][col] * _step) > 1.7f) return Pavement;
                char c = _rows[row][col];
                return c == '#' || c == ' ' || c == '~' ? Off : c == ',' || c == '$' || char.IsUpper(c) ? Pavement : Road;
            }
        }

        private static readonly List<ZoneWays> _ways = new List<ZoneWays>();

        /// <summary>Everybody's ways, into the scene's WayFinder.</summary>
        internal static void WireWays(WayFinder finder)
        {
            var spots = new List<Vector3>();
            var linkFrom = new List<int> { 0 };
            var links = new List<int>();
            var longs = new List<float>();
            var zoneFrom = new List<int> { 0 };
            var lo = new List<Vector3>();
            var hi = new List<Vector3>();
            var roads = new List<bool>();
            foreach (var w in _ways)
            {
                if (w.spots.Count == 0) continue;
                // From west to east, so the finder needn't go through all of them to see which are about you.
                int first = spots.Count;
                var order = Enumerable.Range(0, w.spots.Count).OrderBy(i => w.spots[i].x).ToList();
                var number = new int[order.Count];
                for (int k = 0; k < order.Count; k++) number[order[k]] = first + k;
                var box = new Bounds(w.spots[0], Vector3.zero);
                foreach (int i in order)
                {
                    spots.Add(w.spots[i]);
                    box.Encapsulate(w.spots[i]);
                    foreach (var l in w.links[i])
                    {
                        links.Add(number[l.Key]);
                        longs.Add(Vector3.Distance(w.spots[i], w.spots[l.Key]) * l.Value);
                    }
                    linkFrom.Add(links.Count);
                }
                zoneFrom.Add(spots.Count);
                lo.Add(box.min - new Vector3(14f, 4f, 14f));
                hi.Add(box.max + new Vector3(14f, 6f, 14f));
                roads.Add(w.roads);
            }
            finder.spots = spots.ToArray();
            finder.linkFrom = linkFrom.ToArray();
            finder.links = links.ToArray();
            finder.linkLong = longs.ToArray();
            finder.zoneFrom = zoneFrom.ToArray();
            finder.zoneMin = lo.ToArray();
            finder.zoneMax = hi.ToArray();
            finder.zoneRoads = roads.ToArray();
            _ways.Clear();
            if (spots.Count > 0) Debug.Log("[WizardsVRC] The guide knows its way about " + lo.Count + " zones: " + spots.Count + " spots, " + links.Count / 2 + " straight walks between them.");
        }

        internal sealed partial class SnareHunt
        {
            /// <summary>The zone's layout, as text (its map says where the roads are).</summary>
            public string layout = "";
            /// <summary>Spots to walk by, in the world's own metres, and which of them (a, b) can be walked between in a straight line.</summary>
            public readonly List<Vector3> spots = new List<Vector3>();
            public readonly List<int[]> links = new List<int[]>();
            /// <summary>How long each of those walks counts for (1: as long as it is; more where it's off the road).</summary>
            public readonly List<float> counts = new List<float>();
            // How far you may have to walk straight to the nearest spot, how far apart two linked ones may be, and how near to
            // somewhere that has a spot in reach is near enough (a nook behind a barrow needs none of its own).
            private const float SpotReach = 10f, LinkReach = 17f, NearEnough = 3f;
            // What a walk with no room to spare on either side counts for (along the edge of the stairs, or a wall): there's to be a
            // good reason to be sent that way. On a street's road there often is.
            private const float Narrow = 2.6f, NarrowRoad = 1.6f;

            private bool[] _main;
            private byte[] _road;
            private int[] _room, _cover, _via, _mark;
            private float[] _coverFar;
            private readonly List<int> _spotAt = new List<int>();
            private readonly List<List<KeyValuePair<int, float>>> _by = new List<List<KeyValuePair<int, float>>>();

            /// <summary>The place next to this one that way, if you can walk to it and back again (-1: you can't).</summary>
            private int Side(int i, int d)
            {
                int j = _to[i * 4 + d];
                return j >= 0 && _ok[j] && _to[j * 4 + (d ^ 1)] == i ? j : -1;
            }

            private void Spots()
            {
                // Everywhere you can walk to and back without ever dropping off anything, and what's underfoot there.
                _main = new bool[places];
                _road = new byte[places];
                RoadMap map = RoadMap.Read(layout);
                var order = new List<int> { 0 };
                _main[0] = true;
                for (int k = 0; k < order.Count; k++)
                {
                    if (map != null) _road[order[k]] = (byte)map.At(Local(_at[order[k]]));
                    for (int d = 0; d < 4; d++)
                    {
                        int j = Side(order[k], d);
                        if (j < 0 || _main[j]) continue;
                        _main[j] = true;
                        order.Add(j);
                    }
                }
                // How much room there is round each place: steps to the nearest wall or drop, or on a road to its edge.
                _room = new int[places];
                var ring = new Queue<int>();
                foreach (int i in order)
                {
                    bool open = true;
                    for (int d = 0; d < 4 && open; d++) { int j = Side(i, d); open = j >= 0 && (_road[i] != 0 || _road[j] == 0); }
                    _room[i] = open ? -1 : 0;
                    if (!open) ring.Enqueue(i);
                }
                while (ring.Count > 0)
                {
                    int i = ring.Dequeue();
                    for (int d = 0; d < 4; d++)
                    {
                        int j = Side(i, d);
                        if (j < 0 || _room[j] >= 0 || (_road[i] == 0) != (_road[j] == 0)) continue;
                        _room[j] = _room[i] + 1;
                        ring.Enqueue(j);
                    }
                }
                // The middle of the road first, then the roomiest of the rest: a spot wherever nothing yet is within a short
                // straight walk, nor near enough to somewhere that has one.
                _cover = new int[places];
                _coverFar = new float[places];
                _via = new int[places];
                _mark = new int[places];
                for (int i = 0; i < places; i++) { _cover[i] = _via[i] = -1; _coverFar[i] = float.MaxValue; }
                int most = Mathf.CeilToInt(8f / cell), some = Mathf.CeilToInt(2.5f / cell);
                foreach (bool road in new[] { true, false })
                {
                    int cap = road && map != null ? most : some;
                    for (int room = cap; room >= 0; room--)
                        foreach (int i in order)
                            if (_cover[i] < 0 && (_road[i] == 0) == road && (_room[i] < 0 ? cap : Mathf.Min(cap, _room[i])) == room && !AlmostThere(i)) Spot(i);
                }
                // (Somebody, or something a quest wants, in a nook of its own has one all the same: you'll be sent there.)
                var wanted = Wanted();
                foreach (int i in wanted) if (_cover[i] < 0) Spot(i);
                // (Whatever has none in reach goes to its nearest neighbour's.)
                foreach (int i in order) if (_cover[i] >= 0) ring.Enqueue(i);
                while (ring.Count > 0)
                {
                    int i = ring.Dequeue();
                    for (int d = 0; d < 4; d++)
                    {
                        int j = Side(i, d);
                        if (j < 0 || _cover[j] >= 0) continue;
                        _cover[j] = _cover[i];
                        _coverFar[j] = _coverFar[i] + cell;
                        _via[j] = i;
                        ring.Enqueue(j);
                    }
                }

                for (int a = 0; a < spots.Count; a++)
                    for (int b = a + 1; b < spots.Count; b++)
                        if ((spots[a] - spots[b]).sqrMagnitude < LinkReach * LinkReach && Straight(_spotAt[a], _spotAt[b]) && Paced(spots[a], spots[b])) Link(a, b);

                // Wherever two spots' surroundings touch, there has to be a way between them that's no great detour. (A way takes new
                // spots with surroundings of their own, so: until there's nothing left to join.)
                for (int round = 0, had = -1; round < 8 && had != spots.Count; round++)
                {
                    had = spots.Count;
                    var doors = new Dictionary<long, KeyValuePair<float, int[]>>();
                    foreach (int i in order)
                        for (int d = 0; d < 4; d += 2)
                        {
                            int j = Side(i, d), a = _cover[i], b = j < 0 ? a : _cover[j];
                            if (a == b) continue;
                            float far = _coverFar[i] + cell + _coverFar[j] + (Mathf.Min(_room[i], _room[j]) == 0 ? 1.5f : 0f) + _road[i];
                            long key = a < b ? a * 1000000L + b : b * 1000000L + a;
                            KeyValuePair<float, int[]> was;
                            if (!doors.TryGetValue(key, out was) || far < was.Key) doors[key] = new KeyValuePair<float, int[]>(far, new[] { i, j });
                        }
                    foreach (var door in doors.Values.OrderBy(q => q.Key).ToList())
                    {
                        int i = door.Value[0], j = door.Value[1];          // (new spots may have taken either side over since)
                        if (_cover[i] == _cover[j]) continue;
                        float limit = door.Key * RoadMap.Counts[Mathf.Max(_road[i], _road[j])] * 1.25f + 1f;
                        if (Along(_cover[i], _cover[j], limit) > limit) Join(i, j);
                    }
                }

                // A walk with no room to spare counts for more: there's often a better one a few steps over.
                for (int a = 0; a < spots.Count; a++)
                    foreach (var l in _by[a].ToList())
                        if (l.Key > a && !Wide(spots[a], spots[l.Key]))
                        {
                            float more = l.Value * (map != null && l.Value < (spots[a] - spots[l.Key]).magnitude * 1.05f ? NarrowRoad : Narrow);
                            Unlink(a, l.Key);
                            _by[a].Add(new KeyValuePair<int, float>(l.Key, more));
                            _by[l.Key].Add(new KeyValuePair<int, float>(a, more));
                        }

                // No link that a third spot makes as good as needless.
                for (int a = 0; a < spots.Count; a++)
                    foreach (var l in _by[a].OrderByDescending(q => q.Value).ToList())
                    {
                        if (l.Key < a) continue;
                        if (_by[a].Any(m => m.Key != l.Key && m.Value < l.Value && _by[m.Key].Any(n => n.Key == l.Key && m.Value + n.Value < l.Value * 1.035f + 0.1f))) Unlink(a, l.Key);
                    }
                // Nor a dead end nobody has any business in: a nook a few steps off, the backs of the houses. (Whoever's in one goes
                // by the spot before it.)
                var needed = new HashSet<int>(wanted.Select(i => _cover[i])) { _cover[0] };
                var gone = new bool[spots.Count];
                for (bool any = true; any;)
                {
                    any = false;
                    for (int a = 0; a < spots.Count; a++)
                    {
                        if (gone[a] || _by[a].Count > 1 || needed.Contains(a)) continue;
                        if (_by[a].Count == 1)
                        {
                            int b = _by[a][0].Key;
                            if ((spots[a] - spots[b]).magnitude > (_road[_spotAt[a]] == RoadMap.Off ? 40f : 5f)) continue;
                            Unlink(a, b);
                        }
                        gone[a] = any = true;
                    }
                }
                var number = new int[spots.Count];
                int left = 0;
                for (int a = 0; a < spots.Count; a++) number[a] = gone[a] ? -1 : left++;
                for (int a = 0; a < spots.Count; a++)
                    foreach (var l in _by[a])
                    {
                        if (l.Key < a) continue;
                        links.Add(new[] { number[a], number[l.Key] });
                        counts.Add(l.Value / Mathf.Max(0.01f, (spots[a] - spots[l.Key]).magnitude));
                    }
                var kept = new List<Vector3>();
                for (int a = 0; a < spots.Count; a++) if (!gone[a]) kept.Add(spots[a]);
                spots.Clear();
                spots.AddRange(kept);
                _main = null; _road = null; _room = _cover = _via = _mark = null; _coverFar = null;
            }

            /// <summary>Where you stand by everything that matters: whoever's there, quest things, sigils, lifts, the ways in and out, and wherever you're put down.</summary>
            private List<int> Wanted()
            {
                var at = new List<int>();
                var places = new List<Vector3>();
                foreach (var t in Arrivals()) if (t.root == root.root) places.Add(t.position);
                foreach (var t in Object.FindObjectsOfType<TunnelPassage>(true)) if (t.here != null && t.transform.root == root.root) places.Add(t.here.position);
                var kinds = new HashSet<string> { "npc", "point", "explore", "sigil", "mouth", "lift", "secret", "stop", "pad", "ring", "spot", "cache", "shop", "professor", "home", "keep", "gate", "tunnel", "arch",
                    "spawn", "duel", "way", "tower", "exit", "innerstart", "dig", "board", "depot", "bounty" };
                foreach (string l in layout.Split('\n'))
                {
                    if (!l.StartsWith("k|")) continue;
                    string[] f = l.Split('|');
                    if (f.Length >= 3 && kinds.Contains(f[1])) places.Add(root.TransformPoint(Trio(f[2])));
                }
                foreach (Vector3 p in places)
                {
                    int near = -1, r = Mathf.CeilToInt(4f / cell);
                    float best = float.MaxValue;
                    var c = new Vector2Int(Mathf.RoundToInt((p.x - start.x) / cell), Mathf.RoundToInt((p.z - start.z) / cell));
                    for (int x = -r; x <= r; x++)
                        for (int z = -r; z <= r; z++)
                            for (int k = Top(c + new Vector2Int(x, z)); k >= 0; k = _over[k])
                            {
                                Vector3 d = _at[k] - p;
                                d.y *= 2f;
                                if (!_main[k] || d.sqrMagnitude >= best) continue;
                                best = d.sqrMagnitude;
                                near = k;
                            }
                    if (near >= 0) at.Add(near);
                }
                return at;
            }

            private void Unlink(int a, int b)
            {
                _by[a].RemoveAll(q => q.Key == b);
                _by[b].RemoveAll(q => q.Key == a);
            }

            /// <summary>A new spot at this place; everything it's now the nearest spot to, in a straight walk, is its surroundings.</summary>
            private int Spot(int i)
            {
                int s = spots.Count, r = Mathf.CeilToInt(SpotReach / cell);
                spots.Add(_at[i]);
                _spotAt.Add(i);
                _by.Add(new List<KeyValuePair<int, float>>());
                for (int x = -r; x <= r; x++)
                    for (int z = -r; z <= r; z++)
                        for (int k = Top(_key[i] + new Vector2Int(x, z)); k >= 0; k = _over[k])
                        {
                            if (!_main[k]) continue;
                            float d = (_at[k] - _at[i]).magnitude;
                            if (d > SpotReach || d >= _coverFar[k] || !Straight(i, k)) continue;
                            _cover[k] = s;
                            _coverFar[k] = d;
                            _via[k] = -1;
                        }
                return s;
            }

            private int _asked;

            /// <summary>Is it only a few steps from here to somewhere with a spot in reach?</summary>
            private bool AlmostThere(int i)
            {
                int stamp = ++_asked, steps = Mathf.RoundToInt(NearEnough / cell) * (_road[i] == RoadMap.Off ? 2 : 1);
                var now = new List<int> { i };
                _mark[i] = stamp;
                for (int s = 0; s < steps && now.Count > 0; s++)
                {
                    var then = new List<int>();
                    foreach (int k in now)
                        for (int d = 0; d < 4; d++)
                        {
                            int j = Side(k, d);
                            if (j < 0 || _mark[j] == stamp) continue;
                            if (_cover[j] >= 0) return true;
                            _mark[j] = stamp;
                            then.Add(j);
                        }
                    now = then;
                }
                return false;
            }

            private void Link(int a, int b)
            {
                if (a == b || _by[a].Any(q => q.Key == b)) return;
                float d = (spots[a] - spots[b]).magnitude, sum = 0f;
                var line = Line(_spotAt[a], _spotAt[b]) ?? new List<int> { _spotAt[a], _spotAt[b] };
                foreach (int i in line) sum += RoadMap.Counts[_road[i]];
                d *= sum / line.Count;
                _by[a].Add(new KeyValuePair<int, float>(b, d));
                _by[b].Add(new KeyValuePair<int, float>(a, d));
            }

            /// <summary>The places on a straight line from one to another, if you can walk along it from square to square (null: you can't).</summary>
            private List<int> Line(int i, int j)
            {
                Vector2Int w = _key[j] - _key[i];
                int ax = Mathf.Abs(w.x), az = Mathf.Abs(w.y), x = 0, z = 0, dx = w.x > 0 ? 0 : 1, dz = w.y > 0 ? 2 : 3;
                var line = new List<int> { i };
                for (int n = ax + az; n > 0; n--)
                {
                    if ((1 + 2 * x) * az < (1 + 2 * z) * ax) { x++; i = Side(i, dx); }
                    else { z++; i = Side(i, dz); }
                    if (i < 0) return null;
                    line.Add(i);
                }
                return i == j ? line : null;
            }

            private bool Straight(int i, int j)
            {
                Vector2Int w = _key[j] - _key[i];
                int ax = Mathf.Abs(w.x), az = Mathf.Abs(w.y), x = 0, z = 0, dx = w.x > 0 ? 0 : 1, dz = w.y > 0 ? 2 : 3;
                for (int n = ax + az; n > 0; n--)
                {
                    if ((1 + 2 * x) * az < (1 + 2 * z) * ax) { x++; i = Side(i, dx); }
                    else { z++; i = Side(i, dz); }
                    if (i < 0) return false;
                }
                return i == j;
            }

            /// <summary>Walks from one spot straight to the other, a hand's breadth at a time, and says whether it could.</summary>
            private bool Paced(Vector3 a, Vector3 b)
            {
                float far = new Vector2(b.x - a.x, b.z - a.z).magnitude, y = a.y;
                int n = Mathf.Max(1, Mathf.CeilToInt(far / 0.2f));
                for (int i = 1; i <= n; i++)
                {
                    Vector3 q = Vector3.Lerp(a, b, (float)i / n);
                    float f = floor(new Vector3(q.x, y, q.z), MostStep, MostStep + 0.05f);
                    if (float.IsNaN(f)) return false;
                    y = q.y = f;
                    if (blocked(q)) return false;
                }
                return Mathf.Abs(y - b.y) < 0.4f;
            }

            /// <summary>...and could it have done so a step to the left or to the right as well (not along the edge of the stairs, or a wall)?</summary>
            private bool Wide(Vector3 a, Vector3 b)
            {
                Vector3 side = new Vector3(b.z - a.z, 0f, a.x - b.x).normalized * 0.3f;
                return Paced(a + side, b + side) && Paced(a - side, b - side);
            }

            /// <summary>How far it is from one spot to another by the links there are (looked for no further than so far).</summary>
            private float Along(int from, int to, float most)
            {
                var far = new Dictionary<int, float> { { from, 0f } };
                var open = new List<int> { from };
                while (open.Count > 0)
                {
                    int best = 0;
                    for (int k = 1; k < open.Count; k++) if (far[open[k]] < far[open[best]]) best = k;
                    int s = open[best];
                    open.RemoveAt(best);
                    if (s == to) return far[s];
                    foreach (var l in _by[s])
                    {
                        float d = far[s] + l.Value, had;
                        if (d > most || far.TryGetValue(l.Key, out had) && had <= d) continue;
                        far[l.Key] = d;
                        if (!open.Contains(l.Key)) open.Add(l.Key);
                    }
                }
                return float.MaxValue;
            }

            /// <summary>The places from its spot to this one: straight to where that's in reach, then step by step.</summary>
            private List<int> Reach(int i, out int spot)
            {
                var steps = new List<int>();
                while (_via[i] >= 0) { steps.Add(i); i = _via[i]; }
                steps.Reverse();
                spot = _cover[i];
                var line = Line(_spotAt[spot], i) ?? new List<int> { _spotAt[spot], i };
                line.AddRange(steps);
                return line;
            }

            /// <summary>A way between two spots over the doorstep between their surroundings (two places next to each other), with as few new spots as it takes.</summary>
            private void Join(int i, int j)
            {
                int from, to, at = 0;
                var path = Reach(i, out from);
                var on = Reach(j, out to);
                on.Reverse();
                path.AddRange(on);
                while (at < path.Count - 1)
                {
                    int next = path.Count - 1;
                    while (next > at + 1 && !(Straight(path[at], path[next]) && Paced(_at[path[at]], _at[path[next]]))) next--;
                    int s = next == path.Count - 1 ? to : Spot(path[next]);
                    Link(from, s);
                    from = s;
                    at = next;
                }
            }
        }
    }
}
