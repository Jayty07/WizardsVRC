using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;
using UnityEngine.UI;
using VRC.Udon;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// What every four-pad sigil shares, whether it stands before a dungeon painted on a street
    /// (WizardsVRCSceneBuilder.Dungeon.cs) or a boss tower (WizardsVRCSceneBuilder.Towers.cs): its pads and its rune
    /// stone are clicked to take a pad (a thin plate over each pad ring, to click and to stand on), a big countdown hangs
    /// over it while a party gathers, and a warning tick sounds each of the countdown's last five seconds. A large dungeon
    /// (the painted ones: several fights, harder monsters) asks first, in the world's one confirmation box
    /// (ConfirmPrompt), and gives its party a little longer to answer.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Asked before a wizard takes a pad at a large dungeon.</summary>
        private const string DungeonWarning =
            "You are about to enter a dungeon, these usually last longer than your average encounter and feature harder enemies. " +
            "Would you still like to continue?";
        /// <summary>Seconds a party has to gather: a boss tower's, and a large dungeon's (its confirmation takes a moment to read).</summary>
        private const int TowerCountdown = 10, DungeonCountdown = 15;

        private static ConfirmPrompt _confirmPrompt;
        /// <summary>The confirmation box's panel (kept clickable by the InteractMuter, drawn over the world).</summary>
        private static GameObject ConfirmPanel;

        /// <summary>The world's one "are you sure?" box (built before the streets, whose dungeon sigils use it).</summary>
        private static ConfirmPrompt BuildConfirmPrompt(Transform systems)
        {
            var prompt = UdonSharpUndo.AddComponent<ConfirmPrompt>(Child(systems, "ConfirmPrompt", Vector3.zero).gameObject);
            var go = new GameObject("ConfirmPromptCanvas", typeof(RectTransform));
            go.transform.SetParent(prompt.transform, false);
            MakeWorldCanvas(go, new Vector2(840, 540), Vector3.zero, 0.001f);
            RectTransform rt = (RectTransform)go.transform;
            UdonBehaviour target = UdonSharpEditorUtility.GetBackingUdonBehaviour(prompt);
            Panel(rt, "Background", Vector2.zero, new Vector2(840, 540), TrainerBg);
            prompt.titleLabel = TitlePlate(rt, "Title", new Vector2(0, 205), new Vector2(720, 90), "", Color.white, 30);
            prompt.bodyLabel = Label(rt, "Body", new Vector2(0, 15), new Vector2(740, 250), "", 28, TextAnchor.MiddleCenter);
            prompt.bodyLabel.color = new Color(1f, 0.95f, 0.85f);
            GameObject yes = Button(rt, "ConfirmYes", new Vector2(-195, -200), new Vector2(340, 80), "Enter", new Color(0.25f, 0.5f, 0.3f), target, nameof(ConfirmPrompt.Yes));
            GameObject no = Button(rt, "ConfirmCancel", new Vector2(195, -200), new Vector2(340, 80), "Not now", new Color(0.45f, 0.25f, 0.2f), target, nameof(ConfirmPrompt.No));
            prompt.yesLabel = yes.GetComponentInChildren<Text>();
            prompt.noLabel = no.GetComponentInChildren<Text>();
            ApplyCombatFont(rt);
            go.SetActive(false);
            prompt.root = go;
            _confirmPrompt = prompt;
            ConfirmPanel = go;
            return prompt;
        }

        /// <summary>
        /// Makes a sigil's pads and rune stone clickable and gives it its countdown and its warning tick. 'padRings' are
        /// the pad ring decals (FlatDecal: quads laid flat); 'runeStone' is the solid stone in the middle (it keeps its
        /// collider). 'large' = a dungeon that asks before you take a pad.
        /// </summary>
        private static void SigilControls(DungeonSigil sigil, Transform sigilRoot, Renderer[] padRings, GameObject runeStone, bool large,
            List<UdonSharpBehaviour> behaviours)
        {
            string hint = "Enter " + sigil.dungeonName;
            for (int i = 0; i < padRings.Length; i++)
            {
                if (padRings[i] == null) continue;
                GameObject plate = padRings[i].gameObject;
                // The ring is a quad laid flat (its local Z points down): a thin solid plate just over it.
                var box = plate.AddComponent<BoxCollider>();
                box.center = new Vector3(0f, 0f, -0.01f);
                box.size = new Vector3(1f, 1f, 0.06f);
                SigilClick(plate, sigil, "ClickPad" + i, hint, behaviours);
            }
            if (runeStone != null) SigilClick(runeStone, sigil, nameof(DungeonSigil.ClickPad), hint, behaviours);

            // The countdown: a big number that the sigil holds out toward whoever is looking (DungeonSigil.ShowCountdown).
            Text count = WorldText(sigilRoot, "SigilCountdown", new Vector3(0, 2.3f, 0), Quaternion.identity, new Vector2(360, 260), 0.006f, "", 120);
            count.color = new Color(1f, 0.86f, 0.45f);
            count.transform.parent.gameObject.SetActive(false);
            sigil.countdownLabel = count;

            // The warning tick, heard by everyone near the sigil.
            var audio = Child(sigilRoot, "SigilAudio", new Vector3(0, 1.5f, 0)).gameObject.AddComponent<AudioSource>();
            audio.playOnAwake = false;
            audio.spatialBlend = 0.85f;
            audio.minDistance = 5f;
            audio.maxDistance = 26f;
            audio.rolloffMode = AudioRolloffMode.Linear;
            sigil.warnAudio = audio;
            sigil.warnTick = UiClip("Sigil_Warn");

            sigil.countdownSeconds = large ? DungeonCountdown : TowerCountdown;
            sigil.warnOnEnter = large;
            sigil.prompt = large ? _confirmPrompt : null;
            sigil.warnText = DungeonWarning;
            if (large && _confirmPrompt == null)
                Debug.LogWarning("[WizardsVRC World] " + sigil.dungeonName + ": no confirmation box was built before the streets; its sigil won't ask before entering.");
        }

        private static void SigilClick(GameObject go, DungeonSigil sigil, string eventName, string hint, List<UdonSharpBehaviour> behaviours)
        {
            var relay = UdonSharpUndo.AddComponent<EventRelay>(go);
            relay.target = sigil;
            relay.eventName = eventName;
            UdonBehaviour backing = UdonSharpEditorUtility.GetBackingUdonBehaviour(relay);
            if (backing != null)
            {
                backing.interactText = hint;
                backing.proximity = 4f;   // from a few steps off: the click pulls you over
            }
            behaviours.Add(relay);
        }
    }
}
