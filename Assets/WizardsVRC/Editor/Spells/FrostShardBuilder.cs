using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Frost Shard: the thrower, the pond with his wagon and his wheel on it, eight blades, the hat that floats, the wheel of frost.</summary>
        private static UdonSharpBehaviour BuildFrostShard(Transform root, SpellFilm s)
        {
            var on = Child(root, "World", Vector3.zero);
            var pond = Puppet(on, s, "Pond", 2994);
            var him = Puppet(on, s, "Thrower");
            var f = UdonSharpUndo.AddComponent<FrostShard>(root.gameObject);
            f.world = on.gameObject;
            f.thrower = him; f.he = Acts(him, s); f.face = Joint(him, "Hat"); f.palmR = Joint(him, "PalmR"); f.palmL = Joint(him, "PalmL"); f.fanR = Joints(him, "IceR", 3); f.fanL = Joints(him, "IceL", 3);
            f.pond = pond; f.ice = Joint(pond, "Ice"); f.bank = Joint(pond, "Bank"); f.wagon = Joint(pond, "Wagon"); f.door = Joint(pond, "Door"); f.poles = Joint(pond, "Poles"); f.stand = Joint(pond, "Stand"); f.board = Joint(pond, "Board"); f.snowHat = Joint(pond, "SnowHat");
            f.wheels = Joints(pond, "Wheel", 4); f.floes = Joints(pond, "Floe", 7); f.lamps = Joints(pond, "Lamp", 6);
            f.bowler = Thing(on, s, "Bowler");
            f.blades = new Transform[8];
            for (int i = 0; i < 8; i++) f.blades[i] = Thing(on, s, "Shard", "Shard" + i);
            var flake = Puppet(on, s, "Flake");
            f.flakeAll = flake; f.flake = Joint(flake, "Star"); f.pins = Joints(flake, "Pin", 10);
            Color pale = Hue("#e9fbff"), blue = Hue("#7fd0ff"), deep = Hue("#3f8fe8");
            f.frost = Fx(on, "Frost", new Vector3(0f, 0.1f, 0f), "snow size .10 .26 life .4 .9 speed 1 3.4 up .3 rate 120 cone 1.5 80 solid .5 most 120", blue, Color.white);
            f.flurry = Fx(on, "Flurry", Vector3.zero, "smoke size .5 1.1 grow 1.8 life .5 1.1 speed .4 1.8 up .3 spin 40 ball .7 solid .9 alpha .8 most 50", pale, Color.white);
            f.spray = Fx(on, "Spray", Vector3.zero, "snow size .06 .16 grow .4 life .3 .7 speed .8 3.2 gravity .9 cone .15 55 solid .8 most 160", blue, Color.white);
            f.snowfall = Fx(on, "Snowfall", new Vector3(0f, 3.2f, -0.4f), "snow size .05 .12 life 2.2 3.4 speed 0 .15 up -1 waver .5 spin 60 rate 34 ball 2.6 solid .9 most 140", pale, Color.white);
            f.glint = Fx(on, "Glint", Vector3.zero, "spark size .10 .26 grow .3 life .2 .45 speed 0 .3 ball .04 solid .3 most 140", blue, Color.white);
            f.chips = Fx(on, "Chips", Vector3.zero, "crumb size .05 .13 life .5 1 speed 1.5 4 gravity 1.3 spin 400 ball .1 solid 1 most 120", blue, pale);
            f.water = Fx(on, "Water", Vector3.zero, "drop size .08 .2 grow .5 life .5 1 speed 2 4.8 gravity 1.5 cone .25 24 stretch 1.5 solid .8 most 90", deep, pale);
            f.rime = Fx(on, "Rime", Vector3.zero, "snow size .16 .4 grow .5 life .5 1.2 speed .6 2.6 up .2 waver .4 spin 90 ball .5 solid .5 most 120", blue, Color.white);
            f.ears = Speaker(on); f.music = Speaker(on);
            f.organ = Heard(s, "Organ"); f.glide = Heard(s, "Glide"); f.sprayed = Heard(s, "Spray"); f.rumble = Heard(s, "Rumble"); f.whip = Heard(s, "Whip"); f.stick = Heard(s, "Stick"); f.drumroll = Heard(s, "Roll"); f.cymbal = Heard(s, "Cymbal"); f.freeze = Heard(s, "Freeze"); f.creak = Heard(s, "Creak"); f.splash = Heard(s, "Splash"); f.bloop = Heard(s, "Bloop");
            on.gameObject.SetActive(false);
            s.star = him; s.pose = "Spin"; s.moment = 0.92f; s.turn = 26f;
            return f;
        }
    }
}
