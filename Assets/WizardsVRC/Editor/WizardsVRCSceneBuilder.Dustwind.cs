using System.Collections.Generic;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Dustwind's (World 2) dressing and bodies: the props a Dustwind map places with point looks (barrels, cattle cars, the
    /// stagecoach, ore carts, water towers, windmills, rail lines, gravestones, Warden stones, drill rigs, a locomotive,
    /// the town pump), board-and-batten shops for the boomtowns, and the creature shapes the plan asks for (the
    /// tumbleweed, the cactus, the Juggernaut and the ghost train). Everything is primitives, like the rest of the world.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>True for Dustwind's street styles (their props, shops and bodies are Western).</summary>
        private static bool IsFrontierStyle(ZoneDefinition z)
        {
            return z != null && (z.textureStyle == ZoneTextureStyle.Desert || z.textureStyle == ZoneTextureStyle.Boomtown || z.textureStyle == ZoneTextureStyle.Mine);
        }

        // ================================================================== point looks

        /// <summary>The axis (local) a prop on this cell lines up with: along neighbouring cells with the same symbol or rails.</summary>
        private static Vector3 PropAxis(ZoneGrid g, Vector2Int cell, char symbol, char rails)
        {
            bool ns = false, ew = false;
            foreach (var d in ZoneGrid.Dirs)
            {
                char c = g.At(cell.x + d.x, cell.y + d.y);
                if (c != symbol && (rails == '\0' || c != rails)) continue;
                if (d.x != 0) ew = true; else ns = true;
            }
            if (ew && !ns) return Vector3.right;
            if (ns) return Vector3.forward;
            // Nothing to line up with: face the nearest road.
            Vector3 open = OpenFront(g, cell);
            return Mathf.Abs(open.x) > Mathf.Abs(open.z) ? Vector3.forward : Vector3.right;
        }

        /// <summary>The map symbol of the zone's rail-line points (Rails look), or '\0'.</summary>
        private static char RailSymbol(ZoneDefinition z)
        {
            if (z == null || z.points == null) return '\0';
            foreach (var p in z.points) if (p != null && p.look == ZonePointLook.Rails) return p.Symbol;
            return '\0';
        }

        /// <summary>
        /// Builds one of Dustwind's point looks on its cell (holder sits on the cell's middle). Returns what you click for an
        /// Interact point (null: a click box is made for you). labelY is where the point's label floats.
        /// </summary>
        private static GameObject DustwindLook(Transform holder, ZoneGrid g, Vector2Int cell, ZonePoint p, ref float labelY)
        {
            var z = g.zone;
            float cs = g.cell;
            Material timber = TimberMat();
            var stone = PsxTexMat("WardenStone", new Color(0.66f, 0.56f, 0.46f), TileTexture(TerrainTexDir + "/RedRock.png"), 1.2f);
            char rails = RailSymbol(z);
            float hash = g.Hash(cell.x, cell.y, 61);
            switch (p.look)
            {
                case ZonePointLook.Barrel:
                {
                    // Two or three barrels and a crate.
                    int n = 2 + (hash > 0.5f ? 1 : 0);
                    GameObject first = null;
                    for (int k = 0; k < n; k++)
                    {
                        Vector3 at = Quaternion.Euler(0, k * 120f + hash * 90f, 0) * new Vector3(0, 0, 0.9f);
                        var b = Solid(Model(holder, "Street/Barrel", at, k * 70f, 1.12f));
                        if (first == null) first = b;
                    }
                    labelY = 2f;
                    return first;
                }
                case ZonePointLook.Wagon:
                case ZonePointLook.Locomotive:
                {
                    Vector3 axis = PropAxis(g, cell, p.Symbol, rails);
                    Quaternion rot = Quaternion.LookRotation(axis);
                    if (rails != '\0' && (g.At(cell.x, cell.y - 1) == rails || g.At(cell.x, cell.y + 1) == rails || g.At(cell.x - 1, cell.y) == rails || g.At(cell.x + 1, cell.y) == rails))
                        RailSegment(holder, axis, cs);
                    if (p.look == ZonePointLook.Locomotive)
                    {
                        var engine = LocomotiveShape(holder, rot, new Color(0.42f, 0.42f, 0.5f), new Color(0.9f, 0.68f, 0.28f),
                            new Tint(new Color(1f, 0.6f, 0.25f), 0.9f), cs * 1.1f);
                        var box = engine.AddComponent<BoxCollider>();
                        box.center = new Vector3(0, 1.8f, 0);
                        box.size = new Vector3(2.8f, 3.6f, cs * 1.1f);
                        labelY = 6f;
                        return engine;
                    }
                    // A slatted cattle car on four wheels.
                    var body = Solid(Model(holder, "Sight/CattleCar", Vector3.zero, rot, new Vector3(1f, 1f, cs * 0.85f / 6f)), 0.95f);
                    labelY = 4.5f;
                    return body;
                }
                case ZonePointLook.Stagecoach:
                {
                    Vector3 front = OpenFront(g, cell);
                    var body = Solid(Model(holder, "Sight/Stagecoach", Vector3.zero, Quaternion.LookRotation(Vector3.Cross(Vector3.up, front)), Vector3.one, "Glow", new Tint(new Color(1f, 0.8f, 0.45f), 0.4f)), 0.9f);
                    labelY = 3.6f;
                    return body;
                }
                case ZonePointLook.OreCart:
                {
                    Vector3 axis = PropAxis(g, cell, p.Symbol, rails);
                    var cart = Child(holder, "OreCart", Vector3.zero);
                    cart.localRotation = Quaternion.LookRotation(axis);
                    RailSegment(cart, Vector3.forward, cs * 0.6f);
                    var tub = Solid(Model(cart, "Street/OreCart", new Vector3(0, 0.24f, 0), 90f, 1.15f));
                    labelY = 2.5f;
                    return tub;
                }
                case ZonePointLook.WaterTower:
                    WaterTower(holder, Vector3.zero, timber, PsxTexMat("TowerShingles", new Color(0.45f, 0.3f, 0.22f), TileTexture(StreetTexDir + "/Shingles.png"), 1.6f), true);
                    labelY = 12f;
                    return null;
                case ZonePointLook.Windmill:
                    Windmill(holder, Vector3.zero, Quaternion.LookRotation(OpenFront(g, cell)));
                    TrunkCollider(holder, Vector3.zero, 1.3f, 5f);
                    labelY = 12f;
                    return null;
                case ZonePointLook.Rails:
                {
                    // Along every neighbour that's also track (straight runs, corners and junctions all just work).
                    bool any = false;
                    foreach (var d in ZoneGrid.Dirs)
                    {
                        char c = g.At(cell.x + d.x, cell.y + d.y);
                        if (c != p.Symbol && !IsRailProp(z, c)) continue;
                        Vector3 dir = ZoneGrid.ToLocalDir(d);
                        var half = Child(holder, "RailHalf", dir * (cs * 0.25f));
                        RailSegment(half, dir, cs * 0.5f);
                        any = true;
                    }
                    if (!any) RailSegment(holder, Vector3.forward, cs);
                    return null;
                }
                case ZonePointLook.Gravestone:
                {
                    Quaternion face = Quaternion.LookRotation(OpenFront(g, cell)) * Quaternion.Euler(0, (hash - 0.5f) * 20f, (hash - 0.5f) * 8f);
                    var slab = Solid(Model(holder, "Street/Headstone" + (hash > 0.5f ? 1 : 0), Vector3.zero, face, Vector3.one * 1.5f));
                    Model(holder, "Sight/GraveMound", face * Vector3.back * 0.3f, face * Quaternion.Euler(0, 180f, 0), Vector3.one);
                    labelY = 2.4f;
                    return slab;
                }
                case ZonePointLook.StandingStone:
                {
                    // (An Interact stone's carved spiral glows; the others' are only carved.)
                    var rock = Solid(Model(holder, "Sight/StandingStone" + (hash > 0.5f ? 1 : 0), Vector3.zero, Quaternion.Euler((hash - 0.5f) * 8f, hash * 360f, (hash - 0.5f) * 6f), Vector3.one, "Rock", stone,
                        "Glow", p.kind == ZonePointKind.Interact ? new Tint(new Color(1f, 0.7f, 0.3f), 1f) : new Tint(new Color(0.5f, 0.38f, 0.3f), 0f)), 0.85f);
                    labelY = 5.4f;
                    return rock;
                }
                case ZonePointLook.DrillRig:
                {
                    // A derrick like a stork on four legs, its bit in the ground, a boiler on wheels beside it to click.
                    Model(holder, "Sight/DrillRig", Vector3.zero);
                    SolidBox(holder, "RigBox", new Vector3(0, 2f, 0), new Vector3(3f, 4f, 3f), Quaternion.identity);
                    var boiler = SolidBox(holder, "RigBoiler", new Vector3(2.3f, 1.3f, 0), new Vector3(1.5f, 2.6f, 1.7f), Quaternion.identity);
                    labelY = 10.4f;
                    return boiler;
                }
                case ZonePointLook.WaterPump:
                {
                    // A hand pump like a heron bent to drink, a hollow log under its beak.
                    var body = Solid(Model(holder, "Sight/WaterPump", Vector3.zero, Quaternion.LookRotation(OpenFront(g, cell)), Vector3.one), 0.8f);
                    labelY = 2.9f;
                    return body;
                }
            }
            return null;
        }

        /// <summary>True when the symbol is a rail-line point or a prop that sits on rails (cattle cars, locomotives).</summary>
        private static bool IsRailProp(ZoneDefinition z, char c)
        {
            if (z == null || z.points == null) return false;
            foreach (var p in z.points)
                if (p != null && p.Symbol == c && (p.look == ZonePointLook.Rails || p.look == ZonePointLook.Wagon || p.look == ZonePointLook.Locomotive)) return true;
            return false;
        }

        /// <summary>A length of narrow track centred on the parent: sleepers no two alike on a bed of stones, two spiked rails.</summary>
        private static void RailSegment(Transform parent, Vector3 dir, float length)
        {
            Model(parent, "Sight/Track", Vector3.zero, Quaternion.LookRotation(dir), new Vector3(1f, 1f, length / 4f));
        }

        /// <summary>
        /// A steam engine pointing along rot's forward, 'length' long: armoured, with a catfish's whiskers and one eye of a lamp
        /// (Models/Sight/Locomotive), in the iron, trim and glow given. Returns its root (no colliders).
        /// </summary>
        private static GameObject LocomotiveShape(Transform parent, Quaternion rot, Color iron, Color trim, Tint glow, float length)
        {
            var t = Child(parent, "Locomotive", Vector3.zero);
            t.localRotation = rot;
            Model(t, "Sight/Locomotive", Vector3.zero, Quaternion.identity, new Vector3(1f, 1f, length / 7.5f), "Paint", iron, "Trim", trim, "Glow", glow);
            return t.gameObject;
        }

        // ================================================================== boomtown shops

        /// <summary>
        /// A boomtown shop over its block: the board building with its false front and porch (FrontierHouse), the shop's
        /// name across the false front, and the shop counter out on the boardwalk.
        /// </summary>
        private static void FrontierShop(Transform root, ZoneGrid g, ZoneLandmark l, int index, Material gold, Material window, Material wood)
        {
            var fp = g.Footprint(l.Symbol);
            if (fp.width == 0) return;
            // Its boards painted its own colour, whatever the street's.
            Color[] paints = { new Color(0.78f, 0.6f, 0.42f), new Color(0.55f, 0.62f, 0.7f), new Color(0.75f, 0.5f, 0.42f), new Color(0.62f, 0.68f, 0.5f) };
            var mats = HouseMatsFor(g.zone);
            mats.kit = "Front";
            mats.wall = new[] { PsxTexMat("ShopBoards" + index % paints.Length, paints[index % paints.Length], TileTexture(StreetTexDir + "/Clapboard.png"), 3f) };
            mats.roof = PsxTexMat("ShopShingles", new Color(0.45f, 0.3f, 0.22f), TileTexture(StreetTexDir + "/Shingles.png"), 2.6f);
            LoneHouse(root, g, g.zone, fp, index, mats);
            Vector2Int fd = g.FrontSide(fp);
            Vector3 front = fd == Vector2Int.zero ? Vector3.back : ZoneGrid.ToLocalDir(fd);
            Vector3 c = RectCenter(g, fp);
            float depth = (Mathf.Abs(front.x) > 0.5f ? fp.width : fp.height) * g.cell;
            float width = (Mathf.Abs(front.x) > 0.5f ? fp.height : fp.width) * g.cell;
            Vector3 face = c + front * (depth / 2f);
            ShopCounter(root, face + front * 0.3f, front, l.label, index);
            if (!string.IsNullOrEmpty(l.label))
            {
                var sign = WorldText(root, "ShopName", face + front * 0.4f + new Vector3(0, 7.2f, 0), Quaternion.LookRotation(-front), new Vector2(Mathf.Max(600f, width * 120f), 160), 0.006f,
                    l.label.ToUpperInvariant(), 64);
                sign.color = new Color(0.98f, 0.88f, 0.55f);
                DressSign(sign, Mathf.Max(560f, width * 115f), 150f);
            }
        }
    }
}
