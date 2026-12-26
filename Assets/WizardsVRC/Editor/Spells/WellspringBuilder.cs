using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Wellspring: the bath, the bather, all that ends up on his head, and a wave and a ring of it for each of up to four friends.</summary>
        private static UdonSharpBehaviour BuildWellspring(Transform root, SpellFilm s)
        {
            var bath = Child(root, "World", Vector3.zero);
            var w = UdonSharpUndo.AddComponent<Wellspring>(root.gameObject);
            w.world = bath.gameObject;
            w.spring = Puppet(bath, s, "Spring", 2994); w.water = Joint(w.spring, "Water"); w.tip = Joint(w.spring, "Tip"); w.rocks = Joints(w.spring, "Rock", 15);
            w.he = Puppet(bath, s, "Capybara"); w.head = Joint(w.he, "Head"); w.snout = Joint(w.he, "Snout"); w.lidL = Joint(w.he, "LidL"); w.lidR = Joint(w.he, "LidR"); w.earL = Joint(w.he, "EarL"); w.earR = Joint(w.he, "EarR"); w.pawL = Joint(w.he, "PawL"); w.pawR = Joint(w.he, "PawR");
            w.fruit = new Transform[6]; for (int i = 0; i < 6; i++) w.fruit[i] = Thing(bath, s, "Mandarin", "Mandarin" + i);
            w.ducks = new Transform[2]; w.nobs = new Transform[2];
            for (int i = 0; i < 2; i++) { w.ducks[i] = Puppet(bath, s, "Duck"); w.nobs[i] = Joint(w.ducks[i], "Nob"); }
            w.waves = new Transform[4]; w.lifts = new Transform[4];
            for (int i = 0; i < 4; i++) { w.waves[i] = Thing(bath, s, "Wave", "Wave" + i); w.lifts[i] = Thing(bath, s, "Lift", "Lift" + i); }
            Color hot = Hue("#eafcff"), teal = Hue("#7fdcd6"), gold = Hue("#ffe08a");
            w.steam = Fx(bath, "Steam", Vector3.zero, "steam size .25 .60 grow 2.2 life 1.1 2.0 speed .1 .4 up .5 waver .3 spin 20 ball .15 solid .6 alpha .55 most 90", Color.white, hot);
            w.drops = Fx(bath, "Drops", Vector3.zero, "drop size .05 .12 life .4 .8 speed 1.2 3.2 gravity 1.3 ball .2 solid .95 most 130", teal, Color.white);
            w.sparkle = Fx(bath, "Sparkle", Vector3.zero, "spark size .08 .20 life .5 1.1 speed .3 1.3 up .5 spin 90 ball .7 solid .5 most 80", gold, Color.white);
            w.hearts = Fx(bath, "Hearts", Vector3.zero, "heart size .16 .28 life .9 1.4 speed .2 .6 up .7 waver .5 ball .4 solid .95 most 24", Hue("#ff8fa8"), Hue("#ffd0c0"));
            w.leaves = Fx(bath, "Leaves", Vector3.zero, "leaf size .08 .14 life 1 1.8 speed .2 .8 gravity .14 waver .6 spin 200 ball .3 solid .95 most 20", Hue("#4f9a3c"), Hue("#9ccc58"));
            w.bubbles = Fx(bath, "Bubbles", Vector3.zero, "bubble size .06 .16 life .3 .8 speed .05 .3 up .15 ball .15 solid .9 most 40", Color.white, teal);
            w.pour = Fx(bath, "Pour", Vector3.zero, "drop size .05 .09 life .4 .5 speed .1 .4 gravity 1.4 ball .02 solid .95 most 40", teal, Color.white);
            w.fx = Speaker(bath); w.brook = Speaker(bath);
            w.trickle = Heard(s, "Trickle"); w.tok = Heard(s, "Tok"); w.fill = Heard(s, "Fill"); w.plip = Heard(s, "Plip"); w.hop = Heard(s, "Hop"); w.quack = Heard(s, "Quack"); w.mmm = Heard(s, "Mmm"); w.blub = Heard(s, "Blub"); w.rises = Heard(s, "Rises"); w.soothe = Heard(s, "Soothe");
            bath.gameObject.SetActive(false);
            s.star = w.he; s.turn = 28f;
            return w;
        }
    }
}
