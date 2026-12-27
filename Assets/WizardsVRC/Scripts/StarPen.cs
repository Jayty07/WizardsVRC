using UdonSharp;
using UnityEngine;
using VRC.SDK3.Components;
using VRC.SDKBase;
using VRC.Udon.Common.Interfaces;

namespace WizardsVRC
{
    /// <summary>
    /// A pen that draws on the air: pick it up and hold Use. Everyone sees the line; it fades after a few minutes. (Each
    /// player's own copy of the pen leaves the trail, so nothing but "pen down" and "pen up" is ever sent.) Let go of, it stays
    /// where it is for a little while, in case you want it back, then goes home to its stand by itself.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.NoVariableSync)]
    public class StarPen : UdonSharpBehaviour
    {
        public TrailRenderer line;
        public VRCObjectSync sync;
        private bool _down;
        private float _letGo = -1f;
        private const float LIES = 12f;

        private void Start() { if (line != null) line.emitting = false; }

        public override void OnPickupUseDown() { SendCustomNetworkEvent(NetworkEventTarget.All, nameof(PenDown)); }
        public override void OnPickupUseUp() { SendCustomNetworkEvent(NetworkEventTarget.All, nameof(PenUp)); }
        public override void OnPickup() { _letGo = -1f; }
        public override void OnDrop()
        {
            if (_down) SendCustomNetworkEvent(NetworkEventTarget.All, nameof(PenUp));
            _letGo = Time.time;
            SendCustomEventDelayedSeconds(nameof(_GoHome), LIES);
        }

        /// <summary>(Whoever let go of it sees to it that it isn't left hanging in the air.)</summary>
        public void _GoHome()
        {
            if (_letGo < 0f || Time.time - _letGo < LIES - 0.5f) return;
            _letGo = -1f;
            if (Networking.IsOwner(gameObject)) PutBack();
        }

        /// <summary>Its room is being put away on this client: if it's this player's to look after, it goes back first.</summary>
        public void TidyAway()
        {
            if (Networking.IsOwner(gameObject)) PutBack();
        }

        public void PenDown() { _down = true; if (line != null) line.emitting = true; }
        public void PenUp() { _down = false; if (line != null) line.emitting = false; }
        public void Wipe() { if (line != null) line.Clear(); }

        /// <summary>Back in its stand, for everyone (the stand's own button).</summary>
        public void PutBack()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || sync == null) return;
            VRC_Pickup p = (VRC_Pickup)GetComponent(typeof(VRC_Pickup));
            if (p != null && p.IsHeld) return;
            Networking.SetOwner(me, gameObject);
            sync.Respawn();
        }
    }
}
