using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Titan of Legends: a terrace a long way up, the titan, the dormouse, the table, and twelve pieces, which are bigger than they look.</summary>
        private static UdonSharpBehaviour BuildTitanOfLegends(Transform root, SpellFilm s)
        {
            var summit = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<TitanOfLegends>(root.gameObject);
            b.world = summit.gameObject;
            b.terrace = Puppet(summit, s, "Terrace", 2994); b.columns = Joints(b.terrace, "Column", 4); b.legs = Joints(b.terrace, "Leg", 2); b.braziers = Joints(b.terrace, "Brazier", 2);
            b.titan = Puppet(summit, s, "Titan"); b.broods = Acts(b.titan, s); b.head = Joint(b.titan, "Head"); b.handR = Joint(b.titan, "HandR");
            b.dormouse = Puppet(summit, s, "Dormouse"); b.schemes = Acts(b.dormouse, s);
            b.table = Thing(summit, s, "Table", "Table"); b.pieces = Puppet(summit, s, "Pieces"); b.piece = Joints(b.pieces, "Piece", TitanOfLegends.PIECES);
            Color chalk = Hue("#e8e0dc"), pale = Hue("#ffffff"), gold = Hue("#ffd45c"), hot = Hue("#ff9a4a");
            b.dust = Fx(summit, "Dust", Vector3.zero, "smoke size .4 .9 grow 2.1 life .6 1.3 speed .5 1.7 up .2 spin 35 ball .25 solid .92 alpha .7 most 140", chalk, pale);
            b.grit = Fx(summit, "Grit", Vector3.zero, "crumb size .015 .04 life .3 .6 speed .4 1.1 gravity .8 spin 200 ball .04 solid 1 most 30", chalk, Hue("#b8aeb0"));
            b.steam = Fx(summit, "Steam", Vector3.zero, "steam size .16 .34 grow 2.2 life .4 .8 speed 1.2 2.4 spin 30 cone .04 10 solid .9 alpha .85 most 40", pale, chalk);
            b.embers = Fx(summit, "Embers", Vector3.zero, "ember size .04 .09 life .7 1.4 speed .2 .7 up .6 waver .4 spin 60 ball .10 solid .5 most 30", gold, hot);
            b.chips = Fx(summit, "Chips", Vector3.zero, "crumb size .06 .16 life .6 1.1 speed 1.6 3.8 gravity .9 spin 240 ball .15 solid 1 most 90", chalk, Hue("#9d929c"));
            b.sweat = Fx(summit, "Sweat", Vector3.zero, "drop size .06 .10 life .4 .7 speed .5 1.1 gravity .5 ball .05 solid .9 most 8", Hue("#bfe6ff"), pale);
            b.bangs = Fx(summit, "Bangs", Vector3.zero, "bang size .34 .42 life .5 .7 speed .1 .2 up .3 ball .02 solid .95 most 3", gold, pale);
            b.fx = Speaker(summit); b.air = Speaker(summit);
            b.wind = Heard(s, "Wind"); b.rise = Heard(s, "Rise"); b.tap = Heard(s, "Tap"); b.hmm = Heard(s, "Hmm"); b.tok = Heard(s, "Tok"); b.ha = Heard(s, "Ha"); b.scoot = Heard(s, "Scoot"); b.tk = Heard(s, "Tk"); b.squeak = Heard(s, "Squeak"); b.what = Heard(s, "What"); b.tremble = Heard(s, "Tremble"); b.flip = Heard(s, "Flip"); b.over = Heard(s, "Over"); b.crash = Heard(s, "Crash"); b.fall = Heard(s, "Fall"); b.pat = Heard(s, "Pat"); b.sigh = Heard(s, "Sigh"); b.drag = Heard(s, "Drag");
            summit.gameObject.SetActive(false);
            s.star = b.titan; s.pose = "Flip"; s.moment = 0.8f; s.turn = 26f;
            return b;
        }
    }
}
