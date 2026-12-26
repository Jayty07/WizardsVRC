using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Import settings for character models under Assets/WizardsVRC/Models (made by Tools/psx_model/psxify.py):
    ///   - textures: point filtered (hard texels, as the PlayStation drew them), no mipmaps, uncompressed (the 15-bit
    ///     palette is baked in; compression would smear it), no resizing;
    ///   - models: normals as stored in the file (crease-angle normals the tool wrote), no animation imported (the file
    ///     has none), the rig as Generic (the scene builder drives an NPC's bones itself, with the built bodies' clips
    ///     carried over: WizardsVRCSceneBuilder.NpcModels.cs), and the material taken
    ///     from the file so the model shows its texture when dropped in a scene.
    /// Only on the first import: change any setting by hand afterwards and it stays.
    /// </summary>
    public class PsxModelImport : AssetPostprocessor
    {
        private const string Folder = "Assets/WizardsVRC/Models/";

        private bool Ours { get { return assetPath.Replace('\\', '/').StartsWith(Folder) && assetImporter.importSettingsMissing; } }

        private void OnPreprocessTexture()
        {
            if (Ours) Set((TextureImporter)assetImporter);
        }

        private void OnPreprocessModel()
        {
            if (Ours) Set((ModelImporter)assetImporter, assetPath);
        }

        /// <summary>
        /// Puts right whatever Unity took in by itself, with its own settings (blurred textures, scenery that can't be merged): a
        /// project opened for the first time may import its models before this script has been compiled. Every rebuild starts with
        /// it; it only touches files that still have Unity's settings, so it does nothing the next time.
        /// </summary>
        public static int Repair()
        {
            var again = new System.Collections.Generic.List<string>();
            foreach (string guid in AssetDatabase.FindAssets("", new[] { Folder.TrimEnd('/') }))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                var importer = AssetImporter.GetAtPath(path);
                var t = importer as TextureImporter;
                var m = importer as ModelImporter;
                if (t != null && t.mipmapEnabled && t.filterMode != FilterMode.Point) Set(t);
                else if (m != null && m.importAnimation && m.importBlendShapes) Set(m, path);
                else continue;
                EditorUtility.SetDirty(importer);
                again.Add(path);
            }
            if (again.Count == 0) return 0;
            AssetDatabase.StartAssetEditing();
            try
            {
                foreach (string path in again)
                {
                    AssetDatabase.WriteImportSettingsIfDirty(path);
                    AssetDatabase.ImportAsset(path);
                }
            }
            finally { AssetDatabase.StopAssetEditing(); }
            Debug.Log("[WizardsVRC] " + again.Count + " models and textures had been imported with Unity's own settings; they have ours now.");
            return again.Count;
        }

        private static void Set(TextureImporter t)
        {
            t.filterMode = FilterMode.Point;
            t.mipmapEnabled = false;
            t.textureCompression = TextureImporterCompression.Uncompressed;
            t.npotScale = TextureImporterNPOTScale.None;
            t.wrapMode = TextureWrapMode.Clamp;
            t.sRGBTexture = true;
        }

        private static void Set(ModelImporter m, string assetPath)
        {
            m.importNormals = ModelImporterNormals.Import;
            m.importAnimation = false;
            // People, monsters and summoned creatures are rigged; everything else only stands there.
            bool rigged = assetPath.Contains("/People/") || assetPath.Contains("/Monsters/") || assetPath.Contains("/Summons/") || assetPath.Contains("/Spells/") || assetPath.Contains("/StormProfessor/");
            m.animationType = rigged ? ModelImporterAnimationType.Generic : ModelImporterAnimationType.None;
            if (rigged) m.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
            m.importTangents = ModelImporterTangents.None;
            m.importBlendShapes = m.importCameras = m.importLights = false;
            m.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
            m.meshCompression = ModelImporterMeshCompression.Off;
            m.isReadable = !rigged;   // (scenery is merged into bigger meshes at the end of a rebuild)
        }
    }
}
