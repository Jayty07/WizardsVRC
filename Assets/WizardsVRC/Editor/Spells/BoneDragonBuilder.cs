using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Bone Dragon: the hall, the exhibit, the night watchman; the exhibit again, as a cage; and fourteen odd ones.</summary>
        private static UdonSharpBehaviour BuildBoneDragon(Transform root, SpellFilm s)
        {
            var wing = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<BoneDragon>(root.gameObject);
            b.world = wing.gameObject;
            b.museum = Puppet(wing, s, "Museum", 2994); b.plinth = Joint(b.museum, "Plinth"); b.egg = Joint(b.museum, "Case"); b.pillarL = Joint(b.museum, "PillarL"); b.pillarR = Joint(b.museum, "PillarR"); b.posts = Joints(b.museum, "Post", 6);
            b.dragon = Puppet(wing, s, "Dragon"); b.bones = Acts(b.dragon, s); b.head = Joint(b.dragon, "Head"); b.tip = Joint(b.dragon, "Tip"); b.heart = Joint(b.dragon, "Heart");
            b.guard = Puppet(wing, s, "Guard"); b.rounds = Acts(b.guard, s); b.dog = Joint(b.guard, "Head"); b.lamp = Joint(b.guard, "Lamp");
            b.cage = Puppet(wing, s, "Cage"); b.ribsL = Joints(b.cage, "RibL", 5); b.ribsR = Joints(b.cage, "RibR", 5); b.skull = Joint(b.cage, "Skull"); b.chin = Joint(b.cage, "Chin");
            b.loose = new Transform[BoneDragon.LOOSE]; for (int i = 0; i < BoneDragon.LOOSE; i++) b.loose[i] = Thing(wing, s, "Loose", "Loose" + i);
            b.night = Night(wing, s);
            Color soul = Hue("#a070ff"), pale = Hue("#e8dcff"), chalk = Hue("#e8e0cc");
            b.dust = Fx(wing, "Dust", Vector3.zero, "smoke size .25 .6 grow 2 life .6 1.2 speed .3 1.2 up .15 spin 40 ball .25 solid .85 alpha .5 most 80", chalk, Hue("#b8ac98"));
            b.souls = Fx(wing, "Souls", Vector3.zero, "wisp size .2 .4 life .6 1.1 speed .2 .8 up .6 waver .4 spin 40 ball .3 solid .6 most 40", soul, pale);
            b.sparks = Fx(wing, "Sparks", Vector3.zero, "spark size .08 .22 life .3 .6 speed 1 3.2 spin 120 ball .15 solid .6 most 60", pale, soul);
            b.bangs = Fx(wing, "Bangs", Vector3.zero, "bang size .22 .30 life .4 .6 speed .1 .3 up .4 ball .03 solid .95 most 4", Hue("#ffd45c"), Color.white);
            b.stream = Fx(wing, "Stream", Vector3.zero, "wisp size .26 .50 life .25 .45 speed 0 .15 spin 80 ball .05 solid .7 most 150", soul, pale);
            b.fx = Speaker(wing); b.air = Speaker(wing);
            b.patrol = Heard(s, "Rounds"); b.sniff = Heard(s, "Sniff"); b.tug = Heard(s, "Tug"); b.lights = Heard(s, "Light"); b.creak = Heard(s, "Creak"); b.rattle = Heard(s, "Rattle"); b.roar = Heard(s, "Roar"); b.flight = Heard(s, "Flight"); b.clamp = Heard(s, "Cage"); b.drain = Heard(s, "Drain"); b.crash = Heard(s, "Heap"); b.tink = Heard(s, "Tink"); b.whimper = Heard(s, "Whimper");
            wing.gameObject.SetActive(false);
            s.star = b.dragon; s.pose = "Wake"; s.moment = 0.82f; s.turn = 34f;
            return b;
        }
    }
}
