using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Timber Mine look (Copperbottom Mine): the one dungeon that is truly underground, sixty years of honest hands'
    /// work, lantern-lit, and full of things that glow by themselves. Its pieces are modelled (Models/Pit, from
    /// Tools/blender/props_pit.py and on); it is laid out from the ways through it:
    ///   - The roof: one cavern roof over the whole mine, low where it meets the walls and high over the middle of the caves
    ///     (MineRoofAt), hung with stone, roots and crystals. Outside it is a mountain, with buttes along its edge.
    ///   - The walls, a length to a cell: rock, shored rock, side tunnels with a lamp still lit in them, a seam being
    ///     followed, a geode the pick broke into, chutes, the Corps' pipes, and one small red door.
    ///   - The railway: narrow gauge from the mouth to the last boss and on to the furnace, with a branch to every other
    ///     ring, bends and points and all. Nothing on it is over 7 cm, so a duel ring sits over it. An engine and its carts
    ///     stand on it wherever no ring could reach.
    ///   - Timber sets across every gallery up to five cells wide, trussed, propped to the roof, lanterns under them.
    ///   - Out in the caves: columns of stone and cribs of logs holding the roof up, and the machines (a stamp mill, the
    ///     beam engine), a split geode, a shaft to the level below, the nugget they can't get out.
    ///   - The mouth: the great mole the first miners swore they'd followed in, the mine's name under his chin, and on the
    ///     mountain over him the headframe, whose lamp the whole camp steers by.
    ///   - The end wall behind the last boss: the Corps' furnace, a salamander of cast iron, pouring.
    ///   - In the air: grit sifting down, drips, fireflies over the pools, sparks over the pour.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static readonly Color MineLamp = new Color(1f, 0.82f, 0.6f), MineTeal = new Color(0.42f, 0.92f, 0.86f), MineOre = new Color(1f, 0.56f, 0.32f);

        /// <summary>A mine's rock: its street's own building colour, a good deal lighter (the picture on it is dark).</summary>
        private static Color MineStone(ZoneDefinition z)
        {
            Color b = z.buildingColor * 1.5f;
            return new Color(Mathf.Min(0.95f, b.r), Mathf.Min(0.95f, b.g), Mathf.Min(0.95f, b.b));
        }

        private static object[] MineWear(ZoneDefinition z)
        {
            Color b = MineStone(z);
            return new object[]
            {
                "Rock", PsxTexMat(z.zoneKey + "_MineRock", b, TileTexture(TerrainTexDir + "/MountainRock.png"), 4.5f),
                "Deep", PsxTexMat(z.zoneKey + "_MineDeep", b * 0.62f, TileTexture(TerrainTexDir + "/MineRock.png"), 3f),
                "Ore", new Tint(new Color(1f, 0.52f, 0.24f), 0.45f), "Crystal", new Tint(new Color(0.36f, 0.9f, 0.8f), 0.4f), "Glow", new Tint(new Color(1f, 0.78f, 0.42f), 0.5f),
            };
        }

        /// <summary>The bays of the mine's walls, in the order they come along: which face, and what grows or stands at its foot.</summary>
        private static readonly string[] MineBays = { "0", "1", "3", "8", "2", "0 mite", "4", "0 caps", "5", "1", "6", "9", "2", "0 caps", "7", "3", "0 mite", "4" };

        private static void MineArt(Transform holder, Transform fx, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<ArtFace> faces, List<Vector2Int> rings,
            HashSet<Vector2Int> stairCells)
        {
            float cs = g.cell;
            object[] wear = MineWear(z);
            _lampsHere.roof = (x, y) => MineRoofAt(g, plan, x, y);
            Vector2Int under = plan.cells.Contains(plan.start - plan.ahead) ? plan.start - plan.ahead : plan.start;       // (the headframe stands over this cell)

            MineCavern(holder, g, plan, g.Local(under), wear);
            MineWalls(holder, g, plan, stairCells, wear);
            MineRailway(holder, g, plan, rings, wear);
            int sets = MineSets(holder, g, plan, wear);
            MineMouth(holder, fx, g, plan, g.Local(under), wear);
            if (plan.endWall.x >= 0) MineSmelter(holder, fx, g, plan, wear);
            MineStanding(holder, fx, g, plan, wear);

            // ---- in the corners: ore, powder, what the shift left; stone and crystal where nothing's been dug
            int corners = 0;
            foreach (var c in plan.cells)
            {
                Vector3 a, b;
                if (!ArtFree(g, c, stairCells) || !ArtCorner(g, c, out a, out b)) continue;
                Vector3 p = g.Local(c) + (a + b) * (cs * 0.5f - 1.9f);
                p.y = g.Elevation(c.x, c.y) + Lift;
                float pick = g.Hash(c.x, c.y, 470), yaw = Quaternion.LookRotation(-(a + b)).eulerAngles.y;
                int kind = (int)(pick * 5.99f);
                Solid(Model(holder, kind < 3 ? "Pit/Heap" + kind : "Pit/Mite" + (kind - 3), p, yaw, 1f, wear), 0.7f);
                Lamp(holder, p + new Vector3(0, 1.4f, 0) - (a + b) * 0.7f, kind == 0 ? MineOre : kind == 5 ? MineTeal : MineLamp, kind == 1 || kind == 3 ? 0f : 1.3f, 7f, kind != 5);
                corners++;
            }

            // ---- in the floor: pools with something in them that shines
            var laid = new List<Vector3>();
            foreach (var c in plan.cells)
            {
                if (g.Hash(c.x, c.y, 480) > 0.07f || stairCells.Contains(c) || ArtSpecial(g, c)) continue;
                Vector3 p = g.Local(c);
                p.y = g.Elevation(c.x, c.y) + Lift;
                bool open = true;
                foreach (var d in ZoneGrid.Dirs) open &= plan.cells.Contains(c + d) && !stairCells.Contains(c + d);
                if (!open || !ArtBare(g, plan, laid, p, 3f)) continue;
                laid.Add(p);
                Model(holder, "Pit/Pool" + laid.Count % 3, p, g.Hash(c.x, c.y, 481) * 360f, 1f, wear);
                Lamp(holder, p + new Vector3(0, 0.8f, 0), MineTeal, 1.8f, 8f, false);
                StreetFx(fx, new StreetFxSpec
                {
                    name = "MineFireflies", mat = ArtFxGlow(), box = new Vector3(4f, 2.2f, 4f), rate = 1.4f, life0 = 3f, life1 = 6f, size = new Vector2(0.06f, 0.13f),
                    vel = new Vector3(0f, 0.12f, 0f), jitter = new Vector3(0.25f, 0.15f, 0.25f), noise = 0.6f, c0 = MineTeal, c1 = Color.white,
                }, p + new Vector3(0, 1.3f, 0));
            }

            // ---- in the air: grit sifting from the roof, a drip here and there
            int dust = 0, drips = 0;
            foreach (var c in plan.cells)
            {
                Vector3 p = g.Local(c);
                float roofY = MineRoofAt(g, plan, p.x, p.z);
                if (c.x % 4 == 1 && c.y % 4 == 1 && dust < 26)
                {
                    dust++;
                    StreetFx(fx, new StreetFxSpec
                    {
                        name = "MineGrit", mat = ArtFxDot(), box = new Vector3(cs * 2f, 0.3f, cs * 2f), rate = 4f, life0 = 6f, life1 = 9f, size = new Vector2(0.04f, 0.09f),
                        vel = new Vector3(0f, -1.1f, 0f), jitter = new Vector3(0.2f, 0.15f, 0.2f), noise = 0.25f, alpha = 0.7f,
                        c0 = new Color(0.75f, 0.62f, 0.48f), c1 = new Color(0.9f, 0.8f, 0.65f),
                    }, new Vector3(p.x, roofY - 1f, p.z));
                }
                if (c.x % 5 == 2 && c.y % 3 == 0 && drips < 12 && !stairCells.Contains(c))
                {
                    drips++;
                    StreetFx(fx, new StreetFxSpec
                    {
                        name = "MineDrips", mat = ArtFxDrip(), box = new Vector3(2f, 0.1f, 2f), rate = 0.7f, life0 = 1.5f, life1 = 1.7f, size = new Vector2(0.16f, 0.24f),
                        gravity = 1f, alpha = 0.9f, c0 = new Color(0.55f, 0.75f, 0.8f), c1 = new Color(0.55f, 0.75f, 0.8f),
                    }, new Vector3(p.x, roofY - 0.6f, p.z));
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (timber mine): " + sets + " timber sets, " + corners + " dressed corners, " + laid.Count + " pools.");
        }

        // ------------------------------------------------------------------ the roof, and the mountain over it

        /// <summary>
        /// How high the cavern's roof is over a spot (zone-local): 10.4 m at the walls, rising towards the middle of the caves
        /// to 19 or so, uneven; lower inside the rock, so it always meets it.
        /// </summary>
        private static float MineRoofAt(ZoneGrid g, DungeonArtPlan plan, float x, float z)
        {
            float cs = g.cell, u = x / cs + g.width * 0.5f - 0.5f, v = g.height * 0.5f - 0.5f - z / cs;
            int cx = Mathf.RoundToInt(u), cy = Mathf.RoundToInt(v);
            if (!plan.cells.Contains(new Vector2Int(cx, cy)))
            {
                float into = 99f;
                for (int dy = -1; dy <= 1; dy++)
                    for (int dx = -1; dx <= 1; dx++)
                        if (plan.cells.Contains(new Vector2Int(cx + dx, cy + dy)))
                        {
                            float ex = Mathf.Max(0f, Mathf.Abs(u - cx - dx) - 0.5f), ey = Mathf.Max(0f, Mathf.Abs(v - cy - dy) - 0.5f);
                            into = Mathf.Min(into, Mathf.Sqrt(ex * ex + ey * ey) * cs);
                        }
                return plan.floor + 10.4f - Mathf.Min(3f, into * 0.35f);
            }
            float d = 99f;
            for (int dy = -3; dy <= 3; dy++)
                for (int dx = -3; dx <= 3; dx++)
                {
                    if (plan.cells.Contains(new Vector2Int(cx + dx, cy + dy))) continue;
                    float ex = Mathf.Max(0f, Mathf.Abs(u - cx - dx) - 0.5f), ey = Mathf.Max(0f, Mathf.Abs(v - cy - dy) - 0.5f);
                    d = Mathf.Min(d, Mathf.Sqrt(ex * ex + ey * ey) * cs);
                }
            d = Mathf.Min(d, cs * 3f);
            return plan.floor + 10.4f + Mathf.Min(8.5f, d * 0.46f) + (ArtRise(g, x / 8f + 40f, z / 8f + 40f, 421) - 0.5f) * 3.6f * Mathf.Clamp01(d / 7f)
                   + (ArtRise(g, x / 3.1f + 90f, z / 3.1f + 90f, 422) - 0.5f) * 1.5f * Mathf.Clamp01(d / 4f);
        }

        /// <summary>The cavern's roof as one skin of rock, the mountain's as another over it, and what hangs from the first and stands on the second.</summary>
        private static void MineCavern(Transform holder, ZoneGrid g, DungeonArtPlan plan, Vector3 frame, object[] wear)
        {
            float cs = g.cell;
            var rock = (Material)wear[1];
            var over = new HashSet<Vector2Int>(plan.cells);
            over.UnionWith(plan.shell);
            System.Func<int, int, bool> has = (x, y) => over.Contains(new Vector2Int(x, y));
            // (corners of a lattice three to a cell, shifted a little so nothing runs in lines)
            System.Func<int, int, Vector3> low = (i, j) =>
            {
                float x = (i / 3f - g.width * 0.5f) * cs + (g.Hash(i, j, 423) - 0.5f) * 1.3f, z = (g.height * 0.5f - j / 3f) * cs + (g.Hash(i, j, 424) - 0.5f) * 1.3f;
                return new Vector3(x, MineRoofAt(g, plan, x, z), z);
            };
            // The mountain: 4 m or more of rock over the roof, down to the tops of the rocks next to it at its edge (not so far over the mouth), level where the headframe stands.
            System.Func<int, int, Vector3> high = (i, j) =>
            {
                float x = (i / 2f - g.width * 0.5f) * cs, z = (g.height * 0.5f - j / 2f) * cs;
                bool edge = false, mouth = false;
                for (int k = 0; k < 4; k++)
                {
                    int cx = Mathf.FloorToInt((i - (k & 1)) / 2f), cy = Mathf.FloorToInt((j - (k >> 1)) / 2f);
                    if (has(cx, cy)) continue;
                    edge = true;
                    mouth |= ArtOpen(g, new Vector2Int(cx, cy));
                }
                if (edge) return new Vector3(x, plan.floor + (mouth ? 11.6f : 6f), z);
                x += (g.Hash(i, j, 425) - 0.5f) * 2.4f;
                z += (g.Hash(i, j, 426) - 0.5f) * 2.4f;
                float y = Mathf.Max(plan.floor + 17.5f, MineRoofAt(g, plan, x, z) + 4f) + ArtRise(g, x / 11f + 20f, z / 11f + 20f, 427) * 5f;
                float to = new Vector2(x - frame.x, z - frame.z).magnitude;
                return new Vector3(x, Mathf.Lerp(plan.floor + 20.5f, y, Mathf.Clamp01((to - 13f) / 8f)), z);
            };
            const int block = 4;
            for (int by = 0; by < g.height; by += block)
                for (int bx = 0; bx < g.width; bx += block)
                {
                    var under = new List<Vector3>();
                    var top = new List<Vector3>();
                    for (int y = by; y < Mathf.Min(g.height, by + block); y++)
                        for (int x = bx; x < Mathf.Min(g.width, bx + block); x++)
                        {
                            if (!has(x, y)) continue;
                            for (int k = 0; k < 9; k++) MineQuad(under, low, x * 3 + k % 3, y * 3 + k / 3, false);
                            for (int k = 0; k < 4; k++) MineQuad(top, high, x * 2 + k % 2, y * 2 + k / 2, true);
                        }
                    MineSkin(holder, "MineCavern", under, rock);
                    MineSkin(holder, "MineMountain", top, rock);
                }
            // What hangs from it, its tips never under 9.8 m.
            int hung = 0;
            foreach (var c in plan.cells)
            {
                float pick = g.Hash(c.x, c.y, 430);
                if (pick < 0.5f) continue;
                Vector3 p = g.Local(c);
                p.x += (g.Hash(c.x, c.y, 431) - 0.5f) * (cs - 3f);
                p.z += (g.Hash(c.x, c.y, 432) - 0.5f) * (cs - 3f);
                p.y = MineRoofAt(g, plan, p.x, p.z);
                float size = Mathf.Min(1.5f, (p.y - plan.floor - 9.8f) / 3.4f);
                if (size < 0.45f) continue;
                int kind = pick > 0.9f ? 2 : pick > 0.78f ? 3 : pick > 0.64f ? 1 : 0;
                Model(holder, "Pit/Tite" + kind, p + new Vector3(0, 0.25f, 0), g.Hash(c.x, c.y, 433) * 360f, size, wear);
                if (kind == 2) Lamp(holder, p - new Vector3(0, 2.6f * size, 0), MineTeal, 2.4f, 13f, false);
                hung++;
            }
            // Over the middle of the caves, cartwheels full of lamps on long ropes.
            int wheels = 0;
            foreach (var c in plan.cells)
            {
                if (c.x % 3 != 1 || c.y % 3 != 1) continue;
                Vector3 p = g.Local(c);
                if (MineRoofAt(g, plan, p.x, p.z) < plan.floor + 14.5f) continue;
                bool crowded = false;
                foreach (var t in plan.things) { Vector3 d = t.at - p; d.y = 0f; crowded |= d.magnitude < t.radius + 1.8f; }
                foreach (var s in MineSpans(g, plan)) { Vector3 d = s.mid - p; d.y = 0f; crowded |= Mathf.Abs(Vector3.Dot(d, Vector3.Cross(s.along, Vector3.up))) < 2.5f && Mathf.Abs(Vector3.Dot(d, s.along)) < s.cells * cs * 0.5f; }
                if (crowded) continue;
                p.y = plan.floor + 10.9f + g.Hash(c.x, c.y, 439) * 1.4f;
                Model(holder, "Pit/Hang", p, g.Hash(c.x, c.y, 434) * 360f, 1f, wear);
                Lamp(holder, p - new Vector3(0, 1.4f, 0), MineLamp, 2.6f, 19f);
                wheels++;
            }
            // Buttes along the mountain's edge where the camp can see it.
            int buttes = 0;
            foreach (var s in plan.shell)
                foreach (var d in ZoneGrid.Dirs)
                {
                    var n = s + d;
                    if (!ArtOpen(g, n) || plan.cells.Contains(n)) continue;
                    if ((s.x + s.y) % 2 != 0) continue;
                    Vector3 dir = ZoneGrid.ToLocalDir(d), p = g.Local(s) - dir * (1.5f + 3f * g.Hash(s.x, s.y, 435));
                    p.y = plan.floor + 9f + 3f * g.Hash(s.x, s.y, 436);
                    Model(holder, "Pit/Butte" + buttes % 2, p, Quaternion.LookRotation(dir) * Quaternion.Euler(0, (g.Hash(s.x, s.y, 437) - 0.5f) * 40f, 0), Vector3.one * (0.85f + 0.4f * g.Hash(s.x, s.y, 438)), wear);
                    buttes++;
                }
            Debug.Log("[WizardsVRC World] " + plan.name + " (timber mine): a cavern roof over " + over.Count + " cells, " + hung + " things hanging from it, " + wheels + " wheels of lamps, " + buttes + " buttes on the mountain.");
        }

        private static void MineQuad(List<Vector3> to, System.Func<int, int, Vector3> at, int i, int j, bool up)
        {
            Vector3 a = at(i, j), b = at(i + 1, j), c = at(i + 1, j + 1), d = at(i, j + 1);       // (j runs towards -z: a, b, c, d go round clockwise seen from above)
            if ((i + j) % 2 == 0) { if (up) to.AddRange(new[] { a, b, c, a, c, d }); else to.AddRange(new[] { a, c, b, a, d, c }); }
            else if (up) to.AddRange(new[] { a, b, d, b, c, d });
            else to.AddRange(new[] { a, d, b, b, d, c });
        }

        private static void MineSkin(Transform holder, string name, List<Vector3> corners, Material mat)
        {
            if (corners.Count == 0) return;
            var order = new int[corners.Count];
            for (int i = 0; i < order.Length; i++) order[i] = i;
            var mesh = new Mesh { name = name };
            mesh.SetVertices(corners);
            mesh.SetTriangles(order, 0);
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            var go = Child(holder, name, Vector3.zero).gameObject;
            go.isStatic = true;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        // ------------------------------------------------------------------ the walls

        private static void MineWalls(Transform holder, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, object[] wear)
        {
            float cs = g.cell, wide = cs / 8f;
            foreach (var r in RectsAt(g, (x, y) => plan.shell.Contains(new Vector2Int(x, y)) && new Vector2Int(x, y) != plan.endWall, 6, 6))
                SolidBox(holder, "MineRock", RectCenter(g, r) + new Vector3(0, plan.floor + 8f, 0), new Vector3(r.width * cs, plan.floor + 16f, r.height * cs), Quaternion.identity);
            var posts = new HashSet<Vector2Int>();
            int walls = 0, piers = 0;
            foreach (var s in plan.shell)
            {
                if (s == plan.endWall) continue;
                for (int di = 0; di < 4; di++)
                {
                    Vector2Int d = ZoneGrid.Dirs[di], n = s + d;
                    if (!ArtOpen(g, n)) continue;
                    Vector3 dir = ZoneGrid.ToLocalDir(d), along = Vector3.Cross(Vector3.up, dir), face = g.Local(s) + dir * (cs * 0.5f);
                    Quaternion rot = Quaternion.LookRotation(dir);
                    face.y = g.Elevation(n.x, n.y) + Lift;
                    bool inside = plan.cells.Contains(n), free = inside && ArtFree(g, n, stairCells);
                    float tall = inside ? MineRoofAt(g, plan, face.x + dir.x * 0.6f, face.z + dir.z * 0.6f) + 1f - face.y : 12.4f;
                    int run = (d.x == 0 ? s.x + 7 * s.y : s.y + 7 * s.x) + 5 * di;
                    string bay = inside ? MineBays[((run % MineBays.Length) + MineBays.Length) % MineBays.Length] : (run & 3) == 1 ? "1" : (run & 7) == 2 ? "3" : "0";
                    Model(holder, "Pit/Face" + bay[0], face, rot, new Vector3(wide, tall / 10f, 1f), wear);
                    SolidBox(holder, "MineFace", face + dir * 0.45f + new Vector3(0, tall / 2f, 0), new Vector3(cs, tall, 0.9f), rot);
                    walls++;
                    MineBayLamps(holder, bay[0], face, dir, along, tall / 10f);
                    if (free && bay.Length > 2)
                    {
                        float hash = g.Hash(s.x, s.y, 440 + di);
                        Vector3 foot = face + dir * 1.75f + along * ((hash - 0.5f) * 2.6f);
                        if (bay.EndsWith("caps")) { Model(holder, "Pit/Caps" + (hash < 0.5f ? 0 : 1), foot - dir * 0.2f, rot, Vector3.one, wear); Lamp(holder, foot + dir * 0.6f + new Vector3(0, 1.6f, 0), MineTeal, 1.8f, 8.5f, false); }
                        else { Solid(Model(holder, "Pit/Mite" + (hash < 0.4f ? 2 : hash < 0.7f ? 0 : 1), foot - dir * 0.2f, rot, Vector3.one, wear), 0.7f); if (hash < 0.4f) Lamp(holder, foot + dir * 0.6f + new Vector3(0, 1.4f, 0), MineTeal, 1.7f, 8f, false); }
                    }
                    // A pier of rock where the wall turns a corner outwards, or ends.
                    foreach (int q in new[] { -1, 1 })
                    {
                        Vector2Int al = new Vector2Int(d.y, -d.x) * q, corner = s * 2 + d + al;
                        if (g.At((s + al).x, (s + al).y) == '#' || !posts.Add(corner)) continue;
                        Vector3 side = ZoneGrid.ToLocalDir(al), at = g.Local(s) + (dir + side) * (cs * 0.5f - 0.5f);
                        at.y = face.y;
                        Model(holder, "Pit/Buttress" + piers % 2, at, Quaternion.LookRotation(dir), new Vector3(1f, tall / 10f, 1f), wear);
                        SolidPost(holder, "MinePier", at, 1.7f, tall);
                        if (piers % 2 == 0) Lamp(holder, at + dir * 2.3f + side * 2.3f + new Vector3(0, 3.8f, 0), MineLamp, 2f, 11f);
                        else Lamp(holder, at + dir * 1.9f + side * 1.9f + new Vector3(0, 1.8f, 0), MineTeal, 1.3f, 7f, false);
                        piers++;
                    }
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (timber mine): " + walls + " lengths of wall, " + piers + " piers.");
        }

        /// <summary>The lamps in one length of the wall (see Models/Pit/Face): k is how far it's been stretched.</summary>
        private static void MineBayLamps(Transform holder, char face, Vector3 foot, Vector3 into, Vector3 along, float k)
        {
            System.Func<float, float, float, Vector3> at = (x, y, o) => foot + along * x + into * o + new Vector3(0, y * k, 0);
            switch (face)
            {
                case '1': Lamp(holder, at(0, 5.6f, 2.4f), MineLamp, 1.9f, 13f); break;
                case '2': Lamp(holder, at(0.1f, 2.8f, -1.1f), MineLamp, 1.6f, 6f); Lamp(holder, at(0, 2.2f, 2.4f), MineLamp, 1.7f, 9f); break;
                case '3': Lamp(holder, at(2.5f, 7f, 2.4f), MineLamp, 2.2f, 12f); Lamp(holder, at(-1.8f, 3f, 2.1f), MineOre, 1.1f, 6f, false); break;
                case '4': Lamp(holder, at(0.5f, 5.4f, 2.4f), MineLamp, 1.9f, 13f); break;
                case '5': Lamp(holder, at(0, 4.5f, 2f), MineTeal, 2.2f, 13f, false); break;
                case '6': Lamp(holder, at(0, 4f, 2.7f), MineOre, 1.4f, 8f, false); break;
                case '8': Lamp(holder, at(-1f, 4.4f, 2.5f), MineTeal, 1.8f, 9f, false); Lamp(holder, at(2.8f, 0.7f, 2.3f), MineLamp, 0.8f, 3.5f); break;
                case '9': Lamp(holder, at(0.5f, 3f, 1.6f), MineLamp, 0.6f, 4f); break;
                case '0': Lamp(holder, at(0, 4.2f, 2f), MineOre, 0.5f, 5f, false); break;
            }
        }

        // ------------------------------------------------------------------ timber across the galleries

        private struct MineSpan { public Vector3 mid, along; public int cells; }

        /// <summary>Where a timber set belongs: across every gallery one to five cells wide with rock both sides, at every other cell along it.</summary>
        private static List<MineSpan> MineSpans(ZoneGrid g, DungeonArtPlan plan)
        {
            var list = new List<MineSpan>();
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
                    Vector2Int last = c + across * (n - 1), after = last + across;
                    if (g.At(after.x, after.y) != '#' || g.Level(c) != g.Level(last)) continue;
                    if (ArtSpecial(g, c) || ArtSpecial(g, last)) continue;
                    Vector3 mid = (g.Local(c) + g.Local(last)) * 0.5f;
                    mid.y = g.Elevation(c.x, c.y) + Lift;
                    list.Add(new MineSpan { mid = mid, along = ZoneGrid.ToLocalDir(across), cells = n });
                }
            }
            return list;
        }

        private static int MineSets(Transform holder, ZoneGrid g, DungeonArtPlan plan, object[] wear)
        {
            var spans = MineSpans(g, plan);
            foreach (var s in spans)
            {
                int kind = s.cells == 1 ? 0 : s.cells <= 3 ? 1 : 2;
                float made = kind == 0 ? 8f : kind == 1 ? 24f : 40f, k = s.cells * g.cell / made;
                Quaternion rot = Quaternion.LookRotation(Vector3.Cross(s.along, Vector3.up));
                Model(holder, "Pit/Set" + kind, s.mid, rot, new Vector3(k, 1f, 1f), wear);
                float end = kind == 0 ? 2.45f : kind == 1 ? 10.2f : 18.2f;
                foreach (float x in kind == 2 ? new[] { -end, end, -12f, 12f } : new[] { -end, end }) SolidPost(holder, "MinePost", s.mid + s.along * (x * k), 0.5f, 10.5f);
                foreach (float x in kind == 0 ? new[] { 0f } : kind == 1 ? new[] { -7f, 0f, 7f } : new[] { -15.6f, -6f, 0f, 6f, 15.6f }) Lamp(holder, s.mid + s.along * (x * k) + new Vector3(0, 8.6f, 0), MineLamp, 1.9f, 17f);
            }
            return spans.Count;
        }

        // ------------------------------------------------------------------ the railway

        /// <summary>
        /// The railway: the way on foot from the mouth to the last boss (then straight on to the end wall), and a branch to
        /// every other ring painted in the mine (the ways MineThings kept clear). Each cell of it gets the piece its neighbours ask for.
        /// </summary>
        private static void MineRailway(Transform holder, ZoneGrid g, DungeonArtPlan plan, List<Vector2Int> rings, object[] wear)
        {
            float cs = g.cell;
            var joins = new Dictionary<Vector2Int, int>();          // which of the four ways each cell's rails run
            var order = new List<Vector2Int>();
            System.Action<Vector2Int, Vector2Int> join = (c, d) =>
            {
                int mask;
                if (!joins.TryGetValue(c, out mask)) order.Add(c);
                for (int i = 0; i < 4; i++) if (ZoneGrid.Dirs[i] == d) mask |= 1 << i;
                joins[c] = mask;
            };
            foreach (var way in plan.ways)
                for (int i = 0; i + 1 < way.Count; i++)
                {
                    if (g.Level(way[i]) != g.Level(way[i + 1])) continue;
                    join(way[i], way[i + 1] - way[i]);
                    join(way[i + 1], way[i] - way[i + 1]);
                }
            // (It comes in at the mouth, and runs on under the furnace's trough.)
            if (joins.ContainsKey(plan.start)) join(plan.start, -plan.ahead);
            for (var c = plan.start - plan.ahead; plan.cells.Contains(c); c -= plan.ahead) { join(c, plan.ahead); join(c, -plan.ahead); }
            if (plan.ways.Count > 0 && plan.ways[0].Count > 0 && plan.endWall.x >= 0 && !plan.cells.Contains(plan.ways[0][plan.ways[0].Count - 1] + plan.endDir)) join(plan.ways[0][plan.ways[0].Count - 1], plan.endDir);
            foreach (var kv in joins)
            {
                Vector3 p = g.Local(kv.Key);
                p.y = g.Elevation(kv.Key.x, kv.Key.y) + Lift;
                var to = new List<Vector3>();
                for (int i = 0; i < 4; i++) if ((kv.Value >> i & 1) == 1) to.Add(ZoneGrid.ToLocalDir(ZoneGrid.Dirs[i]));
                int piece;
                Vector3 fwd;
                if (to.Count == 1) { piece = 4; fwd = -to[0]; }
                else if (to.Count == 4) { piece = 3; fwd = to[0]; }
                else if (to.Count == 2 && Vector3.Dot(to[0], to[1]) < -0.5f) { piece = 0; fwd = to[0]; }
                else if (to.Count == 2)
                {
                    // (The bend runs from behind to the right.)
                    piece = 1;
                    fwd = -to[0];
                    if (Vector3.Dot(Vector3.Cross(Vector3.up, fwd), to[1]) < 0.5f) fwd = -to[1];
                }
                else
                {
                    piece = 2;
                    Vector3 off = to[0] + to[1] + to[2];            // (the two that run straight through cancel out: what's left is the branch)
                    fwd = Vector3.Cross(off, Vector3.up);
                }
                Model(holder, "Pit/Track" + piece, p, Quaternion.LookRotation(fwd), new Vector3(cs / 8f, 1f, cs / 8f), wear);
            }

            // The train: where the rails run straight and no duel could reach, the engine with a cart behind it, then a few carts by themselves, well apart.
            int stood = 0;
            Vector2Int last = new Vector2Int(-99, -99);
            foreach (var c in order)
            {
                int mask = joins[c];
                if (stood >= 5 || (mask != 5 && mask != 10) || Mathf.Abs(c.x - last.x) + Mathf.Abs(c.y - last.y) < 5 || c == plan.start || ArtSpecial(g, c)) continue;
                Vector3 p = g.Local(c);
                bool clear = true;
                foreach (var r in rings) { Vector3 q = g.Local(r) - p; q.y = 0f; if (q.magnitude < DuelCircleRadius + 3.6f) clear = false; }
                foreach (var d in ZoneGrid.Dirs) if (ArtSpecial(g, c + d)) clear = false;
                if (!clear) continue;
                p.y = g.Elevation(c.x, c.y) + Lift;
                Vector3 dir = Vector3.zero;
                for (int i = 0; i < 4 && dir == Vector3.zero; i++) if ((mask >> i & 1) == 1) dir = ZoneGrid.ToLocalDir(ZoneGrid.Dirs[i]);
                if (Vector3.Dot(dir, plan.inward) > 0f) dir = -dir;                              // (heading out, loaded)
                Quaternion rot = Quaternion.LookRotation(dir);
                if (stood == 0)
                {
                    Solid(Model(holder, "Pit/Loco", p + dir * 1.4f, rot, Vector3.one, wear), 0.9f);
                    Solid(Model(holder, "Pit/Cart0", p - dir * 2.1f, rot, Vector3.one, wear), 0.9f);
                    Lamp(holder, p + dir * 4.4f + new Vector3(0, 2f, 0), MineLamp, 3f, 13f, false);
                    Lamp(holder, p - dir * 2.1f + new Vector3(0, 2.8f, 0), MineOre, 1.4f, 7f, false);
                }
                else
                {
                    int kind = stood % 2 == 1 ? 2 : 0;
                    Solid(Model(holder, "Pit/Cart" + kind, p, rot, Vector3.one, wear), 0.9f);
                    Lamp(holder, p + dir * (kind == 2 ? 2f : 0f) + new Vector3(0, kind == 2 ? 1.6f : 2.8f, 0), kind == 2 ? MineLamp : MineOre, 1.8f, 9f, kind == 2);
                }
                last = c;
                stood++;
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (timber mine): " + joins.Count + " cells of railway on " + plan.ways.Count + " ways, " + stood + " carts and engines on it.");
        }

        // ------------------------------------------------------------------ what stands in the caves

        /// <summary>
        /// Decides what stands out on the mine's floor, before the duel rings are laid: the ways the rails will take are kept
        /// clear, the posts of the widest timber sets are reckoned with; then columns to hold the roof up, and one machine or wonder to every
        /// forty cells or so, no two alike until they've all been used.
        /// </summary>
        private static void MineThings(ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, HashSet<Vector2Int> stairCells)
        {
            if (plan.boss.x >= 0 && plan.ways.Count > 0)
                for (var on = plan.boss + plan.endDir; plan.cells.Contains(on); on += plan.endDir) plan.ways[0].Add(on);
            foreach (var e in z.encounters)
            {
                if (e == null || !ZoneGrid.IsRingDigit(e.Symbol)) continue;
                foreach (var c in g.Find(e.Symbol))
                    if (c != plan.boss && plan.cells.Contains(c)) plan.ways.Add(ArtWay(plan.steps, c));
            }
            foreach (var s in MineSpans(g, plan))
                if (s.cells >= 4)
                    foreach (float x in new[] { -12f, 12f })
                        plan.things.Add(new ArtThing { what = "post", at = s.mid + s.along * (x * s.cells * g.cell / 40f), radius = 0.6f });
            var wonders = new[] { ArtItem("Geode", 0, 3.4f), ArtItem("Stamps", 0, 3.4f), ArtItem("Winze", 0, 2.9f), ArtItem("Pump", 0, 4f), ArtItem("Nugget", 0, 3f), ArtItem("Cart1", 0, 2.4f) };
            int next = 0, seed = 170;
            foreach (var room in ArtRooms(g, plan.cells, stairCells, 4))
            {
                int area = room.width * room.height;
                for (int i = 0; i < Mathf.Max(1, area / 38); i++)
                {
                    if (ArtScatter(g, plan, stairCells, room, 4.5f, seed++, 1, wonders[next % wonders.Length]) == 0) break;
                    next++;
                }
                var columns = new List<ArtThing>();
                for (int i = 0; i < area / 20; i++) columns.Add(ArtItem("Column", i % 3, 2.3f));
                ArtScatter(g, plan, stairCells, room, 5f, seed++, columns.Count, columns.ToArray());
            }
        }

        private static void MineStanding(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, object[] wear)
        {
            int columns = 0, others = 0;
            foreach (var t in plan.things)
            {
                if (t.what == "post") continue;             // (part of a timber set)
                Quaternion rot = Quaternion.Euler(0, t.yaw, 0);
                System.Func<float, float, float, Vector3> at = (x, y, o) => t.at + rot * new Vector3(x, y, o);
                if (t.what == "Column")
                {
                    float tall = MineRoofAt(g, plan, t.at.x, t.at.z) - t.at.y + 1.2f;
                    Model(holder, "Pit/Column" + t.kind, t.at, rot, new Vector3(1f, tall / 12f, 1f), wear);
                    SolidPost(holder, "MineColumn", t.at, t.kind == 0 ? 1.5f : 1.7f, tall);
                    if (t.kind == 0) Lamp(holder, at(1.8f, 1.6f, 2.2f), MineTeal, 1.8f, 9f, false);
                    else Lamp(holder, t.kind == 1 ? at(2.3f, 4.1f * tall / 12f, 1.3f) : at(-1.9f, 5.6f * tall / 12f, 2.3f), MineLamp, 2f, 14f);
                    columns++;
                    continue;
                }
                others++;
                Model(holder, "Pit/" + t.what, t.at, rot, Vector3.one, wear);
                switch (t.what)
                {
                    case "Geode":
                        SolidPost(holder, "MineGeode", at(0, 0, -0.7f), 2.4f, 3.6f);
                        Lamp(holder, at(0, 2.2f, 2.6f), MineTeal, 4f, 18f, false);
                        StreetFx(fx, new StreetFxSpec
                        {
                            name = "MineGeodeMotes", mat = ArtFxGlow(), box = new Vector3(3f, 3f, 1.5f), rate = 3f, life0 = 2.5f, life1 = 5f, size = new Vector2(0.07f, 0.18f),
                            vel = new Vector3(0f, 0.2f, 0f), jitter = new Vector3(0.3f, 0.2f, 0.3f), noise = 0.4f, c0 = MineTeal, c1 = Color.white,
                        }, at(0, 2.2f, 1.8f));
                        break;
                    case "Stamps":
                        SolidBox(holder, "MineStamps", at(0, 3.5f, 0.2f), new Vector3(5f, 7f, 2.6f), rot);
                        Lamp(holder, at(-2f, 4.6f, 2.3f), MineLamp, 2.6f, 13f);
                        Lamp(holder, at(0, 1f, 2.6f), MineOre, 1.4f, 7f, false);
                        break;
                    case "Pump":
                        SolidBox(holder, "MinePump", at(-0.2f, 2.6f, 0.3f), new Vector3(3.4f, 5.2f, 3f), rot);
                        SolidPost(holder, "MinePump", at(-3.4f, 0, 0), 0.9f, 2.6f);
                        SolidPost(holder, "MinePump", at(3.1f, 0, 0), 1.35f, 0.5f);
                        Lamp(holder, at(-1.35f, 2.9f, 2.3f), MineLamp, 2.4f, 12f);
                        Lamp(holder, at(3.1f, 1.5f, 0.9f), MineTeal, 2f, 9f, false);
                        break;
                    case "Winze":
                        SolidPost(holder, "MineWinze", t.at, 1.75f, 0.8f);
                        Lamp(holder, at(0.3f, 1.1f, 0.4f), MineLamp, 3.2f, 14f);
                        break;
                    case "Nugget":
                        SolidPost(holder, "MineNugget", t.at, 1.8f, 3f);
                        Lamp(holder, at(-2.2f, 2.2f, 2.2f), MineLamp, 2.4f, 11f);
                        Lamp(holder, at(1.6f, 2.4f, 2f), MineOre, 1.8f, 9f, false);
                        break;
                    case "Cart1":
                        SolidBox(holder, "MineTipped", at(-0.3f, 0.8f, 0), new Vector3(1.8f, 1.6f, 2.6f), rot);
                        Lamp(holder, at(1.4f, 1.1f, 0.4f), MineOre, 1.8f, 9f, false);
                        break;
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (timber mine): " + columns + " columns and " + others + " machines and wonders stand in it.");
        }

        // ------------------------------------------------------------------ the mouth, and the end of the line

        /// <summary>The mouth: the great mole over the gate, the mine's name on the board under him, read from outside; and on the mountain over the first cell inside, the headframe and its smoking winding house.</summary>
        private static void MineMouth(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, Vector3 under, object[] wear)
        {
            float cs = g.cell;
            Vector3 inward = ZoneGrid.ToLocalDir(plan.ahead), side = Vector3.Cross(Vector3.up, inward);
            Quaternion rot = Quaternion.LookRotation(inward), outward = Quaternion.LookRotation(-inward);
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
                float k = (hi - lo) / 24f;
                Vector3 at = mid + inward * (cs * 0.5f) + side * ((lo + hi) * 0.5f);
                at.y = plan.floor;
                System.Func<float, float, float, Vector3> spot = (x, y, o) => at + side * (x * k) - inward * o + new Vector3(0, y, 0);
                Model(holder, "Pit/Portal", at, outward, new Vector3(k, 1f, 1f), wear);
                foreach (float s in new[] { -1f, 1f })
                {
                    SolidPost(holder, "MinePortalPost", spot(s * 8.9f, 0, 0.9f), 0.6f, 8f);
                    SolidBox(holder, "MinePortalPaw", spot(s * 11.4f, 5.5f, 1f), new Vector3(3.6f * k, 11f, 4.4f), rot);
                    Lamp(holder, spot(s * 3.8f, 14.2f, 4.6f), MineLamp, 3f, 15f, false);
                    Lamp(holder, spot(s * 7f, 7.2f, 2.4f), MineLamp, 3f, 14f);
                }
                Lamp(holder, spot(0, 17.5f, 5f), MineLamp, 2.4f, 13f, false);
                var text = WorldText(holder, "MineName", spot(0, 7.3f, 1.58f), rot, new Vector2(2700, 400), 0.004f, (plan.name ?? "").ToUpperInvariant(), 190);
                text.color = new Color(1f, 0.9f, 0.68f);
            }

            Vector3 foot = under;
            foot.y = plan.floor + 20f;
            Model(holder, "Pit/Headframe", foot, outward, Vector3.one, wear);
            Lamp(holder, foot - inward * 4.6f + new Vector3(0, 20.5f, 0), MineLamp, 3.6f, 24f);
            StreetFx(fx, new StreetFxSpec
            {
                name = "MineWindingSmoke", mat = ArtFxPuff(), box = new Vector3(0.4f, 0.2f, 0.4f), rate = 1.4f, life0 = 5f, life1 = 8f, size = new Vector2(1f, 1.8f),
                vel = new Vector3(0.5f, 1.3f, 0.2f), jitter = new Vector3(0.2f, 0.25f, 0.2f), grow = 2.8f, spin = 25f, alpha = 0.45f,
                c0 = new Color(0.3f, 0.26f, 0.24f), c1 = new Color(0.45f, 0.4f, 0.36f),
            }, foot + outward * new Vector3(8.6f, 8.6f, -11.6f));
        }

        /// <summary>The furnace: the end wall's cell hollowed out, and the salamander in it (Models/Pit/Smelter), its trough reaching 1.7 m into the cave.</summary>
        private static void MineSmelter(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, object[] wear)
        {
            float cs = g.cell;
            Vector3 w = g.Local(plan.endWall), into = -ZoneGrid.ToLocalDir(plan.endDir);
            w.y = plan.floor;
            Quaternion rot = Quaternion.LookRotation(into);
            System.Func<float, float, float, Vector3> at = (x, y, o) => w + rot * new Vector3(x, y, o);
            Model(holder, "Pit/Smelter", w, rot, new Vector3(cs / 8f, 1f, 1f), wear);
            SolidBox(holder, "MineSmelter", w + new Vector3(0, 6.5f, 0), new Vector3(cs, 13f, cs), rot);
            SolidBox(holder, "MineTrough", at(0, 0.35f, 5f), new Vector3(7.2f, 0.7f, 1.5f), rot);
            Lamp(holder, at(0, 2.8f, 6.4f), MineOre, 5f, 24f);
            foreach (float s in new[] { -1f, 1f }) { Lamp(holder, at(s * 2f, 5.1f, 4.4f), MineLamp, 2f, 9f, false); Lamp(holder, at(s * 2.6f, 1.6f, 5.4f), MineOre, 2f, 9f); }
            StreetFx(fx, new StreetFxSpec
            {
                name = "MineSmelterSparks", mat = ArtFxSpark(), box = new Vector3(2.4f, 0.2f, 1f), rate = 9f, life0 = 0.6f, life1 = 1.4f, size = new Vector2(0.07f, 0.14f),
                vel = new Vector3(0f, 1.6f, 0f), jitter = new Vector3(0.8f, 0.8f, 0.8f), gravity = 0.5f, c0 = new Color(1f, 0.6f, 0.2f), c1 = new Color(1f, 0.95f, 0.7f),
            }, at(0, 0.9f, 5f));
            StreetFx(fx, new StreetFxSpec
            {
                name = "MineSmelterSmoke", mat = ArtFxPuff(), box = new Vector3(3f, 0.4f, 1f), rate = 1.2f, life0 = 4f, life1 = 7f, size = new Vector2(1.2f, 2.2f),
                vel = into * 0.3f + new Vector3(0f, 0.9f, 0f), jitter = new Vector3(0.2f, 0.2f, 0.2f), grow = 2.4f, spin = 20f, alpha = 0.3f,
                c0 = new Color(0.4f, 0.28f, 0.2f), c1 = new Color(0.55f, 0.4f, 0.3f),
            }, at(0, 6.2f, 4.2f));
        }
    }
}
