using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Mirage Lancer: the lists, the knight (mounted, and rolled up), his squire, six lengths of lance, and a shield to put it through.</summary>
        private static UdonSharpBehaviour BuildMirageLancer(Transform root, SpellFilm s)
        {
            var yard = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<MirageLancer>(root.gameObject);
            b.world = yard.gameObject;
            b.lists = Puppet(yard, s, "Lists", 2994); b.tentL = Joint(b.lists, "TentL"); b.tentR = Joint(b.lists, "TentR"); b.flagL = Joint(b.lists, "FlagL"); b.flagR = Joint(b.lists, "FlagR"); b.post = Joint(b.lists, "Post"); b.arm = Joint(b.lists, "Arm");
            b.knight = Puppet(yard, s, "Knight"); b.rides = Acts(b.knight, s); b.helm = Joint(b.knight, "Helm"); b.nag = Joint(b.knight, "Nag"); b.grip = Joint(b.knight, "HandR");
            b.squire = Puppet(yard, s, "Squire"); b.claps = Acts(b.squire, s);
            b.lance = Puppet(yard, s, "Lance"); b.segs = Joints(b.lance, "Seg", MirageLancer.SEGS); b.segAt = new Vector3[MirageLancer.SEGS]; for (int k = 0; k < MirageLancer.SEGS; k++) b.segAt[k] = b.segs[k].localPosition;
            b.ball = Puppet(yard, s, "Ball"); b.ward = Puppet(yard, s, "Ward"); b.shards = Joints(b.ward, "Shard", MirageLancer.SHARDS); b.shardAt = new Vector3[MirageLancer.SHARDS]; for (int k = 0; k < MirageLancer.SHARDS; k++) b.shardAt[k] = b.shards[k].localPosition;
            Color sandy = Hue("#f2dcae"), pale = Hue("#fff6dc"), blue = Hue("#9fd2ff"), gold = Hue("#ffd45c");
            b.haze = Fx(yard, "Haze", Vector3.zero, "smoke size .7 1.4 grow 1.7 life .9 1.6 speed .2 .7 up .15 spin 25 ball .25 solid .95 alpha .75 most 60", pale, sandy);
            b.dust = Fx(yard, "Dust", Vector3.zero, "smoke size .14 .30 grow 2 life .3 .7 speed .3 .9 up .4 spin 50 ball .08 solid .9 alpha .6 most 50", sandy, pale);
            b.glass = Fx(yard, "Glass", Vector3.zero, "spark size .08 .20 life .3 .7 speed 1.4 4 gravity .3 spin 160 ball .3 solid .7 most 50", blue, Color.white);
            b.stars = Fx(yard, "Stars", Vector3.zero, "star size .12 .24 life .4 .8 speed 1.2 3 spin 160 ball .08 solid .95 most 40", gold, Color.white);
            b.birds = Fx(yard, "Birds", Vector3.zero, "bird size .13 .18 life .35 .5 speed 0 .1 ball .01 solid .95 most 14", gold, blue);
            b.bangs = Fx(yard, "Bangs", Vector3.zero, "ring size .5 .9 grow 2.2 life .2 .3 speed 0 .05 ball .02 solid .7 most 6", Color.white, gold);
            b.fx = Speaker(yard); b.air = Speaker(yard);
            b.clip = Heard(s, "Clip"); b.clop = Heard(s, "Clop"); b.fanfare = Heard(s, "Fanfare"); b.knock = Heard(s, "Knock"); b.whirl = Heard(s, "Whirl"); b.clout = Heard(s, "Clout"); b.birdies = Heard(s, "Birdies"); b.squeak = Heard(s, "Squeak"); b.visor = Heard(s, "Visor"); b.neigh = Heard(s, "Neigh"); b.slide = Heard(s, "Slide"); b.pop = Heard(s, "Pop"); b.twang = Heard(s, "Twang"); b.whee = Heard(s, "Whee"); b.bonk = Heard(s, "Bonk"); b.bounce = Heard(s, "Bounce"); b.flump = Heard(s, "Flump");
            yard.gameObject.SetActive(false);
            s.star = b.knight; s.pose = "Charge"; s.moment = 0.4f; s.turn = 40f;
            return b;
        }
    }
}
