using System.Collections.Generic;
using System.IO;
using System.Linq;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Getting about without portals, and seeing where you're going:
    /// - Tunnels: each street is reached through a Z-shaped tunnel bored into a mountain, from the castle's wall to the
    ///   street's entrance. The two ends are identical; between the bends you are moved from one to the other out of
    ///   sight (TunnelPassage), so you just walk through.
    /// - Mountains: twin peaks with a pass between them over every tunnel, at both ends.
    /// - Skylines: every area's skybox shows the castle and the streets where they really lie (the line of each
    ///   tunnel, Horizon Distance away), over the sea, with clouds and other far islands.
    /// - The sea's swell and the surf round the island.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        // ================================================================== tunnels

        private const float TunW = 4.4f, TunH = 4.4f, TunT = 0.6f, TunL1 = 9f, TunL2 = 10f, TunL3 = 6f;

        /// <summary>One end of a tunnel: its root (frame: mouth at the origin, +Z into the tunnel), middle frame and trigger.</summary>
        private class TunnelEnd
        {
            public Transform root;
            public Transform mid;
            /// <summary>A spot just outside the mouth, facing away from it (guide arrows, returns).</summary>
            public Transform front;
            /// <summary>On the floor of the passage inside, where you're handed over to the other end: what the quest arrow leads to.</summary>
            public Transform through;
            public TunnelPassage passage;
            public TunnelGate gate;
            /// <summary>Where the tunnel's mountain stands (local to the area root), for the skylines.</summary>
            public Vector3 mountainCentre;
        }

        /// <summary>What you bump into, from min to max corners in the parent's frame.</summary>
        private static void TBox(Transform parent, string name, float x0, float x1, float y0, float y1, float z0, float z1)
        {
            SolidBox(parent, name, new Vector3((x0 + x1) / 2f, (y0 + y1) / 2f, (z0 + z1) / 2f), new Vector3(x1 - x0, y1 - y0, z1 - z0), Quaternion.identity);
        }

        /// <summary>Which of the three tunnels a world's zones have (Models/Way/Tunnel0-2): Starfall's vaulted passage, Dustwind's timbered cut, Bigdig's riveted pipe.</summary>
        private static int TunnelStyle(ZoneDefinition z) { return IsDesert(z) ? 1 : z != null && z.textureStyle == ZoneTextureStyle.Undercity ? 2 : 0; }

        /// <summary>
        /// A Z-shaped tunnel: from the mouth (local origin, floor level) 9 m straight in (+Z), 10 m to the right (+X), then on
        /// into darkness. The whole of it is one model, its lanterns' light painted in (Models/Way, from
        /// Tools/blender/props_way.py). The swap trigger fills the far half of the middle stretch; the middle frame's +Z
        /// points along it, away from the mouth.
        /// </summary>
        private static TunnelEnd BuildTunnel(Transform parent, string name, Vector3 mouth, Vector3 outward, int style, Material stone, Material floor,
            List<UdonSharpBehaviour> behaviours, bool corner = true)
        {
            var e = new TunnelEnd();
            Transform t = Child(parent, "Gate_Tunnel_" + name, mouth);
            t.localRotation = Quaternion.LookRotation(new Vector3(outward.x, 0f, outward.z).normalized);
            e.root = t;
            Model(t, "Way/Tunnel" + style, Vector3.zero, Quaternion.identity, Vector3.one, "Wall", stone, "Floor", floor, "Glow", new Tint(new Color(1f, 0.8f, 0.48f), 0.85f),
                "Charm", new Tint(style == 2 ? new Color(0.34f, 0.94f, 0.86f) : new Color(0.55f, 0.8f, 1f), 0.75f));
            float hw = TunW / 2f, h = TunH, th = TunT, l1 = TunL1, l2 = TunL2, end = TunL1 + TunL3;
            // floors and ceilings of the three stretches
            TBox(t, "TunnelFloor", -hw, hw, -0.3f, 0.03f, 0f, l1 + hw);
            TBox(t, "TunnelFloor", -hw, l2 + hw, -0.3f, 0.03f, l1 - hw, l1 + hw);
            TBox(t, "TunnelFloor", l2 - hw, l2 + hw, -0.3f, 0.03f, l1 - hw, end);
            TBox(t, "TunnelRoof", -hw - th, hw + th, h, h + th, 0f, l1 + hw + th);
            TBox(t, "TunnelRoof", -hw - th, l2 + hw + th, h, h + th, l1 - hw - th, l1 + hw + th);
            TBox(t, "TunnelRoof", l2 - hw - th, l2 + hw + th, h, h + th, l1 - hw - th, end + th);
            // walls
            TBox(t, "TunnelWall", -hw - th, -hw, -0.3f, h, 0f, l1 + hw + th);
            TBox(t, "TunnelWall", hw, hw + th, -0.3f, h, 0f, l1 - hw);
            TBox(t, "TunnelWall", hw, l2 + hw + th, -0.3f, h, l1 - hw - th, l1 - hw);
            TBox(t, "TunnelWall", -hw - th, l2 - hw, -0.3f, h, l1 + hw, l1 + hw + th);
            TBox(t, "TunnelWall", l2 - hw - th, l2 - hw, -0.3f, h, l1 + hw, end);
            TBox(t, "TunnelWall", l2 + hw, l2 + hw + th, -0.3f, h, l1 - hw - th, end);
            TBox(t, "TunnelEnd", l2 - hw - th, l2 + hw + th, -0.3f, h + th, end, end + th);
            // Closes the outside corner of the Z (between the mouth and the far stretch) so nobody walks round the tunnel,
            // behind the cliff there. (Not where it opens in a wall of rock that's there already.)
            if (corner) TBox(t, "TunnelFacade", hw, l2 + hw + th, -0.3f, h + th, 0f, th);

            e.mid = Child(t, "TunnelMiddle", new Vector3(l2 / 2f, 0f, l1));
            e.mid.localRotation = Quaternion.Euler(0f, 90f, 0f);
            // The trigger starts 0.8 m past the middle, so where you land at the other end is clear of its trigger.
            var trig = Child(e.mid, "Passage", new Vector3(0f, 1.6f, 1.9f));
            var box = trig.gameObject.AddComponent<BoxCollider>();
            box.isTrigger = true;
            box.size = new Vector3(TunW, 3.2f, 2.2f);
            e.passage = UdonSharpUndo.AddComponent<TunnelPassage>(trig.gameObject);
            e.passage.here = e.mid;
            behaviours.Add(e.passage);

            e.through = Child(e.mid, "TunnelThrough", new Vector3(0f, 0.1f, 1.9f));
            e.front = Child(t, "TunnelFront", new Vector3(0f, 0.1f, -3f));
            e.front.localRotation = Quaternion.Euler(0f, 180f, 0f);
            return e;
        }

        /// <summary>
        /// Makes sure nothing solid stands in a tunnel's way: the walk from just outside each tunnel mouth in this area to
        /// the tunnel's middle (where it swaps you to the other end) is tested with physics boxes from knee to head height,
        /// and any wall, railing, edge or prop collider found there (not the tunnel's own walls or its portcullis) is
        /// removed. Merged terrain colliders can't be cut, so those are reported instead. Run while the area is active.
        /// </summary>
        private static void ClearTunnelPaths(Transform area)
        {
            if (area == null) return;
            Physics.SyncTransforms();
            float hw = TunW / 2f - 0.25f;
            var removed = new List<string>();
            foreach (var t in area.GetComponentsInChildren<Transform>(true))
            {
                if (!t.name.StartsWith("Gate_Tunnel_")) continue;
                // (local centre, half size): the mouth stretch from 4 m outside, then the middle stretch to the trigger.
                var boxes = new[]
                {
                    new KeyValuePair<Vector3, Vector3>(new Vector3(0f, 1.35f, (TunL1 - 4f) / 2f), new Vector3(hw, 0.85f, (TunL1 + 4f) / 2f)),
                    new KeyValuePair<Vector3, Vector3>(new Vector3(TunL2 / 2f, 1.35f, TunL1), new Vector3(TunL2 / 2f + hw, 0.85f, hw)),
                };
                foreach (var b in boxes)
                    foreach (var col in Physics.OverlapBox(t.TransformPoint(b.Key), b.Value, t.rotation, ~0, QueryTriggerInteraction.Ignore))
                    {
                        if (col == null || col.transform.IsChildOf(t)) continue;
                        if (col is MeshCollider)
                        {
                            Debug.LogWarning("[WizardsVRC] Something solid (" + col.name + ") is in the way of the tunnel " + t.name + " in " + area.name +
                                             " (merged terrain, so it couldn't be cleared automatically).");
                            continue;
                        }
                        removed.Add(col.name);
                        Object.DestroyImmediate(col);
                    }
            }
            if (removed.Count > 0)
                Debug.Log("[WizardsVRC] Cleared " + removed.Count + " collider(s) out of the tunnel ways in " + area.name + ": " + string.Join(", ", removed) + ".");
        }

        // ------------------------------------------------------------------ where you're put down

        /// <summary>Everywhere a door, a lift, a sigil or a tunnel puts somebody down, and the spots in front of the tunnels.</summary>
        private static List<Transform> Arrivals()
        {
            var spots = new HashSet<Transform>();
            foreach (var t in Object.FindObjectsOfType<TeleportHelper>(true)) if (t.defaultTarget != null) spots.Add(t.defaultTarget);
            foreach (var s in Object.FindObjectsOfType<DungeonSigil>(true))
            {
                if (s.start != null) spots.Add(s.start);
                if (s.outside != null) spots.Add(s.outside);
            }
            foreach (var p in Object.FindObjectsOfType<TunnelPassage>(true))
            {
                Transform front = p.transform.parent != null && p.transform.parent.parent != null ? p.transform.parent.parent.Find("TunnelFront") : null;
                if (front != null) spots.Add(front);
            }
            return spots.ToList();
        }

        /// <summary>
        /// There has to be a floor under you and room to stand wherever you're put down: a spot that hasn't got that (over the edge
        /// of a path that turns off there, in a railing, in the door you came by) moves to the nearest place on its level that has.
        /// Areas are switched on for it, one at a time.
        /// </summary>
        private static void SettleArrivals()
        {
            var moved = new List<string>();
            foreach (var area in Arrivals().GroupBy(t => t.root))
            {
                bool off = !area.Key.gameObject.activeSelf;
                if (off) area.Key.gameObject.SetActive(true);
                Physics.SyncTransforms();
                foreach (var t in area)
                {
                    Vector3 from = t.position, best = from;
                    bool found = false;
                    for (float d = 0f; d < 5f && !found; d += 0.4f)
                        for (int k = 0; k < (d < 0.1f ? 1 : 16) && !found; k++)
                        {
                            // (Back the way you're not facing first: that's where the door or the sigil isn't.)
                            Vector3 p = from + Quaternion.Euler(0f, 180f + (k % 2 == 0 ? 1f : -1f) * ((k + 1) / 2) * 22.5f, 0f) * t.forward * d;
                            found = RoomToStand(p, out best);
                        }
                    if (!found) Debug.LogWarning("[WizardsVRC] " + t.name + " in " + area.Key.name + ": there's nowhere to stand there.");
                    else if ((best - from).magnitude > 0.35f)
                    {
                        t.position = best;
                        moved.Add(t.name + " in " + area.Key.name + " " + (best - from).magnitude.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture) + " m");
                    }
                }
                if (off) area.Key.gameObject.SetActive(false);
            }
            if (moved.Count > 0) Debug.Log("[WizardsVRC] " + moved.Count + " places where you're put down had no floor or no room, and moved: " + string.Join(", ", moved) + ".");
        }

        /// <summary>Is there a floor about here, and room for somebody on it? Then 'at' is just above it.</summary>
        private static bool RoomToStand(Vector3 p, out Vector3 at)
        {
            RaycastHit hit;
            at = p;
            if (!Physics.Raycast(p + Vector3.up * 0.7f, Vector3.down, out hit, 1.4f, ~0, QueryTriggerInteraction.Ignore)) return false;
            if (Physics.CheckCapsule(hit.point + Vector3.up * 0.7f, hit.point + Vector3.up * 1.6f, 0.27f, ~0, QueryTriggerInteraction.Ignore)) return false;
            at = hit.point + Vector3.up * 0.06f;
            return true;
        }

        /// <summary>Stone pillars and a lintel round a tunnel mouth (none if there's no stone: a hub made in Blender has its own there), with a sign over it readable from outside.</summary>
        private static Text TunnelFacade(TunnelEnd e, Material stone, Material gold, string text, Color color)
        {
            Transform t = e.root;
            float hw = TunW / 2f + TunT;
            // Two horned piers with their lanterns and a crown of arch stones (Models/Castle/TunnelMouth), and boxes for the piers.
            // (A little out from the tunnel, clear of the rock it goes into.)
            if (stone != null) Model(t, "Castle/TunnelMouth", new Vector3(0, 0, -0.3f), Quaternion.identity, new Vector3(hw / 2.5f, (TunH + 0.3f) / 4.6f, 1f), "Stone", stone, "Gold", gold, "Glow", new Tint(new Color(1f, 0.8f, 0.48f), 0.9f));
            foreach (float s in new[] { -1f, 1f }) SolidBox(t, "MouthPillar", new Vector3(s * (hw + 0.75f), 2.4f, -0.6f), new Vector3(1.4f, 5.4f, 1.1f), Quaternion.identity);
            // Read from outside, looking in (+Z): the canvas faces the way the reader looks.
            var label = WorldText(t, "TunnelSign", new Vector3(0f, TunH + 3f, -1.2f), Quaternion.identity, new Vector2(1500, 300), 0.005f, text, 56);
            label.color = color;
            // A wide board: the gate swaps its text (locked hint / level range) at runtime, two lines at most.
            DressSign(label, 1320f, 270f);
            return label;
        }

        /// <summary>An iron portcullis across the mouth (with its collider): the gate's barrier, down while it's locked.</summary>
        private static GameObject Portcullis(TunnelEnd e, Material iron)
        {
            var go = Child(e.root, "Portcullis", new Vector3(0f, TunH / 2f, 0.4f)).gameObject;
            go.AddComponent<BoxCollider>().size = new Vector3(TunW, TunH, 0.3f);
            Model(go.transform, "Castle/Grille", Vector3.zero, Quaternion.identity, new Vector3(TunW / 5f, TunH / 5.1f, 1f), "Metal", iron);
            return go;
        }

        /// <summary>The tunnel's footprint (zone-local XZ bounds of its walls), for keeping houses and map edges out of it.</summary>
        private static UnityEngine.Rect TunnelFootprint(TunnelEnd e, Transform zoneRoot)
        {
            float hw = TunW / 2f + TunT;
            var corners = new[] { new Vector3(-hw - 1f, 0, -1f), new Vector3(TunL2 + hw + 1f, 0, -1f), new Vector3(-hw - 1f, 0, TunL1 + TunL3 + 1f),
                                  new Vector3(TunL2 + hw + 1f, 0, TunL1 + TunL3 + 1f) };
            float x0 = float.MaxValue, x1 = float.MinValue, z0 = float.MaxValue, z1 = float.MinValue;
            foreach (var c in corners)
            {
                Vector3 p = zoneRoot.InverseTransformPoint(e.root.TransformPoint(c));
                x0 = Mathf.Min(x0, p.x); x1 = Mathf.Max(x1, p.x); z0 = Mathf.Min(z0, p.z); z1 = Mathf.Max(z1, p.z);
            }
            return UnityEngine.Rect.MinMaxRect(x0, z0, x1, z1);
        }

        /// <summary>The four invisible walls round a map's edge, with a gap wherever a tunnel goes through.</summary>
        private static void EdgeWalls(Transform root, float W, float H, List<UnityEngine.Rect> gaps)
        {
            Transform bounds = Child(root, "Bounds", Vector3.zero);
            // Each edge as a line: (along X or Z, fixed coordinate, half length).
            for (int side = 0; side < 4; side++)
            {
                bool alongX = side < 2;
                float fixedC = side == 0 ? H / 2f : side == 1 ? -H / 2f : side == 2 ? W / 2f : -W / 2f;
                float half = alongX ? W / 2f : H / 2f;
                var cuts = new List<Vector2>();
                foreach (var g in gaps)
                {
                    bool crosses = alongX ? (fixedC >= g.yMin - 1f && fixedC <= g.yMax + 1f) : (fixedC >= g.xMin - 1f && fixedC <= g.xMax + 1f);
                    if (crosses) cuts.Add(alongX ? new Vector2(g.xMin, g.xMax) : new Vector2(g.yMin, g.yMax));
                }
                cuts.Sort((a, b) => a.x.CompareTo(b.x));
                float from = -half;
                var pieces = new List<Vector2>();
                foreach (var c in cuts) { if (c.x > from) pieces.Add(new Vector2(from, c.x)); from = Mathf.Max(from, c.y); }
                if (from < half) pieces.Add(new Vector2(from, half));
                foreach (var p in pieces)
                {
                    float mid = (p.x + p.y) / 2f, len = p.y - p.x;
                    var wall = Child(bounds, "Edge", alongX ? new Vector3(mid, 15f, fixedC) : new Vector3(fixedC, 15f, mid)).gameObject.AddComponent<BoxCollider>();
                    wall.size = alongX ? new Vector3(len, 30f, 1f) : new Vector3(1f, 30f, len);
                }
            }
        }

        // ================================================================== mountains

        /// <summary>
        /// The mountain a street's tunnel runs under, in the tunnel's frame (Models/Crag, from Tools/blender/props_crag.py): over
        /// Starfall's streets two horns of rock with a star hung between them, or a dragon that lay down there and never got up;
        /// over Dustwind's a butte like a howling coyote, or a great stone arch hung with chimes; under Bigdig a smaller head of
        /// rock with the old digging engine stuck in it, or one that was put in irons, on a root that goes 'drop' metres down to
        /// the chasm's floor. A street always has the same one of its pair. Scenery, but for the rock either side of the mouth.
        /// Returns its middle, in the world.
        /// </summary>
        private static Vector3 Mountain(ZoneDefinition z, TunnelEnd e, float drop, Material rock, Material top)
        {
            bool under = InOpenWorld(z);
            int pick = 0;
            foreach (char c in z.zoneKey) pick += c;
            string kind = under ? "Iron" : IsDesert(z) ? "Butte" : "Mount";
            // (Its own foot is a hand uneven: it lies under the street's ground, not through it.)
            Model(e.root, "Crag/" + kind + pick % 2, new Vector3(0f, -0.16f, 0f), Quaternion.identity, Vector3.one, "Rock", rock, "Top", top, "Glow", new Tint(new Color(1f, 0.8f, 0.48f), 0.9f),
                "Charm", new Tint(under ? new Color(0.34f, 0.94f, 0.86f) : IsDesert(z) ? new Color(1f, 0.84f, 0.5f) : new Color(0.55f, 0.8f, 1f), 0.9f));
            if (under) Model(e.root, "Crag/Root", new Vector3(0f, -1.5f, 0f), Quaternion.identity, new Vector3(1f, drop, 1f), "Rock", rock);
            float half = under ? 20f : 38f, hole = TunW / 2f + TunT;
            foreach (float s in new[] { -1f, 1f }) SolidBox(e.root, "Cliff", new Vector3(s * (half + hole) / 2f, 5f, 0.5f), new Vector3(half - hole, 11f, 1.4f), Quaternion.identity);
            return e.root.TransformPoint(new Vector3(TunL2 / 2f, 0f, under ? 12f : 22f));
        }

        // ================================================================== sea and surf

        /// <summary>Material for the open sea: long rolling swells with whitecaps on their crests.</summary>
        private static Material PsxSwellMat()
        {
            return WaterAsset("PSX_SeaSwell", false, m =>
            {
                m.SetColor("_DeepColor", new Color(0.03f, 0.16f, 0.5f));
                m.SetColor("_ShallowColor", new Color(0.15f, 0.5f, 0.92f));
                m.SetFloat("_TileSize", 11f);
                m.SetFloat("_WaveHeight", 0.9f);
                m.SetFloat("_WaveLength", 34f);
                m.SetFloat("_WaveSpeed", 0.9f);
                m.SetFloat("_Shimmer", 0.3f);
                m.SetFloat("_CrestFoam", 0.22f);
                m.SetFloat("_Alpha", 0.92f);
            });
        }

        private static Material PsxSurfMat()
        {
            var shader = Shader.Find("WizardsVRC/PSXSurf");
            if (shader == null) { Debug.LogError("[WizardsVRC] Shader WizardsVRC/PSXSurf is missing; no surf round the island."); return null; }
            Directory.CreateDirectory(MaterialsDir);
            string path = MaterialsDir + "/PSX_Surf.mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(shader);
                mat.mainTexture = TileTexture(WaterTexDir + "/WaterRipple.png");
                AssetDatabase.CreateAsset(mat, path);
            }
            TileVersions(mat, mat.mainTexture as Texture2D);
            mat.SetFloat("_SnapRes", PsxShake);
            EditorUtility.SetDirty(mat);
            return mat;
        }

        /// <summary>A flat ring from radius r0 (UV v = 0, the shore) out to r1 (v = 1), u running round it.</summary>
        private static Mesh SurfRingMesh(float r0, float r1, int segs)
        {
            string name = "PSX_SurfRing_" + Mathf.RoundToInt(r0) + "_" + Mathf.RoundToInt(r1);
            Directory.CreateDirectory(MeshesDir);
            string path = MeshesDir + "/" + name + ".asset";
            var existing = AssetDatabase.LoadAssetAtPath<Mesh>(path);
            if (existing != null) return existing;
            var verts = new List<Vector3>();
            var uvs = new List<Vector2>();
            var idx = new List<int>();
            const int rings = 4;
            for (int i = 0; i <= segs; i++)
            {
                float a = i / (float)segs * Mathf.PI * 2f;
                for (int k = 0; k <= rings; k++)
                {
                    float r = Mathf.Lerp(r0, r1, k / (float)rings);
                    verts.Add(new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r));
                    uvs.Add(new Vector2(i / (float)segs, k / (float)rings));
                }
            }
            for (int i = 0; i < segs; i++)
                for (int k = 0; k < rings; k++)
                {
                    int a = i * (rings + 1) + k, b = a + 1, c = a + rings + 1, d = c + 1;
                    idx.Add(a); idx.Add(b); idx.Add(c); idx.Add(b); idx.Add(d); idx.Add(c);
                }
            var mesh = new Mesh { name = name };
            mesh.SetVertices(verts);
            mesh.SetUVs(0, uvs);
            mesh.SetTriangles(idx, 0);
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            AssetDatabase.CreateAsset(mesh, path);
            return mesh;
        }
    }
}
