using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// What grows, lies and stands on the land, all of it modelled (Tools/blender/props_land.py; Models/Land and Models/Far):
    ///   - trees, conifers, birches, saguaros, stalagmites and pipe stacks on a map's '^' cells;
    ///   - raised beds on its '=' cells: a hedge, a stone wall, pilings, brick, a corral fence, a rock ledge or riveted iron
    ///     round a bed of the street's own ground;
    ///   - street lamps, a design to each kind of street;
    ///   - past the map's edge: hills, crags, buttes, islets, towers, windmills, boats, cranes, cavern pillars.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        // ------------------------------------------------------------------ what grows

        private static Material BarkMat() { return PsxTexMat("Bark", new Color(0.5f, 0.3f, 0.16f), TileTexture(StreetTexDir + "/Bark.png"), 1.4f); }

        /// <summary>Something to bump into round a trunk: a capsule 'r' wide at a spot of the parent's.</summary>
        private static void TrunkCollider(Transform parent, Vector3 p, float r, float h)
        {
            var c = Child(parent, "Trunk", p).gameObject.AddComponent<CapsuleCollider>();
            c.radius = r;
            c.height = h;
            c.center = new Vector3(0f, h * 0.5f, 0f);
            c.gameObject.isStatic = true;
        }

        /// <summary>A broad-leaved tree (kind 0-4: oak, egg, parasol, three tiers, willow), about 6.5 m at s = 1.</summary>
        private static void TreeAt(Transform parent, Vector3 p, float s, int kind, float yaw, Material leaves, Material bark, bool solid)
        {
            Model(parent, "Land/Tree" + kind % 5, p, yaw, s, "Leaf", leaves, "Bark", bark);
            if (solid) TrunkCollider(parent, p, 0.42f * s, 3f * s);
        }

        private static void Conifer(Transform parent, Vector3 p, float s, Material needles, Material bark, float yaw = 0f)
        {
            int kind = Mathf.Abs(Mathf.RoundToInt(p.x * 3.1f + p.z * 1.7f)) % 7;
            Model(parent, "Land/Conifer" + (kind < 3 ? 0 : kind < 6 ? 1 : 2), p, yaw + p.x * 37f, s, "Needle", needles, "Bark", bark);
        }

        /// <summary>A street's tree on its map cell.</summary>
        private static void Tree(Transform parent, ZoneGrid g, Vector2Int cell, Material trunk, Material leaves)
        {
            float a = g.Hash(cell.x, cell.y, 4), b = g.Hash(cell.x, cell.y, 6);
            // Down at the keep they're all the leaning kind; elsewhere every sort.
            int kind = g.zone != null && g.zone.textureStyle == ZoneTextureStyle.Keep ? (b < 0.5f ? 0 : 4) : Mathf.FloorToInt(b * 4.999f);
            TreeAt(parent, g.Local(cell), 0.8f + a * 0.45f, kind, a * 997f % 360f, leaves, trunk, true);
        }

        /// <summary>A tree in the castle's grounds: one of its five leaf colours.</summary>
        private static void Tree(Transform root, Vector3 p, float s)
        {
            int leafIdx = _rng.Next(0, 10) < 7 ? _rng.Next(0, 3) : _rng.Next(3, 5);
            TreeAt(root, p, s, _rng.Next(0, 5), R(0f, 360f), PsxTexMat("Leaf" + leafIdx, LeafColors[leafIdx], TileTexture(StreetTexDir + "/Leaves.png"), 2.2f), BarkMat(), true);
        }

        private static void Conifer(Transform root, Vector3 p, float s)
        {
            Conifer(root, p, s, PsxTexMat("Pine", new Color(0.12f, 0.48f, 0.28f), TileTexture(StreetTexDir + "/Leaves.png"), 1.8f), BarkMat());
            TrunkCollider(root, p, 0.36f * s, 3f * s);
        }

        /// <summary>A saguaro: 'pick' (0..1) picks which and how it's turned.</summary>
        private static void Saguaro(Transform parent, Vector3 p, float s, float pick, Material skin, bool collider)
        {
            Color bloom = pick < 0.5f ? new Color(1f, 0.55f, 0.7f) : new Color(1f, 0.85f, 0.45f);
            Model(parent, "Land/Saguaro" + (pick < 0.45f ? 0 : pick < 0.8f ? 1 : 2), p, pick * 1777f % 360f, s, "Skin", skin, "Petal", bloom);
            if (collider) TrunkCollider(parent, p, 0.5f * s, 4f * s);
        }

        /// <summary>Where a Bigdig map has a tree: a stalagmite (sometimes with glowing mushrooms) or a stack of brass pipes.</summary>
        private static void UndercityTree(Transform parent, ZoneGrid g, Vector2Int cell, Material rock)
        {
            Vector3 p = g.Local(cell);
            float s = 0.8f + g.Hash(cell.x, cell.y, 4) * 0.6f, pick = g.Hash(cell.x, cell.y, 5);
            if (pick < 0.62f)
            {
                Model(parent, "Land/Stalagmite" + Mathf.FloorToInt(pick * 97f) % 3, p, Quaternion.Euler(0f, pick * 581f, 0f), new Vector3(s, s * (1f + pick * 0.7f), s), "Rock", rock);
                if (pick < 0.3f)
                {
                    Tint cap = new Tint(pick < 0.15f ? new Color(0.35f, 1f, 0.85f) : new Color(0.8f, 0.5f, 1f), 0.4f);
                    Model(parent, "Green/Shrooms" + Mathf.FloorToInt(pick * 31f) % 3, p + new Vector3(-0.9f, 0f, 1.1f) * s, pick * 900f, 1.8f * s, "Cap", cap);
                }
                TrunkCollider(parent, p, 1f * s, 4f);
            }
            else
            {
                Model(parent, "Land/PipeStack", p, pick * 1300f, s);
                TrunkCollider(parent, p, 0.95f, 3f);
            }
        }

        // ------------------------------------------------------------------ raised beds and low walls

        private static string BedKind(ZoneDefinition z)
        {
            switch (z.textureStyle)
            {
                case ZoneTextureStyle.Garden: case ZoneTextureStyle.Forest: return "Hedge";
                case ZoneTextureStyle.Docks: return "Pile";
                case ZoneTextureStyle.Forge: return "Brick";
                case ZoneTextureStyle.Boomtown: return "Fence";
                case ZoneTextureStyle.Desert: case ZoneTextureStyle.Mine: return "Ledge";
                case ZoneTextureStyle.Undercity: return "Iron";
                default: return "Stone";
            }
        }

        /// <summary>
        /// Every block of '=' cells: 1.4 m sides (left out where two blocks meet), a post on each outer corner, and the
        /// street's own ground heaped inside.
        /// </summary>
        private static void RaisedBeds(Transform parent, ZoneGrid g, ZoneDefinition z, string kind = null)
        {
            kind = kind ?? BedKind(z);
            string k = z.zoneKey;
            Material bld, roof, low, leaves, trunk;
            StreetMats(z, k, out bld, out roof, out low, out leaves, out trunk);
            HouseMats h = HouseMatsFor(z);
            Material lawn = MakeTerrainMats(z, k).lawn;
            Material hedge = kind == "Hedge" ? PsxTexMat(k + "_Hedge", z.lowWallColor, TileTexture(StreetTexDir + "/Hedge.png"), 1.6f) : low;
            object[] slots =
            {
                "Leaf", hedge, "Stone", kind == "Stone" ? low : h.stone, "Trim", h.trim, "Wall", low, "Rock", low, "Metal", low,
                "Top", lawn, "Neon", new Tint(UnderNeon[Mathf.Abs(z.height.GetHashCode()) % UnderNeon.Length], 0.35f),
            };
            float cs = g.cell;
            System.Func<int, int, bool> isBed = (x, y) => g.At(x, y) == '=';
            foreach (var r in Rects(g, ch => ch == '=', 6, 6))
            {
                Vector3 c = RectCenter(g, r);
                float w = r.width * cs, d = r.height * cs;
                var holder = Child(parent, "RaisedBed", c);
                holder.gameObject.isStatic = true;
                var box = holder.gameObject.AddComponent<BoxCollider>();
                box.center = new Vector3(0f, 0.7f, 0f);
                box.size = new Vector3(w, 1.4f, d);
                int tx = Mathf.Max(1, Mathf.RoundToInt(w / 12f)), tz = Mathf.Max(1, Mathf.RoundToInt(d / 12f));
                Model(holder, "Land/BedTop", new Vector3(0f, 1.33f, 0f), Quaternion.identity, new Vector3((w - 0.8f) / 8f, 1f, (d - 0.8f) / 8f), slots);
                foreach (var step in ZoneGrid.Dirs)
                {
                    Vector3 dir = ZoneGrid.ToLocalDir(step), across = Vector3.Cross(Vector3.up, dir);
                    bool alongZ = Mathf.Abs(dir.x) > 0.5f;
                    int cells = alongZ ? r.height : r.width;
                    float half = (alongZ ? w : d) * 0.5f;
                    int per = Mathf.Max(1, Mathf.RoundToInt(cs / 4f));
                    for (int i = 0; i < cells; i++)
                    {
                        int x = step.x > 0 ? r.xMax - 1 : step.x < 0 ? r.xMin : r.xMin + i, y = step.y > 0 ? r.yMax - 1 : step.y < 0 ? r.yMin : r.yMin + i;
                        if (isBed(x + step.x, y + step.y) && g.Level(x + step.x, y + step.y) == g.Level(x, y)) continue;
                        Vector3 mid = g.Local(x, y) - c + dir * (cs * 0.5f);
                        for (int n = 0; n < per; n++)
                        {
                            float t = ((n + 0.5f) / per - 0.5f) * cs;
                            Model(holder, "Land/Bed" + kind + (g.Hash(x * 3 + n, y * 3 + step.x, 15) < 0.68f ? 0 : 1), mid + across * t, Quaternion.LookRotation(dir),
                                new Vector3(cs / per / 4f, 1f, 1f), slots);
                        }
                        // A post where this side turns a corner.
                        var side = new Vector2Int(Mathf.RoundToInt(across.x), -Mathf.RoundToInt(across.z));
                        if (!isBed(x + side.x, y + side.y))
                            Model(holder, "Land/Bed" + kind + "_K", mid + across * (cs * 0.5f), Quaternion.LookRotation(dir), Vector3.one, slots);
                    }
                }
            }
        }

        // ------------------------------------------------------------------ street lamps

        /// <summary>A lamp of the street's own design at p, its arm reaching the way 'toward' points; its light is about 3.5 m up.</summary>
        private static void LampAt(Transform parent, ZoneDefinition z, HouseMats h, Vector3 p, Vector3 toward, Color light, bool solid)
        {
            string kit = z.isHub ? "Timber" : h.kit;
            Tint glow = new Tint(kit == "Grim" ? Color.Lerp(light, new Color(0.7f, 0.95f, 1f), 0.4f) : Color.Lerp(new Color(1f, 0.86f, 0.55f), light, 0.35f), 0.25f);
            int neon = Mathf.Abs(Mathf.RoundToInt(p.x + p.z * 3f)) % UnderNeon.Length;
            Model(parent, "Land/Lamp" + kit, p, Quaternion.LookRotation(Vector3.Cross(toward, Vector3.up)), Vector3.one, "Stone", h.stone, "Trim", h.trim, "Wall", h.wall[0], "Bark", BarkMat(),
                "Glow", glow, "Paint", h.paint[neon % 3], "Petal", h.paint[neon % 2], "Neon", new Tint(UnderNeon[neon], 0.4f));
            if (solid) TrunkCollider(parent, p, 0.2f, 3f);
        }

        /// <summary>Lamp posts along road cells that border buildings, away from ring plazas.</summary>
        private static void StreetLamps(Transform parent, ZoneGrid g, ZoneDefinition z, HashSet<Vector2Int> stairCells, HashSet<Vector2Int> skip = null)
        {
            if (z.lampDensity <= 0f) return;
            HouseMats h = HouseMatsFor(z);
            var rings = new List<Vector2Int>();
            foreach (char d in "123456789") rings.AddRange(g.Find(d));
            int count = 0;
            for (int y = 0; y < g.height && count < 150; y++)
                for (int x = 0; x < g.width && count < 150; x++)
                {
                    if (g.At(x, y) != '.' || g.Hash(x, y, 7) > z.lampDensity * 0.4f || stairCells.Contains(new Vector2Int(x, y))) continue;
                    if (skip != null && skip.Contains(new Vector2Int(x, y))) continue;   // a dungeon with its own look lights itself
                    bool nearRing = false;
                    foreach (var r in rings) if (Mathf.Abs(r.x - x) <= 2 && Mathf.Abs(r.y - y) <= 2) nearRing = true;
                    if (nearRing) continue;
                    foreach (var d in ZoneGrid.Dirs)
                    {
                        if (g.At(x + d.x, y + d.y) != '#') continue;
                        Vector3 dir = ZoneGrid.ToLocalDir(d);
                        // (Between two house modules, not in front of a door: a third of a cell along from its middle.)
                        Vector3 p = g.Local(x, y) + dir * (g.cell * 0.4f) + Vector3.Cross(Vector3.up, dir) * (g.cell * 0.46f);
                        LampAt(parent, z, h, p, -dir, z.accentColor, false);
                        _lampTops.Add(p + new Vector3(0, 3.6f, 0) - dir * 0.7f);
                        count++;
                        break;
                    }
                }
        }

        // ------------------------------------------------------------------ past the map: rock and hills

        /// <summary>A boulder 'size' metres each way, its foot a little in the ground.</summary>
        private static void RockAt(Transform holder, Vector3 p, Vector3 size, Material rock, float yaw)
        {
            Model(holder, "Far/Rock" + Mathf.Abs(Mathf.RoundToInt(yaw)) % 2, p - new Vector3(0f, size.y * 0.12f, 0f), Quaternion.Euler(0f, yaw, 0f), size, "Rock", rock);
        }

        private static void Crag(Transform holder, Vector3 p, float h, Material rock, System.Random rng)
        {
            float w = Mathf.Lerp(0.8f, 1.15f, (float)rng.NextDouble()) * Mathf.Lerp(h, 10f, 0.4f) / 10f;
            Model(holder, "Far/Crag" + rng.Next(3), p, Quaternion.Euler(0f, (float)rng.NextDouble() * 360f, 0f), new Vector3(w, h / 10f, w), "Rock", rock);
        }

        private static void Hill(Transform holder, Vector3 p, float w, float h, Material grass)
        {
            Model(holder, "Far/Hill" + Mathf.RoundToInt(w * 7f) % 2, p, Quaternion.Euler(0f, w * 47f, 0f), new Vector3(w / 10f, h * 0.75f / 4f, w / 10f), "Top", grass);
        }

        private static Material HillMat(Material leaves, float dim)
        {
            return PsxTexMat("BackdropHill_" + ColorUtility.ToHtmlStringRGB(leaves.color * dim), leaves.color * dim, TileTexture(TerrainTexDir + "/Grass.png"), 3f);
        }

        /// <summary>A desert butte or mesa: banded red rock with a flat top.</summary>
        private static void Butte(Transform holder, Vector3 p, float w, float h, Material rock, Material top, float yaw)
        {
            int kind = w > h * 0.9f ? (yaw < 180f ? 0 : 3) : yaw < 130f ? 1 : yaw < 260f ? 2 : 0;
            Model(holder, "Far/Butte" + kind, p, Quaternion.Euler(0f, yaw, 0f), new Vector3(w / 8f, h / 10f, w * 0.85f / 8f), "Rock", rock, "Top", top);
        }

        // ------------------------------------------------------------------ past the map: what people built

        private static Tint FarGlow(Material glow) { Color c = glow.color; c.a = 1f; return new Tint(Color.Lerp(new Color(1f, 0.86f, 0.55f), c, 0.3f), 0.2f); }

        private static void GiantFlower(Transform holder, Vector3 p, float h, Color accent, System.Random rng)
        {
            Color c = Color.Lerp(accent, rng.Next(2) == 0 ? new Color(1f, 0.55f, 0.7f) : new Color(1f, 0.85f, 0.4f), 0.35f);
            Model(holder, "Far/GiantFlower" + rng.Next(2), p, (float)rng.NextDouble() * 360f, h / 8f, "Petal", c);
        }

        private static void LanternTower(Transform holder, Vector3 p, float h, HouseMats m, Material glow, float yaw)
        {
            float s = h / 26f;
            Model(holder, "Far/LanternTower", p, Quaternion.Euler(0f, yaw, 0f), new Vector3(Mathf.Max(0.85f, s), s, Mathf.Max(0.85f, s)), "Wall", m.wall[0], "Trim", m.trim, "Roof", m.roof, "Glow", FarGlow(glow));
        }

        private static void Smokestack(Transform holder, Vector3 p, float h, Material wall)
        {
            Model(holder, "Far/Smokestack", p, Quaternion.Euler(0f, p.x * 31f, 0f), new Vector3(0.9f, h / 20f, 0.9f), "Wall", wall);
        }

        private static void RuinedTower(Transform holder, Vector3 p, float h, HouseMats m, float yaw)
        {
            Model(holder, "Far/RuinedTower", p, Quaternion.Euler(0f, yaw, 0f), new Vector3(1f, h / 12f, 1f), "Wall", m.wall[0], "Bark", BarkMat());
        }

        private static void Windmill(Transform holder, Vector3 p, Quaternion face)
        {
            Model(holder, "Far/Windmill", p, face, Vector3.one, "Trim", TimberMat(), "Paint", new Color(0.72f, 0.24f, 0.18f));
        }

        /// <summary>A wooden water tower on stilts, about 11 m.</summary>
        private static void WaterTower(Transform holder, Vector3 p, Material wood, Material roof, bool collider)
        {
            Model(holder, "Far/WaterTower", p, p.x * 53f, 1f, "Trim", wood, "Roof", roof);
            if (!collider) return;
            for (int k = 0; k < 6; k++) TrunkCollider(holder, p + Quaternion.Euler(0f, -k * 60f - 17f, 0f) * new Vector3(2.1f, 0f, 0f), 0.2f, 6f);
        }

        private static void Boat(Transform holder, Vector3 p, Quaternion rot, System.Random rng, Color accent)
        {
            Color[] trims = { accent, new Color(0.72f, 0.24f, 0.2f), new Color(0.25f, 0.45f, 0.62f) };
            Model(holder, "Far/SailBoat", p, rot, Vector3.one * Mathf.Lerp(0.85f, 1.25f, (float)rng.NextDouble()), "Paint", trims[rng.Next(3)]);
        }

        private static void Buoy(Transform holder, Vector3 p, bool red)
        {
            Model(holder, "Far/BuoySea", p, p.x * 71f, 1f, "Paint", red ? new Color(0.85f, 0.2f, 0.15f) : new Color(0.92f, 0.9f, 0.82f), "Glow", new Tint(new Color(1f, 0.9f, 0.55f), 0.4f));
        }

        private static void Lighthouse(Transform holder, Vector3 p, Material rock)
        {
            Model(holder, "Far/Lighthouse", p, 200f, 1f, "Rock", rock, "Paint", new Color(0.75f, 0.18f, 0.15f), "Glow", new Tint(new Color(1f, 0.92f, 0.6f), 0.6f));
        }

        /// <summary>Low islets scattered between two radii round 'centre': a rock with a grassy top and a tree or two.</summary>
        private static void Islets(Transform holder, Vector3 centre, float r0, float r1, float seaY, int count, System.Random rng, Material rock, Material leaves, Material trunk,
            System.Func<Vector3, float> seaAt = null)
        {
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            var grass = PsxTexMat("IsletTurf", new Color(0.35f, 0.55f, 0.3f), TileTexture(TerrainTexDir + "/Grass.png"), 3f);
            for (int k = 0; k < count; k++)
            {
                Vector3 p = centre + Quaternion.Euler(0, (k + Rr(0.1f, 0.9f)) / count * 360f, 0) * new Vector3(0, 0, Rr(r0, r1));
                p.y = seaAt != null ? seaAt(p) : seaY;      // (the sea's level where it stands, if that varies)
                float w = Rr(14f, 30f), h = Rr(4f, 9f);
                Quaternion rot = Quaternion.Euler(0, Rr(0, 360f), 0);
                Model(holder, "Far/Islet" + k % 2, p, rot, new Vector3(w / 10f, h / 4f, w * Rr(0.75f, 1f) / 10f), "Rock", rock, "Top", grass);
                int trees = rng.Next(0, 3);
                for (int t = 0; t < trees; t++)
                    TreeAt(holder, p + rot * new Vector3(Rr(-w * 0.09f, w * 0.09f), h * 0.93f, Rr(-w * 0.07f, w * 0.07f)), Rr(0.8f, 1.3f), rng.Next(5), Rr(0f, 360f), leaves, trunk, false);
            }
        }

        /// <summary>One piece of the neighbourhood for the street's style (back row: a little bigger and plainer).</summary>
        private static void BackdropProp(Transform holder, ZoneDefinition z, HouseMats m, Vector3 p, Quaternion face, bool back, System.Random rng, Material leaves, Material trunk, Material glow, Material rock)
        {
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            switch (z.textureStyle)
            {
                case ZoneTextureStyle.Garden:
                    if (rng.NextDouble() < 0.45) Hill(holder, p, Rr(14f, 26f), Rr(5f, 11f), HillMat(leaves, 0.9f));
                    if (rng.NextDouble() < 0.6) TreeAt(holder, p + new Vector3(Rr(-4f, 4f), 0, Rr(-4f, 4f)), Rr(1.1f, 1.9f), rng.Next(5), Rr(0f, 360f), leaves, trunk, false);
                    else GiantFlower(holder, p, Rr(4f, 9f), z.accentColor, rng);
                    return;
                case ZoneTextureStyle.Forest:
                    if (rng.NextDouble() < 0.35) Hill(holder, p, Rr(16f, 28f), Rr(6f, 12f), HillMat(leaves, 0.8f));
                    for (int k = 0; k < 3; k++) Conifer(holder, p + new Vector3(Rr(-5f, 5f), 0, Rr(-5f, 5f)), Rr(1.1f, 2f), leaves, trunk);
                    return;
                case ZoneTextureStyle.Keep:
                    if (rng.NextDouble() < 0.5) Crag(holder, p, Rr(8f, 22f), rock, rng);
                    else RuinedTower(holder, p, Rr(8f, 16f), m, Rr(0f, 360f));
                    return;
                case ZoneTextureStyle.Mine:
                    Butte(holder, p, Rr(6f, 14f), Rr(5f, 14f), rock, rock, Rr(0f, 360f));
                    return;
                case ZoneTextureStyle.Desert:
                case ZoneTextureStyle.Boomtown:
                {
                    Material sand = MakeTerrainMats(z, z.zoneKey).lawn;
                    double roll = rng.NextDouble();
                    if (roll < 0.25) Butte(holder, p, Rr(6f, 14f), Rr(5f, 14f), rock, sand, Rr(0f, 360f));
                    else if (roll < 0.55)
                        for (int k = 0; k < 3; k++) Saguaro(holder, p + new Vector3(Rr(-6f, 6f), 0, Rr(-6f, 6f)), Rr(0.8f, 1.4f), (float)rng.NextDouble(), leaves, false);
                    else if (roll < 0.68 && back) Windmill(holder, p, face);
                    else if (roll < 0.76) WaterTower(holder, p, TimberMat(), m.roof, false);
                    else SceneryHouse(holder, m, p, face, Rr(7f, 10f), Rr(7f, 9f), rng.Next(2), rng);
                    return;
                }
                default:
                {
                    // Town, docks and forges: houses (wider at the docks), a slag heap by a forge, now and then a lantern tower.
                    bool docks = z.textureStyle == ZoneTextureStyle.Docks;
                    float w = back ? Rr(8f, 11f) : Rr(7f, 10f);
                    SceneryHouse(holder, m, p, face, docks ? w * 1.25f : w, Rr(7f, 9f), Mathf.Max(0, (back ? rng.Next(1, 4) : rng.Next(0, 3)) - (docks ? 1 : 0)), rng);
                    if (z.textureStyle == ZoneTextureStyle.Forge && rng.NextDouble() < 0.3)
                        Crag(holder, p + face * new Vector3(Rr(-6f, 6f), 0, -8f), Rr(4f, 7f), PsxTexMat("Slag", new Color(0.24f, 0.2f, 0.2f), TileTexture(TerrainTexDir + "/MineRock.png"), 3f), rng);
                    if (back && rng.NextDouble() < 0.08) LanternTower(holder, p, 28f, m, glow, Rr(0f, 360f));
                    return;
                }
            }
        }

        /// <summary>
        /// The far row: the tall shapes that make the street's skyline over its rooftops (lantern towers and spires round a
        /// town, smokestacks round the forges, giant trees round a garden, great pines round a grove, crags and broken
        /// towers round a keep, sandstone spires round Dustwind).
        /// </summary>
        private static void SkylineProp(Transform holder, ZoneDefinition z, HouseMats m, Vector3 p, System.Random rng, Material leaves, Material trunk, Material glow, Material rock)
        {
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            switch (z.textureStyle)
            {
                case ZoneTextureStyle.Desert:
                case ZoneTextureStyle.Boomtown:
                case ZoneTextureStyle.Mine:
                    Butte(holder, p, Rr(8f, 14f), Rr(14f, 24f), rock, MakeTerrainMats(z, z.zoneKey).lawn, Rr(0f, 360f));
                    return;
                case ZoneTextureStyle.Garden:
                    if (rng.NextDouble() < 0.65) TreeAt(holder, p, Rr(2.4f, 3.2f), rng.Next(5), Rr(0f, 360f), leaves, trunk, false);
                    else GiantFlower(holder, p, Rr(12f, 18f), z.accentColor, rng);
                    return;
                case ZoneTextureStyle.Forest:
                    Conifer(holder, p, Rr(2.4f, 3.2f), leaves, trunk);
                    Conifer(holder, p + new Vector3(Rr(-6f, 6f), 0, Rr(-6f, 6f)), Rr(1.6f, 2.2f), leaves, trunk);
                    return;
                case ZoneTextureStyle.Keep:
                    if (rng.NextDouble() < 0.55) Crag(holder, p, Rr(18f, 28f), rock, rng);
                    else RuinedTower(holder, p, Rr(14f, 22f), m, Rr(0f, 360f));
                    return;
                case ZoneTextureStyle.Forge:
                {
                    SceneryHouse(holder, m, p, Quaternion.Euler(0, Rr(0f, 360f), 0), Rr(10f, 13f), Rr(8f, 10f), 1, rng, true);
                    int stacks = rng.Next(2, 4);
                    for (int k = 0; k < stacks; k++) Smokestack(holder, p + new Vector3(-5f + k * 5f, 0f, Rr(-7f, -5f)), Rr(15f, 23f), m.wall[k % 2]);
                    return;
                }
                default:
                    if (rng.NextDouble() < 0.5) LanternTower(holder, p, Rr(22f, 30f), m, glow, Rr(0f, 360f));
                    else SceneryHouse(holder, m, p, Quaternion.Euler(0, Rr(0f, 360f), 0), Rr(7f, 8.5f), Rr(7f, 8.5f), rng.Next(3, 6), rng, true);   // a tall townhouse
                    return;
            }
        }

        /// <summary>
        /// The rock terrace a piece of the neighbourhood stands on, from 'bottom' up to 'top' (its cap of the island's
        /// ground), with boulders round its foot on the far side and the ends (not toward the street, where they'd poke
        /// over the map).
        /// </summary>
        private static void RockTerrace(Transform holder, Vector3 centre, Vector3 size, float bottom, float top, Vector3 outward, Vector3 along, float wOut, float wAlong, Material rock, Material cap,
            System.Random rng)
        {
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            Model(holder, "Far/Terrace" + rng.Next(2), new Vector3(centre.x, bottom, centre.z), Quaternion.identity, new Vector3(size.x / 10.4f, (top - bottom) / 10f, size.z / 10.4f), "Rock", rock, "Top", cap);
            float lift = top - bottom;
            for (int k = 0; k < 3; k++)
            {
                Vector3 foot = centre + outward * (wOut * 0.5f) + along * (Rr(-0.5f, 0.5f) * wAlong);
                float bs = Mathf.Min(lift * 0.5f, 9f);
                RockAt(holder, new Vector3(foot.x, bottom + 1.2f, foot.z), new Vector3(Rr(0.7f, 1.2f) * bs * 1.4f, bs, Rr(0.7f, 1.2f) * bs), rock, Rr(0f, 360f));
            }
        }

        // ------------------------------------------------------------------ past the map: Bigdig

        /// <summary>A shanty tower for the neighbourhood: a stack of Bigdig's iron storeys, leaning, on w by d metres and about h tall.</summary>
        private static void ShantyStack(Transform holder, HouseMats m, Vector3 p, Quaternion face, float w, float d, float h, System.Random rng)
        {
            Transform lean = Child(holder, "Shanty", p);
            lean.localRotation = face * Quaternion.Euler(((float)rng.NextDouble() - 0.5f) * 3f, 0f, ((float)rng.NextDouble() - 0.5f) * 5f);
            int uppers = Mathf.Clamp(Mathf.RoundToInt((h - HouseGround) / HouseUpper), 1, 5);
            SceneryHouse(lean, m, Vector3.zero, Quaternion.identity, w, d, uppers, rng, true);
            if (rng.NextDouble() < 0.6)
                Model(lean, "Town/Rust_Sign", new Vector3((rng.Next(2) == 0 ? -1f : 1f) * w * 0.38f, HouseGround + 2f, d * 0.5f + 1.2f), Quaternion.identity, Vector3.one * 1.3f, HouseSlots(m, 0, 0, rng.Next(6)));
        }

        /// <summary>One piece of Bigdig's neighbourhood (rows 0 and 1 round the map).</summary>
        private static void UndercityBackdropProp(Transform holder, HouseMats m, Vector3 p, Quaternion face, bool back, System.Random rng, Material rock)
        {
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            ShantyStack(holder, m, p, face, back ? Rr(8f, 11f) : Rr(7f, 10f), Rr(7f, 9f), back ? Rr(14f, 22f) : Rr(9f, 16f), rng);
            if (rng.NextDouble() < 0.25)
                Model(holder, "Land/Stalagmite" + rng.Next(3), p + face * new Vector3(Rr(-6f, 6f), 0, -8f), Quaternion.Euler(0f, Rr(0f, 360f), 0f), new Vector3(1.6f, Rr(1.6f, 2.8f), 1.6f), "Rock", rock);
        }

        /// <summary>The far row: Bigdig's skyline of smokestacks, cranes, gear towers and neon billboards.</summary>
        private static void UndercitySkylineProp(Transform holder, HouseMats m, Vector3 p, System.Random rng, Material glow)
        {
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            Quaternion rot = Quaternion.Euler(0, Rr(0f, 360f), 0);
            double roll = rng.NextDouble();
            if (roll < 0.3)
            {
                ShantyStack(holder, m, p, rot, Rr(10f, 13f), Rr(8f, 10f), 11f, rng);
                int stacks = rng.Next(2, 5);
                for (int k = 0; k < stacks; k++) Smokestack(holder, p + rot * new Vector3(-6f + k * 4f, 0, -8f), Rr(18f, 30f), m.roof);
            }
            else if (roll < 0.5)
                Model(holder, "Far/Crane", p, rot, Vector3.one * Rr(0.95f, 1.25f), "Wall", m.wall[0], "Roof", m.roof, "Metal", m.roof, "Trim", m.trim, "Glow", FarGlow(glow));
            else if (roll < 0.7)
                Model(holder, "Far/GearTower", p, rot, Vector3.one * Rr(0.85f, 1.15f), "Wall", m.wall[0], "Roof", m.roof, "Glow", FarGlow(glow));
            else
            {
                float h = Rr(14f, 24f), w = Rr(8f, 11f);
                ShantyStack(holder, m, p, rot, w, Rr(7f, 9f), h, rng);
                Model(holder, "Far/Billboard", p + rot * new Vector3(0f, 0f, -6f), rot, new Vector3(1.1f, (h + 11f) / 9f, 1f), "Metal", m.roof, "Neon", new Tint(UnderNeon[rng.Next(6)], 0.5f), "Glow", FarGlow(glow));
            }
        }

        /// <summary>One link of the brass mains round the cavern's walls, from a to b.</summary>
        private static void BrassMain(Transform holder, Vector3 a, Vector3 b, Material brass, Material iron, bool flange)
        {
            Vector3 along = b - a;
            Model(holder, "Far/Main", a, Quaternion.LookRotation(along.normalized), new Vector3(1f, 1f, (along.magnitude + 0.6f) / 10f), "Metal", iron, "Wall", brass);
            if (flange) Model(holder, "Far/MainFlange", a, Quaternion.LookRotation(along.normalized), Vector3.one, "Metal", iron);
        }
    }
}
