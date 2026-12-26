using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Molten Behemoth: the rhinoceros, the same one gone cold, the crust it breaks and the cliff behind, nine spurs; rock, sparks, steam and lava.</summary>
        private static UdonSharpBehaviour BuildMoltenBehemoth(Transform root, SpellFilm s)
        {
            var b = UdonSharpUndo.AddComponent<MoltenBehemoth>(root.gameObject);
            var place = Child(root, "Place", Vector3.zero);
            b.place = place.gameObject;
            b.field = Puppet(place, s, "Field", 2994);
            b.pool = Joint(b.field, "Pool"); b.fall = Joint(b.field, "Fall"); b.whet = Joint(b.field, "Whet");
            b.lids = Joints(b.field, "Lid", 5); b.slabs = Joints(b.field, "Slab", 22); b.stubs = Joints(b.field, "Stub", 4);
            var cliff = new List<Transform>();
            foreach (var j in b.field.GetComponentsInChildren<Transform>(true)) if (j.name.StartsWith("Col")) cliff.Add(j);
            b.cliff = cliff.ToArray();
            b.rhino = Puppet(place, s, "Rhino");
            b.acting = Acts(b.rhino, s);
            b.horn = Joint(b.rhino, "Horn"); b.brow = Joint(b.rhino, "Eye"); b.jaw = Joint(b.rhino, "Jaw");
            b.statue = Puppet(place, s, "Statue");
            b.spurs = new Transform[9];
            for (int i = 0; i < b.spurs.Length; i++) b.spurs[i] = Thing(place, s, "Spur", "Spur" + i);
            Color hot = Hue("#ff4606"), gold = Hue("#ffbe3e"), rock = Hue("#3a2a2c"), dirt = Hue("#5a4644");
            b.chunks = Fx(place, "Chunks", Vector3.zero, "crumb size .10 .34 grow .9 life .7 1.4 speed 2 6.5 gravity 1.5 spin 420 ball .7 solid 1 most 200", rock, dirt);
            b.dust = Fx(place, "Dust", Vector3.zero, "smoke size .5 1.2 grow 2 life .6 1.3 speed 1 3.4 up .2 spin 40 ball .7 solid .8 alpha .5 most 120", Hue("#4a3b3c"), Hue("#86706c"));
            b.filings = Fx(place, "Filings", Vector3.zero, "dot size .04 .10 grow .3 life .3 .7 speed 2.5 7 gravity 1.2 stretch 3.4 ball .05 solid .35 most 220", gold, Color.white);
            b.breath = Fx(b.jaw, "Breath", new Vector3(0f, 0.05f, 0.75f), "smoke size .18 .4 grow 2.2 life .5 1.1 speed .6 1.6 up .4 spin 30 rate 9 cone .08 26 solid .8 alpha .5", Hue("#4b4046"), Hue("#8a7c7c"));
            b.gush = Fx(place, "Gush", Vector3.zero, "flame size .4 1 grow .3 life .3 .7 speed 1.4 4 up 1.6 cone .4 26 solid .7 most 260", hot, gold);
            b.gush.transform.localRotation = Quaternion.LookRotation(Vector3.up, Vector3.forward);
            b.spray = Fx(place, "Spray", Vector3.zero, "ember size .08 .22 grow .4 life .6 1.4 speed 2 7 gravity 1.2 cone .4 36 solid .65 most 320", hot, gold);
            b.spray.transform.localRotation = Quaternion.LookRotation(Vector3.up, Vector3.forward);
            b.steam = Fx(place, "Steam", Vector3.zero, "smoke size .5 1.1 grow 2.2 life .7 1.4 speed .3 1 up 1.3 waver .3 spin 30 rate 60 ball 1.1 solid .8 alpha .7 most 160", Hue("#cfd2d8"), Color.white);
            b.haze = Fx(place, "Haze", Vector3.zero, "ember size .05 .12 grow .3 life 1 2.2 speed .1 .5 up 1.1 waver .8 rate 22 ball 2 solid .5", hot, gold);
            b.from = Speaker(place);
            b.breaks = Heard(s, "Break"); b.bellow = Heard(s, "Bellow"); b.grate = Heard(s, "Whet"); b.snort = Heard(s, "Snort"); b.slam = Heard(s, "Slam"); b.spur = Heard(s, "Spur"); b.cool = Heard(s, "Cool");
            place.gameObject.SetActive(false);
            s.star = b.rhino; s.pose = "Whet"; s.moment = 0.78f; s.turn = 42f;
            return b;
        }
    }
}
