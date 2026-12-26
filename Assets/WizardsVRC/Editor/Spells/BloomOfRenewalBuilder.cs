using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Bloom of Renewal: the rose garden, him, her and her bench, the window's light, what comes up in its way, and the great flower.</summary>
        private static UdonSharpBehaviour BuildBloomOfRenewal(Transform root, SpellFilm s)
        {
            var lawn = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<BloomOfRenewal>(root.gameObject);
            b.world = lawn.gameObject;
            b.garden = Puppet(lawn, s, "Garden", 2994); b.floor = Joint(b.garden, "Floor"); b.arch = Joint(b.garden, "Arch"); b.boxes = Joints(b.garden, "Box", 4); b.tubs = Joints(b.garden, "Tub", 2);
            b.cock = Puppet(lawn, s, "Peacock"); b.struts = Acts(b.cock, s); b.tail = Joint(b.cock, "Tail"); b.plumes = Joints(b.cock, "Plume", 15); b.lit = Joints(b.cock, "Lit", 15);
            b.lady = Puppet(lawn, s, "Lady"); b.ladyHead = Joint(b.lady, "LHead"); b.paper = Joint(b.lady, "Paper"); b.quill = Joint(b.lady, "Quill"); b.shanks = new[] { Joint(b.lady, "ShankL"), Joint(b.lady, "ShankR") };
            b.disc = Thing(lawn, s, "Light", "Light"); b.blossom = Puppet(lawn, s, "Blossom"); b.petals = Joints(b.blossom, "P", 16);
            b.posies = new Transform[9]; for (int i = 0; i < 9; i++) b.posies[i] = Thing(lawn, s, "Posy", "Posy" + i);
            Color pink = Hue("#ff9ab4"), blush = Hue("#ffe0d6"), gold = Hue("#ffe08a");
            b.petal = Fx(lawn, "Petals", Vector3.zero, "petal size .07 .15 life 1.1 2.2 speed .4 1.8 gravity .10 waver .8 spin 220 ball .6 solid .95 most 120", pink, blush);
            b.sparkle = Fx(lawn, "Sparkle", Vector3.zero, "spark size .08 .22 life .5 1.1 speed .3 1.6 up .5 spin 90 ball .6 solid .5 most 90", gold, Color.white);
            b.motes = Fx(lawn, "Motes", Vector3.zero, "dot size .02 .05 life 2.4 4 speed 0 .1 up .05 waver .4 rate 14 ball 2.2 solid .3 most 60", Hue("#fff0b8"), blush);
            b.hearts = Fx(lawn, "Hearts", Vector3.zero, "heart size .15 .28 life .9 1.4 speed .2 .6 up .7 waver .5 ball .3 solid .95 most 24", Hue("#ff6f92"), pink);
            b.fluff = Fx(lawn, "Fluff", Vector3.zero, "feather size .10 .20 life 1 1.8 speed .4 1.3 gravity .12 waver .7 spin 160 ball .4 solid .95 most 40", Hue("#3fae86"), Hue("#3f6fd8"));
            b.glints = Fx(lawn, "Glints", Vector3.zero, "star size .08 .22 life .3 .6 speed 0 .2 spin 70 ball .25 solid .6 most 50", Color.white, gold);
            b.fx = Speaker(lawn); b.air = Speaker(lawn);
            b.steps = Heard(s, "Steps"); b.ahem = Heard(s, "Ahem"); b.rustle = Heard(s, "Paper"); b.rattle = Heard(s, "Rattle"); b.opens = Heard(s, "Open"); b.window = Heard(s, "Window"); b.glide = Heard(s, "Glide"); b.bud = Heard(s, "Bud"); b.bloom = Heard(s, "Bloom"); b.shut = Heard(s, "Shut"); b.hm = Heard(s, "Hm"); b.glad = Heard(s, "Glad");
            // (for the card's picture, and whenever nobody's told it otherwise: the window's up)
            for (int i = 0; i < 15; i++) b.plumes[i].localRotation = Quaternion.Euler(0f, 0f, (i - 7) * 15.5f);
            lawn.gameObject.SetActive(false);
            s.star = b.cock; s.pose = "Show"; s.moment = 0.86f; s.turn = 14f;
            return b;
        }
    }
}
