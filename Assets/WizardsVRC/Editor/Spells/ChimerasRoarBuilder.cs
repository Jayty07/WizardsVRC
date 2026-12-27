using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Chimera's Roar: the crag and its sign, all three of them, a boulder for everybody, and the noise itself: round (the lion's) and not (the goat's).</summary>
        private static UdonSharpBehaviour BuildChimerasRoar(Transform root, SpellFilm s)
        {
            var peak = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<ChimerasRoar>(root.gameObject);
            b.world = peak.gameObject;
            b.crag = Puppet(peak, s, "Crag", 2994); b.stones = Joints(b.crag, "Stone", 6); b.board = Joint(b.crag, "Board");
            b.bite = Joint(b.crag, "Bite");
            b.beast = Puppet(peak, s, "Chimera"); b.sings = Acts(b.beast, s); b.lion = Joint(b.beast, "Head"); b.jaw = Joint(b.beast, "Jaw"); b.goat = Joint(b.beast, "GHead"); b.bleats = Joint(b.beast, "GJaw"); b.snake = Joint(b.beast, "SHead");
            b.boulders = new Transform[ChimerasRoar.MOST]; for (int i = 0; i < ChimerasRoar.MOST; i++) b.boulders[i] = Thing(peak, s, "Boulder", "Boulder" + i);
            b.rounds = new Transform[4]; for (int i = 0; i < 4; i++) b.rounds[i] = Thing(peak, s, "Round", "Round" + i);
            b.jags = new Transform[ChimerasRoar.JAGS]; for (int i = 0; i < ChimerasRoar.JAGS; i++) b.jags[i] = Thing(peak, s, "Jag", "Jag" + i);
            Color clay = Hue("#d9a27c"), pale = Hue("#f6dcc0"), wood = Hue("#e0c08c"), hot = Hue("#ff9a5c");
            b.dust = Fx(peak, "Dust", Vector3.zero, "smoke size .32 .75 grow 2 life .6 1.2 speed .5 1.6 up .2 spin 35 ball .2 solid .92 alpha .7 most 120", clay, pale);
            b.chips = Fx(peak, "Chips", Vector3.zero, "crumb size .05 .13 life .5 .9 speed 1.4 3 gravity .8 spin 260 ball .08 solid 1 most 60", wood, clay);
            b.notes = Fx(peak, "Notes", Vector3.zero, "note size .20 .28 life .5 .8 speed .1 .3 up .5 spin 20 ball .02 solid .95 most 6", Color.white, pale);
            b.grit = Fx(peak, "Grit", Vector3.zero, "crumb size .04 .10 life .6 1.1 speed .2 .9 gravity .9 spin 200 ball .35 solid 1 most 90", clay, Hue("#9c5f48"));
            b.spit = Fx(peak, "Spit", Vector3.zero, "drop size .03 .08 life .3 .6 speed 2 4.5 gravity .5 cone .05 22 solid .9 most 40", Color.white, Hue("#cfeaff"));
            b.bangs = Fx(peak, "Bangs", Vector3.zero, "ring size .8 1.4 grow 2 life .2 .32 speed 0 .05 ball .02 solid .7 most 8", Color.white, hot);
            b.fx = Speaker(peak); b.air = Speaker(peak);
            b.land = Heard(s, "Land"); b.crunch = Heard(s, "Crunch"); b.chew = Heard(s, "Chew"); b.ahem = Heard(s, "Ahem"); b.roar = Heard(s, "Roar"); b.hiss = Heard(s, "Hiss"); b.gulp = Heard(s, "Gulp"); b.meh = Heard(s, "Meh"); b.slap = Heard(s, "Slap"); b.inhale = Heard(s, "Inhale"); b.scream = Heard(s, "Scream"); b.echo = Heard(s, "Echo"); b.rumble = Heard(s, "Rumble"); b.crash = Heard(s, "Crash"); b.wind = Heard(s, "Wind");
            peak.gameObject.SetActive(false);
            s.star = b.beast; s.pose = "Scream"; s.moment = 0.3f; s.turn = 22f;
            return b;
        }
    }
}
