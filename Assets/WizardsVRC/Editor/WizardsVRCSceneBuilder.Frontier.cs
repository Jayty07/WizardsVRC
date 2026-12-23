using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Dustwind's (World 2) street pieces: boomtown buildings with tall false fronts, covered boardwalk porches and
    /// shingle roofs; flat-roofed adobe houses with poking roof beams; timber-propped rock in the mines; saguaro cactus
    /// for trees; and the desert past the map's edge (sand flats, buttes, windmills, water towers) instead of the sea.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static Material TimberMat()
        {
            return PsxTexMat("FrontierTimber", new Color(0.5f, 0.36f, 0.24f), TileTexture(StreetTexDir + "/Timber.png"), 1.4f);
        }

        /// <summary>
        /// Distant buttes and mesas all round a Dustwind street, on the sand flats below it, at least about 'minHeight' tall
        /// (enough to rise over the street's own rooftops) when it's given.
        /// </summary>
        private static void DesertButtes(Transform holder, float r0, float r1, float floorY, int count, System.Random rng, Material rock, Material top, float minHeight = 0f)
        {
            float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
            for (int k = 0; k < count; k++)
            {
                float a = (k + Rr(0.1f, 0.9f)) / count * 360f;
                Vector3 p = Quaternion.Euler(0, a, 0) * new Vector3(0, 0, Rr(r0, r1));
                p.y = floorY;
                bool mesa = rng.NextDouble() < 0.5;
                float h = mesa ? Rr(18f, 30f) : Rr(28f, 45f);
                if (minHeight > 0f) h = Mathf.Max(h, minHeight * (mesa ? Rr(0.8f, 0.95f) : Rr(0.95f, 1.15f)));
                Butte(holder, p, mesa ? Rr(30f, 55f) : Rr(10f, 18f), h, rock, top, Rr(0f, 360f));
            }
        }
    }
}
