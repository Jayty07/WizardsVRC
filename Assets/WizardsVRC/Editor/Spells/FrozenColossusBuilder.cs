using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Frozen Colossus: the bear, the camp round it, the piece it breaks, its shadow, the hole it makes, the ice it leaves them in, and its glasses.</summary>
        private static UdonSharpBehaviour BuildFrozenColossus(Transform root, SpellFilm s)
        {
            var stuff = Child(root, "World", Vector3.zero);
            var c = UdonSharpUndo.AddComponent<FrozenColossus>(root.gameObject);
            c.world = stuff.gameObject;
            var camp = Puppet(stuff, s, "Dig", 2994);
            var bear = Puppet(stuff, s, "Bear");
            c.bear = bear; c.acts = Acts(bear, s); c.head = Joint(bear, "Head"); c.brow = Joint(bear, "Brow"); c.fistL = Joint(bear, "FistL"); c.fistR = Joint(bear, "FistR");
            c.camp = camp; c.ground = Joint(camp, "Floor"); c.ladder = Joint(camp, "Ladder"); c.scaffold = Joint(camp, "Scaffold"); c.crates = Joint(camp, "Crates"); c.glare = Joint(camp, "Eyes");
            c.cliffs = Joints(camp, "Face", 9); c.chunks = Joints(camp, "Chunk", 12); c.cracks = Joints(camp, "Crack", 4); c.lamps = Joints(camp, "Lamp", 2);
            c.boulder = Thing(stuff, s, "Boulder"); c.shadow = Thing(stuff, s, "Shade", null, 2993); c.crater = Thing(stuff, s, "Crater"); c.cask = Thing(stuff, s, "Cask"); c.glasses = Thing(stuff, s, "Shades");
            Color cold = Hue("#8fdcff"), white = Color.white, deep = Hue("#4a95ea");
            c.snow = Fx(stuff, "Snow", new Vector3(0f, 4.2f, 0f), "snow size .05 .13 life 2.4 3.6 speed 0 .3 up -1.2 waver .6 spin 70 rate 44 ball 3 solid .9 most 160", Hue("#dff2ff"), white);
            c.shards = Fx(stuff, "Shards", Vector3.zero, "ray size .25 .8 grow .3 life .25 .6 speed 4 11 gravity .4 ball .5 stretch 2 solid .4 most 190", cold, white);
            c.crumbs = Fx(stuff, "Crumbs", Vector3.zero, "crumb size .08 .26 life .6 1.3 speed 2 6.5 gravity 1.5 spin 420 ball .6 solid 1 most 260", deep, Hue("#e4f6ff"));
            c.puff = Fx(stuff, "Puff", Vector3.zero, "smoke size .4 .9 grow 2.4 life .6 1.3 speed .8 3.6 up .3 spin 30 cone .8 76 solid .8 alpha .65 most 150", Hue("#d8e8f8"), white);
            c.roar = Fx(stuff, "Roar", Vector3.zero, "smoke size .3 .6 grow 3 life .4 .8 speed 3 6 spin 40 cone .12 18 solid .6 alpha .5 most 60", cold, white);
            c.flash = Fx(stuff, "Flash", Vector3.zero, "halo size 2.6 3.6 grow 1.7 life .16 .24 ball .01 solid .3 alpha .9 most 8", cold, white);
            c.ping = Fx(stuff, "Ping", Vector3.zero, "spark size 1.1 1.3 grow .1 life .4 .5 spin 120 ball .01 solid .2 most 3", white, white);
            c.blast = Fx(stuff, "Blast", Vector3.zero, "flame size 1.2 2.8 grow .6 life .5 1.3 speed 2 7 up 1.8 spin 40 ball .7 solid .6 most 80", Hue("#2f8cff"), Hue("#d2f3ff"));
            c.embers = Fx(stuff, "Embers", Vector3.zero, "spark size .10 .26 life .9 2 speed 2 8 gravity .5 waver .6 ball .5 solid .3 most 100", cold, white);
            c.ears = Speaker(stuff); c.ears2 = Speaker(stuff);
            c.creak = Heard(s, "Creak"); c.thud = Heard(s, "Thud"); c.burst = Heard(s, "Burst"); c.bellow = Heard(s, "Roar"); c.neck = Heard(s, "Neck"); c.smash = Heard(s, "Smash"); c.fists = Heard(s, "Fists"); c.spring = Heard(s, "Spring"); c.falling = Heard(s, "Falling"); c.slam = Heard(s, "Slam"); c.boom = Heard(s, "Boom"); c.step = Heard(s, "Step"); c.cool = Heard(s, "Cool"); c.freeze = Heard(s, "Freeze");
            stuff.gameObject.SetActive(false);
            s.star = bear; s.pose = "Break"; s.moment = 0.3f; s.turn = 24f;
            return c;
        }
    }
}
