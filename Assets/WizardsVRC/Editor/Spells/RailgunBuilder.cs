using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Railgun: a halt and its signal; the wagon with everything that turns on it; its crew of two; a seed, and what it hangs from; what it does to the air; and what comes up.</summary>
        private static UdonSharpBehaviour BuildRailgun(Transform root, SpellFilm s)
        {
            var line = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<Railgun>(root.gameObject);
            b.world = line.gameObject;
            b.halt = Thing(line, s, "Halt", "Halt"); b.signal = Puppet(line, s, "Signal"); b.arm = Joint(b.signal, "Arm");
            b.gun = Puppet(line, s, "Gun"); b.turret = Joint(b.gun, "Turret"); b.recoil = Joint(b.gun, "Recoil"); b.wheel = Joint(b.gun, "Wheel"); b.lever = Joint(b.gun, "Lever"); b.crack = Joint(b.gun, "Crack"); b.axles = Joints(b.gun, "Axle", 4); b.drums = Joints(b.gun, "Drum", 4); b.hots = Joints(b.gun, "Hot", Railgun.COILS); b.arcs = Joints(b.gun, "Arc", Railgun.ARCS);
            b.chief = Puppet(line, s, "Chief"); b.orders = Acts(b.chief, s); b.brow = Joint(b.chief, "Head"); b.paw = Joint(b.chief, "HandR"); foreach (var n in new[] { "Shut", "Wide" }) Joint(b.chief, n).localPosition = Joint(b.chief, n + "At").localPosition;
            b.runner = Puppet(line, s, "Runner"); b.runs = Acts(b.runner, s); b.nose = Joint(b.runner, "Head"); foreach (var n in new[] { "Shut", "Wide" }) Joint(b.runner, n).localPosition = Joint(b.runner, n + "At").localPosition;
            b.seed = Thing(line, s, "Seed", "Seed"); b.rod = Thing(line, s, "Rod", "Rod"); b.beam = Thing(line, s, "Beam", "Beam"); b.flower = Puppet(line, s, "Sunflower"); b.petals = Joint(b.flower, "Face");
            b.shocks = new Transform[Railgun.SHOCKS]; for (int i = 0; i < Railgun.SHOCKS; i++) b.shocks[i] = Thing(line, s, "Shock", "Shock" + i);
            Color white = Color.white, cyan = Hue("#7cecff"), blue = Hue("#3f9cff"), gold = Hue("#ffe27a"), pink = Hue("#ff8fb0"), dust = Hue("#dcd2cc"), green = Hue("#7ccf5a"), grey = Hue("#c8ccd8");
            b.steam = Fx(line, "Steam", Vector3.zero, "steam size .5 1.0 grow 2.2 life .7 1.4 speed .4 1.4 up .6 spin 20 ball .4 solid .9 alpha .8 most 30", white, grey);
            b.zaps = Fx(line, "Zaps", Vector3.zero, "bolt size .10 .30 life .10 .28 speed .5 2.6 spin 90 turned ball .10 solid .5 most 100", cyan, white);
            b.bangs = Fx(line, "Bangs", Vector3.zero, "spark size .10 .28 life .25 .6 speed 3.0 9.0 stretch .3 cone 24 .10 solid .4 most 60", white, cyan);
            b.dust = Fx(line, "Dust", Vector3.zero, "smoke size .3 .7 grow 2.2 life .6 1.2 speed .6 2.2 up .3 spin 40 ball .22 solid .9 alpha .7 most 50", dust, white);
            b.stars = Fx(line, "Stars", Vector3.zero, "star size .07 .16 life .35 .7 speed .6 1.6 spin 120 ball .10 solid .7 most 20", gold, white);
            b.dizzy = Fx(line, "Dizzy", Vector3.zero, "star size .09 .12 life .4 .55 speed 0 .02 spin 200 ball .01 solid 1 most 16", gold, gold);
            b.glass = Fx(line, "Glass", Vector3.zero, "crumb size .03 .07 life .4 .8 speed .8 2.2 gravity .8 spin 260 turned ball .20 solid .6 most 30", white, cyan);
            b.leaves = Fx(line, "Leaves", Vector3.zero, "leaf size .07 .14 life .7 1.2 speed 1.0 2.4 gravity .4 waver .4 spin 160 cone 40 .08 solid 1 most 24", green, gold); b.leaves.transform.rotation = Quaternion.LookRotation(Vector3.up);
            b.hearts = Fx(line, "Hearts", Vector3.zero, "heart size .10 .16 life .6 .9 speed .1 .4 up .5 ball .06 solid 1 most 12", pink, pink);
            b.fx = Speaker(line); b.voice = Speaker(line); b.hum = Speaker(line);
            b.clunk = Heard(s, "Clunk"); b.rumble = Heard(s, "Rumble"); b.toot = Heard(s, "Toot"); b.squeal = Heard(s, "Squeal"); b.motor = Heard(s, "Motor"); b.trot = Heard(s, "Trot"); b.run = Heard(s, "Run"); b.sprint = Heard(s, "Sprint"); b.ooh = Heard(s, "Ooh"); b.whine = Heard(s, "Whine"); b.tally = Heard(s, "Count"); b.cracks = Heard(s, "Crack"); b.gasp = Heard(s, "Gasp"); b.load = Heard(s, "Load"); b.chunk = Heard(s, "Chunk"); b.rise = Heard(s, "Rise"); b.blast = Heard(s, "Blast"); b.boom = Heard(s, "Boom"); b.pop = Heard(s, "Pop"); b.flail = Heard(s, "Flail"); b.flop = Heard(s, "Flop"); b.give = Heard(s, "Give"); b.munch = Heard(s, "Munch");
            line.gameObject.SetActive(false);
            s.star = b.chief; s.pose = "Shock"; s.moment = 0.6f; s.turn = 14f;
            return b;
        }
    }
}
