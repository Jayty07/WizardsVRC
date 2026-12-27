using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Sidearm Burst: an alley, a raccoon (his eyelids, and his narrow look, were modelled beside him, and go on here), what's in his holsters, what blows past, four bolts, and a dustbin lid.</summary>
        private static UdonSharpBehaviour BuildSidearmBurst(Transform root, SpellFilm s)
        {
            var back = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<SidearmBurst>(root.gameObject);
            b.world = back.gameObject;
            b.alley = Thing(back, s, "Alley", "Alley");
            b.him = Puppet(back, s, "Raccoon"); b.draws = Acts(b.him, s); b.head = Joint(b.him, "Head"); b.hat = Joint(b.him, "Lid"); b.handL = Joint(b.him, "HandL"); b.handR = Joint(b.him, "HandR"); Joint(b.him, "Shut").localPosition = Joint(b.him, "ShutAt").localPosition; Joint(b.him, "Squint").localPosition = Joint(b.him, "SquintAt").localPosition;
            b.banana = Thing(back, s, "Banana", "Banana"); b.duck = Thing(back, s, "Duck", "Duck"); b.tin = Thing(back, s, "Lid", "Lid"); b.tumble = Thing(back, s, "Tumble", "Tumble"); b.bolts = new Transform[SidearmBurst.BOLTS]; for (int i = 0; i < SidearmBurst.BOLTS; i++) b.bolts[i] = Thing(back, s, "Bolt", "Bolt " + i);
            b.night = Night(back, s);
            Color cyan = Hue("#5cf0ff"), white = Color.white, pink = Hue("#ff5aa6"), gold = Hue("#ffe08a"), grey = Hue("#c8c8d8"), dust = Hue("#e0dae6");
            b.puffs = Fx(back, "Puffs", Vector3.zero, "smoke size .2 .42 grow 1.8 life .35 .7 speed .3 1.0 up .2 spin 40 ball .08 solid .9 alpha .7 most 40", dust, grey);
            b.flash = Fx(back, "Flash", Vector3.zero, "halo size .35 .6 grow 1.7 life .10 .18 speed 0 .02 ball .01 solid .3 most 14", white, cyan);
            b.sparks = Fx(back, "Sparks", Vector3.zero, "spark size .10 .26 life .25 .6 speed 1.6 5.0 gravity .5 spin 140 ball .08 solid .6 most 90", cyan, white);
            b.smoke = Fx(back, "Smoke", Vector3.zero, "smoke size .08 .18 grow 2.4 life .5 1.0 speed .05 .3 up .45 spin 40 ball .02 solid .7 alpha .6 most 30", white, grey);
            b.rings = Fx(back, "Rings", Vector3.zero, "ring size .5 .8 grow 2.6 life .22 .4 speed 0 .04 ball .03 solid .4 most 12", cyan, pink);
            b.dots = Fx(back, "Dots", Vector3.zero, "star size .04 .12 life .25 .6 speed .3 1.8 gravity .3 spin 130 ball .04 solid .8 most 110", gold, cyan);
            b.fx = Speaker(back); b.voice = Speaker(back);
            b.neon = Heard(s, "Neon"); b.wind = Heard(s, "Wind"); b.rattle = Heard(s, "Rattle"); b.pop = Heard(s, "Pop"); b.lands = Heard(s, "Land"); b.whistle = Heard(s, "Whistle"); b.tense = Heard(s, "Tense"); b.swish = Heard(s, "Swish"); b.huh = Heard(s, "Huh"); b.quack = Heard(s, "Quack"); b.mm = Heard(s, "Mm"); b.tsk = Heard(s, "Tsk"); b.hit = Heard(s, "Hit"); b.bang = Heard(s, "Bang"); b.phoo = Heard(s, "Phoo"); b.twirl = Heard(s, "Twirl"); b.slip = Heard(s, "Slip"); b.bin = Heard(s, "Bin"); b.spin = Heard(s, "Spin");
            b.pews = new AudioClip[3]; for (int i = 0; i < 3; i++) b.pews[i] = Heard(s, "Pew" + i);
            back.gameObject.SetActive(false);
            s.star = b.him; s.pose = "Cocked"; s.moment = 0.3f; s.turn = 24f;
            return b;
        }
    }
}
