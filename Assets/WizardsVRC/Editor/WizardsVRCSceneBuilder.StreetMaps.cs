using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The book's map of a street laid out on paper (WizardsVRCSceneBuilder.Streets.cs): the same storybook drawing the other maps
    /// get (WizardsVRCSceneBuilder.Maps.cs), but of the street as it is: its winding roads, terraces and stairs at their own heights,
    /// every house where it stands and turned the way it's turned, trees, bridges and the boss's tower. All of it comes with the paper.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>One thing drawn on a street's map, and how far back it stands.</summary>
        private sealed class StreetThing
        {
            public char kind;           // h house, t tree, b bridge, k tower
            public float key, x, z, y, yaw, w, d, h;
            public Color colour;
            public List<Vector3> line;
        }

        private static List<StreetThing> StreetThings(StreetMap paper)
        {
            var list = new List<StreetThing>();
            foreach (var f in paper.things)
            {
                float glow;
                var o = new StreetThing { kind = f[1][0] };
                if (o.kind == 'b')
                {
                    // b|width|x,y,z/x,y,z/...
                    o.w = HubNum(f[2]);
                    o.line = StreetMap.PathOf(f[3]);
                    if (o.line.Count < 2) continue;
                    Vector3 mid = o.line[o.line.Count / 2];
                    o.x = mid.x;
                    o.z = mid.z;
                    o.y = mid.y;
                }
                else
                {
                    // h|x|z|y|yaw|width|depth|height|roof, t|x|z|y|size|leaves, k|x|z|y|radius|height|roof
                    o.x = HubNum(f[2]);
                    o.z = HubNum(f[3]);
                    o.y = HubNum(f[4]);
                    if (o.kind == 'h') { o.yaw = HubNum(f[5]); o.w = HubNum(f[6]); o.d = HubNum(f[7]); o.h = HubNum(f[8]); o.colour = HubHue(f[9], out glow); }
                    else if (o.kind == 't') { o.w = HubNum(f[5]); o.colour = HubHue(f[6], out glow); }
                    else { o.w = HubNum(f[5]); o.h = HubNum(f[6]); o.colour = HubHue(f[7], out glow); }
                }
                list.Add(o);
            }
            return list;
        }

        private static MapCanvas RenderStreetIso(ZoneDefinition z, ZoneGrid g, int W, int H, float fillX, float fillY, float centreY, bool rock, out MapProj proj)
        {
            const int S = 2;
            int gw = g.width, gh = g.height;
            var pj = new MapProj { cell = g.cell, step = g.step, stepMap = g.step * 1.5f, minL = g.minLevel, gw = gw, gh = gh, soil = 9f };
            float under = rock ? g.cell * Mathf.Min(gw, gh) * 0.6f : 0f;
            var things = StreetThings(g.Paper);
            System.Func<int, int, bool> On = (x, y) => x >= 0 && y >= 0 && x < gw && y < gh && g.At(x, y) != ' ';
            System.Func<int, int, float> Hc = (x, y) => (g.Level(x, y) - g.minLevel) * pj.stepMap;
            System.Func<float, float> High = y => (y / g.step - g.minLevel) * pj.stepMap;

            // ---- fit: only what's there counts
            pj.ox = 0f; pj.oy = 0f; pj.sc = 1f;
            float minX = float.MaxValue, maxX = float.MinValue, minY = float.MaxValue, maxY = float.MinValue;
            System.Action<Vector2> Take = p => { minX = Mathf.Min(minX, p.x); maxX = Mathf.Max(maxX, p.x); minY = Mathf.Min(minY, p.y); maxY = Mathf.Max(maxY, p.y); };
            Vector2 mid = Vector2.zero;
            int count = 0;
            for (int y = 0; y < gh; y++)
                for (int x = 0; x < gw; x++)
                {
                    if (!On(x, y)) continue;
                    Take(pj.P(x, y, Hc(x, y)));
                    Take(pj.P(x + 1, y + 1, -pj.soil));
                    Take(pj.P(x + 1, y, Hc(x, y)));
                    Take(pj.P(x, y + 1, Hc(x, y)));
                    mid += new Vector2(x + 0.5f, y + 0.5f);
                    count++;
                }
            mid /= Mathf.Max(1, count);
            System.Func<float, float, Vector2> G = (x, zz) => new Vector2(x / g.cell + gw * 0.5f, gh * 0.5f - zz / g.cell);
            things.RemoveAll(o => { Vector2 c = G(o.x, o.z); return !On(Mathf.FloorToInt(c.x), Mathf.FloorToInt(c.y)); });          // (past the map's edge)
            foreach (var o in things)
                if (o.kind == 'h' || o.kind == 'k') { Vector2 c = G(o.x, o.z); Take(pj.P(c.x, c.y, High(o.y) + o.h + 6f)); }
            if (rock) maxY = Mathf.Max(maxY, pj.P(mid.x, mid.y, -pj.soil - under).y);
            pj.sc = Mathf.Min(W * fillX / Mathf.Max(1f, maxX - minX), H * fillY / Mathf.Max(1f, maxY - minY));
            pj.ox = W * 0.5f - (maxX + minX) * 0.5f * pj.sc;
            pj.oy = H * centreY - (maxY + minY) * 0.5f * pj.sc;
            proj = pj;

            var cv = new MapCanvas(W * S, H * S);
            System.Func<float, float, float, Vector2> Q = (gx, gy, hh) => pj.P(gx, gy, hh) * S;
            float lw = rock ? 1f : 1.6f, px = pj.sc * S / g.cell;           // px: a metre, at the supersampled size

            // ---- palette from the zone's colours, at storybook brightness
            Color32 grass = MapTone(z.grassColor, 0.5f, 0.7f, 0.3f), road = MapTone(z.roadColor, 0.16f, 0.82f, -1f), walk = MapTone(z.roadColor, 0.1f, 0.93f, -1f);
            Color32 wall = MapTone(z.buildingColor, 0.1f, 0.9f, -1f), water = new Color32(104, 168, 232, 255), cliff = new Color32(198, 132, 74, 255), glass = new Color32(252, 214, 110, 255);
            bool desert = IsDesert(z), dark = z.world >= 3;
            if (desert) grass = MapTone(new Color(0.85f, 0.7f, 0.45f), 0.38f, 0.86f, -1f);
            if (dark) { grass = MapTone(new Color(0.5f, 0.42f, 0.36f), 0.3f, 0.6f, -1f); cliff = new Color32(150, 104, 76, 255); }

            // ---- the rock under it, where it floats (the world maps)
            if (rock)
            {
                Vector2 tip = Q(mid.x, mid.y, -pj.soil - under);
                var cols = new[] { new Color32(150, 96, 56, 255), new Color32(124, 78, 46, 255), new Color32(170, 112, 66, 255), new Color32(110, 68, 40, 255) };
                int n = 0;
                for (int s = 0; s <= gw + gh - 2; s++)
                    for (int y = 0; y < gh; y++)
                    {
                        int x = s - y;
                        if (!On(x, y) || On(x + 1, y) && On(x, y + 1)) continue;
                        if (n++ % 5 != 0) continue;
                        Vector2 a = Q(x, y + 1, -pj.soil), b = Q(x + 1, y, -pj.soil), m = (a + b) * 0.5f, side = (b - a) * 3f;
                        Vector2 spike = m + (tip - m) * (0.45f + 0.5f * MapHash(x, y, 7));
                        cv.FillPoly(new[] { m - side, m + side, spike }, cols[n / 5 % 4]);
                    }
            }

            // ---- its ground, back to front, and what stands on it
            foreach (var o in things) { Vector2 c = G(o.x, o.z); o.key = c.x + c.y; }
            things.Sort((a, b) => a.key.CompareTo(b.key));
            int next = 0;
            for (int s = 0; s <= gw + gh - 2; s++)
            {
                for (int y = 0; y < gh; y++)
                {
                    int x = s - y;
                    if (!On(x, y)) continue;
                    char ch = g.At(x, y);
                    bool wet = ch == '~', wild = ch == '#', paved = ch == ',' || !wet && !wild && ch != '.' && ch != 'S' && !ZoneGrid.IsRingDigit(ch) && !ZoneGrid.IsPatrolLetter(ch);
                    float h = Hc(x, y);
                    for (int f = 0; f < 2; f++)
                    {
                        int nx = f == 0 ? x + 1 : x, ny = f == 0 ? y : y + 1;
                        bool edge = !On(nx, ny);
                        float nh = edge ? -pj.soil : Hc(nx, ny);
                        if (nh >= h - 0.01f) continue;
                        Vector2[] face = f == 0
                            ? new[] { Q(x + 1, y, h), Q(x + 1, y + 1, h), Q(x + 1, y + 1, nh), Q(x + 1, y, nh) }
                            : new[] { Q(x, y + 1, h), Q(x + 1, y + 1, h), Q(x + 1, y + 1, nh), Q(x, y + 1, nh) };
                        Color32 stone = wild ? cliff : Shade(wall, 0.86f);
                        cv.FillPoly(face, f == 0 ? Shade(stone, 0.78f) : stone);
                        if (h - nh > 0.4f) cv.Line(face[0], face[1], S, Shade(stone, 0.6f));
                    }
                    cv.FillPoly(new[] { Q(x, y, h), Q(x + 1, y, h), Q(x + 1, y + 1, h), Q(x, y + 1, h) }, wet ? water : wild ? Shade(grass, 0.94f + 0.1f * MapHash(x / 3, y / 3, 5)) : paved ? walk : road);
                    if (wet && MapHash(x, y, 1) < 0.1f) cv.Line(Q(x + 0.2f, y + 0.5f, h), Q(x + 1.4f, y - 0.2f, h), S, new Color32(210, 235, 255, 255));
                }
                for (; next < things.Count && things[next].key <= s + 1.5f; next++) DrawStreetThing(cv, things[next], Q, G, High, px, lw, wall, glass, walk, desert);
            }
            for (; next < things.Count; next++) DrawStreetThing(cv, things[next], Q, G, High, px, lw, wall, glass, walk, desert);
            return cv.Downsample(S);
        }

        private static void DrawStreetThing(MapCanvas cv, StreetThing o, System.Func<float, float, float, Vector2> Q, System.Func<float, float, Vector2> G, System.Func<float, float> High,
            float px, float lw, Color32 wall, Color32 glass, Color32 walk, bool desert)
        {
            System.Func<float, float, float, Vector2> At = (x, z, h) => { Vector2 c = G(x, z); return Q(c.x, c.y, h); };
            float ground = High(o.y);
            if (o.kind == 'h')
            {
                // A house as it stands: the two of its walls you see, and a roof with its ridge along the long side.
                float a = o.yaw * Mathf.Deg2Rad;
                Vector2 f = new Vector2(Mathf.Sin(a), Mathf.Cos(a)), r = new Vector2(f.y, -f.x), m = new Vector2(o.x, o.z);
                float hw = o.w * 0.5f - 0.15f, hd = o.d * 0.5f - 0.15f, top = ground + o.h;
                var c = new[] { m + r * hw + f * hd, m + r * hw - f * hd, m - r * hw - f * hd, m - r * hw + f * hd };
                for (int i = 0; i < 4; i++)
                {
                    Vector2 p = c[i], q = c[(i + 1) % 4], n = (p + q) * 0.5f - m;
                    float shown = n.normalized.x - n.normalized.y;                // (you look from the south-east)
                    if (shown < 0.05f) continue;
                    Color32 w = Shade(wall, n.x > -n.y ? 0.8f : 1f);
                    cv.Poly(new[] { At(p.x, p.y, ground), At(q.x, q.y, ground), At(q.x, q.y, top), At(p.x, p.y, top) }, w, MapInk, lw * 0.5f);
                    float u = px * 0.55f;
                    for (int k = 0; k < 2; k++)
                    {
                        Vector2 e = Vector2.Lerp(p, q, k == 0 ? 0.3f : 0.7f), t = (q - p).normalized;
                        Vector2 b0 = At(e.x - t.x * 0.8f, e.y - t.y * 0.8f, ground + o.h * 0.42f), b1 = At(e.x + t.x * 0.8f, e.y + t.y * 0.8f, ground + o.h * 0.42f);
                        cv.FillPoly(new[] { b0, b1, b1 + Vector2.down * u * 3.2f, b0 + Vector2.down * u * 3.2f }, glass);
                    }
                }
                Color32 rf = MapTone(o.colour, 0.62f, 0.76f, 0.02f);
                if (desert) { cv.Poly(new[] { At(c[0].x, c[0].y, top), At(c[1].x, c[1].y, top), At(c[2].x, c[2].y, top), At(c[3].x, c[3].y, top) }, Shade(rf, 1.05f), MapInk, lw * 0.5f); return; }
                Vector2 along = o.w >= o.d ? r : f;
                float half = Mathf.Max(hw, hd), rise = Mathf.Min(hw, hd) * 0.95f;
                Vector2 r0 = m + along * half * 0.86f, r1 = m - along * half * 0.86f;
                Vector2 R0 = At(r0.x, r0.y, top + rise), R1 = At(r1.x, r1.y, top + rise);
                var slopes = new List<KeyValuePair<float, int>>();
                for (int i = 0; i < 4; i++) { Vector2 n = (c[i] + c[(i + 1) % 4]) * 0.5f - m; slopes.Add(new KeyValuePair<float, int>(n.x - n.y, i)); }
                slopes.Sort((p, q) => p.Key.CompareTo(q.Key));
                foreach (var kv in slopes)
                {
                    int i = kv.Value;
                    Vector2 p = c[i], q = c[(i + 1) % 4], n = ((p + q) * 0.5f - m).normalized;
                    p += n * 0.5f;
                    q += n * 0.5f;
                    Color32 col = Shade(rf, 1f + 0.16f * (-n.x * 0.75f + n.y * 0.35f) - (n.x > 0.3f ? 0.12f : 0f));
                    float d = Vector2.Dot(n, along);
                    if (Mathf.Abs(d) > 0.7f) cv.Poly(new[] { At(p.x, p.y, top), At(q.x, q.y, top), d > 0f ? R0 : R1 }, col, MapInk, lw * 0.5f);
                    else
                    {
                        bool pNear = (p - r0).sqrMagnitude < (q - r0).sqrMagnitude;
                        cv.Poly(new[] { At(p.x, p.y, top), At(q.x, q.y, top), pNear ? R1 : R0, pNear ? R0 : R1 }, col, MapInk, lw * 0.5f);
                    }
                }
            }
            else if (o.kind == 't')
            {
                float rad = px * o.w * 1.5f;
                Vector2 c = At(o.x, o.z, ground), crown = c + new Vector2(0, -rad * 1.3f);
                Color32 leaf = MapTone(o.colour, 0.5f, 0.62f, 0.33f);
                cv.FillEllipse(c, rad * 0.8f, rad * 0.3f, new Color32(40, 60, 30, 90));
                cv.Line(c, c + new Vector2(0, -rad), rad * 0.26f, new Color32(112, 72, 40, 255));
                cv.FillEllipse(crown, rad, rad * 0.86f, leaf);
                cv.StrokeEllipse(crown, rad, rad * 0.86f, lw * 0.6f, MapInk);
                cv.FillEllipse(crown + new Vector2(-rad * 0.25f, -rad * 0.3f), rad * 0.32f, rad * 0.24f, Shade(leaf, 1.3f));
            }
            else if (o.kind == 'b')
            {
                var left = new List<Vector2>();
                var right = new List<Vector2>();
                for (int i = 0; i < o.line.Count; i++)
                {
                    Vector3 d = o.line[Mathf.Min(o.line.Count - 1, i + 1)] - o.line[Mathf.Max(0, i - 1)], n = new Vector3(d.z, 0f, -d.x).normalized * o.w * 0.5f, p = o.line[i];
                    left.Add(At(p.x - n.x, p.z - n.z, High(p.y)));
                    right.Add(At(p.x + n.x, p.z + n.z, High(p.y)));
                }
                for (int i = 0; i + 1 < left.Count; i++)
                {
                    var under = new Vector2(0f, px * 0.9f);
                    cv.FillPoly(new[] { left[i], left[i + 1], left[i + 1] + under, left[i] + under }, Shade(walk, 0.6f));
                    cv.FillPoly(new[] { right[i], right[i + 1], right[i + 1] + under, right[i] + under }, Shade(walk, 0.6f));
                    cv.FillPoly(new[] { left[i], left[i + 1], right[i + 1], right[i] }, walk);
                }
                cv.Polyline(left.ToArray(), lw, MapInk, false);
                cv.Polyline(right.ToArray(), lw, MapInk, false);
            }
            else if (o.kind == 'k')
            {
                // The boss's tower: a drum with a band of light and a tall cone on it.
                Vector2 b = At(o.x, o.z, ground), t = At(o.x, o.z, ground + o.h);
                float rx = px * o.w * 1.41421f, ry = rx * 0.56f;
                var drum = new List<Vector2> { new Vector2(t.x - rx, t.y), new Vector2(t.x + rx, t.y) };
                for (int i = 0; i <= 12; i++) { float a = Mathf.PI * i / 12f; drum.Add(new Vector2(b.x + Mathf.Cos(a) * rx, b.y + Mathf.Sin(a) * ry)); }
                cv.Poly(drum.ToArray(), Shade(wall, 0.8f), MapInk, lw * 0.7f);
                for (int i = 1; i < 4; i++) cv.FillEllipse(new Vector2(b.x, Mathf.Lerp(b.y, t.y, i / 4f)), rx * 0.18f, rx * 0.3f, glass);
                Vector2 apex = t + new Vector2(0f, -rx * 2.4f);
                Color32 rf = MapTone(o.colour, 0.7f, 0.6f, 0.02f);
                cv.Poly(new[] { new Vector2(t.x - rx * 1.25f, t.y + ry * 0.3f), apex, new Vector2(t.x + rx * 1.25f, t.y + ry * 0.3f), new Vector2(t.x, t.y + ry) }, rf, MapInk, lw * 0.7f);
                cv.FillEllipse(apex, rx * 0.16f, rx * 0.16f, new Color32(255, 214, 80, 255));
            }
        }
    }
}
