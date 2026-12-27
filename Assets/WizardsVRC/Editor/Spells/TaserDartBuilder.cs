using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Taser Dart: whoever casts it, what they've got in their coat, its plug, its wire, its red light, and what goes round whoever's plugged in.</summary>
        private static UdonSharpBehaviour BuildTaserDart(Transform root, SpellFilm s)
        {
            var back = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<TaserDart>(root.gameObject);
            b.world = back.gameObject; b.me = Actor(root, back, s, "Draw", "Aim", "Fire");
            b.gun = Puppet(back, s, "Zapper"); b.crank = Joint(b.gun, "Crank"); b.prongL = Joint(b.gun, "ProngL"); b.prongR = Joint(b.gun, "ProngR"); b.lens = Joint(b.gun, "Lens"); b.button = Joint(b.gun, "Button"); b.dial = Joint(b.gun, "Dial"); b.loaded = Joint(b.gun, "Loaded");
            b.plug = Thing(back, s, "Plug", "Plug"); b.dot = Thing(back, s, "Dot", "Dot"); var cord = Puppet(back, s, "Wire"); b.wire = Joints(cord, "W", TaserDart.WIRE); b.cord = cord.GetComponentInChildren<Renderer>(true); b.arcs = new Transform[TaserDart.ARCS]; for (int i = 0; i < TaserDart.ARCS; i++) b.arcs[i] = Thing(back, s, "Arc" + i % 2, "Arc" + i);
            Color white = Color.white, blue = Hue("#8fe4ff"), deep = Hue("#4aa0ff"), gold = Hue("#ffe08a"), red = Hue("#ff5a4a"), dust = Hue("#e0dae6"), grey = Hue("#c8c8d8");
            b.glints = Fx(back, "Glints", Vector3.zero, "ray size .04 .10 life .14 .28 speed .4 1.2 stretch .2 ball .02 solid .6 most 30", white, gold);
            b.puffs = Fx(back, "Puffs", Vector3.zero, "smoke size .12 .26 grow 1.8 life .3 .6 speed .3 .9 up .15 spin 40 ball .06 solid .9 alpha .7 most 24", dust, grey);
            b.sparks = Fx(back, "Sparks", Vector3.zero, "bolt size .06 .20 life .10 .26 speed .6 2.8 spin 90 turned ball .06 solid .6 most 120", blue, white);
            b.smoke = Fx(back, "Smoke", Vector3.zero, "smoke size .14 .34 grow 2.4 life .7 1.4 speed .05 .4 up .5 spin 40 ball .10 solid .8 alpha .7 most 24", grey, white);
            b.rings = Fx(back, "Rings", Vector3.zero, "ring size .5 .9 grow 2.8 life .22 .42 speed 0 .04 ball .03 solid .4 most 12", blue, deep);
            b.ouch = Fx(back, "Ouch", Vector3.zero, "star size .05 .10 life .3 .6 speed .5 1.4 gravity .2 spin 160 ball .03 solid 1 most 14", gold, red);
            b.pips = Fx(back, "Pips", Vector3.zero, "ring size .06 .12 grow 2.6 life .2 .35 speed 0 .02 ball .01 solid .5 most 6", red, white);
            b.fx = Speaker(back); b.voice = Speaker(back);
            b.rummage = Heard(s, "Rummage"); b.pop = Heard(s, "Pop"); b.wind = Heard(s, "Wind"); b.pip = Heard(s, "Pip"); b.skitter = Heard(s, "Skitter"); b.swat = Heard(s, "Swat"); b.tug = Heard(s, "Tug"); b.turn = Heard(s, "Dial"); b.ding = Heard(s, "Ding");
            b.fire = Heard(s, "Fire"); b.tok = Heard(s, "Tok"); b.zap = Heard(s, "Zap"); b.fizz = Heard(s, "Fizz"); b.reel = Heard(s, "Reel"); b.snap = Heard(s, "Snap"); b.shake = Heard(s, "Shake");
            back.gameObject.SetActive(false);
            s.star = b.gun; s.turn = 58f;
            return b;
        }
    }
}
