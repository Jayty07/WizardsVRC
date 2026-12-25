using System.IO;
using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Midnight Express (Lonesome Bend's secret boss, see WizardsVRCSceneBuilder.Secret.cs): the station bell you ring
    /// to call it, and its arena, a duel ring on an open flatbed car between a ghostly engine and a lit passenger car, the
    /// desert streaming past below (scenery on looping native animation clips, so it costs nothing in Udon).
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static Transform StationBell(Transform dock)
        {
            Model(dock, "Sight/BellFrame", new Vector3(0, 0, 0.8f), Quaternion.identity, Vector3.one * 1.25f, "Roof", PsxTexMat("ShopShingles", new Color(0.45f, 0.3f, 0.22f), TileTexture(StreetTexDir + "/Shingles.png"), 2.6f));
            foreach (float s in new[] { -1f, 1f }) TrunkCollider(dock, new Vector3(s * 1.4f, 0, 0.8f), 0.18f, 3.6f);
            var bell = Child(dock, "StationBell", new Vector3(0, 3.4f, 0.8f));
            Model(bell, "Sight/StationBell", Vector3.zero, 0f, 1.25f);
            var hit = bell.gameObject.AddComponent<BoxCollider>();
            hit.center = new Vector3(0, -1.2f, 0);
            hit.size = new Vector3(2f, 3.2f, 1.6f);
            return bell;
        }

        /// <summary>
        /// The ghost train arena: an open flatbed car (its deck at 1.2 m, the duel ring in the middle) with rails round it,
        /// the engine ahead and a passenger car behind, all pale and glowing, and the dusk desert rushing past below.
        /// Returns where you arrive (the back of the flatbed, facing the ring), like the sunken platform.
        /// </summary>
        private static Transform GhostTrainArena(Transform root)
        {
            var planks = PsxTexMat("GhostPlanks", new Color(0.42f, 0.5f, 0.52f), TileTexture(TerrainTexDir + "/WoodPlanks.png"), 2.4f);
            var ghostWood = PsxTexMat("GhostWood", new Color(0.35f, 0.5f, 0.5f), TileTexture(StreetTexDir + "/Timber.png"), 1.4f);
            var ghostIron = PMat("GhostIron", new Color(0.22f, 0.36f, 0.36f), 1f, new Color(0.05f, 0.14f, 0.13f));
            Color paleIron = new Color(0.3f, 0.5f, 0.5f), paleTrim = new Color(0.62f, 1f, 0.92f);
            var ghostGlow = new Tint(new Color(0.7f, 1f, 0.95f), 0.9f);
            var sand = PsxTexMat("DuskSand", new Color(0.46f, 0.36f, 0.42f), TileTexture(TerrainTexDir + "/DesertSand.png"), 6f);
            var rock = PsxTexMat("DuskRock", new Color(0.5f, 0.32f, 0.36f), TileTexture(TerrainTexDir + "/RedRock.png"), 4f);
            var cactus = PsxTexMat("DuskCactus", new Color(0.22f, 0.32f, 0.3f), TileTexture(StreetTexDir + "/Cactus.png"), 1.4f);
            const float W = 26f, D = 38f, deck = 1.2f;

            // ---- the flatbed: deck, rails round it (solid, nobody falls off), bogies under it
            // (Models/Place/Flatbed: boards, an iron frame, stake sides, brake wheels, freight lashed at the corners.)
            SolidMesh(Model(root, "Place/Flatbed", Vector3.zero, Quaternion.identity, Vector3.one, "Floor", planks, "Wall", ghostWood, "Glow", ghostGlow));
            SolidBox(root, "Flatbed", new Vector3(0, deck / 2f, 0), new Vector3(W, deck, D), Quaternion.identity);
            foreach (float s in new[] { -1f, 1f })
            {
                SolidBox(root, "FlatbedRail", new Vector3(s * (W / 2f - 0.15f), deck + 1.6f, 0), new Vector3(0.4f, 3.2f, D), Quaternion.identity);
                SolidBox(root, "FlatbedEnd", new Vector3(0, deck + 1.6f, s * (D / 2f - 0.15f)), new Vector3(W, 3.2f, 0.4f), Quaternion.identity);
                foreach (float t in new[] { -1f, 1f })
                    for (int k = 0; k < 2; k++)
                        Model(root, "Sight/TrainWheel", new Vector3(s * (W / 2f - 3f), -1.4f, t * (D / 2f - 4f) + (k - 0.5f) * 2.6f), 0f, 1f, "Paint", paleIron, "Trim", paleTrim);
            }
            // Lanterns on the rail posts at the corners.
            foreach (float s in new[] { -1f, 1f })
                foreach (float t in new[] { -1f, 1f })
                {
                    Model(root, "Room/PostLantern", new Vector3(s * (W / 2f - 0.15f), deck + 1.1f, t * (D / 2f - 2f)), 0f, 0.7f, "Glow", ghostGlow);
                    PointLight(root, new Vector3(s * (W / 2f - 1.5f), deck + 3f, t * (D / 2f - 3f)), new Color(0.55f, 1f, 0.9f), 16f, 1.2f);
                }

            // ---- the passenger car behind and the engine ahead (out of reach past the rails)
            Vector3 car = new Vector3(0, 0, -D / 2f - 14f);
            Model(root, "Sight/PassengerCar", car, 0f, 1f, "Paint", new Color(0.4f, 0.58f, 0.58f), "Trim", paleTrim, "Glow", ghostGlow);
            var engine = LocomotiveShape(root, Quaternion.identity, paleIron, paleTrim, ghostGlow, 7.5f);
            engine.transform.localPosition = new Vector3(0, -0.4f, D / 2f + 14f);
            engine.transform.localScale = Vector3.one * 2.4f;
            Motes(root, "EngineSteam", new Vector3(0, 10f, D / 2f + 19f), new Vector3(2f, 1f, 2f), new Color(0.75f, 1f, 0.95f), 14f, 2f, 4f,
                new Vector2(1.2f, 3f), new Vector3(0, 2.5f, -6f), new Vector3(0.6f, 0.6f, 0.6f), 0f);
            foreach (float zz in new[] { -D / 2f - 1.2f, D / 2f + 1.2f })
                Model(root, "Sight/CouplingBar", new Vector3(0, deck - 0.3f, zz), 0f, 1f, "Paint", paleIron);

            // ---- below: the track and the dusk desert, with scenery streaming past
            const float floorY = -3f;
            TrainGround(root, floorY, sand);
            const float span = 300f, seconds = 16f;
            for (int copy = 0; copy < 2; copy++)
            {
                var strip = Child(root, "Scenery" + copy, new Vector3(0, floorY, copy * span));
                TrainLine(strip, sand, new Color(0.46f, 0.6f, 0.62f), new Color(0.3f, 0.3f, 0.34f), new Color(0.4f, 0.34f, 0.4f));
                var rng = new System.Random(4401);   // both copies the same, so the loop is seamless
                float Rr(float a, float b) => a + (float)rng.NextDouble() * (b - a);
                for (int k = 0; k < 46; k++)
                {
                    float side = rng.NextDouble() < 0.5 ? -1f : 1f;
                    Vector3 at = new Vector3(side * Rr(24f, 150f), 0, Rr(-span / 2f, span / 2f));
                    double roll = rng.NextDouble();
                    if (roll < 0.45) Saguaro(strip, at, Rr(1.2f, 2.2f), (float)rng.NextDouble(), cactus, false);
                    else if (roll < 0.75) Butte(strip, at, Rr(5f, 12f), Rr(4f, 12f), rock, sand, Rr(0f, 360f));
                    else Model(strip, "Far/Rock" + k % 2, at + new Vector3(0, 0.4f, 0), Quaternion.Euler(0, Rr(0, 360f), 0), new Vector3(Rr(2.4f, 4.4f), Rr(1.8f, 3.2f), Rr(2.4f, 4.4f)), "Rock", rock);
                }
                // Telegraph poles beside the track, every 30 m.
                for (float zz = -span / 2f; zz < span / 2f; zz += 30f)
                {
                    Model(strip, "Sight/TelegraphPole", new Vector3(18f, 0, zz), 0f, 1f, "Glow", ghostGlow);
                }
                foreach (var t in strip.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = false;
                LoopAnimator(strip.gameObject, ScrollClip("GhostTrainScenery" + copy, copy * span, span, seconds), AnimatorCullingMode.AlwaysAnimate);
            }
            Motes(root, "BlowingDust", new Vector3(0, 2f, 20f), new Vector3(60f, 3f, 10f), new Color(0.5f, 0.57f, 0.72f), 18f, 2f, 3f,
                new Vector2(0.2f, 0.6f), new Vector3(0, 0.2f, -18f), new Vector3(1f, 0.4f, 1f), 0f);
            PointLight(root, new Vector3(0, 14f, 0), new Color(0.6f, 0.55f, 0.85f), 60f, 1.3f);

            // ---- midnight: stars, and a moon low over the line behind the engine (the sky itself: WizardsVRCSceneBuilder.Sky.cs)
            var stars = new GameObject("MidnightStars");
            stars.transform.SetParent(root, false);
            stars.transform.localScale = Vector3.one * 7f;
            stars.AddComponent<MeshFilter>().sharedMesh = StarShellMesh();
            var shine = stars.AddComponent<MeshRenderer>();
            shine.sharedMaterial = UnlitMat("MidnightStar", new Color(0.8f, 0.86f, 1f));
            shine.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            Model(root, "Place/Moon", new Vector3(40f, 46f, 104f), Quaternion.LookRotation(new Vector3(-40f, -46f, -104f)), Vector3.one * 0.72f, "Charm", new Tint(new Color(0.86f, 0.93f, 1f), 0.45f));

            Transform arrival = Child(root, "TrainArrival", new Vector3(0, deck + 0.1f, -13f));
            arrival.localRotation = Quaternion.identity;
            return arrival;
        }

        /// <summary>A looping clip sliding its object back along z by 'span' metres over 'seconds' (saved under the float clips).</summary>
        private static AnimationClip ScrollClip(string name, float z0, float span, float seconds)
        {
            Directory.CreateDirectory(FloatAnimDir);
            string path = FloatAnimDir + "/" + name + ".anim";
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            bool fresh = clip == null;
            if (fresh) clip = new AnimationClip();
            clip.ClearCurves();
            clip.name = name;
            SetLooping(clip);
            SetTransformCurve(clip, "", "m_LocalPosition.x", AnimationCurve.Constant(0f, seconds, 0f));
            SetTransformCurve(clip, "", "m_LocalPosition.y", AnimationCurve.Constant(0f, seconds, -3f));
            SetTransformCurve(clip, "", "m_LocalPosition.z", AnimationCurve.Linear(0f, z0, seconds, z0 - span));
            if (fresh) AssetDatabase.CreateAsset(clip, path);
            else EditorUtility.SetDirty(clip);
            return clip;
        }
    }
}
