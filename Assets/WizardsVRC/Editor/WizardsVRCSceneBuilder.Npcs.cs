using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The people you talk to: the Headmaster, the seven professors and every street NPC. A design (<see cref="NpcLook"/>, in
    /// NpcLooks.cs) says what someone is like: build and height, outfit and colours, hat, what they carry, their temper. Their
    /// animal is chosen in AnimalFolk.cs; their body is a model made from all that in Blender (Tools/blender/people.py) and
    /// put in the scene by NpcModels.cs.
    ///
    /// Every body has the same joints (Model > Hips > Spine > Neck/Head and both arms), so all of them share a few Animator
    /// controllers, made here: a slow idle (breathing, looking about, shifting its weight; one of three so neighbours don't
    /// move in step, a floating one for ghosts, and a slouched one: hunched, head thrust forward), how they stand while
    /// listening in a story scene, and a gesture for every emote a scene can ask for ("Talk" when you click them).
    /// The model faces its local -Z.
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

        /// <summary>What a character is. Nobody is Human: that's only a look whose animal hasn't been chosen yet (AnimalFolk).</summary>
        private enum NpcSpecies
        {
            Human, Draconian, Minotaur, Kobold, Unicorn, Lizard, Tortoise,
            Wolf, Coyote, Fox, Dog, Hound, Cat, Caracal, Tiger, Lioness, Bear, Badger, Raccoon, Otter, Weasel, Beaver, Squirrel, Mouse, Rabbit,
            Hedgehog, Mole, Bat, Stag, Doe, Goat, Ram, Cow, Ox, Horse, Boar, Rhino, Walrus, Toad,
            Songbird, Owl, Puffin, Falcon, Eagle, Raven, Rooster, Vulture,
        }

        private class NpcLook
        {
            public NpcSpecies species = NpcSpecies.Human;
            public int reptile;                            // a Lizard's kind: 0 iguana, 1 gecko, 2 frilled, 3 horned, 4 crocodile
            public Color belly = new Color(-1f, 0f, 0f);   // snout, muzzle and belly (r < 0 = the skin, lightened)
            public Color horn = new Color(0.92f, 0.86f, 0.7f);
            public Color mark = new Color(-1f, 0f, 0f);    // an animal's markings: stripes, mask, socks (r < 0 = none)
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
            public string modelKey;   // the name its Blender model goes by (WizardsVRCSceneBuilder.ModelSpecs.cs)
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
            _lookSpecs.Clear();
            _monsterSpecs.Clear();
            _spellSpecs.Clear();
            ResetCutscenes();   // the bodies' register and the stand-ins made from it (WizardsVRCSceneBuilder.Cutscenes.cs)
            if (AssetDatabase.IsValidFolder(NpcDir)) AssetDatabase.DeleteAsset(NpcDir);
        }

        private static Transform Pivot(Transform parent, string name, Vector3 pos, Vector3 euler = default(Vector3))
        {
            var t = Child(parent, name, pos);
            t.localRotation = Quaternion.Euler(euler);
            t.gameObject.isStatic = false;
            return t;
        }

        /// <summary>How big a build stands (the models are all made to one scale; how a build is shaped is in people.py).</summary>
        private static float BuildScale(NpcLook L)
        {
            switch (L.build)
            {
                case NpcBuild.Tall: return 1.08f * L.height;
                case NpcBuild.Small: return 0.7f * L.height;
                case NpcBuild.Elder: return 0.96f * L.height;
                case NpcBuild.Hulking: return 1.08f * L.height;
                default: return L.height;
            }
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
            string key = LookKey(name, L);
            AnimalFolk(L, key);   // everyone is an animal (WizardsVRCSceneBuilder.AnimalFolk.cs)
            var root = Child(parent, name, pos);
            root.localRotation = Quaternion.Euler(0, yaw, 0);
            var model = Pivot(root, "Model", new Vector3(0, L.stand + (L.ghost ? 0.15f : 0f), 0));
            model.localScale = Vector3.one * BuildScale(L);
            if (L.stand > 0f) Model(root, "Street/StandingCrate", Vector3.zero, Quaternion.identity, new Vector3(1f, L.stand / 0.45f, 1f)).isStatic = false;
            PersonBody(model, L, key, out top, out faceY);   // (WizardsVRCSceneBuilder.NpcModels.cs)
            return FinishNpc(root, name, title, hint, top, faceY, L, standIn, 1.15f, 1.15f);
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
