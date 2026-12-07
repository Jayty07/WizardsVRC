using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Gilded Casino look (the Golden Seam Casino): the one dungeon that is all surface: velvet, gold leaf and
    /// neon. It is laid out cell by cell and wall by wall:
    ///   - Every cell is carpeted; every wall is hung with red velvet between a gold skirting and a gold cornice with
    ///     a line of neon under it, a gold pilaster at every other cell; chandeliers hang on a loose grid.
    ///   - The vault: on the wall behind the last boss, a round gold door 6 m across in an iron ring, bolts round its
    ///     edge and a spoked brass wheel on its face.
    ///   - The wheel of fortune: on the wall nearest the other boss's ring, a great wheel of red, black and gold with
    ///     lit bulbs round its rim and a gold pointer over it.
    ///   - In the corners and here and there along the walls: a pair of giant dice, or a gold bowl heaped with coins.
    ///   - The way in: a gold canopy over the door on the outside, lit bulbs along its edge and a sign in lights.
    ///   - The crown: the casino's face to the city, with its name in lights, a tower with a gold dome and spire out
    ///     over the cliff, and two searchlights on the cavern roof (CasinoCrown).
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static void CasinoArt(Transform holder, Transform fx, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<ArtFace> faces,
            HashSet<Vector2Int> stairCells)
        {
            float cs = g.cell;
            Material gold = UnderGold(), brass = UnderBrass(), iron = UnderIron();
            Material carpet = PsxTexMat("CasinoCarpet", new Color(0.55f, 0.08f, 0.12f), TileTexture(StreetTexDir + "/Velvet.png"), 1.6f);
            Material velvet = PsxTexMat("CasinoWall", new Color(0.4f, 0.06f, 0.1f), TileTexture(StreetTexDir + "/Velvet.png"), 2f);
            Material ivory = PMat("CasinoIvory", new Color(0.95f, 0.93f, 0.85f), 1f);
            Material crystal = PMat("Crystal", new Color(1f, 0.95f, 0.8f), 1f, new Color(1f, 0.9f, 0.6f));
            Color goldLight = new Color(1f, 0.85f, 0.35f);

            // ---- the floor and what hangs over it
            int chandeliers = 0;
            foreach (var cell in plan.cells)
            {
                Vector3 c = g.Local(cell);
                c.y = g.Elevation(cell.x, cell.y) + Lift;
                if (!stairCells.Contains(cell))
                    Deco(holder, PrimitiveType.Cube, "Carpet", c + new Vector3(0, 0.025f, 0), new Vector3(cs, 0.05f, cs), carpet, Quaternion.identity, false);
                // Chandeliers over the casino floor, on a loose grid.
                if (cell.x % 4 == 1 && cell.y % 4 == 1)
                {
                    Vector3 top = c + new Vector3(0, 11f, 0);
                    Deco(holder, PrimitiveType.Cylinder, "ChandelierChain", top + new Vector3(0, 6f, 0), new Vector3(0.08f, 6f, 0.08f), iron, Quaternion.identity, false);
                    Deco(holder, PrimitiveType.Cylinder, "ChandelierRing", top, new Vector3(2.6f, 0.08f, 2.6f), gold, Quaternion.identity, false);
                    Shape(holder, "ChandelierCrystal", GemMesh(), top - new Vector3(0, 0.6f, 0), new Vector3(0.9f, 1.3f, 0.9f), crystal, false, Quaternion.identity);
                    for (int k = 0; k < 6; k++)
                    {
                        Vector3 at = top + Quaternion.Euler(0, k * 60f, 0) * new Vector3(1.3f, 0, 0);
                        Deco(holder, PrimitiveType.Sphere, "Candle", at + new Vector3(0, 0.2f, 0), Vector3.one * 0.3f, NeonMat(2), Quaternion.identity, false);
                    }
                    chandeliers++;
                }
            }

            // ---- the walls: velvet from a gold skirting to a gold cornice, neon under the cornice, a pilaster at every other cell
            foreach (var f in faces)
            {
                Quaternion rot = Quaternion.LookRotation(f.into);
                Vector3 wallAt = f.at + f.into * 0.15f;
                Deco(holder, PrimitiveType.Cube, "VelvetWall", wallAt + new Vector3(0, 4.5f, 0), new Vector3(cs, 9f, 0.25f), velvet, rot, false);
                Deco(holder, PrimitiveType.Cube, "GoldSkirting", wallAt + f.into * 0.08f + new Vector3(0, 0.3f, 0), new Vector3(cs, 0.6f, 0.15f), gold, rot, false);
                Deco(holder, PrimitiveType.Cube, "GoldCornice", wallAt + f.into * 0.1f + new Vector3(0, 8.9f, 0), new Vector3(cs, 0.4f, 0.3f), gold, rot, false);
                Deco(holder, PrimitiveType.Cube, "CasinoNeon", wallAt + f.into * 0.16f + new Vector3(0, 8.3f, 0), new Vector3(cs, 0.14f, 0.06f), NeonMat(0), rot, false);
                if ((f.cell.x + f.cell.y) % 2 == 0)
                    Deco(holder, PrimitiveType.Cube, "GoldPilaster", wallAt + f.into * 0.14f + new Vector3(0, 4.5f, 0) - f.along * (cs * 0.5f - 0.3f), new Vector3(0.6f, 9f, 0.3f), gold, rot, false);
            }

            // ---- the vault door, on the wall behind the last boss
            Vector2Int vaultCell = new Vector2Int(-1, -1), wheelCell = new Vector2Int(-1, -1), wheelDir = Vector2Int.zero;
            if (plan.boss.x >= 0)
            {
                vaultCell = plan.boss;
                while (plan.cells.Contains(vaultCell + plan.endDir)) vaultCell += plan.endDir;
                Vector3 into = -ZoneGrid.ToLocalDir(plan.endDir);
                Vector3 wall = g.Local(vaultCell) - into * (cs * 0.5f);
                wall.y = g.Elevation(vaultCell.x, vaultCell.y) + Lift;
                CasinoVaultDoor(holder, wall, into, gold, brass, iron);
            }

            // ---- the wheel of fortune, on the wall nearest another boss's ring
            Vector2Int other = new Vector2Int(-1, -1);
            foreach (var e in z.encounters)
            {
                if (e == null || !e.scaleWithParty || !ZoneGrid.IsRingDigit(e.Symbol)) continue;
                foreach (var c in g.Find(e.Symbol))
                    if (c != plan.boss && plan.cells.Contains(c)) other = c;
            }
            if (other.x >= 0)
            {
                Vector3 ring = g.Local(other);
                float bestD = float.MaxValue;
                ArtFace bestFace = new ArtFace();
                foreach (var f in faces)
                {
                    float d = (f.at - ring).sqrMagnitude;
                    if (!f.building || d >= bestD) continue;
                    bestD = d;
                    bestFace = f;
                }
                if (bestD < float.MaxValue)
                {
                    CasinoWheel(holder, fx, bestFace.at, bestFace.into, bestFace.along, gold, iron, goldLight);
                    wheelCell = bestFace.cell;
                    wheelDir = bestFace.dir;
                }
            }

            // ---- in the corners, and here and there along the walls: a pair of giant dice, or a gold bowl heaped with coins
            int corners = 0, piles = 0, bowls = 0;
            foreach (var c in plan.cells)
            {
                Vector3 a, b;
                if (!ArtFree(g, c, stairCells) || !ArtCorner(g, c, out a, out b)) continue;
                Vector3 p = g.Local(c) + (a + b) * (cs * 0.5f - 1.3f);
                p.y = g.Elevation(c.x, c.y) + Lift + 0.05f;      // (on the carpet)
                corners++;
                if (g.Hash(c.x, c.y, 700) < 0.5f) CasinoDice(holder, p, 20f + g.Hash(c.x, c.y, 701) * 50f, ivory, iron);
                else CasinoCoinBowl(holder, fx, p, gold, brass, goldLight, bowls++ < 6);
            }
            foreach (var f in faces)
            {
                Vector3 a, b;
                if (!f.building || !ArtFree(g, f.cell, stairCells) || ArtCorner(g, f.cell, out a, out b)) continue;
                if ((f.cell == vaultCell && f.dir == plan.endDir) || (f.cell == wheelCell && f.dir == wheelDir)) continue;      // (not in front of the door or the wheel)
                float pick = g.Hash(f.cell.x, f.cell.y, 710 + f.dir.x * 3 + f.dir.y);
                if (pick > 0.44f) continue;
                Vector3 p = f.at + f.into * 1.3f + new Vector3(0, 0.05f, 0);
                piles++;
                if (pick < 0.22f) CasinoDice(holder, p, 20f + pick * 200f, ivory, iron);
                else CasinoCoinBowl(holder, fx, p, gold, brass, goldLight, bowls++ < 6);
            }

            if (plan.gates.Count > 0) CasinoMarquee(holder, g, plan, gold, iron);
            CasinoCrown(holder, g, z, plan.cells, plan.name);
            Debug.Log("[WizardsVRC World] " + plan.name + " (gilded casino): " + chandeliers + " chandeliers, " + corners + " dressed corners, " + piles + " piles along the walls" +
                      (other.x >= 0 ? ", a wheel of fortune" : "") + (plan.boss.x >= 0 ? ", a vault door" : "") + ".");
        }

        /// <summary>A pair of giant dice, one on the other, standing at 'p': five showing on top, three down one side of the lower.</summary>
        private static void CasinoDice(Transform holder, Vector3 p, float yaw, Material ivory, Material iron)
        {
            Quaternion r0 = Quaternion.Euler(0, yaw, 0), r1 = r0 * Quaternion.Euler(0, 33f, 0);
            Vector3 lower = p + new Vector3(0, 0.75f, 0), upper = p + new Vector3(0, 2.05f, 0);
            Deco(holder, PrimitiveType.Cube, "CasinoDie", lower, Vector3.one * 1.5f, ivory, r0, true);
            Deco(holder, PrimitiveType.Cube, "CasinoDie", upper, Vector3.one * 1.1f, ivory, r1, false);
            foreach (var o in new[] { new Vector2(0, 0), new Vector2(-1, -1), new Vector2(1, -1), new Vector2(1, 1), new Vector2(-1, 1) })
                Deco(holder, PrimitiveType.Sphere, "CasinoPip", upper + r1 * new Vector3(o.x * 0.3f, 0.55f, o.y * 0.3f), new Vector3(0.2f, 0.06f, 0.2f), iron, r1, false);
            for (int k = -1; k <= 1; k++)
                Deco(holder, PrimitiveType.Sphere, "CasinoPip", lower + r0 * new Vector3(k * 0.42f, k * 0.42f, 0.75f), new Vector3(0.26f, 0.26f, 0.06f), iron, r0, false);
        }

        /// <summary>A gold bowl on a stem at 'p', heaped with coins, a few lying loose on the heap; glinting if 'glint'.</summary>
        private static void CasinoCoinBowl(Transform holder, Transform fx, Vector3 p, Material gold, Material brass, Color goldLight, bool glint)
        {
            Shape(holder, "CasinoBowlStem", CylMesh(), p + new Vector3(0, 0.45f, 0), new Vector3(0.5f, 0.45f, 0.5f), gold, true, Quaternion.identity);
            Shape(holder, "CasinoBowl", DressPot(), p + new Vector3(0, 0.9f, 0), new Vector3(1.9f, 0.8f, 1.9f), gold, false, Quaternion.identity);
            Shape(holder, "CasinoCoinHeap", BlobMesh(), p + new Vector3(0, 1.72f, 0), new Vector3(1.5f, 0.7f, 1.5f), gold, false, Quaternion.identity);
            for (int k = 0; k < 5; k++)
                Shape(holder, "CasinoCoin", CylMesh(), p + Quaternion.Euler(0, k * 72f, 0) * new Vector3(0.45f + (k % 2) * 0.2f, 2.02f + (k % 3) * 0.06f, 0), new Vector3(0.36f, 0.03f, 0.36f), brass,
                    false, Quaternion.Euler(k * 23f, 0, 14f + k * 9f));
            if (!glint) return;
            StreetFx(fx, new StreetFxSpec
            {
                name = "CasinoCoinGlints", mat = ArtFxSpark(), box = new Vector3(1.2f, 0.4f, 1.2f), rate = 2f, life0 = 0.5f, life1 = 1.1f, size = new Vector2(0.1f, 0.2f),
                jitter = new Vector3(0.02f, 0.02f, 0.02f), c0 = goldLight, c1 = Color.white,
            }, p + new Vector3(0, 2.1f, 0));
        }

        /// <summary>
        /// The vault door, flat on the wall ('wall' is the foot of the wall's middle): an iron ring 3.3 m in radius and 0.8 m
        /// across its rim, a gold door in it, eight bolts, a brass wheel with five spokes, two hinges and a sill. It stands
        /// 1.1 m off the wall at most.
        /// </summary>
        private static void CasinoVaultDoor(Transform holder, Vector3 wall, Vector3 into, Material gold, Material brass, Material iron)
        {
            Vector3 side = Vector3.Cross(Vector3.up, into);
            Quaternion flat = Quaternion.FromToRotation(Vector3.up, into), rot = Quaternion.LookRotation(into);
            Vector3 mid = wall + new Vector3(0, 4.1f, 0);
            Shape(holder, "CasinoVaultRing", DressTorusThin(), mid + into * 0.5f, new Vector3(6.6f, 6.6f, 6.6f), iron, false, flat);
            Shape(holder, "CasinoVaultDoor", CylMesh(), mid + into * 0.48f, new Vector3(6f, 0.2f, 6f), gold, false, flat);
            Shape(holder, "CasinoVaultBoss", CylMesh(), mid + into * 0.72f, new Vector3(2.6f, 0.06f, 2.6f), brass, false, flat);
            for (int k = 0; k < 8; k++)
            {
                float a = (k + 0.5f) / 8f * Mathf.PI * 2f;
                Shape(holder, "CasinoVaultBolt", CylMesh(), mid + into * 0.74f + (side * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a)) * 2.45f, new Vector3(0.42f, 0.1f, 0.42f), brass, false, flat);
            }
            Vector3 wheel = mid + into * 0.98f;
            Shape(holder, "CasinoVaultWheel", DressTorusFat(), wheel, new Vector3(2.1f, 1.1f, 2.1f), brass, false, flat);
            Shape(holder, "CasinoVaultHub", GemMesh(), wheel, new Vector3(0.5f, 0.4f, 0.5f), gold, false, flat);
            for (int k = 0; k < 5; k++)
            {
                float a = k / 5f * Mathf.PI * 2f + 0.3f;
                Vector3 dir = side * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a);
                ArtBeam(holder, "CasinoVaultSpoke", wheel, wheel + dir * 1.05f, 0.12f, 0.12f, brass, into, false);
            }
            foreach (float y in new[] { -1.7f, 1.7f })
                Deco(holder, PrimitiveType.Cube, "CasinoVaultHinge", mid + side * 3.5f + into * 0.55f + new Vector3(0, y, 0), new Vector3(1.3f, 0.6f, 0.5f), iron, rot, false);
            Deco(holder, PrimitiveType.Cube, "CasinoVaultSill", wall + into * 0.6f + new Vector3(0, 0.25f, 0), new Vector3(7.2f, 0.4f, 0.7f), iron, rot, false);
        }

        /// <summary>
        /// The wheel of fortune, flat on a wall: a black disc 3.2 m in radius, twelve long lozenges of red, gold and ivory
        /// fanned round a gold hub (each narrower than the gap to the next, so no two lie over each other), a gold rim with
        /// a lit bulb for each, and a gold pointer over the top. All of it stays under the cornice.
        /// </summary>
        private static void CasinoWheel(Transform holder, Transform fx, Vector3 wall, Vector3 into, Vector3 along, Material gold, Material iron, Color goldLight)
        {
            Quaternion flat = Quaternion.FromToRotation(Vector3.up, into);
            Material red = PMat("CasinoRed", new Color(0.85f, 0.1f, 0.14f), 1f, new Color(0.5f, 0.04f, 0.06f));
            Material ivory = PMat("CasinoIvory", new Color(0.95f, 0.93f, 0.85f), 1f);
            Vector3 mid = wall + new Vector3(0, 4.6f, 0) + into * 0.42f;
            Shape(holder, "CasinoWheelDisc", CylMesh(), mid, new Vector3(6.4f, 0.06f, 6.4f), iron, false, flat);
            Shape(holder, "CasinoWheelRim", DressTorusThin(), mid + into * 0.1f, new Vector3(6.5f, 4f, 6.5f), gold, false, flat);
            Shape(holder, "CasinoWheelHub", GemMesh(), mid + into * 0.2f, new Vector3(1f, 0.5f, 1f), gold, false, flat);
            for (int k = 0; k < 12; k++)
            {
                float a = k / 12f * 360f;
                Quaternion turn = Quaternion.AngleAxis(a, into);
                Vector3 dir = turn * Vector3.up;
                // A lozenge with its long axis out along the spoke, thin against the disc.
                Shape(holder, "CasinoWheelWedge", GemMesh(), mid + into * 0.1f + dir * 1.75f, new Vector3(0.85f, 2.6f, 0.1f), k % 3 == 0 ? gold : k % 3 == 1 ? red : ivory, false,
                    turn * Quaternion.LookRotation(into));
                Deco(holder, PrimitiveType.Sphere, "CasinoWheelBulb", mid + into * 0.3f + (Quaternion.AngleAxis(a + 15f, into) * Vector3.up) * 3.25f, Vector3.one * 0.3f, NeonMat(2),
                    Quaternion.identity, false);
            }
            Shape(holder, "CasinoWheelPointer", ConeMesh(), mid + into * 0.3f + new Vector3(0, 3.75f, 0), new Vector3(0.7f, 1.1f, 0.4f), gold, false,
                Quaternion.LookRotation(into) * Quaternion.Euler(180f, 0, 0));
            StreetFx(fx, new StreetFxSpec
            {
                name = "CasinoWheelGlints", mat = ArtFxSpark(), box = new Vector3(6f, 6f, 0.3f), rate = 3f, life0 = 0.5f, life1 = 1.1f, size = new Vector2(0.12f, 0.24f),
                jitter = new Vector3(0.02f, 0.02f, 0.02f), c0 = goldLight, c1 = Color.white,
            }, mid + into * 0.5f).transform.localRotation = Quaternion.LookRotation(into);
        }

        /// <summary>
        /// The way in from outside: a gold canopy spanning the gate's cells, 2.4 m deep and 6 m up, a lit bulb every
        /// 1.2 m along its edge, a stay at each end back to the wall beside the gate, and a sign in lights standing on it.
        /// </summary>
        private static void CasinoMarquee(Transform holder, ZoneGrid g, DungeonArtPlan plan, Material gold, Material iron)
        {
            float cs = g.cell;
            Vector3 mid = Vector3.zero;
            foreach (var c in plan.gates) mid += g.Local(c);
            mid /= plan.gates.Count;
            Vector3 inward = plan.inward;
            inward.y = 0f;
            inward.Normalize();
            Vector3 side = Vector3.Cross(Vector3.up, inward);
            float lo = float.MaxValue, hi = float.MinValue;
            foreach (var c in plan.gates)
            {
                float u = Vector3.Dot(g.Local(c) - mid, side);
                lo = Mathf.Min(lo, u - cs * 0.5f);
                hi = Mathf.Max(hi, u + cs * 0.5f);
            }
            float width = hi - lo + 1.6f;
            Quaternion rot = Quaternion.LookRotation(inward);
            Vector3 front = mid + side * ((lo + hi) * 0.5f) - inward * (cs * 0.5f);      // the outside face of the wall the gate is in
            Vector3 canopy = front - inward * 1.2f + new Vector3(0, 6.2f, 0);
            Deco(holder, PrimitiveType.Cube, "CasinoCanopy", canopy, new Vector3(width, 0.4f, 2.4f), gold, rot, false);
            Deco(holder, PrimitiveType.Cube, "CasinoCanopyNeon", canopy - inward * 1.22f, new Vector3(width, 0.18f, 0.06f), NeonMat(0), rot, false);
            int bulbs = Mathf.Max(2, Mathf.RoundToInt(width / 1.2f));
            for (int k = 0; k <= bulbs; k++)
                Deco(holder, PrimitiveType.Sphere, "CasinoCanopyBulb", canopy - inward * 1.05f + side * (-width * 0.5f + width * k / bulbs) - new Vector3(0, 0.3f, 0), Vector3.one * 0.3f,
                    NeonMat(2), Quaternion.identity, false);
            foreach (float s in new[] { -1f, 1f })
                ArtPipe(holder, "CasinoCanopyStay", canopy - inward * 1f + side * (s * (width * 0.5f - 0.4f)) + new Vector3(0, 0.2f, 0),
                    front + side * (s * (width * 0.5f - 0.4f)) + inward * 0.1f + new Vector3(0, 8.2f, 0), 0.1f, iron);
            // (The gate is a gap in the wall, not a doorway through it: the sign stands on the canopy that spans the gap.)
            Vector3 board = canopy + new Vector3(0, 0.2f + 0.85f, 0);
            Deco(holder, PrimitiveType.Cube, "CasinoSignBoard", board, new Vector3(Mathf.Min(width, 14f), 1.7f, 0.2f), iron, rot, false);
            var sign = WorldText(holder, "CasinoDoorSign", board - inward * 0.13f, rot, new Vector2(3200, 380), 0.004f, "HIGH ROLLERS ONLY", 190);
            sign.color = new Color(1f, 0.4f, 0.8f);
        }

        /// <summary>
        /// The casino's face to the city: on the side of its block that looks toward the town (in an open world; else the
        /// map's nearest edge), a gold facade with its name in lights, gold pilasters and marquee lights, a tall tower with
        /// a gold dome and spire standing out over the cliff on a rock buttress, and two searchlights raking the cavern roof.
        /// </summary>
        private static void CasinoCrown(Transform holder, ZoneGrid g, ZoneDefinition z, HashSet<Vector2Int> inside, string label)
        {
            float cs = g.cell;
            Vector3 lo = new Vector3(float.MaxValue, 0, float.MaxValue), hi = new Vector3(float.MinValue, 0, float.MinValue);
            float floorY = 0f;
            foreach (var c in inside)
            {
                Vector3 p = g.Local(c);
                lo = Vector3.Min(lo, p);
                hi = Vector3.Max(hi, p);
                floorY = Mathf.Max(floorY, p.y);
            }
            // Which way the city lies: toward the town in an open world, else out of the map's nearest edge.
            Vector3 rootPos = ZoneRootPos(z);
            Vector3 toCity;
            OpenWorldPlan plan;
            if (_openPlan.TryGetValue(z.zoneKey, out plan) && plan.town != z) toCity = plan.townPos - rootPos;
            else
            {
                Vector3 mid = (lo + hi) * 0.5f;
                float W = g.width * cs, H = g.height * cs;
                float dn = H / 2f - mid.z, ds = mid.z + H / 2f, de = W / 2f - mid.x, dw = mid.x + W / 2f;
                float m = Mathf.Min(Mathf.Min(dn, ds), Mathf.Min(de, dw));
                toCity = m == ds ? Vector3.back : m == dn ? Vector3.forward : m == de ? Vector3.right : Vector3.left;
            }
            toCity.y = 0f;
            Vector3 f = Mathf.Abs(toCity.x) > Mathf.Abs(toCity.z) ? new Vector3(Mathf.Sign(toCity.x), 0, 0) : new Vector3(0, 0, Mathf.Sign(toCity.z));
            Vector3 across = Vector3.Cross(Vector3.up, f);
            Vector3 centre = (lo + hi) * 0.5f;
            float halfDepth = Mathf.Abs(Vector3.Dot(hi - lo, f)) * 0.5f;
            float width = Mathf.Abs(Vector3.Dot(hi - lo, across)) + cs * 2f;
            Vector3 face = new Vector3(centre.x, floorY, centre.z) + f * (halfDepth + cs);   // on the wall beyond the last row inside
            Quaternion outward = Quaternion.LookRotation(f);
            Material gold = UnderGold(), brass = UnderBrass(), iron = UnderIron();
            Material goldPlate = PsxTexMat("CasinoGoldPlate", new Color(0.95f, 0.75f, 0.32f), TileTexture(StreetTexDir + "/Metal.png"), 2.4f);
            Material velvet = PsxTexMat("CasinoWall", new Color(0.4f, 0.06f, 0.1f), TileTexture(StreetTexDir + "/Velvet.png"), 2f);
            Material rock = TunnelMats(z)[5];
            const float faceH = 30f;
            // The facade.
            Deco(holder, PrimitiveType.Cube, "CasinoFacade", face + Vector3.up * (faceH / 2f), new Vector3(width, faceH, 2f), velvet, outward, false);
            Deco(holder, PrimitiveType.Cube, "CasinoCornice", face + Vector3.up * (faceH + 0.6f) + f * 0.4f, new Vector3(width + 2f, 1.2f, 3f), gold, outward, false);
            Deco(holder, PrimitiveType.Cube, "CasinoPlinth", face + Vector3.up * 1.5f + f * 0.4f, new Vector3(width + 1f, 3f, 2.8f), goldPlate, outward, false);
            int piers = Mathf.Max(3, Mathf.RoundToInt(width / 7f));
            for (int i = 0; i <= piers; i++)
            {
                float t = i / (float)piers * width - width / 2f;
                Deco(holder, PrimitiveType.Cube, "CasinoPier", face + across * t + f * 1.1f + Vector3.up * (faceH / 2f), new Vector3(1.4f, faceH, 1.2f), goldPlate, outward, false);
            }
            foreach (float y in new[] { 4.5f, faceH - 1.5f })
                Deco(holder, PrimitiveType.Cube, "CasinoNeonBand", face + f * 1.8f + Vector3.up * y, new Vector3(width - 1f, 0.35f, 0.15f), NeonMat(2), outward, false);
            for (int i = 0; i < Mathf.RoundToInt(width / 2.2f); i++)
            {
                float t = (i + 0.5f) / Mathf.RoundToInt(width / 2.2f) * width - width / 2f;
                Shape(holder, "CasinoMarquee", GemMesh(), face + across * t + f * 1.9f + Vector3.up * (faceH + 1.6f), new Vector3(0.5f, 0.6f, 0.5f), i % 2 == 0 ? NeonMat(2) : NeonMat(0), false,
                    Quaternion.identity);
            }
            // Its name in lights, across the facade.
            var sign = WorldText(holder, "CasinoName", face + f * 1.9f + Vector3.up * (faceH * 0.62f), Quaternion.LookRotation(-f), new Vector2(5200, 600), 0.0085f,
                (string.IsNullOrEmpty(label) ? "THE CASINO" : label.ToUpperInvariant()), 300);
            sign.color = new Color(1f, 0.82f, 0.3f);
            var sub = WorldText(holder, "CasinoSub", face + f * 1.9f + Vector3.up * (faceH * 0.38f), Quaternion.LookRotation(-f), new Vector2(4000, 300), 0.0075f,
                "HIGH ROLLERS WELCOME  *  THE HOUSE ALWAYS WINS", 140);
            sub.color = new Color(1f, 0.4f, 0.8f);
            // The tower: out over the cliff on a buttress of rock from the chasm floor.
            Vector3 tower = face + f * 10f;
            float floorLocal = InOpenWorld(z) ? OpenFloorY(z) - rootPos.y : -45f;
            float buttressH = floorY - floorLocal + 2f;
            Shape(holder, "CasinoButtress", CylMesh(), new Vector3(tower.x, floorLocal + buttressH / 2f - 1f, tower.z), new Vector3(22f, buttressH / 2f, 22f), rock, false, Quaternion.identity);
            Shape(holder, "CasinoButtressCrag", BlobMesh(), new Vector3(tower.x, floorLocal + buttressH * 0.55f, tower.z), new Vector3(28f, buttressH * 0.5f, 28f), rock, false,
                Quaternion.Euler(0, 30f, 0));
            const float towerH = 58f;
            Deco(holder, PrimitiveType.Cube, "CasinoTower", tower + Vector3.up * (towerH / 2f), new Vector3(14f, towerH, 14f), velvet, outward, false);
            foreach (float s in new[] { -1f, 1f })
                foreach (float s2 in new[] { -1f, 1f })
                    Deco(holder, PrimitiveType.Cube, "CasinoTowerEdge", tower + across * (s * 7f) + f * (s2 * 7f) + Vector3.up * (towerH / 2f), new Vector3(1.4f, towerH, 1.4f), goldPlate,
                        Quaternion.identity, false);
            for (float y = 8f; y < towerH; y += 8f)
            {
                Deco(holder, PrimitiveType.Cube, "CasinoTowerBand", tower + Vector3.up * y, new Vector3(14.6f, 0.4f, 14.6f), NeonMat(y % 16f < 1f ? 0 : 2), Quaternion.identity, false);
                for (int k = -1; k <= 1; k++)
                    Deco(holder, PrimitiveType.Cube, "CasinoTowerWindow", tower + f * 7.05f + across * (k * 4f) + Vector3.up * (y + 4f), new Vector3(2f, 3f, 0.1f),
                        PMat("CasinoWindow", new Color(1f, 0.85f, 0.5f), 1f, new Color(1f, 0.75f, 0.35f)), outward, false);
            }
            Shape(holder, "CasinoDome", BlobMesh(), tower + Vector3.up * (towerH + 4f), new Vector3(15f, 12f, 15f), gold, false, Quaternion.identity);
            Shape(holder, "CasinoSpire", ConeMesh(), tower + Vector3.up * (towerH + 16f), new Vector3(3f, 16f, 3f), gold, false, Quaternion.identity);
            Shape(holder, "CasinoSpireGem", GemMesh(), tower + Vector3.up * (towerH + 25f), new Vector3(3f, 4f, 3f), NeonMat(0), false, Quaternion.identity);
            // A tall blade sign down the tower's face.
            var blade = WorldText(holder, "CasinoBlade", tower + f * 7.6f + Vector3.up * (towerH * 0.55f), Quaternion.LookRotation(-f), new Vector2(500, 3200), 0.0095f,
                "C\nA\nS\nI\nN\nO", 380);
            blade.color = new Color(1f, 0.3f, 0.75f);
            blade.lineSpacing = 0.85f;
            // Searchlights raking the cavern roof.
            Material beam = PMat("CasinoSearchlight", new Color(1f, 0.95f, 0.75f), 1f, new Color(0.9f, 0.85f, 0.6f));
            foreach (float s in new[] { -1f, 1f })
            {
                Vector3 baseAt = face + across * (s * (width / 2f - 2f)) + Vector3.up * (faceH + 2f) + f * 1f;
                Shape(holder, "Searchlight", CylMesh(), baseAt, new Vector3(1.8f, 0.8f, 1.8f), brass, false, Quaternion.identity);
                Vector3 dir = (Vector3.up * 2.2f + f * 0.9f + across * (s * 0.7f)).normalized;
                const float len = 90f;
                Shape(holder, "SearchlightBeam", ConeMesh(), baseAt + dir * (len / 2f), new Vector3(9f, len, 9f), beam, false, Quaternion.FromToRotation(Vector3.down, dir));
            }
        }
    }
}
