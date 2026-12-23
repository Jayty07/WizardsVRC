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
        private static GameObject UndercityPointLook(Transform holder, ZoneGrid g, Vector2Int cell, ZonePoint p, Material wood, ref float labelY)
        {
            float hash = g.Hash(cell.x, cell.y, 71);
            Material iron = UnderIron(), brass = UnderBrass(), gold = UnderGold();
            Quaternion face = FacingOpen(g, cell);
            switch (p.look)
            {
                case ZonePointLook.NeonSign:
                {
                    // A sign on two iron posts: an iron board, a neon frame and two glowing bars.
                    Material neon = NeonMat(cell.x * 3 + cell.y);
                    Material neon2 = NeonMat(cell.x * 3 + cell.y + 2);
                    foreach (float s in new[] { -1.3f, 1.3f })
                        Deco(holder, PrimitiveType.Cylinder, "SignPost", face * new Vector3(s, 0, 0) + new Vector3(0, 1.8f, 0), new Vector3(0.18f, 1.8f, 0.18f), iron, Quaternion.identity, s < 0f);
                    var board = Deco(holder, PrimitiveType.Cube, "SignBoard", new Vector3(0, 3.6f, 0), new Vector3(3.2f, 1.6f, 0.2f), iron, face, true);
                    Deco(holder, PrimitiveType.Cube, "NeonTop", face * new Vector3(0, 0.75f, 0.13f) + new Vector3(0, 3.6f, 0), new Vector3(3.1f, 0.1f, 0.06f), neon, face, false);
                    Deco(holder, PrimitiveType.Cube, "NeonBottom", face * new Vector3(0, -0.75f, 0.13f) + new Vector3(0, 3.6f, 0), new Vector3(3.1f, 0.1f, 0.06f), neon, face, false);
                    foreach (float s in new[] { -1.55f, 1.55f })
                        Deco(holder, PrimitiveType.Cube, "NeonSide", face * new Vector3(s, 0, 0.13f) + new Vector3(0, 3.6f, 0), new Vector3(0.1f, 1.6f, 0.06f), neon, face, false);
                    Deco(holder, PrimitiveType.Cube, "NeonBar", face * new Vector3(-0.2f, 0.25f, 0.13f) + new Vector3(0, 3.6f, 0), new Vector3(2.2f, 0.32f, 0.06f), neon2, face, false);
                    Deco(holder, PrimitiveType.Cube, "NeonBar", face * new Vector3(0.35f, -0.25f, 0.13f) + new Vector3(0, 3.6f, 0), new Vector3(1.6f, 0.32f, 0.06f), neon, face, false);
                    labelY = 4.8f;
                    return board;
                }
                case ZonePointLook.BlastBarrel:
                {
                    // Red blasting barrels with a yellow band, a fuse on top, and a crate of blasting caps.
                    Material red = PMat("BlastRed", new Color(0.75f, 0.14f, 0.1f), 1f);
                    Material yellow = PMat("BlastYellow", new Color(0.95f, 0.78f, 0.15f), 1f);
                    int count = 2 + (hash > 0.5f ? 1 : 0);
                    GameObject first = null;
                    for (int k = 0; k < count; k++)
                    {
                        Vector3 at = Quaternion.Euler(0, k * 120f + hash * 90f, 0) * new Vector3(0, 0, 0.9f);
                        var b = Deco(holder, PrimitiveType.Cylinder, "BlastBarrel", at + new Vector3(0, 0.6f, 0), new Vector3(0.85f, 0.6f, 0.85f), red, Quaternion.identity, true);
                        Deco(holder, PrimitiveType.Cylinder, "BlastBand", at + new Vector3(0, 0.65f, 0), new Vector3(0.88f, 0.12f, 0.88f), yellow, Quaternion.identity, false);
                        Deco(holder, PrimitiveType.Cylinder, "Fuse", at + new Vector3(0.15f, 1.35f, 0), new Vector3(0.05f, 0.15f, 0.05f), iron, Quaternion.Euler(0, 0, 20f), false);
                        if (first == null) first = b;
                    }
                    Deco(holder, PrimitiveType.Cube, "CapCrate", new Vector3(-1.1f, 0.35f, -0.6f), new Vector3(0.9f, 0.7f, 0.7f), wood, Quaternion.Euler(0, 25f, 0), true);
                    labelY = 2f;
                    return first;
                }
                case ZonePointLook.GoldPile:
                {
                    // A heap of singing gold: nuggets, a few gems, a pick stuck in the top.
                    var heap = Deco(holder, PrimitiveType.Sphere, "GoldHeap", new Vector3(0, 0.3f, 0), new Vector3(2.6f, 1.2f, 2.4f), gold, Quaternion.identity, true);
                    for (int k = 0; k < 7; k++)
                    {
                        Vector3 at = Quaternion.Euler(0, k * 51f + hash * 80f, 0) * new Vector3(0.7f + (k % 3) * 0.25f, 0, 0);
                        Deco(holder, PrimitiveType.Sphere, "Nugget", at + new Vector3(0, 0.55f + (k % 2) * 0.2f, 0), new Vector3(0.6f, 0.4f, 0.5f), gold, Quaternion.Euler(k * 30f, k * 47f, 0), false);
                    }
                    for (int k = 0; k < 3; k++)
                    {
                        Vector3 at = Quaternion.Euler(0, k * 120f + 30f, 0) * new Vector3(0.9f, 0, 0);
                        Shape(holder, "Gem", GemMesh(), at + new Vector3(0, 0.75f, 0), new Vector3(0.35f, 0.5f, 0.35f), NeonMat(k * 2 + 1), false, Quaternion.Euler(20f, k * 40f, 0));
                    }
                    Deco(holder, PrimitiveType.Cube, "PickHaft", new Vector3(0.2f, 1.4f, 0), new Vector3(0.1f, 1.3f, 0.1f), wood, Quaternion.Euler(0, 0, -18f), false);
                    Deco(holder, PrimitiveType.Cube, "PickHead", new Vector3(0.42f, 2f, 0), new Vector3(1.1f, 0.14f, 0.14f), iron, Quaternion.Euler(0, 0, -18f), false);
                    labelY = 2.6f;
                    return heap;
                }
                case ZonePointLook.SlotMachine:
                {
                    // A cabinet with a glowing screen, three reels, a lever with a red knob and a light on top.
                    Material body = PMat("SlotBody", new Color(0.65f, 0.12f, 0.15f), 1f);
                    Material screen = NeonMat(1);
                    var cab = Deco(holder, PrimitiveType.Cube, "SlotCabinet", new Vector3(0, 1f, 0), new Vector3(1f, 2f, 0.8f), body, face, true);
                    Deco(holder, PrimitiveType.Cube, "SlotTrim", new Vector3(0, 2.05f, 0), new Vector3(1.1f, 0.12f, 0.9f), gold, face, false);
                    Deco(holder, PrimitiveType.Cube, "SlotScreen", face * new Vector3(0, 0, 0.41f) + new Vector3(0, 1.45f, 0), new Vector3(0.8f, 0.55f, 0.03f), screen, face, false);
                    for (int k = -1; k <= 1; k++)
                        Deco(holder, PrimitiveType.Cube, "SlotReel", face * new Vector3(k * 0.24f, 0, 0.43f) + new Vector3(0, 1.45f, 0), new Vector3(0.18f, 0.36f, 0.03f),
                            PMat("SlotReel", new Color(0.95f, 0.92f, 0.85f), 1f, new Color(0.3f, 0.28f, 0.24f)), face, false);
                    Deco(holder, PrimitiveType.Cube, "SlotTray", face * new Vector3(0, 0, 0.45f) + new Vector3(0, 0.75f, 0), new Vector3(0.7f, 0.12f, 0.2f), gold, face, false);
                    Deco(holder, PrimitiveType.Cylinder, "SlotLever", face * new Vector3(0.6f, 0, 0) + new Vector3(0, 1.5f, 0), new Vector3(0.07f, 0.4f, 0.07f), brass, face, false);
                    Deco(holder, PrimitiveType.Sphere, "SlotKnob", face * new Vector3(0.6f, 0, 0) + new Vector3(0, 1.95f, 0), Vector3.one * 0.2f, PMat("BlastRed", new Color(0.75f, 0.14f, 0.1f), 1f),
                        Quaternion.identity, false);
                    Deco(holder, PrimitiveType.Sphere, "SlotLight", new Vector3(0, 2.3f, 0), new Vector3(0.35f, 0.3f, 0.35f), NeonMat(2 + Mathf.FloorToInt(hash * 4f)), Quaternion.identity, false);
                    labelY = 2.9f;
                    return cab;
                }
                case ZonePointLook.CardTable:
                {
                    // A round green-baize table with a wooden rim, stools, cards and stacks of chips.
                    Material felt = PMat("Baize", new Color(0.1f, 0.42f, 0.2f), 1f);
                    var table = Deco(holder, PrimitiveType.Cylinder, "CardTable", new Vector3(0, 0.95f, 0), new Vector3(3f, 0.06f, 3f), felt, Quaternion.identity, true);
                    Deco(holder, PrimitiveType.Cylinder, "TableRim", new Vector3(0, 0.93f, 0), new Vector3(3.3f, 0.08f, 3.3f), wood, Quaternion.identity, false);
                    Deco(holder, PrimitiveType.Cylinder, "TableFoot", new Vector3(0, 0.45f, 0), new Vector3(0.5f, 0.45f, 0.5f), wood, Quaternion.identity, false);
                    Material card = PMat("PlayingCard", new Color(0.95f, 0.94f, 0.9f), 1f);
                    for (int k = 0; k < 5; k++)
                        Deco(holder, PrimitiveType.Cube, "Card", new Vector3(-0.5f + k * 0.25f, 1.02f, 0.1f * (k % 2)), new Vector3(0.18f, 0.01f, 0.26f), card, Quaternion.Euler(0, k * 12f - 20f, 0), false);
                    for (int k = 0; k < 4; k++)
                    {
                        Vector3 at = Quaternion.Euler(0, k * 90f + 45f, 0) * new Vector3(0, 0, 1.05f);
                        Deco(holder, PrimitiveType.Cylinder, "Chips", at + new Vector3(0, 1.08f, 0), new Vector3(0.18f, 0.06f + k * 0.02f, 0.18f), NeonMat(k), Quaternion.identity, false);
                        Vector3 st = Quaternion.Euler(0, k * 90f, 0) * new Vector3(0, 0, 2.1f);
                        Deco(holder, PrimitiveType.Cylinder, "Stool", st + new Vector3(0, 0.38f, 0), new Vector3(0.5f, 0.38f, 0.5f), PMat("StoolVelvet", new Color(0.55f, 0.1f, 0.15f), 1f),
                            Quaternion.identity, false);
                    }
                    labelY = 2.2f;
                    return table;
                }
                case ZonePointLook.Roulette:
                {
                    // A roulette table: a gold-rimmed wheel of red and black pockets on a wooden bowl, and a betting cloth.
                    var bowl = Deco(holder, PrimitiveType.Cylinder, "RouletteBowl", new Vector3(0, 0.55f, 0), new Vector3(2.2f, 0.55f, 2.2f), wood, Quaternion.identity, true);
                    Deco(holder, PrimitiveType.Cylinder, "RouletteRim", new Vector3(0, 1.12f, 0), new Vector3(2.3f, 0.04f, 2.3f), gold, Quaternion.identity, false);
                    Material red = PMat("RouletteRed", new Color(0.7f, 0.1f, 0.12f), 1f), black = PMat("RouletteBlack", new Color(0.08f, 0.07f, 0.08f), 1f);
                    const int pockets = 16;
                    for (int k = 0; k < pockets; k++)
                    {
                        Quaternion q = Quaternion.Euler(0, k * 360f / pockets + hash * 30f, 0);
                        Deco(holder, PrimitiveType.Cube, "Pocket", q * new Vector3(0, 0, 0.72f) + new Vector3(0, 1.13f, 0), new Vector3(0.26f, 0.03f, 0.55f), k % 2 == 0 ? red : black, q, false);
                    }
                    Deco(holder, PrimitiveType.Cylinder, "RouletteHub", new Vector3(0, 1.2f, 0), new Vector3(0.5f, 0.08f, 0.5f), gold, Quaternion.identity, false);
                    Deco(holder, PrimitiveType.Cylinder, "RouletteSpindle", new Vector3(0, 1.35f, 0), new Vector3(0.08f, 0.15f, 0.08f), gold, Quaternion.identity, false);
                    Deco(holder, PrimitiveType.Sphere, "RouletteBall", new Vector3(0.6f, 1.2f, 0.3f), Vector3.one * 0.09f, PMat("PlayingCard", new Color(0.95f, 0.94f, 0.9f), 1f), Quaternion.identity, false);
                    Vector3 cloth = face * new Vector3(0, 0, -2.1f);
                    Deco(holder, PrimitiveType.Cube, "BettingTable", cloth + new Vector3(0, 0.5f, 0), new Vector3(2.6f, 1f, 1.4f), wood, face, true);
                    Deco(holder, PrimitiveType.Cube, "BettingCloth", cloth + new Vector3(0, 1.01f, 0), new Vector3(2.4f, 0.02f, 1.2f), PMat("Baize", new Color(0.1f, 0.42f, 0.2f), 1f), face, false);
                    for (int k = 0; k < 6; k++)
                        Deco(holder, PrimitiveType.Cube, "BetSquare", cloth + face * new Vector3(-1f + k * 0.4f, 0, 0.2f * (k % 2 == 0 ? 1 : -1)) + new Vector3(0, 1.03f, 0),
                            new Vector3(0.32f, 0.01f, 0.32f), k % 2 == 0 ? red : black, face, false);
                    labelY = 2.4f;
                    return bowl;
                }
            }
            return null;
        }
    }
}
