using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Verdant Titan: the hill (which is somebody), the surveyor and her things, a banana and its skin, the stone, and the ground on end.</summary>
        private static UdonSharpBehaviour BuildVerdantTitan(Transform root, SpellFilm s)
        {
            var green = Child(root, "World", Vector3.zero);
            var v = UdonSharpUndo.AddComponent<VerdantTitan>(root.gameObject);
            v.world = green.gameObject;
            v.meadow = Puppet(green, s, "Meadow", 2994); v.rod = Joint(v.meadow, "Rod");
            v.titan = Puppet(green, s, "Titan"); v.wakes = Acts(v.titan, s); v.head = Joint(v.titan, "Head"); v.jaw = Joint(v.titan, "Jaw"); v.handL = Joint(v.titan, "HandL"); v.handR = Joint(v.titan, "HandR"); v.knoll = Joint(v.titan, "Knoll");
            v.mole = Puppet(green, s, "Mole"); v.surveys = Acts(v.mole, s); v.helmet = Joint(v.mole, "Helmet"); v.tripod = Thing(green, s, "Tripod", "Tripod"); v.banana = Thing(green, s, "Banana", "Banana"); v.peel = Thing(green, s, "Peel", "Peel");
            v.boulder = Thing(green, s, "Boulder", "Boulder"); v.shade = Thing(green, s, "Shade", "Shade", 2994); v.quake = Puppet(green, s, "Quake"); v.clods = Joints(v.quake, "Clod", 12);
            v.grasps = new Transform[4]; v.roots = new Transform[24];
            for (int i = 0; i < 4; i++) { v.grasps[i] = Puppet(green, s, "Grasp"); var r = Joints(v.grasps[i], "Root", 6); for (int k = 0; k < 6; k++) v.roots[i * 6 + k] = r[k]; }
            Color earth = Hue("#6b4a30"), clay = Hue("#9a7650"), pale = Hue("#d8ccb0"), leaf = Hue("#7fb83e");
            v.soil = Fx(green, "Soil", Vector3.zero, "crumb size .06 .17 life .5 1.1 speed .8 3 gravity 1.2 spin 300 ball .3 solid 1 most 190", earth, clay);
            v.dust = Fx(green, "Dust", Vector3.zero, "smoke size .35 .8 grow 2.2 life .7 1.4 speed .3 1.4 up .3 spin 40 ball .3 solid .85 alpha .5 most 90", Hue("#a89068"), pale);
            v.leaves = Fx(green, "Leaves", Vector3.zero, "leaf size .08 .16 life 1 2 speed 1 3.4 gravity .22 waver .7 spin 240 ball .6 solid .95 most 60", leaf, Hue("#c8d060"));
            v.flash = Fx(green, "Flash", Vector3.zero, "ray size .5 1.1 life .10 .20 speed 0 .1 spin 0 ball .03 solid .4 most 12", Color.white, Hue("#fff2c0"));
            v.crumbs = Fx(green, "Crumbs", Vector3.zero, "crumb size .10 .26 life .6 1.2 speed 2 5.5 gravity 1.3 spin 400 ball .4 solid 1 most 60", Hue("#8a8c84"), Hue("#c8c0a8"));
            v.petals = Fx(green, "Petals", Vector3.zero, "petal size .06 .12 life 1 1.8 speed .4 1.4 gravity .1 waver .7 spin 200 ball .5 solid .95 most 50", Color.white, Hue("#f0503c"));
            v.zeds = Fx(green, "Zeds", Vector3.zero, "zzz size .20 .34 life 1.2 1.8 speed .1 .3 up .35 waver .4 ball .1 solid .95 most 8", Color.white, Hue("#c8e8a0"));
            v.fx = Speaker(green); v.air = Speaker(green);
            v.birds = Heard(s, "Meadow"); v.snap = Heard(s, "Snap"); v.peek = Heard(s, "Peek"); v.rise = Heard(s, "Rise"); v.yawn = Heard(s, "Yawn"); v.hm = Heard(s, "Hm"); v.mmm = Heard(s, "Mmm"); v.munch = Heard(s, "Munch"); v.squeak = Heard(s, "Squeak"); v.flop = Heard(s, "Flop"); v.grab = Heard(s, "Grab"); v.heave = Heard(s, "Heave"); v.fly = Heard(s, "Fly"); v.crash = Heard(s, "Crash"); v.rooted = Heard(s, "Roots"); v.settle = Heard(s, "Settle"); v.snore = Heard(s, "Snore");
            green.gameObject.SetActive(false);
            s.star = v.titan; s.pose = "Snack"; s.moment = 0.47f; s.turn = 24f;
            return v;
        }
    }
}
