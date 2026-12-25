using System.Collections.Generic;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The room at the top of a boss's tower, and the roof over it (Models/Spire, from Tools/blender/props_spire.py and
    /// props_spire2.py). There's a room for each world: Starfall's vaulted stone, Dustwind's mud brick and logs, Bigdig's
    /// riveted drum. What's in it is the boss's own (Spire/Set + the encounter's key): Ashwick's hoard of lanterns, Grell's
    /// ship's stern, Nightglass's wall of photographs. A boss with no set of its own gets a throne.
    /// The room is lit by what burns in it (WizardsVRCSceneBuilder.LampLight.cs): the lamps below stand where the models have them.
    /// Bearings are clockwise from +Z, which is behind the boss; you arrive at 180.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const float SpireR = 16.5f, SpireH = 13.6f;

        /// <summary>A light in a boss's room, in the frame of the bay it's in: x along the wall, z in from it, 'scale' times as big (props_spire2.py's bay()).</summary>
        private struct SpireLamp
        {
            public float bearing, out_, x, y, z, strength, reach, scale, flame;
            public string hue;
            public SpireLamp(float bearing, float out_, float x, float y, float z, string hue, float strength, float reach, float scale = 1.3f, float flame = 0f)
            {
                this.bearing = bearing; this.out_ = out_; this.x = x; this.y = y; this.z = z; this.hue = hue;
                this.strength = strength; this.reach = reach; this.scale = scale; this.flame = flame;
            }
            public Vector3 At { get { return SpirePolar(bearing, out_, 0f) + Quaternion.Euler(0f, bearing + 180f, 0f) * new Vector3(x, y, z) * scale; } }
        }

        /// <summary>The colours of a boss's room: its fires, its magic, the night in its windows, and how dim it is.</summary>
        private struct SpireHues
        {
            public string fire, charm, night, gloom;
            public SpireHues(string fire, string charm, string night, string gloom) { this.fire = fire; this.charm = charm; this.night = night; this.gloom = gloom; }
        }

        private static readonly SpireHues[] SpireWorlds =
        {
            new SpireHues("#ffb060", "#a8c8ff", "#4a5cc0", "#6c6284"), new SpireHues("#ffb050", "#ffd070", "#e88860", "#7c6262"), new SpireHues("#ffc258", "#46ead2", "#c8803c", "#746870"),
        };

        private static readonly Dictionary<string, SpireHues> SpireOwn = new Dictionary<string, SpireHues>
        {
            { "Briarwick", new SpireHues("#ffb468", "#8affc4", "#5a78e0", "#667068") },
            { "Snuffer", new SpireHues("#9a5cff", "#b26cff", "#38469c", "#544c74") },          // (what's left when the light's been drunk)
            { "Grell", new SpireHues("#ffb458", "#7ad8e8", "#5a90d8", "#5e6c84") },
            { "Vesper", new SpireHues("#ff9040", "#a874ff", "#4a50a8", "#745a60") },
            { "Roan", new SpireHues("#ffb868", "#8ccfff", "#5a80d8", "#667290") },
            { "OldMesquite", new SpireHues("#ffb050", "#8cf8d0", "#ffa468", "#746a60") },
            { "Juggernaut", new SpireHues("#ffb050", "#a874ff", "#d87850", "#705c5e") },
        };

        private static readonly Dictionary<string, SpireLamp[]> SpireLamps = new Dictionary<string, SpireLamp[]>
        {
            { "Briarwick", new[]
                {
                    new SpireLamp(292f, 15.6f, 0f, 1.8f, 1.2f, "#8ea4ff", 2.2f, 10f), new SpireLamp(0f, 14.4f, 0f, 1.6f, 0.6f, "#ffd6a0", 1.8f, 9f, 1.2f), new SpireLamp(135f, 15.6f, 0f, 1.7f, 1.3f, "#ffd080", 1.3f, 7f),
                    new SpireLamp(247.5f, 13.6f, 0f, 0.8f, 0f, "#8affc4", 1.3f, 6f), new SpireLamp(135f, 14.6f, 0f, 0.8f, 0f, "#8affc4", 1.2f, 6f), new SpireLamp(232f, 14.6f, 0f, 0.8f, 0f, "#8affc4", 1.2f, 6f),
                    new SpireLamp(320f, 13.1f, 0f, 0.8f, 0f, "#8affc4", 1.4f, 6f), new SpireLamp(38f, 13f, 0f, 0.8f, 0f, "#8affc4", 1.4f, 6f),
                } },
            { "Snuffer", new[] { new SpireLamp(0f, 14.4f, 0f, 2.6f, 1.6f, "#a864ff", 3.4f, 16f), new SpireLamp(0f, 14.4f, 0f, 5f, 1.8f, "#7c58ff", 2.2f, 14f) } },
            { "Grell", new[]
                {
                    new SpireLamp(0f, 15.2f, -2.8f, 2.6f, 1.8f, "#ffc468", 2.2f, 10f, 1.05f), new SpireLamp(0f, 15.2f, 2.8f, 2.6f, 1.8f, "#ffc468", 2.2f, 10f, 1.05f), new SpireLamp(0f, 15.2f, 0f, 6.6f, 1.6f, "#ffb458", 2f, 11f, 1.05f),
                    new SpireLamp(135f, 15.4f, 2.2f, 2.2f, 1.5f, "#ffb458", 1.8f, 8f), new SpireLamp(0f, 13.5f, 1f, 1.5f, 0.2f, "#ffc468", 1f, 5f, 1.1f),
                } },
            { "Vesper", new[]
                {
                    new SpireLamp(0f, 14.6f, 0f, 1.2f, 2.9f, "#ff8c3c", 3.4f, 14f, 1.16f, 0.8f), new SpireLamp(0f, 14.6f, -3.7f, 0.9f, 2.3f, "#ff7c34", 2.4f, 10f, 1.16f, 0.6f), new SpireLamp(0f, 14.6f, 3.7f, 0.9f, 2.3f, "#ff7c34", 2.4f, 10f, 1.16f, 0.6f),
                    new SpireLamp(270f, 14.9f, 0f, 1.6f, 1.9f, "#ff8c34", 2.6f, 10f), new SpireLamp(45f, 15.4f, 0f, 1.6f, 1.5f, "#a874ff", 1.5f, 8f), new SpireLamp(90f, 15.3f, 1.1f, 2.3f, 1.5f, "#a874ff", 1.3f, 7f),
                    new SpireLamp(22.5f, 13.3f, 0f, 1.9f, 0f, "#ff8434", 2.2f, 9f, 1f, 0.6f), new SpireLamp(337.5f, 13.3f, 0f, 1.9f, 0f, "#ff8434", 2.2f, 9f, 1f, 0.6f),
                } },
            { "Roan", new[]
                {
                    new SpireLamp(0f, 15.2f, 0f, 2.9f, 2.5f, "#ffd498", 2.2f, 11f, 1.12f), new SpireLamp(135f, 14.9f, 0f, 0.8f, 0f, "#ff8c44", 2.4f, 10f, 1.3f, 0.6f),
                    new SpireLamp(22.5f, 14.75f, 0f, 1.6f, 0.9f, "#88d0ff", 1.5f, 7f), new SpireLamp(337.5f, 14.75f, 0f, 1.6f, 0.9f, "#88d0ff", 1.5f, 7f), new SpireLamp(67.5f, 14.75f, 0f, 1.6f, 0.9f, "#88d0ff", 1.3f, 7f),
                    new SpireLamp(292.5f, 14.75f, 0f, 1.6f, 0.9f, "#88d0ff", 1.3f, 7f), new SpireLamp(112.5f, 14.75f, 0f, 1.6f, 0.9f, "#88d0ff", 1.3f, 7f), new SpireLamp(247.5f, 14.75f, 0f, 1.6f, 0.9f, "#88d0ff", 1.3f, 7f),
                } },
            { "BadPenny", new[]
                {
                    new SpireLamp(0f, 0f, 0f, 7.2f, 0f, "#ffb868", 2.8f, 17f, 1f), new SpireLamp(0f, 15.6f, 0f, 3.6f, 2f, "#ffc478", 2.4f, 11f, 1.18f), new SpireLamp(45f, 15.6f, -0.9f, 2.3f, 1f, "#ffb458", 1.5f, 7f),
                    new SpireLamp(0f, 13.5f, 0f, 1.3f, 1.5f, "#ffd478", 1.2f, 6f, 1.12f), new SpireLamp(270f, 16f, 0f, 3.6f, 2f, "#ffc478", 1.3f, 8f),
                } },
            { "OldMesquite", new[]
                {
                    new SpireLamp(0f, 14.2f, 0.2f, 0.9f, 0.3f, "#64f0d4", 2.3f, 10f, 1.12f), new SpireLamp(348f, 14.2f, 0f, 5.2f, 0f, "#9cf8d0", 1.4f, 8f, 1f), new SpireLamp(43f, 14.2f, 0f, 5.2f, 0f, "#9cf8d0", 1.4f, 8f, 1f),
                    new SpireLamp(113f, 14.2f, 0f, 5.2f, 0f, "#9cf8d0", 1.4f, 8f, 1f), new SpireLamp(218f, 14.2f, 0f, 5.2f, 0f, "#9cf8d0", 1.4f, 8f, 1f), new SpireLamp(293f, 14.2f, 0f, 5.2f, 0f, "#9cf8d0", 1.4f, 8f, 1f),
                } },
            { "Juggernaut", new[]
                {
                    new SpireLamp(0f, 15.2f, 0f, 4.7f, 2.8f, "#ffe2a8", 3.2f, 16f, 1.16f), new SpireLamp(0f, 15.2f, 0f, 2.9f, 2.4f, "#ff7c44", 1.8f, 9f, 1.16f), new SpireLamp(30f, 13.2f, 0f, 4.7f, 0f, "#ffb458", 2f, 10f, 1f),
                    new SpireLamp(330f, 13.2f, 0f, 4.7f, 0f, "#ffb458", 2f, 10f, 1f), new SpireLamp(90f, 15.2f, 2.85f, 5f, 1.1f, "#ff5a48", 1.3f, 7f), new SpireLamp(135f, 15.2f, 0.25f, 1.6f, 1.5f, "#ffb458", 1.4f, 7f),
                } },
            { "WardenPrime", new[]
                {
                    new SpireLamp(0f, 16.1f, -1.1f, 4.7f, 3f, "#ffd45c", 2f, 10f, 1.16f), new SpireLamp(0f, 16.1f, 1.1f, 4.7f, 3f, "#ffd45c", 2f, 10f, 1.16f), new SpireLamp(0f, 16.1f, -3f, 2.3f, 3.2f, "#ffd45c", 1.5f, 7f, 1.16f),
                    new SpireLamp(0f, 16.1f, 3f, 2.3f, 3.2f, "#ffd45c", 1.5f, 7f, 1.16f), new SpireLamp(45f, 14.9f, 0f, 3f, 1.8f, "#ffd45c", 1.7f, 8f), new SpireLamp(90f, 14.9f, 0f, 3f, 1.8f, "#ffd45c", 1.7f, 8f),
                    new SpireLamp(135f, 14.9f, 0f, 3f, 1.8f, "#ffd45c", 1.7f, 8f), new SpireLamp(232f, 15.1f, 0f, 3f, 1.8f, "#ffd45c", 1.7f, 8f), new SpireLamp(270f, 14.9f, 0f, 3f, 1.8f, "#ffd45c", 1.7f, 8f),
                    new SpireLamp(315f, 14.9f, 0f, 3f, 1.8f, "#ffd45c", 1.7f, 8f), new SpireLamp(292.5f, 13.6f, 0f, 2.4f, 0f, "#ffd45c", 1.8f, 8f, 1f), new SpireLamp(247.5f, 13.6f, 0f, 2.4f, 0f, "#ffd45c", 1.8f, 8f, 1f),
                    new SpireLamp(112.5f, 13.6f, 0f, 1.9f, 0f, "#ff9444", 2f, 9f, 1f, 0.6f),
                } },
            { "Copperjaw", new[]
                {
                    new SpireLamp(0f, 15f, 0f, 3.3f, 2f, "#ffa458", 2.6f, 12f, 1.18f), new SpireLamp(135f, 15.1f, 1.4f, 1.5f, 1.5f, "#ff8434", 2.4f, 10f, 1.3f, 0.6f), new SpireLamp(270f, 15.4f, 1.55f, 4.85f, 1.4f, "#ff6054", 1.5f, 8f),
                    new SpireLamp(315f, 15.1f, 0f, 1.9f, 1.9f, "#fff0dc", 1.8f, 8f), new SpireLamp(33.5f, 13.6f, 0f, 6.2f, 0f, "#ffd478", 1.3f, 8f, 1f), new SpireLamp(78.5f, 13.6f, 0f, 6.2f, 0f, "#ffd478", 1.3f, 8f, 1f),
                    new SpireLamp(281f, 13.6f, 0f, 6.2f, 0f, "#ffd478", 1.3f, 8f, 1f), new SpireLamp(326f, 13.6f, 0f, 6.2f, 0f, "#ffd478", 1.3f, 8f, 1f),
                } },
            { "DrillmasterVane", new[]
                {
                    new SpireLamp(0f, 14.9f, 0f, 1f, 1.4f, "#54f0d8", 2.4f, 10f, 1.14f), new SpireLamp(0f, 14.9f, 0f, 5.2f, 2.4f, "#ffd498", 2.3f, 12f, 1.14f), new SpireLamp(90f, 15.4f, 0f, 3.7f, 1.8f, "#ffd488", 1.7f, 9f),
                    new SpireLamp(135f, 15f, 0.2f, 2.3f, 1.3f, "#54f0d8", 1.4f, 7f), new SpireLamp(270f, 15f, 0f, 2.7f, 1.8f, "#ffdca8", 1.6f, 9f), new SpireLamp(45f, 15.6f, 0f, 2.6f, 1.7f, "#ffdca8", 1.4f, 9f), new SpireLamp(315f, 15.7f, 0f, 2.4f, 1.8f, "#ffdca8", 1.4f, 9f),
                } },
            { "LieutenantSorrel", new[]
                {
                    new SpireLamp(0f, 15.3f, -1.8f, 3.3f, 1.8f, "#ffd488", 2.2f, 11f, 1.14f), new SpireLamp(0f, 15.3f, 1.8f, 3.3f, 1.8f, "#ffd488", 2.2f, 11f, 1.14f), new SpireLamp(90f, 15f, 0f, 1.5f, 2.4f, "#54f0d8", 2.4f, 10f),
                    new SpireLamp(270f, 15f, 0f, 1.5f, 2.4f, "#54f0d8", 2.4f, 10f), new SpireLamp(135f, 15f, -1.3f, 1.9f, 2.2f, "#fff0cc", 1.9f, 9f), new SpireLamp(45f, 15.2f, 0f, 3f, 2f, "#ffd8a0", 1.2f, 8f), new SpireLamp(315f, 14.9f, 0f, 2.6f, 1.6f, "#ffd8a0", 1.2f, 8f),
                } },
            { "AgentNightglass", new[]
                {
                    new SpireLamp(0f, 16f, -3f, 5.4f, 1.7f, "#ffe0b0", 1.9f, 9f, 1.2f), new SpireLamp(0f, 16f, 0f, 5.4f, 1.7f, "#ffe0b0", 1.9f, 9f, 1.2f), new SpireLamp(0f, 16f, 3f, 5.4f, 1.7f, "#ffe0b0", 1.9f, 9f, 1.2f),
                    new SpireLamp(0f, 13.7f, -1.2f, 1.4f, 1f, "#b4ffc4", 1.7f, 7f, 1.1f), new SpireLamp(45f, 15.9f, 0f, 2.8f, 1.6f, "#54f0d8", 2.1f, 9f), new SpireLamp(90f, 15.3f, 0f, 2.6f, 2.4f, "#ffb868", 1.4f, 9f),
                    new SpireLamp(270f, 15.4f, 0f, 2.7f, 1.9f, "#ffdcb4", 1.6f, 8f), new SpireLamp(315f, 15.8f, 0f, 2.7f, 2f, "#ffdcb4", 1.3f, 8f), new SpireLamp(135f, 15.8f, 0f, 3.3f, 1.7f, "#ffe8c4", 1.3f, 8f),
                } },
        };

        private static Vector3 SpirePolar(float bearing, float r, float y) { float a = bearing * Mathf.Deg2Rad; return new Vector3(Mathf.Sin(a) * r, y, Mathf.Cos(a) * r); }

        private static Color SpireHue(string hex) { float g; return HubHue(hex, out g); }

        /// <summary>What you bump into is the model itself.</summary>
        private static GameObject SolidMesh(GameObject go)
        {
            var mf = go.GetComponent<MeshFilter>();
            if (mf != null && mf.sharedMesh != null) go.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh;
            return go;
        }

        /// <summary>The materials of a tower's masonry, by world: its walls and its floor.</summary>
        private static Material[] SpireMats(int style)
        {
            if (style == 1)
                return new[] { PsxTexMat("SpireAdobe", new Color(0.9f, 0.66f, 0.5f), TileTexture(StreetTexDir + "/Adobe.png"), 3f), PsxTexMat("SpireClay", new Color(0.86f, 0.64f, 0.5f), TileTexture(TerrainTexDir + "/Flagstone.png"), 2.5f) };
            if (style == 2)
                return new[] { PsxTexMat("SpirePlate", new Color(0.84f, 0.76f, 0.78f), TileTexture(StreetTexDir + "/Metal.png"), 2.4f), PsxTexMat("SpireDeck", new Color(0.78f, 0.71f, 0.7f), TileTexture(TerrainTexDir + "/DeckPlate.png"), 3f) };
            return new[] { PsxTexMat("SpireStone", new Color(0.78f, 0.72f, 0.84f), TileTexture(TerrainTexDir + "/StoneWall.png"), 2.4f), PsxTexMat("SpireFlags", new Color(0.82f, 0.76f, 0.76f), TileTexture(TerrainTexDir + "/Flagstone.png"), 2.5f) };
        }

        /// <summary>
        /// A boss's room: the shell for its world, everything the boss keeps in it, and the light of its lamps and fires.
        /// 'key' is the encounter's ("" on a floor of waves: just the shell).
        /// </summary>
        private static void SpireRoom(Transform room, int style, string key, Material gold)
        {
            SpireHues hues;
            if (!SpireOwn.TryGetValue(key, out hues)) hues = SpireWorlds[style];
            Material[] m = SpireMats(style);
            Color fire = SpireHue(hues.fire), charm = SpireHue(hues.charm), night = SpireHue(hues.night);
            var wear = new object[] { "Wall", m[0], "Floor", m[1], "Glow", new Tint(fire, 0.95f), "Charm", new Tint(charm, 0.85f), "Night", new Tint(night, 0.55f) };
            Model(room, "Spire/Room" + style, Vector3.zero, Quaternion.identity, Vector3.one, wear);

            // What stops you: the floor, the wall, the piers.
            SolidBox(room, "ChamberFloor", new Vector3(0, -0.3f, 0), new Vector3(SpireR * 2f + 3f, 0.6f, SpireR * 2f + 3f), Quaternion.identity);
            for (int i = 0; i < 24; i++)
                SolidBox(room, "ChamberWall", SpirePolar(i * 15f, SpireR + 0.4f, SpireH / 2f), new Vector3(4.7f, SpireH, 1f), Quaternion.Euler(0, i * 15f, 0));
            for (int i = 0; i < 8; i++) SolidPost(room, "ChamberPier", SpirePolar(22.5f + 45f * i, 15.7f, 0f), 0.95f, 8f);

            // The lights every room of its kind has.
            for (int i = 0; i < 8; i++)
            {
                float b = 22.5f + 45f * i;
                Lamp(room, SpirePolar(b, style == 2 ? 14.4f : 13.6f, 4.2f), fire, style == 2 ? 1.7f : 2f, 9f);
                if (style != 2) Flames(room, SpirePolar(b, style == 1 ? 14.4f : 14.3f, style == 1 ? 3.62f : 3.72f), 0.45f, fire);
            }
            if (style == 0) Lamp(room, new Vector3(0, 8.1f, 0), fire, 2.4f, 16f);
            else if (style == 1)
            {
                Lamp(room, new Vector3(0, 11.6f, 0), night, 2.6f, 18f, false);
                for (int i = 0; i < 3; i++) Lamp(room, SpirePolar(60f + 120f * i, 4.4f, 8.3f - 0.5f * i), fire, 1.5f, 9f);
            }
            else
            {
                Lamp(room, new Vector3(0, 10.2f, 0), fire, 2.2f, 18f, false);
                for (int i = 0; i < 8; i++) Lamp(room, SpirePolar(45f * i, 10.1f, 0.6f), charm, 1.1f, 6f, false);
            }

            // What the boss has made of it.
            if (key.Length > 0)
            {
                if (HasModel("Spire/Set" + key)) SolidMesh(Model(room, "Spire/Set" + key, Vector3.zero, Quaternion.identity, Vector3.one, wear));
                else
                    Solid(Model(room, "Castle/Throne", new Vector3(0, 0, SpireR - 3f), Quaternion.Euler(0f, 180f, 0f), Vector3.one * 1.15f, "Stone", m[0], "Gold", gold, "Paint", charm, "Crystal", new Tint(charm, 0.4f)));
                SpireLamp[] own;
                if (SpireLamps.TryGetValue(key, out own))
                    foreach (var l in own)
                    {
                        Lamp(room, l.At, SpireHue(l.hue), l.strength, l.reach);
                        if (l.flame > 0f) Flames(room, l.At - new Vector3(0, 0.35f, 0), l.flame, SpireHue(l.hue));
                    }
                Motes(room, "RoomMagic", new Vector3(0, 3f, 12.6f), new Vector3(16f, 5f, 4f), Color.Lerp(charm, Color.white, 0.2f), 8f, 5f, 8f,
                    new Vector2(0.05f, 0.13f), new Vector3(0, 0.16f, 0), new Vector3(0.14f, 0.1f, 0.14f), 0f);
            }

            // For the people in it (scenery has its lamps), and the dust in the air.
            PointLight(room, new Vector3(0, 7f, 0), Color.Lerp(fire, Color.white, 0.35f), 24f, 1.1f);
            PointLight(room, new Vector3(0, 4.5f, 11.8f), key.Length > 0 && SpireLamps.ContainsKey(key) ? SpireHue(SpireLamps[key][0].hue) : fire, 13f, 1.2f);
            Motes(room, "TowerDust", new Vector3(0, 3f, 0), new Vector3(SpireR * 1.6f, 4f, SpireR * 1.6f), Color.Lerp(fire, Color.white, 0.3f), 6f, 6f, 10f,
                new Vector2(0.04f, 0.1f), new Vector3(0, 0.08f, 0), new Vector3(0.12f, 0.06f, 0.12f), 0f);
        }

        /// <summary>
        /// What you come out on when the boss is beaten: the roof for its world with all that's kept up there, a chest with
        /// its lid up, the top of the tower's outside below the edge, and a sea of cloud all round it (smoke, under the ground).
        /// </summary>
        private static void SpireRoof(Transform troot, Transform roof, int style, Color col, Material stone)
        {
            Material[] m = SpireMats(style);
            var fire = new Tint(SpireHue(SpireWorlds[style].fire), 0.95f);
            Color gem = Color.Lerp(col, Color.white, 0.25f);
            SolidMesh(Model(roof, "Spire/Roof" + style, Vector3.zero, Quaternion.identity, Vector3.one, "Wall", style == 0 ? stone : m[0], "Floor", m[1], "Glow", fire, "Charm", new Tint(gem, 0.8f), "Night", new Tint(gem, 0.5f)));
            SolidBox(roof, "RoofFloor", new Vector3(0, -0.2f, 0), new Vector3(SpireR * 2f + 3f, 0.4f, SpireR * 2f + 3f), Quaternion.identity);
            // Nobody goes over the edge.
            for (int i = 0; i < 24; i++)
                SolidBox(roof, "RoofEdge", SpirePolar(i * 15f, 17.4f, 4.5f), new Vector3(4.8f, 9f, 0.8f), Quaternion.Euler(0, i * 15f, 0));

            var chest = Child(roof, "Winnings", new Vector3(0, 0, 4f));
            chest.localRotation = Quaternion.Euler(0, 180f, 0);          // (its front to where you come out)
            var prize = new Tint(gem, 0.5f);
            Model(chest, "Sight/ChestPlinth", Vector3.zero, 0f, 1f, "Rock", ColorOf(stone), "Leaf", new Color(0.4f, 0.65f, 0.3f), "Tuft", new Color(0.4f, 0.65f, 0.3f));
            Model(chest, "Sight/ChestBox" + style, Vector3.zero, 0f, 1f, "Crystal", prize);
            Model(Child(chest, "LidHinge", new Vector3(0, 0.94f, -0.43f)), "Sight/ChestLid" + style, Vector3.zero, Quaternion.Euler(-72f, 0, 0), Vector3.one);
            Model(chest, "Castle/Crystal1", new Vector3(0, 1.75f, 0), 0f, 0.5f, "Crystal", new Tint(gem, 0.6f)).name = "ChestGlow";
            var hit = chest.gameObject.AddComponent<BoxCollider>();
            hit.center = new Vector3(0, 0.6f, 0);
            hit.size = new Vector3(1.9f, 1.3f, 1.3f);
            Motes(roof, "WinningsShine", new Vector3(0, 1.4f, 4f), new Vector3(1.4f, 0.6f, 1f), new Color(1f, 0.85f, 0.45f), 12f, 1.6f, 2.8f, new Vector2(0.05f, 0.12f), new Vector3(0, 0.7f, 0), new Vector3(0.2f, 0.2f, 0.2f), 0f);
            Motes(roof, "RoofMagic", new Vector3(0, 3.5f, 0), new Vector3(SpireR * 2f, 5f, SpireR * 2f), gem, 10f, 6f, 10f, new Vector2(0.05f, 0.14f), new Vector3(0.1f, 0.12f, 0), new Vector3(0.16f, 0.1f, 0.16f), 0f);
            PointLight(roof, new Vector3(0, 4f, 0), new Color(1f, 0.9f, 0.72f), 28f, 1.1f);

            var sky = style == 1 ? new Color(1f, 0.8f, 0.64f) : style == 2 ? new Color(0.5f, 0.36f, 0.42f) : new Color(0.9f, 0.88f, 1f);
            // (Its heaps stand clear of the wall and rise to the height of the roof far out, so you see them over the parapet wherever you stand.)
            Model(troot, "Spire/Clouds", new Vector3(0, -2.4f, 0), Quaternion.identity, Vector3.one, "Cloud", new Tint(sky, 0.35f)).name = "CloudSea";
        }
    }
}
