using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Second Wind: a corner of a ring, the kangaroo in it and the joey in him (what they've got hidden was modelled beside them, and goes on here), a stool, a bucket with a waist, a towel with five folds, and wind.</summary>
        private static UdonSharpBehaviour BuildSecondWind(Transform root, SpellFilm s)
        {
            var mat = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<SecondWind>(root.gameObject);
            b.world = mat.gameObject;
            b.ring = Thing(mat, s, "Ring", "Ring");
            b.roo = Puppet(mat, s, "Roo"); b.coaches = Acts(b.roo, s); b.head = Joint(b.roo, "Head"); b.pawL = Joint(b.roo, "HandL"); b.pawR = Joint(b.roo, "HandR"); b.joey = Joint(b.roo, "Joey"); Joint(b.roo, "Shut").localPosition = Joint(b.roo, "ShutAt").localPosition; Joint(b.roo, "Card").localPosition = Joint(b.roo, "CardAt").localPosition;
            b.stool = Thing(mat, s, "Stool", "Stool"); b.bucket = Puppet(mat, s, "Bucket"); b.waist = Joint(b.bucket, "Waist"); b.towel = Puppet(mat, s, "Towel"); b.folds = Joints(b.towel, "T", 5);
            b.airs = new Transform[SecondWind.AIRS]; for (int i = 0; i < SecondWind.AIRS; i++) b.airs[i] = Thing(mat, s, "Breeze", "Breeze " + i); b.whirl = Thing(mat, s, "Whirl", "Whirl"); b.whirl2 = Thing(mat, s, "Whirl", "Whirl 2");
            Color white = Color.white, mint = Hue("#b8ffdc"), green = Hue("#7be08a"), leaf = Hue("#58c46a"), pink = Hue("#ff8ab0"), gold = Hue("#ffe69a"), dust = Hue("#f0f2f6"), tin = Hue("#aab6c8");
            b.puffs = Fx(mat, "Puffs", Vector3.zero, "smoke size .25 .5 grow 1.8 life .35 .7 speed .3 1.0 up .2 spin 40 ball .12 solid .9 alpha .7 most 40", white, dust);
            b.lines = Fx(mat, "Lines", Vector3.zero, "dot size .03 .06 life .35 .6 speed 3.5 6 stretch 4 cone .45 8 solid .8 alpha .8 most 70", white, mint);
            b.leaves = Fx(mat, "Leaves", Vector3.zero, "leaf size .08 .17 life .7 1.3 speed .4 1.4 up .3 waver .6 spin 160 ball .4 solid 1 most 60", green, leaf);
            b.hearts = Fx(mat, "Hearts", Vector3.zero, "heart size .10 .24 life .9 1.5 speed .5 1.5 up .5 waver .4 ball .4 solid 1 most 40", pink, white);
            b.motes = Fx(mat, "Motes", Vector3.zero, "star size .05 .14 life .5 1.0 speed .1 .4 up .5 spin 90 ball .10 solid .8 most 80", gold, mint);
            b.chips = Fx(mat, "Chips", Vector3.zero, "spark size .06 .14 life .2 .4 speed 1.2 2.6 gravity .6 spin 120 ball .08 solid .7 most 20", white, tin);
            b.fx = Speaker(mat); b.voice = Speaker(mat);
            b.up = Heard(s, "Up"); b.bell = Heard(s, "Bell"); b.hop = Heard(s, "Hop"); b.sets = Heard(s, "Stool"); b.peep = Heard(s, "Peep"); b.talk = Heard(s, "Talk"); b.jab = Heard(s, "Jab"); b.crunch = Heard(s, "Crunch"); b.clang = Heard(s, "Clang"); b.pull = Heard(s, "Pull"); b.flap = Heard(s, "Flap"); b.whoosh = Heard(s, "Whoosh"); b.gale = Heard(s, "Gale"); b.fresh = Heard(s, "Fresh"); b.ding = Heard(s, "Ding"); b.card = Heard(s, "Card"); b.phew = Heard(s, "Phew"); b.flump = Heard(s, "Flump");
            mat.gameObject.SetActive(false);
            s.star = b.roo; s.pose = "Talk"; s.moment = 0.42f; s.turn = 20f;
            return b;
        }
    }
}
