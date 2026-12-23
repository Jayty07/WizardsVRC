using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    // Castle hub: PSX / classic-platformer style keep, walls, towers, gardens and floating isles.
    public static partial class WizardsVRCSceneBuilder
    {
        private const string MeshesDir = "Assets/WizardsVRC/Meshes";
        private const string ShakePrefKey = "WizardsVRC.PsxShake";
        private const float PsxAffine = 0.35f;

        // Vertex-snap grid for the PSX shaders (cells across half the screen): higher = finer, subtler wobble; 0 = off.
        // A real PS1 is about 160; Classic is a little finer so it stays comfortable in VR.
        private static float PsxShake { get { return EditorPrefs.GetFloat(ShakePrefKey, 560f); } }

        [MenuItem("WizardsVRC/PSX Shake/Off")] private static void ShakeOff() { SetShake(0f); }
        [MenuItem("WizardsVRC/PSX Shake/Subtle")] private static void ShakeSubtle() { SetShake(900f); }
        [MenuItem("WizardsVRC/PSX Shake/Classic PS1 (default)")] private static void ShakeClassic() { SetShake(560f); }
        [MenuItem("WizardsVRC/PSX Shake/Strong (real PS1)")] private static void ShakeStrong() { SetShake(240f); }

        private static void SetShake(float res)
        {
            EditorPrefs.SetFloat(ShakePrefKey, res);
            foreach (string guid in AssetDatabase.FindAssets("PSX_ t:Material", new[] { MaterialsDir }))
            {
                var mat = AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(guid));
                if (mat == null || !mat.HasProperty("_SnapRes")) continue;
                mat.SetFloat("_SnapRes", res);
                mat.SetFloat("_Affine", PsxAffine);
                EditorUtility.SetDirty(mat);
            }
            AssetDatabase.SaveAssets();
        }
        private static System.Random _rng;

        // ------------------------------------------------------------ atmosphere

        private static void SetupPsxAtmosphere(Light sun)
        {
            var skyShader = Shader.Find("WizardsVRC/PSXSky");
            if (skyShader != null)
            {
                Directory.CreateDirectory(MaterialsDir);
                string path = MaterialsDir + "/PSXSky.mat";
                var sky = AssetDatabase.LoadAssetAtPath<Material>(path);
                if (sky == null)
                {
                    sky = new Material(skyShader);
                    AssetDatabase.CreateAsset(sky, path);
                }
                sky.shader = skyShader;
                sky.SetColor("_TopColor", new Color(0.28f, 0.33f, 0.9f));
                sky.SetColor("_HorizonColor", new Color(1f, 0.68f, 0.52f));
                sky.SetColor("_BottomColor", new Color(0.5f, 0.32f, 0.65f));
                EditorUtility.SetDirty(sky);
                RenderSettings.skybox = sky;
            }
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = new Color(0.9f, 0.66f, 0.68f);
            // Far enough to see the mountains over the castle's tunnels; the skylines are hazed to match.
            RenderSettings.fogStartDistance = 60f;
            RenderSettings.fogEndDistance = 260f;
            RenderSettings.ambientSkyColor = new Color(0.62f, 0.6f, 0.9f);
            RenderSettings.ambientEquatorColor = new Color(0.65f, 0.52f, 0.55f);
            RenderSettings.ambientGroundColor = new Color(0.35f, 0.28f, 0.3f);
            sun.color = new Color(1f, 0.9f, 0.78f);
            sun.shadows = LightShadows.None;
        }

        // ------------------------------------------------------------ castle

        // Layout follows the "Starfall Castle" hub map: island + sea, south gate & bridge, round
        // central courtyard with fountain, keep (N) on a raised terrace, library tower (NW),
        // marketplace (W), portal plaza (NE), training yard (E), two gardens (SW / SE).
        // ------------------------------------------------------------ hub-map pieces

        private static void Block(Transform parent, string name, Vector3 pos, Vector3 scale, Material mat, Quaternion rot)
        {
            Block(parent, name, pos, scale, mat);
            parent.GetChild(parent.childCount - 1).localRotation = rot;
        }

        // Visual steps (no colliders) over an invisible ramp collider, so players glide up smoothly.
        private static void Stairs(Transform root, string name, Vector3 bottom, Vector3 top, float width, Material mat)
        {
            var t = new GameObject(name).transform;
            t.SetParent(root, false);
            Vector3 flat = new Vector3(top.x - bottom.x, 0, top.z - bottom.z);
            float rise = top.y - bottom.y, run = flat.magnitude;
            int n = Mathf.Max(1, Mathf.CeilToInt(rise / 0.4f));
            var rot = Quaternion.LookRotation(flat.normalized);
            for (int i = 0; i < n; i++)
            {
                float h = (i + 1) * rise / n;
                Vector3 p = bottom + flat.normalized * (run * (i + 0.5f) / n);
                Block(t, "Step", new Vector3(p.x, bottom.y + h / 2f, p.z), new Vector3(width, h, run / n), mat, rot);
            }
            StripColliders(t, "Step");
            Ramp(t, "StairCollider", bottom, top, width, mat);
            var col = t.Find("StairCollider");
            Object.DestroyImmediate(col.GetComponent<MeshRenderer>());
        }

        private static void Pennant(Transform root, Vector3 top, Material pole, Material cloth)
        {
            Block(root, "FlagPole", top + new Vector3(0, -0.8f, 0), new Vector3(0.12f, 1.6f, 0.12f), pole);
            Block(root, "Flag", top + new Vector3(0.45f, -0.4f, 0), new Vector3(0.8f, 0.5f, 0.05f), cloth);
        }

        private static void StarBanner(Transform root, Vector3 center, float yaw, Material cloth, Material gold)
        {
            var t = new GameObject("StarBanner").transform;
            t.SetParent(root, false);
            t.localPosition = center;
            t.localRotation = Quaternion.Euler(0, yaw, 0);
            Block(t, "Cloth", Vector3.zero, new Vector3(1.6f, 3.4f, 0.08f), cloth);
            Block(t, "Rod", new Vector3(0, 1.75f, 0), new Vector3(2f, 0.12f, 0.12f), gold);
            Shape(t, "Star", GemMesh(), new Vector3(0, 0.4f, -0.08f), new Vector3(0.9f, 0.9f, 0.1f), gold, false, Quaternion.Euler(0, 0, 30));
            StripColliders(t, "Cloth");
        }

        private static void Stall(Transform root, Vector3 p, float yaw, Material wood, Material awning)
        {
            var t = new GameObject("MarketStall").transform;
            t.SetParent(root, false);
            t.localPosition = p;
            t.localRotation = Quaternion.Euler(0, yaw, 0);
            Block(t, "Counter", new Vector3(0, 0.5f, 0.6f), new Vector3(3, 1, 0.8f), wood);
            foreach (var c in new[] { new Vector3(-1.4f, 1.3f, 0.9f), new Vector3(1.4f, 1.3f, 0.9f), new Vector3(-1.4f, 1.3f, -0.9f), new Vector3(1.4f, 1.3f, -0.9f) })
                Block(t, "Post", c, new Vector3(0.15f, 2.6f, 0.15f), wood);
            var white = PMat("AwningWhite", new Color(0.95f, 0.92f, 0.85f), 1f);
            for (int i = 0; i < 6; i++)
                Block(t, "Awning", new Vector3(-1.5f + 0.25f + i * 0.5f, 2.75f, 0.1f), new Vector3(0.5f, 0.08f, 2.4f), i % 2 == 0 ? awning : white, Quaternion.Euler(-15, 0, 0));
            for (int i = 0; i < 3; i++)
                Shape(t, "Goods", BlobMesh(), new Vector3(-0.9f + i * 0.9f, 1.15f, 0.6f), Vector3.one * 0.35f, PMat("Petal" + i, PetalColors[i], 1f), false, Quaternion.identity);
        }

        private static void Dummy(Transform root, Vector3 p, Material wood)
        {
            Block(root, "DummyPost", p + new Vector3(0, 1f, 0), new Vector3(0.2f, 2f, 0.2f), wood);
            Shape(root, "Target", CylMesh(), p + new Vector3(0, 1.6f, 0), new Vector3(1.2f, 0.05f, 1.2f), PMat("TargetRed", new Color(0.9f, 0.2f, 0.2f), 1f), false, Quaternion.Euler(0, 0, 90));
            Shape(root, "TargetEye", CylMesh(), p + new Vector3(-0.06f, 1.6f, 0), new Vector3(0.5f, 0.05f, 0.5f), PMat("AwningWhite", new Color(0.95f, 0.92f, 0.85f), 1f), false, Quaternion.Euler(0, 0, 90));
        }

        private static void Gazebo(Transform root, Vector3 p, Material wood, Material roof, Material gold)
        {
            Shape(root, "GazeboFloor", CylMesh(), p + new Vector3(0, 0.15f, 0), new Vector3(6, 0.15f, 6), PMat("Stone", new Color(0.66f, 0.62f, 0.7f), 4f), true, Quaternion.Euler(0, 22.5f, 0));
            for (int i = 0; i < 8; i++)
            {
                if (i == 6) continue;
                var c = Ring(i, 8, 2.7f, 0);
                Block(root, "GazeboPost", p + c + new Vector3(0, 1.65f, 0), new Vector3(0.2f, 3f, 0.2f), wood);
            }
            Shape(root, "GazeboRoof", ConeMesh(), p + new Vector3(0, 4.2f, 0), new Vector3(7, 2.4f, 7), roof, false, Quaternion.Euler(0, 22.5f, 0));
            Shape(root, "GazeboFinial", BlobMesh(), p + new Vector3(0, 5.5f, 0), Vector3.one * 0.4f, gold, false, Quaternion.identity);
            Bench(root, p + new Vector3(0, 0.3f, 1.6f), 180);
        }

        private static void Bench(Transform root, Vector3 p, float yaw)
        {
            Solid(Model(root, "Castle/Bench", p, yaw, 1f), 0.95f);
        }

        private static void VineArch(Transform root, Vector3 p, float yaw, Material wood)
        {
            var t = new GameObject("VineArch").transform;
            t.SetParent(root, false);
            t.localPosition = p;
            t.localRotation = Quaternion.Euler(0, yaw, 0);
            Block(t, "ArchPostL", new Vector3(-1.5f, 1.4f, 0), new Vector3(0.2f, 2.8f, 0.2f), wood);
            Block(t, "ArchPostR", new Vector3(1.5f, 1.4f, 0), new Vector3(0.2f, 2.8f, 0.2f), wood);
            for (int i = 0; i <= 6; i++)
            {
                float a = i / 6f * Mathf.PI;
                int idx = i % 2 == 0 ? 0 : 3;
                Shape(t, "ArchLeaf", BlobMesh(), new Vector3(Mathf.Cos(a) * 1.5f, 2.8f + Mathf.Sin(a) * 1f, 0), Vector3.one * 0.8f, PsxTexMat("Leaf" + idx, LeafColors[idx], TileTexture(StreetTexDir + "/Leaves.png"), 2.2f), false, Quaternion.identity);
            }
        }

        // Convex polygon (x,z) extruded between yBottom and yTop.
        private static Mesh PrismMesh(string name, Vector2[] poly, float yBottom, float yTop)
        {
            var t = new List<Vector3>();
            Vector2 c = Vector2.zero;
            foreach (var v in poly) c += v;
            c /= poly.Length;
            Vector3 top = new Vector3(c.x, yTop, c.y), bot = new Vector3(c.x, yBottom, c.y);
            for (int i = 0; i < poly.Length; i++)
            {
                Vector2 a = poly[i], b = poly[(i + 1) % poly.Length];
                Vector3 at = new Vector3(a.x, yTop, a.y), bt = new Vector3(b.x, yTop, b.y);
                Vector3 ab = new Vector3(a.x, yBottom, a.y), bb = new Vector3(b.x, yBottom, b.y);
                Quad(t, ab, bb, bt, at);
                t.Add(top); t.Add(at); t.Add(bt);
                t.Add(bot); t.Add(ab); t.Add(bb);
            }
            return SaveMesh(name, t, new Vector3(c.x, (yTop + yBottom) / 2f, c.y));
        }

        // ------------------------------------------------------------ pieces

        private static void Tower(Transform root, Vector3 c, float radius, float height, float roofH, Material roof, Material wall, Material gold)
        {
            Shape(root, "Tower", CylMesh(), c + new Vector3(0, height / 2f, 0), new Vector3(radius * 2, height / 2f, radius * 2), wall, true, Quaternion.Euler(0, 22.5f, 0));
            Shape(root, "TowerRoof", ConeMesh(), c + new Vector3(0, height + roofH / 2f, 0), new Vector3(radius * 2.4f, roofH, radius * 2.4f), roof, true, Quaternion.Euler(0, 22.5f, 0));
            Shape(root, "TowerFinial", BlobMesh(), c + new Vector3(0, height + roofH + 0.2f, 0), Vector3.one * 0.6f, gold, false, Quaternion.identity);
        }

        private static void Isle(Transform root, Vector3 top, float size, Material grass, Material dirt)
        {
            Shape(root, "IsleTop", CylMesh(), top + new Vector3(0, -0.2f, 0), new Vector3(size, 0.2f, size), grass, true, Quaternion.identity);
            Shape(root, "IsleRock", ConeMesh(), top + new Vector3(0, -0.4f - size * 0.5f, 0), new Vector3(size * 0.95f, size, size * 0.95f), dirt, false, Quaternion.Euler(180, 0, 0));
        }

        private static readonly Color[] LeafColors =
        {
            new Color(0.2f, 0.7f, 0.25f), new Color(0.35f, 0.82f, 0.2f), new Color(0.15f, 0.55f, 0.35f),
            new Color(1f, 0.55f, 0.75f), new Color(0.65f, 0.4f, 0.9f)
        };

        private static readonly Color[] PetalColors =
        {
            new Color(1f, 0.3f, 0.4f), new Color(1f, 0.85f, 0.2f), new Color(0.6f, 0.4f, 1f), new Color(1f, 0.6f, 0.9f), new Color(0.3f, 0.8f, 1f)
        };

        /// <summary>A bed of flowers 'size' metres each way, ringed with stones.</summary>
        private static void FlowerBed(Transform root, Vector3 p, Vector2 size)
        {
            Model(root, "Castle/FlowerBed" + _rng.Next(0, 2), p, Quaternion.Euler(0f, 90f * _rng.Next(0, 4), 0f), new Vector3(size.x / 2f, Mathf.Min(size.x, size.y) / 2f, size.y / 2f),
                "Petal", PetalColors[_rng.Next(0, PetalColors.Length)], "Leaf", LeafColors[_rng.Next(0, 3)], "Tuft", new Color(0.3f, 0.65f, 0.25f));
        }

        /// <summary>A toadstool as big as a tree (s = 1 is 3.2 m).</summary>
        private static void Mushroom(Transform root, Vector3 p, float s)
        {
            Model(root, "Castle/GiantShroom" + _rng.Next(0, 2), p, R(0f, 360f), s, "Cap", _rng.Next(0, 3) == 0 ? new Color(0.3f, 0.5f, 1f) : new Color(0.95f, 0.2f, 0.25f));
            TrunkCollider(root, p, 0.45f * s, 2.4f * s);
        }

        /// <summary>A planter with a clipped bush and flowers, 1.4 m each way.</summary>
        private static void Planter(Transform root, Vector3 p)
        {
            Solid(Model(root, "Castle/Planter", p, 90f * _rng.Next(0, 4), 1f, "Leaf", LeafColors[_rng.Next(0, 3)], "Petal", PetalColors[_rng.Next(0, PetalColors.Length)], "Tuft", new Color(0.3f, 0.65f, 0.25f)), 0.9f);
        }

        /// <summary>A creeper hanging from 'top', 'length' metres down, against a wall behind it.</summary>
        private static void Vine(Transform root, Vector3 top, float length)
        {
            Model(root, "Castle/VineStrand", top, Quaternion.identity, new Vector3(1.4f, length / 2.5f, 1.4f), "Leaf", LeafColors[_rng.Next(0, 3)]);
        }

        private static void Crystal(Transform root, Vector3 p, float s, Color c, bool floating = false)
        {
            Model(root, "Castle/Crystal" + (floating ? 1 : 0), p, R(0f, 90f), s, "Crystal", new Tint(c, 0.45f)).name = "Crystal";
        }

        // ------------------------------------------------------------ helpers

        private static float R(float min, float max) { return min + (float)_rng.NextDouble() * (max - min); }

        private static void StripColliders(Transform t, string childName)
        {
            foreach (var col in t.GetComponentsInChildren<Collider>())
                if (col.gameObject.name == childName) Object.DestroyImmediate(col);
        }

        private static void Ramp(Transform parent, string name, Vector3 bottom, Vector3 top, float width, Material mat)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = name;
            go.isStatic = true;
            go.transform.SetParent(parent, false);
            Vector3 dir = top - bottom;
            var rot = Quaternion.LookRotation(dir.normalized, Vector3.up);
            go.transform.localRotation = rot;
            go.transform.localPosition = (bottom + top) / 2f - rot * Vector3.up * 0.15f;
            go.transform.localScale = new Vector3(width, 0.3f, dir.magnitude);
            go.GetComponent<Renderer>().sharedMaterial = mat;
        }

        private static GameObject Shape(Transform parent, string name, Mesh mesh, Vector3 pos, Vector3 scale, Material mat, bool collide, Quaternion rot)
        {
            var go = new GameObject(name);
            go.isStatic = true;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = pos;
            go.transform.localRotation = rot;
            go.transform.localScale = scale;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterial = mat;
            if (collide)
            {
                var mc = go.AddComponent<MeshCollider>();
                mc.sharedMesh = mesh;
                mc.convex = true;
            }
            return go;
        }

        /// <summary>
        /// A PSX material. Plain ones for stone, wood, metal, cloth, sand and the like get a real PS1 texture (in world
        /// space, so it keeps its size on any block) instead of the fine speckle; glowing ones keep the speckle.
        /// </summary>
        private static Material PMat(string name, Color color, float tiling, Color emission = default(Color))
        {
            string texPath;
            float metres;
            if (emission.maxColorComponent <= 0f && AutoTexture(name, out texPath, out metres))
            {
                Texture2D tex = TileTexture(texPath);
                if (tex != null)
                {
                    float gain = TexGain(tex.name);
                    Material m = PMatBase(name, new Color(color.r * gain, color.g * gain, color.b * gain, color.a), 1f, emission);
                    m.mainTexture = tex;
                    m.mainTextureScale = Vector2.one;
                    m.SetFloat("_WorldUV", metres);
                    EditorUtility.SetDirty(m);
                    return m;
                }
            }
            Material plain = PMatBase(name, color, tiling, emission);
            plain.SetFloat("_WorldUV", 0f);
            return plain;
        }

        /// <summary>
        /// Which PS1 texture a plain material of this name wears, and how big a tile is (metres). Only things that never
        /// move are listed (the texture is laid out in world space): people, monsters, pickups, books, the cutscene sets and the portcullises (they
        /// slide) keep the speckle.
        /// </summary>
        private static bool AutoTexture(string name, out string tex, out float metres)
        {
            tex = null;
            metres = 2f;
            switch (name)
            {
                case "Stone": case "StoneDark": case "HallTrim": case "PortalStone": case "HallWall": case "Soot":
                    tex = TerrainTexDir + "/StoneWall.png"; metres = 2.4f; break;
                case "Gravestone": case "Plinth": case "Cliff": case "WaterfallRock":
                    tex = TerrainTexDir + "/MountainRock.png"; metres = 2.5f; break;
                case "HallFloor": case "PortalFloor": case "FountainBed":
                    tex = TerrainTexDir + "/Flagstone.png"; metres = 2.5f; break;
                case "Wood": case "PlanterWood": case "Bookshelf": case "SignWood":
                    tex = TerrainTexDir + "/WoodPlanks.png"; metres = 1.8f; break;
                case "TimberBeam":
                    tex = StreetTexDir + "/Bark.png"; metres = 1.2f; break;
                case "Door":
                    tex = StreetTexDir + "/Boards.png"; metres = 2.2f; break;
                case "Iron": case "Copper": case "Brass":
                    tex = StreetTexDir + "/Metal.png"; metres = 1.4f; break;
                case "Dirt": case "SeaBed":
                    tex = TerrainTexDir + "/Dirt.png"; metres = 2.5f; break;
                case "Sand": case "SandPyramid":
                    tex = StreetTexDir + "/Sand.png"; metres = 2.5f; break;
                case "Snow":
                    tex = TerrainTexDir + "/MountainSnow.png"; metres = 3f; break;
                case "Grass":
                    tex = TerrainTexDir + "/Grass.png"; metres = 2.5f; break;
                case "Moss":
                    tex = TerrainTexDir + "/ForestFloor.png"; metres = 2f; break;
                case "Flagstone":
                    tex = TerrainTexDir + "/Flagstone.png"; metres = 2.5f; break;
                case "ShopWall":
                    tex = StreetTexDir + "/Plaster.png"; metres = 4f; break;
                case "ShopRoof": case "RoofPurple":
                    tex = StreetTexDir + "/RoofTiles.png"; metres = 2.6f; break;
                case "Carpet": case "OfficeRug": case "Canvas": case "AwningWhite": case "AwningStripe": case "BannerBlue":
                    tex = StreetTexDir + "/Cloth.png"; metres = 1.6f; break;
                case "TavernCurtain":
                    tex = StreetTexDir + "/Velvet.png"; metres = 1.6f; break;
                case "Chalkboard":
                    tex = StreetTexDir + "/Chalkboard.png"; metres = 3f; break;
            }
            if (tex == null && name.StartsWith("Awning")) { tex = StreetTexDir + "/Cloth.png"; metres = 1.6f; }
            return tex != null;
        }

        private static Material PMatBase(string name, Color color, float tiling, Color emission = default(Color))
        {
            Directory.CreateDirectory(MaterialsDir);
            string path = MaterialsDir + "/PSX_" + name + ".mat";
            var shader = Shader.Find("WizardsVRC/PSX") ?? Shader.Find("Standard");
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(shader);
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.shader = shader;
            mat.color = color;
            mat.mainTexture = NoiseTexture();
            mat.mainTextureScale = new Vector2(tiling, tiling);
            mat.SetColor("_EmissionColor", emission);
            mat.SetFloat("_SnapRes", PsxShake);
            mat.SetFloat("_Affine", PsxAffine);
            if (emission.maxColorComponent > 0f) mat.EnableKeyword("_EMISSION");
            EditorUtility.SetDirty(mat);
            return mat;
        }

        // 16x16 point-filtered speckle texture shared by every PSX material (chunky "pixel" grain).
        private static Texture2D NoiseTexture()
        {
            string path = MaterialsDir + "/PSX_Noise.asset";
            var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(path);
            if (tex != null) return tex;
            tex = new Texture2D(16, 16, TextureFormat.RGBA32, false);
            var rng = new System.Random(3);
            for (int y = 0; y < 16; y++)
                for (int x = 0; x < 16; x++)
                {
                    float v = 0.8f + (float)rng.NextDouble() * 0.2f;
                    if ((x + y * 3) % 7 == 0) v -= 0.08f;
                    tex.SetPixel(x, y, new Color(v, v, v, 1));
                }
            tex.filterMode = FilterMode.Point;
            tex.wrapMode = TextureWrapMode.Repeat;
            tex.Apply();
            AssetDatabase.CreateAsset(tex, path);
            return tex;
        }

        // ------------------------------------------------------------ low-poly meshes (flat shaded)

        private static Mesh SaveMesh(string name, List<Vector3> tris, Vector3 center)
        {
            Directory.CreateDirectory(MeshesDir);
            string path = MeshesDir + "/" + name + ".asset";
            var existing = AssetDatabase.LoadAssetAtPath<Mesh>(path);
            if (existing != null) return existing;

            var verts = new List<Vector3>();
            var uvs = new List<Vector2>();
            var idx = new List<int>();
            for (int i = 0; i + 2 < tris.Count; i += 3)
            {
                Vector3 a = tris[i], b = tris[i + 1], c = tris[i + 2];
                Vector3 n = Vector3.Cross(b - a, c - a);
                if (Vector3.Dot(n, (a + b + c) / 3f - center) < 0f) { var t = b; b = c; c = t; }
                n = n.normalized;
                foreach (var v in new[] { a, b, c })
                {
                    idx.Add(verts.Count);
                    verts.Add(v);
                    uvs.Add(Mathf.Abs(n.y) > 0.7f ? new Vector2(v.x, v.z) : new Vector2(v.x + v.z, v.y));
                }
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

        private static void Quad(List<Vector3> t, Vector3 a, Vector3 b, Vector3 c, Vector3 d)
        {
            t.Add(a); t.Add(b); t.Add(c);
            t.Add(a); t.Add(c); t.Add(d);
        }

        private static Vector3 Ring(int i, int sides, float r, float y)
        {
            float a = i / (float)sides * Mathf.PI * 2f;
            return new Vector3(Mathf.Cos(a) * r, y, Mathf.Sin(a) * r);
        }

        // radius 0.5, y -0.5..0.5, 7 sides x 4 bands
        private static Mesh BlobMesh()
        {
            var t = new List<Vector3>();
            const int sides = 7, bands = 4;
            for (int b = 0; b < bands; b++)
            {
                float p0 = Mathf.PI * b / bands, p1 = Mathf.PI * (b + 1) / bands;
                for (int s = 0; s < sides; s++)
                {
                    Vector3 a = Ring(s, sides, Mathf.Sin(p0) * 0.5f, Mathf.Cos(p0) * 0.5f);
                    Vector3 c = Ring(s + 1, sides, Mathf.Sin(p0) * 0.5f, Mathf.Cos(p0) * 0.5f);
                    Vector3 d = Ring(s, sides, Mathf.Sin(p1) * 0.5f, Mathf.Cos(p1) * 0.5f);
                    Vector3 e = Ring(s + 1, sides, Mathf.Sin(p1) * 0.5f, Mathf.Cos(p1) * 0.5f);
                    if (b == 0) { t.Add(a); t.Add(d); t.Add(e); }
                    else if (b == bands - 1) { t.Add(a); t.Add(c); t.Add(d); }
                    else Quad(t, a, c, e, d);
                }
            }
            return SaveMesh("PSX_Blob", t, Vector3.zero);
        }

        // radius 0.5, y -1..1 (same proportions as Unity's cylinder), 8 sides
        private static Mesh CylMesh()
        {
            var t = new List<Vector3>();
            const int sides = 8;
            for (int s = 0; s < sides; s++)
            {
                Vector3 a = Ring(s, sides, 0.5f, -1), b = Ring(s + 1, sides, 0.5f, -1);
                Vector3 c = Ring(s + 1, sides, 0.5f, 1), d = Ring(s, sides, 0.5f, 1);
                Quad(t, a, b, c, d);
                t.Add(new Vector3(0, 1, 0)); t.Add(d); t.Add(c);
                t.Add(new Vector3(0, -1, 0)); t.Add(a); t.Add(b);
            }
            return SaveMesh("PSX_Cylinder", t, Vector3.zero);
        }

        // radius 0.5, base y -0.5, apex y 0.5, 8 sides
        private static Mesh ConeMesh()
        {
            var t = new List<Vector3>();
            const int sides = 8;
            for (int s = 0; s < sides; s++)
            {
                Vector3 a = Ring(s, sides, 0.5f, -0.5f), b = Ring(s + 1, sides, 0.5f, -0.5f);
                t.Add(new Vector3(0, 0.5f, 0)); t.Add(a); t.Add(b);
                t.Add(new Vector3(0, -0.5f, 0)); t.Add(a); t.Add(b);
            }
            return SaveMesh("PSX_Cone", t, new Vector3(0, -0.25f, 0));
        }

        // double pyramid, radius 0.5, y -0.5..0.5, 6 sides
        private static Mesh GemMesh()
        {
            var t = new List<Vector3>();
            const int sides = 6;
            for (int s = 0; s < sides; s++)
            {
                Vector3 a = Ring(s, sides, 0.5f, 0), b = Ring(s + 1, sides, 0.5f, 0);
                t.Add(new Vector3(0, 0.5f, 0)); t.Add(a); t.Add(b);
                t.Add(new Vector3(0, -0.5f, 0)); t.Add(a); t.Add(b);
            }
            return SaveMesh("PSX_Gem", t, Vector3.zero);
        }
    }
}
