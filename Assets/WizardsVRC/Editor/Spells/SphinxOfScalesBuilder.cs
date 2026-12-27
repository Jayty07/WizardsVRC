using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Sphinx of Scales: a court, the judge (her eyelids were modelled beside her, and go on here), the clerk, a balance that works, a pound of iron, a pound of feathers, and a ton.</summary>
        private static UdonSharpBehaviour BuildSphinxOfScales(Transform root, SpellFilm s)
        {
            var hall = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<SphinxOfScales>(root.gameObject);
            b.world = hall.gameObject;
            b.court = Thing(hall, s, "Court", "Court");
            b.sphinx = Puppet(hall, s, "Sphinx"); b.judges = Acts(b.sphinx, s); b.brow = Joint(b.sphinx, "Head"); Joint(b.sphinx, "Shut").localPosition = Joint(b.sphinx, "ShutAt").localPosition;
            b.clerk = Puppet(hall, s, "Meerkat"); b.puzzles = Acts(b.clerk, s);
            b.balance = Puppet(hall, s, "Balance"); b.beam = Joint(b.balance, "Beam"); b.panL = Joint(b.balance, "PanL"); b.panR = Joint(b.balance, "PanR");
            b.iron = Thing(hall, s, "Iron", "Iron"); b.ton = Thing(hall, s, "Ton", "Ton"); b.down = Thing(hall, s, "Down", "Down"); b.feather = Thing(hall, s, "Feather", "Feather"); b.cracks = Thing(hall, s, "Cracks", "Cracks"); b.shade = Thing(hall, s, "Shade", "Shade");
            Color white = Color.white, cream = Hue("#fff0d0"), sand = Hue("#e8c890"), stone = Hue("#a89cb4"), gold = Hue("#ffd870"), blue = Hue("#bcd4ff");
            b.zeds = Fx(hall, "Zeds", Vector3.zero, "zzz size .14 .24 life 1.0 1.5 speed .1 .3 up .35 waver .3 ball .03 solid .9 most 6", white, blue);
            b.whats = Fx(hall, "Whats", Vector3.zero, "what size .34 .36 life .8 .9 speed 0 .02 up .12 ball .01 solid 1 most 3", gold, gold);
            b.plumes = Fx(hall, "Plumes", Vector3.zero, "feather size .10 .24 life 1.4 2.6 speed .9 2.4 gravity .10 waver .5 spin 120 turned cone .25 40 solid 1 most 90", white, cream);
            b.dust = Fx(hall, "Dust", Vector3.zero, "smoke size .5 1.1 grow 1.8 life .5 1.1 speed .4 1.2 up .3 spin 40 ball .25 solid .9 alpha .75 most 70", cream, sand);
            b.chips = Fx(hall, "Chips", Vector3.zero, "crumb size .06 .16 life .5 1.0 speed 2.2 4.6 gravity 1.3 spin 260 cone .9 34 solid 1 most 60", stone, sand);
            b.glints = Fx(hall, "Glints", Vector3.zero, "star size .05 .14 life .25 .5 speed .8 2.2 spin 120 ball .05 solid .7 most 30", gold, white);
            b.puff = Fx(hall, "Puff", Vector3.zero, "smoke size .4 .9 grow 1.8 life .35 .7 speed .5 1.6 spin 50 ball .5 solid .9 alpha .8 most 24", white, cream);
            b.plumes.transform.rotation = b.chips.transform.rotation = Quaternion.LookRotation(Vector3.up);
            b.fx = Speaker(hall); b.voice = Speaker(hall);
            b.snore = Heard(s, "Snore"); b.bells = Heard(s, "Bell"); b.wings = Heard(s, "Wings"); b.growl = Heard(s, "Growl"); b.huh = Heard(s, "Huh"); b.hm = Heard(s, "Hm"); b.scratch = Heard(s, "Scratch"); b.sigh = Heard(s, "Sigh"); b.slap = Heard(s, "Slap"); b.creak = Heard(s, "Creak"); b.ting = Heard(s, "Ting"); b.fluff = Heard(s, "Fluff"); b.fall = Heard(s, "Fall"); b.dong = Heard(s, "Dong"); b.tik = Heard(s, "Tik"); b.crack = Heard(s, "Crack"); b.pop = Heard(s, "Pop"); b.whee = Heard(s, "Whee"); b.downs = Heard(s, "Down");
            hall.gameObject.SetActive(false);
            s.star = b.sphinx; s.pose = "Idle"; s.moment = 0.2f; s.turn = 20f;
            return b;
        }
    }
}
