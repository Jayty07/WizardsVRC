using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Gatling Storm: a barn, a yard; a hen in two halves with a bellows between them (so that one can keep still); what she lays; what that looks like afterwards; and the one that hatches.</summary>
        private static UdonSharpBehaviour BuildGatlingStorm(Transform root, SpellFilm s)
        {
            var farm = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<GatlingStorm>(root.gameObject);
            b.world = farm.gameObject;
            b.barn = Puppet(farm, s, "Barn"); b.doorL = Joint(b.barn, "DoorL"); b.doorR = Joint(b.barn, "DoorR"); b.vane = Joint(b.barn, "Vane"); b.yard = Thing(farm, s, "Yard", "Yard");
            b.hen = Puppet(farm, s, "Hen"); b.works = Acts(b.hen, s); b.collar = Joint(b.hen, "Neck"); b.gun = Joint(b.hen, "Gun"); b.barrels = Joint(b.hen, "Barrels"); b.vent = Joint(b.hen, "Vent"); b.lamps = Joints(b.hen, "Lamp", GatlingStorm.SHOTS);
            b.crest = Puppet(farm, s, "HenHead"); b.looks = Acts(b.crest, s); b.gyro = Joint(b.crest, "Gyro"); Joint(b.crest, "Shut").localPosition = Joint(b.crest, "ShutAt").localPosition; b.bellows = Thing(farm, s, "Bellows", "Bellows");
            b.loader = Puppet(farm, s, "Loader"); b.dots = Joints(b.loader, "Dot", GatlingStorm.DOTS); b.sight = Thing(farm, s, "Sight", "Sight"); b.laser = Thing(farm, s, "Laser", "Laser");
            b.eggs = new Transform[GatlingStorm.AIR]; for (int i = 0; i < GatlingStorm.AIR; i++) b.eggs[i] = Thing(farm, s, "Egg", "Egg" + i);
            b.fried = new Transform[GatlingStorm.SHOTS]; for (int i = 0; i < GatlingStorm.SHOTS; i++) b.fried[i] = Thing(farm, s, "Fried", "Fried" + i);
            b.shells = Puppet(farm, s, "Shells"); b.low = Joint(b.shells, "Low"); b.top = Joint(b.shells, "Top"); b.chick = Puppet(farm, s, "Chick"); b.wingL = Joint(b.chick, "WingL"); b.wingR = Joint(b.chick, "WingR"); b.key = Joint(b.chick, "Key");
            Color white = Color.white, straw = Hue("#ffe08a"), dust = Hue("#e2c8a4"), fire = Hue("#ffc24a"), hot = Hue("#ff7a2a"), grey = Hue("#c8c4cc"), brass = Hue("#ffcf5a"), yellow = Hue("#ffc21a");
            b.dust = Fx(farm, "Dust", Vector3.zero, "smoke size .3 .7 grow 2.2 life .6 1.2 speed .5 1.8 up .25 spin 40 ball .22 solid .9 alpha .7 most 50", dust, white);
            b.flash = Fx(farm, "Flash", Vector3.zero, "flame size .14 .34 life .08 .18 speed 1.0 5.0 stretch .3 cone 16 .05 solid .4 most 50", fire, hot);
            b.smoke = Fx(farm, "Smoke", Vector3.zero, "smoke size .16 .40 grow 2.2 life .6 1.2 speed .1 .8 up .5 spin 40 ball .10 solid .8 alpha .7 most 60", grey, white);
            b.cases = Fx(farm, "Cases", Vector3.zero, "crumb size .05 .07 life .6 .9 speed 1.2 2.2 gravity .9 spin 420 turned ball .03 solid 1 most 40", brass, white);
            b.yolk = Fx(farm, "Yolk", Vector3.zero, "drop size .06 .15 life .35 .7 speed .8 2.8 gravity .7 cone 48 .06 solid 1 most 90", yellow, white);
            b.bangs = Fx(farm, "Bangs", Vector3.zero, "bang size .5 1.3 grow 1.5 life .18 .36 speed .3 1.6 spin 60 ball .35 solid .5 most 40", fire, white);
            b.feathers = Fx(farm, "Feathers", Vector3.zero, "feather size .10 .20 life 1.0 1.9 speed .6 2.4 gravity .14 waver .5 spin 120 ball .20 solid 1 most 40", white, straw);
            b.bits = Fx(farm, "Bits", Vector3.zero, "crumb size .03 .08 life .5 .9 speed .8 2.6 gravity .7 spin 260 turned ball .14 solid 1 most 50", white, straw);
            b.fx = Speaker(farm); b.voice = Speaker(farm); b.hum = Speaker(farm);
            b.rattle = Heard(s, "Rattle"); b.doors = Heard(s, "Doors"); b.thud = Heard(s, "Thud"); b.servo = Heard(s, "Servo"); b.boot = Heard(s, "Boot"); b.load = Heard(s, "Load"); b.ding = Heard(s, "Ding"); b.buk = Heard(s, "Buk"); b.bukbuk = Heard(s, "BukBuk"); b.sway = Heard(s, "Sway"); b.locks = Heard(s, "Lock"); b.hatch = Heard(s, "Hatch"); b.spin = Heard(s, "Spin"); b.whirr = Heard(s, "Whirr"); b.tick = Heard(s, "Tick"); b.shot = Heard(s, "Shot"); b.splat = Heard(s, "Splat"); b.bang = Heard(s, "Bang"); b.down = Heard(s, "Down"); b.gawk = Heard(s, "Gawk"); b.plop = Heard(s, "Plop"); b.hatches = Heard(s, "Hatches"); b.peep = Heard(s, "Peep"); b.tiny = Heard(s, "Small");
            farm.gameObject.SetActive(false);
            s.star = b.crest; s.pose = "Buk"; s.moment = 0.3f; s.turn = 32f;
            return b;
        }
    }
}
