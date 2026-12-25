using System.Collections.Generic;
using System.Text;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The geometry audit: a last look over the built scene before its scenery is merged, while every piece is still its
    /// own object. It measures what was actually built, so it finds things wherever they come from (a builder, a map, your
    /// own edits to the world data). It reports, without changing anything:
    ///   - Floating scenery: groups of static pieces of some size that touch neither the ground, the water, a floor nor
    ///     anything standing on those. Some of these are meant to hang in the air: the list is for looking at.
    /// What it finds is written to the Console under "[WizardsVRC Audit]", with each object's path and place, so that it can
    /// be put right where it is built. It looks at static scenery only: nothing switched off (zones count as on), nothing in
    /// MyChanges. If it fails for any reason the build carries on without it.
    /// (It used to mend two more things, blocks lying in one plane and signs sunk in them, when the world was built of blocks.)
    ///
    /// Sudden drops and water at the wrong height come from the maps and are checked there (WorldValidator's height warnings,
    /// and the terrain builder).
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const float AuditCell = 6f;
        private const float AuditGroundCell = 4f;
        private const int AuditListed = 40;
        private static readonly Regex AuditGroundNames = new Regex("^(TerrainMesh_|Ground$|IsleTop$|IsleCliff$|Sea$|OuterSea|Water$|WaterStep$|CloudSea)|(Floor|Ceiling)$");
        private static readonly Regex AuditFloatsOnPurpose = new Regex("sky|cloud|sun|moon|star|float|hover|drift|chandelier|hang|beam|shaft|searchlight|comet|wisp|orb|mote|glow|flame|smoke|steam",
            RegexOptions.IgnoreCase);

        private static HashSet<GameObject> _auditAreas;
        private static Dictionary<Transform, bool> _auditParents;

        /// <summary>
        /// Runs the audit over the scene (see the class summary). 'areas' are the zone roots that are switched off until
        /// someone is in them: their scenery is audited all the same. Never throws.
        /// </summary>
        private static void AuditGeometry(Scene scene, List<GameObject> areas)
        {
            try
            {
                _auditAreas = new HashSet<GameObject>();
                if (areas != null) foreach (var a in areas) if (a != null) _auditAreas.Add(a);
                _auditParents = new Dictionary<Transform, bool>();
                var log = new StringBuilder();
                var filters = new List<MeshFilter>();
                foreach (var root in scene.GetRootGameObjects())
                    foreach (var mf in root.GetComponentsInChildren<MeshFilter>(true))
                    {
                        if (mf.sharedMesh == null || !AuditPlaced(mf.gameObject)) continue;
                        var r = mf.GetComponent<MeshRenderer>();
                        if (r != null && r.enabled) filters.Add(mf);
                    }
                int floating = AuditFloating(filters, log);
                Debug.Log("[WizardsVRC Audit] " + filters.Count + " pieces looked at. Floating scenery: " + floating + " group(s) touch nothing that stands on the ground (some may be meant to).\n" + log);
            }
            catch (System.Exception e)
            {
                Debug.LogWarning("[WizardsVRC Audit] The geometry audit stopped early (the build is unaffected): " + e.Message + "\n" + e.StackTrace);
            }
            finally
            {
                _auditAreas = null;
                _auditParents = null;
            }
        }

        private static string AuditPath(Transform t)
        {
            var sb = new StringBuilder(t.name);
            int depth = 0;
            for (Transform p = t.parent; p != null && depth < 5; p = p.parent, depth++) sb.Insert(0, p.name + "/");
            return sb.ToString();
        }

        private static string AuditAt(Vector3 p) { return "(" + p.x.ToString("0.0") + ", " + p.y.ToString("0.0") + ", " + p.z.ToString("0.0") + ")"; }

        /// <summary>
        /// Is this object part of the world as players will find it: switched on (a zone that waits switched off for its
        /// players counts as on), and not one of your own MyChanges objects or the spell animations?
        /// </summary>
        private static bool AuditPlaced(GameObject go)
        {
            if (!go.activeSelf || go.name == MyChangesName) return false;
            Transform parent = go.transform.parent;
            if (parent == null) return true;
            bool ok;
            if (_auditParents.TryGetValue(parent, out ok)) return ok;
            ok = true;
            for (Transform p = parent; p != null; p = p.parent)
                if (p.name == MyChangesName || p.name == "SpellAnimations" || (!p.gameObject.activeSelf && !_auditAreas.Contains(p.gameObject))) { ok = false; break; }
            _auditParents[parent] = ok;
            return ok;
        }

        /// <summary>A mesh's bounds in the world, from its transform (a renderer's own bounds are not kept up while its zone is switched off).</summary>
        private static Bounds AuditBounds(Transform t, Bounds local)
        {
            Vector3 c = t.TransformPoint(local.center);
            Vector3 x = t.TransformVector(new Vector3(local.extents.x, 0f, 0f)), y = t.TransformVector(new Vector3(0f, local.extents.y, 0f)),
                    z = t.TransformVector(new Vector3(0f, 0f, local.extents.z));
            var e = new Vector3(Mathf.Abs(x.x) + Mathf.Abs(y.x) + Mathf.Abs(z.x), Mathf.Abs(x.y) + Mathf.Abs(y.y) + Mathf.Abs(z.y), Mathf.Abs(x.z) + Mathf.Abs(y.z) + Mathf.Abs(z.z));
            return new Bounds(c, e * 2f);
        }

        private static long AuditKey(int x, int y, int z) { return ((long)(x & 0x1FFFFF) << 42) | ((long)(y & 0x1FFFFF) << 21) | (long)(z & 0x1FFFFF); }

        private static Vector3Int AuditCellOf(Vector3 p)
        {
            return new Vector3Int(Mathf.FloorToInt(p.x / AuditCell), Mathf.FloorToInt(p.y / AuditCell), Mathf.FloorToInt(p.z / AuditCell));
        }

        // ------------------------------------------------------------------ floating scenery

        /// <summary>
        /// Groups of static pieces whose bounds touch each other (within 6 cm) but touch neither the ground nor anything
        /// that does, where the group has a piece of 8 m3 or more. The ground is the terrain, the water, the floors and
        /// anything flat and very wide, taken triangle by triangle (so a hill hanging over a low street is not grounded
        /// by the high street beside it). Pieces under 40 cm are left out. Reported, largest first.
        /// </summary>
        private static int AuditFloating(List<MeshFilter> filters, StringBuilder log)
        {
            var pieces = new List<MeshFilter>();
            var bounds = new List<Bounds>();
            var slabs = new List<Bounds>();
            var ground = new Dictionary<long, List<Vector2>>();
            foreach (var mf in filters)
            {
                Bounds b = AuditBounds(mf.transform, mf.sharedMesh.bounds);
                bool named = AuditGroundNames.IsMatch(mf.name);
                bool wide = mf.gameObject.isStatic && (b.size.x >= 30f || b.size.z >= 30f) && b.size.y < 1.5f;
                if (named || wide)
                {
                    if (b.size.y < 0.6f) slabs.Add(b);
                    else AuditGroundMesh(mf, ground, slabs);
                    continue;
                }
                if (!mf.gameObject.isStatic || Mathf.Max(b.size.x, Mathf.Max(b.size.y, b.size.z)) < 0.4f) continue;
                pieces.Add(mf);
                bounds.Add(b);
            }
            int n = pieces.Count;
            var parent = new int[n];
            for (int i = 0; i < n; i++) parent[i] = i;
            System.Func<int, int> find = null;
            find = i => { while (parent[i] != i) { parent[i] = parent[parent[i]]; i = parent[i]; } return i; };

            // Pieces that touch are one group.
            var grid = new Dictionary<long, List<int>>();
            var wideOnes = new List<int>();
            for (int i = 0; i < n; i++)
            {
                Vector3Int a = AuditCellOf(bounds[i].min - Vector3.one * 0.06f), b = AuditCellOf(bounds[i].max + Vector3.one * 0.06f);
                if ((long)(b.x - a.x + 1) * (b.y - a.y + 1) * (b.z - a.z + 1) > 4096) { wideOnes.Add(i); continue; }
                Bounds grown = bounds[i];
                grown.Expand(0.12f);
                for (int x = a.x; x <= b.x; x++)
                    for (int y = a.y; y <= b.y; y++)
                        for (int z = a.z; z <= b.z; z++)
                        {
                            long key = AuditKey(x, y, z);
                            List<int> l;
                            if (!grid.TryGetValue(key, out l)) grid[key] = l = new List<int>();
                            foreach (int j in l)
                                if (grown.Intersects(bounds[j]))
                                {
                                    int ri = find(i), rj = find(j);
                                    if (ri != rj) parent[ri] = rj;
                                }
                            l.Add(i);
                        }
            }
            // (The few very wide pieces are compared with everything.)
            foreach (int w in wideOnes)
            {
                Bounds grown = bounds[w];
                grown.Expand(0.12f);
                for (int j = 0; j < n; j++)
                    if (j != w && grown.Intersects(bounds[j]))
                    {
                        int ri = find(w), rj = find(j);
                        if (ri != rj) parent[ri] = rj;
                    }
            }

            // A group stands if any piece of it touches the ground.
            var stands = new HashSet<int>();
            for (int i = 0; i < n; i++)
            {
                int root = find(i);
                if (!stands.Contains(root) && AuditOnGround(bounds[i], ground, slabs)) stands.Add(root);
            }
            var biggest = new Dictionary<int, int>();
            var count = new Dictionary<int, int>();
            for (int i = 0; i < n; i++)
            {
                int root = find(i);
                if (stands.Contains(root)) continue;
                int c;
                count[root] = count.TryGetValue(root, out c) ? c + 1 : 1;
                int big;
                if (!biggest.TryGetValue(root, out big) || AuditVolume(bounds[i]) > AuditVolume(bounds[big])) biggest[root] = i;
            }
            var found = new List<int>();
            foreach (var kv in biggest)
                if (AuditVolume(bounds[kv.Value]) >= 8f && !AuditFloatsOnPurpose.IsMatch(pieces[kv.Value].name)) found.Add(kv.Value);
            found.Sort((a, b) => AuditVolume(bounds[b]).CompareTo(AuditVolume(bounds[a])));
            for (int k = 0; k < found.Count && k < AuditListed; k++)
            {
                int i = found[k];
                Vector3 s = bounds[i].size;
                log.Append("  floating: ").Append(AuditPath(pieces[i].transform)).Append(" at ").Append(AuditAt(bounds[i].center)).Append(", ")
                   .Append(s.x.ToString("0.0")).Append(" x ").Append(s.y.ToString("0.0")).Append(" x ").Append(s.z.ToString("0.0")).Append(" m, with ")
                   .Append(count[find(i)] - 1).Append(" other piece(s): its foot is at ").Append(bounds[i].min.y.ToString("0.0"))
                   .Append(" m and no ground, water or floor reaches it.\n");
            }
            if (found.Count > AuditListed) log.Append("  ... and ").Append(found.Count - AuditListed).Append(" more floating groups.\n");
            return found.Count;
        }

        private static float AuditVolume(Bounds b) { return b.size.x * b.size.y * b.size.z; }

        private static long AuditGroundKey(int x, int z) { return ((long)(x & 0x3FFFFFF) << 26) | (long)(z & 0x3FFFFFF); }

        /// <summary>Files a ground mesh's triangles by the 4 m squares they lie over, each with the heights it spans there.</summary>
        private static void AuditGroundMesh(MeshFilter mf, Dictionary<long, List<Vector2>> ground, List<Bounds> slabs)
        {
            Vector3[] verts = mf.sharedMesh.vertices;
            int[] tris = mf.sharedMesh.triangles;
            Matrix4x4 m = mf.transform.localToWorldMatrix;
            for (int i = 0; i < verts.Length; i++) verts[i] = m.MultiplyPoint3x4(verts[i]);
            for (int i = 0; i + 2 < tris.Length; i += 3) AuditGroundTriangle(verts[tris[i]], verts[tris[i + 1]], verts[tris[i + 2]], 0, ground, slabs);
        }

        /// <summary>
        /// One ground triangle: filed under the squares its outline covers with the heights it spans. A big steep one (a
        /// cliff's side running across the grid) is cut in four first, so its heights are not claimed for the whole
        /// square it crosses; a very big flat one is kept as a slab.
        /// </summary>
        private static void AuditGroundTriangle(Vector3 a, Vector3 b, Vector3 c, int depth, Dictionary<long, List<Vector2>> ground, List<Bounds> slabs)
        {
            Vector3 lo = Vector3.Min(a, Vector3.Min(b, c)), hi = Vector3.Max(a, Vector3.Max(b, c));
            int x0 = Mathf.FloorToInt(lo.x / AuditGroundCell), x1 = Mathf.FloorToInt(hi.x / AuditGroundCell);
            int z0 = Mathf.FloorToInt(lo.z / AuditGroundCell), z1 = Mathf.FloorToInt(hi.z / AuditGroundCell);
            long squares = (long)(x1 - x0 + 1) * (z1 - z0 + 1);
            bool steep = hi.y - lo.y > 1f;
            if (depth < 6 && squares > (steep ? 16 : 400))
            {
                if (!steep)
                {
                    var big = new Bounds();
                    big.SetMinMax(lo, hi);
                    slabs.Add(big);
                    return;
                }
                Vector3 ab = (a + b) * 0.5f, bc = (b + c) * 0.5f, ca = (c + a) * 0.5f;
                AuditGroundTriangle(a, ab, ca, depth + 1, ground, slabs);
                AuditGroundTriangle(ab, b, bc, depth + 1, ground, slabs);
                AuditGroundTriangle(ca, bc, c, depth + 1, ground, slabs);
                AuditGroundTriangle(ab, bc, ca, depth + 1, ground, slabs);
                return;
            }
            if (squares > 400)
            {
                var big = new Bounds();
                big.SetMinMax(lo, hi);
                slabs.Add(big);
                return;
            }
            for (int x = x0; x <= x1; x++)
                for (int z = z0; z <= z1; z++)
                {
                    long key = AuditGroundKey(x, z);
                    List<Vector2> spans;
                    if (!ground.TryGetValue(key, out spans)) ground[key] = spans = new List<Vector2>(2);
                    bool joined = false;
                    for (int k = 0; k < spans.Count && !joined; k++)
                        if (lo.y <= spans[k].y + 0.05f && hi.y >= spans[k].x - 0.05f)
                        {
                            spans[k] = new Vector2(Mathf.Min(spans[k].x, lo.y), Mathf.Max(spans[k].y, hi.y));
                            joined = true;
                        }
                    if (!joined) spans.Add(new Vector2(lo.y, hi.y));
                }
        }

        /// <summary>Does a piece (its bounds) reach the ground: is some ground, water or floor within 30 cm of it?</summary>
        private static bool AuditOnGround(Bounds b, Dictionary<long, List<Vector2>> ground, List<Bounds> slabs)
        {
            Bounds grown = b;
            grown.Expand(0.6f);
            float y0 = grown.min.y, y1 = grown.max.y;
            int x0 = Mathf.FloorToInt(grown.min.x / AuditGroundCell), x1 = Mathf.FloorToInt(grown.max.x / AuditGroundCell);
            int z0 = Mathf.FloorToInt(grown.min.z / AuditGroundCell), z1 = Mathf.FloorToInt(grown.max.z / AuditGroundCell);
            if ((long)(x1 - x0 + 1) * (z1 - z0 + 1) > 40000) return true;      // (hundreds of metres across: not a thing to call floating)
            for (int x = x0; x <= x1; x++)
                for (int z = z0; z <= z1; z++)
                {
                    List<Vector2> spans;
                    if (!ground.TryGetValue(AuditGroundKey(x, z), out spans)) continue;
                    foreach (Vector2 s in spans) if (s.x <= y1 && s.y >= y0) return true;
                }
            foreach (Bounds s in slabs) if (s.Intersects(grown)) return true;
            return false;
        }
    }
}
