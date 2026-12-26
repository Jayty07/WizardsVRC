using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Verdant Bloom: the flower bed, the mouse whose tulip it is, twelve seeds, and the ring of flowers they turn into.</summary>
        private static UdonSharpBehaviour BuildVerdantBloom(Transform root, SpellFilm s)
        {
            var garden = Child(root, "World", Vector3.zero);
            var v = UdonSharpUndo.AddComponent<VerdantBloom>(root.gameObject);
            v.world = garden.gameObject;
            var b = Puppet(garden, s, "Bed", 2994);
            v.bed = b; v.earth = Joint(b, "Earth"); v.cup = Joint(b, "Cup"); v.dand = Joint(b, "Dand"); v.neck = Joint(b, "Neck"); v.clock = Joint(b, "Clock"); v.lady = Joint(b, "Lady"); v.can = Joint(b, "Can");
            v.stems = Joints(b, "Stem", 3); v.petals = Joints(b, "Petal", 6); v.tulips = Joints(b, "Tulip", 6); v.daisies = Joints(b, "Daisy", 4);
            // (some of the nine places for grass were in front of the lens, and have none)
            var tufts = new System.Collections.Generic.List<Transform>();
            foreach (var q in b.GetComponentsInChildren<Transform>(true)) if (q.name.StartsWith("Grass")) tufts.Add(q);
            v.grass = tufts.ToArray();
            var m = Puppet(garden, s, "Mouse"); v.mouse = m; v.she = Acts(m, s);
            v.seeds = new Transform[12];
            for (int i = 0; i < 12; i++) v.seeds[i] = Thing(garden, s, "Seed", "Seed" + i);
            v.posy = Puppet(garden, s, "Posy"); v.buds = Joints(v.posy, "Bud", 10);
            v.morning = Night(garden, s);
            Color leaf = Hue("#a4e07a"), warm = Hue("#fff1c0"), pink = Hue("#ff86a6"), sky = Hue("#bfe6ff");
            v.zzz = Fx(garden, "Zzz", Vector3.zero, "zzz size .18 .34 grow 1.6 life 1.1 1.6 speed .1 .3 up .45 waver .3 ball .05 solid .9 most 12", Color.white, sky);
            v.dew = Fx(garden, "Dew", Vector3.zero, "drop size .16 .17 life .43 .44 speed 0 .01 gravity 1.25 ball .01 solid .95 most 2", sky, Color.white);
            v.wet = Fx(garden, "Wet", Vector3.zero, "drop size .05 .10 life .35 .7 speed 1 2.6 gravity 1 ball .06 solid .9 most 30", sky, Color.white);
            v.fluff = Fx(garden, "Fluff", Vector3.zero, "wisp size .08 .18 life .8 1.8 speed .6 2.2 up .15 waver .6 spin 80 ball .16 solid .85 most 50", Color.white, warm);
            v.motes = Fx(garden, "Motes", Vector3.zero, "dot size .02 .05 life 2 3.6 speed 0 .1 up .10 waver .3 rate 14 ball 1.8 solid .3 most 50", warm, leaf);
            v.hearts = Fx(garden, "Hearts", Vector3.zero, "heart size .16 .30 life .9 1.6 speed .2 .7 up .7 waver .3 ball .4 solid .95 most 24", pink, Hue("#ffc2d0"));
            v.glow = Fx(garden, "Glow", Vector3.zero, "wisp size .10 .24 grow .5 life .8 1.5 speed .2 .7 up 1.1 waver .3 ball .7 solid .35 most 90", leaf, warm);
            v.fx = Speaker(garden); v.air = Speaker(garden);
            v.dawn = Heard(s, "Dawn"); v.snore = Heard(s, "Snore"); v.drip = Heard(s, "Drip"); v.open = Heard(s, "Open"); v.yawn = Heard(s, "Yawn"); v.oh = Heard(s, "Oh"); v.inward = Heard(s, "In"); v.puff = Heard(s, "Puff"); v.land = Heard(s, "Land"); v.shut = Heard(s, "Shut");
            garden.gameObject.SetActive(false);
            s.star = m; s.pose = "Rise"; s.moment = 0.98f; s.turn = 24f;
            return v;
        }
    }
}
