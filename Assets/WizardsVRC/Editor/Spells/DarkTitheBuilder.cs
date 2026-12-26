using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Dark Tithe: the office and what's on its wall, the desk and what's on that, the gentleman, his fin, the chest, the stamp and sixteen coins.</summary>
        private static UdonSharpBehaviour BuildDarkTithe(Transform root, SpellFilm s)
        {
            var firm = Child(root, "World", Vector3.zero);
            var d = UdonSharpUndo.AddComponent<DarkTithe>(root.gameObject);
            d.world = firm.gameObject;
            d.office = Puppet(firm, s, "Office", 2994); d.wall = Joint(d.office, "Wall"); d.point = Joint(d.office, "Point"); d.lines = Joints(d.office, "Line", DarkTithe.LINES);
            d.desk = Puppet(firm, s, "Desk"); d.flame = Joint(d.desk, "Flame"); d.bell = Joint(d.desk, "Bell"); d.knob = Joint(d.desk, "Knob"); d.beads = Joints(d.desk, "Bead", 15);
            d.ledger = Puppet(firm, s, "Ledger"); d.right = Joint(d.ledger, "Right"); d.leaves = Joints(d.ledger, "Leaf", 4);
            d.shark = Puppet(firm, s, "Shark"); d.banks = Acts(d.shark, s); d.head = Joint(d.shark, "Head"); d.fin = Thing(firm, s, "Fin", "Fin");
            d.chest = Puppet(firm, s, "Chest"); d.lid = Joint(d.chest, "Lid"); d.hoard = Joint(d.chest, "Hoard"); d.eyes = Joint(d.chest, "Eyes");
            d.stamp = Thing(firm, s, "Stamp", "Stamp"); d.mark = Thing(firm, s, "Mark", "Mark", 2994);
            d.coins = new Transform[DarkTithe.COINS]; for (int i = 0; i < DarkTithe.COINS; i++) d.coins[i] = Thing(firm, s, "Coin", "Coin" + i);
            d.night = Night(firm, s);
            Color gold = Hue("#ffd45c"), pale = Hue("#fff2c0"), wood = Hue("#8a6248"), dusk = Hue("#7a4a9c");
            d.chips = Fx(firm, "Chips", Vector3.zero, "crumb size .05 .13 life .4 .8 speed .8 2.2 gravity 1.1 spin 400 ball .1 solid 1 most 80", wood, Hue("#c49a70"));
            d.splash = Fx(firm, "Splash", Vector3.zero, "crumb size .08 .22 life .5 1.0 speed 2 5 gravity 1.3 spin 420 cone .3 34 solid 1 most 80", wood, Hue("#c49a70")); d.splash.transform.localRotation = Quaternion.Euler(-90f, 0f, 0f);
            d.glints = Fx(firm, "Glints", Vector3.zero, "star size .16 .34 life .25 .5 speed 0 .2 spin 90 ball .03 solid .5 most 40", pale, gold);
            d.dust = Fx(firm, "Dust", Vector3.zero, "smoke size .3 .7 grow 2 life .5 1 speed .6 1.8 up .2 spin 40 ball .15 solid .85 alpha .55 most 60", Hue("#b8a8a0"), Hue("#e0d4c8"));
            d.drain = Fx(firm, "Drain", Vector3.zero, "wisp size .18 .38 life .5 .9 speed .2 .8 up .7 waver .4 spin 50 ball .35 solid .7 most 40", dusk, gold);
            d.notes = Fx(firm, "Bubbles", Vector3.zero, "coin size .08 .13 life .7 1.1 speed .8 1.4 up .4 gravity .5 spin 300 cone .05 24 solid 1 most 10", gold, pale);
            d.fx = Speaker(firm); d.air = Speaker(firm);
            d.clocks = Heard(s, "Office"); d.finning = Heard(s, "Fin"); d.leaps = Heard(s, "Splash"); d.ahem = Heard(s, "Ahem"); d.opens = Heard(s, "Open"); d.pages = Heard(s, "Pages"); d.bead = Heard(s, "Beads"); d.quill = Heard(s, "Quill"); d.chart = Heard(s, "Chart"); d.glass = Heard(s, "Glass"); d.ding = Heard(s, "Ding"); d.clinks = Heard(s, "Coins"); d.falls = Heard(s, "Fall"); d.stamps = Heard(s, "Stamp"); d.unstick = Heard(s, "Unstick"); d.gulp = Heard(s, "Gulp"); d.burp = Heard(s, "Burp"); d.snap = Heard(s, "Snap");
            firm.gameObject.SetActive(false);
            s.star = d.shark; s.pose = "Audit"; s.moment = 0.93f; s.turn = 24f;
            return d;
        }
    }
}
