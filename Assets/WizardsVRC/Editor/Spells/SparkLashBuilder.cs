using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Spark Lash: the ringmaster, the ring, three clouds, the whip in its fourteen links, and the instant it lands.</summary>
        private static UdonSharpBehaviour BuildSparkLash(Transform root, SpellFilm s)
        {
            var tent = Child(root, "World", Vector3.zero);
            var l = UdonSharpUndo.AddComponent<SparkLash>(root.gameObject);
            l.world = tent.gameObject;
            var ring = Puppet(tent, s, "Ring", 2994);
            l.ring = ring; l.floor = Joint(ring, "Floor"); l.drapeL = Joint(ring, "DrapeL"); l.drapeR = Joint(ring, "DrapeR"); l.frame = Joint(ring, "Frame"); l.hoop = Joint(ring, "Hoop");
            l.kerbs = Joints(ring, "Kerb", 12); l.bulbs = Joints(ring, "Bulb", 12); l.tubs = Joints(ring, "Tub", 3);
            var man = Puppet(tent, s, "Ringmaster");
            l.master = man; l.he = Acts(man, s); l.neck = Joint(man, "Neck"); l.brim = Joint(man, "Brim"); l.tip = Joint(man, "Tip");
            l.clouds = new Transform[3];
            for (int i = 0; i < 3; i++) l.clouds[i] = Thing(tent, s, "Cloud", "Cloud" + i);
            var whip = Puppet(tent, s, "Lash");
            l.lash = whip; l.links = Joints(whip, "Link", 14);
            l.crackle = Thing(tent, s, "Crackle");
            l.dark = Night(tent, s);
            Color gold = Hue("#ffd95a"), white = Color.white, violet = Hue("#a98bff"), warm = Hue("#ffe7b0");
            l.pool = Fx(tent, "Pool", Vector3.zero, "halo size 3.6 3.8 life .35 .45 ball .01 solid .1 alpha .30 most 5", warm, Hue("#fff3d6"));
            l.motes = Fx(tent, "Motes", new Vector3(0f, 1.8f, 0f), "dot size .02 .05 life 2 3.4 speed 0 .1 up -.12 waver .2 rate 16 ball 1.3 solid .3 most 50", warm, white);
            l.sparks = Fx(tent, "Sparks", Vector3.zero, "bolt size .10 .30 grow .5 life .14 .38 speed .8 4 gravity .5 spin 300 ball .08 solid .25 most 170", gold, white);
            l.puffs = Fx(tent, "Puffs", Vector3.zero, "smoke size .15 .35 grow 2 life .4 .8 speed .5 1.6 up .2 spin 60 ball .1 solid .8 alpha .7 most 50", Hue("#8b8db6"), Hue("#d5d6f0"));
            l.rain = Fx(tent, "Rain", Vector3.zero, "drop size .04 .08 life .35 .55 speed 0 .1 gravity 1.2 ball .16 stretch 1.6 solid .9 most 40", Hue("#6fa8ff"), Hue("#cfe4ff"));
            l.jab = Fx(tent, "Jab", Vector3.zero, "bolt size .35 .6 life .10 .18 speed 8 11 ball .02 stretch 2 solid .2 most 30", gold, violet);
            l.burst = Fx(tent, "Burst", Vector3.zero, "ray size .5 1.4 grow .3 life .16 .42 speed 4 12 ball .2 stretch 2 solid .3 most 70", gold, white);
            l.smoke = Fx(tent, "Smoke", Vector3.zero, "smoke size .15 .4 grow 2.4 life .7 1.4 speed .1 .5 up .6 waver .2 spin 30 ball .2 solid .8 alpha .5 most 40", Hue("#6f6c88"), Hue("#b9b6cf"));
            l.band = Speaker(tent); l.fx = Speaker(tent);
            l.drums = Heard(s, "Roll"); l.switched = Heard(s, "Switch"); l.fanfare = Heard(s, "Fanfare"); l.crack = Heard(s, "Crack"); l.swish = Heard(s, "Swish"); l.pop = Heard(s, "Pop"); l.grumble = Heard(s, "Grumble"); l.squeak = Heard(s, "Squeak"); l.charge = Heard(s, "Charge"); l.thunder = Heard(s, "Thunder");
            tent.gameObject.SetActive(false);
            s.star = man; s.pose = "Reveal"; s.moment = 0.8f; s.turn = 22f;
            return l;
        }
    }
}
