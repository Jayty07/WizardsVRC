using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Grove Stag: the wood, him and everybody who lives on him, the trunks he goes past, and what comes up where he's been.</summary>
        private static UdonSharpBehaviour BuildGroveStag(Transform root, SpellFilm s)
        {
            var deep = Child(root, "World", Vector3.zero);
            var g = UdonSharpUndo.AddComponent<GroveStag>(root.gameObject);
            g.world = deep.gameObject;
            var w = Puppet(deep, s, "Wood", 2994); g.wood = w; g.floor = Joint(w, "Floor"); g.stone = Joint(w, "Stone"); g.trunks = Joints(w, "Trunk", 6);
            var ring = new List<Transform>();
            foreach (var q in w.GetComponentsInChildren<Transform>(true)) if (q.name.StartsWith("Cap")) ring.Add(q);
            g.caps = ring.ToArray();
            var he = Puppet(deep, s, "Stag"); g.stag = he; g.he = Acts(he, s); g.head = Joint(he, "Head"); g.antlers = Joint(he, "Antlers"); g.birds = Joints(he, "Bird", 4); g.wingL = Joints(he, "WingL", 4); g.wingR = Joints(he, "WingR", 4);
            g.poles = new Transform[5];
            for (int i = 0; i < 5; i++) g.poles[i] = Thing(deep, s, "Pole", "Pole" + i);
            g.shoots = Puppet(deep, s, "Shoots"); g.shoot = Joints(g.shoots, "Shoot", 6);
            g.shadow = Night(deep, s);
            Color leaf = Hue("#7fae3e"), rust = Hue("#d98a3a"), earth = Hue("#6b4a30"), pale = Hue("#f2ead6");
            g.leaves = Fx(deep, "Leaves", Vector3.zero, "leaf size .08 .17 life 1.2 2.4 speed .4 2.6 gravity .16 waver .7 spin 280 ball .5 solid .95 most 130", leaf, rust);
            g.dust = Fx(deep, "Dust", Vector3.zero, "smoke size .22 .5 grow 2 life .4 .9 speed .3 1.4 up .2 spin 40 ball .25 solid .85 alpha .55 most 70", Hue("#a08c62"), Hue("#d8c89c"));
            g.breath = Fx(deep, "Breath", Vector3.zero, "steam size .12 .30 grow 2.2 life .5 1 speed .8 2.2 up .2 spin 30 cone .05 14 solid .8 alpha .7 most 50", Color.white, pale);
            g.motes = Fx(deep, "Motes", Vector3.zero, "dot size .02 .05 life 2.4 4 speed 0 .1 up .05 waver .4 rate 18 ball 2.2 solid .3 most 70", Hue("#ffeaa0"), Hue("#c8f08a"));
            g.chirps = Fx(deep, "Chirps", Vector3.zero, "note size .10 .19 life .7 1.2 speed .3 .8 up .7 waver .4 ball .35 solid .95 most 30", Hue("#ffd45c"), Hue("#7fc4ff"));
            g.stars = Fx(deep, "Stars", Vector3.zero, "star size .14 .32 life .4 .8 speed 1.5 4 spin 160 ball .2 solid .9 most 40", Hue("#ffe58a"), Color.white);
            g.soil = Fx(deep, "Soil", Vector3.zero, "crumb size .05 .13 life .4 .9 speed 1.2 3.4 gravity 1.2 spin 300 ball .15 solid 1 most 110", earth, Hue("#a57a4c"));
            g.fx = Speaker(deep); g.air = Speaker(deep);
            g.birdsong = Heard(s, "Wood"); g.peck = Heard(s, "Peck"); g.fuss = Heard(s, "Fuss"); g.groan = Heard(s, "Groan"); g.creak = Heard(s, "Creak"); g.snort = Heard(s, "Snort"); g.paw = Heard(s, "Paw"); g.bells = Heard(s, "Bell"); g.gallop = Heard(s, "Gallop"); g.rush = Heard(s, "Rush"); g.toss = Heard(s, "Toss"); g.grow = Heard(s, "Grow"); g.cheer = Heard(s, "Cheer"); g.sigh = Heard(s, "Sigh");
            deep.gameObject.SetActive(false);
            s.star = he; s.pose = "Stand"; s.moment = 0.92f; s.turn = 40f;
            return g;
        }
    }
}
