using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Requiem of Ash: what's left of the hall, all of the organ, the organist and his thread; and pipes and a stave for each it's for.</summary>
        private static UdonSharpBehaviour BuildRequiemOfAsh(Transform root, SpellFilm s)
        {
            var hall = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<RequiemOfAsh>(root.gameObject);
            b.world = hall.gameObject;
            b.hall = Puppet(hall, s, "Hall", 2994);
            b.organ = Puppet(hall, s, "Organ", 2994); b.pipes = Joints(b.organ, "Pipe", 9); b.stops = Joints(b.organ, "Stop", 16); b.key = Joint(b.organ, "Key"); b.flameL = Joint(b.organ, "FlameL"); b.flameR = Joint(b.organ, "FlameR");
            b.stopAt = new Vector3[16]; for (int j = 0; j < 16; j++) b.stopAt[j] = b.stops[j].localPosition;
            b.player = Puppet(hall, s, "Organist"); b.hands = Acts(b.player, s); b.head = Joint(b.player, "Head"); b.grip = Joint(b.player, "HandR0"); b.cup = Joint(b.player, "Cup");
            b.thread = Thing(hall, s, "Thread", "Thread");
            int most = RequiemOfAsh.MOST, each = RequiemOfAsh.REEDS; b.rings = new Transform[most]; b.cracks = new Transform[most]; b.drifts = new Transform[most]; b.staves = new Transform[most]; b.reeds = new Transform[most * each];
            for (int i = 0; i < most; i++) { b.rings[i] = Puppet(hall, s, "Reeds"); b.rings[i].name = "Reeds" + i; b.cracks[i] = Joint(b.rings[i], "Crack"); b.drifts[i] = Joint(b.rings[i], "Drift"); var up = Joints(b.rings[i], "Reed", each); for (int k = 0; k < each; k++) b.reeds[i * each + k] = up[k]; b.staves[i] = Thing(hall, s, "Stave", "Stave" + i); }
            b.night = Night(hall, s);
            Color grey = Hue("#a8a2b0"), pale = Hue("#dcd8e4"), gold = Hue("#ffd884"), plum = Hue("#c08cff"), coal = Hue("#ff8a3c");
            b.ash = Fx(hall, "Ash", Vector3.zero, "smoke size .5 1.1 grow 1.8 life .8 1.5 speed .3 1.1 up .25 waver .3 spin 40 ball .2 solid .9 alpha .62 most 170", grey, pale);
            b.flakes = Fx(hall, "Flakes", Vector3.zero, "petal size .03 .07 life 3 4.5 speed .1 .3 gravity .035 waver .4 spin 120 ball .5 solid .95 most 40", pale, grey);
            b.puffs = Fx(hall, "Puffs", Vector3.zero, "smoke size .16 .34 grow 2.4 life .5 1.0 speed .5 1.3 up .7 spin 40 cone .04 10 solid .85 alpha .6 most 150", pale, grey);
            b.puffs.transform.rotation = Quaternion.LookRotation(Vector3.up);
            b.notes = Fx(hall, "Notes", Vector3.zero, "note size .16 .26 life .4 .75 speed .1 .4 up .3 spin 30 ball .05 solid .9 most 70", gold, plum);
            b.rays = Fx(hall, "Rays", Vector3.zero, "ray size 1.8 2.8 life .5 .9 speed 0 .05 spin 20 ball .05 solid .3 alpha .4 most 8", plum, gold);
            b.glints = Fx(hall, "Glints", Vector3.zero, "spark size .06 .14 life .2 .35 speed .5 1.4 spin 120 ball .02 solid .6 most 40", Color.white, gold);
            b.embers = Fx(hall, "Embers", Vector3.zero, "ember size .05 .12 life .7 1.4 speed .8 2.4 up .5 waver .5 spin 90 ball .25 solid .5 most 80", coal, gold);
            b.fx = Speaker(hall); b.air = Speaker(hall);
            b.rise = Heard(s, "Rise"); b.lift = Heard(s, "Lift"); b.ding = Heard(s, "Ding"); b.sit = Heard(s, "Sit"); b.crack = Heard(s, "Crack"); b.plink = Heard(s, "Plink"); b.stop = Heard(s, "Stop"); b.slurp = Heard(s, "Slurp"); b.play = Heard(s, "Play"); b.chord = Heard(s, "Chord"); b.wave = Heard(s, "Wave"); b.comes = Heard(s, "Reeds"); b.blast = Heard(s, "Blast"); b.drain = Heard(s, "Drain"); b.toll = Heard(s, "Toll"); b.sweep = Heard(s, "Sweep"); b.crumble = Heard(s, "Crumble");
            hall.gameObject.SetActive(false);
            s.star = b.player; s.pose = "Hold"; s.moment = 0.5f; s.turn = 24f;
            return b;
        }
    }
}
