using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Thunderclap: the tower on its cloud, the ring of drums, the tanuki, the leaf he is the rest of the time, and four storms for four foes.</summary>
        private static UdonSharpBehaviour BuildThunderclap(Transform root, SpellFilm s)
        {
            var fair = Child(root, "World", Vector3.zero);
            var d = UdonSharpUndo.AddComponent<Thunderclap>(root.gameObject);
            d.world = fair.gameObject;
            var tower = Puppet(fair, s, "Stage", 2994);
            d.stage = tower; d.deck = Joint(tower, "Deck"); d.hoop = Joint(tower, "Hoop"); d.drums = Joints(tower, "Drum", 8); d.glows = Joints(tower, "Glow", 8); d.lamps = Joints(tower, "Lamp", 12); d.puffs = Joints(tower, "Puff", 12); d.flags = Joints(tower, "Flag", 2);
            var man = Puppet(fair, s, "Tanuki");
            d.player = man; d.he = Acts(man, s); d.batL = Joint(man, "BatL"); d.batR = Joint(man, "BatR");
            d.leaf = Thing(fair, s, "Leaflet");
            d.sticks = new Transform[] { Thing(fair, s, "Stick", "StickL"), Thing(fair, s, "Stick", "StickR") };
            d.heads = new Transform[4]; d.bolts = new Transform[4];
            for (int i = 0; i < 4; i++) { d.heads[i] = Thing(fair, s, "Gathering", "Gathering" + i); d.bolts[i] = Thing(fair, s, "Zigzag", "Zigzag" + i); }
            d.night = Night(fair, s);
            Color gold = Hue("#ffd84a"), violet = Hue("#a98bff"), cream = Hue("#fff4d6");
            d.mist = Fx(fair, "Mist", Vector3.zero, "smoke size .4 .9 grow 1.8 life .7 1.4 speed .1 .5 up .15 spin 25 ball .4 solid .8 alpha .55 most 60", Hue("#a8a4c8"), Hue("#e2def4"));
            d.notes = Fx(fair, "Notes", Vector3.zero, "note size .14 .26 life .8 1.5 speed .5 1.4 up .7 waver .5 ball .12 solid .9 most 60", gold, violet);
            d.sparks = Fx(fair, "Sparks", Vector3.zero, "bolt size .10 .32 grow .5 life .12 .34 speed .8 4 spin 260 ball .10 solid .25 most 160", gold, violet);
            d.poof = Fx(fair, "Poof", Vector3.zero, "smoke size .4 .9 grow 1.9 life .35 .8 speed .8 2.6 up .3 spin 40 ball .35 solid .95 alpha .95 most 50", Color.white, cream);
            d.rings = Fx(fair, "Rings", Vector3.zero, "ring size .8 1.2 grow 9 life .35 .7 speed 0 .1 ball .02 solid .3 alpha .8 most 8", gold, Color.white);
            d.motes = Fx(fair, "Motes", new Vector3(0f, 1.8f, 0f), "dot size .02 .05 life 2 3.4 speed 0 .1 up .12 waver .3 rate 14 ball 1.8 solid .3 most 50", Hue("#ffb870"), cream);
            d.blast = Fx(fair, "Blast", Vector3.zero, "ray size .5 1.5 grow .3 life .14 .42 speed 4 12 ball .2 stretch 2 solid .25 most 130", gold, Color.white);
            d.fx = Speaker(fair); d.band = Speaker(fair);
            d.don = Heard(s, "Don"); d.tan = Heard(s, "Tan"); d.great = Heard(s, "Great"); d.click = Heard(s, "Ka"); d.belly = Heard(s, "Belly"); d.puff = Heard(s, "Poof"); d.yoo = Heard(s, "Yoo"); d.clap = Heard(s, "Clap"); d.clatter = Heard(s, "Clatter"); d.drift = Heard(s, "Drift"); d.rumble = Heard(s, "Rumble");
            fair.gameObject.SetActive(false);
            s.star = man; s.pose = "Poof"; s.moment = 0.42f; s.turn = 20f;
            return d;
        }
    }
}
