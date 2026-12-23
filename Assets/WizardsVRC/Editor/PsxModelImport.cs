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
            if (!Ours) return;
            var t = (TextureImporter)assetImporter;
            t.filterMode = FilterMode.Point;
            t.mipmapEnabled = false;
            t.textureCompression = TextureImporterCompression.Uncompressed;
            t.npotScale = TextureImporterNPOTScale.None;
            t.wrapMode = TextureWrapMode.Clamp;
            t.sRGBTexture = true;
        }

        private void OnPreprocessModel()
        {
            if (!Ours) return;
            var m = (ModelImporter)assetImporter;
            m.importNormals = ModelImporterNormals.Import;
            m.importAnimation = false;
            // People, monsters and summoned creatures are rigged; everything else only stands there.
            bool rigged = assetPath.Contains("/People/") || assetPath.Contains("/Monsters/") || assetPath.Contains("/Summons/") || assetPath.Contains("/StormProfessor/");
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
