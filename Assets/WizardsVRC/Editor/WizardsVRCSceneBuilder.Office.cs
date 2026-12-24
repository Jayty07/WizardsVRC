using System.Collections.Generic;
using System.IO;
using UdonSharp;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Headmaster's office, furnished to look lived in (office-local: floor at y 0, x -7..7, z -6 (the back wall,
    /// behind the Headmaster) .. 6 (the door); the select canvas hangs in the middle of the east wall, so only its corners
    /// are furnished). What's in it:
    ///   - Back wall: two floor-to-ceiling bookcases crammed with books (some leaning, some stacked flat) and curios,
    ///     a library ladder, the seven schools' crests over them, and between them a tall arched window with a cushioned
    ///     window seat and the daylight falling in across the floor.
    ///   - The desk: drawers and a gold star on its front, and the clutter of a busy Headmaster: papers, an open book,
    ///     an inkwell and quill, sealed letters, a teacup, a candle, an hourglass, books piled up, the scrying orb on its
    ///     stand. His tall velvet chair behind, his owl asleep-eyed on a perch beside him.
    ///   - West wall: a stone fireplace with a real crackling fire, a mantel of clock, candlesticks and keepsakes, a portrait
    ///     of the first Headmaster over it, firewood, fire irons, a hearth rug with the office cat curled up on it, and two
    ///     armchairs you can sit in round a little tea table.
    ///   - North wall by the door: a potion cabinet of glowing bottles; a brass orrery turning on its table under a star
    ///     chart. East corners: a ticking grandfather clock, a coat stand with his travelling cloak and hat.
    ///   - Overhead: beams, a candle chandelier and candles floating over the bookcases. A trunk, a basket of scrolls and a
    ///     pile of books on the floor.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static void FurnishOffice(Transform office, Material trim, Material gold, Material wood, Material window, float roomH)
        {
            var darkWood = PMat("OfficeDarkWood", new Color(0.27f, 0.15f, 0.08f), 1f);
            Color velvet = new Color(0.42f, 0.2f, 0.58f), iceBlue = new Color(0.62f, 0.85f, 1f);
            var animated = new List<Transform>();
            // Everything here is a model (Tools/blender/props_rooms.py). The walls' inner faces: z -5.8 (back) and 5.8, x -6.8 and 6.8.
            const float back = -5.8f, wallX = 6.8f;
            Quaternion east = Quaternion.Euler(0f, 90f, 0f), west = Quaternion.Euler(0f, -90f, 0f), south = Quaternion.Euler(0f, 180f, 0f);

            // ---------------------------------------------------------------- floor and ceiling
            Model(office, "Room/OfficeRug", new Vector3(0, 0, -0.6f));
            foreach (float z in new[] { -4f, 0f, 4f })
                Deco(office, PrimitiveType.Cube, "CeilingBeam", new Vector3(0, roomH - 0.18f, z), new Vector3(14f, 0.32f, 0.32f), darkWood, Quaternion.identity, false);

            // ---------------------------------------------------------------- back wall: bookcases, window, crests
            Solid(Model(office, "Room/BookcaseBig0", new Vector3(-4.3f, 0, back)));
            Solid(Model(office, "Room/BookcaseBig1", new Vector3(4.3f, 0, back)));
            // The library ladder leaning on the right-hand case.
            Model(office, "Room/LibraryLadder", new Vector3(5.1f, 0, -4.2f));
            // The tall window between the cases with a cushioned seat, and daylight falling in.
            Solid(Model(office, "Room/OfficeWindow", new Vector3(0, 0, back), 0f, 1f, "Glass", new Tint(new Color(1f, 0.9f, 0.62f), 0.35f), "Paint", velvet, "Crystal", new Tint(iceBlue, 0.3f)), 0.96f);
            Model(office, "Room/OpenBook", new Vector3(0.3f, 0.76f, -5.25f), 20f, 0.9f, "Paint", new Color(0.6f, 0.2f, 0.12f));
            LightShaft(office, "WindowDaylight", new Vector3(0, 4.6f, -5.7f), new Vector3(0.5f, 0.02f, -2.9f), 2.6f, ShaftMat("OfficeDaylight", new Color(1f, 0.92f, 0.72f, 0.2f)));
            // The seven schools' crests in a row above the cases and the window.
            for (int s = 0; s < 7; s++)
                Model(office, "Room/Crest", new Vector3(-5.4f + s * 1.8f, 6.6f, back), Quaternion.identity, new Vector3(0.62f, 0.62f, 1f), "Paint", SchoolColors[s]);

            // ---------------------------------------------------------------- the desk and the Headmaster's corner
            Solid(Model(office, "Room/HeadDesk", new Vector3(0, 0, -2.2f)), 0.98f);
            FxAt(office, "DeskOrb", "Orb", new Vector3(-1.15f, 1.42f, -2.35f), Vector3.one * 0.36f, PMat("Crystal_9FD8FF", iceBlue, 1f, new Color(0.37f, 0.5f, 0.6f)), Quaternion.identity);
            PointLight(office, new Vector3(1.4f, 1.6f, -2.5f), new Color(1f, 0.75f, 0.45f), 3.5f, 0.8f);
            Solid(Model(office, "Room/HeadChair", new Vector3(0, 0, -4.45f), 0f, 1f, "Paint", velvet, "Crystal", new Tint(iceBlue, 0.4f)));
            // His owl on its perch, watching the door.
            Owl(office, new Vector3(2.75f, 0, -4.1f), animated);

            // ---------------------------------------------------------------- west wall: the fireplace and its armchairs
            {
                Solid(Model(office, "Room/Hearth", new Vector3(-wallX, 0, 2f), east, Vector3.one, "Crystal", new Tint(new Color(0.75f, 0.55f, 1f), 0.4f)), 0.9f);
                Model(office, "Room/HearthHood", new Vector3(-wallX, 2.6f, 2f), east, new Vector3(1f, roomH - 2.6f, 0.5f), "Stone", PsxTexMat("OfficeHearthStone", new Color(0.7f, 0.66f, 0.68f), TileTexture(TerrainTexDir + "/StoneWall.png"), 1.6f));
                PointLight(office, new Vector3(-5.6f, 1.2f, 2f), new Color(1f, 0.55f, 0.2f), 7f, 1.4f);
                Light fireLight = office.GetChild(office.childCount - 1).GetComponent<Light>();
                fireLight.gameObject.name = "HearthLight";
                var fire = HearthFire(office, new Vector3(-wallX + 0.5f, 0.3f, 2f), Vector3.forward, Quaternion.LookRotation(Vector3.right), fireLight);
                fire.transform.localScale = Vector3.one * 0.55f;
                ExtraBehaviours.Add(fire);

                // The first Headmaster's portrait over the mantel, and the plate beneath it.
                Model(office, "Room/Portrait", new Vector3(-wallX + 0.27f, 4.8f, 2f), east, Vector3.one);
                WorldText(office, "PortraitPlate", new Vector3(-wallX + 0.4f, 3.52f, 2f), Quaternion.Euler(0, -90f, 0), new Vector2(600, 70), 0.0025f, "Aldous Wyndhallow, first Headmaster", 40)
                    .color = new Color(1f, 0.86f, 0.5f);

                // Firewood stacked on the left, fire irons on the right.
                Solid(Model(office, "Room/FireLogs", new Vector3(-6.4f, 0, -0.2f), east, Vector3.one));
                Model(office, "Room/FireIrons", new Vector3(-6.3f, 0, 3.95f), 30f);

                // The hearth rug, the cat asleep on it, and two armchairs round a tea table.
                Model(office, "Room/HearthRug0", new Vector3(-5f, 0, 2f));
                Cat(office, new Vector3(-5.3f, 0.04f, 2.55f), animated);
                foreach (float s in new[] { -1f, 1f })
                {
                    Vector3 at = new Vector3(-3.95f, 0, 2.0f + s * 1.35f);
                    Vector3 face = (new Vector3(-6.2f, 0, 2.0f) - at).normalized;
                    MakeChair(office, "Armchair", at, face, velvet, ExtraBehaviours, 0.85f, true);
                }
                Model(office, "Room/TeaTable", new Vector3(-3.7f, 0, 2f), 70f);
            }

            // ---------------------------------------------------------------- north wall, either side of the door
            Solid(Model(office, "Room/PotionCabinet", new Vector3(-3.1f, 0, -back), south, Vector3.one), 0.95f);
            {
                // The orrery on its table, under a star chart.
                Vector3 ot = new Vector3(3.2f, 0, 4.9f);
                Model(office, "Room/OrreryStand", ot);
                TrunkCollider(office, ot, 0.5f, 0.86f);
                Orrery(office, ot + new Vector3(0, 0.86f, 0), animated);
                Model(office, "Room/StarChart", new Vector3(3.2f, 3.3f, -back), south, Vector3.one);
            }
            Planter(office, new Vector3(-5.6f, 0, 5.2f));

            // ---------------------------------------------------------------- east side
            GrandfatherClock(office, new Vector3(wallX, 0, -4.3f), animated);
            Model(office, "Room/CoatStand", new Vector3(6.2f, 0, 5.2f), 200f, 1f, "Paint", velvet);
            TrunkCollider(office, new Vector3(6.2f, 0, 5.2f), 0.25f, 2f);

            // ---------------------------------------------------------------- overhead: chandelier and floating candles
            Model(office, "Room/Chandelier", new Vector3(0, 5.2f, -0.5f), 0f, 1f, "Crystal", new Tint(iceBlue, 0.4f));
            ChainFrom(office, new Vector3(0, roomH, -0.5f), roomH - 5.8f);
            for (int k = 0; k < 7; k++)
            {
                // Over the bookcases and the desk, each bobbing on its own.
                float x = -5.4f + k * 1.8f + R(-0.3f, 0.3f);
                var fc = Child(office, "FloatingCandle" + k, new Vector3(x, 4.1f + R(-0.25f, 0.35f), -4.3f + R(-0.5f, 0.5f)));
                Model(fc, "Room/FloatCandle", Vector3.zero, k * 50f, 1.2f);
                var clip = NewClip("FloatingCandle" + k, true);
                Wave(clip, "", "posy", 4f + (k % 3), 1, fc.localPosition.y, 0.12f, k * 0.13f);
                Keys(clip, "", "posx", 0, fc.localPosition.x, 1f, fc.localPosition.x);
                Keys(clip, "", "posz", 0, fc.localPosition.z, 1f, fc.localPosition.z);
                OfficeLoop(fc.gameObject, "FloatingCandle" + k, clip);
                animated.Add(fc);
            }

            // ---------------------------------------------------------------- odds and ends on the floor
            Solid(Model(office, "Room/Trunk", new Vector3(-6.2f, 0, -3.7f), east, Vector3.one));
            Model(office, "Room/ScrollBasket", new Vector3(1.98f, 0, -4.55f));
            Model(office, "Room/BookPile1", new Vector3(2.35f, 0, -1.5f), 20f);

            foreach (var t in animated)
                foreach (var tr in t.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
        }

        /// <summary>A chain hanging from 'top', 'length' long (Models/Room/ChainLink, a metre at a time).</summary>
        private static void ChainFrom(Transform parent, Vector3 top, float length)
        {
            int n = Mathf.Max(1, Mathf.RoundToInt(length));
            for (int i = 0; i < n; i++)
                Model(parent, "Room/ChainLink", top - new Vector3(0, length * i / n, 0), Quaternion.identity, new Vector3(1f, length / n, 1f));
        }

        // ================================================================== the office's pieces

        /// <summary>The Headmaster's owl on a T-perch: round body, big amber eyes, ear tufts; it turns its head now and then.</summary>
        private static void Owl(Transform parent, Vector3 at, List<Transform> animated)
        {
            var perch = Child(parent, "OwlPerch", at);
            perch.localRotation = Quaternion.Euler(0, 200f, 0);   // facing out into the room, towards the door
            Model(perch, "Room/OwlPerch", Vector3.zero);
            TrunkCollider(perch, Vector3.zero, 0.25f, 1.7f);
            var owl = Child(perch, "Owl", new Vector3(0, 1.64f, 0));
            Model(owl, "Room/OwlBody", Vector3.zero);
            var head = Child(owl, "Head", new Vector3(0, 0.44f, 0));
            Model(head, "Room/OwlHead", Vector3.zero);
            var clip = NewClip("OwlLook", true);
            Keys(clip, "Owl/Head", "roty", 0, 0, 2.5f, 0, 2.8f, 70f, 5f, 70f, 5.3f, -40f, 7f, -40f, 7.4f, 0, 10f, 0);
            Keys(clip, "Owl/Head", "rotz", 0, 0, 7.4f, 0, 7.8f, 14f, 8.6f, 14f, 9f, 0, 10f, 0);
            Wave(clip, "Owl", "scaley", 10f, 4, 1f, 0.025f);
            OfficeLoop(perch.gameObject, "OwlLook", clip);
            animated.Add(perch);
        }

        /// <summary>The office cat, curled up asleep on the hearth rug, its side rising and falling and its tail tip twitching.</summary>
        private static void Cat(Transform parent, Vector3 at, List<Transform> animated)
        {
            var root = Child(parent, "OfficeCat", at);
            root.localRotation = Quaternion.Euler(0, 30f, 0);
            Model(Child(root, "Body", Vector3.zero), "Room/CatBody", Vector3.zero);
            // Its head on its paws, and the tail curled round the front, the tip on a pivot so it can twitch.
            Model(root, "Room/CatHead", Vector3.zero);
            Model(Child(root, "TailTip", new Vector3(-0.14f, 0.05f, -0.3f)), "Room/CatTail", Vector3.zero);
            var clip = NewClip("CatSleep", true);
            Wave(clip, "Body", "scaley", 4f, 2, 1f, 0.06f);
            Wave(clip, "Body", "scalez", 4f, 2, 1f, 0.03f);
            Keys(clip, "TailTip", "roty", 0, 0, 2.6f, 0, 2.8f, 25f, 3.0f, -10f, 3.2f, 20f, 3.5f, 0, 8f, 0);
            OfficeLoop(root.gameObject, "CatSleep", clip);
            animated.Add(root);
        }

        /// <summary>A brass orrery: a glowing sun on a stand and three worlds on arms turning round it at their own speeds.</summary>
        private static void Orrery(Transform parent, Vector3 at, List<Transform> animated)
        {
            var o = Child(parent, "Orrery", at);
            float[] secs = { 6f, 10f, 15f };
            var clip = NewClip("Orrery", true);
            for (int k = 0; k < 3; k++)
            {
                var arm = Child(o, "Arm" + k, new Vector3(0, 0.5f + k * 0.03f, 0));
                arm.localRotation = Quaternion.Euler(0, k * 110f, 0);
                Model(arm, "Room/OrreryArm" + k, Vector3.zero);
                // Whole turns over the clip (the clip's length is the slowest world's period times the others' ratios kept whole).
                float len = 30f;
                int turns = Mathf.RoundToInt(len / secs[k]);
                Keys(clip, "Arm" + k, "roty", 0, k * 110f, len, k * 110f + 360f * turns);
            }
            // Linear: the worlds keep a steady pace.
            foreach (var b in AnimationUtility.GetCurveBindings(clip))
            {
                var curve = AnimationUtility.GetEditorCurve(clip, b);
                for (int i = 0; i < curve.length; i++)
                {
                    AnimationUtility.SetKeyLeftTangentMode(curve, i, AnimationUtility.TangentMode.Linear);
                    AnimationUtility.SetKeyRightTangentMode(curve, i, AnimationUtility.TangentMode.Linear);
                }
                AnimationUtility.SetEditorCurve(clip, b, curve);
            }
            OfficeLoop(o.gameObject, "Orrery", clip);
            animated.Add(o);
        }

        /// <summary>A grandfather clock in the south-east corner (facing -x, into the room), its pendulum swinging.</summary>
        private static void GrandfatherClock(Transform parent, Vector3 at, List<Transform> animated)
        {
            var c = Child(parent, "GrandfatherClock", at);
            c.localRotation = Quaternion.Euler(0, -90f, 0);   // its +z faces into the room (-x)
            Solid(Model(c, "Room/TallClock", Vector3.zero), 0.92f);
            // The pendulum, in front of the trunk's dark window.
            var pend = Child(c, "Pendulum", new Vector3(0, 1.84f, 0.45f));
            Model(pend, "Room/ClockPendulum", Vector3.zero, 0f, 0.92f);
            var clip = NewClip("ClockPendulum", true);
            Wave(clip, "Pendulum", "rotz", 2f, 1, 0f, 11f);
            OfficeLoop(c.gameObject, "ClockPendulum", clip);
            animated.Add(pend);
        }

        /// <summary>Plays a looping clip on an office piece (a one-state controller, made fresh each rebuild with the NPCs').</summary>
        private static void OfficeLoop(GameObject go, string name, AnimationClip clip)
        {
            Directory.CreateDirectory(NpcDir);
            string path = NpcDir + "/Office_" + name + ".controller";
            if (AssetDatabase.LoadAssetAtPath<Object>(path) != null) AssetDatabase.DeleteAsset(path);
            var ctrl = AnimatorController.CreateAnimatorControllerAtPath(path);
            AssetDatabase.AddObjectToAsset(clip, ctrl);
            ctrl.layers[0].stateMachine.AddState("Play").motion = clip;
            var anim = go.AddComponent<Animator>();
            anim.runtimeAnimatorController = ctrl;
            anim.cullingMode = AnimatorCullingMode.CullCompletely;
        }
    }
}
