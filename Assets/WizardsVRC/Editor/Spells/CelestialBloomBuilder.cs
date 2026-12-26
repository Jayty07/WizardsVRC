using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Celestial Bloom: the wall and its door, the moon that goes round behind it, everybody on the branch, and a star and a ring of lamps a friend.</summary>
        private static UdonSharpBehaviour BuildCelestialBloom(Transform root, SpellFilm s)
        {
            var dusk = Child(root, "World", Vector3.zero);
            var c = UdonSharpUndo.AddComponent<CelestialBloom>(root.gameObject);
            c.world = dusk.gameObject;
            c.moon = Thing(dusk, s, "Moon", "Moon", 2993);
            c.garden = Puppet(dusk, s, "Garden", 2994); c.wall = Joint(c.garden, "Wall"); c.tree = Joint(c.garden, "Tree");
            c.grub = Puppet(dusk, s, "Caterpillar"); c.eats = Acts(c.grub, s);
            c.bag = Puppet(dusk, s, "Cocoon"); c.flapL = Joint(c.bag, "FlapL"); c.flapR = Joint(c.bag, "FlapR"); c.zip = Joint(c.bag, "Zip");
            c.clock = Puppet(dusk, s, "Clock"); c.hand = Joint(c.clock, "Hand"); c.hammer = Joint(c.clock, "Hammer"); c.key = Joint(c.clock, "Key");
            c.moth = Puppet(dusk, s, "Moth"); c.flies = Acts(c.moth, s);
            c.stars = new Transform[4]; c.cups = new Transform[4]; c.stalks = new Transform[28]; c.glows = new Transform[28];
            for (int i = 0; i < 4; i++)
            {
                c.stars[i] = Thing(dusk, s, "Star", "Star" + i); c.cups[i] = Puppet(dusk, s, "Cups"); var st = Joints(c.cups[i], "Stalk", 7); var gl = Joints(c.cups[i], "Glow", 7);
                for (int k = 0; k < 7; k++) { c.stalks[i * 7 + k] = st[k]; c.glows[i * 7 + k] = gl[k]; }
            }
            c.night = Night(dusk, s);
            Color gold = Hue("#ffe59a"), sky = Hue("#a8c8ff"), pink = Hue("#ffc0d4");
            c.petals = Fx(dusk, "Petals", Vector3.zero, "petal size .07 .14 life .9 1.5 speed .3 1 gravity .30 waver .8 spin 240 ball .3 solid .95 most 50", pink, Color.white);
            c.leaves = Fx(dusk, "Leaves", Vector3.zero, "leaf size .10 .18 life .9 1.5 speed .3 1 gravity .34 waver .8 spin 260 ball .3 solid .95 most 50", Hue("#e08a3a"), Hue("#d8b83c"));
            c.snow = Fx(dusk, "Snow", Vector3.zero, "snow size .06 .13 life .9 1.6 speed .2 .7 gravity .28 waver .5 spin 60 ball .3 solid .9 most 60", Color.white, sky);
            c.sparkle = Fx(dusk, "Sparkle", Vector3.zero, "star size .07 .20 life .4 .9 speed .4 1.8 spin 120 ball .2 solid .5 most 130", gold, Color.white);
            c.dust = Fx(dusk, "Dust", Vector3.zero, "dot size .03 .07 life 1 2 speed .1 .4 gravity .06 waver .4 ball .2 solid .4 most 120", gold, sky);
            c.hearts = Fx(dusk, "Hearts", Vector3.zero, "heart size .16 .28 life .9 1.4 speed .2 .6 up .7 waver .5 ball .4 solid .95 most 24", Hue("#ff9ab8"), gold);
            c.fireflies = Fx(dusk, "Fireflies", Vector3.zero, "dot size .04 .07 life 1.6 2.8 speed .1 .4 waver .9 ball .3 solid .3 most 24", Hue("#e8ff9a"), gold);
            c.rings = Fx(dusk, "Rings", Vector3.zero, "bang size .14 .24 life .16 .3 speed .8 1.6 spin 40 ball .12 solid .95 most 16", gold, Color.white);
            c.zeds = Fx(dusk, "Zeds", Vector3.zero, "zzz size .14 .24 life 1.2 1.8 speed .1 .3 up .35 waver .4 ball .08 solid .95 most 8", Color.white, sky);
            c.halos = Fx(dusk, "Halos", Vector3.zero, "halo size .5 .7 life .5 .7 speed 0 0 ball .01 solid .3 alpha .55 most 50", gold, Hue("#fff6d8"));
            c.fx = Speaker(dusk); c.air = Speaker(dusk);
            c.crickets = Heard(s, "Night"); c.munch = Heard(s, "Munch"); c.yawn = Heard(s, "Yawn"); c.wrap = Heard(s, "Wrap"); c.years = Heard(s, "Years"); c.alarm = Heard(s, "Alarm"); c.tap = Heard(s, "Tap"); c.unzip = Heard(s, "Zip"); c.unfold = Heard(s, "Unfold"); c.flap = Heard(s, "Flap"); c.shed = Heard(s, "Shed"); c.lamps = Heard(s, "Cups"); c.winds = Heard(s, "Wind");
            dusk.gameObject.SetActive(false);
            s.star = c.moth; s.pose = "Hover"; s.moment = 0.35f; s.turn = 12f;
            return c;
        }
    }
}
