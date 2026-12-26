using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Smoldering Brand: the smith, his smithy, the iron he throws and the mark it leaves; fire in the forge, sparks off the anvil, steam off the barrel.</summary>
        private static UdonSharpBehaviour BuildSmolderingBrand(Transform root, SpellFilm s)
        {
            var f = UdonSharpUndo.AddComponent<SmolderingBrand>(root.gameObject);
            var all = Child(root, "All", Vector3.zero);
            f.all = all.gameObject;
            f.smith = Puppet(all, s, "Smith");
            f.acts = Acts(f.smith, s);
            f.iron = Joint(f.smith, "Iron");
            f.tip = Joint(f.smith, "Tip");
            f.hammer = Joint(f.smith, "Face");
            f.smithy = Puppet(all, s, "Smithy", 2994);
            f.forge = Joint(f.smithy, "Forge");
            f.fire = Joint(f.smithy, "Fire");
            f.stand = Joint(f.smithy, "Stand");
            f.bellows = Joint(f.smithy, "Bellows");
            f.anvil = Joint(f.smithy, "Anvil");
            f.barrel = Joint(f.smithy, "Barrel");
            f.rack = Joint(f.smithy, "Rack");
            f.block = Joint(f.smithy, "Block");
            f.flags = Joints(f.smithy, "Flag", 15);
            f.hung = Joints(f.smithy, "Hang", 5);
            f.brand = Thing(all, s, "Brand");
            f.scar = Thing(all, s, "Scar");
            Color red = Hue("#ff4a0c"), gold = Hue("#ffc24a"), pale = Hue("#fff2b8"), soot = Hue("#4a4048");
            f.coals = Fx(f.fire, "Coals", new Vector3(0f, 0.15f, 0f), "flame size .22 .46 grow .3 life .35 .7 speed .1 .4 up 1.3 waver .2 rate 26 ball .3 solid .7", red, gold);
            f.blow = Fx(all, "Blow", Vector3.zero, "dot size .05 .11 grow .4 life .3 .75 speed 3 8.5 gravity 1.3 stretch 3.2 ball .06 solid .35 most 260", gold, pale);
            f.scale = Fx(all, "Scale", Vector3.zero, "ember size .07 .17 grow .3 life .7 1.7 speed .6 2.6 up .9 waver .8 ball .12 solid .45 most 160", red, gold);
            f.alight = Fx(f.tip, "Alight", Vector3.zero, "flame size .26 .52 grow .3 life .3 .55 speed .1 .4 up .7 rate 70 ball .11 solid .65", red, gold);
            f.tail = Fx(all, "Tail", Vector3.zero, "flame size .24 .55 grow .25 life .25 .55 speed .1 .5 up .4 rate 90 ball .16 solid .65", red, gold);
            f.burst = Fx(all, "Burst", Vector3.zero, "flame size .4 .9 grow .4 life .35 .75 speed 1.4 4 up 1 ball .25 solid .65 most 120", red, gold);
            f.burn = Fx(all, "Burn", Vector3.zero, "flame size .3 .7 grow .3 life .4 .8 speed .1 .6 up 1.9 rate 110 ball .8 solid .7", red, gold);
            f.smoke = Fx(all, "Smoke", Vector3.zero, "smoke size .4 .9 grow 2 life 1 1.8 speed .1 .5 up 1.1 waver .25 spin 40 rate 16 ball .6 solid .85 alpha .55", soot, Hue("#8a7c80"));
            f.steam = Fx(all, "Steam", Vector3.zero, "smoke size .5 1.1 grow 2.6 life .8 1.5 speed .8 3 up 1.3 waver .4 spin 30 ball .25 solid .8 alpha .8 most 90", Hue("#dfe6ee"), Color.white);
            f.sound = Speaker(all);
            f.huff = Heard(s, "Huff");
            f.clang = Heard(s, "Clang");
            f.ting = Heard(s, "Ting");
            f.stuck = Heard(s, "Stuck");
            f.hiss = Heard(s, "Hiss");
            all.gameObject.SetActive(false);
            s.star = f.smith; s.pose = "Beat"; s.moment = 0.145f; s.turn = 24f;
            return f;
        }
    }
}
