using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Winter's Wrath: the mammoth, its stones, the northern lights in twenty-four folds, ten pieces of them frozen, four mountains.</summary>
        private static UdonSharpBehaviour BuildWintersWrath(Transform root, SpellFilm s)
        {
            var w = UdonSharpUndo.AddComponent<WintersWrath>(root.gameObject);
            var it = Child(root, "World", Vector3.zero);
            w.world = it.gameObject;
            var tundra = Puppet(it, s, "Tundra", 2994);
            w.place = tundra; w.land = Joint(tundra, "Land"); w.stones = Joints(tundra, "Stone", 8); w.runes = Joints(tundra, "Mark", 8);
            var sky = Puppet(it, s, "Lights", 2993);
            w.sky = sky; w.folds = Joints(sky, "Fold", 24);
            var beast = Puppet(it, s, "Mammoth");
            w.beast = beast; w.gait = Acts(beast, s); w.gaze = Joint(beast, "Eye"); w.tip = Joint(beast, "Tip");
            w.feet = new[] { Joint(beast, "FootFL"), Joint(beast, "FootFR"), Joint(beast, "FootBL"), Joint(beast, "FootBR") };
            w.fangs = new Transform[10];
            for (int i = 0; i < 10; i++) w.fangs[i] = Thing(it, s, "Fang", "Fang" + i);
            w.peaks = new Transform[4];
            for (int i = 0; i < 4; i++) w.peaks[i] = Thing(it, s, "Peak", "Peak" + i);
            w.dark = Night(it, s);
            Color white = Color.white, pale = Hue("#d3e6ff"), green = Hue("#7dffce"), blue = Hue("#6fb6ff");
            w.drift = Fx(it, "Drift", new Vector3(0f, 2.2f, 0f), "snow size .05 .13 life 1.8 3 speed .2 .8 up -.5 waver 1.2 spin 80 rate 60 ball 3.4 solid .9 most 190", pale, white);
            w.blizzard = Fx(it, "Blizzard", Vector3.zero, "smoke size 1.4 2.6 grow 1.5 life .8 1.5 speed .4 1.4 spin 24 waver .4 rate 26 ball 1.7 solid .8 alpha .5 most 44", Hue("#7f95bd"), pale);
            w.tread = Fx(it, "Tread", Vector3.zero, "smoke size .25 .55 grow 2 life .5 1 speed .7 1.8 up .2 spin 30 cone .3 78 solid .8 alpha .6 most 80", pale, white);
            w.breath = Fx(it, "Breath", Vector3.zero, "smoke size .18 .4 grow 3 life .5 1 speed 1.6 3.6 spin 40 cone .05 16 solid .6 alpha .5 most 60", pale, white);
            w.sparks = Fx(it, "Sparks", Vector3.zero, "spark size .14 .34 grow .3 life .5 1.1 speed .2 .9 ball .3 solid .3 most 170", green, blue);
            w.shards = Fx(it, "Shards", Vector3.zero, "ray size .3 .9 grow .3 life .25 .6 speed 4 11 gravity .4 ball .4 stretch 2 solid .4 most 130", green, white);
            w.chunks = Fx(it, "Chunks", Vector3.zero, "crumb size .08 .24 life .6 1.3 speed 2 6 gravity 1.5 spin 420 ball .5 solid 1 most 220", blue, Hue("#e4f6ff"));
            w.puff = Fx(it, "Puff", Vector3.zero, "smoke size .4 .9 grow 2.4 life .6 1.3 speed .8 3.4 up .3 spin 30 cone .9 76 solid .8 alpha .6 most 160", pale, white);
            w.veil = Fx(it, "Veil", Vector3.zero, "smoke size 1.3 2.4 grow 1.6 life .7 1.3 speed .3 1 spin 24 ball 2.2 solid .8 alpha .4 most 50", pale, white);
            w.near = Speaker(it); w.far = Speaker(it);
            w.step = Heard(s, "Tread"); w.wind = Heard(s, "Wind"); w.lights = Heard(s, "Lights"); w.trumpet = Heard(s, "Trumpet"); w.snort = Heard(s, "Snort"); w.quake = Heard(s, "Quake"); w.freeze = Heard(s, "Freeze"); w.falls = Heard(s, "Falls"); w.strike = Heard(s, "Strike");
            it.gameObject.SetActive(false);
            s.star = beast; s.pose = "Call"; s.moment = 0.5f; s.turn = 34f;
            return w;
        }
    }
}
