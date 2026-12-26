using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Aurora Glacier: the whale, the sea it's in, its shadow, the three judges and their cards, and a frozen wave for each.</summary>
        private static UdonSharpBehaviour BuildAuroraGlacier(Transform root, SpellFilm s)
        {
            var out_ = Child(root, "World", Vector3.zero);
            var g = UdonSharpUndo.AddComponent<AuroraGlacier>(root.gameObject);
            g.world = out_.gameObject;
            var sea = Puppet(out_, s, "Sea", 2994);
            g.sea = sea; g.swells = Joints(sea, "Swell", 21); g.floes = Joints(sea, "Floe", 5); g.pennant = Joint(sea, "Pennant");
            var whale = Puppet(out_, s, "Whale");
            g.whale = whale; g.swims = Acts(whale, s); g.chest = Joint(whale, "Chest"); g.blowhole = Joint(whale, "Blow"); g.mouth = Joint(whale, "Mouth"); g.fluke = Joint(whale, "Fluke");
            g.shade = Thing(out_, s, "Shade");
            g.judges = new Transform[3]; g.judging = new Animator[3]; g.tens = new Transform[3]; g.nines = new Transform[3];
            for (int i = 0; i < 3; i++)
            {
                var p = Puppet(out_, s, "Penguin");
                g.judges[i] = p; g.judging[i] = Acts(p, s); g.tens[i] = Joint(p, "Num0"); g.nines[i] = Joint(p, "Num2"); g.nines[i].localPosition = g.tens[i].localPosition;
                p.name = "Judge" + i;
            }
            g.crests = new Transform[4];
            for (int i = 0; i < 4; i++) g.crests[i] = Thing(out_, s, "Crest", "Crest" + i);
            g.dusk = Night(out_, s);
            Color white = Color.white, foam = Hue("#d6f3ff"), green = Hue("#5dffc0"), blue = Hue("#4a9cf2"), violet = Hue("#b98cff");
            g.spout = Fx(out_, "Spout", Vector3.zero, "drop size .14 .4 grow .6 life .6 1.1 speed 3.5 6.5 gravity .8 cone .06 11 stretch 1.8 solid .6 most 80", foam, white);
            g.splash = Fx(out_, "Splash", Vector3.zero, "drop size .12 .34 grow .5 life .6 1.3 speed 2.5 7 gravity 1.5 cone .7 36 stretch 1.8 solid .8 most 260", blue, white);
            g.fountain = Fx(out_, "Fountain", Vector3.zero, "smoke size .35 1 grow 1.6 life .5 1.1 speed 2 7.5 gravity 1.3 spin 50 cone 1.1 26 solid .9 alpha .85 most 260", foam, white);
            g.foam = Fx(out_, "Foam", Vector3.zero, "smoke size .3 .8 grow 2 life .5 1.2 speed .6 2.4 up .2 spin 30 cone .9 78 solid .8 alpha .6 most 200", foam, white);
            g.song = Fx(out_, "Song", Vector3.zero, "ring size .5 .6 grow 6 life .9 1.1 speed 1.2 1.6 ball .01 solid .3 alpha .7 most 12", green, violet);
            g.glow = Fx(out_, "Glow", Vector3.zero, "spark size .14 .36 grow .4 life .7 1.5 speed .4 2.2 up .3 waver .7 ball .5 solid .3 most 200", green, violet);
            g.drip = Fx(out_, "Drip", Vector3.zero, "drop size .07 .18 life .5 1 speed .2 1.2 gravity 1.3 ball .9 stretch 1.6 solid .8 most 180", blue, white);
            g.sparkle = Fx(out_, "Sparkle", Vector3.zero, "spark size .2 .5 grow .3 life .4 1 speed .1 .7 ball 1.2 solid .3 most 110", green, white);
            g.mist = Fx(out_, "Mist", new Vector3(0f, 0.35f, 0f), "smoke size .9 1.7 grow 1.5 life 1.4 2.4 speed .1 .4 spin 14 waver .3 rate 9 ball 2.6 solid .6 alpha .22 most 24", Hue("#8fb4e8"), Hue("#a7f0dc"));
            g.nearby = Speaker(out_); g.deep = Speaker(out_);
            g.waves = Heard(s, "Sea"); g.plip = Heard(s, "Plip"); g.honk = Heard(s, "Honk"); g.blow = Heard(s, "Spout"); g.rumble = Heard(s, "Deep"); g.breach = Heard(s, "Breach"); g.crash = Heard(s, "Splash"); g.sings = Heard(s, "Song"); g.rush = Heard(s, "Rush"); g.wall = Heard(s, "Wall"); g.points = Heard(s, "Marks");
            out_.gameObject.SetActive(false);
            s.star = whale; s.pose = "Breach"; s.moment = 0.42f; s.turn = 30f;
            return g;
        }
    }
}
