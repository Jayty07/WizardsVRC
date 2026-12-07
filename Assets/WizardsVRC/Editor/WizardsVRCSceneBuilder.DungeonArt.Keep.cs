using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Ruined Keep look (the Hollow Keep): a royal castle with its roofs gone, under a violet dusk. It is laid out
    /// from the walls and the long axis of the place:
    ///   - The curtain: every building touching the keep is built as masonry instead of a house, 12 to 20 m high, with
    ///     merlons (some stretches gap-toothed), arrow slits and the odd lancet still lit, and a round turret wherever a
    ///     wall turns a corner into the open: slate-capped or broken off.
    ///   - The nave: across every passage up to three cells wide, a pointed arch rib still stands on its two piers,
    ///     one to each cell along; a few have lost one side.
    ///   - The procession: a violet carpet from the way in, straight on for as far as the floor goes, to the throne: an
    ///     apse hollowed out of the wall behind the last boss, with a dais, a high-backed crowned throne and a rose window
    ///     of violet glass over it.
    ///   - Along the walls: statues of the hollow kings (a light where the heart was), tattered banners, iron sconces
    ///     with violet flames; braziers or fallen masonry in the corners.
    ///   - In the air: slow wisps and a low mist.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static void KeepArt(Transform holder, Transform fx, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<ArtFace> faces,
            HashSet<Vector2Int> stairCells)
        {
            float cs = g.cell;
            Material stone = PsxTexMat("KeepArtStone", new Color(0.38f, 0.35f, 0.44f), TileTexture(TerrainTexDir + "/StoneWall.png"), 3.2f);
            Material dark = PsxTexMat("KeepArtStoneDark", new Color(0.2f, 0.18f, 0.25f), TileTexture(TerrainTexDir + "/StoneWall.png"), 2.4f);
            Material slate = PsxTexMat("KeepArtSlate", new Color(0.16f, 0.13f, 0.22f), TileTexture(StreetTexDir + "/Shingles.png"), 2f);
            Material iron = PMat("KeepArtIron", new Color(0.1f, 0.1f, 0.12f), 1f);
            Material gold = PMat("KeepArtGold", new Color(0.62f, 0.5f, 0.24f), 1f, new Color(0.08f, 0.06f, 0f));
            Material glow = PMat("KeepArtGlow", new Color(0.8f, 0.62f, 1f), 1f, new Color(0.62f, 0.36f, 1f));
            Material pane = PMat("KeepArtPane", new Color(0.5f, 0.3f, 0.85f), 1f, new Color(0.4f, 0.18f, 0.8f));
            Material cloth = PsxTexMat("KeepArtBanner", new Color(0.33f, 0.14f, 0.5f), TileTexture(StreetTexDir + "/Cloth.png"), 1.5f);
            Material carpet = PsxTexMat("KeepArtCarpet", new Color(0.3f, 0.1f, 0.38f), TileTexture(StreetTexDir + "/Velvet.png"), 1.6f);
            Color violet = new Color(0.72f, 0.5f, 1f);

            KeepCurtain(holder, g, plan, stone, iron, pane, slate, glow);
            KeepRibs(holder, g, plan, stone, dark);
            KeepProcession(holder, g, plan, stairCells, carpet, gold);
            if (plan.endWall.x >= 0 && plan.shell.Contains(plan.endWall)) KeepThrone(holder, fx, g, plan, stone, dark, iron, gold, glow, pane, violet);

            // ---- along the walls: a statue, a banner or a sconce on each face, by the cell's own number
            int statues = 0, banners = 0;
            foreach (var f in faces)
            {
                if (!f.building || !plan.shell.Contains(f.cell + f.dir)) continue;
                float pick = g.Hash(f.cell.x, f.cell.y, 300 + f.dir.x * 3 + f.dir.y);
                Quaternion rot = Quaternion.LookRotation(f.into);
                if (pick < 0.12f && ArtFree(g, f.cell, stairCells))
                {
                    KeepStatue(holder, f.at + f.into * 1.15f, rot, f.into, stone, dark, iron, gold, glow);
                    statues++;
                }
                else if (pick < 0.34f)
                {
                    // A banner in three tatters of different lengths, on an iron rod.
                    Vector3 top = f.at + f.into * 0.2f + new Vector3(0, 9.5f, 0);
                    Deco(holder, PrimitiveType.Cube, "KeepBannerRod", top + f.into * 0.05f, new Vector3(2.1f, 0.12f, 0.12f), iron, rot, false);
                    for (int k = 0; k < 3; k++)
                    {
                        float len = 3.2f + g.Hash(f.cell.x + k, f.cell.y, 310 + f.dir.x + f.dir.y * 3) * 2.4f;
                        Deco(holder, PrimitiveType.Cube, "KeepBanner", top + f.along * ((k - 1) * 0.62f) - new Vector3(0, len / 2f, 0), new Vector3(0.58f, len, 0.05f), cloth, rot, false);
                    }
                    Shape(holder, "KeepBannerCrown", DressTorusThin(), top + f.into * 0.07f - new Vector3(0, 1.3f, 0), new Vector3(0.9f, 0.9f, 0.9f), gold, false,
                        Quaternion.FromToRotation(Vector3.up, f.into));
                    banners++;
                }
                else if (pick < 0.6f)
                {
                    Vector3 at = f.at + new Vector3(0, 3.3f, 0);
                    Deco(holder, PrimitiveType.Cube, "KeepSconceArm", at + f.into * 0.28f, new Vector3(0.14f, 0.14f, 0.56f), iron, rot, false);
                    Shape(holder, "KeepSconceCup", DressPot(), at + f.into * 0.56f, new Vector3(0.42f, 0.3f, 0.42f), iron, false, Quaternion.identity);
                    Shape(holder, "KeepSconceFlame", GemMesh(), at + f.into * 0.56f + new Vector3(0, 0.6f, 0), new Vector3(0.26f, 0.55f, 0.26f), glow, false, Quaternion.identity);
                }
            }

            // ---- in the corners: a brazier burning violet, or masonry that has come down
            int corners = 0, fires = 0;
            foreach (var c in plan.cells)
            {
                Vector3 a, b;
                if (!ArtFree(g, c, stairCells) || !ArtCorner(g, c, out a, out b)) continue;
                Vector3 p = g.Local(c) + (a + b) * (cs * 0.5f - 1.3f);
                p.y = g.Elevation(c.x, c.y) + Lift;
                corners++;
                if (g.Hash(c.x, c.y, 320) < 0.5f)
                {
                    Shape(holder, "KeepBrazierStand", CylMesh(), p + new Vector3(0, 0.8f, 0), new Vector3(0.3f, 0.8f, 0.3f), iron, true, Quaternion.identity);
                    Shape(holder, "KeepBrazierBowl", DressPot(), p + new Vector3(0, 1.6f, 0), new Vector3(1.3f, 0.6f, 1.3f), iron, false, Quaternion.identity);
                    Shape(holder, "KeepBrazierFire", GemMesh(), p + new Vector3(0, 2.75f, 0), new Vector3(0.7f, 1.3f, 0.7f), glow, false, Quaternion.identity);
                    if (fires++ < 10)
                        StreetFx(fx, new StreetFxSpec
                        {
                            name = "KeepEmbers", mat = ArtFxGlow(), box = new Vector3(0.6f, 0.1f, 0.6f), rate = 4f, life0 = 1.4f, life1 = 2.8f, size = new Vector2(0.05f, 0.12f),
                            vel = new Vector3(0f, 0.8f, 0f), jitter = new Vector3(0.25f, 0.3f, 0.25f), noise = 0.3f, c0 = violet, c1 = Color.white,
                        }, p + new Vector3(0, 2.8f, 0));
                }
                else
                {
                    // Three drums of a fallen column and the stones that came with it.
                    Vector3 lie = (a - b).normalized;
                    for (int k = 0; k < 3; k++)
                        Shape(holder, "KeepFallenDrum", CylMesh(), p + lie * ((k - 1) * 1.25f) + (a + b) * (k * 0.12f) + new Vector3(0, 0.5f, 0), new Vector3(1f, 0.55f, 1f), stone, k == 1,
                            Quaternion.FromToRotation(Vector3.up, lie) * Quaternion.Euler(0, 0, k * 7f));
                    Shape(holder, "KeepRubble", BlobMesh(), p + (a + b) * 0.5f + new Vector3(0, 0.35f, 0), new Vector3(1.5f, 0.9f, 1.2f), dark, false, Quaternion.Euler(0, 40f, 0));
                    Shape(holder, "KeepRubble", BlobMesh(), p - lie * 0.9f + new Vector3(0, 0.25f, 0), new Vector3(0.9f, 0.6f, 1f), stone, false, Quaternion.Euler(0, 10f, 12f));
                }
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
                        vel = new Vector3(0f, 0.06f, 0f), jitter = new Vector3(0.3f, 0.15f, 0.3f), noise = 0.5f, c0 = violet, c1 = new Color(0.9f, 0.85f, 1f),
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
            Debug.Log("[WizardsVRC World] " + plan.name + " (ruined keep): " + statues + " statues, " + banners + " banners, " + corners + " dressed corners.");
        }

        /// <summary>The buildings round the keep as curtain wall: masonry, merlons, slits and lancets, and turrets at the outward corners.</summary>
        private static void KeepCurtain(Transform holder, ZoneGrid g, DungeonArtPlan plan, Material stone, Material iron, Material pane, Material slate, Material glow)
        {
            float cs = g.cell;
            var height = new Dictionary<Vector2Int, float>();
            foreach (var r in RectsAt(g, (x, y) => plan.shell.Contains(new Vector2Int(x, y)) && new Vector2Int(x, y) != plan.endWall, 3, 3))
            {
                Vector3 c = RectCenter(g, r);
                bool edge = r.xMin == 0 || r.yMin == 0 || r.xMax == g.width || r.yMax == g.height;
                float h = 12f + Mathf.Round(g.Hash(r.xMin, r.yMin, 71) * 3f) * 1.5f + (edge ? 3f : 0f);
                Block(holder, "KeepCurtain", c + new Vector3(0, h / 2f, 0), new Vector3(r.width * cs, h, r.height * cs), stone);
                for (int y = r.yMin; y < r.yMax; y++)
                    for (int x = r.xMin; x < r.xMax; x++)
                    {
                        height[new Vector2Int(x, y)] = h;
                        foreach (var d in ZoneGrid.Dirs)
                        {
                            if (!g.Walkable(x + d.x, y + d.y)) continue;
                            Vector3 dir = ZoneGrid.ToLocalDir(d), side = Vector3.Cross(Vector3.up, dir);
                            Quaternion rot = Quaternion.LookRotation(dir);
                            // Merlons, oversailing the wall a hand's width; a gap-toothed stretch here and there.
                            Vector3 top = g.Local(x, y) + dir * (cs * 0.5f - 0.3f) + new Vector3(0, h, 0);
                            bool broken = g.Hash(x, y, 80 + d.x * 3 + d.y) > 0.72f;
                            for (int k = 0; k < 3; k++)
                            {
                                if (broken && k == 1) continue;
                                float mh = broken && k == 2 ? 0.7f : 1.5f;
                                Deco(holder, PrimitiveType.Cube, "KeepMerlon", top + side * ((k - 1) * 2.5f) + new Vector3(0, mh / 2f, 0), new Vector3(1.4f, mh, 0.9f), stone, rot, false);
                            }
                            // An arrow slit, or a lancet still lit from within.
                            Vector3 face = g.Local(x, y) + dir * (cs * 0.5f + 0.04f);
                            float pick = g.Hash(x, y, 90 + d.x + d.y * 5);
                            if (pick > 0.7f)
                                Deco(holder, PrimitiveType.Cube, "KeepLancet", face + new Vector3(0, 6.4f, 0), new Vector3(0.9f, 2.6f, 0.1f), pane, rot, false);
                            else if (pick > 0.3f)
                                Deco(holder, PrimitiveType.Cube, "KeepSlit", face + new Vector3(0, 5.4f, 0), new Vector3(0.3f, 2.2f, 0.1f), iron, rot, false);
                        }
                    }
            }

            // A round turret wherever the curtain turns a corner out into the open (open ground on two sides at right angles).
            int turrets = 0;
            foreach (var c in plan.shell)
            {
                float h;
                if (!height.TryGetValue(c, out h)) continue;
                for (int i = 0; i < 4; i++)
                {
                    Vector2Int a = ZoneGrid.Dirs[i], b = ZoneGrid.Dirs[(i + 1) % 4];
                    if (!g.Walkable(c.x + a.x, c.y + a.y) || !g.Walkable(c.x + b.x, c.y + b.y)) continue;
                    // (It stands 0.9 m out over the open ground on both sides: not where someone or something stands there.)
                    if (KeepSpecial(g, c + a) || KeepSpecial(g, c + b) || KeepSpecial(g, c + a + b)) continue;
                    Vector3 p = g.Local(c) + (ZoneGrid.ToLocalDir(a) + ZoneGrid.ToLocalDir(b)) * (cs * 0.5f - 1.7f);
                    float th = h + 5f + g.Hash(c.x, c.y, 100 + i) * 3f;
                    Shape(holder, "KeepTurret", CylMesh(), p + new Vector3(0, th / 2f, 0), new Vector3(5.2f, th / 2f, 5.2f), stone, true, Quaternion.identity);
                    Shape(holder, "KeepTurretBand", CylMesh(), p + new Vector3(0, th - 0.9f, 0), new Vector3(5.9f, 0.35f, 5.9f), stone, false, Quaternion.Euler(0, 22.5f, 0));
                    if (g.Hash(c.x, c.y, 110 + i) < 0.6f)
                    {
                        Shape(holder, "KeepTurretRoof", ConeMesh(), p + new Vector3(0, th + 2.9f, 0), new Vector3(6.6f, 5.8f, 6.6f), slate, false, Quaternion.Euler(0, 22.5f, 0));
                        Shape(holder, "KeepTurretFinial", GemMesh(), p + new Vector3(0, th + 6.3f, 0), new Vector3(0.5f, 1.2f, 0.5f), glow, false, Quaternion.identity);
                    }
                    else
                    {
                        // Broken off: a jagged stump of the next storey.
                        Shape(holder, "KeepTurretStump", CylMesh(), p + new Vector3(0.5f, th + 0.8f, -0.3f), new Vector3(3.6f, 1f, 3.6f), stone, false, Quaternion.Euler(9f, 30f, 6f));
                        Shape(holder, "KeepTurretStump", BlobMesh(), p + new Vector3(-0.9f, th + 0.5f, 0.7f), new Vector3(2.2f, 1.6f, 1.8f), stone, false, Quaternion.Euler(0, 50f, 0));
                    }
                    turrets++;
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (ruined keep): curtain wall over " + height.Count + " cells, " + turrets + " turrets.");
        }

        /// <summary>A cell with the way in, an NPC, a quest point or a landmark on it.</summary>
        private static bool KeepSpecial(ZoneGrid g, Vector2Int c)
        {
            char ch = g.At(c.x, c.y);
            return ch == 'S' || g.IsCustom(ch);
        }

        /// <summary>
        /// Pointed arch ribs across every passage one to three cells wide with buildings both sides, one to each cell
        /// along it (the default keep has ten: six over the gate passage and the throne approach, four over the chapel's). Each half of a rib is an arc struck from beyond the middle, so they meet in a point; the rise is 0.6
        /// of the span, which keeps all but the last 2.4 m at each wall well over head height.
        /// </summary>
        private static void KeepRibs(Transform holder, ZoneGrid g, DungeonArtPlan plan, Material stone, Material dark)
        {
            float cs = g.cell;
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
                    Vector2Int after = c + across * n;
                    if (g.At(after.x, after.y) != '#' || !plan.shell.Contains(after)) continue;
                    if (g.Level(c) != g.Level(c + across * (n - 1)) || KeepSpecial(g, c) || KeepSpecial(g, c + across * (n - 1))) continue;

                    Vector3 ax = ZoneGrid.ToLocalDir(across), run = Vector3.Cross(Vector3.up, ax);
                    Vector3 mid = (g.Local(c) + g.Local(c + across * (n - 1))) * 0.5f;
                    mid.y = g.Elevation(c.x, c.y) + Lift;
                    float half = n * cs * 0.5f - 0.6f;          // from the middle to a pier's middle
                    const float pierH = 7f;
                    foreach (float s in new[] { -1f, 1f })
                    {
                        Deco(holder, PrimitiveType.Cube, "KeepPier", mid + ax * (s * half) + new Vector3(0, pierH / 2f, 0), new Vector3(1.1f, pierH, 1.1f), stone, Quaternion.identity, true);
                        Deco(holder, PrimitiveType.Cube, "KeepPierCap", mid + ax * (s * half) + new Vector3(0, pierH + 0.2f, 0), new Vector3(1.5f, 0.4f, 1.5f), dark, Quaternion.identity, false);
                    }
                    // One half's arc: from the springing at (-half, 0) up to the point at (0, rise), struck from (cx, 0).
                    float rise = 1.2f * half, cx = (rise * rise - half * half) / (2f * half), radius = cx + half;
                    float a0 = Mathf.PI, a1 = Mathf.Atan2(rise, -cx);
                    bool lost = g.Hash(c.x, c.y, 120 + pass) > 0.74f;   // one side's upper stones have fallen
                    const int segs = 5;
                    Vector3 springing = mid + new Vector3(0, pierH + 0.4f, 0);
                    foreach (float s in new[] { -1f, 1f })
                        for (int i = 0; i < segs; i++)
                        {
                            if (lost && s > 0f && i >= 2) continue;
                            float t0 = Mathf.Lerp(a0, a1, i / (float)segs), t1 = Mathf.Lerp(a0, a1, (i + 1) / (float)segs);
                            Vector3 p0 = springing + ax * (s * (cx + radius * Mathf.Cos(t0))) + Vector3.up * (radius * Mathf.Sin(t0));
                            Vector3 p1 = springing + ax * (s * (cx + radius * Mathf.Cos(t1))) + Vector3.up * (radius * Mathf.Sin(t1));
                            ArtBeam(holder, "KeepRib", p0, p1 + (p1 - p0).normalized * 0.12f, 0.8f, 0.9f, stone, run, false);
                        }
                    if (!lost) Deco(holder, PrimitiveType.Cube, "KeepRibKey", springing + Vector3.up * (rise + 0.1f), new Vector3(1.1f, 1.3f, 1.1f), dark, Quaternion.LookRotation(run), false);
                    ribs++;
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (ruined keep): " + ribs + " arch ribs.");
        }

        /// <summary>A carpet from the way in, straight on for as far as the floor goes, 3 m wide with a gold edge each side.</summary>
        private static void KeepProcession(Transform holder, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, Material carpet, Material gold)
        {
            float cs = g.cell;
            Vector2Int fwd = new Vector2Int(0, -1);
            float bestDot = float.MinValue;
            foreach (var d in ZoneGrid.Dirs)
            {
                float dot = Vector3.Dot(ZoneGrid.ToLocalDir(d), plan.inward);
                if (dot > bestDot) { bestDot = dot; fwd = d; }
            }
            Vector3 dir = ZoneGrid.ToLocalDir(fwd), side = Vector3.Cross(Vector3.up, dir);
            Quaternion rot = Quaternion.LookRotation(dir);
            // Runs of cells at one height (stairs break it; the carpet starts again past them).
            Vector2Int c = plan.start + fwd;
            int strips = 0;
            while (plan.cells.Contains(c))
            {
                if (stairCells.Contains(c)) { c += fwd; continue; }
                Vector2Int first = c;
                int n = 0;
                while (plan.cells.Contains(c) && !stairCells.Contains(c) && g.Level(c) == g.Level(first)) { n++; c += fwd; }
                Vector3 mid = (g.Local(first) + g.Local(first + fwd * (n - 1))) * 0.5f;
                mid.y = g.Elevation(first.x, first.y) + Lift + 0.025f;
                Deco(holder, PrimitiveType.Cube, "KeepCarpet", mid, new Vector3(3f, 0.05f, n * cs), carpet, rot, false);
                foreach (float s in new[] { -1f, 1f })
                    Deco(holder, PrimitiveType.Cube, "KeepCarpetEdge", mid + side * (s * 1.62f), new Vector3(0.18f, 0.05f, n * cs), gold, rot, false);
                strips++;
            }
            if (strips == 0) Debug.Log("[WizardsVRC World] " + plan.name + " (ruined keep): no straight run from the way in for the carpet.");
        }

        /// <summary>
        /// The throne: the wall cell behind the last boss hollowed into an apse (back and side walls, a lintel high over
        /// its mouth), a dais too high to step up on, the throne with its crowned back, two braziers, and a rose window
        /// of violet panes in a stone ring on the back wall.
        /// </summary>
        private static void KeepThrone(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, Material stone, Material dark, Material iron, Material gold,
            Material glow, Material pane, Color violet)
        {
            float cs = g.cell;
            Vector3 w = g.Local(plan.endWall);
            Vector3 into = -ZoneGrid.ToLocalDir(plan.endDir), side = Vector3.Cross(Vector3.up, into);
            Quaternion rot = Quaternion.LookRotation(into);
            const float H = 18f, daisH = 1.2f;
            Block(holder, "KeepApseBack", w - into * (cs * 0.5f - 0.75f) + new Vector3(0, H / 2f, 0), new Vector3(cs, H, 1.5f), stone, rot);
            foreach (float s in new[] { -1f, 1f })
                Block(holder, "KeepApseSide", w + side * (s * (cs * 0.5f - 0.6f)) + into * 0.75f + new Vector3(0, H / 2f, 0), new Vector3(1.2f, H, cs - 1.5f), stone, rot);
            Block(holder, "KeepApseLintel", w + into * 0.75f + new Vector3(0, H - 1.5f, 0), new Vector3(cs - 2.4f, 3f, cs - 1.5f), stone, rot);
            Block(holder, "KeepDais", w + into * 0.75f + new Vector3(0, daisH / 2f, 0), new Vector3(cs - 2.4f, daisH, cs - 1.5f), dark, rot);
            Deco(holder, PrimitiveType.Cube, "KeepDaisTrim", w + into * (cs * 0.5f - 0.1f) + new Vector3(0, daisH + 0.05f, 0), new Vector3(cs - 2.4f, 0.1f, 0.2f), gold, rot, false);

            // The throne.
            Vector3 seat = w - into * 0.4f + new Vector3(0, daisH, 0);
            Deco(holder, PrimitiveType.Cube, "KeepThroneSeat", seat + new Vector3(0, 0.45f, 0), new Vector3(2.2f, 0.9f, 1.8f), dark, rot, false);
            Deco(holder, PrimitiveType.Cube, "KeepThroneBack", seat - into * 1.1f + new Vector3(0, 2.8f, 0), new Vector3(2.5f, 5.6f, 0.5f), dark, rot, false);
            foreach (float s in new[] { -1f, 1f })
            {
                Deco(holder, PrimitiveType.Cube, "KeepThroneArm", seat + side * (s * 1.3f) + new Vector3(0, 0.95f, 0), new Vector3(0.4f, 1.9f, 1.8f), dark, rot, false);
                Shape(holder, "KeepThroneKnob", GemMesh(), seat + side * (s * 1.3f) + into * 0.7f + new Vector3(0, 2.15f, 0), new Vector3(0.45f, 0.5f, 0.45f), gold, false, Quaternion.identity);
            }
            for (int k = -1; k <= 1; k++)
                Shape(holder, "KeepThroneCrown", ConeMesh(), seat - into * 1.1f + side * (k * 0.85f) + new Vector3(0, 5.6f + (k == 0 ? 1.1f : 0.8f), 0),
                    new Vector3(0.6f, k == 0 ? 2.2f : 1.6f, 0.6f), gold, false, Quaternion.identity);
            Shape(holder, "KeepThroneHeart", GemMesh(), seat - into * 0.8f + new Vector3(0, 4.3f, 0), new Vector3(0.7f, 0.9f, 0.3f), glow, false, rot);

            // Two braziers on the dais.
            foreach (float s in new[] { -1f, 1f })
            {
                Vector3 p = w + into * (cs * 0.5f - 1f) + side * (s * (cs * 0.5f - 2f)) + new Vector3(0, daisH, 0);
                Shape(holder, "KeepDaisBrazier", CylMesh(), p + new Vector3(0, 0.7f, 0), new Vector3(0.25f, 0.7f, 0.25f), iron, false, Quaternion.identity);
                Shape(holder, "KeepDaisBrazier", DressPot(), p + new Vector3(0, 1.4f, 0), new Vector3(0.9f, 0.5f, 0.9f), iron, false, Quaternion.identity);
                Shape(holder, "KeepDaisFire", GemMesh(), p + new Vector3(0, 2.35f, 0), new Vector3(0.5f, 0.95f, 0.5f), glow, false, Quaternion.identity);
                StreetFx(fx, new StreetFxSpec
                {
                    name = "KeepThroneEmbers", mat = ArtFxGlow(), box = new Vector3(0.5f, 0.1f, 0.5f), rate = 4f, life0 = 1.4f, life1 = 2.8f, size = new Vector2(0.05f, 0.12f),
                    vel = new Vector3(0f, 0.8f, 0f), jitter = new Vector3(0.25f, 0.3f, 0.25f), noise = 0.3f, c0 = violet, c1 = Color.white,
                }, p + new Vector3(0, 2.4f, 0));
            }

            // The rose window: a stone ring on the back wall, eight panes round one.
            Vector3 rose = w - into * (cs * 0.5f - 1.5f - 0.14f) + new Vector3(0, 11.2f, 0);
            Quaternion flat = Quaternion.FromToRotation(Vector3.up, into);
            // (The ring's outer edge, 2.7 m out, clears the apse's side walls; the panes sit inside its inner edge.)
            Shape(holder, "KeepRoseRing", DressTorusFat(), rose, new Vector3(4.2f, 4.2f, 4.2f), stone, false, flat);
            Shape(holder, "KeepRoseEye", GemMesh(), rose, new Vector3(1.05f, 0.22f, 1.05f), glow, false, flat);
            for (int k = 0; k < 8; k++)
            {
                float a = k / 8f * Mathf.PI * 2f;
                Vector3 at = rose + (side * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a)) * 0.98f;
                Shape(holder, "KeepRosePane", GemMesh(), at, new Vector3(0.72f, 0.2f, 0.72f), pane, false, flat);
            }
            StreetFx(fx, new StreetFxSpec
            {
                name = "KeepRoseMotes", mat = ArtFxGlow(), box = new Vector3(3.6f, 3.6f, 0.6f), rate = 1.6f, life0 = 3f, life1 = 6f, size = new Vector2(0.06f, 0.14f),
                vel = into * 0.25f + new Vector3(0f, -0.12f, 0f), jitter = new Vector3(0.1f, 0.1f, 0.1f), noise = 0.25f, c0 = violet, c1 = Color.white,
            }, rose + into * 0.8f).transform.localRotation = rot;
        }

        /// <summary>A hollow king on a plinth against the wall: robed, crowned, a sword point-down before him, a light where the heart was.</summary>
        private static void KeepStatue(Transform holder, Vector3 at, Quaternion rot, Vector3 into, Material stone, Material dark, Material iron, Material gold, Material glow)
        {
            Deco(holder, PrimitiveType.Cube, "KeepPlinth", at + new Vector3(0, 0.5f, 0), new Vector3(1.4f, 1f, 1.4f), dark, rot, true);
            Shape(holder, "KeepKingRobe", ConeMesh(), at + new Vector3(0, 2.3f, 0), new Vector3(1.5f, 3.2f, 1.2f), stone, false, rot);
            Deco(holder, PrimitiveType.Cube, "KeepKingShoulders", at + new Vector3(0, 3.3f, 0), new Vector3(1.4f, 0.5f, 0.7f), stone, rot, false);
            Deco(holder, PrimitiveType.Sphere, "KeepKingHead", at + new Vector3(0, 3.95f, 0), new Vector3(0.7f, 0.8f, 0.7f), stone, rot, false);
            Shape(holder, "KeepKingCrown", DressTorusFat(), at + new Vector3(0, 4.35f, 0), new Vector3(0.7f, 0.9f, 0.7f), gold, false, Quaternion.identity);
            Shape(holder, "KeepKingHeart", GemMesh(), at + into * 0.3f + new Vector3(0, 2.9f, 0), new Vector3(0.34f, 0.44f, 0.2f), glow, false, rot);
            Deco(holder, PrimitiveType.Cube, "KeepKingSword", at + into * 0.62f + new Vector3(0, 2.1f, 0), new Vector3(0.14f, 2.2f, 0.08f), iron, rot, false);
            Deco(holder, PrimitiveType.Cube, "KeepKingHilt", at + into * 0.62f + new Vector3(0, 3.05f, 0), new Vector3(0.7f, 0.12f, 0.12f), gold, rot, false);
        }
    }
}
