using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Shade Siphon: the belfry with the sitting room in the top of it, the old gentleman, his things, and the shadow he's going to drink.</summary>
        private static UdonSharpBehaviour BuildShadeSiphon(Transform root, SpellFilm s)
        {
            var loft = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<ShadeSiphon>(root.gameObject);
            b.world = loft.gameObject;
            b.belfry = Puppet(loft, s, "Belfry", 2994); b.bell = Joint(b.belfry, "Bell"); b.clapper = Joint(b.belfry, "Clapper");
            b.bat = Puppet(loft, s, "Bat"); b.sits = Acts(b.bat, s); b.head = Joint(b.bat, "Head"); b.handL = Joint(b.bat, "HandL"); b.handR = Joint(b.bat, "HandR");
            b.straw = Thing(loft, s, "Straw", "Straw"); b.glass = Puppet(loft, s, "Glass"); b.drink = Joint(b.glass, "Drink"); b.cup = Thing(loft, s, "Cup", "Cup"); b.book = Thing(loft, s, "Book", "Book");
            b.shade = Puppet(loft, s, "Shadow", 2994); b.nob = Joint(b.shade, "Nob"); b.armL = Joint(b.shade, "ArmL"); b.armR = Joint(b.shade, "ArmR"); b.eyeL = Joint(b.shade, "EyeL"); b.eyeR = Joint(b.shade, "EyeR");
            b.gulps = new Transform[7]; for (int i = 0; i < 7; i++) b.gulps[i] = Thing(loft, s, "Gulp", "Gulp" + i);
            b.night = Night(loft, s);
            Color ink = Hue("#3a1f5c"), plum = Hue("#8a5cc0"), pale = Hue("#d8c8f0");
            b.tea = Fx(loft, "Tea", Vector3.zero, "drop size .04 .08 life .7 .8 speed 0 .2 gravity 1.2 ball .02 solid .95 most 60", Hue("#8a5228"), Hue("#c08448"));
            b.motes = Fx(loft, "Motes", Vector3.zero, "dot size .015 .035 life 2 3.4 speed 0 .1 up -.03 waver .3 ball .4 solid .3 most 40", Hue("#ffdca0"), Hue("#e8b878"));
            b.wisps = Fx(loft, "Wisps", Vector3.zero, "wisp size .20 .45 life .4 .8 speed .2 .8 up .2 spin 60 ball .3 solid .7 alpha .8 most 60", ink, plum);
            b.splash = Fx(loft, "Splash", Vector3.zero, "drop size .06 .16 life .3 .7 speed 1 3 gravity 1 ball .1 solid .95 most 60", ink, plum);
            b.hiccup = Fx(loft, "Hiccup", Vector3.zero, "ghost size .16 .18 life 1.2 1.3 speed .2 .3 up -.35 waver .5 ball .01 solid .9 most 4", plum, pale);
            b.fx = Speaker(loft); b.air = Speaker(loft);
            b.room = Heard(s, "Room"); b.page = Heard(s, "Page"); b.turns = Heard(s, "Turn"); b.spill = Heard(s, "Spill"); b.hmph = Heard(s, "Hmph"); b.aha = Heard(s, "Aha"); b.telescopes = Heard(s, "Out"); b.poke = Heard(s, "Poke"); b.slurp = Heard(s, "Slurp"); b.pop = Heard(s, "Pop"); b.gulp = Heard(s, "Drink"); b.hic = Heard(s, "Hic"); b.click = Heard(s, "Click"); b.tolls = Heard(s, "Bell");
            loft.gameObject.SetActive(false);
            s.star = b.bat; s.pose = "Read"; s.moment = 0.2f; s.turn = 24f;
            return b;
        }
    }
}
