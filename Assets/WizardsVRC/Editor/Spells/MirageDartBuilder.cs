using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Mirage Dart: a painted oasis, somebody the colour of it, a fly, a tongue, and five darts (one).</summary>
        private static UdonSharpBehaviour BuildMirageDart(Transform root, SpellFilm s)
        {
            var sands = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<MirageDart>(root.gameObject);
            b.world = sands.gameObject;
            b.oasis = Puppet(sands, s, "Oasis", 2994); b.flat = Joint(b.oasis, "Flat"); b.paper = Joint(b.oasis, "Paper"); b.pool = Joint(b.oasis, "Pool"); b.sign = Joint(b.oasis, "Sign"); b.cactusA = Joint(b.oasis, "Cactus0"); b.cactusB = Joint(b.oasis, "Cactus1");
            b.hunter = Puppet(sands, s, "Chameleon"); b.acts = Acts(b.hunter, s); b.skin = b.hunter.GetComponentInChildren<SkinnedMeshRenderer>(true); b.head = Joint(b.hunter, "Head"); b.jaw = Joint(b.hunter, "Jaw"); b.finger = Joint(b.hunter, "FingerL"); b.pipe = Joint(b.hunter, "Pipe");
            b.fly = Puppet(sands, s, "Fly"); b.wingL = Joint(b.fly, "WingL"); b.wingR = Joint(b.fly, "WingR"); b.tongue = Thing(sands, s, "Tongue", "Tongue"); b.tip = Thing(sands, s, "Tip", "Tip");
            b.darts = new Transform[MirageDart.DARTS]; for (int i = 0; i < MirageDart.DARTS; i++) b.darts[i] = Thing(sands, s, "Dart", "Dart" + i);
            Color dune = Hue("#f0c98a"), pale = Hue("#fff0c8"), sun = Hue("#ffd44a"), pink = Hue("#ff7aa0"), wet = Hue("#9fe0ff");
            b.sand = Fx(sands, "Sand", Vector3.zero, "smoke size .28 .6 grow 1.9 life .5 1.1 speed .6 1.8 up .2 spin 40 ball .15 solid .9 alpha .7 most 70", dune, pale);
            b.scraps = Fx(sands, "Scraps", Vector3.zero, "confetti size .07 .15 life .8 1.4 speed 1 2.6 gravity .4 waver .4 spin 260 ball .2 solid 1 most 30", sun, Hue("#ffb52e"));
            b.haze = Fx(sands, "Haze", Vector3.zero, "wisp size .14 .30 life .3 .5 speed .05 .2 up .3 waver .3 spin 40 ball .05 solid .4 alpha .7 most 70", pale, sun);
            b.poofs = Fx(sands, "Poofs", Vector3.zero, "smoke size .14 .30 grow 2 life .3 .6 speed .3 .9 spin 60 ball .06 solid .9 alpha .7 most 40", Color.white, pale);
            b.drops = Fx(sands, "Drops", Vector3.zero, "drop size .06 .14 life .4 .8 speed 1.8 3.6 gravity 1 cone .22 24 solid .9 most 40", wet, Color.white);
            b.drops.transform.rotation = Quaternion.LookRotation(Vector3.up);
            b.stars = Fx(sands, "Stars", Vector3.zero, "star size .10 .20 life .4 .8 speed 1.2 2.8 spin 160 ball .08 solid .9 most 24", sun, pink);
            b.puff = Fx(sands, "Puff", Vector3.zero, "smoke size .06 .16 grow 2.4 life .25 .5 speed 1 3 cone .02 12 solid .9 alpha .8 most 24", Color.white, pale);
            b.fx = Speaker(sands); b.air = Speaker(sands);
            b.desert = Heard(s, "Desert"); b.buzz = Heard(s, "Fly"); b.blink = Heard(s, "Blink"); b.lick = Heard(s, "Lick"); b.creak = Heard(s, "Creak"); b.falls = Heard(s, "Fall"); b.load = Heard(s, "Load"); b.inhale = Heard(s, "Inhale"); b.blow = Heard(s, "Blow"); b.shimmer = Heard(s, "Haze"); b.poof = Heard(s, "Poof"); b.brake = Heard(s, "Brake"); b.boing = Heard(s, "Boing"); b.zip = Heard(s, "Zip"); b.gulp = Heard(s, "Gulp"); b.splash = Heard(s, "Splash");
            sands.gameObject.SetActive(false);
            s.star = b.hunter; s.pose = "Full"; s.moment = 0.5f; s.turn = 38f;
            return b;
        }
    }
}
