using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Astral Scales: a market stall, the pangolin who keeps it (his eyelids were modelled beside him, and go on here), a counter scale that works till it doesn't, a pound of stars, the moon, a bigger star for each of them, and the bill.</summary>
        private static UdonSharpBehaviour BuildAstralScales(Transform root, SpellFilm s)
        {
            var market = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<AstralScales>(root.gameObject);
            b.world = market.gameObject;
            b.stall = Thing(market, s, "Stall", "Stall");
            b.grocer = Puppet(market, s, "Pangolin"); b.serves = Acts(b.grocer, s); b.face = Joint(b.grocer, "Head"); b.tip = Joint(b.grocer, "Tip"); Joint(b.grocer, "Shut").localPosition = Joint(b.grocer, "ShutAt").localPosition;
            b.scale = Puppet(market, s, "Scale"); b.needle = Joint(b.scale, "Needle"); b.pan = Joint(b.scale, "Pan"); b.spring = Joint(b.scale, "Spring");
            b.goods = Puppet(market, s, "Goods"); b.stars = Joints(b.goods, "Star", AstralScales.STARS); b.moon = Thing(market, s, "Moon", "Moon"); b.big = new Transform[AstralScales.MOST]; for (int i = 0; i < AstralScales.MOST; i++) b.big[i] = Thing(market, s, "BigStar", "Star " + i);
            b.bill = Puppet(market, s, "Receipt"); b.lengths = Joints(b.bill, "Len", AstralScales.LENGTHS); b.paper = Joint(b.bill, "Roll");
            b.night = Night(market, s);
            Color gold = Hue("#ffe08a"), white = Color.white, blue = Hue("#a8d0ff"), orange = Hue("#ffb050"), violet = Hue("#9a8ae0");
            b.glints = Fx(market, "Glints", Vector3.zero, "star size .08 .26 life .4 .95 speed .9 3.8 gravity .3 spin 140 ball .12 solid .9 most 130", gold, white);
            b.dust = Fx(market, "Dust", Vector3.zero, "smoke size .5 1.0 grow 1.8 life .6 1.2 speed .5 1.5 up .3 spin 40 ball .3 solid .9 alpha .6 most 50", violet, blue);
            b.bits = Fx(market, "Bits", Vector3.zero, "star size .10 .22 life .9 1.3 speed .1 .4 gravity .9 spin 160 ball .5 solid .9 most 50", gold, blue);
            b.rings = Fx(market, "Rings", Vector3.zero, "halo size 1.0 1.6 grow 2.6 life .35 .55 speed 0 .04 ball .05 solid .5 alpha .9 most 14", white, gold);
            b.trails = Fx(market, "Trails", Vector3.zero, "spark size .14 .34 life .3 .6 speed .1 .5 spin 90 ball .16 solid .6 most 90", gold, orange);
            b.fx = Speaker(market); b.voice = Speaker(market);
            b.sets = Heard(s, "Set"); b.pops = Heard(s, "Pop"); b.cry = Heard(s, "Cry"); b.scoop = Heard(s, "Scoop"); b.pour = Heard(s, "Pour"); b.tick = Heard(s, "Tick"); b.one = Heard(s, "One"); b.hm = Heard(s, "Hm"); b.wink = Heard(s, "Wink"); b.hook = Heard(s, "Hook"); b.moonlit = Heard(s, "Moon"); b.whirl = Heard(s, "Whirl"); b.boing = Heard(s, "Boing"); b.fall = Heard(s, "Fall"); b.smash = Heard(s, "Smash"); b.thunk = Heard(s, "Thunk"); b.rock = Heard(s, "Rock"); b.crank = Heard(s, "Crank"); b.till = Heard(s, "Till"); b.print = Heard(s, "Print"); b.lick = Heard(s, "Lick"); b.ta = Heard(s, "Tar");
            market.gameObject.SetActive(false);
            s.star = b.grocer; s.pose = "Cry"; s.moment = 0.4f; s.turn = 22f;
            return b;
        }
    }
}
