using System.Collections.Generic;
using System.Text;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The geometry audit: a last look over the built scene before its scenery is merged, while every block is still its
    /// own object. It measures what was actually built, so it catches artifacts wherever they come from (a builder, a
    /// map, your own edits to the world data), and it mends the two kinds that have one safe mend:
    ///   - Z-fighting: two static blocks with a face each in the same plane, facing the same way, that overlap and have
    ///     different materials, so the two surfaces flicker through each other. The smaller block is moved 1 cm out along
    ///     that face and so lies cleanly on top. Left alone, and only counted: pairs with the same material (they shade
    ///     alike) and undersides (nearly all of those are blocks standing side by side on the ground).
    ///   - Buried signs: an upright flat piece that is there to be seen (a banner, a flag, a sign, a poster, a window, a
    ///     plaque...) whose face lies inside a solid block or an upright tower or pillar, behind its surface. It is
    ///     pushed out through the nearer face until it lies on that surface; more than 1.2 m deep it is only reported.
    /// And it reports, without changing anything:
    ///   - Floating scenery: groups of static pieces of some size that touch neither the ground, the water, a floor nor
    ///     anything standing on those. Some of these are meant to hang in the air: the list is for looking at.
    /// Everything it does is written to the Console under "[WizardsVRC Audit]", with each object's path and place, so
    /// that what was mended here can be put right where it is built. It only reads and nudges static scenery: nothing
    /// that isn't static, nothing switched off (zones count as on), nothing in MyChanges. If it fails for any reason the
    /// build carries on without it.
    ///
    /// What it cannot see: for the first two checks anything that isn't a block (terrain meshes, rounded shapes), and
    /// whether a face is in anyone's view at all. Sudden drops and water at the wrong height come from the maps and are
    /// checked there (WorldValidator's height warnings, and the terrain builder).
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const float AuditNudge = 0.01f;
        private const float AuditCell = 6f;
        private const float AuditMaxPush = 1.2f;
        private const float AuditGroundCell = 4f;
        private const int AuditListed = 40;
        private static readonly Regex AuditSignNames = new Regex("banner|pennant|flag(?!stone)|sign(?!al)|plaque|poster|emblem|symbol|window|slit|lancet|neon|label|notice|nameplate|gauge",
            RegexOptions.IgnoreCase);
        private static readonly Regex AuditGroundNames = new Regex("^(TerrainMesh_|Ground$|IsleTop$|IsleCliff$|Sea$|OuterSea|Water$|WaterStep$|CloudSea)|(Floor|Ceiling)$");
        private static readonly Regex AuditFloatsOnPurpose = new Regex("sky|cloud|sun|moon|star|float|hover|drift|chandelier|hang|beam|shaft|searchlight|comet|wisp|orb|mote|glow|flame|smoke|steam",
            RegexOptions.IgnoreCase);

        private static HashSet<GameObject> _auditAreas;
        private static Dictionary<Transform, bool> _auditParents;

        private class AuditBox
        {
            public Transform t;
            public Material mat;
            public Vector3 c;
            public Vector3 ax0, ax1, ax2;      // unit axes
            public Vector3 half;               // half sizes along them
            public Vector3 min, max;           // its bounds as built, a little grown (they are not moved with it)
            public float volume;
            public int[] moved;                // how often each of its six faces has been moved out
            public Vector3 Axis(int i) { return i == 0 ? ax0 : i == 1 ? ax1 : ax2; }
        }

        private class AuditPillar
        {
            public Transform t;
            public Vector3 c;
            public float radius, halfHeight;   // radius: to the flats of an eight-sided one
            public Vector3[] flats;            // the outward normals of an eight-sided one's sides (null: round)
        }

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
                var probe = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Mesh cube = probe.GetComponent<MeshFilter>().sharedMesh;
                Object.DestroyImmediate(probe);
                probe = GameObject.CreatePrimitive(PrimitiveType.Quad);
                Mesh quad = probe.GetComponent<MeshFilter>().sharedMesh;
                Object.DestroyImmediate(probe);

                var filters = new List<MeshFilter>();
                foreach (var root in scene.GetRootGameObjects())
                    foreach (var mf in root.GetComponentsInChildren<MeshFilter>(true))
                    {
                        if (mf.sharedMesh == null || !AuditPlaced(mf.gameObject)) continue;
                        var r = mf.GetComponent<MeshRenderer>();
                        if (r != null && r.enabled) filters.Add(mf);
                    }
                var boxes = AuditCollectBoxes(filters, cube);
                int giant;
                var grid = AuditGrid(boxes, out giant);
                int same, under, stubborn;
                int zfights = AuditZFighting(boxes, grid, log, out same, out under, out stubborn);
                int reported;
                int pushed = AuditBuriedSigns(filters, boxes, grid, quad, log, out reported);
                int floating = AuditFloating(filters, log);
                Debug.Log("[WizardsVRC Audit] " + boxes.Count + " static blocks checked. Z-fighting: " + zfights + " block face(s) moved " + (AuditNudge * 100f).ToString("0.#") +
                          " cm clear of a face they lay in one plane with" + (stubborn > 0 ? " (" + stubborn + " pair(s) still do: stacked more than four deep)" : "") + "; left alone: " +
                          same + " pair(s) of one material, " + under + " on undersides" + (giant > 0 ? ", " + giant + " very large block(s) not compared" : "") +
                          ". Buried signs and banners: " + pushed + " moved out onto the surface they were behind, " + reported +
                          " too deep to move. Floating scenery: " + floating + " group(s) touch nothing that stands on the ground (some may be meant to).\n" + log);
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

        private static List<AuditBox> AuditCollectBoxes(List<MeshFilter> filters, Mesh cube)
        {
            var list = new List<AuditBox>();
            foreach (var mf in filters)
            {
                if (mf.sharedMesh != cube || !mf.gameObject.isStatic) continue;
                Transform t = mf.transform;
                Vector3 s = t.lossyScale;
                var b = new AuditBox
                {
                    t = t, mat = mf.GetComponent<MeshRenderer>().sharedMaterial, c = t.position, ax0 = t.right, ax1 = t.up, ax2 = t.forward,
                    half = new Vector3(Mathf.Abs(s.x), Mathf.Abs(s.y), Mathf.Abs(s.z)) * 0.5f,
                };
                b.volume = b.half.x * b.half.y * b.half.z * 8f;
                if (b.volume <= 0f) continue;
                Bounds wb = AuditBounds(t, mf.sharedMesh.bounds);
                b.min = wb.min - Vector3.one * 0.05f;
                b.max = wb.max + Vector3.one * 0.05f;
                list.Add(b);
            }
            return list;
        }

        private static long AuditKey(int x, int y, int z) { return ((long)(x & 0x1FFFFF) << 42) | ((long)(y & 0x1FFFFF) << 21) | (long)(z & 0x1FFFFF); }

        private static Vector3Int AuditCellOf(Vector3 p)
        {
            return new Vector3Int(Mathf.FloorToInt(p.x / AuditCell), Mathf.FloorToInt(p.y / AuditCell), Mathf.FloorToInt(p.z / AuditCell));
        }

        /// <summary>The boxes filed under every grid cell their bounds touch (not the very large ones: 'giant' counts those).</summary>
        private static Dictionary<long, List<int>> AuditGrid(List<AuditBox> boxes, out int giant)
        {
            var grid = new Dictionary<long, List<int>>();
            giant = 0;
            for (int i = 0; i < boxes.Count; i++)
            {
                Vector3Int a = AuditCellOf(boxes[i].min), b = AuditCellOf(boxes[i].max);
                long cells = (long)(b.x - a.x + 1) * (b.y - a.y + 1) * (b.z - a.z + 1);
                if (cells > 4096) { giant++; continue; }
                for (int x = a.x; x <= b.x; x++)
                    for (int y = a.y; y <= b.y; y++)
                        for (int z = a.z; z <= b.z; z++)
                        {
                            long key = AuditKey(x, y, z);
                            List<int> l;
                            if (!grid.TryGetValue(key, out l)) grid[key] = l = new List<int>();
                            l.Add(i);
                        }
            }
            return grid;
        }

        // ------------------------------------------------------------------ z-fighting

        /// <summary>
        /// Moves the smaller block of every flickering pair out along the shared face, in up to four rounds (moving one
        /// block off another can lay it level with a third that was moved off the same face). Returns how many block
        /// faces were moved.
        /// </summary>
        private static int AuditZFighting(List<AuditBox> boxes, Dictionary<long, List<int>> grid, StringBuilder log, out int sameMaterial, out int undersides, out int stubborn)
        {
            sameMaterial = 0;
            undersides = 0;
            stubborn = 0;
            int moved = 0;
            for (int round = 0; round < 4; round++)
            {
                int movedNow = 0;
                stubborn = 0;
                foreach (var kv in grid)
                {
                    var l = kv.Value;
                    for (int i = 0; i < l.Count; i++)
                        for (int j = i + 1; j < l.Count; j++)
                        {
                            AuditBox A = boxes[l[i]], B = boxes[l[j]];
                            // Each pair once: in the cell that holds the low corner of where their bounds overlap.
                            Vector3 lo = Vector3.Max(A.min, B.min), hi = Vector3.Min(A.max, B.max);
                            if (lo.x > hi.x || lo.y > hi.y || lo.z > hi.z) continue;
                            Vector3Int home = AuditCellOf(lo);
                            if (AuditKey(home.x, home.y, home.z) != kv.Key) continue;
                            int faceA, faceB;
                            Vector3 n;
                            float area;
                            if (!AuditCoplanar(A, B, out faceA, out faceB, out n, out area)) continue;
                            if (A.mat == B.mat) { if (round == 0) sameMaterial++; continue; }
                            if (n.y < -0.9f) { if (round == 0) undersides++; continue; }
                            // The smaller block moves out.
                            bool moveA = A.volume <= B.volume;
                            AuditBox m = moveA ? A : B;
                            int face = moveA ? faceA : faceB;
                            if (m.moved == null) m.moved = new int[6];
                            if (m.moved[face] >= 4) { stubborn++; continue; }
                            m.moved[face]++;
                            m.t.position += n * AuditNudge;
                            m.c += n * AuditNudge;
                            movedNow++;
                            if (m.moved[face] > 1) continue;
                            moved++;
                            if (moved <= AuditListed)
                                log.Append("  z-fight: ").Append(AuditPath(m.t)).Append(" at ").Append(AuditAt(m.c)).Append(" lay in one plane with ")
                                   .Append(AuditPath((moveA ? B : A).t)).Append(" over ").Append(area.ToString("0.00")).Append(" m2 (facing ").Append(AuditFacing(n))
                                   .Append("); moved out.\n");
                        }
                }
                if (movedNow == 0) break;
            }
            if (moved > AuditListed) log.Append("  ... and ").Append(moved - AuditListed).Append(" more z-fights mended.\n");
            return moved;
        }

        private static string AuditFacing(Vector3 n)
        {
            if (n.y > 0.7f) return "up";
            if (n.y < -0.7f) return "down";
            return Mathf.Abs(n.x) > Mathf.Abs(n.z) ? (n.x > 0f ? "east" : "west") : (n.z > 0f ? "north" : "south");
        }

        /// <summary>
        /// Do the two boxes have a face each in one plane, facing the same way, overlapping by more than a hand's area?
        /// Gives the faces (0..5: axis * 2 + (1 if it faces along the axis)), their shared normal and the overlap.
        /// </summary>
        private static bool AuditCoplanar(AuditBox A, AuditBox B, out int faceA, out int faceB, out Vector3 normal, out float area)
        {
            faceA = faceB = 0;
            normal = Vector3.up;
            area = 0f;
            for (int a = 0; a < 3; a++)
                for (int sa = -1; sa <= 1; sa += 2)
                {
                    Vector3 n = A.Axis(a) * sa;
                    float dA = Vector3.Dot(n, A.c) + A.half[a];
                    for (int b = 0; b < 3; b++)
                        for (int sb = -1; sb <= 1; sb += 2)
                        {
                            Vector3 m = B.Axis(b) * sb;
                            if (Vector3.Dot(n, m) < 0.9995f) continue;
                            float dB = Vector3.Dot(n, B.c) + B.half[b];
                            if (Mathf.Abs(dA - dB) > 0.0015f) continue;
                            // B's face as a quad in the frame of A's face, clipped to A's rectangle.
                            Vector3 u = A.Axis((a + 1) % 3), v = A.Axis((a + 2) % 3);
                            float hu = A.half[(a + 1) % 3], hv = A.half[(a + 2) % 3];
                            Vector3 bu = B.Axis((b + 1) % 3) * B.half[(b + 1) % 3], bv = B.Axis((b + 2) % 3) * B.half[(b + 2) % 3];
                            Vector3 bc = B.c + m * B.half[b] - A.c;
                            var poly = new List<Vector2>(8);
                            poly.Add(new Vector2(Vector3.Dot(bc - bu - bv, u), Vector3.Dot(bc - bu - bv, v)));
                            poly.Add(new Vector2(Vector3.Dot(bc + bu - bv, u), Vector3.Dot(bc + bu - bv, v)));
                            poly.Add(new Vector2(Vector3.Dot(bc + bu + bv, u), Vector3.Dot(bc + bu + bv, v)));
                            poly.Add(new Vector2(Vector3.Dot(bc - bu + bv, u), Vector3.Dot(bc - bu + bv, v)));
                            float over = AuditClipArea(poly, hu, hv);
                            if (over < 0.01f || over <= area) continue;
                            area = over;
                            faceA = a * 2 + (sa > 0 ? 1 : 0);
                            faceB = b * 2 + (sb > 0 ? 1 : 0);
                            normal = n;
                        }
                }
            return area > 0f;
        }

        /// <summary>The area of a convex polygon inside the rectangle -hu..hu by -hv..hv.</summary>
        private static float AuditClipArea(List<Vector2> poly, float hu, float hv)
        {
            for (int side = 0; side < 4 && poly.Count > 2; side++)
            {
                var next = new List<Vector2>(poly.Count + 2);
                for (int i = 0; i < poly.Count; i++)
                {
                    Vector2 p = poly[i], q = poly[(i + 1) % poly.Count];
                    float dp = side == 0 ? hu - p.x : side == 1 ? p.x + hu : side == 2 ? hv - p.y : p.y + hv;
                    float dq = side == 0 ? hu - q.x : side == 1 ? q.x + hu : side == 2 ? hv - q.y : q.y + hv;
                    if (dp >= 0f) next.Add(p);
                    if ((dp >= 0f) != (dq >= 0f)) next.Add(Vector2.Lerp(p, q, dp / (dp - dq)));
                }
                poly = next;
            }
            if (poly.Count < 3) return 0f;
            float twice = 0f;
            for (int i = 0; i < poly.Count; i++)
            {
                Vector2 p = poly[i], q = poly[(i + 1) % poly.Count];
                twice += p.x * q.y - q.x * p.y;
            }
            return Mathf.Abs(twice) * 0.5f;
        }

        // ------------------------------------------------------------------ buried signs

        /// <summary>
        /// Upright flat pieces with a sign's name (a thin block, or a flat quad, which shows its face to its own -Z)
        /// whose face is inside a solid block or an upright pillar: moved out onto that surface. Returns how many were
        /// moved; 'reported' counts those too deep to move.
        /// </summary>
        private static int AuditBuriedSigns(List<MeshFilter> filters, List<AuditBox> boxes, Dictionary<long, List<int>> grid, Mesh quad, StringBuilder log, out int reported)
        {
            reported = 0;
            // Upright towers, pillars and tanks: the builder's own eight-sided cylinder and Unity's round one.
            var pillars = new List<AuditPillar>();
            foreach (var mf in filters)
            {
                bool own = mf.sharedMesh.name == "PSX_Cylinder", round = mf.sharedMesh.name == "Cylinder";
                if ((!own && !round) || !mf.gameObject.isStatic) continue;
                Transform t = mf.transform;
                Vector3 s = t.lossyScale;
                float sx = Mathf.Abs(s.x), sz = Mathf.Abs(s.z);
                if (Mathf.Abs(Vector3.Dot(t.up, Vector3.up)) < 0.995f || Mathf.Abs(sx - sz) > 0.02f * Mathf.Max(sx, sz) || sx < 1.2f) continue;
                var p = new AuditPillar { t = t, c = t.position, radius = sx * 0.5f, halfHeight = Mathf.Abs(s.y) };
                if (own)
                {
                    // Its corners are at every 45 degrees from its own +X, so its flats face 22.5 degrees on from those.
                    p.radius *= 0.92388f;
                    p.flats = new Vector3[8];
                    for (int k = 0; k < 8; k++)
                    {
                        float a = (22.5f + k * 45f) * Mathf.Deg2Rad;
                        Vector3 d = t.TransformDirection(new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)));
                        d.y = 0f;
                        p.flats[k] = d.normalized;
                    }
                }
                pillars.Add(p);
            }

            // The signs: thin upright blocks first, then quads.
            var signs = new List<Transform>();
            var signNormal = new List<Vector3>();
            var signHalf = new List<float>();
            var signOneWay = new List<bool>();
            var signBox = new List<int>();
            for (int i = 0; i < boxes.Count; i++)
            {
                AuditBox S = boxes[i];
                int thin = S.half.x <= S.half.y && S.half.x <= S.half.z ? 0 : S.half.y <= S.half.z ? 1 : 2;
                if (S.half[thin] > 0.06f || S.half[(thin + 1) % 3] < 0.15f || S.half[(thin + 2) % 3] < 0.15f) continue;
                if (Mathf.Abs(S.Axis(thin).y) > 0.5f || !AuditSignNames.IsMatch(S.t.name)) continue;
                signs.Add(S.t);
                signNormal.Add(S.Axis(thin));
                signHalf.Add(S.half[thin]);
                signOneWay.Add(false);
                signBox.Add(i);
            }
            foreach (var mf in filters)
            {
                if (mf.sharedMesh != quad || !mf.gameObject.isStatic || !AuditSignNames.IsMatch(mf.name)) continue;
                Vector3 n = -mf.transform.forward;
                if (Mathf.Abs(n.y) > 0.5f) continue;
                signs.Add(mf.transform);
                signNormal.Add(n);
                signHalf.Add(0f);
                signOneWay.Add(true);
                signBox.Add(-1);
            }

            int pushed = 0, listed = 0;
            for (int si = 0; si < signs.Count; si++)
            {
                Transform st = signs[si];
                Vector3 n = signNormal[si];
                float half = signHalf[si];
                Vector3 at = st.position;
                float gone = 0f;
                Transform first = null;
                bool stuck = false;
                // Out of one solid may be into the next: up to three moves.
                for (int step = 0; step < 3 && !stuck; step++)
                {
                    float exit;
                    Vector3 dir;
                    Transform inside = AuditBuriedIn(at, n, half, signOneWay[si], signBox[si], st, boxes, grid, pillars, out exit, out dir);
                    if (inside == null) break;
                    if (first == null) first = inside;
                    float move = exit + (half > 0f ? Mathf.Max(half - 0.01f, 0.005f) : 0.02f);
                    gone += move;
                    if (gone > AuditMaxPush) { stuck = true; break; }
                    at += dir * move;
                    if (step == 2 && AuditBuriedIn(at, n, half, signOneWay[si], signBox[si], st, boxes, grid, pillars, out exit, out dir) != null) stuck = true;
                }
                if (first == null) continue;
                if (stuck)
                {
                    reported++;
                    if (listed++ < AuditListed)
                        log.Append("  buried: ").Append(AuditPath(st)).Append(" at ").Append(AuditAt(st.position)).Append(" is inside ").Append(AuditPath(first))
                           .Append(", ").Append(gone.ToString("0.00")).Append(" m or more from showing; left where it is.\n");
                    continue;
                }
                Vector3 delta = at - st.position;
                st.position = at;
                if (signBox[si] >= 0) boxes[signBox[si]].c += delta;
                pushed++;
                if (listed++ < AuditListed)
                    log.Append("  buried: ").Append(AuditPath(st)).Append(" had its face inside ").Append(AuditPath(first)).Append("; moved ")
                       .Append((gone * 100f).ToString("0")).Append(" cm out to ").Append(AuditAt(at)).Append(".\n");
            }
            if (listed > AuditListed) log.Append("  ... and ").Append(listed - AuditListed).Append(" more buried signs.\n");
            return pushed;
        }

        /// <summary>
        /// The solid (block or pillar) that a sign at 'at' is buried in, if any: its middle is inside the solid and its
        /// face is behind the solid's surface on every side it shows (both sides of a block; the one face of a quad).
        /// Gives how far the middle is from that surface along the sign's facing, and which way is out. See-through
        /// blocks (glass, water) hide nothing and are passed over.
        /// </summary>
        private static Transform AuditBuriedIn(Vector3 at, Vector3 n, float half, bool oneWay, int self, Transform signT, List<AuditBox> boxes,
            Dictionary<long, List<int>> grid, List<AuditPillar> pillars, out float exit, out Vector3 dir)
        {
            exit = 0f;
            dir = n;
            Vector3Int cell = AuditCellOf(at);
            List<int> near;
            if (grid.TryGetValue(AuditKey(cell.x, cell.y, cell.z), out near))
                foreach (int j in near)
                {
                    AuditBox B = boxes[j];
                    if (j == self || B.half.x < 0.1f || B.half.y < 0.1f || B.half.z < 0.1f || B.t.parent == signT || signT.parent == B.t) continue;
                    if (B.mat != null && B.mat.renderQueue > 2500) continue;
                    Vector3 rel = at - B.c;
                    var local = new Vector3(Vector3.Dot(rel, B.ax0), Vector3.Dot(rel, B.ax1), Vector3.Dot(rel, B.ax2));
                    if (Mathf.Abs(local.x) > B.half.x - 0.005f || Mathf.Abs(local.y) > B.half.y - 0.005f || Mathf.Abs(local.z) > B.half.z - 0.005f) continue;
                    float best = float.MaxValue;
                    Vector3 bestDir = n;
                    for (int way = 0; way < (oneWay ? 1 : 2); way++)
                    {
                        Vector3 d = way == 0 ? n : -n;
                        float e = float.MaxValue;
                        for (int k = 0; k < 3; k++)
                        {
                            float comp = Vector3.Dot(d, B.Axis(k));
                            if (Mathf.Abs(comp) < 0.0001f) continue;
                            e = Mathf.Min(e, ((comp > 0f ? B.half[k] : -B.half[k]) - local[k]) / comp);
                        }
                        if (e < best) { best = e; bestDir = d; }
                    }
                    if (best <= half + 0.002f || best == float.MaxValue) continue;      // (its face stands proud of the block: it shows)
                    exit = best;
                    dir = bestDir;
                    return B.t;
                }
            foreach (var p in pillars)
            {
                if (p.t == signT || p.t == signT.parent) continue;
                Vector3 rel = at - p.c;
                if (Mathf.Abs(rel.y) > p.halfHeight || rel.x * rel.x + rel.z * rel.z > p.radius * p.radius * 1.2f) continue;
                float best = float.MaxValue;
                Vector3 bestDir = n;
                if (p.flats != null)
                {
                    bool within = true;
                    foreach (Vector3 f in p.flats) if (Vector3.Dot(rel, f) > p.radius - 0.005f) { within = false; break; }
                    if (!within) continue;
                    for (int way = 0; way < (oneWay ? 1 : 2); way++)
                    {
                        Vector3 d = way == 0 ? n : -n;
                        float e = float.MaxValue;
                        foreach (Vector3 f in p.flats)
                        {
                            float comp = Vector3.Dot(d, f);
                            if (comp > 0.0001f) e = Mathf.Min(e, (p.radius - Vector3.Dot(rel, f)) / comp);
                        }
                        if (e < best) { best = e; bestDir = d; }
                    }
                }
                else
                {
                    var flat = new Vector2(rel.x, rel.z);
                    if (flat.magnitude > p.radius - 0.005f) continue;
                    for (int way = 0; way < (oneWay ? 1 : 2); way++)
                    {
                        Vector3 d3 = way == 0 ? n : -n;
                        var d = new Vector2(d3.x, d3.z);
                        // |flat + d e| = radius
                        float qa = d.sqrMagnitude, qb = 2f * Vector2.Dot(flat, d), qc = flat.sqrMagnitude - p.radius * p.radius;
                        float disc = qb * qb - 4f * qa * qc;
                        if (qa < 0.0001f || disc < 0f) continue;
                        float e = (-qb + Mathf.Sqrt(disc)) / (2f * qa);
                        if (e < best) { best = e; bestDir = d3; }
                    }
                }
                if (best <= half + 0.002f || best == float.MaxValue) continue;
                exit = best;
                dir = bestDir;
                return p.t;
            }
            return null;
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
