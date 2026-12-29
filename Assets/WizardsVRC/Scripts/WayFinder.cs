using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// Knows the ways: how to get from where you stand to a place on foot, along the road, up the stairs and over the bridges.
    /// The builder fills in a few hundred "spots" per zone (WizardsVRCSceneBuilder.Ways.cs), most of them down the middle of
    /// its roads, and which of them you can walk between in a straight line. When there's a new place to go, the best way from
    /// every spot of its zone to it is worked out, a little every frame; after that it only takes a look at the spots around
    /// you to say where to walk next.
    /// Purely local. The quest guide's arrow and lights follow it, and the book's map draws it.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class WayFinder : UdonSharpBehaviour
    {
        /// <summary>The most spots a way ahead is given with (<see cref="route"/>).</summary>
        public const int ROUTE = 48;
        private const float FAR = 1e9f;
        private const int LOOKED_AT = 24;
        // The furthest a spot may be to walk straight to (a little more than any two linked ones are apart).
        private const float SIGHT = 18f;
        // What can be in the way: everything solid but players, pick-ups, UI and walk-through layers.
        private const int Solid = ~((1 << 2) | (1 << 5) | (1 << 9) | (1 << 10) | (1 << 12) | (1 << 13) | (1 << 17) | (1 << 18));

        [Header("Filled by the builder: every zone's spots (from west to east), and the straight walks between them")]
        public Vector3[] spots;
        [Tooltip("Where each spot's links start in 'links' (one more entry than there are spots).")]
        public int[] linkFrom;
        public int[] links;
        [Tooltip("How long each link counts for (m): as long as it is on the road, more off it, so the way keeps to the road.")]
        public float[] linkLong;
        [Tooltip("Where each zone's spots start (one more entry than there are zones), and the box the zone lies in.")]
        public int[] zoneFrom;
        public Vector3[] zoneMin;
        public Vector3[] zoneMax;
        [Tooltip("Per zone: has it roads to keep to? Then no cutting corners over the grass, even where you could.")]
        public bool[] zoneRoads;

        [Tooltip("How many spots are looked at in a frame while a new way is worked out.")]
        public int perFrame = 80;

        // ---- what Lead finds
        /// <summary>Where to walk to next, in a straight line.</summary>
        [HideInInspector] public Vector3 aim;
        /// <summary>How far it still is, along the way (m).</summary>
        [HideInInspector] public float left;
        /// <summary>The way ahead: route[0] is where to walk next, the last of routeCount is the place itself.</summary>
        [HideInInspector] public Vector3[] route = new Vector3[ROUTE];
        [HideInInspector] public int routeCount;

        // The way to the goal from every spot of its zone: how long it counts for, how far it really is, and which spot comes
        // next (-1: the goal itself).
        private float[] _dist;
        private float[] _far;
        private int[] _next;
        private int[] _queue;
        private bool[] _waiting;
        private int _size;
        private int _first;
        private int _head;
        private int _tail;
        private int _count;
        private bool _busy;
        private bool _known;
        private int _zone = -1;
        private bool _roads;
        private Vector3 _goal;

        // The walk you're on: the spot you're making for (-1: none yet), where you set out for it, and whether it's the last one
        // and you're on the stretch from there to the goal itself.
        private int _on = -1;
        private Vector3 _legFrom;
        private bool _last;
        // How near you've come to it, and since when no nearer; till then only from spot to spot, no short cuts.
        private float _nearest;
        private Vector3 _lastAt;
        private float _roamed;
        private float _careful = -1f;
        private int _shun = -1;

        private int _near = -1;
        private int[] _seen = new int[LOOKED_AT];
        private float[] _total = new float[LOOKED_AT];
        private int _seenCount;

        /// <summary>Are you on the last stretch, straight up to the goal?</summary>
        public bool IsLast() { return routeCount <= 1; }

        /// <summary>Is a new way still being worked out? (It takes a second at most.)</summary>
        public bool IsBusy() { return _busy; }

        private int Zones() { return zoneFrom == null || zoneMin == null || zoneMax == null ? 0 : Mathf.Min(zoneFrom.Length - 1, Mathf.Min(zoneMin.Length, zoneMax.Length)); }

        private bool InZone(int z, Vector3 p)
        {
            Vector3 a = zoneMin[z], b = zoneMax[z];
            return p.x >= a.x && p.x <= b.x && p.z >= a.z && p.z <= b.z && p.y >= a.y && p.y <= b.y;
        }

        /// <summary>
        /// The way from here to there. True: aim, left and route say how to go. False: there's no known way (not the same zone, or
        /// nothing laid out here), or not yet (IsBusy).
        /// </summary>
        public bool Lead(Vector3 from, Vector3 to)
        {
            if (spots == null || spots.Length == 0) return false;
            if (!_known || (to - _goal).sqrMagnitude > 1f) SetGoal(to);
            if (_zone < 0 || !InZone(_zone, from)) { _on = -1; return false; }

            // The goal itself, if you can walk straight up to it.
            float straight = Vector3.Distance(from, to);
            if (straight < 14f && CanWalk(from, to, 1.3f)) return Straight(from, to);
            if (_busy) return false;
            // Once on the way, it's from one spot to the next, never back again, unless you've strayed off it.
            if (_on >= 0 && (_dist[_on - _first] >= FAR || Astray(from, _last ? to : spots[_on]))) _on = -1;
            if (_on < 0)
            {
                _on = Pick(from);
                if (_on < 0) return false;
                Leg(from, from);
            }
            for (int guard = 0; guard < 4 && !_last; guard++)
            {
                int next = _next[_on - _first];
                Vector3 there = next >= 0 ? spots[next] : to;
                bool at = At(from, spots[_on]);
                if (at || Between(from, spots[_on], there)) Leg(spots[_on], from);
                else if (Time.time > _careful && guard == 0 && Vector3.Distance(from, there) < SIGHT && MayCut(from, spots[_on], there) && CanWalk(from, there, next < 0 ? 1.3f : 0f)) Leg(from, from);
                else break;
                if (next >= 0) _on = next;
                else _last = true;
            }
            if (_last) return Straight(from, to);
            aim = spots[_on];
            float d = Vector3.Distance(from, aim);
            left = d + _far[_on - _first];
            // Walking about but getting no nearer (something's in the way of a short cut)? Then the long way round, spot by spot.
            _roamed += Vector3.Distance(from, _lastAt);
            _lastAt = from;
            if (d < _nearest - 0.5f) { _nearest = d; _roamed = 0f; }
            else if (_roamed > 5f && Time.time > _careful)
            {
                _careful = Time.time + 10f;
                _shun = _on;
                _on = Pick(from);
                if (_on < 0) return false;
                Leg(from, from);
                aim = spots[_on];
            }
            routeCount = 0;
            int s = _on;
            while (s >= 0 && routeCount < ROUTE - 1)
            {
                route[routeCount] = spots[s];
                routeCount++;
                s = _next[s - _first];
            }
            route[routeCount] = to;
            routeCount++;
            return true;
        }

        private bool Straight(Vector3 from, Vector3 to)
        {
            aim = to;
            left = Vector3.Distance(from, to);
            route[0] = to;
            routeCount = 1;
            return true;
        }

        private void Leg(Vector3 start, Vector3 from)
        {
            _legFrom = start;
            _last = false;
            _nearest = FAR;
            _roamed = 0f;
            _lastAt = from;
        }

        /// <summary>Is somebody here as good as on that spot?</summary>
        private bool At(Vector3 p, Vector3 spot)
        {
            Vector3 d = spot - p;
            return Mathf.Abs(d.y) < 1f && d.x * d.x + d.z * d.z < 0.4f;
        }

        /// <summary>Have you strayed from the walk between where you set out and there (by more than a few metres)?</summary>
        private bool Astray(Vector3 p, Vector3 there)
        {
            Vector3 d = there - _legFrom;
            float long2 = d.x * d.x + d.z * d.z;
            float t = long2 > 0.01f ? Mathf.Clamp01(((p.x - _legFrom.x) * d.x + (p.z - _legFrom.z) * d.z) / long2) : 0f;
            Vector3 off = p - (_legFrom + d * t);
            return Mathf.Abs(off.y) > 3f || off.x * off.x + off.z * off.z > 12f;
        }

        /// <summary>
        /// Of the spots around you, the one the best way goes by that you can walk straight to. If the first few of those won't
        /// do, the nearest you can walk to; if there's none, the nearest you can at least see, on about your own level (the last
        /// few steps round whatever's in the way are for you to find), or simply the nearest. -1: the way hasn't been worked out
        /// this far.
        /// </summary>
        private int Pick(Vector3 from)
        {
            LookAround(from);
            bool careful = Time.time < _careful;
            // (Careful: not the one you couldn't get to, nor by one that only leads there.)
            if (careful) for (int k = 0; k < _seenCount; k++) if (_seen[k] == _shun || (_shun >= 0 && _next[_seen[k] - _first] == _shun)) _total[k] = FAR;
            for (int look = 0; look < 6; look++)
            {
                int pick = -1;
                for (int k = 0; k < _seenCount; k++) if (_total[k] < FAR && (pick < 0 || _total[k] < _total[pick])) pick = k;
                if (pick < 0) break;
                if (CanWalk(from, spots[_seen[pick]], 0f)) return _seen[pick];
                _total[pick] = FAR;
            }
            for (int k = 0; k < _seenCount; k++) if (_dist[_seen[k] - _first] < FAR && !(careful && _seen[k] == _shun) && CanWalk(from, spots[_seen[k]], 0f)) return _seen[k];
            RaycastHit hit;
            for (int k = 0; k < _seenCount; k++)
            {
                if (_dist[_seen[k] - _first] >= FAR || (careful && _seen[k] == _shun)) continue;
                Vector3 line = spots[_seen[k]] - from;
                if (Mathf.Abs(line.y) < 0.7f + 0.5f * new Vector2(line.x, line.z).magnitude &&
                    !Physics.Raycast(from + Vector3.up * 1.3f, line, out hit, line.magnitude, Solid, QueryTriggerInteraction.Ignore)) return _seen[k];
            }
            return _near >= 0 && _dist[_near - _first] < FAR ? _near : -1;
        }

        /// <summary>
        /// Straight on to the spot after the next one? Where there are roads, only once you're past the corner, or if you'd hardly
        /// leave the middle of the road (or no more than you have already).
        /// </summary>
        private bool MayCut(Vector3 p, Vector3 corner, Vector3 there)
        {
            if (!_roads) return true;
            Vector3 on = there - corner;
            Vector3 d = p - corner;
            if (on.x * d.x + on.z * d.z > 0f) return true;
            return Beside(corner, p, there) < Mathf.Max(2.2f, Beside(p, _legFrom, corner) + 0.5f);
        }

        /// <summary>How far a point is from the straight walk from a to b, seen from above.</summary>
        private float Beside(Vector3 p, Vector3 a, Vector3 b)
        {
            Vector3 d = b - a;
            float long2 = d.x * d.x + d.z * d.z;
            float t = long2 > 0.01f ? Mathf.Clamp01(((p.x - a.x) * d.x + (p.z - a.z) * d.z) / long2) : 0f;
            return new Vector2(p.x - a.x - d.x * t, p.z - a.z - d.z * t).magnitude;
        }

        /// <summary>Is somebody here on the straight walk from a to b (give or take a step)?</summary>
        private bool Between(Vector3 p, Vector3 a, Vector3 b)
        {
            Vector3 d = b - a;
            float long2 = d.x * d.x + d.z * d.z;
            float t = long2 > 0.01f ? Mathf.Clamp01(((p.x - a.x) * d.x + (p.z - a.z) * d.z) / long2) : 0f;
            Vector3 off = p - (a + d * t);
            return Mathf.Abs(off.y) < 1f && off.x * off.x + off.z * off.z < 0.4f;
        }

        // ------------------------------------------------------------------ the spots around you

        /// <summary>The spots about here, and how far it is to the goal by each: _seen, _total. _near is the nearest.</summary>
        private void LookAround(Vector3 p)
        {
            int end = zoneFrom[_zone + 1];
            Around(p, _first, end);
            _near = _seenCount > 0 ? _seen[0] : Nearest(p, _first, end);
            // (On the roads, a walk over to a spot further along counts for more than one to the road next to you.)
            for (int k = 0; k < _seenCount; k++) _total[k] = _dist[_seen[k] - _first] < FAR ? _dist[_seen[k] - _first] + Vector3.Distance(p, spots[_seen[k]]) * (_roads ? 1.5f : 1f) : FAR;
        }

        /// <summary>The nearest of the spots in [from, end) to a place, up to LOOKED_AT of them, nearest first: _seen, and how far each is (up and down counting three times): _total.</summary>
        private void Around(Vector3 p, int from, int end)
        {
            _seenCount = 0;
            // (They lie from west to east, so only a strip of the zone has to be gone through.)
            for (int s = FirstEastOf(p.x - SIGHT, from, end); s < end; s++)
            {
                Vector3 d = spots[s] - p;
                if (d.x > SIGHT) break;
                if (Mathf.Abs(d.z) > SIGHT) continue;
                d.y *= 3f;
                float m = d.magnitude;
                if (m > SIGHT || (_seenCount == LOOKED_AT && m >= _total[LOOKED_AT - 1])) continue;
                int k = _seenCount < LOOKED_AT ? _seenCount : LOOKED_AT - 1;
                while (k > 0 && _total[k - 1] > m)
                {
                    _total[k] = _total[k - 1];
                    _seen[k] = _seen[k - 1];
                    k--;
                }
                _total[k] = m;
                _seen[k] = s;
                if (_seenCount < LOOKED_AT) _seenCount++;
            }
        }

        /// <summary>The first of the spots in [from, end) that isn't west of x.</summary>
        private int FirstEastOf(float x, int from, int end)
        {
            while (from < end)
            {
                int half = (from + end) / 2;
                if (spots[half].x < x) from = half + 1;
                else end = half;
            }
            return from;
        }

        /// <summary>How far a spot is, up and down counting three times (the floor above is a long way off).</summary>
        private float Apart(Vector3 p, int s)
        {
            Vector3 d = spots[s] - p;
            d.y *= 3f;
            return d.magnitude;
        }

        private int Nearest(Vector3 p, int from, int end)
        {
            int best = -1;
            float least = FAR;
            for (int s = from; s < end; s++)
            {
                Vector3 d = spots[s] - p;
                d.y *= 3f;
                float m = d.sqrMagnitude;
                if (m < least) { least = m; best = s; }
            }
            return best;
        }

        /// <summary>
        /// Can you walk straight from here to there: pace by pace a floor that goes up and down no steeper than stairs do, and
        /// room for somebody from their knees to the top of their head? (slack: how near the end something may stand, e.g. the
        /// person you're looking for.)
        /// </summary>
        private bool CanWalk(Vector3 from, Vector3 to, float slack)
        {
            Vector3 d = to - from;
            float up = d.y;
            d.y = 0f;
            float far = d.magnitude;
            if (Mathf.Abs(up) > far + 1.6f) return false;
            d = d.normalized;
            far -= slack;
            if (far < 0.3f) return true;
            int paces = Mathf.CeilToInt(far / 0.35f);
            float pace = far / paces;
            Vector3 foot = from;
            Vector3 begun = from;
            RaycastHit hit;
            for (int i = 1; i <= paces; i++)
            {
                Vector3 q = from + d * (pace * i);
                q.y = foot.y + 0.9f;
                if (!Physics.Raycast(q, Vector3.down, out hit, 1.35f, Solid, QueryTriggerInteraction.Ignore)) return false;
                q.y = hit.point.y;
                if (Mathf.Abs(q.y - foot.y) > 0.38f) return false;
                foot = q;
                // Every few paces: would they have fitted through?
                if (i % 4 != 0 && i != paces) continue;
                if (!Fits(begun, foot)) return false;
                begun = foot;
            }
            return Mathf.Abs(to.y - foot.y) < 1.7f;
        }

        /// <summary>Nothing between the knees and the top of the head of somebody going straight from here to there?</summary>
        private bool Fits(Vector3 from, Vector3 to)
        {
            Vector3 line = to - from;
            float far = line.magnitude;
            RaycastHit hit;
            for (int k = 0; k < 3; k++)
                if (Physics.SphereCast(from + Vector3.up * (0.62f + 0.33f * k), 0.17f, line, out hit, far, Solid, QueryTriggerInteraction.Ignore)) return false;
            return true;
        }

        // ------------------------------------------------------------------ working a way out

        private void SetGoal(Vector3 to)
        {
            _known = true;
            _goal = to;
            _on = -1;
            _busy = false;
            _near = -1;
            // Whose ways it's on: the zone with the nearest spot to it (none: a tower or a room, with nothing to lose your way in).
            _zone = -1;
            int goalSpot = -1;
            for (int z = 0; z < Zones(); z++)
            {
                if (!InZone(z, to)) continue;
                Around(to, zoneFrom[z], zoneFrom[z + 1]);
                int s = _seenCount > 0 ? _seen[0] : Nearest(to, zoneFrom[z], zoneFrom[z + 1]);
                if (s < 0 || (goalSpot >= 0 && Apart(to, s) >= Apart(to, goalSpot))) continue;
                goalSpot = s;
                _zone = z;
            }
            if (_zone < 0) return;
            _first = zoneFrom[_zone];
            _roads = zoneRoads != null && _zone < zoneRoads.Length && zoneRoads[_zone];
            int end = zoneFrom[_zone + 1];
            _size = end - _first;
            if (_dist == null || _dist.Length < _size)
            {
                int most = _size;
                for (int z = 0; z < Zones(); z++) most = Mathf.Max(most, zoneFrom[z + 1] - zoneFrom[z]);
                _dist = new float[most];
                _far = new float[most];
                _next = new int[most];
                _queue = new int[most + 1];
                _waiting = new bool[most];
            }
            for (int i = 0; i < _size; i++)
            {
                _dist[i] = FAR;
                _next[i] = -1;
                _waiting[i] = false;
            }
            _head = 0;
            _tail = 0;
            _count = 0;
            // The last stretch: from every spot about the goal that you can walk straight to it from (or else the nearest).
            Around(to, _first, end);
            for (int k = 0; k < _seenCount; k++)
                if (_total[k] < 13f && CanWalk(spots[_seen[k]], to, 1.3f)) PushLast(_seen[k], to);
            if (_count == 0) PushLast(goalSpot, to);
            _busy = true;
        }

        private void PushLast(int s, Vector3 to)
        {
            float d = Vector3.Distance(spots[s], to);
            Push(s - _first, _roads ? d * 1.5f : d, d, -1);
        }

        private void Push(int i, float d, float far, int next)
        {
            _dist[i] = d;
            _far[i] = far;
            _next[i] = next;
            if (_waiting[i]) return;
            _waiting[i] = true;
            // (Those nearer the goal than the next in line jump the queue: far fewer have to be gone over again.)
            if (_count > 0 && d < _dist[_queue[_head]])
            {
                _head = (_head + _queue.Length - 1) % _queue.Length;
                _queue[_head] = i;
            }
            else
            {
                _queue[_tail] = i;
                _tail = (_tail + 1) % _queue.Length;
            }
            _count++;
        }

        private void Update()
        {
            if (!_busy) return;
            int many = Mathf.RoundToInt(perFrame * Mathf.Clamp(Time.deltaTime * 60f, 1f, 3f));
            for (int k = 0; k < many && _count > 0; k++)
            {
                int i = _queue[_head];
                _head = (_head + 1) % _queue.Length;
                _count--;
                _waiting[i] = false;
                int s = i + _first;
                float d = _dist[i];
                int end = linkFrom[s + 1];
                for (int e = linkFrom[s]; e < end; e++)
                {
                    float o = d + linkLong[e];
                    int j = links[e] - _first;
                    if (o < _dist[j]) Push(j, o, _far[i] + Vector3.Distance(spots[s], spots[j + _first]), s);
                }
            }
            if (_count == 0) _busy = false;
        }
    }
}
