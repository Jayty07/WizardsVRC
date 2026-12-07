using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Siphon Works look (the Deep Seams' dungeon): a bottling plant for stolen gold, all brass, glass and one great
    /// machine. It is laid out from the distance to the last boss's ring, so everything in it runs to or from one point:
    ///   - The siphon: over that ring hangs a brass bell (its rim 11 m up), a neck, and a banded tank with a glowing
    ///     belt, slung from the dark on four chains with a riser going on up out of sight. Motes of gold lift off the
    ///     floor into the bell.
    ///   - Vats: glass vats of gold stand along the walls, strapped in brass, each filled to its own level.
    ///   - Channels: from every vat a glowing channel in the floor runs the shortest way to the ring, joining the others
    ///     as it goes (3 cm of gold between brass kerbs 5 cm high: a duel ring sits over them).
    ///   - Mains: from every vat a pipe climbs the wall and runs out overhead to the tank, so the mains fan out from it
    ///     like spokes, 13 m up at the walls and higher toward the middle.
    ///   - The bottling line: along the longest free wall, a conveyor of glowing bottles under filler heads, with a
    ///     grated catwalk over it.
    ///   - Along the walls: three runs of pipe at different heights on every face, gauges, valve wheels, red lamps.
    ///   - In the air: steam, and gold dust over the vats.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static void SiphonArt(Transform holder, Transform fx, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<ArtFace> faces,
            HashSet<Vector2Int> stairCells)
        {
            float cs = g.cell;
            Material brass = UnderBrass(), iron = UnderIron();
            Material copper = PMat("SiphonArtCopper", new Color(0.72f, 0.4f, 0.24f), 1f);
            Material gold = PMat("SiphonArtGold", new Color(1f, 0.84f, 0.3f), 1f, new Color(1f, 0.68f, 0.12f));
            Material glass = PMat("SiphonArtGlass", new Color(0.3f, 0.72f, 0.68f), 1f, new Color(0.06f, 0.28f, 0.26f));
            Material warn = PMat("WarnLamp", new Color(1f, 0.2f, 0.15f), 1f, new Color(1f, 0.15f, 0.1f));
            Material dial = PMat("SiphonArtDial", new Color(0.92f, 0.9f, 0.8f), 1f, new Color(0.2f, 0.2f, 0.16f));
            Material grate = PsxTexMat("SiphonArtGrate", new Color(0.24f, 0.24f, 0.27f), TileTexture(TerrainTexDir + "/DeckPlate.png"), 1.6f);
            Color goldLight = new Color(1f, 0.82f, 0.3f);

            // Everything runs to the last boss's ring (or, with no ring inside, to the way in).
            Vector2Int hubCell = plan.boss.x >= 0 ? plan.boss : plan.start;
            var toHub = ArtSteps(g, plan.cells, hubCell);
            Vector3 hub = g.Local(hubCell);
            hub.y = g.Elevation(hubCell.x, hubCell.y) + Lift;
            Vector3 tank = hub + new Vector3(0, 24f, 0);

            var line = SiphonBottlingLine(holder, g, plan, faces, stairCells, brass, iron, gold, grate);

            // ---- vats along the walls, each with its main overhead to the tank and its channel in the floor to the ring
            var channels = new HashSet<long>();
            int vats = 0, laid = 0, dusted = 0;
            foreach (var f in faces)
            {
                if (!f.building || vats >= 18 || line.Contains(ArtKey(f.cell, f.dir + new Vector2Int(2, 2)))) continue;
                if (g.Hash(f.cell.x, f.cell.y, 600 + f.dir.x * 3 + f.dir.y) > 0.3f || !ArtFree(g, f.cell, stairCells)) continue;
                vats++;
                Vector3 v = f.at + f.into * 1.25f;
                float fill = 2.2f + g.Hash(f.cell.x, f.cell.y, 610) * 1.6f;
                const float bodyH = 3.9f;
                Shape(holder, "SiphonVatFoot", CylMesh(), v + new Vector3(0, 0.25f, 0), new Vector3(2.3f, 0.25f, 2.3f), iron, false, Quaternion.identity);
                Shape(holder, "SiphonVatGold", CylMesh(), v + new Vector3(0, 0.5f + fill / 2f, 0), new Vector3(1.8f, fill / 2f, 1.8f), gold, true, Quaternion.identity);
                Shape(holder, "SiphonVatGlass", CylMesh(), v + new Vector3(0, 0.5f + fill + (bodyH - fill) / 2f, 0), new Vector3(1.8f, (bodyH - fill) / 2f, 1.8f), glass, false, Quaternion.identity);
                for (int k = 0; k < 4; k++)
                    Deco(holder, PrimitiveType.Cube, "SiphonVatStrap", v + Quaternion.Euler(0, 45f + k * 90f, 0) * new Vector3(0.93f, 0.5f + bodyH / 2f, 0), new Vector3(0.12f, bodyH, 0.12f), brass,
                        Quaternion.Euler(0, 45f + k * 90f, 0), false);
                foreach (float by in new[] { 0.5f, 0.5f + bodyH })
                    Shape(holder, "SiphonVatBand", CylMesh(), v + new Vector3(0, by, 0), new Vector3(2.02f, 0.09f, 2.02f), brass, false, Quaternion.identity);
                Shape(holder, "SiphonVatCap", DressDome(), v + new Vector3(0, 0.5f + bodyH, 0), new Vector3(2.05f, 1.3f, 2.05f), brass, false, Quaternion.identity);
                // Its main: up from the cap, back to the wall, up the wall, and out overhead to the tank.
                Vector3 capTop = v + new Vector3(0, 0.5f + bodyH + 0.55f, 0), atWall = f.at + f.into * 0.45f;
                Vector3 elbow = new Vector3(atWall.x, capTop.y + 0.5f, atWall.z), wallTop = new Vector3(atWall.x, f.at.y + 13f, atWall.z);
                ArtPipe(holder, "SiphonMain", capTop, elbow, 0.36f, brass);
                ArtPipe(holder, "SiphonMain", elbow, wallTop, 0.36f, brass);
                ArtPipe(holder, "SiphonMain", wallTop, tank, 0.5f, brass);
                Shape(holder, "SiphonMainJoint", BlobMesh(), wallTop, Vector3.one * 0.8f, copper, false, Quaternion.identity);
                if (dusted++ < 8)
                    StreetFx(fx, new StreetFxSpec
                    {
                        name = "SiphonVatDust", mat = ArtFxGlow(), box = new Vector3(1.4f, 0.3f, 1.4f), rate = 2f, life0 = 3f, life1 = 6f, size = new Vector2(0.04f, 0.1f),
                        vel = new Vector3(0f, 0.2f, 0f), jitter = new Vector3(0.12f, 0.1f, 0.12f), noise = 0.3f, c0 = goldLight, c1 = Color.white,
                    }, v + new Vector3(0, 5.2f, 0));

                // Its channel: the shortest way across the floor from the ring to this cell, one length for each pair of cells.
                var way = ArtWay(toHub, f.cell);
                for (int i = 0; i + 1 < way.Count; i++)
                {
                    Vector2Int a = way[i], b = way[i + 1];
                    if (g.Level(a) != g.Level(b) || stairCells.Contains(a) || stairCells.Contains(b)) continue;
                    long key = a.x < b.x || (a.x == b.x && a.y < b.y) ? ArtKey(a, b) : ArtKey(b, a);
                    if (!channels.Add(key)) continue;
                    Vector3 pa = g.Local(a), pb = g.Local(b);
                    Vector3 mid = new Vector3((pa.x + pb.x) * 0.5f, g.Elevation(a.x, a.y) + Lift, (pa.z + pb.z) * 0.5f);
                    Vector3 dir = pb - pa;
                    dir.y = 0f;
                    dir.Normalize();
                    Vector3 side = Vector3.Cross(Vector3.up, dir);
                    Quaternion rot = Quaternion.LookRotation(dir);
                    Deco(holder, PrimitiveType.Cube, "SiphonChannel", mid + new Vector3(0, 0.015f, 0), new Vector3(0.38f, 0.03f, cs), gold, rot, false);
                    foreach (float s in new[] { -1f, 1f })
                        Deco(holder, PrimitiveType.Cube, "SiphonChannelKerb", mid + side * (s * 0.24f) + new Vector3(0, 0.025f, 0), new Vector3(0.1f, 0.05f, cs), brass, rot, false);
                    laid++;
                }
                // The last stretch: from the cell's middle to the vat's foot.
                Vector3 centre = g.Local(f.cell);
                centre.y = f.at.y;
                ArtBeam(holder, "SiphonChannel", centre + new Vector3(0, 0.015f, 0), v + f.into * 1.1f + new Vector3(0, 0.015f, 0), 0.38f, 0.03f, gold, Vector3.up, false);
            }

            if (plan.boss.x >= 0) SiphonGreat(holder, fx, hub, tank, brass, iron, gold, goldLight);

            // ---- along the walls: three runs of pipe on every face, and a gauge, a valve wheel or a red lamp by the cell's own number
            int gauges = 0, steam = 0;
            foreach (var f in faces)
            {
                if (!f.building) continue;
                Vector3 l = f.at - f.along * (cs * 0.5f), r = f.at + f.along * (cs * 0.5f);
                ArtPipe(holder, "SiphonWallPipe", l + f.into * 0.3f + new Vector3(0, 2.7f, 0), r + f.into * 0.3f + new Vector3(0, 2.7f, 0), 0.3f, glass);
                ArtPipe(holder, "SiphonWallPipe", l + f.into * 0.24f + new Vector3(0, 3.5f, 0), r + f.into * 0.24f + new Vector3(0, 3.5f, 0), 0.2f, copper);
                ArtPipe(holder, "SiphonWallPipe", l + f.into * 0.42f + new Vector3(0, 6.3f, 0), r + f.into * 0.42f + new Vector3(0, 6.3f, 0), 0.6f, brass);
                Shape(holder, "SiphonPipeFlange", CylMesh(), l + f.into * 0.42f + new Vector3(0, 6.3f, 0), new Vector3(0.84f, 0.09f, 0.84f), iron, false, Quaternion.FromToRotation(Vector3.up, f.along));
                float pick = g.Hash(f.cell.x, f.cell.y, 620 + f.dir.x * 3 + f.dir.y);
                Quaternion flat = Quaternion.FromToRotation(Vector3.up, f.into);
                if (pick > 0.36f && pick < 0.52f)
                {
                    Vector3 at = f.at + new Vector3(0, 1.85f, 0);
                    Shape(holder, "SiphonGauge", CylMesh(), at + f.into * 0.1f, new Vector3(0.9f, 0.05f, 0.9f), dial, false, flat);
                    Shape(holder, "SiphonGaugeRim", DressTorusThin(), at + f.into * 0.14f, new Vector3(0.96f, 0.96f, 0.96f), brass, false, flat);
                    Deco(holder, PrimitiveType.Cube, "SiphonGaugeNeedle", at + f.into * 0.17f + Quaternion.AngleAxis(pick * 900f, f.into) * Vector3.up * 0.16f, new Vector3(0.05f, 0.34f, 0.03f), warn,
                        Quaternion.AngleAxis(pick * 900f, f.into) * Quaternion.LookRotation(f.into), false);
                    gauges++;
                }
                else if (pick >= 0.52f && pick < 0.64f)
                {
                    Deco(holder, PrimitiveType.Cube, "SiphonLampArm", f.at + f.into * 0.3f + new Vector3(0, 4.4f, 0), new Vector3(0.18f, 0.18f, 0.6f), iron, Quaternion.LookRotation(f.into), false);
                    Deco(holder, PrimitiveType.Sphere, "SiphonWarnLamp", f.at + f.into * 0.62f + new Vector3(0, 4.4f, 0), Vector3.one * 0.45f, warn, Quaternion.identity, false);
                }
                else if (pick >= 0.64f && pick < 0.76f)
                {
                    Vector3 at = f.at + new Vector3(0, 1.3f, 0);
                    ArtPipe(holder, "SiphonValveStem", at, at + f.into * 0.5f, 0.14f, iron);
                    Shape(holder, "SiphonValveWheel", DressTorusFat(), at + f.into * 0.5f, new Vector3(0.8f, 0.5f, 0.8f), warn, false, flat);
                    if (steam++ < 6)
                        StreetFx(fx, new StreetFxSpec
                        {
                            name = "SiphonSteam", mat = ArtFxPuff(), box = Vector3.one * 0.12f, rate = 3f, life0 = 1.4f, life1 = 2.4f, size = new Vector2(0.35f, 0.55f),
                            vel = f.into * 1.3f + new Vector3(0f, 0.5f, 0f), jitter = new Vector3(0.15f, 0.15f, 0.15f), grow = 3.2f, spin = 40f, alpha = 0.5f,
                            c0 = new Color(0.9f, 0.92f, 0.95f), c1 = Color.white,
                        }, at + f.into * 0.6f + new Vector3(0, 1.5f, 0));
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (siphon works): " + vats + " vats, " + laid + " lengths of floor channel, " + gauges + " gauges, a bottling line on " +
                      line.Count + " wall faces.");
        }

        /// <summary>
        /// The great siphon over the ring: a bell with its mouth down (a dark throat and a disc of gold light in it, a
        /// heavy rim), a neck, a tank with a glowing belt, four chains and a riser going up out of sight.
        /// </summary>
        private static void SiphonGreat(Transform holder, Transform fx, Vector3 hub, Vector3 tank, Material brass, Material iron, Material gold, Color goldLight)
        {
            const float mouthY = 12.6f;
            Vector3 mouth = hub + new Vector3(0, mouthY, 0);
            Shape(holder, "SiphonBell", ConeMesh(), mouth + new Vector3(0, 2.75f, 0), new Vector3(10f, 5.5f, 10f), brass, false, Quaternion.identity);
            Shape(holder, "SiphonBellRim", DressTorusFat(), mouth + new Vector3(0, 0.2f, 0), new Vector3(10f, 5f, 10f), brass, false, Quaternion.identity);
            Shape(holder, "SiphonBellThroat", DressDisc(), mouth - new Vector3(0, 0.05f, 0), new Vector3(8.6f, 1f, 8.6f), iron, false, Quaternion.Euler(180f, 0, 0));
            Shape(holder, "SiphonBellLight", DressDisc(), mouth - new Vector3(0, 0.1f, 0), new Vector3(5.4f, 1f, 5.4f), gold, false, Quaternion.Euler(180f, 0, 0));
            Shape(holder, "SiphonNeck", CylMesh(), hub + new Vector3(0, (mouthY + 4.5f + tank.y - hub.y) / 2f, 0), new Vector3(2.4f, (tank.y - hub.y - mouthY - 4.5f) / 2f + 0.6f, 2.4f), brass,
                false, Quaternion.identity);
            Shape(holder, "SiphonTank", BlobMesh(), tank, new Vector3(8f, 7f, 8f), brass, false, Quaternion.identity);
            Shape(holder, "SiphonTankBelt", CylMesh(), tank, new Vector3(8.15f, 0.5f, 8.15f), gold, false, Quaternion.Euler(0, 12f, 0));
            foreach (float y in new[] { -1.7f, 1.7f })
                Shape(holder, "SiphonTankHoop", CylMesh(), tank + new Vector3(0, y, 0), new Vector3(7.5f, 0.14f, 7.5f), iron, false, Quaternion.Euler(0, 12f, 0));
            for (int k = 0; k < 4; k++)
            {
                Vector3 o = Quaternion.Euler(0, 45f + k * 90f, 0) * Vector3.right;
                ArtPipe(holder, "SiphonChain", tank + o * 2.4f + new Vector3(0, 2.4f, 0), tank + o * 6f + new Vector3(0, 48f, 0), 0.3f, iron);
            }
            Shape(holder, "SiphonRiser", CylMesh(), tank + new Vector3(0, 23f, 0), new Vector3(1.6f, 20f, 1.6f), brass, false, Quaternion.identity);
            foreach (float y in new[] { 8f, 16f, 24f, 32f })
                Shape(holder, "SiphonRiserCollar", CylMesh(), tank + new Vector3(0, y, 0), new Vector3(2.1f, 0.25f, 2.1f), iron, false, Quaternion.identity);
            // Gold lifting off the floor into the bell (it fades as it reaches the mouth).
            StreetFx(fx, new StreetFxSpec
            {
                name = "SiphonDraw", mat = ArtFxGlow(), box = new Vector3(7f, 0.3f, 7f), rate = 7f, life0 = 4.4f, life1 = 5f, size = new Vector2(0.08f, 0.2f),
                vel = new Vector3(0f, 2.5f, 0f), jitter = new Vector3(0.15f, 0.2f, 0.15f), noise = 0.2f, c0 = goldLight, c1 = Color.white,
            }, hub + new Vector3(0, 0.5f, 0));
            StreetFx(fx, new StreetFxSpec
            {
                name = "SiphonMouthGlints", mat = ArtFxSpark(), box = new Vector3(5f, 0.3f, 5f), rate = 3f, life0 = 0.5f, life1 = 1.1f, size = new Vector2(0.12f, 0.26f),
                jitter = new Vector3(0.05f, 0.05f, 0.05f), c0 = goldLight, c1 = Color.white,
            }, mouth - new Vector3(0, 0.5f, 0));
        }

        /// <summary>
        /// The bottling line, along up to six cells of the longest run of free wall: a cabinet with a grated belt, a row
        /// of glowing bottles, a filler head every 3.2 m fed from the wall, a stack of crates at one end; and over it a
        /// grated catwalk on brackets with a pipe rail. Returns the wall faces it took (so no vat is stood there).
        /// </summary>
        private static HashSet<long> SiphonBottlingLine(Transform holder, ZoneGrid g, DungeonArtPlan plan, List<ArtFace> faces, HashSet<Vector2Int> stairCells,
            Material brass, Material iron, Material gold, Material grate)
        {
            float cs = g.cell;
            var took = new HashSet<long>();
            var free = new HashSet<long>();
            foreach (var f in faces)
                if (f.building && ArtFree(g, f.cell, stairCells)) free.Add(ArtKey(f.cell, f.dir + new Vector2Int(2, 2)));
            var best = new List<Vector2Int>();
            Vector2Int bestDir = Vector2Int.zero, bestAlong = Vector2Int.zero;
            foreach (var d in ZoneGrid.Dirs)
            {
                Vector2Int along = new Vector2Int(Mathf.Abs(d.y), Mathf.Abs(d.x)), dd = d + new Vector2Int(2, 2);
                for (int y = 0; y < g.height; y++)
                    for (int x = 0; x < g.width; x++)
                    {
                        var c = new Vector2Int(x, y);
                        if (!free.Contains(ArtKey(c, dd)) || free.Contains(ArtKey(c - along, dd))) continue;
                        var run = new List<Vector2Int>();
                        for (Vector2Int n = c; free.Contains(ArtKey(n, dd)) && g.Level(n) == g.Level(c); n += along) run.Add(n);
                        if (run.Count > best.Count) { best = run; bestDir = d; bestAlong = along; }
                    }
            }
            if (best.Count < 3) return took;
            // The middle six cells of it at most.
            int n0 = Mathf.Max(0, (best.Count - 6) / 2), count = Mathf.Min(6, best.Count);
            Vector3 into = -ZoneGrid.ToLocalDir(bestDir), along3 = ZoneGrid.ToLocalDir(bestAlong);
            Vector3 a = g.Local(best[n0]), b = g.Local(best[n0 + count - 1]);
            float fl = g.Elevation(best[n0].x, best[n0].y) + Lift;
            a.y = b.y = fl;
            for (int k = 0; k < count; k++) took.Add(ArtKey(best[n0 + k], bestDir + new Vector2Int(2, 2)));
            Vector3 wall = (a + b) * 0.5f - into * (cs * 0.5f);         // the middle of the stretch, at the wall's foot
            float L = count * cs - 2f;
            Quaternion rot = Quaternion.LookRotation(into);            // (local X runs along the wall)
            Vector3 belt = wall + into * 1.55f;
            Deco(holder, PrimitiveType.Cube, "SiphonLineCabinet", belt + new Vector3(0, 0.5f, 0), new Vector3(L, 1f, 0.9f), iron, rot, true);
            Deco(holder, PrimitiveType.Cube, "SiphonLineBelt", belt + new Vector3(0, 1.03f, 0), new Vector3(L - 0.2f, 0.06f, 0.6f), grate, rot, false);
            foreach (float s in new[] { -1f, 1f })
                Shape(holder, "SiphonLineRoller", CylMesh(), belt + along3 * (s * (L * 0.5f - 0.1f)) + new Vector3(0, 0.95f, 0), new Vector3(0.4f, 0.4f, 0.4f), brass, false,
                    Quaternion.FromToRotation(Vector3.up, into));
            int bottles = Mathf.FloorToInt((L - 1f) / 0.8f);
            for (int k = 0; k < bottles; k++)
            {
                Vector3 p = belt + along3 * (-(bottles - 1) * 0.4f + k * 0.8f) + new Vector3(0, 1.06f, 0);
                Shape(holder, "SiphonBottle", CylMesh(), p + new Vector3(0, 0.26f, 0), new Vector3(0.26f, 0.26f, 0.26f), gold, false, Quaternion.identity);
                Shape(holder, "SiphonBottleNeck", ConeMesh(), p + new Vector3(0, 0.66f, 0), new Vector3(0.24f, 0.3f, 0.24f), brass, false, Quaternion.identity);
                if (k % 4 == 2)
                {
                    // A filler head over it, fed from the glass pipe on the wall.
                    Shape(holder, "SiphonFiller", ConeMesh(), p + new Vector3(0, 1.25f, 0), new Vector3(0.4f, 0.6f, 0.4f), brass, false, Quaternion.Euler(180f, 0, 0));
                    ArtPipe(holder, "SiphonFillerFeed", p + new Vector3(0, 1.5f, 0), p - into * 1.25f + new Vector3(0, 1.64f, 0), 0.12f, brass);
                }
            }
            // Crates of bottles at one end.
            Vector3 end = belt + along3 * (L * 0.5f + 0.9f);
            Deco(holder, PrimitiveType.Cube, "SiphonCrate", end + new Vector3(0, 0.45f, 0), new Vector3(1.2f, 0.9f, 1f), grate, rot * Quaternion.Euler(0, 6f, 0), true);
            Deco(holder, PrimitiveType.Cube, "SiphonCrate", end + new Vector3(0, 1.25f, 0), new Vector3(1f, 0.7f, 0.9f), grate, rot * Quaternion.Euler(0, -9f, 0), false);
            for (int k = 0; k < 4; k++)
                Shape(holder, "SiphonCrateBottle", CylMesh(), end + rot * new Vector3((k % 2 - 0.5f) * 0.4f, 1.8f, (k / 2 - 0.5f) * 0.4f), new Vector3(0.24f, 0.24f, 0.24f), gold, false, Quaternion.identity);

            // The catwalk over it: 6.9 m up, 1.5 m wide, hard against the wall.
            const float walkY = 6.9f;
            Vector3 walk = wall + into * 1f + new Vector3(0, walkY, 0);
            Deco(holder, PrimitiveType.Cube, "SiphonCatwalk", walk, new Vector3(L, 0.12f, 1.5f), grate, rot, false);
            ArtPipe(holder, "SiphonCatwalkRail", walk + into * 0.7f - along3 * (L * 0.5f) + new Vector3(0, 1.1f, 0), walk + into * 0.7f + along3 * (L * 0.5f) + new Vector3(0, 1.1f, 0), 0.1f, brass);
            int posts = Mathf.Max(2, Mathf.RoundToInt(L / 2.4f));
            for (int k = 0; k <= posts; k++)
            {
                Vector3 p = walk + into * 0.7f + along3 * (-L * 0.5f + L * k / posts);
                Deco(holder, PrimitiveType.Cube, "SiphonCatwalkPost", p + new Vector3(0, 0.55f, 0), new Vector3(0.08f, 1.1f, 0.08f), brass, rot, false);
                if (k % 2 == 0)
                    ArtBeam(holder, "SiphonCatwalkBracket", wall + along3 * (-L * 0.5f + L * k / posts) + into * 0.1f + new Vector3(0, walkY - 1.6f, 0), p - new Vector3(0, 0.1f, 0), 0.14f, 0.14f,
                        iron, along3, false);
            }
            return took;
        }
    }
}
