using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Stone Basilisk: the garden and what's in it, the sculptor, his glasses, two pigeons (three, by the end), and a plinth to put somebody on.</summary>
        private static UdonSharpBehaviour BuildStoneBasilisk(Transform root, SpellFilm s)
        {
            var lawn = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<StoneBasilisk>(root.gameObject);
            b.world = lawn.gameObject;
            b.garden = Puppet(lawn, s, "Garden", 2994); b.hedges = Joints(b.garden, "Hedge", 5); b.works = Joints(b.garden, "Work", 4); b.plinth = Joint(b.garden, "Plinth");
            b.artist = Puppet(lawn, s, "Basilisk"); b.acts = Acts(b.artist, s); b.head = Joint(b.artist, "Head"); b.handR = Joint(b.artist, "HandR"); b.duster = Joint(b.artist, "Duster");
            b.shades = Thing(lawn, s, "Shades", "Shades"); b.beam = Thing(lawn, s, "Beam", "Beam");
            b.birdA = new Transform[4]; b.birdB = new Transform[4]; for (int i = 0; i < 2; i++) { var p = Puppet(lawn, s, "Pigeon"); p.name = "Pigeon" + i; var q = i == 0 ? b.birdA : b.birdB; q[0] = p; q[1] = Joint(p, "Neck"); q[2] = Joint(p, "WingL"); q[3] = Joint(p, "WingR"); }
            b.stoneBird = Puppet(lawn, s, "Statue");
            b.cast = Puppet(lawn, s, "Cast"); b.base_ = Joint(b.cast, "Base"); b.plates = Joints(b.cast, "Plate", StoneBasilisk.PLATES);
            Color chalk = Hue("#dcdade"), pale = Hue("#ffffff"), green = Hue("#d6ff7a"), rose = Hue("#ffc4e0");
            b.lint = Fx(lawn, "Lint", Vector3.zero, "dot size .015 .035 life .6 1.1 speed .1 .4 up .05 waver .3 ball .08 solid .8 alpha .8 most 40", pale, rose);
            b.dust = Fx(lawn, "Dust", Vector3.zero, "smoke size .22 .55 grow 1.9 life .5 1.1 speed .3 1.0 up .2 spin 35 ball .12 solid .92 alpha .7 most 100", chalk, pale);
            b.chips = Fx(lawn, "Chips", Vector3.zero, "crumb size .04 .11 life .5 .9 speed 1 2.6 gravity .9 spin 240 ball .2 solid 1 most 60", chalk, Hue("#a9a7b2"));
            b.glints = Fx(lawn, "Glints", Vector3.zero, "star size .05 .11 life .25 .5 speed .2 .7 spin 90 ball .05 solid .8 most 24", pale, green);
            b.feathers = Fx(lawn, "Feathers", Vector3.zero, "feather size .08 .14 life .8 1.4 speed .3 1.0 gravity .12 waver .4 spin 140 ball .08 solid .95 most 12", Hue("#98a0b8"), pale);
            b.flash = Fx(lawn, "Flash", Vector3.zero, "ray size .9 1.6 life .18 .32 speed 0 .05 spin 60 ball .02 solid .4 alpha .8 most 8", green, pale);
            b.fx = Speaker(lawn); b.air = Speaker(lawn);
            b.whistle = Heard(s, "Whistle"); b.dusting = Heard(s, "Dusting"); b.turn = Heard(s, "Turn"); b.hmm = Heard(s, "Hmm"); b.aha = Heard(s, "Aha"); b.gleam = Heard(s, "Gleam"); b.zap = Heard(s, "Zap"); b.clonk = Heard(s, "Clonk"); b.flap = Heard(s, "Flap"); b.whip = Heard(s, "Whip"); b.gaze = Heard(s, "Gaze"); b.sets = Heard(s, "Set"); b.done = Heard(s, "Done"); b.coo = Heard(s, "Coo"); b.drops = Heard(s, "Drop"); b.ting = Heard(s, "Ting"); b.sigh = Heard(s, "Sigh");
            lawn.gameObject.SetActive(false);
            s.star = b.artist; s.pose = "Gaze"; s.moment = 0.4f; s.turn = 34f;
            return b;
        }
    }
}
