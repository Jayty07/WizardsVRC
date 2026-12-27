using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Railgun: whoever casts it, a gun in three pieces with six coils and a dial, what comes out of it, what that does to the air, and some gravel.</summary>
        private static UdonSharpBehaviour BuildRailgun(Transform root, SpellFilm s)
        {
            var back = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<Railgun>(root.gameObject);
            b.world = back.gameObject;
            b.me = Actor(root, back, s, "Build", "Hold", "Fire");
            // The gun: what's held, what does the work, the rails; and the bits of it that light up or move.
            b.gun = Puppet(back, s, "Gun");
            b.works = Joint(b.gun, "Body"); b.rails = Joint(b.gun, "Rails"); b.heat = Joint(b.gun, "Heat"); b.lever = Joint(b.gun, "Switch"); b.needle = Joint(b.gun, "Needle"); b.crack = Joint(b.gun, "Crack"); b.ready = Joint(b.gun, "Ready");
            b.coils = new Transform[Railgun.COILS];
            for (int i = 0; i < Railgun.COILS; i++) b.coils[i] = Joint(b.gun, "Hot" + i);
            // The line it draws, the rings that leaves in the air, the gravel.
            b.beam = Thing(back, s, "Beam", "Beam");
            b.waves = new Transform[Railgun.WAVES];
            for (int i = 0; i < Railgun.WAVES; i++) b.waves[i] = Thing(back, s, "Shock", "Wave" + i);
            b.gravel = new Transform[Railgun.GRAVEL];
            for (int i = 0; i < Railgun.GRAVEL; i++) b.gravel[i] = Thing(back, s, "Pebble" + i % 3, "Gravel" + i);
            b.sparks = Fx(back, "Sparks", Vector3.zero, "ray size .04 .12 life .18 .45 speed 1.4 4.6 gravity .9 stretch .22 ball .05 solid .7 most 90", Hue("#eaffff"), Hue("#58c8ff"));
            b.dust = Fx(back, "Dust", Vector3.zero, "smoke size .18 .5 grow 2.2 life .5 1.1 speed .5 1.9 up .25 spin 40 ball .3 solid .9 alpha .7 most 70", Hue("#e2dce4"), Hue("#c4bcc8"));
            b.smoke = Fx(back, "Smoke", Vector3.zero, "smoke size .14 .34 grow 2.6 life .8 1.7 speed .1 .5 up .7 spin 30 ball .1 solid .8 alpha .6 most 60", Hue("#d6d8e4"), Hue("#9aa0b4"));
            b.embers = Fx(back, "Embers", Vector3.zero, "ember size .05 .15 life .5 1.2 speed 1.4 4.8 gravity .6 spin 140 ball .2 solid .7 most 80", Hue("#fff0b0"), Hue("#ff8a3a"));
            b.glow = Fx(back, "Glow", Vector3.zero, "spark size .05 .13 life .25 .6 speed .2 1.0 up .5 ball .10 solid .7 most 60", Hue("#d8ffff"), Hue("#4aa8ff"));
            b.glass = Fx(back, "Glass", Vector3.zero, "crumb size .02 .05 life .3 .6 speed .4 1.3 gravity .8 spin 220 ball .04 solid 1 most 24", Color.white, Hue("#c8f0ff"));
            b.fx = Speaker(back); b.hum = Speaker(back);
            b.pulled = Heard(s, "Out"); b.longer = Heard(s, "Long"); b.clack = Heard(s, "Clack"); b.on = Heard(s, "On"); b.whine = Heard(s, "Whine"); b.crackle = Heard(s, "Glass"); b.rise = Heard(s, "Rise"); b.fire = Heard(s, "Fire"); b.skid = Heard(s, "Skid");
            b.hit = Heard(s, "Hit"); b.hiss = Heard(s, "Hiss"); b.bits = Heard(s, "Bits"); b.rest = Heard(s, "Bits2"); b.far = Heard(s, "Far"); b.clap = Heard(s, "Clap");
            b.notes = new AudioClip[Railgun.COILS];
            for (int i = 0; i < Railgun.COILS; i++) b.notes[i] = Heard(s, "Coil" + i);
            back.gameObject.SetActive(false);
            // (On its card: all in one piece, lit.)
            b.crack.localScale = Vector3.one * 0.001f;
            s.star = b.gun; s.turn = 235f;
            return b;
        }
    }
}
