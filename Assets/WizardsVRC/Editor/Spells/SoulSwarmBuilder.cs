using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Soul Swarm: the hill, its fold, the shepherd, and fourteen of what he looks after. The first has the bell.</summary>
        private static UdonSharpBehaviour BuildSoulSwarm(Transform root, SpellFilm s)
        {
            var moor = Child(root, "World", Vector3.zero);
            var w = UdonSharpUndo.AddComponent<SoulSwarm>(root.gameObject);
            w.world = moor.gameObject;
            w.fold = Puppet(moor, s, "Fold", 2994); w.stile = Joint(w.fold, "Stile"); w.tomb = Joint(w.fold, "Tomb"); w.tree = Joint(w.fold, "Tree"); w.graves = Joints(w.fold, "Grave", 13); w.chalk = Joints(w.fold, "Mark", 10);
            w.wolf = Puppet(moor, s, "Wolf"); w.counts = Acts(w.wolf, s); w.head = Joint(w.wolf, "Head"); w.lantern = Joint(w.wolf, "Lantern");
            w.flock = new Transform[SoulSwarm.FLOCK]; w.faces = new Transform[SoulSwarm.FLOCK];
            for (int i = 0; i < SoulSwarm.FLOCK; i++) { w.flock[i] = Puppet(moor, s, i == 0 ? "Ringer" : "Lamb"); w.faces[i] = Joint(w.flock[i], "Face"); }
            w.bell = Joint(w.flock[0], "Bell");
            w.night = Night(moor, s);
            Color cold = Hue("#8affd8"), white = Hue("#f0fffa"), haze = Hue("#9fb0cc");
            w.mist = Fx(moor, "Mist", Vector3.zero, "smoke size .5 1.2 grow 1.8 life 1.4 2.6 speed .05 .3 up .05 waver .2 spin 14 ball .3 solid .5 alpha .28 most 50", haze, Hue("#5f6c8c"));
            w.wool = Fx(moor, "Wool", Vector3.zero, "smoke size .10 .24 grow 1.8 life .4 .9 speed .2 1 up .1 waver .3 spin 40 ball .15 solid .8 alpha .85 most 130", white, cold);
            w.souls = Fx(moor, "Souls", Vector3.zero, "wisp size .20 .42 life .6 1.1 speed .4 1.2 up .9 waver .5 spin 40 ball .3 solid .5 most 70", cold, white);
            w.zeds = Fx(moor, "Zeds", Vector3.zero, "zzz size .16 .28 life 1.1 1.7 speed .1 .3 up .35 waver .4 ball .06 solid .95 most 8", Color.white, cold);
            w.bangs = Fx(moor, "Bangs", Vector3.zero, "bang size .22 .34 life .3 .55 speed .1 .4 up .4 ball .06 solid .95 most 8", Hue("#ffd45c"), Color.white);
            w.lights = Fx(moor, "Lights", Vector3.zero, "spark size .08 .20 life .4 .8 speed .4 1.6 spin 90 ball .06 solid .4 most 50", cold, Color.white);
            w.fx = Speaker(moor); w.air = Speaker(moor);
            w.hill = Heard(s, "Hill"); w.over = Heard(s, "Over"); w.baa = Heard(s, "Baa"); w.rings = Heard(s, "Bell"); w.snore = Heard(s, "Snore"); w.wakes = Heard(s, "Wake"); w.howl = Heard(s, "Howl"); w.swarm = Heard(s, "Swarm"); w.graze = Heard(s, "Graze"); w.fat = Heard(s, "Fat"); w.pop = Heard(s, "Pop");
            moor.gameObject.SetActive(false);
            s.star = w.wolf; s.pose = "Count"; s.moment = 0.42f; s.turn = 22f;
            return w;
        }
    }
}
