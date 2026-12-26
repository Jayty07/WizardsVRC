using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Gale Mark: the courtyard in its twelve leaves, the dancer, three winds and the mark.</summary>
        private static UdonSharpBehaviour BuildGaleMark(Transform root, SpellFilm s)
        {
            var court = Child(root, "World", Vector3.zero);
            var g = UdonSharpUndo.AddComponent<GaleMark>(root.gameObject);
            g.world = court.gameObject;
            var floor = Puppet(court, s, "Patio", 2994);
            g.patio = floor; g.slabs = Joints(floor, "Slab", 12); g.lanterns = Joints(floor, "Lantern", 3); g.arch = Joint(floor, "Arch"); g.chair = Joint(floor, "Chair"); g.lemons = Joint(floor, "Lemons");
            var bird = Puppet(court, s, "Dancer"); g.dancer = bird; g.she = Acts(bird, s); g.footR = Joint(bird, "FootR");
            g.winds = new Transform[3];
            for (int i = 0; i < 3; i++) g.winds[i] = Thing(court, s, "Whirl", "Whirl" + i);
            g.mark = Thing(court, s, "Mark");
            g.evening = Night(court, s);
            Color rose = Hue("#e0284e"), violet = Hue("#a77cff"), gold = Hue("#ffd45c");
            g.petals = Fx(court, "Petals", Vector3.zero, "petal size .07 .14 life 1.2 2.4 speed .4 2 gravity .10 waver .8 spin 260 ball .3 solid .95 most 130", rose, Hue("#ff7da0"));
            g.dust = Fx(court, "Dust", Vector3.zero, "smoke size .10 .28 grow 2 life .3 .7 speed .3 1.2 up .15 spin 50 ball .08 solid .8 alpha .5 most 60", Hue("#d9b48c"), Hue("#fff0d6"));
            g.sparks = Fx(court, "Sparks", Vector3.zero, "bolt size .12 .40 grow .5 life .12 .36 speed .8 5 spin 260 ball .3 solid .25 most 110", gold, violet);
            g.motes = Fx(court, "Motes", Vector3.zero, "dot size .02 .05 life 2 3.4 speed 0 .1 up .08 waver .4 rate 14 ball 1.7 solid .3 most 50", gold, Hue("#ffb0c8"));
            g.blow = Fx(court, "Blow", Vector3.zero, "ring size .6 1.4 grow 4 life .3 .7 speed .2 1 up 1.5 ball .3 solid .4 alpha .6 most 30", violet, Color.white);
            g.fx = Speaker(court); g.guitar = Speaker(court);
            g.strum = Heard(s, "Strum"); g.dance = Heard(s, "Dance"); g.heel = Heard(s, "Heel"); g.snap = Heard(s, "Snap"); g.ole = Heard(s, "Ole"); g.gust = Heard(s, "Gust"); g.twister = Heard(s, "Twister"); g.breeze = Heard(s, "Breeze"); g.yawn = Heard(s, "Yawn"); g.click = Heard(s, "Click");
            court.gameObject.SetActive(false);
            s.star = bird; s.pose = "Dance"; s.moment = 0.95f; s.turn = 24f;
            return g;
        }
    }
}
