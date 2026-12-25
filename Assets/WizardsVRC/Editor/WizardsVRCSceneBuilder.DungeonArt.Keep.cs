using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Ruined Keep look (the Hollow Keep): a royal castle with its roofs gone, under a violet dusk, and violet light
    /// wherever somebody ought to be. All of it is modelled (Models/Keep, from Tools/blender/props_keep.py); this lays it out,
    /// from the walls and the long axis of the place:
    ///   - The curtain: every building touching the keep is carved masonry instead of a house, 12 to 20 m high, in storeys: a
    ///     foot (a lit window, blind arches with a stag's head in each, a door boarded over, a cold hearth, a hole knocked
    ///     through, a niche...), as many risers as it takes, and a crown of corbels and swallow-tailed teeth, whole, broken
    ///     or with a rotten gallery hung on it. A tower stands at every corner that has room for one (a witch's hat of
    ///     slates, a belfry, a fire in a cage, or snapped off), a pier with a pinnacle at the rest, and wherever a wall steps up.
    ///   - The bays go by a list, so no two alike stand side by side: a king of stone in his niche, banners over empty
    ///     suits of armour, what's left of the household, cages, creepers, lights held out by iron hands.
    ///   - The nave: across every passage up to three cells wide an arch still stands on its two piers, one to each cell
    ///     along; a few have lost one side.
    ///   - The great halls: pillars in rows either side of the way to the throne, vault arches between them; in the bailey
    ///     only the rows along its walls, most of them snapped. There, too, lies the first king, thirty metres of stone:
    ///     his crown across the way (it's walked through), his hand holding up a light, his head on its cheek, watching.
    ///   - The procession: the king's carpet from the way in, straight on for as far as the floor goes, to the throne: an
    ///     apse hollowed out of the wall behind the last boss, a great stag's skull for a seat, under a rose of violet glass.
    ///   - In the floor: two mosaics somebody was proud of, and cracks with light under them. In the air: wisps and low mist.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static readonly Color KeepViolet = new Color(0.72f, 0.5f, 1f), KeepPale = new Color(0.82f, 0.64f, 1f), KeepCandle = new Color(1f, 0.72f, 0.4f);

        /// <summary>What the keep's models wear.</summary>
        private static object[] KeepWear(bool candle = false)
        {
            return new object[]
            {
                "Stone", PsxTexMat("KeepArtStone", new Color(0.38f, 0.35f, 0.44f), TileTexture(TerrainTexDir + "/StoneWall.png"), 3.2f),
                "Dark", PsxTexMat("KeepArtStoneDark", new Color(0.2f, 0.18f, 0.25f), TileTexture(TerrainTexDir + "/StoneWall.png"), 2.4f),
                "Slate", PsxTexMat("KeepArtSlate", new Color(0.16f, 0.13f, 0.22f), TileTexture(StreetTexDir + "/Shingles.png"), 2f),
                "Glow", candle ? new Tint(new Color(1f, 0.78f, 0.45f), 0.5f) : new Tint(KeepPale, 0.5f), "Pane", new Tint(new Color(0.54f, 0.3f, 0.94f), 0.4f), "Cloth", new Tint(new Color(0.5f, 0.12f, 0.3f)),
            };
        }

        private static void KeepArt(Transform holder, Transform fx, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<ArtFace> faces, HashSet<Vector2Int> stairCells)
        {
            float cs = g.cell;
            object[] wear = KeepWear(), warm = KeepWear(true);
            bool throne = plan.endWall.x >= 0 && plan.shell.Contains(plan.endWall);

            var arched = KeepRibs(holder, g, plan, wear);
            KeepCurtain(holder, fx, g, plan, stairCells, wear, warm, arched, throne);
            KeepProcession(holder, g, plan, stairCells, wear);
            if (throne) KeepThrone(holder, fx, g, plan, wear);
            KeepStanding(holder, fx, g, plan, wear, warm);
            KeepFloor(holder, g, plan, stairCells, wear);

            // ---- in the corners: a cold fire, candles that have run together, or masonry that has come down
            int corners = 0, fires = 0;
            foreach (var c in plan.cells)
            {
                Vector3 a, b;
                if (!ArtFree(g, c, stairCells) || !ArtCorner(g, c, out a, out b)) continue;
                Vector3 p = g.Local(c) + (a + b) * (cs * 0.5f - 1.75f);
                p.y = g.Elevation(c.x, c.y) + Lift;
                float yaw = Quaternion.LookRotation(-(a + b)).eulerAngles.y, pick = g.Hash(c.x, c.y, 320);
                corners++;
                if (pick < 0.62f)
                {
                    int kind = pick < 0.36f ? 0 : 1;
                    Solid(Model(holder, "Keep/Brazier" + kind, p, yaw, 1f, kind == 1 ? warm : wear), 0.8f);
                    Lamp(holder, p + new Vector3(0, kind == 0 ? 2.6f : 2f, 0), kind == 1 ? KeepCandle : KeepViolet, kind == 1 ? 1.9f : 2.3f, 12f);
                    if (fires++ < 12) KeepEmbers(fx, p + new Vector3(0, kind == 0 ? 2.4f : 1.8f, 0), kind == 1 ? KeepCandle : KeepViolet);
                }
                else Solid(Model(holder, "Keep/Rubble" + (int)(g.Hash(c.x, c.y, 321) * 2.99f), p + (a + b) * 0.15f, yaw + 90f, 1f, wear), 0.85f);
            }

            // ---- in the air: wisps wandering the halls, and a mist lying low
            int wisps = 0, mists = 0;
            foreach (var c in plan.cells)
            {
                Vector3 p = g.Local(c);
                if (c.x % 5 == 2 && c.y % 5 == 2 && wisps < 28)
                {
                    wisps++;
                    StreetFx(fx, new StreetFxSpec
                    {
                        name = "KeepWisps", mat = ArtFxGlow(), box = new Vector3(cs * 2f, 2.4f, cs * 2f), rate = 0.7f, life0 = 4f, life1 = 7f, size = new Vector2(0.22f, 0.5f),
                        vel = new Vector3(0f, 0.06f, 0f), jitter = new Vector3(0.3f, 0.15f, 0.3f), noise = 0.5f, c0 = KeepViolet, c1 = new Color(0.9f, 0.85f, 1f),
                    }, p + new Vector3(0, 2.4f, 0));
                }
                if (c.x % 6 == 3 && c.y % 6 == 0 && mists < 18)
                {
                    mists++;
                    StreetFx(fx, new StreetFxSpec
                    {
                        name = "KeepMist", mat = ArtFxPuff(), box = new Vector3(cs * 2f, 0.3f, cs * 2f), rate = 0.4f, life0 = 9f, life1 = 14f, size = new Vector2(3f, 5f),
                        vel = new Vector3(0.12f, 0.02f, 0.05f), jitter = new Vector3(0.08f, 0.02f, 0.08f), grow = 1.5f, spin = 6f, alpha = 0.16f,
                        c0 = new Color(0.5f, 0.42f, 0.62f), c1 = new Color(0.62f, 0.56f, 0.72f),
                    }, p + new Vector3(0, 0.5f, 0));
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (ruined keep): " + corners + " dressed corners.");
        }

        private static void KeepEmbers(Transform fx, Vector3 at, Color c)
        {
            StreetFx(fx, new StreetFxSpec
            {
                name = "KeepEmbers", mat = ArtFxGlow(), box = new Vector3(0.6f, 0.1f, 0.6f), rate = 4f, life0 = 1.4f, life1 = 2.8f, size = new Vector2(0.05f, 0.12f),
                vel = new Vector3(0f, 0.8f, 0f), jitter = new Vector3(0.25f, 0.3f, 0.25f), noise = 0.3f, c0 = c, c1 = Color.white,
            }, at);
        }

        // ------------------------------------------------------------------ the walls

        /// <summary>The bays of a wall, in the order they come along it: which foot, what hangs or stands on it, and what to fall back to where nothing may stand.</summary>
        private static readonly string[] KeepBays =
        {
            "1", "7 banner armour", "2 cage", "6 king|2", "0 creeper", "7 household|7 banner", "1 creeper", "4", "7 banner guard", "6 king|2", "5|1", "2", "3 sconces", "1", "7 household|0", "0 cage",
        };

        /// <summary>Whether a wall can be seen from that side: anything but another building stands there (a low wall, a bed, a tree).</summary>
        private static bool KeepOpen(ZoneGrid g, Vector2Int c)
        {
            return c.x >= 0 && c.y >= 0 && c.x < g.width && c.y < g.height && g.At(c.x, c.y) != '#';
        }

        /// <summary>A cell with the way in, an NPC, a quest point or a landmark on it.</summary>
        private static bool KeepSpecial(ZoneGrid g, Vector2Int c)
        {
            char ch = g.At(c.x, c.y);
            return ch == 'S' || g.IsCustom(ch);
        }

        /// <summary>The buildings round the keep as curtain wall (see the class summary). arched: the faces an arch's pier stands against.</summary>
        private static void KeepCurtain(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, object[] wear, object[] warm, HashSet<long> arched, bool throne)
        {
            float cs = g.cell, wide = cs / 8f;       // (the pieces are made for cells of 8 m)
            var top = new Dictionary<Vector2Int, float>();
            foreach (var r in RectsAt(g, (x, y) => plan.shell.Contains(new Vector2Int(x, y)) && !(throne && new Vector2Int(x, y) == plan.endWall), 3, 3))
            {
                bool edge = r.xMin == 0 || r.yMin == 0 || r.xMax == g.width || r.yMax == g.height;
                float floor = 0f;
                for (int y = r.yMin - 1; y <= r.yMax; y++)
                    for (int x = r.xMin - 1; x <= r.xMax; x++)
                        if (g.Walkable(x, y)) floor = Mathf.Max(floor, g.Elevation(x, y) + Lift);
                float h = floor + 12f + Mathf.Round(g.Hash(r.xMin, r.yMin, 71) * 3f) * 1.5f + (edge ? 3f : 0f);
                Vector3 c = RectCenter(g, r);
                SolidBox(holder, "KeepCurtain", c + new Vector3(0, h / 2f, 0), new Vector3(r.width * cs, h, r.height * cs), Quaternion.identity);
                for (int y = r.yMin; y < r.yMax; y++)
                    for (int x = r.xMin; x < r.xMax; x++)
                    {
                        top[new Vector2Int(x, y)] = h;
                        Vector3 p = g.Local(x, y);
                        p.y = h;
                        bool fire = g.Hash(x, y, 72) > 0.9f;
                        Model(holder, "Keep/Top" + (fire ? 1 : 0), p, Quaternion.Euler(0, 90f * (int)(g.Hash(x, y, 73) * 3.99f), 0), new Vector3(wide, 1f, wide), wear);
                        if (fire) Lamp(holder, p + new Vector3(0, 1.2f, 0), KeepViolet, 2f, 9f);
                    }
            }
            if (throne) top[plan.endWall] = g.Elevation(plan.boss.x, plan.boss.y) + Lift + 18f;

            var posts = new HashSet<Vector2Int>();
            int walls = 0, turrets = 0, piers = 0, kings = 0;
            foreach (var kv in new List<KeyValuePair<Vector2Int, float>>(top))
            {
                Vector2Int s = kv.Key;
                if (throne && s == plan.endWall) continue;
                float h = kv.Value;
                for (int di = 0; di < 4; di++)
                {
                    Vector2Int d = ZoneGrid.Dirs[di], n = s + d;
                    Vector3 dir = ZoneGrid.ToLocalDir(d);
                    Quaternion rot = Quaternion.LookRotation(dir);
                    Vector3 face = g.Local(s) + dir * (cs * 0.5f);
                    if (!KeepOpen(g, n))
                    {
                        // The far side, or the part of a taller wall that shows over a lower one.
                        float low;
                        if (!top.TryGetValue(n, out low)) low = 0f;
                        if (h - low < 0.1f) continue;
                        face.y = low;
                        Model(holder, "Keep/Back", face, rot, new Vector3(wide, h - low, 1f), wear);
                        if (low > 0f && h - low > 1f && h - low < 2.9f) { face.y = h; Model(holder, "Keep/Crown0", face, rot, new Vector3(wide, 1f, 1f), wear); }
                        else if (low > 0f) { face.y = h; Model(holder, "Keep/Crown" + (int)(g.Hash(s.x, s.y, 74 + di) * 2.99f), face, rot, new Vector3(wide, 1f, 1f), wear); }
                        continue;
                    }
                    walls++;
                    float foot = g.Elevation(n.x, n.y) + Lift;
                    face.y = foot;
                    Vector3 along = Vector3.Cross(Vector3.up, dir);
                    bool pier = arched.Contains(ArtKey(n, d + Vector2Int.one * 2)), free = plan.cells.Contains(n) && !pier && ArtFree(g, n, stairCells);
                    int run = (d.x == 0 ? s.x + 5 * s.y : s.y + 5 * s.x) + 3 * di;
                    string bay = pier ? "2" : KeepBays[((run % KeepBays.Length) + KeepBays.Length) % KeepBays.Length];
                    if (bay.IndexOf('|') > 0) bay = free ? bay.Substring(0, bay.IndexOf('|')) : bay.Substring(bay.IndexOf('|') + 1);
                    Model(holder, "Keep/Foot" + bay[0], face, rot, new Vector3(wide, 1f, 1f), wear);
                    // As many risers as it takes to the crown, a slit of light in some.
                    float gap = h - foot - 12f;
                    int risers = gap < 0.05f ? 0 : Mathf.Max(1, Mathf.RoundToInt(gap / 3f));
                    for (int k = 0; k < risers; k++)
                        Model(holder, "Keep/Rise" + (g.Hash(s.x + k, s.y, 75 + di) > 0.6f ? 1 : 0), face + new Vector3(0, 9f + gap / risers * k, 0), rot, new Vector3(wide, gap / risers / 3f, 1f), wear);
                    float pick = g.Hash(s.x, s.y, 80 + di);
                    Model(holder, "Keep/Crown" + (pick < 0.46f ? 0 : pick < 0.68f ? 1 : pick < 0.84f ? 2 : 3), face + new Vector3(0, h - foot, 0), rot, new Vector3(wide, 1f, 1f), wear);
                    // (what sticks out of it at the foot: the plinth, and half a buttress at each end)
                    SolidBox(holder, "KeepPlinth", face + dir * 0.45f + new Vector3(0, 1.1f, 0), new Vector3(cs, 2.2f, 0.9f), rot);
                    foreach (float q in new[] { -1f, 1f })
                        SolidBox(holder, "KeepButtress", face + dir * 0.7f + along * (q * (cs * 0.5f - 0.31f)) + new Vector3(0, 3.5f, 0), new Vector3(0.62f, 7f, 1.4f), rot);
                    KeepBay(holder, fx, g, s, di, bay, face, rot, dir, along, free, wear, warm);
                    if (bay.IndexOf("king") > 0) kings++;

                    // ---- where the wall ends or steps up: a tower if there's room, or a pier with a pinnacle
                    foreach (int q in new[] { -1, 1 })
                    {
                        Vector2Int al = new Vector2Int(d.y, -d.x) * q, a = s + al, b = n + al, corner = s * 2 + d + al;
                        float other;
                        bool on = top.TryGetValue(a, out other);
                        if (on && (!KeepOpen(g, b) || Mathf.Abs(other - h) < 0.1f)) continue;
                        if (!on) other = 0f;
                        if (!posts.Add(corner)) continue;
                        Vector3 side = ZoneGrid.ToLocalDir(al), at = g.Local(s) + (dir + side) * (cs * 0.5f);
                        at.y = foot;
                        bool tower = !on && KeepOpen(g, a) && KeepOpen(g, b) && !KeepSpecial(g, n) && !KeepSpecial(g, a) && !KeepSpecial(g, b);
                        float hash = g.Hash(corner.x, corner.y, 100);
                        if (tower)
                        {
                            turrets++;
                            at -= (dir + side) * 0.9f;
                            float th = Mathf.Max(h - foot + 3.5f + hash * 4f, 15f);
                            float yaw = Quaternion.LookRotation(dir + side).eulerAngles.y;
                            Model(holder, "Keep/Turret" + (hash > 0.7f ? 1 : 0), at, yaw, 1f, wear);
                            int more = Mathf.Max(1, Mathf.RoundToInt((th - 12f) / 3f));
                            for (int k = 0; k < more; k++)
                                Model(holder, "Keep/TurretRise", at + new Vector3(0, 12f + (th - 12f) / more * k, 0), Quaternion.Euler(0, yaw + 90f * k, 0), new Vector3(1f, (th - 12f) / more / 3f, 1f), wear);
                            int head = turrets % 5 == 1 ? 0 : turrets % 5 == 2 ? 3 : turrets % 5 == 3 ? 1 : turrets % 5 == 4 ? 2 : 0;
                            Model(holder, "Keep/TurretHead" + head, at + new Vector3(0, th, 0), yaw + 40f * hash, 1f, wear);
                            Lamp(holder, at + new Vector3(0, th + (head == 3 ? 2.4f : 1f), 0) + (dir + side) * 2.6f, KeepViolet, head == 3 ? 2.6f : 1.2f, head == 3 ? 14f : 8f);
                            SolidPost(holder, "KeepTurret", at, 2.85f, th + 1f);
                        }
                        else
                        {
                            piers++;
                            float ph = Mathf.Max(h, other) - foot + 0.6f;
                            bool whole = hash < 0.8f;
                            Model(holder, "Keep/Quoin", at, rot, new Vector3(1f, ph / 12f, 1f), wear);
                            Model(holder, "Keep/Pinnacle" + (whole ? 0 : 1), at + new Vector3(0, ph, 0), rot, Vector3.one, wear);
                            if (whole) Lamp(holder, at + new Vector3(0, ph + 1.2f, 0) + (dir + side) * 1.3f, KeepPale, 1.4f, 7f);
                            SolidBox(holder, "KeepPier", at + new Vector3(0, ph / 2f, 0), new Vector3(3.2f, ph, 3.2f), rot);
                        }
                    }
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (ruined keep): " + walls + " lengths of wall, " + turrets + " turrets, " + piers + " piers, " + kings + " hollow kings.");
        }

        /// <summary>What belongs in one bay of the wall (KeepBays), and the light it gives.</summary>
        private static void KeepBay(Transform holder, Transform fx, ZoneGrid g, Vector2Int s, int di, string bay, Vector3 face, Quaternion rot, Vector3 into, Vector3 along, bool free, object[] wear, object[] warm)
        {
            float hash = g.Hash(s.x, s.y, 300 + di);
            System.Func<float, float, float, Vector3> at = (x, y, o) => face + along * x + into * o + new Vector3(0, y, 0);
            if (bay[0] == '1') Lamp(holder, at(0, 4.4f, 2.6f), KeepViolet, 2.4f, 12f, false);
            if (bay[0] == '0') Lamp(holder, at(0, 5.2f, 1f), KeepViolet, 0.8f, 5f, false);
            if (bay[0] == '3' || bay[0] == '5') Lamp(holder, at(0, 1.6f, 2f), KeepViolet, 0.9f, 5.5f);
            if (bay[0] == '2') for (int k = -1; k <= 1; k++) Lamp(holder, at(k * 2.15f, 4.9f, 1.4f), KeepPale, 0.5f, 3.4f, false);
            foreach (string what in bay.Substring(1).Split(' '))
                switch (what)
                {
                    case "king":
                        SolidBox(holder, "KeepKing", at(0, 2.5f, 1.2f), new Vector3(2.3f, 5f, 2.2f), rot);
                        Model(holder, "Keep/King" + (int)(hash * 2.99f), at(0, 0, 1.25f), rot, Vector3.one, wear);
                        Lamp(holder, at(0, 3.2f, 2.3f), KeepPale, 1.3f, 7f);
                        break;
                    case "banner":
                        Model(holder, "Keep/Banner" + (int)(hash * 2.99f), at(0, 8.25f, 0.34f), rot, Vector3.one, wear);
                        break;
                    case "armour":
                    case "guard":
                        if (!free) break;
                        foreach (float q in new[] { -1f, 1f })
                        {
                            int kind = what == "guard" ? (q < 0f ? 2 : 1) : 0;
                            Solid(Model(holder, "Keep/Armour" + kind, at(q * 2.15f, 0, 1.55f), rot * Quaternion.Euler(0, q * -8f, 0), Vector3.one, wear), 0.9f);
                            if (kind < 2) Lamp(holder, at(q * 2.15f, kind == 0 ? 2.3f : 1.7f, 2.2f), KeepPale, 0.6f, 3.6f);
                        }
                        break;
                    case "household":
                    {
                        int kind = (int)(hash * 4.99f);
                        Solid(Model(holder, "Keep/Feast" + kind, at(0, 0, 1.5f), rot, Vector3.one, kind == 0 ? warm : wear), 0.9f);
                        Lamp(holder, at(0, 2.1f, 1.9f), kind == 0 ? KeepCandle : KeepViolet, kind == 3 ? 0f : 1.2f, 7f);
                        KeepSconce(holder, at(hash < 0.5f ? 2.5f : -2.5f, 4.3f, 0.34f), rot, into, hash < 0.5f ? 0 : 1, wear);
                        break;
                    }
                    case "sconces":
                        foreach (float q in new[] { -1f, 1f }) KeepSconce(holder, at(q * 2.6f, 3.5f, 0.34f), rot, into, q < 0f ? 1 : 0, wear);
                        break;
                    case "cage":
                        Model(holder, "Keep/Cage", at(hash < 0.5f ? 2.1f : -2.1f, 7.7f, 0.34f), rot, Vector3.one, wear);
                        Lamp(holder, at(hash < 0.5f ? 2.1f : -2.1f, 5.2f, 1.9f), KeepPale, 0.9f, 5.5f);
                        break;
                    case "creeper":
                        Model(holder, "Keep/Creeper" + (hash < 0.5f ? 0 : 1), at(hash < 0.5f ? 2f : -2f, 2.55f, 0.36f), rot, Vector3.one, wear);
                        break;
                }
        }

        private static void KeepSconce(Transform holder, Vector3 at, Quaternion rot, Vector3 into, int kind, object[] wear)
        {
            Model(holder, "Keep/Sconce" + kind, at, rot, Vector3.one, wear);
            Lamp(holder, at + into * 1.1f + new Vector3(0, 0.9f, 0), KeepViolet, 2.2f, 11f);
        }

        // ------------------------------------------------------------------ the arches over the passages

        /// <summary>
        /// Pointed arches across every passage one to three cells wide with buildings both sides, one to each cell along it
        /// (the default keep has ten: six over the gate passage and the throne approach, four over the chapel's). Returns the
        /// wall faces their piers stand against.
        /// </summary>
        private static HashSet<long> KeepRibs(Transform holder, ZoneGrid g, DungeonArtPlan plan, object[] wear)
        {
            float cs = g.cell;
            var taken = new HashSet<long>();
            int ribs = 0;
            for (int pass = 0; pass < 2; pass++)
            {
                Vector2Int across = pass == 0 ? new Vector2Int(1, 0) : new Vector2Int(0, 1);
                foreach (var c in plan.cells)
                {
                    Vector2Int before = c - across;
                    if (g.At(before.x, before.y) != '#' || !plan.shell.Contains(before)) continue;   // (c is the first cell of a span)
                    int n = 1;
                    while (n <= 3 && plan.cells.Contains(c + across * n)) n++;
                    if (n > 3) continue;
                    Vector2Int last = c + across * (n - 1), after = c + across * n;
                    if (g.At(after.x, after.y) != '#' || !plan.shell.Contains(after)) continue;
                    if (g.Level(c) != g.Level(last) || KeepSpecial(g, c) || KeepSpecial(g, last)) continue;

                    Vector3 ax = ZoneGrid.ToLocalDir(across), mid = (g.Local(c) + g.Local(last)) * 0.5f;
                    mid.y = g.Elevation(c.x, c.y) + Lift;
                    Quaternion rot = Quaternion.LookRotation(Vector3.Cross(ax, Vector3.up));     // (its span runs along its own x)
                    bool lost = g.Hash(c.x, c.y, 120 + pass) > 0.74f;                            // one side's upper stones have fallen
                    Model(holder, "Keep/Rib" + (n - 1 + (lost ? 3 : 0)), mid, rot, new Vector3(cs / 8f, 1f, 1f), wear);
                    foreach (float s in new[] { -1f, 1f })
                        SolidBox(holder, "KeepArchPier", mid + ax * (s * (n * cs * 0.5f - 0.6f)) + new Vector3(0, 3.6f, 0), new Vector3(1.5f, 7.2f, 1.5f), Quaternion.identity);
                    if (!lost && n == 3) Lamp(holder, mid + new Vector3(0, 11.2f, 0), KeepCandle, 2f, 15f);
                    // (a face goes by the cell it's seen from and the way it looks)
                    taken.Add(ArtKey(c, across + Vector2Int.one * 2));
                    taken.Add(ArtKey(last, -across + Vector2Int.one * 2));
                    ribs++;
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (ruined keep): " + ribs + " arches over its passages.");
            return taken;
        }

        // ------------------------------------------------------------------ what stands in the halls

        /// <summary>
        /// Decides what stands out on the keep's floor, before the duel rings are laid: in a court of 120 cells or more the
        /// colossus in its pieces, then pillars two cells apart, in rows either side of the carpet; in the court only
        /// the rows along its walls.
        /// </summary>
        private static void KeepThings(ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells)
        {
            float cs = g.cell;
            bool upright = plan.ahead.x == 0;                                                   // the carpet runs along the map's y
            int axis = upright ? plan.start.x : plan.start.y;
            foreach (var room in plan.rooms)
            {
                bool court = room.width * room.height >= 120;
                int a0 = upright ? room.xMin : room.yMin, a1 = upright ? room.xMax : room.yMax;   // (across the carpet)
                int b0 = upright ? room.yMin : room.xMin, b1 = upright ? room.yMax : room.xMax;   // (along it)
                bool carpet = axis >= a0 && axis < a1;
                System.Func<int, int, Vector2Int> corner = (a, b) => upright ? new Vector2Int(a, b) : new Vector2Int(b, a);
                if (court)
                {
                    // His crown, across the way; then his head and his hand, wherever there's most room for them.
                    if (carpet)
                    {
                        float best = 0f;
                        Vector3 at = Vector3.zero;
                        for (int b = b0 * 2; b <= b1 * 2 - 2; b++)
                        {
                            Vector2Int lo = corner(axis, b / 2), hi = corner(axis, (b + 1) / 2);
                            Vector3 p = (g.Local(lo) + g.Local(hi)) * 0.5f;
                            float room2 = Mathf.Min(ArtRoomAt(g, plan, stairCells, p, 2.5f), 9f) - Mathf.Abs(b - (b0 + b1 - 1)) * 0.2f;
                            if (room2 > best) { best = room2; at = p; }
                        }
                        if (best > 6.6f) plan.things.Add(new ArtThing { what = "colossus", kind = 0, at = at + new Vector3(0, Lift, 0), radius = 6.6f, yaw = Quaternion.LookRotation(ZoneGrid.ToLocalDir(plan.ahead)).eulerAngles.y });
                    }
                    foreach (int kind in new[] { 2, 1 })
                    {
                        float need = kind == 2 ? 6.2f : 3.4f, best = need;
                        Vector3 at = Vector3.zero;
                        for (int y = room.yMin * 2 + 2; y <= room.yMax * 2 - 4; y++)
                            for (int x = room.xMin * 2 + 2; x <= room.xMax * 2 - 4; x++)
                            {
                                Vector3 p = (g.Local(x / 2, y / 2) + g.Local((x + 1) / 2, (y + 1) / 2)) * 0.5f;
                                if (carpet && Mathf.Abs(upright ? p.x - g.Local(axis, y / 2).x : p.z - g.Local(x / 2, axis).z) < need + 6f) continue;
                                float free = ArtRoomAt(g, plan, stairCells, p, 6f) + g.Hash(x, y, 130 + kind) * 0.8f;
                                if (free > best + 0.4f) { best = free; at = p; }
                            }
                        if (best > need + 0.4f)
                            plan.things.Add(new ArtThing { what = "colossus", kind = kind, at = at + new Vector3(0, Lift, 0), radius = need, yaw = kind == 2 ? 205f : 160f });
                    }
                }
                // Rows of pillars: across, a cell and a half from the carpet's middle and every two cells on; along, every two.
                var rows = new List<List<int>>();
                if (carpet)
                {
                    var l = new List<int>();
                    for (int a = axis - 2; a > a0 - 1; a -= 2) l.Add(a);
                    for (int a = axis + 1; a < a1 - 1; a += 2) l.Add(a);
                    rows.Add(l);
                }
                else
                    for (int from = 0; from < 2; from++)
                    {
                        var l = new List<int>();
                        for (int a = a0 + from; a < a1 - 1; a += 2) l.Add(a);
                        rows.Add(l);
                    }
                List<ArtThing> most = null;
                foreach (var row in rows)
                    for (int from = 0; from < 2; from++)
                    {
                        var set = new List<ArtThing>();
                        foreach (int a in row)
                            for (int b = b0 + from; b < b1 - 1; b += 2)
                            {
                                Vector2Int c = corner(a, b);
                                bool inside = true;
                                for (int k = 0; k < 4 && inside; k++) inside = plan.cells.Contains(new Vector2Int(c.x + (k & 1), c.y + (k >> 1)));
                                if (!inside || (court && Mathf.Min(Mathf.Min(a - a0, a1 - 2 - a), Mathf.Min(b - b0, b1 - 2 - b)) > 1)) continue;
                                Vector3 p = ArtCornerAt(g, c);
                                if (ArtRoomAt(g, plan, stairCells, p, 5f) < 1.45f) continue;
                                float pick = g.Hash(c.x, c.y, 140);
                                set.Add(new ArtThing { what = "pillar", kind = pick < (court ? 0.4f : 0.88f) ? 0 : pick < (court ? 0.78f : 0.96f) ? 1 : 2, at = p, radius = 1.45f, yaw = 90f * (int)(g.Hash(c.x, c.y, 141) * 3.99f), corner = c });
                            }
                        if (most == null || set.Count > most.Count) most = set;
                    }
                if (most != null) plan.things.AddRange(most);
                // And what's been left in the court since: the Dominion's camp, a wagon, a well, trees that came up through the paving; tombs in the halls.
                if (court)
                    ArtScatter(g, plan, stairCells, room, 5f, 150, room.width * room.height / 24, ArtItem("Camp", 0, 3.4f), ArtItem("Well", 0, 2.6f), ArtItem("Wagon", 0, 3.4f), ArtItem("Deadwood", 0, 2.6f), ArtItem("Camp", 1, 3.2f),
                        ArtItem("Deadwood", 1, 2.6f), ArtItem("Camp", 0, 3.4f), ArtItem("Tomb", 0, 2.7f), ArtItem("Deadwood", 1, 2.6f), ArtItem("Camp", 1, 3.2f));
                else
                    ArtScatter(g, plan, stairCells, room, 4f, 160, Mathf.Max(1, room.width * room.height / 28), ArtItem(carpet && b0 > b1 / 2 ? "Camp" : "Tomb", 0, 2.7f), ArtItem("Deadwood", 1, 2.4f), ArtItem("Tomb", 0, 2.7f), ArtItem("Deadwood", 0, 2.4f));
            }
        }

        /// <summary>Builds what KeepThings decided: the pillars with the arches that still join them, and the colossus.</summary>
        private static void KeepStanding(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, object[] wear, object[] warm)
        {
            var pillars = new Dictionary<Vector2Int, ArtThing>();
            int spans = 0, stood = 0, giants = 0;
            foreach (var t in plan.things)
            {
                Quaternion rot = Quaternion.Euler(0, t.yaw, 0);
                if (t.what == "pillar")
                {
                    pillars[t.corner] = t;
                    Model(holder, "Keep/Pillar" + t.kind, t.at, rot, Vector3.one, wear);
                    SolidPost(holder, "KeepPillar", t.at, 0.95f, t.kind == 0 ? 11f : t.kind == 1 ? 6f : 2.4f);
                    SolidPost(holder, "KeepPillarFoot", t.at, 1.3f, 0.9f);
                    continue;
                }
                System.Func<float, float, float, Vector3> at = (x, y, o) => t.at + rot * new Vector3(x, y, o);
                if (t.what != "colossus")
                {
                    bool two = t.what == "Camp" || t.what == "Deadwood", fire = t.what == "Camp" && t.kind == 1;
                    Model(holder, "Keep/" + t.what + (two ? t.kind.ToString() : ""), t.at, rot, Vector3.one, fire || t.what == "Tomb" ? warm : wear);
                    switch (t.what)
                    {
                        case "Camp":
                            if (t.kind == 0) { SolidBox(holder, "KeepTent", at(0, 1.3f, -0.05f), new Vector3(3.4f, 2.6f, 4.4f), rot); Lamp(holder, at(0, 1.3f, 2.8f), KeepViolet, 1.5f, 8f); }
                            else
                            {
                                SolidPost(holder, "KeepFire", t.at, 1.2f, 1.6f);
                                SolidBox(holder, "KeepCrates", at(2.3f, 0.5f, 0.3f), new Vector3(1.1f, 1f, 2f), rot);
                                Lamp(holder, at(0, 1.1f, 0), KeepCandle, 2.8f, 13f);
                                KeepEmbers(fx, at(0, 0.9f, 0), KeepCandle);
                            }
                            break;
                        case "Well": SolidPost(holder, "KeepWell", t.at, 1.95f, 1.5f); Lamp(holder, at(0, 1.9f, 0), KeepViolet, 1.8f, 8f, false); break;
                        case "Deadwood":
                            SolidPost(holder, "KeepTree", t.at, 0.75f, 5f);
                            foreach (var q in new[] { new Vector3(2.4f, 4.6f, 0.4f), new Vector3(-1.9f, 4.4f, 1.4f), new Vector3(-0.6f, 4.2f, -2.4f) }) Lamp(holder, at(q.x, q.y, q.z), KeepPale, 1.5f, 9f);
                            break;
                        case "Tomb":
                            SolidBox(holder, "KeepTomb", at(0, 0.9f, 0), new Vector3(4.2f, 1.8f, 2.5f), rot);
                            foreach (float s in new[] { -1f, 1f }) Lamp(holder, at(s * 2.3f, 1f, -s * 1.4f), KeepCandle, 1.6f, 7f);
                            Lamp(holder, at(0, 1.7f, 0), KeepCandle, 1f, 5f, false);
                            break;
                        case "Wagon": SolidBox(holder, "KeepWagon", at(0, 1.2f, 0), new Vector3(4f, 2.4f, 2.4f), rot); break;
                    }
                    stood++;
                    continue;
                }
                Model(holder, "Keep/Colossus" + t.kind, t.at, rot, Vector3.one, wear);
                giants++;
                if (t.kind == 0)
                {
                    // (The band of the crown, open where the carpet goes through.)
                    for (int k = 0; k < 24; k++)
                    {
                        if (Mathf.Abs((k + 6) % 12 - 6) <= 1) continue;
                        float a = 15f * k, r = a * Mathf.Deg2Rad;
                        SolidBox(holder, "KeepCrown", at(5.25f * Mathf.Sin(r), 1.3f, 5.25f * Mathf.Cos(r)), new Vector3(1.5f, 2.6f, 0.8f), rot * Quaternion.Euler(0, a, 0));
                    }
                    foreach (float s in new[] { -1f, 1f }) Lamp(holder, at(s * 3.6f, 1.6f, s * 0.8f), KeepViolet, 2.2f, 11f, false);
                    StreetFx(fx, new StreetFxSpec
                    {
                        name = "KeepCrownMotes", mat = ArtFxGlow(), box = new Vector3(9f, 1f, 9f), rate = 5f, life0 = 2.5f, life1 = 5f, size = new Vector2(0.06f, 0.16f),
                        vel = new Vector3(0f, 0.7f, 0f), jitter = new Vector3(0.1f, 0.2f, 0.1f), noise = 0.25f, c0 = KeepViolet, c1 = Color.white,
                    }, at(0, 0.6f, 0));
                }
                else if (t.kind == 1)
                {
                    SolidPost(holder, "KeepHand", t.at, 2.1f, 6.4f);
                    Lamp(holder, at(0, 6.4f, 2.4f), KeepViolet, 3f, 17f, false);
                    StreetFx(fx, new StreetFxSpec
                    {
                        name = "KeepHandMotes", mat = ArtFxGlow(), box = new Vector3(1.4f, 1.8f, 1.4f), rate = 3f, life0 = 2f, life1 = 4f, size = new Vector2(0.08f, 0.2f),
                        vel = new Vector3(0f, 0.25f, 0f), jitter = new Vector3(0.3f, 0.2f, 0.3f), noise = 0.4f, c0 = KeepViolet, c1 = Color.white,
                    }, at(0, 6.6f, 1.1f));
                }
                else
                {
                    SolidBox(holder, "KeepHead", at(0, 2.1f, -1f), new Vector3(4.4f, 4.4f, 4.4f), rot);
                    SolidBox(holder, "KeepHead", at(0.2f, 1.4f, 2.9f), new Vector3(2.4f, 2.8f, 3.6f), rot);
                    Lamp(holder, at(-1.2f, 4.9f, 1.2f), KeepPale, 1.5f, 9f, false);
                }
            }
            // The vault's arches: from pillar to pillar two cells apart (three, over the carpet).
            foreach (var kv in pillars)
                foreach (var step in new[] { new Vector2Int(2, 0), new Vector2Int(0, 2), new Vector2Int(3, 0), new Vector2Int(0, 3) })
                {
                    ArtThing o;
                    if (kv.Value.kind != 0 || !pillars.TryGetValue(kv.Key + step, out o) || o.kind != 0 || Mathf.Abs(o.at.y - kv.Value.at.y) > 0.1f) continue;
                    Vector3 to = o.at - kv.Value.at, mid = (o.at + kv.Value.at) * 0.5f;
                    bool whole = g.Hash(kv.Key.x * 2 + step.x, kv.Key.y * 2 + step.y, 142) < 0.66f;
                    Model(holder, "Keep/Span" + (whole ? 0 : 1), mid, Quaternion.LookRotation(Vector3.Cross(to, Vector3.up)), new Vector3(to.magnitude / 16f, 1f, 1f), wear);
                    if (whole) Lamp(holder, mid + new Vector3(0, 11.2f, 0), KeepViolet, 3.4f, 21f);
                    spans++;
                }
            Debug.Log("[WizardsVRC World] " + plan.name + " (ruined keep): " + pillars.Count + " pillars, " + spans + " vault arches, " + giants + " pieces of the colossus and " + stood + " other things out on the floor, in " + plan.rooms.Count + " halls.");
        }

        // ------------------------------------------------------------------ in the floor

        /// <summary>Two mosaics in every hall that has room, and cracks here and there with light under them: none higher than a finger.</summary>
        private static void KeepFloor(Transform holder, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, object[] wear)
        {
            float cs = g.cell;
            var laid = new List<Vector3>();
            System.Func<Vector3, float, bool> clear = (p, r) =>
            {
                foreach (var t in plan.things) { Vector3 d = t.at - p; d.y = 0f; if (d.magnitude < t.radius * 0.8f + r) return false; }
                foreach (var q in laid) if ((q - p).magnitude < r + 4f) return false;
                Vector3 way = p - g.Local(plan.start), dir = ZoneGrid.ToLocalDir(plan.ahead);
                way.y = 0f;
                return Vector3.Cross(way, dir).magnitude > r + 2f;                               // (off the carpet)
            };
            int mosaics = 0, cracks = 0;
            foreach (var room in plan.rooms)
            {
                bool wide = room.width >= room.height;
                foreach (float q in new[] { 0.25f, 0.75f, 0.5f })
                {
                    var c = new Vector2Int(room.xMin + (int)((room.width - 1) * (wide ? q : 0.5f)), room.yMin + (int)((room.height - 1) * (wide ? 0.5f : q)));
                    Vector3 p = g.Local(c);
                    p.y = g.Elevation(c.x, c.y) + Lift;
                    if (!plan.cells.Contains(c) || !clear(p, 3.6f)) continue;
                    Model(holder, "Keep/Mosaic" + mosaics % 2, p, 15f * (mosaics % 3), 1f, wear);
                    Lamp(holder, p + new Vector3(0, 0.6f, 0), KeepPale, 0.6f, 4f, false);
                    laid.Add(p);
                    mosaics++;
                }
            }
            foreach (var c in plan.cells)
            {
                if (g.Hash(c.x, c.y, 330) > 0.085f || stairCells.Contains(c) || KeepSpecial(g, c)) continue;
                bool open = true;
                foreach (var d in ZoneGrid.Dirs) open &= plan.cells.Contains(c + d) && !stairCells.Contains(c + d) && g.Level(c + d) == g.Level(c);
                Vector3 p = g.Local(c);
                p.y = g.Elevation(c.x, c.y) + Lift;
                if (!open || !clear(p, 3.4f)) continue;
                float yaw = g.Hash(c.x, c.y, 331) * 360f;
                Model(holder, "Keep/Fissure" + cracks % 3, p, yaw, 1f, wear);
                foreach (float s in new[] { -1.8f, 1.2f }) Lamp(holder, p + Quaternion.Euler(0, yaw, 0) * new Vector3(0, 0.5f, s), KeepViolet, 1.1f, 4.5f);
                laid.Add(p);
                cracks++;
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (ruined keep): " + mosaics + " mosaics, " + cracks + " cracks in the floor.");
        }

        // ------------------------------------------------------------------ the way to the throne, and the throne

        /// <summary>The king's carpet from the way in, straight on for as far as the floor goes: a length to a cell, some torn, its ends in rags.</summary>
        private static void KeepProcession(Transform holder, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, object[] wear)
        {
            Quaternion rot = Quaternion.LookRotation(ZoneGrid.ToLocalDir(plan.ahead));
            int lengths = 0;
            for (Vector2Int c = plan.start + plan.ahead; plan.cells.Contains(c); c += plan.ahead)
            {
                if (stairCells.Contains(c)) continue;          // (stairs break it; it starts again past them)
                Vector2Int next = c + plan.ahead, last = c - plan.ahead;
                bool ends = !plan.cells.Contains(next) || stairCells.Contains(next) || g.Level(next) != g.Level(c), begins = c == plan.start + plan.ahead || stairCells.Contains(last);
                Vector3 p = g.Local(c);
                p.y = g.Elevation(c.x, c.y) + Lift;
                int kind = ends || begins ? 2 : g.Hash(c.x, c.y, 340) > 0.7f ? 1 : 0;
                Model(holder, "Keep/Carpet" + kind, p, begins && !ends ? rot * Quaternion.Euler(0, 180f, 0) : rot, new Vector3(1f, 1f, g.cell / 8f), wear);
                lengths++;
            }
            if (lengths == 0) Debug.Log("[WizardsVRC World] " + plan.name + " (ruined keep): no straight run from the way in for the carpet.");
        }

        /// <summary>
        /// The throne: the wall cell behind the last boss hollowed into an apse (Models/Keep/Apse): a dais too high to step
        /// up on, a stag's skull for a seat, a rose window over it.
        /// </summary>
        private static void KeepThrone(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, object[] wear)
        {
            float cs = g.cell;
            Vector3 w = g.Local(plan.endWall), into = -ZoneGrid.ToLocalDir(plan.endDir), side = Vector3.Cross(Vector3.up, into);
            w.y = g.Elevation(plan.boss.x, plan.boss.y) + Lift;
            Quaternion rot = Quaternion.LookRotation(into);
            const float H = 18f, daisH = 1.2f;
            Model(holder, "Keep/Apse", w, rot, new Vector3(cs / 8f, 1f, cs / 8f), wear);
            foreach (var d in ZoneGrid.Dirs)                    // (what shows of its far sides over the walls next to it)
            {
                Vector2Int n = plan.endWall + d;
                if (g.Walkable(n.x, n.y)) continue;
                Vector3 dir = ZoneGrid.ToLocalDir(d);
                Model(holder, "Keep/Back", w + dir * (cs * 0.5f), Quaternion.LookRotation(dir), new Vector3(cs / 8f, H, 1f), wear);
            }
            Model(holder, "Keep/Top0", w + new Vector3(0, H, 0), rot, new Vector3(cs / 8f, 1f, cs / 8f), wear);
            SolidBox(holder, "KeepApse", w - into * (cs * 0.5f - 0.75f) + new Vector3(0, H / 2f, 0), new Vector3(cs, H, 1.5f), rot);
            foreach (float s in new[] { -1f, 1f }) SolidBox(holder, "KeepApse", w + side * (s * (cs * 0.5f - 0.6f)) + into * 0.75f + new Vector3(0, H / 2f, 0), new Vector3(1.2f, H, cs - 1.5f), rot);
            SolidBox(holder, "KeepDais", w + into * 0.4f + new Vector3(0, daisH / 2f, 0), new Vector3(cs - 2.4f, daisH, cs - 1.4f), rot);
            SolidBox(holder, "KeepSeat", w - into * 0.9f + new Vector3(0, daisH + 2f, 0), new Vector3(2.8f, 4f, 2.2f), rot);

            Lamp(holder, w + into * 1.2f + new Vector3(0, 10.4f, 0), KeepViolet, 3.2f, 21f, false);
            Lamp(holder, w + into * 1.4f + new Vector3(0, 3.6f, 0), KeepPale, 2.2f, 10f);
            foreach (float s in new[] { -1f, 1f })
            {
                Vector3 p = w + into * (cs * 0.5f - 1.6f) + side * (s * (cs * 0.5f - 1.9f)) + new Vector3(0, daisH + 2.2f, 0);
                Lamp(holder, p + into * 0.8f, KeepViolet, 2.2f, 11f);
                KeepEmbers(fx, p, KeepViolet);
            }
            StreetFx(fx, new StreetFxSpec
            {
                name = "KeepRoseMotes", mat = ArtFxGlow(), box = new Vector3(3.6f, 3.6f, 0.6f), rate = 1.6f, life0 = 3f, life1 = 6f, size = new Vector2(0.06f, 0.14f),
                vel = into * 0.25f + new Vector3(0f, -0.12f, 0f), jitter = new Vector3(0.1f, 0.1f, 0.1f), noise = 0.25f, c0 = KeepViolet, c1 = Color.white,
            }, w - into * 1.6f + new Vector3(0, 10.8f, 0)).transform.localRotation = rot;
        }
    }
}
