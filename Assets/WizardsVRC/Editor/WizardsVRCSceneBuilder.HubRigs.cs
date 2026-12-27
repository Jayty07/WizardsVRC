using System.Collections.Generic;
using System.IO;
using UdonSharp;
using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Props with rigs of their own. A model's joints and weights are in its FBX, like a character's; what the joints do,
    /// what comes off it (steam, sparks, snoring...) and the shade it stands in are in its family's Rigs.txt, both made by
    /// Tools/blender (psxkit/rig.py). When a hub is merged, every corner that moves remembers its joint, and all the
    /// joints of all the props go on one sheet of numbers that Shaders/HubRig.cginc plays: no script, no animator, no
    /// particle system, and no draw call of their own, however many there are. Scripts/HubFolk.cs tells the shader where
    /// people stand, for the ones that look up, lean over or wake when somebody comes near.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const int RigKeys = 24, RigSheetWide = 1024, ShadeSide = 24;

        /// <summary>One joint of a prop: where it is on the model, what it hangs on (-1 = nothing), how it lies, what it does by itself and what it does for company.</summary>
        private struct RigJoint
        {
            public string name;
            public int parent;
            public Vector3 at;
            public Quaternion lies;
            public Vector4 idle, near;          // (clip, every, lasts, shift), (clip or what to do about somebody, two numbers, how near)
        }

        /// <summary>One thing that comes off a prop.</summary>
        private struct RigEffect
        {
            public int kind, joint, cards;
            public Vector3 at;
            public Quaternion lies;
            public Vector4 sprite;              // its first cell on the sheet (x, y, side), frames
            public float speed;                 // frames a second
            public bool mixed;                  // every card a frame of its own
            public Vector4 how;                 // seconds, size, spread, rise
            public float a, b, solid, near, strength;
            public string colour;               // "#rrggbb", or the name of a slot the prop is coloured by
        }

        private sealed class PropRig
        {
            public readonly List<RigJoint> joints = new List<RigJoint>();
            public readonly List<RigEffect> effects = new List<RigEffect>();
            public bool shaded;
            public Vector4 shadeOn;             // the floor its shade falls on: x0, z0, x1, z1 (the model's own metres)
            public byte[] shade;
        }

        private sealed class RigFamily
        {
            public readonly Dictionary<string, PropRig> props = new Dictionary<string, PropRig>();
            public readonly List<ushort[]> clips = new List<ushort[]>();
        }

        private static readonly Dictionary<string, RigFamily> _rigFamilies = new Dictionary<string, RigFamily>();

        private static string RigPath(string family) { return ModelsDir + "/" + family + "/Rigs.txt"; }

        private static Vector4 HubFour(string s)
        {
            var q = s.Split(',');
            return new Vector4(q.Length > 0 ? HubNum(q[0]) : 0f, q.Length > 1 ? HubNum(q[1]) : 0f, q.Length > 2 ? HubNum(q[2]) : 0f, q.Length > 3 ? HubNum(q[3]) : 0f);
        }

        private static Quaternion HubTurn(string s) { Vector4 v = HubFour(s); return new Quaternion(v.x, v.y, v.z, v.w); }

        /// <summary>What a family's props do, read once a rebuild (null: none of them do anything).</summary>
        private static RigFamily RigsOf(string family)
        {
            RigFamily f;
            if (_rigFamilies.TryGetValue(family, out f)) return f;
            string path = RigPath(family);
            if (File.Exists(path))
            {
                f = new RigFamily();
                PropRig p = null;
                foreach (string raw in File.ReadAllLines(path))
                {
                    if (raw.Length < 2 || raw[1] != '|') continue;
                    string[] q = raw.TrimEnd('\r').Split('|');
                    if (raw[0] == 'c')
                    {
                        byte[] b = System.Convert.FromBase64String(q[1]);
                        var keys = new ushort[b.Length / 2];
                        for (int i = 0; i < keys.Length; i++) keys[i] = (ushort)(b[i * 2] | b[i * 2 + 1] << 8);
                        f.clips.Add(keys);
                    }
                    else if (raw[0] == 'm') f.props[q[1]] = p = new PropRig();
                    else if (raw[0] == 'b' && p != null)
                    {
                        int parent = p.joints.FindIndex(j => j.name == q[2]);
                        p.joints.Add(new RigJoint { name = q[1], parent = parent, at = HubTrio(q[3]), lies = HubTurn(q[4]), idle = HubFour(q[5]), near = HubFour(q[6]) });
                    }
                    else if (raw[0] == 'e' && p != null)
                    {
                        string[] s = q[5].Split(','), h = q[6].Split(','), c = q[8].Split(',');
                        Vector4 more = HubFour(q[7]);
                        p.effects.Add(new RigEffect
                        {
                            kind = (int)HubNum(q[1]), joint = p.joints.FindIndex(j => j.name == q[2]), at = HubTrio(q[3]), lies = HubTurn(q[4]), cards = (int)HubNum(s[0]),
                            sprite = new Vector4(HubNum(s[1]), HubNum(s[2]), HubNum(s[3]), HubNum(s[4])), speed = HubNum(s[5]), mixed = HubNum(s[6]) > 0f,
                            how = new Vector4(HubNum(h[0]), HubNum(h[1]), HubNum(h[2]), HubNum(h[3])), a = HubNum(h[4]), b = HubNum(h[5]), solid = more.x, near = more.y, colour = c[0], strength = HubNum(c[1]),
                        });
                    }
                    else if (raw[0] == 's' && p != null)
                    {
                        p.shaded = true;
                        p.shadeOn = HubFour(q[1]);
                        p.shade = System.Convert.FromBase64String(q[2]);
                    }
                }
            }
            _rigFamilies[family] = f;
            return f;
        }

        private static PropRig RigOf(string model)
        {
            int cut = model.IndexOf('/');
            var f = RigsOf(model.Substring(0, cut));
            PropRig p;
            return f != null && f.props.TryGetValue(model.Substring(cut + 1), out p) ? p : null;
        }

        /// <summary>
        /// Everything one hub's rigs come to: the joints, effects and clips of every prop in it, and the picture of their
        /// shades. Filled in one go before the meshes are made (which is done on many threads), then packed as two pictures.
        /// </summary>
        private sealed class RigSheet
        {
            public readonly List<Vector4> joints = new List<Vector4>(), effects = new List<Vector4>(), clips = new List<Vector4>();
            private readonly Dictionary<string, int> _clipsFrom = new Dictionary<string, int>();
            public readonly Dictionary<string, int> shades = new Dictionary<string, int>();
            private readonly List<byte[]> _shades = new List<byte[]>();
            public int Joints { get { return joints.Count / 4; } }
            public int Effects { get { return effects.Count / 4; } }

            private int ClipsOf(string family)
            {
                int at;
                if (_clipsFrom.TryGetValue(family, out at)) return at;
                _clipsFrom[family] = at = clips.Count / (RigKeys * 2);
                foreach (ushort[] c in RigsOf(family).clips)
                    for (int k = 0; k < RigKeys * 2; k++)
                        clips.Add(new Vector4(Mathf.HalfToFloat(c[k * 4]), Mathf.HalfToFloat(c[k * 4 + 1]), Mathf.HalfToFloat(c[k * 4 + 2]), Mathf.HalfToFloat(c[k * 4 + 3])));
                return at;
            }

            private static Vector4 Lying(Quaternion q, float size)
            {
                float k = Mathf.Sqrt(Mathf.Max(0.0001f, size));
                return new Vector4(q.x * k, q.y * k, q.z * k, q.w * k);
            }

            /// <summary>Puts one prop's joints and effects on the sheet: q.joint and q.effect are where they start (counting from 1 and 0). A loose one has one joint more, that all of it hangs on: q.flight.</summary>
            public void Add(HubPiece q)
            {
                PropRig r = q.rig;
                string family = q.model.Substring(0, q.model.IndexOf('/'));
                Quaternion turn = Quaternion.Euler(q.turn);
                float size = Mathf.Pow(Mathf.Abs(q.scale.x * q.scale.y * q.scale.z), 1f / 3f);
                // Two of a kind are never at the same point of what they do.
                float shift = Mathf.Repeat(Mathf.Sin(q.pos.x * 12.9898f + q.pos.y * 37.719f + q.pos.z * 78.233f) * 4375.85f, 1f) * 60f;
                if (q.Loose)
                {
                    q.flight = Joints + 1;
                    joints.Add(new Vector4(q.pos.x, q.pos.y, q.pos.z, 0f));
                    joints.Add(Lying(turn, size));
                    joints.Add(new Vector4(-10f - CharmOf(q), Mathf.Repeat(q.turn.y, 360f) * Mathf.Deg2Rad, Mathf.Repeat(q.pos.x * 0.713f + q.pos.y * 1.31f + q.pos.z * 0.377f, 1f), q.size));
                    joints.Add(Vector4.zero);
                }
                q.joint = Joints + 1;
                foreach (var j in r.joints)
                {
                    int clip = ClipsOf(family);
                    Vector3 at = q.pos + turn * Vector3.Scale(j.at, q.scale);
                    Vector4 idle = j.idle, near = j.near;
                    if (idle.x >= 0f) idle.x += clip;
                    if (near.x >= 0f) near.x += clip;
                    idle.w += shift;
                    near.w *= Mathf.Clamp(size, 0.8f, 1.6f);
                    joints.Add(new Vector4(at.x, at.y, at.z, j.parent < 0 ? q.flight : q.joint + j.parent));
                    joints.Add(Lying(turn * j.lies, size));
                    joints.Add(idle);
                    joints.Add(near);
                }
                q.effect = Effects;
                foreach (var e in r.effects)
                {
                    effects.Add(new Vector4(e.kind, e.how.x, e.how.y, e.joint < 0 ? q.flight : q.joint + e.joint));
                    effects.Add(new Vector4(e.how.z, e.how.w, e.a, e.b));
                    effects.Add(Lying(turn * e.lies, size));
                    effects.Add(new Vector4(e.mixed ? 1f : e.sprite.w, e.speed, e.solid, e.near));
                }
                if (r.shaded && !shades.ContainsKey(q.model)) { shades[q.model] = _shades.Count; _shades.Add(r.shade); }
            }

            private const int ShadeCell = ShadeSide + 2;
            private int ShadeWide { get { return Mathf.Max(1, Mathf.CeilToInt(Mathf.Sqrt(_shades.Count))); } }

            /// <summary>Where a model's shade is on the picture of them all (x, y, side: 0 to 1).</summary>
            public Vector3 ShadeAt(string model)
            {
                int i = shades[model], n = ShadeWide;
                float side = Mathf.NextPowerOfTwo(n * ShadeCell);
                return new Vector3((i % n * ShadeCell + 1) / side, (i / n * ShadeCell + 1) / side, ShadeSide / side);
            }

            /// <summary>The sheet of numbers (joints, then effects, then clips) and the picture of the shades, for a hub's materials.</summary>
            public Texture2D Numbers(string name, out Vector4 at)
            {
                // (Where a joint numbered 0 would be, the sheet says where its clips and its effects start.)
                int n = 4 + joints.Count + effects.Count + clips.Count, high = Mathf.Max(1, (n + RigSheetWide - 1) / RigSheetWide);
                at = new Vector4(4 + joints.Count + effects.Count, 4 + joints.Count, 0f, 0f);
                var px = new Color[RigSheetWide * high];
                px[0] = new Color(at.x, at.y, 0f, 0f);
                int k = 4;
                foreach (var l in new[] { joints, effects, clips }) foreach (Vector4 v in l) px[k++] = new Color(v.x, v.y, v.z, v.w);
                var t = new Texture2D(RigSheetWide, high, TextureFormat.RGBAFloat, false, true) { name = name, filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, anisoLevel = 0 };
                t.SetPixels(px);
                t.Apply(false, false);
                return t;
            }

            public Texture2D Shades(string name)
            {
                int n = ShadeWide, side = Mathf.NextPowerOfTwo(n * ShadeCell);
                var px = new Color32[side * side];
                for (int i = 0; i < px.Length; i++) px[i] = new Color32(0, 0, 0, 255);
                for (int i = 0; i < _shades.Count; i++)
                    for (int y = 0; y < ShadeSide; y++)
                        for (int x = 0; x < ShadeSide; x++)
                        {
                            byte b = _shades[i][y * ShadeSide + x];
                            px[(i / n * ShadeCell + 1 + y) * side + i % n * ShadeCell + 1 + x] = new Color32(b, b, b, 255);
                        }
                var t = new Texture2D(side, side, TextureFormat.RGBA32, false, true) { name = name, filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp };
                t.SetPixels32(px);
                t.Apply(false, false);
                return t;
            }
        }

        private static string RigSheetPath(string hub) { return HubMeshDir + "/" + hub + "_Rigs.asset"; }
        private static string DormRigsPath(string hub) { return HubMeshDir + "/" + hub + "_DormRigs.asset"; }
        private static string ShadeSheetPath(string hub) { return HubMeshDir + "/" + hub + "_Shades.asset"; }

        /// <summary>Keeps a hub's sheets beside its meshes, to be used again as long as they are.</summary>
        private static void KeepRigSheets(HubPaper paper, RigSheet sheet)
        {
            AssetDatabase.DeleteAsset(RigSheetPath(paper.name));
            AssetDatabase.DeleteAsset(ShadeSheetPath(paper.name));
            if (sheet.Joints + sheet.Effects == 0 && sheet.shades.Count == 0) return;
            Vector4 at;
            AssetDatabase.CreateAsset(sheet.Numbers(paper.name + "_Rigs", out at), RigSheetPath(paper.name));
            AssetDatabase.CreateAsset(sheet.Shades(paper.name + "_Shades"), ShadeSheetPath(paper.name));
            Debug.Log("[WizardsVRC] " + paper.name + ": " + sheet.Joints + " joints move its props, " + sheet.Effects + " effects come off them (" + sheet.clips.Count / (RigKeys * 2) + " clips), and " + sheet.shades.Count + " kinds stand in a shade of their own.");
        }

        /// <summary>The materials that play a hub's rigs, its effects and its shades (left alone if it has none).</summary>
        private static void RigMaterials(HubPaper paper, ref HubMats mats)
        {
            if (paper.Marks("dorm").Count > 0)
            {
                // (Its private rooms' things have a sheet to themselves: HubDorms.cs.)
                var own = AssetDatabase.LoadAssetAtPath<Texture2D>(DormRigsPath(paper.name));
                mats.roomFx = RigMat("PSX_Hub_" + paper.name + "_RoomFx", "WizardsVRC/PSX Hub Fx");
                mats.roomFx.mainTexture = Sprites();
                mats.roomFx.SetFloat("_SnapRes", PsxShake);
                if (own == null) Debug.LogError("[WizardsVRC] " + paper.name + "'s private rooms have no sheet of what their things do (" + DormRigsPath(paper.name) + ").");
                else
                {
                    Color start = own.GetPixel(0, 0);
                    foreach (var m in new[] { mats.room, mats.roomFx })
                    {
                        m.SetTexture("_Rigs", own);
                        m.SetVector("_RigsAt", new Vector4(start.r, start.g, 0f, 0f));
                    }
                }
            }
            var numbers = AssetDatabase.LoadAssetAtPath<Texture2D>(RigSheetPath(paper.name));
            var shades = AssetDatabase.LoadAssetAtPath<Texture2D>(ShadeSheetPath(paper.name));
            if (numbers == null) return;
            Color first = numbers.GetPixel(0, 0);
            var at = new Vector4(first.r, first.g, 0f, 0f);
            mats.rig = HubMat(paper.name + "_Rig", "HUB_RIG");
            mats.rig.mainTexture = mats.paint.mainTexture;
            mats.rig.SetFloat("_GlowAlpha", 1f);
            mats.rig.SetTexture("_Rigs", numbers);
            mats.rig.SetVector("_RigsAt", at);
            mats.fx = RigMat("PSX_Hub_" + paper.name + "_Fx", "WizardsVRC/PSX Hub Fx");
            mats.fx.mainTexture = Sprites();
            mats.fx.SetTexture("_Rigs", numbers);
            mats.fx.SetVector("_RigsAt", at);
            mats.fx.SetFloat("_SnapRes", PsxShake);
            mats.shade = RigMat("PSX_Hub_" + paper.name + "_Shade", "WizardsVRC/PSX Hub Shade");
            mats.shade.mainTexture = shades;
        }

        private static Material RigMat(string name, string shader)
        {
            Directory.CreateDirectory(MaterialsDir);
            string path = MaterialsDir + "/" + name + ".mat";
            var s = Shader.Find(shader);
            if (s == null) Debug.LogError("[WizardsVRC] Shader " + shader + " is missing.");
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null) { m = new Material(s ?? Shader.Find("Standard")); AssetDatabase.CreateAsset(m, path); }
            else if (s != null) m.shader = s;
            EditorUtility.SetDirty(m);
            return m;
        }

        /// <summary>The sheet of little pictures effects are made of: numbers, not colours, so nothing may touch its texels.</summary>
        private static Texture2D Sprites()
        {
            const string path = "Assets/WizardsVRC/Textures/Hub/Sprites.png";
            var im = AssetImporter.GetAtPath(path) as TextureImporter;
            if (im != null && (im.filterMode != FilterMode.Point || im.mipmapEnabled || im.sRGBTexture || im.textureCompression != TextureImporterCompression.Uncompressed || im.alphaIsTransparency || im.wrapMode != TextureWrapMode.Clamp))
            {
                im.filterMode = FilterMode.Point;
                im.mipmapEnabled = false;
                im.sRGBTexture = false;
                im.textureCompression = TextureImporterCompression.Uncompressed;
                im.alphaIsTransparency = false;
                im.wrapMode = TextureWrapMode.Clamp;
                im.SaveAndReimport();
            }
            var t = AssetDatabase.LoadAssetAtPath<Texture2D>(path);
            if (t == null) Debug.LogError("[WizardsVRC] No picture at " + path + " (every effect is drawn with it).");
            return t;
        }

        // ------------------------------------------------------------------ into the meshes

        /// <summary>
        /// Takes a model apart into what keeps still and what moves (the merger treats them as two pieces standing in the same place).
        /// </summary>
        private static void PartForm(HubForm f, string[] bones, PropRig rig)
        {
            if (f.weights == null || rig == null || rig.joints.Count == 0) return;
            var number = new int[bones.Length];
            for (int i = 0; i < bones.Length; i++) number[i] = rig.joints.FindIndex(j => j.name == bones[i]) + 1;
            int n = f.corners.Length;
            var a = new int[n];
            var b = new int[n];
            var pull = new float[n];
            for (int i = 0; i < n; i++)
            {
                BoneWeight w = f.weights[i];
                a[i] = number[w.boneIndex0];
                float all = w.weight0 + w.weight1;
                if (w.weight1 > 0.004f && all > 0f) { b[i] = number[w.boneIndex1]; pull[i] = w.weight1 / all; }
            }
            f.jointA = a;           // (all of it in one, for a private room's things: HubDorms.cs)
            f.jointB = b;
            f.pull = pull;
            f.still = Taken(f, a, b, pull, false);
            f.moving = Taken(f, a, b, pull, true);
        }

        private static HubForm Taken(HubForm f, int[] a, int[] b, float[] pull, bool moving)
        {
            var to = new int[f.corners.Length];
            for (int i = 0; i < to.Length; i++) to[i] = -1;
            var from = new List<int>();
            var parts = new List<int[]>();
            foreach (int[] t in f.triangles)
            {
                var keep = new List<int>();
                for (int i = 0; i + 2 < t.Length; i += 3)
                {
                    bool goes = false;
                    for (int k = 0; k < 3; k++) goes |= a[t[i + k]] > 0 || pull[t[i + k]] > 0f && b[t[i + k]] > 0;
                    if (goes != moving) continue;
                    for (int k = 0; k < 3; k++)
                    {
                        int v = t[i + k];
                        if (to[v] < 0) { to[v] = from.Count; from.Add(v); }
                        keep.Add(to[v]);
                    }
                }
                parts.Add(keep.ToArray());
            }
            var g = new HubForm { corners = new Vector3[from.Count], normals = new Vector3[from.Count], uvs = new Vector2[from.Count], shade = f.shade != null ? new Color[from.Count] : null, triangles = parts.ToArray(), wears = f.wears, bounds = f.bounds };
            g.jointA = new int[from.Count];
            g.jointB = new int[from.Count];
            g.pull = new float[from.Count];
            for (int i = 0; i < from.Count; i++)
            {
                int v = from[i];
                g.corners[i] = f.corners[v];
                g.normals[i] = f.normals[v];
                g.uvs[i] = f.uvs[v];
                if (g.shade != null) g.shade[i] = f.shade[v];
                if (moving) { g.jointA[i] = a[v]; g.jointB[i] = b[v]; g.pull[i] = pull[v]; }
            }
            return g;
        }

        /// <summary>
        /// Before a hub is merged: every rigged prop's joints and effects go on the sheet, and the prop becomes two pieces, what
        /// keeps still and what moves. (Both of them move, if it's something that flies.)
        /// </summary>
        private static List<HubPiece> PartPieces(List<HubPiece> pieces, RigSheet sheet)
        {
            var all = new List<HubPiece>(pieces.Count + pieces.Count / 2);
            foreach (var q in pieces)
            {
                all.Add(q);
                if (q.form == null || q.Unseen) continue;
                q.rig = RigOf(q.model);
                if (q.rig != null && q.Loose && q.form.moving == null) q.rig = null;           // (nothing of it has a joint: it's bent as it goes, like the plain ones)
                if (q.rig == null) continue;
                sheet.Add(q);
                if (q.form.moving == null) continue;
                if (q.form.moving.corners.Length > 0)
                    all.Add(new HubPiece { model = q.model, name = q.name, flags = q.Loose ? "l" : "", group = q.group, pos = q.pos, turn = q.turn, scale = q.scale, slots = q.slots, form = q.form.moving, centre = q.centre, size = q.size, joint = q.joint, flight = q.flight, moves = true });
                q.moves = q.Loose;
                q.whole = q.form;
                q.form = q.form.still;
            }
            return all;
        }

        /// <summary>A rigged prop's effects, as cards: four corners each, all at the place it comes from; the shader spreads them out and sends them off.</summary>
        private static void AddEffects(HubPiece q, HubPart to, HubPaper paper)
        {
            Quaternion turn = Quaternion.Euler(q.turn);
            for (int i = 0; i < q.rig.effects.Count; i++)
            {
                RigEffect e = q.rig.effects[i];
                string said = e.colour;
                float g;
                if (said[0] != '#') { string v; said = q.slots.TryGetValue(e.colour, out v) && v.StartsWith("#") || paper.wear.TryGetValue(e.colour, out v) && v.StartsWith("#") ? v : "#ffffff"; }
                Color c = HubHue(said, out g).linear;
                Vector3 at = q.pos + turn * Vector3.Scale(e.at, q.scale);
                var tint = new Color32(Byte(Mathf.Sqrt(c.r)), Byte(Mathf.Sqrt(c.g)), Byte(Mathf.Sqrt(c.b)), Byte(e.strength));
                ushort which = (ushort)(q.effect + i);
                for (int k = 0; k < e.cards; k++)
                {
                    float seed = Mathf.Repeat((k + 0.5f) / e.cards + Mathf.Repeat(at.x * 0.713f + at.y * 1.31f + at.z * 0.377f, 1f), 1f);
                    int frame = e.mixed ? k % Mathf.Max(1, (int)e.sprite.w) : 0, first = to.fx.Count;
                    for (int v = 0; v < 4; v++)
                    {
                        float x = e.sprite.x + frame / 16f + (v == 1 || v == 2 ? e.sprite.z : 0f), y = e.sprite.y + (v >= 2 ? e.sprite.z : 0f);
                        to.fx.Add(new RigCorner { at = at, light = tint, u = Sixteen(x), v = Sixteen(y), a = which, b = Sixteen(seed), c = (ushort)(v * 21845), d = 0 });
                    }
                    to.triangles.AddRange(new[] { first, first + 1, first + 2, first, first + 2, first + 3 });
                }
            }
        }

        private static ushort Sixteen(float x) { return (ushort)(Mathf.Clamp01(x) * 65535f + 0.5f); }

        /// <summary>
        /// The shade a prop stands in, laid over the floor under it: a little grid, each corner let down to whatever's below,
        /// and faded out where the floor ends. ground: everything that can be stood on.
        /// </summary>
        private static void AddShade(HubPiece q, HubPart to, RigSheet sheet, LightTree ground, int[] stack)
        {
            const int n = 5;
            Vector4 r = q.rig.shadeOn;
            Vector3 on = sheet.ShadeAt(q.model);
            Quaternion turn = Quaternion.Euler(q.turn);
            if ((turn * Vector3.up).y < 0.985f) return;             // (it's lying on its side, or hanging)
            var at = new Vector3[n * n];
            var dark = new float[n * n];
            float most = 0f;
            for (int i = 0; i < n * n; i++)
            {
                float u = i % n / (n - 1f), v = i / n / (n - 1f);
                Vector3 p = q.pos + turn * Vector3.Scale(new Vector3(Mathf.Lerp(r.x, r.z, u), 0f, Mathf.Lerp(r.y, r.w, v)), q.scale);
                float down = ground.Below(p.x, p.y + 0.07f, p.z, 0.17f, stack);
                at[i] = new Vector3(p.x, down < 0f ? p.y : p.y + 0.07f - down + 0.006f, p.z);
                dark[i] = down < 0f ? 0f : 1f;
                most = Mathf.Max(most, dark[i]);
            }
            if (most <= 0f || dark[n * n / 2] <= 0f) return;        // (nothing under it: it's standing on something small, or not standing)
            int first = to.paint.Count;
            for (int i = 0; i < n * n; i++)
                to.paint.Add(new PaintCorner { at = at[i], light = new Color32(255, 255, 255, Byte(dark[i])), u = Sixteen(on.x + on.z * (i % n) / (n - 1f)), v = Sixteen(on.y + on.z * (i / n) / (n - 1f)) });
            for (int y = 0; y < n - 1; y++)
                for (int x = 0; x < n - 1; x++)
                {
                    int a = first + y * n + x;
                    if (dark[y * n + x] + dark[y * n + x + 1] + dark[(y + 1) * n + x] + dark[(y + 1) * n + x + 1] <= 0f) continue;
                    to.triangles.AddRange(new[] { a, a + n, a + 1, a + 1, a + n, a + n + 1 });
                }
        }

        /// <summary>What things can stand on, for their shades: every face that looks up of the big solid pieces, and of the rugs.</summary>
        private static LightTree GroundTree(HubPaper paper)
        {
            var o = new List<float>();
            foreach (var q in paper.pieces)
            {
                if (q.form == null || q.Unseen || q.Loose || !(q.Solid && q.size > 2.4f) && q.model.IndexOf("Rug") < 0 && q.model.IndexOf("Floor") < 0) continue;
                var f = q.whole ?? q.form;
                Quaternion r = Quaternion.Euler(q.turn);
                var at = new Vector3[f.corners.Length];
                for (int i = 0; i < at.Length; i++) at[i] = q.pos + r * Vector3.Scale(f.corners[i], q.scale);
                bool flip = q.scale.x * q.scale.y * q.scale.z < 0f;
                foreach (int[] t in f.triangles)
                    for (int i = 0; i + 2 < t.Length; i += 3)
                    {
                        Vector3 a = at[t[i]], b = at[t[i + (flip ? 2 : 1)]], c = at[t[i + (flip ? 1 : 2)]], up = Vector3.Cross(b - a, c - a);
                        if (up.y <= 0.8f * up.magnitude) continue;
                        o.Add(a.x); o.Add(a.y); o.Add(a.z); o.Add(b.x); o.Add(b.y); o.Add(b.z); o.Add(c.x); o.Add(c.y); o.Add(c.z);
                    }
            }
            return new LightTree(o.ToArray(), o.Count / 9);
        }

        /// <summary>The script that tells the shader where people stand (one for the whole world).</summary>
        private static void PlaceHubFolk(Transform root, List<UdonSharpBehaviour> behaviours)
        {
            var go = Child(root, "HubFolk", Vector3.zero).gameObject;
            HubScript<HubFolk>(go, behaviours);
        }
    }
}
