using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// A later world's town laid out on paper (its zone's Hub Paper) instead of built from its map: what every one of them needs
    /// whatever it looks like. It stands at its zone's height, the portal room's arch leads to it and an arch leads home, its
    /// tunnels lead to its world's streets, its people, quest things, practice ring, duelling circles and orbs are where its paper
    /// says, and the systems that look after areas (culling, music, the sky, the guide, the map) know it. The place itself, and
    /// everything there is to do in it, is its own builder's: HubArchrock.cs for World 2, HubBigdig.cs for World 3.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>What a town's own builder tells the rest of the game about it.</summary>
        private sealed class PaperTown
        {
            /// <summary>Where the arch home stands (it faces the way its mark does).</summary>
            public HubMark home;
            /// <summary>The whole of it, in its own place: everywhere anybody can get to and a little more.</summary>
            public Bounds all;
            /// <summary>Its duelling circles run High Noon: what shows the hour, and the sun that hangs over them while it lasts.</summary>
            public HubMark noonPost;
            /// <summary>In an open world: the parts of it its boroughs can see (it stays on for them while the rest is off), and the pit it's in (x, z, how wide, how high up its lip is).</summary>
            public Transform outside;
            public Vector4 well;
        }

        /// <summary>Builds the town from its paper, if its zone names one we have a builder for. False = build it from its map.</summary>
        private static bool BuildPaperTown(ZoneDefinition z, ZoneGrid g, Transform systems, QuestManager qm, CardDatabase cardDb, ItemDatabase itemDb,
            PlayerState playerState, List<BattleClient> encounters, WorldBuild wb)
        {
            if (!z.isTown || string.IsNullOrEmpty(z.hubPaper)) return false;
            if (z.hubPaper != "Archrock" && z.hubPaper != "Bigdig")
            {
                Debug.LogError("[WizardsVRC] No builder for a town called '" + z.hubPaper + "' (the Hub Paper of " + z.displayName + "): it's built from its map instead.");
                return false;
            }
            var paper = ReadHubPaper(z.hubPaper);
            if (paper == null) return false;

            string k = z.zoneKey;
            var root = new GameObject("Zone_" + k).transform;
            root.position = ZoneRootPos(z);
            ResetDressingNotes();
            AmbientBed(root, AmbientFor(z));
            wb.zoneRoots.Add(root.gameObject);
            _shopBand = z.world <= 1 ? new Vector2Int(1, 12) : z.world == 2 ? new Vector2Int(13, 24) : new Vector2Int(25, 50);
            var town = new HubLayout { zone = z, grid = g, root = root };

            // ---- where everybody and everything is
            var spots = new HubSpots { ring = paper.Mark("ring") };
            foreach (var m in paper.Marks("npc"))
                foreach (var npc in z.npcs) if (npc != null && npc.symbol == m.Say("key")) spots.people[npc.key] = m;
            foreach (var m in paper.marks)
            {
                if (m.kind != "point" && m.kind != "explore") continue;
                List<HubMark> l;
                if (!spots.points.TryGetValue(m.Say("key"), out l)) spots.points[m.Say("key")] = l = new List<HubMark>();
                l.Add(m);
            }
            town.spots = spots;
            foreach (var m in paper.Marks("orb")) town.orbs.Add(new HubOrb { pos = m.pos, cell = CellAt(g, m.pos), mana = m.Say("mana") == "1" });
            HubMark start = paper.Mark("spawn");

            // ---- the place itself, and everything there is to do in it
            _dormKeeper = null;
            PaperTown about = z.hubPaper == "Bigdig" ? BigdigHub(town, paper, wb.data) : ArchrockHub(town, paper, wb.data);
            if (_dormKeeper != null) _dormKeeper.playerState = playerState;

            // ---- the ways to its streets
            foreach (var kv in town.gates)
            {
                kv.Value.gate.questManager = qm;
                _townGates[kv.Key] = kv.Value;
                _townOf[kv.Key] = z;
            }
            wb.behaviours.AddRange(town.behaviours);

            // ---- the arch home, and the way in from the portal room
            Transform spawn = Child(root, "Spawn", start.pos + new Vector3(0f, 0.05f, 0f));
            spawn.localRotation = Quaternion.Euler(0f, start.turn.y, 0f);
            town.spawn = spawn;
            Transform arrival = PortalArchFront(z.world);
            GameObject arch = TownPortalArch(root, about.home.pos, about.home.Forward, arrival, root.gameObject, wb.behaviours, true);
            _worldTowns[z.world] = new TownLink { zone = z, spawn = spawn, root = root.gameObject };
            float W = g.width * g.cell, H = g.height * g.cell;
            wb.skyAreas.Add(new SkyArea { key = k, zone = z, root = root.gameObject, radius = Mathf.Max(W, H) / 2f, garden = false, town = true, world = z.world, paper = paper });

            // ---- duels
            int before = encounters.Count;
            BuildDuelCircles(town, systems, cardDb, itemDb, playerState, qm, encounters, wb);
            if (z.world == 2) PaperNoon(root, z, about, encounters, before);

            // ---- the area it is
            _townArea[k] = wb.areaHere = wb.areaMin.Count + 1;
            wb.areaMin.Add(root.position.y + about.all.min.y);
            wb.areaMax.Add(root.position.y + about.all.max.y);
            Vector2 gMin, gMax;
            ZoneGroundRect(z, out gMin, out gMax);
            wb.areaMinXZ.Add(gMin);
            wb.areaMaxXZ.Add(gMax);
            wb.areaIn.Add(arrival != null ? arrival : arch.transform);
            wb.areaOut.Add(arch.transform);
            wb.areaParent.Add(GuidePortalRoom);
            wb.areaInNames.Add("Arch to " + z.displayName + " (portal room)");
            wb.areaOutNames.Add("Arch back to Starfall");

            // ---- its people, its quest things, its practice ring, its orbs
            Material glow = PMat(k + "_Glow", z.accentColor, 1f, z.accentColor);
            foreach (var npc in z.npcs)
            {
                HubMark at;
                if (npc == null) continue;
                if (spots.people.TryGetValue(npc.key, out at)) BuildNpc(root, g, z, npc, qm, wb, at.pos, at.Forward);
                else BuildNpc(root, g, z, npc, qm, wb);
            }
            foreach (var p in z.points)
            {
                List<HubMark> at;
                if (p == null) continue;
                spots.points.TryGetValue(p.key, out at);
                BuildPoints(root, g, p, qm, wb, glow, at);
            }
            foreach (var e in z.encounters)
                if (e != null && ZoneGrid.IsRingDigit(e.Symbol))
                {
                    var byCell = new Dictionary<Vector2Int, Transform>();
                    BuildZoneEncounter(root, g, z, e, spawn, systems, cardDb, itemDb, playerState, qm, encounters, wb, DigitRingSpots(root, g, e, CellAt(g, start.pos), byCell, spots.ring), byCell);
                }
            BuildWanderingOrbs(root, g, k, town.orbs, 0, playerState, wb.orbs, wb);

            // ---- off for anyone who isn't in it
            ClearTunnelPaths(root);
            var all = new Bounds(root.TransformPoint(about.all.center), about.all.size);
            SetupHubOcclusion(root, all);
            wb.cullRoots.Add(root.gameObject);
            wb.cullBounds.Add(all);
            if (about.outside != null)
            {
                wb.cullRoots.Add(about.outside.gameObject);
                wb.cullBounds.Add(all);
                if (InOpenWorld(z)) wb.cullMargin[about.outside.gameObject] = OpenWorldViewMargin;
                about.outside.gameObject.SetActive(false);
            }
            if (about.well.z > 0f) wb.wells.Add(new Vector4(root.position.x + about.well.x, root.position.z + about.well.y, about.well.z, root.position.y + about.well.w));
            wb.MusicArea(z, all, z.displayName);
            wb.safeBounds.Add(all);
            wb.safeNames.Add(z.displayName);
            LayFooting(root, paper);
            root.gameObject.SetActive(false);
            return true;
        }

        /// <summary>High Noon in a town laid out on paper: the hour on the post beside the circle, and the sun itself over it while it lasts.</summary>
        private static void PaperNoon(Transform root, ZoneDefinition z, PaperTown about, List<BattleClient> encounters, int before)
        {
            for (int i = before; i < encounters.Count; i++)
                if (encounters[i] != null && encounters[i].manager != null && encounters[i].manager.pvpMode) _highNoonClients.Add(encounters[i]);
            HubMark m = about.noonPost;
            if (m == null || root.Find("DuelSpot_" + NoonSymbol(z)) == null) return;
            Vector3 circle = root.Find("DuelSpot_" + NoonSymbol(z)).localPosition;
            Transform t = Child(root, "HighNoon", m.pos);
            t.localRotation = m.Rot;
            Model(t, "Archrock/NoonPost", Vector3.zero, Quaternion.identity, Vector3.one, "Paint", new Color(0.78f, 0.29f, 0.23f));
            TrunkCollider(t, Vector3.zero, 0.4f, 5.6f);
            var sign = WorldText(t, "NoonSign", new Vector3(0f, 4.6f, -0.33f), Quaternion.identity, new Vector2(1400, 340), 0.0026f, "High Noon Circle", 72);
            sign.color = new Color(1f, 0.9f, 0.55f);
            _highNoonSigns.Add(sign);
            var sun = Loose(Model(root, "Archrock/NoonSun", circle + new Vector3(0f, 17f, 0f), Quaternion.identity, Vector3.one * 1.15f, "Glow", new Tint(new Color(1f, 0.85f, 0.35f), 1f)), "NoonSun");
            sun.SetActive(false);
            _highNoonVisuals.Add(sun);
        }

        private static string NoonSymbol(ZoneDefinition z)
        {
            foreach (var l in z.landmarks) if (l != null && l.kind == LandmarkKind.DuelCircle) return l.symbol;
            return "";
        }
    }
}
