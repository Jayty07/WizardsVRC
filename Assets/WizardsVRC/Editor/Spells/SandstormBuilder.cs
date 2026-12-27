using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Sandstorm: the bank of sand with the decks on it, who plays them, who'd like to know what that was, two cacti that dance, four lights, a wave, and a drift for each of them.</summary>
        private static UdonSharpBehaviour BuildSandstorm(Transform root, SpellFilm s)
        {
            var oasis = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<Sandstorm>(root.gameObject);
            b.world = oasis.gameObject;
            b.dune = Puppet(oasis, s, "Dune", 2994); b.discL = Joint(b.dune, "DiscL"); b.discR = Joint(b.dune, "DiscR"); b.ripples = Joints(b.dune, "Rip", 3); for (int i = 0; i < 3; i++) b.ripples[i].localPosition = Joint(b.dune, "RipAt" + i).localPosition; b.cones = Joints(b.dune, "Con", 4); b.bars = Joints(b.dune, "Eq", Sandstorm.BARS);
            b.camel = Puppet(oasis, s, "Camel"); b.plays = Acts(b.camel, s); Joint(b.camel, "Shut").localPosition = Joint(b.camel, "ShutAt").localPosition; Joint(b.camel, "Sleeve").localPosition = Joint(b.camel, "SleeveAt").localPosition;
            b.jerboa = Puppet(oasis, s, "Jerboa"); b.asks = Acts(b.jerboa, s); b.cactus = Puppet(oasis, s, "Cactus"); b.dances = Acts(b.cactus, s); b.pear = Puppet(oasis, s, "Pear"); b.bobs = Acts(b.pear, s);
            b.beams = Puppet(oasis, s, "Beams"); b.beam = Joints(b.beams, "Beam", 4); b.wave = Puppet(oasis, s, "Wave"); b.top = Joint(b.wave, "Top"); b.drifts = new Transform[Sandstorm.MOST]; for (int i = 0; i < Sandstorm.MOST; i++) b.drifts[i] = Thing(oasis, s, "Drift", "Drift " + i);
            b.night = Night(oasis, s);
            Color sand = Hue("#f4ca7c"), pale = Hue("#ffe6b4"), dark = Hue("#d09a58"), pink = Hue("#ff6a9e"), aqua = Hue("#5cf0ff");
            b.grains = Fx(oasis, "Grains", Vector3.zero, "dot size .03 .07 life .25 .5 speed .8 1.9 gravity 1.3 ball .85 solid 1 most 70", sand, pale);
            b.gale = Fx(oasis, "Gale", Vector3.zero, "dot size .05 .13 life .35 .7 speed 7 12 stretch 3 cone 2.8 5 solid .9 alpha .9 most 150", pale, sand);
            b.dust = Fx(oasis, "Dust", Vector3.zero, "smoke size .5 1.2 grow 1.7 life .6 1.2 speed .4 1.4 up .4 spin 40 ball .3 solid .9 alpha .7 most 110", pale, sand);
            b.spit = Fx(oasis, "Spit", Vector3.zero, "crumb size .05 .13 life .5 1.0 speed 1.8 3.8 gravity 1.0 spin 200 cone 1.0 16 solid 1 most 110", sand, dark);
            b.stars = Fx(oasis, "Stars", Vector3.zero, "star size .08 .20 life .4 .8 speed 1.6 4.0 gravity .3 spin 150 ball .4 solid .8 most 40", pink, aqua);
            b.spit.transform.rotation = Quaternion.LookRotation(Vector3.up);
            b.fx = Speaker(oasis); b.deck = Speaker(oasis);
            b.beat = Heard(s, "Beat"); b.drop = Heard(s, "Drop"); b.build = Heard(s, "Build"); b.drum = Heard(s, "Roll"); b.needle = Heard(s, "Needle"); b.pops = Heard(s, "Pop"); b.squeak = Heard(s, "Squeak"); b.scratch = Heard(s, "Scratch"); b.rush = Heard(s, "Rush"); b.whump = Heard(s, "Whump"); b.huff = Heard(s, "Huff"); b.card = Heard(s, "Card"); b.oh = Heard(s, "Oh");
            oasis.gameObject.SetActive(false);
            s.star = b.camel; s.pose = "Build"; s.moment = 0.5f; s.turn = 18f;
            return b;
        }
    }
}
