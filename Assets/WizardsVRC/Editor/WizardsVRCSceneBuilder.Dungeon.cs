using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;
using UnityEngine.UI;
using VRC.Udon;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Dungeons, Wizard101 style, in two sizes. The sigil is always outside the dungeon, in the place you come from:
    ///
    /// - Part of a street: paint a Dungeon Sigil landmark (the four-pad sigil, out in the street: click a pad or its rune
    ///   stone, and it asks before it takes you, since a dungeon is longer and harder than a street fight), Dungeon Gate
    ///   cells across the way in (barred for good: the sigil is the only way in), a Dungeon Start cell inside (where the
    ///   party arrives) and any number of Dungeon Exit cells inside (doors out). The inside is everything you can walk to
    ///   from the start without crossing the gate.
    /// - A whole zone (ZoneDefinition.dungeonZone, DungeonZone below): nobody walks into it. Its sigil stands in the area
    ///   before it (the castle or a town), in front of its Street Gate's tunnel, whose portcullis stays down for good. The
    ///   party arrives together at the zone's entrance (S); the tunnel there is the way out. A Dungeon Start and Gate
    ///   painted in such a zone mark its inner part (PaintedDungeonInside): nothing is built for them, you walk straight in.
    ///
    /// Wizards defeated inside go back to where the party arrived, not out.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        // Set while a street is being built (its encounters look them up for where defeated wizards go).
        private static Transform _dungeonSystems;
        private static Transform _dungeonStart;
        private static HashSet<Vector2Int> _dungeonCells;
        /// <summary>The street's dungeon referee (the rooftop finale stretches its 'inside' up to the roof).</summary>
        private static DungeonSigil _dungeonSigil;
        /// <summary>
        /// A dungeon zone's inner part, if a Dungeon Start (and Gate) is painted in it: the mine past the camp, the fortress
        /// past the ghost town. No sigil or bars are built for it (the whole zone is the dungeon), but it keeps its own
        /// look (no street dressing) and wizards defeated in it go back to its start, not all the way to the entrance.
        /// </summary>
        private static HashSet<Vector2Int> _dungeonInnerCells;
        private static Transform _dungeonInnerStart;

        /// <summary>A dungeon zone's sigil stands this far (m) out from its tunnel's mouth, on the paved way to it.</summary>
        private const float DungeonZoneSigilOut = 5f;

        private static void DungeonLandmark(Transform root, ZoneGrid g, ZoneDefinition z, ZoneLandmark sigilMark, List<UdonSharpBehaviour> behaviours,
            Material stone, Material gold)
        {
            var sigilCells = g.Find(sigilMark.Symbol);
            Vector2Int startCell = new Vector2Int(-1, -1);
            var exits = new List<Vector2Int>();
            var gates = new HashSet<Vector2Int>();
            foreach (var l in z.landmarks)
            {
                if (l == null) continue;
                if (l.kind == LandmarkKind.DungeonStart) { var c = g.Find(l.Symbol); if (c.Count > 0) startCell = c[0]; }
                else if (l.kind == LandmarkKind.DungeonExit) exits.AddRange(g.Find(l.Symbol));
                else if (l.kind == LandmarkKind.DungeonGate) foreach (var c in g.Find(l.Symbol)) gates.Add(c);
            }
            if (sigilCells.Count == 0 || startCell.x < 0)
            {
                Debug.LogWarning("[WizardsVRC World] Zone '" + z.zoneKey + "' has a Dungeon Sigil but no Dungeon Start cell; no dungeon built.");
                return;
            }
            string name = string.IsNullOrEmpty(sigilMark.label) ? z.displayName : sigilMark.label;
            float cs = g.cell;

            // ---- the inside: everything walkable from the start without crossing the gate
            var inside = DungeonInside(g, startCell, gates);
            if (inside.Contains(sigilCells[0]))
                Debug.LogWarning("[WizardsVRC World] Zone '" + z.zoneKey + "': the Dungeon Sigil can be walked to from the Dungeon Start without crossing a " +
                                 "Dungeon Gate cell; paint gate cells right across the way in.");
            Vector3 lo = new Vector3(float.MaxValue, float.MaxValue, float.MaxValue), hi = -lo;
            foreach (var c in inside)
            {
                Vector3 p = g.Local(c);
                lo = Vector3.Min(lo, p - new Vector3(cs / 2f, 4f, cs / 2f));
                hi = Vector3.Max(hi, p + new Vector3(cs / 2f, 30f, cs / 2f));
            }
            _dungeonCells = inside;

            // ---- the barred way in
            Material iron = PMat("RailingIron", new Color(0.17f, 0.16f, 0.21f), 1f);
            foreach (var c in gates)
            {
                Vector3 p = g.Local(c);
                // The bars run across the way through: along X if the passage runs north-south, along Z otherwise.
                // (By the ground either side of the gate, not by the gate's own cells; where that doesn't say, by which way the gate runs.)
                System.Func<int, int, bool> ground = (x, y) => g.Walkable(x, y) && !gates.Contains(new Vector2Int(x, y));
                bool alongZ = ground(c.x, c.y - 1) || ground(c.x, c.y + 1), alongX = ground(c.x - 1, c.y) || ground(c.x + 1, c.y);
                bool ns = alongZ != alongX ? alongZ : gates.Contains(new Vector2Int(c.x - 1, c.y)) || gates.Contains(new Vector2Int(c.x + 1, c.y)) || alongZ;
                Quaternion rot = Quaternion.Euler(0, ns ? 0f : 90f, 0);
                Transform bar = Child(root, "DungeonGate", p);
                bar.localRotation = rot;
                var wall = bar.gameObject.AddComponent<BoxCollider>();
                wall.center = new Vector3(0, 2.5f, 0);
                wall.size = new Vector3(cs + 0.2f, 5f, 0.6f);
                int grilles = Mathf.Max(1, Mathf.RoundToInt(cs / 5f));
                for (int k = 0; k < grilles; k++)
                    Model(bar, "Castle/Grille", new Vector3(((k + 0.5f) / grilles - 0.5f) * cs, 2.55f, 0), Quaternion.identity, new Vector3(cs / grilles / 5f, 1f, 1f), "Metal", iron);
            }

            // ---- the start inside, facing away from the gate
            Vector3 startPos = g.Local(startCell);
            Vector3 gateMid = Vector3.zero;
            foreach (var c in gates) gateMid += g.Local(c);
            Vector3 away = gates.Count > 0 ? startPos - gateMid / gates.Count : Vector3.forward;
            away.y = 0f;
            if (away.sqrMagnitude < 0.01f) away = Vector3.forward;
            Transform start = Child(root, "DungeonStart", startPos + new Vector3(0, 0.1f, 0));
            start.localRotation = Quaternion.LookRotation(away.normalized);
            _dungeonStart = start;

            // ---- the sigil, out in the street: a glowing rune circle with four pads round it (north, east, south, west)
            Vector3 sc = g.Local(sigilCells[0]);
            Vector3 toGate = gates.Count > 0 ? gateMid / gates.Count - sc : -away;
            toGate.y = 0f;
            Vector3 face = toGate.sqrMagnitude > 0.01f ? toGate.normalized : Vector3.forward;
            Transform[] pads;
            Renderer[] padRenderers;
            GameObject runeStone;
            Text status;
            Transform outside;
            Material idle, taken;
            Transform sigilRoot = DungeonSigilPlates(root, sc, face, 0f, name, z, 4f, out pads, out padRenderers, out runeStone, out status,
                out outside, out idle, out taken);

            // ---- the referee: under Systems (synced things stay on when the street is switched off for you)
            var holder = Child(_dungeonSystems != null ? _dungeonSystems : root, "Dungeon_" + z.zoneKey, Vector3.zero);
            var sigil = UdonSharpUndo.AddComponent<DungeonSigil>(holder.gameObject);
            sigil.dungeonName = name;
            sigil.pads = pads;
            sigil.padRenderers = padRenderers;
            sigil.padIdle = idle;
            sigil.padTaken = taken;
            sigil.statusLabel = status;
            sigil.start = start;
            sigil.outside = outside;
            Vector3 rootPos = root.position;
            sigil.boundsMin = rootPos + lo;
            sigil.boundsMax = rootPos + hi;
            // Click a pad or the rune stone to take a pad; the countdown and its warning tick; and, as this is a large
            // dungeon, the question first (WizardsVRCSceneBuilder.Sigils.cs).
            SigilControls(sigil, sigilRoot, padRenderers, runeStone, true, behaviours);
            behaviours.Add(sigil);
            _dungeonSigil = sigil;

            // ---- exits: a glowing doorway; click it to leave
            DungeonExits(root, g, exits, away, sigil, name, stone, gold, behaviours);
        }

        /// <summary>
        /// A dungeon zone (ZoneDefinition.dungeonZone): the whole zone is the dungeon, and nobody walks into it. Its sigil
        /// stands in the area before it, a few steps out from the mouth of its Street Gate's tunnel there ('gate'), whose
        /// portcullis stays down for good. The party that takes its pads is brought in together to the zone's entrance
        /// ('spawn', at S) and has the zone to itself. The tunnel at S ('home') is the way out: walk into it and you come
        /// out by the sigil; so is any Dungeon Exit painted in the zone. It's sealed as the street's gate was: until the
        /// gate's quest is finished, or one of the zone's own quests has been started. A Dungeon Start and Gate painted in
        /// the zone mark its inner part (the mine past the camp): nothing is built for them, and a Dungeon Sigil painted
        /// there is ignored.
        /// </summary>
        private static void DungeonZone(Transform root, ZoneGrid g, ZoneDefinition z, Vector2Int start, Vector3 openDir, Transform spawn, HubGate gate,
            TunnelEnd home, Material stone, Material gold, float width, float depth, QuestManager qm, WorldDataStore.Data data,
            List<UdonSharpBehaviour> behaviours, HubPaper paper = null)
        {
            string name = z.displayName;
            var exits = new List<Vector2Int>();
            if (z.landmarks != null)
                foreach (var l in z.landmarks)
                    if (l != null && l.kind == LandmarkKind.DungeonExit) exits.AddRange(g.Find(l.Symbol));

            // ---- the inside: the whole zone; the party arrives at its entrance
            // (One laid out on paper marks them itself: 'innerstart', 'exit'.)
            _dungeonCells = paper != null ? new HashSet<Vector2Int>() : DungeonInside(g, start, new HashSet<Vector2Int>());
            _dungeonStart = spawn;
            // ---- its inner part, if one is painted: no sigil and no bars, but its own start for wizards defeated in it
            Vector2Int innerStart;
            Vector3 innerAway;
            innerStart = Vector2Int.zero;
            innerAway = Vector3.forward;
            _dungeonInnerCells = paper != null ? null : PaintedDungeonInside(g, z, out innerStart, out innerAway);
            _dungeonInnerStart = null;
            HubMark innerMark = paper != null ? paper.Mark("innerstart") : null;
            if (innerMark != null)
            {
                _dungeonInnerStart = Child(root, "DungeonStart", innerMark.pos + new Vector3(0, 0.1f, 0));
                _dungeonInnerStart.localRotation = innerMark.Rot;
            }
            if (_dungeonInnerCells != null)
            {
                _dungeonInnerStart = Child(root, "DungeonStart", g.Local(innerStart) + new Vector3(0, 0.1f, 0));
                _dungeonInnerStart.localRotation = Quaternion.LookRotation(innerAway);
            }

            // ---- the sigil, in the area before this one. In the tunnel's frame its mouth is at the origin and +Z runs into
            // the tunnel, so the sigil lies out along -Z, on the paved way to the mouth, and you face the mouth across it.
            Transform[] pads;
            Renderer[] padRenderers;
            GameObject runeStone;
            Text status;
            Transform outside;
            Material idle, taken;
            Transform sigilRoot = DungeonSigilPlates(gate.tunnel.root, new Vector3(0f, 0f, -DungeonZoneSigilOut), Vector3.forward, 45f, name, z,
                4.5f, out pads, out padRenderers, out runeStone, out status, out outside, out idle, out taken);

            // ---- the referee: under Systems
            var holder = Child(_dungeonSystems != null ? _dungeonSystems : root, "Dungeon_" + z.zoneKey, Vector3.zero);
            var sigil = UdonSharpUndo.AddComponent<DungeonSigil>(holder.gameObject);
            sigil.dungeonName = name;
            sigil.pads = pads;
            sigil.padRenderers = padRenderers;
            sigil.padIdle = idle;
            sigil.padTaken = taken;
            sigil.statusLabel = status;
            sigil.start = spawn;
            sigil.outside = outside;
            // Inside = anywhere on the zone's map (not the wide margin the culler uses: in an open world the next district
            // is close by), plus the tunnel home, which runs out past the map's edge.
            Bounds cull = ZoneCullBounds(root.position, width, depth);
            Bounds box = new Bounds(cull.center, new Vector3(width + 6f, cull.size.y, depth + 6f));
            sigil.boundsMin = box.min;
            sigil.boundsMax = box.max;
            UnityEngine.Rect tr = TunnelFootprint(home, root);
            DungeonAlsoInside(sigil, new Bounds(root.position + new Vector3(tr.center.x, cull.center.y - root.position.y, tr.center.y),
                new Vector3(tr.width + 2f, cull.size.y, tr.height + 2f)));
            if (gate.landmark != null && gate.landmark.requiredQuest >= 0)
            {
                sigil.questManager = qm;
                sigil.openIfComplete = gate.landmark.requiredQuest;
                sigil.openIfStarted = QuestsInZone(z, data);
                sigil.sealedText = name + "\n" + (string.IsNullOrEmpty(gate.landmark.lockedHint) ? "Locked" : gate.landmark.lockedHint);
            }
            SigilControls(sigil, sigilRoot, padRenderers, runeStone, true, behaviours);
            behaviours.Add(sigil);
            _dungeonSigil = sigil;

            // ---- nobody walks in: the tunnel's portcullis stays down, and its sign points at the sigil
            gate.gate.dungeonDoor = true;
            gate.gate.lockedText = name + "  " + z.levelRange + "\nA dungeon: its sigil is the way in";
            if (gate.gate.label != null) gate.gate.label.text = gate.gate.lockedText;
            // ---- and the tunnel at the entrance is the way out
            home.passage.leaveBy = sigil;

            if (paper != null) DungeonExits(root, g, new List<Vector2Int>(), openDir, sigil, name, stone, gold, behaviours, paper.Marks("exit"));
            else DungeonExits(root, g, exits, openDir, sigil, name, stone, gold, behaviours);
            Debug.Log("[WizardsVRC World] " + name + " is a dungeon zone: its sigil stands before the tunnel in " + gate.tunnel.root.parent.name +
                      ", and the party arrives at its entrance (" + _dungeonCells.Count + " cells" +
                      (_dungeonInnerCells != null ? ", " + _dungeonInnerCells.Count + " of them its inner part" : "") + ", " + exits.Count + " exit" +
                      (exits.Count == 1 ? "" : "s") + " besides the tunnel home).");
        }

        /// <summary>
        /// The inner part painted in a dungeon zone: every cell you can walk to from its Dungeon Start without crossing a
        /// Dungeon Gate cell, with the start cell and the way the party faces there (away from the gate). Null when no
        /// start is painted (the Hollow Keep: the whole zone is one part).
        /// </summary>
        private static HashSet<Vector2Int> PaintedDungeonInside(ZoneGrid g, ZoneDefinition z, out Vector2Int startCell, out Vector3 away)
        {
            startCell = new Vector2Int(-1, -1);
            away = Vector3.forward;
            if (z.landmarks == null) return null;
            var gates = new HashSet<Vector2Int>();
            foreach (var l in z.landmarks)
            {
                if (l == null) continue;
                if (l.kind == LandmarkKind.DungeonStart) { var c = g.Find(l.Symbol); if (c.Count > 0) startCell = c[0]; }
                else if (l.kind == LandmarkKind.DungeonGate) foreach (var c in g.Find(l.Symbol)) gates.Add(c);
            }
            if (startCell.x < 0) return null;
            if (gates.Count > 0)
            {
                Vector3 mid = Vector3.zero;
                foreach (var c in gates) mid += g.Local(c);
                Vector3 d = g.Local(startCell) - mid / gates.Count;
                d.y = 0f;
                if (d.sqrMagnitude > 0.01f) away = d.normalized;
            }
            return DungeonInside(g, startCell, gates);
        }

        /// <summary>Another place that counts as inside a dungeon for its party: the tunnel home, a secret boss's arena reached from it.</summary>
        private static void DungeonAlsoInside(DungeonSigil sigil, Bounds box)
        {
            if (sigil == null) return;
            var mins = new List<Vector3>();
            var maxs = new List<Vector3>();
            if (sigil.moreMin != null) mins.AddRange(sigil.moreMin);
            if (sigil.moreMax != null) maxs.AddRange(sigil.moreMax);
            mins.Add(box.min);
            maxs.Add(box.max);
            sigil.moreMin = mins.ToArray();
            sigil.moreMax = maxs.ToArray();
        }

        /// <summary>Every cell you can walk to from 'from' without crossing a gate cell.</summary>
        private static HashSet<Vector2Int> DungeonInside(ZoneGrid g, Vector2Int from, HashSet<Vector2Int> gates)
        {
            var inside = new HashSet<Vector2Int> { from };
            var queue = new Queue<Vector2Int>();
            queue.Enqueue(from);
            while (queue.Count > 0)
            {
                var p = queue.Dequeue();
                foreach (var d in ZoneGrid.Dirs)
                {
                    var n = p + d;
                    if (n.x < 0 || n.y < 0 || n.x >= g.width || n.y >= g.height || inside.Contains(n) || gates.Contains(n) || !g.Walkable(n.x, n.y)) continue;
                    inside.Add(n);
                    queue.Enqueue(n);
                }
            }
            return inside;
        }

        /// <summary>
        /// A dungeon sigil's plates, in 'parent's frame: a glowing rune circle at 'centre' with four pads round it (the
        /// first 'padAngle' degrees round from the parent's +Z, then every quarter turn), a rune stone in the middle with
        /// a gem turning over it (the easy thing to click: the pads are at your feet), the status sign over the side nearer
        /// the way in ('face' points at it), and the spot you come out at, 'outsideBack' metres back from the middle,
        /// facing it. Returns the sigil's root.
        /// </summary>
        private static Transform DungeonSigilPlates(Transform parent, Vector3 centre, Vector3 face, float padAngle, string name, ZoneDefinition z, float outsideBack, out Transform[] pads, out Renderer[] padRenderers, out GameObject runeStone, out Text status,
            out Transform outside, out Material idle, out Material taken)
        {
            Transform sigilRoot = Child(parent, "DungeonSigil", centre + new Vector3(0, RingLift, 0));
            Color purple = new Color(0.65f, 0.4f, 1f);
            FlatDecal(sigilRoot, "SigilRunes", Vector3.zero, 5.4f,
                CutoutMat("DungeonSigilRunes", PixelTexture(TexturesDir + "/DuelCircleRunes.png"), purple, purple * 0.8f));
            FlatDecal(sigilRoot, "SigilCore", new Vector3(0, 0.015f, 0), 3.2f,
                CutoutMat("DungeonSigilCore", PixelTexture(TexturesDir + "/DuelCircleSigil.png"), purple, purple * 0.6f));
            Texture2D padTex = PixelTexture(TexturesDir + "/DuelSeatRing.png");
            idle = CutoutMat("DungeonPadIdle", padTex, new Color(0.6f, 0.55f, 0.75f), new Color(0.2f, 0.15f, 0.3f));
            taken = CutoutMat("DungeonPadTaken", padTex, new Color(1f, 0.85f, 0.4f), new Color(1f, 0.75f, 0.3f) * 1.4f);
            pads = new Transform[DungeonSigil.PADS];
            padRenderers = new Renderer[DungeonSigil.PADS];
            for (int i = 0; i < DungeonSigil.PADS; i++)
            {
                Vector3 dir = Quaternion.Euler(0, padAngle + i * 90f, 0) * Vector3.forward;
                pads[i] = Child(sigilRoot, "Pad" + i, dir * 2.4f);
                padRenderers[i] = FlatDecal(pads[i], "PadRing", new Vector3(0, 0.03f, 0), 1.8f, idle).GetComponent<Renderer>();
            }
            runeStone = Waystone(sigilRoot, z);
            FxAt(sigilRoot, "Crystal", "Shard", new Vector3(0, 2.0f, 0), new Vector3(0.5f, 0.85f, 0.5f), PMat("Crystal_Dungeon", purple, 1f, purple * 0.6f), Quaternion.identity);
            // Canvas +Z = the way the viewer looks: someone at the sigil looking at the way in.
            Quaternion toFace = Quaternion.LookRotation(face);
            status = WorldText(parent, "DungeonStatus", centre + new Vector3(0, 3.4f, 0) + face * 1.5f, toFace, new Vector2(1500, 260), 0.0045f, name, 44);
            status.color = new Color(0.85f, 0.75f, 1f);
            outside = Child(parent, "DungeonOutside", centre - face * outsideBack + new Vector3(0, 0.1f, 0));
            outside.localRotation = toFace;
            return sigilRoot;
        }

        /// <summary>The stone in the middle of a dungeon's sigil, to click: made of what the place it leads to is made of.</summary>
        private static GameObject Waystone(Transform parent, ZoneDefinition z)
        {
            string family = "Keep";
            object[] wear;
            switch (DungeonLookFor(z))
            {
                case DungeonLook.TimberMine: family = "Pit"; wear = MineWear(z); break;
                case DungeonLook.IronFortress: family = "Fort"; wear = FortWear(z); break;
                case DungeonLook.SiphonWorks: family = "Siphon"; wear = SiphonWear(); break;
                case DungeonLook.GildedCasino: family = "Casino"; wear = CasinoWear(z); break;
                default: wear = KeepWear(); break;
            }
            var go = Solid(Model(parent, family + "/Waystone", Vector3.zero, 0f, 1f, wear));
            go.name = "RuneStone";
            return go;
        }

        /// <summary>The ways out painted inside: a glowing doorway on each exit cell, facing back the way the party came; click it to leave.</summary>
        private static void DungeonExits(Transform root, ZoneGrid g, List<Vector2Int> exits, Vector3 away, DungeonSigil sigil, string name,
            Material stone, Material gold, List<UdonSharpBehaviour> behaviours, List<HubMark> marks = null)
        {
            Material glow = VeilMat("WayOut", new Color(0.65f, 0.4f, 1f), new Color(0.13f, 0.06f, 0.32f));
            UdonBehaviour target = UdonSharpEditorUtility.GetBackingUdonBehaviour(sigil);
            away.y = 0f;
            if (away.sqrMagnitude < 0.01f) away = Vector3.forward;
            var at = new List<KeyValuePair<Vector3, Quaternion>>();
            foreach (var c in exits) at.Add(new KeyValuePair<Vector3, Quaternion>(g.Local(c), Quaternion.LookRotation(-away.normalized)));
            if (marks != null) foreach (var m in marks) at.Add(new KeyValuePair<Vector3, Quaternion>(m.pos, m.Rot));
            foreach (var q in at)
            {
                Transform door = Child(root, "DungeonExit", q.Key);
                door.localRotation = q.Value;
                GameObject veil = ExitVeil(door, stone, gold, glow);
                var relay = UdonSharpUndo.AddComponent<EventRelay>(veil);
                relay.target = sigil;
                relay.eventName = nameof(DungeonSigil.LeaveDungeon);
                UdonBehaviour backing = UdonSharpEditorUtility.GetBackingUdonBehaviour(relay);
                if (backing != null) backing.interactText = "Leave " + name;
                behaviours.Add(relay);
                WorldText(door, "ExitSign", new Vector3(0, 4.2f, -0.3f), Quaternion.identity, new Vector2(1000, 160), 0.004f, "Leave " + name + " (click)", 44)
                    .color = new Color(0.85f, 0.75f, 1f);
            }
            if (at.Count > 0 && target == null) Debug.LogWarning("[WizardsVRC World] Couldn't wire the dungeon exits of " + name + ".");
        }
    }
}
