using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Wildwood Stampede: the field, its gate and its sign; an oak, three pines and two birches, all of whom can run; a seedling; and what they leave.</summary>
        private static UdonSharpBehaviour BuildWildwoodStampede(Transform root, SpellFilm s)
        {
            var wild = Child(root, "World", Vector3.zero);
            var w = UdonSharpUndo.AddComponent<WildwoodStampede>(root.gameObject);
            w.world = wild.gameObject;
            w.field = Puppet(wild, s, "Field", 2994); w.gateL = Joint(w.field, "GateL"); w.gateR = Joint(w.field, "GateR"); w.latch = Joint(w.field, "Latch"); w.sign = Joint(w.field, "Sign");
            string[] kinds = { "Oak", "Pine", "Pine", "Birch", "Birch", "Pine" };
            w.trees = new Transform[6]; w.eyes = new Transform[6]; w.acts = new Animator[6];
            for (int i = 0; i < 6; i++) { w.trees[i] = Puppet(wild, s, kinds[i]); w.acts[i] = Acts(w.trees[i], s); w.eyes[i] = Joint(w.trees[i], "Eyes"); }
            w.sprout = Puppet(wild, s, "Seedling"); w.pot = Acts(w.sprout, s); w.heap = Thing(wild, s, "Heap", "Heap");
            w.prints = new Transform[4]; for (int i = 0; i < 4; i++) w.prints[i] = Thing(wild, s, "Prints", "Prints" + i, 2994);
            Color green = Hue("#6fae3c"), gold = Hue("#d8c044"), earth = Hue("#6b4a30"), pale = Hue("#d8c8a0");
            w.leaves = Fx(wild, "Leaves", Vector3.zero, "leaf size .09 .19 life 1 2.2 speed .6 3.4 gravity .18 waver .8 spin 260 ball .7 solid .95 most 170", green, gold);
            w.soil = Fx(wild, "Soil", Vector3.zero, "crumb size .05 .13 life .4 .9 speed 1 2.8 gravity 1.2 spin 300 ball .2 solid 1 most 120", earth, Hue("#94704c"));
            w.dust = Fx(wild, "Dust", Vector3.zero, "smoke size .3 .7 grow 2.2 life .6 1.2 speed .3 1.4 up .3 spin 40 ball .3 solid .85 alpha .5 most 90", Hue("#a89068"), pale);
            w.snorts = Fx(wild, "Snorts", Vector3.zero, "leaf size .06 .11 life .5 .9 speed 1.6 3 gravity .4 spin 300 cone .08 16 solid .95 most 40", green, Hue("#a8cc50"));
            w.bits = Fx(wild, "Bits", Vector3.zero, "crumb size .06 .16 life .5 1 speed 2 5 gravity 1.1 spin 400 ball .4 solid 1 most 60", Hue("#a07c54"), Hue("#6e5236"));
            w.stars = Fx(wild, "Stars", Vector3.zero, "star size .12 .32 life .35 .75 speed 1.4 4 spin 160 ball .15 solid .9 most 40", Hue("#ffe58a"), Color.white);
            w.puffs = Fx(wild, "Puffs", Vector3.zero, "smoke size .10 .22 grow 2 life .3 .6 speed .2 .6 up .2 spin 40 ball .08 solid .85 alpha .5 most 24", Hue("#c8b088"), pale);
            w.fx = Speaker(wild); w.air = Speaker(wild);
            w.wind = Heard(s, "Wind"); w.wakes = Heard(s, "Eyes"); w.leans = Heard(s, "Lean"); w.roots = Heard(s, "Roots"); w.paws = Heard(s, "Paw"); w.snort = Heard(s, "Snort"); w.rattle = Heard(s, "Rattle"); w.burst = Heard(s, "Burst"); w.run = Heard(s, "Run"); w.over = Heard(s, "Over"); w.crash = Heard(s, "Crash"); w.pots = Heard(s, "Pot"); w.tok = Heard(s, "Tok"); w.bonk = Heard(s, "Bonk"); w.shut = Heard(s, "Shut"); w.whistle = Heard(s, "Whistle");
            wild.gameObject.SetActive(false);
            s.star = w.trees[0]; s.pose = "Paw"; s.moment = 0.45f; s.turn = 26f;
            return w;
        }
    }
}
