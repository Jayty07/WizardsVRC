using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Skybreaker Roc: the mountain top, mother and child, her shadow, and a sky with a crack in it, then a hole, then a plaster.</summary>
        private static UdonSharpBehaviour BuildSkybreakerRoc(Transform root, SpellFilm s)
        {
            var peak = Child(root, "World", Vector3.zero);
            var r = UdonSharpUndo.AddComponent<SkybreakerRoc>(root.gameObject);
            r.world = peak.gameObject;
            var rock = Puppet(peak, s, "Crag", 2994); r.crag = rock; r.nest = Joint(rock, "Nest"); r.egg = Joint(rock, "Egg"); r.rag = Joint(rock, "Rag");
            var she = Puppet(peak, s, "Roc"); r.roc = she; r.she = Acts(she, s);
            var he = Puppet(peak, s, "Chick"); r.chick = he; r.he = Acts(he, s);
            r.shade = Thing(peak, s, "Shade", null, 2994);
            r.cracks = new Transform[] { Thing(peak, s, "Crack0"), Thing(peak, s, "Crack1"), Thing(peak, s, "Crack2") };
            r.hole = Thing(peak, s, "Hole");
            var beak = Puppet(peak, s, "Peck"); r.peck = beak; r.beakUp = Joint(beak, "Up"); r.beakDown = Joint(beak, "Down");
            r.strike = Thing(peak, s, "Strike");
            r.shards = new Transform[8];
            for (int i = 0; i < 8; i++) r.shards[i] = Thing(peak, s, "Shard", "Shard" + i);
            r.plasters = new Transform[] { Thing(peak, s, "Plaster", "Plaster0"), Thing(peak, s, "Plaster", "Plaster1") };
            r.sky = Night(peak, s);
            Color volt = Hue("#ffe88a"), violet = Hue("#b39dff"), slate = Hue("#8f93c4");
            r.snow = Fx(peak, "Snow", Vector3.zero, "dot size .03 .07 life 1.6 2.6 speed .1 .5 gravity .06 waver .9 rate 26 ball 2.8 solid .9 most 70", Color.white, Hue("#dfe6ff"));
            r.feathers = Fx(peak, "Feathers", Vector3.zero, "feather size .16 .34 life 1.8 3.2 speed .5 1.8 gravity .08 waver .7 spin 120 ball .8 solid .95 most 50", slate, Hue("#d8dcf8"));
            r.sparks = Fx(peak, "Sparks", Vector3.zero, "bolt size .14 .46 grow .5 life .10 .32 speed .8 5 spin 260 ball .3 solid .2 most 150", volt, violet);
            r.blast = Fx(peak, "Blast", Vector3.zero, "ray size .6 1.7 grow .3 life .16 .46 speed 4 13 ball .25 stretch 2 solid .25 most 100", volt, Color.white);
            r.grit = Fx(peak, "Grit", Vector3.zero, "crumb size .05 .14 life .6 1.3 speed .8 3.6 gravity 1.1 spin 300 ball .3 solid 1 most 110", Hue("#e9e6ff"), violet);
            r.dust = Fx(peak, "Dust", Vector3.zero, "smoke size .35 .8 grow 2 life .5 1.1 speed .6 2 up .2 spin 40 ball .5 solid .85 alpha .6 most 60", Hue("#b9b7cf"), Color.white);
            r.fx = Speaker(peak); r.air = Speaker(peak);
            r.wind = Heard(s, "Wind"); r.flap = Heard(s, "Flap"); r.landed = Heard(s, "Down"); r.tap = Heard(s, "Tap"); r.knock = Heard(s, "Knock"); r.hatch = Heard(s, "Hatch"); r.crackle = Heard(s, "Crackle"); r.cheep = Heard(s, "Cheep"); r.yawn = Heard(s, "Yawn"); r.cry = Heard(s, "Cry"); r.smash = Heard(s, "Smash"); r.tinkle = Heard(s, "Tinkle"); r.slap = Heard(s, "Slap");
            peak.gameObject.SetActive(false);
            s.star = she; s.pose = "Show"; s.moment = 0.66f; s.turn = 26f;
            return r;
        }
    }
}
