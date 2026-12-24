using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Bigdig (World 3), the kobold undercity: a city of boroughs in one vast cavern under Dustwind, all rusty corrugated
    /// iron, riveted plate and brass, stacked higgledy-piggledy and lit by neon (ZoneTextureStyle.Undercity).
    ///   - Buildings: a shopfront storey, an overhanging upper storey on struts, sometimes a crooked top, with a flat
    ///     plated roof carrying a water tank, a smokestack or a bundle of pipes; porthole windows, a striped awning over the
    ///     door, brass pipes up a corner and a neon blade sign (UndercityHouse).
    ///   - Where a map has trees: stalagmites, some with glowing cave mushrooms, or brass pipe stacks (UndercityTree).
    ///   - Past the map: no sea. The street stands on a rock shelf over a chasm with glowing sludge pools far below; the
    ///     neighbourhood climbs away in shanty towers, smokestacks, cranes, gear towers and neon billboards; rock pillars
    ///     rise from the chasm to the roof with shanties clinging to them; and the cavern's walls and roof close over it
    ///     all, hung with stalactites, chains and lanterns, brass mains running round the walls (CavernShell).
    ///   - Points: neon signs, blasting barrels, heaps of gold, and the casino's slot machines, card tables and roulette
    ///     wheels (UndercityPointLook).
    ///   - Dungeons have looks of their own: the Golden Seam Casino in WizardsVRCSceneBuilder.DungeonArt.Casino.cs, the
    ///     Siphon Works in WizardsVRCSceneBuilder.DungeonArt.Siphon.cs.
    /// Original designs throughout: nothing here copies another game's art or names.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Bigdig's neon: pink, teal, gold, green, red, violet.</summary>
        private static readonly Color[] UnderNeon =
        {
            new Color(1f, 0.3f, 0.78f), new Color(0.25f, 1f, 0.88f), new Color(1f, 0.8f, 0.25f),
            new Color(0.5f, 1f, 0.32f), new Color(1f, 0.32f, 0.24f), new Color(0.65f, 0.42f, 1f),
        };

        private static Material NeonMat(int i)
        {
            int n = UnderNeon.Length;
            int k = ((i % n) + n) % n;
            Color c = UnderNeon[k];
            return PMat("Neon" + k, c * 0.75f, 1f, c * 1.25f);
        }

        private static Material UnderBrass() { return PMat("Brass", new Color(0.85f, 0.65f, 0.25f), 1f, new Color(0.2f, 0.14f, 0.02f)); }
        private static Material UnderIron() { return PMat("StoveIron", new Color(0.14f, 0.13f, 0.14f), 1f); }
        private static Material UnderGold() { return PMat("Gold", new Color(1f, 0.78f, 0.2f), 1f, new Color(0.25f, 0.18f, 0f)); }

        private static Material UnderAwning(int i)
        {
            Color[] cols = { new Color(0.75f, 0.18f, 0.2f), new Color(0.2f, 0.5f, 0.45f), new Color(0.8f, 0.6f, 0.2f), new Color(0.45f, 0.25f, 0.6f) };
            int k = ((i % cols.Length) + cols.Length) % cols.Length;
            return PMat("UnderAwning" + k, cols[k], 1f);
        }

        // ------------------------------------------------------------------ buildings

        // ------------------------------------------------------------------ past the map

        /// <summary>
        /// The cavern round a Bigdig street: rock pillars from the chasm to the roof with shanties on them, then the walls
        /// and roof (lumpy rock, inward-facing, no shadows) a long way out past the neighbourhood, hung with stalactites,
        /// chains and lanterns, with brass mains along the walls. 'poly' is the shelf the street stands on.
        /// </summary>
        private static void CavernShell(Transform root, Vector2[] poly, float floorY, float shelfTop, float rise, System.Random rng, Material rock, HouseMats mats,
            Material glow, string key)
        {
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            var holder = Child(root, "Cavern", Vector3.zero);
            Material iron = mats.roof, brass = PsxTexMat("MainBrass", new Color(0.85f, 0.62f, 0.26f), TileTexture(StreetTexDir + "/Metal.png"), 2.4f);
            // The perimeter: the shelf's outline pushed far out, finely divided.
            var perim = new List<Vector2>();
            for (int i = 0; i < poly.Length; i++)
            {
                Vector2 a = poly[i], b = poly[(i + 1) % poly.Length];
                int steps = Mathf.Max(1, Mathf.CeilToInt((b - a).magnitude / 16f));
                for (int s = 0; s < steps; s++) perim.Add(Vector2.Lerp(a, b, s / (float)steps));
            }
            const float push = 80f;
            int n = perim.Count;
            var outer = new Vector2[n];
            for (int i = 0; i < n; i++)
            {
                Vector2 dir = perim[i].sqrMagnitude > 0.01f ? perim[i].normalized : Vector2.up;
                outer[i] = perim[i] + dir * push;
            }
            float wallTop = shelfTop + rise, crown = shelfTop + rise * 1.3f;
            const int wallRows = 6, roofRows = 7;
            float noiseSeed = Rr(0f, 100f);
            Vector3 P(int i, int row)
            {
                int k = ((i % n) + n) % n;
                Vector2 o = outer[k];
                float bump = Mathf.PerlinNoise(noiseSeed + k * 0.37f, row * 0.53f) - 0.5f;
                if (row <= wallRows)
                {
                    float t = row / (float)wallRows;
                    Vector2 xz = o + o.normalized * (bump * 14f) - o.normalized * (Mathf.Sin(t * Mathf.PI) * 10f);
                    return new Vector3(xz.x, Mathf.Lerp(floorY - 2f, wallTop, t), xz.y);
                }
                float u = (row - wallRows) / (float)roofRows;   // 0 at the wall's top .. 1 at the crown
                float shrink = Mathf.Max(0.02f, 1f - u);
                Vector2 rxz = o * shrink;
                float y = Mathf.Lerp(wallTop, crown, Mathf.Sin(u * Mathf.PI * 0.5f)) + bump * 12f;
                return new Vector3(rxz.x, y, rxz.y);
            }
            var mb = new MeshBuilder();
            for (int row = 0; row < wallRows + roofRows; row++)
                for (int i = 0; i < n; i++)
                {
                    Vector3 a = P(i, row), b = P(i + 1, row), c2 = P(i + 1, row + 1), d = P(i, row + 1);
                    Vector3 mid = (a + b + c2 + d) * 0.25f;
                    Vector3 inward = new Vector3(-mid.x, row < wallRows ? 0f : -Mathf.Abs(mid.y) * 0.02f - 1f, -mid.z);
                    mb.Quad(a, b, c2, d, inward);
                }
            var shell = Shape(holder, "CavernRock", SaveBuiltMesh("PSX_Cavern_" + key, mb), Vector3.zero, Vector3.one, rock, false, Quaternion.identity);
            NoShadows(shell);

            float RoofAt(float shrink) { return Mathf.Lerp(wallTop, crown, Mathf.Sin((1f - shrink) * Mathf.PI * 0.5f)); }
            // Stalactites, chains with lanterns, and a few hanging neon boards.
            for (int k = 0; k < 46; k++)
            {
                int i = rng.Next(0, n);
                float shrink = Rr(0.12f, 0.92f);
                Vector2 xz = outer[i] * shrink;
                float ry = RoofAt(shrink) - 4f;
                Vector3 root0 = new Vector3(xz.x, ry, xz.y);
                if (k < 30)
                {
                    float wd = Rr(0.8f, 1.8f);
                    Model(holder, "Far/Stalactite" + k % 3, root0 + Vector3.up * 1.5f, Quaternion.Euler(0f, Rr(0f, 360f), 0f), new Vector3(wd, Rr(0.8f, 2.6f), wd), "Rock", rock);
                }
                else if (k < 42) Model(holder, "Far/ChainLantern", root0, Rr(0f, 360f), Rr(0.8f, 1.5f), "Glow", FarGlow(glow));
                else Model(holder, "Far/HangingSign", root0, Rr(0f, 360f), Rr(0.95f, 1.3f), "Metal", mats.roof, "Neon", new Tint(UnderNeon[k % 6], 0.5f), "Glow", FarGlow(glow));
            }
            // Brass mains running round the walls at two heights.
            foreach (float hFrac in new[] { 0.32f, 0.55f })
                for (int i = 0; i < n; i += 1)
                {
                    Vector3 a = P(i, 0), b = P(i + 1, 0);
                    a.y = b.y = Mathf.Lerp(floorY, wallTop, hFrac);
                    Vector3 inA = new Vector3(-a.x, 0, -a.z).normalized * 14f, inB = new Vector3(-b.x, 0, -b.z).normalized * 14f;
                    a += inA; b += inB;
                    if ((b - a).magnitude < 0.5f) continue;
                    BrassMain(holder, a, b, brass, iron, i % 3 == 0);
                }
            // Rock pillars from the chasm floor to the roof, out past the neighbourhood, with shanties clinging to them.
            for (int k = 0; k < 7; k++)
            {
                int i = (int)(n * (k + Rr(0.2f, 0.8f)) / 7f) % n;
                Vector2 dir = perim[i].normalized;
                Vector2 xz = perim[i] + dir * Rr(18f, 38f);
                float shrink = xz.magnitude / Mathf.Max(1f, outer[i].magnitude);
                float roofY = RoofAt(Mathf.Clamp01(shrink));
                float r = Rr(7f, 11f);
                float h = roofY - floorY + 6f;
                Model(holder, "Far/Pillar" + k % 2, new Vector3(xz.x, floorY - 3f, xz.y), Quaternion.Euler(0, Rr(0f, 360f), 0), new Vector3(r / 2f, h / 10f, r / 2f), "Rock", rock);
                float ringY = Mathf.Lerp(shelfTop, roofY, Rr(0.15f, 0.35f));
                Model(holder, "Far/Deck", new Vector3(xz.x, ringY - 0.5f, xz.y), Quaternion.Euler(0, Rr(0f, 360f), 0), new Vector3((r * 2f + 6f) / 10f, 1f, (r * 2f + 6f) / 10f), "Metal", mats.roof, "Trim", mats.trim);
                int huts = rng.Next(3, 6);
                for (int hk = 0; hk < huts; hk++)
                {
                    float ang = hk * 360f / huts + Rr(-15f, 15f);
                    Quaternion face = Quaternion.Euler(0f, ang, 0f);
                    Vector3 at = new Vector3(xz.x, ringY + 0.3f, xz.y) + face * new Vector3(0, 0, r + 1.8f);
                    ShantyStack(holder, mats, at, face, Rr(4.5f, 6f), Rr(4f, 5f), Rr(7f, 12f), rng);
                }
            }
            foreach (var t in holder.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = true;
            MergeRenderers(holder, "CavernMesh");
            NoShadows(holder.gameObject);
        }

        /// <summary>The chasm floor far below a Bigdig street: oily grit with pools of glowing sludge.</summary>
        private static void ChasmFloor(Transform root, float W, float H, float floorY, System.Random rng, string key)
        {
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            Material grit = PsxTexMat("ChasmFloor", new Color(0.32f, 0.3f, 0.28f), TileTexture(TerrainTexDir + "/Sludge.png"), 6f);
            Shape(root, "ChasmFloor", GridMesh(8, 8, false), new Vector3(0, floorY, 0), new Vector3(W + 900f, 1f, H + 900f), grit, false, Quaternion.identity);
            var holder = Child(root, "ChasmPools", Vector3.zero);
            Material slime = PMat("SludgeGlow", new Color(0.35f, 0.85f, 0.25f), 1f, new Color(0.3f, 0.9f, 0.2f));
            float reach = Mathf.Max(W, H) * 0.5f + 160f;
            for (int k = 0; k < 26; k++)
            {
                float ang = Rr(0f, Mathf.PI * 2f), dist = Rr(Mathf.Max(W, H) * 0.5f + 30f, reach);
                Vector3 at = new Vector3(Mathf.Cos(ang) * dist, floorY + 0.08f, Mathf.Sin(ang) * dist);
                Model(holder, "Far/Pool" + k % 2, at, Quaternion.Euler(0, Rr(0f, 360f), 0), new Vector3(Rr(0.8f, 2.6f), 1f, Rr(0.8f, 2.6f)), "Top", slime);
            }
            foreach (var t in holder.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = true;
            MergeRenderers(holder, "ChasmPoolMesh");
            NoShadows(holder.gameObject);
        }

        private static void NoShadows(GameObject go)
        {
            foreach (var r in go.GetComponentsInChildren<MeshRenderer>(true))
            {
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.receiveShadows = false;
            }
        }

        // ------------------------------------------------------------------ points

        /// <summary>The way a point's prop faces: towards an open neighbouring cell (else south).</summary>
        private static Quaternion FacingOpen(ZoneGrid g, Vector2Int cell)
        {
            foreach (var d in ZoneGrid.Dirs)
            {
                char ch = g.At(cell.x + d.x, cell.y + d.y);
                if (g.Walkable(cell.x + d.x, cell.y + d.y) && ch != g.At(cell.x, cell.y)) return Quaternion.LookRotation(ZoneGrid.ToLocalDir(d));
            }
            return Quaternion.LookRotation(Vector3.back);
        }

        /// <summary>Bigdig's point props: neon signs, blasting barrels, gold, slot machines, card tables and roulette wheels.</summary>
        private static GameObject UndercityPointLook(Transform holder, ZoneGrid g, Vector2Int cell, ZonePoint p, ref float labelY)
        {
            float hash = g.Hash(cell.x, cell.y, 71);
            var gems = new Tint(new Color(0.5f, 0.9f, 1f), 0.5f);
            var warm = new Tint(new Color(1f, 0.8f, 0.45f), 0.6f);
            Quaternion face = FacingOpen(g, cell);
            switch (p.look)
            {
                case ZonePointLook.NeonSign:
                {
                    // A sign on two rusty pipes: a lizard with dice on its back, in two neons.
                    int hue = cell.x * 3 + cell.y;
                    var board = Solid(Model(holder, "Sight/NeonSign", Vector3.zero, face, Vector3.one, "Neon", NeonMat(hue), "Glow", NeonMat(hue + 2)), 0.96f);
                    labelY = 4.8f;
                    return board;
                }
                case ZonePointLook.BlastBarrel:
                {
                    // Red blasting barrels with a skull on the band, a fuse out of the bung, and a crate of blasting caps.
                    int count = 2 + (hash > 0.5f ? 1 : 0);
                    GameObject first = null;
                    for (int k = 0; k < count; k++)
                    {
                        Vector3 at = Quaternion.Euler(0, k * 120f + hash * 90f, 0) * new Vector3(0, 0, 0.9f);
                        var b = Solid(Model(holder, "Sight/BlastBarrel", at, face * Quaternion.Euler(0, k * 40f - 40f, 0), Vector3.one));
                        if (first == null) first = b;
                    }
                    Solid(Model(holder, "Street/Crate0", new Vector3(-1.1f, 0, -0.6f), 25f, 0.75f));
                    labelY = 2f;
                    return first;
                }
                case ZonePointLook.GoldPile:
                {
                    // A heap of singing gold: a crown, a chalice, gems and a pick stuck in the top.
                    var heap = Solid(Model(holder, "Sight/GoldPile", Vector3.zero, hash * 360f, 1f, "Crystal", gems), 0.7f);
                    labelY = 2.6f;
                    return heap;
                }
                case ZonePointLook.SlotMachine:
                {
                    // A one-armed bandit like a toad in a waistcoat, coins on its tongue.
                    var cab = Solid(Model(holder, "Sight/SlotMachine", Vector3.zero, face, Vector3.one, "Neon", NeonMat(2 + Mathf.FloorToInt(hash * 4f)), "Glow", warm));
                    labelY = 2.9f;
                    return cab;
                }
                case ZonePointLook.CardTable:
                {
                    // A round table of green baize, four hands dealt and the chips stacked, four velvet stools drawn up.
                    Model(holder, "Sight/CardTable", Vector3.zero, hash * 90f, 1f, "Paint", new Color(0.62f, 0.14f, 0.2f));
                    var table = SolidBox(holder, "CardTableBox", new Vector3(0, 0.5f, 0), new Vector3(2.6f, 1f, 2.6f), Quaternion.Euler(0, hash * 90f, 0));
                    labelY = 2.2f;
                    return table;
                }
                case ZonePointLook.Roulette:
                {
                    // A wheel of red and black in a bowl on lions' feet, and the betting table behind it.
                    Model(holder, "Sight/Roulette", Vector3.zero, face, Vector3.one);
                    var bowl = SolidBox(holder, "RouletteBowl", new Vector3(0, 0.55f, 0), new Vector3(1.9f, 1.1f, 1.9f), face);
                    SolidBox(holder, "BettingTable", face * new Vector3(0, 0.5f, -2.1f), new Vector3(2.6f, 1f, 1.4f), face);
                    labelY = 2.4f;
                    return bowl;
                }
            }
            return null;
        }
    }
}
