using System.Collections.Generic;
using System.Runtime.InteropServices;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using VRC.Udon;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The last pass of a rebuild: the world is built from tens of thousands of small blocks and shapes, each its own
    /// renderer. Every frame Unity culls, sorts and submits each one, which costs far more CPU than drawing them. This
    /// combines static scenery that shares a material into one mesh per 32 m chunk, so a street is a few hundred renderers
    /// instead of many thousands. It looks exactly the same (the same vertices, material and PSX shader).
    ///
    /// What is never merged away:
    ///   - anything a script refers to (a gate's closed visual, a seat's glow, a quest object...), anything with a
    ///     behaviour, a rigidbody or that's switched off, and anything not marked static: these are "anchors". Static
    ///     pieces under an anchor are still merged, but into a mesh that's a child of that anchor, so when a script moves
    ///     or hides the anchor the merged mesh moves and hides with it, exactly as the pieces did.
    ///   - whole subtrees under an Animator, a legacy Animation, a particle system or a canvas (they animate children by
    ///     name), and the spell animations, the systems and your own MyChanges objects.
    ///   - see-through materials (their draw order matters) and anything not using the PSX shader.
    /// Small props in a distance-culling chunk (LODGroup, WizardsVRCSceneBuilder.Culling.cs) are merged per chunk and the
    /// chunk is pointed at the merged meshes, so they still disappear beyond the zone's detail distance.
    /// Last of all, what's been combined (here, and by the rooms and districts themselves with MergeRenderers) is packed small.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const float MergeCell = 32f;

        private struct MergeKey
        {
            public GameObject anchor;
            public LODGroup lod;
            public Material mat;
            public Vector2Int cell;
            public int shadow, receive, flags, layer;

            public override int GetHashCode()
            {
                unchecked
                {
                    int h = anchor != null ? anchor.GetInstanceID() : 0;
                    h = h * 31 + (lod != null ? lod.GetInstanceID() : 0);
                    h = h * 31 + (mat != null ? mat.GetInstanceID() : 0);
                    h = h * 31 + cell.GetHashCode();
                    h = h * 31 + shadow;
                    h = h * 31 + receive;
                    h = h * 31 + flags;
                    return h * 31 + layer;
                }
            }

            public override bool Equals(object o)
            {
                if (!(o is MergeKey)) return false;
                var k = (MergeKey)o;
                return k.anchor == anchor && k.lod == lod && k.mat == mat && k.cell == cell && k.shadow == shadow && k.receive == receive && k.flags == flags && k.layer == layer;
            }
        }

        /// <summary>Every scene object a behaviour's fields point at (scripts may move, show or hide them).</summary>
        private static HashSet<GameObject> ReferencedObjects(Scene scene)
        {
            var found = new HashSet<GameObject>();
            foreach (var root in scene.GetRootGameObjects())
                foreach (var mb in root.GetComponentsInChildren<MonoBehaviour>(true))
                {
                    if (mb == null) continue;
                    string ns = mb.GetType().Namespace ?? "";
                    // Text, images and layout components only point at fonts, sprites and materials.
                    if (ns.StartsWith("UnityEngine.UI") || ns.StartsWith("TMPro")) continue;
                    var so = new SerializedObject(mb);
                    var it = so.GetIterator();
                    bool enter = true;
                    while (it.Next(enter))
                    {
                        enter = it.propertyType != SerializedPropertyType.String;
                        if (it.propertyType != SerializedPropertyType.ObjectReference) continue;
                        Object o = it.objectReferenceValue;
                        GameObject g = o as GameObject;
                        if (g == null && o is Component) g = ((Component)o).gameObject;
                        if (g != null && g.scene == scene) found.Add(g);
                    }
                }
            return found;
        }

        private static bool BlocksMerging(GameObject g)
        {
            return g.GetComponent<Animator>() != null || g.GetComponent<Animation>() != null || g.GetComponent<ParticleSystem>() != null ||
                   g.GetComponent<Canvas>() != null || g.GetComponent<SkinnedMeshRenderer>() != null || g.GetComponent<Cloth>() != null ||
                   g.name == "SpellAnimations" || g.name.StartsWith("Mirror") || g.name.StartsWith("JukeboxScreenRig");
        }

        private static bool IsMergeAnchor(GameObject g, HashSet<GameObject> referenced)
        {
            if (!g.activeSelf || !g.isStatic || referenced.Contains(g)) return true;
            if (g.GetComponent<UdonBehaviour>() != null || g.GetComponent<Rigidbody>() != null || g.GetComponent<LODGroup>() != null) return true;
            string n = g.name;
            return n.StartsWith("Encounter") || n.StartsWith("Patrol_") || n.StartsWith("NPC_") || n.StartsWith("Gate_") || n.StartsWith("Float_") ||
                   n.StartsWith("HearthFire") || n.StartsWith("ClassroomMagic") || n.StartsWith("Classroom_") || n.StartsWith("RingSpots_") || n.StartsWith("Point_");
        }

        /// <summary>
        /// One material's part of a mesh as a mesh of its own, with only the vertices it uses: combining takes every vertex of
        /// what it's given, so a house front in eight materials would otherwise be stored eight times over.
        /// </summary>
        private static Mesh OneMaterialOf(Mesh whole, int part)
        {
            if (whole.subMeshCount <= 1) return whole;
            var key = new KeyValuePair<Mesh, int>(whole, part);
            Mesh m;
            if (_meshParts.TryGetValue(key, out m) && m != null) return m;
            int[] tris = whole.GetTriangles(part);
            Vector3[] v = whole.vertices, n = whole.normals;
            Vector2[] uv = whole.uv;
            Color[] c = whole.colors;
            var to = new Dictionary<int, int>();
            var vs = new List<Vector3>();
            var ns = new List<Vector3>();
            var us = new List<Vector2>();
            var cs = new List<Color>();
            for (int i = 0; i < tris.Length; i++)
            {
                int at;
                if (!to.TryGetValue(tris[i], out at))
                {
                    to[tris[i]] = at = vs.Count;
                    vs.Add(v[tris[i]]);
                    if (n.Length == v.Length) ns.Add(n[tris[i]]);
                    if (uv.Length == v.Length) us.Add(uv[tris[i]]);
                    if (c.Length == v.Length) cs.Add(c[tris[i]]);
                }
                tris[i] = at;
            }
            m = new Mesh { name = whole.name + "_" + part, indexFormat = whole.indexFormat };
            m.SetVertices(vs);
            if (ns.Count > 0) m.SetNormals(ns);
            if (us.Count > 0) m.SetUVs(0, us);
            if (cs.Count > 0) m.SetColors(cs);
            m.SetTriangles(tris, 0);
            m.RecalculateBounds();
            _meshParts[key] = m;
            return m;
        }

        private static readonly Dictionary<KeyValuePair<Mesh, int>, Mesh> _meshParts = new Dictionary<KeyValuePair<Mesh, int>, Mesh>();

        // ---- packed small: what the PSX shader reads of a corner, in 24 bytes instead of 48 (28 where its picture's spot needs the room)

        [StructLayout(LayoutKind.Sequential)] private struct SceneCorner { public Vector3 at; public sbyte nx, ny, nz, nw; public Color32 colour; public ushort u, v; }
        [StructLayout(LayoutKind.Sequential)] private struct WideCorner { public Vector3 at; public sbyte nx, ny, nz, nw; public Color32 colour; public Vector2 uv; }
        // (in a dungeon, with the light its lamps throw on it: LampLight.cs)
        [StructLayout(LayoutKind.Sequential)] private struct LitCorner { public Vector3 at; public sbyte nx, ny, nz, nw; public Color32 colour; public ushort u, v; public Color32 lamp; }
        [StructLayout(LayoutKind.Sequential)] private struct WideLitCorner { public Vector3 at; public sbyte nx, ny, nz, nw; public Color32 colour; public Vector2 uv; public Color32 lamp; }

        private static VertexAttributeDescriptor[] SceneLayout(VertexAttributeFormat spot, bool lit)
        {
            var l = new List<VertexAttributeDescriptor>
            {
                new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3), new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.SNorm8, 4),
                new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.TexCoord0, spot, 2),
            };
            if (lit) l.Add(new VertexAttributeDescriptor(VertexAttribute.TexCoord1, VertexAttributeFormat.UNorm8, 4));
            return l.ToArray();
        }

        /// <summary>The meshes made by combining scenery in this rebuild (nothing but a renderer uses them).</summary>
        private static readonly HashSet<Mesh> _combined = new HashSet<Mesh>();

        /// <summary>
        /// The same mesh, packed. The world's streets, dungeons and districts are millions of corners: this halves what a
        /// player downloads and keeps of them. It can't be read back afterwards, so it's the last thing done.
        /// </summary>
        private static Mesh Slim(Mesh mesh)
        {
            Vector3[] at = mesh.vertices, n = mesh.normals;
            Vector2[] uv = mesh.uv;
            Color[] c = mesh.colors;
            if (mesh.subMeshCount != 1 || at.Length == 0 || n.Length != at.Length) return mesh;
            float low = 0f, high = 0f;
            if (uv.Length != at.Length) uv = new Vector2[at.Length];
            foreach (var q in uv) { low = Mathf.Min(low, Mathf.Min(q.x, q.y)); high = Mathf.Max(high, Mathf.Max(q.x, q.y)); }
            bool one = low >= 0f && high <= 1f, wide = low < -16f || high > 16f;      // (half floats are exact enough up to there)
            var triangles = new List<int>(mesh.GetTriangles(0));
            Color32[] lamp;
            bool lit = _lampLaid.TryGetValue(mesh, out lamp) && lamp.Length == at.Length;
            var small = wide || lit ? null : new SceneCorner[at.Length];
            var large = wide && !lit ? new WideCorner[at.Length] : null;
            var smallLit = lit && !wide ? new LitCorner[at.Length] : null;
            var largeLit = lit && wide ? new WideLitCorner[at.Length] : null;
            for (int i = 0; i < at.Length; i++)
            {
                Vector3 f = n[i].normalized * 127f;
                sbyte x = (sbyte)Mathf.RoundToInt(f.x), y = (sbyte)Mathf.RoundToInt(f.y), z = (sbyte)Mathf.RoundToInt(f.z);
                Color32 colour = c.Length == at.Length ? (Color32)c[i] : new Color32(255, 255, 255, 255);
                if (wide)
                {
                    if (lit) largeLit[i] = new WideLitCorner { at = at[i], nx = x, ny = y, nz = z, colour = colour, uv = uv[i], lamp = lamp[i] };
                    else large[i] = new WideCorner { at = at[i], nx = x, ny = y, nz = z, colour = colour, uv = uv[i] };
                    continue;
                }
                ushort u = one ? (ushort)Mathf.RoundToInt(uv[i].x * 65535f) : Mathf.FloatToHalf(uv[i].x), v = one ? (ushort)Mathf.RoundToInt(uv[i].y * 65535f) : Mathf.FloatToHalf(uv[i].y);
                if (lit) smallLit[i] = new LitCorner { at = at[i], nx = x, ny = y, nz = z, colour = colour, u = u, v = v, lamp = lamp[i] };
                else small[i] = new SceneCorner { at = at[i], nx = x, ny = y, nz = z, colour = colour, u = u, v = v };
            }
            var layout = SceneLayout(wide ? VertexAttributeFormat.Float32 : one ? VertexAttributeFormat.UNorm16 : VertexAttributeFormat.Float16, lit);
            if (lit) return wide ? PackCorners(mesh.name, largeLit, triangles, layout) : PackCorners(mesh.name, smallLit, triangles, layout);
            return wide ? PackCorners(mesh.name, large, triangles, layout) : PackCorners(mesh.name, small, triangles, layout);
        }

        /// <summary>Combines static scenery renderers (see the class summary). Returns how many renderers it removed.</summary>
        private static int MergeStaticScenery(Scene scene)
        {
            var referenced = ReferencedObjects(scene);
            var skipRoots = new HashSet<string> { "Systems", "VRCWorld", "SpellAnimations", MyChangesName, "Directional Light" };

            // Which distance-culling chunk each small prop belongs to.
            var lodOf = new Dictionary<Renderer, LODGroup>();
            var lodHeight = new Dictionary<LODGroup, float>();
            foreach (var root in scene.GetRootGameObjects())
                foreach (var lg in root.GetComponentsInChildren<LODGroup>(true))
                {
                    LOD[] lods = lg.GetLODs();
                    if (lods.Length != 1) continue;   // only the single-level chunks the builder makes
                    lodHeight[lg] = lods[0].screenRelativeTransitionHeight;
                    foreach (var r in lods[0].renderers) if (r != null) lodOf[r] = lg;
                }

            var groups = new Dictionary<MergeKey, List<KeyValuePair<MeshRenderer, int>>>();
            var psx = Shader.Find("WizardsVRC/PSX");
            int before = 0;
            foreach (var root in scene.GetRootGameObjects())
            {
                if (skipRoots.Contains(root.name)) continue;
                foreach (var mr in root.GetComponentsInChildren<MeshRenderer>(true))
                {
                    before++;
                    GameObject go = mr.gameObject;
                    if (!mr.enabled || !go.activeSelf || !go.isStatic || IsMergeAnchor(go, referenced) || BlocksMerging(go)) continue;
                    var mf = go.GetComponent<MeshFilter>();
                    Mesh mesh = mf != null ? mf.sharedMesh : null;
                    // Unity's own primitives (cubes, cylinders...) can always be combined in the editor.
                    if (mesh == null || go.GetComponent<TextMesh>() != null) continue;
                    if (!mesh.isReadable && !AssetDatabase.GetAssetPath(mesh).StartsWith("Library/")) continue;
                    Vector3 ls = go.transform.lossyScale;
                    if (ls.x * ls.y * ls.z <= 0f) continue;   // mirrored: combining wouldn't flip its faces back
                    Material[] mats = mr.sharedMaterials;
                    if (mats.Length == 0 || mats.Length > mesh.subMeshCount) continue;
                    bool ok = true;
                    foreach (var m in mats) if (m == null || m.shader != psx || m.renderQueue >= 2500) { ok = false; break; }
                    if (!ok) continue;

                    // The nearest anchor above it; nothing merges out from under an Animator, particle system or canvas.
                    GameObject anchor = root;
                    bool blocked = false;
                    for (Transform p = go.transform.parent; p != null; p = p.parent)
                    {
                        if (BlocksMerging(p.gameObject)) { blocked = true; break; }
                        if (anchor == root && IsMergeAnchor(p.gameObject, referenced)) anchor = p.gameObject;
                    }
                    if (blocked) continue;

                    LODGroup lod;
                    if (lodOf.TryGetValue(mr, out lod))
                    {
                        // A chunk member merges into its chunk, if hiding or moving anything above it wouldn't be lost.
                        GameObject lodAnchor = lod.transform.root.gameObject;
                        for (Transform p = lod.transform.parent; p != null; p = p.parent)
                            if (IsMergeAnchor(p.gameObject, referenced)) { lodAnchor = p.gameObject; break; }
                        if (lodAnchor != anchor) continue;
                    }
                    else lod = null;

                    Vector3 c = mr.bounds.center;
                    for (int i = 0; i < mats.Length; i++)
                    {
                        var key = new MergeKey
                        {
                            anchor = lod != null ? lod.gameObject : anchor,
                            lod = lod,
                            mat = mats[i],
                            cell = lod != null ? Vector2Int.zero : new Vector2Int(Mathf.FloorToInt(c.x / MergeCell), Mathf.FloorToInt(c.z / MergeCell)),
                            shadow = (int)mr.shadowCastingMode,
                            receive = mr.receiveShadows ? 1 : 0,
                            flags = (int)GameObjectUtility.GetStaticEditorFlags(go),
                            layer = go.layer,
                        };
                        List<KeyValuePair<MeshRenderer, int>> list;
                        if (!groups.TryGetValue(key, out list)) groups[key] = list = new List<KeyValuePair<MeshRenderer, int>>();
                        list.Add(new KeyValuePair<MeshRenderer, int>(mr, i));
                    }
                }
            }

            // A renderer is taken apart if any one of its materials found a group with company (the others become meshes of
            // their own, which costs nothing: they were drawn apart anyway).
            var merged = new HashSet<MeshRenderer>();
            var lonely = new HashSet<MeshRenderer>();
            var sociable = new HashSet<MeshRenderer>();
            foreach (var kv in groups)
                foreach (var e in kv.Value)
                    if (kv.Value.Count > 1 || InLampPlace(e.Key.transform)) sociable.Add(e.Key); else lonely.Add(e.Key);   // (where there's lamplight to lay on, even one of a kind)
            lonely.ExceptWith(sociable);

            var newByLod = new Dictionary<LODGroup, List<Renderer>>();
            int made = 0;
            foreach (var kv in groups)
            {
                var parts = new List<CombineInstance>();
                foreach (var e in kv.Value)
                {
                    if (lonely.Contains(e.Key)) continue;
                    Transform anchorT = kv.Key.anchor.transform;
                    Mesh whole = e.Key.GetComponent<MeshFilter>().sharedMesh;
                    parts.Add(new CombineInstance
                    {
                        mesh = OneMaterialOf(whole, e.Value),
                        subMeshIndex = whole.subMeshCount > 1 ? 0 : e.Value,
                        transform = anchorT.worldToLocalMatrix * e.Key.transform.localToWorldMatrix,
                    });
                    merged.Add(e.Key);
                }
                if (parts.Count == 0) continue;
                var mesh = new Mesh { name = "Merged_" + kv.Key.mat.name + "_" + made };
                mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
                mesh.CombineMeshes(parts.ToArray(), true, true);
                _combined.Add(mesh);
                var go = new GameObject("Merged_" + kv.Key.mat.name);
                go.transform.SetParent(kv.Key.anchor.transform, false);
                go.layer = kv.Key.layer;
                GameObjectUtility.SetStaticEditorFlags(go, (StaticEditorFlags)kv.Key.flags & ~StaticEditorFlags.BatchingStatic);   // (it's a batch already)
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                var r = go.AddComponent<MeshRenderer>();
                r.sharedMaterial = kv.Key.mat;
                r.shadowCastingMode = (UnityEngine.Rendering.ShadowCastingMode)kv.Key.shadow;
                r.receiveShadows = kv.Key.receive != 0;
                if (kv.Key.lod != null)
                {
                    List<Renderer> list;
                    if (!newByLod.TryGetValue(kv.Key.lod, out list)) newByLod[kv.Key.lod] = list = new List<Renderer>();
                    list.Add(r);
                }
                made++;
            }

            _meshParts.Clear();

            // Point each chunk at its merged meshes (and whatever of it wasn't merged).
            foreach (var kv in newByLod)
            {
                var keep = new List<Renderer>(kv.Value);
                foreach (var r in kv.Key.GetLODs()[0].renderers)
                    if (r != null && !(r is MeshRenderer && merged.Contains((MeshRenderer)r))) keep.Add(r);
                kv.Key.SetLODs(new[] { new LOD(lodHeight[kv.Key], keep.ToArray()) });
            }

            // Strip the merged pieces; empty leftovers nothing points at go entirely.
            int removed = 0;
            foreach (var mr in merged)
            {
                GameObject go = mr.gameObject;
                var mf = go.GetComponent<MeshFilter>();
                Object.DestroyImmediate(mr);
                if (mf != null) Object.DestroyImmediate(mf);
                removed++;
                if (go.transform.childCount == 0 && go.GetComponents<Component>().Length == 1 && !referenced.Contains(go)) Object.DestroyImmediate(go);
            }
            LayLamplight();
            // Pack everything that's been combined.
            int corners = 0, packed = 0;
            var wearers = new Dictionary<Mesh, List<MeshFilter>>();
            foreach (var root in scene.GetRootGameObjects())
                foreach (var mf in root.GetComponentsInChildren<MeshFilter>(true))
                {
                    if (mf.sharedMesh == null || !_combined.Contains(mf.sharedMesh)) continue;
                    List<MeshFilter> l;
                    if (!wearers.TryGetValue(mf.sharedMesh, out l)) wearers[mf.sharedMesh] = l = new List<MeshFilter>();
                    l.Add(mf);
                }
            foreach (var kv in wearers)
            {
                corners += kv.Key.vertexCount;
                packed++;
                Mesh small = Slim(kv.Key);
                if (small == kv.Key) continue;
                foreach (var mf in kv.Value) mf.sharedMesh = small;
                _lampLaid.Remove(kv.Key);
                Object.DestroyImmediate(kv.Key);        // (gone at once: the world's meshes twice over is a lot to hold)
            }
            _combined.Clear();
            _lampLaid.Clear();
            _lampPlaces.Clear();
            Debug.Log("[WizardsVRC] Merged " + removed + " static scenery renderers into " + made + " meshes (" + before + " mesh renderers before, " +
                      (before - removed + made) + " after), and packed " + packed + " meshes of " + (corners / 1000) + "k corners.");
            return removed - made;
        }

        /// <summary>
        /// Combines every mesh renderer under 'holder' into one mesh per material (fewer draw calls for a wood
        /// or a whole town of small pieces); the original pieces keep their colliders but lose their renderers.
        /// </summary>
        private static void MergeRenderers(Transform holder, string name)
        {
            var groups = new Dictionary<Material, List<CombineInstance>>();
            var done = new List<MeshRenderer>();
            Matrix4x4 toLocal = holder.worldToLocalMatrix;
            foreach (var mr in holder.GetComponentsInChildren<MeshRenderer>())
            {
                var mf = mr.GetComponent<MeshFilter>();
                if (mf == null || mf.sharedMesh == null || mr.sharedMaterial == null) continue;
                Material[] mats = mr.sharedMaterials;
                for (int i = 0; i < mats.Length && i < mf.sharedMesh.subMeshCount; i++)
                {
                    List<CombineInstance> list;
                    if (!groups.TryGetValue(mats[i], out list)) groups[mats[i]] = list = new List<CombineInstance>();
                    list.Add(new CombineInstance { mesh = OneMaterialOf(mf.sharedMesh, i), subMeshIndex = 0, transform = toLocal * mr.transform.localToWorldMatrix });
                }
                done.Add(mr);
            }
            int k = 0;
            foreach (var kv in groups)
            {
                var mesh = new Mesh { name = name + k };
                mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
                mesh.CombineMeshes(kv.Value.ToArray(), true, true);
                _combined.Add(mesh);        // (packed small at the very end: WizardsVRCSceneBuilder.Merge.cs)
                var go = new GameObject(name + k++);
                go.transform.SetParent(holder, false);
                go.isStatic = true;
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                go.AddComponent<MeshRenderer>().sharedMaterial = kv.Key;
            }
            foreach (var mr in done)
            {
                var mf = mr.GetComponent<MeshFilter>();
                Object.DestroyImmediate(mr);
                if (mf != null) Object.DestroyImmediate(mf);
            }
        }
    }
}
