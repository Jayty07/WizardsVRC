using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Sand Djinn: a stall, what was on its table, the cat out of the lamp (his other two pairs of eyes were modelled beside him, and go on here), an arm of his, and a very large paw.</summary>
        private static UdonSharpBehaviour BuildSandDjinn(Transform root, SpellFilm s)
        {
            var souk = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<SandDjinn>(root.gameObject);
            b.world = souk.gameObject;
            b.bazaar = Thing(souk, s, "Bazaar", "Bazaar");
            b.cat = Puppet(souk, s, "Cat"); b.moods = Acts(b.cat, s); b.head = Joint(b.cat, "Head"); b.pawR = Joint(b.cat, "HandR"); Joint(b.cat, "Shut").localPosition = Joint(b.cat, "ShutAt").localPosition; Joint(b.cat, "Wide").localPosition = Joint(b.cat, "WideAt").localPosition;
            b.lamp = Puppet(souk, s, "Lamp"); b.lid = Joint(b.lamp, "Lid"); b.jug = Thing(souk, s, "Jug", "Jug"); b.cup = Thing(souk, s, "Cup", "Cup");
            b.poke = Puppet(souk, s, "Poke"); b.pokes = Acts(b.poke, s); b.giant = Puppet(souk, s, "Giant"); b.looms = Acts(b.giant, s); b.heap = Joint(b.giant, "Heap"); b.pad = Joint(b.giant, "Wrist");
            Color sand = Hue("#f0c67a"), dark = Hue("#c98f4c"), gold = Hue("#ffe08a"), white = Color.white, blue = Hue("#4a86e0"), pale = Hue("#f5e2b8");
            b.grains = Fx(souk, "Grains", Vector3.zero, "dot size .03 .07 life .4 .9 speed .5 1.5 gravity .35 waver .3 cone .03 26 solid 1 most 70", sand, gold);
            b.puff = Fx(souk, "Puff", Vector3.zero, "smoke size .3 .7 grow 1.7 life .5 1.0 speed .3 1.0 up .2 spin 40 ball .15 solid .9 alpha .75 most 50", pale, sand);
            b.shards = Fx(souk, "Shards", Vector3.zero, "crumb size .04 .10 life .5 .9 speed 1.2 2.8 gravity 1.4 spin 300 cone .08 40 solid 1 most 40", blue, white);
            b.drops = Fx(souk, "Drops", Vector3.zero, "crumb size .06 .18 life .5 1.1 speed 2.0 5.0 gravity 1.2 spin 200 cone .25 38 solid 1 most 130", sand, dark);
            b.pour = Fx(souk, "Pour", Vector3.zero, "dot size .04 .09 life .5 .9 speed .05 .3 gravity .9 ball .28 solid 1 most 60", sand, dark);
            b.spray = Fx(souk, "Spray", Vector3.zero, "crumb size .06 .15 life .4 .8 speed 1.2 2.8 gravity 1.2 spin 200 cone .45 28 solid 1 most 80", sand, dark);
            b.glints = Fx(souk, "Glints", Vector3.zero, "star size .05 .13 life .3 .6 speed .8 2.0 spin 110 ball .06 solid .7 most 30", gold, white);
            b.grains.transform.rotation = b.shards.transform.rotation = b.spray.transform.rotation = Quaternion.LookRotation(Vector3.up);
            b.fx = Speaker(souk); b.voice = Speaker(souk);
            b.rattle = Heard(s, "Rattle"); b.outs = Heard(s, "Out"); b.yawn = Heard(s, "Yawn"); b.slide = Heard(s, "Slide"); b.crash = Heard(s, "Crash"); b.tink = Heard(s, "Tink"); b.clang = Heard(s, "Clang"); b.mrow = Heard(s, "Mrow"); b.mrrp = Heard(s, "Mrrp"); b.hop = Heard(s, "Hop"); b.lidded = Heard(s, "Lid"); b.rumble = Heard(s, "Rumble"); b.whoosh = Heard(s, "Whoosh"); b.whump = Heard(s, "Whump"); b.pat = Heard(s, "Pat"); b.purr = Heard(s, "Purr"); b.suck = Heard(s, "Suck");
            souk.gameObject.SetActive(false);
            s.star = b.cat; s.pose = "Push"; s.moment = 0.8f; s.turn = 12f;
            return b;
        }
    }
}
