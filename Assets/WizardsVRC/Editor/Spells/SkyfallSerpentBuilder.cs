using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Skyfall Serpent: the corner, a ceiling of cloud for here and one for there, the spout, all twenty-two lengths of him, and his umbrella.</summary>
        private static UdonSharpBehaviour BuildSkyfallSerpent(Transform root, SpellFilm s)
        {
            var street = Child(root, "World", Vector3.zero);
            var k = UdonSharpUndo.AddComponent<SkyfallSerpent>(root.gameObject);
            k.world = street.gameObject;
            var ground = Puppet(street, s, "Corner", 2994); k.corner = ground; k.flame = Joint(ground, "Flame");
            k.over = Puppet(street, s, "Ceiling"); k.lumps = Joints(k.over, "Lump", 14);
            k.over2 = Puppet(street, s, "Ceiling"); k.over2.name = "Ceiling2"; k.lumps2 = Joints(k.over2, "Lump", 14);
            k.spout = Thing(street, s, "Spout"); k.pool = Thing(street, s, "Pool", null, 2994); k.burst = Thing(street, s, "Burst");
            var he = Puppet(street, s, "Serpent");
            k.serpent = he; k.skull = Joint(he, "Skull"); k.jaw = Joint(he, "Jaw"); k.segs = Joints(he, "Seg", 22); k.barbL = Joints(he, "BarbL", 3); k.barbR = Joints(he, "BarbR", 3); k.crest = Joints(he, "Crest", 6);
            var duck = Puppet(street, s, "Brolly"); k.brolly = duck; k.canopy = Joint(duck, "Canopy");
            // How he sits for his picture (his film moves every length of him itself): coiled up on nothing much, looking pleased.
            System.Func<float, Vector3> way = a => new Vector3(Mathf.Sin(a) * 0.95f, 0.30f + 0.105f * (6.2f - a), Mathf.Cos(a) * 0.95f);
            for (int i = 0; i < 22; i++)
            {
                float a = i < 4 ? 0f : (i - 4) * 0.42f;
                Vector3 p = i < 4 ? Vector3.Lerp(new Vector3(0f, 1.95f, 0.75f), new Vector3(0.1f, 1.1f, 0.85f), i / 4f) + Vector3.back * (0.35f * Mathf.Sin(i / 4f * Mathf.PI)) : way(a) + Vector3.down * 0.35f, q = i < 4 ? p + new Vector3(0f, 0.35f, 0.18f) : way(a - 0.1f) + Vector3.down * 0.35f;
                k.segs[i].localPosition = p; k.segs[i].localRotation = Quaternion.LookRotation(q - p, i < 4 ? Vector3.back : Vector3.up);
            }
            k.skull.localPosition = new Vector3(0f, 2.15f, 1.0f); k.skull.localRotation = Quaternion.Euler(4f, 0f, 0f); k.skull.localScale = Vector3.one * 1.3f; k.jaw.localRotation = Quaternion.Euler(16f, 0f, 0f);
            k.dusk = Night(street, s);
            Color sea = Hue("#6ea2ea"), foam = Hue("#eef6ff"), volt = Hue("#ffe14d");
            k.rain = Fx(street, "Rain", Vector3.zero, "drop size .05 .09 life .55 .7 speed 0 .4 gravity 1.9 rate 95 ball 2.3 stretch 3 solid .7 alpha .8 most 90", sea, foam);
            k.drips = Fx(street, "Drips", Vector3.zero, "splash size .10 .20 life .22 .34 speed 0 .1 ball .04 solid .8 alpha .8 most 30", sea, foam);
            k.spray = Fx(street, "Spray", Vector3.zero, "drop size .06 .16 life .4 .9 speed 1.5 5 gravity 1.3 ball .25 stretch 1.3 solid .85 most 140", sea, foam);
            k.sparks = Fx(street, "Sparks", Vector3.zero, "bolt size .16 .46 grow .6 life .08 .26 speed .4 3 spin 260 ball .16 solid .2 most 160", volt, Hue("#9fc4ff"));
            k.steam = Fx(street, "Steam", Vector3.zero, "steam size .4 .9 grow 2 life .8 1.6 speed .2 .8 up .6 spin 30 ball .5 solid .6 alpha .5 most 40", foam, Color.white);
            k.weather = Speaker(street); k.fx = Speaker(street);
            k.raining = Heard(s, "Rain"); k.slide = Heard(s, "Slide"); k.rush = Heard(s, "Rush"); k.fwup = Heard(s, "Fwup"); k.shut = Heard(s, "Shut"); k.splash = Heard(s, "Splash"); k.cloudburst = Heard(s, "Cloudburst"); k.zap = Heard(s, "Zap"); k.hic = Heard(s, "Hic"); k.mmm = Heard(s, "Mmm"); k.tug = Heard(s, "Tug"); k.pop = Heard(s, "Pop"); k.rumble = Heard(s, "Rumble");
            street.gameObject.SetActive(false);
            s.star = he; s.turn = 24f;
            return k;
        }
    }
}
