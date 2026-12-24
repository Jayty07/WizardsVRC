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
    /// The Saloon landmark (Dustwind's Dusty Lantern): a long two-storey timber hall, built new in a Western style but
    /// with every working part of the Crystal Tap (WizardsVRCSceneBuilder.Tavern.cs): the jukebox (here a player piano
    /// whose keys move while it plays, the screen on the back wall), the mug bell, seats you can sit in, the mirror you
    /// switch on yourself and the flickering fire (in a pot-belly stove).
    /// Built in its own frame: x across the front, z from the back wall (-) to the front doors (+), y up.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const float SaloonWallH = 9f, SaloonGalleryY = 4.6f, SaloonGalleryW = 3.4f, SaloonFloorY = 0.14f;

        /// <summary>The saloon's frame: its middle (on the floor), the way its doors face, its inside width and length.</summary>
        private static bool SaloonFrame(ZoneGrid g, ZoneLandmark l, out Vector3 c, out Vector3 front, out float W, out float D)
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
            // Leave a margin inside the block: the porch out front and a walkway round the sides.
            W = Mathf.Max(18f, across - 4f);
            D = Mathf.Max(24f, deep - 7f);
            return true;
        }

        /// <summary>An NPC painted inside a saloon's block stands behind the bar (the first in the middle, the rest along it).</summary>
        private static bool SaloonBarkeepSpot(ZoneGrid g, ZoneDefinition z, Vector2Int cell, out Vector3 pos, out Vector3 front)
        {
            pos = front = Vector3.zero;
            if (z.landmarks == null) return false;
            foreach (var l in z.landmarks)
            {
                if (l == null || l.kind != LandmarkKind.Saloon) continue;
                var fp = g.Footprint(l.Symbol);
                if (fp.width == 0 || !fp.Contains(cell)) continue;
                Vector3 c, f;
                float W, D;
                if (!SaloonFrame(g, l, out c, out f, out W, out D)) continue;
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
                float along = slot == 0 ? 0f : ((slot + 1) / 2) * 3f * (slot % 2 == 1 ? 1f : -1f);
                Vector3 local = new Vector3(-W / 2f + 1.2f, SaloonFloorY, SaloonBarZ(D) + along);
                pos = c + rot * local;
                front = rot * Vector3.right;
                return true;
            }
            return false;
        }

        /// <summary>The middle of the bar along the saloon's length.</summary>
        private static float SaloonBarZ(float D) { return D * 0.08f; }

        private static void SaloonLandmark(Transform root, ZoneGrid g, ZoneDefinition z, ZoneLandmark l, List<UdonSharpBehaviour> behaviours,
            Material gold, Material window)
        {
            Vector3 c, front;
            float W, D;
            if (!SaloonFrame(g, l, out c, out front, out W, out D)) return;
            string name = string.IsNullOrEmpty(l.label) ? "The Dusty Lantern Saloon" : l.label;
            Transform t = Child(root, "Saloon_" + l.symbol, c);
            t.localRotation = Quaternion.LookRotation(front);
            float hw = W / 2f, hd = D / 2f;
            var warm = new Tint(new Color(1f, 0.8f, 0.45f), 0.4f);
            var lit = new Tint(new Color(1f, 0.85f, 0.5f), 0.3f);

            var siding = PsxTexMat("SaloonSiding", new Color(0.72f, 0.55f, 0.38f), TileTexture(StreetTexDir + "/Clapboard.png"), 3f);
            var paint = PsxTexMat("SaloonPaint", new Color(0.86f, 0.62f, 0.32f), TileTexture(StreetTexDir + "/Clapboard.png"), 3f);
            var timber = TimberMat();
            var darkWood = PsxTexMat("SaloonDarkWood", new Color(0.34f, 0.2f, 0.12f), TileTexture(TerrainTexDir + "/WoodPlanks.png"), 1.6f);
            var planks = PsxTexMat("SaloonFloor", new Color(0.66f, 0.46f, 0.3f), TileTexture(TerrainTexDir + "/WoodPlanks.png"), 2.4f);
            var shingle = PsxTexMat("SaloonRoof", new Color(0.5f, 0.32f, 0.22f), TileTexture(StreetTexDir + "/Shingles.png"), 2.6f);
            var wallpaper = PsxTexMat("SaloonWallpaper", new Color(0.62f, 0.2f, 0.18f), TileTexture(StreetTexDir + "/Velvet.png"), 2f);

            // ---- floor, walls (door gap in the front), roof
            Block(t, "SaloonFloor", new Vector3(0, SaloonFloorY - 0.1f, 0), new Vector3(W, 0.2f, D), planks);
            const float th = 0.5f;
            const float doorW = 3.2f, doorH = 4.2f;
            Block(t, "BackWall", new Vector3(0, SaloonWallH / 2f, -hd - th / 2f), new Vector3(W + th * 2f, SaloonWallH, th), siding);
            foreach (float s in new[] { -1f, 1f })
                Block(t, "SideWall", new Vector3(s * (hw + th / 2f), SaloonWallH / 2f, 0), new Vector3(th, SaloonWallH, D + th * 2f), siding);
            float sideFront = (W - doorW) / 2f;
            foreach (float s in new[] { -1f, 1f })
                Block(t, "FrontWall", new Vector3(s * (doorW / 2f + sideFront / 2f), SaloonWallH / 2f, hd + th / 2f), new Vector3(sideFront + th, SaloonWallH, th), siding);
            Block(t, "DoorLintel", new Vector3(0, (doorH + SaloonWallH) / 2f, hd + th / 2f), new Vector3(doorW, SaloonWallH - doorH, th), siding);
            // Wallpaper inside (a little in from the walls), up to the gallery floor.
            Deco(t, PrimitiveType.Cube, "Wallpaper", new Vector3(0, SaloonGalleryY / 2f, -hd + 0.03f), new Vector3(W, SaloonGalleryY, 0.04f), wallpaper, Quaternion.identity, false);
            foreach (float s in new[] { -1f, 1f })
                Deco(t, PrimitiveType.Cube, "Wallpaper", new Vector3(s * (hw - 0.03f), SaloonGalleryY / 2f, 0), new Vector3(0.04f, SaloonGalleryY, D), wallpaper, Quaternion.identity, false);
            // Ceiling and a shingled gable roof over it (running front to back).
            Block(t, "Ceiling", new Vector3(0, SaloonWallH + 0.15f, 0), new Vector3(W + th * 2f, 0.3f, D + th * 2f), darkWood);
            float rise = W * 0.22f;
            float slope = Mathf.Atan2(rise, hw) * Mathf.Rad2Deg;
            float slab = Mathf.Sqrt(hw * hw + rise * rise) + 0.8f;
            foreach (float s in new[] { -1f, 1f })
                Deco(t, PrimitiveType.Cube, "RoofSlope", new Vector3(s * hw / 2f, SaloonWallH + 0.3f + rise / 2f, -0.45f), new Vector3(slab, 0.3f, D + 1.5f), shingle,
                    Quaternion.Euler(0, 0, -s * slope), false);
            var gable = new MeshBuilder();
            foreach (float gz in new[] { -hd - th, -hd })
                gable.Quad(new Vector3(-hw, SaloonWallH + 0.2f, gz), new Vector3(hw, SaloonWallH + 0.2f, gz), new Vector3(0, SaloonWallH + 0.2f + rise, gz), new Vector3(0, SaloonWallH + 0.2f + rise, gz),
                    gz < -hd - 0.1f ? Vector3.back : Vector3.forward);
            TavernMesh(t, "RoofGableBack", gable, siding, false);

            // ---- the false front: a tall painted board facade over the door wall with the saloon's name, a cornice,
            // a covered porch on posts, hitching posts and a water trough.
            float ffH = SaloonWallH + rise + 3f;
            float ffY = (ffH - SaloonWallH) / 4.6f;
            Model(t, "Sight/FalseFront", new Vector3(0, SaloonWallH - 0.1f, hd + th), Quaternion.identity, new Vector3((W + th * 2f) / 10f, ffY, 1f), "Wall", paint, "Trim", timber);
            var sign = WorldText(t, "SaloonSign", new Vector3(0, SaloonWallH + 2.6f * ffY, hd + th + 0.42f), Quaternion.Euler(0, 180f, 0),
                new Vector2(2200, 300), Mathf.Min(0.007f, W * 0.00033f), name.ToUpperInvariant(), 72);
            sign.color = new Color(1f, 0.92f, 0.62f);
            const float porchD = 3.6f;
            Deco(t, PrimitiveType.Cube, "PorchRoof", new Vector3(0, 4.6f, hd + th + porchD / 2f), new Vector3(W + th * 2f, 0.2f, porchD + 0.4f), shingle,
                Quaternion.Euler(8f, 0, 0), false);
            Block(t, "PorchDeck", new Vector3(0, 0.15f, hd + th + porchD / 2f), new Vector3(W + th * 2f, 0.3f, porchD), planks);
            int porchPosts = Mathf.Max(3, Mathf.RoundToInt(W / 4.5f) + 1);
            for (int i = 0; i < porchPosts; i++)
            {
                float x = i / (float)(porchPosts - 1) * (W - 0.6f) - (W - 0.6f) / 2f;
                if (Mathf.Abs(x) < doorW / 2f + 0.3f) continue;
                PostUnder(t, new Vector3(x, 0.3f, hd + th + porchD - 0.3f), 4f);
            }
            foreach (float s in new[] { -1f, 1f })
            {
                // Hitching rails out front.
                float hx = s * (hw * 0.55f);
                Model(t, "Sight/HitchRail", new Vector3(hx, 0, hd + th + porchD + 1.6f));
                SolidBox(t, "HitchRailBox", new Vector3(hx, 0.55f, hd + th + porchD + 1.6f), new Vector3(3.1f, 1.1f, 0.25f), Quaternion.identity);
            }
            Solid(Model(t, "Sight/Trough", new Vector3(hw * 0.55f, 0, hd + th + porchD + 3f)));
            // Batwing doors, swung a little open.
            foreach (float s in new[] { -1f, 1f })
                Model(t, "Sight/BatwingDoor", new Vector3(s * doorW / 2f, 2.0f, hd + th * 0.5f), Quaternion.Euler(0, s < 0f ? 28f : 152f, 0), new Vector3(doorW * 0.47f / 1.45f, 1f, 1f));
            // Front windows either side of the door, and up on the gallery level.
            foreach (float s in new[] { -1f, 1f })
                foreach (float y in new[] { 2.4f, 6.6f })
                {
                    float wx = s * (doorW / 2f + sideFront / 2f);
                    Model(t, "Room/Window", new Vector3(wx, y, hd + th), Quaternion.identity, new Vector3(1.7f, 1.08f, 1f), "Glass", lit);
                    Model(t, "Room/Window", new Vector3(wx, y, hd), Quaternion.Euler(0, 180f, 0), new Vector3(1.7f, 1.08f, 1f), "Glass", lit);
                }

            // ---- the long bar down the left side, with a brass foot rail, stools, mugs, the bell and bottle shelves
            float barZ = SaloonBarZ(D), barLen = Mathf.Min(D * 0.55f, 18f), barX = -hw + 2.6f;
            LongBar(t, new Vector3(barX, SaloonFloorY, barZ), barLen, 1f);
            var mugs = new List<GameObject>();
            int stools = Mathf.Max(4, Mathf.FloorToInt(barLen / 1.6f));
            for (int i = 0; i < stools; i++)
            {
                float zz = barZ - barLen / 2f + (i + 0.5f) / stools * barLen;
                MakeSeat(t, "BarStool", new Vector3(barX + 1.5f, SaloonFloorY, zz), Vector3.left, 0.78f, behaviours);
                if (i % 2 == 0) mugs.Add(MakeMug(t, new Vector3(barX + 0.2f, 1.29f + SaloonFloorY, zz + 0.3f)));
            }
            BackBar(t, new Vector3(-hw, SaloonFloorY, barZ), barLen, 1f);
            var bellGo = ServiceBell(t, new Vector3(barX, 1.29f + SaloonFloorY, barZ + barLen / 2f - 0.4f), 90f);
            var bellAudio = bellGo.AddComponent<AudioSource>();
            bellAudio.playOnAwake = false;
            bellAudio.spatialBlend = 1f;
            bellAudio.maxDistance = 25f;
            bellAudio.clip = UiClip("ui_health_powerup_01");
            var reset = UdonSharpUndo.AddComponent<MugReset>(bellGo);
            reset.mugs = mugs.ToArray();
            reset.bell = bellAudio;
            SetInteractText(reset, "Ring for fresh sarsaparilla");
            behaviours.Add(reset);

            // ---- the long mirror behind the bar (above the shelves), off until you switch it on
            var mirror = PictureCard();
            mirror.name = "Mirror";
            mirror.transform.SetParent(t, false);
            mirror.transform.localPosition = new Vector3(-hw + 0.12f, 3.75f, barZ);
            mirror.transform.localRotation = Quaternion.Euler(0, -90f, 0);
            mirror.transform.localScale = new Vector3(Mathf.Min(barLen, 10f), 1.6f, 1f);
            Model(t, "Room/PictureFrame", new Vector3(-hw + 0.08f, 3.75f, barZ), Quaternion.Euler(0, 90f, 0), new Vector3(Mathf.Min(barLen, 10f) / 6f, 1.6f / 3.375f, 0.4f), "Crystal", warm);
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
            var mirrorButton = MirrorGem(t, new Vector3(barX + 0.1f, 1.7f + SaloonFloorY, barZ - barLen / 2f + 0.4f));
            var mirrorToggle = UdonSharpUndo.AddComponent<LocalToggle>(mirrorButton);
            mirrorToggle.targets = new[] { mirror };
            SetInteractText(mirrorToggle, "Mirror on/off (just for you)");
            behaviours.Add(mirrorToggle);

            // ---- the stage at the back: low planks, footlights, a red curtain, the player piano and the jukebox
            float stageD = Mathf.Min(6.5f, D * 0.2f), stageW = W * 0.6f;
            Block(t, "Stage", new Vector3(0, 0.35f + SaloonFloorY, -hd + stageD / 2f), new Vector3(stageW, 0.7f, stageD), planks);
            Deco(t, PrimitiveType.Cube, "StageStep", new Vector3(0, 0.18f + SaloonFloorY, -hd + stageD + 0.4f), new Vector3(3f, 0.36f, 0.8f), planks, Quaternion.identity, false);
            Color red = new Color(0.78f, 0.14f, 0.2f);
            foreach (float s in new[] { -1f, 1f })
                Model(t, "Sight/StageCurtain", new Vector3(s * (stageW / 2f - 0.5f), 5.9f, -hd + 0.4f), Quaternion.Euler(0, s < 0f ? 0f : 180f, 0), new Vector3(1f, 0.9f, 1f), "Paint", red);
            int swags = Mathf.Max(1, Mathf.RoundToInt(stageW / 3f));
            for (int k = 0; k < swags; k++)
                Model(t, "Sight/StageValance", new Vector3(((k + 0.5f) / swags - 0.5f) * stageW, 5.6f, -hd + 0.45f), Quaternion.identity, new Vector3(stageW / swags / 3f, 1f, 1f), "Paint", red);
            for (int k = 0; k < 6; k++)
                Model(t, "Sight/Footlight", new Vector3((k + 0.5f) / 6f * stageW - stageW / 2f, 0.7f + SaloonFloorY, -hd + stageD - 0.25f), 0f, 1f, "Glow", warm);
            PointLight(t, new Vector3(0, 4f, -hd + stageD + 1.5f), new Color(1f, 0.8f, 0.55f), 12f, 1.4f);
            // The player piano, its keys moving while the jukebox plays.
            Vector3 piano = new Vector3(-stageW / 2f + 2.2f, 0.7f + SaloonFloorY, -hd + 1.2f);
            Solid(Model(t, "Sight/Piano", piano - new Vector3(0, 0, 0.45f)), 0.98f);
            var keys = new List<Transform>();
            for (int k = 0; k < 14; k++)
            {
                float x = (k + 0.5f) / 14f * 2.2f - 1.1f;
                var key = Loose(Model(t, "Sight/PianoKey" + (k % 3 == 1 ? 1 : 0), piano + new Vector3(x, 1.045f, 0.22f)), "PianoKey");
                keys.Add(key.transform);
            }
            MakeSeat(t, "PianoBench", piano + new Vector3(0, 0, 1.5f) - new Vector3(0, 0.7f, 0) + new Vector3(0, 0.7f, 0), Vector3.back, 0.6f, behaviours);
            var centre = Child(t, "JukeboxCentre", new Vector3(0, SaloonFloorY, 0));
            var jukebox = BuildJukeboxAt(t, centre, new Vector3(0.8f, 6.6f, -hd + 0.15f), Quaternion.Euler(0, 180f, 0), new Vector3(0, 3f, -hd + 1.5f),
                new Vector3(0, 4.6f, -hd + 0.9f), new Vector3(stageW / 2f + 1.2f, SaloonFloorY, -hd + stageD + 1.2f), Quaternion.Euler(0, 180f, 0), 0f,
                new Vector2(hw + 0.4f, hd + 0.4f), SaloonWallH + rise, "Saloon Piano", behaviours);
            jukebox.pianoKeys = keys.ToArray();

            // ---- checker tables with stools across the floor
            int rows = Mathf.Max(2, Mathf.FloorToInt((D - stageD - 8f) / 5.5f));
            for (int r = 0; r < rows; r++)
                for (int col = 0; col < 2; col++)
                {
                    float x = col == 0 ? hw * 0.05f : hw * 0.55f;
                    float zz = -hd + stageD + 4f + r * 5.5f;
                    if (zz > hd - 4f) continue;
                    Vector3 tp = new Vector3(x, SaloonFloorY, zz);
                    Solid(Model(t, "Sight/CheckerTable", tp));
                    foreach (var d in new[] { Vector3.forward, Vector3.back, Vector3.left, Vector3.right })
                        MakeSeat(t, "TableStool", tp + d * 1.4f, -d, 0.62f, behaviours);
                    mugs.Add(MakeMug(t, tp + new Vector3(0.68f, 1.05f, 0.68f)));
                }
            reset.mugs = mugs.ToArray();

            // ---- the pot-belly stove (front right) with the flickering fire and log seats round it
            Vector3 stove = new Vector3(-hw * 0.35f, SaloonFloorY, hd - 5.5f);
            // (A boar of black iron: its mouth is the stove's door.)
            Model(t, "Sight/Stove", stove);
            TrunkCollider(t, stove, 0.75f, 2f);
            int pipes = Mathf.RoundToInt(SaloonWallH - 2.1f);
            for (int k = 0; k < pipes; k++)
                Model(t, "Sight/StovePipe", stove + new Vector3(0, 2.05f + k * (SaloonWallH - 2.05f) / pipes, 0), Quaternion.Euler(0, k * 50f, 0), new Vector3(1f, (SaloonWallH - 2.05f) / pipes, 1f));
            PointLight(t, stove + new Vector3(0, 1.2f, 0), new Color(1f, 0.55f, 0.2f), 10f, 1.6f);
            Light stoveLight = t.GetChild(t.childCount - 1).GetComponent<Light>();
            stoveLight.gameObject.name = "HearthLight";
            var fire = HearthFire(t, stove + new Vector3(0, 0.55f, 0.55f), Vector3.right, Quaternion.LookRotation(Vector3.forward), stoveLight);
            fire.transform.localScale = Vector3.one * 0.45f;
            behaviours.Add(fire);
            foreach (float a in new[] { 150f, 200f, 250f })
            {
                Vector3 d = Quaternion.Euler(0, a, 0) * Vector3.forward;
                MakeSeat(t, "LogSeat", stove + d * 2.6f, -d, 0.5f, behaviours, true);
            }

            // ---- the galleries upstairs along both side walls (the back wall is the stage's, with the screen), with rails,
            // benches looking down on the stage, and a staircase up to the right-hand one
            var gfloor = PsxTexMat("SaloonGallery", new Color(0.6f, 0.42f, 0.28f), TileTexture(TerrainTexDir + "/WoodPlanks.png"), 2.4f);
            float gw = SaloonGalleryW;
            foreach (float s in new[] { -1f, 1f })
                Block(t, "GallerySide", new Vector3(s * (hw - gw / 2f), SaloonGalleryY, -hd + gw + (D - gw - 9f) / 2f), new Vector3(gw, 0.3f, D - gw - 9f), gfloor);
            // Railings (solid, so nobody walks off) and posts down to the floor.
            float sideLen = D - gw - 9f, sideMid = -hd + gw + sideLen / 2f;
            foreach (float s in new[] { -1f, 1f })
            {
                RailRun(t, new Vector3(s * (hw - gw), SaloonGalleryY + 0.15f, sideMid - sideLen / 2f), new Vector3(s * (hw - gw), SaloonGalleryY + 0.15f, sideMid + sideLen / 2f), true);
                RailRun(t, new Vector3(s * (hw - gw), SaloonGalleryY + 0.15f, -hd + gw), new Vector3(s * hw, SaloonGalleryY + 0.15f, -hd + gw), true);
                // The right-hand gallery's end is open: the stairs come up there.
                if (s < 0f) RailRun(t, new Vector3(s * (hw - gw), SaloonGalleryY + 0.15f, sideMid + sideLen / 2f), new Vector3(s * hw, SaloonGalleryY + 0.15f, sideMid + sideLen / 2f), true);
                for (float zz = -hd + gw; zz <= sideMid + sideLen / 2f + 0.01f; zz += 4f)
                    PostUnder(t, new Vector3(s * (hw - gw), SaloonFloorY, zz), SaloonGalleryY - SaloonFloorY - 0.15f);
            }
            // Benches along the gallery rails, facing the stage.
            foreach (float s in new[] { -1f, 1f })
                for (float zz = -hd + gw + 2f; zz < sideMid + sideLen / 2f - 1f; zz += 3f)
                    MakeSeat(t, "GalleryBench", new Vector3(s * (hw - gw / 2f), SaloonGalleryY + 0.15f, zz), new Vector3(-s, 0, -0.6f).normalized, 0.5f, behaviours);
            // The staircase: a ramp you walk up (steps drawn on it), from the floor by the front up to the right gallery.
            float stairZ0 = sideMid + sideLen / 2f;
            float stairLen = Mathf.Min(7.5f, hd - 0.8f - stairZ0);
            float stairAngle = Mathf.Atan2(SaloonGalleryY, stairLen) * Mathf.Rad2Deg;
            Vector3 rampMid = new Vector3(hw - gw / 2f, SaloonGalleryY / 2f, stairZ0 + stairLen / 2f);
            Block(t, "StairRamp", rampMid, new Vector3(gw - 0.4f, 0.2f, Mathf.Sqrt(stairLen * stairLen + SaloonGalleryY * SaloonGalleryY)), planks, Quaternion.Euler(stairAngle, 0, 0));
            int steps = 14;
            for (int k = 0; k < steps; k++)
            {
                float f = (k + 0.5f) / steps;
                Deco(t, PrimitiveType.Cube, "Step", new Vector3(hw - gw / 2f, f * SaloonGalleryY + 0.1f, stairZ0 + stairLen * (1f - f)), new Vector3(gw - 0.4f, 0.06f, stairLen / steps * 0.6f),
                    timber, Quaternion.identity, false);
            }
            StairRailing(t, new Vector3(hw - gw + 0.1f, 0.1f, stairZ0 + stairLen), new Vector3(hw - gw + 0.1f, SaloonGalleryY + 0.1f, stairZ0), timber);

            // ---- wagon-wheel chandeliers and oil lamps on the posts
            for (int k = 0; k < 3; k++)
            {
                float zz = -hd + stageD + 3f + k * (D - stageD - 6f) / 2f;
                Vector3 cc = new Vector3(hw * 0.25f, 7.2f, zz);
                Model(t, "Sight/WheelChandelier", cc, k * 20f, 1f, "Glow", warm);
                ChainFrom(t, new Vector3(cc.x, SaloonWallH, cc.z), SaloonWallH - 7.2f - 1.2f);
                PointLight(t, cc - new Vector3(0, 0.6f, 0), new Color(1f, 0.82f, 0.6f), 14f, 1.2f);
            }
            for (float zz = -hd + gw + 4f; zz < hd - 2f; zz += 8f)
                foreach (float s in new[] { -1f, 1f })
                    Model(t, "Street/WallLantern", new Vector3(s * (hw - 0.05f), 3.3f, zz), Quaternion.Euler(0, s > 0f ? -90f : 90f, 0), Vector3.one * 1.3f, "Globe", warm);
            if (gold != null) Shape(t, "StageStar", Fx("Crest"), new Vector3(0, 6.1f, -hd + 0.6f), Vector3.one * 1.3f, gold, false, Quaternion.identity);
        }

        // ------------------------------------------------------------ what saloons and hotels share

        /// <summary>A bar 'len' long along z, centred on 'at' (the floor), its drinkers' side to +x (or -x); its top is 1.29 up.</summary>
        private static void LongBar(Transform t, Vector3 at, float len, float drinkers)
        {
            int n = Mathf.Max(1, Mathf.RoundToInt(len / 2f));
            Quaternion rot = Quaternion.Euler(0, 90f * drinkers, 0);
            for (int k = 0; k < n; k++)
                Model(t, "Sight/BarFront", at + new Vector3(0, 0, ((k + 0.5f) / n - 0.5f) * len), rot, new Vector3(len / n / 2f, 1f, 1f));
            SolidBox(t, "BarBox", at + new Vector3(0, 0.64f, 0), new Vector3(1.05f, 1.28f, len), Quaternion.identity);
        }

        /// <summary>The shelves of bottles behind a bar: 'at' the wall's foot, facing +x (or -x).</summary>
        private static void BackBar(Transform t, Vector3 at, float len, float facing)
        {
            int n = Mathf.Max(1, Mathf.RoundToInt(len / 3f));
            for (int k = 0; k < n; k++)
                Model(t, "Sight/BarBack", at + new Vector3(0, 0, ((k + 0.5f) / n - 0.5f) * len), Quaternion.Euler(0, 90f * facing, 0), new Vector3(len / n / 3f, 1f, 1f));
        }

        /// <summary>A gallery's railing from a to b (its foot), two metres at a time; solid: nobody walks off.</summary>
        private static void RailRun(Transform t, Vector3 a, Vector3 b, bool solid)
        {
            Vector3 d = b - a;
            float len = d.magnitude;
            int n = Mathf.Max(1, Mathf.RoundToInt(len / 2f));
            Quaternion rot = Quaternion.LookRotation(Vector3.Cross(d.normalized, Vector3.up));
            for (int k = 0; k < n; k++)
                Model(t, "Sight/RailSection", a + d * ((k + 0.5f) / n), rot, new Vector3(len / n / 2f, 1f, 1f));
            if (solid) SolidBox(t, "RailBox", a + d / 2f + new Vector3(0, 0.6f, 0), new Vector3(len, 1.2f, 0.14f), rot);
        }

        /// <summary>A carved post under a gallery, 'h' tall.</summary>
        private static void PostUnder(Transform t, Vector3 at, float h)
        {
            Model(t, "Sight/GalleryPost", at, Quaternion.identity, new Vector3(1f, h / 5f, 1f));
            TrunkCollider(t, at, 0.16f, h);
        }

        /// <summary>A sloping handrail on balusters beside a flight of stairs, from its foot to its head, and a wall to lean on.</summary>
        private static void StairRailing(Transform t, Vector3 foot, Vector3 head, Material rail)
        {
            Vector3 d = head - foot;
            Quaternion along = Quaternion.LookRotation(d);
            Hewn(t, "StairRail", foot + d / 2f + new Vector3(0, 0.98f, 0), new Vector3(0.12f, 0.1f, d.magnitude + 0.1f), rail, along, false);
            int n = Mathf.Max(2, Mathf.RoundToInt(d.magnitude / 0.55f));
            for (int k = 0; k <= n; k++) Model(t, "Room/Baluster", foot + d * (k / (float)n));
            SolidBox(t, "StairRailBox", foot + d / 2f + new Vector3(0, 0.55f, 0), new Vector3(0.12f, 0.95f, d.magnitude), along);
        }

    }
}
