using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Forest streets (Thornhollow Grove): every tree cell grows a small stand of trees instead of one (broad oaks with
    /// layered crowns, tall pines, birch-pale saplings, in several greens), with ferns and bushes at their feet; the lawns
    /// fill with undergrowth (ferns, bushes, flowers, toadstools, mossy logs and stumps); and fireflies drift in the shade.
    /// All of it is merged into a few meshes per material, so it stays cheap to draw.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static void ForestGrowth(Transform layout, ZoneGrid g, ZoneDefinition z, Material trunk, HashSet<Vector2Int> stairCells)
        {
            var rng = new System.Random(z.zoneKey.GetHashCode() & 0x7fffffff);
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            float cs = g.cell;
            var bark = PsxTexMat("Bark", new Color(0.5f, 0.3f, 0.16f), TileTexture(StreetTexDir + "/Bark.png"), 1.4f);
            var birch = PsxTexMat("BirchBark", new Color(0.86f, 0.84f, 0.78f), TileTexture(StreetTexDir + "/Bark.png"), 1.4f);
            Texture2D leafTex = TileTexture(StreetTexDir + "/Leaves.png");
            Color baseLeaf = z.treeColor;
            Color[] greens =
            {
                Color.Lerp(baseLeaf, new Color(0.1f, 0.3f, 0.12f), 0.3f), Color.Lerp(baseLeaf, new Color(0.3f, 0.6f, 0.18f), 0.45f),
                Color.Lerp(baseLeaf, new Color(0.18f, 0.5f, 0.3f), 0.4f), Color.Lerp(baseLeaf, new Color(0.45f, 0.62f, 0.2f), 0.35f),
            };
            var leaves = new Material[greens.Length];
            for (int i = 0; i < leaves.Length; i++) leaves[i] = PsxTexMat("ForestLeaf" + i, greens[i], leafTex, 2.2f);
            var pine = PsxTexMat("ForestPine", Color.Lerp(baseLeaf, new Color(0.06f, 0.26f, 0.18f), 0.5f), leafTex, 1.8f);
            var fern = PsxTexMat("ForestFern", Color.Lerp(z.grassColor, new Color(0.25f, 0.6f, 0.2f), 0.5f), leafTex, 1.2f);
            Color[] petals = { new Color(0.95f, 0.95f, 0.88f), new Color(0.45f, 0.6f, 1f), new Color(1f, 0.85f, 0.3f), new Color(1f, 0.55f, 0.75f) };
            Color tuft = Color.Lerp(z.grassColor, new Color(0.25f, 0.6f, 0.2f), 0.5f);

            var holder = Child(layout, "Forest", Vector3.zero);
            // ---- tree cells: a stand of two or three trees each, the first with a trunk you bump into
            foreach (var cell in g.Find('^'))
            {
                Vector3 p = g.Local(cell);
                bool deep = true;   // tree cells with tree cells all round are deep wood: taller
                foreach (var d in ZoneGrid.Dirs) if (g.At(cell.x + d.x, cell.y + d.y) != '^') deep = false;
                int n = deep ? 2 : 3;
                for (int k = 0; k < n; k++)
                {
                    Vector3 at = p + new Vector3(Rr(-0.32f, 0.32f) * cs, 0, Rr(-0.32f, 0.32f) * cs);
                    float s = Rr(0.9f, 1.35f) * (deep ? 1.25f : 1f);
                    double roll = rng.NextDouble();
                    if (k == 0) TrunkCollider(holder, at, 0.45f, 4f);
                    if (roll < 0.45) TreeAt(holder, at, s * 1.05f, new[] { 0, 0, 2, 3, 4 }[rng.Next(5)], Rr(0f, 360f), leaves[rng.Next(leaves.Length)], bark, false);
                    else if (roll < 0.8) Conifer(holder, at, s * 1.15f, pine, bark);
                    else Model(holder, "Land/Birch" + rng.Next(2), at, Rr(0f, 360f), s, "Leaf", leaves[1 + rng.Next(3)], "Bark", birch);
                }
                // Something low at the edge of the wood.
                if (!deep)
                    for (int k = 0; k < 2; k++)
                        Model(holder, "Green/Bush" + rng.Next(3), p + new Vector3(Rr(-0.4f, 0.4f) * cs, 0f, Rr(-0.4f, 0.4f) * cs), Rr(0f, 360f), Rr(1.3f, 2.1f), "Leaf", greens[rng.Next(4)]);
            }

            // ---- lawns: undergrowth (nothing you bump into, and not on or by the duel rings, the entrance or stairs)
            var keepClear = new HashSet<Vector2Int>();
            for (int y = 0; y < g.height; y++)
                for (int x = 0; x < g.width; x++)
                {
                    char c = g.At(x, y);
                    if (!ZoneGrid.IsRingDigit(c) && c != 'S' && !g.IsCustom(c)) continue;
                    for (int yy = y - 1; yy <= y + 1; yy++)
                        for (int xx = x - 1; xx <= x + 1; xx++) keepClear.Add(new Vector2Int(xx, yy));
                }
            for (int y = 0; y < g.height; y++)
                for (int x = 0; x < g.width; x++)
                {
                    var cell = new Vector2Int(x, y);
                    if (g.At(x, y) != ',' || keepClear.Contains(cell) || stairCells.Contains(cell)) continue;
                    Vector3 p = g.Local(cell);
                    int n = rng.Next(2, 5);
                    for (int k = 0; k < n; k++)
                    {
                        Vector3 at = p + new Vector3(Rr(-0.45f, 0.45f) * cs, 0, Rr(-0.45f, 0.45f) * cs);
                        double roll = rng.NextDouble();
                        if (roll < 0.35) Model(holder, "Land/Fern" + rng.Next(2), at, Rr(0f, 360f), Rr(0.8f, 1.4f), "Leaf", fern);
                        else if (roll < 0.55) Model(holder, "Green/Bush" + rng.Next(3), at, Rr(0f, 360f), Rr(0.8f, 1.3f), "Leaf", greens[rng.Next(4)]);
                        else if (roll < 0.8) Model(holder, "Green/Flowers" + rng.Next(3), at, Rr(0f, 360f), Rr(0.9f, 1.4f), "Petal", petals[rng.Next(4)], "Tuft", tuft);
                        else if (roll < 0.9) Model(holder, "Green/Shrooms" + rng.Next(3), at, Rr(0f, 360f), Rr(0.8f, 1.5f), "Cap", rng.NextDouble() < 0.4 ? new Color(0.95f, 0.2f, 0.25f) : new Color(0.78f, 0.6f, 0.42f));
                        else if (roll < 0.96) Model(holder, "Land/Log", at, Rr(0f, 360f), Rr(0.8f, 1.2f), "Bark", bark);   // a mossy fallen log
                        else Model(holder, "Land/Stump", at, Rr(0f, 360f), Rr(0.9f, 1.3f), "Bark", bark);
                    }
                }

            foreach (var t in holder.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = true;
            MergeRenderers(holder, "ForestMesh");

            // ---- fireflies drifting in the shade, scattered over the street
            int flies = Mathf.Clamp(g.width * g.height / 180, 3, 9);
            for (int k = 0; k < flies; k++)
            {
                var spot = new Vector2Int(rng.Next(1, g.width - 1), rng.Next(1, g.height - 1));
                Motes(layout, "Fireflies", g.Local(spot) + new Vector3(0, 1.8f, 0), new Vector3(cs * 4f, 2.5f, cs * 4f), new Color(0.85f, 1f, 0.45f), 5f, 3f, 6f,
                    new Vector2(0.06f, 0.12f), new Vector3(0, 0.1f, 0), new Vector3(0.4f, 0.3f, 0.4f), 0f);
            }
        }

    }
}
