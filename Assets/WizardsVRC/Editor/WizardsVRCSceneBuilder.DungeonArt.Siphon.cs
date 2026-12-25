using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Siphon Works look (the Deep Seams' dungeon): where the Dominion bottles stolen gold. An old pumping station:
    /// glazed tile, cast iron with leaves on it, brass, glass, and gold in all of it. Its pieces are modelled
    /// (Models/Siphon, from Tools/blender/props_siphon.py and on); it is laid out from the distance to the last boss's ring,
    /// so everything in it runs to or from one point:
    ///   - The Medusa: over that ring hangs a jellyfish of brass and glass, 17 m across, her arms curling no lower than
    ///     9.8 m, eight lit eyes looking down, her trunk going on up out of sight. Gold lifts off the floor into her; under
    ///     her the floor is a grating with gold running in it.
    ///   - Vats, stills and bottle carousels stand out on the floor wherever there's room, and from each one a main
    ///     climbs and runs overhead to her crown.
    ///   - Channels: from every one of them, too, a channel of gold in the floor runs the shortest way to the ring, joining the
    ///     others as it goes, bends and branches and all (5 cm at the kerbs: a duel ring sits over them).
    ///   - The walls: a vat behind an arch, pipes like an organ's, a pump, the great dial, a round window, a pike's head
    ///     spitting gold, bottles behind a grille; along the top cast-iron cresting, lanterns and tanks.
    ///   - The bottling line, along the longest free wall, a catwalk over it, a washer at one end, crates at the other.
    ///   - In the air: steam, and gold dust over the vats.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static readonly Color SiphonGold = new Color(1f, 0.85f, 0.5f), SiphonTeal = new Color(0.46f, 0.92f, 0.86f), SiphonRed = new Color(1f, 0.34f, 0.24f);
        private const float MedusaHangs = 9.8f;

        private static object[] SiphonWear()
        {
            return new object[]
            {
                "Tile", PsxTexMat("SiphonArtTile", new Color(0.4f, 0.68f, 0.66f), TileTexture(TerrainTexDir + "/Brick.png"), 1.6f),
                "Base", PsxTexMat("SiphonArtBase", new Color(0.56f, 0.58f, 0.6f), TileTexture(TerrainTexDir + "/StoneWall.png"), 2.4f),
                "Plate", PsxTexMat("SiphonArtPlate", new Color(0.62f, 0.58f, 0.5f), TileTexture(TerrainTexDir + "/DeckPlate.png"), 2.5f),
                "Gold", new Tint(new Color(1f, 0.77f, 0.33f), 0.45f), "Glass", new Tint(new Color(0.44f, 0.86f, 0.8f), 0.35f), "Lamp", new Tint(new Color(1f, 0.3f, 0.2f), 0.5f),
            };
        }

        /// <summary>The bays of the works' walls, in the order they come along: which stretch of wall, and whether goods stand against it.</summary>
        private static readonly string[] SiphonBays = { "0", "9 goods", "1", "4", "6", "9 goods", "2", "5", "3", "9 goods", "7", "0", "8", "4", "9 goods", "1", "6" };

        private static void SiphonArt(Transform holder, Transform fx, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<ArtFace> faces,
            HashSet<Vector2Int> stairCells)
        {
            float cs = g.cell;
            object[] wear = SiphonWear();
            // Everything runs to the last boss's ring (or, with no ring inside, to the way in).
            Vector2Int hubCell = plan.boss.x >= 0 ? plan.boss : plan.start;
            Vector3 hub = g.Local(hubCell);
            hub.y = g.Elevation(hubCell.x, hubCell.y) + Lift;

            var line = SiphonLine(holder, g, plan, faces, stairCells, wear);
            SiphonWalls(holder, fx, g, plan, stairCells, line, wear);
            var stills = SiphonStanding(holder, fx, g, plan, hub, wear);
            var run = SiphonChannels(holder, g, plan, stairCells, hubCell, stills, wear);
            SiphonFloor(holder, g, plan, stairCells, run, wear);
            if (plan.boss.x >= 0) SiphonMedusa(holder, fx, hub, wear);

            int corners = 0;
            foreach (var c in plan.cells)
            {
                Vector3 a, b;
                if (!ArtFree(g, c, stairCells) || !ArtCorner(g, c, out a, out b)) continue;
                Vector3 p = g.Local(c) + (a + b) * (cs * 0.5f - 2f);
                p.y = g.Elevation(c.x, c.y) + Lift;
                int kind = (int)(g.Hash(c.x, c.y, 640) * 4.99f);
                Solid(Model(holder, "Siphon/Goods" + kind, p, Quaternion.LookRotation(-(a + b)).eulerAngles.y, 1f, wear), 0.8f);
                Lamp(holder, p - (a + b) * 1.1f + new Vector3(0, 2f, 0), SiphonGold, 1.6f, 8f);
                corners++;
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (siphon works): " + stills.Count + " vats, stills and carousels, a bottling line on " + line.Count + " wall faces, " + corners + " dressed corners.");
        }

        // ------------------------------------------------------------------ the walls

        private static void SiphonWalls(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, HashSet<long> line, object[] wear)
        {
            float cs = g.cell, wide = cs / 8f;
            var height = new Dictionary<Vector2Int, float>();
            foreach (var r in RectsAt(g, (x, y) => plan.shell.Contains(new Vector2Int(x, y)), 4, 4))
            {
                Vector3 c = RectCenter(g, r);
                bool edge = r.xMin == 0 || r.yMin == 0 || r.xMax == g.width || r.yMax == g.height;
                float floor = 0f;
                for (int y = r.yMin - 1; y <= r.yMax; y++)
                    for (int x = r.xMin - 1; x <= r.xMax; x++)
                        if (plan.cells.Contains(new Vector2Int(x, y))) floor = Mathf.Max(floor, g.Elevation(x, y) + Lift);
                float h = floor + 10f + (edge ? 2.5f : g.Hash(r.xMin, r.yMin, 610) > 0.6f ? 1.5f : 0f);
                SolidBox(holder, "SiphonWall", c + new Vector3(0, h / 2f, 0), new Vector3(r.width * cs, h, r.height * cs), Quaternion.identity);
                for (int y = r.yMin; y < r.yMax; y++)
                    for (int x = r.xMin; x < r.xMax; x++)
                    {
                        height[new Vector2Int(x, y)] = h;
                        Vector3 p = g.Local(x, y);
                        p.y = h;
                        Model(holder, "Siphon/Roof" + (g.Hash(x, y, 611) < 0.6f ? 0 : 1), p, Quaternion.Euler(0, 90f * (int)(g.Hash(x, y, 612) * 3.99f), 0), new Vector3(wide, 1f, wide), wear);
                    }
            }
            var posts = new HashSet<Vector2Int>();
            int walls = 0, piers = 0, steam = 0;
            foreach (var kv in height)
            {
                Vector2Int s = kv.Key;
                float h = kv.Value;
                for (int di = 0; di < 4; di++)
                {
                    Vector2Int d = ZoneGrid.Dirs[di], n = s + d;
                    Vector3 dir = ZoneGrid.ToLocalDir(d), along = Vector3.Cross(Vector3.up, dir), face = g.Local(s) + dir * (cs * 0.5f);
                    Quaternion rot = Quaternion.LookRotation(dir);
                    if (!ArtOpen(g, n))
                    {
                        float low;
                        if (!height.TryGetValue(n, out low)) low = 0f;
                        if (h - low < 0.1f) continue;
                        face.y = low;
                        Model(holder, "Siphon/Blank", face, rot, new Vector3(wide, h - low, 1f), wear);
                        continue;
                    }
                    walls++;
                    float foot = g.Elevation(n.x, n.y) + Lift, k = (h - foot) / 10f;
                    face.y = foot;
                    bool inside = plan.cells.Contains(n), bottling = line.Contains(ArtKey(n, d + Vector2Int.one * 2)), free = inside && !bottling && ArtFree(g, n, stairCells);
                    int run = (d.x == 0 ? s.x + 7 * s.y : s.y + 7 * s.x) + 5 * di;
                    string bay = bottling ? "4" : SiphonBays[((run % SiphonBays.Length) + SiphonBays.Length) % SiphonBays.Length];
                    Model(holder, "Siphon/Bay" + bay[0], face, rot, new Vector3(wide, k, 1f), wear);
                    float pick = g.Hash(s.x, s.y, 614 + di);
                    int crest = pick < 0.58f ? 0 : pick < 0.82f ? 1 : 2;
                    Model(holder, "Siphon/Crest" + crest, face + new Vector3(0, h - foot, 0), rot, new Vector3(wide, 1f, 1f), wear);
                    if (crest == 1) Lamp(holder, face + dir * 2f + new Vector3(0, h - foot + 1.4f, 0), SiphonGold, 2f, 12f, false);
                    SolidBox(holder, "SiphonFoot", face + dir * 0.35f + new Vector3(0, 2.5f, 0), new Vector3(cs, 5f, 0.7f), rot);
                    if (bay[0] == '5') SolidBox(holder, "SiphonBasin", face + dir * 1.1f + new Vector3(0, 0.65f, 0), new Vector3(4.8f, 1.3f, 1.8f), rot);
                    SiphonBayLamps(holder, bay[0], face, dir, along, k);
                    if (bay[0] == '9' && steam++ < 6)
                        StreetFx(fx, new StreetFxSpec
                        {
                            name = "SiphonSteam", mat = ArtFxPuff(), box = Vector3.one * 0.12f, rate = 3f, life0 = 1.4f, life1 = 2.4f, size = new Vector2(0.35f, 0.55f),
                            vel = dir * 1.3f + new Vector3(0f, 0.5f, 0f), jitter = new Vector3(0.15f, 0.15f, 0.15f), grow = 3.2f, spin = 40f, alpha = 0.5f,
                            c0 = new Color(0.9f, 0.92f, 0.95f), c1 = Color.white,
                        }, face - along * 2.2f + dir * 1.3f + new Vector3(0, 6.3f * k, 0));
                    if (free && bay.EndsWith("goods"))
                    {
                        float hash = g.Hash(s.x, s.y, 618 + di);
                        Vector3 at = face + dir * 1.55f + along * ((hash - 0.5f) * 2f);
                        Solid(Model(holder, "Siphon/Goods" + (int)(hash * 4.99f), at, rot, Vector3.one, wear), 0.9f);
                    }
                    foreach (int q in new[] { -1, 1 })
                    {
                        Vector2Int al = new Vector2Int(d.y, -d.x) * q, a = s + al, b = n + al, corner = s * 2 + d + al;
                        float other;
                        bool on = height.TryGetValue(a, out other);
                        if (on && (!ArtOpen(g, b) || Mathf.Abs(other - h) < 0.1f)) continue;
                        if (!posts.Add(corner)) continue;
                        if (!on) other = 0f;
                        Vector3 side = ZoneGrid.ToLocalDir(al), at = g.Local(s) + (dir + side) * (cs * 0.5f) - (on ? Vector3.zero : (dir + side) * 0.4f);
                        at.y = foot;
                        float ph = (Mathf.Max(h, other) - foot + 0.3f) / 10f;
                        int kind = piers++ % 2;
                        Model(holder, "Siphon/Post" + kind, at, rot, new Vector3(1f, ph, 1f), wear);
                        SolidPost(holder, "SiphonPost", at, 1.2f, ph * 10f);
                        if (kind == 0) foreach (var o in new[] { dir, side }) Lamp(holder, at + o * 2.2f + new Vector3(0, 6f * ph, 0), SiphonGold, 1.6f, 9f);
                        else Lamp(holder, at + (dir + side) * 1.7f + new Vector3(0, 4.6f * ph, 0), SiphonGold, 2.6f, 12f, false);
                    }
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (siphon works): " + walls + " lengths of wall, " + piers + " posts.");
        }

        private static void SiphonBayLamps(Transform holder, char bay, Vector3 foot, Vector3 into, Vector3 along, float k)
        {
            System.Func<float, float, float, Vector3> at = (x, y, o) => foot + along * x + into * o + new Vector3(0, y * k, 0);
            switch (bay)
            {
                case '0': Lamp(holder, at(0, 3.2f, 1.6f), SiphonGold, 2.4f, 12f, false); break;
                case '1': Lamp(holder, at(0, 2f, 2.4f), SiphonGold, 1.2f, 7f, false); break;
                case '3': Lamp(holder, at(0, 7.6f, 1.8f), SiphonGold, 1.4f, 8f, false); break;
                case '4': Lamp(holder, at(0, 5f, 2.2f), SiphonTeal, 2.2f, 12f, false); Lamp(holder, at(0, 1.9f, 1.8f), SiphonGold, 1f, 6f); break;
                case '5': Lamp(holder, at(0, 1.9f, 2.6f), SiphonGold, 2.6f, 11f); break;
                case '6': Lamp(holder, at(0, 3f, 1.2f), SiphonGold, 1.8f, 9f, false); break;
                case '7': Lamp(holder, at(0, 6f, 2f), SiphonRed, 1.6f, 8f, false); foreach (float x in new[] { -2.7f, 2.7f }) Lamp(holder, at(x, 4.5f, 1.8f), SiphonGold, 1.4f, 8f); break;
                case '8': Lamp(holder, at(0, 4.4f, 2f), SiphonTeal, 1.4f, 9f, false); break;
                case '9': Lamp(holder, at(-1f, 1.8f, 1.8f), SiphonGold, 0.9f, 5f, false); break;
            }
        }

        /// <summary>
        /// The bottling line, along up to six cells of the longest run of free wall (three at least): the washer, the belt
        /// under its filler heads, the packer's bench, a catwalk over all of it. Returns the wall faces it took, each as the cell in front of it and the way the face looks.
        /// </summary>
        private static HashSet<long> SiphonLine(Transform holder, ZoneGrid g, DungeonArtPlan plan, List<ArtFace> faces, HashSet<Vector2Int> stairCells, object[] wear)
        {
            float cs = g.cell;
            var took = new HashSet<long>();
            var free = new HashSet<long>();
            foreach (var f in faces)
                if (f.building && ArtFree(g, f.cell, stairCells)) free.Add(ArtKey(f.cell, f.dir + Vector2Int.one * 2));
            var best = new List<Vector2Int>();
            Vector2Int bestDir = Vector2Int.zero;
            foreach (var d in ZoneGrid.Dirs)
            {
                // (In the order the belt runs: to the right, seen from the wall.)
                Vector3 right = Vector3.Cross(Vector3.up, -ZoneGrid.ToLocalDir(d));
                Vector2Int along = Vector2Int.zero, dd = d + Vector2Int.one * 2;
                foreach (var o in ZoneGrid.Dirs) if (Vector3.Dot(ZoneGrid.ToLocalDir(o), right) > 0.5f) along = o;
                foreach (var c in plan.cells)
                {
                    if (!free.Contains(ArtKey(c, dd)) || free.Contains(ArtKey(c - along, dd))) continue;
                    var run = new List<Vector2Int>();
                    for (Vector2Int n = c; free.Contains(ArtKey(n, dd)) && g.Level(n) == g.Level(c); n += along) run.Add(n);
                    if (run.Count > best.Count) { best = run; bestDir = d; }
                }
            }
            if (best.Count < 3) return took;
            int from = Mathf.Max(0, (best.Count - 6) / 2), count = Mathf.Min(6, best.Count);
            Vector3 into = -ZoneGrid.ToLocalDir(bestDir);
            Quaternion rot = Quaternion.LookRotation(into);
            for (int i = 0; i < count; i++)
            {
                Vector2Int c = best[from + i];
                Vector3 at = g.Local(c) - into * (cs * 0.5f);
                at.y = g.Elevation(c.x, c.y) + Lift;
                int piece = i == 0 ? 2 : i == count - 1 ? 3 : i % 2;
                Model(holder, "Siphon/Line" + piece, at, rot, new Vector3(cs / 8f, 1f, 1f), wear);
                SolidBox(holder, "SiphonLine", at + into * 1.05f + new Vector3(0, 0.6f, 0), new Vector3(cs, 1.2f, 2f), rot);
                Lamp(holder, at + into * 2.5f + new Vector3(0, 1.8f, 0), SiphonGold, 2.2f, 10f, false);
                Lamp(holder, at + into * 1.6f + new Vector3(0, 4.3f, 0), SiphonGold, 1.6f, 8f);
                took.Add(ArtKey(c, -bestDir + Vector2Int.one * 2));
            }
            return took;
        }

        // ------------------------------------------------------------------ out on the floor

        /// <summary>Decides what stands out on the works' floor, before the duel rings are laid: vats, stills and carousels, one to every sixteen cells or so.</summary>
        private static void SiphonThings(ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells)
        {
            var items = new[] { ArtItem("Vat", 0, 3f), ArtItem("Rotary", 0, 3.1f), ArtItem("Vat", 2, 3f), ArtItem("Vat", 1, 2.9f), ArtItem("Vat", 0, 3f), ArtItem("Vat", 2, 3f) };
            int next = 0, seed = 650;
            foreach (var room in ArtRooms(g, plan.cells, stairCells, 4))
                for (int i = 0; i < Mathf.Max(1, room.width * room.height / 15); i++)
                    if (ArtScatter(g, plan, stairCells, room, 3.8f, seed++, 1, items[next % items.Length]) > 0) next++;
        }

        /// <summary>Builds what SiphonThings decided, and from each one the main that climbs and runs overhead to the Medusa's crown. Returns where they stand.</summary>
        private static List<Vector3> SiphonStanding(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, Vector3 hub, object[] wear)
        {
            var stand = new List<Vector3>();
            int dusted = 0, mains = 0;
            foreach (var t in plan.things)
            {
                Quaternion rot = Quaternion.Euler(0, t.yaw, 0);
                System.Func<float, float, float, Vector3> at = (x, y, o) => t.at + rot * new Vector3(x, y, o);
                bool vat = t.what == "Vat";
                Model(holder, "Siphon/" + t.what + (vat ? t.kind.ToString() : ""), t.at, rot, Vector3.one, wear);
                stand.Add(t.at);
                Vector3 top;
                if (!vat) { SolidPost(holder, "SiphonRotary", t.at, 2.4f, 1.8f); top = at(0, 4.6f, 0); }
                else if (t.kind == 0) { SolidPost(holder, "SiphonVat", t.at, 2.1f, 7f); top = at(0, 7.4f, 0); }
                else if (t.kind == 1) { SolidPost(holder, "SiphonVat", at(-1.25f, 0, 0), 1.4f, 6f); SolidPost(holder, "SiphonVat", at(1.35f, 0, 0.2f), 1.4f, 5.4f); top = at(-1.25f, 6.4f, 0); }
                else { SolidPost(holder, "SiphonStill", at(-0.8f, 0, 0), 2f, 4f); SolidPost(holder, "SiphonStill", at(1.9f, 0, 0), 1.1f, 4.2f); top = at(1.9f, 4.2f, 0); }
                // (A big glowing thing lights every side of itself.)
                for (int k = 0; k < 3; k++)
                {
                    Vector3 o = Quaternion.Euler(0, t.yaw + 120f * k, 0) * Vector3.forward;
                    Lamp(holder, t.at + o * 3.1f + new Vector3(0, 2.6f, 0), vat && t.kind == 1 && k == 1 ? SiphonTeal : SiphonGold, 1.7f, 11f, vat && t.kind == 2);
                }
                if (dusted++ < 8)
                    StreetFx(fx, new StreetFxSpec
                    {
                        name = "SiphonVatDust", mat = ArtFxGlow(), box = new Vector3(2.4f, 0.3f, 2.4f), rate = 2f, life0 = 3f, life1 = 6f, size = new Vector2(0.04f, 0.1f),
                        vel = new Vector3(0f, 0.2f, 0f), jitter = new Vector3(0.12f, 0.1f, 0.12f), noise = 0.3f, c0 = SiphonGold, c1 = Color.white,
                    }, top + new Vector3(0, 0.6f, 0));
                if (plan.boss.x < 0) continue;
                // Its main: straight up to 11.6 m (over the heads of any duel), then out and up to her crown.
                Vector3 up = new Vector3(top.x, t.at.y + 11.6f, top.z), crown = hub + new Vector3(0, MedusaHangs + 16.4f, 0);
                Vector3 away = up - crown;
                away.y = 0f;
                if (away.magnitude < 3f) continue;
                Vector3 to = crown + away.normalized * 2.3f;
                SiphonMain(holder, top - new Vector3(0, 0.4f, 0), up, wear);
                int n = Mathf.Max(2, Mathf.RoundToInt((to - up).magnitude / 7.5f));
                Vector3 from = up;
                for (int k = 1; k <= n; k++)
                {
                    float u = k / (float)n;
                    Vector3 p = Vector3.Lerp(up, to, u);
                    p.y = Mathf.Lerp(up.y, to.y, Mathf.Pow(u, 1.7f));                        // (it hangs, and climbs last)
                    SiphonMain(holder, from, p, wear);
                    from = p;
                }
                mains++;
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (siphon works): " + mains + " mains overhead to the Medusa.");
            return stand;
        }

        private static void SiphonMain(Transform holder, Vector3 a, Vector3 b, object[] wear)
        {
            Vector3 d = b - a;
            Quaternion rot = Quaternion.LookRotation(d, Mathf.Abs(d.normalized.y) > 0.98f ? Vector3.forward : Vector3.up);
            Model(holder, "Siphon/Arm", a, rot, new Vector3(1f, 1f, d.magnitude / 8f), wear);
        }

        /// <summary>The channels in the floor: from everything that stands there, the shortest way to the last ring. Each cell gets the piece its neighbours ask for; round the ring itself lies the grating (Drain).</summary>
        private static HashSet<Vector2Int> SiphonChannels(Transform holder, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, Vector2Int hubCell, List<Vector3> stills, object[] wear)
        {
            float cs = g.cell;
            var toHub = ArtSteps(g, plan.cells, hubCell);
            var joins = new Dictionary<Vector2Int, int>();
            System.Action<Vector2Int, Vector2Int> join = (c, d) =>
            {
                int mask;
                joins.TryGetValue(c, out mask);
                for (int i = 0; i < 4; i++) if (ZoneGrid.Dirs[i] == d) mask |= 1 << i;
                joins[c] = mask;
            };
            foreach (var p in stills)
            {
                var cell = new Vector2Int(Mathf.RoundToInt(p.x / cs + g.width * 0.5f - 0.5f), Mathf.RoundToInt(g.height * 0.5f - 0.5f - p.z / cs));
                var way = ArtWay(toHub, cell);
                for (int i = 0; i + 1 < way.Count; i++)
                {
                    if (g.Level(way[i]) != g.Level(way[i + 1]) || stairCells.Contains(way[i]) || stairCells.Contains(way[i + 1])) continue;
                    join(way[i], way[i + 1] - way[i]);
                    join(way[i + 1], way[i] - way[i + 1]);
                }
            }
            bool drain = plan.boss.x >= 0;
            int laid = 0;
            foreach (var kv in joins)
            {
                Vector2Int c = kv.Key;
                if (drain && c == hubCell) continue;
                Vector3 p = g.Local(c);
                p.y = g.Elevation(c.x, c.y) + Lift;
                var to = new List<Vector3>();
                for (int i = 0; i < 4; i++) if ((kv.Value >> i & 1) == 1) to.Add(ZoneGrid.ToLocalDir(ZoneGrid.Dirs[i]));
                Vector2Int off = c - hubCell;
                if (drain && Mathf.Abs(off.x) + Mathf.Abs(off.y) == 1)
                {
                    // Next to the grating: only what's outside it (it's 7.5 m from its middle to its rim).
                    Vector3 outward = ZoneGrid.ToLocalDir(off);
                    bool straight = to.Count == 2 && Mathf.Abs(Vector3.Dot(to[0], outward)) > 0.5f && Mathf.Abs(Vector3.Dot(to[1], outward)) > 0.5f;
                    float len = straight ? cs * 1.5f - 7.5f : cs - 7.5f;
                    if (len > 0.3f) Model(holder, "Siphon/Channel0", g.Local(hubCell) + outward * (7.5f + len * 0.5f) + new Vector3(0, p.y - g.Local(hubCell).y, 0), Quaternion.LookRotation(outward), new Vector3(1f, 1f, len / 8f), wear);
                    if (straight) { laid++; continue; }
                }
                int piece;
                Vector3 fwd;
                if (to.Count == 1) { piece = 4; fwd = -to[0]; }
                else if (to.Count == 4) { piece = 3; fwd = to[0]; }
                else if (to.Count == 2 && Vector3.Dot(to[0], to[1]) < -0.5f) { piece = 0; fwd = to[0]; }
                else if (to.Count == 2)
                {
                    piece = 1;
                    fwd = -to[0];
                    if (Vector3.Dot(Vector3.Cross(Vector3.up, fwd), to[1]) < 0.5f) fwd = -to[1];
                }
                else
                {
                    piece = 2;
                    fwd = Vector3.Cross(to[0] + to[1] + to[2], Vector3.up);
                }
                Model(holder, "Siphon/Channel" + piece, p, Quaternion.LookRotation(fwd), new Vector3(cs / 8f, 1f, cs / 8f), wear);
                Lamp(holder, p + new Vector3(0, 0.8f, 0), SiphonGold, 1.2f, 6.5f, false);
                laid++;
            }
            if (drain)
            {
                Vector3 hub = g.Local(hubCell);
                hub.y = g.Elevation(hubCell.x, hubCell.y) + Lift;
                Model(holder, "Siphon/Drain", hub, 0f, 1f, wear);
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (siphon works): " + laid + " cells of channel in the floor.");
            return new HashSet<Vector2Int>(joins.Keys);
        }

        /// <summary>The rest of the floor, on a third of the cells no channel runs through: manhole covers, gratings over running gold, spills somebody walked through, stars of tile.</summary>
        private static void SiphonFloor(Transform holder, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, HashSet<Vector2Int> run, object[] wear)
        {
            foreach (var c in plan.cells)
            {
                if (run.Contains(c) || !ArtFree(g, c, stairCells) || g.Hash(c.x, c.y, 660) > 0.36f) continue;
                float pick = g.Hash(c.x, c.y, 661);
                int kind = pick < 0.3f ? 0 : pick < 0.55f ? 1 : pick < 0.78f ? 2 : 3;
                Vector3 p = g.Local(c);
                p.y = g.Elevation(c.x, c.y) + Lift;
                if (plan.boss.x >= 0 && (g.Local(plan.boss) - p).magnitude < 11.5f) continue;
                bool open = true;
                foreach (var t in plan.things) { Vector3 d = t.at - p; d.y = 0f; open &= d.magnitude > t.radius + 2.6f; }
                if (!open) continue;
                float yaw = kind == 2 ? g.Hash(c.x, c.y, 662) * 360f : 90f * (int)(g.Hash(c.x, c.y, 662) * 3.99f);
                Model(holder, "Siphon/Flat" + kind, p, yaw, 1f, wear);
                if (kind != 3) Lamp(holder, p + new Vector3(0, 0.8f, 0), SiphonGold, kind == 0 ? 1f : 1.8f, 7f, false);
            }
        }

        // ------------------------------------------------------------------ the Medusa

        /// <summary>The Medusa over the last ring (Models/Siphon/Medusa): nothing of her lower than 9.8 m; her trunk goes on up 40 m more.</summary>
        private static void SiphonMedusa(Transform holder, Transform fx, Vector3 hub, object[] wear)
        {
            Vector3 at = hub + new Vector3(0, MedusaHangs, 0);
            Model(holder, "Siphon/Medusa", at, 11f, 1f, wear);
            for (int k = 0; k < 5; k++) Model(holder, "Siphon/Trunk", at + new Vector3(0, 18.9f + 8f * k, 0), 0f, 1f, wear);
            Lamp(holder, at + new Vector3(0, 2.4f, 0), SiphonGold, 5f, 26f, false);
            for (int k = 0; k < 4; k++)
            {
                Vector3 o = Quaternion.Euler(0, 45f + 90f * k, 0) * Vector3.forward;
                Lamp(holder, at + o * 10.5f + new Vector3(0, 8f, 0), SiphonGold, 2.4f, 17f, false);
                Lamp(holder, at + o * 8.4f + new Vector3(0, 2.6f, 0), SiphonRed, 1.6f, 10f, false);
            }
            // Gold lifting off the floor into her (it fades as it reaches her mouth).
            StreetFx(fx, new StreetFxSpec
            {
                name = "SiphonDraw", mat = ArtFxGlow(), box = new Vector3(8f, 0.3f, 8f), rate = 9f, life0 = 4.4f, life1 = 5f, size = new Vector2(0.08f, 0.2f),
                vel = new Vector3(0f, 2.7f, 0f), jitter = new Vector3(0.15f, 0.2f, 0.15f), noise = 0.2f, c0 = SiphonGold, c1 = Color.white,
            }, hub + new Vector3(0, 0.5f, 0));
            StreetFx(fx, new StreetFxSpec
            {
                name = "SiphonMouthGlints", mat = ArtFxSpark(), box = new Vector3(9f, 1f, 9f), rate = 4f, life0 = 0.5f, life1 = 1.1f, size = new Vector2(0.12f, 0.26f),
                jitter = new Vector3(0.05f, 0.05f, 0.05f), c0 = SiphonGold, c1 = Color.white,
            }, at + new Vector3(0, 4f, 0));
        }
    }
}
