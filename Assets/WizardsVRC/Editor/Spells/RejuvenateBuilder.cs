using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Rejuvenate: the grove and its fall, her at three ages, and four wreaths.</summary>
        private static UdonSharpBehaviour BuildRejuvenate(Transform root, SpellFilm s)
        {
            var spring = Child(root, "World", Vector3.zero);
            var r = UdonSharpUndo.AddComponent<Rejuvenate>(root.gameObject);
            r.world = spring.gameObject;
            var g = Puppet(spring, s, "Grove", 2994);
            r.grove = g; r.glade = Joint(g, "Glade"); r.rocks = Joint(g, "Rocks"); r.fall = Joint(g, "Fall"); r.pool = Joint(g, "Pool"); r.birches = Joints(g, "Birch", 3);
            r.granny = Puppet(spring, s, "Granny"); r.old = Acts(r.granny, s);
            r.doe = Puppet(spring, s, "Doe"); r.young = Acts(r.doe, s); r.handL = Joint(r.doe, "HandL"); r.handR = Joint(r.doe, "HandR");
            r.fawn = Puppet(spring, s, "Fawn"); r.oops = Acts(r.fawn, s);
            r.wreaths = new Transform[4];
            for (int i = 0; i < 4; i++) r.wreaths[i] = Thing(spring, s, "Wreath", "Wreath" + i);
            r.light_ = Night(spring, s);
            Color blue = Hue("#9fe4f0"), white = Color.white, pink = Hue("#ff9fbe"), gold = Hue("#ffe58a"), green = Hue("#a8e87c");
            r.water = Fx(spring, "Water", Vector3.zero, "drop size .06 .12 life .55 .70 speed 0 .3 gravity .95 ball .05 stretch 2.4 solid .85 alpha .9 most 110", blue, white);
            r.spray = Fx(spring, "Spray", Vector3.zero, "drop size .06 .16 life .4 .9 speed 1.4 4.4 gravity 1.2 ball .3 stretch 1.3 solid .85 most 120", blue, white);
            r.foam = Fx(spring, "Foam", Vector3.zero, "splash size .14 .30 life .25 .42 speed 0 .2 ball .08 solid .85 alpha .85 most 24", white, blue);
            r.petals = Fx(spring, "Petals", Vector3.zero, "petal size .06 .13 life .9 1.9 speed .4 1.6 gravity .12 waver .6 spin 240 ball .3 solid .95 most 110", pink, white);
            r.years = Fx(spring, "Years", Vector3.zero, "wisp size .10 .26 grow .4 life .5 1.1 speed .2 .8 up 1.4 waver .3 ball .25 solid .3 most 110", gold, green);
            r.motes = Fx(spring, "Motes", Vector3.zero, "dot size .02 .05 life 2 3.6 speed 0 .1 up .08 waver .4 rate 14 ball 1.9 solid .3 most 50", gold, white);
            r.hearts = Fx(spring, "Hearts", Vector3.zero, "heart size .15 .28 life .9 1.5 speed .2 .7 up .7 waver .3 ball .35 solid .95 most 24", pink, Hue("#ffd0dc"));
            r.bits = Fx(spring, "Bits", Vector3.zero, "leaf size .05 .12 life .5 1 speed .8 2.2 gravity .8 spin 320 ball .2 solid .95 most 60", green, Hue("#5f9a3c"));
            r.fx = Speaker(spring); r.brook = Speaker(spring);
            r.runs = Heard(s, "Water"); r.stick = Heard(s, "Stick"); r.creak = Heard(s, "Creak"); r.dip = Heard(s, "Dip"); r.magic = Heard(s, "Years"); r.splash = Heard(s, "Splash"); r.dance = Heard(s, "Dance"); r.whirr = Heard(s, "Whirr"); r.rolls = Heard(s, "Rolls"); r.crown = Heard(s, "Crown"); r.bleat = Heard(s, "Bleat"); r.bump = Heard(s, "Bump");
            spring.gameObject.SetActive(false);
            s.star = r.doe; s.pose = "Twirl"; s.moment = 0.5f; s.turn = 24f;
            return r;
        }
    }
}
