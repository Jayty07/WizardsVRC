using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Reading a hub off its paper: Assets/WizardsVRC/WorldData/Hubs/&lt;hub&gt;.txt, written by the hub's own script in
    /// Tools/blender (lay_starfall.py and its rooms; the format is described at the top of hublay.py). It says which model
    /// stands where and in what colours, what's solid, where the lamps are, and leaves marks for the hub's builder: a seat
    /// here, a mirror there, a professor's place. WizardsVRCSceneBuilder.HubMeshes.cs turns the models into a few hundred
    /// merged meshes with their light painted in; each hub's own builder (HubStarfall.cs...) hangs the workings on the marks.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string HubPaperDir = "Assets/WizardsVRC/WorldData/Hubs", StreetPaperDir = "Assets/WizardsVRC/WorldData/Streets";

        /// <summary>A picture that repeats over walls, floors and roofs, in one colour, so many metres a tile.</summary>
        private sealed class HubTile
        {
            public string name, picture;
            public Color colour;
            public float metres, glow;
            public bool cut;
        }

        /// <summary>One model standing somewhere in a hub.</summary>
        private sealed class HubPiece
        {
            public string model, name, flags, group;
            public Vector3 pos, turn, scale;
            public Dictionary<string, string> slots;
            public HubForm form;
            public Vector3 centre;
            public float size;
            /// <summary>A prop with a rig (HubRigs.cs): its first joint and effect on the hub's sheet. 'moves': this is the part of it that does, 'whole' all of it.</summary>
            public PropRig rig;
            public HubForm whole;
            public int joint, effect;
            public bool moves;
            /// <summary>The joint all of it hangs on, if it's a rigged thing that flies about (0: it stays where it stands).</summary>
            public int flight;
            public bool Loose { get { return flags.IndexOf('l') >= 0; } }
            public bool Unseen { get { return flags.IndexOf('x') >= 0; } }
            public bool Solid { get { return flags.IndexOf('c') >= 0 || flags.IndexOf('x') >= 0; } }
            /// <summary>How fat a box to bump into it has (0 = none).</summary>
            public float Box
            {
                get
                {
                    float f;
                    return flags.Length > 1 && flags[0] == 'b' && float.TryParse(flags.Substring(1).TrimEnd('l'), NumberStyles.Float, CultureInfo.InvariantCulture, out f) ? f : 0f;
                }
            }
        }

        /// <summary>Something solid that can't be seen (a ramp over stairs, a kerb).</summary>
        private struct HubBlock
        {
            public Vector3 pos, turn, size;
            public string name, group;
        }

        /// <summary>A mark for the hub's builder: what goes here, which way it faces, and anything else it was told.</summary>
        private sealed class HubMark
        {
            public string kind, group;
            public Vector3 pos;
            public Vector3 turn;
            public Dictionary<string, string> said;
            public Quaternion Rot { get { return Quaternion.Euler(turn); } }
            public Vector3 Forward { get { return Rot * Vector3.forward; } }
            public Vector3 Right { get { return Rot * Vector3.right; } }
            public string Say(string key, string otherwise = "") { string v; return said.TryGetValue(key, out v) ? v : otherwise; }
            public float Num(string key, float otherwise = 0f) { string v; return said.TryGetValue(key, out v) ? HubNum(v) : otherwise; }
            public Color Hue(string key, Color otherwise) { string v; float g; return said.TryGetValue(key, out v) ? HubHue(v, out g) : otherwise; }
        }

        private sealed class HubPaper
        {
            public string name, text;
            /// <summary>The picture its painted things share (Models/Hubs): a world's town and streets all wear the one.</summary>
            public string atlas;
            public int atlasWide, atlasHigh;
            /// <summary>How many of its repeating pictures keep still (HubTiles counts them; the ones that move come after).</summary>
            public int stills;
            /// <summary>Which texels of the hub's picture shine by themselves (filled when first asked).</summary>
            public bool[] shine;
            /// <summary>Where each painted page went on the hub's one picture (x, y, width, height, all 0-1, from the bottom left).</summary>
            public readonly Dictionary<string, Vector4> pages = new Dictionary<string, Vector4>();
            public readonly Dictionary<string, HubTile> tiles = new Dictionary<string, HubTile>();
            public readonly Dictionary<string, string> wear = new Dictionary<string, string>();
            public readonly List<HubPiece> pieces = new List<HubPiece>();
            public readonly List<HubBlock> blocks = new List<HubBlock>();
            public readonly List<HubLamp> lamps = new List<HubLamp>();
            public readonly List<HubMark> marks = new List<HubMark>();
            /// <summary>What the whole hub goes by: its sun, its sky's colours (HubLight reads them).</summary>
            public readonly Dictionary<string, string> said = new Dictionary<string, string>();

            public List<HubMark> Marks(string kind)
            {
                var l = new List<HubMark>();
                foreach (var m in marks) if (m.kind == kind) l.Add(m);
                return l;
            }

            public HubMark Mark(string kind, string key = null, string value = null)
            {
                foreach (var m in marks) if (m.kind == kind && (key == null || m.Say(key) == value)) return m;
                return null;
            }
        }

        private static float HubNum(string s)
        {
            float f;
            return float.TryParse(s, NumberStyles.Float, CultureInfo.InvariantCulture, out f) ? f : 0f;
        }

        private static Vector3 HubTrio(string s)
        {
            var q = s.Split(',');
            return q.Length < 3 ? Vector3.zero : new Vector3(HubNum(q[0]), HubNum(q[1]), HubNum(q[2]));
        }

        /// <summary>"#rrggbb" or "#rrggbb*glow".</summary>
        private static Color HubHue(string s, out float glow)
        {
            glow = 0f;
            int star = s.IndexOf('*');
            if (star > 0) { glow = HubNum(s.Substring(star + 1)); s = s.Substring(0, star); }
            Color c;
            return ColorUtility.TryParseHtmlString(s, out c) ? c : Color.white;
        }

        private static Dictionary<string, string> HubPairs(string s)
        {
            var d = new Dictionary<string, string>();
            foreach (string part in s.Split(';'))
            {
                int eq = part.IndexOf('=');
                if (eq > 0) d[part.Substring(0, eq)] = part.Substring(eq + 1).Replace("\\n", "\n");
            }
            return d;
        }

        /// <summary>A hub's or a street's paper, or null (with an error in the Console) if it isn't there.</summary>
        private static HubPaper ReadHubPaper(string hub, string folder = HubPaperDir)
        {
            string path = folder + "/" + hub + ".txt";
            if (!File.Exists(path))
            {
                Debug.LogError("[WizardsVRC] No plan at " + path + ". Get it from the repo, or lay it out with Tools/blender/build.py " + (folder == HubPaperDir ? "hubs " : "streets ") + hub + ".");
                return null;
            }
            var p = new HubPaper { name = hub, text = File.ReadAllText(path), atlas = hub + "Atlas" };
            string group = "Hub";
            var fires = new List<Vector3>();
            foreach (string raw in p.text.Split('\n'))
            {
                string line = raw.TrimEnd('\r');
                if (line.Length < 2 || line[1] != '|') continue;
                string[] f = line.Split('|');
                switch (line[0])
                {
                    case 'i': p.atlasWide = (int)HubNum(f[1]); p.atlasHigh = (int)HubNum(f[2]); if (f.Length > 3 && f[3].Length > 0) p.atlas = f[3]; break;
                    case 'a':
                        p.pages[f[1]] = new Vector4(HubNum(f[2]) / p.atlasWide, HubNum(f[3]) / p.atlasHigh, HubNum(f[4]) / p.atlasWide, HubNum(f[5]) / p.atlasHigh);
                        break;
                    case 't':
                    {
                        float g;
                        p.tiles[f[1]] = new HubTile { name = f[1], picture = f[2], colour = HubHue(f[3], out g), metres = HubNum(f[4]), glow = HubNum(f[5]), cut = f.Length > 6 && f[6] == "1" };
                        break;
                    }
                    case 'd': p.wear[f[1]] = f[2]; break;
                    case 's': p.said[f[1]] = f[2]; break;
                    case 'g': group = f[1]; break;
                    case 'm':
                        p.pieces.Add(new HubPiece { model = f[1], pos = HubTrio(f[2]), turn = HubTrio(f[3]), scale = HubTrio(f[4]), flags = f[5], name = f[6], slots = HubPairs(f[7]), group = group });
                        break;
                    case 'b': p.blocks.Add(new HubBlock { pos = HubTrio(f[1]), turn = HubTrio(f[2]), size = HubTrio(f[3]), name = f.Length > 4 ? f[4] : "", group = group }); break;
                    case 'p':
                    {
                        float g;
                        Color c = HubHue(f[2], out g).linear;
                        float k = HubNum(f[4]);
                        p.lamps.Add(new HubLamp { pos = HubTrio(f[1]), r = c.r * k, g = c.g * k, b = c.b * k, reach = HubNum(f[3]) });
                        break;
                    }
                    case 'k':
                    {
                        var m = new HubMark { kind = f[1], pos = HubTrio(f[2]), turn = HubTrio(f[3]), said = HubPairs(f[4]), group = group };
                        p.marks.Add(m);
                        if (m.kind == "fire" || m.kind == "hearth") fires.Add(m.pos);
                        break;
                    }
                }
            }
            // A lamp beside a fire is the fire's own light: it flickers.
            for (int i = 0; i < p.lamps.Count; i++)
                foreach (Vector3 at in fires)
                    if ((p.lamps[i].pos - at).sqrMagnitude < 6.25f)
                    {
                        HubLamp l = p.lamps[i];
                        l.fire = true;
                        p.lamps[i] = l;
                        break;
                    }
            return p;
        }

        // ------------------------------------------------------------------ what a model's parts wear

        /// <summary>A model as the hub's merger wants it: its corners, and each part's triangles with the name of what it wears.</summary>
        private sealed class HubForm
        {
            public Vector3[] corners, normals;
            public Vector2[] uvs;
            public Color[] shade;               // light worked into a tiled model's own corners by Tools/blender (or none)
            public int[][] triangles;
            public string[] wears;
            public Bounds bounds;
            // A rigged prop's: what each corner hangs on, then the same thing taken apart into what keeps still and what moves,
            // whose corners know their joints (from 1; 0 = none): one, another that pulls at them, and how hard.
            public BoneWeight[] weights;
            /// <summary>By submesh, for what's of wood: which way every triangle's timber runs (HubGrain).</summary>
            public readonly Dictionary<int, HubGrain> grain = new Dictionary<int, HubGrain>();
            public HubForm still, moving;
            /// <summary>What of it is in your way (PlanOf). Kept with it, so that it goes when its town's done.</summary>
            public HubPlan plan;
            public int[] jointA, jointB;
            public float[] pull;
        }

        private enum HubSkin { Paint, Tile, Cut, Water, Rig, Fx, Shade }

        /// <summary>
        /// The timbers a wooden part is made of: posts, beams, braces, each a piece by itself, and which way each is longest, so that the
        /// grain runs along it however it leans (a picture laid by where a wall stands would run across every beam but one).
        /// </summary>
        private sealed class HubGrain
        {
            public int[] of;                    // every triangle's timber
            public Vector3[] way, middle;       // (zero: as thick as it's long)

            public static HubGrain Of(HubForm form, int part)
            {
                lock (form.grain)
                {
                    HubGrain g;
                    if (!form.grain.TryGetValue(part, out g)) form.grain[part] = g = new HubGrain(form.corners, form.triangles[part]);
                    return g;
                }
            }

            private HubGrain(Vector3[] at, int[] t)
            {
                // Corners in one place are one corner; triangles that share one are one timber.
                var same = new Dictionary<Vector3Int, int>();
                var up = new List<int>();
                System.Func<int, int> top = null;
                top = i => { while (up[i] != i) { up[i] = up[up[i]]; i = up[i]; } return i; };
                var id = new int[t.Length];
                for (int i = 0; i < t.Length; i++)
                {
                    Vector3 p = at[t[i]] * 500f;
                    var k = new Vector3Int(Mathf.RoundToInt(p.x), Mathf.RoundToInt(p.y), Mathf.RoundToInt(p.z));
                    if (!same.TryGetValue(k, out id[i])) { same[k] = id[i] = up.Count; up.Add(up.Count); }
                }
                for (int i = 0; i + 2 < t.Length; i += 3) { up[top(id[i + 1])] = top(id[i]); up[top(id[i + 2])] = top(id[i]); }
                var number = new Dictionary<int, int>();
                of = new int[t.Length / 3];
                for (int i = 0; i < of.Length; i++)
                {
                    int r = top(id[i * 3]), n;
                    if (!number.TryGetValue(r, out n)) number[r] = n = number.Count;
                    of[i] = n;
                }
                int all = number.Count;
                var points = new List<Vector3>[all];
                for (int i = 0; i < all; i++) points[i] = new List<Vector3>();
                var seen = new HashSet<int>();
                for (int i = 0; i < t.Length; i++) if (seen.Add(id[i])) points[of[i / 3]].Add(at[t[i]]);
                way = new Vector3[all];
                middle = new Vector3[all];
                for (int i = 0; i < all; i++)
                {
                    foreach (Vector3 p in points[i]) middle[i] += p / points[i].Count;
                    // Its longest way: from the two corners furthest apart, drawn straight by all the rest.
                    Vector3 d = Vector3.up;
                    float best = 0f;
                    foreach (Vector3 p in points[i]) if ((p - middle[i]).sqrMagnitude > best) { best = (p - middle[i]).sqrMagnitude; d = (p - middle[i]).normalized; }
                    for (int k = 0; k < 12; k++)
                    {
                        Vector3 sum = Vector3.zero;
                        foreach (Vector3 p in points[i]) sum += (p - middle[i]) * Vector3.Dot(p - middle[i], d);
                        if (sum.sqrMagnitude < 1e-12f) break;
                        d = sum.normalized;
                    }
                    float along = 0f, wide = 0f;
                    foreach (Vector3 p in points[i]) { Vector3 q = p - middle[i]; float a = Vector3.Dot(q, d); along += a * a; wide += (q - d * a).sqrMagnitude; }
                    way[i] = along > wide * 0.8f ? d : Vector3.zero;
                }
            }
        }

        /// <summary>What one part of one placed model wears, worked out: on the hub's one picture, or on its stack of tiles.</summary>
        private struct HubWear
        {
            public HubSkin skin;
            public Vector4 page;                // on the picture (x, y, width, height)
            public int layer;                   // in the stack
            public float metres, flow;
            public Vector3 tint, glow;          // linear
            public bool shines;                 // a coloured lamp, window or gem: lit by itself, in its own colour
            public bool grain;                  // wood, whose picture runs along whatever it's on (HubGrain)
        }

        /// <summary>
        /// Whether a painted part shines by itself: its spots on the picture have no alpha (that's how a page marks a lamp).
        /// Asked of coloured parts only: a plain one's lamps shine texel by texel (Shaders/PSXHub.shader).
        /// </summary>
        private static bool Shines(HubPaper paper, HubForm f, int part, Vector4 page)
        {
            if (paper.shine == null)
            {
                int w, h;
                Color32[] px = PicturePixels(ModelsDir + "/Hubs/" + paper.atlas + ".png", out w, out h);
                if (px == null || w != paper.atlasWide || h != paper.atlasHigh) { paper.shine = new bool[1]; return false; }
                paper.shine = new bool[px.Length];
                for (int i = 0; i < px.Length; i++) paper.shine[i] = px[i].a < 128;
            }
            if (paper.shine.Length < 2) return false;
            int[] t = f.triangles[part];
            int yes = 0, all = 0;
            for (int i = 0; i + 2 < t.Length; i += 3)
            {
                Vector2 uv = (f.uvs[t[i]] + f.uvs[t[i + 1]] + f.uvs[t[i + 2]]) / 3f;
                int x = Mathf.Clamp((int)((page.x + uv.x * page.z) * paper.atlasWide), 0, paper.atlasWide - 1), y = Mathf.Clamp((int)((page.y + uv.y * page.w) * paper.atlasHigh), 0, paper.atlasHigh - 1);
                all++;
                if (paper.shine[y * paper.atlasWide + x]) yes++;
            }
            return yes * 2 > all;
        }

        private static HubForm FormOf(string model, Dictionary<string, HubForm> known)
        {
            HubForm f;
            if (known.TryGetValue(model, out f)) return f;
            ModelShape s;
            if (ShapeOfModel(model, out s))
            {
                f = new HubForm
                {
                    corners = s.mesh.vertices, normals = s.mesh.normals, uvs = s.mesh.uv, shade = s.mesh.colors,
                    triangles = new int[s.mesh.subMeshCount][], wears = s.materials, bounds = s.mesh.bounds,
                };
                for (int i = 0; i < f.triangles.Length; i++) f.triangles[i] = s.mesh.GetTriangles(i);
                if (f.uvs.Length != f.corners.Length) f.uvs = new Vector2[f.corners.Length];
                if (f.shade.Length != f.corners.Length) f.shade = null;
                if (f.normals.Length != f.corners.Length)
                {
                    Debug.LogWarning("[WizardsVRC] " + model + " came in without normals; its light will be flat.");
                    f.normals = new Vector3[f.corners.Length];
                    for (int i = 0; i < f.normals.Length; i++) f.normals[i] = Vector3.up;
                }
                if (s.bones != null)
                {
                    f.weights = s.mesh.boneWeights;
                    if (f.weights.Length != f.corners.Length) f.weights = null;
                }
                Weld(f);
                PartForm(f, s.bones, RigOf(model));
            }
            known[model] = f;
            return f;
        }

        /// <summary>
        /// Corners that are the same to the eye (within a tenth of a millimetre and a degree or two) become one: an importer
        /// tells apart far more of them than there are, and every one is kept hundreds of times over in a merged hub.
        /// </summary>
        private static void Weld(HubForm f)
        {
            int n = f.corners.Length, kept = 0;
            var known = new Dictionary<string, int>(n);
            var to = new int[n];
            var key = new System.Text.StringBuilder(64);
            for (int i = 0; i < n; i++)
            {
                Vector3 p = f.corners[i], w = f.normals[i];
                Vector2 u = f.uvs[i];
                key.Length = 0;
                key.Append((char)(Mathf.RoundToInt(p.x * 10000f) & 0xffff)).Append((char)((Mathf.RoundToInt(p.x * 10000f) >> 16) & 0xffff));
                key.Append((char)(Mathf.RoundToInt(p.y * 10000f) & 0xffff)).Append((char)((Mathf.RoundToInt(p.y * 10000f) >> 16) & 0xffff));
                key.Append((char)(Mathf.RoundToInt(p.z * 10000f) & 0xffff)).Append((char)((Mathf.RoundToInt(p.z * 10000f) >> 16) & 0xffff));
                key.Append((char)(Mathf.RoundToInt(w.x * 30f) + 40)).Append((char)(Mathf.RoundToInt(w.y * 30f) + 40)).Append((char)(Mathf.RoundToInt(w.z * 30f) + 40));
                key.Append((char)(Mathf.RoundToInt(u.x * 4096f) & 0xffff)).Append((char)(Mathf.RoundToInt(u.y * 4096f) & 0xffff)).Append((char)((Mathf.RoundToInt(u.x * 4096f) >> 16) & 0xffff)).Append((char)((Mathf.RoundToInt(u.y * 4096f) >> 16) & 0xffff));
                if (f.shade != null) key.Append((char)(Mathf.RoundToInt(f.shade[i].r * 40f) + 1)).Append((char)(Mathf.RoundToInt(f.shade[i].g * 40f) + 1)).Append((char)(Mathf.RoundToInt(f.shade[i].b * 40f) + 1));
                if (f.weights != null) key.Append((char)f.weights[i].boneIndex0).Append((char)(f.weights[i].weight1 > 0.004f ? f.weights[i].boneIndex1 + 1 : 0)).Append((char)Mathf.RoundToInt(f.weights[i].weight1 * 60f));
                string k = key.ToString();
                int at;
                if (!known.TryGetValue(k, out at))
                {
                    known[k] = at = kept++;
                    f.corners[at] = p;
                    f.normals[at] = w;
                    f.uvs[at] = u;
                    if (f.shade != null) f.shade[at] = f.shade[i];
                    if (f.weights != null) f.weights[at] = f.weights[i];
                }
                to[i] = at;
            }
            if (kept == n) return;
            System.Array.Resize(ref f.corners, kept);
            System.Array.Resize(ref f.normals, kept);
            System.Array.Resize(ref f.uvs, kept);
            if (f.shade != null) System.Array.Resize(ref f.shade, kept);
            if (f.weights != null) System.Array.Resize(ref f.weights, kept);
            foreach (int[] t in f.triangles) for (int i = 0; i < t.Length; i++) t[i] = to[t[i]];
        }

        private static Vector3 Linear(Color c, float k = 1f) { Color l = c.linear; return new Vector3(l.r, l.g, l.b) * k; }

        /// <summary>What a part wears: its model's material name ("Page", "Page__Slot" or "@Slot"), what the piece was told, and the hub's own habits.</summary>
        private static HubWear WearOf(HubPaper paper, HubPiece q, int index, Dictionary<string, int> layers)
        {
            string part = q.form.wears[index];
            var w = new HubWear { tint = Vector3.one, page = new Vector4(0f, 0f, 1f, 1f) };
            string said;
            if (part.Length > 0 && part[0] == '@')
            {
                string slot = part.Substring(1);
                if (!q.slots.TryGetValue(slot, out said) || said.StartsWith("#")) paper.wear.TryGetValue("@" + slot, out said);
                HubTile t;
                if (said == null || !paper.tiles.TryGetValue(said, out t))
                {
                    if (_modelsMissing.Add(paper.name + q.model + part)) Debug.LogError("[WizardsVRC] " + paper.name + ": " + q.model + " has nothing to wear for its " + slot + ".");
                    return w;
                }
                float gain = TexGain(t.picture.Substring(t.picture.LastIndexOf('/') + 1));
                w.tint = Linear(new Color(Mathf.Clamp01(t.colour.r * gain), Mathf.Clamp01(t.colour.g * gain), Mathf.Clamp01(t.colour.b * gain)));
                if (t.glow > 0f) w.glow = Linear(t.colour * t.glow);
                Vector4 page;
                if (paper.pages.TryGetValue(t.picture, out page)) { w.skin = t.cut ? HubSkin.Cut : HubSkin.Paint; w.page = page; return w; }
                w.skin = said == "Water" ? HubSkin.Water : HubSkin.Tile;
                layers.TryGetValue(t.picture, out w.layer);
                w.metres = t.metres;
                w.grain = t.metres > 0f && t.picture.EndsWith("Timber");
                w.flow = said == "Lava" ? 0.03f : 0f;
                return w;
            }
            int cut = part.IndexOf("__");
            string name = cut > 0 ? part.Substring(0, cut) : part;
            if (!paper.pages.TryGetValue(name, out w.page) && _modelsMissing.Add(paper.name + "/" + name))
                Debug.LogError("[WizardsVRC] " + paper.name + "'s picture has no page '" + name + "' (" + q.model + "). Lay the hub out again: Tools/blender/build.py hubs " + paper.name + ".");
            if (cut > 0)
            {
                string slot = part.Substring(cut + 2);
                if (!q.slots.TryGetValue(slot, out said) || !said.StartsWith("#")) paper.wear.TryGetValue(slot, out said);
                if (said != null)
                {
                    float g;
                    Color c = HubHue(said, out g);
                    w.tint = Linear(c);
                    if (g > 0f) w.glow = Linear(c * g);
                    w.shines = Shines(paper, q.form, index, w.page);
                }
            }
            return w;
        }

        // ------------------------------------------------------------------ the pictures

        /// <summary>A picture file's pixels (whatever its import settings), from the bottom row up.</summary>
        private static Color32[] PicturePixels(string path, out int wide, out int high)
        {
            wide = high = 0;
            if (!File.Exists(path))
            {
                if (_modelsMissing.Add(path)) Debug.LogError("[WizardsVRC] No picture at " + path + ".");
                return null;
            }
            var t = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            t.LoadImage(File.ReadAllBytes(path));
            wide = t.width;
            high = t.height;
            Color32[] px = t.GetPixels32();
            Object.DestroyImmediate(t);
            return px;
        }

        /// <summary>How many frames a moving picture has (PSX_FRAMES in Shaders/PSXCommon.cginc).</summary>
        private const int TileFrames = 8;

        /// <summary>
        /// The hub's repeating pictures as one stack (a texture array, 64 pixels a side, with mipmaps so far walls don't
        /// sparkle), and which number each has in it. extra: pictures wanted besides the ones on the paper (a dorm's wallpapers).
        /// Each is there in its three versions (Cobble, Cobble_B, Cobble_C), one sheet after the other, and the shader picks one
        /// for every repeat. The ones that move (Lode_Anim: Tools/make_tile_variants.py) come last, eight frames to a version;
        /// paper.stills says how many come before them.
        /// </summary>
        private static Texture2DArray HubTiles(HubPaper paper, IEnumerable<string> extra, Dictionary<string, int> layers)
        {
            int side = 64;                                          // (128 where a place has pictures that fine: Tools/make_rooms.py)
            var names = new List<string>();
            foreach (var t in paper.tiles.Values) if (!paper.pages.ContainsKey(t.picture) && !names.Contains(t.picture)) names.Add(t.picture);
            foreach (string e in extra) if (!names.Contains(e)) names.Add(e);
            var moving = names.FindAll(n => File.Exists(TexturesDir + "/" + n + "_Anim.png"));
            names.RemoveAll(n => moving.Contains(n));
            paper.stills = names.Count;
            foreach (string n in names) if (PicturePixels(TexturesDir + "/" + n + ".png", out int across, out int _) != null && across > side) side = 128;
            names.AddRange(moving);
            if (names.Count > 255) Debug.LogError("[WizardsVRC] " + paper.name + " wears " + names.Count + " repeating pictures; its corners can only tell 255 apart.");
            var stack = new Texture2DArray(side, side, Mathf.Max(1, (paper.stills + moving.Count * TileFrames) * 3), TextureFormat.RGBA32, true, false)
            {
                name = "Hub_" + paper.name + "_Tiles", filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Repeat,
            };
            for (int i = 0; i < names.Count; i++)
            {
                layers[names[i]] = i;
                bool moves = i >= paper.stills;
                int frames = moves ? TileFrames : 1, first = (moves ? paper.stills + (i - paper.stills) * TileFrames : i) * 3, w = 0, h = 0;
                Color32[] px = null;
                for (int v = 0; v < 3; v++)
                {
                    // (a moving one's versions stand side by side on one sheet, their frames from the bottom up)
                    if (v == 0 || !moves) px = PicturePixels(TexturesDir + "/" + names[i] + (moves ? "_Anim" : v == 0 ? "" : v == 1 ? "_B" : "_C") + ".png", out w, out h);
                    int wide = moves ? w / 3 : w, high = h / frames;
                    for (int f = 0; f < frames; f++)
                    {
                        var full = new Color32[side * side];
                        for (int y = 0; y < side; y++)
                            for (int x = 0; x < side; x++)
                            {
                                Color32 c = px == null ? new Color32(200, 180, 160, 255) : px[(f * high + y * high / side) * w + (moves ? v * wide : 0) + x * wide / side];
                                c.a = 255;
                                full[y * side + x] = c;
                            }
                        stack.SetPixels32(full, first + v * frames + f, 0);
                    }
                }
            }
            stack.Apply(true);
            Directory.CreateDirectory(HubMeshDir);
            string path = HubMeshDir + "/" + paper.name + "_Tiles.asset";
            AssetDatabase.DeleteAsset(path);
            AssetDatabase.CreateAsset(stack, path);
            return stack;
        }

        /// <summary>A material of the hub's own shader (Shaders/PSXHub.shader), kept from build to build.</summary>
        private static Material HubMat(string name, string keyword)
        {
            Directory.CreateDirectory(MaterialsDir);
            string path = MaterialsDir + "/PSX_Hub_" + name + ".mat";
            var shader = Shader.Find("WizardsVRC/PSX Hub");
            if (shader == null) Debug.LogError("[WizardsVRC] The hub's shader (Shaders/PSXHub.shader) is missing.");
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null)
            {
                m = new Material(shader ?? Shader.Find("Standard"));
                AssetDatabase.CreateAsset(m, path);
            }
            else if (shader != null) m.shader = shader;
            foreach (string k in new[] { "HUB_TILES", "HUB_CHARM", "HUB_ROOM", "HUB_RIG" })
            {
                bool on = keyword.Contains(k);
                if (on) m.EnableKeyword(k); else m.DisableKeyword(k);
            }
            m.SetFloat("_Tiled", keyword.Contains("HUB_TILES") ? 1f : 0f);
            m.SetFloat("_Charm", keyword.Contains("HUB_CHARM") ? 1f : 0f);
            m.SetFloat("_Room", keyword.Contains("HUB_ROOM") ? 1f : 0f);
            m.SetFloat("_Rigged", keyword.Contains("HUB_RIG") ? 1f : 0f);
            m.SetFloat("_SnapRes", PsxShake);
            m.SetFloat("_Affine", PsxAffine);
            m.SetFloat("_Bright", 1f);
            m.SetFloat("_Cutoff", 0f);
            m.SetFloat("_GlowAlpha", 0f);
            m.enableInstancing = keyword.Contains("HUB_ROOM");
            EditorUtility.SetDirty(m);
            return m;
        }

        /// <summary>A hub's materials: its painted things, its loose things, its tiled surfaces, its cut-out banners, its water, its private rooms, and its rigged props with what comes off them and the shade they stand in.</summary>
        private struct HubMats
        {
            public Material paint, charm, tiles, cut, water, room, roomTiles, roomFx, rig, fx, shade;
        }

        /// <summary>The picture every painted thing on a paper wears: kept at its full size, texels hard, and smaller copies for far off.</summary>
        private static Texture2D HubPicture(HubPaper paper)
        {
            string atlasPath = ModelsDir + "/Hubs/" + paper.atlas + ".png";
            var importer = AssetImporter.GetAtPath(atlasPath) as TextureImporter;
            if (importer != null && (importer.maxTextureSize != 4096 || importer.filterMode != FilterMode.Point || !importer.mipmapEnabled || importer.textureCompression != TextureImporterCompression.Uncompressed ||
                                     importer.alphaIsTransparency || importer.wrapMode != TextureWrapMode.Clamp || importer.npotScale != TextureImporterNPOTScale.None))
            {
                importer.maxTextureSize = 4096;
                importer.filterMode = FilterMode.Point;
                importer.wrapMode = TextureWrapMode.Clamp;
                importer.mipmapEnabled = true;
                importer.mipmapFilter = TextureImporterMipFilter.BoxFilter;
                importer.textureCompression = TextureImporterCompression.Uncompressed;
                importer.npotScale = TextureImporterNPOTScale.None;
                importer.alphaIsTransparency = false;       // (alpha is glow: the colour under it matters)
                importer.sRGBTexture = true;
                importer.SaveAndReimport();
            }
            var atlas = AssetDatabase.LoadAssetAtPath<Texture2D>(atlasPath);
            if (atlas == null) Debug.LogError("[WizardsVRC] No picture at " + atlasPath + " (every painted thing in the hub wears it).");
            else if (atlas.width != paper.atlasWide || atlas.height != paper.atlasHigh)
                Debug.LogError("[WizardsVRC] " + atlasPath + " came in at " + atlas.width + " x " + atlas.height + " instead of " + paper.atlasWide + " x " + paper.atlasHigh +
                               ": set its Max Size to 4096 (select it, in the Inspector) and rebuild, or everything painted will be a smear.");
            return atlas;
        }

        private static HubPaper _dormPaper;

        /// <summary>Where the private rooms' painted pages are on their own picture (WorldData/Hubs/Dorm.txt, written by Tools/blender/build.py props Dorm).</summary>
        private static HubPaper DormPaper()
        {
            string text = File.Exists(HubPaperDir + "/Dorm.txt") ? File.ReadAllText(HubPaperDir + "/Dorm.txt") : "";
            if (_dormPaper == null || _dormPaper.text != text) _dormPaper = ReadHubPaper("Dorm");
            return _dormPaper;
        }

        private static HubMats HubMaterials(HubPaper paper, Texture2DArray stack)
        {
            var m = new HubMats();
            Texture2D atlas = HubPicture(paper);
            m.paint = HubMat(paper.name + "_Paint", "");
            m.charm = HubMat(paper.name + "_Charm", "HUB_CHARM");
            m.cut = HubMat(paper.name + "_Cut", "");
            m.room = HubMat(paper.name + "_Room", "HUB_ROOM HUB_RIG");
            foreach (var p in new[] { m.paint, m.charm, m.cut, m.room }) p.mainTexture = atlas;
            // (What's in the private rooms is the same in every hub, and has a picture to itself.)
            if (paper.Marks("dorm").Count > 0) m.room.mainTexture = HubPicture(DormPaper());
            foreach (var p in new[] { m.paint, m.charm, m.room }) p.SetFloat("_GlowAlpha", 1f);
            m.cut.SetFloat("_Cutoff", 0.5f);
            m.cut.renderQueue = 2450;
            m.tiles = HubMat(paper.name + "_TiledParts", "HUB_TILES");
            m.roomTiles = HubMat(paper.name + "_RoomTiles", "HUB_TILES HUB_ROOM");
            foreach (var p in new[] { m.tiles, m.roomTiles })
            {
                p.SetTexture("_Tiles", stack);
                p.SetFloat("_Stills", paper.stills);
            }
            m.water = WaterAsset("PSX_Hub_" + paper.name + "_Water", false, w =>
            {
                w.SetColor("_DeepColor", new Color(0.08f, 0.36f, 0.66f));
                w.SetColor("_ShallowColor", new Color(0.32f, 0.78f, 0.92f));
                w.SetFloat("_TileSize", 4.2f);
                w.SetFloat("_WaveHeight", 0.035f);
                w.SetFloat("_WaveLength", 5f);
                w.SetFloat("_WaveSpeed", 1f);
                w.SetFloat("_Alpha", 0.8f);
            });
            // (A hub's paper can say what its water's like: Archrock's is only the ghost of a river.)
            foreach (var kv in paper.said)
            {
                float g;
                if (kv.Key == "waterdeep") m.water.SetColor("_DeepColor", HubHue(kv.Value, out g));
                else if (kv.Key == "watershallow") m.water.SetColor("_ShallowColor", HubHue(kv.Value, out g));
                else if (kv.Key == "waterline") m.water.SetColor("_LineColor", HubHue(kv.Value, out g));
                else if (kv.Key == "wateralpha") { var q = kv.Value.Split(','); m.water.SetFloat("_Alpha", HubNum(q[0])); if (q.Length > 1) m.water.SetFloat("_LineAlpha", HubNum(q[1])); }
                else if (kv.Key == "waterwave") { var q = kv.Value.Split(','); m.water.SetFloat("_WaveHeight", HubNum(q[0])); if (q.Length > 1) m.water.SetFloat("_WaveLength", HubNum(q[1])); }
            }
            return m;
        }
    }
}
