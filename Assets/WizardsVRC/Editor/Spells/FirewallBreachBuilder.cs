using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Firewall Breach: a cellar, who's in it (and his sister), what's on the wall, their wall (twenty-four bricks), what goes through it, eight windows, and an arm with a plate.</summary>
        private static UdonSharpBehaviour BuildFirewallBreach(Transform root, SpellFilm s)
        {
            var cellar = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<FirewallBreach>(root.gameObject);
            b.world = cellar.gameObject; b.night = Night(cellar, s);
            b.den = Thing(cellar, s, "Den", "Den"); b.chair = Thing(cellar, s, "Chair", "Chair"); b.mum = Thing(cellar, s, "Mum", "Mum");
            b.ram = Puppet(cellar, s, "Ram"); b.types = Acts(b.ram, s); b.brow = Joint(b.ram, "Head"); Joint(b.ram, "Shut").localPosition = Joint(b.ram, "ShutAt").localPosition;
            b.lamb = Puppet(cellar, s, "Lamb"); b.helps = Acts(b.lamb, s); b.curl = Joint(b.lamb, "Head"); Joint(b.lamb, "Shut").localPosition = Joint(b.lamb, "ShutAt").localPosition;
            b.screen = Puppet(cellar, s, "Screen"); b.pages = Joints(b.screen, "Code", 2); b.nums = Joints(b.screen, "Num", 4); b.bar = Joint(b.screen, "Bar"); b.fill = Joint(b.screen, "Fill"); b.inn = Joint(b.screen, "In");
            b.bricks = Puppet(cellar, s, "Bricks"); b.wall = Joints(b.bricks, "B", FirewallBreach.WALL);
            b.charger = Thing(cellar, s, "Charger", "Charger"); b.windows = Puppet(cellar, s, "Windows"); b.panes = Joints(b.windows, "Win", FirewallBreach.WINDOWS);
            Color white = Color.white, green = Hue("#5dffa0"), mint = Hue("#c8ffe0"), ember = Hue("#ffb040"), red = Hue("#ff5a30"), gold = Hue("#ffe27a"), dust = Hue("#d8b8a8"), key = Hue("#e8e4de"), crumb = Hue("#d89a58");
            b.keys = Fx(cellar, "Keys", Vector3.zero, "crumb size .05 .09 life .7 1.2 speed 1.4 3.4 gravity .9 spin 300 turned cone 34 .12 solid 1 most 40", key, green); b.keys.transform.rotation = Quaternion.LookRotation(Vector3.up);
            b.bits = Fx(cellar, "Bits", Vector3.zero, "dot size .05 .12 life .4 .9 speed .3 1.6 up .4 ball .16 solid .6 most 110", green, mint);
            b.embers = Fx(cellar, "Embers", Vector3.zero, "ember size .06 .16 life .5 1.1 speed .4 2.4 up .9 spin 90 ball .20 solid .6 most 90", ember, red);
            b.dust = Fx(cellar, "Dust", Vector3.zero, "smoke size .5 1.0 grow 2.0 life .7 1.3 speed .6 2.0 up .2 spin 30 ball .5 solid .9 alpha .7 most 24", dust, white);
            b.pops = Fx(cellar, "Pops", Vector3.zero, "spark size .06 .14 life .2 .45 speed .8 2.0 ball .12 solid .7 most 60", white, gold);
            b.stars = Fx(cellar, "Stars", Vector3.zero, "star size .13 .15 life .35 .45 speed 0 .02 spin 160 ball .01 solid .6 most 4", mint, white);
            b.crumbs = Fx(cellar, "Crumbs", Vector3.zero, "crumb size .02 .045 life .4 .7 speed .3 .8 gravity .7 spin 200 ball .03 solid 1 most 20", crumb, crumb);
            b.fx = Speaker(cellar); b.voice = Speaker(cellar);
            b.boot = Heard(s, "Boot"); b.creak = Heard(s, "Creak"); b.knuckles = Heard(s, "Knuckles"); b.type = Heard(s, "Type"); b.mash = Heard(s, "Mash"); b.baa = Heard(s, "Baa"); b.tick = Heard(s, "Tick"); b.stuck = Heard(s, "Stuck"); b.drum = Heard(s, "Drum"); b.butt = Heard(s, "Butt"); b.yes = Heard(s, "Yes"); b.build = Heard(s, "Bricks"); b.charge = Heard(s, "Charge"); b.breach = Heard(s, "Breach"); b.pop = Heard(s, "Pop"); b.err = Heard(s, "Err"); b.door = Heard(s, "Door"); b.click = Heard(s, "Click"); b.call = Heard(s, "Mum"); b.munch = Heard(s, "Munch");
            cellar.gameObject.SetActive(false);
            s.star = b.ram; s.pose = "Crack"; s.moment = 0.5f; s.turn = 16f;
            return b;
        }
    }
}
