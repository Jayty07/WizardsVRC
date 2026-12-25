using UnityEngine;
using UnityEngine.UI;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Signs: every name over a building, a shop, a tunnel mouth or a door is lettered in the pixel font on a carved
    /// wooden board with a gold border and corner studs (Textures/UI/SignBoard.png, 9-sliced), backed by a real board
    /// with gold finials so it reads as a sign from any side. Each street also gets a welcome arch over its way in.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>
        /// Puts a world-text label on a sign board. The board is sized to the text (pixels on the label's canvas, wPx 0 =
        /// guess from the text), drawn on the canvas behind the letters, with a wooden slab and gold finials behind it.
        /// </summary>
        private static void DressSign(Text label, float wPx, float hPx, bool finials = true)
        {
            if (label == null) return;
            var canvas = (RectTransform)label.transform.parent;
            if (canvas == null) return;
            Font pixel = PixelFont();
            if (pixel != null) label.font = pixel;
            float scale = canvas.localScale.x, rim = 9f * Mathf.Max(1f, 0.015f / scale);
            if (wPx <= 0f)
            {
                float longest = 0f;
                foreach (string line in (label.text ?? "").Split('\n')) longest = Mathf.Max(longest, PixelWidth(line) * label.fontSize);
                wPx = Mathf.Max(longest + label.fontSize * 0.8f + rim * 2f, label.fontSize * 4f);
            }
            wPx = Mathf.Min(wPx, canvas.sizeDelta.x);
            hPx = Mathf.Min(hPx, canvas.sizeDelta.y);
            // The words keep inside the carved border, and get smaller when there's more to say than the board has room for
            // (a gate says one thing while it's locked and another once it's open).
            label.rectTransform.sizeDelta = new Vector2(wPx - rim * 2f, hPx - rim * 1.4f);
            label.horizontalOverflow = HorizontalWrapMode.Wrap;
            label.verticalOverflow = VerticalWrapMode.Truncate;
            label.resizeTextForBestFit = true;
            label.resizeTextMaxSize = label.fontSize;
            label.resizeTextMinSize = Mathf.Max(8, label.fontSize / 3);
            // On the canvas, behind the letters: the carved board, its pixels about 1.5 cm big in the world.
            Image board = UiImage(canvas, "SignBoard", Vector2.zero, new Vector2(wPx, hPx), "SignBoard", Color.white, Mathf.Max(1f, 0.015f / scale));
            board.raycastTarget = false;
            board.transform.SetSiblingIndex(0);
            label.color = new Color(1f, 0.88f, 0.5f);
            var outline = label.GetComponent<Outline>();
            if (outline == null) outline = label.gameObject.AddComponent<Outline>();
            outline.effectColor = new Color(0.12f, 0.06f, 0.03f, 1f);
            var cs = canvas.GetComponent<CanvasScaler>();
            if (cs == null) cs = canvas.gameObject.AddComponent<CanvasScaler>();
            cs.dynamicPixelsPerUnit = Mathf.Max(cs.dynamicPixelsPerUnit, PixelFontDensity);

            // Behind it (canvas +Z is the way the reader looks): planks on iron straps, a little bigger than the board, so
            // the sign has a back and an edge (Models/Way/Board), and gold finials at its ends and a gem on top.
            Transform parent = canvas.parent;
            if (parent == null) return;
            float w = wPx * scale, h = hPx * scale;
            Quaternion rot = canvas.localRotation;
            Vector3 c = canvas.localPosition;
            var gold = PMat("Gold", new Color(1f, 0.78f, 0.2f), 1f, new Color(0.25f, 0.18f, 0f));
            int boards = Mathf.Max(1, Mathf.RoundToInt((w + 0.12f) / ((h + 0.12f) * 2.2f)));
            for (int i = 0; i < boards; i++)
                Model(parent, "Way/Board" + i % 2, c + rot * new Vector3((w + 0.12f) * ((i + 0.5f) / boards - 0.5f), 0, 0.07f), rot, new Vector3((w + 0.12f) / boards / 2.2f, h + 0.12f, 1f)).name = "SignBack";
            if (!finials) return;
            // A curl of gold at each end, and a crowned star on top.
            foreach (float sx in new[] { -1f, 1f })
                Shape(parent, "SignFinial", Fx("Scroll"), c + rot * new Vector3(sx * (w / 2f + 0.05f), 0, 0.07f), Vector3.one * Mathf.Clamp(h * 1.1f, 0.5f, 1.3f), gold, false, rot * Quaternion.Euler(0f, sx > 0f ? 0f : 180f, 0f));
            Shape(parent, "SignCrest", Fx("Crest"), c + rot * new Vector3(0, h / 2f + 0.05f, 0.07f), Vector3.one * Mathf.Clamp(h * 1.1f, 0.5f, 1.3f), gold, false, rot);
        }

        /// <summary>How wide a line is in the pixel font, in ems (Tools/make_pixel_font.py: a font pixel is a tenth of one).</summary>
        private static float PixelWidth(string line)
        {
            var font = NameFont();
            float w = 0f;
            foreach (char c in line)
            {
                string[] g;
                w += c != ' ' && font.TryGetValue(c, out g) ? g[0].Length + 1f : 4f;
            }
            return w / 10f;
        }

        /// <summary>
        /// A welcome arch over a street's way in: two carved posts with lanterns, a beam across, and the street's name
        /// and level range on a board hanging from it, readable as you walk in (facing 'inward').
        /// </summary>
        private static void StreetArch(Transform root, Vector3 at, Vector3 inward, string name, string levels)
        {
            inward.y = 0f;
            if (inward.sqrMagnitude < 0.01f) return;
            inward.Normalize();
            Quaternion face = Quaternion.LookRotation(inward);
            const float top = 6.2f;
            var arch = Child(root, "StreetArch", at);
            // Nothing here is solid: the arch never blocks the way, even where the street is narrow.
            Model(arch, "Castle/StreetArch", Vector3.zero, face, Vector3.one, "Bark", PsxTexMat("ArchPost", new Color(0.4f, 0.26f, 0.15f), TileTexture(StreetTexDir + "/Bark.png"), 1f),
                "Stone", PsxTexMat("CastleTrim", new Color(0.62f, 0.56f, 0.62f), TileTexture(TerrainTexDir + "/StoneWall.png"), 1.6f), "Gold", PMat("Gold", new Color(1f, 0.78f, 0.2f), 1f, new Color(0.25f, 0.18f, 0f)), "Glow", new Tint(new Color(1f, 0.82f, 0.45f), 0.3f));
            string text = string.IsNullOrEmpty(levels) ? name : name + "\n" + levels;
            var label = WorldText(arch, "ArchSign", new Vector3(0, top - 1.75f, 0), face, new Vector2(1000, 260), 0.004f, text, 70);
            DressSign(label, 0f, 250f, false);
            label.alignment = TextAnchor.MiddleCenter;
            foreach (var tr in arch.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = true;
        }
    }
}
