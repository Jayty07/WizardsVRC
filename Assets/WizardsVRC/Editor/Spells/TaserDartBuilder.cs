using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Taser Dart: a tidy range, its instructor, a goose (what they've each got in reserve was modelled beside them, and goes on here), the thing itself and its cover, a dart, a wire, and four goes at lightning.</summary>
        private static UdonSharpBehaviour BuildTaserDart(Transform root, SpellFilm s)
        {
            var range = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<TaserDart>(root.gameObject);
            b.world = range.gameObject;
            b.lab = Thing(range, s, "Lab", "Lab");
            b.dog = Puppet(range, s, "Bulldog"); b.orders = Acts(b.dog, s); b.brow = Joint(b.dog, "Head"); b.pawL = Joint(b.dog, "HandL"); foreach (var n in new[] { "Shut", "Wide" }) Joint(b.dog, n).localPosition = Joint(b.dog, n + "At").localPosition;
            b.goose = Puppet(range, s, "Goose"); b.honks = Acts(b.goose, s); b.bill = Joint(b.goose, "Bill"); b.crown = Joint(b.goose, "Head"); foreach (var n in new[] { "Shut", "Hat", "Puff" }) Joint(b.goose, n).localPosition = Joint(b.goose, n + "At").localPosition;
            b.taser = Thing(range, s, "Taser", "Taser"); b.dart = Thing(range, s, "Dart", "Dart"); b.wire = Thing(range, s, "Wire", "Wire"); b.dome = Thing(range, s, "Dome", "Dome"); b.cage = Puppet(range, s, "Cage"); b.bolts = Joints(b.cage, "Go", TaserDart.GOES_);
            Color white = Color.white, cyan = Hue("#7cf4ff"), gold = Hue("#ffe680"), grey = Hue("#c4c4d2"), dust = Hue("#e6e4ea"), orange = Hue("#ffa040");
            b.puffs = Fx(range, "Puffs", Vector3.zero, "smoke size .2 .42 grow 1.8 life .35 .7 speed .3 1.0 up .2 spin 40 ball .08 solid .9 alpha .7 most 30", dust, white);
            b.plumes = Fx(range, "Plumes", Vector3.zero, "feather size .09 .18 life 1.0 1.9 speed .8 2.2 gravity .14 waver .5 spin 130 ball .12 solid 1 most 30", white, grey);
            b.sparks = Fx(range, "Sparks", Vector3.zero, "bolt size .10 .30 life .10 .28 speed .6 2.4 spin 90 turned ball .10 solid .5 most 90", cyan, gold);
            b.whats = Fx(range, "Whats", Vector3.zero, "what size .30 .32 life .7 .8 speed 0 .02 up .12 ball .01 solid 1 most 2", gold, gold);
            b.glints = Fx(range, "Glints", Vector3.zero, "star size .05 .14 life .25 .5 speed .5 1.8 spin 120 ball .04 solid .8 most 30", white, cyan);
            b.smoke = Fx(range, "Smoke", Vector3.zero, "smoke size .12 .28 grow 2.0 life .6 1.2 speed .1 .5 up .5 spin 40 ball .07 solid .8 alpha .7 most 40", grey, white);
            b.rings = Fx(range, "Rings", Vector3.zero, "ring size .4 .6 grow 2.8 life .25 .45 speed 0 .04 ball .02 solid .4 most 10", white, orange);
            b.fx = Speaker(range); b.voice = Speaker(range);
            b.lights = Heard(s, "Lights"); b.boots = Heard(s, "Boots"); b.ahem = Heard(s, "Ahem"); b.lecture = Heard(s, "Lecture"); b.tap = Heard(s, "Tap"); b.glass = Heard(s, "Glass"); b.tense = Heard(s, "Tense"); b.snatch = Heard(s, "Snatch"); b.pad = Heard(s, "Pad"); b.what = Heard(s, "What"); b.honk = Heard(s, "Honk"); b.honk2 = Heard(s, "Honk2"); b.yelp = Heard(s, "Yelp"); b.charge = Heard(s, "Charge"); b.fire = Heard(s, "Fire"); b.stick = Heard(s, "Stick"); b.zap = Heard(s, "Zap"); b.fizz = Heard(s, "Fizz"); b.ruffle = Heard(s, "Ruffle"); b.gulp = Heard(s, "Gulp");
            range.gameObject.SetActive(false);
            s.star = b.goose; s.pose = "Aim"; s.moment = 0.2f; s.turn = 26f;
            return b;
        }
    }
}
