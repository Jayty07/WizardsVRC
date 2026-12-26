using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Thorn Volley: the green and its hedge, the archer, a snail with an apple, twelve quills, and what grows from them.</summary>
        private static UdonSharpBehaviour BuildThornVolley(Transform root, SpellFilm s)
        {
            var common = Child(root, "World", Vector3.zero);
            var v = UdonSharpUndo.AddComponent<ThornVolley>(root.gameObject);
            v.world = common.gameObject;
            var g = Puppet(common, s, "Green", 2994); v.green = g; v.sod = Joint(g, "Sod"); v.stump = Joint(g, "Stump"); v.hedge = Joints(g, "Hedge", 9); v.butts = Joints(g, "Butt", 3);
            var man = Puppet(common, s, "Archer"); v.archer = man; v.he = Acts(man, s); v.nocked = Joint(man, "Nocked");
            var her = Puppet(common, s, "Snail"); v.snail = her; v.front = Joint(her, "Front"); v.shell = Joint(her, "Shell"); v.stalkL = Joint(her, "StalkL"); v.stalkR = Joint(her, "StalkR"); v.apple = Joint(her, "Apple");
            v.quills = new Transform[12];
            for (int i = 0; i < 12; i++) v.quills[i] = Thing(common, s, "Quill", "Quill" + i);
            v.briar = Puppet(common, s, "Briar"); v.stems = Joints(v.briar, "Stem", 8);
            v.eyes = Thing(common, s, "Eyes");
            v.day = Night(common, s);
            Color leaf = Hue("#5f9a3c"), sun = Hue("#ffe9a0"), rose = Hue("#ff8fb0");
            v.leaves = Fx(common, "Leaves", Vector3.zero, "leaf size .07 .15 life .7 1.5 speed .6 2.2 gravity .4 waver .5 spin 320 ball .35 solid .95 most 80", leaf, Hue("#a9cf5a"));
            v.dust = Fx(common, "Dust", Vector3.zero, "smoke size .18 .42 grow 2 life .35 .8 speed .4 1.5 up .2 spin 50 ball .2 solid .85 alpha .6 most 60", Hue("#c9b98a"), Hue("#f3ecd0"));
            v.bits = Fx(common, "Bits", Vector3.zero, "crumb size .04 .10 life .4 .9 speed .8 3 gravity 1.1 spin 300 ball .1 solid 1 most 80", Hue("#e8c76a"), Hue("#fff0b8"));
            v.stars = Fx(common, "Stars", Vector3.zero, "star size .10 .20 life .4 .8 speed .8 2 spin 120 ball .12 solid .9 most 40", sun, Color.white);
            v.sweat = Fx(common, "Sweat", Vector3.zero, "tear size .05 .08 life .4 .6 speed .3 .8 gravity .8 ball .04 solid .95 most 12", Hue("#8fd0ff"), Color.white);
            v.petals = Fx(common, "Petals", Vector3.zero, "petal size .07 .14 life 1.0 2.0 speed .4 1.6 gravity .12 waver .6 spin 240 ball .6 solid .95 most 60", rose, Hue("#ffe0ea"));
            v.fx = Speaker(common); v.air = Speaker(common);
            v.rustle = Heard(s, "Rustle"); v.grow = Heard(s, "Grow"); v.up = Heard(s, "Up"); v.ow = Heard(s, "Ow"); v.draw = Heard(s, "Draw"); v.loose = Heard(s, "Loose"); v.thud = Heard(s, "Thud"); v.strain = Heard(s, "Strain"); v.volley = Heard(s, "Volley"); v.whistle = Heard(s, "Whistle"); v.rain = Heard(s, "Rain"); v.quiet = Heard(s, "Quiet"); v.birds = Heard(s, "Birds"); v.munch = Heard(s, "Munch");
            common.gameObject.SetActive(false);
            s.star = man; s.pose = "Shoot"; s.moment = 0.58f; s.turn = -52f;
            return v;
        }
    }
}
