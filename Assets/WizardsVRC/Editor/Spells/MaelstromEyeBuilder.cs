using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Maelstrom Eye: the bowl, the eye, six arms, six columns with their lights, a whirlpool and a spout for each foe, the plug, and two crabs.</summary>
        private static UdonSharpBehaviour BuildMaelstromEye(Transform root, SpellFilm s)
        {
            var deep = Child(root, "World", Vector3.zero);
            var m = UdonSharpUndo.AddComponent<MaelstromEye>(root.gameObject);
            m.world = deep.gameObject;
            m.bowl = Puppet(deep, s, "Bowl", 2994); m.rings = Joints(m.bowl, "Ring", 3);
            var e = Puppet(deep, s, "Eye"); m.orb = e; m.socket = Joint(e, "Socket"); m.ball = Joint(e, "Ball"); m.pupil = Joint(e, "Pupil"); m.lidA = Joint(e, "LidA"); m.lidB = Joint(e, "LidB");
            m.lidA.localRotation = Quaternion.Euler(66f, 0f, 0f); m.lidB.localRotation = Quaternion.Euler(-66f, 0f, 0f); m.ball.localRotation = Quaternion.Euler(52f, 0f, 0f); m.pupil.localScale = new Vector3(0.6f, 1f, 1f);      // (for its picture)
            m.arms = new Transform[6]; m.bends = new Transform[54]; m.columns = new Transform[6]; m.lights = new Transform[6];
            for (int i = 0; i < 6; i++)
            {
                m.arms[i] = Puppet(deep, s, "Arm");
                Joints(m.arms[i], "J", 9).CopyTo(m.bends, i * 9);
                m.columns[i] = Thing(deep, s, "Column", "Column" + i); m.lights[i] = Thing(deep, s, "Spark", "Spark" + i);
            }
            m.gulfs = new Transform[4]; m.geysers = new Transform[4];
            for (int i = 0; i < 4; i++) { m.gulfs[i] = Thing(deep, s, "Gulf", "Gulf" + i, 2994); m.geysers[i] = Thing(deep, s, "Geyser", "Geyser" + i); }
            m.plug = Thing(deep, s, "Plug");
            m.crabs = new Transform[2]; m.crabBits = new Transform[20];
            for (int i = 0; i < 2; i++)
            {
                var c = Puppet(deep, s, "Crab"); m.crabs[i] = c;
                var bits = new[] { "ClawR", "ClawL", "EyeR", "EyeL", "LegR0", "LegR1", "LegR2", "LegL0", "LegL1", "LegL2" };
                for (int k = 0; k < 10; k++) m.crabBits[i * 10 + k] = Joint(c, bits[k]);
            }
            m.storm = Night(deep, s);
            Color sea = Hue("#2f7f8f"), foam = Hue("#e6fbfb"), volt = Hue("#8fe6ff");
            m.spray = Fx(deep, "Spray", Vector3.zero, "drop size .07 .20 life .5 1.1 speed 2 6.5 gravity 1.4 ball .4 stretch 1.4 solid .85 most 240", sea, foam);
            m.foam = Fx(deep, "Foam", Vector3.zero, "splash size .16 .36 life .3 .5 speed 0 .2 ball .15 solid .85 alpha .8 most 50", foam, Color.white);
            m.arcs = Fx(deep, "Arcs", Vector3.zero, "bolt size .7 1.3 life .08 .16 speed 14 22 cone .02 2 stretch 2.6 solid .2 most 40", volt, Color.white);
            m.sparks = Fx(deep, "Sparks", Vector3.zero, "bolt size .14 .44 grow .5 life .10 .32 speed .8 5 spin 260 ball .3 solid .2 most 150", volt, Hue("#7a7cff"));
            m.mist = Fx(deep, "Mist", Vector3.zero, "steam size .5 1.1 grow 1.8 life .6 1.3 speed .3 1.2 up .5 spin 25 ball .5 solid .6 alpha .4 most 50", foam, Color.white);
            m.bubbles = Fx(deep, "Bubbles", Vector3.zero, "bubble size .05 .16 life .5 1.2 speed .3 1 up .8 waver .4 ball .25 solid .8 most 60", foam, volt);
            m.water = Speaker(deep); m.fx = Speaker(deep);
            m.whirl = Heard(s, "Whirl"); m.rise = Heard(s, "Rise"); m.set = Heard(s, "Set"); m.open = Heard(s, "Open"); m.arc = Heard(s, "Arc"); m.slap = Heard(s, "Slap"); m.suck = Heard(s, "Suck"); m.spouts = Heard(s, "Spouts"); m.pulled = Heard(s, "Plug"); m.drain = Heard(s, "Drain"); m.tune = Heard(s, "Crabs");
            deep.gameObject.SetActive(false);
            s.star = e; s.turn = 8f;
            return m;
        }
    }
}
