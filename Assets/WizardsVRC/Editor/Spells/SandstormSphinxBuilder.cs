using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Sandstorm Sphinx: the dig, a statue that turns out to have eyes (its lids, where its nose was, and what holds that on again were modelled beside it, and go on here), who's dusting it, the nose by itself, and a sneeze.</summary>
        private static UdonSharpBehaviour BuildSandstormSphinx(Transform root, SpellFilm s)
        {
            var sands = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<SandstormSphinx>(root.gameObject);
            b.world = sands.gameObject;
            b.dig = Thing(sands, s, "Dig", "Dig");
            b.statue = Puppet(sands, s, "Statue"); b.tickles = Acts(b.statue, s); b.head = Joint(b.statue, "Head"); b.tip = Joint(b.statue, "Sn3");
            foreach (var n in new[] { "Shut", "Stump", "Patch" }) Joint(b.statue, n).localPosition = Joint(b.statue, n + "At").localPosition;
            b.shrew = Puppet(sands, s, "Shrew"); b.dusts = Acts(b.shrew, s); b.snout = Thing(sands, s, "Snout", "Snout"); b.blast = Thing(sands, s, "Blast", "Blast");
            b.haze = Night(sands, s);
            Color sand = Hue("#f4ca7c"), pale = Hue("#ffe9bc"), dark = Hue("#cf9a58"), stone = Hue("#e2b87a"), white = Color.white;
            b.spill = Fx(sands, "Spill", Vector3.zero, "dot size .04 .11 life .4 .9 speed .8 2.2 gravity 1.2 cone .5 24 solid 1 most 140", sand, dark);
            b.puffs = Fx(sands, "Puffs", Vector3.zero, "smoke size .4 1.0 grow 1.8 life .5 1.1 speed .3 1.3 up .3 spin 40 ball .25 solid .9 alpha .75 most 60", pale, sand);
            b.drawn = Fx(sands, "Drawn", Vector3.zero, "dot size .03 .09 life .42 .5 speed -3.4 -2.6 stretch 2 ball 1.5 solid .9 most 80", pale, sand);
            b.gale = Fx(sands, "Gale", Vector3.zero, "dot size .04 .12 life .5 .9 speed 7 12 stretch 3 cone .5 14 solid .9 most 170", pale, sand);
            b.grit = Fx(sands, "Grit", Vector3.zero, "crumb size .05 .14 life .5 1.0 speed 1.4 4.0 gravity .8 spin 220 ball .3 solid 1 most 100", sand, dark);
            b.chips = Fx(sands, "Chips", Vector3.zero, "crumb size .08 .18 life .5 1.0 speed 1.6 4.2 gravity 1.2 spin 260 ball .25 solid 1 most 40", stone, white);
            b.specks = Fx(sands, "Specks", Vector3.zero, "star size .04 .11 life .4 .8 speed .1 .5 up .2 spin 60 ball .16 solid .7 most 24", white, pale);
            b.spill.transform.rotation = Quaternion.LookRotation(Vector3.up);
            b.fx = Speaker(sands); b.voice = Speaker(sands);
            b.rise = Heard(s, "Rise"); b.wind = Heard(s, "Wind"); b.dusting = Heard(s, "Dust"); b.hum = Heard(s, "Hum"); b.twitch = Heard(s, "Twitch"); b.lids = Heard(s, "Lids"); b.gasp = Heard(s, "Gasp"); b.almost = Heard(s, "Almost"); b.aah = Heard(s, "Aah"); b.phew = Heard(s, "Phew"); b.dab = Heard(s, "Dab"); b.choo = Heard(s, "Choo"); b.bonk = Heard(s, "Bonk"); b.drop = Heard(s, "Drop"); b.snap = Heard(s, "Snap"); b.pat = Heard(s, "Pat"); b.moan = Heard(s, "Moan"); b.tada = Heard(s, "Tada"); b.creep = Heard(s, "Creep"); b.eep = Heard(s, "Eep");
            sands.gameObject.SetActive(false);
            s.star = b.statue; s.pose = "Wakes"; s.moment = 0.9f; s.turn = 22f;
            return b;
        }
    }
}
