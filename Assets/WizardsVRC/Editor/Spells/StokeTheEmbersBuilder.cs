using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Stoke the Embers: the toad, his cellar in its pieces, one coal; the furnace's breath and his own, and what goes off at the end.</summary>
        private static UdonSharpBehaviour BuildStokeTheEmbers(Transform root, SpellFilm s)
        {
            var c = UdonSharpUndo.AddComponent<StokeTheEmbers>(root.gameObject);
            var all = Child(root, "Cellar and toad", Vector3.zero);
            c.cellarAndToad = all.gameObject;
            c.cellar = Puppet(all, s, "Cellar", 2994);
            c.plates = Joints(c.cellar, "Plate", 20);
            c.rim = Joint(c.cellar, "Rim"); c.lid = Joint(c.cellar, "Lid"); c.boiler = Joint(c.cellar, "Boiler"); c.door = Joint(c.cellar, "Door"); c.fire = Joint(c.cellar, "Fire");
            c.needle = Joint(c.cellar, "Needle"); c.valve = Joint(c.cellar, "Valve"); c.pipes = Joint(c.cellar, "Pipes"); c.heap = Joint(c.cellar, "Heap");
            c.toad = Puppet(all, s, "Stoker");
            c.moves = Acts(c.toad, s);
            c.tongue = Joint(c.toad, "Tongue"); c.mouth = Joint(c.toad, "Mouth"); c.face = Joint(c.toad, "Eye");
            c.coal = Thing(all, s, "Ember");
            Color lo = Hue("#ff4206"), hi = Hue("#ffc03c");
            c.furnace = Fx(c.fire, "Furnace", Vector3.zero, "flame size .16 .34 grow .3 life .3 .6 speed .2 .7 up .8 rate 34 ball .14 solid .7", lo, hi);
            c.wall = Fx(all, "Wall", Vector3.zero, "flame size .55 1.25 grow .3 life .4 .85 speed .8 3.4 rate 230 cone .85 16 solid .7 most 420", lo, hi);
            c.wallSmoke = Fx(all, "WallSmoke", Vector3.zero, "smoke size .5 1.0 grow 2 life .7 1.3 speed .2 .8 up 1 spin 30 rate 30 ball .8 solid .85 alpha .5", Hue("#2f2a30"), Hue("#6a5f64"));
            c.spit = Fx(c.mouth, "Spit", Vector3.zero, "flame size .3 .7 grow 1.3 life .25 .5 speed 3 6 rate 110 cone .16 16 solid .65", lo, hi);
            c.spit.transform.localRotation = Quaternion.LookRotation(new Vector3(0f, -0.35f, 1f));
            c.cinders = Fx(all, "Cinders", Vector3.zero, "ember size .05 .12 grow .4 life .4 .9 speed .5 2 gravity .9 ball .06 solid .6", lo, hi);
            c.ring = Fx(all, "Ring", Vector3.zero, "smoke size .14 .22 grow 2.2 life .8 1.1 speed .7 .8 cone .10 8 solid .9 alpha .8", Hue("#57505a"), Hue("#8f8890"));
            c.leak = Fx(c.pipes, "Leak", new Vector3(0.62f, 1.1f, 0.05f), "smoke size .14 .3 grow 2.4 life .5 1 speed .8 1.6 up .3 rate 14 cone .03 12 solid .6 alpha .55", Hue("#d8dce2"), Color.white);
            c.bang = Fx(all, "Bang", Vector3.zero, "flame size .5 1.2 grow .4 life .3 .7 speed 1.2 4.2 up .8 ball .22 solid .65 most 120", lo, hi);
            c.bangEmbers = Fx(all, "BangEmbers", Vector3.zero, "ember size .08 .2 grow .3 life .6 1.4 speed 1.5 6 gravity .7 ball .2 solid .5 most 160", lo, hi);
            c.hear = Speaker(all);
            c.lidDrop = Heard(s, "Lid"); c.croak = Heard(s, "Croak"); c.slurp = Heard(s, "Slurp"); c.pump = Heard(s, "Pump"); c.belch = Heard(s, "Belch"); c.boom = Heard(s, "Bang"); c.hic = Heard(s, "Hic");
            all.gameObject.SetActive(false);
            s.star = c.toad; s.pose = "Feed"; s.moment = 0.93f; s.turn = 26f;
            return c;
        }
    }
}
