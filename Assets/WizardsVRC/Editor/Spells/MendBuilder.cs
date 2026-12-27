using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Mend: a rug and what a nurse keeps on one, her tin, her, two lengths off the roll and the roll, a broken heart, and the plaster for it. (Her eyelids were modelled beside her, and go on here.)</summary>
        private static UdonSharpBehaviour BuildMend(Transform root, SpellFilm s)
        {
            var ward = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<Mend>(root.gameObject);
            b.world = ward.gameObject;
            b.ward = Thing(ward, s, "Ward", "Ward");
            b.kit = Puppet(ward, s, "Kit"); b.lidL = Joint(b.kit, "LidL"); b.lidR = Joint(b.kit, "LidR");
            b.nurse = Puppet(ward, s, "Nurse"); b.nurses = Acts(b.nurse, s); b.head = Joint(b.nurse, "Head"); b.pawL = Joint(b.nurse, "HandL"); b.pawR = Joint(b.nurse, "HandR"); b.foot = Joint(b.nurse, "FootR"); Joint(b.nurse, "Shut").localPosition = Joint(b.nurse, "ShutAt").localPosition;
            b.heart = Puppet(ward, s, "Heart"); b.halfL = Joint(b.heart, "HalfL"); b.halfR = Joint(b.heart, "HalfR"); b.flesh = b.heart.GetComponentInChildren<SkinnedMeshRenderer>(true);
            b.plaster = Thing(ward, s, "Plaster", "Plaster"); b.reel = Thing(ward, s, "Reel", "Reel"); b.tapeA = Puppet(ward, s, "Strip"); b.segA = Joints(b.tapeA, "Seg", Mend.FIVE); b.tapeB = Puppet(ward, s, "Strip"); b.segB = Joints(b.tapeB, "Seg", Mend.FIVE);
            Color white = Color.white, pink = Hue("#ff8ab0"), red = Hue("#ff4a6a"), gold = Hue("#ffe69a"), mint = Hue("#b8ffce"), pale = Hue("#ffe6ec"), blue = Hue("#8ac8ff");
            b.dust = Fx(ward, "Dust", Vector3.zero, "smoke size .22 .45 grow 1.8 life .35 .7 speed .3 1.0 up .2 spin 40 ball .10 solid .9 alpha .75 most 40", white, pale);
            b.hearts = Fx(ward, "Hearts", Vector3.zero, "heart size .12 .30 life .9 1.6 speed .6 1.8 up .5 waver .4 ball .35 solid 1 most 60", pink, red);
            b.motes = Fx(ward, "Motes", Vector3.zero, "star size .05 .13 life .7 1.3 speed .1 .4 gravity .25 spin 90 ball .5 solid .8 most 70", gold, mint);
            b.sparks = Fx(ward, "Sparks", Vector3.zero, "star size .05 .13 life .3 .6 speed .5 1.8 spin 130 ball .10 solid .8 most 60", white, gold);
            b.bangs = Fx(ward, "Bangs", Vector3.zero, "bang size .30 .32 life .5 .55 speed 0 .02 ball .01 solid 1 most 2", gold, gold);
            b.tears = Fx(ward, "Tears", Vector3.zero, "tear size .10 .16 life .7 .9 speed 0 .1 gravity .8 ball .12 solid 1 most 8", blue, white);
            b.fx = Speaker(ward); b.voice = Speaker(ward);
            b.thud = Heard(s, "Thud"); b.opens = Heard(s, "Open"); b.pop = Heard(s, "Pop"); b.oh = Heard(s, "Oh"); b.ache = Heard(s, "Ache"); b.rip = Heard(s, "Rip"); b.stick = Heard(s, "Stick"); b.flap = Heard(s, "Flap"); b.peel = Heard(s, "Peel"); b.mmf = Heard(s, "Mmf"); b.idea = Heard(s, "Idea"); b.creak = Heard(s, "Creak"); b.twang = Heard(s, "Twang"); b.whee = Heard(s, "Whee"); b.slap = Heard(s, "Slap"); b.mended = Heard(s, "Mended"); b.beat = Heard(s, "Beat"); b.kick = Heard(s, "Kick"); b.off = Heard(s, "Off"); b.slam = Heard(s, "Slam"); b.pip = Heard(s, "Pip");
            ward.gameObject.SetActive(false);
            s.star = b.nurse; s.pose = "Look"; s.moment = 0.4f; s.turn = 18f;
            return b;
        }
    }
}
