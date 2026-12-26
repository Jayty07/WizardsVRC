using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Hoarfrost Gale: the captain, the pack ice with his ship in it, a white sky, and four drifts for whoever's in the way.</summary>
        private static UdonSharpBehaviour BuildHoarfrostGale(Transform root, SpellFilm s)
        {
            var g = UdonSharpUndo.AddComponent<HoarfrostGale>(root.gameObject);
            var all = Child(root, "World", Vector3.zero);
            g.world = all.gameObject;
            var pack = Puppet(all, s, "Pack", 2994);
            var captain = Puppet(all, s, "Captain");
            g.pack = pack; g.water = Joint(pack, "Water"); g.lid = Joint(pack, "Lid"); g.drift = Joint(pack, "Drift"); g.ship = Joint(pack, "Ship"); g.lantern = Joint(pack, "Lantern"); g.flame = Joint(pack, "Flame"); g.frozen = Joint(pack, "Frozen");
            g.plates = Joints(pack, "Plate", 20); g.flags = Joints(pack, "Flag", 6);
            g.walrus = captain; g.body = Acts(captain, s); g.mouth = Joint(captain, "Mouth"); g.cap = Joint(captain, "Cap");
            g.rimes = new Transform[4];
            for (int i = 0; i < 4; i++) { var r = Puppet(all, s, "Rime"); r.name = "Rime" + i; g.rimes[i] = r; }
            g.sky = Night(all, s);
            Color white = Color.white, pale = Hue("#dff4ff"), blue = Hue("#86cdfb");
            g.falling = Fx(all, "Falling", new Vector3(0f, 3.6f, -0.4f), "snow size .06 .15 life 2 3.2 speed 0 .3 up -1.3 waver .8 spin 80 rate 60 ball 3.2 solid .9 most 200", pale, white);
            g.drawn = Fx(all, "Drawn", Vector3.zero, "snow size .08 .22 grow .2 life .45 .6 speed 5.5 7 spin 200 rate 150 cone 1.0 1 stretch 1.4 solid .7 most 120", blue, white);
            g.blast = Fx(all, "Blast", Vector3.zero, "snow size .10 .34 grow 1.6 life .55 .85 speed 9 14 spin 260 rate 230 cone .12 19 solid .8 most 260", pale, white);
            g.mist = Fx(all, "Mist", Vector3.zero, "smoke size .35 .7 grow 4.5 life .5 .85 speed 7 11 spin 50 rate 46 cone .10 14 solid .7 alpha .55 most 70", pale, white);
            g.spout = Fx(all, "Spout", Vector3.zero, "drop size .12 .32 grow .5 life .6 1.2 speed 3 7 gravity 1.5 cone .75 16 stretch 1.7 solid .8 most 130", blue, white);
            g.bits = Fx(all, "Bits", Vector3.zero, "crumb size .08 .24 life .5 1.1 speed 1.6 4.4 gravity 1.4 spin 360 ball 1.4 solid 1 most 110", blue, pale);
            g.beads = Fx(all, "Beads", Vector3.zero, "dot size .04 .10 life .5 .9 speed 1.4 3.4 gravity 1.3 ball .5 solid .8 most 130", blue, white);
            g.veil = Fx(all, "Veil", Vector3.zero, "smoke size 1.6 2.6 grow 1.5 life .25 .4 speed 2 5 spin 60 ball .9 solid .9 alpha .42 most 30", white, white);
            g.glitter = Fx(all, "Glitter", Vector3.zero, "spark size .14 .34 life .5 1.3 speed .1 .8 up -.15 ball .7 solid .3 most 110", blue, white);
            g.near = Speaker(all); g.wind = Speaker(all);
            g.horn = Heard(s, "Horn"); g.breaks = Heard(s, "Break"); g.tusks = Heard(s, "Tusks"); g.flop = Heard(s, "Flop"); g.creak = Heard(s, "Creak"); g.tinkle = Heard(s, "Tinkle"); g.inward = Heard(s, "In"); g.puff = Heard(s, "Puff"); g.gale = Heard(s, "Gale"); g.sets = Heard(s, "Set"); g.drain = Heard(s, "Drain"); g.knock = Heard(s, "Knock"); g.grunt = Heard(s, "Grunt");
            all.gameObject.SetActive(false);
            s.star = captain; s.pose = "Wait"; s.moment = 0.1f; s.turn = 32f;
            return g;
        }
    }
}
