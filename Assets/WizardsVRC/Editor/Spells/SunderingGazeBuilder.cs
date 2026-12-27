using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Sundering Gaze: the case with the shop in it, the optician, his wheel of lenses, the eye that's seen through it; and seven panes for each of them to lose.</summary>
        private static UdonSharpBehaviour BuildSunderingGaze(Transform root, SpellFilm s)
        {
            var shop = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<SunderingGaze>(root.gameObject);
            b.world = shop.gameObject;
            b.case_ = Puppet(shop, s, "Case", 2994); b.lid = Joint(b.case_, "Lid"); b.counter = Joint(b.case_, "Counter"); b.bell = Joint(b.case_, "Bell"); b.stool = Joint(b.case_, "Stool"); b.seat = Joint(b.case_, "Seat"); b.lamp = Joint(b.case_, "Lamp");
            b.owl = Puppet(shop, s, "Owl"); b.tests = Acts(b.owl, s); b.head = Joint(b.owl, "Head"); Joint(b.owl, "LidL").position = Joint(b.owl, "LidAtL").position; Joint(b.owl, "LidR").position = Joint(b.owl, "LidAtR").position;
            b.stand = Puppet(shop, s, "Wheel"); b.wheel = Joint(b.stand, "Spokes");
            b.bigEye = Puppet(shop, s, "BigEye"); b.iris = Joint(b.bigEye, "Iris"); b.pupil = Joint(b.bigEye, "Pupil"); b.eyelid = Joint(b.bigEye, "Lid"); b.iris.position = Joint(b.bigEye, "IrisAt").position; b.eyelid.position = Joint(b.bigEye, "LidAt").position;      // (they're made apart, so as not to be in each other's shade)
            int most = SunderingGaze.MOST, each = SunderingGaze.EACH; b.wards = new Transform[most]; b.cracks = new Transform[most]; b.panes = new Transform[most * each]; b.paneAt = new Vector3[each];
            for (int i = 0; i < most; i++) { b.wards[i] = Puppet(shop, s, "Pane"); b.wards[i].name = "Ward" + i; b.cracks[i] = Joint(b.wards[i], "Cracks"); var p = Joints(b.wards[i], "Pane", each); for (int k = 0; k < each; k++) { b.panes[i * each + k] = p[k]; b.paneAt[k] = p[k].localPosition; } }
            b.halos = new Transform[SunderingGaze.HALOS]; for (int i = 0; i < SunderingGaze.HALOS; i++) b.halos[i] = Thing(shop, s, "Halo", "Halo" + i);
            Color gold = Hue("#ffd878"), blue = Hue("#a9c8ff"), violet = Hue("#b8a4ff"), plush = Hue("#c9b8a8");
            b.dust = Fx(shop, "Dust", Vector3.zero, "smoke size .35 .7 grow 1.9 life .5 1.0 speed .4 1.2 up .15 spin 35 ball .2 solid .9 alpha .6 most 50", plush, Color.white);
            b.glints = Fx(shop, "Glints", Vector3.zero, "star size .05 .13 life .25 .5 speed .4 1.3 spin 120 ball .06 solid .8 most 60", Color.white, gold);
            b.bits = Fx(shop, "Bits", Vector3.zero, "spark size .06 .16 life .4 .9 speed 1.2 3.6 gravity .5 spin 200 ball .3 solid .75 most 90", violet, Color.white);
            b.looks = Fx(shop, "Looks", Vector3.zero, "eye size .14 .22 life .4 .7 speed .1 .3 ball .15 solid .95 most 12", gold, blue);
            b.shine = Fx(shop, "Shine", Vector3.zero, "ray size .7 1.1 life .25 .4 speed 0 .05 spin 60 ball .01 solid .35 alpha .7 most 6", gold, Color.white);
            b.fx = Speaker(shop); b.air = Speaker(shop);
            b.thud = Heard(s, "Thud"); b.hinge = Heard(s, "Hinge"); b.ding = Heard(s, "Bell"); b.spin = Heard(s, "Spin"); b.hoot = Heard(s, "Hoot"); b.swing = Heard(s, "Swing"); b.one = Heard(s, "One"); b.two = Heard(s, "Two"); b.lock_ = Heard(s, "Lock"); b.gaze = Heard(s, "Gaze"); b.crack = Heard(s, "Crack"); b.shatter = Heard(s, "Shatter"); b.whirl = Heard(s, "Whirl"); b.snap = Heard(s, "Snap");
            shop.gameObject.SetActive(false);
            s.star = b.owl; s.pose = "Stare"; s.moment = 0.4f; s.turn = 18f;
            return b;
        }
    }
}
