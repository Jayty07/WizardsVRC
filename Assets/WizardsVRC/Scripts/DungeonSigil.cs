using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDK3.UdonNetworkCalling;
using VRC.SDKBase;
using VRC.Udon.Common.Interfaces;

namespace WizardsVRC
{
    /// <summary>
    /// A Wizard101-style dungeon entrance: a sigil on the ground with four pads, standing outside the dungeon (for a
    /// dungeon zone, in the area before it, in front of its barred tunnel). Click a pad (or the rune stone in the
    /// middle) and you're pulled onto a free pad and a countdown starts over the sigil; others can click to take the free
    /// pads until it runs out (its last five seconds each sound a warning tick), then everyone on a pad goes in together.
    /// Walk off your pad and you give it up. Walking over a pad does nothing: taking one is a choice, and a large dungeon
    /// (warnOnEnter) asks first, since it runs longer and hits harder than a street fight. While that party is
    /// inside, the dungeon is theirs: the sigil shows it's in use and nobody else can enter (the way in is barred; the
    /// only way in is the sigil). It opens again once the whole party has left: through an exit, by going home, by
    /// leaving the instance. The referee is the owner; everyone reports their own pad and their own leaving.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
    public class DungeonSigil : UdonSharpBehaviour
    {
        public const int PADS = 4;
        public const int STATE_OPEN = 0, STATE_COUNTDOWN = 1, STATE_INSIDE = 2;

        [Header("Sigil")]
        public string dungeonName = "the dungeon";
        [Tooltip("The four pads' centres.")]
        public Transform[] pads;
        public float padRadius = 1.1f;
        public Renderer[] padRenderers;
        public Material padIdle;
        public Material padTaken;
        public Text statusLabel;
        public int countdownSeconds = 10;

        [Header("Taking a pad")]
        [Tooltip("The big number over the sigil while the countdown runs. It's held out from the middle toward whoever is " +
                 "looking, so the rune stone is never in front of it.")]
        public Text countdownLabel;
        [Tooltip("How high over the pads the number hangs, and how far out from the middle toward you (m).")]
        public float countdownHeight = 2.3f;
        public float countdownOut = 0.75f;
        [Tooltip("Plays the warning tick at the sigil, so everyone near it hears the party about to go in.")]
        public AudioSource warnAudio;
        public AudioClip warnTick;
        [Tooltip("The countdown's last seconds that sound the warning tick.")]
        public int warnSeconds = 5;
        [Tooltip("Stepping this far (m) past your pad's edge gives the pad up.")]
        public float leaveMargin = 0.5f;

        [Header("Large dungeons")]
        [Tooltip("Ask before taking a pad: a long dungeon with harder enemies (the dungeons painted on a street; boss towers don't ask).")]
        public bool warnOnEnter;
        [Tooltip("The shared confirmation box.")]
        public ConfirmPrompt prompt;
        [TextArea(2, 5)]
        public string warnText = "You are about to enter a dungeon, these usually last longer than your average encounter and feature harder enemies. Would you still like to continue?";

        [Header("Inside")]
        [Tooltip("Where the party arrives inside (they're spread out sideways from it).")]
        public Transform start;
        [Tooltip("Where you come out (by the sigil).")]
        public Transform outside;
        [Tooltip("Loads the destination area before a teleport (a boss tower is its own area, far away).")]
        public AreaCuller culler;
        [Tooltip("World-space box round the dungeon's inside: a party member found outside it has left.")]
        public Vector3 boundsMin;
        public Vector3 boundsMax;
        [Tooltip("A second box that also counts as inside (the casino's roof, where its finale is fought). Zero size = none.")]
        public Vector3 extraMin;
        public Vector3 extraMax;
        [Tooltip("Further boxes that count as inside (a dungeon zone's tunnel home, a secret boss's arena reached from it).")]
        public Vector3[] moreMin;
        public Vector3[] moreMax;

        [Header("Story seal")]
        [Tooltip("Quests (save ids) that open it: sealed for a wizard who hasn't started any of them (a street boss's tower opens " +
                 "when the story sends you to fight the boss). Empty = always open.")]
        public int[] openIfStarted;
        [Tooltip("A quest (save id) that opens it once finished, as a street's gate opens (-1 = none). A dungeon zone's sigil " +
                 "takes its gate's quest; it's also open to anyone who has started one of the zone's own quests.")]
        public int openIfComplete = -1;
        public QuestManager questManager;
        [Tooltip("Shown on the sign while it's sealed for you.")]
        public string sealedText = "";

        [UdonSynced] public int state;
        [UdonSynced] public int countdownEndMs;
        [UdonSynced] public int[] padIds = new int[PADS];
        [UdonSynced] public int[] party = new int[PADS];
        [UdonSynced] public int entryId;

        private int _myPad = -1;          // the pad I've taken (asked the referee for); -1 = none
        private float _padAt = -100f;     // when I took it: the referee's answer and the pull each take a moment
        private int _wantPad = -1;        // the pad I clicked (-1 = the rune stone: any free one)
        private int _pullPad = -1;
        private bool _countOn;
        private int _tickedSecond = -1;
        private float _pulse;
        private float _nextCheck;
        private int _enteredId = -1;
        private float _enteredAt = -100f;
        private bool _leaveSent;
        private string _lastText = "";

        private int Now() { return Networking.GetServerTimeInMilliseconds(); }

        private void Start()
        {
            if (padIds == null || padIds.Length != PADS) padIds = new int[PADS];
            if (party == null || party.Length != PADS) party = new int[PADS];
            RefreshVisuals();
        }

        // ------------------------------------------------------------------ local player

        private void Update()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            if (Networking.IsOwner(gameObject)) RefereeTick();
            ShowCountdown(me);
            if (Time.time < _nextCheck) return;
            _nextCheck = Time.time + 0.2f;
            Vector3 pos = me.GetPosition();
            int id = me.playerId;

            if (state == STATE_INSIDE && InParty(id))
            {
                // Arrived (or still there)? Left by any route other than the exit (going home, a teleport)?
                if (_enteredId == entryId && !_leaveSent && Time.time - _enteredAt > 4f && !Inside(pos))
                {
                    _leaveSent = true;
                    SendCustomNetworkEvent(NetworkEventTarget.Owner, nameof(NetLeave), id);
                }
                return;
            }

            if (_myPad >= 0)
            {
                // On a pad. It's given up by walking off it; it's lost if another party went in, or the referee never
                // seated me (every pad was taken by the time my click arrived).
                bool walkedOff = false;
                bool lost = state == STATE_INSIDE || pads == null || _myPad >= pads.Length || pads[_myPad] == null;
                if (!lost && Time.time - _padAt > 1f)
                {
                    Vector3 d = pos - pads[_myPad].position;
                    float reach = padRadius + leaveMargin;
                    walkedOff = Mathf.Abs(d.y) > 2.5f || d.x * d.x + d.z * d.z > reach * reach;
                }
                if (!lost && !walkedOff && Time.time - _padAt > 3f && SyncedPad(id) < 0) lost = true;
                if (walkedOff || lost)
                {
                    _myPad = -1;
                    if (walkedOff) SendCustomNetworkEvent(NetworkEventTarget.Owner, nameof(NetPad), id, -1);
                }
            }
            UpdateLabel();
        }

        // ------------------------------------------------------------------ taking a pad (click)

        /// <summary>The pads' click plates (EventRelay): that pad if it's free, else the nearest free one.</summary>
        public void ClickPad0() { Click(0); }
        public void ClickPad1() { Click(1); }
        public void ClickPad2() { Click(2); }
        public void ClickPad3() { Click(3); }
        /// <summary>The rune stone in the middle: the nearest free pad.</summary>
        public void ClickPad() { Click(-1); }

        private void Click(int pad)
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || _myPad >= 0) return;
            // Taken by a party, sealed for me, or full: the sign over the sigil says which.
            if (state == STATE_INSIDE || !Unsealed() || FreePad(pad, me.GetPosition()) < 0) return;
            _wantPad = pad;
            if (warnOnEnter && prompt != null)
            {
                prompt.Ask(dungeonName, warnText, "Enter", "Not now", this, nameof(ConfirmEnter));
                return;
            }
            TakePad();
        }

        /// <summary>The confirmation box's "Enter" (ConfirmPrompt).</summary>
        public void ConfirmEnter() { TakePad(); }

        /// <summary>Onto a free pad: pulled there now, and the referee told (it starts the countdown).</summary>
        private void TakePad()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || _myPad >= 0 || state == STATE_INSIDE || !Unsealed()) return;
            int pad = FreePad(_wantPad, me.GetPosition());
            if (pad < 0) return;
            _myPad = pad;
            _padAt = Time.time;
            _pullPad = pad;
            _PullNow();
            SendCustomNetworkEvent(NetworkEventTarget.Owner, nameof(NetPad), me.playerId, pad);
        }

        /// <summary>The wanted pad if nobody is on it, else the free pad nearest 'from'; -1 when all four are taken.</summary>
        private int FreePad(int want, Vector3 from)
        {
            if (pads == null || padIds == null) return -1;
            if (want >= 0 && want < PADS && want < pads.Length && pads[want] != null && padIds[want] == 0) return want;
            int best = -1;
            float bestD = 0f;
            for (int i = 0; i < PADS && i < pads.Length; i++)
            {
                if (pads[i] == null || padIds[i] != 0) continue;
                float d = (pads[i].position - from).sqrMagnitude;
                if (best < 0 || d < bestD) { best = i; bestD = d; }
            }
            return best;
        }

        /// <summary>The pad the referee has me on (-1 = none).</summary>
        private int SyncedPad(int id)
        {
            if (padIds == null) return -1;
            for (int i = 0; i < PADS && i < padIds.Length; i++) if (padIds[i] == id) return i;
            return -1;
        }

        /// <summary>The middle of the sigil (the pads stand round it).</summary>
        private Vector3 SigilCentre()
        {
            Vector3 sum = Vector3.zero;
            int n = 0;
            if (pads == null) return transform.position;
            for (int i = 0; i < pads.Length; i++)
            {
                if (pads[i] == null) continue;
                sum += pads[i].position;
                n++;
            }
            return n > 0 ? sum / n : transform.position;
        }

        /// <summary>Pulls me onto my pad, facing the middle of the sigil (a frame late when a network update asked for it).</summary>
        public void _PullNow()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            int pad = _pullPad;
            _pullPad = -1;
            if (!Utilities.IsValid(me) || pad < 0 || pad != _myPad || pads == null || pad >= pads.Length || pads[pad] == null) return;
            Vector3 at = pads[pad].position;
            Vector3 look = SigilCentre() - at;
            look.y = 0f;
            Quaternion rot = look.sqrMagnitude > 0.01f ? Quaternion.LookRotation(look.normalized) : me.GetRotation();
            me.TeleportTo(at + Vector3.up * 0.1f, rot);
            _padAt = Time.time;
        }

        /// <summary>The referee's answer: I may hold another pad than the one I asked for (someone's click got there first).</summary>
        private void CheckSeat()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || _myPad < 0 || state == STATE_INSIDE) return;
            int got = SyncedPad(me.playerId);
            if (got < 0 || got == _myPad) return;
            _myPad = got;
            _padAt = Time.time;
            _pullPad = got;
            // Not now: this can run inside OnDeserialization, and VRChat says never to teleport during a network update.
            SendCustomEventDelayedFrames(nameof(_PullNow), 1);
        }

        /// <summary>
        /// The countdown over the sigil: a big number on your side of the rune stone, facing you, red for its last seconds,
        /// and a warning tick as each of those seconds starts (a little higher each time).
        /// </summary>
        private void ShowCountdown(VRCPlayerApi me)
        {
            bool on = state == STATE_COUNTDOWN;
            if (!on && !_countOn) return;
            _countOn = on;
            int secs = on ? Mathf.Max(0, Mathf.CeilToInt((countdownEndMs - Now()) / 1000f)) : 0;
            if (countdownLabel != null)
            {
                Transform plate = countdownLabel.transform.parent;
                if (plate.gameObject.activeSelf != on) plate.gameObject.SetActive(on);
                if (on)
                {
                    string want = secs.ToString();
                    if (countdownLabel.text != want) countdownLabel.text = want;
                    countdownLabel.color = secs <= warnSeconds ? new Color(1f, 0.34f, 0.26f) : new Color(1f, 0.86f, 0.45f);
                    // On your side of the middle, facing you, upright.
                    Vector3 centre = SigilCentre();
                    Vector3 toMe = me.GetTrackingData(VRCPlayerApi.TrackingDataType.Head).position - centre;
                    toMe.y = 0f;
                    float away = toMe.magnitude;
                    Vector3 outward = away > 0.05f ? toMe / away : Vector3.forward;
                    plate.position = centre + Vector3.up * countdownHeight + outward * Mathf.Min(countdownOut, away * 0.5f);
                    plate.rotation = Quaternion.LookRotation(-outward);
                    _pulse = Mathf.MoveTowards(_pulse, 0f, Time.deltaTime * 3f);
                    float sc = 1f + 0.3f * _pulse * _pulse;
                    countdownLabel.transform.localScale = new Vector3(sc, sc, 1f);
                }
            }
            if (!on) { _tickedSecond = -1; _pulse = 0f; return; }
            if (secs == _tickedSecond) return;
            // A new second. (Not the first one seen: a countdown met halfway doesn't tick the moment you see it.)
            if (_tickedSecond >= 0 && secs > 0 && secs <= warnSeconds)
            {
                _pulse = 1f;
                if (warnAudio != null && warnTick != null && warnAudio.gameObject.activeInHierarchy)
                {
                    warnAudio.pitch = 1f + (warnSeconds - secs) * 0.05f;
                    warnAudio.PlayOneShot(warnTick);
                }
            }
            _tickedSecond = secs;
        }

        /// <summary>
        /// Open for the local wizard: no story seal, or they've finished its gate quest, or started (or finished) one of
        /// its own quests.
        /// </summary>
        public bool Unsealed()
        {
            bool started = openIfStarted != null && openIfStarted.Length > 0;
            if ((!started && openIfComplete < 0) || questManager == null) return true;
            if (openIfComplete >= 0 && questManager.IsComplete(openIfComplete)) return true;
            if (started)
                for (int i = 0; i < openIfStarted.Length; i++) if (questManager.IsStarted(openIfStarted[i])) return true;
            return false;
        }

        private bool Inside(Vector3 p)
        {
            if (p.x >= boundsMin.x && p.x <= boundsMax.x && p.y >= boundsMin.y && p.y <= boundsMax.y && p.z >= boundsMin.z && p.z <= boundsMax.z) return true;
            if (extraMax.x > extraMin.x && p.x >= extraMin.x && p.x <= extraMax.x && p.y >= extraMin.y && p.y <= extraMax.y && p.z >= extraMin.z && p.z <= extraMax.z) return true;
            if (moreMin == null || moreMax == null) return false;
            for (int i = 0; i < moreMin.Length && i < moreMax.Length; i++)
            {
                Vector3 a = moreMin[i];
                Vector3 b = moreMax[i];
                if (p.x >= a.x && p.x <= b.x && p.y >= a.y && p.y <= b.y && p.z >= a.z && p.z <= b.z) return true;
            }
            return false;
        }

        private bool InParty(int id)
        {
            if (id <= 0 || party == null) return false;
            for (int i = 0; i < party.Length; i++) if (party[i] == id) return true;
            return false;
        }

        /// <summary>The exit's door (EventRelay): out to the sigil.</summary>
        public void LeaveDungeon()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            if (outside != null)
            {
                if (culler != null) culler.Prepare(outside.position);
                me.TeleportTo(outside.position, outside.rotation);
            }
            if (!_leaveSent && InParty(me.playerId))
            {
                _leaveSent = true;
                SendCustomNetworkEvent(NetworkEventTarget.Owner, nameof(NetLeave), me.playerId);
            }
        }

        public override void OnDeserialization()
        {
            CheckEntry();
            CheckSeat();
            RefreshVisuals();
        }

        /// <summary>The party has just been formed with me in it: in we go.</summary>
        private void CheckEntry()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || state != STATE_INSIDE || _enteredId == entryId || !InParty(me.playerId) || start == null) return;
            _enteredId = entryId;
            _enteredAt = Time.time;
            _leaveSent = false;
            _myPad = -1;
            int slot = 0;
            for (int i = 0; i < party.Length; i++) if (party[i] == me.playerId) slot = i;
            _enterPos = start.position + start.right * ((slot - 1.5f) * 1.6f);
            if (culler != null) culler.Prepare(start.position);
            // Not now: this runs inside OnDeserialization (for everyone but the referee), and VRChat says never to
            // teleport during a network update (the avatar can be left behind its own view). A frame later.
            SendCustomEventDelayedFrames(nameof(_EnterNow), 1);
        }

        private Vector3 _enterPos;

        public void _EnterNow()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || start == null || state != STATE_INSIDE || !InParty(me.playerId)) return;
            if (culler != null) culler.Prepare(start.position);
            me.TeleportTo(_enterPos, start.rotation);
            _enteredAt = Time.time;
        }

        // ------------------------------------------------------------------ referee (owner)

        [NetworkCallable]
        public void NetPad(int playerId, int pad)
        {
            if (!Networking.IsOwner(gameObject) || state == STATE_INSIDE) return;
            for (int i = 0; i < PADS; i++) if (padIds[i] == playerId) padIds[i] = 0;
            if (pad >= 0 && pad < PADS)
            {
                // The pad they were pulled to, unless another click reached me first: then any free pad (they're pulled
                // over to it when they hear), or none if all four are taken.
                if (padIds[pad] != 0)
                {
                    pad = -1;
                    for (int i = 0; i < PADS; i++) if (padIds[i] == 0) { pad = i; break; }
                }
                if (pad >= 0) padIds[pad] = playerId;
            }
            bool any = false;
            for (int i = 0; i < PADS; i++) any |= padIds[i] != 0;
            if (any && state == STATE_OPEN)
            {
                state = STATE_COUNTDOWN;
                countdownEndMs = Now() + countdownSeconds * 1000;
            }
            else if (!any) state = STATE_OPEN;
            Publish();
        }

        [NetworkCallable]
        public void NetLeave(int playerId)
        {
            if (!Networking.IsOwner(gameObject)) return;
            RemoveFromParty(playerId);
            Publish();
        }

        private void RemoveFromParty(int playerId)
        {
            bool anyLeft = false;
            for (int i = 0; i < PADS; i++)
            {
                if (party[i] == playerId) party[i] = 0;
                if (padIds[i] == playerId) padIds[i] = 0;
                anyLeft |= party[i] != 0;
            }
            if (state == STATE_INSIDE && !anyLeft) state = STATE_OPEN;
        }

        private void RefereeTick()
        {
            if (state != STATE_COUNTDOWN || Now() - countdownEndMs < 0) return;
            int n = 0;
            for (int i = 0; i < PADS; i++)
            {
                party[i] = padIds[i];
                if (padIds[i] != 0) n++;
                padIds[i] = 0;
            }
            if (n == 0) state = STATE_OPEN;
            else
            {
                state = STATE_INSIDE;
                entryId++;
            }
            Publish();
        }

        public override void OnPlayerLeft(VRCPlayerApi player)
        {
            if (!Utilities.IsValid(player) || !Networking.IsOwner(gameObject)) return;
            RemoveFromParty(player.playerId);
            bool any = false;
            for (int i = 0; i < PADS; i++) any |= padIds[i] != 0;
            if (state == STATE_COUNTDOWN && !any) state = STATE_OPEN;
            Publish();
        }

        private void Publish()
        {
            RequestSerialization();
            CheckEntry();
            CheckSeat();
            RefreshVisuals();
        }

        // ------------------------------------------------------------------ looks

        private void RefreshVisuals()
        {
            if (padRenderers != null)
                for (int i = 0; i < padRenderers.Length && i < PADS; i++)
                {
                    if (padRenderers[i] == null) continue;
                    Material want = state != STATE_INSIDE && padIds != null && padIds[i] != 0 ? padTaken : padIdle;
                    if (want != null && padRenderers[i].sharedMaterial != want) padRenderers[i].sharedMaterial = want;
                }
            UpdateLabel();
        }

        private void UpdateLabel()
        {
            if (statusLabel == null) return;
            string t;
            if (state == STATE_INSIDE)
            {
                int n = 0;
                for (int i = 0; i < PADS; i++) if (party[i] != 0) n++;
                t = dungeonName + "\nA party of " + n + (n == 1 ? " wizard is" : " wizards are") + " inside. Wait for them to come out.";
            }
            else if (state == STATE_COUNTDOWN)
            {
                int left = Mathf.Max(0, Mathf.CeilToInt((countdownEndMs - Now()) / 1000f));
                int free = 0;
                for (int i = 0; i < PADS; i++) if (padIds[i] == 0) free++;
                t = dungeonName + "\nEntering in " + left + "...  " + (free > 0 ? "Click a free pad to join." : "All four pads are taken.");
            }
            else if (!Unsealed()) t = sealedText.Length > 0 ? sealedText : dungeonName + "\nSealed.";
            else t = dungeonName + "\nClick a pad to enter (up to 4 wizards).";
            if (t != _lastText)
            {
                _lastText = t;
                statusLabel.text = t;
            }
        }
    }
}
