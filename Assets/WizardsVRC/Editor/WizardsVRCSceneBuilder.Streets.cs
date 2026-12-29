using System.Collections.Generic;
using System.IO;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// A street laid out free of any grid (its zone's Hub Paper names it): roads that wind and climb, squares, courts, stairs and
    /// bridges, modelled whole by its own script in Tools/blender (way_lanternrow.py...; ways.py says how they work and checks
    /// every one of them: enemies walk on dead flat roads only, with room for a duelling ring anywhere along their beat). The paper
    /// (WorldData/Streets/&lt;zone&gt;.txt) is read and merged just like a hub's; its marks say where everybody and everything is, and
    /// this hangs the game's workings on them: the tunnel home, people, quest things, fights, the boss's tower, caches, orbs. What
    /// the street is about (who's in it, what they fight with, its colours of sky) stays in the zone's own data.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Where a street's fights are, off its paper: each one's own ring, all the rings along its beat, and the beat itself.</summary>
        private sealed class StreetPlan
        {
            public HubPaper paper;
            public Transform spots;
            public readonly Dictionary<string, Transform> homes = new Dictionary<string, Transform>();
            public readonly Dictionary<string, List<Transform>> rings = new Dictionary<string, List<Transform>>();
            public readonly Dictionary<string, List<Vector3>> beats = new Dictionary<string, List<Vector3>>();
            public readonly HashSet<string> loops = new HashSet<string>();
            /// <summary>Fights in the inner part of a dungeon (their losers go back to its own start).</summary>
            public readonly HashSet<string> inner = new HashSet<string>();
        }

        /// <summary>A path on the paper: "x,y,z/x,y,z/...".</summary>
        private static List<Vector3> PaperPath(string said)
        {
            var l = new List<Vector3>();
            foreach (string q in said.Split('/')) if (q.Length > 0) l.Add(HubTrio(q));
            return l;
        }

        private static StreetPlan PlanStreet(Transform root, HubPaper paper, Vector3 start, string zoneKey)
        {
            var plan = new StreetPlan { paper = paper, spots = Child(root, "RingSpots_" + zoneKey, Vector3.zero) };
            foreach (var m in paper.Marks("spot"))
            {
                string n = m.Say("n");
                Vector3 away = m.pos - start;
                away.y = 0f;
                Transform t = Child(plan.spots, "Spot_" + n + "_" + m.Say("i"), m.pos);
                t.localRotation = away.sqrMagnitude > 0.01f ? Quaternion.LookRotation(away) : Quaternion.identity;
                List<Transform> l;
                if (!plan.rings.TryGetValue(n, out l)) plan.rings[n] = l = new List<Transform>();
                l.Add(t);
                if (!plan.homes.ContainsKey(n)) plan.homes[n] = t;
            }
            foreach (var m in paper.Marks("patrol"))
            {
                plan.beats[m.Say("n")] = PaperPath(m.Say("path"));
                if (m.Num("loop") > 0.5f) plan.loops.Add(m.Say("n"));
                if (m.Num("inner") > 0.5f) plan.inner.Add(m.Say("n"));
            }
            return plan;
        }

        /// <summary>How many of a street's benches can be sat on, by the group they're in.</summary>
        private static readonly Dictionary<string, int> StreetSeats = new Dictionary<string, int> { { "Fronts", 8 }, { "Rails", 8 }, { "Yards", 8 }, { "Lots", 2 } };

        /// <summary>The parts of a street (its paper's groups) that can be seen from another one, in an open world.</summary>
        private static readonly HashSet<string> SeenFromAfar = new HashSet<string> { "Ground", "Edges", "Houses", "Behind", "Woods", "Bridges", "Roof", "Water" };

        /// <summary>
        /// In an open world (Bigdig's) a street shows from the others too, from 160 m off and more. Whatever can only be seen from
        /// within it (stalls, lamps, machines; in a dungeon nearly all of it) goes into a part of its own that's off unless you're
        /// there. You come in by a tunnel, so nobody sees it come on.
        /// </summary>
        private static Transform OnlyFromWithin(Transform root)
        {
            Transform meshes = root.Find("HubMeshes");
            if (meshes == null) return null;
            Transform within = Child(meshes, "Within", Vector3.zero);
            var parts = new List<Transform>();
            foreach (Transform part in meshes)
            {
                int dot = part.name.IndexOf('.');          // (merged in squares: "Yards.0.1", "Yards.1.1"...)
                if (part != within && !SeenFromAfar.Contains(dot < 0 ? part.name : part.name.Substring(0, dot))) parts.Add(part);
            }
            foreach (var part in parts) part.SetParent(within, false);
            return within;
        }

        /// <summary>Builds the street from its paper, if it's laid out on one. False = build it from its map.</summary>
        private static bool BuildPaperStreet(ZoneDefinition z, ZoneGrid g, Transform systems, QuestManager qm, CardDatabase cardDb, ItemDatabase itemDb,
            PlayerState playerState, List<BattleClient> encounters, WorldBuild wb, HubLayout hub)
        {
            if (z.isTown || z.isHub || !g.OnPaper) return false;
            var paper = ReadHubPaper(z.hubPaper, StreetPaperDir);
            if (paper == null) return false;
            HubMark mouthMark = paper.Mark("mouth");
            if (mouthMark == null) { Debug.LogError("[WizardsVRC] " + z.displayName + "'s paper has no way in (no 'mouth')."); return false; }

            string k = z.zoneKey;
            var root = new GameObject("Zone_" + k).transform;
            root.position = ZoneRootPos(z);
            ResetDressingNotes();
            AmbientBed(root, AmbientFor(z));
            wb.zoneRoots.Add(root.gameObject);
            _shopBand = z.world <= 1 ? new Vector2Int(1, 12) : z.world == 2 ? new Vector2Int(13, 24) : new Vector2Int(25, 50);
            Material glow = PMat(k + "_Glow", z.accentColor, 1f, z.accentColor), gold = PMat("Gold", new Color(1f, 0.78f, 0.2f), 1f, new Color(0.25f, 0.18f, 0f));
            _rng = new System.Random(StableSeed(k));
            _dungeonSystems = systems;
            _dungeonStart = null;
            _dungeonSigil = null;
            _dungeonCells = null;
            _dungeonInnerCells = null;
            _dungeonInnerStart = null;
            _dungeonArtThings = null;

            // ---- the place itself
            var layers = new Dictionary<string, int>();
            var stack = HubTiles(paper, new string[0], layers);
            var mats = HubMaterials(paper, stack);
            var made = MakeHubMeshes(paper, layers, new string[0], null);
            RigMaterials(paper, ref mats);
            PlaceHubMeshes(root, made, mats, Mathf.Max(70f, z.detailDistance));
            Transform inside = InOpenWorld(z) ? OnlyFromWithin(root) : null;
            HubAir(root, paper);
            foreach (var m in paper.Marks("fire")) HubFire(root, m.pos, m.Num("size", 1f));
            foreach (var m in paper.Marks("sound")) AmbientPoint(root, m.pos, m.Say("clip"), m.Num("volume", 0.3f), m.Num("near", 3f), m.Num("far", 18f));
            StreetHeard(root, paper);
            foreach (var m in paper.Marks("sign")) HubSign(root, m.pos, m.Rot, m.Say("text"), m.Num("size", 0.5f), m.Num("board") > 0f);
            int seats = HubSeats(root, paper, StreetSeats, 2, wb.behaviours);
            float W = g.width * g.cell, H = g.height * g.cell;
            StreetSurround(root, z, paper, W, H);

            // ---- the way home: a tunnel into the mountain, and the way in through it
            Vector3 mouth = mouthMark.pos, into = mouthMark.Forward, openDir = -into;
            HubGate gate = null;
            if (hub != null) hub.gates.TryGetValue(k, out gate);
            ZoneDefinition homeTown = null;
            if (gate == null && _townGates.TryGetValue(k, out gate)) homeTown = _townOf[k];
            string homeName = homeTown != null ? homeTown.displayName : "Starfall Castle";
            Transform spawn = Child(root, "Spawn", mouth + openDir * 4f + new Vector3(0f, 0.05f, 0f));
            spawn.localRotation = Quaternion.LookRotation(openDir);
            var plan = PlanStreet(root, paper, spawn.localPosition, k);
            if (z.world == 2)
            {
                HubMark stop = paper.Mark("stop");
                if (!z.dungeonZone && stop != null) WhistleStop(root, g, z, Vector2Int.zero, stop.Forward, spawn, wb.data, stop);
                if (z.textureStyle != ZoneTextureStyle.Mine) _stormBands.Add(new Vector2(z.height - 50f, z.height + 60f));
            }
            var sky = new SkyArea { key = k, zone = z, root = root.gameObject, radius = Mathf.Max(W, H) / 2f, garden = z.textureStyle == ZoneTextureStyle.Garden || z.textureStyle == ZoneTextureStyle.Forest, world = z.world };
            GameObject inDoor, outDoor;
            if (gate != null)
            {
                // Walk out of the castle's tunnel and you walk out of this one (TunnelPassage links the two middles).
                var tm = TunnelMats(z);
                var e = BuildTunnel(root, "Home", mouth, into, TunnelStyle(z), tm[0], tm[1], wb.behaviours);
                TunnelFacade(e, tm[0], gold, homeName, new Color(1f, 0.85f, 0.4f));
                e.mountainCentre = Mountain(z, e, InOpenWorld(z) ? root.position.y - OpenFloorY(z) + 2f : 0f, tm[5], tm[6]);
                StreetArch(root, mouth + openDir * 6f, openDir, z.displayName, z.levelRange);
                e.passage.there = gate.tunnel.mid;
                gate.tunnel.passage.there = e.mid;
                gate.gate.openIfStarted = QuestsInZone(z, wb.data);
                // (The quest arrow leads right through; its beam of light stands outside, where it can be seen.)
                inDoor = gate.tunnel.through.gameObject;
                outDoor = e.through.gameObject;
                wb.guideBeams[inDoor.transform] = gate.front;
                wb.guideBeams[outDoor.transform] = e.front;
                if (z.dungeonZone) DungeonZone(root, g, z, new Vector2Int(-1, -1), openDir, spawn, gate, e, tm[0], gold, W, H, qm, wb.data, wb.behaviours, paper);
                if (z.dungeonZone) inDoor = gate.tunnel.root.Find("DungeonSigil").gameObject;
                sky.hubBearing = BearingOf(gate.tunnel.root.position);
                sky.ownBearing = BearingOf(e.root.localPosition);
            }
            else
            {
                // (Nothing leads here: only when a street is built without its town, to look at.)
                Debug.LogWarning("[WizardsVRC World] Zone '" + k + "' has no Street Gate in the hub or in a town, so nobody can walk to it.");
                inDoor = outDoor = spawn.gameObject;
                sky.ownBearing = BearingOf(mouth);
            }
            wb.skyAreas.Add(sky);
            int parentArea = -1;
            if (homeTown != null && _townArea.ContainsKey(homeTown.zoneKey)) parentArea = _townArea[homeTown.zoneKey];
            wb.areaHere = wb.areaMin.Count + 1;
            wb.areaMin.Add(root.position.y - 50f);
            wb.areaMax.Add(root.position.y + 60f);
            Vector2 gMin, gMax;
            ZoneGroundRect(z, out gMin, out gMax);
            wb.areaMinXZ.Add(gMin);
            wb.areaMaxXZ.Add(gMax);
            wb.areaIn.Add(inDoor.transform);
            wb.areaOut.Add(outDoor.transform);
            wb.areaParent.Add(parentArea);
            wb.areaInNames.Add(z.displayName + (z.dungeonZone ? " sigil (" : " tunnel (") + (homeTown != null ? homeTown.displayName : "castle") + ")");
            wb.areaOutNames.Add("Tunnel back to " + homeName);

            // ---- its people and its quest things
            foreach (var npc in z.npcs)
            {
                if (npc == null) continue;
                HubMark at = paper.Mark("npc", "key", npc.symbol);
                if (at != null) BuildNpc(root, g, z, npc, qm, wb, at.pos, at.Forward);
                else Debug.LogError("[WizardsVRC World] " + z.displayName + "'s paper has no place for " + npc.displayName + " (" + npc.symbol + "): give them one in Tools/blender/way_" + k.ToLowerInvariant() + ".py.");
            }
            foreach (var p in z.points)
            {
                if (p == null) continue;
                var at = new List<HubMark>();
                foreach (var m in paper.marks) if ((m.kind == "point" || m.kind == "explore") && m.Say("key") == p.key) at.Add(m);
                if (at.Count > 0) BuildPoints(root, g, p, qm, wb, glow, at);
                else if (p.kind != ZonePointKind.Decoration) Debug.LogError("[WizardsVRC World] " + z.displayName + "'s paper has no place for the quest point " + p.key + ".");
            }
            int caches = 0;
            string cacheName = "";
            if (z.landmarks != null) foreach (var l in z.landmarks) if (l != null && l.kind == LandmarkKind.Cache) cacheName = l.label;
            foreach (var m in paper.Marks("cache")) BuildCache(root, g, z, new Vector2Int(caches * 5 + 1, caches * 2), CacheName(z, cacheName, caches * 7 + k.Length), caches++, playerState, wb, glow, m);

            // ---- its fights
            var outside = new List<Transform>();
            var within = new List<Transform>();
            foreach (var kv in plan.rings) (plan.inner.Contains(kv.Key) ? within : outside).AddRange(kv.Value);
            var towerSkip = new HashSet<ZoneEncounter>();
            HubMark tower = paper.Mark("tower"), sigil = paper.Mark("sigil");
            if (tower != null)
            {
                int boss = TowerMonsters(z, new List<int>(), new List<int>());
                foreach (var e in z.encounters) if (e != null && e.roster != null && e.roster.Contains(boss)) towerSkip.Add(e);
            }
            HubMark dig = paper.Mark("dig");
            if (dig != null) KoboldCrew(root, g, z, qm, wb, new List<Vector2Int>(), new Vector2Int(-1, -1), dig);
            var outsideGroups = new List<BattleClient>();
            var innerGroups = new List<BattleClient>();
            var byCell = new Dictionary<Vector2Int, Transform>();
            foreach (var e in z.encounters)
            {
                if (e == null || !ZoneGrid.IsRingDigit(e.Symbol) || towerSkip.Contains(e)) continue;
                string n = e.ringSymbol;
                if (e.arena == "Rooftop") { BuildRooftopFight(root, g, z, e, systems, cardDb, itemDb, playerState, qm, encounters, wb, paper.Mark("lift")); continue; }
                Transform home;
                if (!plan.homes.TryGetValue(n, out home))
                {
                    Debug.LogError("[WizardsVRC World] " + z.displayName + "'s paper has no ring for the fight " + e.key + " (" + n + ").");
                    continue;
                }
                bool inner = plan.inner.Contains(n);
                var lanes = BuildZoneEncounter(root, g, z, e, spawn, systems, cardDb, itemDb, playerState, qm, encounters, wb, inner ? within : outside, byCell, plan);
                (inner ? innerGroups : outsideGroups).AddRange(lanes);
                BuildEncounterIntro(root, g, e, Vector2Int.zero, lanes.Count > 0 ? lanes[0] : null, qm, spawn, wb, home.localPosition);
            }
            foreach (var groups in new[] { outsideGroups, innerGroups })
            {
                var peers = new BattleManager[groups.Count];
                for (int i = 0; i < groups.Count; i++) peers[i] = groups[i].manager;
                foreach (var c in groups) c.manager.peers = peers;
            }
            if (tower != null) BuildZoneTower(root, g, z, Vector2Int.zero, new List<Vector2Int>(), systems, cardDb, itemDb, playerState, qm, encounters, wb, new Vector2Int(-1, -1), tower, sigil);
            BuildSecretBoss(root, g, z, Vector2Int.zero, new List<Vector2Int>(), systems, cardDb, itemDb, playerState, qm, encounters, wb, paper.Mark("secret"));

            // ---- orbs drifting along its pavements
            var orbs = new List<HubOrb>();
            foreach (var m in paper.Marks("orb")) orbs.Add(new HubOrb { pos = m.pos, mana = m.Num("mana") > 0.5f, route = PaperPath(m.Say("path")) });
            BuildWanderingOrbs(root, g, k, orbs, 0, playerState, wb.orbs, wb);

            // ---- off for anyone who isn't in it
            ClearTunnelPaths(root);
            var box = StreetBounds(root.position, paper, W, H);
            wb.cullRoots.Add(root.gameObject);
            wb.cullBounds.Add(box);
            if (InOpenWorld(z)) wb.cullMargin[root.gameObject] = OpenWorldViewMargin;
            if (inside != null)
            {
                wb.cullRoots.Add(inside.gameObject);
                wb.cullBounds.Add(box);
            }
            wb.MusicArea(z, box, z.displayName);
            wb.safeBounds.Add(box);
            wb.safeNames.Add(z.displayName);
            LayFooting(root, paper);
            PokeOut(root);
            root.gameObject.SetActive(false);
            Debug.Log("[WizardsVRC World] " + z.displayName + ": laid out free of the grid: " + paper.pieces.Count + " models, " + paper.lamps.Count + " lamps, " + plan.beats.Count + " beats with " +
                      (outside.Count + within.Count) + " duel ring spots, " + caches + " caches, " + orbs.Count + " orbs, " + seats + " places to sit.");
            return true;
        }

        private static string CacheName(ZoneDefinition z, string label, int roll)
        {
            string[] names = z.world >= 3 ? CacheNamesW3 : z.world == 2 ? CacheNamesW2 : CacheNamesW1;
            return string.IsNullOrEmpty(label) ? names[roll % names.Length] : label;
        }

        /// <summary>The street and everything round it that's part of it, for the systems that look after areas.</summary>
        private static Bounds StreetBounds(Vector3 at, HubPaper paper, float W, float H)
        {
            Bounds b = ZoneCullBounds(at, W, H);
            foreach (var m in paper.marks)
            {
                if (m.kind != "spot" && m.kind != "patrol" && m.kind != "npc") continue;
                b.Encapsulate(at + m.pos + Vector3.up * 40f);
                b.Encapsulate(at + m.pos + Vector3.down * 20f);
            }
            return b;
        }

        /// <summary>
        /// What lies round a street past the land its paper draws: the open sea and its islets (Starfall), the desert and its buttes
        /// (Dustwind). In an open world (Bigdig) that's the open world's own affair.
        /// </summary>
        private static void StreetSurround(Transform root, ZoneDefinition z, HubPaper paper, float W, float H)
        {
            string around, level;
            if (!paper.said.TryGetValue("around", out around)) around = "sea";
            if (InOpenWorld(z) || around == "none") return;
            float y = paper.said.TryGetValue("level", out level) ? HubNum(level) : -18f;
            var tm = TunnelMats(z);
            var rng = new System.Random(StableSeed(z.zoneKey) ^ 0x6b1d);
            var holder = Child(root, "Backdrop", Vector3.zero);
            float r = Mathf.Max(W, H) / 2f + 70f;
            if (around == "desert")
            {
                Material sand = PsxTexMat("DesertFloor", new Color(0.85f, 0.62f, 0.42f), TileTexture(TerrainTexDir + "/DesertSand.png"), 6f);
                Shape(root, "DesertFloor", GridMesh(8, 8, false), new Vector3(0, y, 0), new Vector3(W + 1100f, 1f, H + 1100f), sand, false, Quaternion.identity);
                DesertButtes(holder, r + 30f, r + 190f, y, 11, rng, tm[5], tm[6], 60f - y);
            }
            else
            {
                Material bld, roof, low, leaves, trunk;
                StreetMats(z, z.zoneKey, out bld, out roof, out low, out leaves, out trunk);
                var sea = Shape(root, "Sea", GridMesh(64, 64, false), new Vector3(0, y, 0), new Vector3(W + 1100f, 1f, H + 1100f), PsxSwellMat(), false, Quaternion.identity);
                sea.isStatic = false;
                Islets(holder, Vector3.zero, r + 20f, r + 170f, y, 9, rng, tm[5], leaves, trunk, spot => y);
                for (int i = 0; i < 6; i++)
                {
                    float a = (float)rng.NextDouble() * Mathf.PI * 2f, d = r + 10f + (float)rng.NextDouble() * 80f;
                    Boat(holder, new Vector3(Mathf.Sin(a) * d, y, Mathf.Cos(a) * d), Quaternion.Euler(0, (float)rng.NextDouble() * 360f, 0), rng, z.accentColor);
                }
            }
            foreach (var t in holder.GetComponentsInChildren<Transform>(true)) t.gameObject.isStatic = true;
            MergeRenderers(holder, "BackdropMesh");
        }

        // ================================================================== what can be heard

        /// <summary>A kind of thing in a street that makes a sound of its own: the loop, how loud, how near for all of it and how far for the last of it, how far apart two may be heard, how many at most.</summary>
        private struct StreetNoise
        {
            public string[] models;
            public string clip;
            public float volume, near, far, apart;
            public int most;

            public StreetNoise(string models, string clip, float volume, float near, float far, float apart, int most)
            {
                this.models = models.Split(' ');
                this.clip = clip;
                this.volume = volume;
                this.near = near;
                this.far = far;
                this.apart = apart;
                this.most = most;
            }
        }

        private static readonly StreetNoise[] StreetSounds =
        {
            new StreetNoise("Archrock/WindPump Ways/PumpWheel", "Amb_Mill", 0.5f, 4f, 26f, 24f, 4),
            new StreetNoise("Archrock/StewPot Starfall/Cauldron Siphon/Vat Fort/Kettle", "Amb_Cauldron", 0.45f, 1.5f, 10f, 16f, 6),
            new StreetNoise("Street/Boiler Bigdig/Engine Archrock/Engine Fort/Engine Pit/Pump", "Amb_Engine", 0.4f, 2f, 14f, 30f, 8),
            new StreetNoise("Bigdig/Smithing Bigdig/BlastFurnace Ways/GreatFurnace Starfall/Kiln", "Amb_Smithy", 0.45f, 2.5f, 17f, 26f, 5),
            new StreetNoise("Casino/Fountain Street/Well Sight/WaterPump", "Amb_Fountain", 0.45f, 2f, 14f, 20f, 4),
            new StreetNoise("Street/Birdbath Casino/Bird", "Amb_Birds", 0.4f, 3f, 16f, 34f, 6),
            new StreetNoise("Street/Buoy", "Amb_Buoy", 0.45f, 4f, 26f, 34f, 4),
            new StreetNoise("Archrock/IronPress Bigdig/PitGear Street/Gears", "Amb_Belt", 0.4f, 2f, 12f, 30f, 5),
        };

        /// <summary>Puts them where they stand, a metre up. (The hubs' are on their papers: Tools/blender/lay_sounds.py.)</summary>
        private static void StreetHeard(Transform root, HubPaper paper)
        {
            foreach (StreetNoise h in StreetSounds)
            {
                var at = new List<Vector3>();
                foreach (var q in paper.pieces)
                {
                    if (at.Count >= h.most) break;
                    bool one = false;
                    foreach (string m in h.models) one |= q.model.StartsWith(m, System.StringComparison.Ordinal) && q.model.Substring(m.Length).Trim('0', '1', '2', '3', '4', '5', '6', '7', '8', '9').Length == 0;
                    if (!one) continue;
                    bool close = false;
                    foreach (Vector3 p in at) close |= (p - q.pos).sqrMagnitude < h.apart * h.apart;
                    if (!close) at.Add(q.pos);
                }
                foreach (Vector3 p in at) AmbientPoint(root, p + Vector3.up, h.clip, h.volume, h.near, h.far);
            }
        }
    }
}
