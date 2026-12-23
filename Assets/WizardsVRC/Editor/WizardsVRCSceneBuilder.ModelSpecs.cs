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
