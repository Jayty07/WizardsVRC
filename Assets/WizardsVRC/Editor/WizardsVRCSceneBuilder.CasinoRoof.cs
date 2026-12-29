using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;
using VRC.Udon;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Rooftop fights (a zone encounter with Arena = Rooftop): World 3's finale, Marshal Brannoch on the roof of the Golden
    /// Seam Casino, the very top of Bigdig. The casino is indoors all the way, and so is its roof garden: a glasshouse 31 m high
    /// stands over it, the whole city outside its windows (its own sky: CaveSky's view from the top).
    /// The encounter's ring, inside the casino dungeon's high-roller vault, becomes a brass cage lift up. On the roof: a
    /// deck of black lacquer ringed by a parapet of lights, a roulette wheel's pockets let into it round the duel ring; behind
    /// the ring the high rollers' penthouse and the great peacock in neon on top of it; a bottle of champagne for a water
    /// tank, searchlights raking the cavern roof through the glass, the building dropping away in tiers below the edge. The boss waits
    /// across the ring and has its say as you arrive (its Intro Lines); step into the ring to fight. Win and the lift takes
    /// you back down to the vault (the lever and the Mother Lode are there); lose and you wake at the dungeon's start.
    /// The roof is its own area far from everything, and counts as inside the dungeon for the party.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static readonly Vector3 RoofOrigin = new Vector3(0f, 2600f, -3600f);
        private static int _roofCount;
        private const float RoofHalf = 26f;

        private static void BuildRooftopFight(Transform zoneRoot, ZoneGrid g, ZoneDefinition z, ZoneEncounter e, Transform systems, CardDatabase cardDb,
            ItemDatabase itemDb, PlayerState playerState, QuestManager qm, List<BattleClient> encounters, WorldBuild wb, HubMark at = null)
        {
            var cells = g.Find(e.Symbol);
            if (at == null && cells.Count == 0 || e.roster == null || e.roster.Count == 0) return;
            int index = _roofCount++;
            int boss = e.roster[0];
            string bossName = MonsterLabel(boss);
            Vector3 liftAt = at != null ? at.pos : g.Local(cells[0]);

            // ---- the lift in the vault
            Vector3 toMiddle = new Vector3(-liftAt.x, 0f, -liftAt.z);
            Vector3 face = at != null ? at.Forward : toMiddle.sqrMagnitude > 0.01f ? toMiddle.normalized : Vector3.forward;
            object[] wear = CasinoWear(z);
            var lift = Child(zoneRoot, "RoofLift", liftAt);
            lift.localRotation = Quaternion.LookRotation(face);
            Model(lift, "Casino/Cage", new Vector3(0, 0.02f, 0), 0f, 1f, wear);
            var hit = lift.gameObject.AddComponent<BoxCollider>();
            hit.isTrigger = false;
            hit.center = new Vector3(0, 1.6f, 0);
            hit.size = new Vector3(3f, 3.2f, 3f);
            var liftSign = WorldText(lift, "LiftSign", new Vector3(0, 6.6f, 0.6f), Quaternion.identity, new Vector2(1200, 220), 0.0042f, "Roof Lift\n(click to go up to " + bossName + ")", 44);
            liftSign.color = new Color(1f, 0.85f, 0.4f);
            DressSign(liftSign, 1100f, 200f);
            Transform vaultReturn = Child(zoneRoot, "RoofLiftReturn", liftAt + face * 3.2f + new Vector3(0, 0.1f, 0));
            vaultReturn.localRotation = Quaternion.LookRotation(face);

            // ---- the roof, far away
            var root = new GameObject("CasinoRoof_" + z.zoneKey).transform;
            root.position = RoofOrigin + new Vector3(index * 400f, 0f, 0f);
            AmbientBed(root, AmbientFor(z), 0.12f);          // (the floor below, a long way down the lift)
            Transform arrival = Child(root, "RoofArrival", new Vector3(0, 0.1f, -RoofHalf + 5f));
            arrival.localRotation = Quaternion.identity;   // facing the ring and the tower (+Z)
            RoofDeck(root, wear);

            var up = UdonSharpUndo.AddComponent<TeleportHelper>(lift.gameObject);
            up.defaultTarget = arrival;
            UdonBehaviour upBacking = UdonSharpEditorUtility.GetBackingUdonBehaviour(up);
            if (upBacking != null) upBacking.interactText = "Up to the roof";
            wb.behaviours.Add(up);

            // The lift back down, at the deck's south-west corner.
            var down = Child(root, "RoofLiftDown", new Vector3(-RoofHalf + 4f, 0f, -RoofHalf + 4f));
            down.localRotation = Quaternion.LookRotation(new Vector3(1f, 0f, 1f));
            Model(down, "Casino/Cage", new Vector3(0, 0.02f, 0), 0f, 1f, wear);
            var downHit = down.gameObject.AddComponent<BoxCollider>();
            downHit.center = new Vector3(0, 1.5f, 0);
            downHit.size = new Vector3(2.6f, 3f, 2.6f);
            var back = UdonSharpUndo.AddComponent<TeleportHelper>(down.gameObject);
            back.defaultTarget = vaultReturn;
            UdonBehaviour backBacking = UdonSharpEditorUtility.GetBackingUdonBehaviour(back);
            if (backBacking != null) backBacking.interactText = "Back down to the vault";
            wb.behaviours.Add(back);
            var downSign = WorldText(down, "LiftSign", new Vector3(0, 6.6f, 0), Quaternion.identity, new Vector2(1000, 160), 0.004f, "Lift down to the vault", 44);
            downSign.color = new Color(1f, 0.85f, 0.4f);
            DressSign(downSign, 900f, 150f);

            wb.GuideArea(new Bounds(root.position + new Vector3(0f, 20f, 0f), new Vector3(RoofHalf * 2f + 20f, 60f, RoofHalf * 2f + 20f)),
                lift, "Roof Lift", down, "Lift down to the vault", wb.areaHere);

            // ---- the fight in the ring at the middle of the deck
            string name = z.zoneKey + "_Roof" + index;
            var client = MakeEncounter(systems, name, cardDb, itemDb, playerState, arrival, e.roster.ToArray(), false, encounters);
            var m = client.manager;
            m.scaleRosterWithParty = true;
            m.queueSeconds = 6;
            Transform spot = Child(root, "RoofRing", new Vector3(0, 0.05f, 2f));
            m.ringSpots = new[] { spot };
            wb.MeetsMonster(boss, spot);
            client.questManager = qm;
            BuildEncounter(root, spot.localPosition, name, client, 0);
            client.encounterRoot = root.Find("Encounter" + name);
            client.hubReturn = arrival;
            client.victoryReturn = vaultReturn;
            client.defeatReturn = _dungeonInnerStart != null ? _dungeonInnerStart : _dungeonStart != null ? _dungeonStart : vaultReturn;
            client.padTitle = bossName + "\nStep into the ring to fight";
            var zone = Child(root, "RoofZone", spot.localPosition + new Vector3(0, 1.5f, 0));
            var box = zone.gameObject.AddComponent<BoxCollider>();
            box.isTrigger = true;
            box.size = new Vector3(DuelCircleRadius * 1.6f, 3f, DuelCircleRadius * 1.6f);
            var pad = UdonSharpUndo.AddComponent<BattleQueuePad>(zone.gameObject);
            pad.client = client;
            pad.keepQueued = true;
            pad.zoneRadius = DuelCircleRadius * 1.1f;
            wb.behaviours.Add(pad);

            // The boss waiting across the ring, with the city behind it, and what it says as you arrive.
            var floor = UdonSharpUndo.AddComponent<TowerFloor>(spot.gameObject);
            floor.client = client;
            floor.centre = spot;
            floor.radius = RoofHalf + 2f;
            floor.speaker = bossName;
            var lines = new List<string>();
            if (e.introLines != null) foreach (var l in e.introLines) if (!string.IsNullOrEmpty(l)) lines.Add(l);
            if (lines.Count == 0) lines.Add("So you made it to the top. Look around you, wizard: there's nowhere higher to fall from.");
            floor.line = StripSpeaker(lines[0]);
            floor.floorTitle = "";
            floor.isTop = true;
            floor.towerName = "The Golden Seam's roof garden";
            floor.clearBits = 0;
            floor.clearShards = 5;
            var lurk = Child(root, "Lurking", new Vector3(0, 0.1f, 2f + DuelCircleRadius + 4f));
            lurk.localRotation = Quaternion.LookRotation(Vector3.back);
            floor.idleBody = MonsterBody(lurk, cardDb, boss, "LurkingBody");
            TowerDialog(spot, floor, cardDb.MonsterSchool(boss));
            var shots = new[]
            {
                Shot(root, "Shot_Wide", new Vector3(-6f, 4.5f, -RoofHalf + 3f), new Vector3(0, 6f, RoofHalf)),
                Shot(root, "Shot_Boss", new Vector3(3f, 2.4f, 2f + DuelCircleRadius - 2f), lurk.localPosition + new Vector3(0, 1.8f, 0)),
            };
            var cs = MakeCutscene(wb.cutsceneParent, name + "_Greeting", bossName, lines.ToArray(), "roof_" + e.key.ToLowerInvariant(), shots);
            cs.cutsceneId = name + "_Greeting";
            SpeakerLines(cs, bossName, shots, wb);
            if (cs.stances == null || cs.stances.Length != cs.lines.Length)
            {
                cs.stances = new int[cs.lines.Length];
                for (int i = 0; i < cs.stances.Length; i++) cs.stances[i] = Cutscene.STANCE_HOSTILE;
            }
            floor.cutscene = cs;
            floor.cutscenePlayer = qm != null ? qm.cutscenePlayer : null;
            wb.behaviours.Add(cs);
            client.towerFloor = floor;
            wb.behaviours.Add(floor);

            // ---- its own area (and its own sky: the view from the top of the city), inside the dungeon for the party
            wb.cullRoots.Add(root.gameObject);
            var roofBox = new Bounds(root.position + new Vector3(0, 30f, 0), new Vector3(RoofHalf * 2f + 120f, 160f, RoofHalf * 2f + 120f));
            wb.cullBounds.Add(roofBox);
            wb.MusicArea(z, roofBox, "The Golden Seam's roof garden", true);
            if (_dungeonSigil != null)
            {
                _dungeonSigil.extraMin = roofBox.min;
                _dungeonSigil.extraMax = roofBox.max;
            }
            wb.skyAreas.Add(new SkyArea
            {
                key = z.zoneKey + "_Roof", zone = z, root = root.gameObject, world = z.world, radius = RoofHalf,
                overlook = true, hasEye = true, eye = zoneRoot.TransformPoint(liftAt) + new Vector3(0, 70f, 0),
            });
            root.gameObject.SetActive(false);
            Debug.Log("[WizardsVRC World] " + z.displayName + ": " + bossName + " fought in the casino's roof garden (the lift is at " + liftAt.x.ToString("0") + ", " + liftAt.z.ToString("0") + ").");
        }

        /// <summary>
        /// The casino's roof (Models/Casino): the deck and the pockets of a roulette wheel round the duel ring, the parapet
        /// (and an unseen wall over it: nobody falls off the top of Bigdig), the penthouse behind the ring with the great
        /// peacock on it, and what the high rollers keep up here; over all of it a glasshouse, chandeliers in its vault; below the
        /// edge the building falls away in three tiers, lit.
        /// Nothing else is near: past it, there's the sky's city.
        /// </summary>
        private static void RoofDeck(Transform root, object[] wear)
        {
            const float h = RoofHalf;
            Transform holder = Child(root, "Roof", Vector3.zero), fx = Child(root, "RoofFx", Vector3.zero);
            _lampsHere = new LampPlace { root = root, g = null, gloom = new Color(0.6f, 0.54f, 0.66f) };
            _lampPlaces.Add(_lampsHere);
            SolidBox(holder, "RoofFloor", new Vector3(0, -0.5f, 0), new Vector3(h * 2f + 1.2f, 1f, h * 2f + 1.2f), Quaternion.identity);
            const int across = 6;
            float tile = h * 2f / across, wide = tile / 8f;
            for (int y = 0; y < across; y++)
                for (int x = 0; x < across; x++)
                    Model(holder, "Casino/Plate", new Vector3(-h + tile * (x + 0.5f), -0.01f, -h + tile * (y + 0.5f)), Quaternion.Euler(0, 90f * ((x * 3 + y) % 4), 0), new Vector3(wide, 1f, wide), wear);
            Model(holder, "Casino/Inlay", new Vector3(0, 0.016f, 2f), 0f, 1f, wear);          // (over the plates' gilt lines, not level with them)
            for (int k = 0; k < 12; k++) Lamp(holder, new Vector3(0, 1.1f, 2f) + Quaternion.Euler(0, 30f * k, 0) * Vector3.forward * 11.2f, CasinoGold, 1.3f, 7f, false);

            for (int side = 0; side < 4; side++)
            {
                Quaternion rot = Quaternion.Euler(0, side * 90f, 0);
                for (int k = 0; k < across; k++)
                {
                    Vector3 at = rot * new Vector3(-h + tile * (k + 0.5f), 0f, h);
                    Model(holder, "Casino/Rail", at, rot, new Vector3(wide, 1f, 1f), wear);
                    Lamp(holder, at - rot * Vector3.forward * 1.6f + new Vector3(0, 2f, 0), k % 2 == 0 ? CasinoGold : CasinoPink, 1.8f, 9f, false);
                }
                Vector3 corner = rot * new Vector3(h, 0f, h);
                Model(holder, "Casino/Corner", corner, rot, Vector3.one, wear);
                Lamp(holder, corner * 0.92f + new Vector3(0, 3f, 0), CasinoGold, 2.6f, 13f);
                SolidBox(holder, "Parapet", rot * new Vector3(0, 0.7f, h), new Vector3(h * 2f + 1f, 1.4f, 0.8f), rot);
                var wall = Child(root, "EdgeWall", rot * new Vector3(0, 4f, h));
                wall.localRotation = rot;
                wall.gameObject.AddComponent<BoxCollider>().size = new Vector3(h * 2f + 2f, 8f, 1f);
            }

            // Over it all, the glasshouse: two sides of tall windows that lean in to a ridge 31 m up, and the two ends (the one you
            // come in by with the peacock's tail in coloured glass; the one behind the penthouse clear, so the bird stands out).
            Model(holder, "Casino/GlassEnd1", new Vector3(0, 0, h), Quaternion.identity, Vector3.one, wear);
            Model(holder, "Casino/GlassEnd0", new Vector3(0, 0, -h), Quaternion.Euler(0, 180f, 0), Vector3.one, wear);
            for (int k = 0; k < across; k++)
            {
                float along = -h + tile * (k + 0.5f);
                foreach (float turn in new[] { 90f, 270f })
                    Model(holder, "Casino/GlassSide" + k % 2, Quaternion.Euler(0, turn, 0) * new Vector3(along, 0f, h), Quaternion.Euler(0, turn, 0), Vector3.one, wear);
                Model(holder, "Casino/GlassRidge", new Vector3(0, 31f, along), Quaternion.Euler(0, 90f, 0), Vector3.one, wear);
            }
            foreach (float x in new[] { -14f, 14f })
                foreach (float z in new[] { -9f, 9.5f })
                {
                    Model(holder, "Casino/Chandelier0", new Vector3(x, 15f, z), Quaternion.Euler(0, x * 3f + z * 7f, 0), Vector3.one * 1.5f, wear);
                    Model(holder, "Casino/Chain", new Vector3(x, 21.9f, z), Quaternion.identity, new Vector3(1f, 0.78f, 1f), wear);
                    Lamp(holder, new Vector3(x, 16.5f, z), CasinoGold, 2.8f, 22f, false);
                }
            foreach (float z in new[] { -17f, 0f }) Lamp(holder, new Vector3(0, 25f, z), CasinoGold, 1.8f, 20f, false);

            // Behind the ring: the penthouse, its doors toward it, and the bird on its roof.
            Quaternion back = Quaternion.Euler(0, 180f, 0);
            Vector3 house = new Vector3(0, 0, 18.7f);
            Model(holder, "Casino/Penthouse", house, back, Vector3.one, wear);
            SolidBox(holder, "Penthouse", house + new Vector3(0, 4.5f, 3.5f), new Vector3(26.4f, 9f, 7f), Quaternion.identity);
            SolidBox(holder, "PenthouseSteps", house + new Vector3(0, 0.26f, -0.9f), new Vector3(8f, 0.52f, 1.9f), Quaternion.identity);
            Model(holder, "Casino/Bird", house + new Vector3(0, 9.6f, 3.6f), back, Vector3.one * 0.66f, wear);
            foreach (float x in new[] { -9.1f, 0f, 9.1f }) Lamp(holder, house + new Vector3(x, 4.4f, -2.6f), CasinoGold, 2.4f, 13f, false);
            foreach (float x in new[] { -3f, 3f }) Lamp(holder, house + new Vector3(x, 8.4f, -3f), CasinoPink, 1.8f, 10f, false);
            for (int k = 0; k < 7; k++)
            {
                Vector3 o = Quaternion.Euler(0, 0, -75f + 25f * k) * Vector3.up * 10.6f;
                Lamp(holder, house + new Vector3(o.x, 10.6f + o.y, 0.4f), k % 2 == 0 ? CasinoTeal : CasinoPink, 2.4f, 10f, false);
            }
            Lamp(holder, house + new Vector3(0, 13.5f, -1.6f), CasinoGold, 2.6f, 11f, false);
            var name = WorldText(root, "CasinoName", house + new Vector3(0, 8f, -1.36f), Quaternion.identity, new Vector2(3200, 640), 0.0025f, "THE GOLDEN SEAM", 270);
            name.color = new Color(1f, 0.82f, 0.3f);
            PointLight(root, new Vector3(0, 7f, 2f), new Color(1f, 0.7f, 0.6f), 34f, 1.2f);       // (for the people up here: scenery has its lamps)

            // Searchlights on the corners of the deck, raking the cavern roof.
            for (int k = 0; k < 4; k++)
            {
                if (k == 0) continue;           // (the lift's corner)
                float sx = k % 2 == 0 ? -1f : 1f, sz = k < 2 ? -1f : 1f;
                Vector3 at = new Vector3(sx * (h - 2.4f), 0f, sz * (h - 2.4f));
                SolidPost(holder, "Searchlight", at, 0.95f, 1.6f);
                CasinoSearchlight(holder, root, at, (Vector3.up * 2.4f + new Vector3(sx, 0, sz) * 0.8f).normalized, 80f, wear);
            }

            // What the high rollers keep up here.
            Vector3 tank = new Vector3(h - 6.5f, 0, -h + 9.5f);
            Model(holder, "Casino/Bottle", tank, 200f, 1f, wear);
            SolidPost(holder, "ChampagneTank", tank, 2.2f, 3.4f);
            Lamp(holder, tank + new Vector3(-2f, 5.2f, 2f), CasinoTeal, 2f, 9f, false);
            Vector3 jackpot = new Vector3(-h + 6f, 0, h - 9.5f);
            Solid(Model(holder, "Casino/Jackpot", jackpot, 140f, 1f, wear), 0.8f);
            Lamp(holder, jackpot + new Vector3(1.8f, 3.6f, -2.2f), CasinoGold, 2.4f, 10f, false);
            Vector3 dice = new Vector3(h - 6f, 0, h - 9.5f);
            Solid(Model(holder, "Casino/Dice", dice, 215f, 1f, wear), 0.8f);
            Lamp(holder, dice + new Vector3(-2f, 3.4f, -2f), CasinoGold, 1.8f, 9f, false);
            foreach (var at in new[] { new Vector3(-h + 5f, 0, -5f), new Vector3(h - 4.5f, 0, 3f) })
            {
                Model(holder, "Casino/Booth", at, at.x * 3f, 1f, wear);
                SolidPost(holder, "Booth", at, 2f, 0.2f);
                Lamp(holder, at + new Vector3(0, 3.2f, 2.4f), CasinoGold, 1.6f, 9f, false);
            }
            for (int k = 0; k < 4; k++)
            {
                Vector3 at = new Vector3(k < 2 ? -h + 2.6f : h - 2.6f, 0, new[] { 3f, 10.5f, -9f, 10.5f }[k]);
                Quaternion turn = Quaternion.Euler(0, k < 2 ? 90f : -90f, 0);
                Solid(Model(holder, "Casino/Vent", at, turn, Vector3.one, wear), 0.8f);
                StreetFx(fx, new StreetFxSpec
                {
                    name = "RoofSteam", mat = ArtFxPuff(), box = Vector3.one * 0.2f, rate = 3f, life0 = 1.6f, life1 = 2.8f, size = new Vector2(0.4f, 0.7f),
                    vel = turn * new Vector3(0f, 0.9f, 1.1f), jitter = new Vector3(0.15f, 0.15f, 0.15f), grow = 3f, spin = 40f, alpha = 0.45f, c0 = new Color(0.9f, 0.86f, 0.9f), c1 = Color.white,
                }, at + turn * new Vector3(0, 1.8f, 1.1f));
            }
            for (int k = 0; k < 5; k++)
            {
                Vector3 at = new Vector3(-14f + 7f * k, 0, -h + 1.9f);
                if (Mathf.Abs(at.x) < 1f) continue;       // (where you step out)
                Solid(Model(holder, "Casino/Goods" + new[] { 3, 2, 0, 1, 3 }[k], at, 0f, 1f, wear), 0.8f);
            }
            StreetFx(fx, new StreetFxSpec
            {
                name = "RoofGoldLeaf", mat = ArtFxGlow(), box = new Vector3(h * 2f, 1f, h * 2f), rate = 9f, life0 = 8f, life1 = 12f, size = new Vector2(0.05f, 0.13f),
                vel = new Vector3(0.3f, -0.9f, 0f), jitter = new Vector3(0.25f, 0.1f, 0.25f), noise = 0.4f, c0 = CasinoGold, c1 = Color.white,
            }, new Vector3(0, 11f, 0));
            _lampsHere = null;
        }
    }
}
