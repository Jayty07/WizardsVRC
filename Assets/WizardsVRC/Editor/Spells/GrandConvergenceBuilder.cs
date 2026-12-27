using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Grand Convergence: a stage under the stars, a panda (his eyelids and his supper were modelled beside him, and go on here), poles and plates, seven worlds, and what's behind them when they line up.</summary>
        private static UdonSharpBehaviour BuildGrandConvergence(Transform root, SpellFilm s)
        {
            var show = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<GrandConvergence>(root.gameObject);
            b.world = show.gameObject;
            b.stage = Thing(show, s, "Stage", "Stage"); b.sky = Thing(show, s, "Sky", "Sky");
            b.panda = Puppet(show, s, "Panda"); b.works = Acts(b.panda, s); b.finger = Joint(b.panda, "HandR"); Joint(b.panda, "Shut").localPosition = Joint(b.panda, "ShutAt").localPosition; Joint(b.panda, "Supper").localPosition = Joint(b.panda, "SupperAt").localPosition;
            b.act = Puppet(show, s, "Plates"); b.poles = Joints(b.act, "Pole", GrandConvergence.SEVEN); b.plates = Joints(b.act, "Plate", GrandConvergence.SEVEN);
            b.worlds = Puppet(show, s, "Worlds"); b.globes = Joints(b.worlds, "World", GrandConvergence.SEVEN);
            b.corona = Puppet(show, s, "Corona"); b.rays = Joint(b.corona, "Rays"); b.dish = Thing(show, s, "Dish", "Dish");
            b.night = Night(show, s);
            Color gold = Hue("#ffe08a"), white = Color.white, blue = Hue("#9cc8ff"), rose = Hue("#ff9ac8"), orange = Hue("#ff9a4a"), violet = Hue("#8a7af0");
            b.puffs = Fx(show, "Puffs", Vector3.zero, "smoke size .14 .30 grow 1.8 life .3 .6 speed .2 .7 up .2 spin 40 ball .06 solid .9 alpha .8 most 40", white, blue);
            b.stars = Fx(show, "Stars", Vector3.zero, "star size .12 .32 life .5 1.1 speed 2.0 5.2 gravity .4 spin 150 ball .3 solid .9 most 140", gold, rose);
            b.rings = Fx(show, "Rings", Vector3.zero, "halo size 1.1 1.7 grow 2.8 life .4 .6 speed 0 .04 ball .05 solid .5 alpha .9 most 20", white, blue);
            b.sparks = Fx(show, "Sparks", Vector3.zero, "star size .04 .10 life .3 .6 speed .3 1.0 spin 110 ball .10 solid .7 most 60", white, gold);
            b.trails = Fx(show, "Trails", Vector3.zero, "flame size .3 .7 life .3 .7 speed .1 .6 up .6 spin 40 ball .25 solid .5 alpha .9 most 120", gold, orange);
            b.dust = Fx(show, "Dust", Vector3.zero, "smoke size .5 1.1 grow 1.8 life .6 1.2 speed .5 1.5 up .3 spin 40 ball .3 solid .9 alpha .6 most 60", violet, blue);
            b.fx = Speaker(show); b.song = Speaker(show);
            b.opens = Heard(s, "Open"); b.clap = Heard(s, "Clap"); b.busy = Heard(s, "Busy"); b.wobble = Heard(s, "Wobble"); b.pop = Heard(s, "Pop"); b.floats = Heard(s, "Float"); b.hum = Heard(s, "Hum"); b.flash = Heard(s, "Flash"); b.fall = Heard(s, "Fall"); b.crash = Heard(s, "Crash"); b.thud = Heard(s, "Thud"); b.whirr = Heard(s, "Whirr"); b.caught = Heard(s, "Caught"); b.munch = Heard(s, "Munch"); b.mm = Heard(s, "Mm");
            b.notes = new AudioClip[GrandConvergence.SEVEN]; b.lines = new AudioClip[GrandConvergence.SEVEN]; for (int i = 0; i < GrandConvergence.SEVEN; i++) { b.notes[i] = Heard(s, "Plate" + i); b.lines[i] = Heard(s, "Line" + i); }
            show.gameObject.SetActive(false);
            s.star = b.panda; s.pose = "Conduct"; s.moment = 0.3f; s.turn = 16f;
            return b;
        }
    }
}
