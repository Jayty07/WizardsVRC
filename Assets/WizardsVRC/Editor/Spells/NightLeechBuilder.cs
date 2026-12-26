using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Night Leech: the swamp and the surgery in it, the doctor (thin, and with his stomach to follow), his coat, his nurse, her barrow.</summary>
        private static UdonSharpBehaviour BuildNightLeech(Transform root, SpellFilm s)
        {
            var bog = Child(root, "World", Vector3.zero);
            var n = UdonSharpUndo.AddComponent<NightLeech>(root.gameObject);
            n.world = bog.gameObject;
            n.surgery = Puppet(bog, s, "Surgery", 2994); n.tree = Joint(n.surgery, "Tree"); n.lamp = Joint(n.surgery, "Lamp"); n.chart = Joint(n.surgery, "Chart"); n.rail = Joint(n.surgery, "Rail"); n.curtain = Joint(n.surgery, "Curtain"); n.shelf = Joint(n.surgery, "Shelf");
            n.doctor = Puppet(bog, s, "Doctor"); n.treats = Acts(n.doctor, s); n.head = Joint(n.doctor, "Head"); n.mirror = Joint(n.doctor, "Mirror"); n.notes = Joint(n.doctor, "Notes");
            n.belly = Joint(n.doctor, "Belly"); n.belly.localPosition = new Vector3(0f, 0.26f, 0.03f); n.belly.localScale = Vector3.one * 0.001f; n.notes.localScale = Vector3.one * 0.001f;
            n.nurse = Puppet(bog, s, "Nurse"); n.helps = Acts(n.nurse, s); n.barrow = Puppet(bog, s, "Barrow"); n.wheel = Joint(n.barrow, "Wheel"); n.coat = Thing(bog, s, "Coat", "Coat"); n.mound = Thing(bog, s, "Mound", "Mound");
            n.night = Night(bog, s);
            Color mud = Hue("#4a432c"), silt = Hue("#7a7048"), red = Hue("#a01848"), pale = Hue("#d8e8c8");
            n.bubbles = Fx(bog, "Bubbles", Vector3.zero, "bubble size .06 .18 life .3 .8 speed 0 .1 up .1 ball .1 solid .9 most 70", silt, Hue("#98a060"));
            n.splash = Fx(bog, "Splash", Vector3.zero, "drop size .08 .22 life .5 1.0 speed 1.8 4.6 gravity 1.3 spin 60 cone .3 38 solid 1 most 110", mud, silt); n.splash.transform.localRotation = Quaternion.Euler(-90f, 0f, 0f);
            n.drips = Fx(bog, "Drips", Vector3.zero, "drop size .06 .14 life .4 .8 speed .3 1.4 gravity 1.2 ball .12 solid 1 most 90", mud, silt);
            n.buttons = Fx(bog, "Buttons", Vector3.zero, "coin size .09 .12 life .8 1.1 speed 2.4 3.6 gravity .9 spin 500 ball .05 solid 1 most 8", Hue("#6e7c94"), Hue("#a8b4c8"));
            n.glint = Fx(bog, "Glint", Vector3.zero, "star size .34 .5 life .25 .45 speed 0 .05 spin 90 ball .01 solid .5 most 4", Color.white, Hue("#c8e0ff"));
            n.blood = Fx(bog, "Drain", Vector3.zero, "wisp size .16 .34 life .3 .6 speed .4 1.6 up .8 spin 60 ball .2 solid .8 most 70", red, Hue("#e0487c"));
            n.burps = Fx(bog, "Burps", Vector3.zero, "bubble size .10 .30 life .9 1.6 speed .3 .8 up .4 waver .4 cone .04 20 solid .9 most 10", Hue("#a8c860"), pale);
            n.puffs = Fx(bog, "Puffs", Vector3.zero, "smoke size .16 .36 grow 2 life .3 .7 speed .6 1.6 up .2 spin 40 ball .12 solid .85 alpha .6 most 40", pale, silt);
            n.fx = Speaker(bog); n.air = Speaker(bog);
            n.swamp = Heard(s, "Swamp"); n.rings = Heard(s, "Ring"); n.bursts = Heard(s, "Out"); n.dives = Heard(s, "In"); n.squeaks = Heard(s, "Squeak"); n.hmm = Heard(s, "Hmm"); n.snap = Heard(s, "Snap"); n.rush = Heard(s, "Rush"); n.bite = Heard(s, "Bite"); n.glug = Heard(s, "Glug"); n.ping = Heard(s, "Ping"); n.pop = Heard(s, "Pop"); n.boing = Heard(s, "Boing"); n.plop = Heard(s, "Plop"); n.burp = Heard(s, "Burp"); n.wheels = Heard(s, "Wheel");
            bog.gameObject.SetActive(false);
            s.star = n.doctor; s.pose = "Round"; s.moment = 0.71f; s.turn = 14f;
            return n;
        }
    }
}
