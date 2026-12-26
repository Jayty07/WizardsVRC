using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Winter's Bastion: the castle, the hill and its village, what comes out of its gate, and the fort for whoever that's for.</summary>
        private static UdonSharpBehaviour BuildWintersBastion(Transform root, SpellFilm s)
        {
            var b = UdonSharpUndo.AddComponent<WintersBastion>(root.gameObject);
            var land = Child(root, "World", Vector3.zero);
            b.world = land.gameObject;
            var hill = Puppet(land, s, "Hill", 2994);
            b.hill = hill; b.mound = Joint(hill, "Mound"); b.fence = Joint(hill, "Fence"); b.cover = Joint(hill, "Cover"); b.houses = Joints(hill, "House", 6); b.lights = Joints(hill, "Light", 6); b.pines = Joints(hill, "Pine", 10);
            var castle = Puppet(land, s, "Castle");
            b.castle = castle; b.stirs = Acts(castle, s); b.throat = Joint(castle, "Throat"); b.beacon = Joint(castle, "Beacon"); b.eyeL = Joint(castle, "EyeL"); b.eyeR = Joint(castle, "EyeR"); b.panes = Joints(castle, "Pane", 11);
            b.ray = Thing(land, s, "Beam");
            var fort = Puppet(land, s, "Fort");
            b.fort = fort; b.walls = Joint(fort, "Walls"); b.towers = Joints(fort, "Tower", 4);
            b.sky = Night(land, s);
            Color white = Color.white, blue = Hue("#a4dcff"), warm = Hue("#ffc04a");
            b.snowing = Fx(land, "Snowing", new Vector3(0f, 4.4f, 0f), "dot size .035 .08 life 3 4.4 speed 0 .1 up -1 waver .35 rate 60 ball 3 solid .9 most 270", white, white);
            b.shaken = Fx(land, "Shaken", Vector3.zero, "snow size .10 .26 life .7 1.4 speed .4 2.2 gravity .55 waver .5 spin 160 ball .9 solid .9 most 170", Hue("#dff2ff"), white);
            b.dust = Fx(land, "Dust", Vector3.zero, "smoke size .3 .7 grow 2.4 life .6 1.3 speed .5 2.2 up .3 spin 30 cone 1.2 74 solid .8 alpha .6 most 120", Hue("#d5e4f7"), white);
            b.sparks = Fx(land, "Sparks", Vector3.zero, "spark size .12 .24 grow .2 life .32 .5 speed 2.6 4 ball .06 solid .4 most 60", warm, Hue("#fff2c0"));
            b.breath = Fx(land, "Breath", Vector3.zero, "smoke size .28 .6 grow 2.8 life .5 1 speed 1.6 3.4 spin 40 cone .18 16 solid .6 alpha .5 most 70", blue, white);
            b.spray = Fx(land, "Spray", Vector3.zero, "snow size .10 .28 grow .5 life .4 .9 speed 1.8 5.5 gravity .4 spin 200 cone .25 60 solid .6 most 190", blue, white);
            b.birds = Fx(land, "Birds", Vector3.zero, "bird size .16 .28 life 1.4 2.4 speed 2 4 up .9 waver .6 ball .5 solid 1 most 24", Hue("#1c2440"), Hue("#39466e"));
            b.twinkle = Fx(land, "Twinkle", Vector3.zero, "spark size .4 .6 grow .1 life .3 .45 ball .01 solid .3 most 16", warm, Hue("#fff4cc"));
            b.chimneys = Fx(land, "Chimneys", new Vector3(0f, 0.75f, 1.7f), "smoke size .06 .13 grow 2.6 life 1.2 2 speed 0 .1 up .35 waver .1 rate 7 ball .9 solid .8 alpha .4 most 20", Hue("#c9d6ea"), white);
            b.ears = Speaker(land); b.hum = Speaker(land);
            b.tune = Heard(s, "Lights"); b.heave = Heard(s, "Heave"); b.stone = Heard(s, "Stone"); b.dong = Heard(s, "Dong"); b.shake = Heard(s, "Shake"); b.chain = Heard(s, "Chain"); b.yawn = Heard(s, "Yawn"); b.bellow = Heard(s, "Bellow"); b.flock = Heard(s, "Birds"); b.fill = Heard(s, "Fill"); b.beam = Heard(s, "Beam"); b.fortUp = Heard(s, "Fort"); b.settle = Heard(s, "Settle");
            land.gameObject.SetActive(false);
            s.star = castle; s.pose = "Rise"; s.moment = 0.86f; s.turn = 26f;
            return b;
        }
    }
}
