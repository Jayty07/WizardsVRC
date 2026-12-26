using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Frost Wyvern: it, the arch and the icicle it slept in, sixteen blades for the furrow it cuts, and the wall at the end of them.</summary>
        private static UdonSharpBehaviour BuildFrostWyvern(Transform root, SpellFilm s)
        {
            var holds = Child(root, "World", Vector3.zero);
            var w = UdonSharpUndo.AddComponent<FrostWyvern>(root.gameObject);
            w.world = holds.gameObject;
            var place = Puppet(holds, s, "Arch", 2994);
            var it = Puppet(holds, s, "Wyvern");
            w.beast = it; w.moves = Acts(it, s); w.head = Joint(it, "Head"); w.muzzle = Joint(it, "Muzzle"); w.clawL = Joint(it, "FootL"); w.clawR = Joint(it, "FootR");
            w.arch = place; w.floor = Joint(place, "Floor"); w.icicle = Joint(place, "Icicle"); w.glare = Joint(place, "Glare");
            w.blocks = Joints(place, "Block", 14); w.spires = Joints(place, "Spire", 6); w.tips = Joints(place, "Tip", 6); w.husks = Joints(place, "Husk", 6);
            w.blades = new Transform[16];
            for (int i = 0; i < 16; i++) w.blades[i] = Thing(holds, s, "Blade", "Blade" + i);
            w.wall = Thing(holds, s, "Wall");
            w.dusk = Night(holds, s);
            Color ice = Hue("#9fe0ff"), white = Color.white, deep = Hue("#5aa2f0");
            w.rime = Fx(holds, "Rime", new Vector3(0f, 0.1f, -0.4f), "snow size .10 .28 life .4 .8 speed 1 3.6 up .4 rate 130 cone 1.8 78 solid .5 most 120", ice, white);
            w.shards = Fx(holds, "Shards", Vector3.zero, "ray size .22 .6 grow .3 life .25 .6 speed 3 9 gravity .5 ball .3 stretch 1.8 solid .4 most 120", ice, white);
            w.breath = Fx(holds, "Breath", Vector3.zero, "smoke size .22 .5 grow 3 life .4 .8 speed 4 7 spin 50 cone .05 13 solid .6 alpha .6 most 70", ice, white);
            w.trail = Fx(it, "Trail", new Vector3(0f, 1.4f, 0f), "snow size .06 .16 grow .4 life .6 1.3 speed 0 .5 up -.4 spin 120 rate 60 ball 1.3 solid .7 most 110", ice, white);
            w.chips = Fx(holds, "Chips", Vector3.zero, "crumb size .06 .17 life .5 1.1 speed 1.8 4.6 gravity 1.4 spin 420 ball .3 solid 1 most 190", deep, Hue("#dff5ff"));
            w.powder = Fx(holds, "Powder", Vector3.zero, "smoke size .28 .6 grow 2.2 life .4 .9 speed .6 2.4 up .5 spin 40 ball .25 solid .7 alpha .6 most 150", Hue("#dcefff"), white);
            w.fall = Fx(holds, "Fall", new Vector3(0f, 2.4f, -1.15f), "drop size .12 .26 life .5 .8 speed 0 .4 gravity 1.2 ball 1.2 solid 1 most 90", ice, white);
            w.glint = Fx(holds, "Glint", Vector3.zero, "spark size 1.2 1.8 grow .2 life .3 .4 speed 0 0 ball .01 solid .3 most 4", ice, white);
            w.sfx = Speaker(holds); w.cry = Speaker(holds);
            w.grow = Heard(s, "Grow"); w.meet = Heard(s, "Meet"); w.eyesOpen = Heard(s, "Eyes"); w.burst = Heard(s, "Burst"); w.scream = Heard(s, "Scream"); w.chirp = Heard(s, "Chirp"); w.call = Heard(s, "Cry"); w.flap = Heard(s, "Flap"); w.swoop = Heard(s, "Swoop"); w.grip = Heard(s, "Grip"); w.scrape = Heard(s, "Scrape"); w.row = Heard(s, "Row"); w.wallUp = Heard(s, "Wall"); w.collapse = Heard(s, "Fall");
            holds.gameObject.SetActive(false);
            s.star = it; s.pose = "Scream"; s.moment = 0.5f; s.turn = 26f;
            return w;
        }
    }
}
