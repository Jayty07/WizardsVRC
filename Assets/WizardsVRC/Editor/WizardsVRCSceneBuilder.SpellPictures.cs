using System.IO;
using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Particles that are pictures: flames, snowflakes, leaves, notes and the rest, off one sheet (Textures/Hub/Sprites.png, drawn by
    /// Tools/blender/psxkit/sprites.py), for the spells, the charge before them and the hubs.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>The sheet's material; solid: how much of a picture is drawn as it is, the rest being light.</summary>
        private static Material MoteMat(float solid)
        {
            int s = Mathf.RoundToInt(solid * 20f);
            var shader = Shader.Find("WizardsVRC/PSX Mote");
            if (shader == null) { Debug.LogError("[WizardsVRC] Shader WizardsVRC/PSX Mote is missing; the spells give off no sparks."); return null; }
            Directory.CreateDirectory(MaterialsDir);
            string path = MaterialsDir + "/PSX_Mote_" + s + ".mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(shader);
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.shader = shader;
            mat.mainTexture = PixelTexture(SpriteSheet);
            mat.SetFloat("_Solid", s / 20f);
            EditorUtility.SetDirty(mat);
            return mat;
        }

        /// <summary>
        /// A material that is one picture off the sheet, in one colour: for particles whose picture has to change with the school of
        /// whoever casts (SpellCinematic.Recolor puts another of these on them).
        /// </summary>
        private static Material LookMat(string name, int cell, Color tint, float solid)
        {
            Material plain = MoteMat(solid);
            if (plain == null) return null;
            string path = MaterialsDir + "/" + name + ".mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(plain.shader);
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.shader = plain.shader;
            mat.mainTexture = plain.mainTexture;
            mat.mainTextureScale = Vector2.one / 16f;
            mat.mainTextureOffset = new Vector2(cell % 16, 15 - cell / 16) / 16f;
            mat.SetFloat("_Solid", solid);
            mat.SetColor("_Tint", tint);
            EditorUtility.SetDirty(mat);
            return mat;
        }

        /// <summary>Particles that are pictures (LookMat): each leaning its own way and turning a little, and none ever filling the film's picture.</summary>
        private static void PictureFx(ParticleSystem ps, float lean = 0.5f)
        {
            var main = ps.main;
            main.startRotation = new ParticleSystem.MinMaxCurve(-lean, lean);
            var rot = ps.rotationOverLifetime;
            rot.enabled = true;
            rot.z = new ParticleSystem.MinMaxCurve(-1.4f, 1.4f);
            ps.GetComponent<ParticleSystemRenderer>().maxParticleSize = 0.24f;
        }

        /// <summary>
        /// Gives particles their picture off the sheet (Textures/Hub/Sprites.png, sixteen by sixteen; which is where:
        /// Tools/blender/psxkit/sprites.py). at: the cell; frames: how many; go: 0 = through them once, 1 = any one of them, 2 = round and round.
        /// </summary>
        private static void Pictures(ParticleSystem ps, int at, int frames, int go)
        {
            var tex = ps.textureSheetAnimation;
            tex.enabled = true;
            tex.mode = ParticleSystemAnimationMode.Grid;
            tex.numTilesX = 16;
            tex.numTilesY = 16;
            tex.animation = ParticleSystemAnimationType.WholeSheet;
            if (go == 1)
            {
                tex.startFrame = new ParticleSystem.MinMaxCurve((at + 0.05f) / 256f, (at + frames - 0.05f) / 256f);
                tex.frameOverTime = new ParticleSystem.MinMaxCurve(0f);
                return;
            }
            tex.startFrame = new ParticleSystem.MinMaxCurve((at + 0.5f) / 256f);
            var run = new AnimationCurve();
            int rounds = go == 2 && frames > 1 ? 2 : 1;
            for (int r = 0; r < rounds; r++)
            {
                run.AddKey(new Keyframe(r / (float)rounds + (r > 0 ? 0.001f : 0f), 0f, 0f, 0f));
                run.AddKey(new Keyframe((r + 1) / (float)rounds, (frames - 0.52f) / 256f, 0f, 0f));
            }
            for (int i = 0; i < run.length; i++)
            {
                AnimationUtility.SetKeyLeftTangentMode(run, i, AnimationUtility.TangentMode.Linear);
                AnimationUtility.SetKeyRightTangentMode(run, i, AnimationUtility.TangentMode.Linear);
            }
            tex.frameOverTime = new ParticleSystem.MinMaxCurve(1f, run);
        }

        /// <summary>What bursts off a caster of each school (by look: the seven schools, General, Tech): cell, frames, how they go, how solid.</summary>
        private static readonly float[,] LookPictures =
        {
            { 0, 8, 2, 0.7f }, { 36, 3, 1, 0.6f }, { 84, 4, 1, 0.2f }, { 39, 4, 2, 1f }, { 126, 2, 2, 0.45f }, { 104, 4, 1, 1f }, { 64, 8, 1, 0.4f }, { 20, 2, 1, 0.6f }, { 47, 1, 1, 0.4f },
        };

        private static void BurstPictures(ParticleSystem ps, int look)
        {
            int k = Mathf.Clamp(look, 0, LookPictures.GetLength(0) - 1);
            Pictures(ps, (int)LookPictures[k, 0], (int)LookPictures[k, 1], (int)LookPictures[k, 2]);
            ps.GetComponent<ParticleSystemRenderer>().sharedMaterial = MoteMat(LookPictures[k, 3]);
        }
    }
}
