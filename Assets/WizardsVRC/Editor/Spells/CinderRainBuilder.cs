using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Cinder Rain: the tortoise under its volcano, the islet, eight cinders and a pit for each of four; smoke, lava, sand and sparks.</summary>
        private static UdonSharpBehaviour BuildCinderRain(Transform root, SpellFilm s)
        {
            var it = UdonSharpUndo.AddComponent<CinderRain>(root.gameObject);
            Transform on = Child(root, "Stage", Vector3.zero);
            it.stage = on.gameObject;
            it.beast = Puppet(on, s, "Tortoise");
            it.body = Acts(it.beast, s);
            it.summit = Joint(it.beast, "Lake");
            it.face = Joint(it.beast, "Eye");
            it.islet = Puppet(on, s, "Islet", 2994);
            it.beach = Joint(it.islet, "Beach");
            it.rocks = Joints(it.islet, "Rock", 6);
            it.palms = Joints(it.islet, "Palm", 2);
            it.fronds = Joints(it.islet, "Frond", 2);
            it.runs = Joints(it.islet, "Run", 5);
            it.bombs = new Transform[8];
            for (int i = 0; i < 8; i++) it.bombs[i] = Thing(on, s, "Bomb", "Bomb" + i);
            it.pits = new Transform[4];
            for (int i = 0; i < 4; i++) it.pits[i] = Thing(on, s, "Pit", "Pit" + i, 2994);
            var black = Hue("#2e2830"); var grey = Hue("#6d6268"); var fire = Hue("#ff4808"); var gold = Hue("#ffc044");
            it.fumes = Fx(on, "Fumes", Vector3.zero, "smoke size .25 .55 grow 2.6 life 1.2 2.2 speed .2 .6 up .9 waver .3 spin 30 rate 12 ball .12 solid .9 alpha .75", black, grey);
            it.spout = Fx(it.summit, "Spout", new Vector3(0f, 0.05f, 0f), "flame size .25 .55 grow .3 life .3 .6 speed .4 1.4 up 1.8 rate 46 ball .14 solid .7", fire, gold);
            it.spray = Fx(on, "Spray", Vector3.zero, "ember size .10 .26 grow .4 life .7 1.5 speed 2.6 8 gravity 1.2 cone .12 34 solid .7 most 260", fire, gold);
            it.spray.transform.localRotation = Quaternion.LookRotation(Vector3.up, Vector3.forward);
            it.trail = Fx(on, "Trail", Vector3.zero, "flame size .28 .60 grow .2 life .35 .7 speed .1 .4 up .3 ball .08 solid .7 most 400", fire, gold);
            it.sand = Fx(on, "Sand", Vector3.zero, "dot size .05 .13 grow .8 life .5 .9 speed .3 1.4 gravity 1.3 rate 260 ball 1.05 solid .95 most 400", Hue("#3a3440"), Hue("#6a6070"));
            it.splash = Fx(on, "Splash", Vector3.zero, "ember size .10 .28 grow .3 life .5 1.2 speed 2 6 gravity 1.2 ball .3 solid .6 most 300", fire, gold);
            it.blaze = Fx(on, "Blaze", Vector3.zero, "flame size .5 1.1 grow .3 life .45 .9 speed .3 1.6 up 1.6 ball .45 solid .7 most 160", fire, gold);
            it.puff = Fx(on, "Puff", Vector3.zero, "smoke size .5 1.2 grow 2.2 life 1 1.9 speed .6 2.4 up 1 waver .3 spin 40 ball .3 solid .9 alpha .8 most 80", black, grey);
            it.ear = Speaker(on);
            it.wake = Heard(s, "Wake"); it.yawn = Heard(s, "Yawn"); it.belch = Heard(s, "Belch"); it.erupt = Heard(s, "Erupt"); it.falling = Heard(s, "Fall"); it.land = Heard(s, "Land");
            on.gameObject.SetActive(false);
            s.star = it.beast; s.pose = "Grumble"; s.moment = 0.51f; s.turn = 40f;
            return it;
        }
    }
}
