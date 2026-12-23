using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The pieces the street dressing pass (WizardsVRCSceneBuilder.Dressing.cs) lays out, and each street style's kit:
    ///   - its colours: a few shared ones and the street's own greens, rock and glow, which tint the models' slots;
    ///   - the recipes (Dr...): each stands one prop or plant (Models/Street and Models/Green, from Tools/blender's
    ///     props_street.py and props_green.py) at a point, facing out from a wall;
    ///   - DressKitFor: which recipes a style uses against its walls, in its corners, on its walls, on its lawns and on
    ///     its low walls, how thickly, and what it strings across its streets.
    /// Original designs throughout: nothing here copies another game's art or names.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string StreetFxDir = TexturesDir + "/StreetFx";

        // ------------------------------------------------------------------ colours

        private class DressMats
        {
            public Color[] leaf, petal, pots, paint, glazes;
            public Tint tuft, dry, rock, stone, crystal, glow, ember, glowCap, capRed, capTan, clay, pool, sludge, roof, rust;
            public Tint[] lanterns;
            public Material fxGlow, fxSpark, fxLeaf, fxPetal, fxPuff, fxFly, fxBubble, fxDrip, fxDot;
            /// <summary>The street has flowers; its rocks grow moss.</summary>
            public bool blooms, mossy;
        }

        private static DressMats MakeDressMats(ZoneDefinition z, Color glow, Color roof)
        {
            ZoneTextureStyle st = z.textureStyle;
            bool dust = st == ZoneTextureStyle.Desert || st == ZoneTextureStyle.Boomtown;
            bool cave = st == ZoneTextureStyle.Mine || st == ZoneTextureStyle.Undercity;
            Color tree = z.treeColor, grass = z.grassColor, accent = z.accentColor;
            var m = new DressMats();
            if (st == ZoneTextureStyle.Keep)
            {
                m.leaf = new[] { Color.Lerp(tree, new Color(0.3f, 0.36f, 0.27f), 0.5f), Color.Lerp(tree, new Color(0.45f, 0.36f, 0.3f), 0.5f), Color.Lerp(tree, new Color(0.36f, 0.3f, 0.45f), 0.5f) };
                m.tuft = Color.Lerp(grass, new Color(0.5f, 0.5f, 0.45f), 0.5f);
            }
            else if (st == ZoneTextureStyle.Forge)
            {
                m.leaf = new[] { Color.Lerp(tree, new Color(0.38f, 0.45f, 0.24f), 0.5f), Color.Lerp(tree, new Color(0.6f, 0.48f, 0.24f), 0.5f), Color.Lerp(tree, new Color(0.45f, 0.54f, 0.3f), 0.5f) };
                m.tuft = Color.Lerp(grass, new Color(0.62f, 0.56f, 0.3f), 0.5f);
            }
            else if (st == ZoneTextureStyle.Undercity)
            {
                m.leaf = new[] { new Color(0.28f, 0.56f, 0.5f), new Color(0.42f, 0.58f, 0.38f), new Color(0.36f, 0.47f, 0.62f) };
                m.tuft = new Color(0.44f, 0.66f, 0.58f);
            }
            else if (dust)
            {
                m.leaf = new[] { new Color(0.55f, 0.66f, 0.38f), new Color(0.64f, 0.7f, 0.46f), new Color(0.46f, 0.6f, 0.42f) };
                m.tuft = new Color(0.88f, 0.74f, 0.42f);
            }
            else if (st == ZoneTextureStyle.Mine)
            {
                m.leaf = new[] { new Color(0.46f, 0.56f, 0.52f), new Color(0.54f, 0.5f, 0.66f), new Color(0.4f, 0.6f, 0.5f) };
                m.tuft = new Color(0.56f, 0.64f, 0.6f);
            }
            else
            {
                m.leaf = new[] { Color.Lerp(tree, new Color(0.2f, 0.5f, 0.2f), 0.45f), Color.Lerp(tree, new Color(0.45f, 0.78f, 0.26f), 0.5f), Color.Lerp(tree, new Color(0.28f, 0.68f, 0.4f), 0.45f) };
                m.tuft = Color.Lerp(grass, new Color(0.48f, 0.78f, 0.28f), 0.5f);
            }
            m.blooms = !cave && st != ZoneTextureStyle.Keep;
            m.mossy = !cave && !dust && st != ZoneTextureStyle.Forge;
            m.crystal = new Tint(accent, 0.6f);
            m.glow = new Tint(glow, 0.7f);
            m.roof = roof;
            m.petal = new[] { new Color(1f, 1f, 0.94f), new Color(0.5f, 0.66f, 1f), new Color(1f, 0.88f, 0.34f), new Color(1f, 0.6f, 0.8f), new Color(0.96f, 0.3f, 0.3f), new Color(0.74f, 0.52f, 1f) };
            m.paint = new[] { new Color(0.84f, 0.24f, 0.2f), new Color(0.95f, 0.95f, 0.9f), new Color(0.2f, 0.62f, 0.6f), new Color(0.98f, 0.78f, 0.24f), new Color(0.28f, 0.42f, 0.78f) };
            m.glazes = new[] { new Color(0.32f, 0.52f, 0.78f), new Color(0.36f, 0.62f, 0.44f), new Color(0.95f, 0.9f, 0.74f), new Color(0.64f, 0.22f, 0.19f) };
            m.dry = new Color(0.9f, 0.76f, 0.44f);
            m.clay = new Color(0.86f, 0.5f, 0.33f);
            m.stone = new Color(0.72f, 0.72f, 0.74f);
            m.rock = cave ? new Color(0.58f, 0.55f, 0.6f) : dust ? new Color(0.86f, 0.52f, 0.38f) : st == ZoneTextureStyle.Keep || st == ZoneTextureStyle.Forge ? new Color(0.44f, 0.44f, 0.5f) : new Color(0.68f, 0.68f, 0.72f);
            m.ember = new Tint(new Color(1f, 0.5f, 0.17f), 0.8f);
            m.pool = new Color(0.16f, 0.32f, 0.46f);
            m.sludge = new Color(0.2f, 0.34f, 0.18f);
            m.rust = new Color(0.66f, 0.38f, 0.24f);
            m.capRed = new Color(0.94f, 0.26f, 0.24f);
            m.capTan = new Color(0.86f, 0.66f, 0.46f);
            m.glowCap = st == ZoneTextureStyle.Undercity ? Neon(1) : m.crystal;
            m.lanterns = new[] { m.glow, new Tint(new Color(0.95f, 0.36f, 0.24f), 0.7f), new Tint(new Color(1f, 0.82f, 0.38f), 0.7f) };
            Color wood = new Color(0.62f, 0.43f, 0.27f), brass = new Color(0.9f, 0.68f, 0.28f), iron = new Color(0.38f, 0.38f, 0.45f);
            if (st == ZoneTextureStyle.Undercity) m.pots = new[] { brass, m.rust.color, iron };
            else if (st == ZoneTextureStyle.Mine) m.pots = new[] { iron, wood, m.rust.color };
            else if (dust) m.pots = new[] { m.clay.color, m.clay.color, wood };
            else if (st == ZoneTextureStyle.Keep) m.pots = new[] { m.stone.color, iron };
            else if (st == ZoneTextureStyle.Docks) m.pots = new[] { wood, m.clay.color, m.stone.color };
            else m.pots = new[] { m.clay.color, m.stone.color, m.glazes[0], m.glazes[1], m.glazes[2] };

            m.fxGlow = StreetFxMat("StreetFxGlow", AuraGlowTex, true);
            m.fxSpark = StreetFxMat("StreetFxSpark", AuraSparkTex, true);
            m.fxDot = StreetFxMat("StreetFxDot", AuraGlowTex, false);
            m.fxLeaf = StreetFxMat("StreetFxLeaf", StreetFxDir + "/Leaf.png", false);
            m.fxPetal = StreetFxMat("StreetFxPetal", StreetFxDir + "/Petal.png", false);
            m.fxPuff = StreetFxMat("StreetFxPuff", StreetFxDir + "/Puff.png", false);
            m.fxFly = StreetFxMat("StreetFxButterfly", StreetFxDir + "/Butterfly.png", false);
            m.fxBubble = StreetFxMat("StreetFxBubble", StreetFxDir + "/Bubble.png", false);
            m.fxDrip = StreetFxMat("StreetFxDrip", StreetFxDir + "/Drip.png", false);
            return m;
        }

        /// <summary>One of the undercity's neon colours, lit.</summary>
        private static Tint Neon(int i)
        {
            int n = UnderNeon.Length;
            return new Tint(UnderNeon[((i % n) + n) % n], 0.9f);
        }

        // ------------------------------------------------------------------ recipes: greenery

        private static void DrTuft(DressCtx d, Vector3 p, float s, Tint mat)
        {
            d.Put("Green/Tuft" + d.Pick(3), p, d.Yaw(), new Vector3(s, s * d.R(0.75f, 1.25f), s), "Tuft", mat);
        }

        private static void DrWeeds(DressCtx d, Vector3 p, Vector3 o)
        {
            Vector3 side = d.Side(o);
            int n = 2 + d.Pick(2);
            for (int k = 0; k < n; k++) DrTuft(d, p + side * d.R(-0.35f, 0.35f) + o * d.R(-0.15f, 0.15f), d.R(0.35f, 0.7f), d.m.tuft);
            if (d.m.blooms && d.Chance(0.35f)) DrFlowers(d, p + side * d.R(-0.2f, 0.2f), 0.75f);
        }

        /// <summary>A clump of flowers, about 0.7 m across at size 1.</summary>
        private static void DrFlowers(DressCtx d, Vector3 p, float s)
        {
            if (!d.m.blooms) { DrTuft(d, p, 0.45f, d.m.tuft); return; }
            d.Put("Green/Flowers" + d.Pick(3), p, d.Yaw(), new Vector3(s, s * d.R(0.85f, 1.2f), s), "Tuft", d.m.tuft, "Petal", d.Petal());
        }

        private static void DrBush(DressCtx d, Vector3 p, float s, bool blooms)
        {
            if (blooms) d.Put("Green/BushBloom" + d.Pick(2), p, d.Yaw(), new Vector3(s, s * d.R(0.85f, 1.1f), s), "Leaf", d.Leaf(), "Petal", d.Petal());
            else d.Put("Green/Bush" + d.Pick(3), p, d.Yaw(), new Vector3(s, s * d.R(0.85f, 1.1f), s), "Leaf", d.Leaf());
        }

        /// <summary>What turns a hedge's flat top into something clipped by hand.</summary>
        private static void DrHedgeMound(DressCtx d, Vector3 p)
        {
            float w = d.R(0.82f, 1.2f);
            d.Put("Green/HedgeMound" + d.Pick(2), p - new Vector3(0f, 0.1f, 0f), d.Yaw(), new Vector3(w, d.R(0.8f, 1.15f), w), "Leaf", d.Leaf(), "Petal", d.m.blooms ? d.Petal() : d.m.leaf[0]);
        }

        private static void DrBoulder(DressCtx d, Vector3 p, float s, bool mossy)
        {
            string model = mossy && d.Chance(0.6f) ? "Green/BoulderMossy" + d.Pick(2) : "Green/Boulder" + d.Pick(3);
            d.Put(model, p, d.Yaw(), new Vector3(s * d.R(1f, 1.35f), s * d.R(0.9f, 1.25f), s * d.R(0.95f, 1.25f)), "Rock", d.m.rock, "Tuft", d.m.tuft);
        }

        /// <summary>A family of toadstools; the tallest about 1.4 x s high.</summary>
        private static void DrMushrooms(DressCtx d, Vector3 p, int n, float s, Tint cap)
        {
            float k = s * d.R(2.6f, 3.4f);
            d.Put("Green/Shrooms" + (n < 4 ? d.Pick(2) : 2), p, d.Yaw(), Vector3.one * k, "Cap", cap);
        }

        /// <summary>A ring of little toadstools round a patch of longer grass.</summary>
        private static void DrFairyRing(DressCtx d, Vector3 p)
        {
            d.Put("Green/FairyRing", p, d.Yaw(), Vector3.one * d.R(0.9f, 1.1f), "Cap", d.Chance(0.5f) ? d.m.capRed : d.m.capTan, "Tuft", d.m.tuft);
        }

        private static void DrRoots(DressCtx d, Vector3 p, float s)
        {
            d.Put("Green/Roots" + d.Pick(2), p, d.Yaw(), Vector3.one * s);
        }

        private static void DrReeds(DressCtx d, Vector3 p, bool dead)
        {
            d.Put("Green/Reeds" + d.Pick(2), p, d.Yaw(), new Vector3(1f, d.R(0.8f, 1.2f), 1f), "Tuft", dead ? d.m.dry : d.m.tuft);
        }

        private static void DrLilyPads(DressCtx d, Vector3 p)
        {
            d.Put("Green/LilyPads" + d.Pick(2), p, d.Yaw(), Vector3.one * d.R(1f, 1.6f), "Leaf", d.Leaf(), "Petal", d.Petal());
        }

        private static void DrPuddle(DressCtx d, Vector3 p, float s, Tint mat, bool bubbles)
        {
            d.Put("Green/Puddle", p, d.Yaw(), new Vector3(s, 1f, s * d.R(0.75f, 1.1f)) * 0.68f, "Pool", mat);
            if (bubbles && d.PropFx()) SfxBubbles(d, p + new Vector3(0f, 0.1f, 0f), new Vector3(s * 0.6f, 0.05f, s * 0.5f), new Color(0.6f, 1f, 0.6f));
        }

        private static void DrSunflowers(DressCtx d, Vector3 p)
        {
            d.Put("Green/Sunflowers" + d.Pick(2), p, d.Yaw(), Vector3.one * d.R(0.85f, 1.1f), "Leaf", d.Leaf(), "Tuft", d.m.tuft);
        }

        private static void DrBarrelCactus(DressCtx d, Vector3 p, float s) { d.Put("Green/BarrelCactus", p, d.Yaw(), Vector3.one * s); }
        private static void DrPricklyPear(DressCtx d, Vector3 p, float s) { d.Put("Green/PricklyPear" + d.Pick(2), p, d.Yaw(), Vector3.one * (s * 0.95f)); }
        private static void DrAgave(DressCtx d, Vector3 p, float s) { d.Put("Green/Agave", p, d.Yaw(), Vector3.one * s); }
        private static void DrSage(DressCtx d, Vector3 p, float s) { d.Put("Green/Sage", p, d.Yaw(), Vector3.one * (s * 1.1f)); }
        private static void DrTumbleweed(DressCtx d, Vector3 p, float s) { d.Put("Green/Tumbleweed", p, d.Yaw(), Vector3.one * s); }
        private static void DrDriftwood(DressCtx d, Vector3 p) { d.Put("Green/Driftwood", p, d.Yaw(), Vector3.one * d.R(0.85f, 1.2f)); }

        // ------------------------------------------------------------------ recipes: pots, barrels and goods

        /// <summary>A potted plant: 0 bush, 1 flowers, 2 topiary, 3 agave, 4 cactus, 5 glowing toadstools.</summary>
        private static void DrPlanter(DressCtx d, Vector3 p, float s, int kind)
        {
            string model = kind == 0 ? "PotBush" + d.Pick(2) : kind == 1 ? "PotFlowers" + d.Pick(2) : kind == 2 ? "PotTopiary" + d.Pick(2) : kind == 3 ? "PotAgave" : kind == 4 ? "PotCactus" : "PotShrooms";
            d.Put("Green/" + model, p, d.Yaw(), Vector3.one * s, "Pot", d.Pot(), "Leaf", d.Leaf(), "Petal", d.Petal(), "Tuft", d.m.tuft, "Cap", d.m.glowCap);
        }

        /// <summary>An upright barrel. top: 0 a lid, 1 rain water, 2 something glowing.</summary>
        private static void DrBarrel(DressCtx d, Vector3 p, float s, int top)
        {
            d.Put(top == 0 ? "Street/Barrel" : top == 1 ? "Street/BarrelRain" : "Street/BarrelGlow", p, d.Yaw(), Vector3.one * s, "Glow", d.m.glowCap);
        }

        /// <summary>A barrel on its side, its middle at p (the ground under it), lying along 'axis'.</summary>
        private static void DrBarrelLying(DressCtx d, Vector3 p, Vector3 axis, float s)
        {
            d.Put("Street/Barrel", p - axis * (0.525f * s) + new Vector3(0f, 0.4f * s, 0f), Quaternion.FromToRotation(Vector3.up, axis), Vector3.one * s);
        }

        /// <summary>Two barrels side by side with a third on top now and then.</summary>
        private static void DrBarrelStack(DressCtx d, Vector3 p, Vector3 o)
        {
            Vector3 side = d.Side(o);
            DrBarrel(d, p - side * 0.45f, 1f, 0);
            DrBarrel(d, p + side * 0.45f, d.R(0.85f, 1f), d.Chance(0.3f) ? 1 : 0);
            if (d.Chance(0.5f)) DrBarrel(d, p - side * 0.38f + new Vector3(0f, 1.05f, 0f), 0.85f, 0);
        }

        private static void DrSacks(DressCtx d, Vector3 p, Vector3 o, int n) { d.Put("Street/Sacks" + (n < 3 ? 0 : 1), p, d.Facing(o), Vector3.one); }

        /// <summary>A row of jars of different sizes and glazes.</summary>
        private static void DrJars(DressCtx d, Vector3 p, Vector3 o, int n, Color[] mats)
        {
            Vector3 side = d.Side(o);
            for (int k = 0; k < n; k++)
                d.Put("Street/Jar" + d.Pick(3), p + side * ((k - (n - 1) * 0.5f) * 0.6f) + o * d.R(-0.1f, 0.12f), d.Yaw(), Vector3.one * d.R(0.5f, 1f), "Pot", mats[d.Pick(mats.Length)]);
        }

        /// <summary>A round basket heaped with something: 0 fish, 1 apples, 2 coal, 3 ore, 4 peppers.</summary>
        private static void DrBasket(DressCtx d, Vector3 p, float s, int fill) { d.Put("Street/Basket" + fill, p, d.Yaw(), Vector3.one * s); }

        private static void DrPumpkins(DressCtx d, Vector3 p, int n) { d.Put("Street/Pumpkins" + (n < 3 ? 0 : 1), p, d.Yaw(), Vector3.one * d.R(0.85f, 1.1f)); }

        /// <summary>A round bale on its side and a heap of loose hay with a fork in it.</summary>
        private static void DrHay(DressCtx d, Vector3 p, Vector3 o) { d.Put("Street/Hay", p, d.Facing(o), Vector3.one); }

        private static void DrWoodpile(DressCtx d, Vector3 p, Vector3 o) { d.Put("Street/Woodpile", p, d.Facing(o), Vector3.one * 0.92f); }

        /// <summary>What a cart, a wall top or a platform carries, for this street. 'p' is the top of whatever it sits on.</summary>
        private static void DrLoad(DressCtx d, Vector3 p, Vector3 o)
        {
            switch (d.st)
            {
                case ZoneTextureStyle.Docks:
                    if (d.Chance(0.5f)) DrBarrel(d, p, 0.7f, 0); else DrBasket(d, p, 0.9f, 0);
                    break;
                case ZoneTextureStyle.Forge:
                    if (d.Chance(0.5f)) d.Put("Street/CoalHeap1", p, d.Facing(o), new Vector3(0.6f, 0.7f, 1.05f)); else DrJars(d, p, o, 2, d.m.glazes);
                    break;
                case ZoneTextureStyle.Mine:
                case ZoneTextureStyle.Undercity:
                    DrOrePile(d, p, 0.65f);
                    break;
                case ZoneTextureStyle.Keep:
                    DrBoulder(d, p, 0.6f, false);
                    break;
                case ZoneTextureStyle.Desert:
                case ZoneTextureStyle.Boomtown:
                    if (d.Chance(0.5f)) DrSacks(d, p, o, 2); else d.Put("Street/HayLoad", p, d.Facing(o), Vector3.one);
                    break;
                default:
                    if (d.Chance(0.4f)) DrPumpkins(d, p, 3); else if (d.Chance(0.5f)) DrSacks(d, p, o, 2); else d.Put("Street/HayLoad", p, d.Facing(o), Vector3.one);
                    break;
            }
        }

        /// <summary>A handcart standing along the wall, its shafts resting on the ground, loaded.</summary>
        private static void DrCart(DressCtx d, Vector3 p, Vector3 o)
        {
            Vector3 side = d.Side(o);
            p -= side * 0.45f;      // the shafts stick out one end; this centres the whole thing on its spot
            d.Put("Street/Cart", p, Quaternion.LookRotation(Vector3.Cross(side, Vector3.up)), Vector3.one * 0.95f);
            DrLoad(d, p + new Vector3(0f, 0.64f, 0f), side);
        }

        private static void DrWell(DressCtx d, Vector3 p, Vector3 o) { d.Put("Street/Well", p, d.Facing(o), Vector3.one, "Roof", d.m.roof); }

        /// <summary>A crooked little lamp-post with a globe in a claw.</summary>
        private static void DrGlobeLamp(DressCtx d, Vector3 p, float h, Tint globe) { d.Put("Street/GlobeLamp", p, d.Yaw(), Vector3.one * (h / 1.1f), "Globe", globe); }

        /// <summary>An iron cage of coals on three bowed legs, burning, with a few rising sparks.</summary>
        private static void DrBrazier(DressCtx d, Vector3 p, Tint flame, Color fire)
        {
            d.Put("Street/Brazier", p, d.Yaw(), Vector3.one, "Flame", flame);
            if (d.PropFx()) SfxEmbers(d, p + new Vector3(0f, 1.35f, 0f), fire, 0.25f);
        }

        private static void DrCoalHeap(DressCtx d, Vector3 p, float s) { d.Put("Street/CoalHeap0", p, d.Yaw(), Vector3.one * s); }

        /// <summary>A beehive oven with a glowing mouth facing out, smoking.</summary>
        private static void DrOven(DressCtx d, Vector3 p, Vector3 o, float s)
        {
            d.Put("Street/Oven", p, d.Facing(o), Vector3.one * s);
            if (d.PropFx()) SfxSmoke(d, p - o * (0.32f * s) + new Vector3(0f, 2.2f * s, 0f), new Color(0.4f, 0.38f, 0.38f), 0.7f, 0.55f);
        }

        private static void DrRopeCoil(DressCtx d, Vector3 p, float s) { d.Put("Street/RopeCoil", p, d.Yaw(), Vector3.one * s); }
        private static void DrFloats(DressCtx d, Vector3 p, int n) { d.Put("Street/Floats", p, d.Yaw(), Vector3.one * (n < 4 ? 0.75f : 0.95f), "Paint", d.Paint()); }

        /// <summary>A marker buoy bobbing out on the water.</summary>
        private static void DrBuoy(DressCtx d, Vector3 p)
        {
            d.Put("Street/Buoy", p, Quaternion.Euler(d.R(-8f, 8f), d.R(0f, 360f), d.R(-8f, 8f)), Vector3.one, "Paint", d.m.paint[d.Pick(2)], "Globe", d.m.lanterns[1]);
        }

        /// <summary>A rowing boat turned keel up against the wall.</summary>
        private static void DrBoat(DressCtx d, Vector3 p, Vector3 o) { d.Put("Street/Boat", p, d.Facing(o), Vector3.one, "Paint", d.Paint()); }

        /// <summary>Fallen stone, lying where it rolled.</summary>
        private static void DrRubble(DressCtx d, Vector3 p, float s) { d.Put("Street/Rubble" + d.Pick(2), p, d.Yaw(), Vector3.one * s); }

        /// <summary>A huddle of candles of different heights, lit.</summary>
        private static void DrCandles(DressCtx d, Vector3 p, Tint flame) { d.Put("Street/Candles" + d.Pick(2), p, d.Yaw(), Vector3.one, "Flame", flame); }

        /// <summary>A ball cupped by stone leaves on a plinth: a gatepost's finial, a garden ornament.</summary>
        private static void DrOrb(DressCtx d, Vector3 p, Tint ball) { d.Put("Street/Ornament", p, d.Yaw(), Vector3.one, "Ball", ball); }

        private static void DrBirdbath(DressCtx d, Vector3 p) { d.Put("Street/Birdbath", p, d.Yaw(), Vector3.one); }
        private static void DrSkep(DressCtx d, Vector3 p) { d.Put("Street/Skep", p, d.Yaw(), Vector3.one); }

        /// <summary>A weathered headstone, a little askew.</summary>
        private static void DrHeadstone(DressCtx d, Vector3 p, Vector3 o)
        {
            d.Put("Street/Headstone" + d.Pick(2), p, d.Facing(o) * Quaternion.Euler(d.R(-4f, 4f), d.R(-12f, 12f), d.R(-5f, 5f)), Vector3.one);
            if (d.Chance(0.5f)) DrTuft(d, p + o * 0.25f, 0.5f, d.m.tuft);
        }

        /// <summary>A wagon wheel leaning against the wall.</summary>
        private static void DrWagonWheel(DressCtx d, Vector3 p, Vector3 o) { d.Put("Street/WagonWheel", p - o * 0.16f, d.Facing(o), Vector3.one); }

        // ------------------------------------------------------------------ recipes: mine and undercity

        private static void DrOrePile(DressCtx d, Vector3 p, float s) { d.Put("Green/OrePile", p, d.Yaw(), Vector3.one * s, "Rock", d.m.rock, "Crystal", d.m.crystal); }

        /// <summary>A cluster of glowing crystals leaning out of the ground.</summary>
        private static void DrCrystals(DressCtx d, Vector3 p, float s)
        {
            d.Put("Green/Crystals" + d.Pick(2), p, d.Yaw(), Vector3.one * (s * 1.1f), "Rock", d.m.rock, "Crystal", d.m.crystal);
            if (d.PropFx()) SfxGlints(d, p + new Vector3(0f, 0.6f * s, 0f), Vector3.one * (0.8f * s), Color.Lerp(d.z.accentColor, Color.white, 0.4f));
        }

        private static void DrStalagmites(DressCtx d, Vector3 p, float s) { d.Put("Green/Stalagmites" + d.Pick(2), p, d.Yaw(), new Vector3(s, s * d.R(0.8f, 1.3f), s), "Rock", d.m.rock); }

        /// <summary>An ore tub on four little wheels, heaped up.</summary>
        private static void DrOreCart(DressCtx d, Vector3 p, Vector3 o) { d.Put("Street/OreCart", p, d.Facing(o), Vector3.one * 0.95f, "Glow", d.m.crystal); }

        /// <summary>An oil drum, painted or rusty, sometimes with something glowing in it.</summary>
        private static void DrDrum(DressCtx d, Vector3 p, float s, Tint body, bool glowing)
        {
            d.Put("Street/Drum" + (glowing ? 1 : 0), p, d.Yaw(), Vector3.one * s, "Paint", body, "Glow", d.m.glowCap);
            if (glowing && d.PropFx()) SfxSpores(d, p + new Vector3(0f, 0.95f * s + 0.3f, 0f), new Vector3(0.3f, 0.3f, 0.3f), new Color(0.4f, 1f, 0.8f));
        }

        private static void DrTank(DressCtx d, Vector3 p, Vector3 o) { d.Put("Street/Tank", p, d.Facing(o), Vector3.one * 0.94f); }

        /// <summary>A cowl out of the ground, puffing steam into the street.</summary>
        private static void DrVent(DressCtx d, Vector3 p, Vector3 o)
        {
            float h = d.R(0.8f, 1.1f);
            d.Put("Street/Vent", p, d.Facing(o), Vector3.one * h);
            if (d.PropFx()) SfxSteam(d, p + o * 0.5f + new Vector3(0f, 1.2f * h, 0f), o);
        }

        private static void DrGears(DressCtx d, Vector3 p, float s) { d.Put("Street/Gears" + d.Pick(2), p, d.Yaw(), Vector3.one * s); }
        private static void DrSpool(DressCtx d, Vector3 p, Vector3 o) { d.Put("Street/Spool", p, d.Facing(o), Vector3.one); }
        private static void DrScrap(DressCtx d, Vector3 p, float s) { d.Put("Street/Scrap" + d.Pick(2), p, d.Yaw(), Vector3.one * s); }

        /// <summary>An upright boiler with a firebox grin, its flue puffing steam.</summary>
        private static void DrBoiler(DressCtx d, Vector3 p, Vector3 o)
        {
            d.Put("Street/Boiler", p, d.Facing(o), Vector3.one);
            if (d.PropFx()) SfxSteam(d, p + new Vector3(0f, 4f, 0f), Vector3.up);
        }

        // ------------------------------------------------------------------ recipes: on the walls

        /// <summary>Ivy climbing the wall from its foot, as high as the wall lets it.</summary>
        private static void DrIvy(DressCtx d, Vector3 p, Vector3 o)
        {
            float top = Mathf.Min(d.wallH - 0.6f, d.R(2.6f, 5.4f));
            if (top < 0.8f) return;
            d.Put("Green/Ivy" + d.Pick(2), p, d.Facing(o), new Vector3(d.R(0.95f, 1.35f), top / 4f, 1f), "Leaf", d.Leaf(), "Petal", d.m.blooms ? d.Petal() : d.m.leaf[0]);
        }

        /// <summary>Greenery spilling over the top of a low wall and a tuft at its foot.</summary>
        private static void DrDrape(DressCtx d, Vector3 p, Vector3 o)
        {
            d.Put("Green/Drape", p, d.Facing(o), Vector3.one * d.R(0.95f, 1.1f), "Leaf", d.Leaf(), "Petal", d.m.blooms ? d.Petal() : d.m.leaf[0]);
            DrTuft(d, p + o * 0.25f, 0.55f, d.m.tuft);
        }

        /// <summary>A flower box on the sill at p (a point on the wall's face).</summary>
        private static void DrWindowBox(DressCtx d, Vector3 p, Vector3 o) { d.Put("Green/WindowBox", p, d.Facing(o), Vector3.one, "Leaf", d.Leaf(), "Petal", d.Petal(), "Tuft", d.m.tuft); }

        /// <summary>A basket of flowers hung from a bracket (the bracket 3.3 m up the wall).</summary>
        private static void DrHangingBasket(DressCtx d, Vector3 p, Vector3 o)
        {
            d.Put("Green/HangingBasket", p + new Vector3(0f, Mathf.Min(3.3f, d.wallH - 0.5f), 0f), d.Facing(o), Vector3.one, "Leaf", d.Leaf(), "Petal", d.Petal(), "Tuft", d.m.tuft);
        }

        /// <summary>A lantern on a scrolled bracket, 2.7 m up.</summary>
        private static void DrWallLantern(DressCtx d, Vector3 p, Vector3 o, Tint globe)
        {
            d.Put("Street/WallLantern", p + new Vector3(0f, Mathf.Min(2.7f, d.wallH - 0.4f), 0f), d.Facing(o), Vector3.one, "Globe", globe);
        }

        private static void DrLifeRing(DressCtx d, Vector3 p, Vector3 o, Tint paint) { d.Put("Street/LifeRing", p + new Vector3(0f, 1.7f, 0f), d.Facing(o), Vector3.one * 0.85f, "Paint", paint); }
        private static void DrWheelRing(DressCtx d, Vector3 p, Vector3 o) { d.Put("Street/WheelRing", p + new Vector3(0f, 1.75f, 0f), d.Facing(o), Vector3.one); }
        private static void DrJarShelf(DressCtx d, Vector3 p, Vector3 o, Color[] mats) { d.Put("Street/JarShelf", p + new Vector3(0f, 1.5f, 0f), d.Facing(o), Vector3.one, "Pot", mats[d.Pick(mats.Length)]); }

        /// <summary>A string of red peppers hung from a peg to dry.</summary>
        private static void DrRistra(DressCtx d, Vector3 p, Vector3 o) { d.Put("Street/Ristra", p + new Vector3(0f, Mathf.Min(2.5f, d.wallH - 0.4f), 0f), d.Facing(o), Vector3.one); }

        /// <summary>Crystals growing out of the rock face.</summary>
        private static void DrWallCrystals(DressCtx d, Vector3 p, Vector3 o)
        {
            Vector3 at = p + new Vector3(0f, d.R(0.8f, Mathf.Max(1f, Mathf.Min(3.4f, d.wallH - 0.6f))), 0f);
            d.Put("Green/WallCrystals", at, d.Facing(o) * Quaternion.Euler(0f, 0f, d.R(0f, 360f)), Vector3.one * d.R(0.8f, 1.3f), "Rock", d.m.rock, "Crystal", d.m.crystal);
            if (d.PropFx()) SfxGlints(d, at + o * 0.3f, new Vector3(0.7f, 0.7f, 0.7f), Color.Lerp(d.z.accentColor, Color.white, 0.4f));
        }

        /// <summary>A round brass pressure gauge on the wall, on a stub of pipe.</summary>
        private static void DrGauge(DressCtx d, Vector3 p, Vector3 o) { d.Put("Street/Gauge", p + new Vector3(0f, d.R(1.3f, 1.9f), 0f), d.Facing(o), Vector3.one); }

        /// <summary>A run of pipe along the wall with an elbow down to the ground and a valve wheel.</summary>
        private static void DrPipeRun(DressCtx d, Vector3 p, Vector3 o)
        {
            float y = d.R(1.9f, Mathf.Max(2f, Mathf.Min(2.6f, d.wallH - 0.5f)));
            Quaternion face = d.Facing(o);
            d.Put("Street/PipeRun", p + new Vector3(0f, y, 0f), face, Vector3.one);
            d.Put("Street/PipeDrop", p + new Vector3(0f, y - 0.2f, 0f) + face * new Vector3(0.92f, 0f, 0f), face, new Vector3(1f, y - 0.2f, 1f));
        }

        /// <summary>Glowing bracket fungus: half-round shelves growing out of the wall.</summary>
        private static void DrBrackets(DressCtx d, Vector3 p, Vector3 o)
        {
            float y = d.R(0.4f, 0.8f);
            d.Put("Green/Brackets", p + new Vector3(0f, y, 0f), d.Facing(o), Vector3.one, "Cap", d.m.glowCap);
            if (d.PropFx()) SfxSpores(d, p + new Vector3(0f, y + 1.2f, 0f) + o * 0.3f, new Vector3(0.6f, 0.8f, 0.6f), new Color(0.4f, 1f, 0.85f));
        }

        // ------------------------------------------------------------------ recipes: strings across the street

        /// <summary>
        /// Beads (lanterns, blooms, bulbs, pennants: a model hung from its top) along a sagging cord from a to b, one about
        /// every 'every' metres, all turned to face along the street.
        /// </summary>
        private static void DrGarland(DressCtx d, Vector3 a, Vector3 b, float every, string bead, string slot, Tint[] mats)
        {
            float len = (b - a).magnitude;
            int beads = Mathf.Clamp(Mathf.RoundToInt(len / every), 2, 18);
            float sag = len * d.R(0.05f, 0.09f);
            Vector3 flat = b - a;
            flat.y = 0f;
            Quaternion hang = flat.sqrMagnitude > 0.001f ? Quaternion.LookRotation(Vector3.Cross(Vector3.up, flat.normalized)) : Quaternion.identity;
            int shift = d.Pick(mats.Length);
            bool two = HasModel(bead + "1");
            Vector3 prev = a;
            for (int k = 1; k <= beads + 1; k++)
            {
                float t = k / (float)(beads + 1);
                Vector3 at = Vector3.Lerp(a, b, t) - new Vector3(0f, Mathf.Sin(t * Mathf.PI) * sag, 0f);
                Vector3 seg = at - prev;
                if (seg.sqrMagnitude > 0.0001f) d.Put("Street/Cord", (at + prev) * 0.5f, Quaternion.LookRotation(seg.normalized), new Vector3(1f, 1f, seg.magnitude));
                if (k <= beads) d.Put(two ? bead + k % 2 : bead, at, hang, Vector3.one * d.R(0.9f, 1.1f), slot, mats[(k + shift) % mats.Length]);
                prev = at;
            }
        }

        /// <summary>A net hung with floats, swagged on the wall between two pegs.</summary>
        private static void DrNetFloats(DressCtx d, Vector3 p, Vector3 o) { d.Put("Street/NetFloats", p + new Vector3(0f, 2.3f, 0f), d.Facing(o), Vector3.one, "Paint", d.Paint()); }

        // ------------------------------------------------------------------ the kits

        private static DressKit DressKitFor(DressCtx ctx)
        {
            ZoneTextureStyle st = ctx.st;
            var kit = new DressKit();
            // Pieces most streets share.
            DressProp weeds = Dp(3f, 0.4f, 0.25f, 0f, (d, p, o) => DrWeeds(d, p, o));
            DressProp barrel = Dp(2f, 0.45f, 0.45f, 1f, (d, p, o) => DrBarrel(d, p, d.R(0.85f, 1.1f), d.Pick(3) == 0 ? 1 : 0));
            DressProp barrels = Dp(1f, 0.95f, 0.5f, 1.2f, (d, p, o) => DrBarrelStack(d, p, o));
            DressProp sacks = Dp(1f, 0.7f, 0.42f, 0.6f, (d, p, o) => DrSacks(d, p, o, 2 + d.Pick(2)));
            DressProp bush = Dp(2f, 0.7f, 0.6f, 0f, (d, p, o) => DrBush(d, p, d.R(0.8f, 1.3f), d.m.blooms && d.Chance(0.4f)));
            DressProp rock = Dp(1.5f, 0.55f, 0.55f, 0.5f, (d, p, o) => DrBoulder(d, p, d.R(0.5f, 0.9f), d.m.mossy));
            DressProp woodpile = Dp(1f, 0.8f, 0.5f, 0.8f, (d, p, o) => DrWoodpile(d, p, o));
            DressProp lamp = Dp(0.6f, 0.22f, 0.22f, 0f, (d, p, o) => DrGlobeLamp(d, p, d.R(0.9f, 1.3f), d.m.glow));
            DressProp cart = Dp(2f, 1.5f, 0.7f, 1f, (d, p, o) => DrCart(d, p, o));
            DressProp well = Dp(1.2f, 1.2f, 1.2f, 1f, (d, p, o) => DrWell(d, p, o));
            DressProp hay = Dp(1f, 1.2f, 0.65f, 0.9f, (d, p, o) => DrHay(d, p, o));
            DressProp ivy = Df(3f, 1f, 0f, 5.6f, (d, p, o) => DrIvy(d, p, o));
            DressProp wallLamp = Df(1.5f, 0.3f, 2.2f, 3f, (d, p, o) => DrWallLantern(d, p, o, d.m.glow));

            switch (st)
            {
                case ZoneTextureStyle.Garden:
                    kit.wall = new[]
                    {
                        weeds, bush, barrel, lamp,
                        Dp(4f, 0.45f, 0.45f, 0.8f, (d, p, o) => DrPlanter(d, p, d.R(0.8f, 1.2f), d.Pick(3))),
                        Dp(2.5f, 0.6f, 0.5f, 0f, (d, p, o) => DrBush(d, p, d.R(0.9f, 1.4f), true)),
                        Dp(1f, 0.9f, 0.4f, 0.7f, (d, p, o) => DrJars(d, p, o, 3, d.m.pots)),
                        Dp(0.8f, 0.42f, 0.42f, 0.9f, (d, p, o) => DrSkep(d, p)),
                        Dp(0.6f, 0.6f, 0.4f, 0f, (d, p, o) => DrPumpkins(d, p, 2 + d.Pick(2))),
                        Dp(1f, 0.7f, 0.5f, 0f, (d, p, o) => DrSunflowers(d, p)),
                    };
                    kit.nook = new[] { cart, well, hay, Dp(1.2f, 0.6f, 0.6f, 1f, (d, p, o) => DrBirdbath(d, p)), Dp(1f, 0.5f, 0.5f, 1.2f, (d, p, o) => DrOrb(d, p, d.m.stone)) };
                    kit.face = new[] { ivy, wallLamp, Df(3f, 0.45f, 2.3f, 3.6f, (d, p, o) => DrHangingBasket(d, p, o)) };
                    kit.lawn = new[]
                    {
                        Dp(4f, 0.7f, 0.7f, 0f, (d, p, o) => DrBush(d, p, d.R(0.9f, 1.5f), true)), rock,
                        Dp(1.2f, 0.7f, 0.7f, 0f, (d, p, o) => DrSunflowers(d, p)),
                        Dp(0.6f, 0.4f, 0.4f, 0f, (d, p, o) => DrMushrooms(d, p, 3 + d.Pick(3), 0.26f, d.m.capRed)),
                        Dp(0.5f, 1.1f, 1.1f, 0f, (d, p, o) => DrFairyRing(d, p)),
                        Dp(0.4f, 0.6f, 0.6f, 1f, (d, p, o) => DrBirdbath(d, p)),
                    };
                    kit.top = new[] { Dp(6f, 1.1f, 1.1f, 0f, (d, p, o) => DrHedgeMound(d, p)), Dp(1f, 0.5f, 0.5f, 0f, (d, p, o) => DrBush(d, p, d.R(0.9f, 1.3f), true)) };
                    kit.wallRate = 1.3f; kit.faceRate = 0.6f; kit.lawnRate = 0.8f; kit.topRate = 3.2f;
                    kit.tufts = 9f; kit.flowers = 2.5f; kit.windowBoxes = 0.8f; kit.borders = true; kit.drapes = true;
                    kit.hang = (d, a, b) => DrGarland(d, a, b, 0.7f, "Green/BeadBloom", "Petal", Tint.All(d.m.petal));
                    break;

                case ZoneTextureStyle.Docks:
                    kit.wall = new[]
                    {
                        weeds, barrel, sacks, lamp,
                        Dp(3f, 0.95f, 0.5f, 1.2f, (d, p, o) => DrBarrelStack(d, p, o)),
                        Dp(2.5f, 0.5f, 0.5f, 0f, (d, p, o) => DrRopeCoil(d, p, d.R(0.8f, 1.1f))),
                        Dp(2f, 0.6f, 0.4f, 0f, (d, p, o) => DrFloats(d, p, 3 + d.Pick(3))),
                        Dp(1.5f, 0.42f, 0.42f, 0.5f, (d, p, o) => DrBasket(d, p, d.R(0.9f, 1.2f), 0)),
                        Dp(1f, 0.9f, 0.4f, 0.7f, (d, p, o) => DrJars(d, p, o, 2 + d.Pick(2), d.m.pots)),
                    };
                    kit.nook = new[] { cart, barrels, Dp(1.5f, 1.7f, 0.75f, 0.8f, (d, p, o) => DrBoat(d, p, o)), Dp(1f, 0.8f, 0.8f, 0f, (d, p, o) => { DrRopeCoil(d, p, 1.4f); DrFloats(d, p + new Vector3(0f, 0.4f, 0f), 4); }) };
                    kit.face = new[]
                    {
                        wallLamp, Df(2f, 0.5f, 1.2f, 2.3f, (d, p, o) => DrLifeRing(d, p, o, d.m.paint[d.Pick(2)])),
                        Df(2f, 1.2f, 1.7f, 2.4f, (d, p, o) => DrNetFloats(d, p, o)), Df(0.6f, 1f, 0f, 4f, (d, p, o) => DrIvy(d, p, o)),
                    };
                    kit.lawn = new[] { rock, bush, Dp(1f, 0.9f, 0.9f, 0f, (d, p, o) => DrDriftwood(d, p)) };
                    kit.top = new[] { barrel, Dp(1.5f, 0.5f, 0.5f, 0f, (d, p, o) => DrRopeCoil(d, p, 1f)), Dp(1f, 0.6f, 0.6f, 0f, (d, p, o) => DrFloats(d, p, 4)), bush };
                    kit.tufts = 5f; kit.flowers = 0.4f; kit.windowBoxes = 0.15f; kit.drapes = true; kit.lawnRate = 0.4f;
                    kit.hang = (d, a, b) => DrGarland(d, a, b, 0.9f, "Street/BeadFlag", "Paint", Tint.All(d.m.paint));
                    kit.hangChance = 0.22f;
                    break;

                case ZoneTextureStyle.Forge:
                    kit.wall = new[]
                    {
                        barrel, sacks, woodpile,
                        Dp(1f, 0.4f, 0.25f, 0f, (d, p, o) => DrWeeds(d, p, o)),
                        Dp(4f, 0.9f, 0.4f, 0.7f, (d, p, o) => DrJars(d, p, o, 2 + d.Pick(3), d.m.glazes)),
                        Dp(2f, 0.75f, 0.6f, 0.5f, (d, p, o) => DrCoalHeap(d, p, d.R(0.8f, 1.1f))),
                        Dp(1.5f, 0.55f, 0.55f, 0.5f, (d, p, o) => DrBoulder(d, p, d.R(0.5f, 0.9f), false)),
                        Dp(0.9f, 0.42f, 0.42f, 1f, (d, p, o) => DrBrazier(d, p, d.m.ember, new Color(1f, 0.55f, 0.2f))),
                        Dp(1.2f, 0.42f, 0.42f, 0.5f, (d, p, o) => DrBasket(d, p, d.R(0.9f, 1.2f), 2)),
                    };
                    kit.nook = new[] { cart, woodpile, Dp(2.5f, 1.25f, 1.25f, 1.6f, (d, p, o) => DrOven(d, p, o, 1f)) };
                    kit.face = new[] { Df(1.5f, 0.3f, 2.2f, 3f, (d, p, o) => DrWallLantern(d, p, o, d.m.ember)), Df(2f, 0.8f, 1.3f, 2.1f, (d, p, o) => DrJarShelf(d, p, o, d.m.glazes)), Df(0.5f, 1f, 0f, 4f, (d, p, o) => DrIvy(d, p, o)) };
                    kit.lawn = new[] { rock, Dp(2f, 0.8f, 0.8f, 0f, (d, p, o) => DrCoalHeap(d, p, d.R(0.8f, 1.3f))), Dp(1f, 0.6f, 0.6f, 0f, (d, p, o) => DrSage(d, p, 1f)) };
                    kit.top = new[] { Dp(2f, 0.6f, 0.6f, 0f, (d, p, o) => DrJars(d, p, o, 2, d.m.glazes)), Dp(1f, 0.8f, 0.8f, 0f, (d, p, o) => DrCoalHeap(d, p, 1f)), barrel };
                    kit.tufts = 4f; kit.flowers = 0.2f; kit.windowBoxes = 0.1f; kit.lawnRate = 0.5f;
                    kit.hang = (d, a, b) => DrGarland(d, a, b, 2.2f, "Street/BeadLantern", "Globe", new[] { d.m.ember, d.m.lanterns[2] });
                    kit.hangChance = 0.2f;
                    break;

                case ZoneTextureStyle.Forest:
                    kit.wall = new[]
                    {
                        weeds, barrel, bush, rock, lamp,
                        Dp(3f, 0.8f, 0.5f, 0.8f, (d, p, o) => DrWoodpile(d, p, o)),
                        Dp(2f, 0.4f, 0.4f, 0f, (d, p, o) => DrMushrooms(d, p, 3 + d.Pick(3), 0.28f, d.Chance(0.5f) ? d.m.capRed : d.m.capTan)),
                        Dp(1f, 0.45f, 0.45f, 0.8f, (d, p, o) => DrPlanter(d, p, 1f, d.Pick(2))),
                    };
                    kit.nook = new[] { cart, well, woodpile };
                    kit.face = new[] { Df(5f, 1f, 0f, 5.6f, (d, p, o) => DrIvy(d, p, o)), wallLamp };
                    kit.lawn = new[] { rock, Dp(0.6f, 1.1f, 1.1f, 0f, (d, p, o) => DrFairyRing(d, p)) };
                    kit.top = new[] { Dp(5f, 1.1f, 1.1f, 0f, (d, p, o) => DrHedgeMound(d, p)), rock };
                    kit.faceRate = 0.7f; kit.lawnRate = 0.25f; kit.topRate = 2.6f; kit.tufts = 3f; kit.flowers = 0f; kit.windowBoxes = 0.3f; kit.drapes = true;
                    kit.hang = (d, a, b) => DrGarland(d, a, b, 2f, "Street/BeadLantern", "Globe", new[] { d.m.glow });
                    break;

                case ZoneTextureStyle.Keep:
                    kit.wall = new[]
                    {
                        barrel, rock,
                        Dp(2f, 0.4f, 0.25f, 0f, (d, p, o) => DrWeeds(d, p, o)),
                        Dp(3f, 0.9f, 0.7f, 0.5f, (d, p, o) => DrRubble(d, p, 1f)),
                        Dp(2f, 0.9f, 0.4f, 0.7f, (d, p, o) => DrJars(d, p, o, 2 + d.Pick(2), new[] { d.m.stone.color, d.m.rock.color })),
                        Dp(1.2f, 0.42f, 0.42f, 1f, (d, p, o) => DrBrazier(d, p, d.m.crystal, d.z.accentColor)),
                        Dp(1.5f, 0.35f, 0.3f, 0f, (d, p, o) => DrCandles(d, p, d.m.crystal)),
                        Dp(1.2f, 0.4f, 0.4f, 0f, (d, p, o) => DrMushrooms(d, p, 3 + d.Pick(3), 0.28f, d.m.glowCap)),
                        Dp(1f, 0.42f, 0.42f, 1.2f, (d, p, o) => DrOrb(d, p, d.m.rock)),
                        Dp(1f, 0.22f, 0.22f, 0f, (d, p, o) => DrGlobeLamp(d, p, d.R(0.9f, 1.3f), d.m.crystal)),
                    };
                    kit.nook = new[] { Dp(2f, 1.2f, 1f, 0.7f, (d, p, o) => { DrRubble(d, p, 1.5f); DrRubble(d, p + d.Side(o) * 0.6f, 1f); }), well, Dp(1f, 0.5f, 0.5f, 1.2f, (d, p, o) => DrOrb(d, p, d.m.crystal)) };
                    kit.face = new[] { Df(3f, 1f, 0f, 5f, (d, p, o) => DrIvy(d, p, o)), Df(2f, 0.3f, 2.2f, 3f, (d, p, o) => DrWallLantern(d, p, o, d.m.crystal)) };
                    kit.lawn = new[]
                    {
                        rock, Dp(2f, 0.9f, 0.9f, 0f, (d, p, o) => DrRubble(d, p, 1f)), Dp(1.5f, 0.4f, 0.4f, 0.8f, (d, p, o) => DrHeadstone(d, p, o)),
                        Dp(1f, 0.4f, 0.4f, 0f, (d, p, o) => DrMushrooms(d, p, 3 + d.Pick(3), 0.28f, d.m.glowCap)), Dp(1.5f, 0.6f, 0.6f, 0f, (d, p, o) => DrSage(d, p, 1f)),
                    };
                    kit.top = new[] { Dp(2f, 0.9f, 0.9f, 0f, (d, p, o) => DrRubble(d, p, 1f)), Dp(1f, 0.5f, 0.5f, 0f, (d, p, o) => DrOrb(d, p, d.m.rock)), rock };
                    kit.tufts = 4f; kit.flowers = 0f; kit.drapes = true; kit.lawnRate = 0.6f; kit.topRate = 1.6f;
                    kit.hang = (d, a, b) => DrGarland(d, a, b, 1.1f, "Street/BeadFlag", "Paint", new Tint[] { d.m.crystal.color, new Color(0.2f, 0.2f, 0.24f), d.m.rock });
                    kit.hangChance = 0.2f;
                    break;

                case ZoneTextureStyle.Desert:
                case ZoneTextureStyle.Boomtown:
                    bool town = st == ZoneTextureStyle.Boomtown;
                    kit.wall = new[]
                    {
                        barrel, sacks,
                        Dp(2f, 0.4f, 0.25f, 0f, (d, p, o) => DrWeeds(d, p, o)),
                        Dp(town ? 1.5f : 3f, 0.9f, 0.4f, 0.7f, (d, p, o) => DrJars(d, p, o, 2 + d.Pick(2), new[] { d.m.clay.color, d.m.glazes[2] })),
                        Dp(2f, 0.5f, 0.5f, 0.6f, (d, p, o) => DrBarrelCactus(d, p, d.R(0.6f, 0.95f))),
                        Dp(town ? 0.8f : 2f, 0.6f, 0.5f, 0.6f, (d, p, o) => DrPricklyPear(d, p, d.R(0.8f, 1.1f))),
                        Dp(1.5f, 0.7f, 0.7f, 0f, (d, p, o) => DrAgave(d, p, d.R(0.7f, 1f))),
                        Dp(1.5f, 0.6f, 0.5f, 0f, (d, p, o) => DrSage(d, p, d.R(0.8f, 1.2f))),
                        Dp(1.5f, 0.5f, 0.5f, 0f, (d, p, o) => DrTumbleweed(d, p, d.R(0.6f, 1f))),
                        Dp(1.5f, 0.6f, 0.2f, 0f, (d, p, o) => DrWagonWheel(d, p, o)),
                        Dp(1.2f, 0.55f, 0.55f, 0.5f, (d, p, o) => DrBoulder(d, p, d.R(0.5f, 0.9f), false)),
                        Dp(1f, 0.42f, 0.42f, 0.5f, (d, p, o) => DrBasket(d, p, d.R(0.9f, 1.2f), 4)),
                        Dp(town ? 1.2f : 0.3f, 0.45f, 0.45f, 0.8f, (d, p, o) => DrPlanter(d, p, 1f, 3 + d.Pick(2))),
                    };
                    kit.nook = new[] { cart, hay, well, barrels, Dp(town ? 0.6f : 2.5f, 1.25f, 1.25f, 1.6f, (d, p, o) => DrOven(d, p, o, 0.9f)) };
                    kit.face = new[]
                    {
                        wallLamp, Df(3f, 0.25f, 1.5f, 2.7f, (d, p, o) => DrRistra(d, p, o)),
                        Df(1.5f, 0.6f, 1.1f, 2.4f, (d, p, o) => DrWheelRing(d, p, o)),
                    };
                    kit.lawn = new[]
                    {
                        Dp(3f, 0.6f, 0.6f, 0f, (d, p, o) => DrSage(d, p, d.R(0.8f, 1.3f))), Dp(2f, 0.5f, 0.5f, 0.6f, (d, p, o) => DrBarrelCactus(d, p, d.R(0.6f, 1f))),
                        Dp(2f, 0.6f, 0.6f, 0.6f, (d, p, o) => DrPricklyPear(d, p, d.R(0.8f, 1.2f))), Dp(1.5f, 0.7f, 0.7f, 0f, (d, p, o) => DrAgave(d, p, d.R(0.8f, 1.2f))),
                        Dp(2f, 0.55f, 0.55f, 0.5f, (d, p, o) => DrBoulder(d, p, d.R(0.5f, 1.1f), false)), Dp(1.5f, 0.5f, 0.5f, 0f, (d, p, o) => DrTumbleweed(d, p, d.R(0.6f, 1.1f))),
                    };
                    kit.top = new[] { Dp(2f, 0.55f, 0.55f, 0f, (d, p, o) => DrBoulder(d, p, d.R(0.5f, 1f), false)), Dp(2f, 0.5f, 0.5f, 0f, (d, p, o) => DrBarrelCactus(d, p, d.R(0.6f, 1f))), barrel, sacks };
                    kit.tufts = 5f; kit.flowers = 0.3f; kit.lawnRate = 0.7f; kit.faceRate = 0.4f; kit.topRate = 1.8f;
                    kit.hang = (d, a, b) => DrGarland(d, a, b, 0.8f, "Street/BeadFlag", "Paint", Tint.All(d.m.paint));
                    kit.hangChance = town ? 0.3f : 0.18f;
                    break;

                case ZoneTextureStyle.Mine:
                    kit.wall = new[]
                    {
                        rock, barrel, woodpile,
                        Dp(3f, 0.75f, 0.6f, 0.5f, (d, p, o) => DrOrePile(d, p, d.R(0.8f, 1.1f))),
                        Dp(2.5f, 0.5f, 0.5f, 0f, (d, p, o) => DrCrystals(d, p, d.R(0.6f, 1f))),
                        Dp(2f, 0.5f, 0.5f, 0.6f, (d, p, o) => DrStalagmites(d, p, d.R(0.7f, 1.1f))),
                        Dp(1.5f, 0.45f, 0.45f, 1f, (d, p, o) => DrBarrel(d, p, 0.9f, 2)),
                        Dp(1.5f, 0.4f, 0.4f, 0f, (d, p, o) => DrMushrooms(d, p, 3 + d.Pick(3), 0.28f, d.m.glowCap)),
                        Dp(1f, 0.42f, 0.42f, 0.5f, (d, p, o) => DrBasket(d, p, d.R(0.9f, 1.2f), 3)),
                        Dp(1f, 0.22f, 0.22f, 0f, (d, p, o) => DrGlobeLamp(d, p, d.R(0.9f, 1.3f), d.m.glow)),
                        Dp(0.8f, 0.5f, 0.5f, 0f, (d, p, o) => DrRopeCoil(d, p, 0.9f)),
                    };
                    kit.nook = new[] { Dp(2f, 0.85f, 0.65f, 1f, (d, p, o) => DrOreCart(d, p, o)), woodpile, Dp(1.5f, 0.9f, 0.9f, 0.6f, (d, p, o) => { DrCrystals(d, p, 1.6f); DrOrePile(d, p + d.Side(o) * 0.7f, 0.8f); }) };
                    kit.face = new[] { Df(4f, 0.6f, 0.4f, 3.8f, (d, p, o) => DrWallCrystals(d, p, o)), Df(2f, 0.3f, 2.2f, 3f, (d, p, o) => DrWallLantern(d, p, o, d.m.glow)) };
                    kit.lawn = new[]
                    {
                        rock, Dp(2f, 0.5f, 0.5f, 0.6f, (d, p, o) => DrStalagmites(d, p, d.R(0.7f, 1.3f))), Dp(1.5f, 0.5f, 0.5f, 0f, (d, p, o) => DrCrystals(d, p, d.R(0.6f, 1.1f))),
                        Dp(1.5f, 0.4f, 0.4f, 0f, (d, p, o) => DrMushrooms(d, p, 3 + d.Pick(3), 0.3f, d.m.glowCap)), Dp(1f, 0.7f, 0.7f, 0f, (d, p, o) => DrPuddle(d, p, d.R(0.9f, 1.6f), d.m.pool, false)),
                    };
                    kit.top = new[] { rock, Dp(1.5f, 0.5f, 0.5f, 0f, (d, p, o) => DrStalagmites(d, p, 1f)), Dp(1.5f, 0.5f, 0.5f, 0f, (d, p, o) => DrCrystals(d, p, 0.9f)), Dp(1f, 0.75f, 0.75f, 0f, (d, p, o) => DrOrePile(d, p, 1f)) };
                    kit.tufts = 2f; kit.flowers = 0f; kit.lawnRate = 0.7f; kit.faceRate = 0.55f; kit.topRate = 1.8f;
                    kit.hang = (d, a, b) => DrGarland(d, a, b, 2.4f, "Street/BeadLantern", "Globe", new[] { d.m.glow });
                    kit.hangChance = 0.25f;
                    break;

                case ZoneTextureStyle.Undercity:
                    kit.wall = new[]
                    {
                        barrel, sacks,
                        Dp(0.6f, 0.4f, 0.25f, 0f, (d, p, o) => DrWeeds(d, p, o)),
                        Dp(3f, 0.4f, 0.4f, 1f, (d, p, o) => DrDrum(d, p, d.R(0.9f, 1.1f), d.Chance(0.4f) ? d.m.rust : new Tint(d.Paint()), d.Chance(0.25f))),
                        Dp(1.2f, 1.25f, 0.55f, 1.2f, (d, p, o) => DrTank(d, p, o)),
                        Dp(1.5f, 0.35f, 0.35f, 1f, (d, p, o) => DrVent(d, p, o)),
                        Dp(1.5f, 0.75f, 0.45f, 0.8f, (d, p, o) => DrGears(d, p, d.R(0.8f, 1.1f))),
                        Dp(1.2f, 0.65f, 0.6f, 0.9f, (d, p, o) => DrSpool(d, p, o)),
                        Dp(2f, 0.4f, 0.4f, 0f, (d, p, o) => DrMushrooms(d, p, 3 + d.Pick(3), 0.3f, d.m.glowCap)),
                        Dp(1.5f, 0.8f, 0.65f, 0.5f, (d, p, o) => DrScrap(d, p, d.R(0.8f, 1.1f))),
                        Dp(1f, 0.22f, 0.22f, 0f, (d, p, o) => DrGlobeLamp(d, p, d.R(0.9f, 1.4f), Neon(d.Pick(6)))),
                        Dp(1f, 0.45f, 0.4f, 0f, (d, p, o) => DrPuddle(d, p, d.R(0.7f, 0.9f), d.m.sludge, true)),
                    };
                    kit.nook = new[]
                    {
                        Dp(2f, 0.95f, 0.95f, 1.6f, (d, p, o) => DrBoiler(d, p, o)), Dp(1f, 0.9f, 0.7f, 0.8f, (d, p, o) => DrGears(d, p, 1.5f)),
                        Dp(1f, 0.85f, 0.65f, 1f, (d, p, o) => DrOreCart(d, p, o)), Dp(1f, 0.9f, 0.8f, 0.6f, (d, p, o) => DrScrap(d, p, 1.4f)),
                    };
                    kit.face = new[]
                    {
                        Df(2f, 0.3f, 0.7f, 2f, (d, p, o) => DrGauge(d, p, o)), Df(2f, 1.1f, 0f, 2.8f, (d, p, o) => DrPipeRun(d, p, o)),
                        Df(2f, 0.5f, 0.4f, 2.6f, (d, p, o) => DrBrackets(d, p, o)),
                    };
                    kit.lawn = new[]
                    {
                        Dp(3f, 0.4f, 0.4f, 0f, (d, p, o) => DrMushrooms(d, p, 3 + d.Pick(4), 0.34f, d.m.glowCap)), Dp(2f, 0.8f, 0.8f, 0f, (d, p, o) => DrScrap(d, p, d.R(0.8f, 1.2f))),
                        Dp(1.5f, 0.4f, 0.4f, 0.9f, (d, p, o) => DrDrum(d, p, 1f, d.m.rust, d.Chance(0.4f))), Dp(2f, 0.8f, 0.8f, 0f, (d, p, o) => DrPuddle(d, p, d.R(1f, 1.8f), d.m.sludge, true)),
                        Dp(1f, 0.5f, 0.5f, 0.6f, (d, p, o) => DrStalagmites(d, p, d.R(0.6f, 1f))), Dp(1f, 0.75f, 0.75f, 0f, (d, p, o) => DrGears(d, p, 1f)),
                    };
                    kit.top = new[]
                    {
                        Dp(2f, 0.4f, 0.4f, 0f, (d, p, o) => DrDrum(d, p, 1f, d.Paint(), d.Chance(0.3f))), Dp(1f, 1.25f, 0.6f, 0f, (d, p, o) => DrTank(d, p, o)),
                        Dp(1f, 0.75f, 0.75f, 0f, (d, p, o) => DrGears(d, p, 1f)), Dp(1.5f, 0.4f, 0.4f, 0f, (d, p, o) => DrMushrooms(d, p, 4, 0.34f, d.m.glowCap)),
                        Dp(1f, 0.65f, 0.65f, 0f, (d, p, o) => DrSpool(d, p, o)),
                    };
                    kit.tufts = 2f; kit.flowers = 0f; kit.lawnRate = 0.8f; kit.faceRate = 0.6f; kit.topRate = 1.8f;
                    kit.hang = (d, a, b) => DrGarland(d, a, b, 0.9f, "Street/BeadBulb", "Globe", new[] { Neon(0), Neon(1), Neon(2), Neon(3) });
                    kit.hangChance = 0.4f;
                    break;

                default:    // Town: Lantern Row and anything new
                    kit.wall = new[]
                    {
                        weeds, barrel, barrels, sacks, bush, woodpile, lamp,
                        Dp(3f, 0.45f, 0.45f, 0.8f, (d, p, o) => DrPlanter(d, p, d.R(0.8f, 1.15f), d.Pick(3))),
                        Dp(0.8f, 0.9f, 0.4f, 0.7f, (d, p, o) => DrJars(d, p, o, 2 + d.Pick(2), d.m.pots)),
                        Dp(0.7f, 0.6f, 0.4f, 0f, (d, p, o) => DrPumpkins(d, p, 2 + d.Pick(2))),
                        Dp(0.7f, 0.42f, 0.42f, 0.5f, (d, p, o) => DrBasket(d, p, d.R(0.9f, 1.2f), 1)),
                    };
                    kit.nook = new[] { cart, well, hay, barrels, woodpile };
                    kit.face = new[] { ivy, wallLamp, Df(2f, 0.45f, 2.3f, 3.6f, (d, p, o) => DrHangingBasket(d, p, o)) };
                    kit.lawn = new[]
                    {
                        Dp(3f, 0.7f, 0.7f, 0f, (d, p, o) => DrBush(d, p, d.R(0.8f, 1.4f), d.Chance(0.4f))), rock,
                        Dp(1f, 0.4f, 0.4f, 0f, (d, p, o) => DrMushrooms(d, p, 3 + d.Pick(3), 0.26f, d.Chance(0.5f) ? d.m.capRed : d.m.capTan)),
                        Dp(0.3f, 1.1f, 1.1f, 0f, (d, p, o) => DrFairyRing(d, p)),
                    };
                    kit.top = new[]
                    {
                        Dp(3f, 0.6f, 0.6f, 0f, (d, p, o) => DrBush(d, p, d.R(0.9f, 1.4f), true)), Dp(2f, 0.4f, 0.4f, 0f, (d, p, o) => DrFlowers(d, p, 1.1f)),
                        Dp(1.5f, 0.45f, 0.45f, 0f, (d, p, o) => DrPlanter(d, p, 1f, d.Pick(3))), Dp(1f, 0.5f, 0.5f, 0f, (d, p, o) => DrOrb(d, p, d.m.stone)),
                    };
                    kit.windowBoxes = 0.5f; kit.drapes = true; kit.borders = true;
                    kit.hang = (d, a, b) => DrGarland(d, a, b, 1.15f, "Street/BeadLantern", "Globe", d.m.lanterns);
                    kit.hangChance = 0.45f;
                    break;
            }
            return kit;
        }
    }
}
