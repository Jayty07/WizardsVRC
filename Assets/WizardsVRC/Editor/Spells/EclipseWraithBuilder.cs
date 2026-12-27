using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Eclipse Wraith: a sundial with a pool in it, a heron, fourteen quills for its umbrella, three fish, the sun, and something to put in front of it.</summary>
        private static UdonSharpBehaviour BuildEclipseWraith(Transform root, SpellFilm s)
        {
            var noon = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<EclipseWraith>(root.gameObject);
            b.world = noon.gameObject;
            b.plaza = Puppet(noon, s, "Plaza", 2980); b.shade = Joint(b.plaza, "Shade"); b.pillars = Joints(b.plaza, "Pillar", 6);     // (before the dark, so that it falls on this too)
            b.wraith = Puppet(noon, s, "Wraith"); b.bird = Acts(b.wraith, s); b.body = Joint(b.wraith, "Body"); b.back = Joint(b.wraith, "Back"); b.head = Joint(b.wraith, "Head");
            b.quills = new Transform[EclipseWraith.QUILLS]; for (int i = 0; i < EclipseWraith.QUILLS; i++) b.quills[i] = Thing(noon, s, "Quill", "Quill" + i);
            b.fish = new Transform[EclipseWraith.FISH]; b.fins = new Transform[EclipseWraith.FISH]; for (int i = 0; i < EclipseWraith.FISH; i++) { b.fish[i] = Puppet(noon, s, "Fish"); b.fish[i].name = "Fish" + i; b.fins[i] = Joint(b.fish[i], "Fin"); }
            b.disc = Puppet(noon, s, "Sun", 2994); b.rays = Joint(b.disc, "Rays"); b.corona = Puppet(noon, s, "Corona", 2994); b.moon = Joint(b.corona, "Moon"); b.fire = Joint(b.corona, "Fire"); b.fire2 = Joint(b.corona, "Fire2");
            b.cut = Thing(noon, s, "Cut", "Cut"); b.ink = Thing(noon, s, "Ink", "Ink");
            b.night = Night(noon, s);
            Color dusk = Hue("#4a3f78"), black = Hue("#2a2440"), sun = Hue("#ffe08a"), white = Hue("#f4f6ff"), water = Hue("#a8dcea");
            b.feathers = Fx(noon, "Feathers", Vector3.zero, "feather size .12 .26 life 1.0 1.9 speed .5 1.6 gravity .10 waver .5 spin 160 ball .35 solid .95 most 60", black, dusk);
            b.drops = Fx(noon, "Drops", Vector3.zero, "drop size .04 .10 life .35 .6 speed 1 2.2 gravity .8 cone .12 28 solid .9 most 40", water, Color.white);
            b.drops.transform.rotation = Quaternion.LookRotation(Vector3.up);
            b.motes = Fx(noon, "Motes", Vector3.zero, "spark size .06 .16 life .5 1.1 speed .4 1.8 up .5 waver .3 spin 100 ball .25 solid .5 most 80", sun, white);
            b.stream = Fx(noon, "Stream", Vector3.zero, "wisp size .24 .46 life .28 .5 speed 0 .15 spin 80 ball .05 solid .6 most 150", white, sun);
            b.burst = Fx(noon, "Burst", Vector3.zero, "ray size 1.4 2.4 life .25 .45 speed 0 .05 spin 60 ball .05 solid .4 alpha .8 most 8", white, sun);
            b.stars = Fx(noon, "Stars", Vector3.zero, "star size .05 .14 life .6 1.2 speed 0 .02 spin 20 ball .3 solid .8 most 30", white, sun);
            b.fx = Speaker(noon); b.air = Speaker(noon);
            b.noon = Heard(s, "Noon"); b.down = Heard(s, "Down"); b.step = Heard(s, "Step"); b.crickets = Heard(s, "Night"); b.birds = Heard(s, "Day"); b.whoomp = Heard(s, "Whoomp"); b.shut = Heard(s, "Shut"); b.eclipse = Heard(s, "Moon"); b.stance = Heard(s, "Stance"); b.drip = Heard(s, "Drip"); b.slash = Heard(s, "Slash"); b.click = Heard(s, "Click"); b.bursts = Heard(s, "Burst"); b.light_ = Heard(s, "Light"); b.snap = Heard(s, "Snap"); b.gulp = Heard(s, "Gulp"); b.splash = Heard(s, "Splash");
            noon.gameObject.SetActive(false);
            s.star = b.wraith; s.pose = "Cocked"; s.moment = 0.5f; s.turn = 40f;
            return b;
        }
    }
}
