using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor;
using UnityEngine;
using VRC.SDK3.Components;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The Hotel landmark (Bigdig's Gilded Rivet Hotel): a walk-in, three-storey kobold hotel round a tall lobby atrium,
    /// in corrugated iron, riveted plate and brass, with neon on the outside. It has every working part of the Crystal Tap
    /// (WizardsVRCSceneBuilder.Tavern.cs): the jukebox (its screen over the front desk), the bell (here the front desk's
    /// bell: it brings fresh mugs), seats you can sit in, a mirror you switch on yourself and a flickering fire.
    ///   - Outside: a marquee canopy over the door ringed with chase lights, a red carpet, the name in lights across the
    ///     front, a tall neon HOTEL blade sign up one corner, rows of lit windows, and a crooked penthouse, water tank and
    ///     smokestack on the roof.
    ///   - Inside: the front desk facing the door with a wall of key cubbies behind it (an NPC painted inside the block
    ///     works the desk), the lounge bar down the right side with stools, bottles and the mirror, armchairs round a
    ///     fireplace on the left, luggage carts, a brass cage lift in the back corner, chandeliers in the atrium, and
    ///     galleries up both sides (stairs at the front) lined with numbered room doors, another floor of balconies above.
    /// Built in its own frame: x across the front, z from the back wall (-) to the front doors (+), y up.
    /// Original design: nothing here copies another game's hotel or names.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const float HotelWallH = 14f, HotelGalleryY = 5f, HotelBalconyY = 9.5f, HotelGalleryW = 3.2f, HotelFloorY = 0.14f;

        /// <summary>The hotel's frame: its middle (on the floor), the way its doors face, its inside width and depth.</summary>
        private static bool HotelFrame(ZoneGrid g, ZoneLandmark l, out Vector3 c, out Vector3 front, out float W, out float D)
        {
            var fp = g.Footprint(l.Symbol);
            var cells = g.Find(l.Symbol);
            c = RectCenter(g, fp);
            front = Vector3.forward;
            W = D = 0f;
            if (fp.width == 0 || cells.Count == 0) return false;
            c.y = g.Elevation(cells[0].x, cells[0].y);
            Vector2Int fd = g.FrontSide(fp);
            front = fd == Vector2Int.zero ? Vector3.back : ZoneGrid.ToLocalDir(fd);
            bool alongX = Mathf.Abs(front.x) > 0.5f;
            float across = (alongX ? fp.height : fp.width) * g.cell, deep = (alongX ? fp.width : fp.height) * g.cell;
            // A walkway round the sides, and room out front for the canopy.
            W = Mathf.Max(20f, across - 3f);
            D = Mathf.Max(22f, deep - 6f);
            // Pulled back a little so the canopy stays inside the block.
            c -= front * 1.5f;
            return true;
        }

        /// <summary>An NPC painted inside a hotel's block works the front desk (the first in the middle, the rest along it).</summary>
        private static bool HotelDeskSpot(ZoneGrid g, ZoneDefinition z, Vector2Int cell, out Vector3 pos, out Vector3 front)
        {
            pos = front = Vector3.zero;
            if (z.landmarks == null) return false;
            foreach (var l in z.landmarks)
            {
                if (l == null || l.kind != LandmarkKind.Hotel) continue;
                var fp = g.Footprint(l.Symbol);
                if (fp.width == 0 || !fp.Contains(cell)) continue;
                Vector3 c, f;
                float W, D;
                if (!HotelFrame(g, l, out c, out f, out W, out D)) continue;
                int slot = 0;
                if (z.npcs != null)
                    foreach (var other in z.npcs)
                    {
                        if (other == null) continue;
                        var oc = g.Find(other.Symbol);
                        if (oc.Count == 0) continue;
                        if (oc[0] == cell) break;
                        if (fp.Contains(oc[0])) slot++;
                    }
                Quaternion rot = Quaternion.LookRotation(f);
                float along = slot == 0 ? 0f : ((slot + 1) / 2) * 2.5f * (slot % 2 == 1 ? 1f : -1f);
                Vector3 local = new Vector3(HotelDeskX() + along, HotelFloorY, HotelDeskZ(D) - 1.4f);
                pos = c + rot * local;
                front = f;
                return true;
            }
            return false;
        }

        private static float HotelDeskX() { return -2f; }
        private static float HotelDeskZ(float D) { return -D / 2f + 4.2f; }

        private static void HotelLandmark(Transform root, ZoneGrid g, ZoneDefinition z, ZoneLandmark l, List<UdonSharpBehaviour> behaviours, Material window)
        {
            Vector3 c, front;
            float W, D;
            if (!HotelFrame(g, l, out c, out front, out W, out D)) return;
            string name = string.IsNullOrEmpty(l.label) ? "The Grand Hotel" : l.label;
            Transform t = Child(root, "Hotel_" + l.symbol, c);
            t.localRotation = Quaternion.LookRotation(front);
            float hw = W / 2f, hd = D / 2f;
            var warm = new Tint(new Color(1f, 0.8f, 0.45f), 0.4f);
            var lit = new Tint(new Color(1f, 0.85f, 0.5f), 0.3f);
            var red = new Color(0.68f, 0.13f, 0.17f);

            var outside = PsxTexMat("HotelOutside", new Color(0.55f, 0.42f, 0.36f), TileTexture(StreetTexDir + "/Corrugated.png"), 2.6f);
            var plate = PsxTexMat("HotelPlate", new Color(0.42f, 0.38f, 0.38f), TileTexture(StreetTexDir + "/Metal.png"), 2.2f);
            var wallpaper = PsxTexMat("HotelWallpaper", new Color(0.16f, 0.42f, 0.4f), TileTexture(StreetTexDir + "/Velvet.png"), 2f);
            var carpet = PsxTexMat("HotelCarpet", new Color(0.55f, 0.1f, 0.14f), TileTexture(StreetTexDir + "/Velvet.png"), 1.6f);
            var floorTex = PsxTexMat("HotelFloor", new Color(0.5f, 0.44f, 0.4f), TileTexture(TerrainTexDir + "/DeckPlate.png"), 2.4f);
            var planks = PsxTexMat("HotelPlanks", new Color(0.6f, 0.42f, 0.3f), TileTexture(TerrainTexDir + "/WoodPlanks.png"), 2.4f);
            var brass = UnderBrass();
            var iron = UnderIron();

            // ---- floor, walls (a door gap in the front), ceiling, roof
            Block(t, "HotelFloor", new Vector3(0, HotelFloorY - 0.1f, 0), new Vector3(W, 0.2f, D), floorTex);
            Deco(t, PrimitiveType.Cube, "LobbyRug", new Vector3(0, HotelFloorY + 0.01f, 0.5f), new Vector3(W - 2f * HotelGalleryW - 3f, 0.02f, D - 6f), carpet, Quaternion.identity, false);
            const float th = 0.5f, doorW = 4f, doorH = 4.6f;
            Block(t, "BackWall", new Vector3(0, HotelWallH / 2f, -hd - th / 2f), new Vector3(W + th * 2f, HotelWallH, th), outside);
            foreach (float s in new[] { -1f, 1f })
                Block(t, "SideWall", new Vector3(s * (hw + th / 2f), HotelWallH / 2f, 0), new Vector3(th, HotelWallH, D + th * 2f), outside);
            float sideFront = (W - doorW) / 2f;
            foreach (float s in new[] { -1f, 1f })
                Block(t, "FrontWall", new Vector3(s * (doorW / 2f + sideFront / 2f), HotelWallH / 2f, hd + th / 2f), new Vector3(sideFront + th, HotelWallH, th), outside);
            Block(t, "DoorLintel", new Vector3(0, (doorH + HotelWallH) / 2f, hd + th / 2f), new Vector3(doorW, HotelWallH - doorH, th), outside);
            // Wallpaper inside, with a brass picture rail.
            Deco(t, PrimitiveType.Cube, "Wallpaper", new Vector3(0, HotelWallH / 2f, -hd + 0.03f), new Vector3(W, HotelWallH, 0.04f), wallpaper, Quaternion.identity, false);
            foreach (float s in new[] { -1f, 1f })
            {
                Deco(t, PrimitiveType.Cube, "Wallpaper", new Vector3(s * (hw - 0.03f), HotelWallH / 2f, 0), new Vector3(0.04f, HotelWallH, D), wallpaper, Quaternion.identity, false);
                Deco(t, PrimitiveType.Cube, "Wallpaper", new Vector3(s * (doorW / 2f + sideFront / 2f), HotelWallH / 2f, hd - 0.03f), new Vector3(sideFront, HotelWallH, 0.04f), wallpaper,
                    Quaternion.identity, false);
            }
            foreach (float y in new[] { 1.1f, 4.4f })
            {
                Deco(t, PrimitiveType.Cube, "BrassRail", new Vector3(0, y, -hd + 0.07f), new Vector3(W, 0.08f, 0.05f), brass, Quaternion.identity, false);
                foreach (float s in new[] { -1f, 1f })
                    Deco(t, PrimitiveType.Cube, "BrassRail", new Vector3(s * (hw - 0.07f), y, 0), new Vector3(0.05f, 0.08f, D), brass, Quaternion.identity, false);
            }
            Block(t, "Ceiling", new Vector3(0, HotelWallH + 0.15f, 0), new Vector3(W + th * 2f, 0.3f, D + th * 2f), plate);
            // The roof: a parapet, a crooked penthouse, a water tank and a smokestack.
            foreach (float s in new[] { -1f, 1f })
            {
                Deco(t, PrimitiveType.Cube, "Parapet", new Vector3(s * (hw + th / 2f), HotelWallH + 0.9f, 0), new Vector3(th, 1.2f, D + th * 2f), plate, Quaternion.identity, false);
                Deco(t, PrimitiveType.Cube, "Parapet", new Vector3(0, HotelWallH + 0.9f, s * (hd + th / 2f)), new Vector3(W + th * 2f, 1.2f, th), plate, Quaternion.identity, false);
            }
            Model(t, "Sight/HotelPenthouse", new Vector3(-hw * 0.3f, HotelWallH + 0.3f, -hd * 0.25f), Quaternion.Euler(0, 6f, 2f), new Vector3(W * 0.42f / 8f, 1f, D * 0.42f / 7f), "Wall", outside,
                "Roof", plate, "Glass", lit, "Neon", new Tint(new Color(1f, 0.4f, 0.8f), 0.8f));
            Model(t, "Far/WaterTower", new Vector3(hw * 0.55f, HotelWallH + 0.3f, -hd * 0.45f), 30f, 0.62f, "Wall", planks, "Roof", plate, "Trim", iron, "Metal", plate);
            Model(t, "Far/Smokestack", new Vector3(hw * 0.2f, HotelWallH, -hd + 1.8f), Quaternion.identity, new Vector3(0.42f, 0.42f, 0.42f), "Wall", outside, "Metal", iron);

            // ---- outside: lit windows, the name in lights, the HOTEL blade sign, the marquee canopy and the red carpet
            for (int floor = 0; floor < 3; floor++)
            {
                float y = floor == 0 ? 2.6f : floor == 1 ? 7f : 11.4f;
                int cols = Mathf.Max(2, Mathf.FloorToInt(sideFront / 3.2f));
                foreach (float s in new[] { -1f, 1f })
                    for (int k = 0; k < cols; k++)
                    {
                        float x = s * (doorW / 2f + (k + 0.5f) / cols * sideFront);
                        if (floor == 0 && Mathf.Abs(x) < doorW / 2f + 1.2f) continue;
                        Model(t, "Sight/HotelWindow" + (k + floor) % 2, new Vector3(x, y, hd + th), 0f, 1f, "Glass", lit, "Paint", red);
                    }
                // Along the sides too.
                foreach (float s in new[] { -1f, 1f })
                    for (float zz = -hd + 3f; zz < hd - 2f; zz += 4.5f)
                        Model(t, "Sight/HotelWindow1", new Vector3(s * (hw + th), y, zz), s * 90f, 1f, "Glass", lit, "Paint", red);
            }
            // The name across the front, in lights on an iron board above the canopy.
            var sign = WorldText(t, "HotelName", new Vector3(0, 9.2f, hd + th + 0.55f), Quaternion.Euler(0, 180f, 0), new Vector2(3200, 300), 0.0075f, name.ToUpperInvariant(), 96);
            DressSign(sign, 0f, 300f);
            // The tall HOTEL blade sign up the front corner, standing out from the wall.
            float bladeX = hw - 1.2f;
            Model(t, "Sight/BladeSign", new Vector3(bladeX, 5f, hd + th), 0f, 1f, "Neon", new Tint(new Color(1f, 0.35f, 0.8f), 0.9f), "Glow", warm);
            foreach (float s in new[] { -1f, 1f })
            {
                var blade = WorldText(t, "BladeLetters", new Vector3(bladeX + s * 0.24f, 9.3f, hd + th + 1.53f), Quaternion.Euler(0, s > 0 ? -90f : 90f, 0), new Vector2(260, 1200),
                    0.0072f, "H\nO\nT\nE\nL", 200);
                blade.color = new Color(1f, 0.35f, 0.8f);
                blade.lineSpacing = 0.85f;
            }
            // The marquee over the door: a scallop shell of brass and red glass on two seahorses, ringed with chase lights.
            Model(t, "Sight/Marquee", new Vector3(0, 0, hd + th), 0f, 1f, "Paint", red, "Neon", new Tint(new Color(1f, 0.4f, 0.8f), 0.9f), "Glow", warm);
            foreach (float s in new[] { -1f, 1f }) TrunkCollider(t, new Vector3(s * 3.3f, 0, hd + th + 2.25f), 0.22f, 4.8f);
            Model(t, "Room/HearthRug0", new Vector3(0, 0, hd + th + 2f), Quaternion.identity, new Vector3(1.4f, 1f, 1.7f));
            Model(t, "Room/Doorway", new Vector3(0, 0, hd + th / 2f), Quaternion.identity, new Vector3(doorW / 1.26f, doorH / 2.48f, 1.5f));
            // Glowing cave mushrooms in brass urns by the door.
            foreach (float s in new[] { -1f, 1f })
            {
                Vector3 pot = new Vector3(s * 5.2f, 0f, hd + th + 1.2f);
                Model(t, "Sight/ShroomPot", pot, s * 50f, 1f, "Neon", new Tint(new Color(0.4f, 1f, 0.8f), 0.7f));
                TrunkCollider(t, pot, 0.55f, 1f);
            }

            // ---- the front desk facing the door, the key cubbies behind it and the desk bell (it brings fresh mugs)
            float deskZ = HotelDeskZ(D), deskX = HotelDeskX(), deskLen = 8f;
            Model(t, "Sight/FrontDesk", new Vector3(deskX, HotelFloorY, deskZ), Quaternion.identity, new Vector3(deskLen / 8f, 1f, 0.8f), "Metal", plate, "Neon", new Tint(new Color(0.4f, 1f, 0.8f), 0.9f));
            SolidBox(t, "FrontDeskBox", new Vector3(deskX, 0.65f + HotelFloorY, deskZ + 0.1f), new Vector3(deskLen, 1.3f, 1.2f), Quaternion.identity);
            var deskSign = WorldText(t, "DeskSign", new Vector3(deskX, 1.65f + HotelFloorY, deskZ + 0.1f), Quaternion.Euler(0, 180f, 0), new Vector2(700, 110), 0.0035f, "FRONT DESK", 70);
            deskSign.color = new Color(1f, 0.85f, 0.45f);
            // Key cubbies on the back wall, a brass key in most of them.
            Model(t, "Sight/KeyRack", new Vector3(deskX, 1.3f, -hd + 0.05f));
            var mugs = new List<GameObject>();
            var bellGo = ServiceBell(t, new Vector3(deskX + deskLen / 2f - 0.6f, 1.3f + HotelFloorY, deskZ + 0.1f), 60f);
            var bellAudio = bellGo.AddComponent<AudioSource>();
            bellAudio.playOnAwake = false;
            bellAudio.spatialBlend = 1f;
            bellAudio.maxDistance = 25f;
            bellAudio.clip = UiClip("ui_health_powerup_01");
            var reset = UdonSharpUndo.AddComponent<MugReset>(bellGo);
            reset.bell = bellAudio;
            SetInteractText(reset, "Ring for room service (fresh fizz)");
            behaviours.Add(reset);
            // Luggage carts by the desk.
            foreach (float s in new[] { -1f, 1f })
            {
                Vector3 cart = new Vector3(deskX + s * (deskLen / 2f + 2f), HotelFloorY, deskZ + 1.6f);
                Solid(Model(t, "Sight/LuggageCart", cart, s * 12f, 1f, "Paint", new Color(0.72f, 0.3f, 0.5f)));
            }

            // ---- the jukebox: its screen high on the back wall over the desk, its lectern by the lounge
            var centre = Child(t, "JukeboxCentre", new Vector3(0, HotelFloorY, 0));
            BuildJukeboxAt(t, centre, new Vector3(deskX, 7.4f, -hd + 0.15f), Quaternion.Euler(0, 180f, 0), new Vector3(0, 3.5f, -hd + 1.5f),
                new Vector3(0, 5.2f, -hd + 0.9f), new Vector3(hw * 0.3f, HotelFloorY, -hd + 7f), Quaternion.Euler(0, 180f, 0), 0f,
                new Vector2(hw + 0.4f, hd + 0.4f), HotelWallH, "Hotel Jukebox", behaviours);

            // ---- the lounge bar down the right side, with stools, bottles, mugs and the mirror
            float barX = hw - HotelGalleryW - 1.4f, barLen = Mathf.Min(D * 0.45f, 11f), barZ = -hd + 7f + barLen / 2f;
            LongBar(t, new Vector3(barX, HotelFloorY, barZ), barLen, -1f);
            int stools = Mathf.Max(4, Mathf.FloorToInt(barLen / 1.6f));
            for (int i = 0; i < stools; i++)
            {
                float zz = barZ - barLen / 2f + (i + 0.5f) / stools * barLen;
                MakeSeat(t, "BarStool", new Vector3(barX - 1.5f, HotelFloorY, zz), Vector3.right, 0.78f, behaviours);
                if (i % 2 == 0) mugs.Add(MakeMug(t, new Vector3(barX - 0.2f, 1.29f + HotelFloorY, zz + 0.3f)));
            }
            BackBar(t, new Vector3(hw - 0.05f, HotelFloorY, barZ), barLen, -1f);
            var mirror = PictureCard();
            mirror.name = "Mirror";
            mirror.transform.SetParent(t, false);
            mirror.transform.localPosition = new Vector3(hw - 0.17f, 3.75f, barZ);
            mirror.transform.localRotation = Quaternion.Euler(0, 90f, 0);
            mirror.transform.localScale = new Vector3(Mathf.Min(barLen, 9f), 1.4f, 1f);
            Model(t, "Room/PictureFrame", new Vector3(hw - 0.13f, 3.75f, barZ), Quaternion.Euler(0, -90f, 0), new Vector3(Mathf.Min(barLen, 9f) / 6f, 1.4f / 3.375f, 0.4f), "Crystal", warm);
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
            mirror.AddComponent<VRCMirrorReflection>();
            mirror.SetActive(false);
            var mirrorButton = MirrorGem(t, new Vector3(barX - 0.1f, 1.7f + HotelFloorY, barZ - barLen / 2f + 0.4f));
            var mirrorToggle = UdonSharpUndo.AddComponent<LocalToggle>(mirrorButton);
            mirrorToggle.targets = new[] { mirror };
            SetInteractText(mirrorToggle, "Mirror on/off (just for you)");
            behaviours.Add(mirrorToggle);

            // ---- the fireplace on the left wall, armchairs round it, and more armchairs round low tables
            Vector3 fire = new Vector3(-hw + HotelGalleryW + 0.6f, HotelFloorY, 1f);
            Block(t, "FireplaceBack", fire + new Vector3(-1.05f, 1.35f, 0), new Vector3(0.16f, 2.7f, 3.6f), plate);
            Solid(Model(t, "Room/Hearth", fire + new Vector3(-0.97f, 0, 0), Quaternion.Euler(0, 90f, 0), Vector3.one, "Crystal", new Tint(new Color(0.4f, 1f, 0.8f), 0.5f)), 0.9f);
            PointLight(t, fire + new Vector3(1f, 1.2f, 0), new Color(1f, 0.55f, 0.2f), 10f, 1.6f);
            Light fireLight = t.GetChild(t.childCount - 1).GetComponent<Light>();
            fireLight.gameObject.name = "HearthLight";
            var flames = HearthFire(t, fire + new Vector3(-0.45f, 0.3f, 0), Vector3.forward, Quaternion.LookRotation(Vector3.right), fireLight);
            flames.transform.localScale = Vector3.one * 0.55f;
            behaviours.Add(flames);
            foreach (float a in new[] { 45f, 90f, 135f })
            {
                Vector3 d = Quaternion.Euler(0, a, 0) * Vector3.forward;
                MakeSeat(t, "Armchair", fire + d * 3f, -d, 0.55f, behaviours);
            }
            for (int k = 0; k < 2; k++)
            {
                Vector3 tp = new Vector3(k == 0 ? -hw * 0.42f : hw * 0.3f, HotelFloorY, hd - 5f);
                Solid(Model(t, "Room/RoundTable", tp, Quaternion.identity, new Vector3(1.05f, 0.63f, 1.05f)), 0.9f);
                mugs.Add(MakeMug(t, tp + new Vector3(0.3f, 0.55f, 0.3f)));
                foreach (var d in new[] { Vector3.left, Vector3.right })
                    MakeSeat(t, "Armchair", tp + d * 1.5f, -d, 0.55f, behaviours);
            }
            reset.mugs = mugs.ToArray();

            // ---- the galleries up both sides (stairs from the front), room doors along them, balconies a floor above
            float gw = HotelGalleryW, gLen = D - 7f, gMid = -hd + gLen / 2f;
            foreach (float s in new[] { -1f, 1f })
            {
                Block(t, "Gallery", new Vector3(s * (hw - gw / 2f), HotelGalleryY, gMid), new Vector3(gw, 0.3f, gLen), planks);
                RailRun(t, new Vector3(s * (hw - gw), HotelGalleryY + 0.15f, gMid - gLen / 2f), new Vector3(s * (hw - gw), HotelGalleryY + 0.15f, gMid + gLen / 2f), true);
                                for (float zz = -hd + gw; zz <= gMid + gLen / 2f + 0.01f; zz += 4f)
                    PostUnder(t, new Vector3(s * (hw - gw), HotelFloorY, zz), HotelGalleryY - HotelFloorY - 0.15f);
                // The stairs: a ramp from the floor by the front up to the gallery's open end.
                float stairZ0 = gMid + gLen / 2f, stairLen = Mathf.Min(6.5f, hd - 0.6f - stairZ0);
                float stairAngle = Mathf.Atan2(HotelGalleryY, stairLen) * Mathf.Rad2Deg;
                float rampLen = Mathf.Sqrt(stairLen * stairLen + HotelGalleryY * HotelGalleryY);
                Block(t, "StairRamp", new Vector3(s * (hw - gw / 2f), HotelGalleryY / 2f, stairZ0 + stairLen / 2f), new Vector3(gw - 0.4f, 0.2f, rampLen), carpet, Quaternion.Euler(stairAngle, 0, 0));
                for (int k = 0; k < 14; k++)
                {
                    float f = (k + 0.5f) / 14f;
                    Deco(t, PrimitiveType.Cube, "Step", new Vector3(s * (hw - gw / 2f), f * HotelGalleryY + 0.1f, stairZ0 + stairLen * (1f - f)), new Vector3(gw - 0.4f, 0.06f, stairLen / 14f * 0.6f),
                        brass, Quaternion.identity, false);
                }
                StairRailing(t, new Vector3(s * (hw - gw + 0.1f), 0.1f, stairZ0 + stairLen), new Vector3(s * (hw - gw + 0.1f), HotelGalleryY + 0.1f, stairZ0), brass);
                // The balconies a floor up (a ledge and a rail: rooms you can see but not reach).
                Deco(t, PrimitiveType.Cube, "Balcony", new Vector3(s * (hw - 0.9f), HotelBalconyY, gMid), new Vector3(1.8f, 0.25f, gLen), planks, Quaternion.identity, false);
                RailRun(t, new Vector3(s * (hw - 1.75f), HotelBalconyY + 0.12f, gMid - gLen / 2f), new Vector3(s * (hw - 1.75f), HotelBalconyY + 0.12f, gMid + gLen / 2f), false);
                // Room doors along each floor, numbered.
                int doors = Mathf.Max(2, Mathf.FloorToInt(gLen / 4.5f));
                for (int floor = 0; floor < 2; floor++)
                {
                    float fy = floor == 0 ? HotelGalleryY : HotelBalconyY;
                    for (int k = 0; k < doors; k++)
                    {
                        float zz = -hd + 2.5f + (k + 0.5f) / doors * (gLen - 3f);
                        Vector3 door = new Vector3(s * (hw - 0.05f), fy + 0.14f, zz);
                        Model(t, "Sight/RoomDoor", door, s * -90f, 1f, "Glow", warm);
                        int number = (floor + 1) * 100 + (s < 0f ? 0 : doors) + k + 1;
                        var plateText = WorldText(t, "RoomNumber", door + new Vector3(-s * 0.13f, 2.05f, 0), Quaternion.Euler(0, s > 0 ? 90f : -90f, 0), new Vector2(200, 80), 0.0028f,
                            number.ToString(), 60);
                        plateText.color = new Color(1f, 0.85f, 0.45f);
                    }
                }
            }

            // ---- a brass cage lift in the back left corner (it doesn't go anywhere: the lift kobold is on strike)
            Vector3 lift = new Vector3(-hw + gw + 1.8f, HotelFloorY, -hd + 1.8f);
            Model(t, "Sight/CageLift", lift, Quaternion.identity, new Vector3(1f, (HotelWallH - HotelFloorY) / 14f, 1f), "Neon", new Tint(new Color(1f, 0.6f, 0.3f), 0.8f));
            SolidBox(t, "LiftBox", lift + new Vector3(0, 4f, 0), new Vector3(2.6f, 8f, 2.6f), Quaternion.identity);
            var liftSign = WorldText(t, "LiftSign", lift + new Vector3(0, 2.6f, 1.3f), Quaternion.Euler(0, 180f, 0), new Vector2(800, 120), 0.0028f, "LIFT OUT OF ORDER\n(operator on strike)", 46);
            liftSign.color = new Color(1f, 0.6f, 0.4f);

            // ---- chandeliers over the atrium, and lights
            for (int k = 0; k < 2; k++)
            {
                Vector3 ch = new Vector3(0, 10.4f, -hd * 0.35f + k * hd * 0.8f);
                Model(t, "Sight/CrystalChandelier", ch, k * 18f, 1f, "Glow", warm, "Crystal", new Tint(new Color(0.85f, 0.95f, 1f), 0.4f));
                ChainFrom(t, new Vector3(ch.x, HotelWallH, ch.z), HotelWallH - ch.y - 1f);
                PointLight(t, ch - new Vector3(0, 1.2f, 0), new Color(1f, 0.85f, 0.65f), 16f, 1.3f);
            }
            PointLight(t, new Vector3(barX - 1.5f, 3.5f, barZ), new Color(1f, 0.7f, 0.45f), 10f, 1f);
            PointLight(t, new Vector3(deskX, 3.4f, deskZ + 2f), new Color(1f, 0.8f, 0.55f), 10f, 1f);
            for (float zz = -hd + 3f; zz < hd - 2f; zz += 6f)
                foreach (float s in new[] { -1f, 1f })
                    Model(t, "Street/WallLantern", new Vector3(s * (hw - 0.05f), 3.5f, zz), Quaternion.Euler(0, s * -90f, 0), Vector3.one * 1.3f, "Globe", warm);
        }
    }
}
