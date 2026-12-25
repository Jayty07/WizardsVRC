using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// What you see past the edge of a street, matching how the skylines paint the world (WizardsVRCSceneBuilder.Sky.cs:
    /// every place is an isle in a sea). Each street now stands on a rocky island whose cliffs drop to a rolling sea, with
    /// the rest of its neighbourhood on the strip round the map: rooftops, chimneys and lamplit windows round a town, hills,
    /// trees and giant flowers round a garden, forest round a grove, crags and ruins round a keep, smokestacks and slag
    /// round the forges, warehouses round the docks, and moored boats, buoys and a lighthouse where it meets the water.
    /// Far islets dot the sea round every street and the castle. The land climbs away from each street in rock terraces,
    /// in three rows, so the neighbourhood shows over the roofs of the street's edge buildings and a skyline of tall shapes
    /// (towers, spires, smokestacks, giant trees, crags, sandstone spires) stands behind it. None of it is solid; each
    /// street's props are merged into one mesh per material.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const float BackdropMargin = 46f;

        /// <summary>
        /// The sides of a borough that stands in the open, from its top down to the chasm's floor: stretches of cliff (Models/Crag/Scarp0-2, 24 m
        /// along and 24 deep, their faces to -Z) set end to end round its outline and one under another; here and there an iron buttress, a pipe, somebody's hole.
        /// </summary>
        private static void Scarps(Transform root, Vector2[] outline, float top, float foot, Material rock, int seed)
        {
            var holder = Child(root, "Scarps", Vector3.zero);
            var middle = Vector2.zero;
            foreach (var p in outline) middle += p / outline.Length;
            int rows = Mathf.Max(1, Mathf.RoundToInt((top - foot) / 24f));
            var rng = new System.Random(seed * 7919);
            float deep = (top - foot) / rows;
            for (int i = 0; i < outline.Length; i++)
            {
                Vector2 a = outline[i], b = outline[(i + 1) % outline.Length], along = (b - a).normalized;
                var outward = new Vector3(along.y, 0f, -along.x);
                if (Vector2.Dot(new Vector2(outward.x, outward.z), (a + b) / 2f - middle) < 0f) outward = -outward;
                float length = (b - a).magnitude;
                int cells = Mathf.Max(1, Mathf.RoundToInt(length / 24f));
                for (int k = 0; k < cells; k++)
                {
                    Vector2 p = Vector2.Lerp(a, b, (k + 0.5f) / cells);
                    for (int r = 0; r < rows; r++)
                    {
                        double pick = rng.NextDouble();
                        Model(holder, "Crag/Scarp" + (pick < 0.6 ? 0 : pick < 0.82 ? 1 : 2), new Vector3(p.x, top - r * deep, p.y), Quaternion.LookRotation(-outward),
                            new Vector3(length / cells / 24f, deep / 24f, 1f), "Rock", rock, "Glow", new Tint(new Color(1f, 0.72f, 0.32f), 0.9f));
                    }
                }
            }
        }

        /// <summary>
        /// Which sides of a map meet the sea: north, east, south, west (map up = north). A side does when more than 30% of
        /// its outermost row or column is water; never in a desert, a mine, the undercity or an open world (no sea there).
        /// Past such a side there is no island: the map's own sea carries on to the horizon along the whole of it (OuterSea).
        /// </summary>
        private static bool[] SeaSides(ZoneGrid g, ZoneDefinition z)
        {
            var wet = new bool[4];
            if (IsDesert(z) || z.textureStyle == ZoneTextureStyle.Mine || z.textureStyle == ZoneTextureStyle.Undercity || InOpenWorld(z)) return wet;
            for (int side = 0; side < 4; side++)
            {
                int n = side % 2 == 0 ? g.width : g.height, water = 0;
                for (int i = 0; i < n; i++)
                    if (ZoneGrid.IsWater(g.At(side == 1 ? g.width - 1 : side == 3 ? 0 : i, side == 0 ? 0 : side == 2 ? g.height - 1 : i))) water++;
                wet[side] = water > n * 0.3f;
            }
            return wet;
        }

        /// <summary>The island, sea and scenery round a street (zone-local; the map is W x H centred on the origin).</summary>
        private static void BuildStreetBackdrop(Transform root, ZoneGrid g, ZoneDefinition z, float W, float H, float baseY, Vector3 mouth,
            Material bld, Material roof, Material leaves, Material trunk, Material glow)
        {
            var tm = TunnelMats(z);
            Material rock = tm[5];
            var rng = new System.Random(StableSeed(z.zoneKey) ^ 0x6b1d);
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            ZoneTextureStyle st = z.textureStyle;
            bool garden = IsGardenZone(g);
            // Dustwind: a mesa edge over desert flats instead of an island in the sea.
            bool desert = IsDesert(z) || st == ZoneTextureStyle.Mine;
            if (desert) garden = false;
            // Bigdig: a rock shelf over a chasm inside one great cavern (WizardsVRCSceneBuilder.Undercity.cs).
            bool under = st == ZoneTextureStyle.Undercity;
            if (under) garden = false;
            // In an open world: only the district's rock shelf, down to the shared chasm floor; the floor, the cavern and
            // the city between the districts are the open world's own (WizardsVRCSceneBuilder.OpenWorld.cs).
            bool open = InOpenWorld(z);

            // ---- which sides meet the water (a side with a lot of '~' on its edge has no land beyond it)
            bool[] wet = SeaSides(g, z);   // north, east, south, west (map up = north)
            float seaY = baseY - 22f;
            var surfaces = WaterSurfaces(g);
            float edgeWater = float.MaxValue;
            for (int side = 0; side < 4; side++)
            {
                int n = side % 2 == 0 ? g.width : g.height;
                for (int i = 0; i < n; i++)
                {
                    // The outermost row or column only: a canal inside the edge doesn't count.
                    int x = side == 1 ? g.width - 1 : side == 3 ? 0 : i;
                    int y = side == 0 ? 0 : side == 2 ? g.height - 1 : i;
                    float s;
                    if (ZoneGrid.IsWater(g.At(x, y)) && surfaces.TryGetValue(new Vector2Int(x, y), out s)) edgeWater = Mathf.Min(edgeWater, s);
                }
            }
            if (edgeWater < float.MaxValue) seaY = edgeWater - 0.08f;
            // The map's own sea level, which OuterSea carries on past its wet edges: boats and buoys out there float on it.
            float wetY = edgeWater < float.MaxValue ? edgeWater : seaY;
            // Never above the island's top (or it floods the street and the land round it); the map's own sea carries on
            // to the horizon at its level past the wet edges (OuterSea).
            seaY = Mathf.Min(seaY, baseY - GroundDrop - 0.3f - 0.5f);
            // ...and where the map has a sea of its own, well under that sea's bed (OuterSeaBed, 3 m down and half a metre
            // thick), swell and all: otherwise the island's sea shows through the map's as a second surface below it.
            if (edgeWater < float.MaxValue) seaY = Mathf.Min(seaY, wetY - 4.6f);
            if (under) seaY = baseY - 45f;   // the chasm floor, far below
            if (open) seaY = OpenFloorY(z) - root.position.y;

            // ---- the island: cliffs from the sea up to just under the map, reaching out past every dry side
            float margin0 = open ? OpenWorldShelfMargin : BackdropMargin;
            float hw = W / 2f, hh = H / 2f, mN = wet[0] ? 0f : margin0, mE = wet[1] ? 0f : margin0,
                  mS = wet[2] ? 0f : margin0, mW = wet[3] ? 0f : margin0;
            float c = 14f;
            var poly = new[]
            {
                new Vector2(-hw - mW + c, -hh - mS), new Vector2(hw + mE - c, -hh - mS), new Vector2(hw + mE, -hh - mS + c), new Vector2(hw + mE, hh + mN - c),
                new Vector2(hw + mE - c, hh + mN), new Vector2(-hw - mW + c, hh + mN), new Vector2(-hw - mW, hh + mN - c), new Vector2(-hw - mW, -hh - mS + c),
            };
            float top = baseY - GroundDrop - 0.3f;
            Material isleTop = under ? PsxTexMat(z.zoneKey + "_IsleSludge", z.groundColor, TileTexture(TerrainTexDir + "/Sludge.png"), 3f)
                : desert ? PsxTexMat(z.zoneKey + "_IsleSand", z.groundColor, TileTexture(TerrainTexDir + "/DesertSand.png"), 3f)
                : garden || st == ZoneTextureStyle.Forest
                ? PsxTexMat(z.zoneKey + "_IsleGrass", z.grassColor, TileTexture(TerrainTexDir + "/Grass.png"), 3f)
                : PsxTexMat(z.zoneKey + "_IsleGround", z.groundColor, TileTexture(TerrainTexDir + "/Dirt.png"), 3f);
            string key = z.zoneKey + "_" + Mathf.RoundToInt(W) + "x" + Mathf.RoundToInt(H) + "_" + Mathf.RoundToInt(seaY * 10f) + "_" + Mathf.RoundToInt(top * 10f) +
                         (wet[0] ? "n" : "") + (wet[1] ? "e" : "") + (wet[2] ? "s" : "") + (wet[3] ? "w" : "");
            if (under && open)
            {
                // (The lower city hangs shacks on it, once every borough's up.)
                var line = new Vector2[poly.Length];
                for (int i = 0; i < line.Length; i++) line[i] = poly[i] + new Vector2(root.position.x, root.position.z);
                _cityCliffs.Add(new CityCliff { outline = line, top = root.position.y + top });
            }
            if (under && open) Scarps(root, poly, top, seaY - 4f, rock, z.zoneKey.Length);
            else Shape(root, "IsleCliff", PrismMesh("PSX_Isle_" + key, poly, seaY - 4f, top - 0.2f), Vector3.zero, Vector3.one, rock, false, Quaternion.identity);
            Shape(root, "IsleTop", PrismMesh("PSX_IsleTop_" + key, poly, top - 0.2f, top), Vector3.zero, Vector3.one, isleTop, false, Quaternion.identity);
            Material sandFloor = PsxTexMat("DesertFloor", new Color(0.85f, 0.62f, 0.42f), TileTexture(TerrainTexDir + "/DesertSand.png"), 6f);
            if (open) { }
            else if (under) ChasmFloor(root, W, H, seaY, rng, z.zoneKey);
            else if (desert) Shape(root, "DesertFloor", GridMesh(8, 8, false), new Vector3(0, seaY, 0), new Vector3(W + 900f, 1f, H + 900f), sandFloor, false, Quaternion.identity);
            else
            {
                var sea = Shape(root, "Sea", GridMesh(64, 64, false), new Vector3(0, seaY, 0), new Vector3(W + 900f, 1f, H + 900f), PsxSwellMat(), false, Quaternion.identity);
                sea.isStatic = false;
            }

            var holder = Child(root, "Backdrop", Vector3.zero);
            HouseMats mats = HouseMatsFor(z);
            // Rocks along the foot of the cliffs.
            for (int i = 0; i < poly.Length; i++)
            {
                // Not along a side that meets the sea: there the island's edge is the map's edge, under the harbour, and
                // the rocks would poke up through the water by the quays. Edges 0, 2, 4, 6 are south, east, north and west;
                // the odd ones are the corners between them.
                bool sWet = wet[2], eWet = wet[1], nWet = wet[0], wWet = wet[3];
                bool onWet = i == 0 ? sWet : i == 1 ? sWet || eWet : i == 2 ? eWet : i == 3 ? eWet || nWet : i == 4 ? nWet : i == 5 ? nWet || wWet : i == 6 ? wWet : wWet || sWet;
                if (onWet) continue;
                Vector2 a = poly[i], b = poly[(i + 1) % poly.Length];
                float len = (b - a).magnitude;
                for (float t = 0.05f; t < 1f; t += 18f / Mathf.Max(18f, len))
                {
                    Vector2 p = Vector2.Lerp(a, b, t) * 1.02f;
                    RockAt(holder, new Vector3(p.x, seaY - 0.6f, p.y), new Vector3(Rr(5f, 10f), Rr(3f, 6f), Rr(5f, 10f)), rock, Rr(0, 360));
                }
            }

            // ---- the neighbourhood on the strip round the map, in rows along each dry side. The land climbs away from
            // the street: every piece stands on a rock terrace high enough that it shows over the roofs of the street's
            // edge buildings (a player in the street sees the near row over the roofs, and the rows behind it higher still).
            float roofline = Mathf.Max(8f, EdgeRoofline(g, z) - top);
            float[] rowOut = { 9f, 26f, 39f };
            float[] rowGapMin = { 9f, 9f, 20f }, rowGapMax = { 15f, 15f, 32f };
            // How high each row's tops reach above the island (times the roofline, plus metres): enough that, from about
            // 20 m into the street, each row shows over the edge roofs in front of it.
            float[] rowRise = { 1.5f, 2.2f, 2.8f }, rowPlus = { 4f, 8f, 10f };
            for (int side = 0; side < 4 && !open; side++)
            {
                if (wet[side]) continue;
                bool ns = side % 2 == 0;
                float len = (ns ? W : H) + BackdropMargin * 2f;
                Vector3 along = ns ? Vector3.right : Vector3.forward;
                Vector3 outward = side == 0 ? Vector3.forward : side == 1 ? Vector3.right : side == 2 ? Vector3.back : Vector3.left;
                float edge = ns ? hh : hw;
                float margin = side == 0 ? mN : side == 1 ? mE : side == 2 ? mS : mW;
                for (int row = 0; row < rowOut.Length; row++)
                {
                    for (float u = -len / 2f + 6f; u < len / 2f - 6f; u += Rr(rowGapMin[row], rowGapMax[row]))
                    {
                        Vector3 p = along * u + outward * (edge + rowOut[row] + Rr(-3f, 3f));
                        p.y = top;
                        if (NearTunnel(p, mouth)) continue;   // keep clear of the tunnel's mountain
                        if (p.x > hw + mE - 4f || p.x < -hw - mW + 4f || p.z > hh + mN - 4f || p.z < -hh - mS + 4f) continue;   // off the island
                        Quaternion face = Quaternion.LookRotation(-outward) * Quaternion.Euler(0, Rr(-12f, 12f), 0);
                        var piece = Child(holder, "Piece", Vector3.zero);
                        if (under)
                        {
                            if (row == 2) UndercitySkylineProp(piece, mats, p, rng, glow);
                            else UndercityBackdropProp(piece, mats, p, face, row > 0, rng, rock);
                        }
                        else if (row == 2) SkylineProp(piece, z, mats, p, rng, leaves, trunk, glow, rock);
                        else BackdropProp(piece, z, mats, p, face, row > 0, rng, leaves, trunk, glow, rock);
                        float target = (roofline * rowRise[row] + rowPlus[row]) * Rr(0.9f, 1.12f);
                        RaiseOnTerrace(holder, piece, root, p, target, outward, edge, margin, along, ns ? hw + mE : hh + mN, ns ? -hw - mW : -hh - mS,
                            rock, isleTop, rng);
                    }
                }
            }
            // Sea-facing sides: moored boats and buoys along the shore, and a lighthouse on a rock offshore.
            for (int side = 0; side < 4; side++)
            {
                if (!wet[side]) continue;
                bool ns = side % 2 == 0;
                Vector3 along = ns ? Vector3.right : Vector3.forward;
                Vector3 outward = side == 0 ? Vector3.forward : side == 1 ? Vector3.right : side == 2 ? Vector3.back : Vector3.left;
                float edge = ns ? hh : hw;
                float len = ns ? W : H;
                for (int k = 0; k < 5; k++)
                {
                    Vector3 p = along * Rr(-len * 0.45f, len * 0.45f) + outward * (edge + Rr(18f, 70f));
                    Boat(holder, new Vector3(p.x, wetY, p.z), Quaternion.Euler(0, Rr(0, 360), 0), rng, z.accentColor);
                }
                for (int k = 0; k < 6; k++)
                {
                    Vector3 p = along * Rr(-len * 0.5f, len * 0.5f) + outward * (edge + Rr(8f, 40f));
                    Buoy(holder, new Vector3(p.x, wetY, p.z), k % 2 == 0);
                }
                Vector3 lh = along * Rr(-len * 0.25f, len * 0.25f) + outward * (edge + 110f);
                Lighthouse(holder, new Vector3(lh.x, wetY, lh.z), rock);
            }
            // Far islets (buttes, out on the desert) all round, inside the draw distance.
            // (Tall enough that their tops clear the street's roofline too, from the desert floor far below.)
            if (open) { }
            else if (under)
            {
                Transform chasm = Child(root, "Chasm", new Vector3(0f, seaY, 0f));
                LowerCity(chasm, new List<UnityEngine.Rect> { new UnityEngine.Rect(-hw - mW, -hh - mS, W + mW + mE, H + mS + mN) }, null, new Vector2(hw + 330f, hh + 330f), top - seaY, rng);
            }
            else if (desert) DesertButtes(holder, Mathf.Max(hw, hh) + BackdropMargin + 60f, Mathf.Max(hw, hh) + BackdropMargin + 170f, seaY, 9, rng, rock, tm[6],
                top - seaY + roofline * 2.1f + 10f);
            // (Past a side that is on the sea they stand in the map's own sea, which runs out there at its own level: set
            // on the island's sea, metres lower, they were sunk to their treetops in it.)
            else Islets(holder, Vector3.zero, Mathf.Max(hw, hh) + BackdropMargin + 40f, Mathf.Max(hw, hh) + BackdropMargin + 150f, seaY, 7, rng, rock, leaves, trunk,
                spot => (wet[0] && spot.z > hh) || (wet[2] && spot.z < -hh) || (wet[1] && spot.x > hw) || (wet[3] && spot.x < -hw) ? wetY : seaY);

            foreach (var t in holder.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = true;
            MergeRenderers(holder, "BackdropMesh");
        }

        /// <summary>The height (zone-local) of the tallest roofs round the map's edge: what the backdrop has to show over.</summary>
        private static float EdgeRoofline(ZoneGrid g, ZoneDefinition z)
        {
            // As House() builds them: Dustwind's frontier buildings are 8-13 m and 6 m taller on the map's edge, the rest
            // the zone's buildingHeight and 4 m taller on the edge; then the roof ridge and chimneys.
            bool frontier = z.textureStyle == ZoneTextureStyle.Boomtown || z.textureStyle == ZoneTextureStyle.Desert || z.textureStyle == ZoneTextureStyle.Mine;
            // Bigdig's (UndercityHouse): a shopfront, an upper storey and a crooked top, with tanks and stacks on the roof.
            float house = frontier ? 8f + 5f + 6f + 2f : z.textureStyle == ZoneTextureStyle.Undercity ? z.buildingHeight.y * 0.55f + 2f + 9f + 5.3f + 3f
                : z.buildingHeight.y + 4f + 2.2f;
            float ground = float.MinValue;
            for (int x = 0; x < g.width; x++) ground = Mathf.Max(ground, Mathf.Max(g.Elevation(x, 0), g.Elevation(x, g.height - 1)));
            for (int y = 0; y < g.height; y++) ground = Mathf.Max(ground, Mathf.Max(g.Elevation(0, y), g.Elevation(g.width - 1, y)));
            return ground + house;
        }

        /// <summary>By the mouth of the tunnel home (its mountain stands there).</summary>
        private static bool NearTunnel(Vector3 p, Vector3 mouth) { return new Vector2(p.x - mouth.x, p.z - mouth.z).magnitude < 80f; }

        /// <summary>
        /// Lifts a backdrop piece (built at ground level under 'piece') so its top reaches 'target' metres above the island,
        /// and builds the rock terrace it stands on: a block of rock with a cap of the island's ground, boulders round its
        /// foot. The terrace keeps inside the island's strip (never over the map, never past the cliffs).
        /// </summary>
        private static void RaiseOnTerrace(Transform holder, Transform piece, Transform root, Vector3 p, float target, Vector3 outward, float edge,
            float margin, Vector3 along, float alongMax, float alongMin, Material rock, Material cap, System.Random rng)
        {
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            var rends = piece.GetComponentsInChildren<Renderer>();
            if (rends.Length == 0) return;
            Bounds b = rends[0].bounds;
            foreach (var r in rends) b.Encapsulate(r.bounds);
            Vector3 lo = b.min - root.position, hi = b.max - root.position;

            // First fit the piece into the strip between the map and the cliffs: slid outward off the map's edge, inward
            // off the cliff, along off the strip's ends. A wide piece (a hill) placed by its middle would otherwise hang
            // out over the street's edge roofs, or past its own terrace. One too big for the strip is left out.
            float o0 = Vector3.Dot(lo, outward), o1 = Vector3.Dot(hi, outward);
            float a0 = Vector3.Dot(lo, along), a1 = Vector3.Dot(hi, along);
            float oLo = Mathf.Min(o0, o1), oHi = Mathf.Max(o0, o1), aLo = Mathf.Min(a0, a1), aHi = Mathf.Max(a0, a1);
            float oFrom = edge + 0.6f, oTo = edge + margin - 0.6f, aFrom = alongMin + 0.6f, aTo = alongMax - 0.6f;
            if (oHi - oLo > oTo - oFrom || aHi - aLo > aTo - aFrom)
            {
                Object.DestroyImmediate(piece.gameObject);
                return;
            }
            float slideOut = oLo < oFrom ? oFrom - oLo : oHi > oTo ? oTo - oHi : 0f;
            float slideAlong = aLo < aFrom ? aFrom - aLo : aHi > aTo ? aTo - aHi : 0f;
            Vector3 slide = outward * slideOut + along * slideAlong;
            oLo += slideOut; oHi += slideOut; aLo += slideAlong; aHi += slideAlong;
            piece.localPosition = slide;

            float lift = Mathf.Clamp(target - (hi.y - p.y), 0f, 52f);
            if (lift < 1f) return;
            // The terrace's footprint: the piece's own, a little wider, kept inside the strip. No terrace, no lift: a
            // piece is never raised with nothing under it.
            float oMin = Mathf.Max(oLo - 1.2f, oFrom), oMax = Mathf.Min(oHi + 1.2f, oTo);
            float aMin = Mathf.Max(aLo - 1.2f, aFrom), aMax = Mathf.Min(aHi + 1.2f, aTo);
            if (oMax - oMin < 0.5f || aMax - aMin < 0.5f) return;
            piece.localPosition = slide + new Vector3(0f, lift, 0f);
            Vector3 centre = outward * ((oMin + oMax) / 2f) + along * ((aMin + aMax) / 2f);
            float wOut = oMax - oMin, wAlong = aMax - aMin;
            Vector3 size = new Vector3(Mathf.Abs(along.x) * wAlong + Mathf.Abs(outward.x) * wOut, 0f, Mathf.Abs(along.z) * wAlong + Mathf.Abs(outward.z) * wOut);
            float bottom = p.y - 1.5f, plinthTop = p.y + lift - 0.3f;
            RockTerrace(holder, centre, size, bottom, p.y + lift, outward, along, wOut, wAlong, rock, cap, rng);
        }

        /// <summary>Round the castle's island: islets, a lighthouse on a rock, boats under sail and buoys off the shore.</summary>
        private static void HubBackdrop(Transform root, float islandR, float seaY, Material rock, Material leaves, Material trunk, Color accent)
        {
            var rng = new System.Random(0x4ab);
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            var holder = Child(root, "HubBackdrop", Vector3.zero);
            Islets(holder, Vector3.zero, islandR + 60f, islandR + 150f, seaY, 9, rng, rock, leaves, trunk);
            Lighthouse(holder, Quaternion.Euler(0, 205f, 0) * new Vector3(0, 0, islandR + 95f) + new Vector3(0, seaY, 0), rock);
            for (int k = 0; k < 7; k++)
            {
                Vector3 p = Quaternion.Euler(0, Rr(0, 360f), 0) * new Vector3(0, 0, islandR + Rr(30f, 90f));
                Boat(holder, p + new Vector3(0, seaY, 0), Quaternion.Euler(0, Rr(0, 360f), 0), rng, accent);
            }
            for (int k = 0; k < 10; k++)
            {
                Vector3 p = Quaternion.Euler(0, k * 36f + Rr(0f, 20f), 0) * new Vector3(0, 0, islandR + Rr(22f, 40f));
                Buoy(holder, p + new Vector3(0, seaY, 0), k % 2 == 0);
            }
            foreach (var t in holder.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = true;
            MergeRenderers(holder, "HubBackdropMesh");
        }
    }
}
