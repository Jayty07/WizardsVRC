using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Pyre Hawk: the bird, its wingtips alight; the tower with its beacon, bell and banner; the tail it falls with, the blast, a few feathers.</summary>
        private static UdonSharpBehaviour BuildPyreHawk(Transform root, SpellFilm s)
        {
            Transform scene = Child(root, "Scene", Vector3.zero), hawk = Puppet(scene, s, "Hawk"), tower = Puppet(scene, s, "Tower", 2994);
            Color ember = Hue("#ff3c06"), amber = Hue("#ffb02c"), straw = Hue("#ffe9a0");
            var h = UdonSharpUndo.AddComponent<PyreHawk>(root.gameObject);
            h.scene = scene.gameObject;
            h.hawk = hawk; h.wings = Acts(hawk, s); h.brow = Joint(hawk, "Eye"); h.tipL = Joint(hawk, "TipL"); h.tipR = Joint(hawk, "TipR");
            h.tower = tower; h.keep = Joint(tower, "Keep"); h.crag = Joint(tower, "Crag"); h.beacon = Joint(tower, "Beacon"); h.logs = Joint(tower, "Fire"); h.bell = Joint(tower, "Bell"); h.banner = Joint(tower, "Banner");
            h.beaconFire = Fx(h.beacon, "BeaconFire", new Vector3(0f, 0.85f, 0f), "flame size .35 .75 grow .25 life .45 .9 speed .2 .7 up 2.1 waver .2 rate 58 ball .2 solid .7", ember, amber);
            h.beaconSmoke = Fx(h.beacon, "BeaconSmoke", new Vector3(0f, 0.9f, 0f), "smoke size .3 .6 grow 2.6 life 1.2 2 speed .1 .4 up 1.2 waver .3 spin 30 rate 20 ball .15 solid .9 alpha .7", Hue("#352c32"), Hue("#7a6c70"));
            h.plumeL = Fx(h.tipL, "PlumeL", Vector3.zero, "flame size .2 .42 grow .2 life .3 .6 speed .1 .3 up .5 rate 34 ball .12 solid .65", ember, amber);
            h.plumeR = Fx(h.tipR, "PlumeR", Vector3.zero, "flame size .2 .42 grow .2 life .3 .6 speed .1 .3 up .5 rate 34 ball .12 solid .65", ember, amber);
            h.comet = Fx(scene, "Comet", Vector3.zero, "flame size .5 1.05 grow .15 life .3 .65 speed .1 .5 rate 130 ball .28 solid .65 most 260", ember, amber);
            h.burst = Fx(scene, "Burst", Vector3.zero, "flame size .5 1.2 grow .35 life .35 .8 speed 1.6 5 up .8 ball .3 solid .65 most 160", ember, straw);
            h.burning = Fx(scene, "Burning", Vector3.zero, "flame size .35 .8 grow .25 life .4 .8 speed .1 .6 up 1.9 rate 80 ball .5 solid .7", ember, amber);
            h.quills = Fx(scene, "Quills", Vector3.zero, "feather size .16 .32 life 1.2 2.4 speed .6 2.4 up -.35 waver .8 spin 90 ball .4 solid 1 most 60", Hue("#c22a12"), Hue("#ffa034"));
            h.gust = Fx(scene, "Gust", Vector3.zero, "smoke size .3 .7 grow 2 life .4 .8 speed 1.4 3 spin 40 cone .3 80 solid .7 alpha .4", Hue("#a99890"), Hue("#d8c8b8"));
            h.gust.transform.localRotation = Quaternion.LookRotation(Vector3.up, Vector3.forward);
            h.at = Speaker(scene);
            h.scream = Heard(s, "Scream"); h.cry = Heard(s, "Cry"); h.flaps = Heard(s, "Wings"); h.light = Heard(s, "Light"); h.dive = Heard(s, "Dive"); h.strike = Heard(s, "Strike"); h.bellSound = Heard(s, "Bell");
            scene.gameObject.SetActive(false);
            s.star = hawk; s.pose = "Blaze"; s.moment = 0.26f; s.turn = 34f;
            return h;
        }
    }
}
