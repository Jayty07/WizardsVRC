using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Ember Lance: the squire with his lance, the yard with its tent, rail, pennants and quintain; fire on the point, sand off his heels, splinters.</summary>
        private static UdonSharpBehaviour BuildEmberLance(Transform root, SpellFilm s)
        {
            var show = Child(root, "Show", Vector3.zero);
            var squire = Puppet(show, s, "Squire");
            var yard = Puppet(show, s, "Yard", 2994);
            var film = UdonSharpUndo.AddComponent<EmberLance>(root.gameObject);
            film.show = show.gameObject;
            film.squire = squire;
            film.play = Acts(squire, s);
            film.lance = Joint(squire, "Lance");
            film.point = Joint(squire, "Point");
            film.head = Joint(squire, "Head");
            film.yard = yard;
            film.tent = Joint(yard, "Tent");
            film.flapL = Joint(yard, "FlapL");
            film.flapR = Joint(yard, "FlapR");
            film.post = Joint(yard, "Post");
            film.dummy = Joint(yard, "Dummy");
            film.sack = Joint(yard, "Sack");
            film.rails = Joints(yard, "Rail", 6);
            film.poles = Joints(yard, "Pole", 4);
            film.flags = Joints(yard, "Flag", 4);
            film.tips = Joints(yard, "Tip", 4);
            film.torches = Joints(yard, "Torch", 2);
            film.bales = Joints(yard, "Bale", 2);
            Color deep = Hue("#ff3a08"), gold = Hue("#ffb838");
            film.lit = Fx(film.point, "Lit", Vector3.zero, "flame size .18 .36 grow .3 life .25 .5 speed .1 .3 up .9 rate 60 ball .06 solid .65", deep, gold);
            film.streak = Fx(show, "Streak", Vector3.zero, "ember size .08 .18 grow .2 life .4 .9 speed .2 1 up .3 waver .5 rate 80 ball .12 solid .5", deep, gold);
            film.dust = Fx(show, "Dust", Vector3.zero, "smoke size .2 .5 grow 2 life .4 .8 speed .3 1.2 up .4 spin 40 rate 26 cone .2 60 solid .8 alpha .6", Hue("#cfa468"), Hue("#eacb94"));
            film.chips = Fx(show, "Chips", Vector3.zero, "crumb size .07 .20 grow .8 life .6 1.2 speed 2 7 gravity 1.4 spin 500 ball .15 solid 1 most 90", Hue("#f7e6bd"), Hue("#d8311f"));
            film.embers = Fx(show, "Embers", Vector3.zero, "ember size .08 .2 grow .3 life .6 1.5 speed .8 3.6 up .7 waver .9 ball .2 solid .45 most 140", deep, gold);
            film.blast = Fx(show, "Blast", Vector3.zero, "flame size .5 1.1 grow .4 life .3 .6 speed 1.2 3.4 up .8 ball .25 solid .6 most 60", deep, gold);
            film.stars = Fx(show, "Stars", Vector3.zero, "star size .14 .26 grow .6 life .7 1.2 speed .5 1.2 waver .8 spin 200 ball .3 solid .7 most 30", Hue("#ffe45a"), Color.white);
            film.voice = Speaker(show);
            film.horn = Heard(s, "Horn");
            film.bonk = Heard(s, "Bonk");
            film.visor = Heard(s, "Visor");
            film.gallop = Heard(s, "Gallop");
            film.yell = Heard(s, "Yell");
            film.shatter = Heard(s, "Shatter");
            show.gameObject.SetActive(false);
            s.star = squire;
            s.pose = "Tilt";
            s.moment = 0.62f;
            s.turn = 38f;
            return film;
        }
    }
}
