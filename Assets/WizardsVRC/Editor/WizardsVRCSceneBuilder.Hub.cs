using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;
using UnityEngine.UI;
using VRC.Udon;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// What the hubs' own builders share (HubStarfall.cs, HubArchrock.cs, HubBigdig.cs lay out and furnish each hub): the plan
    /// of the first hub, its tunnels out to the streets, and its people, quest things, duelling circles and orbs, put in once
    /// the quest system exists. And the landmarks painted on a street's map: shops, stalls, towers, fountains, depots.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>A tunnel in the hub that leads to a street zone; the street pass builds the other end and links them.</summary>
        private class HubGate
        {
            public ZoneLandmark landmark;
            public TunnelEnd tunnel;
            public TunnelGate gate;
            /// <summary>Just outside the tunnel's mouth, facing the castle (guide arrows).</summary>
            public Transform front;
        }

        /// <summary>A health or mana orb to build once the player state exists.</summary>
        private class HubOrb
        {
            public Vector3 pos;
            public Vector2Int cell;
            public bool mana;
            /// <summary>The round it drifts, if it's been given one (a street laid out on paper).</summary>
            public List<Vector3> route;
        }

        /// <summary>Orb landmarks painted in the street being built (each becomes a wandering orb starting there).</summary>
        private static readonly List<HubOrb> _zoneOrbSeeds = new List<HubOrb>();

        /// <summary>Where the hub's fixed pieces go (its builder puts each where its paper has it: HubStarfall.cs).</summary>
        private class HubLayout
        {
            public ZoneDefinition zone;
            public ZoneGrid grid;
            public Transform root;
            public Transform spawn;
            public Vector3 spawnPos = new Vector3(0, 0.15f, 0);
            public float spawnYaw;
            public Vector3 canvasPos = new Vector3(-4f, 1.6f, 4f);
            public Quaternion canvasRot = Quaternion.Euler(0, 180f, 0);
            public Vector3 pedestalPos = new Vector3(2.5f, 0f, 3f);
            public Vector3 padPos = new Vector3(30f, 0.06f, 4f);
            public float padYaw;
            public int padRequiredQuest = -1;
            public string padLockedHint = "";
            public Vector3 keepDoorPos = new Vector3(0, 8.5f, 45.85f);
            /// <summary>Direction the keep door faces (out of the keep).</summary>
            public Vector3 keepOut = Vector3.back;
            public Vector3 keepFrontPos = new Vector3(0, 6.1f, 42.5f);
            public string keepLabel = "Headmaster's Tower (click door)";
            public readonly Dictionary<string, HubGate> gates = new Dictionary<string, HubGate>();
            /// <summary>World bounds of the hub for the AreaCuller.</summary>
            public Bounds cullBounds = new Bounds(new Vector3(0, 45f, -5f), new Vector3(240f, 210f, 260f));
            public readonly List<UdonSharpBehaviour> behaviours = new List<UdonSharpBehaviour>();
            /// <summary>A hub built from its paper: exactly where its people and quest things are (null = the middle of their map cells).</summary>
            public HubSpots spots;
            public readonly List<HubOrb> orbs = new List<HubOrb>();
            /// <summary>Duelling circles (PvP rings): their centre and the way back out (where duellists go afterwards).</summary>
            public readonly List<Transform> duelSpots = new List<Transform>();
            public readonly List<Transform> duelReturns = new List<Transform>();
            public readonly List<Text> duelLabels = new List<Text>();
            /// <summary>Orb behaviours, given the interface sounds once those exist.</summary>
            public readonly List<RestoreOrb> orbBehaviours = new List<RestoreOrb>();
        }

        /// <summary>Finds the hub zone (if any).</summary>
        private static HubLayout PlanHub(WorldDataStore.Data data)
        {
            var plan = new HubLayout();
            foreach (var z in data.zones)
            {
                if (z == null || !z.includeInBuild || !z.isHub) continue;
                var g = new ZoneGrid(z);
                if (g.height == 0 || g.Find('S').Count == 0)
                {
                    Debug.LogError("[WizardsVRC World] Hub zone '" + z.zoneKey + "' has no map or no S, so there's no hub to build.");
                    continue;
                }
                plan.zone = z;
                plan.grid = g;
                break;
            }
            return plan;
        }

        // ================================================================== geometry

        private static void BuildHubZone(Transform hubRoot, HubLayout hub, Interior interior, WorldDataStore.Data data)
        {
            // Modelled in Blender and laid out on paper; each hub has a builder of its own (HubStarfall.cs, HubTowns.cs).
            if (!BuildPaperHub(hubRoot, hub, interior, data))
                Debug.LogError("[WizardsVRC] The hub zone '" + hub.zone.zoneKey + "' has no paper (its Hub Paper field), so there's no hub to build.");
        }

        /// <summary>
        /// What's painted on a street's map as a landmark: shops, a library, stalls, towers, statues, fountains, waterfalls, a
        /// depot, a bounty board, a dungeon's way in. The great rooms and gates of the hubs aren't among them: a hub is laid
        /// out on paper and modelled whole (HubStarfall.cs, HubTowns.cs), and only reads its map for who and what stands where.
        /// </summary>
        private static void BuildLandmarks(Transform root, ZoneGrid g, ZoneDefinition z, WorldDataStore.Data data, Material stone, Material roof, Material gold,
            Material banner, Material wood, List<UdonSharpBehaviour> behaviours)
        {
            float cs = g.cell;
            int stall = 0, shop = 0;
            foreach (var l in z.landmarks)
            {
                if (l == null) continue;
                var cells = g.Find(l.Symbol);
                if (cells.Count == 0) continue;
                Vector2Int cell = cells[0];
                Vector3 p = g.Local(cell);
                Vector3 open = OpenFront(g, cell);
                switch (l.kind)
                {
                    case LandmarkKind.Library: Library(root, g, l, shop++); break;
                    case LandmarkKind.Fountain: Fountain(root, g, l, stone, gold); break;
                    case LandmarkKind.ShopStall:
                        Color[] awnings = { new Color(0.85f, 0.2f, 0.2f), new Color(0.2f, 0.4f, 0.85f), new Color(0.9f, 0.6f, 0.15f), new Color(0.2f, 0.65f, 0.3f), new Color(0.6f, 0.25f, 0.75f) };
                        foreach (var sc in cells)
                        {
                            Vector3 so = OpenFront(g, sc);
                            Stall(root, g.Local(sc), Mathf.Atan2(so.x, so.z) * Mathf.Rad2Deg, stall, awnings[stall % 5]);
                            stall++;
                        }
                        if (!string.IsNullOrEmpty(l.label)) LandmarkSign(root, p + open * 2f + Vector3.up * 3.6f, open, l.label, new Color(1f, 0.9f, 0.6f));
                        break;
                    case LandmarkKind.Tower:
                    {
                        var fp = g.Footprint(l.Symbol);
                        Vector3 c = RectCenter(g, fp);
                        float rad = Mathf.Max(1.5f, Mathf.Min(fp.width, fp.height) * cs * 0.42f);
                        Tower(root, c, rad, 16f, 7f, roof, stone, gold);
                        Pennant(root, c + new Vector3(0, 23.5f, 0), gold, banner);
                        if (!string.IsNullOrEmpty(l.label)) LandmarkSign(root, c + open * (rad + 0.4f) + Vector3.up * 4f, open, l.label, new Color(1f, 0.85f, 0.4f));
                        break;
                    }
                    case LandmarkKind.Statue: Statue(root, p, open, stone, gold, l.label); break;
                    case LandmarkKind.Gazebo: Gazebo(root, p, wood, roof, gold); break;
                    case LandmarkKind.Shop: Shop(root, g, l, shop++); break;
                    case LandmarkKind.Waterfall: WaterfallLandmark(root, g, l, PMat("WaterfallRock", new Color(0.5f, 0.47f, 0.45f), 3f)); break;
                    case LandmarkKind.TrainDepot: TrainDepotLandmark(root, g, z, l, data); break;
                    case LandmarkKind.BountyBoard: BountyBoardLandmark(root, g, l); break;
                    case LandmarkKind.HealthOrb:
                    case LandmarkKind.ManaOrb:
                        foreach (var oc in cells) _zoneOrbSeeds.Add(new HubOrb { pos = g.Local(oc), cell = oc, mana = l.kind == LandmarkKind.ManaOrb });
                        break;
                    // A dungeon zone's sigil stands in the area before it, not here (WizardsVRCSceneBuilder.Dungeon.cs: DungeonZone).
                    case LandmarkKind.DungeonSigil: if (!z.dungeonZone) DungeonLandmark(root, g, z, l, behaviours, stone, gold); break;
                    // Built with that sigil, and with the zone's points (WizardsVRCSceneBuilder.Caches.cs).
                    case LandmarkKind.DungeonStart:
                    case LandmarkKind.DungeonExit:
                    case LandmarkKind.DungeonGate:
                    case LandmarkKind.Cache: break;
                    default:
                        Debug.LogWarning("[WizardsVRC World] " + z.displayName + ": its " + l.kind + " ('" + l.symbol + "') belongs in a hub, which has a paper of its own; it isn't built in a street.");
                        break;
                }
            }
        }

        /// <summary>Unit direction a one-cell fixture faces: its open side nearest the map centre.</summary>
        private static Vector3 OpenFront(ZoneGrid g, Vector2Int cell)
        {
            Vector2Int d = g.FrontSide(new RectInt(cell.x, cell.y, 1, 1));
            if (d == Vector2Int.zero) d = g.OpenDirection(cell);
            return ZoneGrid.ToLocalDir(d);
        }

        /// <summary>Sign readable by someone standing on the 'toward' side, looking back at it.</summary>
        private static Text LandmarkSign(Transform parent, Vector3 pos, Vector3 toward, string text, Color color)
        {
            var t = WorldText(parent, "Sign", pos, Quaternion.LookRotation(-toward), new Vector2(1200, 220), 0.005f, text, 70);
            t.color = color;
            // On a carved board with a gold border, backed by a wooden slab with finials (WizardsVRCSceneBuilder.Signs.cs).
            DressSign(t, 0f, 200f);
            return t;
        }

        /// <summary>Width : depth of a shop that turns to face the centre (Door Side Centre).</summary>
        private const float ShopAspect = 1.36f;

        /// <summary>
        /// Where a building stands in its block: centre (at the height of its cells), the way out of its door, and its
        /// size across and deep. Door Side Centre turns it to face the map's centre and makes it as big as fits in its
        /// block at that angle, 'aspect' times as wide as it is deep; otherwise it fills the block, door on its door side.
        /// </summary>
        private static void BuildingFrame(ZoneGrid g, ZoneLandmark l, float aspect, out Vector3 c, out Vector3 front, out float across, out float depth)
        {
            float cs = g.cell;
            var fp = g.Footprint(l.Symbol);
            c = RectCenter(g, fp);
            var cells = g.Find(l.Symbol);
            if (cells.Count > 0) c.y = g.Elevation(cells[0].x, cells[0].y);
            float sx = fp.width * cs - 1f, sz = fp.height * cs - 1f;
            var toCentre = new Vector3(-c.x, 0f, -c.z);
            if (l.doorSide == global::WizardsVRC.EditorTools.WorldData.DoorSide.Centre && toCentre.sqrMagnitude > 1f)
            {
                front = toCentre.normalized;
                float fx = Mathf.Abs(front.x), fz = Mathf.Abs(front.z), rho = Mathf.Max(0.3f, aspect);
                float k = Mathf.Min(sx / (fz * rho + fx), sz / (fx * rho + fz));
                across = rho * k;
                depth = k;
                return;
            }
            Vector2Int d = g.DoorDirection(l);
            if (d == Vector2Int.zero) d = new Vector2Int(0, 1);
            front = ZoneGrid.ToLocalDir(d);
            depth = d.x != 0 ? sx : sz;
            across = d.x != 0 ? sz : sx;
        }

        private static readonly Color[] ShopWalls =
        {
            new Color(0.93f, 0.88f, 0.76f), new Color(0.86f, 0.8f, 0.9f), new Color(0.82f, 0.9f, 0.86f), new Color(0.95f, 0.84f, 0.72f),
        };
        private static readonly Color[] ShopRoofs =
        {
            new Color(0.75f, 0.22f, 0.18f), new Color(0.2f, 0.36f, 0.72f), new Color(0.22f, 0.55f, 0.35f), new Color(0.55f, 0.28f, 0.65f),
            new Color(0.8f, 0.55f, 0.15f),
        };

        /// <summary>
        /// A house of the street's own kind over its block (WizardsVRCSceneBuilder.Houses.cs), its roof, its trim and (where
        /// they're plaster) its walls in colours of its own, its front on its door side. Returns the foot of its front, the way
        /// out of it and how wide it is.
        /// </summary>
        private static Vector3 TownHouse(Transform root, ZoneGrid g, ZoneLandmark l, int index, int uppers, Color wallCol, Color roofCol, Color trimCol, out Vector3 front, out float across)
        {
            var mats = HouseMatsFor(g.zone);
            if (mats.kit == "Crag") mats.kit = "Timber";
            if (mats.kit == "Timber" || mats.kit == "Petal")
                mats.wall = new[] { PsxTexMat("ShopWall" + ColorUtility.ToHtmlStringRGB(wallCol), wallCol * 0.92f, TileTexture(StreetTexDir + "/Stucco.png"), 4f) };
            mats.roof = PsxTexMat("ShopRoof" + ColorUtility.ToHtmlStringRGB(roofCol), roofCol, TileTexture(StreetTexDir + "/RoofTiles.png"), 2.6f);
            mats.paint = new[] { roofCol, Color.Lerp(roofCol, Color.white, 0.4f), trimCol };
            Vector3 c;
            float depth;
            BuildingFrame(g, l, ShopAspect, out c, out front, out across, out depth);
            Quaternion rot = Quaternion.LookRotation(front);
            float h = HouseGround + uppers * HouseUpper;
            SceneryHouse(root, mats, c, rot, across, depth, uppers, new System.Random(index * 31 + 7), true);
            SolidBox(root, "HouseWalls", c + new Vector3(0, h / 2f, 0), new Vector3(across, h, depth), rot);
            return c + front * (depth / 2f);
        }

        /// <summary>
        /// A shop over its block: a townhouse in its own colours, a counter out front where you buy (GoldShop,
        /// WizardsVRCSceneBuilder.Cosmetics.cs), the landmark's label on a board, crates and a barrel by the door.
        /// </summary>
        private static void Shop(Transform root, ZoneGrid g, ZoneLandmark l, int index)
        {
            // Dustwind's boomtowns build their shops in board and batten (WizardsVRCSceneBuilder.Dustwind.cs).
            if (IsFrontierStyle(g.zone))
            {
                FrontierShop(root, g, l, index);
                return;
            }
            var fp = g.Footprint(l.Symbol);
            float hash = g.Hash(fp.xMin, fp.yMin, 31);
            Vector3 front;
            float across;
            Vector3 face = TownHouse(root, g, l, index, hash > 0.55f ? 1 : 0, ShopWalls[index % ShopWalls.Length],
                ShopRoofs[(index + Mathf.FloorToInt(hash * 3f)) % ShopRoofs.Length], ShopRoofs[(index + 2) % ShopRoofs.Length], out front, out across);
            ShopCounter(root, face, front, l.label, index);
            if (!string.IsNullOrEmpty(l.label)) LandmarkSign(root, face + front * 0.7f + new Vector3(0, 4.35f, 0), front, l.label, new Color(1f, 0.92f, 0.65f));
            Quaternion rot = Quaternion.LookRotation(front);
            Vector3 side = Vector3.Cross(Vector3.up, front);
            Solid(Model(root, "Street/Crate" + index % 2, face + front * 1.2f - side * (across / 2f - 1f), rot * Quaternion.Euler(0, 15f, 0), Vector3.one));
            Solid(Model(root, "Street/Barrel", face + front * 1.1f + side * (across / 2f - 1.2f), rot, Vector3.one));
        }

        /// <summary>A library over its block: a tall townhouse with a great open book over the door, and more books than it will hold.</summary>
        private static void Library(Transform root, ZoneGrid g, ZoneLandmark l, int index)
        {
            Vector3 front;
            float across;
            Vector3 face = TownHouse(root, g, l, index, 2, new Color(0.86f, 0.8f, 0.9f), new Color(0.2f, 0.36f, 0.72f), new Color(0.75f, 0.6f, 0.25f), out front, out across);
            Quaternion rot = Quaternion.LookRotation(front);
            Vector3 side = Vector3.Cross(Vector3.up, front);
            Model(root, "Castle/BookSign", face + front * 0.35f + new Vector3(0, 6.6f, 0), rot, Vector3.one);
            LandmarkSign(root, face + front * 0.7f + new Vector3(0, 4.35f, 0), front, string.IsNullOrEmpty(l.label) ? "Library" : l.label, new Color(1f, 0.85f, 0.4f));
            for (int k = 0; k < 4; k++)
                Solid(Model(root, "Room/BookPile" + k % 2, face + front * (1f + 0.45f * (k / 2)) + side * ((k % 2 == 0 ? 1f : -1f) * (across / 2f - 1.1f - 0.6f * (k / 2))), rot * Quaternion.Euler(0, 40f * k, 0), Vector3.one * (1.3f - 0.2f * (k / 2))));
        }

        /// <summary>
        /// A fountain as big as its block: an eight-lobed basin round three carp standing on their tails (Models/Castle/Fountain),
        /// water in it below the lip, jets leaping in from the rim, and a crystal hung over it with shards going round.
        /// </summary>
        private static void Fountain(Transform root, ZoneGrid g, ZoneLandmark l, Material stone, Material gold)
        {
            var fp = g.Footprint(l.Symbol);
            Vector3 c = RectCenter(g, fp);
            float rad = Mathf.Max(2f, Mathf.Min(fp.width, fp.height) * g.cell * 0.5f - 0.4f);
            float f = Mathf.Clamp(rad / 4.5f, 1f, 2.2f), wide = rad / 4.5f;
            Model(root, "Castle/Fountain", c, Quaternion.identity, new Vector3(wide, f * 0.85f, wide), "Stone", stone, "Gold", gold);
            for (int i = 0; i < 8; i++)
            {
                Vector3 n = Quaternion.Euler(0, i * 45f, 0) * Vector3.forward;
                SolidBox(root, "FountainRim", c + n * (rad * 0.94f) + new Vector3(0, 0.5f, 0), new Vector3(rad * 0.8f, 1f, 0.7f), Quaternion.LookRotation(n));
            }
            TrunkCollider(root, c, 1.2f * f, 3f * f);
            float waterR = rad * 0.93f;
            Shape(root, "FountainWater", OctagonDisc(), c + new Vector3(0, 0.62f * f, 0), new Vector3(waterR * 2f, 1f, waterR * 2f), PsxWaterMat(), false, Quaternion.identity);
            Vector3 hung = c + new Vector3(0, 5f * f, 0);
            Model(root, "Castle/StarCrystal", hung, Quaternion.Euler(0, 15, 0), Vector3.one * f, "Crystal", new Tint(new Color(0.4f, 0.65f, 1f), 0.6f)).name = "FountainCrystal";
            CrystalHalo(root, hung, 2.2f * f, f, PMat("Crystal_9FD8FF", new Color(0.62f, 0.85f, 1f), 1f, new Color(0.62f, 0.85f, 1f) * 0.6f));
            for (int i = 0; i < 8; i++)
            {
                Vector3 n = Quaternion.Euler(0, (i + 0.5f) * 45f, 0) * Vector3.forward;
                Model(root, "Castle/WaterJet", c + n * (rad * 0.86f) + new Vector3(0, 0.7f * f, 0), Quaternion.LookRotation(-n), new Vector3(1f, 0.8f * f, rad * 0.5f / 2.4f), "Water", PsxWaterfallMat());
            }
            PointLight(root, hung, new Color(0.5f, 0.7f, 1f), rad * 3f, 1.2f);
            if (!string.IsNullOrEmpty(l.label))
                WorldText(root, "FountainSign", c + new Vector3(0, 10f * f, 0), Quaternion.identity, new Vector2(1200, 220), 0.006f, l.label, 70).color = new Color(0.7f, 0.85f, 1f);
        }

        /// <summary>
        /// A flat octagon (circumradius 0.5, corners at 22.5 + k * 45 degrees so its sides face 0, 45, 90... degrees), split
        /// into small triangles so water on it can ripple. Faces up.
        /// </summary>
        private static Mesh OctagonDisc()
        {
            const int rings = 5;
            var tris = new List<Vector3>();
            for (int k = 0; k < 8; k++)
            {
                float a0 = (22.5f + k * 45f) * Mathf.Deg2Rad, a1 = (22.5f + (k + 1) * 45f) * Mathf.Deg2Rad;
                Vector3 A = new Vector3(Mathf.Sin(a0), 0f, Mathf.Cos(a0)) * 0.5f, B = new Vector3(Mathf.Sin(a1), 0f, Mathf.Cos(a1)) * 0.5f;
                for (int i = 0; i < rings; i++)
                    for (int j = 0; j <= i; j++)
                    {
                        Vector3 p00 = A * (i / (float)rings) + (B - A) * (j / (float)rings);
                        Vector3 p10 = A * ((i + 1) / (float)rings) + (B - A) * (j / (float)rings);
                        Vector3 p11 = A * ((i + 1) / (float)rings) + (B - A) * ((j + 1) / (float)rings);
                        tris.Add(p00); tris.Add(p10); tris.Add(p11);
                        if (j < i)
                        {
                            Vector3 p01 = A * (i / (float)rings) + (B - A) * ((j + 1) / (float)rings);
                            tris.Add(p00); tris.Add(p11); tris.Add(p01);
                        }
                    }
            }
            return SaveMesh("PSX_OctagonDisc_5", tris, new Vector3(0f, -1f, 0f));
        }

        private static void Statue(Transform root, Vector3 p, Vector3 front, Material stone, Material gold, string label)
        {
            Quaternion rot = Quaternion.LookRotation(front);
            Model(root, "Castle/Statue", p, rot, Vector3.one, "Stone", stone, "Gold", gold);
            SolidBox(root, "StatuePlinth", p + new Vector3(0, 1.4f, 0), new Vector3(2.6f, 2.8f, 2.6f), rot);
            if (!string.IsNullOrEmpty(label)) LandmarkSign(root, p + front * 1.4f + new Vector3(0, 1.1f, 0), front, label, new Color(1f, 0.85f, 0.4f));
        }

        /// <summary>The street a Street Gate leads to, if it's built (null otherwise).</summary>
        private static ZoneDefinition GateTarget(ZoneLandmark l, WorldDataStore.Data data)
        {
            string key = l.targetZone ?? "";
            if (key.Length == 0) return null;
            foreach (var t in data.zones) if (t != null && t.includeInBuild && !t.isHub && t.zoneKey == key) return t;
            return null;
        }

        /// <summary>A Street Gate's tunnel, its stone mouth (unless the hub's own layout has drawn one), its portcullis (down until the gate's quest is done) and its sign, at 'mouth' running 'outward'. Null if its street isn't built.</summary>
        private static HubGate HubGateway(Transform root, ZoneDefinition z, ZoneLandmark l, Vector3 mouth, Vector3 outward, HubLayout hub, WorldDataStore.Data data, Material gold, bool drawn = false, bool corner = true)
        {
            var target = GateTarget(l, data);
            if (target == null || hub.gates.ContainsKey(target.zoneKey)) return null;
            string key = target.zoneKey;
            var tm = TunnelMats(z);
            var e = BuildTunnel(root, key, mouth, outward, TunnelStyle(z), tm[0], tm[1], hub.behaviours, corner);

            string name = string.IsNullOrEmpty(l.label) ? target.displayName : l.label;
            var label = TunnelFacade(e, drawn ? null : tm[0], gold, name, new Color(1f, 0.85f, 0.4f));
            var gate = UdonSharpUndo.AddComponent<TunnelGate>(e.root.gameObject);
            gate.barrier = Portcullis(e, tm[4]);
            gate.label = label;
            gate.requiredQuest = l.requiredQuest;
            gate.openText = name + "  " + target.levelRange + "\n(walk through the tunnel)";
            gate.lockedText = name + "\n" + (string.IsNullOrEmpty(l.lockedHint) ? "Locked" : l.lockedHint);
            label.text = l.requiredQuest >= 0 ? gate.lockedText : gate.openText;
            e.passage.gate = gate;
            hub.behaviours.Add(gate);
            return hub.gates[key] = new HubGate { landmark = l, tunnel = e, gate = gate, front = e.front };
        }

        /// <summary>Tunnel and mountain materials: stone, floor, dark, lantern glow, iron, rock, snow.</summary>
        private static Material[] TunnelMats(ZoneDefinition z)
        {
            if (IsDesert(z))
            {
                // Dustwind: tunnels cut through red sandstone, under buttes with sandy tops instead of snowy peaks.
                Texture2D red = TileTexture(TerrainTexDir + "/RedRock.png");
                Material dFloor = PsxTexMat("TunnelFloorDesert", new Color(0.62f, 0.48f, 0.36f), TileTexture(TerrainTexDir + "/Dirt.png"), 2.4f);
                dFloor.SetFloat("_OffsetFactor", 1f);
                dFloor.SetFloat("_OffsetUnits", 1f);
                return new[]
                {
                    PsxTexMat("TunnelSandstone", Color.Lerp(z.buildingColor, new Color(0.75f, 0.45f, 0.32f), 0.6f), red, 2.6f),
                    dFloor,
                    PMat("TunnelDark", new Color(0.04f, 0.04f, 0.06f), 1f),
                    PMat("TunnelLantern", new Color(1f, 0.75f, 0.4f), 1f, new Color(1f, 0.6f, 0.2f)),
                    PMat("RailingIron", new Color(0.17f, 0.16f, 0.21f), 1f),
                    PsxTexMat("ButteRock", new Color(0.86f, 0.52f, 0.36f), red, 7f),
                    PsxTexMat("ButteTop", new Color(0.9f, 0.72f, 0.5f), TileTexture(TerrainTexDir + "/DesertSand.png"), 6f),
                };
            }
            if (z != null && z.textureStyle == ZoneTextureStyle.Undercity)
            {
                // Bigdig: iron-plated tunnels through cave rock; dark rock where the mountains would have snow.
                Texture2D cave = TileTexture(TerrainTexDir + "/MineRock.png");
                Material uFloor = PsxTexMat("TunnelFloorUnder", new Color(0.46f, 0.42f, 0.4f), TileTexture(TerrainTexDir + "/DeckPlate.png"), 3f);
                uFloor.SetFloat("_OffsetFactor", 1f);
                uFloor.SetFloat("_OffsetUnits", 1f);
                return new[]
                {
                    PsxTexMat("TunnelIron", Color.Lerp(z.buildingColor, new Color(0.45f, 0.42f, 0.44f), 0.5f), TileTexture(StreetTexDir + "/Metal.png"), 2.4f),
                    uFloor,
                    PMat("TunnelDark", new Color(0.04f, 0.04f, 0.06f), 1f),
                    PMat("TunnelLantern", new Color(1f, 0.75f, 0.4f), 1f, new Color(1f, 0.6f, 0.2f)),
                    PMat("RailingIron", new Color(0.17f, 0.16f, 0.21f), 1f),
                    PsxTexMat("CaveRock", new Color(0.55f, 0.48f, 0.45f), cave, 7f),
                    PsxTexMat("CaveRockTop", new Color(0.38f, 0.34f, 0.33f), cave, 6f),
                };
            }
            Texture2D wallTex = TileTexture(TerrainTexDir + "/StoneWall.png");
            Material floor = PsxTexMat("TunnelFloor", new Color(0.5f, 0.45f, 0.4f), TileTexture(TerrainTexDir + "/Cobble.png"), 2.4f);
            // Where the street's paving runs into the mouth, the paving wins (no flicker between the two).
            floor.SetFloat("_OffsetFactor", 1f);
            floor.SetFloat("_OffsetUnits", 1f);
            return new[]
            {
                PsxTexMat("TunnelStone", Color.Lerp(z.buildingColor, new Color(0.45f, 0.42f, 0.44f), 0.6f), wallTex, 2.2f),
                floor,
                PMat("TunnelDark", new Color(0.04f, 0.04f, 0.06f), 1f),
                PMat("TunnelLantern", new Color(1f, 0.75f, 0.4f), 1f, new Color(1f, 0.6f, 0.2f)),
                PMat("RailingIron", new Color(0.17f, 0.16f, 0.21f), 1f),
                // The mountains have their own craggy rock and packed snow (Tools/make_street_textures.py), not the walls' bricks.
                PsxTexMat("MountainRock", new Color(0.8f, 0.76f, 0.74f), TileTexture(TerrainTexDir + "/MountainRock.png"), 6f),
                PsxTexMat("MountainSnow", new Color(1f, 1f, 1f), TileTexture(TerrainTexDir + "/MountainSnow.png"), 6f),
            };
        }

        // ================================================================== contents (after the quest system exists)

        /// <summary>The hub's NPCs, quest points, practice ring, duelling circles and orbs, plus the gates' quest locks.</summary>
        private static void BuildHubContents(HubLayout hub, Transform systems, QuestManager qm, CardDatabase cardDb, ItemDatabase itemDb,
            PlayerState playerState, List<BattleClient> encounters, WorldBuild wb)
        {
            foreach (var gate in hub.gates.Values) gate.gate.questManager = qm;
            wb.behaviours.AddRange(hub.behaviours);
            if (hub.zone == null) return;
            var z = hub.zone;
            var g = hub.grid;
            string k = z.zoneKey;
            Material glow = PMat(k + "_Glow", z.accentColor, 1f, z.accentColor);
            Material wood = PMat(k + "_Wood", new Color(0.32f, 0.21f, 0.14f), 2f);
            Vector2Int start = g.Find('S')[0];
            foreach (var npc in z.npcs)
            {
                HubMark at = null;
                if (npc == null) continue;
                if (hub.spots != null && hub.spots.people.TryGetValue(npc.key, out at)) BuildNpc(hub.root, g, z, npc, qm, wb, at.pos, at.Forward);
                else BuildNpc(hub.root, g, z, npc, qm, wb);
            }
            foreach (var p in z.points)
            {
                List<HubMark> at = null;
                if (p == null) continue;
                if (hub.spots != null) hub.spots.points.TryGetValue(p.key, out at);
                BuildPoints(hub.root, g, p, qm, wb, glow, at);
            }
            foreach (var e in z.encounters)
                if (e != null && ZoneGrid.IsRingDigit(e.Symbol))
                {
                    var byCell = new Dictionary<Vector2Int, Transform>();
                    BuildZoneEncounter(hub.root, g, z, e, hub.spawn, systems, cardDb, itemDb, playerState, qm, encounters, wb,
                        DigitRingSpots(hub.root, g, e, start, byCell, hub.spots != null ? hub.spots.ring : null), byCell);
                }
            BuildDuelCircles(hub, systems, cardDb, itemDb, playerState, qm, encounters, wb);
            ClearTunnelPaths(hub.root);
            BuildWanderingOrbs(hub.root, g, z.zoneKey, hub.orbs, 0, playerState, hub.orbBehaviours, wb);
            if (_dormKeeper != null) _dormKeeper.playerState = playerState;
        }

        // ================================================================== meshes
    }
}
