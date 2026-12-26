using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Wildfire Oath: the fox and the fire on each of her tails, the shrine and its lanterns, three rings, dusk, and a great many leaves.</summary>
        private static UdonSharpBehaviour BuildWildfireOath(Transform root, SpellFilm s)
        {
            var w = UdonSharpUndo.AddComponent<WildfireOath>(root.gameObject);
            var wood = Child(root, "Wood", Vector3.zero);
            var shrine = Puppet(wood, s, "Shrine", 2994);
            var fox = Puppet(wood, s, "Fox");
            w.wood = wood.gameObject; w.fox = fox; w.her = Acts(fox, s); w.shrine = shrine;
            w.ground = Joint(shrine, "Ground"); w.house = Joint(shrine, "House"); w.gate = Joint(shrine, "Gate"); w.bell = Joint(shrine, "Bell");
            w.lamps = Joints(shrine, "Lamp", 3); w.wicks = Joints(shrine, "Wick", 3); w.trees = Joints(shrine, "Tree", 3); w.crowns = Joints(shrine, "Crown", 3); w.papers = Joints(shrine, "Paper", 4);
            w.tails = Joints(fox, "Tip", 3);
            w.dusk = Night(wood, s);
            var red = Hue("#ff3d08"); var amber = Hue("#ffb23a"); var pale = Hue("#fff0b8");
            w.rings = new Transform[3]; w.tailFire = new ParticleSystem[3]; w.lampGlow = new ParticleSystem[3];
            for (int i = 0; i < 3; i++)
            {
                w.rings[i] = Thing(wood, s, "Band", "Band" + i);
                w.tailFire[i] = Fx(w.tails[i], "TailFire", Vector3.zero, "flame size .20 .42 grow .2 life .35 .65 speed .1 .3 up 1 rate 34 ball .07 solid .65", red, amber);
                w.lampGlow[i] = Fx(w.wicks[i], "Glow", new Vector3(0f, 0.12f, 0f), "halo size 1.1 1.4 life .5 .8 speed 0 0 rate 6 ball .02 solid 0 alpha .45 here", amber, pale);
            }
            w.leaves = Fx(wood, "Leaves", Vector3.zero, "leaf size .10 .2 life 1.8 3.2 speed .2 .8 up -.7 waver 1 spin 120 rate 13 ball 2.4 solid 1", Hue("#d8431c"), Hue("#ffa42e"));
            w.whirl = Fx(wood, "Whirl", Vector3.zero, "leaf size .12 .24 life .8 1.7 speed 1 4 up .6 waver 1.4 spin 260 ball .5 solid 1 most 120", Hue("#d8431c"), Hue("#ffa42e"));
            w.sworn = Fx(wood, "Sworn", Vector3.zero, "flame size .45 1.1 grow .3 life .35 .8 speed 1.4 4 up 1.2 ball .3 solid .65 most 140", red, amber);
            w.sparks = Fx(wood, "Sparks", Vector3.zero, "dot size .05 .11 grow .4 life .3 .7 speed 2.5 7 gravity 1 stretch 3 ball .4 solid .35 most 200", amber, pale);
            w.wisps = Fx(wood, "Wisps", Vector3.zero, "ember size .08 .18 grow .3 life .6 1.2 speed .3 1.4 up .8 waver .7 ball .1 solid .5", red, pale);
            w.sound = Speaker(wood);
            w.lamp = Heard(s, "Lamp"); w.chime = Heard(s, "Bell"); w.bark = Heard(s, "Bark"); w.ring = Heard(s, "Ring"); w.oath = Heard(s, "Sworn"); w.puff = Heard(s, "Puff"); w.rustle = Heard(s, "Leaves");
            wood.gameObject.SetActive(false);
            s.star = fox; s.pose = "Bow"; s.moment = 0.84f; s.turn = 30f;
            return w;
        }
    }
}
