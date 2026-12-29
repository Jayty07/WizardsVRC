using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;
using UnityEngine.UI;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The portal room beneath the Headmaster's tower: a round stone chamber with five arches, one per world (see the
    /// story plan: travel between worlds goes through here; zones inside a world are reached on foot). Starfall Isle's
    /// arch always glows. World 2's arch is dark until the World 1 finale (quest 16), then glows ("coming soon" until
    /// World 2 exists). The other three stay dark. Reached by a door on the west wall of the Headmaster's study.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static readonly Vector3 PortalRoomCenter = new Vector3(0f, 0f, -40f); // in the keep interior's space
        private const float PortalRoomRadius = 10f;

        private static UdonSharpBehaviour[] BuildPortalRoom(Interior info, QuestManager qm, PlayerState playerState)
        {
            var behaviours = new List<UdonSharpBehaviour>();
            Transform root = info.root;
            _lampsHere = _keepLamps;
            var hall = Child(root, "PortalRoom", PortalRoomCenter);
            var stone = PMat("PortalStone", new Color(0.42f, 0.4f, 0.5f), 3f);
            var gold = PMat("Gold", new Color(1f, 0.78f, 0.2f), 1f, new Color(0.25f, 0.18f, 0f));
            var dark = VeilMat("Asleep", new Color(0.12f, 0.09f, 0.2f), new Color(0.03f, 0.02f, 0.06f), true);
            var veil = VeilMat("Portal", new Color(0.66f, 0.56f, 1f), new Color(0.16f, 0.1f, 0.42f));

            // ---- the round chamber (Models/Place/PortalRoom): the five worlds hung on rings over the middle, a ray of coloured
            // stone to each arch, what travellers have left behind.
            SolidMesh(Model(hall, "Place/PortalRoom", Vector3.zero, Quaternion.identity, Vector3.one,
                "Wall", PsxTexMat("PortalStoneWall", new Color(0.62f, 0.58f, 0.76f), TileTexture(TerrainTexDir + "/StoneWall.png"), 2.4f),
                "Floor", PsxTexMat("PortalFlags", new Color(0.6f, 0.56f, 0.7f), TileTexture(TerrainTexDir + "/Flagstone.png"), 2.5f),
                "Glow", new Tint(new Color(1f, 0.78f, 0.44f), 0.9f), "Charm", new Tint(new Color(0.78f, 0.84f, 1f), 0.9f)));
            SolidBox(hall, "Floor", new Vector3(0, -0.25f, 0), new Vector3(PortalRoomRadius * 2.2f, 0.5f, PortalRoomRadius * 2.2f), Quaternion.identity);
            SolidBox(hall, "Ceiling", new Vector3(0, 11.6f, 0), new Vector3(PortalRoomRadius * 2.2f, 0.5f, PortalRoomRadius * 2.2f), Quaternion.identity);
            for (int i = 0; i < 20; i++)
                SolidBox(hall, "Wall", Quaternion.Euler(0, i * 18f, 0) * new Vector3(0, 4f, PortalRoomRadius + 0.2f), new Vector3(3.5f, 8f, 0.6f), Quaternion.Euler(0, i * 18f, 0));
            Shape(hall, "Inlay", Fx("Sigil"), new Vector3(0, 0.02f, 0), new Vector3(3.6f, 1f, 3.6f), gold, false, Quaternion.identity);
            Shape(hall, "InlayStar", Fx("SigilStar"), new Vector3(0, 0.03f, 0), new Vector3(1.5f, 1f, 1.5f), gold, false, Quaternion.identity);
            foreach (float b in new[] { -20f, 20f, -60f, 60f, -100f, 100f, -140f, 140f })
                Lamp(hall, Quaternion.Euler(0, b, 0) * new Vector3(0, 3.3f, 8.5f), new Color(1f, 0.76f, 0.44f), 1.8f, 8f);
            Lamp(hall, new Vector3(0, 5.8f, 0), new Color(0.72f, 0.8f, 1f), 2.4f, 12f, false);
            foreach (int i in new[] { 1, 2, 3, 4, 5 }) Lamp(hall, PortalArchDir(i) * 7.4f + new Vector3(0, 2.4f, 0), i == 1 ? new Color(0.66f, 0.56f, 1f) : new Color(0.36f, 0.32f, 0.6f), i == 1 ? 2f : 0.9f, 7f, false);
            PointLight(hall, new Vector3(0, 6f, 0), new Color(0.85f, 0.8f, 1f), 18f, 1.2f);
            Motes(hall, "PortalMotes", new Vector3(0, 3.5f, 0), new Vector3(16f, 6f, 16f), new Color(0.74f, 0.7f, 1f), 9f, 6f, 10f, new Vector2(0.04f, 0.11f), new Vector3(0, 0.1f, 0), new Vector3(0.12f, 0.08f, 0.12f), 0f);

            // ---- five arches round the north half, facing the middle
            string[] names = { "Starfall Isle", "World 2", "World 3", "World 4", "World 5" };
            // The finale that opens each later world's arch (World 2 opens with Starfall Isle's finale, quest 16).
            int[] opens = { -1, 16, 77, -2, -2 };
            for (int i = 0; i < 5; i++)
            {
                Vector3 dir = PortalArchDir(i + 1);
                Quaternion face = Quaternion.LookRotation(-dir);
                Vector3 c = dir * (PortalRoomRadius - 1.2f);
                Transform arch = Child(hall, "Arch_" + i, c);
                arch.localRotation = face;
                Model(arch, "Castle/PortalArch", Vector3.zero, 0f, 1f, "Stone", stone, "Gold", gold);
                foreach (float s in new[] { -1f, 1f }) SolidBox(arch, "Pillar", new Vector3(s * 1.62f, 2.2f, 0), new Vector3(0.8f, 4.4f, 0.9f), Quaternion.identity);
                GameObject shut = FxAt(arch, "DarkVeil", "Veil", new Vector3(0, 2.3f, 0.05f), new Vector3(3f, 4.7f, 1f), dark, Quaternion.identity);
                GameObject lit = FxAt(arch, "GlowingVeil", "Veil", new Vector3(0, 2.3f, 0.05f), new Vector3(3f, 4.7f, 1f), veil, Quaternion.identity);
                // Canvas +Z = the way the viewer looks: towards the arch (outwards).
                Text label = WorldText(arch, "Label", new Vector3(0, 4.95f, 0.75f), Quaternion.Euler(0, 180f, 0), new Vector2(900, 200), 0.004f, "", 52);
                label.color = new Color(1f, 0.86f, 0.5f);
                if (i == 0)
                {
                    label.text = names[i] + "\n(you are here)";
                    shut.SetActive(false);
                    continue;
                }
                var town = TownOfWorld(i + 1);
                if (opens[i] >= -1 && (i == 1 || town != null))
                {
                    // Click the arch: it says it's dark, or (once the world before is done) takes you through to the town.
                    var hit = arch.gameObject.AddComponent<BoxCollider>();
                    hit.center = new Vector3(0, 2.2f, 0);
                    hit.size = new Vector3(2.6f, 4.4f, 0.4f);
                    var gate = UdonSharpUndo.AddComponent<QuestGate>(arch.gameObject);
                    gate.questManager = qm;
                    gate.playerState = playerState;
                    gate.requiredQuest = opens[i];
                    gate.label = label;
                    string world = town != null ? town.zone.displayName + (string.IsNullOrEmpty(town.zone.levelRange) ? "" : "  " + town.zone.levelRange) : names[i];
                    gate.openText = town != null ? world + "\n(click to step through)" : names[i] + "\n(the way is open: coming soon)";
                    gate.lockedText = "A dark arch";
                    gate.openVisual = lit;
                    gate.closedVisual = shut;
                    if (town != null)
                    {
                        // The teleporter sits on a child without a collider, so only the gate answers the click.
                        var go = Child(arch, "ToWorld" + (i + 1), Vector3.zero);
                        var tp = UdonSharpUndo.AddComponent<TeleportHelper>(go.gameObject);
                        tp.defaultTarget = town.spawn;
                        tp.showZones = new[] { town.root };
                        gate.teleporter = tp;
                        behaviours.Add(tp);
                        SetInteractText(gate, "Step through to " + town.zone.displayName);
                    }
                    behaviours.Add(gate);
                    lit.SetActive(false);
                    label.text = gate.lockedText;
                    continue;
                }
                label.text = "A dark arch";
                lit.SetActive(false);
            }

            // ---- doors: the study's west wall <-> the chamber's south side
            var hallSpawn = Child(hall, "PortalRoomSpawn", new Vector3(0, 0.05f, -PortalRoomRadius + 2.5f));
            var studySpot = Child(root, "PortalRoomReturn", new Vector3(-4.3f, 0.05f, -8f));   // (clear of the door, which is 1.5 m deep)
            studySpot.localRotation = Quaternion.Euler(0, 90f, 0);
            behaviours.Add(TeleportDoor(root, "PortalRoomDoor", new Vector3(-6.8f, 0, -8f), 90f, gold, hallSpawn,
                new Vector3(-6.6f, 4.1f, -8f), Quaternion.Euler(0, -90f, 0), "To the Portal Room (click door)"));
            behaviours.Add(TeleportDoor(hall, "StudyDoor", new Vector3(0, 0, -PortalRoomRadius + 0.35f), 0f, gold, studySpot,
                new Vector3(0, 4.3f, -PortalRoomRadius + 0.6f), Quaternion.Euler(0, 180f, 0), "To the Headmaster's study (click door)"));
            _lampsHere = null;
            return behaviours.ToArray();
        }

        /// <summary>A clickable door that moves you to 'to' (TeleportHelper), with a sign over it.</summary>
        private static TeleportHelper TeleportDoor(Transform parent, string name, Vector3 floor, float yaw, Material gold, Transform to,
            Vector3 signPos, Quaternion signRot, string sign)
        {
            var d = WayOut(parent, floor, yaw, gold);
            d.name = name;
            var t = UdonSharpUndo.AddComponent<TeleportHelper>(d.gameObject);
            t.defaultTarget = to;
            WorldText(parent, name + "Sign", signPos, signRot, new Vector2(1100, 160), 0.004f, sign, 46).color = new Color(1f, 0.86f, 0.5f);
            return t;
        }
    }
}
