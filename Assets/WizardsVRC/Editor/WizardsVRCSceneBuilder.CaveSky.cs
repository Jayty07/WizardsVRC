using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Bigdig's skies (every World 3 place): no sky at all, only the cavern. Two layers, both PS1 pixel art:
    ///   - the cavern itself, chasm to crown, all the way round (Textures/Sky/CavernDome.png): rock held up by great
    ///     riveted iron ribs, rings of lattice and patched plate, crowded with goblin machines (furnaces with grinning
    ///     grates, drills chewing into the roof, stamping hammers, cranes, goo pumps, lifts, miles of pipe), and the city
    ///     itself, shack on shack from the goo at the bottom up the walls. Modelled and drawn by
    ///     Tools/blender/make_cavern_sky.py; the shader (PSXSkyline, PSX_DOME) turns its gears and flickers its lamps.
    ///     The same cavern for every borough, since they all stand in it;
    ///   - in front of that, a strip painted here for each place: the Golden Seam Casino on its hill in the direction it
    ///     really stands, searchlights raking the iron, and the other boroughs' landmarks (CavernMarks.png) where they
    ///     really lie, smaller the further off they are.
    /// The casino roof (where World 3's finale is fought) gets the view from the top: the whole city spread out below.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const int CaveW = 2048, CaveH = 320;
        /// <summary>Each cavern sky's strip range (degrees), for its material.</summary>
        private static readonly Dictionary<string, Vector2> _caveRange = new Dictionary<string, Vector2>();

        private class CaveStrip
        {
            public readonly Color[] px = new Color[CaveW * CaveH];
            public float low, high;

            /// <summary>Starts as the cavern behind it, clear: only what's painted covers it (so its gears turn behind the city).</summary>
            public void Behind(Color32[] dome, int w, int h)
            {
                for (int y = 0; y < CaveH; y++)
                {
                    int dy = Mathf.Clamp(Mathf.FloorToInt((Elev(y) / 180f + 0.5f) * h), 0, h - 1);
                    for (int x = 0; x < CaveW; x++)
                    {
                        Color c = dome[dy * w + x * w / CaveW];
                        px[y * CaveW + x] = new Color(c.r, c.g, c.b, 0f);
                    }
                }
            }

            public int X(float bearing) { return Strip.Mod(Mathf.RoundToInt(bearing / 360f * CaveW), CaveW); }
            public int Y(float elev) { return Mathf.RoundToInt((elev - low) / (high - low) * CaveH); }
            public float Elev(int y) { return low + (y + 0.5f) / CaveH * (high - low); }
            public float DegPerPx { get { return 360f / CaveW; } }
            public float DegPerRow { get { return (high - low) / CaveH; } }

            public void Set(int x, int y, Color c, float a = 1f)
            {
                if (y < 0 || y >= CaveH || a <= 0f) return;
                int i = y * CaveW + Strip.Mod(x, CaveW);
                Color o = px[i];
                a = Mathf.Min(1f, a);
                px[i] = new Color(Mathf.Lerp(o.r, c.r, a), Mathf.Lerp(o.g, c.g, a), Mathf.Lerp(o.b, c.b, a), Mathf.Max(o.a, a));
            }

            public Color Get(int x, int y) { return y < 0 || y >= CaveH ? Color.black : px[y * CaveW + Strip.Mod(x, CaveW)]; }

            /// <summary>Adds light (for glows, beams and halos).</summary>
            public void Add(int x, int y, Color c, float a)
            {
                if (y < 0 || y >= CaveH || a <= 0f) return;
                int i = y * CaveW + Strip.Mod(x, CaveW);
                Color o = px[i];
                px[i] = new Color(Mathf.Min(1f, o.r + c.r * a), Mathf.Min(1f, o.g + c.g * a), Mathf.Min(1f, o.b + c.b * a), Mathf.Max(o.a, Mathf.Min(1f, a * 6f)));
            }

            public void Fill(int x0, int x1, int y0, int y1, Color c, float a = 1f)
            {
                for (int y = y0; y < y1; y++) for (int x = x0; x < x1; x++) Set(x, y, c, a);
            }
        }

        /// <summary>Where the casino stands (world space): the lift up to its roof, if a World 3 street has a rooftop fight.</summary>
        private static bool CasinoWorldPos(List<SkyArea> all, out Vector3 pos)
        {
            pos = Vector3.zero;
            foreach (var a in all)
            {
                if (a == null || a.zone == null || a.root == null || a.overlook || a.zone.textureStyle != ZoneTextureStyle.Undercity) continue;
                foreach (var e in a.zone.encounters)
                {
                    if (e == null || e.arena != "Rooftop") continue;
                    var g = new ZoneGrid(a.zone);
                    var cells = g.Find(e.Symbol);
                    if (cells.Count == 0) continue;
                    pos = a.root.transform.position + g.Local(cells[0]);
                    return true;
                }
            }
            return false;
        }

        private static float BearingFrom(Vector3 from, Vector3 to)
        {
            Vector3 d = to - from;
            float b = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
            return b < 0f ? b + 360f : b;
        }

        private static float FlatDistance(Vector3 a, Vector3 b) { a.y = 0f; b.y = 0f; return Vector3.Distance(a, b); }

        private const string CavernDomeTex = TexturesDir + "/Sky/CavernDome.png", CavernGearsTex = TexturesDir + "/Sky/CavernGears.png",
            CavernMarksTex = TexturesDir + "/Sky/CavernMarks.png";

        /// <summary>One of the cavern's pictures (bottom row first), read from its file.</summary>
        private static Color32[] SkyPixels(string path, out int w, out int h)
        {
            var tex = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            if (System.IO.File.Exists(path)) tex.LoadImage(System.IO.File.ReadAllBytes(path));
            else Debug.LogError("[WizardsVRC] No cavern at " + path + ". Get it from the repo, or draw it with Tools/blender/make_cavern_sky.py.");
            w = tex.width;
            h = tex.height;
            var px = tex.GetPixels32();
            Object.DestroyImmediate(tex);
            return px;
        }

        /// <summary>Gives a World 3 sky the cavern all round it (and takes it off any other).</summary>
        private static void SetSkyCavern(Material mat, SkyArea a, bool cave)
        {
            if (!cave) { mat.DisableKeyword("PSX_DOME"); return; }
            // Where the haze over the chasm closes on it: just above the furthest roofs you can make out from up there. (From the casino's
            // roof there's no chasm: the city below is all painted.)
            float full = 91f, from = 90f;
            if (!a.overlook && a.root != null)
            {
                float floor = OpenFloorY(a.zone), eye = a.root.transform.position.y + 1.6f + (a.paper != null ? DigRim : 0f);
                full = Mathf.Max(3.5f, Mathf.Atan2((float.IsNaN(floor) ? 47f : eye - floor) - 50f, DrawDistance()) * Mathf.Rad2Deg);
                from = full * 0.2f;
            }
            mat.SetVector("_Mist", new Vector4(-from, -full, 0f, 0f));
            mat.EnableKeyword("PSX_DOME");
            mat.SetTexture("_Dome", SkyPicture(CavernDomeTex));
            mat.SetTexture("_Gears", SkyPicture(CavernGearsTex));
            mat.SetFloat("_SkyFps", 12f);
            mat.SetFloat("_SkySpeed", 0.5f);
        }

        /// <summary>A sky's picture, imported pixel for pixel.</summary>
        private static Texture2D SkyPicture(string path)
        {
            var importer = AssetImporter.GetAtPath(path) as TextureImporter;
            if (importer != null && (importer.filterMode != FilterMode.Point || importer.mipmapEnabled || importer.wrapModeV != TextureWrapMode.Clamp ||
                                     importer.textureCompression != TextureImporterCompression.Uncompressed || importer.maxTextureSize != 4096 || importer.alphaIsTransparency))
            {
                importer.filterMode = FilterMode.Point;
                importer.mipmapEnabled = false;
                importer.wrapModeU = TextureWrapMode.Repeat;
                importer.wrapModeV = TextureWrapMode.Clamp;
                importer.alphaIsTransparency = false;       // (its alpha says what flickers)
                importer.textureCompression = TextureImporterCompression.Uncompressed;
                importer.npotScale = TextureImporterNPOTScale.None;
                importer.maxTextureSize = 4096;
                importer.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        }

        private static Texture2D PaintUndergroundSky(SkyArea me, List<SkyArea> all)
        {
            bool top = me.overlook;
            var s = new CaveStrip { low = top ? -62f : -28f, high = 58f };
            _caveRange[me.key] = new Vector2(s.low, s.high);
            Vector3 eye = me.hasEye ? me.eye : me.root.transform.position;
            // ---- behind everything: the cavern, its iron and its machines.
            int dw, dh;
            Color32[] dome = SkyPixels(CavernDomeTex, out dw, out dh);
            s.Behind(dome, dw, dh);

            // ---- the casino at the very top of the city, in the direction it really stands (its searchlights raking the roof),
            // then the other districts where they really lie, the furthest first.
            int mw, mh;
            Color32[] marks = SkyPixels(CavernMarksTex, out mw, out mh);
            Vector3 casino;
            bool hasCasino = CasinoWorldPos(all, out casino) && !top;
            if (hasCasino)
            {
                float b = BearingFrom(eye, casino), d = Mathf.Max(60f, FlatDistance(eye, casino));
                float wide = Mathf.Clamp(11000f / d, 17f, 42f);
                Searchlights(s, b, wide);
                Stamp(s, marks, mw, mh, 0, b, -3f, wide);
            }
            var others = new List<SkyArea>();
            foreach (var a in all)
            {
                if (a == null || a == me || a.root == null || a.overlook || a.zone == null || a.zone.textureStyle != ZoneTextureStyle.Undercity) continue;
                if (hasCasino && a.zone.encounters.Exists(e => e != null && e.arena == "Rooftop")) continue;   // drawn as the summit
                others.Add(a);
            }
            others.Sort((x, y) => FlatDistance(eye, y.root.transform.position).CompareTo(FlatDistance(eye, x.root.transform.position)));
            foreach (var a in others)
            {
                Vector3 at = a.root.transform.position;
                float d = Mathf.Max(80f, FlatDistance(eye, at));
                float foot = top ? -Mathf.Rad2Deg * Mathf.Atan2(Mathf.Max(20f, eye.y - at.y + 20f), d) : at.y < eye.y - 15f ? -5f : -1.5f;
                Stamp(s, marks, mw, mh, DistrictMark(a.zone.zoneKey, a.zone.isTown), BearingFrom(eye, at), foot, Mathf.Clamp(5200f / d, 7f, 24f));
            }

            var tex = new Texture2D(CaveW, CaveH, TextureFormat.RGBA32, false);
            var px = new Color32[s.px.Length];
            for (int i = 0; i < px.Length; i++) px[i] = s.px[i];
            tex.SetPixels32(px);
            tex.Apply();
            return tex;
        }

        /// <summary>The cavern roof's colour (also the sky colour above the strip).</summary>
        private static Color CaveRoofColor(ZoneDefinition z)
        {
            return Color.Lerp(z.fogColor, Rgb(0.05f, 0.042f, 0.04f), 0.75f);
        }

        /// <summary>Which cell of the landmarks' page (4 x 2, from the top left; make_cavern_sky.py's MARKS) is a district's.</summary>
        private static int DistrictMark(string key, bool town)
        {
            return town ? 1 : key.Contains("Rust") ? 2 : key.Contains("Glimmer") ? 3 : key.Contains("Fusewick") ? 4 : key.Contains("Sprocket") ? 5 : 6;
        }

        /// <summary>Stands a landmark on the skyline: 'wide' degrees across, its foot at elevation 'foot'.</summary>
        private static void Stamp(CaveStrip s, Color32[] page, int pw, int ph, int cell, float bearing, float foot, float wide)
        {
            int side = pw / 4;
            if (side < 8) return;
            int x0 = s.X(bearing - wide / 2f), cols = Mathf.RoundToInt(wide / s.DegPerPx), y0 = s.Y(foot), rows = Mathf.RoundToInt(wide / s.DegPerRow);
            int left = cell % 4 * side, bottom = ph - (cell / 4 + 1) * side;      // (the pixels come bottom row first)
            for (int y = 0; y < rows; y++)
                for (int x = 0; x < cols; x++)
                {
                    Color c = page[(bottom + y * side / rows) * pw + left + x * side / cols];
                    if (c.a > 0.5f) s.Set(x0 + x, y0 + y, c);
                }
        }

        /// <summary>The casino's searchlights, fanning up into the iron overhead.</summary>
        private static void Searchlights(CaveStrip s, float b, float wide)
        {
            foreach (float lean in new[] { -0.55f, -0.2f, 0.25f, 0.6f })
            {
                float from = wide * 0.38f, len = s.high - from;
                for (float t = 0f; t < len; t += s.DegPerRow * 0.5f)
                {
                    float half = 0.2f + t * 0.06f;
                    int x0 = s.X(b + lean * t - half), n = Mathf.Max(1, Mathf.RoundToInt(half * 2f / s.DegPerPx));
                    for (int i = 0; i <= n; i++) s.Add(x0 + i, s.Y(from + t), Rgb(1f, 0.95f, 0.75f), 0.07f * (1f - t / len));
                }
            }
        }
    }
}
