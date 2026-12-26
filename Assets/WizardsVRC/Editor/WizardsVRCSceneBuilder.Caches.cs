using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;
using VRC.Udon;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Treasure caches (Cache landmarks): the payoff at the end of a side alley. A chest on a low plinth with its back to
    /// the alley's end wall, a glint turning over it and its name on a little sign; click it for gold (TreasureCache). Each
    /// world's caches look like its streets: an iron-bound chest in Starfall, a strongbox in Dustwind, a riveted kobold
    /// lockbox with a neon tag in Bigdig.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static readonly string[] CacheNamesW1 = { "Hidden chest", "Forgotten coffer", "Lost satchel" };
        private static readonly string[] CacheNamesW2 = { "Buried strongbox", "Outlaw's stash", "Prospector's cache" };
        private static readonly string[] CacheNamesW3 = { "Smuggler's lockbox", "Kobold nest egg", "Forgotten payroll" };

        private static void BuildCaches(Transform root, ZoneGrid g, ZoneDefinition z, PlayerState playerState, WorldBuild wb, Material wood, Material glow)
        {
            if (z.landmarks == null) return;
            int n = 0;
            foreach (var l in z.landmarks)
            {
                if (l == null || l.kind != LandmarkKind.Cache) continue;
                foreach (var cell in g.Find(l.Symbol))
                {
                    string[] names = z.world >= 3 ? CacheNamesW3 : z.world == 2 ? CacheNamesW2 : CacheNamesW1;
                    string name = string.IsNullOrEmpty(l.label) ? names[(cell.x * 7 + cell.y * 3) % names.Length] : l.label;
                    BuildCache(root, g, z, cell, name, n++, playerState, wb, glow);
                }
            }
        }

        private static void BuildCache(Transform root, ZoneGrid g, ZoneDefinition z, Vector2Int cell, string name, int index, PlayerState playerState,
            WorldBuild wb, Material glow, HubMark at = null)
        {
            // (On a street's own paper it stands where its mark is, its front the way that faces.)
            Vector3 open = at != null ? at.Forward : OpenFront(g, cell);
            Vector3 p = at != null ? at.pos : g.Local(cell) - open * (g.cell * 0.28f);
            var site = Child(root, "Cache" + index, p);
            site.localRotation = Quaternion.LookRotation(open);   // the chest's front (local +Z) faces the way you came
            bool undercity = z.textureStyle == ZoneTextureStyle.Undercity;
            bool desert = z.world == 2;
            // 0 an oaken chest with teeth, 1 a strongbox roped in brass, 2 a steel one with a dial (Models/Sight).
            int kind = undercity ? 2 : desert ? 1 : 0;
            var gem = new Tint(new Color(0.5f, 0.85f, 1f), 0.4f);
            Model(site, "Sight/ChestPlinth", Vector3.zero, 0f, 1f, "Rock", Color.Lerp(z.lowWallColor, new Color(0.45f, 0.43f, 0.42f), 0.5f), "Leaf", new Color(0.4f, 0.65f, 0.3f), "Tuft", new Color(0.4f, 0.65f, 0.3f));
            Model(site, "Sight/ChestBox" + kind, Vector3.zero, 0f, 1f, "Crystal", gem);
            // The lid hinges at the back edge.
            var lid = Child(site, "LidHinge", new Vector3(0, 0.94f, -0.43f));
            Model(lid, "Sight/ChestLid" + kind, Vector3.zero);
            var glint = FxAt(site, "Glint", "Mote", new Vector3(0, 1.75f, 0), Vector3.one * 0.5f, glow, Quaternion.identity);
            var hit = site.gameObject.AddComponent<BoxCollider>();
            hit.center = new Vector3(0, 0.7f, 0);
            hit.size = new Vector3(1.9f, 1.4f, 1.3f);

            var label = WorldText(site, "CacheSign", new Vector3(0, 2.45f, 0), Quaternion.identity, new Vector2(900, 200), 0.0035f, name, 42);
            DressSign(label, 0f, 160f, false);

            var cache = UdonSharpUndo.AddComponent<TreasureCache>(site.gameObject);
            cache.playerState = playerState;
            cache.cacheName = name;
            // About two or three of the street's fights' worth of gold.
            int lo = z.world >= 3 ? 90 : z.world == 2 ? 50 : 20;
            cache.goldMin = lo;
            cache.goldMax = lo * 2;
            cache.refillSeconds = 1200f;
            cache.lid = lid;
            cache.glint = glint;
            cache.label = label;
            UdonBehaviour backing = UdonSharpEditorUtility.GetBackingUdonBehaviour(cache);
            if (backing != null) backing.interactText = "Open the " + name.ToLowerInvariant();
            wb.behaviours.Add(cache);
            wb.caches.Add(cache);
        }
    }
}
