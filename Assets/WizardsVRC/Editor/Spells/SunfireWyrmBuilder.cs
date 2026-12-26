using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>
        /// Sunfire Wyrm: the dragon (its parts and its skin: WizardsVRCSceneBuilder.Wyrm.cs), the fire it sheds and the fire it breathes, its voice; and its
        /// court, with the sun in the floor, the lamps, the sun on its mast, the ring of fire and what's left of the ground under whoever it burns.
        /// </summary>
        private static UdonSharpBehaviour BuildSunfireWyrm(Transform root, SpellFilm s)
        {
            var wyrm = UdonSharpUndo.AddComponent<SunfireWyrm>(root.gameObject);
            var world = Child(root, "World", Vector3.zero);
            wyrm.world = world.gameObject;
            Material skin = WyrmSkinMat();
            Mesh[] meshes = WyrmMeshes();

            // ---- the dragon: every part faces +Z; SunfireWyrm places them in the world each frame
            var dragon = Child(world, "Dragon", Vector3.zero);
            Transform head = WyrmPart(dragon, "Head", meshes[0], skin).transform;
            Transform jaw = WyrmPart(head, "Jaw", meshes[1], skin).transform;
            jaw.localPosition = WyrmVec(WyrmMeshData.JawHinge, 0);
            int n = WyrmMeshData.Segments;
            var segments = new Transform[n];
            for (int i = 0; i < n; i++)
            {
                Transform seg = WyrmPart(dragon, "Segment" + i.ToString("00"), WyrmSegmentMesh(meshes, i), skin).transform;
                seg.localScale = new Vector3(WyrmMeshData.SegmentAcross[i], WyrmMeshData.SegmentAcross[i], WyrmMeshData.SegmentAlong[i]);
                segments[i] = seg;
            }
            dragon.gameObject.SetActive(false);
            wyrm.dragon = dragon.gameObject;
            wyrm.head = head;
            wyrm.jaw = jaw;
            wyrm.segments = segments;
            wyrm.segmentAcross = (float[])WyrmMeshData.SegmentAcross.Clone();
            wyrm.segmentAlong = (float[])WyrmMeshData.SegmentAlong.Clone();
            wyrm.segmentRadius = (float[])WyrmMeshData.SegmentRadius.Clone();
            wyrm.mouthPoint = WyrmVec(WyrmMeshData.Mouth, 0);
            wyrm.manePoint = WyrmVec(WyrmMeshData.Mane, 0);

            // ---- its fire (each only emits when SunfireWyrm tells it to; world space, sized by its emitter's scale)
            // The flames it sheds all the time: they rise off its back and shrink away.
            var flames = CinePS(world, "WyrmFlames", MoteMat(0.7f), null, 0.4f, 0.7f, 0.2f, 0.6f, 0.4f, 0.75f, 0f, ParticleSystemShapeType.Sphere, 0.12f, 1200);
            WyrmFire(flames, WyrmFlameRamp(), 1f, 0.3f, 1.2f, 2.0f, 0f);
            Pictures(flames, 0, 8, 2);
            wyrm.flames = flames;
            // Embers with them.
            var embers = CinePS(world, "WyrmEmbers", MoteMat(0.45f), null, 0.7f, 1.3f, 0.3f, 1.2f, 0.07f, 0.15f, -0.25f, ParticleSystemShapeType.Sphere, 0.15f, 500);
            var emberMain = embers.main;
            emberMain.startColor = new ParticleSystem.MinMaxGradient(new Color(1f, 0.5f, 0.12f), new Color(1f, 0.86f, 0.35f));
            Pictures(embers, 109, 2, 1);
            var emberRenderer = embers.GetComponent<ParticleSystemRenderer>();
            emberRenderer.renderMode = ParticleSystemRenderMode.Stretch;
            emberRenderer.lengthScale = 2f;
            emberRenderer.velocityScale = 0.03f;
            wyrm.embers = embers;
            // Its breath: billows of fire along the emitter's forward axis, swelling and darkening as they go, and a brighter,
            // faster jet inside them. (Built to reach 5.8 m at scale 1; SunfireWyrm scales them to whoever it burns.)
            var breath = CinePS(world, "WyrmBreath", MoteMat(0.75f), null, 0.42f, 0.56f, 12f, 16f, 0.55f, 0.95f, 0f, ParticleSystemShapeType.Cone, 0.1f, 900);
            var breathShape = breath.shape;
            breathShape.angle = 9f;
            WyrmFire(breath, WyrmFireRamp(0.9f), 0.6f, 2.4f, 0f, 0f, 0f);
            Pictures(breath, 8, 4, 1);
            PictureFx(breath, Mathf.PI);
            wyrm.breath = breath;
            var core = CinePS(world, "WyrmBreathCore", MoteMat(0.45f), null, 0.25f, 0.36f, 18f, 22f, 0.34f, 0.56f, 0f, ParticleSystemShapeType.Cone, 0.05f, 400);
            var coreShape = core.shape;
            coreShape.angle = 4f;
            var coreRamp = new Gradient();
            coreRamp.SetKeys(new[] { new GradientColorKey(new Color(1f, 0.86f, 0.42f), 0f), new GradientColorKey(new Color(1f, 0.52f, 0.10f), 1f) },
                new[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(0.85f, 0.6f), new GradientAlphaKey(0f, 1f) });
            WyrmFire(core, coreRamp, 0.8f, 1.8f, 0f, 0f, 0f);
            Pictures(core, 8, 4, 1);
            PictureFx(core, Mathf.PI);
            wyrm.breathCore = core;

            // ---- its voice: a source of its own that follows its head
            var voice = Child(world, "Voice", Vector3.zero).gameObject.AddComponent<AudioSource>();
            voice.playOnAwake = false;
            voice.loop = false;
            voice.volume = DuelVolume;
            voice.spatialBlend = 0.75f;
            voice.minDistance = 6f;
            voice.maxDistance = 50f;
            voice.rolloffMode = AudioRolloffMode.Linear;
            wyrm.voice = voice;
            wyrm.roarSound = CastClip("Spell_WyrmRoar");
            wyrm.breathSound = CastClip("Spell_WyrmBreath");

            // ---- the court
            var court = Puppet(world, s, "Court", 2994);
            wyrm.court = court; wyrm.disc = Joint(court, "Disc"); wyrm.gate = Joint(court, "Gate"); wyrm.mast = Joint(court, "Mast"); wyrm.sun = Joint(court, "Sun");
            wyrm.rays = Joints(court, "Ray", 16); wyrm.lamps = Joints(court, "Lamp", 6); wyrm.coals = Joints(court, "Coal", 6); wyrm.beams = Joints(court, "Beam", 16);
            wyrm.wave = Thing(world, s, "Wave");
            wyrm.melts = new Transform[4];
            for (int i = 0; i < 4; i++) wyrm.melts[i] = Thing(world, s, "Melt", "Melt" + i);
            wyrm.night = Night(world, s);
            Color red = Hue("#ff4310"), gold = Hue("#ffb02a"), white = Hue("#fff2b8");
            wyrm.chestLight = Fx(world, "ChestLight", Vector3.zero, "halo size .7 1.5 grow 2 life .25 .5 speed 0 .3 ball .1 solid .3 alpha .8 most 30", gold, white);
            wyrm.lampFire = Fx(world, "LampFire", Vector3.zero, "flame size .26 .46 grow .3 life .4 .75 speed .05 .2 up 1.1 waver .15 ball .10 solid .5 most 90", red, white);
            wyrm.burst = Fx(world, "Burst", Vector3.zero, "flame size .7 1.5 grow .35 life .35 .8 speed 1.6 5 up .8 ball .3 solid .55 most 240", red, white);
            wyrm.sparks = Fx(world, "Sparks", Vector3.zero, "ember size .07 .18 grow .3 life .6 1.4 speed 1.4 4.6 up .5 gravity .35 waver .7 cone 1.6 70 solid .4 most 260", red, white);
            wyrm.glare = Fx(world, "Glare", Vector3.zero, "halo size 3.6 4.4 grow 1.2 life .5 .8 rate 5 ball .05 solid .15 alpha .32 most 10", gold, white);
            wyrm.spatter = Fx(world, "Spatter", Vector3.zero, "drop size .12 .30 grow .5 life .5 1.1 speed 2.5 6 gravity 1.5 cone .5 34 stretch 1.6 solid .6 most 130", red, gold);
            wyrm.hoop = Fx(world, "Hoop", Vector3.zero, "ring size 1.2 1.6 grow 3.4 life .32 .4 speed 0 0 ball .01 solid .3 alpha .75 most 12", gold, white);
            wyrm.bells = Speaker(world);
            wyrm.gong1 = Heard(s, "Gong1"); wyrm.gong2 = Heard(s, "Gong2"); wyrm.gong3 = Heard(s, "Gong3"); wyrm.outSound = Heard(s, "Out"); wyrm.pastSound = Heard(s, "Past");
            wyrm.opensSound = Heard(s, "Opens"); wyrm.throughSound = Heard(s, "Through"); wyrm.landsSound = Heard(s, "Lands"); wyrm.goneSound = Heard(s, "Gone");
            world.gameObject.SetActive(false);
            // (Its card's picture is the dragon posed for it: BuildWyrmPose.)
            return wyrm;
        }
    }
}
