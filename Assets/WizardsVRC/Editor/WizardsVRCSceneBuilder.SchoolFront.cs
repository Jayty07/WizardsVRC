using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The front of a school's hall: a stepped porch, two columns carrying a school-coloured entablature and a stone gable
    /// with the school's symbol, framed and silled windows, wall lanterns, carved bands along the base and under the
    /// eaves, and the school's banners on the front and both side walls. No lettering; the symbol and colours say which
    /// school it is. Built round HubBuilding's facade ('face' is the middle of the front wall at the ground).
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static void SchoolFront(Transform root, ZoneGrid g, ZoneLandmark l, int s, Vector3 face, Vector3 front, float across, float hallH,
            Material wall, Material gold, Material bright)
        {
            string sn = SchoolLabels[s];
            Color col = SchoolColors[s];
            Vector3 side = Vector3.Cross(Vector3.up, front);
            Quaternion rot = Quaternion.LookRotation(front);
            Vector3 up = Vector3.up;
            const float doorH = 5.2f;
            float gapW = doorH * 0.7f + 0.6f;
            Material trim = PsxTexMat("SchoolTrim" + sn, Color.Lerp(new Color(0.86f, 0.82f, 0.78f), col, 0.3f), TileTexture(TerrainTexDir + "/StoneWall.png"), 1.6f);
            Material band = PsxTexMat("SchoolBand" + sn, Color.Lerp(col, Color.black, 0.25f), TileTexture(StreetTexDir + "/RoofTiles.png"), 1.6f);
            Material banner = ClassMat("ClassBanner" + sn, "Banner" + sn + ".png", Vector2.one, 0.5f);
            Material symbol = PMat("SchoolSymbol" + sn, Color.white, 1f, new Color(0.25f, 0.25f, 0.25f));
            Texture2D glyph = TileTexture(TexturesDir + "/CastGlyph" + sn + ".png");
            if (glyph != null) symbol.mainTexture = glyph;
            symbol.mainTextureScale = Vector2.one;
            symbol.SetFloat("_WorldUV", 0f);
            symbol.SetFloat("_Affine", 0.05f);
            symbol.SetFloat("_Cutoff", 0.5f);
            symbol.renderQueue = (int)UnityEngine.Rendering.RenderQueue.AlphaTest;

            // The porch: steps, two pillars twisted like rope, a gable with the school's symbol in a gold ring, a stone in its
            // colour at the peak (Models/Castle/HallPorch; the windows, buttresses and eaves are HubBuilding's).
            Model(root, "Castle/HallPorch", face, rot, Vector3.one, "Stone", trim, "Gold", gold, "Wall", wall, "Roof", band, "Symbol", symbol, "Glass", new Tint(col, 0.4f));
            foreach (float sg in new[] { -1f, 1f }) TrunkCollider(root, face + front * 1f + side * (sg * 2.95f), 0.42f, 6f);
            float bx = Mathf.Min(gapW / 2f + 3.3f, across / 2f - 2.3f);
            foreach (float sg in new[] { -1f, 1f })
                OutsideBanner(root, face + front * 0.1f + side * (sg * bx) + up * 3.6f, front, banner, gold);
            Vector3 c, f2;
            float a2, depth;
            BuildingFrame(g, l, HallAspect, out c, out f2, out a2, out depth);
            foreach (float sg in new[] { -1f, 1f })
            {
                Vector3 outward = side * sg;
                OutsideBanner(root, c + outward * (across / 2f + 0.1f) + up * 5.2f, outward, banner, gold);
            }
        }

        /// <summary>A school's banner hung on a wall that faces 'outward', 'center' its middle: its picture on waving cloth, on a gold rod.</summary>
        private static void OutsideBanner(Transform root, Vector3 center, Vector3 outward, Material banner, Material gold)
        {
            Model(root, "Castle/BannerPicture", center + Vector3.up * 1.6f, Quaternion.LookRotation(outward), Vector3.one, "Cloth", banner);
        }

    }
}
