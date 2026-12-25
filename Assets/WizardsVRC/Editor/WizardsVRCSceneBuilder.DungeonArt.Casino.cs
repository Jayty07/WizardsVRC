using System.Collections.Generic;
using UdonSharp;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Gilded Casino look (the Golden Seam Casino): the one dungeon that is all surface: velvet, damask, black lacquer,
    /// gilt, mirrors and light. Its bird is a peacock, and its feathers are everywhere. Its pieces are modelled
    /// (Models/Casino, from Tools/blender/props_casino.py and on); it is laid out cell by cell and wall by wall:
    ///   - Every cell is carpeted, a gilt line and black lacquer along the walls; every length of wall is something else to
    ///     lose money at: a mirror between curtains, one-armed bandits under neon, a private box, a bar, the cashier's
    ///     cage, a tank of gold fish, the house's portrait, the board of odds; feathers in lights along the top.
    ///   - The vault: on the wall behind the last boss, a round door 8.4 m across, gold light leaking round it.
    ///   - The wheel of fortune: on the wall nearest the other boss's ring, the peacock itself, 6 m tall, and its tail is
    ///     the wheel, sixteen feathers round, turning slowly.
    ///   - Out on the floor: tables for cards, dice and roulette, islands of slot machines, a fountain of coins, giant
    ///     dice, a house of cards, a white piano; over it chandeliers on a loose grid and strings of bulbs between them.
    ///   - The way in: three arches in the gap in the wall, and outside a gilt canopy with a sign in lights.
    ///   - The crown: the casino's face to the city, thirty metres of lit windows, its name in lights and a peacock in neon
    ///     38 m across on top, a tower beside it out over the cliff, and two searchlights (CasinoCrown).
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static readonly Color CasinoGold = new Color(1f, 0.8f, 0.48f), CasinoPink = new Color(1f, 0.3f, 0.66f), CasinoTeal = new Color(0.34f, 0.92f, 0.94f);
        private const string HubTilesDir = TexturesDir + "/Hub";

        private static object[] CasinoWear(ZoneDefinition z)
        {
            return new object[]
            {
                "Wall", PsxTexMat("CasinoArtWall", new Color(1f, 0.46f, 0.4f), TileTexture(HubTilesDir + "/Damask.png"), 2.4f),
                "Velvet", PsxTexMat("CasinoArtVelvet", new Color(0.55f, 0.08f, 0.13f), TileTexture(StreetTexDir + "/Velvet.png"), 2f),
                "Pad", PsxTexMat("CasinoArtPad", new Color(0.58f, 0.12f, 0.19f), TileTexture(HubTilesDir + "/Quilted.png"), 1.2f),
                "Wood", PsxTexMat("CasinoArtWood", new Color(0.8f, 0.62f, 0.56f), TileTexture(HubTilesDir + "/Panelling.png"), 1.8f),
                "Lacquer", PsxTexMat("CasinoArtLacquer", new Color(0.22f, 0.16f, 0.25f), TileTexture(HubTilesDir + "/Marble.png"), 3f),
                "Carpet", PsxTexMat("CasinoArtCarpet", new Color(0.72f, 0.66f, 0.74f), TileTexture(HubTilesDir + "/PeacockCarpet.png"), 3.2f),
                "Rock", TunnelMats(z)[5],
                "Bulb", new Tint(new Color(1f, 0.82f, 0.46f), 0.55f), "Neon", new Tint(new Color(1f, 0.24f, 0.62f), 0.65f), "Neon2", new Tint(new Color(0.24f, 0.88f, 0.9f), 0.55f),
            };
        }

        /// <summary>The lengths of the casino's walls, in the order they come along.</summary>
        private static readonly int[] CasinoBays = { 1, 0, 4, 6, 3, 8, 5, 9, 7, 2, 1, 5, 6, 3, 0, 8, 2 };

        private static void CasinoArt(Transform holder, Transform fx, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<ArtFace> faces,
            HashSet<Vector2Int> stairCells)
        {
            float cs = g.cell;
            object[] wear = CasinoWear(z);
            Vector3 lo, hi, city;
            CasinoStands(g, z, plan.cells, out lo, out hi, out city);

            CasinoWalls(holder, g, plan, stairCells, hi, lo, city, wear);
            CasinoFloor(holder, g, plan, stairCells, wear);
            CasinoCeiling(holder, fx, g, plan, wear);
            CasinoStanding(holder, fx, g, plan, wear);
            CasinoDoor(holder, g, plan, wear);
            CasinoCrown(holder, g, z, plan.name, lo, hi, city, wear);

            int corners = 0;
            foreach (var c in plan.cells)
            {
                Vector3 a, b;
                if (!ArtFree(g, c, stairCells) || !ArtCorner(g, c, out a, out b)) continue;
                Vector3 p = g.Local(c) + (a + b) * (cs * 0.5f - 1.7f);
                p.y = g.Elevation(c.x, c.y) + Lift;
                Solid(Model(holder, "Casino/Goods" + (int)(g.Hash(c.x, c.y, 700) * 5.99f), p, Quaternion.LookRotation(-(a + b)).eulerAngles.y, 1f, wear), 0.8f);
                Lamp(holder, p - (a + b) * 1.2f + new Vector3(0, 2.4f, 0), CasinoGold, 1.8f, 9f);
                corners++;
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (gilded casino): " + plan.things.Count + " things out on the floor and against the walls, " + corners + " dressed corners.");
        }

        /// <summary>Where the casino stands: the corners of its inside (the height of its highest floor in both), and which way the city lies: toward the town in an open world, else out of the map's nearest edge.</summary>
        private static void CasinoStands(ZoneGrid g, ZoneDefinition z, HashSet<Vector2Int> inside, out Vector3 lo, out Vector3 hi, out Vector3 city)
        {
            lo = new Vector3(float.MaxValue, 0, float.MaxValue);
            hi = new Vector3(float.MinValue, 0, float.MinValue);
            float floorY = 0f;
            foreach (var c in inside)
            {
                Vector3 p = g.Local(c);
                lo = Vector3.Min(lo, p);
                hi = Vector3.Max(hi, p);
                floorY = Mathf.Max(floorY, p.y);
            }
            lo.y = hi.y = floorY;
            Vector3 toCity;
            OpenWorldPlan open;
            if (_openPlan.TryGetValue(z.zoneKey, out open) && open.town != z) toCity = open.townPos - ZoneRootPos(z);
            else
            {
                Vector3 mid = (lo + hi) * 0.5f;
                float W = g.width * g.cell, H = g.height * g.cell;
                float dn = H / 2f - mid.z, ds = mid.z + H / 2f, de = W / 2f - mid.x, dw = mid.x + W / 2f;
                float m = Mathf.Min(Mathf.Min(dn, ds), Mathf.Min(de, dw));
                toCity = m == ds ? Vector3.back : m == dn ? Vector3.forward : m == de ? Vector3.right : Vector3.left;
            }
            city = Mathf.Abs(toCity.x) > Mathf.Abs(toCity.z) ? new Vector3(Mathf.Sign(toCity.x), 0, 0) : new Vector3(0, 0, Mathf.Sign(toCity.z));
        }

        // ------------------------------------------------------------------ what stands where

        /// <summary>
        /// Decides what stands in the casino, before the duel rings are laid: the vault against the wall behind the last
        /// boss, the wheel against the one nearest another boss's ring, then the floor, one thing to every thirteen cells or so.
        /// </summary>
        private static void CasinoThings(ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, HashSet<Vector2Int> stairCells)
        {
            if (plan.boss.x >= 0)
            {
                Vector2Int c = plan.boss;
                while (plan.cells.Contains(c + plan.endDir)) c += plan.endDir;
                CasinoAgainst(g, plan, stairCells, c, plan.endDir, "Vault");
            }
            Vector2Int other = new Vector2Int(-1, -1);
            foreach (var e in z.encounters)
            {
                if (e == null || !e.scaleWithParty || !ZoneGrid.IsRingDigit(e.Symbol)) continue;
                foreach (var c in g.Find(e.Symbol)) if (c != plan.boss && plan.cells.Contains(c)) other = c;
            }
            if (other.x >= 0)
            {
                Vector2Int near = other, way = Vector2Int.zero;
                int least = 99;
                foreach (var d in ZoneGrid.Dirs)
                {
                    int far = 0;
                    Vector2Int c = other;
                    while (plan.cells.Contains(c + d)) { c += d; far++; }
                    if (far >= least || !plan.shell.Contains(c + d)) continue;
                    least = far;
                    near = c;
                    way = d;
                }
                if (least < 99) CasinoAgainst(g, plan, stairCells, near, way, "Wheel");
            }
            var items = new[]
            {
                ArtItem("Fountain", 0, 3.3f), ArtItem("Island", 0, 2.8f), ArtItem("Game3", 0, 3.1f), ArtItem("Game0", 0, 2.7f), ArtItem("Dice", 0, 2.2f), ArtItem("Game2", 0, 2.7f), ArtItem("Piano", 0, 2.8f),
                ArtItem("Island", 0, 2.8f), ArtItem("Game1", 0, 2.8f), ArtItem("Cards", 0, 2.6f), ArtItem("Booth", 0, 2.4f), ArtItem("Game0", 0, 2.7f), ArtItem("Island", 0, 2.8f), ArtItem("Booth", 0, 2.4f),
            };
            int next = 0, seed = 720;
            foreach (var room in ArtRooms(g, plan.cells, stairCells, 4))
                for (int i = 0; i < Mathf.Max(1, room.width * room.height / 11); i++)
                    if (ArtScatter(g, plan, stairCells, room, 3.4f, seed++, 1, items[next % items.Length]) > 0) next++;
            // Then whatever's left of the floor: palms and ropes, bowls of coins, stacks of chips, bags, a trolley left standing.
            var small = new[] { ArtItem("Goods", 3, 1.8f), ArtItem("Goods", 2, 1.5f), ArtItem("Goods", 1, 1.8f), ArtItem("Goods", 4, 1.7f), ArtItem("Goods", 3, 1.8f), ArtItem("Goods", 0, 1.8f) };
            next = 0;
            foreach (var room in ArtRooms(g, plan.cells, stairCells, 4))
                for (int i = 0; i < room.width * room.height / 14; i++)
                    if (ArtScatter(g, plan, stairCells, room, 3.2f, seed++, 1, small[next % small.Length]) > 0) next++;
        }

        /// <summary>Stands something big against a wall, as near 'c' as there's a length of wall free on both sides of it too (its cell and way go in 'corner' and 'kind').</summary>
        private static void CasinoAgainst(ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, Vector2Int c, Vector2Int d, string what)
        {
            Vector2Int along = new Vector2Int(d.y, -d.x);
            for (int k = 0; k < 12; k++)
            {
                Vector2Int at = c + along * ((k + 1) / 2 * (k % 2 == 0 ? 1 : -1));
                bool fits = true;
                for (int s = -1; s <= 1; s++)
                {
                    Vector2Int n = at + along * s;
                    fits &= plan.cells.Contains(n) && plan.shell.Contains(n + d) && g.Level(n) == g.Level(at) && ArtFree(g, n, stairCells);
                }
                if (!fits) continue;
                Vector3 into = -ZoneGrid.ToLocalDir(d), p = g.Local(at) - into * (g.cell * 0.5f - 2.6f);
                p.y = g.Elevation(at.x, at.y) + Lift;
                int way = 0;
                for (int i = 0; i < 4; i++) if (ZoneGrid.Dirs[i] == d) way = i;
                plan.things.Add(new ArtThing { what = what, kind = way, at = p, radius = 5f, yaw = Quaternion.LookRotation(into).eulerAngles.y, corner = at });
                return;
            }
        }

        // ------------------------------------------------------------------ the walls

        private static void CasinoWalls(Transform holder, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, Vector3 hi, Vector3 lo, Vector3 city, object[] wear)
        {
            float cs = g.cell, wide = cs / 8f;
            // What stands against a wall wants it plain behind, and nothing deep beside it.
            var plain = new HashSet<long>();
            var beside = new HashSet<long>();
            foreach (var t in plan.things)
            {
                if (t.what != "Vault" && t.what != "Wheel") continue;
                Vector2Int d = ZoneGrid.Dirs[t.kind], along = new Vector2Int(d.y, -d.x);
                plain.Add(ArtKey(t.corner, d + Vector2Int.one * 2));
                foreach (int s in new[] { -1, 1 }) beside.Add(ArtKey(t.corner + along * s, d + Vector2Int.one * 2));
            }
            var height = new Dictionary<Vector2Int, float>();
            foreach (var r in RectsAt(g, (x, y) => plan.shell.Contains(new Vector2Int(x, y)), 4, 4))
            {
                Vector3 c = RectCenter(g, r);
                float floor = 0f;
                for (int y = r.yMin - 1; y <= r.yMax; y++)
                    for (int x = r.xMin - 1; x <= r.xMax; x++)
                        if (plan.cells.Contains(new Vector2Int(x, y))) floor = Mathf.Max(floor, g.Elevation(x, y) + Lift);
                float h = floor + 10f + (g.Hash(r.xMin, r.yMin, 710) > 0.62f ? 1.6f : 0f);
                SolidBox(holder, "CasinoWall", c + new Vector3(0, h / 2f, 0), new Vector3(r.width * cs, h, r.height * cs), Quaternion.identity);
                for (int y = r.yMin; y < r.yMax; y++)
                    for (int x = r.xMin; x < r.xMax; x++)
                    {
                        height[new Vector2Int(x, y)] = h;
                        Vector3 p = g.Local(x, y);
                        // (Under the face to the city: flat.)
                        bool under = Vector3.Dot(p - (city.x + city.z > 0f ? hi : lo), city) > cs * 0.5f;
                        p.y = h;
                        Model(holder, under ? "Casino/Plate" : "Casino/Roof" + (g.Hash(x, y, 711) < 0.55f ? 0 : 1), p, Quaternion.Euler(0, 90f * (int)(g.Hash(x, y, 712) * 3.99f), 0), new Vector3(wide, 1f, wide), wear);
                    }
            }
            var posts = new HashSet<Vector2Int>();
            int walls = 0, piers = 0;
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
                        Model(holder, "Casino/Blank", face, rot, new Vector3(wide, h - low, 1f), wear);
                        continue;
                    }
                    walls++;
                    float foot = g.Elevation(n.x, n.y) + Lift, k = (h - foot) / 10f;
                    face.y = foot;
                    long key = ArtKey(n, -d + Vector2Int.one * 2);
                    int run = (d.x == 0 ? s.x + 7 * s.y : s.y + 7 * s.x) + 5 * di, bay = CasinoBays[((run % CasinoBays.Length) + CasinoBays.Length) % CasinoBays.Length];
                    if (beside.Contains(key)) bay = run % 2 == 0 ? 0 : 6;
                    else if (!plan.cells.Contains(n)) bay = new[] { 0, 6, 8, 7, 5 }[((run % 5) + 5) % 5];           // (outside: nothing anybody would leave in the street)
                    else if (!ArtFree(g, n, stairCells) && bay != 0 && bay != 5 && bay != 6 && bay != 2) bay = new[] { 0, 5, 6 }[((run % 3) + 3) % 3];
                    bool bare = plain.Contains(key);
                    Model(holder, bare ? "Casino/Plain" : "Casino/Bay" + bay, face, rot, new Vector3(wide, k, 1f), wear);
                    float pick = g.Hash(s.x, s.y, 714 + di);
                    Model(holder, "Casino/Crest" + (pick < 0.45f ? 0 : pick < 0.7f ? 1 : 2), face + new Vector3(0, h - foot, 0), rot, new Vector3(wide, 1f, 1f), wear);
                    bool deep = !bare && (bay == 1 || bay == 2 || bay == 3 || bay == 4 || bay == 8 || bay == 9);
                    SolidBox(holder, "CasinoFoot", face + dir * (deep ? 0.8f : 0.4f) + new Vector3(0, deep ? 0.9f : 2.5f, 0), new Vector3(cs, deep ? 1.8f : 5f, deep ? 1.6f : 0.8f), rot);
                    Lamp(holder, face + dir * 1.7f + new Vector3(0, 9.1f * k, 0), CasinoGold, 1.3f, 8f, false);
                    if (!bare) CasinoBayLamps(holder, bay, face, dir, along, k);
                    foreach (int q in new[] { -1, 1 })
                    {
                        Vector2Int al = new Vector2Int(d.y, -d.x) * q, a = s + al, b = n + al, corner = s * 2 + d + al;
                        float o;
                        bool on = height.TryGetValue(a, out o);
                        if (on && (!ArtOpen(g, b) || Mathf.Abs(o - h) < 0.1f)) continue;
                        if (plan.gates.Contains(a) || !posts.Add(corner)) continue;
                        if (!on) o = 0f;
                        Vector3 side = ZoneGrid.ToLocalDir(al), at = g.Local(s) + (dir + side) * (cs * 0.5f) - (on ? Vector3.zero : (dir + side) * 0.35f);
                        at.y = foot;
                        float ph = (Mathf.Max(h, o) - foot + 0.4f) / 10f;
                        int kind = piers++ % 2;
                        Model(holder, "Casino/Post" + kind, at, rot, new Vector3(1f, ph, 1f), wear);
                        SolidPost(holder, "CasinoPost", at, 1.1f, ph * 10f);
                        Lamp(holder, at + (dir + side) * 1.7f + new Vector3(0, 4.2f * ph, 0), kind == 0 ? CasinoGold : CasinoPink, 2f, 11f, false);
                    }
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (gilded casino): " + walls + " lengths of wall, " + piers + " columns.");
        }

        private static void CasinoBayLamps(Transform holder, int bay, Vector3 foot, Vector3 into, Vector3 along, float k)
        {
            System.Action<float, float, float, Color, float, float> lamp = (x, y, o, col, strength, reach) =>
                Lamp(holder, foot + along * x + into * o + new Vector3(0, y * k, 0), col, strength, reach, false);
            switch (bay)
            {
                case 0: foreach (float x in new[] { -1.3f, 1.3f }) lamp(x, 1.7f, 1.4f, CasinoGold, 1.3f, 7f); break;
                case 1: lamp(0, 5.4f, 2f, CasinoPink, 2.4f, 12f); foreach (float x in new[] { -1.7f, 1.7f }) lamp(x, 2f, 2f, CasinoGold, 1.3f, 7f); break;
                case 2: lamp(0, 6.4f, 1f, CasinoGold, 2f, 9f); lamp(1.35f, 5.8f, 1.6f, CasinoGold, 1f, 6f); break;
                case 3: lamp(0, 7.4f, 1.4f, CasinoPink, 1.8f, 9f); lamp(0, 3.6f, 1.6f, CasinoTeal, 1.4f, 8f); lamp(-2.6f, 1.7f, 2f, CasinoGold, 1f, 6f); break;
                case 4: lamp(0, 2.2f, 2f, CasinoGold, 1.8f, 9f); lamp(0, 7.6f, 1.4f, CasinoGold, 1.2f, 7f); break;
                case 5: lamp(0, 4.8f, 2.2f, CasinoTeal, 3f, 13f); break;
                case 6: lamp(0, 7.4f, 1.8f, CasinoGold, 1.8f, 9f); break;
                case 7: lamp(0, 5.8f, 1.6f, CasinoPink, 2f, 10f); foreach (float x in new[] { -3f, 3f }) lamp(x, 4.6f, 1.4f, CasinoGold, 1.1f, 7f); break;
                case 8: lamp(-1.8f, 5.4f, 1.6f, CasinoPink, 1.8f, 10f); lamp(1.8f, 5.4f, 1.6f, CasinoTeal, 1.8f, 10f); break;
                case 9: foreach (float x in new[] { -1.1f, 1.6f }) lamp(x, 2f, 1.6f, CasinoGold, 1.2f, 7f); lamp(0, 5.3f, 1.4f, CasinoPink, 1.4f, 8f); break;
            }
        }

        // ------------------------------------------------------------------ the floor, and what hangs over it

        private static void CasinoFloor(Transform holder, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, object[] wear)
        {
            float cs = g.cell, wide = cs / 8f;
            foreach (var c in plan.cells)
            {
                if (stairCells.Contains(c)) continue;
                Vector3 p = g.Local(c);
                p.y = g.Elevation(c.x, c.y) + Lift;
                Model(holder, "Casino/Carpet", p, Quaternion.identity, new Vector3(wide, 1f, wide), wear);
                foreach (var d in ZoneGrid.Dirs)
                    if (!ArtOpen(g, c + d)) Model(holder, "Casino/Edge", p, Quaternion.LookRotation(-ZoneGrid.ToLocalDir(d)), new Vector3(wide, 1f, wide), wear);
            }
        }

        /// <summary>Chandeliers on a loose grid, 9.8 m up at the lowest, their chains going up out of sight, and strings of bulbs and pennants from each to the next.</summary>
        private static void CasinoCeiling(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, object[] wear)
        {
            float cs = g.cell;
            var hung = new Dictionary<Vector2Int, Vector3>();
            foreach (var c in plan.cells)
            {
                if (c.x % 4 != 1 || c.y % 4 != 2) continue;
                Vector3 p = g.Local(c);
                p.y = g.Elevation(c.x, c.y) + Lift + 9.8f;
                hung[c] = p;
            }
            foreach (var kv in hung)
            {
                Vector2Int c = kv.Key;
                int kind = (c.x / 4 + c.y / 4) % 2;
                Vector3 p = kv.Value;
                Model(holder, "Casino/Chandelier" + kind, p, g.Hash(c.x, c.y, 730) * 90f, 1f, wear);
                for (int k = 0; k < 4; k++) Model(holder, "Casino/Chain", p + new Vector3(0, (kind == 0 ? 4.3f : 3.3f) + 8f * k, 0), 0f, 1f, wear);
                Lamp(holder, p + new Vector3(0, kind == 0 ? 0.6f : -0.3f, 0), CasinoGold, 4.2f, 19f);
                Lamp(holder, p + new Vector3(0, 4.4f, 0), CasinoGold, 1.4f, 9f);
                foreach (var d in new[] { new Vector2Int(4, 0), new Vector2Int(0, 4), new Vector2Int(4, 4), new Vector2Int(-4, 4) })
                {
                    Vector3 q;
                    if (!hung.TryGetValue(c + d, out q)) continue;
                    if (d.x != 0 && d.y != 0 && g.Hash(c.x + d.x, c.y, 731) > 0.5f) continue;
                    Vector3 a = p + new Vector3(0, 3.1f, 0), b = q + new Vector3(0, 3.1f, 0), way = b - a;
                    int n = Mathf.Max(1, Mathf.RoundToInt(way.magnitude / 11f));
                    for (int i = 0; i < n; i++)
                        Model(holder, "Casino/Garland", Vector3.Lerp(a, b, i / (float)n), Quaternion.LookRotation(way), new Vector3(1f, 1f, way.magnitude / n / 8f), wear);
                }
            }
            if (hung.Count == 0) return;
            Vector3 lo = new Vector3(999, 999, 999), hi = -lo;
            foreach (var kv in hung) { lo = Vector3.Min(lo, kv.Value); hi = Vector3.Max(hi, kv.Value); }
            // Gold leaf coming down through the light.
            StreetFx(fx, new StreetFxSpec
            {
                name = "CasinoGoldLeaf", mat = ArtFxGlow(), box = new Vector3(hi.x - lo.x + cs, 1f, hi.z - lo.z + cs), rate = 14f, life0 = 7f, life1 = 11f, size = new Vector2(0.05f, 0.13f),
                vel = new Vector3(0f, -0.9f, 0f), jitter = new Vector3(0.25f, 0.1f, 0.25f), noise = 0.35f, c0 = CasinoGold, c1 = Color.white,
            }, (lo + hi) * 0.5f);
        }

        /// <summary>Builds what CasinoThings decided.</summary>
        private static void CasinoStanding(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, object[] wear)
        {
            int glints = 0;
            foreach (var t in plan.things)
            {
                Quaternion rot = Quaternion.Euler(0, t.yaw, 0);
                Vector3 p = t.at;
                System.Func<float, float, float, Vector3> at = (x, y, o) => p + rot * new Vector3(x, y, o);
                System.Action<Vector3, float, Color> glint = (where, size, col) =>
                {
                    if (glints++ >= 9) return;
                    StreetFx(fx, new StreetFxSpec
                    {
                        name = "CasinoGlints", mat = ArtFxSpark(), box = new Vector3(size, size * 0.5f, size), rate = 2.5f, life0 = 0.5f, life1 = 1.1f, size = new Vector2(0.1f, 0.24f),
                        jitter = new Vector3(0.02f, 0.02f, 0.02f), c0 = col, c1 = Color.white,
                    }, where);
                };
                if (t.what == "Vault" || t.what == "Wheel")
                {
                    Vector3 wall = at(0, 0, -2.6f + 0.96f);
                    if (t.what == "Vault")
                    {
                        Model(holder, "Casino/Vault", wall, rot, Vector3.one, wear);
                        SolidBox(holder, "CasinoVault", wall + rot * new Vector3(0, 2.5f, 0.8f), new Vector3(13.4f, 5f, 1.6f), rot);
                        SolidBox(holder, "CasinoVaultSteps", wall + rot * new Vector3(0, 0.14f, 1.55f), new Vector3(8.4f, 0.28f, 2.9f), rot);
                        for (int k = 0; k < 6; k++)
                        {
                            Vector3 o = Quaternion.Euler(0, 0, 60f * k) * Vector3.up * 4f;
                            Lamp(holder, wall + rot * new Vector3(o.x, 5.3f + o.y, 2.6f), CasinoGold, 1.6f, 9f, false);
                        }
                        foreach (float s in new[] { -6f, 6f }) Lamp(holder, wall + rot * new Vector3(s, 10.4f, 2.4f), CasinoGold, 2.2f, 11f);
                        glint(wall + rot * new Vector3(0, 5.3f, 2f), 7f, CasinoGold);
                    }
                    else
                    {
                        Model(holder, "Casino/WheelStand", wall, rot, Vector3.one, wear);
                        SolidBox(holder, "CasinoWheel", wall + rot * new Vector3(0, 3f, 0.5f), new Vector3(12f, 6f, 1f), rot);
                        SolidBox(holder, "CasinoWheelDais", wall + rot * new Vector3(0, 0.42f, 1.8f), new Vector3(8.4f, 0.84f, 3f), rot);
                        SolidPost(holder, "CasinoPeacock", wall + rot * new Vector3(0, 0.84f, 2.1f), 0.8f, 4f);
                        // Its tail turns by the server's clock, the same for everybody (its own middle, lying on its back so it turns round the way the wheel faces).
                        Transform turns = Child(holder.parent, "CasinoWheelTurns", Vector3.zero);
                        turns.position = holder.TransformPoint(wall + rot * new Vector3(0, 6.6f, 1.05f));
                        turns.localRotation = rot * Quaternion.Euler(90f, 0, 0);
                        var wheel = Model(turns, "Casino/Wheel", Vector3.zero, Quaternion.Euler(-90f, 0, 0), Vector3.one, wear);
                        wheel.isStatic = false;
                        var clock = Child(holder.parent, "CasinoWheelClock", wall);
                        var turner = HubScript<HubTurner>(clock.gameObject, _casinoScripts);
                        turner.turns = turns;
                        turner.degreesPerSecond = 9f;
                        turner.near = 140f;
                        for (int k = 0; k < 5; k++)
                        {
                            Vector3 o = Quaternion.Euler(0, 0, 72f * k) * Vector3.up * 4.4f;
                            Lamp(holder, wall + rot * new Vector3(o.x, 6.6f + o.y, 2.6f), k % 2 == 0 ? CasinoPink : CasinoTeal, 1.6f, 9f, false);
                        }
                        Lamp(holder, wall + rot * new Vector3(0, 3.4f, 4.6f), CasinoGold, 2.4f, 12f, false);
                        glint(wall + rot * new Vector3(0, 6.6f, 1.6f), 8f, CasinoTeal);
                    }
                    continue;
                }
                if (t.what == "Goods")
                {
                    Solid(Model(holder, "Casino/Goods" + t.kind, p, rot, Vector3.one, wear), 0.8f);
                    Lamp(holder, at(0, 2.8f, 1.8f), CasinoGold, 1.8f, 9f, false);
                    if (t.kind == 2) glint(p + new Vector3(0, 2.1f, 0), 1.2f, CasinoGold);
                    continue;
                }
                Model(holder, "Casino/" + t.what, p, rot, Vector3.one, wear);
                switch (t.what)
                {
                    case "Fountain":
                        SolidPost(holder, "CasinoFountain", p, 2.9f, 1f);
                        for (int k = 0; k < 4; k++) Lamp(holder, p + Quaternion.Euler(0, 90f * k, 0) * Vector3.forward * 3.4f + new Vector3(0, 1.6f, 0), CasinoGold, 1.5f, 10f, false);
                        glint(p + new Vector3(0, 1.6f, 0), 4f, CasinoGold);
                        StreetFx(fx, new StreetFxSpec
                        {
                            name = "CasinoCoins", mat = ArtFxSpark(), box = new Vector3(3f, 0.2f, 3f), rate = 10f, life0 = 0.7f, life1 = 1f, size = new Vector2(0.1f, 0.16f),
                            vel = new Vector3(0f, -1.8f, 0f), jitter = new Vector3(0.3f, 0.3f, 0.3f), c0 = CasinoGold, c1 = Color.white,
                        }, p + new Vector3(0, 2.6f, 0));
                        break;
                    case "Island":
                        SolidPost(holder, "CasinoIsland", p, 2.1f, 3f);
                        for (int k = 0; k < 4; k++) Lamp(holder, p + Quaternion.Euler(0, t.yaw + 90f * k, 0) * Vector3.forward * 2.8f + new Vector3(0, k % 2 == 0 ? 2f : 4.6f, 0), k % 2 == 0 ? CasinoGold : k == 1 ? CasinoPink : CasinoTeal, 1.7f, 10f, false);
                        break;
                    case "Game0": SolidBox(holder, "CasinoTable", at(0, 0.55f, 0.4f), new Vector3(3.6f, 1.1f, 1.8f), rot); break;
                    case "Game1": SolidBox(holder, "CasinoTable", at(0, 0.65f, 0), new Vector3(4.8f, 1.3f, 2.1f), rot); break;
                    case "Game2": SolidPost(holder, "CasinoTable", p, 1.4f, 0.2f); break;
                    case "Game3": SolidBox(holder, "CasinoTable", at(0.2f, 0.55f, 0), new Vector3(5.6f, 1.1f, 1.8f), rot); break;
                    case "Booth": SolidPost(holder, "CasinoBooth", p, 2f, 0.2f); break;
                    case "Dice": SolidBox(holder, "CasinoDice", at(0.1f, 1f, 0), new Vector3(3f, 2f, 1.9f), rot); break;
                    case "Cards": SolidBox(holder, "CasinoCards", at(0, 1.5f, 0), new Vector3(3.4f, 3f, 1.4f), rot); break;
                    case "Piano": SolidPost(holder, "CasinoPiano", p, 1.7f, 0.4f); Lamp(holder, at(0, 0.6f, 2.9f), CasinoPink, 1.4f, 8f, false); Lamp(holder, at(0.7f, 2.6f, 0.9f), CasinoGold, 1.6f, 9f); break;
                }
                // (A table's its own pool of light, from a lamp nobody ever finds.)
                if (t.what.StartsWith("Game")) Lamp(holder, p + new Vector3(0, 3.2f, 0), CasinoGold, 2.6f, 10f, false);
                else if (t.what == "Dice" || t.what == "Cards" || t.what == "Booth") Lamp(holder, at(0, 3f, 2.8f), CasinoGold, 2f, 10f, false);
            }
        }

        /// <summary>Where the scripts of what's being dressed go (the wheel of fortune's clock), so they're set up with the rest of the zone's.</summary>
        private static List<UdonSharpBehaviour> _casinoScripts;

        // ------------------------------------------------------------------ outside

        /// <summary>The way in: an arch in every cell of the gap in the wall, and along the outside of them a gilt canopy with a sign in lights on its middle.</summary>
        private static void CasinoDoor(Transform holder, ZoneGrid g, DungeonArtPlan plan, object[] wear)
        {
            if (plan.gates.Count == 0) return;
            float cs = g.cell, wide = cs / 8f;
            Vector3 inward = plan.inward, mid = Vector3.zero;
            inward.y = 0f;
            inward.Normalize();
            foreach (var c in plan.gates) mid += g.Local(c);
            mid /= plan.gates.Count;
            Quaternion outward = Quaternion.LookRotation(-inward);
            float nearest = float.MaxValue;
            Vector3 middle = mid;
            foreach (var c in plan.gates)
            {
                float d = (g.Local(c) - mid).magnitude;
                if (d < nearest - 0.1f) { nearest = d; middle = g.Local(c); }
            }
            foreach (var c in plan.gates)
            {
                Vector3 p = g.Local(c);
                p.y = g.Elevation(c.x, c.y) + Lift;
                bool sign = (g.Local(c) - middle).magnitude < 0.1f;
                Model(holder, "Casino/Doorway", p, outward, new Vector3(wide, 1f, 1f), wear);
                Vector3 hung = p - inward * 0.96f + new Vector3(0, 6.75f, 0);
                Model(holder, "Casino/Canopy" + (sign ? 1 : 0), hung, outward, new Vector3(wide, 1f, 1f), wear);
                foreach (float s in new[] { -1.6f, 1.6f }) Lamp(holder, p + outward * new Vector3(s, 5.8f, 2.4f), CasinoGold, 1.6f, 9f, false);
                Lamp(holder, p + outward * new Vector3(0, 8.6f, 5f), CasinoPink, 1.8f, 11f, false);
                Lamp(holder, p + inward * 2.2f + new Vector3(0, 7f, 0), CasinoGold, 1.6f, 9f, false);
                if (sign)
                {
                    var text = WorldText(holder, "CasinoDoorSign", hung + outward * new Vector3(0, 1.65f, 2.75f), Quaternion.LookRotation(inward), new Vector2(2600, 420), 0.0025f, "HIGH ROLLERS ONLY", 220);
                    text.color = new Color(1f, 0.4f, 0.8f);
                }
            }
        }

        /// <summary>
        /// The casino's face to the city, on the side of its block that looks that way: 30 m of lit windows and private
        /// boxes, over it its name in lights and the great peacock, a tower out over the cliff on a buttress of rock beside
        /// it, and two searchlights raking the cavern roof.
        /// </summary>
        private static void CasinoCrown(Transform holder, ZoneGrid g, ZoneDefinition z, string label, Vector3 lo, Vector3 hi, Vector3 city, object[] wear)
        {
            float cs = g.cell;
            Vector3 across = Vector3.Cross(Vector3.up, city), centre = (lo + hi) * 0.5f;
            float halfDepth = Mathf.Abs(Vector3.Dot(hi - lo, city)) * 0.5f, width = Mathf.Abs(Vector3.Dot(hi - lo, across)) + cs * 2f;
            Vector3 face = centre + city * (halfDepth + cs);      // on the wall beyond the last row inside
            Quaternion outward = Quaternion.LookRotation(city);
            int bays = Mathf.Max(3, Mathf.RoundToInt(width / 8f));
            for (int i = 0; i < bays; i++)
            {
                Vector3 p = face + across * ((i + 0.5f) / bays * width - width * 0.5f);
                Model(holder, "Casino/Front" + (i % 3 == 1 ? 1 : 0), p, outward, new Vector3(width / bays / 8f, 1f, 1f), wear);
                Lamp(holder, p + city * 4.5f + new Vector3(0, 16f, 0), CasinoGold, 1.6f, 14f, false);
                Lamp(holder, p + city * 3.6f + new Vector3(0, 31f, 0), i % 2 == 0 ? CasinoPink : CasinoTeal, 1.6f, 10f, false);
            }
            // Its name, and the bird on the stage behind it.
            Vector3 board = face + city * 0.9f + new Vector3(0, 32.9f, 0);
            Model(holder, "Casino/Board", board, outward, Vector3.one, wear);
            Model(holder, "Casino/Bird", board + new Vector3(0, 2.9f, 0) - city * 2.6f, outward, Vector3.one, wear);
            for (int k = 0; k < 7; k++)
            {
                Vector3 o = Quaternion.Euler(0, 0, -75f + 25f * k) * Vector3.up * 16f;
                foreach (float s in new[] { 3.6f, -4.2f }) Lamp(holder, board + across * o.x + new Vector3(0, 4.5f + o.y, 0) - city * 2.6f + city * s, k % 2 == 0 ? CasinoTeal : CasinoPink, 2.2f, 13f, false);
            }
            Lamp(holder, board + city * 6f + new Vector3(0, 7f, 0), CasinoGold, 3f, 18f, false);
            var sign = WorldText(holder, "CasinoName", board + city * 0.36f, Quaternion.LookRotation(-city), new Vector2(4400, 640), 0.0065f,
                string.IsNullOrEmpty(label) ? "THE CASINO" : label.ToUpperInvariant(), 300);
            sign.color = new Color(1f, 0.82f, 0.3f);
            // The tower: out over the cliff at one end, on a buttress of rock from the chasm floor.
            Vector3 tower = face + across * (width * 0.5f - 11f) + city * 11f;
            float floorLocal = InOpenWorld(z) ? OpenFloorY(z) - ZoneRootPos(z).y : -45f, deep = lo.y - floorLocal + 2f;
            Model(holder, "Casino/Buttress", tower + new Vector3(0, 0.02f, 0), Quaternion.identity, new Vector3(1f, deep / 50f, 1f), wear);
            Model(holder, "Casino/Skyscraper", tower, outward, Vector3.one, wear);
            foreach (float y in new[] { 27f, 46f, 60f })
                for (int k = 0; k < 4; k++) Lamp(holder, tower + Quaternion.Euler(0, 45f + 90f * k, 0) * Vector3.forward * 12f + new Vector3(0, y + 1.5f, 0), y == 46f ? CasinoTeal : CasinoPink, 2.2f, 15f, false);
            // Searchlights.
            foreach (float s in new[] { -1f, 1f })
                CasinoSearchlight(holder, holder.parent, face + across * (s * (width / 2f - 3f)) + new Vector3(0, 30f, 0) - city * 0.6f, (Vector3.up * 2.2f + city * 0.9f + across * (s * 0.7f)).normalized, 95f, wear);
        }

        /// <summary>A searchlight (under 'holder'), its beam (under 'parent') raking the cavern roof.</summary>
        private static void CasinoSearchlight(Transform holder, Transform parent, Vector3 at, Vector3 way, float reach, object[] wear)
        {
            Vector3 flat = new Vector3(way.x, 0, way.z);
            Model(holder, "Casino/Search", at, flat.sqrMagnitude < 0.001f ? Quaternion.identity : Quaternion.LookRotation(flat), Vector3.one, wear);
            Vector3 lens = at + new Vector3(0, 1.4f, 0) + way * 0.6f;
            LightShaft(parent, "SearchlightBeam", lens, lens + way * reach, 5f, ShaftMat("CasinoBeam", new Color(1f, 0.93f, 0.7f, 0.3f)));
            LightShaft(parent, "SearchlightCore", lens, lens + way * (reach * 0.7f), 1.4f, ShaftMat("CasinoBeamCore", new Color(1f, 0.97f, 0.85f, 0.35f)));
        }
    }
}
