using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Firewall Breach: whoever casts it, their computer and the three things it has to say, a wall and what burns on it, a pointer, four errors, and what comes away with them.</summary>
        private static UdonSharpBehaviour BuildFirewallBreach(Transform root, SpellFilm s)
        {
            var back = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<FirewallBreach>(root.gameObject);
            b.world = back.gameObject; b.me = Actor(root, back, s, "Draw", "Hover", "Fire");
            b.deck = Puppet(back, s, "Deck"); b.lid = Joint(b.deck, "Lid"); b.fill = Joint(b.deck, "Fill"); b.mast = Joint(b.deck, "Mast"); b.mast1 = Joint(b.deck, "Mast1"); b.wingL = Joint(b.deck, "WingL"); b.wingR = Joint(b.deck, "WingR"); b.dish = Joint(b.deck, "Dish"); b.enter = Joint(b.deck, "Enter");
            b.said = new Transform[3];
            for (int i = 0; i < 3; i++)
            {
                // (On the glass, over the bar.)
                Quaternion leans = Quaternion.Euler(14f, 0f, 0f);
                b.said[i] = Thing(back, s, "Said" + i, "Said" + i); b.said[i].SetParent(b.lid, false); b.said[i].localRotation = leans; b.said[i].localPosition = new Vector3(0f, 0f, 0.002f) + leans * new Vector3(i == 1 ? 0.06f : 0f, 0.180f, -0.0145f);
            }
            b.pointer = Thing(back, s, "Pointer", "Pointer"); b.bricks = new Transform[FirewallBreach.WALL]; for (int i = 0; i < FirewallBreach.WALL; i++) b.bricks[i] = Thing(back, s, "Brick", "Brick" + i); b.fires = new Transform[FirewallBreach.ACROSS]; for (int i = 0; i < FirewallBreach.ACROSS; i++) b.fires[i] = Thing(back, s, "Flames", "Flames" + i);
            b.panes = new Transform[FirewallBreach.PANES]; for (int i = 0; i < FirewallBreach.PANES; i++) b.panes[i] = Thing(back, s, "Pane", "Pane" + i); b.loot = new Transform[FirewallBreach.LOOT]; for (int i = 0; i < FirewallBreach.LOOT; i++) b.loot[i] = Thing(back, s, i % 2 == 0 ? "Shield" : "Blade", "Loot" + i);
            Color white = Color.white, green = Hue("#6dffa0"), cyan = Hue("#8fe4ff"), gold = Hue("#ffe08a"), orange = Hue("#ff9a3c"), red = Hue("#ff4a2a"), dust = Hue("#e0dae6"), grey = Hue("#c8c8d8");
            b.bits = Fx(back, "Bits", Vector3.zero, "rune size .04 .09 life .5 .9 speed .5 1.5 up .4 cone 20 .10 solid 1 most 60", green, white);
            b.dust = Fx(back, "Dust", Vector3.zero, "smoke size .2 .5 grow 2.0 life .5 1.0 speed .4 1.6 up .3 spin 40 ball .3 solid .9 alpha .7 most 40", dust, grey);
            b.embers = Fx(back, "Embers", Vector3.zero, "ember size .05 .13 life .5 1.1 speed 1.0 3.4 gravity .4 spin 120 ball .4 solid .7 most 70", gold, orange);
            b.rings = Fx(back, "Rings", Vector3.zero, "ring size .3 .5 grow 3.0 life .22 .4 speed 0 .04 ball .02 solid .5 most 12", white, cyan);
            b.stars = Fx(back, "Stars", Vector3.zero, "star size .05 .13 life .3 .7 speed .3 1.4 gravity .2 spin 130 ball .08 solid .9 most 70", cyan, gold);
            b.jolts = Fx(back, "Jolts", Vector3.zero, "ray size .05 .14 life .14 .30 speed .8 2.6 stretch .2 ball .04 solid .6 most 50", white, red);
            b.fx = Speaker(back); b.voice = Speaker(back);
            b.swish = Heard(s, "Swish"); b.fold = Heard(s, "Fold"); b.up = Heard(s, "Mast"); b.boot = Heard(s, "Boot"); b.typing = Heard(s, "Typing"); b.stuck = Heard(s, "Stuck"); b.tapping = Heard(s, "Tapping"); b.rap = Heard(s, "Rap"); b.smack = Heard(s, "Smack"); b.yes = Heard(s, "Yes"); b.press = Heard(s, "Enter");
            b.wall = Heard(s, "Wall"); b.glide = Heard(s, "Glide"); b.click = Heard(s, "Click"); b.crumble = Heard(s, "Crumble"); b.hit = Heard(s, "Hit"); b.error = Heard(s, "Error"); b.took = Heard(s, "Loot"); b.creak = Heard(s, "Creak"); b.shut = Heard(s, "Shut"); b.tuck = Heard(s, "Tuck");
            back.gameObject.SetActive(false);
            foreach (int i in new[] { 0, 1 }) b.said[i].localScale = Vector3.one * 0.001f;          // (on its card, it's in)
            s.star = b.deck; s.turn = 205f;
            return b;
        }
    }
}
