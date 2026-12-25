using System.Collections.Generic;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The lower city: what fills the chasm round World 3's town and its boroughs, so that over every edge, and out of every
    /// window on Bigdig's rim, there's more of the place. Hills of shacks, terrace on terrace, each with a goblin machine on
    /// top (Models/Chasm; Tools/blender/props_chasm.py): the whole thing near the streets, and further off the same for a sixth
    /// of the triangles, lower and lower into the haze. More shacks hang on the cliffs, and there's goo between.
    /// Past it all is the painted cavern (WizardsVRCSceneBuilder.CaveSky.cs), whose foot goes into mist where the chasm meets
    /// it: there's no wall or roof out there, or nobody could see the sky.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>A cliff that shacks can hang on: the outline of a borough's shelf and how high its top is (world space).</summary>
        private class CityCliff { public Vector2[] outline; public float top; }

        private static readonly List<CityCliff> _cityCliffs = new List<CityCliff>();

        /// <summary>One of the ways a hill of shacks is coloured (they share their materials, so there aren't many to draw).</summary>
        private static object[] CityWear(int k)
        {
            k = ((k % 4) + 4) % 4;
            Material Tile(string name, string tex, string tint, float metres)
            {
                Color c;
                ColorUtility.TryParseHtmlString(tint, out c);
                return PsxTexMat("City_" + name, c, TileTexture("Assets/WizardsVRC/Textures/Hub/" + tex + ".png"), metres);
            }
            Material rock = Tile("Rock", "VeinRock", "#b8a8c8", 9f), tin = Tile("Tin", "PatchTin", "#c0a898", 4f), iron = Tile("Iron", "Rivet", "#9c9cb4", 3f),
                deck = Tile("Deck", "Decking", "#c89c84", 2.8f), rust = Tile("Rust", "Rivet", "#d8b89c", 3f), brick = Tile("Brick", "SootBrick", "#ffd8c8", 3f),
                copper = Tile("Copper", "CopperShingle", "#ffffff", 2.8f);
            Material wall = k == 1 ? Tile("Teal", "Rivet", "#3f9a90", 2.4f) : k == 2 ? Tile("Plum", "Rivet", "#8a4a80", 2.4f) : k == 3 ? Tile("Mustard", "Rivet", "#d89a38", 2.4f) : rust;
            Color green = new Color(0.44f, 1f, 0.44f), aqua = new Color(0.25f, 0.94f, 0.88f), pink = new Color(1f, 0.31f, 0.69f), amber = new Color(1f, 0.56f, 0.25f);
            return new object[]
            {
                "Rock", rock, "Plate", tin, "Under", tin, "Plate2", iron, "Brick", brick, "Deck", deck,
                "Wall", wall, "Wall2", k == 2 ? rust : brick, "Roof", k == 1 ? iron : k == 3 ? tin : copper, "Copper", k == 0 ? tin : k == 2 ? iron : copper,
                "Glow", new Tint(new Color(1f, 0.82f, 0.44f), 1f), "Neon", new Tint(k % 2 == 0 ? aqua : green, 1f), "Neon2", new Tint(k == 0 || k == 3 ? pink : amber, 1f),
                "Paint", new Tint(k < 2 ? new Color(0.78f, 0.29f, 0.23f) : new Color(0.25f, 0.60f, 0.56f)),
            };
        }

        private static float DistToRect(UnityEngine.Rect r, Vector2 p)
        {
            return new Vector2(Mathf.Max(0f, Mathf.Max(r.xMin - p.x, p.x - r.xMax)), Mathf.Max(0f, Mathf.Max(r.yMin - p.y, p.y - r.yMax))).magnitude;
        }

        /// <summary>
        /// Fills the chasm, on its floor (y 0 under 'root'), out to 'reach' from the middle: 'keep' are the places it goes round, 'ridges'
        /// the rock between them (from here to there, each at its tunnel's height), 'street' how far above the floor people are.
        /// ('mountain': which of the places is a mountain with sloping sides, that hills can stand right up against.)
        /// </summary>
        private static void LowerCity(Transform root, List<UnityEngine.Rect> keep, List<Vector3[]> ridges, Vector2 reach, float street, System.Random rng, int mountain = -1)
        {
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            Transform city = Child(root, "LowerCity", Vector3.zero);
            Material goo = PMat("SludgeGlow", new Color(0.35f, 0.85f, 0.25f), 1f, new Color(0.3f, 0.9f, 0.2f));
            float Off(Vector2 p)             // (how far from the nearest ridge's middle)
            {
                float d = float.MaxValue;
                if (ridges != null) foreach (var s in ridges) d = Mathf.Min(d, DistToSegment(p, new Vector2(s[0].x, s[0].z), new Vector2(s[1].x, s[1].z)));
                return d;
            }
            var wear = new object[4][];
            for (int k = 0; k < 4; k++) wear[k] = CityWear(k);
            var part = new Dictionary<Vector2Int, Transform>();
            Transform At(Vector2 p)          // (drawn a quarter at a time, so what's behind you isn't)
            {
                var key = new Vector2Int(Mathf.FloorToInt(p.x / 330f + 0.5f), Mathf.FloorToInt(p.y / 330f + 0.5f));
                Transform t;
                if (!part.TryGetValue(key, out t)) part[key] = t = Child(city, "Part" + key.x + "_" + key.y, Vector3.zero);
                return t;
            }

            const float step = 47f;
            int row = 0, whole = 0, rough = 0, fill = 0;
            var hills = new List<Vector3>();          // where they stand, and how wide
            for (float z = -reach.y; z <= reach.y; z += step * 0.87f, row++)
            {
                int col = 0;
                for (float x = -reach.x + row % 2 * step * 0.5f; x <= reach.x; x += step, col++)
                {
                    var p = new Vector2(x + Rr(-5f, 5f), z + Rr(-5f, 5f));
                    double roll = rng.NextDouble();
                    float wide = Rr(0.92f, 1.10f), tall = Rr(0.86f, 1.22f), turn = Rr(-35f, 35f), side = Rr(0f, 1f);
                    float d = float.MaxValue;
                    Vector2 near = Vector2.zero;
                    foreach (var r in keep)
                    {
                        float q = DistToRect(r, p);
                        if (q < d) { d = q; near = r.center; }
                    }
                    if (d < 27f || Off(p) < 36f) continue;
                    if (roll < 0.07)
                    {
                        Model(At(p), "Far/Pool" + col % 2, new Vector3(p.x, 0.1f, p.y), Quaternion.Euler(0f, turn * 5f, 0f), new Vector3(2.4f, 1f, 2.4f), "Top", goo);
                        continue;
                    }
                    // Whoever made each machine looks at the nearest street, or at the town in the middle of it all.
                    Vector2 to = (side < 0.6f ? near : Vector2.zero) - p;
                    bool close = d < 105f;
                    int kind = (col * 5 + row * 2) % 6;
                    tall *= street / 90f * Mathf.Lerp(1.1f, 0.62f, Mathf.InverseLerp(45f, 240f, d));
                    Model(At(p), close ? "Chasm/Heap" + kind : "Chasm/Mound" + kind % 4, new Vector3(p.x, 0f, p.y),
                        Quaternion.Euler(0f, Mathf.Atan2(to.x, to.y) * Mathf.Rad2Deg + turn, 0f), new Vector3(wide, tall, wide), wear[(col * 3 + row + kind) % 4]);
                    hills.Add(new Vector3(p.x, p.y, 22f * wide));
                    if (close) whole++; else rough++;
                }
            }

            // ---- smaller ones wherever there's room left between them: round the town, and in the lanes between two boroughs
            const float small = 27f;
            for (float z = -reach.y * 0.8f; z <= reach.y * 0.8f; z += small)
                for (float x = -reach.x * 0.8f; x <= reach.x * 0.8f; x += small)
                {
                    var p = new Vector2(x + Rr(-6f, 6f), z + Rr(-6f, 6f));
                    float size = Rr(0.56f, 0.72f), tall = Rr(0.80f, 1.30f), turn = Rr(-60f, 60f);
                    float d = float.MaxValue, room = float.MaxValue;
                    for (int i = 0; i < keep.Count; i++)
                    {
                        float q = DistToRect(keep[i], p);
                        d = Mathf.Min(d, q);
                        room = Mathf.Min(room, i == mountain ? q + 16f : q);
                    }
                    if (d > 70f || room < 24f * size + 5f || Off(p) < 24f * size + 13f) continue;
                    bool free = true;
                    foreach (var h in hills) if (new Vector2(h.x - p.x, h.y - p.y).magnitude < h.z + 20f * size) { free = false; break; }
                    if (!free) continue;
                    int kind = fill % 6;
                    hills.Add(new Vector3(p.x, p.y, 22f * size));
                    Model(At(p), "Chasm/Heap" + kind, new Vector3(p.x, 0f, p.y), Quaternion.Euler(0f, Mathf.Atan2(-p.x, -p.y) * Mathf.Rad2Deg + turn, 0f),
                        new Vector3(size, tall * street / 90f, size), wear[(fill * 3 + kind) % 4]);
                    fill++;
                }

            // ---- on the cliffs under the boroughs, and down the sides of the ridges between them
            int hung = 0;
            void Hang(Vector2 p, Vector2 outward, float top)
            {
                float y = top - Rr(15f, 46f), size = Rr(0.72f, 0.95f);
                if (y > 12f) Model(At(p), "Chasm/Cling" + hung * 3 % 4, new Vector3(p.x, y, p.y), Quaternion.LookRotation(new Vector3(outward.x, 0f, outward.y)), Vector3.one * size, wear[hung++ % 4]);
            }
            foreach (var cliff in _cityCliffs)
                for (int i = 0; i < cliff.outline.Length; i++)
                {
                    Vector2 a = cliff.outline[i], b = cliff.outline[(i + 1) % cliff.outline.Length], mid = (a + b) * 0.5f;
                    var from = new Vector2(root.position.x, root.position.z);
                    Vector2 n = new Vector2((b - a).y, -(b - a).x).normalized, middle = Vector2.zero;
                    foreach (var q in cliff.outline) middle += q / cliff.outline.Length;
                    if (Vector2.Dot(n, mid - middle) < 0f) n = -n;
                    float len = (b - a).magnitude;
                    for (float u = 15f; u < len - 12f; u += Rr(17f, 34f))
                    {
                        Vector2 p = Vector2.Lerp(a, b, u / len) - from;
                        if (Off(p) > 24f) Hang(p, n, cliff.top - root.position.y);
                    }
                }
            if (ridges != null) foreach (var s in ridges)
            {
                var along = new Vector2(s[1].x - s[0].x, s[1].z - s[0].z);
                var across = new Vector2(along.y, -along.x).normalized;
                for (int side = -1; side <= 1; side += 2)
                    for (float t = Rr(0.18f, 0.3f); t < 0.86f; t += Rr(18f, 30f) / Mathf.Max(20f, along.magnitude))
                    {
                        float arch = Mathf.Sin(t * Mathf.PI) * 6f;          // (OpenSpine's shape)
                        Vector3 mid = Vector3.Lerp(s[0], s[1], t);
                        Hang(new Vector2(mid.x, mid.z) + across * (side * (9.6f + arch * 0.5f)), across * side, mid.y + 11f + arch);
                    }
            }

            foreach (var t in city.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = true;
            foreach (var kv in part)
            {
                MergeRenderers(kv.Value, "LowerCityMesh");
                NoShadows(kv.Value.gameObject);
            }
            Debug.Log("[WizardsVRC World] The lower city: " + whole + " hills of shacks, " + fill + " smaller between, " + rough + " more far off, " + hung + " hanging on the cliffs, in " + part.Count + " parts.");
        }
    }
}
