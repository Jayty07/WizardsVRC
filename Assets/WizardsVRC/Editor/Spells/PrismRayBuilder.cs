using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Prism Ray: a room with one window, a chemist, seven bottles, a flask, and light: as it comes in, in strips, and all wound up together.</summary>
        private static UdonSharpBehaviour BuildPrismRay(Transform root, SpellFilm s)
        {
            var room = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<PrismRay>(root.gameObject);
            b.world = room.gameObject;
            b.lab = Puppet(room, s, "Lab", 2994); b.sun = Joint(b.lab, "Sun"); b.shutL = Joint(b.lab, "ShutL"); b.shutR = Joint(b.lab, "ShutR"); b.cord = Joint(b.lab, "Cord"); b.crystal = Joint(b.lab, "Crystal"); b.lit = Joint(b.lab, "Lit");
            b.chemist = Puppet(room, s, "Zebra"); b.mixes = Acts(b.chemist, s); b.skin = b.chemist.GetComponentInChildren<SkinnedMeshRenderer>(true); b.head = Joint(b.chemist, "Head"); b.holds = Joint(b.chemist, "Flask");
            b.bottles = Puppet(room, s, "Bottles"); b.fills = Joints(b.bottles, "Fill", PrismRay.SEVEN); b.corks = Joints(b.bottles, "Cork", PrismRay.SEVEN);
            b.flask = Puppet(room, s, "Flask"); b.mix = Joint(b.flask, "Mix"); b.glass = b.flask.GetComponentInChildren<SkinnedMeshRenderer>(true);
            b.beams = Puppet(room, s, "Rays"); b.rays = Joints(b.beams, "Ray", PrismRay.SEVEN); b.shaft = Thing(room, s, "Shaft", "Shaft"); b.twist = Thing(room, s, "Twist", "Twist");
            b.night = Night(room, s);
            Color warm = Hue("#fff4d0"), white = Color.white, pink = Hue("#ff7ab8"), blue = Hue("#6ec8ff"), lime = Hue("#a8f06a");
            b.motes = Fx(room, "Motes", Vector3.zero, "dot size .02 .05 life .9 1.6 speed .05 .2 waver .3 ball .10 solid .6 alpha .8 most 50", warm, white);
            b.glints = Fx(room, "Glints", Vector3.zero, "star size .05 .14 life .25 .5 speed .3 1.0 spin 110 ball .05 solid .7 most 60", white, warm);
            b.fizz = Fx(room, "Fizz", Vector3.zero, "bubble size .03 .08 life .3 .6 speed .6 1.6 up .5 waver .3 cone .02 26 solid .8 most 50", pink, blue);
            b.fizz.transform.rotation = Quaternion.LookRotation(Vector3.up);
            b.splash = Fx(room, "Splash", Vector3.zero, "star size .10 .26 life .4 .9 speed 1.6 4.6 gravity .35 spin 160 ball .15 solid .9 most 60", Hue("#ff5a6e"), Hue("#ffc23c"));
            b.greens = Fx(room, "Greens", Vector3.zero, "star size .10 .26 life .4 .9 speed 1.6 4.6 gravity .35 spin 160 ball .15 solid .9 most 40", lime, Hue("#3ce0d8"));
            b.blues = Fx(room, "Blues", Vector3.zero, "star size .10 .26 life .4 .9 speed 1.6 4.6 gravity .35 spin 160 ball .15 solid .9 most 40", Hue("#5a7cff"), Hue("#c86aff"));
            b.rings = Fx(room, "Rings", Vector3.zero, "halo size .7 1.3 grow 2.4 life .3 .5 speed 0 .05 ball .04 solid .5 alpha .8 most 14", blue, pink);
            b.bubbles = Fx(room, "Bubbles", Vector3.zero, "bubble size .09 .16 life 1.0 1.6 speed .2 .5 up .5 waver .3 ball .02 solid .7 most 8", lime, blue);
            b.fx = Speaker(room); b.air = Speaker(room);
            b.hum = Heard(s, "Hum"); b.shutter = Heard(s, "Shutter"); b.sunny = Heard(s, "Sun"); b.corkage = Heard(s, "Corks"); b.shake = Heard(s, "Shake"); b.strain = Heard(s, "Strain"); b.pop = Heard(s, "Pop"); b.ray = Heard(s, "Ray"); b.burst = Heard(s, "Burst"); b.bloop = Heard(s, "Bloop"); b.huh = Heard(s, "Huh"); b.blink = Heard(s, "Blink");
            b.notes = new AudioClip[PrismRay.SEVEN]; for (int i = 0; i < PrismRay.SEVEN; i++) b.notes[i] = Heard(s, "Note" + i);
            room.gameObject.SetActive(false);
            s.star = b.chemist; s.pose = "Shake"; s.moment = 0.1f; s.turn = 24f;
            return b;
        }
    }
}
