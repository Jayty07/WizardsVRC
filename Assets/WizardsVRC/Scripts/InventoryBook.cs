using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDK3.Persistence;
using VRC.SDKBase;
using VRC.Udon.Common;

namespace WizardsVRC
{
    /// <summary>
    /// The backpack "book". Left page: character info, 7 equipment slots and stat totals.
    /// Right page: category tabs, a paged item grid and an item details box with Equip/Unequip.
    /// Lives on an always-active object; <see cref="bookRoot"/> is the canvas that opens in front of the player.
    /// Open with B on desktop, the hub button, or the backpack pedestal.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class InventoryBook : UdonSharpBehaviour
    {
        public const int TAB_ALL = 0;
        public const int TAB_COUNT = 1 + ItemDatabase.CATEGORY_COUNT;
        public const int CELLS_PER_PAGE = 12;
        public const int VIEW_PACK = 0;
        public const int VIEW_DECK = 1;
        public const int VIEW_QUESTS = 2;
        public const int VIEW_SETTINGS = 3;
        public const int VIEW_STATS = 4;
        public const int VIEW_NOTICES = 5;
        public const int VIEW_WARDROBE = 6;
        public const int VIEW_SHOP = 7;
        public const int VIEW_MAP = 8;
        public const int FIRST_EXTRA_VIEW = 4;

        [Header("Systems")]
        public PlayerState playerState;
        public ItemDatabase itemDatabase;
        public GameObject bookRoot;
        public float openDistance = 0.85f;
        [Tooltip("In VR the book opens at most this far away (m), within easy reach of a controller.")]
        public float vrDistance = 0.6f;
        [Tooltip("How much bigger the book opens in VR than its built size, for reading (its distance stays the same).")]
        public float vrScale = 1.2f;
        [Tooltip("The same on a desktop screen.")]
        public float desktopScale = 1.08f;
        public KeyCode toggleKey = KeyCode.B;
        [Tooltip("In VR (no keyboard) the jump button opens and closes the book, and doesn't jump.")]
        public bool vrJumpOpensBook = true;

        [Header("Bookmark tabs")]
        public GameObject backpackView;
        public GameObject deckView;
        public DeckPages deckPages;
        public Image backpackTabImage;
        public Image deckTabImage;
        public GameObject questView;
        public QuestPages questPages;
        public Image questTabImage;
        public GameObject settingsView;
        public Image settingsTabImage;
        [Tooltip("Views past Settings, in order: Stats, Notices, Wardrobe, Starshard Shop.")]
        public GameObject[] extraViews;
        public Image[] extraTabImages;
        [Tooltip("Sent 'Open' when their view is shown (null for the Stats page, which the book draws itself).")]
        public UdonSharpBehaviour[] extraPages;
        public NotificationCenter notifications;
        public QuestManager questManager;
        [Header("Stats page")]
        public Text statsOverview;
        public Text statsCombat;
        public Text statsRecords;

        [Header("Settings page")]
        public PlayerHUD hud;
        [Tooltip("Interface sounds (book opening, potions).")]
        public UiAudio uiAudio;
        public QuestGuide questGuide;
        public CharacterSelectUI selectUI;
        [Tooltip("Teleports to the castle and hides every zone (used by Go Home and Change Character).")]
        public TeleportHelper homeTeleport;
        public Text settingsCharacterLabel;
        public Text hudSettingLabel;
        public Text guideSettingLabel;
        public Text warpSettingLabel;
        public Text musicSettingLabel;
        [Tooltip("Which hip the casting wand waits at (CastPattern), right or left.")]
        public Text wandSettingLabel;
        public Text vrHudSettingLabel;
        [Tooltip("The Settings page's Debug button (shown only while DebugTools allows the local player).")]
        public GameObject debugButton;
        public DebugTools debugTools;
        public CastPattern castPattern;
        [Tooltip("Background music (the Music setting sets its volume).")]
        public MusicDirector music;
        [Tooltip("Four chimes and what the music's doing (the Sound check button).")]
        public SoundCheck soundCheck;
        public Text changeCharacterLabel;
        public Text settingsStatus;

        [Header("Avatar portrait")]
        [Tooltip("Renders the local avatar (MirrorReflection layer) into the left page's portrait. Only active while the book is open.")]
        public Camera portraitCamera;
        [Tooltip("Camera distance in front of the avatar, as a multiple of the avatar's eye height.")]
        public float portraitDistance = 1.8f;

        [Header("Left page")]
        public Text nameLabel;
        public Text infoLabel;
        public Text goldLabel;
        public Text statsLabel;
        public Text statusLabel;
        public Image[] slotIcons;
        public Text[] slotLabels;

        [Header("Right page")]
        public Image[] tabImages;
        public GameObject[] cellRoots;
        public Image[] cellIcons;
        public Text[] cellNames;
        public Text[] cellCounts;
        public Text pageLabel;

        [Header("Details")]
        public GameObject detailsPanel;
        public Text detailName;
        public Text detailBody;
        public GameObject actionButton;
        public Text actionLabel;

        private Color _tabOn = new Color(0.85f, 0.65f, 0.3f);
        private Color _tabOff = new Color(0.45f, 0.3f, 0.18f);
        private Color _emptySlot = new Color(0.55f, 0.48f, 0.38f);

        private int _tab;
        private int _page;
        private int[] _visible = new int[CharacterData.INVENTORY_SLOTS];
        private int _visibleCount;

        // Selection: an inventory index (_selInv) or an equipment slot (_selSlot); -1 = none.
        private int _selInv = -1;
        private int _selSlot = -1;

        private bool _open;
        private int _view;

        private Vector3 _bookScale = Vector3.zero;

        private void Start()
        {
            if (bookRoot != null) { _bookScale = bookRoot.transform.localScale; bookRoot.SetActive(false); }
            SetPortraitActive(false);
        }

        private bool _jumpChecked;

        private void Update()
        {
            if (Input.GetKeyDown(toggleKey)) ToggleBook();
            if (!_jumpChecked)
            {
                // In VR the jump button is the book button, so it stops jumping.
                VRCPlayerApi me = Networking.LocalPlayer;
                if (Utilities.IsValid(me))
                {
                    _jumpChecked = true;
                    if (vrJumpOpensBook && me.IsUserInVR()) me.SetJumpImpulse(0f);
                }
            }
            if (_open && (playerState == null || !playerState.HasCharacter())) CloseBook();
            if (_open && _view == VIEW_PACK) UpdatePortraitCamera();
        }

        // ------------------------------------------------------------------ bookmark tabs

        public void ShowBackpack()
        {
            _view = VIEW_PACK;
            ApplyView();
            Refresh();
        }

        public void ShowDeck()
        {
            _view = VIEW_DECK;
            ApplyView();
            if (deckPages != null) deckPages.Open();
        }

        public void ShowQuests()
        {
            _view = VIEW_QUESTS;
            ApplyView();
            if (questPages != null) questPages.Open();
        }

        public void ShowSettings()
        {
            _view = VIEW_SETTINGS;
            _confirmUntil = 0f;
            ApplyView();
            RefreshSettings("");
        }

        public void ShowStats() { ShowExtra(VIEW_STATS); }
        public void ShowNotices() { ShowExtra(VIEW_NOTICES); }
        public void ShowWardrobe() { ShowExtra(VIEW_WARDROBE); }
        public void ShowShop() { ShowExtra(VIEW_SHOP); }
        public void ShowMap() { ShowExtra(VIEW_MAP); }

        private void ShowExtra(int view)
        {
            _view = view;
            ApplyView();
            OpenExtra();
        }

        private void OpenExtra()
        {
            if (_view == VIEW_STATS) DrawStats();
            if (_view == VIEW_NOTICES && notifications != null) notifications.MarkAllRead();
            int k = _view - FIRST_EXTRA_VIEW;
            if (k >= 0 && extraPages != null && k < extraPages.Length && extraPages[k] != null) extraPages[k].SendCustomEvent("Open");
        }

        // ------------------------------------------------------------------ stats page

        private string Row(string label, string value) { return label + "  <b>" + value + "</b>\n"; }

        private string Pct(int stat)
        {
            int v = itemDatabase.GetTotalStat(playerState.current, stat);
            return (v >= 0 ? "+" : "") + v.ToString() + "%";
        }

        /// <summary>Your wizard as a whole: who you are, your totals with gear, and your records.</summary>
        public void DrawStats()
        {
            if (!HasCharacter() || itemDatabase == null) return;
            CharacterData c = playerState.current;
            int learned = 0;
            for (int i = 0; i < c.learnedSpells.Length; i++)
            {
                int b = c.learnedSpells[i];
                while (b != 0) { learned += b & 1; b >>= 1; }
            }
            int quests = 0;
            if (questManager != null)
                for (int q = 0; q < questManager.QuestCount(); q++) if (questManager.IsComplete(q)) quests++;
            if (statsOverview != null)
                statsOverview.text =
                    "<size=44><b>" + c.characterName + "</b></size>\n" +
                    "Level " + c.level.ToString() + " " + itemDatabase.SchoolName((int)c.school) + " Wizard\n\n" +
                    Row("Experience", c.level >= CharacterData.MAX_LEVEL ? "MAX" : c.xp.ToString() + " / " + c.XpToNextLevel().ToString()) +
                    Row("Health", playerState.GetHealth().ToString() + " / " + playerState.MaxHealth().ToString()) +
                    Row("Mana", playerState.GetMana().ToString() + " / " + playerState.MaxMana().ToString()) +
                    Row("Gold", c.gold.ToString()) +
                    Row("Starshards", c.starshards.ToString()) +
                    Row("Training Points", c.trainingPoints.ToString()) +
                    Row("Spells learned", learned.ToString());
            if (statsCombat != null)
                statsCombat.text =
                    "<size=36><b>With your gear</b></size>\n\n" +
                    Row("Damage", Pct(ItemDatabase.STAT_DAMAGE)) +
                    Row("Resist", Pct(ItemDatabase.STAT_RESIST)) +
                    Row("Accuracy", Pct(ItemDatabase.STAT_ACCURACY)) +
                    Row("Critical", itemDatabase.GetTotalStat(c, ItemDatabase.STAT_CRITICAL).ToString() + "%") +
                    Row("Block", itemDatabase.GetTotalStat(c, ItemDatabase.STAT_BLOCK).ToString() + "%") +
                    Row("Pierce", itemDatabase.GetTotalStat(c, ItemDatabase.STAT_PIERCE).ToString() + "%") +
                    Row("Power Pip chance", Pct(ItemDatabase.STAT_POWERPIP)) +
                    Row("Bonus health", "+" + itemDatabase.GetTotalStat(c, ItemDatabase.STAT_HEALTH).ToString()) +
                    Row("Bonus mana", "+" + itemDatabase.GetTotalStat(c, ItemDatabase.STAT_MANA).ToString());
            if (statsRecords != null)
                statsRecords.text =
                    "<size=36><b>Records</b></size>\n\n" +
                    Row("Battles won", c.battlesWon.ToString()) +
                    Row("Monsters defeated", c.monstersDefeated.ToString()) +
                    Row("Bosses defeated", c.bossesDefeated.ToString()) +
                    Row("Quests completed", quests.ToString());
        }

        // ------------------------------------------------------------------ settings

        private float _confirmUntil;

        public void SettingToggleHud()
        {
            if (hud != null) hud.ToggleHud();
            RefreshSettings("");
        }

        public void SettingToggleGuide()
        {
            if (questGuide != null) questGuide.ToggleGuide();
            RefreshSettings("");
        }

        // PS1 wobble: the vertex snap and texture warp of every PSX shader, through a global shader value (local only).
        // Off unless the player turns it on (remembered).
        private const string WarpKey = "wz_psx_warp_on";
        private bool _warpOn;

        public void SettingToggleWarp()
        {
            _warpOn = !_warpOn;
            ApplyWarp();
            PlayerData.SetBool(WarpKey, _warpOn);
            RefreshSettings("");
        }

        private void ApplyWarp()
        {
            VRCShader.SetGlobalFloat(VRCShader.PropertyToID("_Udon_PsxWarpOn"), _warpOn ? 1f : 0f);
        }

        // Music volume: full, two thirds, one third, off (local only, remembered).
        private const string MusicKey = "wz_music_step";
        private int _musicStep;

        public void SettingCycleMusic()
        {
            _musicStep = (_musicStep + 1) % 4;
            ApplyMusic();
            PlayerData.SetInt(MusicKey, _musicStep);
            RefreshSettings("");
        }

        private void ApplyMusic()
        {
            if (music != null) music.SetMasterVolume(1f - _musicStep / 3f);
        }

        public void SettingSoundCheck() { if (soundCheck != null) soundCheck.Run(); }

        private string MusicText()
        {
            if (_musicStep == 0) return "Music: Full";
            if (_musicStep == 1) return "Music: Medium";
            if (_musicStep == 2) return "Music: Quiet";
            return "Music: Off";
        }

        // The casting wand's hip (VR): right unless the player switches it (remembered).
        private const string WandKey = "wz_wand_left";

        public void SettingToggleWandHand()
        {
            if (castPattern == null) return;
            castPattern.leftHip = !castPattern.leftHip;
            PlayerData.SetBool(WandKey, castPattern.leftHip);
            RefreshSettings("");
        }

        // VR: the HUD in your view (low, bigger) or over your left hand (remembered).
        private const string HudWristKey = "wz_hud_wrist";

        public void SettingToggleVrHud()
        {
            if (hud == null) return;
            hud.vrWrist = !hud.vrWrist;
            PlayerData.SetBool(HudWristKey, hud.vrWrist);
            RefreshSettings("");
        }

        public override void OnPlayerRestored(VRCPlayerApi player)
        {
            if (!Utilities.IsValid(player) || !player.isLocal) return;
            bool on;
            bool left;
            bool wrist;
            if (hud != null && PlayerData.TryGetBool(player, HudWristKey, out wrist)) hud.vrWrist = wrist;
            if (castPattern != null && PlayerData.TryGetBool(player, WandKey, out left)) castPattern.leftHip = left;
            if (PlayerData.TryGetBool(player, WarpKey, out on)) _warpOn = on;
            ApplyWarp();
            int step;
            if (PlayerData.TryGetInt(player, MusicKey, out step)) _musicStep = Mathf.Clamp(step, 0, 3);
            ApplyMusic();
            RefreshSettings("");
        }

        /// <summary>The Debug button: closes the book and opens the debug panel in front of you.</summary>
        public void SettingOpenDebug()
        {
            if (debugTools == null || !debugTools.Allowed()) return;
            CloseBook();
            debugTools.Open();
        }

        public void SettingSaveNow()
        {
            bool ok = playerState != null && playerState.SaveNow();
            RefreshSettings(ok ? "Saved." : "Couldn't save right now.");
        }

        /// <summary>Back to the castle courtyard from wherever you are (not during a duel).</summary>
        public void SettingGoHome()
        {
            if (playerState != null && playerState.inCombat) { RefreshSettings("You can't leave in the middle of a duel."); return; }
            if (homeTeleport != null) homeTeleport.TeleportToDefault();
            CloseBook();
        }

        /// <summary>Saves and goes back to the character select room (press twice to confirm).</summary>
        public void SettingChangeCharacter()
        {
            if (playerState != null && playerState.inCombat) { RefreshSettings("You can't change character in the middle of a duel."); return; }
            if (Time.time > _confirmUntil)
            {
                _confirmUntil = Time.time + 4f;
                RefreshSettings("Press again to save and change character.");
                return;
            }
            _confirmUntil = 0f;
            if (playerState != null) playerState.SaveNow();
            CloseBook();
            if (homeTeleport != null) homeTeleport.SwitchZones();
            if (selectUI != null) selectUI.ReturnToSelect();
        }

        private void RefreshSettings(string status)
        {
            if (settingsCharacterLabel != null && HasCharacter())
            {
                CharacterData c = playerState.current;
                settingsCharacterLabel.text = c.characterName + "\nLevel " + c.level.ToString() + " " + itemDatabase.SchoolName((int)c.school) + " Wizard";
            }
            if (hudSettingLabel != null) hudSettingLabel.text = "On-screen HUD: " + (hud != null && hud.hudEnabled ? "On" : "Off");
            if (guideSettingLabel != null) guideSettingLabel.text = "Quest arrow: " + (questGuide != null && questGuide.IsGuideEnabled() ? "On" : "Off");
            if (warpSettingLabel != null) warpSettingLabel.text = "PS1 wobble: " + (_warpOn ? "On" : "Off");
            if (musicSettingLabel != null) musicSettingLabel.text = MusicText();
            if (wandSettingLabel != null) wandSettingLabel.text = "Wand hand: " + (castPattern != null && castPattern.leftHip ? "Left" : "Right");
            if (vrHudSettingLabel != null) vrHudSettingLabel.text = "VR HUD: " + (hud != null && hud.vrWrist ? "Over left hand" : "In view");
            if (changeCharacterLabel != null) changeCharacterLabel.text = Time.time <= _confirmUntil ? "Press again to confirm" : "Change Character";
            if (settingsStatus != null) settingsStatus.text = status;
            bool debug = debugTools != null && debugTools.Allowed();
            if (debugButton != null && debugButton.activeSelf != debug) debugButton.SetActive(debug);
        }

        private void ApplyView()
        {
            bool pack = _view == VIEW_PACK;
            if (backpackView != null) backpackView.SetActive(pack);
            if (deckView != null) deckView.SetActive(_view == VIEW_DECK);
            if (questView != null) questView.SetActive(_view == VIEW_QUESTS);
            if (settingsView != null) settingsView.SetActive(_view == VIEW_SETTINGS);
            if (settingsTabImage != null) settingsTabImage.color = _view == VIEW_SETTINGS ? _tabOn : _tabOff;
            if (backpackTabImage != null) backpackTabImage.color = pack ? _tabOn : _tabOff;
            if (deckTabImage != null) deckTabImage.color = _view == VIEW_DECK ? _tabOn : _tabOff;
            if (questTabImage != null) questTabImage.color = _view == VIEW_QUESTS ? _tabOn : _tabOff;
            if (extraViews != null)
                for (int k = 0; k < extraViews.Length; k++)
                    if (extraViews[k] != null && extraViews[k].activeSelf != (_view == FIRST_EXTRA_VIEW + k)) extraViews[k].SetActive(_view == FIRST_EXTRA_VIEW + k);
            if (extraTabImages != null)
                for (int k = 0; k < extraTabImages.Length; k++)
                    if (extraTabImages[k] != null) extraTabImages[k].color = _view == FIRST_EXTRA_VIEW + k ? _tabOn : _tabOff;
            if (_open)
            {
                if (pack) UpdatePortraitCamera();
                SetPortraitActive(pack);
            }
        }

        // ------------------------------------------------------------------ avatar portrait

        private void SetPortraitActive(bool active)
        {
            if (portraitCamera != null) portraitCamera.gameObject.SetActive(active);
        }

        /// <summary>Keeps the portrait camera in front of the avatar, facing it, framed to the avatar's height.</summary>
        private void UpdatePortraitCamera()
        {
            if (portraitCamera == null) return;
            VRCPlayerApi local = Networking.LocalPlayer;
            if (!Utilities.IsValid(local)) return;
            float eye = local.GetAvatarEyeHeightAsMeters();
            if (eye < 0.2f) eye = 1.6f;
            Vector3 feet = local.GetPosition();
            Vector3 forward = local.GetRotation() * Vector3.forward;
            forward.y = 0f;
            if (forward.sqrMagnitude < 0.001f) forward = Vector3.forward;
            forward.Normalize();
            Vector3 target = feet + Vector3.up * (eye * 0.55f);
            Transform cam = portraitCamera.transform;
            cam.position = target + forward * (eye * portraitDistance);
            cam.rotation = Quaternion.LookRotation(-forward, Vector3.up);
        }

        // ------------------------------------------------------------------ open / close

        /// <summary>VR: the jump button opens and closes the book (desktop keeps B, and jumps as usual).</summary>
        public override void InputJump(bool value, UdonInputEventArgs args)
        {
            if (!value || !vrJumpOpensBook) return;
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || !me.IsUserInVR()) return;
            ToggleBook();
        }

        public void ToggleBook()
        {
            if (_open) CloseBook();
            else OpenBook();
        }

        public void OpenBook()
        {
            if (playerState == null || !playerState.HasCharacter() || bookRoot == null) return;
            VRCPlayerApi local = Networking.LocalPlayer;
            if (Utilities.IsValid(local))
            {
                VRCPlayerApi.TrackingData head = local.GetTrackingData(VRCPlayerApi.TrackingDataType.Head);
                Vector3 forward = head.rotation * Vector3.forward;
                forward.y = 0f;
                if (forward.sqrMagnitude < 0.001f) forward = Vector3.forward;
                forward.Normalize();
                bookRoot.SetActive(false);   // not in its own way
                float d = ClearDistance(local, head.position, forward, openDistance);
                bookRoot.transform.position = head.position + forward * d + Vector3.down * 0.12f * d / openDistance;
                // Nearer, smaller: it looks the same size wherever it ends up.
                if (_bookScale == Vector3.zero) _bookScale = bookRoot.transform.localScale;
                bookRoot.transform.localScale = _bookScale * (d / Mathf.Max(0.1f, openDistance)) * (local.IsUserInVR() ? vrScale : desktopScale);
                bookRoot.transform.rotation = Quaternion.LookRotation(forward, Vector3.up);
            }
            _open = true;
            bookRoot.SetActive(true);
            if (uiAudio != null) uiAudio.PlayBookOpen();
            ClearSelection();
            SetStatus("");
            ApplyView();
            if (_view == VIEW_DECK && deckPages != null) deckPages.Open();
            else if (_view == VIEW_QUESTS && questPages != null) questPages.Open();
            else if (_view == VIEW_SETTINGS) RefreshSettings("");
            else if (_view >= FIRST_EXTRA_VIEW) OpenExtra();
            else Refresh();
        }


        // Everything solid except players, UI and walk-through layers.
        private const int MenuBlockMask = ~((1 << 2) | (1 << 5) | (1 << 9) | (1 << 10) | (1 << 12) | (1 << 17) | (1 << 18));

        /// <summary>
        /// How far ahead of your head a panel can float with nothing in the way: a table, a wall or the person you're
        /// talking to between you and it blocks a VR controller's pointer (and in VR it starts closer, within easy reach).
        /// Checked from your eyes and from hand height.
        /// </summary>
        private float ClearDistance(VRCPlayerApi local, Vector3 head, Vector3 forward, float want)
        {
            if (local.IsUserInVR()) want = Mathf.Min(want, vrDistance);
            float d = want;
            RaycastHit hit;
            if (Physics.SphereCast(head, 0.18f, forward, out hit, want + 0.3f, MenuBlockMask, QueryTriggerInteraction.Ignore)) d = Mathf.Min(d, hit.distance - 0.12f);
            Vector3 hands = head + Vector3.down * 0.55f;
            if (Physics.SphereCast(hands, 0.12f, forward, out hit, want + 0.3f, MenuBlockMask, QueryTriggerInteraction.Ignore)) d = Mathf.Min(d, hit.distance - 0.1f);
            return Mathf.Max(0.35f, d);
        }

        public void CloseBook()
        {
            _open = false;
            if (tooltip != null) tooltip.Hide();
            if (bookRoot != null) bookRoot.SetActive(false);
            SetPortraitActive(false);
            if (playerState != null && playerState.IsDirty()) playerState.SaveNow();
        }

        // ------------------------------------------------------------------ uGUI events

        public void Tab0() { SetTab(0); }
        public void Tab1() { SetTab(1); }
        public void Tab2() { SetTab(2); }
        public void Tab3() { SetTab(3); }
        public void Tab4() { SetTab(4); }
        public void Tab5() { SetTab(5); }
        public void Tab6() { SetTab(6); }
        public void Tab7() { SetTab(7); }
        public void Tab8() { SetTab(8); }
        public void Tab9() { SetTab(9); }

        public void Cell0() { SelectCell(0); }
        public void Cell1() { SelectCell(1); }
        public void Cell2() { SelectCell(2); }
        public void Cell3() { SelectCell(3); }
        public void Cell4() { SelectCell(4); }
        public void Cell5() { SelectCell(5); }
        public void Cell6() { SelectCell(6); }
        public void Cell7() { SelectCell(7); }
        public void Cell8() { SelectCell(8); }
        public void Cell9() { SelectCell(9); }
        public void Cell10() { SelectCell(10); }
        public void Cell11() { SelectCell(11); }

        public ItemTooltip tooltip;
        public void HoverCell0() { HoverCell(0); }
        public void HoverCell1() { HoverCell(1); }
        public void HoverCell2() { HoverCell(2); }
        public void HoverCell3() { HoverCell(3); }
        public void HoverCell4() { HoverCell(4); }
        public void HoverCell5() { HoverCell(5); }
        public void HoverCell6() { HoverCell(6); }
        public void HoverCell7() { HoverCell(7); }
        public void HoverCell8() { HoverCell(8); }
        public void HoverCell9() { HoverCell(9); }
        public void HoverCell10() { HoverCell(10); }
        public void HoverCell11() { HoverCell(11); }
        public void HoverSlot0() { HoverSlot(0); }
        public void HoverSlot1() { HoverSlot(1); }
        public void HoverSlot2() { HoverSlot(2); }
        public void HoverSlot3() { HoverSlot(3); }
        public void HoverSlot4() { HoverSlot(4); }
        public void HoverSlot5() { HoverSlot(5); }
        public void HoverSlot6() { HoverSlot(6); }
        public void HoverSlot7() { HoverSlot(7); }
        public void Unhover() { if (tooltip != null) tooltip.Hide(); }

        private void HoverCell(int cell)
        {
            int i = _page * CELLS_PER_PAGE + cell;
            if (tooltip == null || !HasCharacter() || i >= _visibleCount || cellRoots == null) return;
            tooltip.ShowItem(playerState.current.inventoryItemIds[_visible[i]], cellRoots[cell].transform);
        }

        private void HoverSlot(int slot)
        {
            if (tooltip == null || !HasCharacter() || slotIcons == null) return;
            int id = playerState.current.equipped[slot];
            if (id == 0) { tooltip.Hide(); return; }
            tooltip.ShowItem(id, slotIcons[slot].transform);
        }

        public void Slot0() { SelectSlot(0); }
        public void Slot1() { SelectSlot(1); }
        public void Slot2() { SelectSlot(2); }
        public void Slot3() { SelectSlot(3); }
        public void Slot4() { SelectSlot(4); }
        public void Slot5() { SelectSlot(5); }
        public void Slot6() { SelectSlot(6); }
        public void Slot7() { SelectSlot(7); }

        public void PrevPage()
        {
            if (_page > 0) _page--;
            ClearSelection();
            Refresh();
        }

        public void NextPage()
        {
            if (_page < PageCount() - 1) _page++;
            ClearSelection();
            Refresh();
        }

        /// <summary>The details box button: Equip for a backpack item, Unequip for a worn item.</summary>
        public void DoAction()
        {
            if (!HasCharacter()) return;
            if (_selSlot >= 0) Unequip(_selSlot);
            else if (_selInv >= 0 && itemDatabase.IsPotion(playerState.current.inventoryItemIds[_selInv])) Drink(_selInv);
            else if (_selInv >= 0) Equip(_selInv);
            Refresh();
        }

        // ------------------------------------------------------------------ potions

        private void Drink(int invIndex)
        {
            CharacterData c = playerState.current;
            int itemId = c.inventoryItemIds[invIndex];
            if (playerState.inCombat)
            {
                SetStatus("In battle, drink potions with the Potion button (it uses your turn).");
                return;
            }
            int heal = itemDatabase.GetPotionHealth(itemId);
            int mana = itemDatabase.GetPotionMana(itemId);
            bool helps = (heal > 0 && playerState.GetHealth() < playerState.MaxHealth()) || (mana > 0 && playerState.GetMana() < playerState.MaxMana());
            if (!helps)
            {
                SetStatus("You're already topped up.");
                return;
            }
            if (!c.RemoveItemAt(invIndex, 1)) return;
            if (uiAudio != null) uiAudio.PlayHeal();
            if (heal > 0) playerState.Heal(heal);
            if (mana > 0) playerState.RestoreMana(mana);
            playerState.MarkDirty();
            SetStatus("You drink the " + itemDatabase.GetName(itemId) + ".");
            if (c.FindItem(itemId) < 0) ClearSelection();
        }

        // ------------------------------------------------------------------ equipment

        private void Equip(int invIndex)
        {
            CharacterData c = playerState.current;
            int itemId = c.inventoryItemIds[invIndex];
            string reason = itemDatabase.CheckCanEquip(c, itemId);
            if (reason != "")
            {
                SetStatus(reason);
                return;
            }
            int slot = itemDatabase.GetCategory(itemId);
            bool deck = itemDatabase.IsDeck(itemId);
            if (deck && c.DeckListFor(itemId, false) < 0 && !c.CanClaimDeckList())
            {
                SetStatus("Your spellbook can keep " + CharacterData.DECK_COUNT.ToString() + " decks. Sell or drop one first.");
                return;
            }
            int previous = c.equipped[slot];
            if (!c.RemoveItemAt(invIndex, 1)) return;
            c.equipped[slot] = (ushort)itemId;
            if (previous != 0 && !c.AddItem(previous, 1))
            {
                // No room for the old item: undo.
                c.equipped[slot] = (ushort)previous;
                c.AddItem(itemId, 1);
                SetStatus("Your backpack is full.");
                return;
            }
            if (deck) c.DeckListFor(itemId, true);
            playerState.MarkDirty();
            SetStatus("Equipped " + itemDatabase.GetName(itemId) + (deck ? ". Fill it with spells in the Deck tab." : "."));
            ClearSelection();
            _selSlot = slot;
        }

        private void Unequip(int slot)
        {
            CharacterData c = playerState.current;
            int itemId = c.equipped[slot];
            if (itemId == 0) return;
            if (slot == CharacterData.EQUIP_DECK)
            {
                SetStatus("You always need a deck. Equip another deck to swap.");
                return;
            }
            if (!c.AddItem(itemId, 1))
            {
                SetStatus("Your backpack is full.");
                return;
            }
            c.equipped[slot] = 0;
            playerState.MarkDirty();
            SetStatus("Unequipped " + itemDatabase.GetName(itemId) + ".");
            ClearSelection();
        }

        // ------------------------------------------------------------------ selection / filtering

        private void SetTab(int tab)
        {
            _tab = Mathf.Clamp(tab, 0, TAB_COUNT - 1);
            _page = 0;
            ClearSelection();
            Refresh();
        }

        private void SelectCell(int cell)
        {
            int i = _page * CELLS_PER_PAGE + cell;
            if (i >= _visibleCount) return;
            _selSlot = -1;
            _selInv = _visible[i];
            SetStatus("");
            Refresh();
        }

        private void SelectSlot(int slot)
        {
            if (!HasCharacter()) return;
            _selInv = -1;
            _selSlot = playerState.current.equipped[slot] != 0 ? slot : -1;
            SetStatus(_selSlot < 0 ? "No " + itemDatabase.GetCategoryName(slot) + " equipped." : "");
            Refresh();
        }

        private void ClearSelection()
        {
            _selInv = -1;
            _selSlot = -1;
        }

        private void BuildVisibleList()
        {
            CharacterData c = playerState.current;
            int used = c.UsedInventorySlots();
            _visibleCount = 0;
            for (int i = 0; i < used; i++)
            {
                int id = c.inventoryItemIds[i];
                if (id == 0 || c.inventoryCounts[i] == 0) continue;
                if (_tab != TAB_ALL && itemDatabase.GetCategory(id) != _tab - 1) continue;
                _visible[_visibleCount++] = i;
            }
        }

        private int PageCount()
        {
            return Mathf.Max(1, (_visibleCount + CELLS_PER_PAGE - 1) / CELLS_PER_PAGE);
        }

        // ------------------------------------------------------------------ drawing

        public void Refresh()
        {
            if (!HasCharacter() || itemDatabase == null) return;
            CharacterData c = playerState.current;
            c.EnsureArrays();

            if (nameLabel != null) nameLabel.text = c.characterName;
            if (infoLabel != null) infoLabel.text = "Level " + c.level.ToString() + " " + itemDatabase.SchoolName((int)c.school) + " Wizard";
            if (goldLabel != null) goldLabel.text = "Gold: " + c.gold.ToString();

            for (int s = 0; s < CharacterData.EQUIP_SLOTS; s++)
            {
                int id = c.equipped[s];
                if (slotIcons != null && s < slotIcons.Length && slotIcons[s] != null)
                    slotIcons[s].color = id != 0 ? itemDatabase.GetIconColor(id) : _emptySlot;
                if (slotLabels != null && s < slotLabels.Length && slotLabels[s] != null)
                    slotLabels[s].text = itemDatabase.GetCategoryName(s) + "\n" + (id != 0 ? itemDatabase.GetName(id) : "(empty)");
            }

            if (statsLabel != null)
            {
                statsLabel.text =
                    "Health  " + playerState.GetHealth().ToString() + " / " + playerState.MaxHealth().ToString() +
                    "      Mana  " + playerState.GetMana().ToString() + " / " + playerState.MaxMana().ToString() + "\n" +
                    "Damage  +" + itemDatabase.GetTotalStat(c, ItemDatabase.STAT_DAMAGE).ToString() + "%" +
                    "    Resist  +" + itemDatabase.GetTotalStat(c, ItemDatabase.STAT_RESIST).ToString() + "%" +
                    "    Accuracy  +" + itemDatabase.GetTotalStat(c, ItemDatabase.STAT_ACCURACY).ToString() + "%\n" +
                    "Critical  " + itemDatabase.GetTotalStat(c, ItemDatabase.STAT_CRITICAL).ToString() + "%" +
                    "    Block  " + itemDatabase.GetTotalStat(c, ItemDatabase.STAT_BLOCK).ToString() + "%" +
                    "    Pierce  " + itemDatabase.GetTotalStat(c, ItemDatabase.STAT_PIERCE).ToString() + "%" +
                    "    Power Pip  +" + itemDatabase.GetTotalStat(c, ItemDatabase.STAT_POWERPIP).ToString() + "%";
            }

            if (tabImages != null)
                for (int t = 0; t < tabImages.Length; t++)
                    if (tabImages[t] != null) tabImages[t].color = t == _tab ? _tabOn : _tabOff;

            BuildVisibleList();
            _page = Mathf.Clamp(_page, 0, PageCount() - 1);
            for (int cell = 0; cell < CELLS_PER_PAGE; cell++)
            {
                int i = _page * CELLS_PER_PAGE + cell;
                bool has = i < _visibleCount;
                if (cellRoots != null && cell < cellRoots.Length && cellRoots[cell] != null) cellRoots[cell].SetActive(has);
                if (!has) continue;
                int inv = _visible[i];
                int id = c.inventoryItemIds[inv];
                int count = c.inventoryCounts[inv];
                if (cellIcons[cell] != null) cellIcons[cell].color = itemDatabase.GetIconColor(id);
                if (cellNames[cell] != null) cellNames[cell].text = itemDatabase.GetName(id);
                if (cellCounts[cell] != null) cellCounts[cell].text = count > 1 ? "x" + count.ToString() : "";
            }
            if (pageLabel != null)
                pageLabel.text = "Page " + (_page + 1).ToString() + " / " + PageCount().ToString() +
                                 "   (" + c.UsedInventorySlots().ToString() + "/" + CharacterData.INVENTORY_SLOTS.ToString() + ")";

            DrawDetails(c);
        }

        private void DrawDetails(CharacterData c)
        {
            int itemId = 0;
            bool worn = false;
            if (_selSlot >= 0) { itemId = c.equipped[_selSlot]; worn = true; }
            else if (_selInv >= 0 && _selInv < CharacterData.INVENTORY_SLOTS) itemId = c.inventoryItemIds[_selInv];

            bool show = itemId != 0;
            if (detailsPanel != null) detailsPanel.SetActive(show);
            if (!show) return;

            if (detailName != null)
                detailName.text = itemDatabase.GetName(itemId) + "  (" + itemDatabase.GetCategoryName(itemDatabase.GetCategory(itemId)) + ")";
            if (detailBody != null)
            {
                string spells = itemDatabase.ItemCardTextFor(itemId, (int)c.school);
                detailBody.text = itemDatabase.GetDescription(itemId) + "\n" + itemDatabase.GetStatSummary(itemId) + (spells.Length > 0 ? "\n" + spells : "");
            }

            bool potion = !worn && itemDatabase.IsPotion(itemId);
            bool canAct = worn || potion || itemDatabase.IsEquippable(itemId);
            if (actionButton != null) actionButton.SetActive(canAct);
            if (actionLabel != null) actionLabel.text = worn ? "Unequip" : (potion ? "Drink" : "Equip");
        }

        private bool HasCharacter()
        {
            return playerState != null && playerState.HasCharacter() && playerState.current != null;
        }

        private void SetStatus(string message)
        {
            if (statusLabel != null) statusLabel.text = message;
        }
    }
}
