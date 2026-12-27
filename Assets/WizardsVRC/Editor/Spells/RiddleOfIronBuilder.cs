using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Riddle of Iron: the forge, the smith, what he makes (hot, and cold), and for each of them a set of hoops and something to think about.</summary>
        private static UdonSharpBehaviour BuildRiddleOfIron(Transform root, SpellFilm s)
        {
            var smithy = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<RiddleOfIron>(root.gameObject);
            b.world = smithy.gameObject;
            b.forge = Puppet(smithy, s, "Forge", 2994); b.bellows = Joint(b.forge, "Bellows"); b.lantern = Joint(b.forge, "Lantern"); b.bucket = Joint(b.forge, "Bucket");
            b.smith = Puppet(smithy, s, "Smith"); b.works = Acts(b.smith, s); b.head = Joint(b.smith, "Head"); b.handL = Joint(b.smith, "HandL"); b.hammer = Joint(b.smith, "Hammer");
            b.billet = Thing(smithy, s, "Billet", "Billet"); b.glowing = Thing(smithy, s, "Glowing", "Glowing");
            int most = RiddleOfIron.MOST; b.riddles = new Transform[most]; b.hoops = new Transform[most]; b.hoop = new Transform[most * 3]; b.posts = new Transform[most]; b.sums = new Transform[most]; b.sum = new Transform[most * 8];
            for (int i = 0; i < most; i++)
            {
                b.riddles[i] = Thing(smithy, s, "Riddle", "Riddle" + i);
                b.hoops[i] = Puppet(smithy, s, "Hoops"); b.hoops[i].name = "Hoops" + i; b.posts[i] = Joint(b.hoops[i], "Posts"); var h = Joints(b.hoops[i], "Hoop", 3); for (int k = 0; k < 3; k++) b.hoop[i * 3 + k] = h[k];
                b.sums[i] = Puppet(smithy, s, "Sums"); b.sums[i].name = "Sums" + i; var q = Joints(b.sums[i], "Sum", 8); for (int k = 0; k < 8; k++) b.sum[i * 8 + k] = q[k];
            }
            Color hot = Hue("#ffb04a"), white = Hue("#fff6dc"), red = Hue("#ff5a24"), fog = Hue("#e6eaf0"), soot = Hue("#6d6670");
            b.sparks = Fx(smithy, "Sparks", Vector3.zero, "spark size .04 .11 life .25 .6 speed 1.6 4.2 gravity .7 spin 90 ball .04 solid .5 most 90", white, hot);
            b.embers = Fx(smithy, "Embers", Vector3.zero, "ember size .03 .07 life .7 1.5 speed .2 .7 up .6 waver .4 spin 60 ball .12 solid .5 most 30", hot, red);
            b.steam = Fx(smithy, "Steam", Vector3.zero, "steam size .22 .55 grow 2.4 life .6 1.2 speed .5 1.4 up .8 waver .2 spin 30 cone .08 20 solid .85 alpha .7 most 70", Color.white, fog);
            b.steam.transform.rotation = Quaternion.LookRotation(Vector3.up);
            b.smoke = Fx(smithy, "Smoke", Vector3.zero, "smoke size .25 .5 grow 2.4 life 1.0 1.8 speed .3 .7 up .6 waver .2 spin 25 cone .06 12 solid .85 alpha .5 most 30", soot, fog);
            b.smoke.transform.rotation = Quaternion.LookRotation(Vector3.up);
            b.glints = Fx(smithy, "Glints", Vector3.zero, "star size .06 .15 life .25 .5 speed .2 .6 spin 80 ball .06 solid .7 most 20", Color.white, white);
            b.whats = Fx(smithy, "Whats", Vector3.zero, "what size .24 .32 life .7 .9 speed .1 .2 up .3 ball .02 solid .95 most 8", Hue("#ffe08a"), Color.white);
            b.fx = Speaker(smithy); b.air = Speaker(smithy);
            b.clang = Heard(s, "Clang"); b.fire = Heard(s, "Fire"); b.quench = Heard(s, "Quench"); b.ting = Heard(s, "Ting"); b.huh = Heard(s, "Huh"); b.turn = Heard(s, "Turn"); b.turnback = Heard(s, "Turnback"); b.swing = Heard(s, "Swing"); b.smack = Heard(s, "Smack"); b.think = Heard(s, "Sums"); b.locks = Heard(s, "Lock"); b.laugh = Heard(s, "Laugh"); b.scratch = Heard(s, "Scratch"); b.clatter = Heard(s, "Clatter");
            smithy.gameObject.SetActive(false);
            s.star = b.smith; s.pose = "Hammer"; s.moment = 0.36f; s.turn = 28f;
            return b;
        }
    }
}
