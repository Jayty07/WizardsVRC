using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The buildings on every '#' of every map, put together from modelled pieces (Tools/blender/props_town.py, Models/Town).
    /// A block of '#' cells is a cluster of house modules about 8 m square, each as many storeys as it likes; every side that
    /// shows gets a ground floor (Kit_G with doors and windows on a road, Kit_B plain) and upper floors (Kit_U, Kit_C), and
    /// every module its own crooked roof (Kit_R). The kits: Timber (towns), Petal (garden streets), Lodge (forests), Quay
    /// (docks), Kiln (forges), Grim (the Hollow Keep), Front (boomtowns), Pueblo (desert), Crag (mines: living rock) and Rust
    /// (Bigdig). They wear the street's own tiling materials and colours (HouseMats).
    /// What you bump into is one plain box for the whole block, unseen.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const float HouseGround = 4f, HouseUpper = 3.5f, HouseModule = 8f, CragTall = 10f;

        /// <summary>A house kit: how many kinds of ground floor, upper floor and roof it has (Tools/blender/props_town.py).</summary>
        private class HouseKit
        {
            public string name;
            public int grounds, uppers, roofs;
            /// <summary>Where each roof smokes: x, y, z on the roof model, or null.</summary>
            public float[][] smoke;
        }

        private static readonly Dictionary<string, HouseKit> HouseKits = new Dictionary<string, HouseKit>
        {
            { "Timber", new HouseKit { name = "Timber", grounds = 3, uppers = 3, roofs = 3, smoke = new[] { null, new[] { -1.9f, 6.3f, -1.6f }, null } } },
            { "Petal", new HouseKit { name = "Petal", grounds = 3, uppers = 2, roofs = 3, smoke = new[] { new[] { 1.75f, 5.7f, 1.4f }, null, new[] { -2.7f, 4.7f, -0.9f } } } },
            { "Lodge", new HouseKit { name = "Lodge", grounds = 2, uppers = 1, roofs = 2, smoke = new[] { new[] { 2.5f, 6.8f, -1.2f }, new[] { 2.45f, 5.8f, -1.2f } } } },
            { "Quay", new HouseKit { name = "Quay", grounds = 3, uppers = 2, roofs = 3, smoke = new[] { null, new[] { -1.8f, 6.1f, -2.2f }, null } } },
            { "Kiln", new HouseKit { name = "Kiln", grounds = 3, uppers = 2, roofs = 3, smoke = new[] { new[] { -2.7f, 5.3f, -1f }, new[] { 0f, 7.5f, 0f }, new[] { 2.1f, 7.1f, -1.4f } } } },
            { "Grim", new HouseKit { name = "Grim", grounds = 3, uppers = 2, roofs = 3 } },
            { "Front", new HouseKit { name = "Front", grounds = 3, uppers = 2, roofs = 2, smoke = new[] { null, new[] { 1.9f, 3f, 1.2f } } } },
            { "Pueblo", new HouseKit { name = "Pueblo", grounds = 3, uppers = 1, roofs = 3 } },
            { "Crag", new HouseKit { name = "Crag", grounds = 3, uppers = 0, roofs = 2 } },
            { "Rust", new HouseKit { name = "Rust", grounds = 3, uppers = 3, roofs = 5, smoke = new[] { null, new[] { 0f, 6.2f, 0f }, null, null, null } } },
        };

        /// <summary>
        /// What's on each ground floor, so the street dressing keeps off it: x, half its width, from and to how high; five
        /// numbers a thing, the fifth 1 for a door (nothing is set down before it) or 2 for a window with a sill.
        /// </summary>
        private static readonly Dictionary<string, float[]> HouseFronts = new Dictionary<string, float[]>
        {
            { "Timber_G0", new[] { 0.3f, 0.95f, 0f, 3f, 1f, -2.35f, 1.2f, 1.02f, 2.9f, 2f, 2.75f, 1.1f, 1.02f, 2.9f, 2f } },
            { "Timber_G1", new[] { -1.35f, 1.95f, 0f, 3.2f, 1f, 1.75f, 0.95f, 0f, 3f, 1f } },
            { "Timber_G2", new[] { -1.7f, 1.5f, 0f, 3.1f, 1f, 1.9f, 1.4f, 1.06f, 2.9f, 2f } },
            { "Petal_G0", new[] { 0f, 1.35f, 0f, 3.6f, 1f, -2.5f, 1.2f, 1.06f, 3f, 2f, 2.5f, 1.2f, 1.06f, 3f, 2f } },
            { "Petal_G1", new[] { -1.7f, 2f, 0.1f, 3.8f, 0f, 2.2f, 1.2f, 1.06f, 3f, 2f } },
            { "Petal_G2", new[] { 0f, 1.2f, 1.1f, 3.2f, 0f, -2.7f, 0.7f, 1.06f, 3f, 2f, 2.7f, 0.7f, 1.06f, 3f, 2f } },
            { "Petal_B", new[] { 0f, 0.7f, 1.4f, 2.7f, 0f } },
            { "Lodge_G0", new[] { 1.5f, 1.6f, 0f, 3.3f, 1f, -1.7f, 1.4f, 0.96f, 2.8f, 2f } },
            { "Lodge_G1", new[] { 0f, 0.8f, 0f, 3.7f, 0f, -2f, 1.2f, 0.96f, 2.8f, 2f, 2f, 1.2f, 0.96f, 2.8f, 2f } },
            { "Quay_G0", new[] { 0f, 2.5f, 0f, 3.2f, 1f, -3.2f, 0.55f, 1.4f, 2.7f, 0f, 3.2f, 0.55f, 1.4f, 2.7f, 0f } },
            { "Quay_G1", new[] { -2.4f, 1f, 0f, 3f, 1f, 0.1f, 1.3f, 1.06f, 2.9f, 2f, 2.6f, 1.3f, 1.06f, 2.9f, 2f } },
            { "Quay_G2", new[] { 2.6f, 1f, 0f, 3f, 1f, -1.15f, 2.3f, 0f, 3.4f, 1f } },
            { "Kiln_G0", new[] { -1.4f, 1.9f, 0f, 3.2f, 1f, 2f, 1f, 0f, 3f, 1f } },
            { "Kiln_G1", new[] { -2f, 1.3f, 0.9f, 3.4f, 0f, 2f, 1.3f, 0.9f, 3.4f, 0f } },
            { "Kiln_G2", new[] { 0f, 3.6f, 0f, 3.4f, 1f } },
            { "Grim_G0", new[] { 0f, 1.3f, 0f, 3.4f, 1f, -2.4f, 0.55f, 1.3f, 3.5f, 0f, 2.4f, 0.55f, 1.3f, 3.5f, 0f } },
            { "Grim_G1", new[] { -2.2f, 0.9f, 0.9f, 3.5f, 0f, 0f, 0.9f, 0.9f, 3.5f, 0f, 2.2f, 0.9f, 0.9f, 3.5f, 0f } },
            { "Grim_G2", new[] { 0f, 2.5f, 0f, 3.1f, 1f } },
            { "Front_B", new[] { 0.4f, 0.75f, 1.2f, 2.7f, 0f } },
            { "Pueblo_G0", new[] { 0.2f, 1f, 0f, 2.7f, 1f, -2.4f, 1.1f, 1.16f, 2.6f, 2f, 2.6f, 1.1f, 1.16f, 2.6f, 2f } },
            { "Pueblo_G1", new[] { -1.6f, 1.5f, 0f, 2.6f, 1f, 1.8f, 1.1f, 1.11f, 2.6f, 2f } },
            { "Pueblo_G2", new[] { -2.2f, 1.1f, 1.16f, 2.6f, 2f, 1.4f, 0.6f, 0f, 4f, 0f } },
            { "Crag_G2", new[] { -3.2f, 0.4f, 0f, 4.8f, 0f, 3.2f, 0.4f, 0f, 4.8f, 0f, 0.4f, 0.3f, 3.4f, 4.4f, 0f } },
        };

        /// <summary>A street's building materials: its walls in two shades, roof, timbers and footings, and its painted woodwork.</summary>
        private class HouseMats
        {
            public string kit;
            public Material[] wall;
            public Material roof, trim, stone;
            public Color[] paint;
            public Tint glass;
        }

        private static string HouseKitFor(ZoneTextureStyle st)
        {
            switch (st)
            {
                case ZoneTextureStyle.Garden: return "Petal";
                case ZoneTextureStyle.Forest: return "Lodge";
                case ZoneTextureStyle.Docks: return "Quay";
                case ZoneTextureStyle.Forge: return "Kiln";
                case ZoneTextureStyle.Keep: return "Grim";
                case ZoneTextureStyle.Boomtown: return "Front";
                case ZoneTextureStyle.Desert: return "Pueblo";
                case ZoneTextureStyle.Mine: return "Crag";
                case ZoneTextureStyle.Undercity: return "Rust";
                default: return "Timber";
            }
        }

        private static HouseMats HouseMatsFor(ZoneDefinition z)
        {
            string k = z.zoneKey;
            ZoneTextureStyle st = z.textureStyle;
            var m = new HouseMats { kit = HouseKitFor(st) };
            Material bld, roof, low, leaves, trunk;
            StreetMats(z, k, out bld, out roof, out low, out leaves, out trunk);
            string wallTex, trimTex = StreetTexDir + "/Timber.png", stoneTex = TerrainTexDir + "/StoneWall.png";
            float wallTile;
            Color trim, stone;
            switch (m.kit)
            {
                case "Quay": wallTex = StreetTexDir + "/Boards.png"; wallTile = 3f; trim = new Color(0.44f, 0.37f, 0.32f); stone = new Color(0.5f, 0.52f, 0.56f); break;
                case "Kiln": wallTex = TerrainTexDir + "/Brick.png"; wallTile = 2.2f; trim = new Color(0.36f, 0.26f, 0.2f); stone = new Color(0.46f, 0.42f, 0.42f); break;
                case "Grim": wallTex = TerrainTexDir + "/StoneWall.png"; wallTile = 3.6f; trim = new Color(0.34f, 0.28f, 0.27f); stone = z.buildingColor * 0.72f; break;
                case "Lodge": wallTex = TerrainTexDir + "/StoneWall.png"; wallTile = 3.2f; trim = new Color(0.52f, 0.36f, 0.22f); stone = z.buildingColor * 0.85f; break;
                case "Front": wallTex = StreetTexDir + "/Clapboard.png"; wallTile = 3f; trim = new Color(0.52f, 0.38f, 0.26f); stone = new Color(0.62f, 0.5f, 0.4f); break;
                case "Pueblo": wallTex = StreetTexDir + "/Stucco.png"; wallTile = 4f; trim = new Color(0.5f, 0.35f, 0.22f); stone = new Color(0.72f, 0.5f, 0.36f); break;
                case "Crag": wallTex = TerrainTexDir + "/MountainRock.png"; wallTile = 4.5f; trim = new Color(0.5f, 0.36f, 0.24f); stone = new Color(0.45f, 0.4f, 0.38f); break;
                case "Rust": wallTex = StreetTexDir + "/Corrugated.png"; wallTile = 2.6f; trim = new Color(0.42f, 0.3f, 0.22f); stone = new Color(0.4f, 0.37f, 0.38f); break;
                case "Petal": wallTex = StreetTexDir + "/Stucco.png"; wallTile = 4f; trim = new Color(0.62f, 0.44f, 0.28f); stone = new Color(0.72f, 0.68f, 0.66f); break;
                default: wallTex = StreetTexDir + "/Stucco.png"; wallTile = 4f; trim = new Color(0.42f, 0.28f, 0.19f); stone = new Color(0.55f, 0.53f, 0.56f); break;
            }
            // Two shades of wall to a street: its own, and one leaning towards its lamplight.
            Color b = m.kit == "Crag" ? MineStone(z) : z.buildingColor, b2 = Color.Lerp(b * 1.06f, new Color(z.accentColor.r, z.accentColor.g, z.accentColor.b) * (b.maxColorComponent + 0.12f), 0.24f);
            Texture2D wt = TileTexture(wallTex);
            m.wall = new[] { PsxTexMat(k + "_House", b, wt, wallTile), PsxTexMat(k + "_HouseB", b2, m.kit == "Pueblo" ? TileTexture(StreetTexDir + "/Adobe.png") : wt, wallTile) };
            m.roof = roof;
            m.trim = PsxTexMat(k + "_Trim", trim, TileTexture(trimTex), 1.4f);
            m.stone = PsxTexMat(k + "_Footing", stone, TileTexture(m.kit == "Rust" ? StreetTexDir + "/Metal.png" : m.kit == "Pueblo" ? TerrainTexDir + "/RedRock.png" : stoneTex), 1.8f);
            m.paint = HousePaints(m.kit, z);
            m.glass = Color.Lerp(new Color(1f, 0.84f, 0.5f), z.accentColor, m.kit == "Rust" || m.kit == "Grim" ? 0.6f : 0.25f);
            return m;
        }

        /// <summary>Shutters, signs and awnings: three paints a street.</summary>
        private static Color[] HousePaints(string kit, ZoneDefinition z)
        {
            Color a = z.accentColor;
            switch (kit)
            {
                case "Petal": return new[] { new Color(0.95f, 0.52f, 0.62f), new Color(0.98f, 0.76f, 0.34f), new Color(0.42f, 0.66f, 0.62f) };
                case "Quay": return new[] { new Color(0.3f, 0.52f, 0.68f), new Color(0.78f, 0.34f, 0.26f), new Color(0.88f, 0.84f, 0.72f) };
                case "Kiln": return new[] { new Color(0.74f, 0.3f, 0.18f), new Color(0.42f, 0.44f, 0.42f), new Color(0.86f, 0.6f, 0.24f) };
                case "Grim": return new[] { new Color(0.42f, 0.3f, 0.5f), new Color(0.36f, 0.4f, 0.44f), new Color(0.5f, 0.24f, 0.28f) };
                case "Lodge": return new[] { new Color(0.34f, 0.52f, 0.34f), new Color(0.7f, 0.34f, 0.24f), new Color(0.82f, 0.66f, 0.34f) };
                case "Front": return new[] { new Color(0.7f, 0.26f, 0.2f), new Color(0.26f, 0.44f, 0.5f), new Color(0.84f, 0.62f, 0.28f) };
                case "Pueblo": return new[] { new Color(0.24f, 0.6f, 0.62f), new Color(0.82f, 0.36f, 0.24f), new Color(0.92f, 0.68f, 0.3f) };
                case "Rust": return new[] { new Color(0.75f, 0.18f, 0.2f), new Color(0.2f, 0.5f, 0.45f), new Color(0.8f, 0.6f, 0.2f) };
                default: return new[] { new Color(0.32f, 0.48f, 0.62f), new Color(0.66f, 0.26f, 0.24f), Color.Lerp(new Color(0.4f, 0.56f, 0.38f), a, 0.15f) };
            }
        }

        private static object[] HouseSlots(HouseMats m, int wall, int paint, int neon)
        {
            return new object[]
            {
                "Wall", m.wall[wall % m.wall.Length], "Roof", m.roof, "Trim", m.trim, "Stone", m.stone,
                "Glass", m.glass, "Paint", m.paint[paint % m.paint.Length], "Neon", new Tint(UnderNeon[(neon % UnderNeon.Length + UnderNeon.Length) % UnderNeon.Length], 0.35f),
            };
        }

        private static string KitPiece(string kit, char part, int count, float pick)
        {
            string name = kit + "_" + part;
            return count <= 1 ? name : name + Mathf.Min(count - 1, Mathf.FloorToInt(pick * count));
        }

        // ------------------------------------------------------------------ a street's houses

        /// <summary>A block of '#' cells as house modules: how many each way, how many storeys each (or, for rock, how tall).</summary>
        private class HouseMass
        {
            public RectInt rect;
            public Vector3 centre;
            public int nx, nz;
            public float mx, mz;             // a module's size
            public float[,] top;             // how tall each module's walls are
            public int[,] uppers;
            public Vector2Int front;
            public float shortest, tallest;
            public HouseMats mats;
            public int index;
        }

        private static readonly Dictionary<Vector2Int, HouseMass> _houseMasses = new Dictionary<Vector2Int, HouseMass>();

        /// <summary>Things on the houses' ground floors (zone-local), for the dressing: doors and windows to keep off.</summary>
        private static readonly List<Bounds> _frontThings = new List<Bounds>();
        private struct HouseSill { public Vector3 at, facing; }
        private static readonly Dictionary<Vector2Int, List<HouseSill>> _houseSills = new Dictionary<Vector2Int, List<HouseSill>>();

        /// <summary>Every block of buildings on a street (or in a town), each knowing its neighbours, so no wall is built that can't be seen.</summary>
        private static void Houses(Transform parent, ZoneGrid g, ZoneDefinition z, List<RectInt> rects)
        {
            HouseMats mats = HouseMatsFor(z);
            _houseMasses.Clear();
            var all = new List<HouseMass>();
            for (int i = 0; i < rects.Count; i++) all.Add(MeasureHouse(g, z, rects[i], i, mats));
            foreach (var h in all) RaiseHouse(parent, g, h);
        }

        /// <summary>A single building on its own cells (a shop), in the street's style but its own colours.</summary>
        private static void LoneHouse(Transform parent, ZoneGrid g, ZoneDefinition z, RectInt r, int index, HouseMats mats)
        {
            RaiseHouse(parent, g, MeasureHouse(g, z, r, index, mats));
        }

        private static HouseMass MeasureHouse(ZoneGrid g, ZoneDefinition z, RectInt r, int index, HouseMats mats)
        {
            float cs = g.cell, sx = r.width * cs, sz = r.height * cs;
            bool edge = r.xMin == 0 || r.yMin == 0 || r.xMax == g.width || r.yMax == g.height;
            float hash = g.Hash(r.xMin, r.yMin, 1);
            var h = new HouseMass { rect = r, centre = RectCenter(g, r), mats = mats, index = index, front = g.FrontSide(r) };
            h.nx = Mathf.Max(1, Mathf.RoundToInt(sx / HouseModule));
            h.nz = Mathf.Max(1, Mathf.RoundToInt(sz / HouseModule));
            h.mx = sx / h.nx;
            h.mz = sz / h.nz;
            h.top = new float[h.nx, h.nz];
            h.uppers = new int[h.nx, h.nz];
            int floors;
            switch (mats.kit)
            {
                case "Front": floors = (hash > 0.35f ? 1 : 0) + (edge ? 1 : 0); break;
                case "Pueblo": floors = hash > 0.6f ? 1 : 0; break;
                case "Rust": floors = 1 + (hash > 0.4f ? 1 : 0) + (edge ? 1 : 0); break;
                default: floors = Mathf.Clamp(Mathf.RoundToInt((Mathf.Lerp(z.buildingHeight.x, z.buildingHeight.y, hash) + (edge ? 4f : 0f) - 5f) / HouseUpper), 0, 4); break;
            }
            h.shortest = float.MaxValue;
            for (int j = 0; j < h.nz; j++)
                for (int i = 0; i < h.nx; i++)
                {
                    float roll = g.Hash(r.xMin * 5 + i, r.yMin * 5 + j, 21);
                    if (mats.kit == "Crag") h.top[i, j] = 8f + roll * 5f + (edge ? 6f : 0f);
                    else
                    {
                        // A cluster of houses, not a block: some a storey taller than the rest, some a storey less.
                        int f = floors;
                        if (h.nx * h.nz > 1 && mats.kit != "Front") f += roll < 0.28f ? -1 : roll > 0.76f ? 1 : 0;
                        h.uppers[i, j] = Mathf.Max(0, f);
                        h.top[i, j] = HouseGround + h.uppers[i, j] * HouseUpper;
                    }
                    h.shortest = Mathf.Min(h.shortest, h.top[i, j]);
                    h.tallest = Mathf.Max(h.tallest, h.top[i, j]);
                }
            for (int y = r.yMin; y < r.yMax; y++)
                for (int x = r.xMin; x < r.xMax; x++) _houseMasses[new Vector2Int(x, y)] = h;
            return h;
        }

        /// <summary>How high the houses stand at a spot in the zone, above 'floor' (0 where there are none).</summary>
        private static float HouseTopAt(ZoneGrid g, Vector3 p, float floor)
        {
            var cell = new Vector2Int(Mathf.FloorToInt(p.x / g.cell + g.width * 0.5f), Mathf.FloorToInt(g.height * 0.5f - p.z / g.cell));
            HouseMass h;
            if (!_houseMasses.TryGetValue(cell, out h)) return 0f;
            Vector3 q = p - h.centre;
            int i = Mathf.Clamp(Mathf.FloorToInt(q.x / h.mx + h.nx * 0.5f), 0, h.nx - 1), j = Mathf.Clamp(Mathf.FloorToInt(q.z / h.mz + h.nz * 0.5f), 0, h.nz - 1);
            return h.centre.y - floor + h.top[i, j];
        }

        private static void RaiseHouse(Transform parent, ZoneGrid g, HouseMass h)
        {
            HouseKit kit = HouseKits[h.mats.kit];
            RectInt r = h.rect;
            Vector3 front = h.front == Vector2Int.zero ? Vector3.zero : ZoneGrid.ToLocalDir(h.front);
            bool shops = kit.name == "Front" || kit.name == "Rust";
            NoteHouse(r, shops || kit.name == "Pueblo" ? h.front : Vector2Int.zero, h.shortest,
                h.front != Vector2Int.zero && kit.name == "Front" ? HousePorch : h.front != Vector2Int.zero && kit.name == "Rust" ? HouseShopfront
                : kit.name == "Crag" || kit.name == "Pueblo" || shops ? HousePlain : HouseWindows);

            Transform holder = Child(parent, "House", h.centre);
            var box = holder.gameObject.AddComponent<BoxCollider>();
            float tall = h.tallest + 2f;
            box.center = new Vector3(0f, tall / 2f, 0f);
            box.size = new Vector3(r.width * g.cell, tall, r.height * g.cell);

            int wall = g.Hash(r.xMin, r.yMin, 31) > 0.62f ? 1 : 0;
            int paint = Mathf.FloorToInt(g.Hash(r.xMin, r.yMin, 32) * 2.999f);
            int turn = g.Hash(r.xMin, r.yMin, 33) > 0.5f ? 1 : 0;
            for (int j = 0; j < h.nz; j++)
                for (int i = 0; i < h.nx; i++)
                {
                    Vector3 mid = new Vector3((i + 0.5f - h.nx * 0.5f) * h.mx, 0f, (j + 0.5f - h.nz * 0.5f) * h.mz);
                    object[] slots = HouseSlots(h.mats, wall + (kit.name != "Front" && g.Hash(r.xMin * 3 + i, r.yMin * 3 + j, 34) > 0.7f ? 1 : 0), paint, h.index + i + j);
                    foreach (Vector3 dir in new[] { Vector3.forward, Vector3.right, Vector3.back, Vector3.left })
                        HouseSide(holder, g, h, kit, i, j, mid, dir, dir == front, slots);
                    HouseRoof(holder, g, h, kit, i, j, mid, (i + j + turn) % 2, front, slots);
                }
        }

        /// <summary>One side of a module, from the top of whatever stands next to it up to its own.</summary>
        private static void HouseSide(Transform holder, ZoneGrid g, HouseMass h, HouseKit kit, int i, int j, Vector3 mid, Vector3 dir, bool front, object[] slots)
        {
            bool alongZ = Mathf.Abs(dir.x) > 0.5f;
            float width = alongZ ? h.mz : h.mx, deep = alongZ ? h.mx : h.mz;
            Vector3 across = Vector3.Cross(Vector3.up, dir), foot = mid + dir * (deep * 0.5f);
            float next = float.MaxValue;
            foreach (float t in new[] { -0.36f, 0f, 0.36f })
                next = Mathf.Min(next, HouseTopAt(g, h.centre + foot + dir * 0.4f + across * (t * width), h.centre.y));
            float top = h.top[i, j];
            if (next > top - 0.1f) return;

            Vector3 ahead = h.centre + foot + dir * (g.cell * 0.5f);
            int cx = Mathf.FloorToInt(ahead.x / g.cell + g.width * 0.5f), cy = Mathf.FloorToInt(g.height * 0.5f - ahead.z / g.cell);
            bool road = g.Walkable(cx, cy);
            int seed = Mathf.RoundToInt(dir.x * 3f + dir.z);
            float a = g.Hash(cx, cy, 40 + seed), b = g.Hash(cx, cy, 50 + seed);
            // The sides that look out on a road, and some that look over a pond or a wood, have the doors and windows.
            bool faced = front || road && !(kit.name == "Front" || kit.name == "Rust") || !road && next <= 0f && a < 0.4f && kit.name != "Front" && kit.name != "Rust" && cx > 0 && cy > 0 && cx < g.width - 1 && cy < g.height - 1;
            Quaternion rot = Quaternion.LookRotation(dir);
            float s = width / HouseModule;
            var scale = new Vector3(s, 1f, Mathf.Min(1f, s));

            if (kit.name == "Crag")
            {
                string face = "Crag_G" + (road && a < 0.42f ? 2 : a < 0.7f ? 0 : 1);
                // (The props under a lintel are for a passage: 4.8 m of the face's 10 at its usual height.)
                HouseFace(holder, g, face, foot, rot, new Vector3(s, top / CragTall, Mathf.Min(1f, s)), h.centre, new Vector2Int(cx, cy), slots);
                return;
            }
            if (next < 1f)
            {
                string face = faced ? KitPiece(kit.name, 'G', kit.grounds, b) : kit.name + "_B";
                HouseFace(holder, g, face, foot, rot, scale, h.centre, new Vector2Int(cx, cy), slots);
            }
            for (int f = 0; f < h.uppers[i, j]; f++)
            {
                float y = HouseGround + f * HouseUpper;
                if (y + HouseUpper < next + 0.1f) continue;
                bool lit = faced && (kit.name == "Rust" || g.Hash(cx, cy, 60 + seed + f * 7) < 0.82f);
                string piece = lit ? KitPiece(kit.name, 'U', kit.uppers, g.Hash(cx, cy, 70 + seed + f * 7)) : kit.name + "_C";
                Model(holder, "Town/" + piece, foot + Vector3.up * y, rot, scale, slots).name = "HouseFace";
            }
            if (front && kit.name == "Front")
                Model(holder, "Town/" + KitPiece("Front", 'F', 4, g.Hash(cx, cy, 81)), foot + Vector3.up * top, rot, scale, slots).name = "HouseFace";
            if (front && kit.name == "Rust")
            {
                // A brass riser up one corner, and over the street a neon blade.
                float side = a > 0.5f ? 1f : -1f;
                if (i + j == 0) Model(holder, "Town/Rust_Pipe", foot + across * (side * (width * 0.5f - 0.35f)), rot, new Vector3(1f, HouseGround / 4f, 1f), slots);
                if (b > 0.35f && h.uppers[i, j] > 0)
                    Model(holder, "Town/Rust_Sign", foot + dir * 1.2f + across * (-side * (width * 0.5f - 1f)) + Vector3.up * (HouseGround + 2.1f), rot, Vector3.one, slots);
            }
        }

        /// <summary>Hangs a ground floor on a wall and notes its doors and windows for the dressing.</summary>
        private static void HouseFace(Transform holder, ZoneGrid g, string piece, Vector3 foot, Quaternion rot, Vector3 scale, Vector3 centre, Vector2Int street, object[] slots)
        {
            Model(holder, "Town/" + piece, foot, rot, scale, slots).name = "HouseFace";
            float[] things;
            if (!HouseFronts.TryGetValue(piece, out things)) return;
            for (int k = 0; k + 4 < things.Length; k += 5)
            {
                bool door = things[k + 4] == 1f;
                Vector3 at = centre + foot + rot * new Vector3(things[k] * scale.x, 0f, door ? 0.7f : 0f);
                Vector3 half = rot * new Vector3(things[k + 1] * scale.x, 0f, door ? 0.8f : 0.06f);
                float y0 = things[k + 2], y1 = things[k + 3];
                _frontThings.Add(new Bounds(at + Vector3.up * ((y0 + y1) * 0.5f), new Vector3(Mathf.Abs(half.x) * 2f, y1 - y0, Mathf.Abs(half.z) * 2f)));
                if (things[k + 4] != 2f) continue;
                List<HouseSill> sills;
                if (!_houseSills.TryGetValue(street, out sills)) _houseSills[street] = sills = new List<HouseSill>();
                sills.Add(new HouseSill { at = at + Vector3.up * y0, facing = rot * Vector3.forward });
            }
        }

        private static void HouseRoof(Transform holder, ZoneGrid g, HouseMass h, HouseKit kit, int i, int j, Vector3 mid, int turn, Vector3 front, object[] slots)
        {
            float pick = g.Hash(h.rect.xMin * 7 + i, h.rect.yMin * 7 + j, 22);
            string piece = KitPiece(kit.name, 'R', kit.roofs, pick);
            // In the middle of a Bigdig block (no road beside it) most roofs are plain plate.
            if (kit.name == "Rust" && pick * 13f % 1f < 0.8f)
            {
                bool seen = false;
                foreach (Vector3 dir in new[] { Vector3.forward, Vector3.right, Vector3.back, Vector3.left })
                {
                    Vector3 p = h.centre + mid + Vector3.Scale(dir, new Vector3(h.mx, 0f, h.mz)) * 0.8f;
                    if (g.Walkable(Mathf.FloorToInt(p.x / g.cell + g.width * 0.5f), Mathf.FloorToInt(g.height * 0.5f - p.z / g.cell))) seen = true;
                }
                if (!seen) piece = "Rust_P";
            }
            // Behind a false front the ridge runs back from the street; elsewhere every second roof is turned across its neighbours.
            if (kit.name == "Front") turn = Mathf.Abs(front.x) > 0.5f ? 1 : 0;
            int flip = kit.name == "Crag" || kit.name == "Rust" || kit.name == "Pueblo" || kit.name == "Grim" ? Mathf.FloorToInt(pick * 97f) % 4 : turn + 2 * (Mathf.FloorToInt(pick * 97f) % 2);
            bool across = flip % 2 == 1;
            float wx = (across ? h.mz : h.mx) / HouseModule, wz = (across ? h.mx : h.mz) / HouseModule;
            var scale = new Vector3(wx, Mathf.Min(wx, wz), wz);
            Quaternion rot = Quaternion.Euler(0f, flip * 90f, 0f);
            Vector3 at = mid + Vector3.up * h.top[i, j];
            Model(holder, "Town/" + piece, at, rot, scale, slots).name = "HouseRoof";
            int n = piece[piece.Length - 1] - '0';   // (a plain roof, Rust_P, has nothing on it)
            if (kit.smoke == null || n < 0 || n > 9 || n >= kit.smoke.Length || kit.smoke[n] == null) return;
            float[] c = kit.smoke[n];
            Vector3 puff = h.centre + at + rot * Vector3.Scale(new Vector3(c[0], c[1], c[2]), scale);
            if (kit.name == "Rust" || kit.name == "Kiln") _stackTops.Add(puff);
            if (kit.name != "Rust") _chimneyTops.Add(puff);
        }

        // ------------------------------------------------------------------ a house on its own, past the map's edge

        /// <summary>
        /// A free-standing house for scenery (no collider): one module of a kit, w by d, 'uppers' storeys over the ground
        /// floor, its front facing 'face'. The back is left out: nobody sees it.
        /// </summary>
        private static void SceneryHouse(Transform holder, HouseMats m, Vector3 p, Quaternion face, float w, float d, int uppers, System.Random rng, bool back = false)
        {
            HouseKit kit = HouseKits[m.kit];
            Transform house = Child(holder, "BackHouse", p);
            house.localRotation = face;
            object[] slots = HouseSlots(m, rng.Next(2), rng.Next(3), rng.Next(6));
            for (int side = 0; side < (back ? 4 : 3); side++)
            {
                float yaw = side == 0 ? 0f : side == 1 ? 90f : side == 2 ? -90f : 180f;
                Quaternion rot = Quaternion.Euler(0f, yaw, 0f);
                float width = side == 0 || side == 3 ? w : d, deep = side == 0 || side == 3 ? d : w;
                Vector3 foot = rot * new Vector3(0f, 0f, deep * 0.5f);
                var scale = new Vector3(width / HouseModule, 1f, 1f);
                if (kit.name == "Crag") { Model(house, "Town/Crag_G" + rng.Next(2), foot, rot, new Vector3(scale.x, (HouseGround + uppers * HouseUpper) / CragTall, 1f), slots); continue; }
                Model(house, "Town/" + (side == 0 ? KitPiece(kit.name, 'G', kit.grounds, (float)rng.NextDouble()) : kit.name + "_B"), foot, rot, scale, slots);
                for (int f = 0; f < uppers; f++)
                    Model(house, "Town/" + (side == 0 || rng.NextDouble() < 0.3 && kit.name != "Rust" ? KitPiece(kit.name, 'U', kit.uppers, (float)rng.NextDouble()) : kit.name + "_C"),
                        foot + Vector3.up * (HouseGround + f * HouseUpper), rot, scale, slots);
                if (side == 0 && kit.name == "Front") Model(house, "Town/Front_F" + rng.Next(4), foot + Vector3.up * (HouseGround + uppers * HouseUpper), rot, scale, slots);
            }
            bool turned = kit.name != "Front" && rng.NextDouble() < 0.5;
            float wx = (turned ? d : w) / HouseModule, wz = (turned ? w : d) / HouseModule;
            Model(house, "Town/" + KitPiece(kit.name, 'R', kit.roofs, (float)rng.NextDouble()), Vector3.up * (HouseGround + uppers * HouseUpper), Quaternion.Euler(0f, turned ? 90f : 0f, 0f),
                new Vector3(wx, Mathf.Min(wx, wz), wz), slots);
        }
    }
}
