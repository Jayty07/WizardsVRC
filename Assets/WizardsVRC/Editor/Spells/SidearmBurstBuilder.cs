using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Sidearm Burst: whoever casts it, their pistol and who lives in it, and what it fires.</summary>
        private static UdonSharpBehaviour BuildSidearmBurst(Transform root, SpellFilm s)
        {
            var back = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<SidearmBurst>(root.gameObject);
            b.world = back.gameObject; b.me = Actor(root, back, s, "Draw", "Aim", "Fire");
            b.gun = Puppet(back, s, "Pistol"); b.trigger = Joint(b.gun, "Trigger"); b.hammer = Joint(b.gun, "Hammer"); b.fly = Joint(b.gun, "Fly"); b.wingL = Joint(b.gun, "WingL"); b.wingR = Joint(b.gun, "WingR"); b.dim = Joint(b.gun, "Dim"); b.lamp = Joint(b.gun, "Lamp");
            b.awake = Joint(b.gun, "Awake"); b.asleep = Joint(b.gun, "Asleep"); b.cap = Joint(b.gun, "Cap"); b.hots = Joints(b.gun, "Hot", SidearmBurst.COILS);
            b.bolts = new Transform[SidearmBurst.BOLTS]; for (int i = 0; i < SidearmBurst.BOLTS; i++) b.bolts[i] = Thing(back, s, "Bolt", "Bolt" + i);
            Color white = Color.white, green = Hue("#9cff6a"), lime = Hue("#e6ff8a"), gold = Hue("#ffe08a"), grey = Hue("#c8c8d8"), blue = Hue("#a8c8ff");
            b.zzz = Fx(back, "Zzz", Vector3.zero, "zzz size .05 .09 life 1.0 1.4 speed .02 .05 up .16 waver .10 ball .01 solid 1 most 6", white, blue);
            b.wake = Fx(back, "Wake", Vector3.zero, "ray size .03 .07 life .16 .30 speed .3 .8 stretch .2 ball .02 solid .6 most 14", lime, white);
            b.flash = Fx(back, "Flash", Vector3.zero, "halo size .35 .6 grow 1.7 life .10 .18 speed 0 .02 ball .01 solid .3 most 14", white, lime);
            b.sparks = Fx(back, "Sparks", Vector3.zero, "spark size .10 .26 life .25 .6 speed 1.6 5.0 gravity .5 spin 140 ball .08 solid .6 most 90", lime, white);
            b.smoke = Fx(back, "Smoke", Vector3.zero, "smoke size .06 .16 grow 2.4 life .6 1.1 speed .05 .3 up .40 spin 40 ball .02 solid .7 alpha .6 most 40", white, grey);
            b.rings = Fx(back, "Rings", Vector3.zero, "ring size .3 .6 grow 2.6 life .22 .4 speed 0 .04 ball .02 solid .4 most 12", green, lime);
            b.dots = Fx(back, "Dots", Vector3.zero, "star size .03 .10 life .25 .6 speed .2 1.4 gravity .3 spin 130 ball .04 solid .8 most 120", gold, green);
            b.cough = Fx(back, "Cough", Vector3.zero, "ring size .02 .035 grow 2.6 life .5 .8 speed .02 .05 up .12 ball .008 solid .8 most 8", white, grey);
            b.fx = Speaker(back); b.voice = Speaker(back); b.hum = Speaker(back);
            b.wind = Heard(s, "Wind"); b.swish = Heard(s, "Swish"); b.twirl = Heard(s, "Twirl"); b.click = Heard(s, "Click"); b.snore = Heard(s, "Snore"); b.tink = Heard(s, "Tink"); b.eep = Heard(s, "Eep"); b.grumble = Heard(s, "Grumble"); b.charge = Heard(s, "Charge"); b.drone = Heard(s, "Drone");
            b.hit = Heard(s, "Hit"); b.bang = Heard(s, "Bang"); b.phoo = Heard(s, "Phoo"); b.ahem = Heard(s, "Ahem"); b.miss = Heard(s, "Miss"); b.tuck = Heard(s, "Tuck"); b.pews = new AudioClip[3]; for (int i = 0; i < 3; i++) b.pews[i] = Heard(s, "Pew" + i);
            back.gameObject.SetActive(false);
            foreach (var off in new[] { b.asleep, b.dim, b.cap }) off.localScale = Vector3.one * 0.001f;          // (on its card he's awake)
            s.star = b.gun; s.turn = 62f;
            return b;
        }
    }
}
