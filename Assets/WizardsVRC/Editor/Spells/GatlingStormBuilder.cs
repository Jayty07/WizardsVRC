using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Gatling Storm: whoever casts it, a coin purse, what was in it, a cord to start it with; what comes out of the front of it, what comes out of the side; and a marshmallow on a stick.</summary>
        private static UdonSharpBehaviour BuildGatlingStorm(Transform root, SpellFilm s)
        {
            var back = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<GatlingStorm>(root.gameObject);
            b.world = back.gameObject;
            b.me = Actor(root, back, s, "Haul", "Turning", "Fire");
            b.gun = Puppet(back, s, "Gatling");
            b.spin = Joint(b.gun, "Spin");
            b.cord = Joint(b.gun, "Cord");
            b.hots = new Transform[GatlingStorm.BARRELS];
            for (int i = 0; i < GatlingStorm.BARRELS; i++) b.hots[i] = Joint(b.gun, "Hot" + i);
            b.rope = Thing(back, s, "Rope", "Rope");
            b.purse = Puppet(back, s, "Purse");
            b.jawF = Joint(b.purse, "JawF");
            b.jawB = Joint(b.purse, "JawB");
            b.stick = Puppet(back, s, "Stick");
            b.raw = Joint(b.stick, "Raw");
            b.toast = Joint(b.stick, "Toast");
            b.burnt = Joint(b.stick, "Burnt");
            b.flash = Thing(back, s, "Flash", "Flash");
            b.slugs = new Transform[GatlingStorm.SLUGS];
            for (int i = 0; i < GatlingStorm.SLUGS; i++) b.slugs[i] = Thing(back, s, "Slug", "Slug" + i);
            b.cases = new Transform[GatlingStorm.CASES];
            for (int i = 0; i < GatlingStorm.CASES; i++) b.cases[i] = Thing(back, s, "Case", "Case" + i);
            b.heapL = Thing(back, s, "Heap", "HeapL");
            b.heapR = Thing(back, s, "Heap", "HeapR");
            Color gold = Hue("#ffe27a"), orange = Hue("#ff8a2e"), white = Color.white, cloud = Hue("#e4dcd6"), soot = Hue("#7c7686"), red = Hue("#ff4a22");
            b.dust = Fx(back, "Dust", Vector3.zero, "smoke size .18 .5 grow 2.1 life .5 1.1 speed .5 1.8 up .3 spin 40 ball .25 solid .9 alpha .7 most 60", cloud, Hue("#c8bcb4"));
            b.exhaust = Fx(back, "Exhaust", Vector3.zero, "smoke size .06 .16 grow 3.2 life .6 1.3 speed .2 .7 up .9 spin 40 ball .02 solid .8 alpha .65 most 60", Hue("#b8b2c0"), soot);
            b.puffs = Fx(back, "Puffs", Vector3.zero, "smoke size .14 .36 grow 2.0 life .4 .9 speed .3 1.2 up .4 spin 50 ball .12 solid .9 alpha .7 most 70", cloud, soot);
            b.sparks = Fx(back, "Sparks", Vector3.zero, "ray size .04 .12 life .15 .4 speed 1.6 4.8 gravity .9 stretch .22 ball .06 solid .7 most 90", white, gold);
            b.embers = Fx(back, "Embers", Vector3.zero, "ember size .05 .14 life .4 1.0 speed 1.2 4.2 gravity .7 spin 140 ball .2 solid .7 most 120", gold, orange);
            b.rings = Fx(back, "Rings", Vector3.zero, "ring size .2 .4 grow 3.2 life .16 .3 speed 0 .04 ball .02 solid .6 most 24", white, gold);
            b.stars = Fx(back, "Stars", Vector3.zero, "star size .06 .15 life .35 .8 speed .8 2.4 gravity .4 spin 160 ball .08 solid .9 most 40", white, gold);
            b.flame = Fx(back, "Flame", Vector3.zero, "flame size .07 .13 life .2 .4 speed .05 .2 up .5 ball .02 solid .8 most 24", gold, red);
            b.crumbs = Fx(back, "Crumbs", Vector3.zero, "crumb size .02 .05 life .3 .6 speed .2 .7 gravity .9 spin 200 ball .03 solid 1 most 20", Hue("#fff4e8"), Hue("#8a5a3a"));
            b.fx = Speaker(back);
            b.engine = Speaker(back);
            b.barrels = Speaker(back);
            b.voice = Speaker(back);
            b.snap = Heard(s, "Snap"); b.creak = Heard(s, "Creak"); b.creak2 = Heard(s, "Creak2"); b.pop = Heard(s, "Pop"); b.thud = Heard(s, "Thud"); b.cough = Heard(s, "Cough"); b.cough2 = Heard(s, "Cough2"); b.vroom = Heard(s, "Vroom"); b.idle = Heard(s, "Idle"); b.whirr = Heard(s, "Whirr"); b.brrt = Heard(s, "Brrt");
            b.tinkle = Heard(s, "Cases"); b.clink = Heard(s, "Clink"); b.last = Heard(s, "Last"); b.down = Heard(s, "Down"); b.swish = Heard(s, "Swish"); b.sizzle = Heard(s, "Sizzle"); b.whoomp = Heard(s, "Whoomp"); b.phoo = Heard(s, "Phoo"); b.munch = Heard(s, "Munch"); b.dies = Heard(s, "Dies");
            b.hits = new[] { Heard(s, "Hit0"), Heard(s, "Hit1"), Heard(s, "Hit2") };
            back.gameObject.SetActive(false);
            // (On its card: cold.)
            foreach (Transform h in b.hots) h.localScale = Vector3.one * 0.001f;
            s.star = b.gun;
            s.turn = 230f;
            return b;
        }
    }
}
