using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The world's models: everything that stands, hangs or lies about, made in Blender (Tools/blender) and placed by name:
    ///   Model(parent, "Street/Barrel", at, turn, scale)
    /// is Assets/WizardsVRC/Models/Street/Barrel.fbx. A family's models share a few texture pages (as a PlayStation level's
    /// did), so whatever stands near each other merges into a mesh or two (WizardsVRCSceneBuilder.Merge.cs). The page a
    /// model wears is its material's name; "Page__Slot" marks a part the game colours itself (a street's own trim, a
    /// school's own cloth): give those as slot, Tint pairs.
    /// "@Wall", "@Roof" and the like wear the place's own tiling materials: give those as slot, Material pairs.
    /// There are no stand-in shapes: a name with no file is an error in the Console (once), and nothing is placed.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string ModelsDir = "Assets/WizardsVRC/Models";

        /// <summary>A colour for a model's slot, and how much it glows (0 = not at all).</summary>
        private struct Tint
        {
            public Color color;
            public float glow;
            public Tint(Color c, float g = 0f) { color = c; color.a = 1f; glow = g; }
            public static implicit operator Tint(Color c) { return new Tint(c); }
            public static Tint[] All(Color[] cs) { var t = new Tint[cs.Length]; for (int i = 0; i < t.Length; i++) t[i] = cs[i]; return t; }
        }

        private struct ModelShape { public Mesh mesh; public string[] materials; public string family; public string[] bones; }

        private static readonly Dictionary<string, GameObject> _modelAssets = new Dictionary<string, GameObject>();
        private static readonly Dictionary<string, ModelShape> _modelShapes = new Dictionary<string, ModelShape>();
        private static readonly HashSet<string> _modelsMissing = new HashSet<string>();
        private static readonly Dictionary<string, Material> _modelMats = new Dictionary<string, Material>();

        private static void ResetModels()
        {
            _modelAssets.Clear();
            _modelShapes.Clear();
            _modelsMissing.Clear();
            _rigFamilies.Clear();
            _modelMats.Clear();
            _lampPlaces.Clear();
            _lampsHere = null;
            _stars = null;
        }

        /// <summary>An imported model file, or null (with one error in the Console) if it isn't there.</summary>
        private static GameObject ModelAsset(string path)
        {
            GameObject go;
            if (_modelAssets.TryGetValue(path, out go) && go != null) return go;
            go = AssetDatabase.LoadAssetAtPath<GameObject>(path);
            if (go == null)
            {
                if (_modelsMissing.Add(path)) Debug.LogError("[WizardsVRC] No model at " + path + ". Get it from the repo, or build it with Tools/blender/build.py.");
                return null;
            }
            _modelAssets[path] = go;
            return go;
        }

        /// <summary>The PSX shader wearing a model's texture (its alpha is glow), tinted.</summary>
        private static Material ModelMat(string name, string texPath, Color tint, float glow = 0f)
        {
            Material mat;
            if (_modelMats.TryGetValue(name, out mat) && mat != null) return mat;
            mat = PMatBase("Model_" + name, tint, 1f, tint * glow);
            var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(texPath);
            if (tex == null && _modelsMissing.Add(texPath)) Debug.LogError("[WizardsVRC] No texture at " + texPath + " (it belongs to the models beside it).");
            mat.mainTexture = tex;
            mat.mainTextureScale = Vector2.one;
            mat.SetFloat("_WorldUV", 0f);
            mat.SetFloat("_VertexPaint", 0.06f);   // (their colour is all in the texture: only a breath of the world's own mottling)
            mat.SetFloat("_GlowAlpha", 1f);
            EditorUtility.SetDirty(mat);
            _modelMats[name] = mat;
            return mat;
        }

        private static bool ShapeOfModel(string model, out ModelShape shape)
        {
            if (_modelShapes.TryGetValue(model, out shape)) return shape.mesh != null;
            shape = new ModelShape { family = model.Substring(0, model.IndexOf('/')) };
            GameObject prefab = ModelAsset(ModelsDir + "/" + model + ".fbx");
            var mf = prefab != null ? prefab.GetComponentInChildren<MeshFilter>(true) : null;
            if (mf != null)
            {
                shape.mesh = mf.sharedMesh;
                var mats = mf.GetComponent<MeshRenderer>().sharedMaterials;
                shape.materials = new string[mats.Length];
                for (int i = 0; i < mats.Length; i++) shape.materials[i] = mats[i] != null ? mats[i].name : shape.family;
            }
            else
            {
                // (a prop with joints of its own: HubRigs.cs)
                var skin = prefab != null ? prefab.GetComponentInChildren<SkinnedMeshRenderer>(true) : null;
                if (skin != null)
                {
                    shape.mesh = skin.sharedMesh;
                    var mats = skin.sharedMaterials;
                    shape.materials = new string[mats.Length];
                    for (int i = 0; i < mats.Length; i++) shape.materials[i] = mats[i] != null ? mats[i].name : shape.family;
                    shape.bones = new string[skin.bones.Length];
                    for (int i = 0; i < shape.bones.Length; i++) shape.bones[i] = skin.bones[i] != null ? skin.bones[i].name : "";
                }
            }
            _modelShapes[model] = shape;
            return shape.mesh != null;
        }

        /// <summary>
        /// A magic shape's mesh (Models/Fx, Tools/blender/props_fx.py): one material, given by whoever uses it, since the
        /// spells and duels swap it for a school's as they go. Most fit a box a metre across, round the origin.
        /// </summary>
        private static Mesh Fx(string name)
        {
            ModelShape s;
            return ShapeOfModel("Fx/" + name, out s) ? s.mesh : null;
        }

        /// <summary>Puts a magic shape in place: no collider, no shadow, free to move.</summary>
        private static GameObject FxAt(Transform parent, string name, string shape, Vector3 pos, Vector3 scale, Material mat, Quaternion rot)
        {
            var go = Shape(parent, name, Fx(shape), pos, scale, mat, false, rot);
            go.isStatic = false;
            go.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return go;
        }

        /// <summary>
        /// The light in a portal (Shaders/PSXVeil): a slow whirl of 'light' on 'deep' round a bright eye. Asleep, it's all but
        /// dark and hardly turns: a portal that hasn't opened yet.
        /// </summary>
        private static Material VeilMat(string name, Color light, Color deep, bool asleep = false)
        {
            var shader = Shader.Find("WizardsVRC/PSXVeil");
            if (shader == null) { Debug.LogError("[WizardsVRC] Shader WizardsVRC/PSXVeil is missing; the portals are plain."); return PMat(name, light, 1f, light); }
            Directory.CreateDirectory(MaterialsDir);
            string path = MaterialsDir + "/PSX_Veil_" + name + ".mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(shader);
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.shader = shader;
            mat.SetColor("_Color", light);
            mat.SetColor("_DeepColor", deep);
            mat.SetColor("_HotColor", asleep ? Color.Lerp(light, Color.white, 0.25f) : Color.Lerp(light, Color.white, 0.85f));
            mat.SetFloat("_Speed", asleep ? 0.02f : 0.12f);
            mat.SetFloat("_SnapRes", PsxShake);
            EditorUtility.SetDirty(mat);
            return mat;
        }

        /// <summary>Whether there's a model by this name (say, one of several variants).</summary>
        private static bool HasModel(string model)
        {
            return AssetDatabase.LoadAssetAtPath<GameObject>(ModelsDir + "/" + model + ".fbx") != null;
        }

        /// <summary>
        /// Places a model (see the class comment), static and without a collider. slots: a part's name, then its Tint (or
        /// Color, or for "@" parts a Material), two by two.
        /// </summary>
        private static GameObject Model(Transform parent, string model, Vector3 pos, Quaternion rot, Vector3 scale, params object[] slots)
        {
            var go = new GameObject(model.Substring(model.IndexOf('/') + 1));
            go.isStatic = true;
            go.transform.SetParent(parent, false);
            go.transform.localPosition = pos;
            go.transform.localRotation = rot;
            go.transform.localScale = scale;
            ModelShape s;
            if (!ShapeOfModel(model, out s)) return go;
            go.AddComponent<MeshFilter>().sharedMesh = s.mesh;
            var mats = new Material[s.materials.Length];
            for (int i = 0; i < mats.Length; i++)
            {
                string page = s.materials[i], slot = null;
                if (page[0] == '@')
                {
                    // A part that wears the place's own tiling material (its walls', its roofs').
                    for (int k = 0; k + 1 < slots.Length; k += 2) if ((string)slots[k] == page.Substring(1)) mats[i] = slots[k + 1] as Material;
                    if (mats[i] == null && _modelsMissing.Add(model + page)) Debug.LogError("[WizardsVRC] " + model + " needs a material for its " + page.Substring(1) + ".");
                    if (mats[i] == null) mats[i] = PMat("ModelUntold", new Color(0.7f, 0.6f, 0.5f), 1f);
                    continue;
                }
                int cut = page.IndexOf("__");
                if (cut > 0) { slot = page.Substring(cut + 2); page = page.Substring(0, cut); }
                Color tint = Color.white;
                float glow = 0f;
                for (int k = 0; slot != null && k + 1 < slots.Length; k += 2)
                    if ((string)slots[k] == slot && !(slots[k + 1] is Material))
                    {
                        Tint t = slots[k + 1] is Color ? new Tint((Color)slots[k + 1]) : (Tint)slots[k + 1];
                        tint = t.color;
                        glow = t.glow;
                    }
                string name = page + (tint == Color.white && glow <= 0f ? "" : "_" + ColorUtility.ToHtmlStringRGB(tint) + (glow > 0f ? "_G" + Mathf.RoundToInt(glow * 100f) : ""));
                mats[i] = ModelMat(name, ModelsDir + "/" + s.family + "/" + page + ".png", tint, glow);
            }
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterials = mats;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return go;
        }

        private static GameObject Model(Transform parent, string model, Vector3 pos, float yaw = 0f, float scale = 1f, params object[] slots)
        {
            return Model(parent, model, pos, Quaternion.Euler(0f, yaw, 0f), Vector3.one * scale, slots);
        }

        /// <summary>Gives a placed model a box to bump into, round its mesh ('fat' under 1 = a slimmer one).</summary>
        private static GameObject Solid(GameObject go, float fat = 1f)
        {
            var mf = go.GetComponent<MeshFilter>();
            if (mf == null || mf.sharedMesh == null) return go;
            var box = go.AddComponent<BoxCollider>();
            Bounds b = mf.sharedMesh.bounds;
            box.center = b.center;
            box.size = new Vector3(b.size.x * fat, b.size.y, b.size.z * fat);
            return go;
        }
    }
}
