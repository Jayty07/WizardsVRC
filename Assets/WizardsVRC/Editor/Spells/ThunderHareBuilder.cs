using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Thunder Hare: a hill with a race on it, both runners, the lightning, and eight of the streaks he leaves.</summary>
        private static UdonSharpBehaviour BuildThunderHare(Transform root, SpellFilm s)
        {
            var field = Child(root, "World", Vector3.zero);
            var h = UdonSharpUndo.AddComponent<ThunderHare>(root.gameObject);
            h.world = field.gameObject;
            var hill = Puppet(field, s, "Hill", 2994);
            h.hill = hill; h.knoll = Joint(hill, "Knoll"); h.fence = Joint(hill, "Fence"); h.tree = Joint(hill, "Tree"); h.halfL = Joint(hill, "HalfL"); h.halfR = Joint(hill, "HalfR"); h.burrow = Joint(hill, "Burrow"); h.finish = Joint(hill, "Finish"); h.tapeL = Joint(hill, "Tape0"); h.tapeR = Joint(hill, "Tape1");
            var hare = Puppet(field, s, "Hare"); h.hare = hare; h.he = Acts(hare, s);
            var slow = Puppet(field, s, "Tortoise"); h.tortoise = slow; h.him = Acts(slow, s);
            h.bolt = Thing(field, s, "Bolt");
            h.streaks = new Transform[8];
            for (int i = 0; i < 8; i++) h.streaks[i] = Thing(field, s, "Streak", "Streak" + i);
            h.sky = Night(field, s);
            Color volt = Hue("#ffe14d"), violet = Hue("#b79bff");
            h.dust = Fx(field, "Dust", Vector3.zero, "smoke size .25 .6 grow 2.2 life .4 .9 speed .5 1.8 up .2 spin 40 ball .25 solid .85 alpha .6 most 70", Hue("#b9a27c"), Hue("#e6dcc0"));
            h.turf = Fx(field, "Turf", Vector3.zero, "leaf size .05 .12 life .4 .8 speed 1.2 3 gravity 1.2 spin 500 ball .12 solid .95 most 80", Hue("#4f8a3a"), Hue("#a5c85c"));
            h.sparks = Fx(field, "Sparks", Vector3.zero, "bolt size .10 .32 grow .5 life .12 .34 speed .6 4 gravity .3 spin 260 ball .14 solid .25 most 150", volt, violet);
            h.blast = Fx(field, "Blast", Vector3.zero, "ray size .5 1.4 grow .3 life .14 .40 speed 4 12 ball .2 stretch 2 solid .25 most 90", volt, Color.white);
            h.smoke = Fx(field, "Smoke", Vector3.zero, "smoke size .3 .7 grow 2.4 life .8 1.8 speed .2 .8 up .7 waver .2 spin 30 ball .3 solid .85 alpha .55 most 50", Hue("#4e4a63"), Hue("#a7a2bb"));
            h.paper = Fx(field, "Paper", Vector3.zero, "confetti size .05 .11 life 1.4 2.6 speed .6 2.4 gravity .22 waver .5 spin 300 ball .4 solid 1 most 90", Hue("#ff6a6a"), Hue("#6ab8ff"));
            h.fx = Speaker(field); h.crowd = Speaker(field);
            h.struck = Heard(s, "Struck"); h.thunder = Heard(s, "Thunder"); h.split = Heard(s, "Split"); h.zip = Heard(s, "Zip"); h.screech = Heard(s, "Screech"); h.laps = Heard(s, "Laps"); h.gun = Heard(s, "Gun"); h.yawn = Heard(s, "Yawn"); h.kick = Heard(s, "Kick"); h.bell = Heard(s, "Bell"); h.cheer = Heard(s, "Cheer"); h.gasp = Heard(s, "Gasp"); h.down = Heard(s, "Down"); h.tick = Heard(s, "Tick");
            field.gameObject.SetActive(false);
            s.star = hare; s.pose = "Run"; s.moment = 0.25f; s.turn = 58f;
            return h;
        }
    }
}
