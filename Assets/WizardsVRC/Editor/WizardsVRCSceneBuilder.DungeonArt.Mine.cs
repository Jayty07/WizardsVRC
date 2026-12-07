using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Timber Mine look (Copperbottom Mine): the one dungeon that is truly underground. It is laid out from the ways
    /// through it:
    ///   - The roof: rock closes over the whole mine and the rock round it, 13.5 m up, hung with stalactites and
    ///     boulders, with a skirt of rock down to the tops of the walls so no sky shows. From the camp it is a mesa.
    ///   - The railway: a narrow-gauge track from the mouth to the last boss and on to the end wall, with a branch to
    ///     every other ring. Rails and ties lie under 7 cm, so a duel ring sits over them.
    ///   - Stulls: round timbers wedged wall to wall across every gallery up to five cells wide, 11 m up, each with a
    ///     lantern hung under it for every cell it crosses.
    ///   - The mouth: a timber portal with the mine's name on a board, and a headframe on the mesa above it, its sheave
    ///     wheels and lantern seen from the whole camp.
    ///   - The smelter: the end wall behind the last boss hollowed into a furnace, a crucible tipped to pour into a
    ///     trough, and a flue smoking on the mesa top.
    ///   - Along the walls: veins of copper and verdigris, raking shores with plank lagging, ore heaps in the corners.
    ///   - In the air: grit sifting down, drips, sparks over the crucible.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static void MineArt(Transform holder, Transform fx, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<ArtFace> faces, List<Vector2Int> rings,
            HashSet<Vector2Int> stairCells)
        {
            float cs = g.cell;
            float roofY = plan.floor + 13.5f;      // the underside
            const float roofT = 5f;
            Material rock = PsxTexMat("MineArtRock", z.buildingColor, TileTexture(TerrainTexDir + "/MineRock.png"), 4f);
            Material roofRock = PsxTexMat("MineArtRoof", new Color(0.25f, 0.2f, 0.18f), TileTexture(TerrainTexDir + "/MineRock.png"), 5f);
            Material timber = PsxTexMat("MineArtTimber", new Color(0.46f, 0.32f, 0.2f), TileTexture(StreetTexDir + "/Timber.png"), 1.4f);
            Material tie = PsxTexMat("MineArtTie", new Color(0.3f, 0.21f, 0.14f), TileTexture(TerrainTexDir + "/WoodPlanks.png"), 1.2f);
            Material rail = PMat("MineArtRail", new Color(0.24f, 0.22f, 0.22f), 1f);
            Material iron = PMat("MineArtIron", new Color(0.14f, 0.13f, 0.13f), 1f);
            Material copper = PMat("MineArtCopper", new Color(0.95f, 0.5f, 0.25f), 1f, new Color(0.8f, 0.3f, 0.08f));
            Material verdigris = PMat("MineArtVerdigris", new Color(0.3f, 0.78f, 0.64f), 1f, new Color(0.08f, 0.42f, 0.34f));
            Material lantern = PMat("MineArtLantern", new Color(1f, 0.82f, 0.45f), 1f, new Color(1f, 0.62f, 0.22f));
            Material molten = PMat("MineArtMolten", new Color(1f, 0.6f, 0.2f), 1f, new Color(1f, 0.42f, 0.08f));
            Vector2Int fwd = new Vector2Int(0, -1);
            float bestDot = float.MinValue;
            foreach (var d in ZoneGrid.Dirs)
            {
                float dot = Vector3.Dot(ZoneGrid.ToLocalDir(d), plan.inward);
                if (dot > bestDot) { bestDot = dot; fwd = d; }
            }

            var roofed = MineRoof(holder, g, plan, roofY, roofT, roofRock);
            MineRailway(holder, g, z, plan, rings, tie, rail, iron, timber, copper);
            int stulls = MineStulls(holder, g, plan, plan.floor + 11.2f, roofY, timber, iron, lantern);
            MineMouth(holder, g, plan, fwd, roofY + roofT, timber, iron, lantern);
            if (plan.endWall.x >= 0) MineSmelter(holder, fx, g, plan, roofY, roofT, rock, iron, molten, ArtFree(g, plan.endWall - plan.endDir, stairCells));

            // ---- along the walls: veins in the rock, and here and there shores holding it back
            int veins = 0, shores = 0;
            foreach (var f in faces)
            {
                if (!f.building || f.cell + f.dir == plan.endWall) continue;
                int salt = 400 + f.dir.x * 3 + f.dir.y;
                float pick = g.Hash(f.cell.x, f.cell.y, salt);
                if (pick < 0.36f)
                {
                    // One to three streaks of ore slanting across the face, 8 cm proud of it.
                    int n = 1 + Mathf.FloorToInt(g.Hash(f.cell.x, f.cell.y, salt + 20) * 3f);
                    for (int k = 0; k < n; k++)
                    {
                        float len = 1.8f + g.Hash(f.cell.x + k, f.cell.y + k, salt + 50) * 2.4f;
                        // (Kept on its own face: a streak never runs out past the end of a wall.)
                        float u = (g.Hash(f.cell.x + k, f.cell.y, salt + 30) - 0.5f) * 2f * (cs * 0.5f - 0.2f - len * 0.5f);
                        float y = 1.4f + g.Hash(f.cell.x, f.cell.y + k, salt + 40) * 5f;
                        float lean = (g.Hash(f.cell.x - k, f.cell.y, salt + 60) - 0.5f) * 70f;
                        Deco(holder, PrimitiveType.Cube, "MineVein", f.at + f.into * 0.08f + f.along * u + new Vector3(0, y, 0), new Vector3(len, 0.22f, 0.14f),
                            (f.cell.x + f.cell.y + k) % 3 == 0 ? verdigris : copper, Quaternion.LookRotation(f.into) * Quaternion.Euler(0, 0, lean), false);
                        veins++;
                    }
                }
                else if (pick > 0.8f && ArtFree(g, f.cell, stairCells))
                {
                    // Two raking shores and three boards of lagging behind them.
                    foreach (float s in new[] { -1f, 1f })
                        ArtBeam(holder, "MineShore", f.at + f.along * (s * 1.7f) + f.into * 1.9f, f.at + f.along * (s * 1.7f) + f.into * 0.25f + new Vector3(0, 5.2f, 0),
                            0.36f, 0.36f, timber, f.along, false);
                    for (int k = 0; k < 3; k++)
                        Deco(holder, PrimitiveType.Cube, "MineLagging", f.at + f.into * 0.12f + new Vector3(0, 1.2f + k * 1.4f, 0), new Vector3(cs * 0.62f, 0.36f, 0.09f), tie,
                            Quaternion.LookRotation(f.into) * Quaternion.Euler(0, 0, (k - 1) * 2.5f), false);
                    shores++;
                }
            }

            // ---- in the corners: ore heaps, and stalagmites where nothing has been dug
            foreach (var c in plan.cells)
            {
                Vector3 a, b;
                if (!ArtFree(g, c, stairCells) || !ArtCorner(g, c, out a, out b)) continue;
                Vector3 p = g.Local(c) + (a + b) * (cs * 0.5f - 1.3f);
                p.y = g.Elevation(c.x, c.y) + Lift;
                if (g.Hash(c.x, c.y, 470) < 0.5f)
                {
                    Shape(holder, "MineOreHeap", BlobMesh(), p + new Vector3(0, 0.45f, 0), new Vector3(2.2f, 1.3f, 1.9f), rock, true, Quaternion.Euler(0, g.Hash(c.x, c.y, 471) * 90f, 0));
                    for (int k = 0; k < 4; k++)
                        Shape(holder, "MineOreGlint", GemMesh(), p + Quaternion.Euler(0, k * 90f + 20f, 0) * new Vector3(0.62f, 0.75f + (k % 2) * 0.2f, 0), Vector3.one * (0.22f + (k % 3) * 0.06f),
                            k % 2 == 0 ? copper : verdigris, false, Quaternion.Euler(20f * k, 0, 35f));
                }
                else
                    for (int k = 0; k < 3; k++)
                    {
                        float h = 1.6f + g.Hash(c.x + k, c.y, 472) * 1.8f;
                        Shape(holder, "MineStalagmite", ConeMesh(), p + (a - b).normalized * ((k - 1) * 0.8f) + new Vector3(0, h / 2f, 0), new Vector3(0.7f + k * 0.15f, h, 0.7f + k * 0.15f),
                            rock, k == 1, Quaternion.identity);
                    }
            }

            // ---- in the air: grit sifting from the roof, a drip here and there
            int dust = 0, drips = 0;
            foreach (var c in plan.cells)
            {
                Vector3 p = g.Local(c);
                if (c.x % 4 == 1 && c.y % 4 == 1 && dust < 26)
                {
                    dust++;
                    StreetFx(fx, new StreetFxSpec
                    {
                        name = "MineGrit", mat = ArtFxDot(), box = new Vector3(cs * 2f, 0.3f, cs * 2f), rate = 4f, life0 = 6f, life1 = 9f, size = new Vector2(0.04f, 0.09f),
                        vel = new Vector3(0f, -1.1f, 0f), jitter = new Vector3(0.2f, 0.15f, 0.2f), noise = 0.25f, alpha = 0.7f,
                        c0 = new Color(0.75f, 0.62f, 0.48f), c1 = new Color(0.9f, 0.8f, 0.65f),
                    }, new Vector3(p.x, roofY - 0.6f, p.z));
                }
                if (c.x % 5 == 2 && c.y % 3 == 0 && drips < 12 && !stairCells.Contains(c))
                {
                    drips++;
                    StreetFx(fx, new StreetFxSpec
                    {
                        name = "MineDrips", mat = ArtFxDrip(), box = new Vector3(2f, 0.1f, 2f), rate = 0.7f, life0 = 1.5f, life1 = 1.7f, size = new Vector2(0.16f, 0.24f),
                        gravity = 1f, alpha = 0.9f, c0 = new Color(0.55f, 0.75f, 0.8f), c1 = new Color(0.55f, 0.75f, 0.8f),
                    }, new Vector3(p.x, roofY - 0.4f, p.z));
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (timber mine): rock roof over " + roofed + " cells, " + stulls + " stulls, " + veins + " ore veins, " +
                      shores + " shored faces.");
        }

        /// <summary>
        /// The rock roof: slabs over the mine's cells and every building within two cells of them, their undersides at
        /// 'roofY'; a skirt of rock from 7 m up round the outside (set 20 cm inside the rock faces it stands over, so the
        /// two never lie in one plane); stalactites and boulders under it; a few great lumps on top. Returns the cells roofed.
        /// </summary>
        private static int MineRoof(Transform holder, ZoneGrid g, DungeonArtPlan plan, float roofY, float roofT, Material rock)
        {
            float cs = g.cell;
            var roofed = new HashSet<Vector2Int>(plan.cells);
            foreach (var c in plan.cells)
                for (int dy = -2; dy <= 2; dy++)
                    for (int dx = -2; dx <= 2; dx++)
                    {
                        var n = new Vector2Int(c.x + dx, c.y + dy);
                        if (n.x < 0 || n.y < 0 || n.x >= g.width || n.y >= g.height) continue;
                        if (g.At(n.x, n.y) == '#') roofed.Add(n);
                    }
            foreach (var r in RectsAt(g, (x, y) => roofed.Contains(new Vector2Int(x, y)), 6, 6))
            {
                Vector3 c = RectCenter(g, r);
                float sx = r.width * cs, sz = r.height * cs;
                Deco(holder, PrimitiveType.Cube, "MineRoof", new Vector3(c.x, roofY + roofT / 2f, c.z), new Vector3(sx, roofT, sz), rock, Quaternion.identity, false);
                float lump = g.Hash(r.xMin, r.yMin, 420);
                if (lump > 0.45f)
                    Shape(holder, "MineMesaTop", BlobMesh(), new Vector3(c.x, roofY + roofT - 0.5f, c.z), new Vector3(sx * 0.85f, 5f + lump * 5f, sz * 0.85f), rock, false,
                        Quaternion.Euler(0, lump * 90f, 0));
            }
            float skirtLow = plan.floor + 7f, skirtH = roofY - skirtLow;
            foreach (var c in roofed)
                foreach (var d in ZoneGrid.Dirs)
                {
                    if (roofed.Contains(c + d)) continue;
                    Vector3 dir = ZoneGrid.ToLocalDir(d);
                    Vector3 at = g.Local(c) + dir * (cs * 0.5f - 0.6f);
                    Deco(holder, PrimitiveType.Cube, "MineRoofSkirt", new Vector3(at.x, skirtLow + skirtH / 2f, at.z), new Vector3(cs, skirtH, 0.8f), rock, Quaternion.LookRotation(dir), false);
                }
            // Under it: stalactites no longer than 3.4 m (so their tips keep 10 m over the floor) and half-buried boulders.
            foreach (var c in plan.cells)
            {
                Vector3 p = g.Local(c);
                float a = g.Hash(c.x, c.y, 430), b = g.Hash(c.x, c.y, 431);
                if (a > 0.5f)
                {
                    float len = 1.2f + g.Hash(c.x, c.y, 432) * 2.2f, wide = 0.8f + g.Hash(c.x, c.y, 433) * 0.9f;
                    Vector3 off = new Vector3((b - 0.5f) * (cs - 2f), 0, (g.Hash(c.x, c.y, 434) - 0.5f) * (cs - 2f));
                    Shape(holder, "MineStalactite", ConeMesh(), new Vector3(p.x + off.x, roofY - len / 2f, p.z + off.z), new Vector3(wide, len, wide), rock, false, Quaternion.Euler(180f, 0, 0));
                    if (a > 0.8f)
                        Shape(holder, "MineStalactite", ConeMesh(), new Vector3(p.x + off.x + 0.9f, roofY - len * 0.3f, p.z + off.z - 0.5f), new Vector3(wide * 0.6f, len * 0.6f, wide * 0.6f), rock,
                            false, Quaternion.Euler(180f, 0, 0));
                }
                if (b > 0.82f)
                    Shape(holder, "MineRoofBoulder", BlobMesh(), new Vector3(p.x, roofY, p.z), new Vector3(5f, 2.6f, 4.2f), rock, false, Quaternion.Euler(0, a * 180f, 0));
            }
            return roofed.Count;
        }

        /// <summary>
        /// The railway: the way on foot from the mouth to the last boss (then straight on to the end wall), and a branch to
        /// every other ring painted in the mine. Each pair of neighbouring cells on a way gets one length of track: two
        /// rails and five ties. An ore cart stands on it wherever no duel ring could reach.
        /// </summary>
        private static void MineRailway(Transform holder, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<Vector2Int> rings, Material tie, Material rail,
            Material iron, Material timber, Material ore)
        {
            float cs = g.cell;
            var lengths = new HashSet<long>();
            var track = new List<Vector2Int>();
            var trackDir = new Dictionary<Vector2Int, Vector3>();
            var ways = new List<List<Vector2Int>>();
            if (plan.boss.x >= 0)
            {
                var main = ArtWay(plan.steps, plan.boss);
                Vector2Int on = plan.boss + plan.endDir;
                while (plan.cells.Contains(on)) { main.Add(on); on += plan.endDir; }
                ways.Add(main);
            }
            foreach (var e in z.encounters)
            {
                if (e == null || !ZoneGrid.IsRingDigit(e.Symbol)) continue;
                foreach (var c in g.Find(e.Symbol))
                    if (c != plan.boss && plan.cells.Contains(c)) ways.Add(ArtWay(plan.steps, c));
            }
            int laid = 0;
            foreach (var way in ways)
                for (int i = 0; i + 1 < way.Count; i++)
                {
                    Vector2Int a = way[i], b = way[i + 1];
                    if (g.Level(a) != g.Level(b)) continue;
                    long key = a.x < b.x || (a.x == b.x && a.y < b.y) ? ArtKey(a, b) : ArtKey(b, a);
                    if (!lengths.Add(key)) continue;
                    if (!track.Contains(a)) track.Add(a);
                    if (!track.Contains(b)) track.Add(b);
                    float fl = g.Elevation(a.x, a.y) + Lift;
                    Vector3 pa = g.Local(a), pb = g.Local(b);
                    Vector3 mid = new Vector3((pa.x + pb.x) * 0.5f, fl, (pa.z + pb.z) * 0.5f);
                    Vector3 dir = (pb - pa);
                    dir.y = 0f;
                    dir.Normalize();
                    Vector3 side = Vector3.Cross(Vector3.up, dir);
                    Quaternion rot = Quaternion.LookRotation(dir);
                    for (int k = 0; k < 5; k++)
                        Deco(holder, PrimitiveType.Cube, "MineTie", mid + dir * ((k - 2) * cs / 5f) + new Vector3(0, 0.0175f, 0), new Vector3(1.9f, 0.035f, 0.3f), tie, rot, false);
                    foreach (float s in new[] { -1f, 1f })
                        Deco(holder, PrimitiveType.Cube, "MineRail", mid + side * (s * 0.6f) + new Vector3(0, 0.0525f, 0), new Vector3(0.14f, 0.035f, cs), rail, rot, false);
                    trackDir[a] = dir;
                    trackDir[b] = dir;
                    laid++;
                }

            // Ore carts: on track cells that no ring's circle reaches, a few, well apart.
            int carts = 0;
            Vector2Int last = new Vector2Int(-99, -99);
            foreach (var c in track)
            {
                if (carts >= 3 || Mathf.Abs(c.x - last.x) + Mathf.Abs(c.y - last.y) < 6 || c == plan.start || g.IsCustom(g.At(c.x, c.y))) continue;
                Vector3 p = g.Local(c);
                bool near = false;
                foreach (var r in rings)
                {
                    Vector3 q = g.Local(r) - p;
                    q.y = 0f;
                    if (q.magnitude < DuelCircleRadius + 2f) { near = true; break; }
                }
                bool special = false;
                foreach (var d in ZoneGrid.Dirs)
                {
                    char n = g.At(c.x + d.x, c.y + d.y);
                    if (n == 'S' || g.IsCustom(n)) special = true;
                }
                if (near || special) continue;
                p.y = g.Elevation(c.x, c.y) + Lift;
                Vector3 along = trackDir[c], cross = Vector3.Cross(Vector3.up, along);
                Quaternion cartRot = Quaternion.LookRotation(along);
                Deco(holder, PrimitiveType.Cube, "MineCartBed", p + new Vector3(0, 0.55f, 0), new Vector3(1.5f, 0.2f, 2.2f), iron, cartRot, false);
                Deco(holder, PrimitiveType.Cube, "MineCartTub", p + new Vector3(0, 1.15f, 0), new Vector3(1.6f, 1f, 2.3f), timber, cartRot, true);
                Shape(holder, "MineCartLoad", BlobMesh(), p + new Vector3(0, 1.75f, 0), new Vector3(1.4f, 0.8f, 2f), ore, false, cartRot);
                foreach (float sx in new[] { -1f, 1f })
                    foreach (float sz in new[] { -1f, 1f })
                        Shape(holder, "MineCartWheel", CylMesh(), p + cross * (sx * 0.62f) + along * (sz * 0.7f) + new Vector3(0, 0.3f, 0), new Vector3(0.6f, 0.07f, 0.6f), iron, false,
                            Quaternion.FromToRotation(Vector3.up, cross));
                carts++;
                last = c;
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (timber mine): " + laid + " lengths of track on " + ways.Count + " ways, " + carts + " ore carts.");
        }

        /// <summary>
        /// Stulls: a round timber wall to wall across every gallery one to five cells wide (buildings both sides), at every
        /// other cell along it, 'y' up, with a short knee at each end, a hanger from the roof by each wall (the rock beside
        /// it may stand lower than the stull) and a lantern hung under it over each cell it crosses.
        /// </summary>
        private static int MineStulls(Transform holder, ZoneGrid g, DungeonArtPlan plan, float y, float roofY, Material timber, Material iron, Material lantern)
        {
            float cs = g.cell;
            int stulls = 0;
            for (int pass = 0; pass < 2; pass++)
            {
                Vector2Int across = pass == 0 ? new Vector2Int(1, 0) : new Vector2Int(0, 1);
                foreach (var c in plan.cells)
                {
                    if ((pass == 0 ? c.y : c.x) % 2 != 1) continue;
                    Vector2Int before = c - across;
                    if (g.At(before.x, before.y) != '#') continue;
                    int n = 1;
                    while (n <= 5 && plan.cells.Contains(c + across * n)) n++;
                    if (n > 5) continue;
                    Vector2Int after = c + across * n;
                    if (g.At(after.x, after.y) != '#') continue;
                    Vector3 ax = ZoneGrid.ToLocalDir(across);
                    Vector3 a = g.Local(c) - ax * (cs * 0.5f + 0.3f), b = g.Local(c + across * (n - 1)) + ax * (cs * 0.5f + 0.3f);
                    a.y = b.y = y;
                    ArtPipe(holder, "MineStull", a, b, 0.7f, timber);
                    ArtBeam(holder, "MineStullKnee", a + ax * 0.3f - new Vector3(0, 2.2f, 0), a + ax * 2.3f, 0.34f, 0.34f, timber, Vector3.Cross(Vector3.up, ax), false);
                    ArtBeam(holder, "MineStullKnee", b - ax * 0.3f - new Vector3(0, 2.2f, 0), b - ax * 2.3f, 0.34f, 0.34f, timber, Vector3.Cross(Vector3.up, ax), false);
                    foreach (var end in new[] { a + ax * 1.1f, b - ax * 1.1f })
                        Deco(holder, PrimitiveType.Cube, "MineStullHanger", end + new Vector3(0, (roofY - y) / 2f, 0), new Vector3(0.3f, roofY - y, 0.3f), timber, Quaternion.identity, false);
                    for (int k = 0; k < n; k++)
                    {
                        Vector3 at = g.Local(c + across * k);
                        at.y = y;
                        Deco(holder, PrimitiveType.Cube, "MineLanternChain", at - new Vector3(0, 0.7f, 0), new Vector3(0.05f, 0.7f, 0.05f), iron, Quaternion.identity, false);
                        Deco(holder, PrimitiveType.Cube, "MineLantern", at - new Vector3(0, 1.3f, 0), new Vector3(0.46f, 0.56f, 0.46f), lantern, Quaternion.Euler(0, 45f, 0), false);
                        Deco(holder, PrimitiveType.Cube, "MineLanternCap", at - new Vector3(0, 1f, 0), new Vector3(0.6f, 0.08f, 0.6f), iron, Quaternion.Euler(0, 45f, 0), false);
                    }
                    stulls++;
                }
            }
            return stulls;
        }

        /// <summary>
        /// The mouth: a timber portal across the gate with the mine's name on a board facing the camp, and on the mesa
        /// above the first cell inside, a headframe: four raking legs, two girts, a deck, two sheave wheels and a lantern.
        /// </summary>
        private static void MineMouth(Transform holder, ZoneGrid g, DungeonArtPlan plan, Vector2Int fwd, float mesaY, Material timber, Material iron, Material lantern)
        {
            float cs = g.cell;
            Vector3 inward = ZoneGrid.ToLocalDir(fwd), side = Vector3.Cross(Vector3.up, inward);
            if (plan.gates.Count > 0)
            {
                Vector3 mid = Vector3.zero;
                float lo = float.MaxValue, hi = float.MinValue;
                foreach (var c in plan.gates) mid += g.Local(c);
                mid /= plan.gates.Count;
                foreach (var c in plan.gates)
                {
                    float u = Vector3.Dot(g.Local(c) - mid, side);
                    lo = Mathf.Min(lo, u - cs * 0.5f);
                    hi = Mathf.Max(hi, u + cs * 0.5f);
                }
                Vector3 at = mid + inward * (cs * 0.5f - 0.6f);
                at.y = plan.floor;
                Quaternion rot = Quaternion.LookRotation(inward);
                foreach (float u in new[] { lo + 0.6f, hi - 0.6f })
                    Deco(holder, PrimitiveType.Cube, "MinePortalPost", at + side * u + new Vector3(0, 3.5f, 0), new Vector3(0.9f, 7f, 0.9f), timber, rot, true);
                Vector3 centre = at + side * ((lo + hi) * 0.5f);
                Deco(holder, PrimitiveType.Cube, "MinePortalHead", centre + new Vector3(0, 7.45f, 0), new Vector3(hi - lo + 1.4f, 0.9f, 1.1f), timber, rot, false);
                foreach (float s in new[] { -1f, 1f })
                {
                    float u = s < 0f ? lo + 0.6f : hi - 0.6f;
                    ArtBeam(holder, "MinePortalKnee", at + side * u + new Vector3(0, 4.6f, 0), at + side * (u - s * 2.6f) + new Vector3(0, 7.1f, 0), 0.5f, 0.5f, timber, inward, false);
                }
                // The name board, standing on the head and read from outside.
                Vector3 board = centre - inward * 0.3f + new Vector3(0, 8.9f, 0);
                Deco(holder, PrimitiveType.Cube, "MineNameBoard", board, new Vector3(Mathf.Min(hi - lo - 2f, 13f), 1.9f, 0.25f), timber, rot, false);
                var text = WorldText(holder, "MineName", board - inward * 0.15f, rot, new Vector2(3000, 420), 0.004f, (plan.name ?? "").ToUpperInvariant(), 190);
                text.color = new Color(0.98f, 0.9f, 0.7f);
                foreach (float s in new[] { -1f, 1f })
                {
                    Vector3 hang = centre + side * (s * (hi - lo) * 0.28f) - inward * 0.2f + new Vector3(0, 6.3f, 0);
                    Deco(holder, PrimitiveType.Cube, "MinePortalLantern", hang, new Vector3(0.5f, 0.62f, 0.5f), lantern, rot * Quaternion.Euler(0, 45f, 0), false);
                    Deco(holder, PrimitiveType.Cube, "MinePortalLanternChain", hang + new Vector3(0, 0.5f, 0), new Vector3(0.05f, 0.5f, 0.05f), iron, Quaternion.identity, false);
                }
            }

            // The headframe, on the mesa over the first cell inside the mouth.
            Vector2Int under = plan.cells.Contains(plan.start - fwd) ? plan.start - fwd : plan.start;
            Vector3 foot = g.Local(under);
            foot.y = mesaY;
            const float legH = 17f;
            var corners = new[] { new Vector2(-1, -1), new Vector2(1, -1), new Vector2(1, 1), new Vector2(-1, 1) };
            for (int i = 0; i < 4; i++)
            {
                Vector3 b0 = foot + side * (corners[i].x * 3.4f) + inward * (corners[i].y * 3.4f);
                Vector3 t0 = foot + side * (corners[i].x * 1.6f) + inward * (corners[i].y * 1.6f) + new Vector3(0, legH, 0);
                ArtBeam(holder, "MineHeadLeg", b0, t0, 0.7f, 0.7f, timber, Vector3.up, false);
                // Girts round it at two heights.
                int j = (i + 1) % 4;
                foreach (float t in new[] { 0.35f, 0.7f })
                {
                    float half = Mathf.Lerp(3.4f, 1.6f, t);
                    Vector3 g0 = foot + side * (corners[i].x * half) + inward * (corners[i].y * half) + new Vector3(0, legH * t, 0);
                    Vector3 g1 = foot + side * (corners[j].x * half) + inward * (corners[j].y * half) + new Vector3(0, legH * t, 0);
                    ArtBeam(holder, "MineHeadGirt", g0, g1, 0.4f, 0.4f, timber, Vector3.up, false);
                }
            }
            Deco(holder, PrimitiveType.Cube, "MineHeadDeck", foot + new Vector3(0, legH + 0.2f, 0), new Vector3(4.8f, 0.4f, 4.8f), timber, Quaternion.LookRotation(inward), false);
            Quaternion wheelRot = Quaternion.FromToRotation(Vector3.up, side);
            foreach (float s in new[] { -1f, 1f })
            {
                Vector3 hub = foot + side * (s * 0.9f) + new Vector3(0, legH + 2.9f, 0);
                Shape(holder, "MineSheave", DressTorusFat(), hub, new Vector3(4.4f, 2.2f, 4.4f), iron, false, wheelRot);
                ArtBeam(holder, "MineSheaveSpoke", hub - inward * 2.1f, hub + inward * 2.1f, 0.16f, 0.16f, iron, Vector3.up, false);
                ArtBeam(holder, "MineSheaveSpoke", hub - new Vector3(0, 2.1f, 0), hub + new Vector3(0, 2.1f, 0), 0.16f, 0.16f, iron, inward, false);
                Deco(holder, PrimitiveType.Cube, "MineSheaveBearing", hub - new Vector3(0, 1.35f, 0), new Vector3(0.5f, 2.7f, 0.9f), timber, Quaternion.LookRotation(inward), false);
            }
            ArtBeam(holder, "MineSheaveAxle", foot + side * -1.5f + new Vector3(0, legH + 2.9f, 0), foot + side * 1.5f + new Vector3(0, legH + 2.9f, 0), 0.3f, 0.3f, iron, Vector3.up, false);
            // Backstays leaning into the mesa, the hoist rope down the middle, a lantern at the top.
            foreach (float s in new[] { -1f, 1f })
                ArtBeam(holder, "MineHeadStay", foot + side * (s * 1.4f) + new Vector3(0, legH, 0), foot + side * (s * 3f) + inward * 13f, 0.5f, 0.5f, timber, Vector3.up, false);
            Deco(holder, PrimitiveType.Cube, "MineHoistRope", foot + new Vector3(0, (legH + 0.8f) / 2f, 0), new Vector3(0.12f, legH + 0.8f, 0.12f), iron, Quaternion.identity, false);
            Deco(holder, PrimitiveType.Sphere, "MineHeadLantern", foot + new Vector3(0, legH + 5.9f, 0), Vector3.one * 0.9f, lantern, Quaternion.identity, false);
            Deco(holder, PrimitiveType.Cube, "MineHeadLanternPost", foot + new Vector3(0, legH + 5.3f, 0), new Vector3(0.14f, 0.5f, 0.14f), iron, Quaternion.identity, false);
        }

        /// <summary>
        /// The smelter: the end wall's cell (no rock is built there) as a furnace in the rock: back, cheeks and a lintel
        /// 7.5 m up, a hearth, a glowing back plate, a crucible tipped toward the room on two chains, a pour into a trough
        /// along the wall's foot, and a flue on the mesa above.
        /// </summary>
        private static void MineSmelter(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, float roofY, float roofT, Material rock, Material iron, Material molten,
            bool roomInFront)
        {
            float cs = g.cell;
            Vector3 w = g.Local(plan.endWall);
            w.y = plan.floor - Lift;
            Vector3 into = -ZoneGrid.ToLocalDir(plan.endDir), side = Vector3.Cross(Vector3.up, into);
            Quaternion rot = Quaternion.LookRotation(into);
            float H = roofY - w.y + 1f;      // up into the roof
            const float mouthH = 7.5f, cheek = 1.6f;
            Material ember = PMat("MineArtFurnaceGlow", new Color(0.7f, 0.25f, 0.08f), 1f, new Color(0.9f, 0.3f, 0.05f));
            Block(holder, "MineSmelterBack", w - into * (cs * 0.5f - 1f) + new Vector3(0, H / 2f, 0), new Vector3(cs, H, 2f), rock, rot);
            foreach (float s in new[] { -1f, 1f })
                Block(holder, "MineSmelterCheek", w + side * (s * (cs - cheek) * 0.5f) + into * 1f + new Vector3(0, H / 2f, 0), new Vector3(cheek, H, cs - 2f), rock, rot);
            Block(holder, "MineSmelterLintel", w + into * 1f + new Vector3(0, mouthH + (H - mouthH) / 2f, 0), new Vector3(cs - cheek * 2f, H - mouthH, cs - 2f), rock, rot);
            Block(holder, "MineSmelterHearth", w + into * 1f + new Vector3(0, 0.4f, 0), new Vector3(cs - cheek * 2f, 0.8f, cs - 2f), iron, rot);
            Deco(holder, PrimitiveType.Cube, "MineSmelterGlow", w - into * (cs * 0.5f - 2.06f) + new Vector3(0, 0.8f + 2.6f, 0), new Vector3(cs - cheek * 2f - 0.2f, 5.2f, 0.1f), ember, rot, false);

            // The crucible, tipped toward the room.
            Vector3 pot = w + into * 0.6f + new Vector3(0, 2.4f, 0);
            Quaternion tip = Quaternion.AngleAxis(20f, side);
            Shape(holder, "MineCrucible", DressPot(), pot, new Vector3(3.4f, 2.5f, 3.4f), iron, false, tip);
            Shape(holder, "MineCrucibleMelt", DressDisc(), pot + tip * new Vector3(0, 2.3f, 0), new Vector3(3.1f, 1f, 3.1f), molten, false, tip);
            foreach (float s in new[] { -1f, 1f })
                ArtPipe(holder, "MineCrucibleChain", pot + tip * new Vector3(0, 2.5f, 0) + side * (s * 1.75f), w + into * 0.6f + side * (s * 1.75f) + new Vector3(0, mouthH, 0), 0.14f, iron);
            // The pour and the trough at the wall's foot (the trough reaches 1.6 m into the room), unless something stands there.
            Vector3 lip = pot + tip * new Vector3(0, 2.4f, 0) + into * 1.7f;
            Vector3 trough = w + into * (cs * 0.5f + 0.8f);
            if (roomInFront)
            {
                ArtBeam(holder, "MinePour", lip, new Vector3(trough.x, w.y + 0.5f, trough.z), 0.4f, 0.22f, molten, side, false);
                Deco(holder, PrimitiveType.Cube, "MineTrough", trough + new Vector3(0, 0.3f, 0), new Vector3(cs - 2f, 0.6f, 1.6f), iron, rot, true);
                Deco(holder, PrimitiveType.Cube, "MineTroughMelt", trough + new Vector3(0, 0.62f, 0), new Vector3(cs - 2.6f, 0.06f, 1f), molten, rot, false);
            }
            StreetFx(fx, new StreetFxSpec
            {
                name = "MineSmelterSparks", mat = ArtFxSpark(), box = new Vector3(2.4f, 0.2f, 1f), rate = 5f, life0 = 0.6f, life1 = 1.4f, size = new Vector2(0.07f, 0.14f),
                vel = new Vector3(0f, 1.2f, 0f), jitter = new Vector3(0.8f, 0.8f, 0.8f), gravity = 0.5f, c0 = new Color(1f, 0.6f, 0.2f), c1 = new Color(1f, 0.95f, 0.7f),
            }, trough + new Vector3(0, 0.8f, 0));

            // The flue on the mesa, smoking.
            Vector3 flue = new Vector3(w.x, roofY + roofT, w.z);
            Shape(holder, "MineFlue", CylMesh(), flue + new Vector3(0, 4.5f, 0), new Vector3(2.6f, 4.5f, 2.6f), rock, false, Quaternion.identity);
            Shape(holder, "MineFlueRim", CylMesh(), flue + new Vector3(0, 9.1f, 0), new Vector3(3.1f, 0.3f, 3.1f), iron, false, Quaternion.Euler(0, 22.5f, 0));
            StreetFx(fx, new StreetFxSpec
            {
                name = "MineFlueSmoke", mat = ArtFxPuff(), box = new Vector3(1.2f, 0.2f, 1.2f), rate = 1.6f, life0 = 5f, life1 = 8f, size = new Vector2(1.6f, 2.6f),
                vel = new Vector3(0.5f, 1.3f, 0.2f), jitter = new Vector3(0.2f, 0.25f, 0.2f), grow = 2.8f, spin = 25f, alpha = 0.45f,
                c0 = new Color(0.3f, 0.26f, 0.24f), c1 = new Color(0.45f, 0.4f, 0.36f),
            }, flue + new Vector3(0, 9.6f, 0));
        }
    }
}
