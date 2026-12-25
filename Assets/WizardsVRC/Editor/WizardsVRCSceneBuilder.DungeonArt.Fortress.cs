using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Iron Fortress look (Calloway's Drill Fortress): a military railhead bolted onto the rock, under the open sky:
    /// armour plate, brass, red cloth, floodlights and steam. Its pieces are modelled (Models/Fort, from
    /// Tools/blender/props_fort.py and on); it is laid out from its outline:
    ///   - Bastions: every building touching the fortress is armour plate instead of a house, 10 to 12 m, a yellow and black
    ///     foot under it and a comb of blades on top; a gun, a blast door, boilers, the brig, posters or the Dominion's
    ///     colours in each bay; a pier with rams' skulls or a round drum with a dome wherever it turns a corner.
    ///   - The war train: the longest straight wall with the yard all along it isn't a wall at all but a raised track bed,
    ///     and on it the Ironhand, a locomotive with a boar's head, its snout to the drill, and as many cars as there's room for.
    ///   - The drill, which everybody calls the Heron: behind the last boss the wall is bare rock, split open round the
    ///     heartstone, and over it stands an iron bird 44 m high with its beak, a turning bit, down in the stone. It is the
    ///     landmark you see from the way in.
    ///   - Watchtowers on the bastions nearest the fortress's four corners; a signal gantry with the fortress's name
    ///     across the way in, and from under it a road of tread plate straight to the last boss, over a turntable.
    ///   - Out in the yard: masts of floodlights, a beetle of a tank, a crane, the boiler that feeds the guns, bell tents,
    ///     and the last golden spike of the Iron Line on its cradle under a hammer.
    ///   - In the air: stack smoke, steam, and sparks where the bit meets the stone.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static readonly Color FortAmber = new Color(1f, 0.8f, 0.54f), FortRed = new Color(1f, 0.32f, 0.22f), FortWhite = new Color(0.84f, 0.91f, 1f);

        private static object[] FortWear(ZoneDefinition z, bool canvas = false)
        {
            return new object[]
            {
                "Plate", PsxTexMat("FortArtPlate", new Color(0.62f, 0.63f, 0.7f), TileTexture(TerrainTexDir + "/DeckPlate.png"), 2.5f),
                "Rock", PsxTexMat("FortArtRock", new Color(0.74f, 0.52f, 0.44f), TileTexture(TerrainTexDir + "/RedRock.png"), 4f),
                "Glow", new Tint(new Color(1f, 0.78f, 0.42f), 0.5f), "Lamp", new Tint(new Color(1f, 0.3f, 0.2f), 0.5f), "Flood", new Tint(FortWhite, 0.6f), "Heart", new Tint(z.accentColor, 0.45f),
                "Cloth", new Tint(canvas ? new Color(0.72f, 0.64f, 0.48f) : new Color(0.72f, 0.12f, 0.12f)),
            };
        }

        /// <summary>The bays of the fortress's walls, in the order they come along: which stretch of wall, and whether stores stand against it.</summary>
        private static readonly string[] FortBays = { "0 stores", "1", "4", "7", "0 stores", "2", "5", "6", "4 stores", "3", "8", "0 stores", "9", "1", "4", "0 stores" };

        private static void FortressArt(Transform holder, Transform fx, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<ArtFace> faces,
            HashSet<Vector2Int> stairCells)
        {
            object[] wear = FortWear(z);
            // ---- which walls are the drill's, which the train's, which plain bastions
            var drill = new List<Vector2Int>();
            if (plan.endWall.x >= 0 && plan.shell.Contains(plan.endWall))
            {
                Vector2Int lat = new Vector2Int(-plan.endDir.y, plan.endDir.x);
                foreach (var c in new[] { plan.endWall - lat, plan.endWall, plan.endWall + lat })
                    if (plan.shell.Contains(c)) drill.Add(c);
            }
            Vector2Int yard;
            var train = FortressSiding(g, plan, drill, out yard);
            var taken = new HashSet<Vector2Int>(drill);
            foreach (var c in train) taken.Add(c);

            var height = FortressBastions(holder, g, plan, stairCells, taken, wear);
            if (train.Count > 0) FortressTrain(holder, fx, g, plan, train, yard, wear);
            if (drill.Count > 0) FortressDrill(holder, fx, g, z, plan, drill, wear);
            int towers = FortressTowers(holder, g, plan, height, wear);
            FortressGantry(holder, g, z, plan, height, wear);
            FortressStanding(holder, fx, g, plan, wear, FortWear(z, true));
            FortressFloor(holder, g, plan, stairCells, wear);
            Debug.Log("[WizardsVRC World] " + plan.name + " (iron fortress): " + height.Count + " cells of bastion, a war train on " + train.Count + " cells, the Heron on " + drill.Count + ", " + towers + " watchtowers.");
        }

        // ------------------------------------------------------------------ the bastions

        /// <summary>The buildings round the fortress as bastions (all but the drill's and the train's cells). Returns each cell's height.</summary>
        private static Dictionary<Vector2Int, float> FortressBastions(Transform holder, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, HashSet<Vector2Int> taken, object[] wear)
        {
            float cs = g.cell, wide = cs / 8f;
            var height = new Dictionary<Vector2Int, float>();
            foreach (var r in RectsAt(g, (x, y) => plan.shell.Contains(new Vector2Int(x, y)) && !taken.Contains(new Vector2Int(x, y)), 3, 3))
            {
                Vector3 c = RectCenter(g, r);
                bool edge = r.xMin == 0 || r.yMin == 0 || r.xMax == g.width || r.yMax == g.height;
                float floor = 0f;
                for (int y = r.yMin - 1; y <= r.yMax; y++)
                    for (int x = r.xMin - 1; x <= r.xMax; x++)
                        if (g.Walkable(x, y)) floor = Mathf.Max(floor, g.Elevation(x, y) + Lift);
                float h = floor + (edge || g.Hash(r.xMin, r.yMin, 510) > 0.7f ? 12f : 10f);
                SolidBox(holder, "FortBastion", c + new Vector3(0, h / 2f, 0), new Vector3(r.width * cs, h, r.height * cs), Quaternion.identity);
                for (int y = r.yMin; y < r.yMax; y++)
                    for (int x = r.xMin; x < r.xMax; x++)
                    {
                        height[new Vector2Int(x, y)] = h;
                        Vector3 p = g.Local(x, y);
                        p.y = h;
                        float pick = g.Hash(x, y, 511);
                        Model(holder, "Fort/Deck" + (pick < 0.7f ? 0 : 1), p, Quaternion.Euler(0, 90f * (int)(g.Hash(x, y, 512) * 3.99f), 0), new Vector3(wide, 1f, wide), wear);
                    }
            }
            var posts = new HashSet<Vector2Int>();
            int walls = 0, piers = 0, stores = 0;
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
                        Model(holder, "Fort/Blank", face, rot, new Vector3(wide, h - low, 1f), wear);
                        continue;
                    }
                    walls++;
                    float foot = g.Elevation(n.x, n.y) + Lift, k = (h - foot) / 10f;
                    face.y = foot;
                    bool inside = plan.cells.Contains(n), free = inside && ArtFree(g, n, stairCells);
                    int run = (d.x == 0 ? s.x + 5 * s.y : s.y + 5 * s.x) + 3 * di;
                    string bay = inside ? FortBays[((run % FortBays.Length) + FortBays.Length) % FortBays.Length] : run % 3 == 0 ? "4" : "0";
                    Model(holder, "Fort/Plate" + bay[0], face, rot, new Vector3(wide, k, 1f), wear);
                    float pick = g.Hash(s.x, s.y, 514 + di);
                    int comb = pick < 0.5f ? 0 : pick < 0.76f ? 1 : pick < 0.9f ? 2 : 3;
                    Model(holder, "Fort/Comb" + comb, face + new Vector3(0, h - foot, 0), rot, new Vector3(wide, 1f, 1f), wear);
                    if (comb == 2) Lamp(holder, face + dir * 2.4f + new Vector3(0, h - foot + 1.6f, 0), FortWhite, 2.6f, 18f, false);
                    if (comb == 3) Lamp(holder, face + dir * 0.6f + new Vector3(0, h - foot + 3.4f, 0), FortRed, 1.4f, 8f, false);
                    SolidBox(holder, "FortFoot", face + dir * 0.35f + new Vector3(0, 2.5f, 0), new Vector3(cs, 5f, 0.7f), rot);
                    FortressBayLamps(holder, bay[0], face, dir, along, k);
                    if (free && bay.EndsWith("stores"))
                    {
                        int kind = (int)(g.Hash(s.x, s.y, 518 + di) * 5.99f);
                        Vector3 at = face + dir * 1.35f + along * ((g.Hash(s.x, s.y, 522 + di) - 0.5f) * 2f);
                        Solid(Model(holder, "Fort/Stores" + kind, at, rot, Vector3.one, wear), 0.9f);
                        if (kind == 0 || kind == 2 || kind == 5) Lamp(holder, at + dir * 0.9f + new Vector3(0, 2.2f, 0), FortAmber, 1.8f, 9f);
                        stores++;
                    }
                    foreach (int q in new[] { -1, 1 })
                    {
                        Vector2Int al = new Vector2Int(d.y, -d.x) * q, a = s + al, b = n + al, corner = s * 2 + d + al;
                        float other;
                        bool on = height.TryGetValue(a, out other);
                        if (on && (!ArtOpen(g, b) || Mathf.Abs(other - h) < 0.1f)) continue;
                        if (taken.Contains(a) || !posts.Add(corner)) continue;
                        if (!on) other = 0f;
                        Vector3 side = ZoneGrid.ToLocalDir(al), at = g.Local(s) + (dir + side) * (cs * 0.5f) - (on ? dir * 0.4f : (dir + side) * 0.5f);
                        at.y = foot;
                        float ph = (Mathf.Max(h, other) - foot + 0.4f) / 10f;
                        int kind = on ? 0 : piers % 2;
                        Model(holder, "Fort/Angle" + kind, at, rot, new Vector3(1f, ph, 1f), wear);
                        SolidPost(holder, "FortAngle", at, 1.6f, ph * 10f);
                        if (kind == 0) Lamp(holder, at + (dir + side) * 0.6f + new Vector3(0, ph * 11.1f, 0), FortRed, 1.8f, 10f, false);
                        else Lamp(holder, at + (dir + side) * 1.9f + new Vector3(0, ph * 8.3f, 0), FortAmber, 2f, 11f, false);
                        piers++;
                    }
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (iron fortress): " + walls + " lengths of wall, " + piers + " piers, " + stores + " stores against them.");
            return height;
        }

        private static void FortressBayLamps(Transform holder, char plate, Vector3 foot, Vector3 into, Vector3 along, float k)
        {
            System.Func<float, float, float, Vector3> at = (x, y, o) => foot + along * x + into * o + new Vector3(0, y * k, 0);
            switch (plate)
            {
                case '0': Lamp(holder, at(2f, 5.3f, 1.5f), FortAmber, 1.4f, 8f, false); break;
                case '1': Lamp(holder, at(0, 5.6f, 2.4f), FortRed, 0.7f, 6f, false); break;
                case '2': Lamp(holder, at(-0.4f, 6f, 1.6f), FortRed, 1.5f, 8f, false); Lamp(holder, at(0, 2.5f, 1.4f), FortAmber, 1.3f, 7f); break;
                case '3': Lamp(holder, at(1.4f, 4.4f, 2.6f), FortAmber, 0.9f, 7f, false); break;
                case '4': foreach (float x in new[] { -2.5f, 2.5f }) Lamp(holder, at(x, 5.5f, 1.5f), FortAmber, 1.5f, 8f, false); break;
                case '5': Lamp(holder, at(2f, 5.2f, 3.4f), FortWhite, 2.6f, 14f, false); break;
                case '6': Lamp(holder, at(0.4f, 2.8f, -0.6f), FortAmber, 1.5f, 6f); Lamp(holder, at(0, 4.9f, 1.4f), FortRed, 1.2f, 7f, false); break;
                case '7': Lamp(holder, at(0, 2.8f, 2.6f), new Color(1f, 0.62f, 0.34f), 2.8f, 13f); break;
                case '8': foreach (float x in new[] { -2.5f, 2.5f }) Lamp(holder, at(x, 6.3f, 1.6f), FortAmber, 1.6f, 9f, false); break;
                case '9': Lamp(holder, at(2.7f, 3.3f, 1.5f), FortRed, 0.8f, 5f, false); break;
            }
        }

        // ------------------------------------------------------------------ the war train

        /// <summary>
        /// The longest straight stretch of wall with the yard all along it (five cells or more), as cells from the train's
        /// nose to its tail (its nose is always at the left end, seen from the yard); of two as long, the one whose nose end is nearer the last boss.
        /// </summary>
        private static List<Vector2Int> FortressSiding(ZoneGrid g, DungeonArtPlan plan, List<Vector2Int> drill, out Vector2Int yard)
        {
            var best = new List<Vector2Int>();
            yard = Vector2Int.zero;
            float bestScore = 0f;
            System.Func<Vector2Int, Vector2Int, bool> fits = (c, to) => plan.shell.Contains(c) && !drill.Contains(c) && plan.cells.Contains(c + to);
            foreach (var to in ZoneGrid.Dirs)
            {
                // (Its models run along +z with the yard on +x: down the train is where the yard, turned a quarter, points.)
                Vector3 down = Vector3.Cross(ZoneGrid.ToLocalDir(to), Vector3.up);
                Vector2Int along = Vector2Int.zero;
                foreach (var d in ZoneGrid.Dirs) if (Vector3.Dot(ZoneGrid.ToLocalDir(d), down) > 0.5f) along = d;
                foreach (var c in plan.shell)
                {
                    if (!fits(c, to) || fits(c - along, to)) continue;      // (c starts a stretch)
                    var run = new List<Vector2Int>();
                    for (Vector2Int n = c; fits(n, to) && g.Level(n) == g.Level(c); n += along) run.Add(n);
                    float score = run.Count - (plan.boss.x >= 0 ? (g.Local(c) - g.Local(plan.boss)).magnitude * 0.001f : 0f);
                    if (run.Count < 5 || score <= bestScore) continue;
                    bestScore = score;
                    best = run;
                    yard = to;
                }
            }
            return best;
        }

        /// <summary>The war train where a wall would be: its bed a metre high (too high to step up on), plate behind it, the Ironhand, a tender with a crane, then armoured cars and howitzers for as long as the siding is.</summary>
        private static void FortressTrain(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, List<Vector2Int> run, Vector2Int yardG, object[] wear)
        {
            float cs = g.cell, wide = cs / 8f, L = run.Count * cs;
            Vector3 yard = ZoneGrid.ToLocalDir(yardG), down = Vector3.Cross(yard, Vector3.up);
            Quaternion rot = Quaternion.LookRotation(down);
            Vector3 head = g.Local(run[0]) - down * (cs * 0.5f);
            head.y = g.Elevation((run[0] + yardG).x, (run[0] + yardG).y) + Lift;
            for (int i = 0; i < run.Count; i++)
            {
                Vector3 p = head + down * (cs * (i + 0.5f));
                bool lamp = i % 4 == 2;
                Model(holder, "Fort/Bed" + (lamp ? 1 : 0), p, rot, new Vector3(wide, 1f, wide), wear);
                if (lamp) Lamp(holder, p + rot * new Vector3(4.4f, 4.3f, 2.2f), FortRed, 2.2f, 12f, false);
            }
            Vector3 mid = head + down * (L * 0.5f);
            SolidBox(holder, "FortTrackBed", mid + new Vector3(0, 0.5f, 0), new Vector3(cs, 1f, L), rot);
            SolidBox(holder, "FortBackstop", mid - yard * (cs * 0.5f - 0.55f) + new Vector3(0, 5f, 0), new Vector3(1.1f, 10f, L), rot);

            Vector3 rail = head + yard * (0.8f * wide) + new Vector3(0, 1.24f, 0);
            Vector3 eng = rail + down * 7.9f;
            Model(holder, "Fort/Engine", eng, rot, Vector3.one, wear);
            SolidBox(holder, "FortEngine", eng + new Vector3(0, 2.4f, 0), new Vector3(3.2f, 4.8f, 13f), rot);
            Lamp(holder, eng + rot * new Vector3(1.8f, 3.2f, -7.2f), FortAmber, 3.4f, 17f, false);
            Lamp(holder, eng + rot * new Vector3(1.9f, 3f, 4.6f), FortAmber, 1.6f, 8f);
            StreetFx(fx, new StreetFxSpec
            {
                name = "FortEngineSmoke", mat = ArtFxPuff(), box = new Vector3(0.5f, 0.2f, 0.5f), rate = 1.6f, life0 = 5f, life1 = 8f, size = new Vector2(1.2f, 2f),
                vel = new Vector3(0.6f, 1.4f, 0.25f), jitter = new Vector3(0.2f, 0.25f, 0.2f), grow = 3f, spin = 25f, alpha = 0.5f,
                c0 = new Color(0.16f, 0.15f, 0.16f), c1 = new Color(0.32f, 0.3f, 0.3f),
            }, eng + rot * new Vector3(0, 6.8f, -2.5f));
            StreetFx(fx, new StreetFxSpec
            {
                name = "FortEngineSnort", mat = ArtFxPuff(), box = Vector3.one * 0.3f, rate = 2.5f, life0 = 1.4f, life1 = 2.4f, size = new Vector2(0.4f, 0.7f),
                vel = -down * 1.6f + yard * 0.6f + new Vector3(0f, 0.3f, 0f), jitter = new Vector3(0.15f, 0.15f, 0.15f), grow = 3.2f, spin = 40f, alpha = 0.45f,
                c0 = new Color(0.9f, 0.92f, 0.95f), c1 = Color.white,
            }, eng + rot * new Vector3(0, 2.2f, -7f));

            int cars = 0;
            for (float u = 15.6f; u + 10.2f <= L; u += 11.1f)
            {
                Vector3 car = rail + down * (u + 5f);
                int kind = cars == 0 ? 2 : cars % 3 == 2 ? 1 : 0;
                Model(holder, "Fort/Car" + kind, car, rot, Vector3.one, wear);
                SolidBox(holder, "FortCar", car + new Vector3(0, 2f, 0), new Vector3(3.2f, 4f, 10f), rot);
                if (kind == 0) foreach (float o in new[] { -3f, 3f }) Lamp(holder, car + rot * new Vector3(2.6f, 3f, o), FortAmber, 1.3f, 8f, false);
                cars++;
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (iron fortress): the war train is " + L + " m long: the engine and " + cars + " cars.");
        }

        // ------------------------------------------------------------------ the Heron

        /// <summary>The drill on the end wall's cells: the rock split open round the heartstone, and the Heron standing over it, its beak in the stone.</summary>
        private static void FortressDrill(Transform holder, Transform fx, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<Vector2Int> cells, object[] wear)
        {
            float cs = g.cell, W = cells.Count * cs, k = W / 24f, deep = cs / 8f;
            Vector3 c = Vector3.zero;
            foreach (var d in cells) c += g.Local(d);
            c /= cells.Count;
            c.y = plan.floor;
            Vector3 into = -ZoneGrid.ToLocalDir(plan.endDir);
            Quaternion rot = Quaternion.LookRotation(into);
            System.Func<float, float, float, Vector3> at = (x, y, o) => c + rot * new Vector3(x * k, y, o * deep);
            Model(holder, "Fort/Heartrock", c, rot, new Vector3(k, 1f, deep), wear);
            SolidBox(holder, "FortHeartrock", c + new Vector3(0, 4f, 0) + into * 0.2f, new Vector3(W, 8f, cs + 0.4f), rot);
            Lamp(holder, at(0, 2.8f, 5.6f), z.accentColor, 4.6f, 24f, false);
            foreach (float s in new[] { -1f, 1f }) Lamp(holder, at(s * 7f, 3.4f, 5.6f), z.accentColor, 1.8f, 11f, false);

            const float top = 7.8f;
            Model(holder, "Fort/Heron", at(0, top, 0), rot, new Vector3(k, 1f, deep), wear);
            foreach (float s in new[] { -1f, 1f }) Lamp(holder, at(s * 3.6f, top + 40.7f, 2.4f), FortAmber, 3f, 16f, false);
            Lamp(holder, at(0, top + 20.9f, -0.4f), FortAmber, 2f, 9f, false);
            Lamp(holder, at(0, top + 1.6f, 4f), FortAmber, 2.6f, 14f);
            Lamp(holder, at(0, top + 12f, 4.4f), FortWhite, 2.4f, 22f, false);
            StreetFx(fx, new StreetFxSpec
            {
                name = "FortHeartMotes", mat = ArtFxGlow(), box = new Vector3(5f, 3f, 1.2f), rate = 4f, life0 = 3f, life1 = 6f, size = new Vector2(0.06f, 0.16f),
                vel = new Vector3(0f, 0.25f, 0f), jitter = new Vector3(0.15f, 0.12f, 0.15f), noise = 0.35f, c0 = z.accentColor, c1 = Color.white,
            }, at(0, 2.6f, 4.8f)).transform.localRotation = rot;
            StreetFx(fx, new StreetFxSpec
            {
                name = "FortDrillSparks", mat = ArtFxSpark(), box = new Vector3(2.2f, 0.2f, 2.2f), rate = 9f, life0 = 0.4f, life1 = 0.9f, size = new Vector2(0.08f, 0.16f),
                vel = new Vector3(0f, 1.6f, 0f), jitter = new Vector3(1.6f, 1f, 1.6f), gravity = 0.8f, c0 = z.accentColor, c1 = Color.white,
            }, at(0, top + 0.4f, 1.6f));
            foreach (float s in new[] { -1f, 1f })
                StreetFx(fx, new StreetFxSpec
                {
                    name = "FortHeronSmoke", mat = ArtFxPuff(), box = new Vector3(0.6f, 0.2f, 0.6f), rate = 1.4f, life0 = 6f, life1 = 9f, size = new Vector2(1.6f, 2.6f),
                    vel = new Vector3(0.7f, 1.5f, 0.3f), jitter = new Vector3(0.2f, 0.25f, 0.2f), grow = 3f, spin = 22f, alpha = 0.5f,
                    c0 = new Color(0.15f, 0.14f, 0.15f), c1 = new Color(0.3f, 0.28f, 0.28f),
                }, at(s * 1.6f, top + 45f, -4.6f));
            StreetFx(fx, new StreetFxSpec
            {
                name = "FortHeronSteam", mat = ArtFxPuff(), box = Vector3.one * 0.3f, rate = 2.5f, life0 = 1.6f, life1 = 2.6f, size = new Vector2(0.6f, 1f),
                vel = into * 1.4f + new Vector3(0f, 0.6f, 0f), jitter = new Vector3(0.2f, 0.2f, 0.2f), grow = 3.2f, spin = 40f, alpha = 0.45f,
                c0 = new Color(0.9f, 0.92f, 0.95f), c1 = Color.white,
            }, at(0, top + 9.4f, 3.6f));
        }

        // ------------------------------------------------------------------ the watchtowers, and the way in

        /// <summary>Watchtowers on the bastions nearest the four corners of the fortress's bounds, their searchlights on its middle.</summary>
        private static int FortressTowers(Transform holder, ZoneGrid g, DungeonArtPlan plan, Dictionary<Vector2Int, float> height, object[] wear)
        {
            if (height.Count == 0) return 0;
            int x0 = int.MaxValue, y0 = int.MaxValue, x1 = int.MinValue, y1 = int.MinValue;
            foreach (var c in plan.cells) { x0 = Mathf.Min(x0, c.x); y0 = Mathf.Min(y0, c.y); x1 = Mathf.Max(x1, c.x); y1 = Mathf.Max(y1, c.y); }
            Vector3 middle = (g.Local(x0, y0) + g.Local(x1, y1)) * 0.5f;
            var used = new List<Vector2Int>();
            foreach (var corner in new[] { new Vector2Int(x0 - 1, y0 - 1), new Vector2Int(x1 + 1, y0 - 1), new Vector2Int(x1 + 1, y1 + 1), new Vector2Int(x0 - 1, y1 + 1) })
            {
                Vector2Int best = new Vector2Int(-1, -1);
                int bestD = int.MaxValue;
                foreach (var kv in height)
                {
                    int d = Mathf.Abs(kv.Key.x - corner.x) + Mathf.Abs(kv.Key.y - corner.y);
                    if (d < bestD || (d == bestD && (kv.Key.y < best.y || (kv.Key.y == best.y && kv.Key.x < best.x)))) { bestD = d; best = kv.Key; }
                }
                if (best.x < 0 || used.Contains(best)) continue;
                used.Add(best);
                Vector3 p = g.Local(best), to = middle - p;
                p.y = height[best];
                to.y = 0f;
                Quaternion rot = Quaternion.LookRotation(to);
                Model(holder, "Fort/Tower", p, rot, Vector3.one, wear);
                Lamp(holder, p + rot * new Vector3(0, 9.4f, 4.4f), FortWhite, 3.6f, 26f, false);
                Lamp(holder, p + rot * new Vector3(0, 11f, 2.8f), FortAmber, 1.6f, 9f, false);
                Lamp(holder, p + rot * new Vector3(-0.9f, 17.6f, -0.9f), FortRed, 1.6f, 9f, false);
            }
            return used.Count;
        }

        /// <summary>A signal gantry across the way in, if that's no more than six cells wide between bastions: its feet on two piers, the fortress's name on it for those who come in, a signal over each lane (none lower than 9.7 m).</summary>
        private static void FortressGantry(Transform holder, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, Dictionary<Vector2Int, float> height, object[] wear)
        {
            float cs = g.cell;
            Vector2Int lat = new Vector2Int(-plan.ahead.y, plan.ahead.x), a = plan.start, b = plan.start;
            while (plan.cells.Contains(a - lat)) a -= lat;
            while (plan.cells.Contains(b + lat)) b += lat;
            int n = Mathf.Abs(b.x - a.x) + Mathf.Abs(b.y - a.y) + 1;
            if (n > 6 || !height.ContainsKey(a - lat) || !height.ContainsKey(b + lat)) return;
            Vector3 inward = ZoneGrid.ToLocalDir(plan.ahead), ax = ZoneGrid.ToLocalDir(lat);
            Vector3 pa = g.Local(a) - ax * (cs * 0.5f), pb = g.Local(b) + ax * (cs * 0.5f), mid = (pa + pb) * 0.5f;
            pa.y = pb.y = mid.y = plan.floor;
            const float under = 11.4f;
            float k = n * cs / 40f;
            Quaternion outward = Quaternion.LookRotation(-inward);
            Model(holder, "Fort/Gantry", mid + new Vector3(0, under, 0), outward, new Vector3(k, 1f, 1f), wear);
            foreach (var p in new[] { pa, pb })
            {
                Model(holder, "Fort/Angle0", p, outward, new Vector3(1f, under / 10.4f, 1f), wear);
                SolidPost(holder, "FortGantryPier", p, 1.7f, under);
            }
            foreach (float x in new[] { -16f, 0f, 16f }) Lamp(holder, mid + ax * (x * k) - inward * 2.6f + new Vector3(0, under + 2.4f, 0), FortWhite, 3f, 19f, false);
            foreach (float x in new[] { -16f, 0f, 16f }) Lamp(holder, mid + ax * (x * k) - inward * 1f + new Vector3(0, under - 0.6f, 0), FortRed, 1.4f, 9f, false);
            foreach (float x in new[] { -8f, 8f }) Lamp(holder, mid + ax * (x * k) - inward * 1f + new Vector3(0, under - 1.2f, 0), z.accentColor, 1.4f, 9f, false);
            var text = WorldText(holder, "FortName", mid - inward * 1f + new Vector3(0, under + 1.3f, 0), Quaternion.LookRotation(inward), new Vector2(4300 * k, 380), 0.004f, (plan.name ?? "").ToUpperInvariant(), 190);
            text.color = new Color(1f, 0.84f, 0.3f);
        }

        // ------------------------------------------------------------------ out in the yard

        /// <summary>
        /// Decides what stands out in the yard, before the duel rings are laid: the last spike close by the last boss, masts of
        /// floodlights in rows, then the machines and the garrison's tents wherever there's most room for them.
        /// </summary>
        private static void FortressThings(ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells)
        {
            var rooms = ArtRooms(g, plan.cells, stairCells, 4);
            if (plan.boss.x >= 0)
                foreach (var room in rooms)
                    if (room.Contains(plan.boss))
                    {
                        var near = new RectInt(Mathf.Max(room.xMin, plan.boss.x - 4), Mathf.Max(room.yMin, plan.boss.y - 4), 0, 0);
                        near.width = Mathf.Min(room.xMax, plan.boss.x + 5) - near.xMin;
                        near.height = Mathf.Min(room.yMax, plan.boss.y + 5) - near.yMin;
                        ArtScatter(g, plan, stairCells, near, 3f, 530, 1, ArtItem("Lastspike", 0, 3.9f));
                    }
            foreach (var room in rooms)
                for (int y = room.yMin + 1; y < room.yMax - 1; y += 3)
                    for (int x = room.xMin + 1; x < room.xMax - 1; x += 4)
                    {
                        var c = new Vector2Int(x, y);
                        Vector3 p = ArtCornerAt(g, c), near;
                        if (ArtRoomAt(g, plan, stairCells, p, 4.5f) < 1.25f || ArtOffWay(g, plan, p, out near) < 4f) continue;
                        plan.things.Add(new ArtThing { what = "Mast", at = p, radius = 1.2f, corner = c });
                    }
            var machines = new[] { ArtItem("Beetle", 0, 3.6f), ArtItem("Belltent", 0, 3f), ArtItem("Kettle", 0, 2.9f), ArtItem("Crane", 0, 2.7f), ArtItem("Belltent", 0, 3f), ArtItem("Beetle", 0, 3.6f), ArtItem("Belltent", 0, 3f), ArtItem("Kettle", 0, 2.9f) };
            int next = 0, seed = 540;
            foreach (var room in rooms)
                for (int i = 0; i < Mathf.Max(1, room.width * room.height / 17); i++)
                {
                    bool set = false;
                    for (int t = 0; t < 3 && !set; t++) set = ArtScatter(g, plan, stairCells, room, 4f, seed++, 1, machines[next++ % machines.Length]) > 0;
                    if (!set) break;
                }
        }

        private static void FortressStanding(Transform holder, Transform fx, ZoneGrid g, DungeonArtPlan plan, object[] wear, object[] canvas)
        {
            int masts = 0, others = 0;
            foreach (var t in plan.things)
            {
                Quaternion rot = Quaternion.Euler(0, t.yaw, 0);
                System.Func<float, float, float, Vector3> at = (x, y, o) => t.at + rot * new Vector3(x, y, o);
                Model(holder, "Fort/" + t.what, t.at, rot, Vector3.one, t.what == "Belltent" ? canvas : wear);
                others++;
                switch (t.what)
                {
                    case "Mast":
                        others--;
                        masts++;
                        SolidPost(holder, "FortMast", t.at, 0.95f, 11f);
                        for (int k = 0; k < 4; k++) Lamp(holder, t.at + Quaternion.Euler(0, 90f * k, 0) * new Vector3(0, 9.6f, 3f), FortWhite, 1.9f, 19f, false);
                        break;
                    case "Lastspike":
                        SolidBox(holder, "FortSpike", at(0, 0.9f, 0), new Vector3(5.4f, 1.8f, 2.2f), rot);
                        foreach (float s in new[] { -1f, 1f }) Lamp(holder, at(-2.6f, 2f, s * 2f), FortAmber, 2.4f, 11f);
                        Lamp(holder, at(0, 3f, 2.4f), new Color(1f, 0.86f, 0.5f), 2f, 9f, false);
                        break;
                    case "Beetle":
                        SolidBox(holder, "FortBeetle", at(0, 1.8f, 0), new Vector3(4.4f, 3.6f, 5.8f), rot);
                        Lamp(holder, at(0, 2f, 4.2f), FortRed, 2f, 10f, false);
                        break;
                    case "Crane":
                        SolidPost(holder, "FortCrane", t.at, 2.1f, 4.8f);
                        Lamp(holder, at(0, 4f, 2.2f), FortAmber, 2f, 11f, false);
                        Lamp(holder, at(0, 10.8f, 5.2f), FortRed, 1.4f, 8f, false);
                        break;
                    case "Kettle":
                        SolidPost(holder, "FortKettle", t.at, 2.4f, 6f);
                        Lamp(holder, at(0, 1.9f, 3.2f), FortAmber, 3f, 14f);
                        StreetFx(fx, new StreetFxSpec
                        {
                            name = "FortKettleSteam", mat = ArtFxPuff(), box = new Vector3(1f, 0.1f, 0.2f), rate = 1.6f, life0 = 1.6f, life1 = 3f, size = new Vector2(0.4f, 0.8f),
                            vel = new Vector3(0.1f, 1.4f, 0.1f), jitter = new Vector3(0.15f, 0.2f, 0.15f), grow = 3f, spin = 40f, alpha = 0.4f, c0 = new Color(0.9f, 0.92f, 0.95f), c1 = Color.white,
                        }, at(0, 7.2f, 0));
                        break;
                    case "Belltent":
                        SolidPost(holder, "FortTent", at(0, 0, -0.3f), 2f, 2.4f);
                        Lamp(holder, at(-0.5f, 1.2f, 1.6f), FortAmber, 2.2f, 10f);
                        break;
                }
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (iron fortress): " + masts + " light masts and " + others + " machines and tents out in the yard.");
        }

        /// <summary>The road of tread plate from the way in to the last boss, an arrow on every length and a grating here and there, and the turntable half way along it. Nothing in it is over 7 cm.</summary>
        private static void FortressFloor(Transform holder, ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, object[] wear)
        {
            if (plan.ways.Count == 0 || plan.ways[0].Count < 3) return;
            float cs = g.cell;
            var way = plan.ways[0];
            // The turntable, where the way's straight and the yard's open round it.
            int table = -1;
            for (int i = way.Count / 3; i + 2 < way.Count && table < 0; i++)
            {
                bool open = true;
                for (int dy = -1; dy <= 1; dy++)
                    for (int dx = -1; dx <= 1; dx++)
                    {
                        var c = way[i] + new Vector2Int(dx, dy);
                        open &= plan.cells.Contains(c) && !stairCells.Contains(c) && g.Level(c) == g.Level(way[i]);
                    }
                foreach (var t in plan.things) { Vector3 d = t.at - g.Local(way[i]); d.y = 0f; open &= d.magnitude > 6.6f + t.radius * 0.7f; }
                if (open) table = i;
            }
            int lengths = 0;
            for (int i = 0; i < way.Count; i++)
            {
                Vector3 p = g.Local(way[i]);
                p.y = g.Elevation(way[i].x, way[i].y) + Lift;
                if (i == table)
                {
                    Model(holder, "Fort/Table", p, 0f, 1f, wear);
                    Lamp(holder, p + new Vector3(0, 0.9f, 0), FortAmber, 2.2f, 10f, false);
                    continue;
                }
                if (stairCells.Contains(way[i]) || (table >= 0 && Mathf.Abs(i - table) < Mathf.CeilToInt(6.6f / cs + 0.5f))) continue;
                Vector2Int to = i + 1 < way.Count ? way[i + 1] - way[i] : way[i] - way[i - 1], from = i > 0 ? way[i] - way[i - 1] : to;
                bool last = i + 1 >= way.Count || to != from;
                bool grate = !last && i % 3 == 1;
                Model(holder, "Fort/Strip" + (last ? 2 : grate ? 1 : 0), p, Quaternion.LookRotation(ZoneGrid.ToLocalDir(last ? from : to)), new Vector3(1f, 1f, cs / 8f), wear);
                if (grate) Lamp(holder, p + new Vector3(0, 0.7f, 0), FortAmber, 1.4f, 7f);
                lengths++;
            }
            Debug.Log("[WizardsVRC World] " + plan.name + " (iron fortress): " + lengths + " lengths of road" + (table >= 0 ? " and a turntable." : "."));
        }
    }
}
