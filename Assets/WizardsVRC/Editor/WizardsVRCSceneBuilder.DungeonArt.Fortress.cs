using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Iron Fortress look (Calloway's Drill Fortress): a military railhead bolted onto the rock, under the open sky.
    /// It is laid out from its outline:
    ///   - Bastions: every building touching the fortress is built as armour plate instead of a house: 9 m, flat-topped,
    ///     with rivet bands, a hazard-striped foot and a row of spikes on every side that faces open ground.
    ///   - The war train: the longest straight wall with the yard all along it isn't a wall at all but a raised track bed
    ///     with a locomotive and armoured cars standing on it, nose to the drill, and a plate backstop behind.
    ///   - The drill: behind the last boss the wall is bare rock shot through with glowing veins, and over it stands a
    ///     derrick 46 m high with the bit biting down into the stone, an engine deck with stacks, and a beacon on top.
    ///     It is the landmark you see from the way in.
    ///   - Watchtowers on the bastions nearest the fortress's four corners; a signal gantry with the fortress's name
    ///     across the way in.
    ///   - Along the walls: a yellow line on the floor all round the yard, Dominion banners with a cog, crates, sandbags,
    ///     fuel drums, red lamps.
    ///   - In the air: stack smoke, steam, and sparks where the bit meets the stone.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static void FortressArt(Transform holder, Transform fx, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<ArtFace> faces,
            HashSet<Vector2Int> stairCells)
        {
            float cs = g.cell;
            Material plate = PsxTexMat("FortArtPlate", new Color(0.34f, 0.35f, 0.4f), TileTexture(TerrainTexDir + "/DeckPlate.png"), 2.5f);
            Material dark = PMat("FortArtIron", new Color(0.12f, 0.12f, 0.14f), 1f);
            Material hazard = PMat("FortArtHazard", new Color(0.95f, 0.72f, 0.1f), 1f);
            Material red = PsxTexMat("FortArtRed", new Color(0.66f, 0.1f, 0.1f), TileTexture(StreetTexDir + "/Cloth.png"), 1.5f);
            Material lamp = PMat("FortArtLamp", new Color(1f, 0.28f, 0.16f), 1f, new Color(1f, 0.16f, 0.08f));
            Material amber = PMat("FortArtWindow", new Color(1f, 0.76f, 0.36f), 1f, new Color(1f, 0.6f, 0.2f));
            Material brass = PMat("FortArtBrass", new Color(0.8f, 0.62f, 0.26f), 1f, new Color(0.12f, 0.08f, 0.01f));
            Material crate = PsxTexMat("FortArtCrate", new Color(0.42f, 0.34f, 0.22f), TileTexture(StreetTexDir + "/Boards.png"), 1.2f);
            Material sandbag = PsxTexMat("FortArtSandbag", new Color(0.62f, 0.54f, 0.4f), TileTexture(StreetTexDir + "/Cloth.png"), 0.8f);
            Material heart = PMat("FortArtHeart", z.accentColor, 1f, z.accentColor);

            // ---- which walls are the drill's, which the train's, which plain bastions
            var drill = new List<Vector2Int>();
            if (plan.endWall.x >= 0 && plan.shell.Contains(plan.endWall))
            {
                Vector2Int lat = new Vector2Int(-plan.endDir.y, plan.endDir.x);
                foreach (var c in new[] { plan.endWall - lat, plan.endWall, plan.endWall + lat })
                    if (plan.shell.Contains(c)) drill.Add(c);
            }
            var train = new List<Vector2Int>();
            Vector2Int trainYard = Vector2Int.zero, trainAlong = Vector2Int.zero;
            bool TrainCell(Vector2Int c, Vector2Int toYard) { return plan.shell.Contains(c) && !drill.Contains(c) && plan.cells.Contains(c + toYard); }
            foreach (var toYard in ZoneGrid.Dirs)
            {
                Vector2Int along = new Vector2Int(Mathf.Abs(toYard.y), Mathf.Abs(toYard.x));
                for (int y = 0; y < g.height; y++)
                    for (int x = 0; x < g.width; x++)
                    {
                        var c = new Vector2Int(x, y);
                        if (!TrainCell(c, toYard) || TrainCell(c - along, toYard)) continue;      // (c starts a stretch)
                        var run = new List<Vector2Int>();
                        for (Vector2Int n = c; TrainCell(n, toYard) && g.Level(n) == g.Level(c); n += along) run.Add(n);
                        if (run.Count > train.Count) { train = run; trainYard = toYard; trainAlong = along; }
                    }
            }
            if (train.Count < 5) train.Clear();
            var taken = new HashSet<Vector2Int>(drill);
            foreach (var c in train) taken.Add(c);

            var height = FortressBastions(holder, g, plan, taken, plate, dark, hazard);
            if (train.Count > 0) FortressTrain(holder, fx, g, plan, train, trainYard, trainAlong, plate, dark, hazard, red, amber, brass, lamp);
            if (drill.Count > 0) FortressDrill(holder, fx, g, plan, drill, plate, dark, red, lamp, brass, heart);
            int towers = FortressTowers(holder, g, plan, height, plate, dark, red, lamp, amber);
            FortressGantry(holder, g, plan, height, dark, hazard, lamp, heart);

            // ---- along the walls: the yard line, and a banner, crates, sandbags, drums or a lamp by the cell's own number
            int banners = 0, stores = 0;
            foreach (var f in faces)
            {
                Vector2Int behind = f.cell + f.dir;
                if (!f.building || !plan.shell.Contains(behind)) continue;
                Quaternion rot = Quaternion.LookRotation(f.into);
                // A yellow line on the floor 1.2 m from every wall (3 cm proud of the paving).
                Deco(holder, PrimitiveType.Cube, "FortYardLine", f.at + f.into * 1.2f + new Vector3(0, 0.015f, 0), new Vector3(cs, 0.03f, 0.3f), hazard, rot, false);
                if (taken.Contains(behind)) continue;
                float pick = g.Hash(f.cell.x, f.cell.y, 500 + f.dir.x * 3 + f.dir.y);
                bool free = ArtFree(g, f.cell, stairCells);
                if (pick < 0.12f)
                {
                    // A Dominion banner: red cloth in an iron frame, a cog on it.
                    Vector3 at = f.at + new Vector3(0, 5.2f, 0);
                    Deco(holder, PrimitiveType.Cube, "FortBanner", at + f.into * 0.16f, new Vector3(2.2f, 6f, 0.06f), red, rot, false);
                    foreach (float y in new[] { -3.05f, 3.05f })
                        Deco(holder, PrimitiveType.Cube, "FortBannerBar", at + f.into * 0.18f + new Vector3(0, y, 0), new Vector3(2.5f, 0.16f, 0.16f), dark, rot, false);
                    Quaternion flat = Quaternion.FromToRotation(Vector3.up, f.into);
                    Shape(holder, "FortBannerCog", DressTorusFat(), at + f.into * 0.24f + new Vector3(0, 0.6f, 0), new Vector3(1.4f, 0.4f, 1.4f), dark, false, flat);
                    Shape(holder, "FortBannerCogEye", CylMesh(), at + f.into * 0.22f + new Vector3(0, 0.6f, 0), new Vector3(0.5f, 0.03f, 0.5f), hazard, false, flat);
                    banners++;
                }
                else if (pick < 0.3f && free)
                {
                    Vector3 at = f.at + f.into * 1f + f.along * ((pick - 0.2f) * 14f);
                    Deco(holder, PrimitiveType.Cube, "FortCrate", at + new Vector3(0, 0.65f, 0), Vector3.one * 1.3f, crate, rot * Quaternion.Euler(0, 8f, 0), true);
                    Deco(holder, PrimitiveType.Cube, "FortCrate", at + f.along * 1.35f + new Vector3(0, 0.55f, 0), Vector3.one * 1.1f, crate, rot * Quaternion.Euler(0, -12f, 0), false);
                    Deco(holder, PrimitiveType.Cube, "FortCrate", at + f.along * 0.4f + new Vector3(0, 1.75f, 0), Vector3.one * 0.9f, crate, rot * Quaternion.Euler(0, 25f, 0), false);
                    Deco(holder, PrimitiveType.Cube, "FortCrateBand", at + new Vector3(0, 0.65f, 0), new Vector3(1.34f, 0.2f, 1.34f), hazard, rot * Quaternion.Euler(0, 8f, 0), false);
                    stores++;
                }
                else if (pick < 0.42f && free)
                {
                    // Sandbags: five along the wall's foot and four on top of them.
                    for (int k = 0; k < 9; k++)
                    {
                        bool upper = k >= 5;
                        float u = upper ? (k - 5 - 1.5f) * 1.1f : (k - 2) * 1.1f;
                        Shape(holder, "FortSandbag", BlobMesh(), f.at + f.into * 0.9f + f.along * u + new Vector3(0, upper ? 0.62f : 0.22f, 0), new Vector3(1.15f, 0.46f, 0.62f), sandbag, false, rot);
                    }
                    stores++;
                }
                else if (pick < 0.5f && free)
                {
                    for (int k = 0; k < 3; k++)
                    {
                        Vector3 at = f.at + f.into * (0.75f + (k == 1 ? 0.75f : 0f)) + f.along * ((k - 1) * 0.55f);
                        Shape(holder, "FortDrum", CylMesh(), at + new Vector3(0, 0.65f, 0), new Vector3(0.9f, 0.65f, 0.9f), k == 1 ? dark : red, k == 0, Quaternion.identity);
                        Shape(holder, "FortDrumBand", CylMesh(), at + new Vector3(0, 0.65f, 0), new Vector3(0.94f, 0.07f, 0.94f), hazard, false, Quaternion.identity);
                    }
                    stores++;
                }
                else if (pick < 0.6f)
                {
                    Deco(holder, PrimitiveType.Cube, "FortLampArm", f.at + f.into * 0.3f + new Vector3(0, 4.1f, 0), new Vector3(0.14f, 0.14f, 0.6f), dark, rot, false);
                    Deco(holder, PrimitiveType.Cube, "FortLampCage", f.at + f.into * 0.62f + new Vector3(0, 3.8f, 0), new Vector3(0.42f, 0.6f, 0.42f), lamp, rot, false);
                    Deco(holder, PrimitiveType.Cube, "FortLampHood", f.at + f.into * 0.62f + new Vector3(0, 4.16f, 0), new Vector3(0.6f, 0.1f, 0.6f), dark, rot, false);
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (iron fortress): " + height.Count + " cells of bastion, a war train on " + train.Count + " cells, a drill on " +
                      drill.Count + ", " + towers + " watchtowers, " + banners + " banners, " + stores + " stores along the walls.");
        }

        /// <summary>The buildings round the fortress as armour-plate bastions (all but the drill's and the train's cells). Returns each cell's height.</summary>
        private static Dictionary<Vector2Int, float> FortressBastions(Transform holder, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> taken, Material plate,
            Material dark, Material hazard)
        {
            float cs = g.cell;
            var height = new Dictionary<Vector2Int, float>();
            foreach (var r in RectsAt(g, (x, y) => plan.shell.Contains(new Vector2Int(x, y)) && !taken.Contains(new Vector2Int(x, y)), 3, 3))
            {
                Vector3 c = RectCenter(g, r);
                bool edge = r.xMin == 0 || r.yMin == 0 || r.xMax == g.width || r.yMax == g.height;
                float h = edge ? 11f : 9f;
                Block(holder, "FortBastion", c + new Vector3(0, h / 2f, 0), new Vector3(r.width * cs, h, r.height * cs), plate);
                for (int y = r.yMin; y < r.yMax; y++)
                    for (int x = r.xMin; x < r.xMax; x++)
                    {
                        height[new Vector2Int(x, y)] = h;
                        foreach (var d in ZoneGrid.Dirs)
                        {
                            if (!g.Walkable(x + d.x, y + d.y)) continue;
                            Vector3 dir = ZoneGrid.ToLocalDir(d), side = Vector3.Cross(Vector3.up, dir);
                            Quaternion rot = Quaternion.LookRotation(dir);
                            Vector3 face = g.Local(x, y) + dir * (cs * 0.5f + 0.05f);
                            foreach (float by in new[] { 3f, 6f })
                                Deco(holder, PrimitiveType.Cube, "FortRivetBand", face + new Vector3(0, by, 0), new Vector3(cs, 0.26f, 0.14f), dark, rot, false);
                            // The foot: a yellow band with black bars leaning across it.
                            Deco(holder, PrimitiveType.Cube, "FortFoot", face + new Vector3(0, 0.6f, 0), new Vector3(cs, 0.6f, 0.1f), hazard, rot, false);
                            for (int k = 0; k < 4; k++)
                                Deco(holder, PrimitiveType.Cube, "FortFootBar", face + dir * 0.04f + side * ((k - 1.5f) * 2f) + new Vector3(0, 0.6f, 0), new Vector3(0.3f, 0.82f, 0.1f), dark,
                                    rot * Quaternion.Euler(0, 0, 40f), false);
                            // Spikes along the top, and a rail behind them.
                            for (int k = 0; k < 4; k++)
                                Shape(holder, "FortSpike", ConeMesh(), g.Local(x, y) + dir * (cs * 0.5f - 0.3f) + side * ((k - 1.5f) * 2f) + new Vector3(0, h + 0.65f, 0), new Vector3(0.45f, 1.3f, 0.45f),
                                    dark, false, Quaternion.identity);
                            Deco(holder, PrimitiveType.Cube, "FortTopRail", g.Local(x, y) + dir * (cs * 0.5f - 0.9f) + new Vector3(0, h + 0.07f, 0), new Vector3(cs, 0.14f, 0.14f), dark, rot, false);
                        }
                    }
            }
            return height;
        }

        /// <summary>
        /// The war train, standing where a wall would be: a ballast bed a metre high filling the cells (too high to step
        /// up on), a plate backstop along its far side, track, a locomotive at the end nearer the drill and as many
        /// armoured cars behind it as the stretch holds.
        /// </summary>
        private static void FortressTrain(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, List<Vector2Int> run, Vector2Int toYard, Vector2Int alongG,
            Material plate, Material dark, Material hazard, Material red, Material amber, Material brass, Material lamp)
        {
            float cs = g.cell;
            Material ballast = PsxTexMat("FortArtBallast", new Color(0.32f, 0.29f, 0.27f), TileTexture(TerrainTexDir + "/MineRock.png"), 2f);
            Material tie = PsxTexMat("FortArtTie", new Color(0.3f, 0.22f, 0.15f), TileTexture(TerrainTexDir + "/WoodPlanks.png"), 1.2f);
            Vector3 yard = ZoneGrid.ToLocalDir(toYard), along = ZoneGrid.ToLocalDir(alongG);
            Vector3 first = g.Local(run[0]), last = g.Local(run[run.Count - 1]);
            float L = run.Count * cs;
            // The engine stands at the end nearer the last boss; 'dirT' runs from there back down the train.
            Vector3 bossAt = plan.boss.x >= 0 ? g.Local(plan.boss) : first;
            bool fromFirst = (first - bossAt).sqrMagnitude <= (last - bossAt).sqrMagnitude;
            Vector3 dirT = fromFirst ? along : -along;
            Vector3 head = (fromFirst ? first : last) - dirT * (cs * 0.5f);
            head.y = first.y;
            Vector3 mid = head + dirT * (L * 0.5f);
            Quaternion rot = Quaternion.LookRotation(dirT);
            const float bedH = 1f;
            Block(holder, "FortTrackBed", mid + new Vector3(0, bedH / 2f, 0), new Vector3(cs, bedH, L), ballast, rot);
            Block(holder, "FortBackstop", mid - yard * (cs * 0.5f - 0.6f) + new Vector3(0, bedH + 4.5f, 0), new Vector3(1.2f, 9f, L), plate, rot);
            foreach (float by in new[] { 3f, 6f })
                Deco(holder, PrimitiveType.Cube, "FortBackstopBand", mid - yard * (cs * 0.5f - 1.25f) + new Vector3(0, bedH + by, 0), new Vector3(0.12f, 0.26f, L), dark, rot, false);
            Deco(holder, PrimitiveType.Cube, "FortBedEdge", mid + yard * (cs * 0.5f - 0.2f) + new Vector3(0, bedH + 0.03f, 0), new Vector3(0.3f, 0.06f, L), hazard, rot, false);
            Vector3 line = head + yard * 0.8f + new Vector3(0, bedH, 0);      // the track's centre line, at the bed's top
            int ties = Mathf.FloorToInt(L / 1.6f);
            for (int k = 0; k < ties; k++)
                Deco(holder, PrimitiveType.Cube, "FortTie", line + dirT * (0.8f + k * 1.6f) + new Vector3(0, 0.05f, 0), new Vector3(2.5f, 0.1f, 0.36f), tie, rot, false);
            foreach (float s in new[] { -1f, 1f })
                Deco(holder, PrimitiveType.Cube, "FortRail", line + dirT * (L * 0.5f) + yard * (s * 0.75f) + new Vector3(0, 0.16f, 0), new Vector3(0.16f, 0.12f, L), dark, rot, false);
            Vector3 deck = line + new Vector3(0, 0.22f, 0);                   // the top of the rails
            Quaternion axle = Quaternion.FromToRotation(Vector3.up, yard);

            // The locomotive: 12 m, its nose to the drill.
            Vector3 eng = deck + dirT * 1f;
            Deco(holder, PrimitiveType.Cube, "FortEngineFrame", eng + dirT * 5.5f + new Vector3(0, 1.15f, 0), new Vector3(2.6f, 0.5f, 11f), dark, rot, true);
            Shape(holder, "FortEngineBoiler", CylMesh(), eng + dirT * 4.2f + new Vector3(0, 2.85f, 0), new Vector3(2.9f, 3.6f, 2.9f), plate, false, Quaternion.FromToRotation(Vector3.up, dirT));
            Shape(holder, "FortEngineFront", CylMesh(), eng + dirT * 0.55f + new Vector3(0, 2.85f, 0), new Vector3(3.15f, 0.16f, 3.15f), dark, false, Quaternion.FromToRotation(Vector3.up, dirT));
            Shape(holder, "FortEngineLamp", CylMesh(), eng + dirT * 0.36f + new Vector3(0, 2.85f, 0), new Vector3(0.9f, 0.08f, 0.9f), amber, false, Quaternion.FromToRotation(Vector3.up, dirT));
            Deco(holder, PrimitiveType.Cube, "FortEnginePlough", eng + dirT * 0.2f + new Vector3(0, 0.9f, 0), new Vector3(2.1f, 1.3f, 2.1f), plate, rot * Quaternion.Euler(0, 45f, 0), false);
            Deco(holder, PrimitiveType.Cube, "FortEngineCab", eng + dirT * 9.5f + new Vector3(0, 3.1f, 0), new Vector3(2.9f, 3.4f, 2.8f), plate, rot, false);
            Deco(holder, PrimitiveType.Cube, "FortEngineCabRoof", eng + dirT * 9.5f + new Vector3(0, 4.92f, 0), new Vector3(3.3f, 0.24f, 3.3f), dark, rot, false);
            Deco(holder, PrimitiveType.Cube, "FortEngineCabWindow", eng + dirT * 9.5f + yard * 1.46f + new Vector3(0, 3.7f, 0), new Vector3(0.08f, 0.9f, 1.4f), amber, rot, false);
            Deco(holder, PrimitiveType.Cube, "FortEngineStripe", eng + dirT * 5.5f + yard * 1.33f + new Vector3(0, 1.15f, 0), new Vector3(0.08f, 0.3f, 11f), red, rot, false);
            Shape(holder, "FortEngineStack", CylMesh(), eng + dirT * 1.8f + new Vector3(0, 5.2f, 0), new Vector3(0.9f, 1f, 0.9f), dark, false, Quaternion.identity);
            Shape(holder, "FortEngineStackCrown", ConeMesh(), eng + dirT * 1.8f + new Vector3(0, 6.6f, 0), new Vector3(1.6f, 0.9f, 1.6f), dark, false, Quaternion.Euler(180f, 0, 0));
            Shape(holder, "FortEngineDome", BlobMesh(), eng + dirT * 4.8f + new Vector3(0, 4.4f, 0), new Vector3(1.3f, 1.2f, 1.3f), brass, false, Quaternion.identity);
            foreach (float u in new[] { 2.6f, 4.8f, 7f, 9.6f })
                foreach (float s in new[] { -1f, 1f })
                {
                    Shape(holder, "FortEngineWheel", DressTorusFat(), eng + dirT * u + yard * (s * 1.3f) + new Vector3(0, 0.95f, 0), new Vector3(1.9f, 1.2f, 1.9f), dark, false, axle);
                    Shape(holder, "FortEngineWheelHub", CylMesh(), eng + dirT * u + yard * (s * 1.3f) + new Vector3(0, 0.95f, 0), new Vector3(1.5f, 0.07f, 1.5f), plate, false, axle);
                }
            Deco(holder, PrimitiveType.Cube, "FortEngineRod", eng + dirT * 5.8f + yard * 1.5f + new Vector3(0, 0.95f, 0), new Vector3(0.12f, 0.2f, 7f), brass, rot, false);
            StreetFx(fx, new StreetFxSpec
            {
                name = "FortEngineSmoke", mat = ArtFxPuff(), box = new Vector3(0.5f, 0.2f, 0.5f), rate = 1.6f, life0 = 5f, life1 = 8f, size = new Vector2(1.2f, 2f),
                vel = new Vector3(0.6f, 1.4f, 0.25f), jitter = new Vector3(0.2f, 0.25f, 0.2f), grow = 3f, spin = 25f, alpha = 0.5f,
                c0 = new Color(0.16f, 0.15f, 0.16f), c1 = new Color(0.32f, 0.3f, 0.3f),
            }, eng + dirT * 1.8f + new Vector3(0, 7.2f, 0));
            StreetFx(fx, new StreetFxSpec
            {
                name = "FortEngineSteam", mat = ArtFxPuff(), box = Vector3.one * 0.15f, rate = 2.5f, life0 = 1.4f, life1 = 2.4f, size = new Vector2(0.4f, 0.7f),
                vel = yard * 1.2f + new Vector3(0f, 0.5f, 0f), jitter = new Vector3(0.15f, 0.15f, 0.15f), grow = 3.2f, spin = 40f, alpha = 0.45f,
                c0 = new Color(0.9f, 0.92f, 0.95f), c1 = Color.white,
            }, eng + dirT * 2.6f + yard * 1.6f + new Vector3(0, 0.9f, 0));

            // Armoured cars: 10 m each, a turret on every one, its gun laid over the yard.
            int cars = 0;
            for (float u = 13.4f; u + 10.4f <= L - 0.6f; u += 11.2f)
            {
                Vector3 car = deck + dirT * (u + 5f);
                Deco(holder, PrimitiveType.Cube, "FortCarFrame", car + new Vector3(0, 1.05f, 0), new Vector3(2.5f, 0.4f, 10f), dark, rot, false);
                Deco(holder, PrimitiveType.Cube, "FortCarBody", car + new Vector3(0, 2.75f, 0), new Vector3(2.9f, 3f, 9.6f), plate, rot, true);
                Deco(holder, PrimitiveType.Cube, "FortCarRoof", car + new Vector3(0, 4.35f, 0), new Vector3(3.1f, 0.2f, 9.9f), dark, rot, false);
                Deco(holder, PrimitiveType.Cube, "FortCarStripe", car + yard * 1.47f + new Vector3(0, 2.2f, 0), new Vector3(0.08f, 0.5f, 9.6f), red, rot, false);
                foreach (float w in new[] { -3f, 0f, 3f })
                    Deco(holder, PrimitiveType.Cube, "FortCarSlit", car + dirT * w + yard * 1.47f + new Vector3(0, 3.5f, 0), new Vector3(0.08f, 0.26f, 1f), amber, rot, false);
                Shape(holder, "FortCarTurret", CylMesh(), car + new Vector3(0, 5.05f, 0), new Vector3(2.3f, 0.6f, 2.3f), plate, false, Quaternion.identity);
                Vector3 muzzle = (yard + dirT * ((cars % 2 == 0 ? 0.35f : -0.35f)) + Vector3.up * 0.22f).normalized;
                ArtPipe(holder, "FortCarGun", car + new Vector3(0, 5.1f, 0) + muzzle * 0.8f, car + new Vector3(0, 5.1f, 0) + muzzle * 4.2f, 0.34f, dark);
                foreach (float w in new[] { -3.6f, -2f, 2f, 3.6f })
                    foreach (float s in new[] { -1f, 1f })
                        Shape(holder, "FortCarWheel", DressTorusFat(), car + dirT * w + yard * (s * 1.25f) + new Vector3(0, 0.62f, 0), new Vector3(1.24f, 0.9f, 1.24f), dark, false, axle);
                Deco(holder, PrimitiveType.Cube, "FortCarCoupling", car - dirT * 5.5f + new Vector3(0, 1.05f, 0), new Vector3(0.36f, 0.3f, 1.4f), dark, rot, false);
                cars++;
            }
            // A red lamp on a post at each end of the bed.
            foreach (float u in new[] { 0.6f, L - 0.6f })
            {
                Vector3 p = head + dirT * u + yard * (cs * 0.5f - 0.5f) + new Vector3(0, bedH, 0);
                Deco(holder, PrimitiveType.Cube, "FortBedLampPost", p + new Vector3(0, 1.5f, 0), new Vector3(0.14f, 3f, 0.14f), dark, Quaternion.identity, false);
                Deco(holder, PrimitiveType.Cube, "FortBedLamp", p + new Vector3(0, 3.2f, 0), new Vector3(0.4f, 0.5f, 0.4f), lamp, Quaternion.identity, false);
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (iron fortress): the war train is " + L + " m long: an engine and " + cars + " armoured cars.");
        }

        /// <summary>
        /// The drill, on the end wall's cells: bare rock 7 m high with glowing veins and a great stone of the zone's accent
        /// colour in its face; a derrick of four raking legs to a crown 46 m up, girts and cross braces; the bore pipe
        /// down its middle to a chuck and a fluted bit sunk into the rock; an engine deck 16 m up with a boiler, a flywheel
        /// and two smoking stacks; a red beacon and a Dominion pennant on top.
        /// </summary>
        private static void FortressDrill(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, List<Vector2Int> cellsD, Material plate, Material dark,
            Material red, Material lamp, Material brass, Material heart)
        {
            float cs = g.cell;
            Material rock = PsxTexMat("FortArtRock", new Color(0.5f, 0.34f, 0.28f), TileTexture(TerrainTexDir + "/RedRock.png"), 4f);
            Vector3 c = Vector3.zero;
            foreach (var d in cellsD) c += g.Local(d);
            c /= cellsD.Count;
            Vector3 into = -ZoneGrid.ToLocalDir(plan.endDir), side = Vector3.Cross(Vector3.up, into);
            Quaternion rot = Quaternion.LookRotation(into);
            float W = cellsD.Count * cs;
            const float rockH = 7f, deckY = 16f, crownY = 46f;
            Block(holder, "FortDrillRock", c + new Vector3(0, rockH / 2f, 0), new Vector3(W, rockH, cs), rock, rot);
            for (int k = 0; k < 4; k++)
                Shape(holder, "FortDrillCrag", BlobMesh(), c + side * ((k - 1.5f) * W * 0.24f) + into * ((k % 2 == 0 ? 1f : -1.2f)) + new Vector3(0, rockH - 0.2f, 0),
                    new Vector3(W * 0.3f, 2.2f + (k % 3) * 0.9f, cs * 0.7f), rock, false, Quaternion.Euler(0, k * 37f, 0));
            // The veins: cracks of light fanning up the face from the great stone at its foot.
            Vector3 face = c + into * (cs * 0.5f + 0.06f);
            Shape(holder, "FortHeartStone", GemMesh(), face + new Vector3(0, 2.3f, 0), new Vector3(2f, 3f, 0.9f), heart, false, rot);
            for (int k = 0; k < 7; k++)
            {
                float a = Mathf.Lerp(18f, 162f, k / 6f) * Mathf.Deg2Rad;
                Vector3 dir = side * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a);
                // (Each stops short of the rock's top and its ends.)
                float len = Mathf.Min(2.2f + (k * 37 % 5) * 0.55f, Mathf.Min((rockH - 2.5f) / Mathf.Max(0.2f, Mathf.Sin(a)), (W * 0.5f - 0.4f) / Mathf.Max(0.2f, Mathf.Abs(Mathf.Cos(a)))) - 0.9f);
                if (len < 0.4f) continue;
                ArtBeam(holder, "FortHeartVein", face + new Vector3(0, 2.3f, 0) + dir * 0.9f, face + new Vector3(0, 2.3f, 0) + dir * (0.9f + len), 0.16f, 0.1f, heart, into, false);
            }
            StreetFx(fx, new StreetFxSpec
            {
                name = "FortHeartMotes", mat = ArtFxGlow(), box = new Vector3(3f, 2.5f, 0.4f), rate = 2.2f, life0 = 3f, life1 = 6f, size = new Vector2(0.05f, 0.12f),
                vel = new Vector3(0f, 0.2f, 0f), jitter = new Vector3(0.12f, 0.1f, 0.12f), noise = 0.3f, c0 = heart.color, c1 = Color.white,
            }, face + into * 0.5f + new Vector3(0, 2.6f, 0)).transform.localRotation = rot;

            // The bit, sunk 60 cm into the rock, its flutes, the chuck and the bore pipe.
            Vector3 top = c + new Vector3(0, rockH, 0);
            Shape(holder, "FortDrillBit", ConeMesh(), top + new Vector3(0, 2.9f, 0), new Vector3(5f, 7f, 5f), plate, false, Quaternion.Euler(180f, 0, 0));
            for (int k = 0; k < 3; k++)
                Shape(holder, "FortDrillFlute", DressTorusFat(), top + new Vector3(0, 1.6f + k * 1.8f, 0), Vector3.one * (2f + k * 1.3f), dark, false, Quaternion.Euler(18f, k * 120f, 0));
            Shape(holder, "FortDrillChuck", CylMesh(), top + new Vector3(0, 7.2f, 0), new Vector3(5.6f, 0.8f, 5.6f), dark, false, Quaternion.identity);
            Shape(holder, "FortDrillPipe", CylMesh(), c + new Vector3(0, (rockH + 8f + crownY) / 2f, 0), new Vector3(2f, (crownY - rockH - 8f) / 2f, 2f), plate, false, Quaternion.identity);
            foreach (float y in new[] { 22f, 30f, 38f })
                Shape(holder, "FortDrillCollar", CylMesh(), c + new Vector3(0, y, 0), new Vector3(2.5f, 0.3f, 2.5f), brass, false, Quaternion.identity);
            StreetFx(fx, new StreetFxSpec
            {
                name = "FortDrillSparks", mat = ArtFxSpark(), box = new Vector3(2.2f, 0.2f, 2.2f), rate = 6f, life0 = 0.4f, life1 = 0.9f, size = new Vector2(0.08f, 0.16f),
                vel = new Vector3(0f, 1.6f, 0f), jitter = new Vector3(1.6f, 1f, 1.6f), gravity = 0.8f, c0 = heart.color, c1 = Color.white,
            }, top + new Vector3(0, 0.3f, 0));

            // The derrick: four legs from the rock's corners to the crown, girts at three heights, braces on the yard's side.
            float bx = W * 0.5f - 1f, bz = cs * 0.5f - 0.9f;
            const float tx = 1.7f;
            var corners = new[] { new Vector2(-1, -1), new Vector2(1, -1), new Vector2(1, 1), new Vector2(-1, 1) };
            System.Func<int, float, Vector3> onLeg = (i, y) =>
            {
                float t = Mathf.InverseLerp(rockH, crownY, y);
                return c + side * (corners[i].x * Mathf.Lerp(bx, tx, t)) + into * (corners[i].y * Mathf.Lerp(bz, tx, t)) + new Vector3(0, y, 0);
            };
            for (int i = 0; i < 4; i++)
            {
                ArtBeam(holder, "FortDerrickLeg", onLeg(i, rockH - 0.5f), onLeg(i, crownY), 0.9f, 0.9f, dark, into, false);
                int j = (i + 1) % 4;
                foreach (float y in new[] { deckY, 26f, 36f })
                    ArtBeam(holder, "FortDerrickGirt", onLeg(i, y), onLeg(j, y), 0.5f, 0.5f, dark, Vector3.up, false);
            }
            float[] bays = { deckY, 26f, 36f, crownY - 1f };
            for (int k = 0; k + 1 < bays.Length; k++)
            {
                // (Corners 2 and 3 are the yard's side.)
                ArtBeam(holder, "FortDerrickBrace", onLeg(3, bays[k]), onLeg(2, bays[k + 1]), 0.3f, 0.3f, dark, into, false);
                ArtBeam(holder, "FortDerrickBrace", onLeg(2, bays[k]), onLeg(3, bays[k + 1]), 0.3f, 0.3f, dark, into, false);
            }
            Deco(holder, PrimitiveType.Cube, "FortDerrickCrown", c + new Vector3(0, crownY + 0.6f, 0), new Vector3(4.6f, 1.2f, 4.6f), dark, rot, false);
            Deco(holder, PrimitiveType.Sphere, "FortDerrickBeacon", c + new Vector3(0, crownY + 1.9f, 0), Vector3.one * 1.4f, lamp, Quaternion.identity, false);
            Deco(holder, PrimitiveType.Cube, "FortDerrickMast", c + side * 1.6f + new Vector3(0, crownY + 4.2f, 0), new Vector3(0.18f, 6f, 0.18f), dark, Quaternion.identity, false);
            Deco(holder, PrimitiveType.Cube, "FortDerrickPennant", c + side * 3.5f + new Vector3(0, crownY + 6f, 0), new Vector3(3.6f, 2f, 0.08f), red, rot, false);

            // The engine deck: a plate floor round the pipe, a boiler, a flywheel on the yard's edge, two stacks.
            Deco(holder, PrimitiveType.Cube, "FortEngineDeck", c + new Vector3(0, deckY + 0.3f, 0), new Vector3(W * 0.78f, 0.5f, cs * 0.9f), plate, rot, false);
            Vector3 deckTop = c + new Vector3(0, deckY + 0.55f, 0);
            Shape(holder, "FortDeckBoiler", CylMesh(), deckTop - side * (W * 0.22f) + new Vector3(0, 1.5f, 0), new Vector3(3f, 3f, 3f), plate, false, Quaternion.FromToRotation(Vector3.up, into));
            Shape(holder, "FortDeckFlywheel", DressTorusFat(), deckTop + side * (W * 0.2f) + into * (cs * 0.45f - 0.6f) + new Vector3(0, 2.7f, 0), new Vector3(5f, 2.4f, 5f), dark, false,
                Quaternion.FromToRotation(Vector3.up, into));
            Vector3 hub = deckTop + side * (W * 0.2f) + into * (cs * 0.45f - 0.6f) + new Vector3(0, 2.7f, 0);
            ArtBeam(holder, "FortFlywheelSpoke", hub - side * 2.4f, hub + side * 2.4f, 0.2f, 0.2f, dark, Vector3.up, false);
            ArtBeam(holder, "FortFlywheelSpoke", hub - new Vector3(0, 2.4f, 0), hub + new Vector3(0, 2.4f, 0), 0.2f, 0.2f, dark, side, false);
            foreach (float s in new[] { -1f, 1f })
            {
                Vector3 stack = deckTop + side * (s * W * 0.3f) - into * (cs * 0.3f);
                Shape(holder, "FortDeckStack", CylMesh(), stack + new Vector3(0, 5f, 0), new Vector3(1.2f, 5f, 1.2f), dark, false, Quaternion.identity);
                Shape(holder, "FortDeckStackBand", CylMesh(), stack + new Vector3(0, 9.6f, 0), new Vector3(1.5f, 0.3f, 1.5f), red, false, Quaternion.identity);
                StreetFx(fx, new StreetFxSpec
                {
                    name = "FortDrillSmoke", mat = ArtFxPuff(), box = new Vector3(0.7f, 0.2f, 0.7f), rate = 1.4f, life0 = 6f, life1 = 9f, size = new Vector2(1.8f, 2.8f),
                    vel = new Vector3(0.7f, 1.5f, 0.3f), jitter = new Vector3(0.2f, 0.25f, 0.2f), grow = 3f, spin = 22f, alpha = 0.5f,
                    c0 = new Color(0.15f, 0.14f, 0.15f), c1 = new Color(0.3f, 0.28f, 0.28f),
                }, stack + new Vector3(0, 10.4f, 0));
            }
            StreetFx(fx, new StreetFxSpec
            {
                name = "FortDrillSteam", mat = ArtFxPuff(), box = Vector3.one * 0.3f, rate = 2.5f, life0 = 1.6f, life1 = 2.6f, size = new Vector2(0.6f, 1f),
                vel = into * 1.4f + new Vector3(0f, 0.6f, 0f), jitter = new Vector3(0.2f, 0.2f, 0.2f), grow = 3.2f, spin = 40f, alpha = 0.45f,
                c0 = new Color(0.9f, 0.92f, 0.95f), c1 = Color.white,
            }, top + into * 2.9f + new Vector3(0, 7.2f, 0));
        }

        /// <summary>
        /// Watchtowers on the bastions nearest the four corners of the fortress's bounds: four legs with a brace on each
        /// side, a deck, an armoured cabin with a lit slit all round, a peaked roof, a red beacon, a mast and a flag.
        /// </summary>
        private static int FortressTowers(Transform holder, ZoneGrid g, DungeonArtPlan plan, Dictionary<Vector2Int, float> height, Material plate, Material dark,
            Material red, Material lamp, Material amber)
        {
            if (height.Count == 0) return 0;
            int x0 = int.MaxValue, y0 = int.MaxValue, x1 = int.MinValue, y1 = int.MinValue;
            foreach (var c in plan.cells) { x0 = Mathf.Min(x0, c.x); y0 = Mathf.Min(y0, c.y); x1 = Mathf.Max(x1, c.x); y1 = Mathf.Max(y1, c.y); }
            var used = new List<Vector2Int>();
            foreach (var corner in new[] { new Vector2Int(x0 - 1, y0 - 1), new Vector2Int(x1 + 1, y0 - 1), new Vector2Int(x1 + 1, y1 + 1), new Vector2Int(x0 - 1, y1 + 1) })
            {
                Vector2Int best = new Vector2Int(-1, -1);
                int bestD = int.MaxValue;
                for (int y = 0; y < g.height; y++)
                    for (int x = 0; x < g.width; x++)
                    {
                        var c = new Vector2Int(x, y);
                        if (!height.ContainsKey(c)) continue;
                        int d = Mathf.Abs(x - corner.x) + Mathf.Abs(y - corner.y);
                        if (d < bestD) { bestD = d; best = c; }
                    }
                if (best.x < 0 || used.Contains(best)) continue;
                used.Add(best);
                Vector3 p = g.Local(best) + new Vector3(0, height[best], 0);
                const float legH = 9f;
                var legs = new[] { new Vector2(-1, -1), new Vector2(1, -1), new Vector2(1, 1), new Vector2(-1, 1) };
                for (int i = 0; i < 4; i++)
                {
                    Vector3 b0 = p + new Vector3(legs[i].x * 1.9f, 0, legs[i].y * 1.9f), t0 = p + new Vector3(legs[i].x * 1.4f, legH, legs[i].y * 1.4f);
                    ArtBeam(holder, "FortTowerLeg", b0, t0, 0.32f, 0.32f, dark, Vector3.right, false);
                    int j = (i + 1) % 4;
                    Vector3 t1 = p + new Vector3(legs[j].x * 1.4f, legH, legs[j].y * 1.4f);
                    ArtBeam(holder, "FortTowerBrace", b0, t1, 0.2f, 0.2f, dark, Vector3.up, false);
                }
                Deco(holder, PrimitiveType.Cube, "FortTowerDeck", p + new Vector3(0, legH + 0.15f, 0), new Vector3(4.4f, 0.3f, 4.4f), dark, Quaternion.identity, false);
                Deco(holder, PrimitiveType.Cube, "FortTowerCabin", p + new Vector3(0, legH + 1.6f, 0), new Vector3(3.6f, 2.6f, 3.6f), plate, Quaternion.identity, false);
                Deco(holder, PrimitiveType.Cube, "FortTowerSlit", p + new Vector3(0, legH + 2f, 0), new Vector3(3.68f, 0.45f, 2.4f), amber, Quaternion.identity, false);
                Deco(holder, PrimitiveType.Cube, "FortTowerSlit", p + new Vector3(0, legH + 2f, 0), new Vector3(2.4f, 0.45f, 3.68f), amber, Quaternion.identity, false);
                Shape(holder, "FortTowerRoof", ConeMesh(), p + new Vector3(0, legH + 3.7f, 0), new Vector3(5.6f, 1.6f, 5.6f), dark, false, Quaternion.Euler(0, 22.5f, 0));
                Deco(holder, PrimitiveType.Sphere, "FortTowerBeacon", p + new Vector3(0, legH + 4.7f, 0), Vector3.one * 0.6f, lamp, Quaternion.identity, false);
                Deco(holder, PrimitiveType.Cube, "FortTowerMast", p + new Vector3(1.2f, legH + 6f, 1.2f), new Vector3(0.12f, 5f, 0.12f), dark, Quaternion.identity, false);
                Deco(holder, PrimitiveType.Cube, "FortTowerFlag", p + new Vector3(2.4f, legH + 7.7f, 1.2f), new Vector3(2.3f, 1.4f, 0.06f), red, Quaternion.identity, false);
            }
            return used.Count;
        }

        /// <summary>
        /// A signal gantry across the way in, if it is no more than six cells wide between bastions: a lattice girder
        /// 11.4 to 13 m up resting on both walls, a signal lamp hung from it over each cell (their feet 9.9 m up), and the
        /// fortress's name on a board facing those who come in.
        /// </summary>
        private static void FortressGantry(Transform holder, ZoneGrid g, DungeonArtPlan plan, Dictionary<Vector2Int, float> height, Material dark, Material hazard,
            Material lamp, Material heart)
        {
            float cs = g.cell;
            Vector2Int fwd = new Vector2Int(0, -1);
            float bestDot = float.MinValue;
            foreach (var d in ZoneGrid.Dirs)
            {
                float dot = Vector3.Dot(ZoneGrid.ToLocalDir(d), plan.inward);
                if (dot > bestDot) { bestDot = dot; fwd = d; }
            }
            Vector2Int lat = new Vector2Int(-fwd.y, fwd.x);
            Vector2Int a = plan.start, b = plan.start;
            while (plan.cells.Contains(a - lat)) a -= lat;
            while (plan.cells.Contains(b + lat)) b += lat;
            int n = Mathf.Abs(b.x - a.x) + Mathf.Abs(b.y - a.y) + 1;
            if (n > 6 || !height.ContainsKey(a - lat) || !height.ContainsKey(b + lat)) return;
            Vector3 inward = ZoneGrid.ToLocalDir(fwd), ax = ZoneGrid.ToLocalDir(lat);
            Vector3 pa = g.Local(a) - ax * (cs * 0.5f + 1.5f), pb = g.Local(b) + ax * (cs * 0.5f + 1.5f);
            pa.y = pb.y = plan.floor;
            const float lowY = 11.4f, highY = 13f;
            foreach (float y in new[] { lowY + 0.2f, highY - 0.2f })
                foreach (float s in new[] { -0.5f, 0.5f })
                    ArtBeam(holder, "FortGantryChord", pa + inward * s + new Vector3(0, y, 0), pb + inward * s + new Vector3(0, y, 0), 0.3f, 0.4f, dark, Vector3.up, false);
            float span = (pb - pa).magnitude;
            int bays = Mathf.Max(2, Mathf.RoundToInt(span / 4f));
            for (int k = 0; k <= bays; k++)
            {
                Vector3 p = Vector3.Lerp(pa, pb, k / (float)bays);
                foreach (float s in new[] { -0.5f, 0.5f })
                {
                    ArtBeam(holder, "FortGantryPost", p + inward * s + new Vector3(0, lowY, 0), p + inward * s + new Vector3(0, highY, 0), 0.18f, 0.18f, dark, inward, false);
                    if (k < bays)
                        ArtBeam(holder, "FortGantryLace", p + inward * s + new Vector3(0, k % 2 == 0 ? lowY : highY, 0),
                            Vector3.Lerp(pa, pb, (k + 1) / (float)bays) + inward * s + new Vector3(0, k % 2 == 0 ? highY : lowY, 0), 0.14f, 0.14f, dark, inward, false);
                }
            }
            // Bearings down onto the two walls.
            foreach (var end in new[] { new KeyValuePair<Vector3, float>(pa + ax * 0.8f, height[a - lat]), new KeyValuePair<Vector3, float>(pb - ax * 0.8f, height[b + lat]) })
                if (end.Value < lowY)
                    Deco(holder, PrimitiveType.Cube, "FortGantryBearing", end.Key + new Vector3(0, (end.Value + lowY) / 2f, 0), new Vector3(1.4f, lowY - end.Value, 1.4f), dark,
                        Quaternion.LookRotation(inward), false);
            // A signal over each cell: a black box with a red lamp and one of the zone's colour.
            for (int k = 0; k < n; k++)
            {
                Vector3 p = g.Local(a + lat * k);
                p.y = plan.floor + lowY;
                Deco(holder, PrimitiveType.Cube, "FortSignalBox", p - new Vector3(0, 0.75f, 0), new Vector3(0.7f, 1.5f, 0.5f), dark, Quaternion.LookRotation(inward), false);
                Deco(holder, PrimitiveType.Sphere, "FortSignalRed", p - inward * 0.26f - new Vector3(0, 0.4f, 0), Vector3.one * 0.42f, lamp, Quaternion.identity, false);
                Deco(holder, PrimitiveType.Sphere, "FortSignalGo", p - inward * 0.26f - new Vector3(0, 1.05f, 0), Vector3.one * 0.42f, k % 2 == 0 ? heart : dark, Quaternion.identity, false);
            }
            Vector3 board = (pa + pb) * 0.5f - inward * 0.75f + new Vector3(0, (lowY + highY) / 2f, 0);
            float boardW = Mathf.Min(span - 6f, 18f);
            Deco(holder, PrimitiveType.Cube, "FortNameBoard", board, new Vector3(boardW, 1.5f, 0.2f), dark, Quaternion.LookRotation(inward), false);
            Deco(holder, PrimitiveType.Cube, "FortNameBoardEdge", board + inward * 0.02f, new Vector3(boardW + 0.3f, 1.8f, 0.16f), hazard, Quaternion.LookRotation(inward), false);
            var text = WorldText(holder, "FortName", board - inward * 0.13f, Quaternion.LookRotation(inward), new Vector2(4200, 340), 0.004f, (plan.name ?? "").ToUpperInvariant(), 170);
            text.color = new Color(0.98f, 0.8f, 0.2f);
        }
    }
}
