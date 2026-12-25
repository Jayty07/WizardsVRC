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
    ///   - Timber Mine (DungeonArt.Mine.cs): a cavern's roof closes over it, high in the caves and low in the galleries; a
    ///     mine railway follows the way from the mouth to every ring; timber sets with lanterns cross the galleries; a mole's
    ///     head stands over the mouth and a salamander of a furnace glows in the end wall. Laid out from the paths through it.
    ///   - Iron Fortress (DungeonArt.Fortress.cs): the buildings round it become armour-plate bastions under spikes;
    ///     its longest wall is a war train on a raised track bed, a boar's head on its engine; watchtowers at the corners;
    ///     a drill the shape of a great iron heron over the end wall. Laid out from its outline.
    ///   - Siphon Works (DungeonArt.Siphon.cs): glowing channels in the floor run from vats and stills to the last boss's
    ///     ring, where a brass jellyfish of a siphon hangs; mains run overhead to it from every vat. Laid out from the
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
            /// <summary>The way straight on from the way in, as a step on the map.</summary>
            public Vector2Int ahead;
            /// <summary>The ways through it, cell by cell, that nothing's set down on: on foot from the way in to the last boss, and whatever more a look adds.</summary>
            public readonly List<List<Vector2Int>> ways = new List<List<Vector2Int>>();
            /// <summary>It's a painted inner part of a zone, with a street or a camp outside it (not a whole zone).</summary>
            public bool inner;
            /// <summary>Its open halls and courts, biggest first: whole rectangles of floor at one height, five cells or more each way.</summary>
            public List<RectInt> rooms = new List<RectInt>();
            /// <summary>What stands out on the floor, away from the walls: pillars, wrecks, machines. Decided before the duel rings are laid, which keep clear of it.</summary>
            public readonly List<ArtThing> things = new List<ArtThing>();
        }

        /// <summary>Something standing out on a dungeon's floor: what it is, where, how much room it takes, and (a pillar) which corner of the map it's on.</summary>
        private struct ArtThing
        {
            public string what;
            public int kind;
            public Vector3 at;
            public float radius, yaw;
            public Vector2Int corner;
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
        /// <summary>What stands on that dungeon's floor (null if none): no duel ring is laid over it (StreetRingCells).</summary>
        private static List<ArtThing> _dungeonArtThings;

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
        private static DungeonArtPlan PlanDungeonArt(ZoneGrid g, ZoneDefinition z, Vector2Int start, Vector3 openDir, HashSet<Vector2Int> noHouse,
            HashSet<Vector2Int> stairCells)
        {
            _dungeonArtCells = null;
            _dungeonArtThings = null;
            if (z.isHub || z.isTown) return null;
            Vector2Int innerStart;
            Vector3 away;
            var cells = PaintedDungeonInside(g, z, out innerStart, out away);
            var plan = new DungeonArtPlan { start = innerStart, inward = away, inner = cells != null };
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
            // Who builds what: every look raises its own walls but the casino, which clads the ones that are there.
            plan.ownsShell = plan.look != DungeonLook.GildedCasino;
            if (plan.look == DungeonLook.TimberMine)        // (under its mountain nothing else is built)
                foreach (var c in cells)
                    for (int dy = -2; dy <= 2; dy++)
                        for (int dx = -2; dx <= 2; dx++)
                        {
                            var n = new Vector2Int(c.x + dx, c.y + dy);
                            if (n.x >= 0 && n.y >= 0 && n.x < g.width && n.y < g.height && g.At(n.x, n.y) == '#' && !noHouse.Contains(n)) plan.shell.Add(n);
                        }
            if (plan.ownsShell) foreach (var c in plan.shell) noHouse.Add(c);
            _dungeonArtCells = cells;

            float ahead = float.MinValue;
            foreach (var d in ZoneGrid.Dirs)
            {
                float dot = Vector3.Dot(ZoneGrid.ToLocalDir(d), plan.inward);
                if (dot > ahead) { ahead = dot; plan.ahead = d; }
            }
            plan.rooms = ArtRooms(g, cells, stairCells, 5);
            plan.ways.Add(ArtWay(plan.steps, plan.boss));
            switch (plan.look)
            {
                case DungeonLook.RuinedKeep: KeepThings(g, plan, stairCells); break;
                case DungeonLook.TimberMine: MineThings(g, z, plan, stairCells); break;
                case DungeonLook.IronFortress: FortressThings(g, plan, stairCells); break;
                case DungeonLook.SiphonWorks: SiphonThings(g, plan, stairCells); break;
            }
            _dungeonArtThings = plan.things;
            return plan;
        }

        /// <summary>The big open rectangles of a dungeon's floor, biggest first: each at one height, 'least' cells or more both ways, none overlapping.</summary>
        private static List<RectInt> ArtRooms(ZoneGrid g, HashSet<Vector2Int> cells, HashSet<Vector2Int> stairCells, int least)
        {
            var left = new HashSet<Vector2Int>(cells);
            left.ExceptWith(stairCells);
            var rooms = new List<RectInt>();
            while (true)
            {
                var best = new RectInt();
                int most = 0;
                foreach (var c in left)
                {
                    int level = g.Level(c), wide = 99;
                    for (int h = 1; ; h++)
                    {
                        int w = 0;
                        while (w < wide && left.Contains(new Vector2Int(c.x + w, c.y + h - 1)) && g.Level(c.x + w, c.y + h - 1) == level) w++;
                        wide = w;
                        if (wide < least) break;
                        if (h < least || (wide * h < most || (wide * h == most && (c.y > best.yMin || (c.y == best.yMin && c.x > best.xMin))))) continue;
                        most = wide * h;
                        best = new RectInt(c.x, c.y, wide, h);
                    }
                }
                if (most == 0) return rooms;
                rooms.Add(best);
                for (int y = best.yMin; y < best.yMax; y++)
                    for (int x = best.xMin; x < best.xMax; x++) left.Remove(new Vector2Int(x, y));
            }
        }

        /// <summary>
        /// How big a thing could stand at a spot on the floor (its radius, under 0 = none): clear of the walls and what's
        /// dressed along them, painted duel rings, patrols' paths, stairs and steps, anybody and anything of the quests',
        /// and whatever stands there already.
        /// </summary>
        private static float ArtRoomAt(ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, Vector3 p, float wallGap)
        {
            float cs = g.cell, free = 99f;
            int cx = Mathf.RoundToInt(p.x / cs + g.width * 0.5f - 0.5f), cy = Mathf.RoundToInt(g.height * 0.5f - 0.5f - p.z / cs), level = g.Level(cx, cy);
            for (int y = cy - 4; y <= cy + 4; y++)
                for (int x = cx - 4; x <= cx + 4; x++)
                {
                    var c = new Vector2Int(x, y);
                    Vector3 q = g.Local(c);
                    float dx = Mathf.Abs(q.x - p.x), dz = Mathf.Abs(q.z - p.z), mid = Mathf.Sqrt(dx * dx + dz * dz);
                    float ex = Mathf.Max(0f, dx - cs * 0.5f), ez = Mathf.Max(0f, dz - cs * 0.5f), edge = Mathf.Sqrt(ex * ex + ez * ez);
                    char ch = g.At(x, y);
                    if (!plan.cells.Contains(c)) { free = Mathf.Min(free, edge - wallGap); continue; }
                    if (g.Level(c) != level || stairCells.Contains(c)) free = Mathf.Min(free, edge - 0.5f);
                    if (ZoneGrid.IsRingDigit(ch)) free = Mathf.Min(free, mid - DuelCircleRadius - 0.5f);
                    else if (ch == 'S' || g.IsCustom(ch)) free = Mathf.Min(free, mid - 5f);
                    else if (ZoneGrid.IsPatrolLetter(ch))
                    {
                        free = Mathf.Min(free, mid - 2f);
                        foreach (var d in ZoneGrid.Dirs)
                        {
                            if (g.At(x + d.x, y + d.y) != ch) continue;
                            Vector3 run = ZoneGrid.ToLocalDir(d) * cs, to = p - q;
                            to.y = 0f;
                            free = Mathf.Min(free, (to - run * Mathf.Clamp01(Vector3.Dot(to, run) / (cs * cs))).magnitude - 2f);
                        }
                    }
                }
            foreach (var t in plan.things)
            {
                Vector3 d = t.at - p;
                d.y = 0f;
                free = Mathf.Min(free, d.magnitude - t.radius - 2.5f);
            }
            return free;
        }

        /// <summary>
        /// Sets things down in a room one after another, each where there's most room left for it (a little by chance), off
        /// the way through and facing it. items: what, which kind, how much room it takes. Stops where nothing fits. Returns how many.
        /// </summary>
        private static int ArtScatter(ZoneGrid g, DungeonArtPlan plan, HashSet<Vector2Int> stairCells, RectInt room, float wallGap, int salt, int most, params ArtThing[] items)
        {
            int set = 0;
            for (int i = 0; i < items.Length && set < most; i++)
            {
                float need = items[i].radius, best = 0f;
                Vector3 at = Vector3.zero, to = Vector3.forward;
                for (int y = room.yMin * 2; y <= room.yMax * 2 - 2; y++)
                    for (int x = room.xMin * 2; x <= room.xMax * 2 - 2; x++)
                    {
                        Vector3 p = (g.Local(x / 2, y / 2) + g.Local((x + 1) / 2, (y + 1) / 2)) * 0.5f;
                        Vector3 near;
                        if (ArtOffWay(g, plan, p, out near) < need + 2.4f) continue;
                        float free = Mathf.Min(ArtRoomAt(g, plan, stairCells, p, wallGap), need + 5f);
                        if (free < need) continue;
                        free += g.Hash(x, y, salt + i) * 2.5f;
                        if (free > best) { best = free; at = p; to = near - p; }
                    }
                if (best <= 0f) continue;
                var t = items[i];
                t.at = at + new Vector3(0, Lift, 0);
                to.y = 0f;
                t.yaw = to.sqrMagnitude > 0.01f ? Quaternion.LookRotation(to).eulerAngles.y + (g.Hash((int)at.x, (int)at.z, salt) - 0.5f) * 50f : 0f;
                plan.things.Add(t);
                set++;
            }
            return set;
        }

        private static ArtThing ArtItem(string what, int kind, float radius) { return new ArtThing { what = what, kind = kind, radius = radius }; }

        /// <summary>How far a spot is from the way through the dungeon, and the nearest point of it.</summary>
        private static float ArtOffWay(ZoneGrid g, DungeonArtPlan plan, Vector3 p, out Vector3 near)
        {
            float best = 999f;
            near = p + Vector3.forward;
            foreach (var way in plan.ways)
                for (int i = 0; i < way.Count; i++)
                {
                    Vector3 a = g.Local(way[i]), b = g.Local(way[Mathf.Min(i + 1, way.Count - 1)]), run = b - a, to = p - a;
                    run.y = to.y = 0f;
                    Vector3 q = a + run * (run.sqrMagnitude < 0.01f ? 0f : Mathf.Clamp01(Vector3.Dot(to, run) / run.sqrMagnitude)), d = p - q;
                    d.y = 0f;
                    if (d.magnitude < best) { best = d.magnitude; near = q; }
                }
            return best;
        }

        /// <summary>The middle of a map corner (where cells x, y and x + 1, y + 1 meet), on the floor there.</summary>
        private static Vector3 ArtCornerAt(ZoneGrid g, Vector2Int corner)
        {
            Vector3 p = (g.Local(corner) + g.Local(corner + Vector2Int.one)) * 0.5f;
            p.y = g.Elevation(corner.x, corner.y) + Lift;
            return p;
        }

        /// <summary>A smooth unevenness, 0 to 1, the same every time: a number at every whole step, blended between.</summary>
        private static float ArtRise(ZoneGrid g, float x, float y, int salt)
        {
            int x0 = Mathf.FloorToInt(x), y0 = Mathf.FloorToInt(y);
            float u = x - x0, v = y - y0;
            u = u * u * (3f - 2f * u);
            v = v * v * (3f - 2f * v);
            return Mathf.Lerp(Mathf.Lerp(g.Hash(x0, y0, salt), g.Hash(x0 + 1, y0, salt), u), Mathf.Lerp(g.Hash(x0, y0 + 1, salt), g.Hash(x0 + 1, y0 + 1, salt), u), v);
        }

        /// <summary>Whether a spot's free for something flat on the floor (r across from its middle): off the ways, clear of what stands there and what's been laid.</summary>
        private static bool ArtBare(ZoneGrid g, DungeonArtPlan plan, List<Vector3> laid, Vector3 p, float r)
        {
            foreach (var t in plan.things) { Vector3 d = t.at - p; d.y = 0f; if (d.magnitude < t.radius * 0.8f + r) return false; }
            foreach (var q in laid) if ((q - p).magnitude < r + 4f) return false;
            Vector3 near;
            return ArtOffWay(g, plan, p, out near) > r + 1.9f;
        }

        /// <summary>Something round to bump into: a pillar, a turret, a tank.</summary>
        private static GameObject SolidPost(Transform parent, string name, Vector3 foot, float radius, float height)
        {
            var go = Child(parent, name, foot).gameObject;
            go.isStatic = true;
            var post = go.AddComponent<CapsuleCollider>();      // (its round ends are under the floor and over its top)
            post.radius = radius;
            post.height = height + radius * 2f;
            post.center = new Vector3(0f, height * 0.5f, 0f);
            return go;
        }

        /// <summary>Builds the dungeon's look. Called once the duel ring spots are known, just before the street is dressed.</summary>
        private static void BuildDungeonArt(Transform layout, ZoneGrid g, ZoneDefinition z, DungeonArtPlan plan, List<Vector2Int> rings,
            HashSet<Vector2Int> stairCells)
        {
            _dungeonArtThings = null;
            if (plan == null) return;
            Transform holder = Child(layout, "DungeonArt", Vector3.zero);
            Transform fx = Child(layout, "DungeonArtFx", Vector3.zero);
            // Its lamps light it, and away from them it's dim (WizardsVRCSceneBuilder.LampLight.cs).
            _lampsHere = new LampPlace { root = layout.parent != null ? layout.parent : layout, g = g, cells = plan.inner ? plan.cells : null, gloom = ArtGloom(plan.look) };
            _lampPlaces.Add(_lampsHere);
            var faces = ArtFaces(g, plan.cells);
            switch (plan.look)
            {
                case DungeonLook.RuinedKeep: KeepArt(holder, fx, g, z, plan, faces, stairCells); break;
                case DungeonLook.TimberMine: MineArt(holder, fx, g, z, plan, faces, rings, stairCells); break;
                case DungeonLook.IronFortress: FortressArt(holder, fx, g, z, plan, faces, stairCells); break;
                case DungeonLook.SiphonWorks: SiphonArt(holder, fx, g, z, plan, faces, stairCells); break;
                case DungeonLook.GildedCasino: CasinoArt(holder, fx, g, z, plan, faces, stairCells); break;
            }
            _lampsHere = null;
            int pieces = 0;
            foreach (var r in holder.GetComponentsInChildren<MeshRenderer>(true)) { r.gameObject.isStatic = true; pieces++; }
            int emitters = fx.GetComponentsInChildren<ParticleSystem>(true).Length;
            if (emitters > 0) DressFxCulling(fx, Mathf.Max(70f, z.detailDistance) * 1.25f);
            Debug.Log("[WizardsVRC World] " + plan.name + ": dungeon look " + plan.look + " over " + plan.cells.Count + " cells (" + pieces + " pieces, " +
                      emitters + " particle effects" + (plan.ownsShell ? ", " + plan.shell.Count + " buildings round it built as its own walls" : "") + ").");
        }

        /// <summary>How dark it is in a dungeon away from its lamps (multiplied into the light on everything there).</summary>
        private static Color ArtGloom(DungeonLook look)
        {
            switch (look)
            {
                case DungeonLook.RuinedKeep: return new Color(0.82f, 0.76f, 0.94f);
                case DungeonLook.TimberMine: return new Color(0.5f, 0.46f, 0.52f);
                case DungeonLook.IronFortress: return new Color(0.78f, 0.74f, 0.84f);
                case DungeonLook.SiphonWorks: return new Color(0.56f, 0.55f, 0.6f);
                default: return Color.white;
            }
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

        /// <summary>Whether a wall can be seen from that side: anything but another building stands there (a low wall, a bed, a tree).</summary>
        private static bool ArtOpen(ZoneGrid g, Vector2Int c)
        {
            return c.x >= 0 && c.y >= 0 && c.x < g.width && c.y < g.height && g.At(c.x, c.y) != '#';
        }

        /// <summary>A cell with the way in, an NPC, a quest point or a landmark on it.</summary>
        private static bool ArtSpecial(ZoneGrid g, Vector2Int c)
        {
            char ch = g.At(c.x, c.y);
            return ch == 'S' || g.IsCustom(ch);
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
