using System.Collections.Generic;
using System.IO;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDK3.Components;
using VRC.Udon;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Casting a spell (shared by every duel circle, local to each player, on its own root so the area culler never
    /// switches it off):
    ///
    ///   CastPattern     the rune board that opens for a spell under 100% accuracy (points along the school's symbol, a
    ///                   faint and a bright copy of the symbol, numbered buttons for desktop, a timer, Cancel) and the
    ///                   casting wand that waits at your hip in VR (a local pickup; PatternWand passes on its events)
    ///   SpellCinematic  the rig every attack spell's staging plays on (SPELL_ANIMATIONS.md): the rune on the floor, the
    ///                   charge's streams, rings, embers, spiral and column, and what bigger spells add (grit lifting off
    ///                   the floor, sparks round the rune's rim, crackling arcs, a spiral of sparks, the dark, the rune in
    ///                   the sky and the light pouring from it); the power core; the bolts in three shapes with their
    ///                   trails, the beam, two portals, a ring of sparks along the floor, bursts, shards, a flash, shock
    ///                   rings, a column on the target, spikes, the rune stamp, embers and a light, all re-coloured for
    ///                   the school at runtime; the fade sphere for the caster; and the rigs of spells with staging of
    ///                   their own (Sunfire Wyrm's dragon: WizardsVRCSceneBuilder.Wyrm.cs)
    ///
    /// The rune and stamp use the drawn-symbol shader and data maps (Tools/make_glyph_draw.py); rings use
    /// Textures/SpellRing.png (Tools/make_spell_ring.py); the sounds are Audio/Cast/Pattern_*.wav and Spell_*.wav
    /// (Tools/make_spell_cast_sounds.py); the dark is Shaders/DuskVeil.shader.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string SpellRingTex = TexturesDir + "/SpellRing.png";

        private static void BuildSpellCasting(List<BattleClient> clients, CutscenePlayer cutscenes, InventoryBook book)
        {
            var root = new GameObject("SpellCasting").transform;
            int walk = LayerMask.NameToLayer("Walkthrough");
            if (walk < 0) walk = 17;
            int symbols = GlyphPenData.Labels.Length;
            var glyphTex = new Texture2D[symbols];
            for (int k = 0; k < symbols; k++) glyphTex[k] = DataTexture(TexturesDir + "/CastDraw/GlyphDraw" + GlyphPenData.Labels[k] + ".png");
            // One look per symbol: the seven schools, then General.
            var cores = new Material[symbols];
            for (int k = 0; k < symbols; k++) cores[k] = Glow("SpellCineCore" + GlyphPenData.Labels[k], GlyphColors[k], 1.7f);

            CastPattern pattern = BuildCastPattern(root, walk, glyphTex, cores);
            SpellCinematic cine = BuildSpellCinematicRig(root, walk, glyphTex, cores, cutscenes);
            foreach (var c in clients)
            {
                c.castPattern = pattern;
                c.spellCinematic = cine;
                // The staging formula's numbers (CardDatabase.Plan*) are the same for every circle.
                if (cine.cardDatabase == null) cine.cardDatabase = c.cardDatabase;
            }
            if (book != null) book.castPattern = pattern;
            ExtraBehaviours.Add(pattern);
            ExtraBehaviours.Add(cine);
            // The creatures the spells call up (WizardsVRCSceneBuilder.SpellStars.cs).
            if (cine.cardDatabase != null)
            {
                cine.stars = BuildSpellStars(root, cine.cardDatabase);
                ExtraBehaviours.Add(cine.stars);
            }
            HandOutFilms(cine);
        }

        // ================================================================== the rune board and the wand

        private static CastPattern BuildCastPattern(Transform root, int walk, Texture2D[] glyphTex, Material[] cores)
        {
            var holder = Child(root, "CastPattern", Vector3.zero);
            var pattern = UdonSharpUndo.AddComponent<CastPattern>(holder.gameObject);
            UdonBehaviour target = UdonSharpEditorUtility.GetBackingUdonBehaviour(pattern);
            const float units = 230f;

            var boardGo = new GameObject("CastPatternBoard", typeof(RectTransform));
            boardGo.transform.SetParent(root, false);
            MakeWorldCanvas(boardGo, new Vector2(640, 780), Vector3.zero, 0.0011f);
            var board = (RectTransform)boardGo.transform;
            Panel(board, "Backing", Vector2.zero, new Vector2(560, 560), new Color(0.04f, 0.03f, 0.09f, 0.55f));
            GoldRule(board, "TopRule", new Vector2(0, 300), 520f);

            // The symbol: faint all over (the guide), and bright as far as it's been traced.
            Material ghostMat = GlyphQuadMat("CastPatternGhost");
            Material drawnMat = GlyphQuadMat("CastPatternDrawn");
            pattern.ghostGlyph = BoardQuad(board, "GhostSymbol", -2f, units * 2f, ghostMat);
            pattern.drawnGlyph = BoardQuad(board, "DrawnSymbol", -4f, units * 2f, drawnMat);

            // The points, and a numbered button on each for desktop.
            Material idle = Glow("CastPatternIdle", new Color(0.85f, 0.72f, 0.4f), 0.9f);
            Material next = Glow("CastPatternNext", new Color(1f, 0.98f, 0.9f), 2.2f);
            Material miss = Glow("CastPatternMiss", new Color(0.35f, 0.35f, 0.38f), 0.3f);
            pattern.nodeIdleMat = idle;
            pattern.nodeNextMat = next;
            pattern.nodeMissMat = miss;
            pattern.schoolMats = cores;
            int max = CastPattern.MAX_NODES;
            pattern.nodes = new Transform[max];
            pattern.nodeRenderers = new Renderer[max];
            pattern.dotButtons = new GameObject[max];
            pattern.dotLabels = new Text[max];
            Sprite knob = AssetDatabase.GetBuiltinExtraResource<Sprite>("UI/Skin/Knob.psd");
            for (int k = 0; k < max; k++)
            {
                GameObject node = Shape(board, "Point" + k, Fx("Pip"), new Vector3(0, 0, -12f), Vector3.one * 28f, idle, false, Quaternion.identity);
                node.isStatic = false;
                node.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                pattern.nodes[k] = node.transform;
                pattern.nodeRenderers[k] = node.GetComponent<Renderer>();
                GameObject dot = Button(board, "Dot" + k, Vector2.zero, new Vector2(84, 84), (k + 1).ToString(), new Color(0.3f, 0.22f, 0.5f, 0.55f), target, "Dot" + k);
                var img = dot.GetComponent<Image>();
                if (knob != null) img.sprite = knob;
                var label = dot.GetComponentInChildren<Text>();
                label.fontSize = 34;
                label.gameObject.AddComponent<Outline>().effectColor = Color.black;
                pattern.dotButtons[k] = dot;
                pattern.dotLabels[k] = label;
                node.SetActive(false);
                dot.SetActive(false);
            }

            // A faint line through every point, a bright one through those done.
            pattern.guideLine = PatternLine(board, "GuideLine", Glow("CastPatternGuide", new Color(0.8f, 0.7f, 0.45f), 0.8f), 0.005f);
            pattern.traceLine = PatternLine(board, "TraceLine", Glow("CastPatternTrace", new Color(1f, 0.95f, 0.8f), 2.2f), 0.012f);

            pattern.titleLabel = Label(board, "Title", new Vector2(0, 345), new Vector2(620, 60), "", 40, TextAnchor.MiddleCenter);
            pattern.titleLabel.gameObject.AddComponent<Outline>().effectColor = Color.black;
            pattern.promptLabel = Label(board, "Prompt", new Vector2(0, 262), new Vector2(600, 60), "", 24, TextAnchor.MiddleCenter);
            pattern.promptLabel.gameObject.AddComponent<Outline>().effectColor = Color.black;
            Panel(board, "TimerBack", new Vector2(0, -292), new Vector2(460, 22), new Color(0f, 0f, 0f, 0.6f));
            RectTransform fillRt = Rect(board, "TimerFill", new Vector2(0, -292), new Vector2(452, 16));
            var fill = fillRt.gameObject.AddComponent<Image>();
            fill.sprite = UiSprite("BarFillMana");
            fill.type = Image.Type.Filled;
            fill.fillMethod = Image.FillMethod.Horizontal;
            fill.fillOrigin = 0;
            fill.raycastTarget = false;
            pattern.timerFill = fill;
            Button(board, "Cancel", new Vector2(0, -345), new Vector2(240, 62), "Cancel", new Color(0.45f, 0.22f, 0.18f), target, nameof(CastPattern.CancelPattern));
            ApplyCombatFont(board);
            // Its own layer (Walkthrough: clickable, no collisions, not filmed), like the cutscene screen.
            foreach (Transform t in board.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = walk;
            pattern.board = board;
            pattern.boardUnits = units;

            pattern.glyphDrawTex = glyphTex;
            pattern.glyphColors = (Color[])GlyphColors.Clone();
            pattern.glyphEdgeColors = (Color[])GlyphEdgeColors.Clone();
            pattern.penU = (float[])GlyphPenData.U.Clone();
            pattern.penV = (float[])GlyphPenData.V.Clone();
            pattern.penJump = (int[])GlyphPenData.Jump.Clone();
            pattern.penSamples = GlyphPenData.Samples;

            // The wand pickup: one model per casting style (the equipped wand's: CastPattern shows the one in use), each
            // with a working end ("Tip") and parts tinted in the spell's school colour.
            var wandGo = new GameObject("CastingWand");
            wandGo.transform.SetParent(root, false);
            int pickupLayer = LayerMask.NameToLayer("Pickup");
            var models = new GameObject[CastPattern.STYLE_COUNT];
            var tips = new Transform[CastPattern.STYLE_COUNT];
            var gems = new List<Renderer>();
            Renderer wandGemR;
            models[CastPattern.STYLE_WAND] = CastWandModel(wandGo.transform, cores[0], out tips[CastPattern.STYLE_WAND], out wandGemR);
            Transform bladeBase;
            models[CastPattern.STYLE_BLADE] = CastSabreModel(wandGo.transform, cores[0], gems, out tips[CastPattern.STYLE_BLADE], out bladeBase);
            models[CastPattern.STYLE_BATON] = CastBatonModel(wandGo.transform, cores[0], gems, out tips[CastPattern.STYLE_BATON]);
            models[CastPattern.STYLE_LANTERN] = CastLanternModel(wandGo.transform, cores[0], gems, out tips[CastPattern.STYLE_LANTERN]);
            var col = wandGo.AddComponent<BoxCollider>();
            col.center = new Vector3(0, 0, 0.09f);
            col.size = new Vector3(0.06f, 0.06f, 0.4f);
            var rb = wandGo.AddComponent<Rigidbody>();
            rb.isKinematic = true;
            rb.useGravity = false;
            var pickup = wandGo.AddComponent<VRCPickup>();
            pickup.InteractionText = "Casting wand";
            pickup.UseText = "";
            pickup.AutoHold = VRC.SDKBase.VRC_Pickup.AutoHoldMode.No;
            pickup.orientation = VRC.SDKBase.VRC_Pickup.PickupOrientation.Any;
            pickup.allowManipulationWhenEquipped = true;
            pickup.DisallowTheft = true;
            pickup.proximity = 0.6f;
            var relay = UdonSharpUndo.AddComponent<PatternWand>(wandGo);
            relay.pattern = pattern;
            UdonSharpEditorUtility.CopyProxyToUdon(relay);
            if (pickupLayer >= 0) foreach (Transform t in wandGo.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = pickupLayer;
            for (int k = 0; k < models.Length; k++) if (models[k] != null) models[k].SetActive(k == CastPattern.STYLE_WAND);
            pattern.wand = wandGo.transform;
            pattern.wandTip = tips[CastPattern.STYLE_WAND];
            pattern.wandPickup = pickup;
            pattern.wandGem = wandGemR;
            pattern.wandCollider = col;
            pattern.styleModels = models;
            pattern.styleTips = tips;
            pattern.styleGems = gems.ToArray();
            pattern.bladeBase = bladeBase;
            wandGo.SetActive(false);

            // The Dominion sidearm: a pickup of its own (Auto Hold, so the trigger fires).
            Transform muzzle;
            Renderer cell;
            var gunGo = CastPistolModel(root, cores[0], out muzzle, out cell);
            var gcol = gunGo.AddComponent<BoxCollider>();
            gcol.center = new Vector3(0, -0.02f, 0.05f);
            gcol.size = new Vector3(0.05f, 0.14f, 0.26f);
            var grb = gunGo.AddComponent<Rigidbody>();
            grb.isKinematic = true;
            grb.useGravity = false;
            var gpick = gunGo.AddComponent<VRCPickup>();
            gpick.InteractionText = "Dominion sidearm";
            gpick.UseText = "Fire";
            gpick.AutoHold = VRC.SDKBase.VRC_Pickup.AutoHoldMode.Yes;
            gpick.orientation = VRC.SDKBase.VRC_Pickup.PickupOrientation.Grip;
            gpick.ExactGrip = gunGo.transform.Find("Grip");
            gpick.allowManipulationWhenEquipped = false;
            gpick.DisallowTheft = true;
            gpick.proximity = 0.6f;
            var grelay = UdonSharpUndo.AddComponent<PatternWand>(gunGo);
            grelay.pattern = pattern;
            UdonSharpEditorUtility.CopyProxyToUdon(grelay);
            if (pickupLayer >= 0) foreach (Transform t in gunGo.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = pickupLayer;
            pattern.pistol = gunGo.transform;
            pattern.pistolMuzzle = muzzle;
            pattern.pistolPickup = gpick;
            pattern.pistolGem = cell;
            gunGo.SetActive(false);

            // The sidearm's aim laser and tracer, and the sabre's slash trail.
            pattern.fxLine = PatternLine(root, "CastFxLine", Glow("CastPatternFx", new Color(1f, 0.55f, 0.35f), 2f), 0.006f);
            pattern.fxLine.gameObject.SetActive(false);
            // The lantern's wisp, and the desktop crosshair, on the board.
            GameObject wispGo = Shape(board, "Wisp", Fx("Mote"), new Vector3(0, 0, -16f), Vector3.one * 44f, Glow("CastPatternWisp", new Color(0.6f, 1f, 0.9f), 2.6f), false, Quaternion.identity);
            wispGo.isStatic = false;
            wispGo.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            wispGo.layer = walk;
            wispGo.SetActive(false);
            pattern.wisp = wispGo.transform;
            GameObject cross = Shape(board, "Crosshair", Fx("Mote"), new Vector3(0, 0, -18f), Vector3.one * 20f, Glow("CastPatternCrosshair", new Color(1f, 1f, 1f), 1.6f), false, Quaternion.identity);
            cross.isStatic = false;
            cross.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            cross.layer = walk;
            cross.SetActive(false);
            pattern.crosshair = cross.transform;

            // Sparks off the tip while it's held.
            var sparks = CinePS(root, "WandTipSparks", SparkleMat("CastWandSparks", new Color(1f, 0.9f, 0.6f)), null, 0.25f, 0.5f, 0.05f, 0.3f, 0.02f, 0.05f, 0f, ParticleSystemShapeType.Sphere, 0.01f, 300);
            pattern.tipSparks = sparks;

            var sfx = holder.gameObject.AddComponent<AudioSource>();
            sfx.playOnAwake = false;
            sfx.spatialBlend = 0f;
            pattern.sfx = sfx;
            pattern.grabSound = CastClip("Pattern_Grab");
            pattern.tickSound = CastClip("Pattern_Tick");
            pattern.missSound = CastClip("Pattern_Miss");
            pattern.doneSound = CastClip("Pattern_Done");
            pattern.failSound = CastClip("Pattern_Fail");
            pattern.slashSound = CastClip("Pattern_Slash");
            pattern.shotSound = CastClip("Pattern_Shot");
            pattern.beatSound = CastClip("Pattern_Beat");
            pattern.wispSound = CastClip("Pattern_Wisp");
            boardGo.SetActive(false);
            return pattern;
        }

        private static AudioClip CastClip(string name)
        {
            var clip = AssetDatabase.LoadAssetAtPath<AudioClip>(CastSoundDir + "/" + name + ".wav");
            if (clip == null) Debug.LogWarning("[WizardsVRC] Missing " + CastSoundDir + "/" + name + ".wav (run Tools/make_spell_cast_sounds.py).");
            return clip;
        }

        /// <summary>A material on the drawn-symbol shader for a quad of its own (copied again at runtime).</summary>
        private static Material GlyphQuadMat(string name)
        {
            var shader = Shader.Find("WizardsVRC/GlyphDraw");
            if (shader == null) return null;
            Directory.CreateDirectory(MaterialsDir);
            string path = MaterialsDir + "/" + name + ".mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(shader);
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.shader = shader;
            mat.SetFloat("_Reveal", 1.05f);
            EditorUtility.SetDirty(mat);
            return mat;
        }

        /// <summary>A quad standing on the board (canvas units), facing you.</summary>
        private static Renderer BoardQuad(Transform board, string name, float z, float size, Material mat)
        {
            var q = PictureCard();
            q.name = name;
            q.transform.SetParent(board, false);
            q.transform.localPosition = new Vector3(0, 0, z);
            q.transform.localScale = new Vector3(size, size, 1f);
            var r = q.GetComponent<Renderer>();
            if (mat != null) r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            return r;
        }

        // ---- the casting tools (each faces +Z, held at the origin; "Tip" is the working end)

        /// <summary>A casting tool's painted model (Models/Tool, Tools/blender/props_fx.py), held at the origin, +Z away from the hand.</summary>
        private static void HeldTool(Transform m, string tool) { Model(m, "Tool/" + tool, Vector3.zero).isStatic = false; }

        /// <summary>The part of a tool that glows in the school's colour, on its own so its material can be swapped.</summary>
        private static Renderer HeldGem(Transform m, string name, string part, Material core)
        {
            ModelShape s;
            ShapeOfModel("Tool/" + part, out s);
            var go = Shape(m, name, s.mesh, Vector3.zero, Vector3.one, core, false, Quaternion.identity);
            go.isStatic = false;
            var r = go.GetComponent<Renderer>();
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return r;
        }

        /// <summary>The ordinary wand: a dark wood shaft with a gold band and a gem tip in the school's colour.</summary>
        private static GameObject CastWandModel(Transform parent, Material core, out Transform tip, out Renderer gemR)
        {
            var m = new GameObject("Model_Wand").transform;
            m.SetParent(parent, false);
            HeldTool(m, "Wand");
            gemR = HeldGem(m, "Gem", "WandGem", core);
            tip = Child(m, "Tip", new Vector3(0, 0, 0.28f));
            return m.gameObject;
        }

        /// <summary>The Runecutter Saber: a wrapped grip, a gold basket guard and a long steel blade with a glowing rune line.</summary>
        private static GameObject CastSabreModel(Transform parent, Material core, List<Renderer> gems, out Transform tip, out Transform bladeBase)
        {
            var m = new GameObject("Model_Sabre").transform;
            m.SetParent(parent, false);
            HeldTool(m, "Sabre");
            gems.Add(HeldGem(m, "RuneLine", "SabreRunes", core));
            bladeBase = Child(m, "BladeBase", new Vector3(0, 0, 0.05f));
            tip = Child(m, "Tip", new Vector3(0, 0.054f, 0.87f));
            return m.gameObject;
        }

        /// <summary>The Conductor's Baton: a cork handle, a slim ebony stick and a silver tip with a spark of the school's colour.</summary>
        private static GameObject CastBatonModel(Transform parent, Material core, List<Renderer> gems, out Transform tip)
        {
            var m = new GameObject("Model_Baton").transform;
            m.SetParent(parent, false);
            HeldTool(m, "Baton");
            gems.Add(HeldGem(m, "Spark", "BatonSpark", core));
            tip = Child(m, "Tip", new Vector3(0, 0, 0.39f));
            return m.gameObject;
        }

        /// <summary>The Wisp Lantern: a brass rod with a little caged lantern at its end, its flame the school's colour.</summary>
        private static GameObject CastLanternModel(Transform parent, Material core, List<Renderer> gems, out Transform tip)
        {
            var m = new GameObject("Model_Lantern").transform;
            m.SetParent(parent, false);
            HeldTool(m, "Lantern");
            gems.Add(HeldGem(m, "Flame", "LanternWisp", core));
            tip = Child(m, "Tip", new Vector3(0, 0, 0.37f));
            return m.gameObject;
        }

        /// <summary>The Dominion sidearm: gunmetal frame, a long barrel with brass bands, a glowing cell, angled grip.</summary>
        private static GameObject CastPistolModel(Transform root, Material core, out Transform muzzle, out Renderer cell)
        {
            var go = new GameObject("DominionSidearm");
            go.transform.SetParent(root, false);
            var m = go.transform;
            HeldTool(m, "Sidearm");
            cell = HeldGem(m, "Cell", "SidearmCell", core);
            Child(m, "Grip", new Vector3(0, -0.04f, -0.03f));
            muzzle = Child(m, "Muzzle", new Vector3(0, 0.028f, 0.225f));
            return go;
        }

        private static LineRenderer PatternLine(Transform parent, string name, Material mat, float width)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var line = go.AddComponent<LineRenderer>();
            line.useWorldSpace = true;
            line.positionCount = 0;
            line.widthMultiplier = width;
            line.numCapVertices = 3;
            line.numCornerVertices = 2;
            line.alignment = LineAlignment.View;
            line.sharedMaterial = mat;
            line.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            line.receiveShadows = false;
            return line;
        }

        // ================================================================== the choreography rig

        // The picture each school's bursts and drifts are made of (Textures/Hub/Sprites.png, counted from its top left), and how solid:
        // a flame, a snowflake, a bolt, a leaf, a wisp, a star, a rune, a spark, a cog.
        private static readonly int[] LookCells = { 2, 37, 84, 39, 126, 20, 68, 16, 121 };
        private static readonly float[] LookSolid = { 0.6f, 0.45f, 0.3f, 1f, 0.4f, 0.6f, 0.45f, 0.4f, 0.9f };

        private static SpellCinematic BuildSpellCinematicRig(Transform root, int walk, Texture2D[] glyphTex, Material[] cores, CutscenePlayer cutscenes)
        {
            var rig = Child(root, "SpellCinematic", Vector3.zero);
            var cine = UdonSharpUndo.AddComponent<SpellCinematic>(rig.gameObject);
            cine.cutscenePlayer = cutscenes;
            int looks = GlyphPenData.Labels.Length;
            cine.sparkMats = new Material[looks];
            cine.pictureMats = new Material[looks];
            cine.flashMats = new Material[looks];
            cine.glowMats = new Material[looks];
            cine.flameMats = new Material[looks];
            cine.ringMats = new Material[looks];
            cine.pillarMats = new Material[looks];
            cine.coreMats = cores;
            PrepareRingTexture();
            for (int k = 0; k < looks; k++)
            {
                string label = GlyphPenData.Labels[k];
                Color c = GlyphColors[k];
                // (What streaks is a point of light; what bursts and drifts is its school's own: flames, snow, bolts, leaves...)
                int own = Mathf.Min(k, LookCells.Length - 1);
                cine.sparkMats[k] = LookMat("SpellCineSpark" + label, 47, Color.Lerp(c, Color.white, 0.25f), 0.2f) ?? AuraMat("SpellCineSparkPlain" + label, Color.Lerp(c, Color.white, 0.25f), AuraSparkTex);
                cine.pictureMats[k] = LookMat("SpellCinePicture" + label, LookCells[own], Color.Lerp(c, Color.white, 0.12f), LookSolid[own]) ?? cine.sparkMats[k];
                cine.flashMats[k] = LookMat("SpellCineFlash" + label, 16, Color.Lerp(c, Color.white, 0.45f), 0.15f) ?? cine.sparkMats[k];
                cine.glowMats[k] = AuraMat("SpellCineGlow" + label, c, AuraGlowTex);
                cine.flameMats[k] = AuraMat("SpellCineFlame" + label, Color.Lerp(c, Color.white, 0.15f), AuraFlameTex);
                cine.ringMats[k] = AuraMat("SpellCineRing" + label, Color.Lerp(c, Color.white, 0.2f), SpellRingTex);
                cine.pillarMats[k] = ShaftMat("SpellCinePillar" + label, c * 0.8f);
            }
            var sparks = new List<Renderer>();
            var pictures = new List<Renderer>();
            var flashes = new List<Renderer>();
            var glows = new List<Renderer>();
            var rings = new List<Renderer>();
            var pillars = new List<Renderer>();
            var coreR = new List<Renderer>();
            Material spark0 = cine.sparkMats[0], picture0 = cine.pictureMats[0], glow0 = cine.glowMats[0], ring0 = cine.ringMats[0], pillar0 = cine.pillarMats[0];

            // ---- wind-up
            var rune = Child(rig, "RuneCircle", Vector3.zero);
            Material runeMat = GlyphQuadMat("SpellCineRune");
            cine.runeRenderer = FlatQuad(rune, "Rune", 1f, runeMat, null);
            var runeRing = Child(rune, "RuneRing", new Vector3(0, 0.01f, 0));
            FlatQuad(runeRing, "Ring", 1.3f, ring0, rings);
            cine.runeCircle = rune;
            cine.runeRing = runeRing;
            rune.gameObject.SetActive(false);
            var aura = CinePS(rig, "ChargeAura", spark0, sparks, 0.45f, 0.55f, -4.6f, -3.8f, 0.08f, 0.2f, 0f, ParticleSystemShapeType.Sphere, 2.2f, 1000);
            cine.chargeAura = aura;

            // The battle aura (SpellCinematic.AnimateAura): rings of tongues of flame standing round the caster (the
            // WizardsVRC/AuraFlame shader makes them burn), one inside the other, little flames racing up inside them from
            // round the caster's feet (shrinking as they climb, so they taper as the rings do), and streaks of
            // wind rushing up round them. Sized for a wizard and a 1-pip spell; the script scales them up.
            var flameList = new List<Renderer>();
            cine.auraShell = AuraShell(rig, "AuraShell", 0f, out cine.auraShellRenderer);
            cine.auraShellOuter = AuraShell(rig, "AuraShellOuter", 2.6f, out cine.auraShellOuterRenderer);
            var auraFlames = CinePS(rig, "AuraFlames", cine.flameMats[0], flameList, 0.45f, 0.75f, 0f, 0f, 0.5f, 0.9f, 0f, ParticleSystemShapeType.Circle, 0.42f, 1000);
            var auraFlameShape = auraFlames.shape;
            auraFlameShape.radiusThickness = 0.5f;
            auraFlames.transform.localRotation = Quaternion.Euler(-90f, 0f, 0f);
            var flameRise = auraFlames.velocityOverLifetime;
            flameRise.enabled = true;
            flameRise.space = ParticleSystemSimulationSpace.World;
            flameRise.x = new ParticleSystem.MinMaxCurve(0f, 0f);
            flameRise.y = new ParticleSystem.MinMaxCurve(2.6f, 3.9f);
            flameRise.z = new ParticleSystem.MinMaxCurve(0f, 0f);
            var auraFlameRenderer = auraFlames.GetComponent<ParticleSystemRenderer>();
            auraFlameRenderer.renderMode = ParticleSystemRenderMode.Stretch;
            auraFlameRenderer.lengthScale = 1.35f;
            auraFlameRenderer.velocityScale = 0.06f;
            cine.auraFlames = auraFlames;
            var auraStreaks = CinePS(rig, "AuraStreaks", spark0, sparks, 0.22f, 0.4f, 0f, 0f, 0.04f, 0.09f, 0f, ParticleSystemShapeType.Circle, 1.5f, 600);
            var auraStreakShape = auraStreaks.shape;
            auraStreakShape.radiusThickness = 0.6f;
            auraStreaks.transform.localRotation = Quaternion.Euler(-90f, 0f, 0f);
            var streakRise = auraStreaks.velocityOverLifetime;
            streakRise.enabled = true;
            streakRise.space = ParticleSystemSimulationSpace.World;
            streakRise.x = new ParticleSystem.MinMaxCurve(0f, 0f);
            streakRise.y = new ParticleSystem.MinMaxCurve(8f, 13f);
            streakRise.z = new ParticleSystem.MinMaxCurve(0f, 0f);
            var auraStreakRenderer = auraStreaks.GetComponent<ParticleSystemRenderer>();
            auraStreakRenderer.renderMode = ParticleSystemRenderMode.Stretch;
            auraStreakRenderer.lengthScale = 6f;
            auraStreakRenderer.velocityScale = 0.08f;
            cine.auraStreaks = auraStreaks;
            cine.flameRenderers = flameList.ToArray();
            cine.castPillar = Pillar(rig, "CastPillar", pillar0, pillars, null, null);
            cine.gyroRings = new[] { Ring(rig, "GyroRingA", ring0, rings), Ring(rig, "GyroRingB", ring0, rings) };
            cine.portalBurst = CinePS(rig, "PortalBurst", picture0, pictures, 0.6f, 1.0f, 1.5f, 4.5f, 0.14f, 0.34f, -0.2f, ParticleSystemShapeType.Sphere, 0.5f, 800);
            PictureFx(cine.portalBurst);

            // ---- what a bigger spell's charge adds (tier 2: 3+ pips, tier 3: 5+, tier 4: 7)
            // Grit and motes lifting off the floor: a disc on the floor that emits upward.
            var debris = CinePS(rig, "ChargeDebris", spark0, sparks, 1.6f, 2.6f, 0.3f, 1.1f, 0.05f, 0.13f, -0.12f, ParticleSystemShapeType.Cone, 2.6f, 900);
            var debrisShape = debris.shape;
            debrisShape.angle = 4f;
            debris.transform.localRotation = Quaternion.Euler(-90f, 0f, 0f);
            cine.debris = debris;
            // Sparks dropped at points racing round the rune's rim.
            cine.rimSparks = CinePS(rig, "RimSparks", spark0, sparks, 0.35f, 0.6f, 0.2f, 0.9f, 0.07f, 0.16f, -0.15f, ParticleSystemShapeType.Sphere, 0.1f, 800);
            // Power crackling out of the caster: fast, short-lived streaks in every direction.
            var arcs = CinePS(rig, "ChargeArcs", spark0, sparks, 0.12f, 0.24f, 9f, 17f, 0.05f, 0.1f, 0f, ParticleSystemShapeType.Sphere, 0.25f, 500);
            var arcRenderer = arcs.GetComponent<ParticleSystemRenderer>();
            arcRenderer.renderMode = ParticleSystemRenderMode.Stretch;
            arcRenderer.lengthScale = 5f;
            arcRenderer.velocityScale = 0.07f;
            cine.arcs = arcs;
            // Sparks spiralling up round the caster: born on a ring on the floor, they climb, circle and close in.
            var vortex = CinePS(rig, "ChargeVortex", spark0, sparks, 1.4f, 2.2f, 0f, 0f, 0.06f, 0.15f, 0f, ParticleSystemShapeType.Circle, 1.9f, 1000);
            var vortexShape = vortex.shape;
            vortexShape.radiusThickness = 0.15f;
            vortex.transform.localRotation = Quaternion.Euler(-90f, 0f, 0f);
            var swirl = vortex.velocityOverLifetime;
            swirl.enabled = true;
            swirl.space = ParticleSystemSimulationSpace.World;
            swirl.x = new ParticleSystem.MinMaxCurve(0f);
            swirl.y = new ParticleSystem.MinMaxCurve(1.9f);
            swirl.z = new ParticleSystem.MinMaxCurve(0f);
            swirl.orbitalX = new ParticleSystem.MinMaxCurve(0f);
            swirl.orbitalY = new ParticleSystem.MinMaxCurve(2.6f);
            swirl.orbitalZ = new ParticleSystem.MinMaxCurve(0f);
            swirl.radial = new ParticleSystem.MinMaxCurve(-0.35f);
            cine.vortex = vortex;
            // Light pouring down from the rune in the sky: a disc overhead that emits downward, in streaks.
            var skyfall = CinePS(rig, "Skyfall", spark0, sparks, 0.7f, 1.0f, 8f, 12f, 0.07f, 0.16f, 0.4f, ParticleSystemShapeType.Cone, 3.2f, 1000);
            var skyfallShape = skyfall.shape;
            skyfallShape.angle = 2f;
            skyfall.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
            var skyfallRenderer = skyfall.GetComponent<ParticleSystemRenderer>();
            skyfallRenderer.renderMode = ParticleSystemRenderMode.Stretch;
            skyfallRenderer.lengthScale = 4f;
            skyfallRenderer.velocityScale = 0.05f;
            cine.skyfall = skyfall;
            // The dark: a sphere 60 m across round the ring (WizardsVRC/DuskVeil), everything but the magic dimmed inside it.
            var dusk = new GameObject("DuskDome");
            dusk.transform.SetParent(rig, false);
            dusk.transform.localScale = Vector3.one * 60f;
            dusk.AddComponent<MeshFilter>().sharedMesh = InsideSphereMesh();
            var duskR = dusk.AddComponent<MeshRenderer>();
            duskR.sharedMaterial = DuskVeilMat();
            duskR.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            duskR.receiveShadows = false;
            dusk.SetActive(false);
            cine.duskDome = dusk.transform;
            cine.duskRenderer = duskR;
            // The school's rune in the sky (the same drawn-symbol quad as the one on the floor, seen from underneath).
            var sky = Child(rig, "SkySigil", Vector3.zero);
            cine.skySigilRenderer = FlatQuad(sky, "Rune", 1f, GlyphQuadMat("SpellCineSkySigil"), null);
            cine.skySigil = sky;
            sky.gameObject.SetActive(false);

            // ---- the unleash: a ring of sparks racing out along the floor, and the power core over the caster
            var shock = CinePS(rig, "Shockwave", spark0, sparks, 0.6f, 0.9f, 7f, 10f, 0.12f, 0.3f, 0f, ParticleSystemShapeType.Circle, 0.4f, 1000);
            var shockShape = shock.shape;
            shockShape.radiusThickness = 0f;
            shock.transform.localRotation = Quaternion.Euler(-90f, 0f, 0f);
            cine.shockwave = shock;
            var core = Child(rig, "PowerCore", Vector3.zero);
            var coreOrb = Shape(core, "Orb", Fx("Orb"), Vector3.zero, Vector3.one, cores[0], false, Quaternion.identity);
            coreOrb.isStatic = false;
            coreOrb.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            coreR.Add(coreOrb.GetComponent<Renderer>());
            var coreHalo = CinePS(core, "Halo", glow0, glows, 0.25f, 0.4f, 0f, 0f, 1.7f, 2.3f, 0f, ParticleSystemShapeType.Sphere, 0.01f, 60);
            var coreHaloEmission = coreHalo.emission;
            coreHaloEmission.rateOverTime = 30f;
            core.gameObject.SetActive(false);
            cine.powerCore = core;
            cine.coreMotes = CinePS(rig, "CoreMotes", spark0, sparks, 0.4f, 0.55f, -3.6f, -2.8f, 0.06f, 0.15f, 0f, ParticleSystemShapeType.Sphere, 1.6f, 800);

            // ---- release
            var release = CinePS(rig, "ReleaseBurst", glow0, glows, 0.3f, 0.5f, 3.5f, 7f, 0.12f, 0.35f, 0f, ParticleSystemShapeType.Cone, 0.08f, 300);
            var rshape = release.shape;
            rshape.angle = 16f;
            cine.releaseBurst = release;
            int heads = SpellCinematic.MAX_HEADS;
            cine.heads = new Transform[heads];
            cine.headShapes = new Renderer[heads * SpellCinematic.SHAPES];
            for (int i = 0; i < heads; i++)
            {
                var h = Child(rig, "Bolt" + i, Vector3.zero);
                var orb = Shape(h, "Orb", Fx("Orb"), Vector3.zero, Vector3.one * 0.36f, cores[0], false, Quaternion.identity);
                var shard = Shape(h, "Shard", Fx("Shard"), Vector3.zero, new Vector3(0.2f, 0.62f, 0.2f), cores[0], false, Quaternion.Euler(90f, 0, 0));
                var disc = Shape(h, "Disc", Fx("Shock"), Vector3.zero, new Vector3(0.24f, 0.3f, 0.24f), cores[0], false, Quaternion.Euler(90f, 0, 0));
                GameObject[] shapes = { orb, shard, disc };
                for (int k = 0; k < shapes.Length; k++)
                {
                    shapes[k].isStatic = false;
                    var r = shapes[k].GetComponent<Renderer>();
                    r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    r.enabled = k == 0;
                    coreR.Add(r);
                    cine.headShapes[i * SpellCinematic.SHAPES + k] = r;
                }
                // Trails: sparks, and a soft glow round the head.
                var trail = CinePS(h, "Trail", picture0, pictures, 0.3f, 0.5f, 0f, 0.4f, 0.12f, 0.28f, 0f, ParticleSystemShapeType.Sphere, 0.08f, 300);
                PictureFx(trail);
                var tem = trail.emission;
                tem.rateOverDistance = 14f;
                var halo = CinePS(h, "Halo", glow0, glows, 0.12f, 0.2f, 0f, 0f, 0.5f, 0.7f, 0f, ParticleSystemShapeType.Sphere, 0.01f, 60);
                var hem = halo.emission;
                hem.rateOverTime = 40f;
                h.gameObject.SetActive(false);
                cine.heads[i] = h;
            }
            cine.beam = Pillar(rig, "Beam", pillar0, pillars, cores[0], coreR);
            cine.portals = new[] { Portal(rig, "PortalIn", ring0, glow0, rings, glows), Portal(rig, "PortalOut", ring0, glow0, rings, glows) };

            // ---- impact
            cine.impactBurst = CinePS(rig, "ImpactBurst", picture0, pictures, 0.4f, 0.8f, 2f, 6f, 0.14f, 0.36f, 0.2f, ParticleSystemShapeType.Sphere, 0.4f, 1400);
            PictureFx(cine.impactBurst);
            var shards = CinePS(rig, "ShardBurst", spark0, sparks, 0.8f, 1.4f, 4f, 8f, 0.06f, 0.14f, 1.2f, ParticleSystemShapeType.Sphere, 0.3f, 800);
            var sr = shards.GetComponent<ParticleSystemRenderer>();
            sr.renderMode = ParticleSystemRenderMode.Stretch;
            sr.lengthScale = 2.5f;
            sr.velocityScale = 0.04f;
            cine.shardBurst = shards;
            var flash = Shape(rig, "ImpactFlash", Fx("Burst"), Vector3.zero, Vector3.one, cores[0], false, Quaternion.identity);
            flash.isStatic = false;
            flash.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            coreR.Add(flash.GetComponent<Renderer>());
            flash.SetActive(false);
            cine.impactFlash = flash.transform;
            cine.shockRings = new[] { Ring(rig, "ShockRingA", ring0, rings), Ring(rig, "ShockRingB", ring0, rings), Ring(rig, "ShockRingC", ring0, rings) };
            cine.impactPillar = Pillar(rig, "ImpactPillar", pillar0, pillars, null, null);
            // The flash of the hit: one great spark, gone in a blink.
            cine.flashBurst = CinePS(rig, "FlashBurst", cine.flashMats[0], flashes, 0.16f, 0.22f, 0f, 0f, 2.6f, 3.4f, 0f, ParticleSystemShapeType.Sphere, 0.01f, 8);
            cine.flashBurst.GetComponent<ParticleSystemRenderer>().maxParticleSize = 0.9f;
            cine.spikes = new Transform[8];
            // (Where a school has its own, they're that: basalt, ice, thorns: Tools/blender/stars_sets.py. Any other's are plain crystals of light.)
            var spikeModels = new List<Renderer>();
            var spikeModelLook = new List<int>();
            var spikePlain = new List<Renderer>();
            for (int i = 0; i < 8; i++)
            {
                var s = Child(rig, "Spike" + i, Vector3.zero);
                var g = Shape(s, "Shape", Fx("Shard"), new Vector3(0, 0.5f, 0), Vector3.one, cores[0], false, Quaternion.identity);
                g.isStatic = false;
                g.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                coreR.Add(g.GetComponent<Renderer>());
                spikePlain.Add(g.GetComponent<Renderer>());
                for (int k = 0; k < looks; k++)
                {
                    ModelShape own;
                    string model = "Summons/Shot_" + (StarSet + k);
                    if (!HasModel(model) || !ShapeOfModel(model, out own)) continue;
                    Material mat = ModelMat("Summons_Shot_" + (StarSet + k), ModelsDir + "/" + model + ".png", Color.white);
                    var o = Shape(s, "Own" + k, own.mesh, Vector3.zero, Vector3.one, mat, false, Quaternion.Euler(0f, i * 77f, 0f));
                    o.isStatic = false;
                    var or = o.GetComponent<Renderer>();
                    or.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    or.enabled = false;
                    spikeModels.Add(or);
                    spikeModelLook.Add(k);
                }
                s.gameObject.SetActive(false);
                cine.spikes[i] = s;
            }
            cine.spikeModels = spikeModels.ToArray();
            cine.spikeModelLook = spikeModelLook.ToArray();
            cine.spikePlain = spikePlain.ToArray();
            var stamp = Child(rig, "SigilStamp", Vector3.zero);
            cine.sigilRenderer = FlatQuad(stamp, "Rune", 1f, GlyphQuadMat("SpellCineSigil"), null);
            cine.sigilStamp = stamp;
            stamp.gameObject.SetActive(false);
            cine.embers = CinePS(rig, "Embers", picture0, pictures, 1.0f, 1.8f, 0.4f, 1.4f, 0.09f, 0.22f, -0.3f, ParticleSystemShapeType.Sphere, 0.8f, 1000);
            PictureFx(cine.embers);
            var lightGo = Child(rig, "SpellLight", Vector3.zero).gameObject;
            var light = lightGo.AddComponent<Light>();
            light.type = LightType.Point;
            light.shadows = LightShadows.None;
            light.range = 6f;
            light.intensity = 0f;
            lightGo.SetActive(false);
            cine.fxLight = light;

            cine.sparkRenderers = sparks.ToArray();
            cine.pictureRenderers = pictures.ToArray();
            cine.flashRenderers = flashes.ToArray();
            cine.glowRenderers = glows.ToArray();
            cine.ringRenderers = rings.ToArray();
            cine.pillarRenderers = pillars.ToArray();
            cine.coreRenderers = coreR.ToArray();
            cine.glyphDrawTex = glyphTex;
            cine.glyphColors = (Color[])GlyphColors.Clone();
            cine.glyphEdgeColors = (Color[])GlyphEdgeColors.Clone();

            // ---- the caster's fade: an inside-out sphere on their head
            var fade = FxAt(root, "SpellFade", "Bubble", Vector3.zero, Vector3.one * 0.34f, null, Quaternion.identity);
            var fr = fade.GetComponent<Renderer>();
            fr.sharedMaterial = SpellFadeMat();
            fr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            fr.receiveShadows = false;
            fade.layer = walk;
            fade.SetActive(false);
            cine.fadeSphere = fade.transform;
            cine.fadeRenderer = fr;

            // (On an object of its own: it goes to wherever each sound comes from, and nothing of the spell may go with it.)
            var sfx = Child(rig, "Sounds", Vector3.zero).gameObject.AddComponent<AudioSource>();
            sfx.playOnAwake = false;
            sfx.volume = DuelVolume;
            sfx.spatialBlend = 0.75f;
            sfx.minDistance = 6f;
            sfx.maxDistance = 50f;
            sfx.rolloffMode = AudioRolloffMode.Linear;
            cine.sfx = sfx;
            cine.whooshSound = CastClip("Spell_Whoosh");
            cine.releaseSound = CastClip("Spell_Release");
            cine.impactSound = CastClip("Spell_Impact");
            cine.impactBigSound = CastClip("Spell_ImpactBig");
            cine.surgeSound = CastClip("Spell_Surge");
            cine.igniteSound = CastClip("Spell_Ignite");
            // The hum of the charge has a source of its own (it's started part-way in, and cut off on the release).
            var hum = Child(rig, "ChargeHum", Vector3.zero).gameObject.AddComponent<AudioSource>();
            hum.playOnAwake = false;
            hum.loop = false;
            hum.spatialBlend = 0.75f;
            hum.minDistance = 6f;
            hum.maxDistance = 50f;
            hum.rolloffMode = AudioRolloffMode.Linear;
            cine.chargeAudio = hum;
            cine.chargeSound = CastClip("Spell_Charge");

            // ---- spells with staging of their own: Sunfire Wyrm's dragon (WizardsVRCSceneBuilder.Wyrm.cs)

            // Nothing in the rig is static or casts shadows.
            foreach (Transform t in rig.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = false;
            return cine;
        }

        /// <summary>The dark for a big spell's charge (WizardsVRC/DuskVeil): clear until SpellCinematic drives its colour's alpha.</summary>
        /// <summary>
        /// The battle aura's flames: rings of upright strips about the origin, the tallest 1 high, the widest ring 1 across, each
        /// carrying what the WizardsVRC/AuraFlame shader needs to make a tongue of flame of it (which way it stands, a number of its
        /// own, how tall it is).
        /// </summary>
        private static Mesh AuraBlazeMesh()
        {
            Directory.CreateDirectory(MeshesDir);
            string path = MeshesDir + "/PSX_AuraBlaze.asset";
            var v = new List<Vector3>();
            var n = new List<Vector3>();
            var uv = new List<Vector2>();
            var who = new List<Vector2>();
            var tallness = new List<Vector2>();
            var tris = new List<int>();
            var random = new System.Random(11);
            // How many, how far out, how tall (from, to), how wide: a wall of them, taller ones inside it, and little ones at its foot.
            float[][] rings = { new[] { 15f, 0.40f, 0.60f, 0.96f, 0.30f }, new[] { 9f, 0.24f, 0.78f, 1.0f, 0.26f }, new[] { 17f, 0.49f, 0.20f, 0.38f, 0.19f } };
            const int rows = 7;
            foreach (float[] ring in rings)
            {
                int count = Mathf.RoundToInt(ring[0]);
                for (int i = 0; i < count; i++)
                {
                    float angle = (i + 0.3f * (float)random.NextDouble()) / count * Mathf.PI * 2f;
                    float tall = Mathf.Lerp(ring[2], ring[3], (float)random.NextDouble());
                    float own = (float)random.NextDouble();
                    var outward = new Vector3(Mathf.Cos(angle), 0f, Mathf.Sin(angle));
                    var along = new Vector3(-outward.z, 0f, outward.x);
                    int first = v.Count;
                    for (int r = 0; r <= rows; r++)
                        for (int c = -1; c <= 1; c++)
                        {
                            float u = r / (float)rows;
                            v.Add(outward * (ring[1] + (c == 0 ? ring[4] * 0.16f : 0f)) + along * (c * ring[4] * 0.5f) + Vector3.up * (u * tall));
                            n.Add(outward);
                            uv.Add(new Vector2(c, u));
                            who.Add(new Vector2(angle, own));
                            tallness.Add(new Vector2(tall, ring[4]));
                        }
                    for (int r = 0; r < rows; r++)
                        for (int c = 0; c < 2; c++)
                        {
                            int a = first + r * 3 + c;
                            tris.AddRange(new[] { a, a + 3, a + 1, a + 1, a + 3, a + 4 });
                        }
                }
            }
            var mesh = AssetDatabase.LoadAssetAtPath<Mesh>(path);
            bool fresh = mesh == null;
            if (fresh) mesh = new Mesh { name = "PSX_AuraBlaze" };
            else mesh.Clear();
            mesh.SetVertices(v);
            mesh.SetNormals(n);
            mesh.SetUVs(0, uv);
            mesh.SetUVs(1, who);
            mesh.SetUVs(2, tallness);
            mesh.SetTriangles(tris, 0);
            // The shader throws them well outside the mesh: tell the culling so (or they'd vanish at the screen's edge).
            mesh.bounds = new Bounds(new Vector3(0f, 0.75f, 0f), new Vector3(1.8f, 1.6f, 1.8f));
            if (fresh) AssetDatabase.CreateAsset(mesh, path);
            else EditorUtility.SetDirty(mesh);
            return mesh;
        }

        /// <summary>
        /// One ring of the battle aura (AuraBlazeMesh), standing on its origin, 1 tall and 1 across, wearing the WizardsVRC/AuraFlame
        /// shader (which makes it burn). 'seed' keeps two of them from moving together.
        /// </summary>
        private static Transform AuraShell(Transform rig, string name, float seed, out Renderer renderer)
        {
            Mesh mesh = AuraBlazeMesh();
            Directory.CreateDirectory(MaterialsDir);
            string path = MaterialsDir + "/Spell" + name + ".mat";
            var shader = Shader.Find("WizardsVRC/AuraFlame");
            if (shader == null) Debug.LogError("[WizardsVRC] Shader WizardsVRC/AuraFlame is missing; the charge's aura will have no shell (just its flames).");
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(shader ?? Shader.Find("Legacy Shaders/Particles/Additive"));
                AssetDatabase.CreateAsset(mat, path);
            }
            if (shader != null)
            {
                mat.shader = shader;
                mat.SetFloat("_Power", 0f);
                mat.SetFloat("_Seed", seed);
            }
            EditorUtility.SetDirty(mat);
            var go = Child(rig, name, Vector3.zero).gameObject;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            renderer = r;
            go.SetActive(false);
            return go.transform;
        }

        private static Material DuskVeilMat()
        {
            Directory.CreateDirectory(MaterialsDir);
            string path = MaterialsDir + "/SpellDuskVeil.mat";
            var shader = Shader.Find("WizardsVRC/DuskVeil");
            if (shader == null) Debug.LogError("[WizardsVRC] Shader WizardsVRC/DuskVeil is missing; big spells won't darken the ring as they charge.");
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(shader ?? Shader.Find("Sprites/Default"));
                AssetDatabase.CreateAsset(mat, path);
            }
            if (shader != null) mat.shader = shader;
            mat.SetColor("_Color", new Color(0f, 0f, 0f, 0f));
            EditorUtility.SetDirty(mat);
            return mat;
        }

        private static Material SpellFadeMat()
        {
            Directory.CreateDirectory(MaterialsDir);
            string path = MaterialsDir + "/SpellFade.mat";
            var shader = Shader.Find("WizardsVRC/SpellFade");
            if (shader == null) Debug.LogError("[WizardsVRC] Shader WizardsVRC/SpellFade is missing; spell cinematics won't fade.");
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(shader ?? Shader.Find("Unlit/Color"));
                AssetDatabase.CreateAsset(mat, path);
            }
            if (shader != null) mat.shader = shader;
            mat.SetFloat("_Fade", 0f);
            EditorUtility.SetDirty(mat);
            return mat;
        }

        /// <summary>The ring texture's import settings (soft, clamped).</summary>
        private static void PrepareRingTexture()
        {
            var imp = AssetImporter.GetAtPath(SpellRingTex) as TextureImporter;
            if (imp == null) { Debug.LogWarning("[WizardsVRC] Missing " + SpellRingTex + " (run Tools/make_spell_ring.py)."); return; }
            if (imp.wrapMode != TextureWrapMode.Clamp || !imp.alphaIsTransparency)
            {
                imp.wrapMode = TextureWrapMode.Clamp;
                imp.alphaIsTransparency = true;
                imp.SaveAndReimport();
            }
        }

        /// <summary>A flat quad (lying in its parent's XZ plane, facing up), 'size' across.</summary>
        private static Renderer FlatQuad(Transform parent, string name, float size, Material mat, List<Renderer> list)
        {
            var q = PictureCard();
            q.name = name;
            q.transform.SetParent(parent, false);
            q.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
            q.transform.localScale = new Vector3(size, size, 1f);
            var r = q.GetComponent<Renderer>();
            if (mat != null) r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            if (list != null) list.Add(r);
            return r;
        }

        /// <summary>A ring 1 m across (its pivot scaled at runtime), flat in the pivot's XZ plane.</summary>
        private static Transform Ring(Transform parent, string name, Material mat, List<Renderer> rings)
        {
            var pivot = Child(parent, name, Vector3.zero);
            FlatQuad(pivot, "Ring", 1f, mat, rings);
            pivot.gameObject.SetActive(false);
            return pivot;
        }

        /// <summary>A ring with a glowing middle: something comes through it along the pivot's +Y.</summary>
        private static Transform Portal(Transform parent, string name, Material ring, Material glow, List<Renderer> rings, List<Renderer> glows)
        {
            var pivot = Child(parent, name, Vector3.zero);
            FlatQuad(pivot, "Ring", 1f, ring, rings);
            FlatQuad(pivot, "Middle", 0.8f, glow, glows);
            pivot.gameObject.SetActive(false);
            return pivot;
        }

        /// <summary>A column of light 1 m wide and 1 m up its pivot's +Y (soft crossed planes), with a solid core if given.</summary>
        private static Transform Pillar(Transform parent, string name, Material shaft, List<Renderer> pillars, Material core, List<Renderer> cores)
        {
            var pivot = Child(parent, name, Vector3.zero);
            var go = LightShaft(pivot, "Shaft", Vector3.zero, Vector3.up, 1f, shaft);
            go.isStatic = false;
            pillars.Add(go.GetComponent<Renderer>());
            if (core != null)
            {
                var c = Shape(pivot, "Core", Fx("Beam"), Vector3.zero, new Vector3(0.26f, 1f, 0.26f), core, false, Quaternion.identity);
                c.isStatic = false;
                c.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                if (cores != null) cores.Add(c.GetComponent<Renderer>());
            }
            pivot.gameObject.SetActive(false);
            return pivot;
        }

        /// <summary>
        /// A particle system that only ever emits when told (Emit; it keeps running with no rate of its own), in world space
        /// and scaled with its transform: lifetime, speed and size ranges, gravity, its emission shape.
        /// </summary>
        private static ParticleSystem CinePS(Transform parent, string name, Material mat, List<Renderer> list, float life0, float life1,
            float speed0, float speed1, float size0, float size1, float gravity, ParticleSystemShapeType shapeType, float radius, int max)
        {
            var go = Child(parent, name, Vector3.zero).gameObject;
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var main = ps.main;
            main.loop = true;
            main.playOnAwake = true;
            main.duration = 1f;
            main.startLifetime = new ParticleSystem.MinMaxCurve(life0, life1);
            main.startSpeed = new ParticleSystem.MinMaxCurve(speed0, speed1);
            main.startSize = new ParticleSystem.MinMaxCurve(size0, size1);
            main.startColor = Color.white;
            main.gravityModifier = gravity;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.scalingMode = ParticleSystemScalingMode.Hierarchy;
            main.maxParticles = max;
            var em = ps.emission;
            em.rateOverTime = 0f;
            var shape = ps.shape;
            shape.shapeType = shapeType;
            shape.radius = radius;
            var col = ps.colorOverLifetime;
            col.enabled = true;
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                new[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(0.8f, 0.6f), new GradientAlphaKey(0f, 1f) });
            col.color = g;
            var sol = ps.sizeOverLifetime;
            sol.enabled = true;
            sol.size = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0f, 1f, 1f, 0.2f));
            var r = go.GetComponent<ParticleSystemRenderer>();
            r.sharedMaterial = mat;
            r.renderMode = ParticleSystemRenderMode.Billboard;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            if (list != null) list.Add(r);
            return ps;
        }
    }
}
