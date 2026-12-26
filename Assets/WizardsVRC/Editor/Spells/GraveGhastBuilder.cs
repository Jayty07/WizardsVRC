using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Grave Ghast: the churchyard, eight mourners and what they're carrying, what's in it, and its handwriting.</summary>
        private static UdonSharpBehaviour BuildGraveGhast(Transform root, SpellFilm s)
        {
            var plot = Child(root, "World", Vector3.zero);
            var g = UdonSharpUndo.AddComponent<GraveGhast>(root.gameObject);
            g.world = plot.gameObject;
            g.yard = Puppet(plot, s, "Yard", 2994); g.stone = Joint(g.yard, "Stone"); g.gateL = Joint(g.yard, "GateL"); g.gateR = Joint(g.yard, "GateR"); g.tree = Joint(g.yard, "Tree"); g.slabs = Joints(g.yard, "Slab", 6);
            g.coffin = Puppet(plot, s, "Coffin"); g.lid = Joint(g.coffin, "Lid");
            g.mourners = new Transform[8]; g.dances = new Animator[8]; g.hands = new Transform[16];
            for (int i = 0; i < 8; i++) { var m = Puppet(plot, s, "Mourner"); g.mourners[i] = m; g.dances[i] = Acts(m, s); g.hands[i * 2] = Joint(m, "HandL"); g.hands[i * 2 + 1] = Joint(m, "HandR"); }
            g.ghast = Puppet(plot, s, "Ghast"); g.haunts = Acts(g.ghast, s); g.claws = Thing(plot, s, "Claws", "Claws");
            g.night = Night(plot, s);
            Color cold = Hue("#86ffd8"), mist = Hue("#a8b4d0"), plum = Hue("#c060c8");
            g.fog = Fx(plot, "Fog", Vector3.zero, "smoke size .5 1.2 grow 1.8 life 1.4 2.6 speed .05 .3 up .05 waver .2 spin 14 ball .3 solid .5 alpha .30 most 60", mist, Hue("#6a7494"));
            g.wisps = Fx(plot, "Wisps", Vector3.zero, "wisp size .22 .5 life .5 1 speed .1 .5 up .3 waver .4 spin 50 ball .2 solid .6 alpha .7 most 70", cold, mist);
            g.stream = Fx(plot, "Stream", Vector3.zero, "wisp size .18 .36 life .18 .32 speed 0 .1 spin 90 ball .05 solid .5 most 70", Color.white, cold);
            g.notes = Fx(plot, "Notes", Vector3.zero, "note size .12 .20 life .9 1.4 speed .2 .5 up .6 waver .5 ball .2 solid .95 most 24", plum, Hue("#ffd45c"));
            g.bangs = Fx(plot, "Bangs", Vector3.zero, "bang size .2 .34 life .3 .5 speed .6 1.4 spin 30 ball .2 solid .95 most 8", Hue("#ffd45c"), Color.white);
            g.sparks = Fx(plot, "Sparks", Vector3.zero, "spark size .10 .26 life .25 .55 speed 1.6 4.2 spin 120 ball .15 solid .6 most 50", Color.white, cold);
            g.fx = Speaker(plot); g.air = Speaker(plot);
            g.gate = Heard(s, "Gate"); g.band = Heard(s, "Band"); g.march = Heard(s, "March"); g.knock = Heard(s, "Knock"); g.lids = Heard(s, "Lid"); g.moan = Heard(s, "Moan"); g.glide = Heard(s, "Glide"); g.swipe = Heard(s, "Swipe"); g.drain = Heard(s, "Drain"); g.squeak = Heard(s, "Squeak");
            plot.gameObject.SetActive(false);
            s.star = g.ghast; s.pose = "Rise"; s.moment = 0.78f; s.turn = 20f;
            return g;
        }
    }
}
