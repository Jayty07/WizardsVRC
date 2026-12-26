using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Skyfall Leviathan: a sea in four rings, the fish with her lighthouse, the crown of water she makes, and her shadow.</summary>
        private static UdonSharpBehaviour BuildSkyfallLeviathan(Transform root, SpellFilm s)
        {
            var bay = Child(root, "World", Vector3.zero);
            var l = UdonSharpUndo.AddComponent<SkyfallLeviathan>(root.gameObject);
            l.world = bay.gameObject;
            l.sea = Puppet(bay, s, "Sea", 2994); l.swells = Joints(l.sea, "Swell", 4);
            var f = Puppet(bay, s, "Fish");
            l.beast = f; l.jaw = Joint(f, "Jaw"); l.tongue = Joint(f, "Tongue"); l.eyeL = Joint(f, "EyeL"); l.eyeR = Joint(f, "EyeR"); l.finL = Joint(f, "FinL"); l.finR = Joint(f, "FinR"); l.mast = Joint(f, "Mast"); l.isle = Joint(f, "Isle"); l.beam = Joint(f, "Beam"); l.keeper = Joint(f, "Keeper"); l.hat = Joint(f, "KHead"); l.rod = Joint(f, "KRod"); l.stalk = Joints(f, "Stalk", 4);
            l.jaw.localRotation = Quaternion.Euler(26f, 0f, 0f);       // (for her picture)
            l.crown = Thing(bay, s, "Crown"); l.shade = Thing(bay, s, "Shadow", null, 2994);
            l.storm = Night(bay, s);
            Color sea = Hue("#4c86c8"), foam = Hue("#eefaff");
            l.pour = Fx(bay, "Pour", Vector3.zero, "drop size .06 .14 life .4 .7 speed .1 .8 gravity 1.7 ball .35 stretch 2.4 solid .85 most 160", sea, foam);
            l.spray = Fx(bay, "Spray", Vector3.zero, "drop size .08 .22 life .6 1.3 speed 2.5 8 gravity 1.4 ball .6 stretch 1.4 solid .85 most 240", sea, foam);
            l.foam = Fx(bay, "Foam", Vector3.zero, "splash size .20 .42 life .3 .5 speed 0 .2 ball .25 solid .85 alpha .8 most 50", foam, Color.white);
            l.rain = Fx(bay, "Rain", Vector3.zero, "drop size .04 .08 life .6 .75 speed 0 .5 gravity 2 rate 85 ball 3 stretch 3.4 solid .6 alpha .7 most 80", sea, foam);
            l.bubbles = Fx(bay, "Bubbles", Vector3.zero, "bubble size .06 .20 life .9 1.8 speed .1 .5 up .8 waver .4 ball .35 solid .8 most 50", foam, Hue("#9fe8ff"));
            l.mist = Fx(bay, "Mist", Vector3.zero, "steam size .6 1.3 grow 1.8 life .7 1.5 speed .5 1.8 up .3 spin 25 ball .5 solid .6 alpha .45 most 50", foam, Color.white);
            l.fx = Speaker(bay); l.deep = Speaker(bay);
            l.waves = Heard(s, "Sea"); l.horn = Heard(s, "Horn"); l.bell = Heard(s, "Bell"); l.swell = Heard(s, "Swell"); l.roar = Heard(s, "Roar"); l.splash = Heard(s, "Splash"); l.crash = Heard(s, "Crash"); l.fall = Heard(s, "Fall"); l.gulp = Heard(s, "Gulp"); l.pop = Heard(s, "Pop"); l.thunder = Heard(s, "Thunder");
            bay.gameObject.SetActive(false);
            s.star = f; s.turn = 32f;
            return l;
        }
    }
}
