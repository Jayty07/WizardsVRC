using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Open worlds (a town with Open World set: World 3's Bigdig). Instead of each street standing on its own island at
    /// its own Height, the town and every street its gates lead to are built side by side in one space:
    ///   - Placement (PlanOpenWorlds, before anything is built): each street stands just past its town gate's tunnel, its
    ///     own entrance tunnel facing the gate across Open World Gap metres of rock, raised or sunk by its Open World Rise.
    ///     The tunnels still carry you between them (TunnelPassage), so each district stays its own area.
    ///   - Each district keeps only its rock shelf (no sea, no neighbourhood of its own, smaller rock heads over its
    ///     tunnels); the culler keeps the districts round you switched on (AreaCuller.viewMargin), so you see the others.
    ///   - Shared by the whole open world (BuildOpenWorlds, after the zones): one chasm floor with glowing sludge, a rock
    ///     ridge between each pair of linked tunnels, and the lower city, hills of shacks filling the chasm between the
    ///     districts and out into the haze (WizardsVRCSceneBuilder.LowerCity.cs). The cavern round it is the sky's.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private class OpenWorldPlan
        {
            public ZoneDefinition town;
            public Vector3 townPos;
            public readonly Dictionary<string, Vector3> rootPos = new Dictionary<string, Vector3>();
            public readonly List<ZoneDefinition> members = new List<ZoneDefinition>();
            public readonly List<UnityEngine.Rect> rects = new List<UnityEngine.Rect>();
            /// <summary>Each member's ground for the quest guide and the maps (GroundRects), once it's been asked for.</summary>
            public List<UnityEngine.Rect> grounds;
            /// <summary>Linked tunnel mouths (world): the gate's mouth and outward, the street's mouth and outward.</summary>
            public readonly List<Vector3[]> links = new List<Vector3[]>();
            public UnityEngine.Rect region;
            public float floorY;
            public float shelfY;
        }

        private static readonly Dictionary<string, OpenWorldPlan> _openPlan = new Dictionary<string, OpenWorldPlan>();
        private static readonly List<OpenWorldPlan> _openPlans = new List<OpenWorldPlan>();
        private const float OpenWorldViewMargin = 260f;
        private const float OpenWorldShelfMargin = 5f;

        /// <summary>Works out where every open world's town and streets stand (call before building any zone).</summary>
        private static void PlanOpenWorlds(WorldDataStore.Data data)
        {
            _openPlan.Clear();
            _openPlans.Clear();
            _cityCliffs.Clear();
            if (data == null || data.zones == null) return;
            foreach (var town in data.zones)
            {
                if (town == null || !town.includeInBuild || town.isHub || !town.isTown || !town.openWorld || town.landmarks == null) continue;
                var tg = new ZoneGrid(town);
                if (tg.height == 0) continue;
                var plan = new OpenWorldPlan { town = town, townPos = new Vector3(0f, town.height, 0f) };
                plan.rootPos[town.zoneKey] = plan.townPos;
                plan.members.Add(town);
                UnityEngine.Rect region = ZoneRect(plan.townPos, tg);
                plan.rects.Add(region);
                float floor = plan.townPos.y + tg.minLevel * tg.step;
                bool onPaper = !string.IsNullOrEmpty(town.hubPaper);
                plan.shelfY = onPaper ? plan.townPos.y : floor;       // (a town in a pit goes down below the streets round it)
                foreach (var l in town.landmarks)
                {
                    if (l == null || l.kind != LandmarkKind.StreetGate || string.IsNullOrEmpty(l.targetZone)) continue;
                    ZoneDefinition sz = null;
                    foreach (var z in data.zones) if (z != null && z.includeInBuild && !z.isTown && !z.isHub && z.zoneKey == l.targetZone) sz = z;
                    if (sz == null || _openPlan.ContainsKey(sz.zoneKey) || plan.rootPos.ContainsKey(sz.zoneKey)) continue;
                    var cells = tg.Find(l.Symbol);
                    if (cells.Count == 0) continue;
                    Vector3 outward = -OpenFront(tg, cells[0]), mouth = tg.Local(cells[0]) + outward * (tg.cell * 0.5f);
                    var sg = new ZoneGrid(sz);
                    if (sg.height == 0) continue;
                    Vector3 od, home;
                    HubPaper sp = sg.OnPaper ? ReadHubPaper(sz.hubPaper, StreetPaperDir) : null;
                    HubMark door = sp != null ? sp.Mark("mouth") : null;
                    if (door != null) { od = -door.Forward; home = door.pos; }          // (a street laid out on paper says where its tunnel is)
                    else
                    {
                        var ss = sg.Find('S');
                        if (ss.Count == 0) continue;
                        od = ZoneGrid.ToLocalDir(sg.OpenDirection(ss[0]));
                        home = sg.Local(ss[0]) - od * (sg.cell * 0.5f);
                    }
                    Vector3 gate = plan.townPos + mouth;
                    Vector3 target = gate + outward * Mathf.Max(20f, town.openWorldGap);
                    var pos = new Vector3(target.x - home.x, plan.townPos.y + sz.openWorldRise, target.z - home.z);
                    if (Vector3.Dot(outward, od) < 0.7f && !sz.dungeonZone)          // (the way in from its entrance goes on the way the gate's tunnel does; a dungeon's has no tunnel to walk)
                        Debug.LogWarning("[WizardsVRC World] " + sz.displayName + "'s entrance (S) isn't on the side facing " + town.displayName +
                                         "'s gate to it, so its tunnel won't face the gate across the rock. Paint its S on that side.");
                    plan.rootPos[sz.zoneKey] = pos;
                    plan.members.Add(sz);
                    var r = ZoneRect(pos, sg);
                    plan.rects.Add(r);
                    region = UnityEngine.Rect.MinMaxRect(Mathf.Min(region.xMin, r.xMin), Mathf.Min(region.yMin, r.yMin), Mathf.Max(region.xMax, r.xMax), Mathf.Max(region.yMax, r.yMax));
                    // (A town laid out on paper has its tunnels' mouths where its builder put them: the ridge starts inside its mountain.)
                    Vector4 seen;
                    if (!onPaper) gate += outward * 18f;
                    else if (BigdigMouths.TryGetValue(sz.zoneKey, out seen)) gate = plan.townPos + new Vector3(seen.x, seen.y, seen.z) + Quaternion.Euler(0f, seen.w, 0f) * new Vector3(0f, 0f, 24f);
                    plan.links.Add(new[] { gate, outward, pos + home, -od });
                    floor = Mathf.Min(floor, pos.y + sg.minLevel * sg.step);
                }
                // Districts too close together get a warning (their shelves would run into each other).
                for (int i = 0; i < plan.rects.Count; i++)
                    for (int j = i + 1; j < plan.rects.Count; j++)
                    {
                        UnityEngine.Rect a = plan.rects[i], b = plan.rects[j];
                        float gx = Mathf.Max(b.xMin - a.xMax, a.xMin - b.xMax), gz = Mathf.Max(b.yMin - a.yMax, a.yMin - b.yMax);
                        if (Mathf.Max(gx, gz) < 2f * OpenWorldShelfMargin + 4f)
                            Debug.LogWarning("[WizardsVRC World] " + plan.members[i].displayName + " and " + plan.members[j].displayName +
                                             " overlap in " + town.displayName + "'s open world; move a gate or an entrance (S).");
                    }
                plan.region = region;
                plan.floorY = floor - 45f;
                foreach (var m in plan.members) _openPlan[m.zoneKey] = plan;
                _openPlans.Add(plan);
                Debug.Log("[WizardsVRC World] " + town.displayName + " is an open world: " + plan.members.Count + " districts in " +
                          Mathf.RoundToInt(region.width) + " x " + Mathf.RoundToInt(region.height) + " m.");
            }
        }

        private static UnityEngine.Rect ZoneRect(Vector3 pos, ZoneGrid g)
        {
            float w = g.width * g.cell, h = g.height * g.cell;
            return new UnityEngine.Rect(pos.x - w / 2f, pos.z - h / 2f, w, h);
        }

        /// <summary>Where a zone's root stands: its place in its open world, else straight up from the castle at its Height.</summary>
        private static Vector3 ZoneRootPos(ZoneDefinition z)
        {
            OpenWorldPlan plan;
            Vector3 p;
            if (z != null && _openPlan.TryGetValue(z.zoneKey, out plan) && plan.rootPos.TryGetValue(z.zoneKey, out p)) return p;
            return new Vector3(0f, z != null ? z.height : 0f, 0f);
        }

        private static bool InOpenWorld(ZoneDefinition z) { return z != null && _openPlan.ContainsKey(z.zoneKey); }

        /// <summary>The open world's chasm floor (world height), or float.NaN when the zone isn't in one.</summary>
        private static float OpenFloorY(ZoneDefinition z)
        {
            OpenWorldPlan plan;
            return z != null && _openPlan.TryGetValue(z.zoneKey, out plan) ? plan.floorY : float.NaN;
        }

        /// <summary>A zone's ground rectangle (x, z) for the quest guide and the map pages: its open-world footprint, or 'any' (min > max).</summary>
        private static void ZoneGroundRect(ZoneDefinition z, out Vector2 min, out Vector2 max)
        {
            min = new Vector2(1f, 1f);
            max = new Vector2(-1f, -1f);
            OpenWorldPlan plan;
            if (z == null || !_openPlan.TryGetValue(z.zoneKey, out plan)) return;
            int i = plan.members.IndexOf(z);
            if (i < 0 || i >= plan.rects.Count) return;
            if (plan.grounds == null) plan.grounds = GroundRects(plan);
            min = plan.grounds[i].min;
            max = plan.grounds[i].max;
        }

        /// <summary>
        /// The ground of each of an open world's zones: out to halfway across the rock to the next district, so nowhere in the open
        /// world is in no district, and round everywhere you can walk to in it (WorldData/Footing), but not over anywhere you can
        /// walk to in another.
        /// </summary>
        private static List<UnityEngine.Rect> GroundRects(OpenWorldPlan plan)
        {
            float m = 0.5f * Mathf.Max(20f, plan.town.openWorldGap) + 10f;
            var own = new List<UnityEngine.Rect>();
            for (int i = 0; i < plan.members.Count; i++)
            {
                Vector3 lo, hi, at = ZoneRootPos(plan.members[i]);
                own.Add(WalkedOver(plan.members[i], out lo, out hi) ? UnityEngine.Rect.MinMaxRect(at.x + lo.x - 0.5f, at.z + lo.z - 0.5f, at.x + hi.x + 0.5f, at.z + hi.z + 0.5f) : plan.rects[i]);
            }
            var all = new List<UnityEngine.Rect>();
            for (int i = 0; i < plan.members.Count; i++)
            {
                UnityEngine.Rect r = plan.rects[i], o = own[i];
                float x0 = Mathf.Min(r.xMin - m, o.xMin), x1 = Mathf.Max(r.xMax + m, o.xMax), z0 = Mathf.Min(r.yMin - m, o.yMin), z1 = Mathf.Max(r.yMax + m, o.yMax);
                for (int j = 0; j < own.Count; j++)
                {
                    UnityEngine.Rect b = own[j];
                    float inX = Mathf.Min(x1, b.xMax) - Mathf.Max(x0, b.xMin), inZ = Mathf.Min(z1, b.yMax) - Mathf.Max(z0, b.yMin);
                    if (j == i || inX <= 0f || inZ <= 0f) continue;
                    // Gives way on the side where that takes the least.
                    if (inX < inZ) { if (o.center.x < b.center.x) x1 = Mathf.Max(o.xMax, b.xMin); else x0 = Mathf.Min(o.xMin, b.xMax); }
                    else if (o.center.y < b.center.y) z1 = Mathf.Max(o.yMax, b.yMin);
                    else z0 = Mathf.Min(o.yMin, b.yMax);
                }
                all.Add(UnityEngine.Rect.MinMaxRect(x0, z0, x1, z1));
            }
            return all;
        }

        /// <summary>From where to where you can walk in a zone (its own metres), as the last walk through it found; false when it hasn't been walked.</summary>
        private static bool WalkedOver(ZoneDefinition z, out Vector3 lo, out Vector3 hi)
        {
            lo = hi = Vector3.zero;
            string path = FootingDir + "/" + (string.IsNullOrEmpty(z.hubPaper) ? z.zoneKey : z.hubPaper) + ".txt";
            string line = System.IO.File.Exists(path) ? System.IO.File.ReadLines(path).Take(12).FirstOrDefault(l => l.StartsWith("e|")) : null;
            if (line == null) return false;
            string[] f = line.Split('|');
            lo = Trio(f[1]);
            hi = Trio(f[2]);
            return true;
        }

        // ================================================================== the shared world

        /// <summary>Builds each open world's shared pieces (after its zones): chasm floor, rock ridges, lower city.</summary>
        private static void BuildOpenWorlds(WorldBuild wb)
        {
            foreach (var plan in _openPlans)
            {
                var z = plan.town;
                UnityEngine.Rect reg = plan.region;
                var root = new GameObject("OpenWorld_" + z.zoneKey).transform;
                root.position = new Vector3(reg.center.x, plan.floorY, reg.center.y);
                var rng = new System.Random(StableSeed(z.zoneKey) ^ 0x0be7);
                Material rock = TunnelMats(z)[5];
                float shelf = plan.shelfY - plan.floorY;   // the town's ground, above the chasm floor

                // ---- the chasm floor (what's over it all is the sky's: WizardsVRCSceneBuilder.CaveSky.cs)
                ChasmFloor(root, reg.width, reg.height, 0f, rng, z.zoneKey + "_Open");

                // ---- a rock bridge over each pair of linked tunnels, from one district's rock head to the other's
                var spines = new List<Vector3[]>();
                var holder = Child(root, "Bridges", Vector3.zero);
                foreach (var link in plan.links)
                {
                    // (from inside one mountain to inside the other: 18 m behind the mouth, clear of the way in)
                    Vector3 a = link[0] - root.position, b = link[2] + link[3] * 18f - root.position;
                    OpenSpine(holder, a, b, rock, rng);
                    spines.Add(new[] { a, b });
                }
                foreach (var t in holder.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = true;
                MergeRenderers(holder, "BridgeMesh");
                NoShadows(holder.gameObject);

                // ---- the lower city, between the districts and out past them as far as the haze lets you see
                var keep = new List<UnityEngine.Rect>();
                foreach (var r in plan.rects) keep.Add(new UnityEngine.Rect(r.x - reg.center.x, r.y - reg.center.y, r.width, r.height));
                LowerCity(root, keep, spines, new Vector2(reg.width / 2f + 215f, reg.height / 2f + 215f), shelf, rng, string.IsNullOrEmpty(z.hubPaper) ? -1 : 0);   // (a paper town stands in a mountain)

                // ---- its own area: on wherever you are in the open world
                wb.cullRoots.Add(root.gameObject);
                var area = new Bounds(new Vector3(root.position.x, plan.floorY + 150f, root.position.z), new Vector3(reg.width + 480f, 340f, reg.height + 480f));
                wb.cullBounds.Add(area);
                root.gameObject.SetActive(false);
            }
        }

        private static float DistToSegment(Vector2 p, Vector2 a, Vector2 b)
        {
            Vector2 ab = b - a;
            float t = ab.sqrMagnitude > 0.001f ? Mathf.Clamp01(Vector2.Dot(p - a, ab) / ab.sqrMagnitude) : 0f;
            return (p - (a + ab * t)).magnitude;
        }

        /// <summary>How far to each side of its middle the rock between two linked tunnels goes, and how far over their mouths' level its shoulders are (its back is 7 m more).</summary>
        private const float SpineHalf = 11f, SpineRise = 5f;

        /// <summary>
        /// The rock from one district to another (local to the open world's root), from inside one mountain to inside the other:
        /// the tunnels run in it. Its sides are the boroughs' own cliffs (Scarps), its back is Models/Crag/Ridge0-2, 24 m at a time.
        /// </summary>
        private static void OpenSpine(Transform holder, Vector3 a, Vector3 b, Material rock, System.Random rng)
        {
            var flat = new Vector3(b.x - a.x, 0f, b.z - a.z);
            float len = flat.magnitude, top = Mathf.Max(a.y, b.y) + SpineRise;
            if (len < 1f) return;
            Quaternion rot = Quaternion.LookRotation(flat / len);
            Vector2 side = new Vector2(flat.z, -flat.x) / len * SpineHalf, from = new Vector2(a.x, a.z), to = new Vector2(b.x, b.z);
            Scarps(holder, new[] { from - side, to - side, to + side, from + side }, top, 0f, rock, rng.Next(1000));
            int pieces = Mathf.Max(1, Mathf.RoundToInt(len / 24f));
            for (int i = 0; i < pieces; i++)
            {
                Vector3 mid = Vector3.Lerp(a, b, (i + 0.5f) / pieces);
                Model(holder, "Crag/Ridge" + (i + pieces) % 3, new Vector3(mid.x, top, mid.z), rot, new Vector3(1f, 1f, len / pieces / 24f), "Rock", rock, "Top", rock, "Glow", new Tint(new Color(1f, 0.72f, 0.32f), 0.9f));
            }
        }
    }
}
