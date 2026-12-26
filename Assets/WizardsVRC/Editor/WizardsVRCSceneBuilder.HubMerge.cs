using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Turns a hub's ten thousand placed models into a few hundred meshes with their light painted in. What stands together
    /// is merged together (a room, a stretch of gallery, a square of garden), by size, so the little things in a room can
    /// stop being drawn long before its walls do; painted things share the hub's one picture and tiled surfaces its one
    /// stack of tiles, so each of those is a single draw call. Loose things are merged too: the shader moves them.
    /// The meshes go in Assets/WizardsVRC/Generated/Hubs and are used again until something they're made from changes.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string HubMeshDir = "Assets/WizardsVRC/Generated/Hubs";
        /// <summary>Change this when the code here (or in HubLight.cs) makes something different from the same paper.</summary>
        private const string HubMeshVersion = "3";

        /// <summary>The ways loose things move, by the name they have on the paper, in the order Shaders/PSXHub.shader knows them.</summary>
        private static readonly string[] HubCharms =
        {
            "", "Drift", "Cloud", "FloatingBook", "Spin", "Flutter", "Flock", "School", "Post", "Round", "Sway", "Dance", "Write", "Pour", "Sweep", "Knit", "Paint", "Glide",
            "Flicker", "Carpet", "Float", "Twinkle", "Comet", "Whale", "StarfallCrystal", "Wheel", "Tumble", "Lope", "Juggle", "Swirl", "Line", "Shimmer", "Loop", "Lap",
            "Cog", "CogBack", "Mill", "MillBack", "Piston", "Tram", "Leap", "Bucket",
        };
        private const int CharmRound = 9, CharmComet = 22, CharmWhale = 23, CharmLap = 33, CharmTram = 39;
        /// <summary>Those that go all round the hub: never judged out of sight by where they were built.</summary>
        private static bool CharmRoams(int charm) { return charm == CharmRound || charm == CharmComet || charm == CharmWhale || charm == CharmLap || charm == CharmTram; }
        /// <summary>How much further than a couple of metres the others get from where they were built.</summary>
        private static float CharmRange(int charm) { return charm == 26 || charm == 32 ? 14f : charm == 27 ? 6f : charm == 29 || charm == 40 ? 4f : charm == 41 ? 30f : 0f; }

        // How a corner is kept, field by field as the shader's appdata reads it.
        [StructLayout(LayoutKind.Sequential)] private struct PaintCorner { public Vector3 at; public Color32 light; public ushort u, v; }
        [StructLayout(LayoutKind.Sequential)] private struct TileCorner { public Vector3 at; public Color32 light; public ushort u, v; public Color32 tile; }
        [StructLayout(LayoutKind.Sequential)] private struct CharmCorner { public Vector3 at; public Color32 light; public ushort u, v; public Vector4 charm; public Color32 charm2; }

        /// <summary>A rigged prop's corner: TexCoord1 is the joint it hangs on, another that pulls at it and how hard. Or a corner of an effect's card: which effect, the card's own random number, which corner it is.</summary>
        [StructLayout(LayoutKind.Sequential)] private struct RigCorner { public Vector3 at; public Color32 light; public ushort u, v, a, b, c, d; }

        private static readonly VertexAttributeDescriptor[] RigLayout =
        {
            new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.UNorm16, 2), new VertexAttributeDescriptor(VertexAttribute.TexCoord1, VertexAttributeFormat.UNorm16, 4),
        };
        private static readonly VertexAttributeDescriptor[] PaintLayout =
        {
            new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.UNorm16, 2),
        };
        private static readonly VertexAttributeDescriptor[] TileLayout =
        {
            new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float16, 2), new VertexAttributeDescriptor(VertexAttribute.TexCoord1, VertexAttributeFormat.UNorm8, 4),
        };
        /// <summary>A private room's painted things: a corner of the picture, and TexCoord1 is their own tint and whose colour they wear.</summary>
        private static readonly VertexAttributeDescriptor[] RoomLayout =
        {
            new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.UNorm16, 2), new VertexAttributeDescriptor(VertexAttribute.TexCoord1, VertexAttributeFormat.UNorm8, 4),
        };
        private static readonly VertexAttributeDescriptor[] CharmLayout =
        {
            new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.UNorm16, 2), new VertexAttributeDescriptor(VertexAttribute.TexCoord1, VertexAttributeFormat.Float32, 4),
            new VertexAttributeDescriptor(VertexAttribute.TexCoord2, VertexAttributeFormat.UNorm8, 4),
        };

        /// <summary>A merged mesh in the making (filled on any thread; the Mesh itself is made on Unity's own).</summary>
        private sealed class HubPart
        {
            public string name;
            public readonly List<PaintCorner> paint = new List<PaintCorner>();
            public readonly List<TileCorner> tile = new List<TileCorner>();
            public readonly List<CharmCorner> charm = new List<CharmCorner>();
            public readonly List<RigCorner> rig = new List<RigCorner>(), fx = new List<RigCorner>();
            public readonly List<Vector3> plain = new List<Vector3>();
            public readonly List<int> triangles = new List<int>();
            public int Corners { get { return paint.Count + tile.Count + charm.Count + rig.Count + fx.Count + plain.Count; } }
            /// <summary>It roams the whole hub (never judged out of sight by where it was built).</summary>
            public bool roams;
            /// <summary>How far its things stray (metres over the usual).</summary>
            public float range;
        }

        /// <summary>What's merged together: everything of one size in one part of the hub.</summary>
        private sealed class HubJob
        {
            public string bucket;
            public int sort;                    // 0 = big, 1 = middling, 2 = small, 3 = loose
            public readonly List<HubPiece> pieces = new List<HubPiece>();
            /// <summary>Whose effects, and whose shades, go with it.</summary>
            public readonly List<HubPiece> effects = new List<HubPiece>(), shades = new List<HubPiece>();
            public readonly List<HubPart> done = new List<HubPart>();
            public long work;
        }

        private const float HubBig = 3.5f, HubMiddling = 1.2f, HubCell = 36f;

        /// <summary>One thread's own scratch paper.</summary>
        private sealed class HubScratch
        {
            public Vector3[] at = new Vector3[0], face = new Vector3[0], lit = new Vector3[0];
            public float[] fire = new float[0];
            public int[] map = new int[0], spotOf = new int[0];
            public readonly int[] stack = new int[128];
            public readonly Dictionary<long, int> spots = new Dictionary<long, int>();
            public readonly List<Vector3> middle = new List<Vector3>(), way = new List<Vector3>();
            public readonly List<int> count = new List<int>(), nearest = new List<int>(), lampsSeen = new List<int>();
            public readonly List<float> gap = new List<float>();
            public readonly List<Seen> seen = new List<Seen>();
        }

        /// <summary>A fingerprint of everything a hub's meshes come from: its paper, every model on it, the order of the tiles.</summary>
        private static string HubPrint(HubPaper paper, Dictionary<string, int> layers, IEnumerable<string> alsoModels)
        {
            using (var md5 = System.Security.Cryptography.MD5.Create())
            {
                var enc = System.Text.Encoding.UTF8;
                var all = new System.Text.StringBuilder(HubMeshVersion);
                foreach (var kv in layers) all.Append('|').Append(kv.Key).Append(kv.Value);
                all.Append(paper.text);
                var models = new SortedDictionary<string, bool>(System.StringComparer.Ordinal);
                foreach (var q in paper.pieces) models[q.model] = true;
                foreach (string m in alsoModels) models[m] = true;
                foreach (string m in models.Keys)
                {
                    string f = ModelsDir + "/" + m + ".fbx";
                    all.Append(m).Append(File.Exists(f) ? System.BitConverter.ToString(md5.ComputeHash(File.ReadAllBytes(f))) : "none");
                }
                var families = new SortedDictionary<string, bool>(System.StringComparer.Ordinal);
                foreach (string m in models.Keys) families[m.Substring(0, m.IndexOf('/'))] = true;
                foreach (string m in families.Keys) if (File.Exists(RigPath(m))) all.Append(m).Append(System.BitConverter.ToString(md5.ComputeHash(File.ReadAllBytes(RigPath(m)))));
                return System.BitConverter.ToString(md5.ComputeHash(enc.GetBytes(all.ToString()))).Replace("-", "");
            }
        }

        /// <summary>Whether a hub's group is a room (seen from close by, lit by its own lamps): its little things needn't be drawn from far off.</summary>
        private static bool HubIndoors(string group)
        {
            foreach (string s in new[] { "Class", "Mirrors", "Observatory", "Theatre", "Games", "Market", "Cafe", "Inn", "Music", "Library", "Welcome", "Suite", "Landing", "Sleepover", "Den", "Studio", "SkyBar", "Grotto", "Saloon", "Hall", "Room" })
                if (group.StartsWith(s)) return true;
            return false;
        }

        /// <summary>
        /// The hub's merged meshes, kept ones if nothing changed. Each is named "bucket|sort|skin|number" (PlaceHubMeshes
        /// reads that back). more: whatever else belongs in the same file (a hub's private rooms), given the container to add to.
        /// </summary>
        private static HubMeshes MakeHubMeshes(HubPaper paper, Dictionary<string, int> layers, IEnumerable<string> alsoModels, System.Action<List<Mesh>, Dictionary<string, HubForm>> more)
        {
            string path = HubMeshDir + "/" + paper.name + ".asset", print = HubPrint(paper, layers, alsoModels);
            var kept = AssetDatabase.LoadAssetAtPath<HubMeshes>(path);
            if (kept != null && kept.madeFrom == print && kept.meshes.Count > 0 && AllThere(kept.meshes))
            {
                Debug.Log("[WizardsVRC] " + paper.name + ": nothing has changed, so its " + kept.meshes.Count + " merged meshes are used again.");
                return kept;
            }
            var watch = System.Diagnostics.Stopwatch.StartNew();
            var made = new List<Mesh>();
            try
            {
                EditorUtility.DisplayProgressBar("Rebuild MainWorld", paper.name + ": gathering its models (only when the hub has changed)", 0f);
                var forms = new Dictionary<string, HubForm>();
                foreach (var q in paper.pieces) Settle(q, FormOf(q.model, forms));
                var sheet = new RigSheet();
                var pieces = PartPieces(paper.pieces, sheet);
                var wears = new Dictionary<HubPiece, HubWear[]>();
                foreach (var q in pieces)
                {
                    if (q.form == null || q.Unseen) continue;
                    var w = new HubWear[q.form.wears.Length];
                    for (int i = 0; i < w.Length; i++) w[i] = WearOf(paper, q, i, layers);
                    wears[q] = w;
                }
                var light = new HubLight(paper.said) { lamps = paper.lamps.ToArray(), tree = ShadeTree(pieces, wears) };
                light.Ready();
                var ground = sheet.shades.Count > 0 ? GroundTree(paper) : null;
                double gathered = watch.Elapsed.TotalSeconds;

                var jobs = HubJobs(pieces);
                long corners = 0, triangles = 0;
                const int atOnce = 40;
                for (int from = 0; from < jobs.Count; from += atOnce)
                {
                    EditorUtility.DisplayProgressBar("Rebuild MainWorld", paper.name + ": painting its light into " + paper.pieces.Count + " models (a minute or two, only when the hub has changed)", from / (float)jobs.Count);
                    int to = Mathf.Min(jobs.Count, from + atOnce);
                    Parallel.For(from, to, () => new HubScratch(), (i, loop, scratch) => { DoHubJob(jobs[i], wears, light, scratch, paper, sheet, ground); return scratch; }, scratch => { });
                    for (int i = from; i < to; i++)
                    {
                        foreach (var part in jobs[i].done)
                        {
                            corners += part.Corners;
                            triangles += part.triangles.Count / 3;
                            made.Add(PackHubPart(part));
                        }
                        jobs[i].done.Clear();
                    }
                }
                double painted = watch.Elapsed.TotalSeconds;
                foreach (var m in HubSolids(paper)) made.Add(m);
                if (more != null) more(made, forms);

                Directory.CreateDirectory(HubMeshDir);
                EditorUtility.DisplayProgressBar("Rebuild MainWorld", paper.name + ": keeping its meshes for next time", 1f);
                KeepRigSheets(paper, sheet);
                AssetDatabase.DeleteAsset(path);
                kept = ScriptableObject.CreateInstance<HubMeshes>();
                kept.madeFrom = print;
                kept.meshes = made;
                AssetDatabase.CreateAsset(kept, path);
                foreach (var m in made) AssetDatabase.AddObjectToAsset(m, kept);
                EditorUtility.SetDirty(kept);
                AssetDatabase.SaveAssets();
                Debug.Log("[WizardsVRC] " + paper.name + ": " + paper.pieces.Count + " models merged into " + made.Count + " meshes (" + (triangles / 1000) + "k triangles, " + (corners / 1000) + "k corners), lit by the sun, the sky and " +
                          paper.lamps.Count + " lamps through " + (light.tree.Count / 1000) + "k triangles of shade, in " + watch.Elapsed.TotalSeconds.ToString("0") + " s (gathering " + gathered.ToString("0.0") + ", painting " + (painted - gathered).ToString("0.0") + ").");
            }
            finally
            {
                EditorUtility.ClearProgressBar();
            }
            return kept;
        }

        private static bool AllThere(List<Mesh> meshes)
        {
            foreach (var m in meshes) if (m == null) return false;
            return true;
        }

        /// <summary>Works out where a piece's middle is and how big it is.</summary>
        private static void Settle(HubPiece q, HubForm f)
        {
            q.form = f;
            if (f == null) return;
            Vector3 s = f.bounds.size;
            s.Scale(q.scale);
            q.size = Mathf.Max(Mathf.Abs(s.x), Mathf.Max(Mathf.Abs(s.y), Mathf.Abs(s.z)));
            q.centre = q.pos + Quaternion.Euler(q.turn) * Vector3.Scale(f.bounds.center, q.scale);
        }

        private static int CharmOf(HubPiece q)
        {
            for (int i = 1; i < HubCharms.Length; i++) if (HubCharms[i] == q.name) return i;
            return 0;
        }

        /// <summary>What's merged with what.</summary>
        private static List<HubJob> HubJobs(List<HubPiece> pieces)
        {
            // A group that sprawls (the gardens' paths, the sky) is cut into squares.
            var lo = new Dictionary<string, Vector3>();
            var hi = new Dictionary<string, Vector3>();
            foreach (var q in pieces)
            {
                if (q.form == null || q.size > 60f) continue;
                Vector3 a, b;
                lo[q.group] = lo.TryGetValue(q.group, out a) ? Vector3.Min(a, q.centre) : q.centre;
                hi[q.group] = hi.TryGetValue(q.group, out b) ? Vector3.Max(b, q.centre) : q.centre;
            }
            var jobs = new Dictionary<string, HubJob>();
            foreach (var q in pieces)
            {
                if (q.form == null || q.Unseen) continue;
                int sort = q.Loose || q.moves ? 3 : q.size >= HubBig ? 0 : q.size >= HubMiddling ? 1 : 2;
                string bucket = q.group;
                int charm = q.Loose ? CharmOf(q) : 0;
                if (CharmRoams(charm)) bucket = "Roaming";
                else if (q.size > 60f) bucket = q.group + ".Whole";
                else
                {
                    Vector3 wide = hi[q.group] - lo[q.group];
                    if (wide.x > 52f || wide.z > 52f) bucket = q.group + "." + Mathf.FloorToInt(q.centre.x / HubCell) + "." + Mathf.FloorToInt(q.centre.z / HubCell);
                }
                System.Func<int, HubJob> of = at =>
                {
                    HubJob j;
                    if (!jobs.TryGetValue(bucket + "|" + at, out j)) jobs[bucket + "|" + at] = j = new HubJob { bucket = bucket, sort = at };
                    return j;
                };
                if (q.form.corners.Length > 0)
                {
                    HubJob j = of(sort);
                    j.pieces.Add(q);
                    j.work += q.form.corners.Length;
                }
                if (q.rig == null) continue;
                if (q.rig.effects.Count > 0) of(3).effects.Add(q);
                if (q.rig.shaded) of(2).shades.Add(q);
            }
            var list = new List<HubJob>(jobs.Values);
            list.Sort((a, b) => a.work != b.work ? b.work.CompareTo(a.work) : string.CompareOrdinal(a.bucket + a.sort, b.bucket + b.sort));
            return list;
        }

        /// <summary>Everything big enough to stand in the light: each triangle over about 40 cm of whatever stays put (not water, nor cut-out cloth).</summary>
        private static LightTree ShadeTree(List<HubPiece> all_, Dictionary<HubPiece, HubWear[]> wears)
        {
            var lists = new List<float[]>();
            var pieces = new List<HubPiece>();
            foreach (var q in all_) if (q.form != null && !q.Unseen && !q.Loose) { pieces.Add(q); lists.Add(null); }
            Parallel.For(0, pieces.Count, i => { lists[i] = ShadeOf(pieces[i], wears[pieces[i]], 0.22f); });
            int n = 0;
            foreach (var l in lists) n += l.Length;
            var all = new float[n];
            n = 0;
            foreach (var l in lists) { System.Array.Copy(l, 0, all, n, l.Length); n += l.Length; }
            return new LightTree(all, n / 9);
        }

        private static float[] ShadeOf(HubPiece q, HubWear[] wear, float big)
        {
            var f = q.form;
            var at = new Vector3[f.corners.Length];
            Quaternion r = Quaternion.Euler(q.turn);
            for (int i = 0; i < at.Length; i++) at[i] = q.pos + r * Vector3.Scale(f.corners[i], q.scale);
            var o = new List<float>();
            for (int s = 0; s < f.triangles.Length; s++)
            {
                if (wear != null && (wear[s].skin == HubSkin.Water || wear[s].skin == HubSkin.Cut || wear[s].flow > 0f)) continue;          // (nor gold that runs: Bigdig's light comes up out of it)
                int[] t = f.triangles[s];
                for (int i = 0; i + 2 < t.Length; i += 3)
                {
                    Vector3 a = at[t[i]], b = at[t[i + 1]], c = at[t[i + 2]], m = (a + b + c) / 3f;
                    if (Mathf.Max((a - m).sqrMagnitude, Mathf.Max((b - m).sqrMagnitude, (c - m).sqrMagnitude)) < big * big) continue;
                    o.Add(a.x); o.Add(a.y); o.Add(a.z); o.Add(b.x); o.Add(b.y); o.Add(b.z); o.Add(c.x); o.Add(c.y); o.Add(c.z);
                }
            }
            return o.ToArray();
        }

        // ------------------------------------------------------------------ painting and merging

        private static void Roomy<T>(ref T[] a, int n) { if (a.Length < n) a = new T[Mathf.NextPowerOfTwo(n)]; }

        /// <summary>
        /// The light on every corner of a piece (before its own colours). Corners close together and facing alike look round
        /// once between them (their light still falls on each by its own angle): the dearest part of all this by far.
        /// </summary>
        private static void LightPiece(HubPiece q, HubLight light, HubScratch s)
        {
            var f = q.form;
            int n = f.corners.Length;
            Roomy(ref s.at, n); Roomy(ref s.face, n); Roomy(ref s.lit, n); Roomy(ref s.fire, n); Roomy(ref s.spotOf, n);
            Quaternion r = Quaternion.Euler(q.turn);
            var inv = new Vector3(1f / q.scale.x, 1f / q.scale.y, 1f / q.scale.z);
            for (int i = 0; i < n; i++)
            {
                s.at[i] = q.pos + r * Vector3.Scale(f.corners[i], q.scale);
                Vector3 w = r * Vector3.Scale(f.normals[i], inv);
                float m = w.magnitude;
                s.face[i] = m > 1e-9f ? w / m : Vector3.up;
            }
            s.spots.Clear(); s.middle.Clear(); s.way.Clear(); s.count.Clear(); s.nearest.Clear(); s.gap.Clear(); s.seen.Clear(); s.lampsSeen.Clear();
            if (q.Loose)
            {
                // It moves about: one look round, from its middle.
                s.seen.Add(light.Look(q.centre, Vector3.up, s.lampsSeen, s.stack));
                for (int i = 0; i < n; i++) s.spotOf[i] = 0;
            }
            else
            {
                float cell = q.size >= HubBig ? 0.45f : q.size >= HubMiddling ? 0.4f : 0.3f;
                for (int i = 0; i < n; i++)
                {
                    Vector3 p = (s.at[i] - q.centre) / cell, w = s.face[i];
                    long key = (Mathf.FloorToInt(p.x) + 1024L) * 2048L * 2048L + (Mathf.FloorToInt(p.y) + 1024L) * 2048L + Mathf.FloorToInt(p.z) + 1024L;
                    key = key * 27L + (Mathf.RoundToInt(w.x * 1.3f) + 1) * 9 + (Mathf.RoundToInt(w.y * 1.3f) + 1) * 3 + Mathf.RoundToInt(w.z * 1.3f) + 1;
                    int k;
                    if (!s.spots.TryGetValue(key, out k))
                    {
                        s.spots[key] = k = s.count.Count;
                        s.middle.Add(Vector3.zero); s.way.Add(Vector3.zero); s.count.Add(0); s.nearest.Add(i); s.gap.Add(float.MaxValue);
                    }
                    s.middle[k] += s.at[i];
                    s.way[k] += w;
                    s.count[k]++;
                    s.spotOf[i] = k;
                }
                // Each spot looks out from the real corner nearest its middle, so never from inside something.
                for (int i = 0; i < n; i++)
                {
                    int k = s.spotOf[i];
                    float d = (s.at[i] - s.middle[k] / s.count[k]).sqrMagnitude;
                    if (d < s.gap[k]) { s.gap[k] = d; s.nearest[k] = i; }
                }
                for (int k = 0; k < s.count.Count; k++)
                {
                    Vector3 w = s.way[k];
                    float m = w.magnitude;
                    s.seen.Add(light.Look(s.at[s.nearest[k]], m > 1e-6f ? w / m : s.face[s.nearest[k]], s.lampsSeen, s.stack));
                }
            }
            for (int i = 0; i < n; i++)
            {
                float fire;
                Vector3 l = light.At(s.at[i], s.face[i], s.seen[s.spotOf[i]], s.lampsSeen, out fire);
                if (f.shade != null) { Color c = f.shade[i]; l = new Vector3(l.x * Mathf.Lerp(1f, c.r, c.a), l.y * Mathf.Lerp(1f, c.g, c.a), l.z * Mathf.Lerp(1f, c.b, c.a)); }
                s.lit[i] = l;
                s.fire[i] = fire;
            }
        }

        private static byte Kept(float x) { return (byte)(Mathf.Sqrt(Mathf.Clamp(x, 0f, 2f) * 0.5f) * 255f + 0.5f); }
        private static byte Byte(float x) { return (byte)(Mathf.Clamp01(x) * 255f + 0.5f); }

        private static Color32 LightOn(HubScratch s, int i, HubWear w)
        {
            // (An alpha of 255 says it shines by itself, in this colour; a fire's share of anything else's light stops short of that.)
            Vector3 l = s.lit[i], t = w.tint, g = w.glow;
            if (w.shines) return new Color32(Kept(t.x * 1.25f + g.x), Kept(t.y * 1.25f + g.y), Kept(t.z * 1.25f + g.z), 255);
            return new Color32(Kept(l.x * t.x + g.x), Kept(l.y * t.y + g.y), Kept(l.z * t.z + g.z), Byte(s.fire[i] * 0.9f));
        }

        private static void DoHubJob(HubJob job, Dictionary<HubPiece, HubWear[]> wears, HubLight light, HubScratch s, HubPaper paper, RigSheet sheet, LightTree ground)
        {
            var open = new HubPart[7];
            int made = 0;
            foreach (var q in job.pieces)
            {
                LightPiece(q, light, s);
                HubWear[] wear = wears[q];
                bool flip = q.scale.x * q.scale.y * q.scale.z < 0f;
                int charm = q.Loose ? CharmOf(q) : 0, n = q.form.corners.Length;
                for (int part = 0; part < q.form.triangles.Length; part++)
                {
                    int[] t = q.form.triangles[part];
                    if (t.Length == 0) continue;
                    HubWear w = wear[part];
                    if (q.moves)
                    {
                        // (What moves is painted: there's no telling which way a tile lies on something that turns.)
                        if (w.skin != HubSkin.Paint) { lock (_modelsMissing) if (_modelsMissing.Add(q.model + "|moves")) Debug.LogError("[WizardsVRC] " + q.model + " has a part that moves and wears a tile (" + q.form.wears[part] + "): paint it instead."); continue; }
                        w.skin = HubSkin.Rig;
                    }
                    if (w.skin == HubSkin.Tile) Tiled(q, t, w, flip, Part(job, open, HubSkin.Tile, t.Length, ref made), s);
                    else if (w.skin == HubSkin.Water)
                    {
                        // Still water lies in the water's own shader; falling water is a tile that streams.
                        var still = Part(job, open, HubSkin.Water, t.Length, ref made);
                        List<int> falls = null;
                        for (int i = 0; i + 2 < t.Length; i += 3)
                        {
                            Vector3 a = s.at[t[i]], b = s.at[t[i + 1]], c = s.at[t[i + 2]];
                            if (Mathf.Abs(Vector3.Cross(b - a, c - a).normalized.y) < 0.6f) { (falls ?? (falls = new List<int>())).AddRange(new[] { t[i], t[i + 1], t[i + 2] }); continue; }
                            for (int k = 0; k < 3; k++) { still.triangles.Add(still.plain.Count); still.plain.Add(k == 0 ? a : k == 1 ? (flip ? c : b) : flip ? b : c); }
                        }
                        if (falls != null)
                        {
                            w.flow = 0.45f;
                            Tiled(q, falls.ToArray(), w, flip, Part(job, open, HubSkin.Tile, falls.Count, ref made), s);
                        }
                    }
                    else
                    {
                        var to = Part(job, open, w.skin, t.Length, ref made);
                        Roomy(ref s.map, n);
                        for (int i = 0; i < n; i++) s.map[i] = -1;
                        Vector4 spin = Vector4.zero;
                        var spin2 = new Color32();
                        if (q.Loose)
                        {
                            spin = new Vector4(q.pos.x, q.pos.y, q.pos.z, charm);
                            spin2 = new Color32(Byte(Mathf.Repeat(q.turn.y / 360f, 1f)), Byte(Mathf.Repeat(q.pos.x * 0.713f + q.pos.y * 1.31f + q.pos.z * 0.377f, 1f)), Byte(q.size / 12.75f), 0);
                            to.roams |= CharmRoams(charm);
                            to.range = Mathf.Max(to.range, CharmRange(charm));
                        }
                        for (int i = 0; i + 2 < t.Length; i += 3)
                            for (int k = 0; k < 3; k++)
                            {
                                int v = t[i + (flip && k > 0 ? 3 - k : k)], at = s.map[v];
                                if (at < 0)
                                {
                                    Vector2 uv = q.form.uvs[v];
                                    ushort u16 = (ushort)(Mathf.Clamp01(w.page.x + uv.x * w.page.z) * 65535f + 0.5f), v16 = (ushort)(Mathf.Clamp01(w.page.y + uv.y * w.page.w) * 65535f + 0.5f);
                                    Color32 l = LightOn(s, v, w);
                                    if (q.moves) { at = to.rig.Count; to.rig.Add(new RigCorner { at = s.at[v], light = l, u = u16, v = v16, a = JointOf(q, q.form.jointA[v]), b = JointOf(q, q.form.jointB[v]), c = Sixteen(q.form.pull[v]) }); }
                                    else if (q.Loose) { at = to.charm.Count; to.charm.Add(new CharmCorner { at = s.at[v], light = l, u = u16, v = v16, charm = spin, charm2 = spin2 }); }
                                    else { at = to.paint.Count; to.paint.Add(new PaintCorner { at = s.at[v], light = l, u = u16, v = v16 }); }
                                    s.map[v] = at;
                                }
                                to.triangles.Add(at);
                            }
                    }
                }
            }
            foreach (var q in job.effects)
            {
                int cards = 0;
                foreach (var e in q.rig.effects) cards += e.cards;
                AddEffects(q, Part(job, open, HubSkin.Fx, cards * 4, ref made), paper);
            }
            foreach (var q in job.shades) AddShade(q, Part(job, open, HubSkin.Shade, 25, ref made), sheet, ground, s.stack);
            job.done.RemoveAll(p => p.triangles.Count == 0);
        }

        /// <summary>A joint's number on the hub's sheet (0: the prop's root, which never moves).</summary>
        private static ushort JointOf(HubPiece q, int joint) { return (ushort)(joint == 0 ? 0 : q.joint + joint - 1); }

        /// <summary>The mesh of this skin still being filled, or a new one if the next piece might not fit (65,535 corners is what a small index can count).</summary>
        private static HubPart Part(HubJob job, HubPart[] open, HubSkin skin, int coming, ref int made)
        {
            var p = open[(int)skin];
            if (p != null && p.Corners + coming <= 65535) return p;
            p = new HubPart { name = job.bucket + "|" + job.sort + "|" + (job.sort == 3 && skin == HubSkin.Paint ? "Charm" : skin.ToString()) + "|" + made++ };
            open[(int)skin] = p;
            job.done.Add(p);
            return p;
        }

        private static void Tiled(HubPiece q, int[] t, HubWear w, bool flip, HubPart to, HubScratch s)
        {
            int n = q.form.corners.Length;
            Roomy(ref s.map, n * 4);
            for (int i = 0; i < n * 4; i++) s.map[i] = -1;
            byte layer = (byte)w.layer, metres = (byte)Mathf.Clamp(Mathf.RoundToInt(w.metres * 10f), 0, 255), flow = Byte(w.flow);
            // (A piece that lays the picture out itself starts a few whole repeats further on or not, so that two of the same don't pick the same versions.)
            int start = w.metres > 0f ? 0 : (int)(Mathf.Repeat(Mathf.Sin(q.pos.x * 12.9898f + q.pos.y * 37.719f + q.pos.z * 78.233f) * 4375.85f, 1f) * 15.99f);
            for (int i = 0; i + 2 < t.Length; i += 3)
            {
                // Which way the pattern lies: flat on what lies, along the wall on what stands (each face for itself, so its corners agree).
                int lies = 3;
                if (w.metres > 0f)
                {
                    Vector3 a = s.at[t[i]], f = Vector3.Cross(s.at[t[i + 1]] - a, s.at[t[i + 2]] - a).normalized;
                    lies = Mathf.Abs(f.y) > 0.6f ? 0 : Mathf.Abs(f.x) > Mathf.Abs(f.z) ? 1 : 2;
                }
                for (int k = 0; k < 3; k++)
                {
                    int v = t[i + (flip && k > 0 ? 3 - k : k)], at = s.map[v * 4 + lies];
                    if (at < 0)
                    {
                        s.map[v * 4 + lies] = at = to.tile.Count;
                        Vector2 uv = q.form.uvs[v] + new Vector2(start % 4, start / 4);
                        to.tile.Add(new TileCorner { at = s.at[v], light = LightOn(s, v, w), u = Mathf.FloatToHalf(uv.x), v = Mathf.FloatToHalf(uv.y), tile = new Color32(layer, metres, (byte)lies, flow) });
                    }
                    to.triangles.Add(at);
                }
            }
        }

        // ------------------------------------------------------------------ Unity's side of it

        private static Mesh PackCorners<T>(string name, T[] corners, List<int> triangles, VertexAttributeDescriptor[] layout) where T : struct
        {
            var m = new Mesh { name = name };
            m.SetVertexBufferParams(corners.Length, layout);
            m.SetVertexBufferData(corners, 0, 0, corners.Length);
            if (corners.Length <= 65535)
            {
                var t = new ushort[triangles.Count];
                for (int i = 0; i < t.Length; i++) t[i] = (ushort)triangles[i];
                m.SetIndexBufferParams(t.Length, IndexFormat.UInt16);
                m.SetIndexBufferData(t, 0, 0, t.Length);
            }
            else
            {
                m.SetIndexBufferParams(triangles.Count, IndexFormat.UInt32);
                m.SetIndexBufferData(triangles.ToArray(), 0, 0, triangles.Count);
            }
            m.subMeshCount = 1;
            m.SetSubMesh(0, new SubMeshDescriptor(0, triangles.Count));
            m.RecalculateBounds();
            // Drawn, never read: without this every player would keep a second copy of it in memory.
            var so = new SerializedObject(m);
            var readable = so.FindProperty("m_IsReadable");
            if (readable != null) { readable.boolValue = false; so.ApplyModifiedPropertiesWithoutUndo(); }
            return m;
        }

        private static Mesh PackHubPart(HubPart p)
        {
            Mesh m;
            if (p.paint.Count > 0) m = PackCorners(p.name, p.paint.ToArray(), p.triangles, PaintLayout);
            else if (p.tile.Count > 0) m = PackCorners(p.name, p.tile.ToArray(), p.triangles, TileLayout);
            else if (p.rig.Count > 0 || p.fx.Count > 0)
            {
                m = PackCorners(p.name, (p.rig.Count > 0 ? p.rig : p.fx).ToArray(), p.triangles, RigLayout);
                m.bounds = new Bounds(m.bounds.center, m.bounds.size + Vector3.one * (p.rig.Count > 0 ? 2.5f : 5f));
            }
            else if (p.charm.Count > 0)
            {
                m = PackCorners(p.name, p.charm.ToArray(), p.triangles, CharmLayout);
                // They wander from where they were built: drawn a little before they come into view (roamers always).
                m.bounds = p.roams ? new Bounds(Vector3.zero, new Vector3(600f, 400f, 600f)) : new Bounds(m.bounds.center, m.bounds.size + Vector3.one * (4f + p.range));
            }
            else
            {
                m = new Mesh { name = p.name, indexFormat = p.plain.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
                m.SetVertices(p.plain);
                m.SetTriangles(p.triangles, 0);
                m.RecalculateNormals();
                m.RecalculateBounds();
            }
            return m;
        }

        /// <summary>What you bump into, a mesh a group: pieces in their own shape, boxes round the plainer ones, and the unseen ramps and kerbs.</summary>
        private static List<Mesh> HubSolids(HubPaper paper)
        {
            var at = new Dictionary<string, List<Vector3>>();
            var tris = new Dictionary<string, List<int>>();
            var weld = new Dictionary<string, Dictionary<Vector3Int, int>>();
            System.Action<string, Vector3, Vector3, Vector3> add = (group, a, b, c) =>
            {
                List<Vector3> v;
                if (!at.TryGetValue(group, out v))
                {
                    at[group] = v = new List<Vector3>();
                    tris[group] = new List<int>();
                    weld[group] = new Dictionary<Vector3Int, int>();
                }
                var w = weld[group];
                int[] k = new int[3];
                for (int i = 0; i < 3; i++)
                {
                    Vector3 p = i == 0 ? a : i == 1 ? b : c;
                    var key = new Vector3Int(Mathf.RoundToInt(p.x * 400f), Mathf.RoundToInt(p.y * 400f), Mathf.RoundToInt(p.z * 400f));
                    if (!w.TryGetValue(key, out k[i])) { w[key] = k[i] = v.Count; v.Add(p); }
                }
                if (k[0] == k[1] || k[1] == k[2] || k[0] == k[2]) return;
                tris[group].AddRange(k);
            };
            System.Action<string, Vector3, Quaternion, Vector3> box = (group, p, r, size) =>
            {
                var c = new Vector3[8];
                for (int i = 0; i < 8; i++) c[i] = p + r * new Vector3(((i & 1) == 0 ? -0.5f : 0.5f) * size.x, ((i & 2) == 0 ? -0.5f : 0.5f) * size.y, ((i & 4) == 0 ? -0.5f : 0.5f) * size.z);
                for (int i = 0; i < HubBoxFaces.Length; i += 4)
                {
                    add(group, c[HubBoxFaces[i]], c[HubBoxFaces[i + 1]], c[HubBoxFaces[i + 2]]);
                    add(group, c[HubBoxFaces[i]], c[HubBoxFaces[i + 2]], c[HubBoxFaces[i + 3]]);
                }
            };
            foreach (var q in paper.pieces)
            {
                if (q.form == null) continue;
                HubForm form = q.whole ?? q.form;
                Quaternion r = Quaternion.Euler(q.turn);
                string group = q.size > 60f ? q.group + "." + q.model.Substring(q.model.IndexOf('/') + 1) : q.group;
                if (q.Solid)
                {
                    bool flip = q.scale.x * q.scale.y * q.scale.z < 0f;
                    var p = new Vector3[form.corners.Length];
                    for (int i = 0; i < p.Length; i++) p[i] = q.pos + r * Vector3.Scale(form.corners[i], q.scale);
                    for (int s = 0; s < form.triangles.Length; s++)
                    {
                        if (form.wears[s] == "@Water") continue;
                        int[] t = form.triangles[s];
                        for (int i = 0; i + 2 < t.Length; i += 3) add(group, p[t[i]], p[t[i + (flip ? 2 : 1)]], p[t[i + (flip ? 1 : 2)]]);
                    }
                }
                else if (q.Box > 0f)
                {
                    Bounds b = q.form.bounds;
                    box(group, q.pos + r * Vector3.Scale(b.center, q.scale), r, Vector3.Scale(new Vector3(b.size.x * q.Box, b.size.y, b.size.z * q.Box), q.scale));
                }
            }
            foreach (var b in paper.blocks) box(b.group, b.pos, Quaternion.Euler(b.turn), b.size);
            var made = new List<Mesh>();
            foreach (var kv in at)
            {
                var m = new Mesh { name = kv.Key + "|Solid", indexFormat = kv.Value.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
                m.SetVertices(kv.Value);
                m.SetTriangles(tris[kv.Key], 0);
                m.RecalculateBounds();
                made.Add(m);
            }
            return made;
        }

        // A box's six sides, facing out (corner i: +x if bit 0, +y if bit 1, +z if bit 2).
        private static readonly int[] HubBoxFaces = { 0, 2, 3, 1, 5, 7, 6, 4, 4, 6, 2, 0, 1, 3, 7, 5, 2, 6, 7, 3, 4, 0, 1, 5 };

        /// <summary>
        /// Puts a hub's merged meshes in the scene: big ones always there (and hiding what's behind them), middling and small
        /// ones gone from a distance, loose ones moving by themselves, and what you bump into.
        /// </summary>
        private static void PlaceHubMeshes(Transform root, HubMeshes made, HubMats mats, float outdoors)
        {
            const StaticEditorFlags still = StaticEditorFlags.OccludeeStatic;
            var parents = new Dictionary<string, Transform>();
            var fades = new Dictionary<string, List<Renderer>[]>();
            Transform seen = Child(root, "HubMeshes", Vector3.zero), solid = Child(root, "HubSolids", Vector3.zero);
            int drawn = 0, solids = 0;
            foreach (Mesh m in made.meshes)
            {
                string[] f = m.name.Split('|');
                if (f.Length == 2 && f[1] == "Solid")
                {
                    var g = Child(solid, f[0], Vector3.zero).gameObject;
                    var mc = g.AddComponent<MeshCollider>();
                    mc.sharedMesh = m;
                    solids++;
                    continue;
                }
                if (f.Length != 4) continue;    // (a private room's: HubDorms.cs places those)
                Transform parent;
                if (!parents.TryGetValue(f[0], out parent)) parents[f[0]] = parent = Child(seen, f[0], Vector3.zero);
                int sort = f[1][0] - '0';
                var go = Child(parent, f[2] + f[1], Vector3.zero).gameObject;
                go.AddComponent<MeshFilter>().sharedMesh = m;
                var r = go.AddComponent<MeshRenderer>();
                r.sharedMaterial = f[2] == "Paint" ? mats.paint : f[2] == "Rig" ? mats.rig : f[2] == "Fx" ? mats.fx : f[2] == "Shade" ? mats.shade : f[2] == "Charm" ? mats.charm : f[2] == "Tile" ? mats.tiles : f[2] == "Cut" ? mats.cut : mats.water;
                r.shadowCastingMode = ShadowCastingMode.Off;
                r.receiveShadows = false;
                r.lightProbeUsage = LightProbeUsage.Off;
                r.reflectionProbeUsage = ReflectionProbeUsage.Off;
                GameObjectUtility.SetStaticEditorFlags(go, sort == 0 && (f[2] == "Paint" || f[2] == "Tile") ? still | StaticEditorFlags.OccluderStatic : still);
                drawn++;
                if (sort == 0 || f[0] == "Roaming" || f[0].StartsWith("Sky")) continue;
                List<Renderer>[] l;
                if (!fades.TryGetValue(f[0], out l)) fades[f[0]] = l = new[] { new List<Renderer>(), new List<Renderer>(), new List<Renderer>() };
                l[sort - 1].Add(r);
            }
            foreach (var kv in fades)
            {
                bool inside = HubIndoors(kv.Key);
                FadeWithDistance(parents[kv.Key], "LOD_" + kv.Key, kv.Value, inside ? new[] { 48f, 26f, 42f } : new[] { outdoors, outdoors * 0.42f, outdoors * 0.75f });
            }
            Debug.Log("[WizardsVRC] " + root.name + ": " + drawn + " merged meshes to draw, " + solids + " to bump into, in " + parents.Count + " parts.");
        }

        /// <summary>Lists of renderers that stop being drawn from different distances (metres), as one LOD group: Unity only has to judge the distance once.</summary>
        private static void FadeWithDistance(Transform parent, string name, List<Renderer>[] lists, float[] far)
        {
            var order = new List<int>();
            Bounds b = new Bounds();
            bool any = false;
            for (int i = 0; i < lists.Length; i++)
            {
                if (lists[i].Count == 0) continue;
                order.Add(i);
                foreach (var r in lists[i]) { if (any) b.Encapsulate(r.bounds); else { b = r.bounds; any = true; } }
            }
            if (!any) return;
            order.Sort((x, y) => far[x].CompareTo(far[y]));
            float size = Mathf.Max(b.size.x, Mathf.Max(b.size.y, b.size.z));
            var lod = Child(parent, name, Vector3.zero).gameObject.AddComponent<LODGroup>();
            lod.fadeMode = LODFadeMode.None;
            var lods = new List<LOD>();
            float last = 1f;
            for (int k = 0; k < order.Count; k++)
            {
                // From here on, everything that's still drawn at this distance or further.
                var rs = new List<Renderer>();
                for (int j = k; j < order.Count; j++) rs.AddRange(lists[order[j]]);
                // Measured from the edge of the group, not its middle: half its size nearer.
                float h = Mathf.Min(last - 0.001f, Mathf.Clamp(size / (2f * (far[order[k]] + size * 0.5f)), 0.005f, 0.95f));
                last = h;
                lods.Add(new LOD(h, rs.ToArray()));
            }
            lod.SetLODs(lods.ToArray());
            lod.localReferencePoint = lod.transform.InverseTransformPoint(b.center);
            lod.size = size;
        }
    }
}
