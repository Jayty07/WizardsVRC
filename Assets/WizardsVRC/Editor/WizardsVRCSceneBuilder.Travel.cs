using System.Collections.Generic;
using System.IO;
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

        /// <summary>Stone pillars and a lintel round a tunnel mouth (none if there's no stone: a hub made in Blender has its own there), with a sign over it readable from outside.</summary>
        private static Text TunnelFacade(TunnelEnd e, Material stone, Material gold, string text, Color color)
        {
            Transform t = e.root;
            float hw = TunW / 2f + TunT;
            // Tower-footed jambs and a crown of long arch stones (Models/Castle/TunnelMouth), and boxes for the jambs. (A little
            // out from the tunnel, clear of the rock it goes into.)
            if (stone != null) Model(t, "Castle/TunnelMouth", new Vector3(0, 0, -0.3f), Quaternion.identity, new Vector3(hw / 2.5f, (TunH + 0.3f) / 4.6f, 1f), "Stone", stone, "Gold", gold);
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
        /// Twin rocky peaks with a pass between them, standing over a tunnel (in the tunnel's frame: the mountain begins
        /// frontZ in front of the mouth and runs back from there). The rock front facing the area is a cliff, open where
        /// the tunnel goes in; the ground over the whole tunnel is well above its roof; the far sides plunge 'drop' metres
        /// (into the sea round the castle). Snow on the tops. Scenery only (no colliders).
        /// </summary>
        private static Vector3 Mountains(Transform parent, string key, TunnelEnd e, float frontZ, float drop, float scale, Material rock, Material snow)
        {
            float Wm = 48f * scale, Dm = 62f * scale;
            const int nx = 26, nz = 22;
            var heights = new float[nx + 1, nz + 1];
            float peak = 0f;
            float hwT = TunW / 2f + TunT + 1.5f;
            for (int j = 0; j <= nz; j++)
                for (int i = 0; i <= nx; i++)
                {
                    float x = -Wm + 2f * Wm * i / nx, z = frontZ + Dm * j / nz;
                    float h = MountainHeight(x, z, frontZ, Wm, Dm, scale);
                    // Over the tunnel the rock stays well above its roof.
                    if (x > -hwT - 2f && x < TunL2 + hwT + 2f && z < TunL1 + TunL3 + 3f) h = Mathf.Max(h, TunH + TunT + 2.5f * scale + 1.5f);
                    // The far sides fall away below the ground (into the sea).
                    float edge = Mathf.Min((Wm - Mathf.Abs(x)) / Wm, (frontZ + Dm - z) / Dm);
                    h = Mathf.Lerp(-drop, h, Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(edge / 0.18f)));
                    heights[i, j] = h;
                    peak = Mathf.Max(peak, h);
                }

            var verts = new List<Vector3>();
            var rockTris = new List<int>();
            var snowTris = new List<int>();
            for (int j = 0; j <= nz; j++)
                for (int i = 0; i <= nx; i++)
                    verts.Add(new Vector3(-Wm + 2f * Wm * i / nx, heights[i, j], frontZ + Dm * j / nz));
            for (int j = 0; j < nz; j++)
                for (int i = 0; i < nx; i++)
                {
                    int a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1;
                    // PSX-ish: alternate the diagonal so the facets look chiselled.
                    int[] tri = (i + j) % 2 == 0 ? new[] { a, c, b, b, c, d } : new[] { a, c, d, a, d, b };
                    for (int k = 0; k < 6; k += 3)
                    {
                        float avg = (verts[tri[k]].y + verts[tri[k + 1]].y + verts[tri[k + 2]].y) / 3f;
                        var list = avg > peak * 0.7f ? snowTris : rockTris;
                        list.Add(tri[k]); list.Add(tri[k + 1]); list.Add(tri[k + 2]);
                    }
                }
            // Flat-shaded: every triangle its own vertices.
            var fv = new List<Vector3>();
            var fr = new List<int>();
            var fs = new List<int>();
            foreach (int idx in rockTris) { fr.Add(fv.Count); fv.Add(verts[idx]); }
            foreach (int idx in snowTris) { fs.Add(fv.Count); fv.Add(verts[idx]); }
            var mesh = new Mesh { name = "PSX_Mountain_" + key };
            mesh.SetVertices(fv);
            mesh.subMeshCount = 2;
            mesh.SetTriangles(fr, 0);
            mesh.SetTriangles(fs, 1);
            var uv = new List<Vector2>();
            foreach (var v in fv) uv.Add(new Vector2(v.x + v.z, v.y) * 0.125f);
            mesh.SetUVs(0, uv);
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            Directory.CreateDirectory(MeshesDir);
            string path = MeshesDir + "/" + mesh.name + ".asset";
            AssetDatabase.DeleteAsset(path);
            AssetDatabase.CreateAsset(mesh, path);

            var go = new GameObject("Mountain_" + key);
            go.isStatic = true;
            go.transform.SetParent(e.root, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterials = new[] { rock, snow };

            MountainCliff(e, key, heights, nx, Wm, frontZ, drop, scale, rock);
            return e.root.TransformPoint(new Vector3(TunL2 / 2f, 0f, frontZ + Dm * 0.45f));
        }

        /// <summary>
        /// The mountain's front: a crag from its edge down to 'drop' metres below the ground, in ledges and clefts, its foot
        /// spread a little; open where the tunnel's mouth is (the mouth's own stones cover the edges of the hole).
        /// </summary>
        private static void MountainCliff(TunnelEnd e, string key, float[,] heights, int nx, float Wm, float frontZ, float drop, float scale, Material rock)
        {
            float hole = TunW / 2f + TunT, lintel = TunH + TunT;
            var xs = new List<float>();
            for (int i = 0; i <= nx; i++)
            {
                float x = -Wm + 2f * Wm * i / nx;
                if (Mathf.Abs(Mathf.Abs(x) - hole) > 0.6f) xs.Add(x);
            }
            xs.Add(-hole);
            xs.Add(hole);
            xs.Sort();
            System.Func<float, float> top = x =>
            {
                float u = (x + Wm) / (2f * Wm) * nx;
                int i = Mathf.Clamp(Mathf.FloorToInt(u), 0, nx - 1);
                return Mathf.Lerp(heights[i, 0], heights[i + 1, 0], u - i);
            };
            const int rows = 9;
            var at = new Vector3[xs.Count, rows + 1];
            for (int i = 0; i < xs.Count; i++)
            {
                float x = xs[i], crown = top(x);
                bool edge = Mathf.Abs(Mathf.Abs(x) - hole) < 0.01f, over = Mathf.Abs(x) < hole + 0.01f;
                for (int j = 0; j <= rows; j++)
                {
                    // Down from the edge: over the mouth, only as far as its lintel; elsewhere the ground's level is always a row.
                    float y = over ? Mathf.Lerp(Mathf.Max(crown, lintel + 0.5f), lintel, j / (float)rows)
                        : j <= 5 ? Mathf.Lerp(Mathf.Max(crown, 0.3f), 0f, j / 5f) : Mathf.Lerp(0f, -drop, (j - 5f) / (rows - 5f));
                    float ledge = Mathf.Sin(x * 0.9f + y * 1.7f) * 0.5f + Mathf.Sin(x * 2.3f - y * 0.8f + 1.3f) * 0.35f + ((i * 7 + j * 13) % 5 - 2) * 0.12f;
                    float outTo = (j == 0 ? 0f : 0.45f + ledge * 0.55f) * Mathf.Min(1f, scale * 1.2f) + Mathf.Max(0f, -y) * 0.10f;
                    if (edge || over) outTo = Mathf.Min(outTo, 0.35f);
                    float side = j == 0 || edge ? 0f : ((i * 11 + j * 5) % 7 - 3) * 0.07f * Wm / nx;
                    at[i, j] = new Vector3(x + side, y, frontZ - outTo);
                }
            }
            var v = new List<Vector3>();
            var idx = new List<int>();
            System.Action<Vector3, Vector3, Vector3> face = (a, b, c) => { foreach (var p in new[] { a, b, c }) { idx.Add(v.Count); v.Add(p); } };
            for (int i = 0; i + 1 < xs.Count; i++)
                for (int j = 0; j < rows; j++)
                {
                    // (A column that starts at the hole's edge comes down beside it, not across it.)
                    Vector3 a = at[i, j], b = at[i + 1, j], c = at[i, j + 1], d = at[i + 1, j + 1];
                    bool leftIn = Mathf.Abs(xs[i]) < hole + 0.01f, rightIn = Mathf.Abs(xs[i + 1]) < hole + 0.01f;
                    if (leftIn != rightIn)
                    {
                        // Beside the mouth: its own rows, straight down the hole's edge.
                        int k = leftIn ? i : i + 1, far = leftIn ? i + 1 : i;
                        Vector3 p0 = at[far, j], p1 = at[far, j + 1];
                        Vector3 q0 = new Vector3(xs[k], j == 0 ? at[k, 0].y : p0.y, frontZ - 0.2f), q1 = new Vector3(xs[k], p1.y, frontZ - 0.2f);
                        a = leftIn ? q0 : p0; c = leftIn ? q1 : p1; b = leftIn ? p0 : q0; d = leftIn ? p1 : q1;
                    }
                    if ((i + j) % 2 == 0) { face(a, b, c); face(b, d, c); }
                    else { face(a, b, d); face(a, d, c); }
                }
            var mesh = new Mesh { name = "PSX_Cliff_" + key };
            mesh.SetVertices(v);
            mesh.SetTriangles(idx, 0);
            var uv = new List<Vector2>();
            foreach (var p in v) uv.Add(new Vector2(p.x, p.y) * 0.125f);
            mesh.SetUVs(0, uv);
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            string path = MeshesDir + "/" + mesh.name + ".asset";
            AssetDatabase.DeleteAsset(path);
            AssetDatabase.CreateAsset(mesh, path);
            var go = new GameObject("Cliff_" + key);
            go.isStatic = true;
            go.transform.SetParent(e.root, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial = rock;
            // What you'd bump into: the rock either side of the mouth, as high as anybody jumps.
            foreach (float s in new[] { -1f, 1f }) SolidBox(e.root, "Cliff", new Vector3(s * (Wm + hole) / 2f, 5f, frontZ + 0.3f), new Vector3(Wm - hole, 11f, 1.4f), Quaternion.identity);
        }

        /// <summary>Two peaks either side of the tunnel's line with a pass over it, plus some rolling rock.</summary>
        private static float MountainHeight(float x, float z, float frontZ, float Wm, float Dm, float scale)
        {
            float h = 0f;
            var peaks = new[]
            {
                new Vector4(-Wm * 0.5f, frontZ + Dm * 0.5f, 56f * scale, Wm * 0.62f),
                new Vector4(Wm * 0.56f, frontZ + Dm * 0.46f, 47f * scale, Wm * 0.56f),
                new Vector4(-Wm * 0.1f, frontZ + Dm * 0.92f, 34f * scale, Wm * 0.45f),
            };
            foreach (var p in peaks)
            {
                float d = new Vector2(x - p.x, z - p.y).magnitude / p.w;
                if (d < 1f) h = Mathf.Max(h, p.z * Mathf.Pow(1f - d, 1.25f));
            }
            // The pass: a low saddle between the peaks, and rough rock everywhere.
            h = Mathf.Max(h, 9f * scale * Mathf.Clamp01(1f - Mathf.Abs(z - frontZ - Dm * 0.45f) / (Dm * 0.6f)));
            h += (Mathf.Sin(x * 0.37f + z * 0.21f) + Mathf.Sin(x * 0.11f - z * 0.43f)) * 1.4f * scale;
            return h;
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
