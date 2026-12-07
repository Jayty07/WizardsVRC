using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Each dungeon's own scenery. A dungeon (a Dungeon Zone, or its inner part where a Dungeon Start is painted) gets one
    /// of five looks (ZoneDefinition.dungeonLook), and each look is a builder of its own, in its own file, that works a
    /// different way and shares no set piece with the others:
    ///   - Ruined Keep (DungeonArt.Keep.cs): the buildings round it become battlemented curtain walls with turrets at
    ///     their corners; pointed arch ribs stand across every narrow passage; a carpet runs from the way in to a throne
    ///     in an apse under a rose window. Laid out from the walls and the long axis.
    ///   - Timber Mine (DungeonArt.Mine.cs): a rock roof closes it in; a mine railway follows the way from the mouth to
    ///     every ring; stulls with lanterns cross the galleries; a headframe stands over the mouth and a smelter glows in
    ///     the end wall. Laid out from the paths through it.
    ///   - Iron Fortress (DungeonArt.Fortress.cs): the buildings round it become armour-plate bastions under spikes;
    ///     its longest wall is a war train on a raised track bed; watchtowers at the corners; a great drill in a derrick
    ///     over the end wall. Laid out from its outline.
    ///   - Siphon Works (DungeonArt.Siphon.cs): glowing channels in the floor run from vats along the walls to the last
    ///     boss's ring, where a great siphon hangs; mains fan out overhead from it back to every vat. Laid out from the
    ///     distance to that ring.
    ///   - Gilded Casino (DungeonArt.Casino.cs): carpet, velvet and gold on every wall, chandeliers, a wheel of fortune,
    ///     a round vault door, and a tower over the city. Laid out cell by cell.
    /// What they share is only how a dungeon is measured (this file): its cells, the buildings round it, its wall faces,
    /// where the last boss stands and the wall behind them.
    ///
    /// Rules every look keeps to, so nothing gets in the way of play:
    ///   - Standing things keep within 2.4 m of a wall: a duel ring needs the 3x3 cells round it open, so its circle
    ///     never comes nearer a wall than that. Anything bigger stands on the buildings round the dungeon, not the floor.
    ///   - Things on the floor are no more than 7 cm high (a duel ring's dais is 14 cm: it sits over them).
    ///   - Things overhead stay 9.6 m or more above the floor (as the casino's chandeliers always have).
    ///   - Nothing on or next to a cell with an NPC, a quest point, a landmark or the way in.
    /// Original designs throughout: nothing here copies another game's art, names or text.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>How far from a wall a standing thing may reach (see the rules above).</summary>
        private const float ArtWallReach = 2.4f;
        /// <summary>The lowest anything may hang over open floor.</summary>
        private const float ArtHeadroom = 9.6f;

        private class DungeonArtPlan
        {
            public DungeonLook look;
            public string name;
            /// <summary>The dungeon's walkable cells: its painted inner part, or the whole of a Dungeon Zone.</summary>
            public HashSet<Vector2Int> cells;
            /// <summary>Buildings ('#') touching those cells, corners included (not the tunnel home's footprint).</summary>
            public HashSet<Vector2Int> shell = new HashSet<Vector2Int>();
            /// <summary>The look builds those buildings itself (no houses are built there).</summary>
            public bool ownsShell;
            /// <summary>Where the party comes in, and the way they face there (flat, unit).</summary>
            public Vector2Int start;
            public Vector3 inward;
            /// <summary>The dungeon's gate cells, if it is an inner part (else empty).</summary>
            public List<Vector2Int> gates = new List<Vector2Int>();
            /// <summary>The last boss's ring cell (-1, -1 if there is no ring inside).</summary>
            public Vector2Int boss = new Vector2Int(-1, -1);
            /// <summary>The way from the boss to the wall behind them, and that wall's cell if it is a building (else -1, -1).</summary>
            public Vector2Int endDir = new Vector2Int(0, -1);
            public Vector2Int endWall = new Vector2Int(-1, -1);
            /// <summary>Steps on foot from the way in to each cell.</summary>
            public Dictionary<Vector2Int, int> steps;
            /// <summary>The highest floor inside (zone-local, the top of the paving).</summary>
            public float floor;
        }

        /// <summary>A wall face of a dungeon: 'cell' is inside, the next cell along 'dir' can't be walked on.</summary>
        private struct ArtFace
        {
            public Vector2Int cell, dir;
            /// <summary>The middle of the face at the inside cell's floor; the way into the room; the way along the wall.</summary>
            public Vector3 at, into, along;
            /// <summary>The cell behind it is a building ('#'), not a low wall, a tree or water.</summary>
            public bool building;
        }

        /// <summary>The cells of the dungeon being dressed by a look, for the street dressing to leave alone (null if none).</summary>
        private static HashSet<Vector2Int> _dungeonArtCells;

        private static DungeonLook DungeonLookFor(ZoneDefinition z)
        {
            if (z.dungeonLook != DungeonLook.Auto) return z.dungeonLook;
            switch (z.textureStyle)
            {
                case ZoneTextureStyle.Keep: return DungeonLook.RuinedKeep;
                case ZoneTextureStyle.Mine: return DungeonLook.TimberMine;
                case ZoneTextureStyle.Boomtown:
                case ZoneTextureStyle.Desert: return DungeonLook.IronFortress;
                case ZoneTextureStyle.Undercity:
                    return DungeonArtName(z).IndexOf("Casino", System.StringComparison.OrdinalIgnoreCase) >= 0 ? DungeonLook.GildedCasino : DungeonLook.SiphonWorks;
            }
            return DungeonLook.Plain;
        }

        /// <summary>The dungeon's name: its Dungeon Sigil landmark's label if one is painted, else the zone's.</summary>
        private static string DungeonArtName(ZoneDefinition z)
        {
            if (z.landmarks != null)
                foreach (var l in z.landmarks)
                    if (l != null && l.kind == LandmarkKind.DungeonSigil && !string.IsNullOrEmpty(l.label)) return l.label;
            return z.displayName ?? "";
        }

        /// <summary>
        /// Measures the zone's dungeon for its look (null if it has none, or its look is Plain). Called before the houses
        /// go up: the buildings a look builds itself are added to 'noHouse'.
        /// </summary>
        private static DungeonArtPlan PlanDungeonArt(ZoneGrid g, ZoneDefinition z, Vector2Int start, Vector3 openDir, HashSet<Vector2Int> noHouse)
        {
            _dungeonArtCells = null;
            if (z.isHub || z.isTown) return null;
            Vector2Int innerStart;
            Vector3 away;
            var cells = PaintedDungeonInside(g, z, out innerStart, out away);
            var plan = new DungeonArtPlan { start = innerStart, inward = away };
            if (cells == null)
            {
                if (!z.dungeonZone) return null;
                cells = DungeonInside(g, start, new HashSet<Vector2Int>());
                plan.start = start;
                plan.inward = openDir;
            }
            else if (z.landmarks != null)
            {
                foreach (var l in z.landmarks)
                    if (l != null && l.kind == LandmarkKind.DungeonGate) plan.gates.AddRange(g.Find(l.Symbol));
            }
            plan.look = DungeonLookFor(z);
            if (plan.look == DungeonLook.Plain || cells.Count < 4) return null;
            plan.cells = cells;
            plan.name = DungeonArtName(z);
            plan.floor = float.MinValue;
            foreach (var c in cells) plan.floor = Mathf.Max(plan.floor, g.Elevation(c.x, c.y) + Lift);
            plan.steps = ArtSteps(g, cells, plan.start);

            // The last boss: the scaling fight farthest on foot from the way in; failing that, the farthest ring of all.
            int best = -1;
            for (int pass = 0; pass < 2 && best < 0; pass++)
                foreach (var e in z.encounters)
                {
                    if (e == null || !ZoneGrid.IsRingDigit(e.Symbol) || (pass == 0 && !e.scaleWithParty)) continue;
                    foreach (var c in g.Find(e.Symbol))
                    {
                        int far;
                        if (!plan.steps.TryGetValue(c, out far) || far <= best) continue;
                        best = far;
                        plan.boss = c;
                    }
                }
            if (best >= 0)
            {
                // The wall behind them: straight on from the boss, the way that leads most directly away from the way in.
                Vector3 run = g.Local(plan.boss) - g.Local(plan.start);
                run.y = 0f;
                float bestDot = float.MinValue;
                foreach (var d in ZoneGrid.Dirs)
                {
                    float dot = Vector3.Dot(ZoneGrid.ToLocalDir(d), run.normalized);
                    if (dot > bestDot) { bestDot = dot; plan.endDir = d; }
                }
                Vector2Int w = plan.boss;
                while (cells.Contains(w)) w += plan.endDir;
                if (w.x >= 0 && w.y >= 0 && w.x < g.width && w.y < g.height && g.At(w.x, w.y) == '#' && !noHouse.Contains(w)) plan.endWall = w;
            }

            foreach (var c in cells)
                for (int dy = -1; dy <= 1; dy++)
                    for (int dx = -1; dx <= 1; dx++)
                    {
                        var n = new Vector2Int(c.x + dx, c.y + dy);
                        if (n.x < 0 || n.y < 0 || n.x >= g.width || n.y >= g.height || noHouse.Contains(n)) continue;
                        if (g.At(n.x, n.y) == '#') plan.shell.Add(n);
                    }
            // Who builds what: the keep and the fortress raise their own walls; the mine keeps its rock but hollows its
            // smelter out of the end wall; the works and the casino clad the walls that are there.
            plan.ownsShell = plan.look == DungeonLook.RuinedKeep || plan.look == DungeonLook.IronFortress;
            if (plan.ownsShell) foreach (var c in plan.shell) noHouse.Add(c);
            else if (plan.look == DungeonLook.TimberMine && plan.endWall.x >= 0) noHouse.Add(plan.endWall);
            _dungeonArtCells = cells;
            return plan;
        }

        /// <summary>Builds the dungeon's look. Called once the duel ring spots are known, just before the street is dressed.</summary>
        private static void BuildDungeonArt(Transform layout, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<Vector2Int> rings,
            HashSet<Vector2Int> stairCells)
        {
            if (plan == null) return;
            Transform holder = Child(layout, "DungeonArt", Vector3.zero);
            Transform fx = Child(layout, "DungeonArtFx", Vector3.zero);
            var faces = ArtFaces(g, plan.cells);
            switch (plan.look)
            {
                case DungeonLook.RuinedKeep: KeepArt(holder, fx, g, z, plan, faces, stairCells); break;
                case DungeonLook.TimberMine: MineArt(holder, fx, g, z, plan, faces, rings, stairCells); break;
                case DungeonLook.IronFortress: FortressArt(holder, fx, g, z, plan, faces, stairCells); break;
                case DungeonLook.SiphonWorks: SiphonArt(holder, fx, g, z, plan, faces, stairCells); break;
                case DungeonLook.GildedCasino: CasinoArt(holder, fx, g, z, plan, faces, stairCells); break;
            }
            int pieces = 0;
            foreach (var r in holder.GetComponentsInChildren<MeshRenderer>(true)) { r.gameObject.isStatic = true; pieces++; }
            int emitters = fx.GetComponentsInChildren<ParticleSystem>(true).Length;
            if (emitters > 0) DressFxCulling(fx, Mathf.Max(70f, z.detailDistance) * 1.25f);
            Debug.Log("[WizardsVRC World] " + plan.name + ": dungeon look " + plan.look + " over " + plan.cells.Count + " cells (" + pieces + " pieces, " +
                      emitters + " particle effects" + (plan.ownsShell ? ", " + plan.shell.Count + " buildings round it built as its own walls" : "") + ").");
        }

        // ------------------------------------------------------------------ measuring

        private static List<ArtFace> ArtFaces(ZoneGrid g, HashSet<Vector2Int> cells)
        {
            var list = new List<ArtFace>();
            float cs = g.cell;
            foreach (var c in cells)
                foreach (var d in ZoneGrid.Dirs)
                {
                    var n = c + d;
                    if (cells.Contains(n) || g.Walkable(n.x, n.y)) continue;   // (walkable but not inside: a way through to the rest of the zone)
                    Vector3 dir = ZoneGrid.ToLocalDir(d);
                    Vector3 at = g.Local(c) + dir * (cs * 0.5f);
                    at.y = g.Elevation(c.x, c.y) + Lift;
                    list.Add(new ArtFace { cell = c, dir = d, at = at, into = -dir, along = Vector3.Cross(Vector3.up, -dir), building = g.At(n.x, n.y) == '#' });
                }
            return list;
        }

        /// <summary>Steps on foot from 'from' to every cell of the set it can reach.</summary>
        private static Dictionary<Vector2Int, int> ArtSteps(ZoneGrid g, HashSet<Vector2Int> cells, Vector2Int from)
        {
            var steps = new Dictionary<Vector2Int, int>();
            if (!cells.Contains(from)) return steps;
            var queue = new Queue<Vector2Int>();
            steps[from] = 0;
            queue.Enqueue(from);
            while (queue.Count > 0)
            {
                var p = queue.Dequeue();
                foreach (var d in ZoneGrid.Dirs)
                {
                    var n = p + d;
                    if (!cells.Contains(n) || steps.ContainsKey(n)) continue;
                    steps[n] = steps[p] + 1;
                    queue.Enqueue(n);
                }
            }
            return steps;
        }

        /// <summary>
        /// The way on foot from where 'steps' was counted from to 'to', as cells in order, keeping straight for as long as
        /// it can (so it runs in long straight lines with few corners). Empty if 'to' can't be reached.
        /// </summary>
        private static List<Vector2Int> ArtWay(Dictionary<Vector2Int, int> steps, Vector2Int to)
        {
            var way = new List<Vector2Int>();
            int left;
            if (!steps.TryGetValue(to, out left)) return way;
            Vector2Int at = to, heading = Vector2Int.zero;
            way.Add(at);
            while (left > 0)
            {
                Vector2Int next = at;
                bool found = false;
                int s;
                if (heading != Vector2Int.zero && steps.TryGetValue(at + heading, out s) && s == left - 1) { next = at + heading; found = true; }
                else
                    foreach (var d in ZoneGrid.Dirs)
                        if (steps.TryGetValue(at + d, out s) && s == left - 1) { next = at + d; heading = d; found = true; break; }
                if (!found) break;
                at = next;
                left--;
                way.Add(at);
            }
            way.Reverse();
            return way;
        }

        /// <summary>A plain open cell with nothing special on it or beside it: the only kind a standing thing is set down in.</summary>
        private static bool ArtFree(ZoneGrid g, Vector2Int c, HashSet<Vector2Int> stairCells)
        {
            char ch = g.At(c.x, c.y);
            if (ch != '.' && ch != ',' && !ZoneGrid.IsPatrolLetter(ch)) return false;
            if (stairCells != null && stairCells.Contains(c)) return false;
            foreach (var d in ZoneGrid.Dirs)
            {
                char n = g.At(c.x + d.x, c.y + d.y);
                if (n == 'S' || g.IsCustom(n)) return false;
                if (stairCells != null && stairCells.Contains(c + d)) return false;
            }
            return true;
        }

        /// <summary>The two walls of an inside corner at this cell (two neighbours at right angles that are buildings), if it has one.</summary>
        private static bool ArtCorner(ZoneGrid g, Vector2Int c, out Vector3 dirA, out Vector3 dirB)
        {
            dirA = dirB = Vector3.zero;
            for (int i = 0; i < 4; i++)
            {
                Vector2Int a = ZoneGrid.Dirs[i], b = ZoneGrid.Dirs[(i + 1) % 4];
                if (g.At(c.x + a.x, c.y + a.y) != '#' || g.At(c.x + b.x, c.y + b.y) != '#') continue;
                dirA = ZoneGrid.ToLocalDir(a);
                dirB = ZoneGrid.ToLocalDir(b);
                return true;
            }
            return false;
        }

        /// <summary>One number for a pair of cells (or a cell and a direction moved to 1..3): for sets of track lengths, channels, wall faces.</summary>
        private static long ArtKey(Vector2Int a, Vector2Int b) { return ((long)a.x << 48) | ((long)a.y << 32) | ((long)b.x << 16) | (long)b.y; }

        /// <summary>A box from a to b (its long axis), 'wide' across and 'deep' the other way, with 'up' as near its second axis as can be.</summary>
        private static GameObject ArtBeam(Transform parent, string name, Vector3 a, Vector3 b, float wide, float deep, Material mat, Vector3 up, bool collide)
        {
            Vector3 d = b - a;
            if (d.sqrMagnitude < 0.0001f) d = Vector3.forward * 0.01f;
            Vector3 hint = Mathf.Abs(Vector3.Dot(d.normalized, up.normalized)) > 0.98f ? Vector3.Cross(d, Vector3.right + Vector3.forward * 0.3f) : up;
            return Deco(parent, PrimitiveType.Cube, name, (a + b) * 0.5f, new Vector3(wide, deep, d.magnitude), mat, Quaternion.LookRotation(d, hint), collide);
        }

        /// <summary>A round bar from a to b.</summary>
        private static GameObject ArtPipe(Transform parent, string name, Vector3 a, Vector3 b, float thick, Material mat)
        {
            Vector3 d = b - a;
            if (d.sqrMagnitude < 0.0001f) d = Vector3.up * 0.01f;
            return Shape(parent, name, CylMesh(), (a + b) * 0.5f, new Vector3(thick, d.magnitude * 0.5f, thick), mat, false, Quaternion.FromToRotation(Vector3.up, d.normalized));
        }

        /// <summary>The particle sprites the looks use (the street dressing's own: soft glow, spark, dot, puff, drip).</summary>
        private static Material ArtFxGlow() { return StreetFxMat("StreetFxGlow", AuraGlowTex, true); }
        private static Material ArtFxSpark() { return StreetFxMat("StreetFxSpark", AuraSparkTex, true); }
        private static Material ArtFxDot() { return StreetFxMat("StreetFxDot", AuraGlowTex, false); }
        private static Material ArtFxPuff() { return StreetFxMat("StreetFxPuff", StreetFxDir + "/Puff.png", false); }
        private static Material ArtFxDrip() { return StreetFxMat("StreetFxDrip", StreetFxDir + "/Drip.png", false); }
    }
}
