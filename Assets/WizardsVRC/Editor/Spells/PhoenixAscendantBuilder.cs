using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Phoenix Ascendant: the bird and her train, the nest, the egg in its five staves, one feather, the night she lights up.</summary>
        private static UdonSharpBehaviour BuildPhoenixAscendant(Transform root, SpellFilm s)
        {
            var world = Child(root, "World", Vector3.zero);
            var nest = Puppet(world, s, "Nest", 2994);
            var bird = Puppet(world, s, "Phoenix");
            var p = UdonSharpUndo.AddComponent<PhoenixAscendant>(root.gameObject);
            p.world = world.gameObject;
            p.she = bird; p.bird = Acts(bird, s); p.face = Joint(bird, "Eye"); p.tipL = Joint(bird, "TipL"); p.tipR = Joint(bird, "TipR");
            p.tails = new Transform[5];
            for (int i = 0; i < 5; i++) p.tails[i] = Joint(bird, "Train" + i + "c");
            p.nestAll = nest; p.ash = Joint(nest, "Ash"); p.nest = Joint(nest, "Nest"); p.egg = Joint(nest, "Egg"); p.yolk = Joint(nest, "Yolk");
            p.shells = Joints(nest, "Shell", 5); p.trees = Joints(nest, "Tree", 6);
            p.plume = Thing(world, s, "Feather");
            p.night = Night(world, s);
            Color rose = Hue("#ff3a1c"), gold = Hue("#ffb42c"), light = Hue("#fff3b4");
            p.pillar = Fx(world, "Pillar", new Vector3(0f, 0.3f, 0f), "flame size .5 1.1 grow .3 life .5 1 speed .5 2 up 4.6 waver .2 rate 150 ball .45 solid .55 most 300", rose, light);
            p.flareL = Fx(p.tipL, "FlareL", Vector3.zero, "flame size .16 .36 grow .2 life .35 .7 speed .1 .3 up .5 rate 36 ball .22 solid .55", rose, gold);
            p.flareR = Fx(p.tipR, "FlareR", Vector3.zero, "flame size .16 .36 grow .2 life .35 .7 speed .1 .3 up .5 rate 36 ball .22 solid .55", rose, gold);
            p.train = Fx(world, "Train", Vector3.zero, "ember size .08 .18 grow .3 life .7 1.5 speed .1 .6 up .2 waver .6 rate 60 ball .8 solid .4 most 200", gold, light);
            p.embers = Fx(world, "Embers", Vector3.zero, "ember size .08 .22 grow .3 life .8 1.8 speed .8 3.6 up .8 waver 1 ball .3 solid .45 most 320", rose, light);
            p.notes = Fx(p.face, "Notes", new Vector3(0f, 0f, 0.3f), "note size .16 .3 life 1 1.8 speed .4 1.1 up .5 waver .7 rate 8 ball .12 solid .7", gold, light);
            p.petals = Fx(world, "Petals", Vector3.zero, "feather size .14 .3 life 1.4 2.6 speed .4 1.6 up -.35 waver .8 spin 90 rate 16 ball 1.2 solid 1 most 90", Hue("#e8402a"), Hue("#ffc450"));
            p.bloom = Fx(world, "Bloom", Vector3.zero, "flame size .55 1.3 grow .4 life .4 .95 speed 1.4 4.4 up 1 ball .25 solid .6 most 320", rose, light);
            p.motes = Fx(world, "Motes", Vector3.zero, "spark size .14 .34 life .4 .9 speed .2 1.4 ball .25 solid .3 most 260", gold, Color.white);
            p.smoulder = Fx(p.nest, "Smoulder", new Vector3(0f, 0.25f, 0f), "smoke size .3 .6 grow 2.2 life 1.2 2.2 speed .1 .4 up .7 waver .3 spin 20 rate 8 ball .6 solid .8 alpha .35", Hue("#6b6068"), Hue("#a89c9c"));
            p.sings = Speaker(world);
            p.song1 = Heard(s, "Song"); p.song2 = Heard(s, "Song2"); p.song3 = Heard(s, "Song3"); p.crack = Heard(s, "Crack"); p.pillarSound = Heard(s, "Pillar"); p.sweep = Heard(s, "Sweep"); p.bloomSound = Heard(s, "Bloom"); p.fades = Heard(s, "Embers");
            world.gameObject.SetActive(false);
            s.star = bird; s.pose = "Sing"; s.moment = 0.74f; s.turn = 24f;
            return p;
        }
    }
}
