using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Orbital Strike: whoever casts it, a box with an aerial, a pair of dark glasses; who's at the other end of the aerial, where that is, and its tea; and what comes down.</summary>
        private static UdonSharpBehaviour BuildOrbitalStrike(Transform root, SpellFilm s)
        {
            var back = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<OrbitalStrike>(root.gameObject);
            b.world = back.gameObject;
            b.me = Actor(root, back, s, "Dial", "Wait", "Walk");
            // The box: its screen, its stick, its button and the lid on that; and the four lengths of its aerial.
            b.box = Puppet(back, s, "Remote");
            b.sweep = Joint(b.box, "Sweep"); b.joy = Joint(b.box, "Joy"); b.go = Joint(b.box, "Go"); b.flap = Joint(b.box, "Flap"); b.tip = Joint(b.box, "Tip");
            b.lengths = new[] { Joint(b.box, "A1"), Joint(b.box, "A2"), Joint(b.box, "A3"), Joint(b.box, "A4") };
            b.blips = new[] { Joint(b.box, "Blip0"), Joint(b.box, "Blip1"), Joint(b.box, "Blip2"), Joint(b.box, "Blip3") };
            b.shades = Puppet(back, s, "Shades");
            b.armL = Joint(b.shades, "ArmL"); b.armR = Joint(b.shades, "ArmR");
            // Up there: whoever it is, their tea, the stars, and the rest of us.
            b.watcher = Puppet(back, s, "Watcher");
            b.pupil = Joint(b.watcher, "Pupil"); b.lidU = Joint(b.watcher, "LidU"); b.lidD = Joint(b.watcher, "LidD"); b.mask = Joint(b.watcher, "Mask");
            b.panels = new[] { Joint(b.watcher, "PanL"), Joint(b.watcher, "PanR") };
            b.farPanels = new[] { Joint(b.watcher, "FarL"), Joint(b.watcher, "FarR") };
            b.cup = Puppet(back, s, "Cup");
            b.heavens = Thing(back, s, "Heavens", "Heavens");
            b.globe = Thing(back, s, "World", "Globe");
            // Down here: rings round everybody, what comes down, what that does, and what's left.
            b.reticles = new Transform[OrbitalStrike.MOST]; b.rays = new Transform[OrbitalStrike.MOST]; b.domes = new Transform[OrbitalStrike.MOST]; b.scorches = new Transform[OrbitalStrike.MOST];
            for (int i = 0; i < OrbitalStrike.MOST; i++)
            {
                b.reticles[i] = Thing(back, s, "Reticle", "Reticle" + i);
                b.rays[i] = Thing(back, s, "Ray", "Ray" + i);
                b.domes[i] = Thing(back, s, "Dome", "Dome" + i);
                b.scorches[i] = Thing(back, s, "Scorch", "Scorch" + i);
            }
            b.waves = new Transform[OrbitalStrike.WAVES];
            for (int i = 0; i < OrbitalStrike.WAVES; i++) b.waves[i] = Thing(back, s, "Ripple", "Ripple" + i);
            Color white = Color.white, gold = Hue("#ffe27a"), orange = Hue("#ff8a2e"), blue = Hue("#9ad4ff"), cloud = Hue("#e8dcd4"), soot = Hue("#6e6676");
            b.pings = Fx(back, "Pings", Vector3.zero, "ring size .15 .25 grow 5.0 life .5 .9 speed 0 .02 ball .01 solid .5 most 16", white, blue);
            b.glints = Fx(back, "Glints", Vector3.zero, "star size .06 .16 life .3 .6 speed .2 .9 spin 120 ball .06 solid .9 most 40", white, gold);
            b.zeds = Fx(back, "Zeds", Vector3.zero, "zzz size .14 .24 grow 1.8 life 1.0 1.5 speed .1 .25 up .5 waver .4 ball .03 solid 1 most 10", white, blue);
            b.sparks = Fx(back, "Sparks", Vector3.zero, "ray size .05 .14 life .2 .5 speed 2.0 6.0 gravity .9 stretch .22 ball .15 solid .7 most 90", white, gold);
            b.dust = Fx(back, "Dust", Vector3.zero, "smoke size .25 .7 grow 2.4 life .6 1.4 speed .7 2.6 up .3 spin 40 ball .4 solid .9 alpha .7 most 90", cloud, Hue("#c4b8b4"));
            b.embers = Fx(back, "Embers", Vector3.zero, "ember size .06 .16 life .7 1.7 speed 1.4 5.0 gravity .5 spin 140 ball .35 solid .7 most 150", gold, orange);
            b.smoke = Fx(back, "Smoke", Vector3.zero, "smoke size .3 .7 grow 2.6 life 1.0 2.2 speed .3 1.2 up 1.2 spin 30 ball .35 solid .85 alpha .7 most 80", Hue("#a89ca8"), soot);
            b.steam = Fx(back, "Steam", Vector3.zero, "steam size .06 .12 grow 2.4 life .5 .9 speed .03 .1 up .3 ball .03 solid .8 alpha .6 most 20", white, white);
            b.fx = Speaker(back); b.air = Speaker(back);
            b.swish = Heard(s, "Swish"); b.ping = Heard(s, "Ping"); b.snore = Heard(s, "Snore"); b.wake = Heard(s, "Wake"); b.panel = Heard(s, "Panel"); b.oops = Heard(s, "Oops"); b.locks = Heard(s, "Lock"); b.flick = Heard(s, "Flick"); b.cool = Heard(s, "Cool"); b.lid = Heard(s, "Flap"); b.click = Heard(s, "Click");
            b.charge = Heard(s, "Charge"); b.great = Heard(s, "Great"); b.wind = Heard(s, "Wind"); b.step = Heard(s, "Step"); b.falls = Heard(s, "Falls"); b.clonk = Heard(s, "Clonk"); b.hm = Heard(s, "Mm"); b.down = Heard(s, "Down"); b.crackle = Heard(s, "Embers");
            b.ups = new[] { Heard(s, "Up0"), Heard(s, "Up1"), Heard(s, "Up2") };
            b.strikes = new[] { Heard(s, "Strike0"), Heard(s, "Strike1") };
            back.gameObject.SetActive(false);
            // (On its card: its aerial's out, and the lid's up.)
            for (int i = 1; i < 4; i++) b.lengths[i].localPosition = new Vector3(0f, 0.30f, 0f);
            b.flap.localRotation = Quaternion.Euler(150f, 0f, 0f);
            s.star = b.box;
            s.turn = 25f;
            return b;
        }
    }
}
