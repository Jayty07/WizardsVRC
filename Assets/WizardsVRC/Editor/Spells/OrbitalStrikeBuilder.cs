using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Orbital Strike: a cabin and what's out of its window; a desk with two buttons; who's got to press one; what they do (four at a time, and then all of it at once); and what he wears when it's done.</summary>
        private static UdonSharpBehaviour BuildOrbitalStrike(Transform root, SpellFilm s)
        {
            var orbit = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<OrbitalStrike>(root.gameObject);
            b.world = orbit.gameObject; b.night = Night(orbit, s); b.stars = Thing(orbit, s, "Stars", "Stars");
            b.cabin = Thing(orbit, s, "Cabin", "Cabin"); b.globe = Thing(orbit, s, "Globe", "Globe"); b.sandwich = Thing(orbit, s, "Sandwich", "Sandwich"); b.shades = Thing(orbit, s, "Shades", "Shades");
            b.console = Puppet(orbit, s, "Console"); b.btnL = Joint(b.console, "BtnL"); b.btnR = Joint(b.console, "BtnR"); b.lidL = Joint(b.console, "LidL"); b.lidR = Joint(b.console, "LidR"); b.keyL = Joint(b.console, "KeyL"); b.keyR = Joint(b.console, "KeyR"); b.coil = Joint(b.console, "Coil");
            b.him = Puppet(orbit, s, "Commander"); b.serves = Acts(b.him, s); b.head = Joint(b.him, "Head"); foreach (var n in new[] { "Shut", "Wide" }) Joint(b.him, n).localPosition = Joint(b.him, n + "At").localPosition;
            b.dish = Puppet(orbit, s, "Dish"); b.lens = Joint(b.dish, "Lens"); b.petals = Joints(b.dish, "Petal", OrbitalStrike.PETALS); b.big = Thing(orbit, s, "Ray", "Five"); b.blast = Thing(orbit, s, "Burst", "Blast");
            b.rays = new Transform[OrbitalStrike.MOST]; b.bursts = new Transform[OrbitalStrike.MOST]; b.targets = new Transform[OrbitalStrike.MOST]; for (int i = 0; i < OrbitalStrike.MOST; i++) { b.rays[i] = Thing(orbit, s, "Ray", "Ray" + i); b.bursts[i] = Thing(orbit, s, "Burst", "Burst" + i); b.targets[i] = Thing(orbit, s, "Mark", "Target" + i); }
            b.ripples = new Transform[OrbitalStrike.RINGS]; for (int i = 0; i < OrbitalStrike.RINGS; i++) b.ripples[i] = Thing(orbit, s, "Ripple", "Ripple" + i);
            Color white = Color.white, cyan = Hue("#8feaff"), drop = Hue("#aee4ff"), fire = Hue("#ffc24a"), red = Hue("#ff6a2a"), dust = Hue("#d8d0d8"), soot = Hue("#7a7280");
            b.sweat = Fx(orbit, "Sweat", Vector3.zero, "drop size .035 .05 life .4 .6 speed .3 .6 up .1 ball .01 solid 1 most 10", drop, white);
            b.glints = Fx(orbit, "Glints", Vector3.zero, "star size .12 .18 life .35 .5 speed 0 .03 spin 160 ball .02 solid .7 most 6", white, cyan);
            b.sparks = Fx(orbit, "Sparks", Vector3.zero, "spark size .06 .16 life .25 .6 speed 1.2 4.0 ball .16 solid .6 most 130", white, cyan);
            b.dust = Fx(orbit, "Dust", Vector3.zero, "smoke size .5 1.1 grow 2.2 life .7 1.4 speed .8 3.0 up .3 spin 40 ball .35 solid .9 alpha .7 most 90", dust, white);
            b.embers = Fx(orbit, "Embers", Vector3.zero, "ember size .07 .18 life .9 1.8 speed 1.4 5.0 up .5 waver .4 ball .4 solid .7 most 130", fire, red);
            b.smoke = Fx(orbit, "Smoke", Vector3.zero, "smoke size .5 1.0 grow 2.4 life 1.0 1.9 speed .3 .9 up .8 spin 30 ball .3 solid .9 alpha .6 most 60", soot, dust);
            b.fx = Speaker(orbit); b.voice = Speaker(orbit); b.hum = Speaker(orbit);
            b.space = Heard(s, "Space"); b.radio = Heard(s, "Radio"); b.belt = Heard(s, "Belt"); b.turn = Heard(s, "Turn"); b.lids = Heard(s, "Lids"); b.gulp = Heard(s, "Gulp"); b.mm = Heard(s, "Hum"); b.wipe = Heard(s, "Wipe"); b.alert = Heard(s, "Alert"); b.slam = Heard(s, "Slam"); b.charge = Heard(s, "Charge"); b.ray = Heard(s, "Ray"); b.hush = Heard(s, "Hush"); b.five = Heard(s, "Big"); b.rumble = Heard(s, "Rumble"); b.cool = Heard(s, "Shades"); b.boing = Heard(s, "Boing"); b.eek = Heard(s, "Eek"); b.curl = Heard(s, "Curl");
            orbit.gameObject.SetActive(false);
            s.star = b.him; s.pose = "Dither"; s.moment = 0.02f; s.turn = 10f;
            return b;
        }
    }
}
