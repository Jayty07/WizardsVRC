using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The people you talk to: the Headmaster, the seven professors and every street NPC, each with their own design, built
    /// in the game's PS1 style from the same low-poly shapes as everything else.
    ///
    /// Every NPC is a jointed body (Model > Hips > Spine > Neck/Head and both arms, each with an elbow), so it can move:
    /// an Animator plays a slow idle (breathing, looking about, shifting its weight; one of three so neighbours don't move
    /// in step, a floating one for ghosts, and a slouched one: hunched, head thrust forward) and a "Talk" gesture (a nod and
    /// an open hand) when you click it.
    /// Some professors are other peoples (NpcSpecies): a Draconian, a minotaur, a kobold from Bigdig and a unicorn, each with
    /// its own head (snout or muzzle, horns, ears or frills, crest or mane) and a tail (and wings) on the same jointed body.
    /// A design (<see cref="NpcLook"/>) sets build and height, skin, hair and beard, face, outfit (robe, dress, coat, vest,
    /// overalls, tunic, armour, or bark for a tree spirit), extras (cape, star mantle, apron, sash, scarf, collar, fur
    /// trim, badge, satchel, spectacles, goggles, stone shoulders), a hat (20-odd kinds) and what it carries in each hand.
    /// The looks themselves are in WizardsVRCSceneBuilder.NpcLooks.cs. The model faces its local -Z, like the old one.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string NpcDir = "Assets/WizardsVRC/Generated/Npcs";

        private enum NpcBuild { Average, Slim, Stout, Tall, Small, Elder, Hulking }
        private enum NpcOutfit { Robe, Dress, Coat, Vest, Overalls, Tunic, Armor, Bark }
        private enum NpcHair { Bald, Short, Long, Bun, Ponytail, Wild, Braids }
        private enum NpcBeard { None, Long, Short, Mustache, Handlebar, Sideburns }
        private enum NpcHat
        {
            None, Pointed, Crooked, StarHat, Hood, FlatCap, Cowboy, TopHat, Bowler, Helmet, PlumedHelmet, Kerchief, Circlet, Ranger,
            Conductor, MinerLamp, Bonnet, FurCap, Turban, Laurel, FlowerCrown, Captain, Veil, Straw, Leaves,
        }
        private enum NpcItem
        {
            None, Staff, StarStaff, FlameRod, IceStaff, SparkRod, VineStaff, SkullCane, BalanceStaff, OpenBook, Halberd, Flag, Pitchfork,
            Pickaxe, Cane, Book, Ledger, Lantern, SignalLamp, Hammer, Tongs, Wrench, Keys, Scroll, Telescope, Trowel, Mug, Candle, Lasso,
            Net, Pan, Quill, Wand,
        }

        /// <summary>What a character is: people, or (for some professors) another of the world's peoples.</summary>
        private enum NpcSpecies { Human, Draconian, Minotaur, Kobold, Unicorn, Lizard, Tortoise }

        private class NpcLook
        {
            public NpcSpecies species = NpcSpecies.Human;
            public int reptile;                            // a Lizard's kind: 0 iguana, 1 gecko, 2 frilled, 3 horned, 4 crocodile
            public Color belly = new Color(-1f, 0f, 0f);   // snout, muzzle and belly (r < 0 = the skin, lightened)
            public Color horn = new Color(0.92f, 0.86f, 0.7f);
            public Color mane2 = new Color(-1f, 0f, 0f);   // a unicorn's second mane colour (r < 0 = the hair)
            public float stand;                            // height of a crate it stands on (a kobold, to look you in the eye)
            public float coatLength = 1f;                  // a coat's tails: 1 = to the knee, more = longer (trimmed in gold)
            public NpcBuild build = NpcBuild.Average;
            public float height = 1f;
            public bool feminine;
            public bool curvy;                             // an hourglass figure: a full bust, a cinched waist, round hips
            public Color skin = new Color(0.93f, 0.76f, 0.6f);
            public Color hair = new Color(0.38f, 0.24f, 0.14f);
            public Color beardColor = new Color(-1f, 0f, 0f);   // r < 0 = same as the hair
            public Color eyes = new Color(0.08f, 0.06f, 0.08f);
            public bool glowEyes;
            public NpcHair hairStyle = NpcHair.Short;
            public NpcBeard beard = NpcBeard.None;
            public float brows;   // tilt in degrees: + stern, - kind
            public NpcOutfit outfit = NpcOutfit.Robe;
            public Color main = new Color(0.3f, 0.3f, 0.5f);
            public Color second = new Color(0.85f, 0.8f, 0.7f);
            public Color trim = new Color(0.85f, 0.7f, 0.3f);
            public Color extra = new Color(0.55f, 0.35f, 0.2f);   // cape, apron, sash, scarf
            public bool cape, starMantle, apron, sash, scarf, highCollar, furTrim, badge, satchel, spectacles, goggles, gloves, epaulettes, stony;
            public NpcHat hat = NpcHat.None;
            public Color hatColor = new Color(0.2f, 0.2f, 0.35f);
            public float hatScale = 1f;
            public NpcItem right = NpcItem.None, left = NpcItem.None;
            public Color gem = new Color(0.6f, 0.85f, 1f);
            public bool ghost;
            public int idle = -1;   // -1 = picked from the name
            // A body from a model file in place of the built one (WizardsVRCSceneBuilder.NpcModels.cs): the FBX's path, how
            // tall it stands (metres). The rest of the look still says how it stands and moves (stand, idle) but is not built.
            public string modelPath;
            public float modelHeight = 1f;
        }

        // Skin and hair colours the looks pick from.
        private static readonly Color SkinFair = new Color(0.95f, 0.8f, 0.66f), SkinLight = new Color(0.88f, 0.69f, 0.52f),
                                      SkinTan = new Color(0.74f, 0.53f, 0.37f), SkinBrown = new Color(0.56f, 0.38f, 0.25f),
                                      SkinDeep = new Color(0.4f, 0.27f, 0.18f), SkinPale = new Color(0.84f, 0.84f, 0.82f);
        private static readonly Color HairWhite = new Color(0.92f, 0.92f, 0.95f), HairGrey = new Color(0.6f, 0.6f, 0.64f),
                                      HairBlack = new Color(0.12f, 0.1f, 0.1f), HairBrown = new Color(0.38f, 0.24f, 0.14f),
                                      HairAuburn = new Color(0.58f, 0.24f, 0.12f), HairBlonde = new Color(0.9f, 0.76f, 0.42f),
                                      HairRed = new Color(0.82f, 0.3f, 0.1f);

        private static readonly Dictionary<string, RuntimeAnimatorController> _npcControllers = new Dictionary<string, RuntimeAnimatorController>();

        /// <summary>Called at the start of a rebuild: the NPC animation assets are made fresh.</summary>
        private static void ResetNpcModels()
        {
            _npcControllers.Clear();
            _wingMesh = null;
            ResetCutscenes();   // the bodies' register and the stand-ins made from it (WizardsVRCSceneBuilder.Cutscenes.cs)
            if (AssetDatabase.IsValidFolder(NpcDir)) AssetDatabase.DeleteAsset(NpcDir);
        }

        // ================================================================== small helpers

        private static Material NpcMat(NpcLook L, string part, Color c, float glow = 0f)
        {
            if (L.ghost)
            {
                c = Color.Lerp(c, new Color(0.62f, 0.92f, 0.88f), 0.55f);
                glow = Mathf.Max(glow, 0.35f);
            }
            string key = "Npc" + part + "_" + ColorUtility.ToHtmlStringRGB(c) + (glow > 0f ? "_G" + Mathf.RoundToInt(glow * 100f) : "");
            return PMat(key, c, 1f, glow > 0f ? c * glow : default(Color));
        }

        private static GameObject NP(Transform parent, string name, Mesh mesh, Vector3 pos, Vector3 scale, Material mat, Vector3 euler = default(Vector3))
        {
            var go = Shape(parent, name, mesh, pos, scale, mat, false, Quaternion.Euler(euler));
            go.isStatic = false;
            return go;
        }

        private static GameObject NBox(Transform parent, string name, Vector3 pos, Vector3 scale, Material mat, Vector3 euler = default(Vector3))
        {
            var go = Deco(parent, PrimitiveType.Cube, name, pos, scale, mat, Quaternion.Euler(euler), false);
            go.isStatic = false;
            go.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return go;
        }

        private static Transform Pivot(Transform parent, string name, Vector3 pos, Vector3 euler = default(Vector3))
        {
            var t = Child(parent, name, pos);
            t.localRotation = Quaternion.Euler(euler);
            t.gameObject.isStatic = false;
            return t;
        }

        private struct NpcShape { public float scale, w, d, sh, head, arm; }

        private static NpcShape ShapeOf(NpcLook L)
        {
            var b = new NpcShape { scale = 1f, w = 0.52f, d = 0.36f, sh = 0.3f, head = 1f, arm = 1f };
            switch (L.build)
            {
                case NpcBuild.Slim: b.w = 0.44f; b.d = 0.32f; b.sh = 0.26f; break;
                case NpcBuild.Stout: b.w = 0.66f; b.d = 0.5f; b.sh = 0.34f; break;
                case NpcBuild.Tall: b.w = 0.46f; b.d = 0.33f; b.sh = 0.28f; b.scale = 1.08f; break;
                case NpcBuild.Small: b.w = 0.46f; b.d = 0.34f; b.sh = 0.26f; b.head = 1.2f; b.scale = 0.7f; break;
                case NpcBuild.Elder: b.w = 0.5f; b.d = 0.36f; b.sh = 0.29f; b.scale = 0.96f; break;
                case NpcBuild.Hulking: b.w = 0.78f; b.d = 0.52f; b.sh = 0.44f; b.scale = 1.08f; b.arm = 1.35f; break;
            }
            if (L.feminine) { b.w *= 0.93f; b.sh *= 0.95f; }
            b.scale *= L.height;
            return b;
        }

        private static bool LongItem(NpcItem i)
        {
            return i == NpcItem.Staff || i == NpcItem.StarStaff || i == NpcItem.IceStaff || i == NpcItem.VineStaff || i == NpcItem.BalanceStaff ||
                   i == NpcItem.Halberd || i == NpcItem.Flag || i == NpcItem.Pitchfork;
        }

        private static bool HeldInFront(NpcItem i)
        {
            return i == NpcItem.Book || i == NpcItem.Ledger || i == NpcItem.OpenBook || i == NpcItem.Mug || i == NpcItem.Candle || i == NpcItem.Scroll ||
                   i == NpcItem.Telescope || i == NpcItem.Pan || i == NpcItem.Quill || i == NpcItem.Wand || i == NpcItem.FlameRod || i == NpcItem.SparkRod;
        }

        // ================================================================== the model

        /// <summary>
        /// Builds an NPC from its look, facing local -Z at pos: the jointed model, its name and hint tags above its head and a
        /// click box. 'top' is how tall it stands (hat included), 'faceY' the height of its face, both in its parent's space.
        /// The body is registered under its title, so story scenes can cast it (WizardsVRCSceneBuilder.Cutscenes.cs).
        /// 'standIn': a copy for those scenes to bring on somewhere else: no tags, no click box, not registered.
        /// </summary>
        private static Transform NpcModel(Transform parent, string name, Vector3 pos, float yaw, NpcLook L, string title, string hint, out float top, out float faceY,
            bool standIn = false)
        {
            var root = Child(parent, name, pos);
            root.localRotation = Quaternion.Euler(0, yaw, 0);
            NpcShape B = ShapeOf(L);
            var model = Pivot(root, "Model", Vector3.zero);
            model.localScale = Vector3.one * B.scale;
            if (L.ghost) model.localPosition = new Vector3(0, 0.15f, 0);
            if (L.stand > 0f)
            {
                // A sturdy crate with brass corners to stand on.
                var crateWood = NpcMat(L, "Crate", new Color(0.5f, 0.33f, 0.18f));
                var brass = NpcMat(L, "Brass", new Color(0.78f, 0.6f, 0.3f));
                NBox(root, "Crate", new Vector3(0, L.stand / 2f, 0), new Vector3(0.9f, L.stand, 0.7f), crateWood);
                foreach (float y in new[] { 0.06f, L.stand - 0.06f })
                    NBox(root, "CrateBand", new Vector3(0, y, 0), new Vector3(0.92f, 0.05f, 0.72f), brass);
                model.localPosition = new Vector3(0, L.stand, 0);
            }

            // A body from a model file replaces everything built below (if the file can't be had, the built one is used).
            float modelTall, modelFace;
            if (!string.IsNullOrEmpty(L.modelPath) && ImportedNpcBody(model, L, name, out modelTall, out modelFace))
            {
                top = L.stand + modelTall;
                faceY = L.stand + modelFace;
                return FinishNpc(root, name, title, hint, top, faceY, L, standIn, 1.1f, 1.1f);
            }

            var skin = NpcMat(L, "Skin", L.stony ? new Color(0.5f, 0.48f, 0.46f) : L.skin);
            var main = NpcMat(L, "Main", L.main);
            var second = NpcMat(L, "Second", L.second);
            var trim = NpcMat(L, "Trim", L.trim);
            var extra = NpcMat(L, "Extra", L.extra);
            var hairMat = NpcMat(L, "Hair", L.hair);
            var beardMat = NpcMat(L, "Hair", L.beardColor.r < 0f ? L.hair : L.beardColor);
            var dark = NpcMat(L, "Dark", new Color(0.16f, 0.12f, 0.1f));
            var leather = NpcMat(L, "Leather", new Color(0.36f, 0.22f, 0.12f));
            var metal = NpcMat(L, "Metal", new Color(0.62f, 0.64f, 0.68f));
            var gold = NpcMat(L, "Gold", new Color(0.95f, 0.78f, 0.3f), 0.15f);
            var hands = L.gloves ? leather : skin;
            float w = B.w, d = B.d;

            // ---- hips and legs (or a skirt down to the ground)
            var hips = Pivot(model, "Hips", new Vector3(0, 1.05f, 0));
            bool skirt = L.outfit == NpcOutfit.Robe || L.outfit == NpcOutfit.Dress || L.outfit == NpcOutfit.Bark;
            if (L.ghost)
            {
                // No feet: the figure trails away into a wisp.
                NP(hips, "GhostWisp", ConeMesh(), new Vector3(0, -0.5f, 0), new Vector3(w * 1.6f, 1.05f, d * 2.1f), main, new Vector3(180f, 0, 0));
                NP(hips, "GhostWispTail", ConeMesh(), new Vector3(0, -1.05f, 0.08f), new Vector3(w * 0.5f, 0.3f, d * 0.6f), main, new Vector3(160f, 0, 0));
            }
            else if (skirt)
            {
                float flare = L.outfit == NpcOutfit.Dress ? 1.75f : 1.95f;
                Material lower = L.outfit == NpcOutfit.Bark ? skin : main;
                Flare(hips, "Skirt", w, d, new Vector2(w * flare, d * 2.5f), 0.05f, -1.02f, lower);
                if (L.outfit != NpcOutfit.Bark)
                    NP(hips, "Hem", CylMesh(), new Vector3(0, -1.0f, 0), new Vector3(w * flare * 1.01f, 0.035f, d * 2.52f), L.furTrim ? NpcMat(L, "Fur", new Color(0.93f, 0.93f, 0.95f)) : trim);
                if (L.outfit == NpcOutfit.Bark)
                    for (int k = 0; k < 5; k++)   // roots spreading over the ground
                        NP(hips, "Root" + k, ConeMesh(), new Vector3(Mathf.Sin(k * 1.257f) * w * 0.9f, -0.98f, Mathf.Cos(k * 1.257f) * d * 1.1f),
                           new Vector3(0.14f, 0.5f, 0.14f), skin, new Vector3(80f, k * 72f, 0));
                else
                    foreach (float x in new[] { -0.12f, 0.12f })
                        NP(hips, "Foot", BlobMesh(), new Vector3(x, -1.02f, -d * 1.12f), new Vector3(0.18f, 0.11f, 0.24f), dark);
            }
            else
            {
                Material legs = L.outfit == NpcOutfit.Overalls ? main : (L.outfit == NpcOutfit.Armor ? metal : NpcMat(L, "Trousers", Color.Lerp(L.second, new Color(0.2f, 0.18f, 0.16f), 0.65f)));
                foreach (float x in new[] { -0.13f, 0.13f })
                {
                    NP(hips, "Leg", CylMesh(), new Vector3(x, -0.5f, 0), new Vector3(0.21f, 0.5f, 0.23f), legs);
                    if (L.species == NpcSpecies.Draconian)
                    {
                        // Bare clawed feet.
                        NP(hips, "Foot", BlobMesh(), new Vector3(x, -0.99f, -0.1f), new Vector3(0.24f, 0.13f, 0.38f), skin);
                        for (int k = -1; k <= 1; k++)
                            Spike(hips, "ToeClaw", new Vector3(x * 1.1f + k * 0.065f, -1.0f, -0.27f), new Vector3(k * 0.25f, -0.2f, -1f), 0.11f, 0.045f, NpcMat(L, "Horn", L.horn));
                        Spike(hips, "HeelSpur", new Vector3(x, -0.97f, 0.06f), new Vector3(0, -0.3f, 1f), 0.08f, 0.04f, NpcMat(L, "Horn", L.horn));
                    }
                    else NP(hips, "Boot", BlobMesh(), new Vector3(x, -0.98f, -0.05f), new Vector3(0.25f, 0.17f, 0.36f), L.outfit == NpcOutfit.Armor ? metal : leather);
                }
                if (L.outfit == NpcOutfit.Coat)
                {
                    float tailBottom = 0.05f - 0.75f * L.coatLength;
                    Flare(hips, "CoatTails", w, d, new Vector2(w * 1.55f, d * 1.9f), 0.05f, tailBottom, main);
                    if (L.coatLength > 1f)
                    {
                        // A long coat: open down the front, edged and hemmed in gold. The edges lie on the coat's front,
                        // which leans out from the waist (the flare's front point) to the hem.
                        float hgt = 0.05f - tailBottom, zTop = -d * 1.05f / 2f, zBot = -d * 1.9f / 2f;
                        float lean = Mathf.Atan2(zTop - zBot, hgt) * Mathf.Rad2Deg, len = Mathf.Sqrt(hgt * hgt + (zTop - zBot) * (zTop - zBot));
                        foreach (float x in new[] { -1f, 1f })
                            NBox(hips, "CoatEdge", new Vector3(x * w * 0.07f, (0.05f + tailBottom) / 2f, (zTop + zBot) / 2f * 0.97f - 0.012f),
                                new Vector3(0.045f, len, 0.02f), trim, new Vector3(lean, 0, 0));
                        NP(hips, "CoatHem", CylMesh(), new Vector3(0, tailBottom + 0.02f, 0), new Vector3(w * 1.57f, 0.03f, d * 1.92f), trim);
                    }
                }
                if (L.outfit == NpcOutfit.Tunic) Flare(hips, "TunicSkirt", w, d, new Vector2(w * 1.4f, d * 1.75f), 0.05f, -0.425f, main);
                if (L.outfit == NpcOutfit.Armor)
                {
                    Flare(hips, "Tassets", w, d, new Vector2(w * 1.5f, d * 1.8f), 0.05f, -0.49f, metal);
                    NBox(hips, "Tabard", new Vector3(0, -0.28f, -d * 0.82f), new Vector3(w * 0.55f, 0.62f, 0.03f), main);
                }
            }

            // ---- torso
            var spine = Pivot(hips, "Spine", Vector3.zero, L.build == NpcBuild.Elder ? new Vector3(-11f, 0, 0) : Vector3.zero);
            Material torsoMat = L.outfit == NpcOutfit.Vest || L.outfit == NpcOutfit.Overalls ? second : (L.outfit == NpcOutfit.Armor ? metal : main);
            if (L.outfit == NpcOutfit.Bark) torsoMat = skin;
            float waist = L.curvy ? 0.78f : 1f;
            NP(spine, "Torso", CylMesh(), new Vector3(0, 0.34f, 0), new Vector3(w * waist, 0.34f, d * (L.curvy ? 0.86f : 1f)), torsoMat);
            NP(spine, "Chest", BlobMesh(), new Vector3(0, 0.6f, 0), new Vector3(w * (L.curvy ? 1.08f : 1.05f), 0.24f, d * 1.05f), torsoMat);
            if (L.curvy)
            {
                // An hourglass: the ribs rounding out under a full bust, the waist cinched in above round, wide hips.
                NP(spine, "Ribs", BlobMesh(), new Vector3(0, 0.44f, 0), new Vector3(w * 0.96f, 0.36f, d * 0.98f), torsoMat);
                foreach (float x in new[] { -1f, 1f })
                    NP(spine, "Bust", BlobMesh(), new Vector3(x * w * 0.22f, 0.5f, -d * 0.36f), new Vector3(w * 0.44f, 0.25f, d * 0.6f), torsoMat);
                if (skirt || L.outfit == NpcOutfit.Coat || L.outfit == NpcOutfit.Tunic)
                    NP(hips, "HipCurve", BlobMesh(), new Vector3(0, -0.08f, 0.02f), new Vector3(w * 1.42f, 0.46f, d * 1.32f), main);
            }
            else if (L.build == NpcBuild.Stout || L.build == NpcBuild.Hulking)
                NP(spine, "Belly", BlobMesh(), new Vector3(0, 0.24f, -d * 0.18f), new Vector3(w * 1.08f, 0.55f, d * 1.3f), torsoMat);
            if (L.outfit == NpcOutfit.Vest)
            {
                NP(spine, "Vest", CylMesh(), new Vector3(0, 0.36f, 0), new Vector3(w * 1.05f, 0.3f, d * 1.06f), main);
                NBox(spine, "Shirt", new Vector3(0, 0.42f, -d * 0.54f), new Vector3(0.12f, 0.46f, 0.02f), second);
                for (int k = 0; k < 3; k++) NP(spine, "Button", BlobMesh(), new Vector3(0.09f, 0.2f + k * 0.14f, -d * 0.55f), Vector3.one * 0.04f, gold);
            }
            if (L.outfit == NpcOutfit.Overalls)
            {
                NBox(spine, "Bib", new Vector3(0, 0.28f, -d * 0.53f), new Vector3(w * 0.6f, 0.4f, 0.02f), main);
                foreach (float x in new[] { -0.1f, 0.1f }) NBox(spine, "Strap", new Vector3(x, 0.55f, -d * 0.5f), new Vector3(0.05f, 0.25f, 0.02f), main, new Vector3(0, 0, x * 60f));
            }
            if (L.outfit == NpcOutfit.Coat)
            {
                NBox(spine, "Lapels", new Vector3(0, 0.45f, -d * 0.53f), new Vector3(0.16f, 0.4f, 0.02f), second);
                for (int k = 0; k < 3; k++) NP(spine, "Button", BlobMesh(), new Vector3(-0.1f, 0.15f + k * 0.14f, -d * 0.54f), Vector3.one * 0.045f, gold);
            }
            if (L.outfit == NpcOutfit.Armor)
            {
                NP(spine, "Breastplate", BlobMesh(), new Vector3(0, 0.42f, -d * 0.2f), new Vector3(w * 1.02f, 0.62f, d * 0.95f), metal);
                NBox(spine, "TabardTop", new Vector3(0, 0.3f, -d * 0.62f), new Vector3(w * 0.55f, 0.5f, 0.03f), main);
            }
            if (L.outfit == NpcOutfit.Bark)
                for (int k = 0; k < 4; k++)   // a few ridges of bark
                    NBox(spine, "BarkRidge", new Vector3(-w * 0.3f + k * w * 0.2f, 0.32f, -d * 0.5f), new Vector3(0.05f, 0.55f, 0.04f), NpcMat(L, "BarkDark", Color.Lerp(L.skin, Color.black, 0.35f)));
            if (!L.ghost && L.outfit != NpcOutfit.Bark)
            {
                // (On a curvy figure the belt sits a little higher, at the narrowest of the waist.)
                float by = L.curvy ? 0.16f : 0.03f, bw = L.curvy ? 0.84f : 1.05f, bd = L.curvy ? 0.92f : 1.07f;
                NP(spine, "Belt", CylMesh(), new Vector3(0, by, 0), new Vector3(w * bw, 0.05f, d * bd), leather);
                NBox(spine, "Buckle", new Vector3(0, by, -d * bd * 0.51f), new Vector3(0.1f, 0.08f, 0.02f), gold);
            }
            if (L.sash) NBox(spine, "Sash", new Vector3(0, 0.36f, -d * 0.53f), new Vector3(0.1f, 0.85f, 0.02f), extra, new Vector3(0, 0, 33f));
            if (L.apron)
            {
                if (skirt) NBox(spine, "Apron", new Vector3(0, -0.47f, -d * 0.92f), new Vector3(w * 0.85f, 0.98f, 0.02f), extra, new Vector3(14f, 0, 0));
                else NBox(spine, "Apron", new Vector3(0, -0.22f, -d * 0.6f), new Vector3(w * 0.85f, 0.95f, 0.02f), extra);
                if (L.curvy) NBox(spine, "ApronBib", new Vector3(0, 0.4f, -d * 0.7f), new Vector3(w * 0.6f, 0.34f, 0.02f), extra, new Vector3(-8f, 0, 0));
                else NBox(spine, "ApronBib", new Vector3(0, 0.36f, -d * 0.56f), new Vector3(w * 0.55f, 0.36f, 0.02f), extra);
            }
            if (L.badge) NP(spine, "Badge", GemMesh(), new Vector3(0.12f, 0.5f, -d * 0.56f), new Vector3(0.09f, 0.1f, 0.03f), gold, new Vector3(90f, 0, 0));
            if (L.satchel)
            {
                NBox(spine, "Strap", new Vector3(0, 0.35f, -d * 0.55f), new Vector3(0.05f, 0.9f, 0.02f), leather, new Vector3(0, 0, -35f));
                NBox(spine, "Satchel", new Vector3(-w * 0.55f, -0.05f, -0.05f), new Vector3(0.12f, 0.24f, 0.3f), leather);
            }
            if (L.cape || L.starMantle)
            {
                Material capeMat = L.starMantle ? second : extra;
                NBox(spine, "Cape", new Vector3(0, -0.2f, d * 0.6f), new Vector3(w * 1.3f, 1.6f, 0.04f), capeMat, new Vector3(-4f, 0, 0));
                if (L.starMantle)
                {
                    NP(spine, "Mantle", BlobMesh(), new Vector3(0, 0.6f, 0.02f), new Vector3(w * 1.5f, 0.24f, d * 1.55f), capeMat);
                    // Stars scattered on the lining.
                    var rng = new System.Random(7);
                    for (int k = 0; k < 9; k++)
                        NP(spine, "Star", GemMesh(), new Vector3((float)(rng.NextDouble() - 0.5) * w * 1.1f, -0.85f + (float)rng.NextDouble() * 1.3f, d * 0.6f + 0.03f),
                           new Vector3(0.07f, 0.09f, 0.02f), gold, new Vector3(90f, 0, 0));
                }
            }
            if (L.highCollar) NP(spine, "Collar", ConeMesh(), new Vector3(0, 0.74f, 0.03f), new Vector3(w * 0.75f, 0.2f, d * 0.95f), trim, new Vector3(180f, 0, 0));
            if (L.furTrim) NP(spine, "FurCollar", BlobMesh(), new Vector3(0, 0.66f, 0), new Vector3(w * 1.05f, 0.14f, d * 1.15f), NpcMat(L, "Fur", new Color(0.93f, 0.93f, 0.95f)));
            if (L.scarf)
            {
                NP(spine, "Scarf", CylMesh(), new Vector3(0, 0.7f, 0), new Vector3(0.32f, 0.06f, 0.32f), extra);
                NBox(spine, "ScarfTail", new Vector3(0.08f, 0.45f, -d * 0.56f), new Vector3(0.09f, 0.42f, 0.02f), extra, new Vector3(0, 0, -6f));
            }
            if (L.epaulettes || L.stony)
                foreach (float x in new[] { -1f, 1f })
                    NP(spine, L.stony ? "Boulder" : "Epaulette", BlobMesh(), new Vector3(x * B.sh, 0.66f, 0), L.stony ? new Vector3(0.36f, 0.3f, 0.36f) : new Vector3(0.2f, 0.07f, 0.2f),
                       L.stony ? NpcMat(L, "Stone", new Color(0.42f, 0.4f, 0.38f)) : gold, new Vector3(0, 0, x * 12f));
            if (L.stony)
                for (int k = 0; k < 3; k++)   // crystals growing out of its shoulders
                    NP(spine, "Crystal" + k, GemMesh(), new Vector3((k - 1) * B.sh * 0.8f, 0.82f, 0.08f), new Vector3(0.1f, 0.26f, 0.1f), NpcMat(L, "Crystal", L.gem, 0.6f), new Vector3(0, 0, (k - 1) * 18f));
            float neckW = L.species == NpcSpecies.Minotaur ? 0.28f : L.species == NpcSpecies.Unicorn ? 0.22f : L.species == NpcSpecies.Draconian ? 0.17f :
                          L.species == NpcSpecies.Tortoise ? 0.2f : L.species == NpcSpecies.Lizard && L.reptile == 4 ? 0.2f : 0.16f;
            // A Draconian's long neck carries the head up and out in front of the shoulders.
            Vector3 neckAt = L.species == NpcSpecies.Draconian ? new Vector3(0, 0.9f, -0.1f) : new Vector3(0, 0.74f, 0);
            if (L.species == NpcSpecies.Draconian)
                NP(spine, "Neck", CylMesh(), new Vector3(0, 0.79f, -0.05f), new Vector3(neckW, 0.14f, neckW), skin, new Vector3(-24f, 0, 0));
            else NP(spine, "Neck", CylMesh(), new Vector3(0, 0.72f, 0), new Vector3(neckW, 0.07f, neckW), skin);

            // ---- head
            var neck = Pivot(spine, "Neck", neckAt, L.build == NpcBuild.Elder ? new Vector3(9f, 0, 0) : Vector3.zero);
            var head = Pivot(neck, "Head", Vector3.zero);
            var hs = Pivot(head, "HeadShape", Vector3.zero);
            hs.localScale = Vector3.one * B.head;
            float hatBase = BuildHead(hs, L, skin, hairMat, beardMat, gold, metal, dark);

            // ---- arms (right is the model's -X; arms hang a little out from the body)
            Transform handR = BuildArm(spine, "R", -1f, B, L, L.right, main, hands);
            Transform handL = BuildArm(spine, "L", 1f, B, L, L.left, main, hands);
            if (L.right != NpcItem.None) BuildItem(handR, model, L.right, L, -1f);
            if (L.left != NpcItem.None) BuildItem(handL, model, L.left, L, 1f);
            if (L.species != NpcSpecies.Human) BuildSpeciesBody(hips, spine, handR, handL, B, L, skin, hairMat, gold);

            foreach (var t in model.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = false;
            foreach (var r in model.GetComponentsInChildren<Renderer>(true)) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;

            var anim = model.gameObject.AddComponent<Animator>();
            anim.runtimeAnimatorController = NpcController(L.ghost ? 3 : (L.idle >= 0 ? L.idle : Mathf.Abs(name.GetHashCode()) % 3), L.build == NpcBuild.Elder);
            anim.applyRootMotion = false;
            anim.cullingMode = AnimatorCullingMode.CullCompletely;

            // How tall it stands (hat included) and where its face is, in the parent's space.
            float headTop = 1.05f + neckAt.y + (0.49f + hatBase) * B.head;
            if (L.build == NpcBuild.Elder) headTop -= 0.06f;
            top = headTop * B.scale + (L.ghost ? 0.15f : 0f) + L.stand;
            faceY = (1.05f + neckAt.y + 0.25f * B.head) * B.scale + (L.ghost ? 0.15f : 0f) + L.stand;
            return FinishNpc(root, name, title, hint, top, faceY, L, standIn, Mathf.Max(1.1f, w * 2.2f * B.scale), Mathf.Max(1.1f, d * 2.6f * B.scale));
        }

        /// <summary>A body's name tag, talk hint and click box, and its place in the story scenes' cast list.</summary>
        private static Transform FinishNpc(Transform root, string name, string title, string hint, float top, float faceY, NpcLook L, bool standIn, float boxW, float boxD)
        {
            if (standIn) return root;
            // (The tags float over their head for your own eyes only: story scenes and spell films are shot without them.)
            OffCamera(NameTag(root, "NameTag", new Vector3(0, top + 0.4f, 0), title));
            OffCamera(HintTag(root, "TalkHint", new Vector3(0, top + 0.08f, 0), hint));
            var box = root.gameObject.AddComponent<BoxCollider>();
            box.center = new Vector3(0, top * 0.5f, 0);
            box.size = new Vector3(boxW, top, boxD);
            RegisterNpcBody(title, name, root, L, faceY);
            return root;
        }

        /// <summary>
        /// The head under its pivot: face, hair, beard (or another species' head), glasses, hat. Returns how far the hat,
        /// horns or ears rise above the head (unscaled).
        /// </summary>
        private static float BuildHead(Transform h, NpcLook L, Material skin, Material hairMat, Material beardMat, Material gold, Material metal, Material dark)
        {
            float rise = 0f;
            if (L.species == NpcSpecies.Human) BuildHumanFace(h, L, skin, hairMat, beardMat);
            else rise = BuildSpeciesHead(h, L, skin, hairMat, gold, dark);

            if (L.spectacles)
                foreach (float x in new[] { -1f, 1f })
                {
                    NP(h, "Lens", CylMesh(), new Vector3(x * 0.077f, 0.275f, -0.2f), new Vector3(0.1f, 0.006f, 0.1f), NpcMat(L, "Glass", new Color(0.78f, 0.88f, 0.95f), 0.1f), new Vector3(90f, 0, 0));
                    NBox(h, "Bridge", new Vector3(0, 0.28f, -0.215f), new Vector3(0.06f, 0.012f, 0.012f), gold);
                }
            if (L.goggles)
            {
                NP(h, "GoggleBand", CylMesh(), new Vector3(0, 0.37f, 0.01f), new Vector3(0.5f, 0.03f, 0.5f), NpcMat(L, "Leather", new Color(0.36f, 0.22f, 0.12f)));
                foreach (float x in new[] { -1f, 1f })
                    NP(h, "Goggle", CylMesh(), new Vector3(x * 0.085f, 0.39f, -0.215f), new Vector3(0.11f, 0.035f, 0.11f), NpcMat(L, "Brass", new Color(0.78f, 0.6f, 0.3f)), new Vector3(70f, 0, 0));
            }
            return Mathf.Max(rise, BuildHat(h, L, gold, metal, dark));
        }

        // ================================================================== other peoples

        /// <summary>A cone of length 'len' from 'from' pointing along 'dir' (horns, spikes, ear ribs).</summary>
        private static GameObject Spike(Transform t, string name, Vector3 from, Vector3 dir, float len, float width, Material mat)
        {
            dir.Normalize();
            return NP(t, name, ConeMesh(), from + dir * (len / 2f), new Vector3(width, len, width), mat, Quaternion.FromToRotation(Vector3.up, dir).eulerAngles);
        }

        private static Material Belly(NpcLook L)
        {
            return NpcMat(L, "Belly", L.belly.r < 0f ? Color.Lerp(L.skin, Color.white, 0.45f) : L.belly);
        }

        /// <summary>A pair of eyes: an iris, a pupil (a slit for reptiles), a glint, lashes if asked.</summary>
        private static void SpeciesEyes(Transform h, NpcLook L, float x, float y, float z, Vector3 size, Color iris, float glow, bool slit, bool lashes)
        {
            var irisMat = NpcMat(L, "Iris", iris, glow);
            var pupil = NpcMat(L, "Pupil", new Color(0.05f, 0.04f, 0.06f));
            var shine = NpcMat(L, "EyeShine", Color.white, 0.3f);
            foreach (float sx in new[] { -1f, 1f })
            {
                NP(h, "Eye", BlobMesh(), new Vector3(sx * x, y, z), size, irisMat);
                if (slit) NBox(h, "Pupil", new Vector3(sx * x, y, z - size.z * 0.48f), new Vector3(size.x * 0.18f, size.y * 0.8f, 0.01f), pupil);
                else NP(h, "Pupil", BlobMesh(), new Vector3(sx * x, y, z - size.z * 0.42f), new Vector3(size.x * 0.5f, size.y * 0.6f, size.z * 0.4f), pupil);
                NP(h, "EyeShine", BlobMesh(), new Vector3(sx * x - size.x * 0.2f, y + size.y * 0.22f, z - size.z * 0.55f), Vector3.one * Mathf.Min(size.x, size.y) * 0.3f, shine);
                if (lashes)
                    NBox(h, "Lash", new Vector3(sx * (x + size.x * 0.25f), y + size.y * 0.52f, z - size.z * 0.2f), new Vector3(size.x * 0.9f, 0.014f, 0.012f), pupil, new Vector3(0, 0, sx * 18f));
                NBox(h, "Brow", new Vector3(sx * x, y + size.y * 0.75f, z - size.z * 0.1f), new Vector3(size.x * 1.25f, 0.024f, 0.03f),
                    NpcMat(L, "BrowRidge", Color.Lerp(L.skin, Color.black, 0.2f)), new Vector3(0, 0, sx * L.brows));
            }
        }

        /// <summary>
        /// The head of one of the world's other peoples, facing -Z like a person's (hats, goggles and glasses still fit).
        /// Returns how far horns, crests or ears rise above the top of a person's head (0.49).
        ///   Draconian: a crimson dragon's head, a long snout, slit ember eyes, two pairs of swept-back horns and a crest.
        ///   Minotaur: a broad bull's head with a pale muzzle and gold nose ring, ears out sideways and great curling horns.
        ///   Kobold: a little scaly head with a short snout, huge bright eyes, big frilled ears and a gold tooth (Bigdig's people).
        ///   Unicorn: a horse's long gentle face, upright ears, a flowing two-coloured mane and a spiral horn that glows.
        ///   Lizard (Dustwind's people), by kind: an iguana's crested head and dewlap, a gecko's round face and huge eyes,
        ///   a frilled lizard's fan of a collar, a horned lizard's crown of spikes, or a crocodile's long toothy snout.
        ///   Tortoise: a round, beaked old head with small kind eyes (and a shell on the back).
        /// </summary>
        private static float BuildSpeciesHead(Transform h, NpcLook L, Material skin, Material hairMat, Material gold, Material dark)
        {
            var belly = Belly(L);
            var horn = NpcMat(L, "Horn", L.horn);
            var nostril = NpcMat(L, "Nostril", new Color(0.12f, 0.07f, 0.07f));
            switch (L.species)
            {
                case NpcSpecies.Draconian:
                {
                    NP(h, "HeadBall", BlobMesh(), new Vector3(0, 0.28f, 0.05f), new Vector3(0.4f, 0.38f, 0.46f), skin);
                    NP(h, "Snout", BlobMesh(), new Vector3(0, 0.22f, -0.25f), new Vector3(0.24f, 0.18f, 0.48f), skin);
                    NP(h, "Jaw", BlobMesh(), new Vector3(0, 0.13f, -0.21f), new Vector3(0.21f, 0.1f, 0.42f), belly);
                    // Bony ridges along the top of the snout, up to the brow.
                    Spike(h, "SnoutRidge", new Vector3(0, 0.29f, -0.36f), new Vector3(0, 1f, 0.6f), 0.06f, 0.04f, horn);
                    Spike(h, "SnoutRidge", new Vector3(0, 0.31f, -0.25f), new Vector3(0, 1f, 0.6f), 0.07f, 0.045f, horn);
                    foreach (float x in new[] { -1f, 1f })
                    {
                        NP(h, "Nostril", BlobMesh(), new Vector3(x * 0.04f, 0.27f, -0.47f), Vector3.one * 0.028f, nostril);
                        Spike(h, "Fang", new Vector3(x * 0.07f, 0.16f, -0.36f), Vector3.down, 0.05f, 0.025f, NpcMat(L, "Fang", new Color(0.96f, 0.93f, 0.85f)));
                        // Long horns swept back from the brow, a shorter pair under them.
                        Spike(h, "Horn", new Vector3(x * 0.11f, 0.42f, 0.02f), new Vector3(x * 0.25f, 0.45f, 0.85f), 0.4f, 0.085f, horn);
                        Spike(h, "HornSmall", new Vector3(x * 0.16f, 0.32f, 0.1f), new Vector3(x * 0.5f, 0.2f, 0.85f), 0.22f, 0.06f, horn);
                        // Fins swept back from the cheeks, like ears.
                        NP(h, "CheekFin", BlobMesh(), new Vector3(x * 0.2f, 0.24f, 0.1f), new Vector3(0.035f, 0.16f, 0.24f), hairMat, new Vector3(-10f, x * 22f, 0));
                        Spike(h, "FinSpine", new Vector3(x * 0.18f, 0.2f, 0.02f), new Vector3(x * 0.35f, 0.25f, 1f), 0.24f, 0.03f, horn);
                    }
                    SpeciesEyes(h, L, 0.1f, 0.33f, -0.13f, new Vector3(0.075f, 0.055f, 0.04f), L.gem, 0.8f, true, false);
                    // A crest of spines down the back of the head.
                    Spike(h, "Crest", new Vector3(0, 0.47f, 0.08f), new Vector3(0, 1f, 0.6f), 0.12f, 0.06f, hairMat);
                    Spike(h, "Crest", new Vector3(0, 0.42f, 0.2f), new Vector3(0, 0.7f, 0.8f), 0.1f, 0.05f, hairMat);
                    Spike(h, "Crest", new Vector3(0, 0.33f, 0.28f), new Vector3(0, 0.4f, 1f), 0.08f, 0.045f, hairMat);
                    return 0.12f;
                }
                case NpcSpecies.Minotaur:
                {
                    NP(h, "HeadBall", BlobMesh(), new Vector3(0, 0.29f, 0.02f), new Vector3(0.5f, 0.48f, 0.52f), skin);
                    NP(h, "BrowRidge", BlobMesh(), new Vector3(0, 0.36f, -0.17f), new Vector3(0.4f, 0.08f, 0.14f), skin);
                    NP(h, "Muzzle", BlobMesh(), new Vector3(0, 0.17f, -0.23f), new Vector3(0.36f, 0.26f, 0.3f), belly);
                    NP(h, "NosePad", BlobMesh(), new Vector3(0, 0.2f, -0.37f), new Vector3(0.24f, 0.12f, 0.06f), NpcMat(L, "NosePad", Color.Lerp(L.belly.r < 0f ? L.skin : L.belly, new Color(0.35f, 0.25f, 0.28f), 0.6f)));
                    NP(h, "NoseRing", CylMesh(), new Vector3(0, 0.115f, -0.385f), new Vector3(0.1f, 0.012f, 0.1f), gold, new Vector3(90f, 0, 0));
                    foreach (float x in new[] { -1f, 1f })
                    {
                        NP(h, "Nostril", BlobMesh(), new Vector3(x * 0.055f, 0.2f, -0.4f), Vector3.one * 0.035f, nostril);
                        NP(h, "Ear", BlobMesh(), new Vector3(x * 0.3f, 0.33f, 0.02f), new Vector3(0.17f, 0.07f, 0.1f), skin, new Vector3(0, 0, x * -25f));
                        NP(h, "EarInner", BlobMesh(), new Vector3(x * 0.31f, 0.33f, -0.01f), new Vector3(0.12f, 0.045f, 0.04f), NpcMat(L, "EarInner", new Color(0.82f, 0.6f, 0.6f)), new Vector3(0, 0, x * -25f));
                        // The horns: out sideways from the brow, then curling up, banded and tipped in gold.
                        Vector3 baseA = new Vector3(x * 0.2f, 0.47f, 0.02f), dirA = new Vector3(x, 0.25f, 0f).normalized;
                        Spike(h, "Horn", baseA, dirA, 0.22f, 0.11f, horn);
                        Vector3 baseB = baseA + dirA * 0.18f;
                        Spike(h, "HornTip", baseB, new Vector3(x * 0.35f, 1f, -0.2f), 0.22f, 0.08f, horn);
                        NP(h, "HornBand", CylMesh(), baseA + dirA * 0.05f, new Vector3(0.12f, 0.018f, 0.12f), gold, Quaternion.FromToRotation(Vector3.up, dirA).eulerAngles);
                    }
                    SpeciesEyes(h, L, 0.13f, 0.3f, -0.2f, new Vector3(0.06f, 0.07f, 0.035f), new Color(0.24f, 0.14f, 0.08f), 0f, false, L.feminine);
                    NP(h, "Forelock", BlobMesh(), new Vector3(0, 0.47f, -0.06f), new Vector3(0.2f, 0.1f, 0.18f), hairMat);
                    if (L.hairStyle != NpcHair.Bald) NBox(h, "Mane", new Vector3(0, 0.1f, 0.17f), new Vector3(0.4f, 0.5f, 0.12f), hairMat);
                    return 0.23f;
                }
                case NpcSpecies.Kobold:
                {
                    NP(h, "HeadBall", BlobMesh(), new Vector3(0, 0.27f, 0f), new Vector3(0.44f, 0.42f, 0.44f), skin);
                    NP(h, "Snout", BlobMesh(), new Vector3(0, 0.19f, -0.2f), new Vector3(0.24f, 0.17f, 0.24f), skin);
                    NP(h, "Chin", BlobMesh(), new Vector3(0, 0.14f, -0.19f), new Vector3(0.2f, 0.09f, 0.2f), belly);
                    NBox(h, "Grin", new Vector3(0, 0.135f, -0.305f), new Vector3(0.1f, 0.012f, 0.01f), nostril);
                    NBox(h, "GoldTooth", new Vector3(0.035f, 0.122f, -0.307f), new Vector3(0.024f, 0.032f, 0.012f), gold);
                    var frill = NpcMat(L, "Frill", L.extra);
                    var rib = NpcMat(L, "FrillRib", Color.Lerp(L.skin, Color.black, 0.25f));
                    foreach (float x in new[] { -1f, 1f })
                    {
                        NP(h, "Nostril", BlobMesh(), new Vector3(x * 0.035f, 0.22f, -0.32f), Vector3.one * 0.022f, nostril);
                        // Big frilled ears: a fan of thin ribs with skin stretched between them.
                        Vector3 root = new Vector3(x * 0.2f, 0.32f, 0.03f);
                        NP(h, "Frill", BlobMesh(), root + new Vector3(x * 0.13f, 0.06f, 0.07f), new Vector3(0.03f, 0.26f, 0.22f), frill, new Vector3(0, x * -20f, x * -35f));
                        Spike(h, "FrillRib", root, new Vector3(x, 0.5f, 0.3f), 0.3f, 0.025f, rib);
                        Spike(h, "FrillRib", root, new Vector3(x, 0.12f, 0.5f), 0.28f, 0.025f, rib);
                        Spike(h, "FrillRib", root, new Vector3(x * 0.85f, 0.9f, 0.2f), 0.26f, 0.025f, rib);
                    }
                    SpeciesEyes(h, L, 0.105f, 0.31f, -0.17f, new Vector3(0.1f, 0.1f, 0.05f), L.eyes, 0.25f, false, L.feminine);
                    Spike(h, "Crest", new Vector3(0, 0.47f, -0.02f), new Vector3(0, 1f, 0.3f), 0.12f, 0.05f, hairMat);
                    Spike(h, "Crest", new Vector3(0, 0.46f, 0.08f), new Vector3(0, 1f, 0.6f), 0.1f, 0.045f, hairMat);
                    Spike(h, "Crest", new Vector3(0, 0.41f, 0.17f), new Vector3(0, 0.6f, 0.9f), 0.08f, 0.04f, hairMat);
                    return 0.12f;
                }
                case NpcSpecies.Lizard:
                {
                    int kind = L.reptile;
                    var teeth = NpcMat(L, "Fang", new Color(0.96f, 0.93f, 0.85f));
                    float snout = kind == 4 ? 0.62f : kind == 1 ? 0.24f : kind == 3 ? 0.28f : 0.4f;
                    float hw = kind == 1 ? 0.44f : kind == 3 ? 0.48f : 0.38f;
                    float sz = -0.1f - snout * 0.38f;             // the snout's middle
                    float tipZ = sz - snout * 0.5f;               // its tip
                    NP(h, "HeadBall", BlobMesh(), new Vector3(0, 0.28f, 0.05f), new Vector3(hw, kind == 3 ? 0.3f : 0.36f, 0.44f), skin);
                    NP(h, "Snout", BlobMesh(), new Vector3(0, kind == 4 ? 0.2f : 0.22f, sz), new Vector3(kind == 4 ? 0.26f : hw * 0.62f, kind == 4 ? 0.12f : 0.17f, snout), skin);
                    NP(h, "Jaw", BlobMesh(), new Vector3(0, 0.14f, sz + 0.02f), new Vector3(hw * 0.55f, 0.09f, snout * 0.92f), belly);
                    foreach (float x in new[] { -1f, 1f })
                    {
                        // The line of the mouth along each side, and nostrils at the tip.
                        NBox(h, "Mouth", new Vector3(x * (kind == 4 ? 0.12f : hw * 0.28f), 0.165f, sz + 0.02f), new Vector3(0.012f, 0.012f, snout * 0.8f), nostril);
                        NP(h, "Nostril", BlobMesh(), new Vector3(x * 0.04f, kind == 4 ? 0.27f : 0.26f, tipZ + 0.04f), Vector3.one * (kind == 4 ? 0.04f : 0.024f), kind == 4 ? skin : nostril);
                    }
                    if (kind == 1) SpeciesEyes(h, L, 0.15f, 0.36f, -0.07f, new Vector3(0.11f, 0.11f, 0.07f), L.eyes, 0.15f, true, L.feminine);
                    else SpeciesEyes(h, L, 0.13f, 0.34f, -0.06f, new Vector3(0.075f, 0.06f, 0.045f), L.eyes, 0.1f, true, L.feminine);
                    float rise = 0.02f;
                    switch (kind)
                    {
                        case 0:   // iguana: a crest of spines over the head and a dewlap under the chin, a round scale on each cheek
                            for (int k = 0; k < 4; k++)
                                Spike(h, "Crest", new Vector3(0, 0.45f - k * 0.04f, -0.04f + k * 0.1f), new Vector3(0, 1f, 0.35f + k * 0.2f), 0.13f - k * 0.015f, 0.05f, hairMat);
                            NP(h, "Dewlap", BlobMesh(), new Vector3(0, 0.03f, -0.2f), new Vector3(0.04f, 0.22f, 0.28f), hairMat);
                            foreach (float x in new[] { -1f, 1f })
                                NP(h, "CheekScale", CylMesh(), new Vector3(x * 0.19f, 0.22f, 0.04f), new Vector3(0.09f, 0.01f, 0.09f), belly, new Vector3(0, 0, 90f));
                            rise = 0.1f;
                            break;
                        case 1:   // gecko: a wide smiling face, spots
                            for (int k = 0; k < 5; k++)
                                NP(h, "Spot", BlobMesh(), new Vector3(Mathf.Sin(k * 2.3f) * 0.12f, 0.43f + (k % 2) * 0.02f, 0.02f + k * 0.04f), Vector3.one * 0.05f, hairMat);
                            break;
                        case 2:   // frilled: a great fan of a collar round the back of the head, ribbed
                            NP(h, "Frill", BlobMesh(), new Vector3(0, 0.2f, 0.16f), new Vector3(0.8f, 0.62f, 0.04f), hairMat, new Vector3(-12f, 0, 0));
                            for (int k = 0; k < 7; k++)
                            {
                                float a = (-75f + k * 25f) * Mathf.Deg2Rad;
                                Spike(h, "FrillRib", new Vector3(0, 0.2f, 0.15f), new Vector3(Mathf.Sin(a), Mathf.Cos(a), 0.2f), 0.36f, 0.025f, NpcMat(L, "FrillRib", Color.Lerp(L.hair, Color.black, 0.35f)));
                            }
                            rise = 0.1f;
                            break;
                        case 3:   // horned: a crown of horns round the back of the head
                            for (int k = 0; k < 6; k++)
                            {
                                float x = -0.2f + k * 0.08f;
                                Spike(h, "CrownHorn", new Vector3(x, 0.38f, 0.16f), new Vector3(x * 2.4f, 0.55f, 1f), k == 2 || k == 3 ? 0.16f : 0.11f, 0.05f, horn);
                            }
                            rise = 0.06f;
                            break;
                        default:  // crocodile: teeth along the snout, knobbly brows, scutes behind
                            foreach (float x in new[] { -1f, 1f })
                            {
                                for (int k = 0; k < 5; k++)
                                    Spike(h, "Tooth", new Vector3(x * 0.115f, 0.16f, tipZ + 0.06f + k * 0.08f), Vector3.down, 0.04f, 0.022f, teeth);
                                NP(h, "BrowKnob", BlobMesh(), new Vector3(x * 0.12f, 0.41f, -0.07f), new Vector3(0.08f, 0.06f, 0.09f), skin);
                            }
                            for (int k = 0; k < 3; k++)
                                Spike(h, "Scute", new Vector3(0, 0.44f - k * 0.05f, 0.1f + k * 0.08f), new Vector3(0, 1f, 0.5f), 0.06f, 0.06f, horn);
                            break;
                    }
                    return rise;
                }
                case NpcSpecies.Tortoise:
                {
                    NP(h, "HeadBall", BlobMesh(), new Vector3(0, 0.27f, -0.02f), new Vector3(0.34f, 0.32f, 0.4f), skin);
                    NP(h, "Beak", BlobMesh(), new Vector3(0, 0.19f, -0.19f), new Vector3(0.2f, 0.14f, 0.18f), horn);
                    Spike(h, "BeakTip", new Vector3(0, 0.17f, -0.27f), new Vector3(0, -1f, -0.5f), 0.06f, 0.06f, horn);
                    foreach (float x in new[] { -1f, 1f })
                        NP(h, "Nostril", BlobMesh(), new Vector3(x * 0.03f, 0.26f, -0.21f), Vector3.one * 0.02f, nostril);
                    // Old wrinkles round the neck and a mottled crown.
                    NP(h, "NeckFold", CylMesh(), new Vector3(0, 0.06f, 0.02f), new Vector3(0.26f, 0.025f, 0.26f), Belly(L));
                    for (int k = 0; k < 4; k++)
                        NP(h, "Mottle", BlobMesh(), new Vector3(Mathf.Sin(k * 1.9f) * 0.1f, 0.41f, Mathf.Cos(k * 1.9f) * 0.1f), Vector3.one * 0.06f, hairMat);
                    SpeciesEyes(h, L, 0.11f, 0.32f, -0.13f, new Vector3(0.055f, 0.05f, 0.035f), L.eyes, 0f, false, L.feminine);
                    return 0f;
                }
                default:   // Unicorn
                {
                    NP(h, "HeadBall", BlobMesh(), new Vector3(0, 0.3f, 0.03f), new Vector3(0.42f, 0.46f, 0.46f), skin);
                    NP(h, "Muzzle", BlobMesh(), new Vector3(0, 0.2f, -0.22f), new Vector3(0.26f, 0.24f, 0.38f), skin);
                    NP(h, "MuzzleTip", BlobMesh(), new Vector3(0, 0.13f, -0.37f), new Vector3(0.22f, 0.18f, 0.16f), belly);
                    var hornMat = NpcMat(L, "UnicornHorn", L.horn, 0.45f);
                    foreach (float x in new[] { -1f, 1f })
                    {
                        NP(h, "Nostril", BlobMesh(), new Vector3(x * 0.05f, 0.15f, -0.44f), Vector3.one * 0.03f, nostril);
                        Spike(h, "Ear", new Vector3(x * 0.13f, 0.48f, 0.06f), new Vector3(x * 0.3f, 1f, 0.1f), 0.18f, 0.08f, skin);
                        Spike(h, "EarInner", new Vector3(x * 0.13f, 0.49f, 0.04f), new Vector3(x * 0.3f, 1f, 0.1f), 0.13f, 0.045f, NpcMat(L, "EarInner", new Color(1f, 0.74f, 0.82f)));
                    }
                    // The horn: a spiral of pearl and gold, glowing softly.
                    Vector3 hb = new Vector3(0, 0.52f, -0.12f), hd = new Vector3(0, 1f, -0.45f).normalized;
                    Spike(h, "Horn", hb, hd, 0.36f, 0.08f, hornMat);
                    for (int k = 0; k < 3; k++)
                        NP(h, "HornSpiral", CylMesh(), hb + hd * (0.06f + k * 0.08f), new Vector3(0.07f - k * 0.016f, 0.012f, 0.07f - k * 0.016f), gold,
                            (Quaternion.FromToRotation(Vector3.up, hd) * Quaternion.Euler(0, 0, 14f)).eulerAngles);
                    SpeciesEyes(h, L, 0.135f, 0.32f, -0.15f, new Vector3(0.075f, 0.085f, 0.04f), L.eyes, 0.1f, false, L.feminine);
                    // The mane: a forelock between the ears, flowing down the back of the head and neck in two colours.
                    var mane2 = L.mane2.r < 0f ? hairMat : NpcMat(L, "Mane2", L.mane2);
                    NP(h, "Forelock", BlobMesh(), new Vector3(0, 0.49f, -0.06f), new Vector3(0.16f, 0.12f, 0.15f), hairMat);
                    for (int k = 0; k < 5; k++)
                        NP(h, "Mane", BlobMesh(), new Vector3(0, 0.5f - k * 0.12f, 0.12f + k * 0.04f), new Vector3(0.17f, 0.18f, 0.13f), k % 2 == 0 ? hairMat : mane2);
                    return 0.34f;
                }
            }
        }

        /// <summary>Tails (and a Draconian's folded wings) for the other peoples, on the hips and back.</summary>
        private static void BuildSpeciesBody(Transform hips, Transform spine, Transform handR, Transform handL, NpcShape B, NpcLook L, Material skin,
            Material hairMat, Material gold)
        {
            float d = B.d;
            if ((L.species == NpcSpecies.Draconian || L.species == NpcSpecies.Lizard) && !L.gloves)
                foreach (var hand in new[] { handR, handL })
                    for (int k = -1; k <= 1; k++)   // three hooked claws on each hand
                        Spike(hand, "Claw", new Vector3(k * 0.04f, -0.07f, -0.03f), new Vector3(k * 0.2f, -1f, -0.5f), 0.1f, 0.03f, NpcMat(L, "Horn", L.horn));
            switch (L.species)
            {
                case NpcSpecies.Draconian:
                case NpcSpecies.Kobold:
                {
                    // A thick scaly tail out of the small of the back, sweeping down behind to rest its end on the ground with
                    // the tip lifting; ridged with belly-coloured bands, a spade on a Draconian's. A Kobold's is shorter.
                    var belly = Belly(L);
                    float ts = L.species == NpcSpecies.Kobold ? 0.8f : 1f;
                    Transform tip = NpcTail(hips, new Vector3(0, -0.2f, d * 0.4f), new[] { 124f, 12f, 10f, -14f, -24f, -30f },
                        0.34f * ts, 0.16f * ts, 0.2f * ts, 0.05f, skin, belly, false);
                    if (L.species == NpcSpecies.Draconian)
                    {
                        NP(tip, "TailSpade", GemMesh(), new Vector3(0, 0.12f, 0), new Vector3(0.17f, 0.24f, 0.045f), NpcMat(L, "Horn", L.horn), new Vector3(0, 0, 0));
                        // Great wings spread wide from the shoulder blades: a bony arm out to a clawed wrist, fingers fanning
                        // down, and the membrane stretched between them in scallops. On pivots, so the slouched idle can
                        // flex them as she breathes.
                        var membrane = NpcMat(L, "WingSkin", Color.Lerp(L.skin, new Color(0.3f, 0.08f, 0.04f), 0.3f));
                        var claw = NpcMat(L, "Horn", L.horn);
                        foreach (float x in new[] { -1f, 1f })
                        {
                            var wing = Pivot(spine, x > 0f ? "WingL" : "WingR", new Vector3(x * 0.13f, 0.6f, d * 0.55f), new Vector3(-8f, -x * 15f, 0));
                            wing.localScale = new Vector3(x * 1.25f, 1.25f, 1.25f);
                            BuildWing(wing, skin, membrane, claw);
                        }
                    }
                    break;
                }
                case NpcSpecies.Lizard:
                {
                    // A long tail sweeping down behind and out along the ground, the tip lifting: thick and ridged with
                    // scutes on a crocodile, a crest of spines down an iguana's back, banded on a gila-patterned one.
                    var belly = Belly(L);
                    bool croc = L.reptile == 4;
                    Transform tip = NpcTail(hips, new Vector3(0, -0.2f, d * 0.4f), new[] { 118f, 12f, 12f, -10f, -20f, -26f },
                        croc ? 0.4f : 0.36f, croc ? 0.24f : 0.2f, croc ? 0.26f : 0.18f, croc ? 0.07f : 0.04f, skin, croc ? skin : belly, false);
                    NP(tip, "TailTip", ConeMesh(), new Vector3(0, 0.08f, 0), new Vector3(croc ? 0.07f : 0.04f, 0.18f, croc ? 0.07f : 0.04f), skin);
                    if (croc || L.reptile == 0)
                        for (int k = 0; k < 4; k++)
                            Spike(spine, "BackSpine", new Vector3(0, 0.62f - k * 0.16f, d * 0.52f), new Vector3(0, 0.6f, 1f), croc ? 0.08f : 0.12f, croc ? 0.08f : 0.05f,
                                croc ? NpcMat(L, "Horn", L.horn) : hairMat);
                    break;
                }
                case NpcSpecies.Tortoise:
                {
                    // The shell over the back (a high dome with a rim and the plates picked out) and a stubby tail.
                    var shell = NpcMat(L, "Shell", L.horn);
                    var plate = NpcMat(L, "ShellPlate", Color.Lerp(L.horn, new Color(0.95f, 0.85f, 0.55f), 0.35f));
                    float w = B.w;
                    NP(spine, "Shell", BlobMesh(), new Vector3(0, 0.38f, d * 0.55f), new Vector3(w * 1.3f, 0.9f, d * 1.25f), shell);
                    NP(spine, "ShellRim", CylMesh(), new Vector3(0, 0.12f, d * 0.5f), new Vector3(w * 1.38f, 0.04f, d * 1.2f), plate, new Vector3(-8f, 0, 0));
                    for (int k = 0; k < 5; k++)
                    {
                        Vector3 at = new Vector3(k == 0 ? 0f : (k % 2 == 0 ? 1f : -1f) * w * 0.3f, k == 0 ? 0.42f : (k < 3 ? 0.58f : 0.24f), 0f);
                        at.z = d * 0.55f + Mathf.Sqrt(Mathf.Max(0.01f, 1f - Mathf.Pow(at.x / (w * 0.65f), 2f) - Mathf.Pow((at.y - 0.38f) / 0.45f, 2f))) * d * 0.62f;
                        NP(spine, "ShellPlate", GemMesh(), at, new Vector3(0.18f, 0.18f, 0.04f), plate, new Vector3(0, 0, 30f));
                    }
                    Transform tip = NpcTail(hips, new Vector3(0, -0.25f, d * 0.6f), new[] { 135f, 10f, 8f, 6f, 6f, 6f }, 0.05f, 0.04f, 0.09f, 0.03f, skin, skin, false);
                    break;
                }
                case NpcSpecies.Minotaur:
                {
                    // A long thin bull's tail hanging down behind to the back of the knee, a tuft of hair at its end.
                    Transform tip = NpcTail(hips, new Vector3(0, -0.12f, d * 0.45f), new[] { 160f, -4f, -3f, 0f, 6f, 10f },
                        0.11f, 0.1f, 0.055f, 0.035f, skin, skin, false);
                    NP(tip, "TailTuft", BlobMesh(), new Vector3(0, 0.1f, 0), new Vector3(0.11f, 0.22f, 0.11f), hairMat);
                    break;
                }
                case NpcSpecies.Unicorn:
                {
                    var mane2 = L.mane2.r < 0f ? hairMat : NpcMat(L, "Mane2", L.mane2);
                    // A flowing tail of hair, high-set: out and back from the dock, then falling in a full sweep, two-toned.
                    Transform tip = NpcTail(hips, new Vector3(0, -0.04f, d * 0.45f), new[] { 112f, 16f, 14f, 10f, 8f, 6f },
                        0.15f, 0.17f, 0.11f, 0.14f, hairMat, mane2, true);
                    NP(tip, "TailEnd", BlobMesh(), new Vector3(0, 0.08f, 0), new Vector3(0.11f, 0.22f, 0.1f), mane2);
                    break;
                }
            }
        }

        /// <summary>
        /// A jointed tail on the hips ("Hips/Tail", swished side to side by the idle clips, with a second swish at
        /// "Hips/Tail/J0/J1/J2/Bend" so it sways in an S). Six joints: joint j turns by curl[j] degrees about X from the one
        /// before (joint 0 from straight up, so 90 = level out behind, more = drooping), each followed by a segment tapering
        /// from w0 to w1 and len0 to len1, with a ball at every joint so it bends without gaps. 'bushy' makes the segments
        /// soft blobs (hair) instead of tubes; 'band' colours every other joint. Returns the tip (the end of the last segment).
        /// </summary>
        private static Transform NpcTail(Transform hips, Vector3 root, float[] curl, float len0, float len1, float w0, float w1, Material main, Material band, bool bushy)
        {
            Transform at = Pivot(hips, "Tail", root);
            int n = curl.Length;
            float prevLen = 0f;
            for (int j = 0; j < n; j++)
            {
                float f = j / (float)(n - 1);
                float len = Mathf.Lerp(len0, len1, f), w = Mathf.Lerp(w0, w1, f), wNext = Mathf.Lerp(w0, w1, Mathf.Min(1f, f + 1f / (n - 1)));
                if (j == 3) at = Pivot(at, "Bend", new Vector3(0, prevLen, 0));
                Transform joint = Pivot(at, "J" + j, j == 3 ? Vector3.zero : new Vector3(0, prevLen, 0), new Vector3(curl[j], 0, 0));
                NP(joint, "TailJoint", BlobMesh(), Vector3.zero, Vector3.one * w * (bushy ? 1.1f : 1.04f), j % 2 == 1 ? band : main);
                if (bushy)
                    NP(joint, "TailHair", BlobMesh(), new Vector3(0, len * 0.5f, 0), new Vector3((w + wNext) * 0.55f, len * 1.25f, (w + wNext) * 0.5f), j % 2 == 0 ? main : band);
                else
                    NP(joint, "TailSegment", CylMesh(), new Vector3(0, len * 0.5f, 0), new Vector3((w + wNext) * 0.5f, len * 0.5f, (w + wNext) * 0.5f), main);
                at = joint;
                prevLen = len;
            }
            return Pivot(at, "TailTip", new Vector3(0, prevLen, 0));
        }

        private static Mesh _wingMesh;

        /// <summary>
        /// One bat-like wing in its own space (out along +X, up +Y, swept back along +Z): bones from the root to the elbow and
        /// a clawed wrist, four fingers fanning down from the wrist, and a two-sided membrane in scallops between them.
        /// </summary>
        private static void BuildWing(Transform wing, Material bone, Material membrane, Material claw)
        {
            Vector3 root = Vector3.zero, elbow = new Vector3(0.32f, 0.3f, 0.1f), wrist = new Vector3(0.62f, 0.62f, 0.16f);
            Vector3[] tips = { new Vector3(1.25f, 0.42f, 0.22f), new Vector3(1.18f, -0.05f, 0.24f), new Vector3(0.86f, -0.42f, 0.22f), new Vector3(0.42f, -0.55f, 0.16f) };
            WingBone(wing, root, elbow, 0.065f, bone);
            WingBone(wing, elbow, wrist, 0.055f, bone);
            foreach (var t in tips) WingBone(wing, wrist, t, 0.026f, bone);
            Spike(wing, "WingClaw", wrist, new Vector3(0.15f, 1f, -0.1f), 0.16f, 0.05f, claw);
            if (_wingMesh == null)
            {
                Vector3 body = new Vector3(0.06f, -0.42f, 0.04f);
                // The edge, round from the elbow: root, body, then each finger tip with a scallop pulled in toward the wrist.
                var edge = new List<Vector3> { elbow, root, body };
                var tipsIn = new List<Vector3>(tips);
                tipsIn.Reverse();
                Vector3 prev = body;
                foreach (var t in tipsIn)
                {
                    Vector3 mid = (prev + t) / 2f;
                    edge.Add(mid + (wrist - mid) * 0.22f);
                    edge.Add(t);
                    prev = t;
                }
                var verts = new List<Vector3>();
                var tris = new List<int>();
                for (int i = 0; i + 1 < edge.Count; i++)
                    foreach (bool back in new[] { false, true })
                    {
                        int v = verts.Count;
                        verts.Add(wrist);
                        verts.Add(back ? edge[i + 1] : edge[i]);
                        verts.Add(back ? edge[i] : edge[i + 1]);
                        tris.AddRange(new[] { v, v + 1, v + 2 });
                    }
                var mesh = new Mesh { name = "NpcDragonWing" };
                mesh.SetVertices(verts);
                mesh.SetTriangles(tris, 0);
                mesh.SetUVs(0, new List<Vector2>(new Vector2[verts.Count]));
                mesh.RecalculateNormals();
                mesh.RecalculateBounds();
                Directory.CreateDirectory(NpcDir);
                AssetDatabase.CreateAsset(mesh, NpcDir + "/DragonWing.asset");
                _wingMesh = mesh;
            }
            var mgo = new GameObject("WingMembrane");
            mgo.transform.SetParent(wing, false);
            mgo.AddComponent<MeshFilter>().sharedMesh = _wingMesh;
            mgo.AddComponent<MeshRenderer>().sharedMaterial = membrane;
        }

        private static void WingBone(Transform wing, Vector3 a, Vector3 b, float width, Material mat)
        {
            Vector3 dir = b - a;
            NP(wing, "WingBone", CylMesh(), (a + b) / 2f, new Vector3(width, dir.magnitude / 2f, width), mat, Quaternion.FromToRotation(Vector3.up, dir).eulerAngles);
        }

        /// <summary>
        /// A skirt, coat tails, a tunic's skirt or armour's tassets on the hips: a flared tube whose top fits the waist
        /// (just inside the belt, so it meets the torso with no pinch) and whose foot is 'bottom' wide and deep.
        /// </summary>
        private static GameObject Flare(Transform hips, string name, float w, float d, Vector2 bottom, float yTop, float yBottom, Material mat)
        {
            float kx = Mathf.Clamp(w * 1.03f / bottom.x, 0.2f, 1f), kz = Mathf.Clamp(d * 1.05f / bottom.y, 0.2f, 1f);
            return NP(hips, name, FrustumMesh(kx, kz), new Vector3(0, (yTop + yBottom) / 2f, 0), new Vector3(bottom.x, yTop - yBottom, bottom.y), mat);
        }

        /// <summary>Radius 0.5 at the foot (y -0.5), kx and kz of that at the top (y 0.5), 8 sides, closed (shared per shape).</summary>
        private static Mesh FrustumMesh(float kx, float kz)
        {
            kx = Mathf.Round(kx * 20f) / 20f;
            kz = Mathf.Round(kz * 20f) / 20f;
            var t = new List<Vector3>();
            const int sides = 8;
            for (int s = 0; s < sides; s++)
            {
                Vector3 a = Ring(s, sides, 0.5f, -0.5f), b = Ring(s + 1, sides, 0.5f, -0.5f);
                Vector3 c = Ring(s + 1, sides, 0.5f, 0.5f), e = Ring(s, sides, 0.5f, 0.5f);
                c.x *= kx; c.z *= kz; e.x *= kx; e.z *= kz;
                Quad(t, a, b, c, e);
                t.Add(new Vector3(0, 0.5f, 0)); t.Add(e); t.Add(c);
                t.Add(new Vector3(0, -0.5f, 0)); t.Add(a); t.Add(b);
            }
            return SaveMesh("PSX_Flare_" + Mathf.RoundToInt(kx * 100f) + "_" + Mathf.RoundToInt(kz * 100f), t, Vector3.zero);
        }

        /// <summary>A person's face: head, ears, nose, eyes and brows, mouth, hair and beard.</summary>
        private static void BuildHumanFace(Transform h, NpcLook L, Material skin, Material hairMat, Material beardMat)
        {
            NP(h, "HeadBall", BlobMesh(), new Vector3(0, 0.25f, 0), new Vector3(0.46f, 0.5f, 0.46f), skin);
            foreach (float x in new[] { -1f, 1f }) NP(h, "Ear", BlobMesh(), new Vector3(x * 0.232f, 0.25f, 0.01f), new Vector3(0.05f, 0.1f, 0.07f), skin);
            NP(h, "Nose", BlobMesh(), new Vector3(0, 0.22f, -0.235f), new Vector3(0.065f, L.build == NpcBuild.Elder ? 0.09f : 0.07f, 0.07f),
               NpcMat(L, "Nose", L.stony ? new Color(0.44f, 0.42f, 0.4f) : Color.Lerp(L.skin, new Color(0.7f, 0.35f, 0.3f), 0.15f)));
            var eyeMat = NpcMat(L, "Eyes", L.ghost || L.glowEyes ? (L.glowEyes ? L.gem : new Color(0.4f, 0.95f, 0.9f)) : L.eyes, L.glowEyes || L.ghost ? 0.9f : 0f);
            var shine = NpcMat(L, "EyeShine", Color.white, 0.3f);
            foreach (float x in new[] { -1f, 1f })
            {
                NP(h, "Eye", BlobMesh(), new Vector3(x * 0.077f, 0.275f, -0.205f), new Vector3(0.055f, 0.068f, 0.035f), eyeMat);
                if (!L.glowEyes) NP(h, "EyeShine", BlobMesh(), new Vector3(x * 0.077f - 0.012f, 0.29f, -0.222f), Vector3.one * 0.018f, shine);
                NBox(h, "Brow", new Vector3(x * 0.08f, 0.335f, -0.206f), new Vector3(0.085f, 0.02f, 0.02f), L.beardColor.r < 0f ? hairMat : beardMat, new Vector3(0, 0, x * L.brows));
            }
            NBox(h, "Mouth", new Vector3(0, 0.165f, -0.214f), new Vector3(0.075f, 0.013f, 0.01f), NpcMat(L, "Mouth", new Color(0.42f, 0.18f, 0.16f)));

            // Hair (under any hat).
            bool hooded = L.hat == NpcHat.Hood || L.hat == NpcHat.Kerchief || L.hat == NpcHat.Turban || L.hat == NpcHat.Bonnet || L.hat == NpcHat.Helmet ||
                          L.hat == NpcHat.PlumedHelmet || L.hat == NpcHat.MinerLamp || L.hat == NpcHat.FurCap;
            if (L.hairStyle != NpcHair.Bald && !(hooded && L.hairStyle == NpcHair.Short))
                NP(h, "Hair", BlobMesh(), new Vector3(0, 0.31f, 0.025f), new Vector3(0.49f, 0.42f, 0.49f), hairMat);
            switch (L.hairStyle)
            {
                case NpcHair.Bald:
                    if (L.beard != NpcBeard.None || L.build == NpcBuild.Elder)
                        foreach (float x in new[] { -1f, 1f }) NP(h, "Tuft", BlobMesh(), new Vector3(x * 0.21f, 0.26f, 0.07f), new Vector3(0.1f, 0.12f, 0.14f), hairMat);
                    break;
                case NpcHair.Long:
                    NBox(h, "HairBack", new Vector3(0, 0.08f, 0.13f), new Vector3(0.42f, 0.5f, 0.12f), hairMat);
                    break;
                case NpcHair.Bun:
                    NP(h, "Bun", BlobMesh(), new Vector3(0, 0.43f, 0.17f), Vector3.one * 0.19f, hairMat);
                    break;
                case NpcHair.Ponytail:
                    NP(h, "Ponytail", CylMesh(), new Vector3(0, 0.17f, 0.26f), new Vector3(0.09f, 0.18f, 0.09f), hairMat, new Vector3(22f, 0, 0));
                    break;
                case NpcHair.Wild:
                    for (int k = 0; k < 7; k++)
                    {
                        float a = k * 51.4f;
                        Vector3 dir = Quaternion.Euler(0, a, 0) * new Vector3(0, 0.6f, 0.75f);
                        NP(h, "Spike", ConeMesh(), new Vector3(0, 0.33f, 0.03f) + dir * 0.2f, new Vector3(0.13f, 0.22f, 0.13f), hairMat,
                           Quaternion.FromToRotation(Vector3.up, dir).eulerAngles);
                    }
                    break;
                case NpcHair.Braids:
                    foreach (float x in new[] { -1f, 1f })
                    {
                        NP(h, "Braid", CylMesh(), new Vector3(x * 0.19f, 0.02f, -0.02f), new Vector3(0.075f, 0.2f, 0.075f), hairMat);
                        NP(h, "BraidTie", BlobMesh(), new Vector3(x * 0.19f, -0.19f, -0.02f), Vector3.one * 0.06f, NpcMat(L, "Tie", L.trim));
                    }
                    break;
            }

            // Beard and moustache.
            switch (L.beard)
            {
                case NpcBeard.Long:
                    NP(h, "Beard", ConeMesh(), new Vector3(0, 0.0f, -0.13f), new Vector3(0.32f, 0.46f, 0.24f), beardMat, new Vector3(180f, 0, 0));
                    break;
                case NpcBeard.Short:
                    NP(h, "Beard", BlobMesh(), new Vector3(0, 0.12f, -0.13f), new Vector3(0.33f, 0.22f, 0.25f), beardMat);
                    break;
                case NpcBeard.Sideburns:
                    foreach (float x in new[] { -1f, 1f }) NBox(h, "Sideburn", new Vector3(x * 0.215f, 0.2f, -0.04f), new Vector3(0.05f, 0.15f, 0.09f), beardMat);
                    break;
            }
            if (L.beard == NpcBeard.Long || L.beard == NpcBeard.Short || L.beard == NpcBeard.Mustache || L.beard == NpcBeard.Handlebar)
                foreach (float x in new[] { -1f, 1f })
                {
                    NP(h, "Mustache", BlobMesh(), new Vector3(x * 0.052f, 0.19f, -0.225f), new Vector3(0.085f, 0.036f, 0.04f), beardMat, new Vector3(0, 0, x * -14f));
                    if (L.beard == NpcBeard.Handlebar)
                        NP(h, "MustacheTip", ConeMesh(), new Vector3(x * 0.11f, 0.215f, -0.215f), new Vector3(0.03f, 0.06f, 0.03f), beardMat, new Vector3(0, 0, x * -40f));
                }
        }

        /// <summary>The hat. Returns its height above the top of the head.</summary>
        private static float BuildHat(Transform h, NpcLook L, Material gold, Material metal, Material dark)
        {
            if (L.hat == NpcHat.None) return 0f;
            var hp = Pivot(h, "Hat", Vector3.zero);
            hp.localScale = Vector3.one * L.hatScale;
            var hm = NpcMat(L, "Hat", L.hatColor);
            var band = NpcMat(L, "HatBand", L.trim);
            float rise = 0f;
            switch (L.hat)
            {
                case NpcHat.Pointed:
                case NpcHat.StarHat:
                    NP(hp, "Brim", CylMesh(), new Vector3(0, 0.44f, 0), new Vector3(0.8f, 0.025f, 0.8f), hm);
                    NP(hp, "Band", CylMesh(), new Vector3(0, 0.5f, 0), new Vector3(0.47f, 0.04f, 0.47f), band);
                    NP(hp, "Cone", ConeMesh(), new Vector3(0, 0.86f, 0.03f), new Vector3(0.47f, 0.82f, 0.47f), hm, new Vector3(-7f, 0, 0));
                    if (L.hat == NpcHat.StarHat)
                        for (int k = 0; k < 5; k++)
                            NP(hp, "HatStar", GemMesh(), new Vector3(Mathf.Sin(k * 2.4f) * 0.13f * (1f - k * 0.15f), 0.62f + k * 0.11f, -0.16f + k * 0.03f), new Vector3(0.05f, 0.06f, 0.02f), gold, new Vector3(90f, 0, 0));
                    rise = 0.8f;
                    break;
                case NpcHat.Crooked:
                    NP(hp, "Brim", CylMesh(), new Vector3(0, 0.44f, 0), new Vector3(0.82f, 0.025f, 0.82f), hm);
                    NP(hp, "Cone", ConeMesh(), new Vector3(0, 0.72f, 0), new Vector3(0.47f, 0.56f, 0.47f), hm);
                    NP(hp, "Tip", ConeMesh(), new Vector3(0, 1.04f, 0.09f), new Vector3(0.28f, 0.42f, 0.28f), hm, new Vector3(28f, 0, 0));
                    NP(hp, "Band", CylMesh(), new Vector3(0, 0.5f, 0), new Vector3(0.47f, 0.04f, 0.47f), band);
                    rise = 0.75f;
                    break;
                case NpcHat.Hood:
                    NP(hp, "Hood", BlobMesh(), new Vector3(0, 0.29f, 0.1f), new Vector3(0.58f, 0.62f, 0.52f), hm);
                    NP(hp, "HoodTip", ConeMesh(), new Vector3(0, 0.33f, 0.33f), new Vector3(0.2f, 0.3f, 0.2f), hm, new Vector3(65f, 0, 0));
                    rise = 0.06f;
                    break;
                case NpcHat.FlatCap:
                    NP(hp, "Cap", BlobMesh(), new Vector3(0, 0.43f, 0.02f), new Vector3(0.52f, 0.2f, 0.54f), hm);
                    NBox(hp, "Peak", new Vector3(0, 0.41f, -0.25f), new Vector3(0.34f, 0.025f, 0.16f), hm, new Vector3(12f, 0, 0));
                    rise = 0.05f;
                    break;
                case NpcHat.Cowboy:
                    NP(hp, "Brim", CylMesh(), new Vector3(0, 0.44f, 0), new Vector3(0.95f, 0.02f, 0.86f), hm);
                    foreach (float x in new[] { -1f, 1f }) NBox(hp, "BrimCurl", new Vector3(x * 0.42f, 0.47f, 0), new Vector3(0.14f, 0.02f, 0.6f), hm, new Vector3(0, 0, x * -28f));
                    NP(hp, "Crown", CylMesh(), new Vector3(0, 0.57f, 0), new Vector3(0.42f, 0.13f, 0.38f), hm);
                    NP(hp, "Band", CylMesh(), new Vector3(0, 0.47f, 0), new Vector3(0.43f, 0.03f, 0.39f), dark);
                    NBox(hp, "Dent", new Vector3(0, 0.7f, 0), new Vector3(0.05f, 0.02f, 0.28f), dark);
                    rise = 0.22f;
                    break;
                case NpcHat.TopHat:
                    NP(hp, "Brim", CylMesh(), new Vector3(0, 0.44f, 0), new Vector3(0.62f, 0.02f, 0.62f), hm);
                    NP(hp, "Crown", CylMesh(), new Vector3(0, 0.66f, 0), new Vector3(0.4f, 0.22f, 0.4f), hm);
                    NP(hp, "Band", CylMesh(), new Vector3(0, 0.49f, 0), new Vector3(0.41f, 0.04f, 0.41f), band);
                    rise = 0.4f;
                    break;
                case NpcHat.Bowler:
                    NP(hp, "Brim", CylMesh(), new Vector3(0, 0.43f, 0), new Vector3(0.6f, 0.02f, 0.6f), hm);
                    NP(hp, "Dome", BlobMesh(), new Vector3(0, 0.5f, 0), new Vector3(0.47f, 0.32f, 0.47f), hm);
                    NP(hp, "Band", CylMesh(), new Vector3(0, 0.46f, 0), new Vector3(0.46f, 0.03f, 0.46f), band);
                    rise = 0.17f;
                    break;
                case NpcHat.Helmet:
                case NpcHat.PlumedHelmet:
                    NP(hp, "Helmet", BlobMesh(), new Vector3(0, 0.42f, 0.02f), new Vector3(0.53f, 0.38f, 0.53f), metal);
                    NBox(hp, "NoseGuard", new Vector3(0, 0.3f, -0.235f), new Vector3(0.035f, 0.12f, 0.02f), metal);
                    NP(hp, "Rim", CylMesh(), new Vector3(0, 0.35f, 0.02f), new Vector3(0.54f, 0.025f, 0.54f), NpcMat(L, "HatBand", L.hatColor));
                    if (L.hat == NpcHat.PlumedHelmet)
                        NP(hp, "Plume", ConeMesh(), new Vector3(0, 0.7f, 0.06f), new Vector3(0.12f, 0.36f, 0.16f), NpcMat(L, "Plume", L.trim), new Vector3(-22f, 0, 0));
                    rise = L.hat == NpcHat.PlumedHelmet ? 0.38f : 0.12f;
                    break;
                case NpcHat.Kerchief:
                    NP(hp, "Kerchief", BlobMesh(), new Vector3(0, 0.34f, 0.04f), new Vector3(0.51f, 0.38f, 0.51f), hm);
                    NBox(hp, "Knot", new Vector3(0, 0.3f, 0.26f), new Vector3(0.08f, 0.12f, 0.05f), hm, new Vector3(-20f, 0, 0));
                    rise = 0.04f;
                    break;
                case NpcHat.Circlet:
                    NP(hp, "Circlet", CylMesh(), new Vector3(0, 0.37f, 0), new Vector3(0.495f, 0.02f, 0.495f), NpcMat(L, "Circlet", L.hatColor, 0.15f));
                    NP(hp, "CircletGem", GemMesh(), new Vector3(0, 0.39f, -0.25f), new Vector3(0.07f, 0.11f, 0.04f), NpcMat(L, "Gem", L.gem, 0.7f), new Vector3(90f, 0, 0));
                    rise = 0f;
                    break;
                case NpcHat.Ranger:
                    NP(hp, "Brim", CylMesh(), new Vector3(0, 0.44f, 0), new Vector3(1f, 0.02f, 1f), hm);
                    NP(hp, "Crown", BlobMesh(), new Vector3(0, 0.52f, 0), new Vector3(0.45f, 0.22f, 0.45f), hm);
                    NP(hp, "Feather", ConeMesh(), new Vector3(0.21f, 0.63f, 0.1f), new Vector3(0.05f, 0.32f, 0.07f), NpcMat(L, "Plume", L.trim), new Vector3(0, 0, -32f));
                    rise = 0.2f;
                    break;
                case NpcHat.Conductor:
                case NpcHat.Captain:
                    NP(hp, "Crown", CylMesh(), new Vector3(0, 0.5f, 0), new Vector3(0.47f, 0.075f, 0.47f), hm);
                    NP(hp, "Top", CylMesh(), new Vector3(0, 0.57f, 0), new Vector3(L.hat == NpcHat.Captain ? 0.58f : 0.5f, 0.018f, L.hat == NpcHat.Captain ? 0.58f : 0.5f),
                       L.hat == NpcHat.Captain ? NpcMat(L, "Cap", new Color(0.92f, 0.92f, 0.9f)) : hm);
                    NBox(hp, "Visor", new Vector3(0, 0.45f, -0.25f), new Vector3(0.3f, 0.02f, 0.15f), dark, new Vector3(14f, 0, 0));
                    NP(hp, "Band", CylMesh(), new Vector3(0, 0.47f, 0), new Vector3(0.48f, 0.022f, 0.48f), band);
                    NP(hp, "CapBadge", GemMesh(), new Vector3(0, 0.51f, -0.24f), new Vector3(0.06f, 0.07f, 0.02f), gold, new Vector3(90f, 0, 0));
                    rise = 0.1f;
                    break;
                case NpcHat.MinerLamp:
                    NP(hp, "HardHat", BlobMesh(), new Vector3(0, 0.42f, 0.01f), new Vector3(0.53f, 0.32f, 0.53f), hm);
                    NP(hp, "Brim", CylMesh(), new Vector3(0, 0.37f, 0.01f), new Vector3(0.6f, 0.016f, 0.6f), hm);
                    NP(hp, "Lamp", CylMesh(), new Vector3(0, 0.44f, -0.27f), new Vector3(0.1f, 0.04f, 0.1f), metal, new Vector3(90f, 0, 0));
                    NP(hp, "LampGlow", CylMesh(), new Vector3(0, 0.44f, -0.31f), new Vector3(0.075f, 0.005f, 0.075f), NpcMat(L, "LampGlow", new Color(1f, 0.92f, 0.6f), 1.2f), new Vector3(90f, 0, 0));
                    rise = 0.1f;
                    break;
                case NpcHat.Bonnet:
                    NP(hp, "Bonnet", BlobMesh(), new Vector3(0, 0.31f, 0.08f), new Vector3(0.53f, 0.52f, 0.48f), hm);
                    foreach (float x in new[] { -1f, 1f }) NBox(hp, "BonnetSide", new Vector3(x * 0.25f, 0.27f, -0.12f), new Vector3(0.04f, 0.38f, 0.16f), hm);
                    NBox(hp, "BonnetTop", new Vector3(0, 0.48f, -0.12f), new Vector3(0.54f, 0.05f, 0.16f), hm);
                    NBox(hp, "Ribbon", new Vector3(0, 0.06f, -0.12f), new Vector3(0.3f, 0.025f, 0.02f), band);
                    rise = 0.05f;
                    break;
                case NpcHat.FurCap:
                    NP(hp, "Fur", CylMesh(), new Vector3(0, 0.47f, 0), new Vector3(0.54f, 0.14f, 0.54f), NpcMat(L, "Fur", new Color(0.93f, 0.93f, 0.95f)));
                    NP(hp, "Crown", BlobMesh(), new Vector3(0, 0.6f, 0), new Vector3(0.48f, 0.16f, 0.48f), hm);
                    rise = 0.2f;
                    break;
                case NpcHat.Turban:
                    NP(hp, "Wrap1", BlobMesh(), new Vector3(0, 0.42f, 0), new Vector3(0.55f, 0.26f, 0.55f), hm);
                    NP(hp, "Wrap2", BlobMesh(), new Vector3(0, 0.53f, 0.01f), new Vector3(0.47f, 0.22f, 0.47f), hm, new Vector3(0, 0, 8f));
                    NP(hp, "TurbanGem", GemMesh(), new Vector3(0, 0.45f, -0.275f), new Vector3(0.07f, 0.1f, 0.04f), NpcMat(L, "Gem", L.gem, 0.6f), new Vector3(90f, 0, 0));
                    rise = 0.15f;
                    break;
                case NpcHat.Laurel:
                    for (int k = 0; k < 10; k++)
                    {
                        float a = k * 36f * Mathf.Deg2Rad;
                        NP(hp, "LaurelLeaf", GemMesh(), new Vector3(Mathf.Sin(a) * 0.245f, 0.39f, Mathf.Cos(a) * 0.245f), new Vector3(0.05f, 0.1f, 0.03f), NpcMat(L, "Laurel", L.hatColor, 0.2f),
                           new Vector3(0, k * 36f, 60f));
                    }
                    rise = 0f;
                    break;
                case NpcHat.FlowerCrown:
                    Color[] petals = { new Color(1f, 0.6f, 0.75f), new Color(1f, 0.95f, 0.95f), new Color(1f, 0.85f, 0.3f) };
                    for (int k = 0; k < 8; k++)
                    {
                        float a = k * 45f * Mathf.Deg2Rad;
                        Vector3 p = new Vector3(Mathf.Sin(a) * 0.245f, 0.4f, Mathf.Cos(a) * 0.245f);
                        NP(hp, "Blossom", BlobMesh(), p, Vector3.one * 0.08f, NpcMat(L, "Petal", petals[k % 3], 0.1f));
                        NP(hp, "CrownLeaf", GemMesh(), p + new Vector3(0, -0.02f, 0), new Vector3(0.06f, 0.09f, 0.02f), NpcMat(L, "Leaf", new Color(0.3f, 0.6f, 0.25f)), new Vector3(0, k * 45f + 20f, 70f));
                    }
                    rise = 0.03f;
                    break;
                case NpcHat.Veil:
                    NP(hp, "VeilHat", CylMesh(), new Vector3(0, 0.47f, 0.02f), new Vector3(0.36f, 0.04f, 0.36f), hm);
                    NBox(hp, "Veil", new Vector3(0, 0.17f, 0.17f), new Vector3(0.52f, 0.6f, 0.05f), hm);
                    foreach (float x in new[] { -1f, 1f }) NBox(hp, "VeilSide", new Vector3(x * 0.25f, 0.2f, 0.02f), new Vector3(0.04f, 0.5f, 0.3f), hm);
                    rise = 0.04f;
                    break;
                case NpcHat.Straw:
                    NP(hp, "Brim", CylMesh(), new Vector3(0, 0.44f, 0), new Vector3(1f, 0.02f, 1f), hm);
                    NP(hp, "Crown", CylMesh(), new Vector3(0, 0.52f, 0), new Vector3(0.43f, 0.09f, 0.43f), hm);
                    NP(hp, "Band", CylMesh(), new Vector3(0, 0.47f, 0), new Vector3(0.44f, 0.03f, 0.44f), band);
                    rise = 0.13f;
                    break;
                case NpcHat.Leaves:
                    // A tree spirit's crown: clumps of leaves with a few bare twigs poking out.
                    var leaf = NpcMat(L, "Leaves", L.hatColor);
                    var leaf2 = NpcMat(L, "Leaves", Color.Lerp(L.hatColor, new Color(0.7f, 0.85f, 0.3f), 0.35f));
                    for (int k = 0; k < 7; k++)
                    {
                        float a = k * 51.4f * Mathf.Deg2Rad;
                        NP(hp, "LeafClump", BlobMesh(), new Vector3(Mathf.Sin(a) * 0.24f, 0.48f + (k % 2) * 0.08f, Mathf.Cos(a) * 0.24f), Vector3.one * (0.28f + (k % 3) * 0.04f), k % 2 == 0 ? leaf : leaf2);
                    }
                    NP(hp, "LeafTop", BlobMesh(), new Vector3(0, 0.66f, 0), Vector3.one * 0.36f, leaf);
                    for (int k = 0; k < 3; k++)
                        NP(hp, "Twig", ConeMesh(), new Vector3((k - 1) * 0.2f, 0.82f, 0.05f), new Vector3(0.05f, 0.3f, 0.05f), NpcMat(L, "Skin", L.skin), new Vector3(0, 0, (k - 1) * -30f));
                    rise = 0.45f;
                    break;
            }
            return rise * L.hatScale;
        }

        /// <summary>One arm: shoulder (resting a little out from the body), upper arm and sleeve, elbow, forearm and hand. Returns the hand.</summary>
        private static Transform BuildArm(Transform spine, string side, float sx, NpcShape B, NpcLook L, NpcItem item, Material sleeveMat, Material hands)
        {
            bool longItem = LongItem(item), front = HeldInFront(item);
            var shoulder = Pivot(spine, "Shoulder" + side, new Vector3(sx * B.sh, 0.6f, 0), new Vector3(front ? 10f : 0f, 0, sx * (longItem ? 12f : 8f)));
            var arm = Pivot(shoulder, "Arm" + side, Vector3.zero);
            float a = B.arm;
            bool robeSleeve = L.outfit == NpcOutfit.Robe || L.outfit == NpcOutfit.Dress;
            Material upper = L.outfit == NpcOutfit.Vest || L.outfit == NpcOutfit.Overalls ? NpcMat(L, "Second", L.second) :
                             L.outfit == NpcOutfit.Armor ? NpcMat(L, "Metal", new Color(0.62f, 0.64f, 0.68f)) : L.outfit == NpcOutfit.Bark ? hands : sleeveMat;
            NP(arm, "UpperArm", CylMesh(), new Vector3(0, -0.19f, 0), new Vector3(0.15f * a, 0.19f, 0.15f * a), upper);
            var elbow = Pivot(arm, "Elbow" + side, new Vector3(0, -0.38f, 0), new Vector3(longItem ? 62f : (front ? 78f : 6f), 0, 0));
            NP(elbow, "Forearm", CylMesh(), new Vector3(0, -0.16f, 0), new Vector3(0.13f * a, 0.16f, 0.13f * a), upper);
            if (robeSleeve) NP(elbow, "Sleeve", ConeMesh(), new Vector3(0, -0.2f, 0), new Vector3(0.3f * a, 0.4f, 0.3f * a), upper);
            if (L.furTrim) NP(elbow, "Cuff", CylMesh(), new Vector3(0, -0.32f, 0), new Vector3(0.18f * a, 0.03f, 0.18f * a), NpcMat(L, "Fur", new Color(0.93f, 0.93f, 0.95f)));
            var hand = Pivot(elbow, "Hand" + side, new Vector3(0, -0.36f, 0));
            NP(hand, "Hand", BlobMesh(), Vector3.zero, new Vector3(0.13f * a, 0.14f * a, 0.11f * a), hands);
            return hand;
        }

        /// <summary>What the NPC carries, held in 'hand' but built upright (staffs stand straight however the arm hangs).</summary>
        private static void BuildItem(Transform hand, Transform model, NpcItem item, NpcLook L, float sx)
        {
            var it = Child(hand, "Item_" + item, Vector3.zero);
            it.gameObject.isStatic = false;
            it.rotation = model.rotation;
            it.position = hand.position;
            var wood = NpcMat(L, "Wood", new Color(0.5f, 0.32f, 0.17f));
            var darkWood = NpcMat(L, "DarkWood", new Color(0.26f, 0.17f, 0.1f));
            var metal = NpcMat(L, "Metal", new Color(0.62f, 0.64f, 0.68f));
            var iron = NpcMat(L, "Iron", new Color(0.25f, 0.24f, 0.26f));
            var gold = NpcMat(L, "Gold", new Color(0.95f, 0.78f, 0.3f), 0.15f);
            var gem = NpcMat(L, "Gem", L.gem, 0.8f);
            var paper = NpcMat(L, "Paper", new Color(0.93f, 0.88f, 0.74f));
            var warm = NpcMat(L, "LampGlow", new Color(1f, 0.85f, 0.45f), 1.1f);
            var cover = NpcMat(L, "BookCover", Color.Lerp(L.main, new Color(0.35f, 0.15f, 0.1f), 0.4f));
            switch (item)
            {
                case NpcItem.Staff:
                    NP(it, "Pole", CylMesh(), new Vector3(0, -0.02f, 0), new Vector3(0.075f, 1.06f, 0.075f), wood);
                    NP(it, "StaffGem", GemMesh(), new Vector3(0, 1.17f, 0), new Vector3(0.2f, 0.3f, 0.2f), gem);
                    foreach (float x in new[] { -1f, 1f }) NP(it, "Prong", ConeMesh(), new Vector3(x * 0.08f, 1.08f, 0), new Vector3(0.04f, 0.18f, 0.04f), gold, new Vector3(0, 0, x * -20f));
                    break;
                case NpcItem.StarStaff:
                    NP(it, "Pole", CylMesh(), new Vector3(0, 0.08f, 0), new Vector3(0.08f, 1.18f, 0.08f), NpcMat(L, "Silverwood", new Color(0.78f, 0.78f, 0.82f)));
                    foreach (float x in new[] { -1f, 1f }) NP(it, "Crescent", ConeMesh(), new Vector3(x * 0.13f, 1.33f, 0), new Vector3(0.05f, 0.32f, 0.05f), gold, new Vector3(0, 0, x * -28f));
                    NP(it, "StarCrystal", GemMesh(), new Vector3(0, 1.58f, 0), new Vector3(0.24f, 0.4f, 0.24f), gem);
                    NP(it, "StarRing", CylMesh(), new Vector3(0, 1.58f, 0), new Vector3(0.44f, 0.008f, 0.44f), gold, new Vector3(20f, 0, 15f));
                    break;
                case NpcItem.FlameRod:
                    NP(it, "Rod", CylMesh(), new Vector3(0, 0.2f, 0), new Vector3(0.07f, 0.36f, 0.07f), iron);
                    NP(it, "Cup", ConeMesh(), new Vector3(0, 0.6f, 0), new Vector3(0.24f, 0.16f, 0.24f), gold, new Vector3(180f, 0, 0));
                    NP(it, "Flame", ConeMesh(), new Vector3(0, 0.78f, 0), new Vector3(0.18f, 0.32f, 0.18f), NpcMat(L, "Flame", new Color(1f, 0.45f, 0.1f), 1.2f));
                    NP(it, "FlameCore", ConeMesh(), new Vector3(0, 0.74f, 0), new Vector3(0.09f, 0.18f, 0.09f), NpcMat(L, "FlameCore", new Color(1f, 0.92f, 0.6f), 1.3f));
                    break;
                case NpcItem.IceStaff:
                    NP(it, "Pole", CylMesh(), new Vector3(0, -0.02f, 0), new Vector3(0.075f, 1.06f, 0.075f), NpcMat(L, "Silverwood", new Color(0.78f, 0.82f, 0.88f)));
                    for (int k = 0; k < 3; k++)
                        NP(it, "Icicle", GemMesh(), new Vector3((k - 1) * 0.07f, 1.2f + (k == 1 ? 0.08f : 0f), 0), new Vector3(0.12f, k == 1 ? 0.42f : 0.3f, 0.12f), gem, new Vector3(0, k * 40f, (k - 1) * -16f));
                    break;
                case NpcItem.SparkRod:
                    NP(it, "Rod", CylMesh(), new Vector3(0, 0.22f, 0), new Vector3(0.07f, 0.4f, 0.07f), NpcMat(L, "Copper", new Color(0.78f, 0.45f, 0.25f)));
                    for (int k = 0; k < 2; k++) NP(it, "Coil", CylMesh(), new Vector3(0, 0.4f + k * 0.14f, 0), new Vector3(0.16f, 0.015f, 0.16f), gold);
                    NP(it, "Spark", GemMesh(), new Vector3(0, 0.78f, 0), new Vector3(0.16f, 0.26f, 0.16f), gem, new Vector3(0, 30f, 0));
                    break;
                case NpcItem.VineStaff:
                    var vine = NpcMat(L, "Vine", new Color(0.35f, 0.42f, 0.18f));
                    NP(it, "Pole", CylMesh(), new Vector3(0, -0.02f, 0), new Vector3(0.07f, 1.06f, 0.07f), wood, new Vector3(0, 0, 2f));
                    NP(it, "Vine", CylMesh(), new Vector3(0.03f, 0.1f, 0), new Vector3(0.04f, 0.95f, 0.04f), vine, new Vector3(4f, 0, -3f));
                    NP(it, "Blossom", BlobMesh(), new Vector3(0, 1.15f, 0), new Vector3(0.26f, 0.16f, 0.26f), NpcMat(L, "Petal", new Color(1f, 0.6f, 0.75f), 0.2f));
                    NP(it, "BlossomHeart", BlobMesh(), new Vector3(0, 1.21f, 0), Vector3.one * 0.09f, NpcMat(L, "Pollen", new Color(1f, 0.85f, 0.3f), 0.4f));
                    for (int k = 0; k < 3; k++)
                        NP(it, "VineLeaf", GemMesh(), new Vector3(Mathf.Sin(k * 2.1f) * 0.09f, 0.5f + k * 0.2f, Mathf.Cos(k * 2.1f) * 0.09f), new Vector3(0.08f, 0.14f, 0.03f), NpcMat(L, "Leaf", new Color(0.3f, 0.6f, 0.25f)), new Vector3(0, k * 120f, 50f));
                    break;
                case NpcItem.SkullCane:
                    NP(it, "Cane", CylMesh(), new Vector3(0, -0.42f, 0), new Vector3(0.06f, 0.47f, 0.06f), NpcMat(L, "Ebony", new Color(0.12f, 0.1f, 0.12f)));
                    NP(it, "CaneSkull", BlobMesh(), new Vector3(0, 0.1f, 0), new Vector3(0.17f, 0.16f, 0.19f), NpcMat(L, "Bone", new Color(0.88f, 0.85f, 0.74f)));
                    foreach (float x in new[] { -1f, 1f }) NP(it, "SkullEye", BlobMesh(), new Vector3(x * 0.04f, 0.12f, -0.085f), Vector3.one * 0.04f, gem);
                    break;
                case NpcItem.BalanceStaff:
                    NP(it, "Pole", CylMesh(), new Vector3(0, -0.02f, 0), new Vector3(0.075f, 1.06f, 0.075f), wood);
                    NBox(it, "Beam", new Vector3(0, 1.04f, 0), new Vector3(0.52f, 0.03f, 0.03f), gold);
                    foreach (float x in new[] { -1f, 1f })
                    {
                        NBox(it, "String", new Vector3(x * 0.24f, 0.95f, 0), new Vector3(0.008f, 0.18f, 0.008f), gold);
                        NP(it, "Pan", CylMesh(), new Vector3(x * 0.24f, 0.86f, 0), new Vector3(0.17f, 0.012f, 0.17f), gold);
                    }
                    NP(it, "SunDisc", GemMesh(), new Vector3(0, 1.17f, 0), new Vector3(0.18f, 0.22f, 0.08f), gem);
                    break;
                case NpcItem.OpenBook:
                    // Floating open over the upturned hand, glowing.
                    NBox(it, "BookCover", new Vector3(0, 0.12f, -0.12f), new Vector3(0.44f, 0.02f, 0.3f), cover);
                    foreach (float x in new[] { -1f, 1f })
                        NBox(it, "Pages", new Vector3(x * 0.1f, 0.15f, -0.12f), new Vector3(0.2f, 0.025f, 0.28f), NpcMat(L, "MagicPaper", new Color(1f, 0.95f, 0.78f), 0.35f), new Vector3(0, 0, x * -12f));
                    NP(it, "BookGlow", GemMesh(), new Vector3(0, 0.32f, -0.12f), new Vector3(0.08f, 0.12f, 0.08f), gem);
                    break;
                case NpcItem.Halberd:
                    NP(it, "Pole", CylMesh(), new Vector3(0, 0.05f, 0), new Vector3(0.07f, 1.16f, 0.07f), darkWood);
                    NBox(it, "Blade", new Vector3(0.1f, 1.04f, 0), new Vector3(0.22f, 0.3f, 0.02f), metal);
                    NP(it, "Spike", ConeMesh(), new Vector3(0, 1.32f, 0), new Vector3(0.07f, 0.24f, 0.07f), metal);
                    break;
                case NpcItem.Flag:
                    NP(it, "Pole", CylMesh(), new Vector3(0, 0.02f, 0), new Vector3(0.06f, 1.1f, 0.06f), darkWood);
                    NBox(it, "FlagCloth", new Vector3(0.25f * -sx, 0.88f, 0), new Vector3(0.46f, 0.32f, 0.02f), NpcMat(L, "WhiteFlag", new Color(0.95f, 0.95f, 0.93f)));
                    NP(it, "Finial", BlobMesh(), new Vector3(0, 1.13f, 0), Vector3.one * 0.07f, gold);
                    break;
                case NpcItem.Pitchfork:
                    NP(it, "Pole", CylMesh(), new Vector3(0, -0.04f, 0), new Vector3(0.06f, 1.02f, 0.06f), wood);
                    NBox(it, "ForkBar", new Vector3(0, 0.98f, 0), new Vector3(0.26f, 0.03f, 0.03f), iron);
                    for (int k = -1; k <= 1; k++) NP(it, "Tine", ConeMesh(), new Vector3(k * 0.11f, 1.12f, 0), new Vector3(0.03f, 0.26f, 0.03f), iron);
                    break;
                case NpcItem.Pickaxe:
                    NP(it, "Handle", CylMesh(), new Vector3(0, 0.22f, 0), new Vector3(0.06f, 0.42f, 0.06f), wood);
                    NBox(it, "PickHead", new Vector3(0, 0.62f, 0), new Vector3(0.5f, 0.07f, 0.07f), iron);
                    foreach (float x in new[] { -1f, 1f }) NP(it, "PickPoint", ConeMesh(), new Vector3(x * 0.3f, 0.6f, 0), new Vector3(0.06f, 0.16f, 0.06f), iron, new Vector3(0, 0, x * -100f));
                    break;
                case NpcItem.Cane:
                    NP(it, "Cane", CylMesh(), new Vector3(0, -0.42f, 0), new Vector3(0.06f, 0.47f, 0.06f), wood);
                    NP(it, "Crook", BlobMesh(), new Vector3(0, 0.06f, -0.05f), new Vector3(0.1f, 0.08f, 0.17f), wood);
                    break;
                case NpcItem.Book:
                case NpcItem.Ledger:
                    NBox(it, "BookCover", new Vector3(0, 0.02f, -0.08f), new Vector3(0.26f, 0.32f, 0.07f), item == NpcItem.Ledger ? NpcMat(L, "Ledger", new Color(0.25f, 0.3f, 0.2f)) : cover, new Vector3(-20f, 0, 0));
                    NBox(it, "Pages", new Vector3(0.012f, 0.02f, -0.08f), new Vector3(0.24f, 0.3f, 0.06f), paper, new Vector3(-20f, 0, 0));
                    break;
                case NpcItem.Lantern:
                case NpcItem.SignalLamp:
                    NP(it, "LanternRing", CylMesh(), new Vector3(0, -0.05f, 0), new Vector3(0.08f, 0.01f, 0.08f), iron, new Vector3(90f, 0, 0));
                    NBox(it, "LanternFrame", new Vector3(0, -0.24f, 0), new Vector3(0.18f, 0.24f, 0.18f), iron);
                    NBox(it, "LanternGlass", new Vector3(0, -0.24f, 0), new Vector3(0.2f, 0.18f, 0.14f),
                         item == NpcItem.SignalLamp ? NpcMat(L, "RedGlass", new Color(1f, 0.25f, 0.15f), 1.1f) : warm);
                    NP(it, "LanternTop", ConeMesh(), new Vector3(0, -0.08f, 0), new Vector3(0.2f, 0.1f, 0.2f), iron);
                    break;
                case NpcItem.Hammer:
                    NP(it, "Handle", CylMesh(), new Vector3(0, -0.12f, 0), new Vector3(0.05f, 0.24f, 0.05f), wood);
                    NBox(it, "HammerHead", new Vector3(0, -0.38f, 0), new Vector3(0.24f, 0.11f, 0.11f), iron);
                    break;
                case NpcItem.Tongs:
                    foreach (float x in new[] { -1f, 1f }) NBox(it, "Tong", new Vector3(x * 0.03f, -0.25f, 0), new Vector3(0.02f, 0.5f, 0.02f), iron, new Vector3(0, 0, x * 4f));
                    NBox(it, "Jaw", new Vector3(0, -0.5f, 0), new Vector3(0.1f, 0.04f, 0.04f), iron);
                    break;
                case NpcItem.Wrench:
                    NBox(it, "WrenchHandle", new Vector3(0, -0.16f, 0), new Vector3(0.05f, 0.36f, 0.03f), metal);
                    foreach (float x in new[] { -1f, 1f }) NBox(it, "WrenchJaw", new Vector3(x * 0.05f, -0.38f, 0), new Vector3(0.035f, 0.1f, 0.03f), metal);
                    break;
                case NpcItem.Keys:
                    NP(it, "KeyRing", CylMesh(), new Vector3(0, -0.08f, 0), new Vector3(0.13f, 0.008f, 0.13f), gold, new Vector3(90f, 0, 0));
                    for (int k = -1; k <= 1; k++) NBox(it, "Key", new Vector3(k * 0.04f, -0.2f, 0), new Vector3(0.025f, 0.14f, 0.01f), gold, new Vector3(0, 0, k * 14f));
                    break;
                case NpcItem.Scroll:
                    NP(it, "Scroll", CylMesh(), new Vector3(0, 0.03f, -0.08f), new Vector3(0.08f, 0.16f, 0.08f), paper, new Vector3(0, 0, 90f));
                    NP(it, "Seal", CylMesh(), new Vector3(0, 0.03f, -0.13f), new Vector3(0.05f, 0.01f, 0.05f), NpcMat(L, "Seal", new Color(0.7f, 0.12f, 0.1f)), new Vector3(90f, 0, 0));
                    break;
                case NpcItem.Telescope:
                    NP(it, "Tube", CylMesh(), new Vector3(0, 0.12f, -0.08f), new Vector3(0.09f, 0.2f, 0.09f), NpcMat(L, "Brass", new Color(0.78f, 0.6f, 0.3f)), new Vector3(-35f, 0, 0));
                    NP(it, "Tube2", CylMesh(), new Vector3(0, 0.38f, -0.26f), new Vector3(0.065f, 0.14f, 0.065f), NpcMat(L, "Brass", new Color(0.78f, 0.6f, 0.3f)), new Vector3(-35f, 0, 0));
                    NP(it, "TubeBand", CylMesh(), new Vector3(0, 0.27f, -0.18f), new Vector3(0.1f, 0.02f, 0.1f), cover, new Vector3(-35f, 0, 0));
                    break;
                case NpcItem.Trowel:
                    NP(it, "Handle", CylMesh(), new Vector3(0, -0.06f, 0), new Vector3(0.05f, 0.1f, 0.05f), wood);
                    NBox(it, "Blade", new Vector3(0, -0.26f, 0), new Vector3(0.1f, 0.2f, 0.015f), metal);
                    break;
                case NpcItem.Mug:
                    NP(it, "Mug", CylMesh(), new Vector3(0, 0.05f, -0.06f), new Vector3(0.14f, 0.09f, 0.14f), NpcMat(L, "Pewter", new Color(0.6f, 0.6f, 0.62f)));
                    NP(it, "Foam", BlobMesh(), new Vector3(0, 0.15f, -0.06f), new Vector3(0.14f, 0.06f, 0.14f), NpcMat(L, "Foam", new Color(0.97f, 0.95f, 0.88f)));
                    NBox(it, "MugHandle", new Vector3(0.09f * -sx, 0.05f, -0.06f), new Vector3(0.03f, 0.1f, 0.03f), NpcMat(L, "Pewter", new Color(0.6f, 0.6f, 0.62f)));
                    break;
                case NpcItem.Candle:
                    NP(it, "Dish", CylMesh(), new Vector3(0, 0.0f, -0.06f), new Vector3(0.18f, 0.012f, 0.18f), gold);
                    NP(it, "Wax", CylMesh(), new Vector3(0, 0.1f, -0.06f), new Vector3(0.06f, 0.1f, 0.06f), paper);
                    NP(it, "CandleFlame", ConeMesh(), new Vector3(0, 0.25f, -0.06f), new Vector3(0.05f, 0.1f, 0.05f), warm);
                    break;
                case NpcItem.Lasso:
                    for (int k = 0; k < 4; k++)
                        NP(it, "Coil", CylMesh(), new Vector3(0.02f * k * -sx, -0.18f, 0.01f * k), new Vector3(0.32f, 0.012f, 0.32f), NpcMat(L, "Rope", new Color(0.78f, 0.66f, 0.42f)), new Vector3(90f, 0, k * 5f));
                    break;
                case NpcItem.Net:
                    NP(it, "Net", BlobMesh(), new Vector3(0, -0.24f, -0.02f), new Vector3(0.34f, 0.4f, 0.18f), NpcMat(L, "NetRope", new Color(0.62f, 0.55f, 0.4f)));
                    for (int k = 0; k < 3; k++) NP(it, "Float", BlobMesh(), new Vector3((k - 1) * 0.1f, -0.42f, -0.1f), Vector3.one * 0.06f, NpcMat(L, "Cork", new Color(0.85f, 0.45f, 0.2f)));
                    break;
                case NpcItem.Pan:
                    NP(it, "Pan", CylMesh(), new Vector3(0, 0.04f, -0.14f), new Vector3(0.38f, 0.02f, 0.38f), iron, new Vector3(-12f, 0, 0));
                    NP(it, "Nugget", GemMesh(), new Vector3(0.05f, 0.07f, -0.16f), new Vector3(0.05f, 0.04f, 0.05f), gold);
                    break;
                case NpcItem.Quill:
                    NP(it, "Feather", ConeMesh(), new Vector3(0, 0.14f, -0.04f), new Vector3(0.05f, 0.3f, 0.07f), NpcMat(L, "Feather", new Color(0.95f, 0.95f, 0.92f)), new Vector3(-15f, 0, 10f));
                    break;
                case NpcItem.Wand:
                    NP(it, "Wand", CylMesh(), new Vector3(0, 0.1f, -0.08f), new Vector3(0.035f, 0.16f, 0.035f), wood, new Vector3(-35f, 0, 0));
                    NP(it, "WandTip", GemMesh(), new Vector3(0, 0.22f, -0.2f), new Vector3(0.06f, 0.08f, 0.06f), gem, new Vector3(-35f, 0, 0));
                    break;
            }
        }

        /// <summary>Points every NPC click (QuestNpc, NpcInteractions, EventRelay) at its body's Animator. Returns how many.</summary>
        private static int WireTalkGestures(UnityEngine.SceneManagement.Scene scene)
        {
            int n = 0;
            foreach (var root in scene.GetRootGameObjects())
                foreach (var mb in root.GetComponentsInChildren<UdonSharp.UdonSharpBehaviour>(true))
                {
                    Transform model = mb.transform.Find("Model");
                    Animator a = model != null ? model.GetComponent<Animator>() : null;
                    if (a == null) continue;
                    if (mb is QuestNpc) ((QuestNpc)mb).talkAnimator = a;
                    else if (mb is NpcInteractions) ((NpcInteractions)mb).talkAnimator = a;
                    else if (mb is EventRelay) ((EventRelay)mb).talkAnimator = a;
                    else continue;
                    UdonSharpEditor.UdonSharpEditorUtility.CopyProxyToUdon(mb);
                    EditorUtility.SetDirty(mb);
                    n++;
                }
            return n;
        }

        // ================================================================== animation

        /// <summary>The emotes a story scene can ask of a body (CutscenePlayer.EmoteTrigger): its Animator has a trigger and a state for each.</summary>
        private static readonly string[] NpcEmoteNames = { "Talk", "Nod", "Shake", "Think", "Point", "Bow", "Surprise", "Cheer", "Laugh", "Angry", "Shrug", "Wave", "Sad" };
        private static readonly int[] NpcEmoteIds =
        {
            Cutscene.EMOTE_TALK, Cutscene.EMOTE_NOD, Cutscene.EMOTE_SHAKE, Cutscene.EMOTE_THINK, Cutscene.EMOTE_POINT, Cutscene.EMOTE_BOW,
            Cutscene.EMOTE_SURPRISE, Cutscene.EMOTE_CHEER, Cutscene.EMOTE_LAUGH, Cutscene.EMOTE_ANGRY, Cutscene.EMOTE_SHRUG, Cutscene.EMOTE_WAVE, Cutscene.EMOTE_SAD,
        };

        /// <summary>
        /// How a body holds itself at rest, which every gesture starts from and comes back to: the height of its hips, and
        /// the lean of its hips, spine, head and arms (degrees). Upright for most; an elder stoops; the slouched idle is
        /// hunched right over with its head thrust forward; a ghost hangs a little higher.
        /// </summary>
        private struct NpcRest { public float y, hips, spine, head, arm, armOut; }

        private static NpcRest NpcRestPose(int idle, bool elder)
        {
            var r = new NpcRest { y = 1.05f };
            if (idle == 4) { r.y = 1.02f; r.hips = -4f; r.spine = -18f; r.head = 14f; r.arm = 24f; r.armOut = 4f; }
            else
            {
                if (idle == 3) r.y = 1.12f;
                if (elder) r.spine = -11f;   // (their neck's answering tilt isn't animated, so it stays as built)
            }
            return r;
        }

        /// <summary>
        /// The NPC Animator, shared by every NPC with that idle (an elder's stoop has its own, so their gestures start from it):
        ///   - Idle: one of three idles (0-2), the ghost's float (3) or the slouch (4).
        ///   - Attend: while a story scene has them (the "Scene" bool): breathing, their head still, eyes on whoever they
        ///     were turned to, instead of glancing about.
        ///   - A trigger and a state for each emote (NpcEmoteNames), from any state, going back to Attend or Idle: "Talk"
        ///     (a nod and an open hand) when you click them, the rest as a scene's lines call for them.
        /// </summary>
        private static RuntimeAnimatorController NpcController(int idle, bool elder = false, string rigKey = null, System.Func<AnimationClip, AnimationClip> retarget = null)
        {
            if (idle == 4) elder = false;   // the slouch sets its own spine
            string key = "Npc_Idle" + idle + (elder ? "_Elder" : "") + (rigKey != null ? "_" + rigKey : "");
            RuntimeAnimatorController rc;
            if (_npcControllers.TryGetValue(key, out rc)) return rc;
            Directory.CreateDirectory(NpcDir);
            var ctrl = AnimatorController.CreateAnimatorControllerAtPath(NpcDir + "/" + key + ".controller");
            NpcRest rest = NpcRestPose(idle, elder);
            string tag = idle == 4 ? "Slouched" : (idle == 3 ? "Ghost" : (elder ? "Elder" : ""));
            var clips = new List<AnimationClip>();
            foreach (int emote in NpcEmoteIds) clips.Add(NpcEmoteClip(emote, rest, tag, idle == 4));
            AnimationClip attend = NpcAttendClip(idle, rest, tag), idleClip = NpcIdleClip(idle);
            clips.Add(attend);
            clips.Add(idleClip);
            // Every clip sets every joint any of them moves (a gesture's first keys are the rest pose), so an NPC switched
            // off mid-gesture (its area culled) doesn't come back with its arm stuck up.
            var order = new int[clips.Count];
            for (int i = 0; i < order.Length; i++) order[i] = i;
            CompleteClips(clips.ToArray(), order);
            // A body from a model file has its own skeleton: each clip is carried over onto it (NpcModels.cs).
            if (retarget != null)
            {
                for (int i = 0; i < clips.Count; i++) clips[i] = retarget(clips[i]);
                attend = clips[clips.Count - 2];
                idleClip = clips[clips.Count - 1];
            }
            foreach (var clip in clips) AssetDatabase.AddObjectToAsset(clip, ctrl);
            ctrl.AddParameter("Scene", AnimatorControllerParameterType.Bool);
            foreach (string emote in NpcEmoteNames) ctrl.AddParameter(emote, AnimatorControllerParameterType.Trigger);
            var sm = ctrl.layers[0].stateMachine;
            var idleState = sm.AddState("Idle");
            idleState.motion = idleClip;
            var attendState = sm.AddState("Attend");
            attendState.motion = attend;
            sm.defaultState = idleState;
            var listen = idleState.AddTransition(attendState);
            listen.AddCondition(AnimatorConditionMode.If, 0, "Scene");
            listen.hasExitTime = false;
            listen.duration = 0.35f;
            var relax = attendState.AddTransition(idleState);
            relax.AddCondition(AnimatorConditionMode.IfNot, 0, "Scene");
            relax.hasExitTime = false;
            relax.duration = 0.5f;
            for (int e = 0; e < NpcEmoteNames.Length; e++)
            {
                var state = sm.AddState(NpcEmoteNames[e]);
                state.motion = clips[e];
                var t = sm.AddAnyStateTransition(state);
                t.AddCondition(AnimatorConditionMode.If, 0, NpcEmoteNames[e]);
                t.duration = 0.15f;
                t.hasExitTime = false;
                t.canTransitionToSelf = false;
                var back = state.AddTransition(idleState);
                back.AddCondition(AnimatorConditionMode.IfNot, 0, "Scene");
                back.hasExitTime = true;
                back.exitTime = 0.95f;
                back.duration = 0.3f;
                var stay = state.AddTransition(attendState);
                stay.AddCondition(AnimatorConditionMode.If, 0, "Scene");
                stay.hasExitTime = true;
                stay.exitTime = 0.95f;
                stay.duration = 0.3f;
            }
            EditorUtility.SetDirty(ctrl);
            _npcControllers[key] = ctrl;
            return ctrl;
        }

        private const string NpcHead = "Hips/Spine/Neck/Head", NpcArmL = "Hips/Spine/ShoulderL/ArmL", NpcArmR = "Hips/Spine/ShoulderR/ArmR";

        private static AnimationClip NpcIdleClip(int v)
        {
            var c = NewClip("NpcIdle" + v, true);
            switch (v)
            {
                case 0:   // breathing, a slow look round to the left and back
                    Wave(c, "Hips", "posy", 6f, 3, 1.05f, 0.008f);
                    Wave(c, "Hips/Spine", "scaley", 6f, 3, 1f, 0.018f);
                    Keys(c, NpcHead, "roty", 0, 0, 1.4f, -16, 2.8f, -16, 3.6f, 8, 5.2f, 8, 6f, 0);
                    Wave(c, NpcHead, "rotx", 6f, 2, 0f, 2.5f);
                    Wave(c, NpcArmL, "rotz", 6f, 2, 0f, 2.5f);
                    Wave(c, NpcArmR, "rotz", 6f, 2, 0f, -2.5f, 0.5f);
                    break;
                case 1:   // shifts its weight from foot to foot, glancing about
                    Wave(c, "Hips", "posy", 7f, 2, 1.05f, 0.01f);
                    Wave(c, "Hips", "rotz", 7f, 1, 0f, 2.2f);
                    Wave(c, "Hips/Spine", "rotz", 7f, 1, 0f, -2.6f);
                    Wave(c, "Hips/Spine", "scaley", 7f, 3, 1f, 0.016f);
                    Keys(c, NpcHead, "roty", 0, 0, 1.2f, 12, 3f, 12, 4f, -8, 6f, -8, 7f, 0);
                    Wave(c, NpcArmL, "rotx", 7f, 1, 0f, -4f);
                    Wave(c, NpcArmR, "rotx", 7f, 1, 0f, -4f, 0.5f);
                    break;
                case 2:   // thoughtful: slow nods, a tilt of the head
                    Wave(c, "Hips", "posy", 5f, 2, 1.05f, 0.008f);
                    Wave(c, "Hips/Spine", "scaley", 5f, 2, 1f, 0.02f);
                    Keys(c, NpcHead, "rotx", 0, 0, 1.2f, 7, 1.8f, 2, 2.6f, 6, 3.6f, 0, 5f, 0);
                    Keys(c, NpcHead, "rotz", 0, 0, 2f, 6, 3.5f, 6, 5f, 0);
                    Wave(c, NpcArmL, "rotz", 5f, 1, 0f, 3f);
                    Wave(c, NpcArmR, "rotz", 5f, 1, 0f, -3f);
                    break;
                case 4:   // slouched: hunched over like a dragon on its hoard, head thrust forward, heavy slow breaths
                    Wave(c, "Hips", "posy", 6f, 2, 1.02f, 0.01f);
                    Wave(c, "Hips", "rotx", 6f, 2, -4f, 1f);
                    Wave(c, "Hips/Spine", "rotx", 6f, 2, -18f, 2f, 0.1f);
                    Wave(c, "Hips/Spine", "scaley", 6f, 2, 1f, 0.02f);
                    Wave(c, "Hips/Spine/Neck", "rotx", 6f, 2, 8f, 1f);
                    Wave(c, NpcHead, "rotx", 6f, 2, 14f, 2f, 0.3f);
                    Keys(c, NpcHead, "roty", 0, 0, 1.6f, -14, 3f, -14, 3.8f, 10, 5.2f, 10, 6f, 0);
                    Wave(c, NpcArmL, "rotx", 6f, 2, 24f, 2f);
                    Wave(c, NpcArmR, "rotx", 6f, 2, 24f, 2f, 0.4f);
                    Wave(c, NpcArmL, "rotz", 6f, 1, 4f, 1.5f);
                    Wave(c, NpcArmR, "rotz", 6f, 1, -4f, 1.5f, 0.5f);
                    // Wings (a Draconian's) lift a little with each breath.
                    Wave(c, "Hips/Spine/WingL", "rotz", 6f, 2, 0f, 4f, 0.15f);
                    Wave(c, "Hips/Spine/WingR", "rotz", 6f, 2, 0f, -4f, 0.15f);
                    break;
                default:   // a ghost: drifting up and down, swaying
                    Wave(c, "Hips", "posy", 4f, 1, 1.12f, 0.1f);
                    Wave(c, "Hips", "rotz", 4f, 1, 0f, 3f, 0.25f);
                    Wave(c, "Hips/Spine", "scaley", 4f, 2, 1f, 0.02f);
                    Keys(c, NpcHead, "roty", 0, 0, 1f, -10, 3f, 10, 4f, 0);
                    Wave(c, NpcArmL, "rotz", 4f, 1, 0f, 6f);
                    Wave(c, NpcArmR, "rotz", 4f, 1, 0f, -6f, 0.5f);
                    break;
            }
            // A tail (the other peoples') swishes lazily in an S; nothing happens on NPCs without one.
            float len = Mathf.Max(1f, c.length);
            Wave(c, "Hips/Tail", "roty", len, 2, 0f, 9f);
            Wave(c, "Hips/Tail/J0/J1/J2/Bend", "roty", len, 2, 0f, 12f, 0.2f);
            return c;
        }

        /// <summary>
        /// While a story scene has them: breathing, the head still and level (CutscenePlayer turns the whole body to
        /// whoever they speak or listen to), the arms barely stirring. A ghost goes on floating.
        /// </summary>
        private static AnimationClip NpcAttendClip(int idle, NpcRest R, string tag)
        {
            var c = NewClip("NpcAttend" + tag, true);
            Wave(c, "Hips", "posy", 4f, 1, R.y, idle == 3 ? 0.08f : 0.006f);
            Wave(c, "Hips/Spine", "scaley", 4f, 1, 1f, 0.014f);
            Wave(c, NpcHead, "rotx", 4f, 1, R.head, 1.2f, 0.25f);
            Keys(c, NpcHead, "roty", 0, 0, 4f, 0);
            Wave(c, NpcArmL, "rotz", 4f, 1, R.armOut, 1.5f);
            Wave(c, NpcArmR, "rotz", 4f, 1, -R.armOut, -1.5f, 0.5f);
            Wave(c, "Hips/Tail", "roty", 4f, 1, 0f, 6f);
            return c;
        }

        /// <summary>
        /// One emote, from the rest pose and back to it. The joints turn the way the idles do: a head or spine leans
        /// forward with a negative x and back with a positive one, an arm lifts forward with a positive x, the left arm
        /// swings out with a positive z and the right with a negative one. Gestures are made with the left arm (the right
        /// usually holds a staff, which swings with it) and only the shoulders: the elbows keep the bend they were built
        /// with, which differs from body to body.
        /// </summary>
        private static AnimationClip NpcEmoteClip(int emote, NpcRest R, string tag, bool slouched)
        {
            float y = R.y, sx = R.spine, hx = R.head, ax = R.arm, lz = R.armOut, rz = -R.armOut;
            const string Spine = "Hips/Spine";
            AnimationClip c;
            switch (emote)
            {
                case Cutscene.EMOTE_NOD:   // yes: two dips of the head
                    c = NewClip("NpcNod" + tag, false);
                    Keys(c, NpcHead, "rotx", 0, hx, 0.22f, hx - 15, 0.5f, hx - 2, 0.78f, hx - 11, 1.15f, hx, 1.5f, hx);
                    Keys(c, Spine, "rotx", 0, sx, 0.3f, sx - 3, 0.9f, sx - 2, 1.5f, sx);
                    break;
                case Cutscene.EMOTE_SHAKE:   // no: the head goes side to side, chin down
                    c = NewClip("NpcShake" + tag, false);
                    Keys(c, NpcHead, "roty", 0, 0, 0.2f, 19, 0.5f, -19, 0.8f, 15, 1.1f, -10, 1.4f, 0, 1.7f, 0);
                    Keys(c, NpcHead, "rotx", 0, hx, 0.25f, hx - 5, 1.3f, hx - 5, 1.7f, hx);
                    break;
                case Cutscene.EMOTE_THINK:   // a tilt of the head, eyes off to one side, a hand half lifted
                    c = NewClip("NpcThink" + tag, false);
                    Keys(c, NpcHead, "rotz", 0, 0, 0.5f, 10, 2.1f, 10, 2.8f, 0);
                    Keys(c, NpcHead, "roty", 0, 0, 0.5f, -15, 1.3f, -12, 2.1f, -15, 2.8f, 0);
                    Keys(c, NpcHead, "rotx", 0, hx, 0.5f, hx - 7, 2.1f, hx - 5, 2.8f, hx);
                    Keys(c, NpcArmL, "rotx", 0, ax, 0.6f, ax + 34, 2.0f, ax + 30, 2.8f, ax);
                    Keys(c, NpcArmL, "rotz", 0, lz, 0.6f, lz - 6, 2.0f, lz - 6, 2.8f, lz);
                    Keys(c, Spine, "rotz", 0, 0, 0.6f, 2.5f, 2.1f, 2.5f, 2.8f, 0);
                    break;
                case Cutscene.EMOTE_POINT:   // the left arm straight out ahead, that shoulder leading
                    c = NewClip("NpcPoint" + tag, false);
                    Keys(c, NpcArmL, "rotx", 0, ax, 0.35f, 86, 0.55f, 78, 1.5f, 80, 2.2f, ax);
                    Keys(c, NpcArmL, "rotz", 0, lz, 0.35f, lz + 6, 1.5f, lz + 6, 2.2f, lz);
                    Keys(c, Spine, "roty", 0, 0, 0.4f, 9, 1.5f, 9, 2.2f, 0);
                    Keys(c, NpcHead, "roty", 0, 0, 0.4f, -6, 1.5f, -6, 2.2f, 0);
                    Keys(c, NpcHead, "rotx", 0, hx, 0.4f, hx + 4, 1.5f, hx + 4, 2.2f, hx);
                    break;
                case Cutscene.EMOTE_BOW:   // from the waist, the arms left hanging
                    c = NewClip("NpcBow" + tag, false);
                    Keys(c, Spine, "rotx", 0, sx, 0.6f, sx - 34, 1.5f, sx - 34, 2.3f, sx, 2.6f, sx);
                    Keys(c, NpcHead, "rotx", 0, hx, 0.6f, hx - 14, 1.5f, hx - 14, 2.3f, hx, 2.6f, hx);
                    Keys(c, NpcArmL, "rotx", 0, ax, 0.6f, ax + 26, 1.5f, ax + 26, 2.3f, ax, 2.6f, ax);
                    Keys(c, NpcArmR, "rotx", 0, ax, 0.6f, ax + 26, 1.5f, ax + 26, 2.3f, ax, 2.6f, ax);
                    break;
                case Cutscene.EMOTE_SURPRISE:   // starts back: a hop, head up, arms flung wide
                    c = NewClip("NpcSurprise" + tag, false);
                    Keys(c, Spine, "rotx", 0, sx, 0.12f, sx + 9, 0.6f, sx + 7, 1.2f, sx, 1.5f, sx);
                    Keys(c, NpcHead, "rotx", 0, hx, 0.12f, hx + 10, 0.6f, hx + 8, 1.2f, hx, 1.5f, hx);
                    Keys(c, "Hips", "posy", 0, y, 0.1f, y + 0.05f, 0.25f, y, 1.5f, y);
                    Keys(c, NpcArmL, "rotz", 0, lz, 0.12f, lz + 34, 0.6f, lz + 28, 1.2f, lz, 1.5f, lz);
                    Keys(c, NpcArmL, "rotx", 0, ax, 0.12f, ax + 22, 0.6f, ax + 18, 1.2f, ax, 1.5f, ax);
                    Keys(c, NpcArmR, "rotz", 0, rz, 0.12f, rz - 20, 0.6f, rz - 16, 1.2f, rz, 1.5f, rz);
                    break;
                case Cutscene.EMOTE_CHEER:   // the left arm punched up twice, a hop with each
                    c = NewClip("NpcCheer" + tag, false);
                    Keys(c, NpcArmL, "rotx", 0, ax, 0.25f, 158, 0.55f, 128, 0.85f, 160, 1.2f, 130, 1.5f, 150, 2.0f, ax);
                    Keys(c, NpcArmL, "rotz", 0, lz, 0.25f, lz + 12, 1.5f, lz + 12, 2.0f, lz);
                    Keys(c, NpcArmR, "rotx", 0, ax, 0.25f, ax + 30, 1.5f, ax + 26, 2.0f, ax);
                    Keys(c, "Hips", "posy", 0, y, 0.25f, y + 0.06f, 0.55f, y, 0.85f, y + 0.06f, 1.2f, y, 2.0f, y);
                    Keys(c, NpcHead, "rotx", 0, hx, 0.25f, hx + 10, 1.5f, hx + 8, 2.0f, hx);
                    break;
                case Cutscene.EMOTE_LAUGH:   // head thrown back, the shoulders shaking
                    c = NewClip("NpcLaugh" + tag, false);
                    Keys(c, NpcHead, "rotx", 0, hx, 0.2f, hx + 14, 0.45f, hx + 8, 0.7f, hx + 14, 0.95f, hx + 8, 1.2f, hx + 13, 1.5f, hx + 6, 2.0f, hx);
                    Keys(c, Spine, "rotx", 0, sx, 0.2f, sx + 6, 1.4f, sx + 5, 2.0f, sx);
                    Keys(c, Spine, "scaley", 0, 1, 0.2f, 1.03f, 0.45f, 0.99f, 0.7f, 1.03f, 0.95f, 0.99f, 1.2f, 1.03f, 1.5f, 1, 2.0f, 1);
                    Keys(c, NpcArmL, "rotz", 0, lz, 0.3f, lz + 10, 1.4f, lz + 10, 2.0f, lz);
                    Keys(c, NpcArmR, "rotz", 0, rz, 0.3f, rz - 8, 1.4f, rz - 8, 2.0f, rz);
                    break;
                case Cutscene.EMOTE_ANGRY:   // leaning in, a fist shaken
                    c = NewClip("NpcAngry" + tag, false);
                    Keys(c, Spine, "rotx", 0, sx, 0.2f, sx - 11, 1.4f, sx - 10, 1.9f, sx);
                    Keys(c, NpcHead, "rotx", 0, hx, 0.2f, hx - 7, 1.4f, hx - 7, 1.9f, hx);
                    Keys(c, NpcArmL, "rotx", 0, ax, 0.22f, ax + 62, 0.38f, ax + 46, 0.54f, ax + 64, 0.7f, ax + 46, 0.86f, ax + 64, 1.02f, ax + 48, 1.3f, ax + 58, 1.9f, ax);
                    Keys(c, NpcArmL, "rotz", 0, lz, 0.22f, lz + 14, 1.3f, lz + 14, 1.9f, lz);
                    Keys(c, NpcArmR, "rotz", 0, rz, 0.22f, rz - 10, 1.3f, rz - 10, 1.9f, rz);
                    break;
                case Cutscene.EMOTE_SHRUG:   // both arms out and up a little, the head to one side
                    c = NewClip("NpcShrug" + tag, false);
                    Keys(c, NpcArmL, "rotz", 0, lz, 0.3f, lz + 30, 1.0f, lz + 28, 1.8f, lz);
                    Keys(c, NpcArmR, "rotz", 0, rz, 0.3f, rz - 26, 1.0f, rz - 24, 1.8f, rz);
                    Keys(c, NpcArmL, "rotx", 0, ax, 0.3f, ax + 22, 1.0f, ax + 20, 1.8f, ax);
                    Keys(c, NpcArmR, "rotx", 0, ax, 0.3f, ax + 16, 1.0f, ax + 14, 1.8f, ax);
                    Keys(c, NpcHead, "rotz", 0, 0, 0.3f, 9, 1.0f, 9, 1.8f, 0);
                    Keys(c, Spine, "scaley", 0, 1, 0.3f, 1.035f, 1.0f, 1.03f, 1.8f, 1);
                    break;
                case Cutscene.EMOTE_WAVE:   // the left arm up and out, waved from the shoulder
                    c = NewClip("NpcWave" + tag, false);
                    Keys(c, NpcArmL, "rotz", 0, lz, 0.35f, 128, 0.6f, 108, 0.85f, 130, 1.1f, 108, 1.35f, 130, 1.6f, 112, 2.2f, lz);
                    Keys(c, NpcArmL, "rotx", 0, ax, 0.35f, 18, 1.6f, 18, 2.2f, ax);
                    Keys(c, NpcHead, "rotz", 0, 0, 0.35f, -6, 1.6f, -6, 2.2f, 0);
                    Keys(c, NpcHead, "rotx", 0, hx, 0.35f, hx + 5, 1.6f, hx + 5, 2.2f, hx);
                    break;
                case Cutscene.EMOTE_SAD:   // the head sinks and stays down a while
                    c = NewClip("NpcSad" + tag, false);
                    Keys(c, NpcHead, "rotx", 0, hx, 0.7f, hx - 20, 2.1f, hx - 18, 3.0f, hx);
                    Keys(c, NpcHead, "roty", 0, 0, 0.7f, -7, 2.1f, -7, 3.0f, 0);
                    Keys(c, Spine, "rotx", 0, sx, 0.7f, sx - 7, 2.1f, sx - 7, 3.0f, sx);
                    Keys(c, Spine, "scaley", 0, 1, 0.7f, 0.975f, 2.1f, 0.975f, 3.0f, 1);
                    break;
                default:   // Talk: a lift of the head and an open hand. Slouched, the same from the hunch (it never straightens).
                    c = NewClip("NpcTalk" + tag, false);
                    Keys(c, NpcHead, "rotx", 0, hx, 0.25f, hx + 9, 0.5f, hx, 0.8f, hx + 7, 1.1f, hx, 2.2f, hx);
                    Keys(c, NpcHead, "roty", 0, 0, 2.2f, 0);
                    // An open hand: the left arm comes up and out, then settles.
                    Keys(c, NpcArmL, "rotx", 0, ax, 0.45f, ax + 50, 1.3f, ax + 44, 2.2f, ax);
                    Keys(c, NpcArmL, "rotz", 0, lz, 0.45f, 18, 1.3f, 14, 2.2f, lz);
                    Keys(c, "Hips", "posy", 0, y, 2.2f, y);
                    if (slouched)
                    {
                        Keys(c, "Hips", "rotx", 0, R.hips, 2.2f, R.hips);
                        Keys(c, Spine, "rotx", 0, sx, 0.45f, sx + 4, 1.3f, sx + 3, 2.2f, sx);
                        Keys(c, "Hips/Spine/Neck", "rotx", 0, 8f, 2.2f, 8f);
                        Keys(c, NpcArmR, "rotx", 0, ax, 2.2f, ax);
                    }
                    break;
            }
            return c;
        }
    }
}
