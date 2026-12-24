using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// A room in the castle anybody can borrow and shut (the Moonrise suite, the Den...): step in and click the lock to draw a
    /// curtain of starlight across the door. Nobody else can come in, and from outside you can't be heard, until someone
    /// inside opens it or the last one leaves. From inside, the way out always works (click the curtain to step out).
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
    public class RoomLock : UdonSharpBehaviour
    {
        [Tooltip("The curtain across the doorway (with its collider).")]
        public GameObject curtain;
        [Tooltip("The room: its middle (and which way it lies), and half its size.")]
        public Transform middle;
        public Vector3 half = new Vector3(8f, 4f, 11f);
        [Tooltip("Just outside the door, and just inside it.")]
        public Transform outside;
        public Transform inside;
        public Text label;
        public string roomName = "This room";
        public AudioSource chime;

        [UdonSynced] private bool _shut;
        private bool _shown;
        private bool _wasIn;
        private float _next;
        [HideInInspector] public bool imInside;

        private void Start() { Show(); }

        public bool Holds(Vector3 at)
        {
            if (middle == null) return false;
            Vector3 p = Quaternion.Inverse(middle.rotation) * (at - middle.position);
            return Mathf.Abs(p.x) < half.x && Mathf.Abs(p.y) < half.y && Mathf.Abs(p.z) < half.z;
        }

        public bool IsShut() { return _shut; }

        /// <summary>The lock beside the door (inside), and the curtain itself.</summary>
        public void Use()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            bool within = Holds(me.GetPosition());
            if (!within)
            {
                if (_shut) { SendCustomNetworkEvent(VRC.Udon.Common.Interfaces.NetworkEventTarget.All, nameof(Knock)); return; }
                return;
            }
            SetShut(!_shut);
        }

        /// <summary>Clicking the curtain: from inside you step out through it, from outside you knock.</summary>
        public void StepThrough()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            if (Holds(me.GetPosition())) { if (outside != null) me.TeleportTo(outside.position, outside.rotation); }
            else SendCustomNetworkEvent(VRC.Udon.Common.Interfaces.NetworkEventTarget.All, nameof(Knock));
        }

        public void Knock() { if (chime != null && chime.gameObject.activeInHierarchy) chime.Play(); }

        private void SetShut(bool on)
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            if (!Networking.IsOwner(me, gameObject)) Networking.SetOwner(me, gameObject);
            _shut = on;
            RequestSerialization();
            Show();
        }

        public override void OnDeserialization() { Show(); }

        private void Show()
        {
            if (curtain != null) curtain.SetActive(_shut);
            if (_shown != _shut) Knock();
            _shown = _shut;
            if (label != null) label.text = _shut ? "Open the room" : "Shut the room";
        }

        private void Update()
        {
            if (Time.time < _next) return;
            _next = Time.time + 0.5f;
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            bool now = Holds(me.GetPosition());
            // Whoever wanders in through a wall while it's shut is put outside.
            if (_shut && now && !_wasIn && Time.timeSinceLevelLoad > 5f && outside != null)
            {
                me.TeleportTo(outside.position, outside.rotation);
                now = false;
            }
            _wasIn = now;
            imInside = now;
            // The last one out leaves it open: whoever looks after this lock keeps an eye on that.
            if (_shut && Networking.IsOwner(gameObject) && !AnybodyIn()) SetShut(false);
        }

        private bool AnybodyIn()
        {
            VRCPlayerApi[] all = new VRCPlayerApi[VRCPlayerApi.GetPlayerCount()];
            VRCPlayerApi.GetPlayers(all);
            foreach (VRCPlayerApi p in all) if (Utilities.IsValid(p) && Holds(p.GetPosition())) return true;
            return false;
        }
    }
}
