using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEditor;
using UnityEngine;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// What the Blender models are made from (Tools/blender): every character's look and every monster's kind, as the
    /// builder worked them out in the last rebuild, written to Tools/blender/specs as JSON. After changing a look or adding
    /// a character or monster: rebuild, WizardsVRC > Export > Model Specs, then run Tools/blender/build.py for it.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string SpecDir = "Tools/blender/specs";
        private static readonly SortedDictionary<string, NpcLook> _lookSpecs = new SortedDictionary<string, NpcLook>(System.StringComparer.Ordinal);
        /// <summary>The summoning spells of the last rebuild: id -> their place in the card tables.</summary>
        private static readonly SortedDictionary<string, int> _spellSpecs = new SortedDictionary<string, int>(System.StringComparer.Ordinal);
        private static readonly SortedDictionary<string, MonsterEntry> _monsterSpecs = new SortedDictionary<string, MonsterEntry>(System.StringComparer.Ordinal);

        /// <summary>The name a character's model goes by: its own look's, whichever body (or stand-in) wears it.</summary>
        private static string LookKey(string bodyName, NpcLook L)
        {
            if (string.IsNullOrEmpty(L.modelKey))
            {
                string n = bodyName;
                foreach (string cut in new[] { "NPC_", "StandIn_" }) if (n.StartsWith(cut)) n = n.Substring(cut.Length);
                L.modelKey = n;
            }
            _lookSpecs[L.modelKey] = L;
            return L.modelKey;
        }

        [MenuItem("WizardsVRC/Export/Model Specs (for Tools/blender)")]
        private static void ExportModelSpecs()
        {
            if (_lookSpecs.Count == 0)
            {
                Debug.LogWarning("[WizardsVRC] Rebuild the scene first: the specs are written from the last rebuild.");
                return;
            }
            Directory.CreateDirectory(SpecDir);
            File.WriteAllText(SpecDir + "/people.json", SpecJson(_lookSpecs));
            var kinds = new SortedDictionary<string, object>(System.StringComparer.Ordinal);
            foreach (var kv in _monsterSpecs)
            {
                MonsterEntry e = kv.Value;
                kinds[kv.Key] = new Dictionary<string, object>
                {
                    { "id", e.id }, { "name", e.name }, { "type", e.creatureType }, { "school", e.school.ToString() }, { "boss", e.isBoss }, { "scale", e.bodyScale },
                    { "color", e.bodyColor }, { "notes", e.notes }, { "look", LookFor(e) },
                };
            }
            File.WriteAllText(SpecDir + "/monsters.json", SpecJson(kinds));
            var spells = new SortedDictionary<string, object>(System.StringComparer.Ordinal);
            var db = Object.FindObjectOfType<CardDatabase>();
            foreach (var kv in _spellSpecs)
                if (db != null)
                    spells[kv.Key] = new Dictionary<string, object>
                    {
                        { "id", db.ids[kv.Value] }, { "name", db.names[kv.Value] }, { "school", db.schools[kv.Value] }, { "color", SpellSchoolColor(db.schools[kv.Value]) },
                        { "kind", SpellLookFor(db, kv.Value).creature.kind.ToString() }, { "pips", db.pipCosts[kv.Value] },
                    };
            if (spells.Count > 0) File.WriteAllText(SpecDir + "/summons.json", SpecJson(spells));
            Debug.Log("[WizardsVRC] Wrote " + _lookSpecs.Count + " looks and " + _monsterSpecs.Count + " monsters to " + SpecDir + ".");
        }

        /// <summary>
        /// Who and what is in every zone, for the scripts that lay the streets out (Tools/blender/way_*.py): they check that everybody
        /// and everything a quest needs has a place. After adding a person, a quest point or a fight to a street: export these, give it
        /// a place in the street's script, and run Tools/blender/build.py streets for it.
        /// </summary>
        [MenuItem("WizardsVRC/Export/Zone Specs (for Tools/blender)")]
        private static void ExportZoneSpecs()
        {
            var data = WorldDataStore.Load();
            var kinds = new Dictionary<int, MonsterEntry>();
            if (data.monsters != null) foreach (var m in data.monsters.monsters) if (m != null) kinds[m.id] = m;
            var zones = new SortedDictionary<string, object>(System.StringComparer.Ordinal);
            foreach (var z in data.zones)
            {
                if (z == null || !z.includeInBuild) continue;
                // (how many of each quest point the longest step wants, and how many the map has)
                var g = new ZoneGrid(z);
                var need = new Dictionary<string, int>();
                foreach (var ql in data.questlines)
                    if (ql != null)
                        foreach (var q in ql.quests)
                            if (q != null)
                                foreach (var st in q.steps)
                                {
                                    int n;
                                    if (st != null && !string.IsNullOrEmpty(st.point) && (st.kind == QuestStepKind.Interact || st.kind == QuestStepKind.Explore))
                                        need[st.point] = Mathf.Max(Mathf.Max(1, st.count), need.TryGetValue(st.point, out n) ? n : 0);
                                }
                var people = new Dictionary<string, object>();
                foreach (var n in z.npcs) if (n != null) people[n.symbol] = new Dictionary<string, object> { { "key", n.key }, { "name", n.displayName }, { "from", n.showFromQuest }, { "until", n.hideAfterQuest } };
                var points = new Dictionary<string, object>();
                foreach (var p in z.points)
                    if (p != null)
                        points[p.symbol] = new Dictionary<string, object> { { "key", p.key }, { "kind", p.kind.ToString() }, { "look", p.look.ToString() }, { "label", p.label }, { "size", p.triggerSizeCells * z.cellSize }, { "places", g.Find(p.Symbol).Count }, { "need", need.ContainsKey(p.key) ? need[p.key] : 0 } };
                var fights = new Dictionary<string, object>();
                foreach (var e in z.encounters)
                {
                    if (e == null) continue;
                    var names = new List<string>();
                    bool boss = false;
                    foreach (int id in e.roster) { MonsterEntry m; if (kinds.TryGetValue(id, out m)) { names.Add(m.name + (m.isBoss ? " (boss)" : m.isElite ? " (elite)" : "")); boss |= m.isBoss; } }
                    fights[e.ringSymbol] = new Dictionary<string, object>
                    {
                        { "key", e.key }, { "monsters", string.Join(", ", names) }, { "walkers", e.wanderers }, { "speed", e.patrolSpeed }, { "fights", e.maxFights }, { "arena", e.arena }, { "boss", boss },
                        { "speaks", e.introLines != null && e.introLines.Length > 0 },
                    };
                }
                var marks = new Dictionary<string, object>();
                if (z.landmarks != null)
                    foreach (var l in z.landmarks) if (l != null) marks[l.symbol] = new Dictionary<string, object> { { "kind", l.kind.ToString() }, { "label", l.label }, { "to", l.targetZone }, { "places", g.Find(l.Symbol).Count } };
                zones[z.zoneKey] = new Dictionary<string, object>
                {
                    { "name", z.displayName }, { "world", z.world }, { "levels", z.levelRange }, { "dungeon", z.dungeonZone }, { "look", z.dungeonLook.ToString() }, { "style", z.textureStyle.ToString() },
                    { "town", z.isTown || z.isHub }, { "people", people }, { "points", points }, { "fights", fights }, { "landmarks", marks },
                    { "secret", z.secretBoss != null && z.secretBoss.enabled ? z.secretBoss.displayName : "" }, { "secretAt", z.secretBoss != null && z.secretBoss.enabled ? z.secretBoss.entranceSymbol : "" },
                    { "sky", z.skyTopColor }, { "horizon", z.skyHorizonColor }, { "fog", z.fogColor }, { "accent", z.accentColor }, { "road", z.roadColor }, { "building", z.buildingColor }, { "roof", z.roofColor }, { "ground", z.groundColor }, { "grass", z.grassColor }, { "tree", z.treeColor },
                };
            }
            Directory.CreateDirectory(SpecDir);
            File.WriteAllText(SpecDir + "/zones.json", SpecJson(zones));
            Debug.Log("[WizardsVRC] Wrote " + zones.Count + " zones to " + SpecDir + "/zones.json.");
        }

        private static string SpecJson(object o)
        {
            var sb = new StringBuilder();
            SpecValue(sb, o, 0);
            return sb.Append('\n').ToString();
        }

        private static void SpecValue(StringBuilder sb, object o, int depth)
        {
            if (o == null) sb.Append("null");
            else if (o is string || o is System.Enum) sb.Append('"').Append(o.ToString().Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\n", "\\n").Replace("\r", "")).Append('"');
            else if (o is bool) sb.Append((bool)o ? "true" : "false");
            else if (o is Color)
            {
                var c = (Color)o;
                sb.Append('[').Append(c.r.ToString("0.###", CultureInfo.InvariantCulture)).Append(", ").Append(c.g.ToString("0.###", CultureInfo.InvariantCulture)).Append(", ")
                  .Append(c.b.ToString("0.###", CultureInfo.InvariantCulture)).Append(']');
            }
            else if (o is float) sb.Append(((float)o).ToString("0.###", CultureInfo.InvariantCulture));
            else if (o is int) sb.Append((int)o);
            else
            {
                var rows = new List<KeyValuePair<string, object>>();
                var map = o as IDictionary;
                if (map != null) foreach (DictionaryEntry e in map) rows.Add(new KeyValuePair<string, object>(e.Key.ToString(), e.Value));
                else foreach (var f in o.GetType().GetFields(BindingFlags.Public | BindingFlags.Instance)) rows.Add(new KeyValuePair<string, object>(f.Name, f.GetValue(o)));
                sb.Append('{');
                for (int i = 0; i < rows.Count; i++)
                {
                    sb.Append(i > 0 ? "," : "");
                    if (depth == 0) sb.Append("\n  "); else if (i > 0) sb.Append(' ');
                    sb.Append('"').Append(rows[i].Key).Append("\": ");
                    SpecValue(sb, rows[i].Value, depth + 1);
                }
                sb.Append(depth == 0 ? "\n}" : "}");
            }
        }
    }
}
