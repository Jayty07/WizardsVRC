using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDK3.Components;
using VRC.SDK3.Video.Components;
using VRC.SDKBase;
using VRC.Udon;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Crystal Tap's hall, after the Aureion Collegium concept sheet: a radial tower round the Starfall Crystal.
    ///   - The central core: a round bar ring round the fountain (the barkeep inside it, stools round it, mugs on it), a
    ///     lounge ring of couches, armchairs and tables on a round velvet rug, and the theatre: a four-sided screen hung
    ///     round the fountain under the crystal, the tavern's video player (TavernJukebox), controls on a lectern in the
    ///     entrance hall. The core is open right up to the oculus, with a ring chandelier.
    ///   - Seven school wedges round it under the gallery, each behind its own stone arch with a lantern: Ice's crystal
    ///     study (east), Fire's hearth lounge, Balance's concord (north, with the mirror), Myth's archive and stories,
    ///     Death's quiet reliquary, Life's garden nook and Storm's arcane lounge, each with its banner, carpet, light,
    ///     curios and a pair of couches by its arch. The eighth wedge (south) is the entrance hall.
    ///   - The gallery: a ring over the wedges reached by a double stair rising round the core's edge to a landing at the
    ///     Balance arch, a railing all round, and ten rooms off it (a bed, a desk and chair, a window with sunlight, its own
    ///     screen and video player). Over the rooms a wall hangs the seven school banners where the core can see them.
    ///   - Sunbeams come down through the oculus and the upper drum's windows.
    /// Angles: 0 = east, 90 = north (as the rest of the tavern).
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const float MezzY = 6.6f, MezzThick = 0.35f, WalkIn = 12.3f, RoomIn = 16.0f, RoomH = 3.6f;
        /// <summary>Where the wedge walls start (a column at each), with the arches between them.</summary>
        private const float PartIn = 13.3f;
        private const float ArchSpring = 3.4f, ArchRise = 2.3f;
        private const int TavernRooms = 10;
        /// <summary>The school wedges: school (SchoolLabels index), first and last bearing. The south one (247.5-292.5) is the entrance hall.</summary>
        private static readonly Vector3[] TavernNooks =
        {
            new Vector3(1, -22.5f, 22.5f),    // Ice: the crystal study (east)
            new Vector3(0, 22.5f, 67.5f),     // Fire: the hearth lounge
            new Vector3(6, 67.5f, 112.5f),    // Balance: the concord (north, with the mirror)
            new Vector3(5, 112.5f, 157.5f),   // Myth: the archive and stories
            new Vector3(4, 157.5f, 202.5f),   // Death: the quiet reliquary (west)
            new Vector3(3, 202.5f, 247.5f),   // Life: the garden nook
            new Vector3(2, 292.5f, 337.5f),   // Storm: the arcane lounge
        };
        private const float FoyerA = 270f;
        /// <summary>The double stair: each flight's middle bearing and which way it climbs (+1 toward higher bearings); both arrive at the landing in front of the Balance arch.</summary>
        private static readonly Vector2[] TavernStairs = { new Vector2(60f, 1f), new Vector2(120f, -1f) };
        private const float StairD = 10.4f, StairHalfRun = 4.85f, StairW = 1.4f;
        /// <summary>The landing: from where one flight's top arrives to the other's, out to the gallery's edge.</summary>
        private const float LandingA0 = 85f, LandingA1 = 95f, LandingIn = 10.2f;
        /// <summary>Where the first room starts (rooms are 36 degrees each); its windows then miss the entrance's sign.</summary>
        private const float TavernRoomA0 = 18f;

        private static Mesh _shaftMesh;

        /// <summary>The whole hall inside the walls (the walls, floor, roofs, entrance and bell are TavernLandmark's).</summary>
        private static void TavernHall(Transform t, Vector3 c, float R, List<UdonSharpBehaviour> behaviours, List<GameObject> mugs, List<Vector3> avoid,
            Material gold, Material darkWood, Material planks, Material ceiling, Material plaster, Material wallStone, Material trimStone)
        {
            var sun = ShaftMat("TavernSunShaft", new Color(1f, 0.8f, 0.5f, 0.32f));

            TavernGallery(t, c, R, gold, darkWood, planks, ceiling);
            TavernWedgeWalls(t, c, R, gold, wallStone, trimStone);
            TavernUpperWall(t, c, R, gold, plaster);
            var rooms = new List<TavernJukebox>();
            for (int k = 0; k < TavernRooms; k++)
                rooms.Add(TavernRoom(t, c, R, k, behaviours, plaster, sun));
            TavernJukebox theatre = TavernTheatre(t, c, R, behaviours);
            theatre.mutedInside = rooms.ToArray();
            TavernCore(t, c, R, behaviours, mugs, avoid, gold, darkWood);
            foreach (var n in TavernNooks)
            {
                TavernNook(t, c, R, (int)n.x, n.y, n.z, behaviours, mugs, wallStone, sun);
                WedgeLounge(t, c, (int)n.x, (n.y + n.z) / 2f, behaviours);
            }
            TavernFoyer(t, c, R);

            // ---- the ring chandelier over the lounge, hung from the cone on four chains
            const float chR = 9.2f, chY = 11.4f;
            for (int i = 0; i < 10; i++)
                Model(t, "Room/ChandelierArc", c + new Vector3(0, chY, 0), Quaternion.Euler(0, i * 36f, 0), Vector3.one, "Crystal", new Tint(new Color(0.8f, 0.9f, 1f), 0.4f));
            float roofAtCh = TavernRoofY(R, chR);
            for (int k = 0; k < 4; k++)
            {
                float a = 45f + 90f * k;
                ChainFrom(t, TPolar(c, chR, a, roofAtCh), roofAtCh - chY);
                PointLight(t, TPolar(c, chR, a, chY - 0.6f), new Color(1f, 0.82f, 0.6f), 18f, 1.25f);
            }

            // ---- sunbeams: down through the oculus onto the lounge's west side, and slanting in through the drum's windows
            foreach (float a in new[] { 150f, 195f, 240f })
            {
                Vector3 top = TPolar(c, ConeR1 - 0.3f, a, ConeY1 - 0.3f);
                Vector3 bottom = TPolar(c, 9.0f, a, TavernFloorY);
                LightShaft(t, "OculusSunbeam", top, bottom, 2.4f, sun);
            }
            for (int k = 0; k < 12; k++)
            {
                float a = 7.5f + 30f * k;   // the drum's windows (every fourth of its 48 pieces)
                if (AngleGap(a, 195f) > 70f) continue;
                Vector3 top = TPolar(c, DrumIn - 0.1f, a, (DrumY0 + DrumY1) / 2f + 0.6f);
                Vector3 bottom = TPolar(c, 5.6f, a + 8f, TavernFloorY + 1.2f);
                LightShaft(t, "DrumSunbeam", top, bottom, 1.4f, sun);
            }
        }

        /// <summary>How high the inside of the roof is at radius r: the cone over the open middle, the low roof over the gallery.</summary>
        private static float TavernRoofY(float R, float r)
        {
            if (r <= DrumIn) return ConeY0 + (ConeR0 - r) / (ConeR0 - ConeR1) * (ConeY1 - ConeY0) - 0.35f;
            float r0 = R + LowRoofOver;
            return LowRoofOutY + (r0 - r) / (r0 - LowRoofInR) * (LowRoofInY - LowRoofOutY) - 0.35f;
        }

        // ================================================================== the gallery and the double stair

        private static void TavernGallery(Transform t, Vector3 c, float R, Material gold, Material darkWood, Material planks, Material ceiling)
        {
            float wallIn = R - 0.8f;
            float under = MezzY - MezzThick;
            var top = new MeshBuilder();
            var bottom = new MeshBuilder();
            SectorBlock(top, c, WalkIn, wallIn, 0f, 360f, under, MezzY, 96, true, false, true);
            SectorBlock(bottom, c, WalkIn, wallIn, 0f, 360f, under, MezzY, 96, false, true, false);
            // The landing the two flights arrive at, out in front of the Balance arch.
            SectorBlock(top, c, LandingIn, WalkIn + 0.05f, LandingA0, LandingA1, under, MezzY, 4, true, false, true);
            SectorBlock(bottom, c, LandingIn, WalkIn + 0.05f, LandingA0, LandingA1, under, MezzY, 4, false, true, false);
            TavernMesh(t, "GalleryFloor", top, planks, true);
            TavernMesh(t, "GalleryCeiling", bottom, ceiling, false);

            // The edge: a dark wood fascia and gold trim (round the landing where it sticks out).
            var landGap = new List<Vector2> { new Vector2(LandingA0, LandingA1) };
            var fascia = new MeshBuilder();
            var trim = new MeshBuilder();
            foreach (var sp in ArcSpans(0f, 360f, landGap))
            {
                int segs = Mathf.Max(2, Mathf.CeilToInt((sp.y - sp.x) / 4f));
                SectorBlock(fascia, c, WalkIn - 0.14f, WalkIn + 0.02f, sp.x, sp.y, under - 0.05f, MezzY + 0.02f, segs, true, true, true);
                SectorBlock(trim, c, WalkIn - 0.2f, WalkIn - 0.12f, sp.x, sp.y, MezzY - 0.1f, MezzY + 0.04f, segs, true, true, true);
                SectorBlock(trim, c, WalkIn - 0.2f, WalkIn - 0.12f, sp.x, sp.y, under - 0.1f, under + 0.02f, segs, true, true, true);
            }
            SectorBlock(fascia, c, LandingIn - 0.14f, LandingIn + 0.02f, LandingA0, LandingA1, under - 0.05f, MezzY + 0.02f, 4, true, true, true);
            SectorBlock(trim, c, LandingIn - 0.2f, LandingIn - 0.12f, LandingA0, LandingA1, MezzY - 0.1f, MezzY + 0.04f, 4, true, true, true);
            TavernMesh(t, "GalleryFascia", fascia, darkWood, false);
            TavernMesh(t, "GalleryTrim", trim, gold, false);

            // ---- the railing: round the gallery's edge (open where the stairs and landing meet it) and round the landing
            var rail = new MeshBuilder();
            var guard = new MeshBuilder();
            var gaps = new List<Vector2> { new Vector2(LandingA0 - 2f, LandingA1 + 2f) };
            foreach (var sp in ArcSpans(0f, 360f, gaps)) RailArc(t, rail, guard, c, WalkIn, sp.x, sp.y);
            RailArc(t, rail, guard, c, LandingIn, LandingA0, LandingA1);
            TavernMesh(t, "GalleryRail", rail, gold, false);
            TavernCollider(t, "GalleryRailGuard", guard);

            // ---- the double stair: open-tread flights along the core's edge, rising from in front of the Fire and Myth arches
            foreach (var st in TavernStairs)
            {
                Vector3 mid = TPolar(c, StairD, st.x, 0f);
                Vector3 along = TDir(st.x + 90f) * st.y;
                Vector3 bottomP = mid - along * StairHalfRun + new Vector3(0, TavernFloorY, 0);
                Vector3 topP = mid + along * StairHalfRun + new Vector3(0, MezzY, 0);
                OpenStairs(t, "GalleryStair", bottomP, topP, StairW, planks, darkWood);
                // A handrail on the open (inner) side, and posts.
                Vector3 inner = -TDir(st.x) * (StairW / 2f + 0.05f);
                Vector3 r0 = bottomP + inner + new Vector3(0, 0.95f, 0), r1 = topP + inner + new Vector3(0, 0.95f, 0);
                Deco(t, PrimitiveType.Cube, "StairRail", (r0 + r1) / 2f, new Vector3(0.1f, 0.1f, (r1 - r0).magnitude), gold, Quaternion.LookRotation(r1 - r0), true);
                for (int k = 0; k <= 7; k++)
                {
                    Vector3 p = Vector3.Lerp(bottomP, topP, k / 7f) + inner;
                    Model(t, "Room/Baluster", p);
                }
                // And the same on the outer side for the upper middle, where the drop is greatest (the gallery's edge takes over near the top).
                Vector3 outer = TDir(st.x) * (StairW / 2f + 0.05f);
                Vector3 h0 = Vector3.Lerp(bottomP, topP, 0.4f) + outer + new Vector3(0, 0.95f, 0), h1 = Vector3.Lerp(bottomP, topP, 0.85f) + outer + new Vector3(0, 0.95f, 0);
                Deco(t, PrimitiveType.Cube, "StairRail", (h0 + h1) / 2f, new Vector3(0.1f, 0.1f, (h1 - h0).magnitude), gold, Quaternion.LookRotation(h1 - h0), true);
            }
        }

        /// <summary>One run of railing at radius r from a0 to a1: handrail, bottom rail, turned balusters, and an invisible wall to lean on.</summary>
        private static void RailArc(Transform t, MeshBuilder rail, MeshBuilder guard, Vector3 c, float r, float a0, float a1)
        {
            int segs = Mathf.Max(2, Mathf.CeilToInt((a1 - a0) / 4f));
            SectorBlock(rail, c, r - 0.02f, r + 0.12f, a0, a1, MezzY + 0.95f, MezzY + 1.05f, segs, true, true, true);
            SectorBlock(rail, c, r + 0.01f, r + 0.09f, a0, a1, MezzY + 0.1f, MezzY + 0.16f, segs, true, true, true);
            SectorBlock(guard, c, r - 0.05f, r + 0.15f, a0, a1, MezzY, MezzY + 1.3f, segs, false, false, true);
            float step = 2.4f * 12.3f / r;
            for (float a = a0 + 1f; a < a1 - 0.5f; a += step)
                Model(t, "Room/Baluster", TPolar(c, r + 0.05f, a, MezzY + 0.14f), Quaternion.identity, new Vector3(1f, 0.86f, 1f));
        }

        /// <summary>
        /// A flight of open stairs: a tread every 20 cm or so, two stringers, nothing underneath (the arches stay in view),
        /// over an invisible ramp so players walk up smoothly.
        /// </summary>
        private static void OpenStairs(Transform root, string name, Vector3 bottom, Vector3 top, float width, Material tread, Material stringer)
        {
            var t = new GameObject(name).transform;
            t.SetParent(root, false);
            Vector3 flat = new Vector3(top.x - bottom.x, 0, top.z - bottom.z);
            float rise = top.y - bottom.y, run = flat.magnitude;
            int n = Mathf.Max(1, Mathf.CeilToInt(rise / 0.2f));
            var rot = Quaternion.LookRotation(flat.normalized);
            Vector3 dir = flat.normalized, side = Vector3.Cross(Vector3.up, dir);
            for (int i = 0; i < n; i++)
            {
                float h = (i + 1) * rise / n;
                Vector3 p = bottom + dir * (run * (i + 0.5f) / n);
                Deco(t, PrimitiveType.Cube, "Tread", new Vector3(p.x, bottom.y + h - 0.05f, p.z), new Vector3(width, 0.1f, run / n + 0.04f), tread, rot, false);
            }
            foreach (float s in new[] { -1f, 1f })
            {
                Vector3 a = bottom + side * (s * width / 2f) + Vector3.up * -0.1f, b = top + side * (s * width / 2f) + Vector3.up * -0.1f;
                Deco(t, PrimitiveType.Cube, "Stringer", (a + b) / 2f, new Vector3(0.12f, 0.36f, (b - a).magnitude), stringer, Quaternion.LookRotation(b - a), false);
            }
            // The invisible ramp runs on a little past the top so the step onto the landing is smooth.
            Ramp(t, "StairCollider", bottom, top + dir * 0.4f, width, tread);
            var col = t.Find("StairCollider");
            Object.DestroyImmediate(col.GetComponent<MeshRenderer>());
            Object.DestroyImmediate(col.GetComponent<MeshFilter>());
        }

        // ================================================================== the wedges' walls and arches

        /// <summary>
        /// Eight walls from the core's edge to the outer wall split the ground floor into wedges, holding up the gallery: a
        /// stone column at the front of each, and between each pair a stone arch with filled spandrels, a gold keystone and
        /// a lantern hanging in it.
        /// </summary>
        private static void TavernWedgeWalls(Transform t, Vector3 c, float R, Material gold, Material wallStone, Material trimStone)
        {
            float wallIn = R - 0.8f;
            float under = MezzY - MezzThick;
            for (int k = 0; k < 8; k++)
            {
                float b = 22.5f + 45f * k;
                float len = wallIn - PartIn;
                Block(t, "WedgeWall", TPolar(c, PartIn + len / 2f, b, under / 2f), new Vector3(0.5f, under, len), wallStone, TFacing(b));
                Model(t, "Castle/ChamberPillar", TPolar(c, PartIn, b, 0f), TFacing(b), new Vector3(0.62f, under / 10f, 0.62f), "Stone", trimStone, "Gold", gold);
                SolidBox(t, "ArchColumn", TPolar(c, PartIn, b, under / 2f), new Vector3(0.95f, under, 0.95f), TFacing(b));
            }
            float half = 22.5f * Mathf.Deg2Rad;
            for (int k = 0; k < 8; k++)
            {
                float ac = 45f * k;
                Vector3 fwd = TDir(ac), side = Vector3.Cross(Vector3.up, fwd);
                Vector3 mid = TPolar(c, PartIn * Mathf.Cos(half), ac, 0f);
                float hs = PartIn * Mathf.Sin(half) - 0.48f;
                ArchBand(t, mid, side, fwd, hs, ArchSpring, ArchRise, under - 0.05f, 0.6f, trimStone, wallStone);
                // A lantern on a chain in the arch.
                Vector3 crown = mid + Vector3.up * (ArchSpring + ArchRise - 0.2f);
                Model(t, "Room/HangLantern", crown, ac, 1f, "Glow", new Tint(new Color(1f, 0.8f, 0.45f), 0.4f));
            }
        }

        /// <summary>The wall over the rooms' fronts, up to the low roof, with each school's banner over its wedge (seen from the core).</summary>
        private static void TavernUpperWall(Transform t, Vector3 c, float R, Material gold, Material plaster)
        {
            float y0 = MezzY + RoomH + 0.18f, y1 = TavernRoofY(R, RoomIn) + 0.3f;
            var wall = new MeshBuilder();
            SectorBlock(wall, c, RoomIn - 0.15f, RoomIn + 0.15f, 0f, 360f, y0, y1, 96, false, false, true);
            TavernMesh(t, "UpperWall", wall, plaster, false);
            var band = new MeshBuilder();
            SectorBlock(band, c, RoomIn - 0.22f, RoomIn - 0.14f, 0f, 360f, y0 - 0.02f, y0 + 0.16f, 96, true, true, true);
            TavernMesh(t, "UpperWallBand", band, gold, false);
            foreach (var n in TavernNooks)
            {
                int s = (int)n.x;
                float a = (n.y + n.z) / 2f;
                Model(t, "Castle/BannerPicture", TPolar(c, RoomIn - 0.14f, a, (y0 + y1) / 2f + 1.75f), TFacing(a + 180f), new Vector3(1.1f, 1.03f, 1f), "Cloth", ClassMat("ClassBanner" + SchoolLabels[s], "Banner" + SchoolLabels[s] + ".png", Vector2.one, 0.5f)).name = "UpperBanner";
            }
            WorldText(t, "UpperWallName", TPolar(c, RoomIn - 0.25f, FoyerA, (y0 + y1) / 2f), TFacing(FoyerA), new Vector2(1400, 220), 0.006f, "The Crystal Tap", 90)
                .color = new Color(1f, 0.85f, 0.45f);
        }

        // ================================================================== the core: bar ring, lounge, theatre

        private static readonly Color CouchRed = new Color(0.72f, 0.16f, 0.2f), CouchPlum = new Color(0.5f, 0.24f, 0.64f);
        private static readonly Tint[] BottleTints =
        {
            new Tint(new Color(0.32f, 0.75f, 0.42f), 0.2f), new Tint(new Color(0.95f, 0.58f, 0.2f), 0.2f), new Tint(new Color(0.4f, 0.55f, 1f), 0.2f), new Tint(new Color(0.85f, 0.25f, 0.35f), 0.2f),
        };

        /// <summary>
        /// The bar: a ring round the fountain (a gap on the west side), its top lined with taps, bottles and mugs, stools
        /// all round, kegs inside by the gap. The lounge: a round velvet rug with a gold rim, and eight groups round it of
        /// a couch, two armchairs and a table, all facing the screens over the fountain.
        /// </summary>
        private static void TavernCore(Transform t, Vector3 c, float R, List<UdonSharpBehaviour> behaviours, List<GameObject> mugs, List<Vector3> avoid,
            Material gold, Material darkWood)
        {
            var carpet = PsxTexMat("TheatreCarpet", new Color(0.42f, 0.16f, 0.5f), TileTexture(StreetTexDir + "/Velvet.png"), 1.2f);
            var rug = new MeshBuilder();
            SectorBlock(rug, c, 6.9f, 10.0f, 0f, 360f, TavernFloorY, TavernFloorY + 0.03f, 72, true, false, false);
            TavernMesh(t, "LoungeRug", rug, carpet, false);
            var rim = new MeshBuilder();
            SectorBlock(rim, c, 9.95f, 10.15f, 0f, 360f, TavernFloorY, TavernFloorY + 0.04f, 72, true, false, false);
            SectorBlock(rim, c, 6.75f, 6.92f, 0f, 360f, TavernFloorY, TavernFloorY + 0.04f, 72, true, false, false);
            SectorBlock(rim, c, 12.0f, 12.12f, 0f, 360f, TavernFloorY, TavernFloorY + 0.025f, 72, true, false, false);
            TavernMesh(t, "LoungeRugRim", rim, gold, false);

            // ---- the bar ring
            const float barIn = 5.0f, barOut = 5.8f;
            var counter = new MeshBuilder();
            var barTop = new MeshBuilder();
            var footRail = new MeshBuilder();
            foreach (var sp in ArcSpans(0f, 360f, new List<Vector2> { new Vector2(171f, 189f) }))
            {
                int segs = Mathf.Max(2, Mathf.CeilToInt((sp.y - sp.x) / 6f));
                SectorBlock(counter, c, barIn, barOut, sp.x, sp.y, TavernFloorY, 1.1f, segs, false, false, true);
                SectorBlock(barTop, c, barIn - 0.12f, barOut + 0.2f, sp.x, sp.y, 1.1f, 1.2f, segs, true, true, true);
                SectorBlock(footRail, c, barOut + 0.18f, barOut + 0.25f, sp.x, sp.y, 0.25f, 0.31f, segs, true, true, true);
            }
            TavernMesh(t, "BarCounter", counter, darkWood, true);
            TavernMesh(t, "BarTop", barTop, PMat("Wood", new Color(0.55f, 0.34f, 0.18f), 2f), true);
            TavernMesh(t, "BarFootRail", footRail, gold, false);
            for (float a = 10f; a < 360f; a += 20f)
            {
                if (AngleGap(a, 180f) < 18f) continue;
                Vector3 p = TPolar(c, 6.45f, a, 0f);
                if (Near(avoid, p, 1.2f)) continue;
                MakeSeat(t, "BarStool", p, -TDir(a), 0.78f, behaviours);
            }
            foreach (float a in new[] { 25f, 75f, 125f, 235f, 285f, 315f, 355f })
                mugs.Add(MakeMug(t, TPolar(c, 5.45f, a, 1.21f)));
            foreach (float a in new[] { -9f, 9f })
                Model(t, "Room/BeerTap", TPolar(c, 5.3f, a, 1.2f), TFacing(a + 180f), Vector3.one);
            int bi = 0;
            foreach (float a in new[] { 45f, 100f, 145f, 215f, 260f, 300f })
                for (int b = 0; b < 3; b++)
                    Model(t, "Room/Bottle" + bi % 4, TPolar(c, 5.2f, a - 2.5f + b * 2.5f, 1.2f), bi * 50f, 1f, "Paint", BottleTints[(bi++) % 4]);
            foreach (float a in new[] { 160f, 200f })
            {
                Model(t, "Room/Keg", TPolar(c, 4.35f, a, TavernFloorY), TFacing(a + 180f), Vector3.one);
                TrunkCollider(t, TPolar(c, 4.35f, a, 0f), 0.5f, 2f);
            }

            // ---- the lounge: a couch, two armchairs and a table in each of eight places round the rug, facing the screens
            for (int k = 0; k < 8; k++)
            {
                float b = 22.5f + 45f * k;
                Vector3 table = TPolar(c, 7.7f, b, TavernFloorY);
                if (!Near(avoid, table, 1.4f)) StudyTable(t, table, null);
                LoungeSeat(t, c, 9.0f, b, avoid, k % 2 == 0 ? CouchRed : CouchPlum, behaviours, 1.7f);
                foreach (float da in new[] { -12f, 12f })
                    LoungeSeat(t, c, 8.25f, b + da, avoid, k % 2 == 0 ? CouchPlum : CouchRed, behaviours, 0.78f);
            }
        }

        /// <summary>The runs of a0..a1 (degrees) left once the gaps (x..y each, inside a0..a1, not overlapping) are cut out.</summary>
        private static List<Vector2> ArcSpans(float a0, float a1, List<Vector2> gaps)
        {
            var sorted = new List<Vector2>(gaps);
            sorted.Sort((p, q) => p.x.CompareTo(q.x));
            var spans = new List<Vector2>();
            float from = a0;
            foreach (var g in sorted)
            {
                if (g.x > from + 0.01f) spans.Add(new Vector2(from, Mathf.Min(g.x, a1)));
                from = Mathf.Max(from, g.y);
            }
            if (a1 > from + 0.01f) spans.Add(new Vector2(from, a1));
            return spans;
        }

        /// <summary>True when bearing a is within 'gap' degrees of a room's window (Tavern.cs keeps the outside pilasters off them).</summary>
        private static bool NearRoomWindow(float a, float gap)
        {
            for (int k = 0; k < TavernRooms; k++)
                if (AngleGap(a, TavernRoomA0 + (k + 0.5f) * 360f / TavernRooms) < gap) return true;
            return false;
        }

        private static bool Near(List<Vector3> pts, Vector3 p, float dist)
        {
            if (pts == null) return false;
            foreach (var v in pts)
            {
                float dx = v.x - p.x, dz = v.z - p.z;
                if (dx * dx + dz * dz < dist * dist) return true;
            }
            return false;
        }

        /// <summary>A chair or couch at radius r, bearing a, facing the middle (skipped on a quest object).</summary>
        private static void LoungeSeat(Transform t, Vector3 c, float r, float a, List<Vector3> avoid, Color cushion,
            List<UdonSharpBehaviour> behaviours, float width)
        {
            Vector3 p = TPolar(c, r, a, TavernFloorY);
            if (Near(avoid, p, 1.6f)) return;
            MakeChair(t, width > 1.2f ? "LoungeCouch" : "LoungeChair", p, -TDir(a), cushion, behaviours, width, true);
        }

        /// <summary>The theatre: four screens round the fountain under the crystal (tipped down to the lounge), the tavern's player, its lectern in the entrance hall.</summary>
        private static TavernJukebox TavernTheatre(Transform t, Vector3 c, float R, List<UdonSharpBehaviour> behaviours)
        {
            RenderTexture rt = TheatreRenderTexture();
            Material screenMat = TheatreScreenMat(rt);
            const float half = 3.95f, screenY = 4.7f, tip = 15f;
            var screens = Child(t, "TheatreScreens", c + new Vector3(0, screenY, 0));
            for (int k = 0; k < 4; k++)
            {
                float a = 45f + 90f * k;
                Vector3 outDir = TDir(a);
                Vector3 fwd = -outDir * Mathf.Cos(tip * Mathf.Deg2Rad) + Vector3.up * Mathf.Sin(tip * Mathf.Deg2Rad);
                var face = Child(screens, "Screen" + k, outDir * half);
                face.localRotation = Quaternion.LookRotation(fwd, Vector3.up);
                Model(face, "Room/PictureFrame", Vector3.zero, Quaternion.Euler(0, 180f, 0), Vector3.one, "Crystal", new Tint(new Color(1f, 0.85f, 0.5f), 0.6f));
                var q = PictureCard();
                q.name = "TheatreScreen";
                q.transform.SetParent(face, false);
                q.transform.localScale = new Vector3(6f, 3.375f, 1f);   // a quad shows its -Z side: out toward the lounge
                var qr = q.GetComponent<Renderer>();
                qr.sharedMaterial = screenMat;
                qr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                foreach (var col in face.GetComponentsInChildren<Collider>(true)) Object.DestroyImmediate(col);
            }
            // Chains from the corners up into the cone.
            float cornerR = half * 1.41f;
            float roofY = TavernRoofY(R, cornerR);
            for (int k = 0; k < 4; k++)
            {
                float a = 90f * k;
                float y0 = screenY + 1.9f;
                ChainFrom(t, TPolar(c, cornerR, a, roofY), roofY - y0);
            }

            // ---- the player: heard everywhere in the tavern except the rooms; controls on a lectern in the entrance hall
            var centre = Child(t, "JukeboxCentre", c);
            AudioSource speaker;
            var video = TavernVideoPlayer(t, "TheatrePlayer", c + new Vector3(0, screenY, 0), null, rt, out speaker);
            var jukebox = UdonSharpUndo.AddComponent<TavernJukebox>(video.gameObject);
            jukebox.player = video;
            jukebox.speaker = speaker;
            jukebox.defaultUrl = new VRCUrl(TavernDefaultSong);
            jukebox.center = centre;
            jukebox.radius = R - 0.8f;
            jukebox.height = TavernWallH + TavernRoofRise;
            behaviours.Add(jukebox);
            float la = FoyerA - 11f;
            Vector3 lectern = TPolar(c, 13.9f, la, TavernFloorY);
            TavernVideoControls(t, jukebox, lectern, TFacing(la + 180f), false, "The Crystal Tap Theatre",
                "Paste a YouTube link and press Play: it plays on the theatre screens for everyone in the tavern (not in the rooms upstairs). Mute and volume are just for you.");
            return jukebox;
        }

        /// <summary>The entrance hall (the south wedge): a red runner from the door to the lounge, urns of greenery, lantern posts, a welcome board.</summary>
        private static void TavernFoyer(Transform t, Vector3 c, float R)
        {
            float wallIn = R - 0.8f;
            float len = wallIn - WalkIn + 0.6f;
            Model(t, "Room/HearthRug0", TPolar(c, (WalkIn + wallIn) / 2f, FoyerA, TavernFloorY), TFacing(FoyerA), new Vector3(1.35f, 1f, len / 2.9f));
            foreach (float s in new[] { -1f, 1f })
            {
                Vector3 urn = TPolar(c, wallIn - 1.6f, FoyerA + s * 9f, TavernFloorY);
                Model(t, "Room/FernUrn", urn, s * 60f, 1f, "Leaf", new Color(0.4f, 0.75f, 0.32f));
                TrunkCollider(t, urn, 0.45f, 1f);
                Vector3 lp = TPolar(c, 15.6f, FoyerA + s * 13f, TavernFloorY);
                Model(t, "Room/PostLantern", lp, s * 25f, 0.9f, "Glow", new Tint(new Color(1f, 0.8f, 0.45f), 0.4f));
                TrunkCollider(t, lp, 0.15f, 2.7f);
            }
            float ba = FoyerA + 11f;
            Vector3 board = TPolar(c, 13.9f, ba, TavernFloorY);
            Solid(Model(t, "Room/BoardStand", board, TFacing(ba), Vector3.one));
            WorldText(t, "WelcomeText", board + new Vector3(0, 1.75f, 0) + TDir(ba) * 0.09f, TFacing(ba + 180f), new Vector2(700, 420), 0.002f,
                "Welcome to the Crystal Tap!\n\nBar & theatre in the middle\nSchool wedges all round\nRooms upstairs (stairs at the Balance arch)", 40).color = new Color(1f, 0.88f, 0.6f);
            PointLight(t, TPolar(c, 17f, FoyerA, 4.6f), new Color(1f, 0.82f, 0.6f), 11f, 1.1f);
        }

        /// <summary>By each wedge's arch: a pair of couches facing over a low table (the wedge's own corner is further in, TavernNook).</summary>
        private static void WedgeLounge(Transform t, Vector3 c, int s, float ac, List<UdonSharpBehaviour> behaviours)
        {
            Color cushion = Color.Lerp(SchoolColors[s], new Color(0.3f, 0.15f, 0.35f), 0.35f);
            var w = Child(t, "WedgeLounge" + SchoolLabels[s], TPolar(c, 14.6f, ac, TavernFloorY));
            w.localRotation = TFacing(ac);
            StudyTable(w, Vector3.zero, null);
            foreach (float sx in new[] { -1f, 1f })
                MakeChair(w, "WedgeCouch", new Vector3(sx * 1.7f, 0f, 0f), new Vector3(-sx, 0f, 0f), cushion, behaviours, 1.5f, true);
        }

        private static RenderTexture TheatreRenderTexture()
        {
            string path = MaterialsDir + "/TheatreScreen.renderTexture";
            var rt = AssetDatabase.LoadAssetAtPath<RenderTexture>(path);
            if (rt == null)
            {
                rt = new RenderTexture(1280, 720, 0, RenderTextureFormat.ARGB32);
                AssetDatabase.CreateAsset(rt, path);
            }
            return rt;
        }

        private static Material TheatreScreenMat(RenderTexture rt)
        {
            string path = MaterialsDir + "/TheatreScreen.mat";
            var shader = Shader.Find("Unlit/Texture");
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(shader);
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.shader = shader;
            mat.mainTexture = rt;
            EditorUtility.SetDirty(mat);
            return mat;
        }

        /// <summary>
        /// A VRChat video player with its speaker (fills the room, faded in by TavernJukebox): onto 'screen' (material
        /// override) or into 'rt' (every screen showing that texture). Not autoplaying; it loops.
        /// </summary>
        private static VRCUnityVideoPlayer TavernVideoPlayer(Transform parent, string name, Vector3 pos, Renderer screen, RenderTexture rt, out AudioSource speaker)
        {
            var go = Child(parent, name, pos).gameObject;
            speaker = go.AddComponent<AudioSource>();
            speaker.playOnAwake = false;
            speaker.loop = false;
            speaker.volume = 0f;
            speaker.spatialBlend = 0f;
            speaker.dopplerLevel = 0f;
            speaker.priority = 64;
            var video = go.AddComponent<VRCUnityVideoPlayer>();
            var so = new SerializedObject(video);
            SetIfFound(so, "autoPlay", p => p.boolValue = false);
            SetIfFound(so, "loop", p => p.boolValue = true);
            if (rt != null)
            {
                SetIfFound(so, "renderMode", p => p.intValue = 0);   // into a render texture
                SetIfFound(so, "targetTexture", p => p.objectReferenceValue = rt);
            }
            else
            {
                SetIfFound(so, "renderMode", p => p.intValue = 1);   // material override on a renderer
                SetIfFound(so, "targetMaterialRenderer", p => p.objectReferenceValue = screen);
                SetIfFound(so, "targetMaterialProperty", p => p.stringValue = "_MainTex");
            }
            SetIfFound(so, "maximumResolution", p => p.intValue = 720);
            SetIfFound(so, "videoURL.url", p => p.stringValue = "");
            var audioProp = so.FindProperty("targetAudioSources");
            if (audioProp != null)
            {
                audioProp.arraySize = 1;
                audioProp.GetArrayElementAtIndex(0).objectReferenceValue = speaker;
            }
            so.ApplyModifiedPropertiesWithoutUndo();
            return video;
        }

        /// <summary>
        /// The controls: a link field and Play, Pause, Stop (the rooms) or Default song (the theatre), Mute and volume, on a
        /// panel at 'pos' (+Z of 'rot' = the way you look at it). 'compact' is the small desk panel in a room.
        /// </summary>
        private static void TavernVideoControls(Transform t, TavernJukebox jukebox, Vector3 pos, Quaternion rot, bool compact, string title, string hint)
        {
            UdonBehaviour target = UdonSharpEditorUtility.GetBackingUdonBehaviour(jukebox);
            Vector3 deskPos = pos;
            Quaternion deskRot = rot;
            float scale = compact ? 0.0006f : 0.0012f;
            if (!compact)
            {
                // A lectern a frog holds up: its desk leans back 35 degrees, and the panel lies on it.
                Model(t, "Room/ControlDesk", pos, rot, Vector3.one);
                SolidBox(t, "JukeboxLectern", pos + new Vector3(0, 0.6f, 0), new Vector3(0.7f, 1.2f, 0.6f), rot);
                deskRot = rot * Quaternion.Euler(35f, 0f, 0f);
                deskPos = pos + rot * new Vector3(0, 1.3f, 0.05f) + deskRot * new Vector3(0, 0, -0.02f);
            }
            var canvasGo = new GameObject(compact ? "RoomVideoControls" : "JukeboxControls", typeof(RectTransform));
            canvasGo.transform.SetParent(t, false);
            MakeWorldCanvas(canvasGo, new Vector2(900, 540), deskPos, scale);
            canvasGo.transform.localRotation = deskRot;
            var cr = (RectTransform)canvasGo.transform;
            Panel(cr, "Background", Vector2.zero, new Vector2(900, 540), new Color(0.13f, 0.08f, 0.06f, 0.96f));
            Label(cr, "Title", new Vector2(0, 225), new Vector2(860, 60), title, 38, TextAnchor.MiddleCenter).color = new Color(1f, 0.82f, 0.45f);
            jukebox.statusLabel = Label(cr, "Status", new Vector2(0, 168), new Vector2(860, 50), "Nothing playing", 24, TextAnchor.MiddleCenter);
            jukebox.urlField = UrlField(cr, "Link", new Vector2(-95, 92), new Vector2(650, 72), target);
            Button(cr, "PlayLink", new Vector2(335, 92), new Vector2(170, 72), "Play", new Color(0.25f, 0.45f, 0.2f), target, nameof(TavernJukebox.OnUrlEntered));
            if (compact) Button(cr, "Stop", new Vector2(-285, 0), new Vector2(270, 76), "Stop", JukeboxButton, target, nameof(TavernJukebox.StopForEveryone));
            else Button(cr, "Default", new Vector2(-285, 0), new Vector2(270, 76), "Default song", JukeboxButton, target, nameof(TavernJukebox.PlayDefault));
            var pause = Button(cr, "Pause", new Vector2(0, 0), new Vector2(270, 76), "Pause", JukeboxButton, target, nameof(TavernJukebox.TogglePause));
            jukebox.pauseLabel = pause.GetComponentInChildren<Text>();
            var mute = Button(cr, "Mute", new Vector2(285, 0), new Vector2(270, 76), "Mute (you)", JukeboxButton, target, nameof(TavernJukebox.ToggleMute));
            jukebox.muteLabel = mute.GetComponentInChildren<Text>();
            Button(cr, "VolDown", new Vector2(-285, -95), new Vector2(270, 76), "Volume -", JukeboxButton, target, nameof(TavernJukebox.VolumeDown));
            jukebox.volumeLabel = Label(cr, "Volume", new Vector2(0, -95), new Vector2(290, 76), "Your volume: 45%", 24, TextAnchor.MiddleCenter);
            Button(cr, "VolUp", new Vector2(285, -95), new Vector2(270, 76), "Volume +", JukeboxButton, target, nameof(TavernJukebox.VolumeUp));
            Label(cr, "Hint", new Vector2(0, -205), new Vector2(860, 90), hint, 18, TextAnchor.MiddleCenter).color = new Color(0.85f, 0.75f, 0.6f);
        }

        // ================================================================== the rooms upstairs

        /// <summary>
        /// Room k off the gallery (36 degrees of the ring): partition walls, the wall to the gallery with a doorway and the
        /// room's number, a ceiling, a bed against the outer wall with a nightstand, a desk and chair under a window with
        /// sunlight streaming in, a rug, a lamp, and its own screen and video player with the controls on the desk.
        /// </summary>
        private static TavernJukebox TavernRoom(Transform t, Vector3 c, float R, int k, List<UdonSharpBehaviour> behaviours, Material plaster, Material sun)
        {
            float wallIn = R - 0.8f;
            float span = 360f / TavernRooms;
            float a0 = TavernRoomA0 + k * span, a1 = a0 + span, ac = a0 + span / 2f;
            float rc = (RoomIn + wallIn) / 2f, depth = wallIn - RoomIn;

            // ---- walls: a partition on its first side (the next room builds the other), the gallery wall with a doorway
            Block(t, "RoomWall", TPolar(c, rc, a0, MezzY + RoomH / 2f), new Vector3(0.25f, RoomH, depth + 0.1f), plaster, TFacing(a0));
            const int segs = 7;
            float dA = span / segs;
            for (int j = 0; j < segs; j++)
            {
                float a = a0 + dA * (j + 0.5f);
                float chord = 2f * RoomIn * Mathf.Sin(dA * 0.5f * Mathf.Deg2Rad) + 0.06f;
                if (j == segs / 2)
                {
                    Block(t, "RoomLintel", TPolar(c, RoomIn, a, MezzY + 2.5f + (RoomH - 2.5f) / 2f), new Vector3(chord, RoomH - 2.5f, 0.3f), plaster, TFacing(a));
                    Model(t, "Room/Doorway", TPolar(c, RoomIn, a, MezzY), TFacing(a), new Vector3(chord / 1.34f, 1f, 1f));
                }
                else Block(t, "RoomFront", TPolar(c, RoomIn, a, MezzY + RoomH / 2f), new Vector3(chord, RoomH, 0.3f), plaster, TFacing(a));
            }
            // The room's number over its door, read from the gallery.
            WorldText(t, "RoomNumber", TPolar(c, RoomIn - 0.3f, ac, MezzY + 3.1f), TFacing(ac), new Vector2(400, 90), 0.004f, "Room " + (k + 1), 60)
                .color = new Color(1f, 0.85f, 0.45f);
            // Ceiling (seen from inside, plaster on top under the roof).
            var ceil = new MeshBuilder();
            SectorBlock(ceil, c, RoomIn - 0.16f, wallIn + 0.3f, a0, a1, MezzY + RoomH, MezzY + RoomH + 0.18f, 6, true, true, false);
            TavernMesh(t, "RoomCeiling", ceil, plaster, false);

            // ---- inside, in the room's own frame: origin on the floor in the middle, +Z out toward the window
            var room = Child(t, "Room" + (k + 1), TPolar(c, rc, ac, MezzY));
            room.localRotation = TFacing(ac);
            float zOut0 = RoomWallZ(wallIn, rc, 0f);
            int s7 = k % 7;
            Color tint = SchoolColors[s7];
            Color blanket = Color.Lerp(tint, new Color(0.25f, 0.15f, 0.3f), 0.25f);
            FlatDecal(room, "RoomRug", new Vector3(0f, 0.03f, 0.1f), 3.2f, ClassMat("ClassCarpet" + SchoolLabels[s7], "Carpet" + SchoolLabels[s7] + ".png", Vector2.one, 0f));

            // Bed: head against the outer wall on the left.
            float bx = -2.9f, bz = RoomWallZ(wallIn, rc, bx) - 1.15f;
            Model(room, "Room/Bed", new Vector3(bx, 0f, bz), 0f, 1f, "Paint", blanket);
            SolidBox(room, "BedBox", new Vector3(bx, 0.36f, bz), new Vector3(1.8f, 0.72f, 2.3f), Quaternion.identity);
            // Nightstand with a candle and somebody's spectacles.
            Solid(Model(room, "Room/Nightstand", new Vector3(bx + 1.3f, 0f, bz + 0.85f)));

            // Desk and chair on the right, against the outer wall.
            float dx = 2.9f, dz = RoomWallZ(wallIn, rc, dx) - 0.45f;
            Model(room, "Room/WritingDesk", new Vector3(dx, 0f, dz), 0f, 1f, "Glow", new Tint(new Color(1f, 0.8f, 0.45f), 0.4f));
            SolidBox(room, "DeskBox", new Vector3(dx, 0.4f, dz), new Vector3(1.6f, 0.8f, 0.72f), Quaternion.identity);
            MakeChair(room, "DeskChair", new Vector3(dx, 0f, dz - 0.9f), Vector3.forward, blanket, behaviours, 0.6f, true);

            // Window over the middle of the outer wall (inside and out), and the sunlight coming through it.
            Tint lit = new Tint(new Color(1f, 0.85f, 0.5f), 0.3f);
            Model(room, "Room/Window", new Vector3(0f, 1.75f, zOut0), Quaternion.Euler(0, 180f, 0), Vector3.one, "Glass", lit);
            Model(t, "Room/Window", TPolar(c, R, ac, MezzY + 1.75f), TFacing(ac), Vector3.one, "Glass", lit);
            LightShaft(room, "WindowSunbeam", new Vector3(0f, 2.45f, zOut0 - 0.12f), new Vector3(0.35f, 0f, zOut0 - 3.1f), 1.3f, sun);

            // Lamp light.
            PointLight(room, new Vector3(0f, 2.6f, 0f), new Color(1f, 0.84f, 0.62f), 7f, 1.1f);
            Model(room, "Room/HangLantern", new Vector3(0f, RoomH, 0f), 0f, 0.7f, "Glow", new Tint(new Color(1f, 0.8f, 0.45f), 0.4f));

            // ---- the screen on the gallery wall, facing the bed, and its own player
            // The gallery wall curves round the hall, so off the room's middle it isn't square to the room: the screen is
            // turned to lie flat against the wall where it hangs (square to the hall's centre) and stood just off its face
            // (the wall's flat panels stand a little proud of the circle at their ends).
            float wallR = RoomIn + 0.15f + 0.09f;
            float phi = Mathf.Asin(Mathf.Clamp(bx / wallR, -1f, 1f));
            float sx0 = wallR * Mathf.Sin(phi), sz0 = wallR * Mathf.Cos(phi) - rc;
            var frame = Child(room, "RoomScreen", new Vector3(sx0, 1.95f, sz0));
            frame.localRotation = Quaternion.Euler(0f, phi * Mathf.Rad2Deg, 0f);
            Model(frame, "Room/PictureFrame", Vector3.zero, Quaternion.identity, new Vector3(0.4f, 0.4f, 0.4f), "Crystal", new Tint(tint, 0.5f));
            var q = PictureCard();
            q.name = "RoomScreenPicture";
            q.transform.SetParent(frame, false);
            q.transform.localPosition = new Vector3(0f, 0f, 0.02f);
            q.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);   // its face (-Z) turned into the room (+Z)
            q.transform.localScale = new Vector3(2.4f, 1.35f, 1f);
            var qr = q.GetComponent<Renderer>();
            qr.sharedMaterial = JukeboxScreenMat();
            qr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            foreach (var tr in frame.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;

            AudioSource speaker;
            var video = TavernVideoPlayer(room, "RoomPlayer", new Vector3(0f, 1.6f, 0f), qr, null, out speaker);
            var jukebox = UdonSharpUndo.AddComponent<TavernJukebox>(video.gameObject);
            jukebox.player = video;
            jukebox.speaker = speaker;
            jukebox.defaultUrl = new VRCUrl("");
            jukebox.center = room;
            jukebox.boxHalf = new Vector2(rc * Mathf.Tan(span * 0.5f * Mathf.Deg2Rad) - 0.2f, depth / 2f - 0.05f);
            jukebox.height = RoomH;
            jukebox.radius = 3.5f;          // only the music's quiet circle uses this (the box decides where it's heard)
            jukebox.loadRange = 7f;
            behaviours.Add(jukebox);
            // Controls standing at the back of the desk, facing the chair.
            TavernVideoControls(room, jukebox, new Vector3(dx - 0.15f, 1.12f, dz + 0.18f), Quaternion.Euler(15f, 0f, 0f), true, "Room " + (k + 1),
                "Paste a link and press Play: it plays on this room's screen for everyone in the room.");
            return jukebox;
        }

        /// <summary>In a room's frame (origin at radius rc), how far out (z) a wall at radius r is at sideways offset x.</summary>
        private static float RoomWallZ(float r, float rc, float x)
        {
            return Mathf.Sqrt(Mathf.Max(0f, r * r - x * x)) - rc;
        }

        // ================================================================== the school nooks

        private static float _nookWallIn, _nookRc;

        /// <summary>In the nook being built: how far out (z) the outer wall is at sideways offset x.</summary>
        private static float NZ(float x) { return RoomWallZ(_nookWallIn, _nookRc, x); }

        private static void TavernNook(Transform t, Vector3 c, float R, int s, float a0, float a1, List<UdonSharpBehaviour> behaviours, List<GameObject> mugs,
            Material wallStone, Material sun)
        {
            float wallIn = R - 0.8f;
            float ac = (a0 + a1) / 2f, rc = (RoomIn + wallIn) / 2f;
            float hw = rc * Mathf.Sin((a1 - a0) * 0.5f * Mathf.Deg2Rad);
            string sn = SchoolLabels[s];
            Color col = SchoolColors[s];
            var nook = Child(t, "Nook" + sn, TPolar(c, rc, ac, TavernFloorY));
            nook.localRotation = TFacing(ac);
            _nookWallIn = wallIn;
            _nookRc = rc;
            float zOut = RoomWallZ(wallIn, rc, 0f);
            var schoolGlow = PMat("NookGlow" + sn, Color.Lerp(col, Color.white, 0.3f), 1f, col * 0.7f);
            Color cushion = Color.Lerp(col, new Color(0.3f, 0.15f, 0.35f), 0.35f);

            // Carpet, banner, a light in the school's colour, sconces either side.
            // (Fire has the hearth's rug, and its banners either side of the fireplace; Balance has the mirror instead.)
            if (s != 0) FlatDecal(nook, "NookCarpet", new Vector3(0f, 0.025f, -0.2f), Mathf.Min(4.4f, hw * 2f - 0.8f), ClassMat("ClassCarpet" + sn, "Carpet" + sn + ".png", Vector2.one, 0f));
            if (s == 0) foreach (float sx in new[] { -1f, 1f }) NookBanner(nook, sn, new Vector3(sx * 3.4f, 3.3f, NZ(3.4f) - 0.02f));
            else if (s != 6) NookBanner(nook, sn, new Vector3(0f, 3.3f, zOut));
            PointLight(nook, new Vector3(0f, 4.3f, 0.4f), Color.Lerp(col, Color.white, 0.4f), 9f, 1.25f);
            foreach (float sx in new[] { -1f, 1f })
                Model(nook, "Room/Sconce", new Vector3(sx * (hw - 0.6f), 3f, RoomWallZ(wallIn, rc, sx * (hw - 0.6f))), Quaternion.Euler(0, 180f, 0), Vector3.one * 1.2f, "Crystal", new Tint(Color.Lerp(col, Color.white, 0.3f), 0.7f));

            switch (s)
            {
                case 0: NookFire(t, c, R, ac, behaviours, wallStone); break;
                case 1: NookIce(nook, hw, behaviours, mugs, cushion, col, schoolGlow); break;
                case 2: NookStorm(nook, hw, behaviours, cushion, col, schoolGlow); break;
                case 3: NookLife(nook, hw, behaviours, cushion); break;
                case 4: NookDeath(nook, hw, zOut, behaviours, cushion, col); break;
                case 5: NookMyth(nook, hw, zOut, behaviours, cushion); break;
                case 6: NookBalance(nook, hw, zOut, behaviours, mugs, cushion, col); break;
            }

            // A window or two in the outer wall beside it, with a sunbeam slanting in.
            foreach (float sx in new[] { -1f, 1f })
            {
                if (s == 0) break;
                float wx = sx * wallIn * Mathf.Sin(7.5f * Mathf.Deg2Rad);
                float wz = RoomWallZ(wallIn, rc, wx);
                Tint lit = new Tint(new Color(1f, 0.85f, 0.5f), 0.3f);
                Model(nook, "Room/Window", new Vector3(wx, 3.1f, wz), Quaternion.Euler(0, 180f, 0), new Vector3(0.85f, 0.94f, 1f), "Glass", lit);
                LightShaft(nook, "NookSunbeam", new Vector3(wx, 3.7f, wz - 0.1f), new Vector3(wx * 0.8f, 0f, wz - 3.6f), 1.2f, sun);
                // The same window seen from outside.
                Vector3 p = nook.localPosition + nook.localRotation * new Vector3(wx, 0f, wz);
                float bearing = Mathf.Atan2(p.z - c.z, p.x - c.x) * Mathf.Rad2Deg;
                Model(t, "Room/Window", TPolar(c, R, bearing, TavernFloorY + 3.1f), TFacing(bearing), new Vector3(0.85f, 0.94f, 1f), "Glass", lit);
            }
        }

        private static void NookBanner(Transform nook, string sn, Vector3 at)
        {
            Model(nook, "Castle/BannerPicture", at + new Vector3(0f, 1.38f, 0f), Quaternion.Euler(0, 180f, 0), new Vector3(0.94f, 0.8f, 1f), "Cloth",
                ClassMat("ClassBanner" + sn, "Banner" + sn + ".png", Vector2.one, 0.5f)).name = "NookBanner";
        }

        /// <summary>Fire's hearth lounge: the tavern's great fireplace (its chimney up into the gallery floor), a rug and armchairs.</summary>
        private static void NookFire(Transform t, Vector3 c, float R, float hearthA, List<UdonSharpBehaviour> behaviours, Material stone)
        {
            Vector3 hearthOut = TDir(hearthA), hearthSide = Vector3.Cross(Vector3.up, hearthOut);
            Vector3 hb = TPolar(c, R - 1.6f, hearthA, 0f);
            // A dragon's head with its jaws open round the fire (Models/Room/GreatHearth), its chimney up into the gallery floor.
            Vector3 wall = TPolar(c, R - 0.8f, hearthA, 0f);
            Quaternion inward = Quaternion.LookRotation(-hearthOut);
            Solid(Model(t, "Room/GreatHearth", wall, inward, Vector3.one, "Stone", stone), 0.9f);
            float chimneyTop = MezzY - MezzThick;
            Model(t, "Room/HearthHood", wall + new Vector3(0, 3.85f, 0), inward, new Vector3(1f, chimneyTop - 3.85f, 2f), "Stone", stone);
            PointLight(t, hb - hearthOut * 1.5f + new Vector3(0, 1.4f, 0), new Color(1f, 0.55f, 0.2f), 14f, 2f);
            Light hearthLight = t.GetChild(t.childCount - 1).GetComponent<Light>();
            hearthLight.gameObject.name = "HearthLight";
            behaviours.Add(HearthFire(t, hb + new Vector3(0, TavernFloorY, 0), hearthSide, Quaternion.LookRotation(-hearthOut), hearthLight));
            Model(t, "Room/HearthRug1", TPolar(c, R - 5.4f, hearthA, TavernFloorY));
            foreach (float da in new[] { -11f, 0f, 11f })
            {
                Vector3 sp = TPolar(c, R - 5.6f, hearthA + da, TavernFloorY);
                Vector3 toFire = hb - sp;
                toFire.y = 0f;
                MakeChair(t, "HearthChair", sp, toFire.normalized, CouchRed, behaviours, 0.85f, true);
            }
        }

        /// <summary>Ice's crystal study: frost crystals in the corners, bookshelves by the banner, a study table, shards hovering over it.</summary>
        private static void NookIce(Transform nook, float hw, List<UdonSharpBehaviour> behaviours, List<GameObject> mugs, Color cushion, Color col, Material iceGlow)
        {
            foreach (float sx in new[] { -1f, 1f })
            {
                float x = sx * (hw - 0.9f);
                Model(nook, "Castle/Crystal0", new Vector3(x, 0f, NZ(x) - 0.7f), 40f * sx, 1.2f, "Crystal", new Tint(Color.Lerp(col, Color.white, 0.3f), 0.5f));
                TrunkCollider(nook, new Vector3(x, 0f, NZ(x) - 0.7f), 0.5f, 1.8f);
                Bookshelf(nook, new Vector3(sx * 1.6f, 0f, NZ(sx * 2.3f) - 0.25f), 1.4f, 2.6f, sx > 0f ? 1 : 0);
            }
            StudyTable(nook, new Vector3(0f, 0f, -0.3f), mugs);
            foreach (float sx in new[] { -1f, 1f })
                MakeChair(nook, "IceChair", new Vector3(sx * 1.25f, 0f, -0.3f), new Vector3(-sx, 0f, 0f), cushion, behaviours, 0.65f, true);
            for (int i = 0; i < 3; i++)
                FxAt(nook, "IceShard", "Shard", new Vector3(-0.5f + i * 0.5f, 2.1f + (i % 2) * 0.3f, -0.3f), new Vector3(0.2f, 0.42f, 0.2f), iceGlow, Quaternion.Euler(0, i * 40f, 0));
        }

        /// <summary>Storm's arcane lounge: an orrery crackling with sparks on a pedestal, couches round it.</summary>
        private static void NookStorm(Transform nook, float hw, List<UdonSharpBehaviour> behaviours, Color cushion, Color col, Material sparkGlow)
        {
            Vector3 o = new Vector3(0f, 0f, 0.6f);
            Tint spark = new Tint(Color.Lerp(col, Color.white, 0.4f), 0.7f);
            Model(nook, "Room/StormOrrery", o, 0f, 1f, "Crystal", spark);
            TrunkCollider(nook, o, 0.4f, 1f);
            for (int i = 0; i < 3; i++)
            {
                float a = i * 120f;
                Vector3 d = Quaternion.Euler(0, a, 0) * Vector3.forward;
                float len = 0.6f + i * 0.25f;
                FxAt(nook, "SparkOrb", "Rune2", o + new Vector3(0, 1.62f + (i - 1) * 0.15f, 0) + d * len, Vector3.one * 0.22f, sparkGlow, Quaternion.identity);
            }
            foreach (float sx in new[] { -1f, 1f })
            {
                Vector3 p = new Vector3(sx * 1.6f, 0f, -0.9f);
                Vector3 face = o - p;
                face.y = 0f;
                MakeChair(nook, "StormCouch", p, face.normalized, cushion, behaviours, 1.3f, true);
            }
            foreach (float sx in new[] { -1f, 1f })
                Solid(Model(nook, "Castle/Crystal0", new Vector3(sx * (hw - 0.9f), 0f, NZ(hw - 0.9f) - 0.7f), 60f * sx, 1f, "Crystal", spark), 0.8f);
        }

        /// <summary>Life's garden nook: a little blossoming tree, planters of flowers along the wall, benches, leaves drifting.</summary>
        private static void NookLife(Transform nook, float hw, List<UdonSharpBehaviour> behaviours, Color cushion)
        {
            var blossom = PMat("Blossom", new Color(1f, 0.62f, 0.8f), 1f, new Color(0.25f, 0.08f, 0.15f));
            Vector3 tr = new Vector3(0f, 0f, 1.0f);
            Color moss = new Color(0.42f, 0.72f, 0.32f), pink = new Color(1f, 0.62f, 0.8f);
            Tree(nook, tr + new Vector3(0, 0.35f, 0), 0.55f);
            Solid(Model(nook, "Room/TreeRing", tr, 0f, 1f, "Rock", new Color(0.7f, 0.68f, 0.63f), "Petal", pink, "Tuft", moss, "Leaf", moss, "Cap", new Color(0.9f, 0.35f, 0.3f)), 0.9f);
            for (int i = 0; i < 4; i++)
                FxAt(nook, "Leaf", "Petal", tr + new Vector3(-1.2f + i * 0.8f, 2.2f + (i % 2) * 0.4f, -0.8f), Vector3.one * 0.26f, blossom, Quaternion.Euler(0, i * 50f, 20f));
            foreach (float sx in new[] { -1f, 1f })
            {
                Planter(nook, new Vector3(sx * (hw - 1.4f), 0f, NZ(hw - 0.5f) - 0.55f));
                Vector3 bench = new Vector3(sx * 1.7f, 0f, -0.8f);
                Vector3 face = tr - bench;
                face.y = 0f;
                MakeChair(nook, "GardenBench", bench, face.normalized, cushion, behaviours, 1.3f, false);
            }
        }

        /// <summary>Death's quiet reliquary: a candlelit altar with a skull, violet crystals, a reading lectern, a skull drifting overhead.</summary>
        private static void NookDeath(Transform nook, float hw, float zOut, List<UdonSharpBehaviour> behaviours, Color cushion, Color col)
        {
            var ghost = new Tint(new Color(0.5f, 1f, 0.7f), 0.8f);
            Solid(Model(nook, "Room/Altar", new Vector3(0f, 0f, zOut - 0.75f), 0f, 1f, "Paint", new Color(0.42f, 0.22f, 0.55f), "Glow", ghost));
            foreach (float sx in new[] { -1f, 1f })
            {
                Solid(Model(nook, "Castle/Crystal0", new Vector3(sx * (hw - 0.9f), 0f, NZ(hw - 0.9f) - 0.6f), 25f * sx, 1f, "Crystal", new Tint(Color.Lerp(col, new Color(0.75f, 0.5f, 1f), 0.6f), 0.5f)), 0.8f);
                MakeChair(nook, "ReliquaryChair", new Vector3(sx * 1.2f, 0f, -0.9f), new Vector3(-sx * 0.3f, 0f, 1f), cushion, behaviours, 0.7f, true);
            }
            Lectern(nook, new Vector3(-(hw - 1.5f), 0f, 0.2f));
            Loose(Model(nook, "Room/BeastSkull", new Vector3(0.8f, 2.6f, 0.2f), 0f, 0.7f, "Glow", ghost), "Skull");
        }

        /// <summary>Myth's archive: tall bookshelves, a marble bust under the banner, an open book on a lectern, tomes hovering.</summary>
        private static void NookMyth(Transform nook, float hw, float zOut, List<UdonSharpBehaviour> behaviours, Color cushion)
        {
            foreach (float sx in new[] { -1f, 1f })
                Bookshelf(nook, new Vector3(sx * 1.55f, 0f, NZ(2.2f) - 0.25f), 1.3f, 3.2f, sx > 0f ? 0 : 1);
            Solid(Model(nook, "Room/Bust", new Vector3(0f, 0f, zOut - 0.5f)));
            Lectern(nook, new Vector3(0f, 0f, -0.6f));
            for (int i = 0; i < 2; i++)
                Loose(Model(nook, "Room/Tome", new Vector3(-0.7f + i * 1.4f, 2.4f, 0f), 30f + i * 60f, 0.7f, "Paint", new Color(0.6f, 0.28f, 0.72f)), "Tome");
            MakeChair(nook, "ArchiveChair", new Vector3(-(hw - 1.1f), 0f, -0.6f), new Vector3(1f, 0f, 0.3f), cushion, behaviours, 0.8f, true);
        }

        /// <summary>Balance's concord: the mirror (off until you switch it on), golden scales over it, a round table with chairs.</summary>
        private static void NookBalance(Transform nook, float hw, float zOut, List<UdonSharpBehaviour> behaviours, List<GameObject> mugs, Color cushion, Color col)
        {
            // ---- the mirror, as before (mirrors are heavy; each player chooses)
            float mw = Mathf.Min(3.4f, hw * 2f - 0.8f);
            Model(nook, "Room/MirrorFrame", new Vector3(0f, 2.15f, zOut), Quaternion.Euler(0, 180f, 0), new Vector3(mw / 3.4f, 1f, 1f), "Crystal", new Tint(new Color(0.6f, 0.9f, 1f), 0.5f));
            var mirror = PictureCard();
            mirror.name = "Mirror";
            mirror.transform.SetParent(nook, false);
            mirror.transform.localPosition = new Vector3(0f, 2.15f, zOut - 0.12f);
            mirror.transform.localRotation = Quaternion.identity;   // its face (-Z) to the room
            mirror.transform.localScale = new Vector3(mw, 3.0f, 1f);
            var mirrorShader = Shader.Find("FX/MirrorReflection");
            if (mirrorShader != null)
            {
                var mirrorMat = AssetDatabase.LoadAssetAtPath<Material>(MaterialsDir + "/TavernMirror.mat");
                if (mirrorMat == null)
                {
                    mirrorMat = new Material(mirrorShader);
                    AssetDatabase.CreateAsset(mirrorMat, MaterialsDir + "/TavernMirror.mat");
                }
                mirror.GetComponent<Renderer>().sharedMaterial = mirrorMat;
            }
            else Debug.LogWarning("[WizardsVRC] Shader FX/MirrorReflection not found (VRChat SDK); the tavern mirror has no material.");
            mirror.AddComponent<VRCMirrorReflection>();
            mirror.SetActive(false);
            var mirrorButton = MirrorGem(nook, new Vector3(mw / 2f + 0.6f, 1.5f, zOut - 0.3f));
            WorldText(nook, "MirrorLabel", new Vector3(mw / 2f + 0.6f, 2.05f, zOut - 0.3f), Quaternion.identity, new Vector2(500, 100), 0.004f, "Mirror", 60).color = new Color(0.8f, 0.95f, 1f);
            var mirrorToggle = UdonSharpUndo.AddComponent<LocalToggle>(mirrorButton);
            mirrorToggle.targets = new[] { mirror };
            SetInteractText(mirrorToggle, "Mirror on/off (just for you)");
            behaviours.Add(mirrorToggle);

            // ---- golden scales over the mirror, a ring hovering, a round table with chairs in front
            Vector3 sc = new Vector3(0f, 4.35f, zOut - 0.3f);
            Model(nook, "Room/Scales", sc, Quaternion.Euler(0, 180f, 0), Vector3.one, "Crystal", new Tint(new Color(0.6f, 0.9f, 1f), 0.5f));
            Loose(Model(nook, "Room/BalanceRing", new Vector3(0f, 5.0f, zOut - 0.5f), 0f, 0.7f, "Crystal", new Tint(Color.Lerp(col, Color.white, 0.2f), 0.6f)), "BalanceRing");
            StudyTable(nook, new Vector3(0f, 0f, -1.5f), mugs);
            foreach (float sx in new[] { -1f, 1f })
                MakeChair(nook, "ConcordChair", new Vector3(sx * 1.2f, 0f, -1.5f), new Vector3(-sx, 0f, 0f), cushion, behaviours, 0.65f, true);
        }


        /// <summary>The floating gem you click to switch a mirror on or off.</summary>
        private static GameObject MirrorGem(Transform parent, Vector3 at)
        {
            var gem = FxAt(parent, "MirrorToggle", "Mote", at, Vector3.one * 0.5f, PMat("MirrorGem", new Color(0.6f, 0.9f, 1f), 1f, new Color(0.3f, 0.55f, 0.7f)), Quaternion.identity);
            gem.AddComponent<SphereCollider>().radius = 0.5f;
            return gem;
        }

        // ================================================================== furniture

        /// <summary>
        /// An upholstered chair (or a bench without a back, or a couch when wide) you can sit in: a VRCStation facing 'facing'
        /// and a Seat behaviour, like MakeSeat's stools.
        /// </summary>
        private static void MakeChair(Transform parent, string name, Vector3 floorPos, Vector3 facing, Color cushion,
            List<UdonSharpBehaviour> behaviours, float width, bool back)
        {
            facing.y = 0f;
            if (facing.sqrMagnitude < 0.001f) facing = Vector3.forward;
            var go = Child(parent, name, floorPos);
            go.localRotation = Quaternion.LookRotation(facing.normalized);
            const float seatH = 0.48f;
            string kind = !back ? "GardenBench" : width < 0.75f ? "SideChair" : width < 1.1f ? "ArmChair" : "Couch";
            float made = !back ? 1.3f : width < 0.75f ? 0.65f : width < 1.1f ? 0.85f : 1.5f;
            Model(go, "Room/" + kind, Vector3.zero, Quaternion.identity, new Vector3(width / made, 1f, 1f), "Paint", cushion);
            var box = go.gameObject.AddComponent<BoxCollider>();
            box.center = new Vector3(0, back ? 0.5f : 0.25f, -0.04f);
            box.size = new Vector3(width + 0.2f, back ? 1.0f : 0.5f, 0.66f);
            var enter = Child(go, "SitHere", new Vector3(0, seatH, 0.04f));
            var exit = Child(go, "StandHere", new Vector3(0, 0.05f, 0.8f));
            var station = go.gameObject.AddComponent<VRC.SDK3.Components.VRCStation>();
            station.PlayerMobility = VRC.SDKBase.VRCStation.Mobility.Immobilize;
            station.seated = true;
            station.disableStationExit = false;
            station.canUseStationFromStation = true;
            station.stationEnterPlayerLocation = enter;
            station.stationExitPlayerLocation = exit;
            var seat = UdonSharpUndo.AddComponent<Seat>(go.gameObject);
            SetInteractText(seat, "Sit");
            behaviours.Add(seat);
        }

        /// <summary>A crammed bookshelf with its back at 'floorPos' + 0.2 (it opens towards -Z), 'width' by 'height'.</summary>
        private static void Bookshelf(Transform parent, Vector3 floorPos, float width, float height, int seed)
        {
            Solid(Model(parent, "Room/BookShelf" + seed % 2, floorPos + new Vector3(0, 0, 0.2f), Quaternion.Euler(0f, 180f, 0f), new Vector3(width / 1.5f, height / 2.7f, 1f)));
        }

        private static void StudyTable(Transform parent, Vector3 floorPos, List<GameObject> mugs)
        {
            Solid(Model(parent, "Room/RoundTable", floorPos, floorPos.x * 60f), 0.92f);
            if (mugs == null) return;
            // Mugs are pickups in the tavern's own space (MakeMug parents them; the bell brings them back here).
            Vector3 world = parent.TransformPoint(floorPos);
            Transform tavern = parent.parent;
            Vector3 local = tavern.InverseTransformPoint(world);
            mugs.Add(MakeMug(tavern, local + new Vector3(0.3f, 0.86f, 0.1f)));
            mugs.Add(MakeMug(tavern, local + new Vector3(-0.3f, 0.86f, -0.1f)));
        }

        /// <summary>An eagle holding up an open book for a reader who stands at -Z.</summary>
        private static void Lectern(Transform parent, Vector3 floorPos)
        {
            Model(parent, "Room/Lectern", floorPos);
            TrunkCollider(parent, floorPos, 0.28f, 1.2f);
        }

        // ================================================================== light: shafts and the slab mesh

        /// <summary>An additive material for sunbeams and the crystal's beam (LightShaft.png: soft sides, fading down its length).</summary>
        private static Material ShaftMat(string name, Color tint)
        {
            string texPath = TexturesDir + "/LightShaft.png";
            var importer = AssetImporter.GetAtPath(texPath) as TextureImporter;
            if (importer != null && (importer.wrapMode != TextureWrapMode.Clamp || importer.filterMode != FilterMode.Bilinear || !importer.alphaIsTransparency))
            {
                importer.textureType = TextureImporterType.Default;
                importer.wrapMode = TextureWrapMode.Clamp;
                importer.filterMode = FilterMode.Bilinear;
                importer.alphaIsTransparency = true;
                importer.mipmapEnabled = true;
                importer.SaveAndReimport();
            }
            var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(texPath);
            if (tex == null) Debug.LogWarning("[WizardsVRC] Missing " + texPath + " (run Tools/make_light_shaft.py).");
            string path = MaterialsDir + "/" + name + ".mat";
            Shader sh = Shader.Find("Legacy Shaders/Particles/Additive");
            if (sh == null) sh = Shader.Find("Unlit/Transparent");
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(sh);
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.shader = sh;
            mat.mainTexture = tex;
            if (mat.HasProperty("_TintColor")) mat.SetColor("_TintColor", tint);
            else mat.color = tint;
            EditorUtility.SetDirty(mat);
            return mat;
        }

        /// <summary>
        /// A shaft of light from 'from' to 'to', 'width' across: three soft additive planes crossing along its length (so it
        /// reads from any side), brightest where it starts. Positions in parent's space.
        /// </summary>
        private static GameObject LightShaft(Transform parent, string name, Vector3 from, Vector3 to, float width, Material mat)
        {
            if (_shaftMesh == null)
            {
                var v = new List<Vector3>();
                var uv = new List<Vector2>();
                var tri = new List<int>();
                for (int k = 0; k < 3; k++)
                {
                    float a = k * 60f * Mathf.Deg2Rad;
                    Vector3 side = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * 0.5f;
                    int i = v.Count;
                    v.Add(-side); v.Add(side); v.Add(side + Vector3.down); v.Add(-side + Vector3.down);
                    uv.Add(new Vector2(0f, 1f)); uv.Add(new Vector2(1f, 1f)); uv.Add(new Vector2(1f, 0f)); uv.Add(new Vector2(0f, 0f));
                    tri.AddRange(new[] { i, i + 1, i + 2, i, i + 2, i + 3 });
                }
                _shaftMesh = new Mesh { name = "LightShaft" };
                _shaftMesh.SetVertices(v);
                _shaftMesh.SetUVs(0, uv);
                _shaftMesh.SetTriangles(tri, 0);
                _shaftMesh.RecalculateNormals();
                _shaftMesh.RecalculateBounds();
            }
            Vector3 d = to - from;
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.localPosition = from;
            go.transform.localRotation = Quaternion.FromToRotation(Vector3.down, d.normalized);
            go.transform.localScale = new Vector3(width, d.magnitude, width);
            go.AddComponent<MeshFilter>().sharedMesh = _shaftMesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            return go;
        }

        /// <summary>A solid ring sector r0..r1, a0..a1 (degrees), y0..y1 above c: its top, bottom and sides (inner, outer and the ends when not a full ring), as asked.</summary>
        private static void SectorBlock(MeshBuilder mb, Vector3 c, float r0, float r1, float a0, float a1, float y0, float y1, int segs, bool top, bool bottom, bool sides)
        {
            bool full = a1 - a0 >= 359.9f;
            for (int i = 0; i < segs; i++)
            {
                float aa = Mathf.Lerp(a0, a1, i / (float)segs), ab = Mathf.Lerp(a0, a1, (i + 1) / (float)segs);
                Vector3 i0 = TPolar(c, r0, aa, y1), i1 = TPolar(c, r0, ab, y1), o0 = TPolar(c, r1, aa, y1), o1 = TPolar(c, r1, ab, y1);
                Vector3 d = new Vector3(0, y1 - y0, 0);
                if (top) mb.Quad(i0, o0, o1, i1, Vector3.up);
                if (bottom) mb.Quad(i0 - d, o0 - d, o1 - d, i1 - d, Vector3.down);
                if (sides)
                {
                    mb.Quad(i0 - d, i1 - d, i1, i0, -TDir((aa + ab) / 2f));
                    mb.Quad(o0 - d, o1 - d, o1, o0, TDir((aa + ab) / 2f));
                }
            }
            if (!sides || full) return;
            foreach (float a in new[] { a0, a1 })
            {
                Vector3 p0 = TPolar(c, r0, a, y0), p1 = TPolar(c, r1, a, y0);
                Vector3 d = new Vector3(0, y1 - y0, 0);
                Vector3 side = Vector3.Cross(Vector3.up, TDir(a)) * (a == a0 ? 1f : -1f);
                mb.Quad(p0, p1, p1 + d, p0 + d, side);
            }
        }

        /// <summary>An invisible collider from a mesh (railings to lean on).</summary>
        private static void TavernCollider(Transform parent, string name, MeshBuilder mb)
        {
            var go = new GameObject(name);
            go.isStatic = true;
            go.transform.SetParent(parent, false);
            go.AddComponent<MeshCollider>().sharedMesh = mb.ToMesh(name);
        }
    }
}
