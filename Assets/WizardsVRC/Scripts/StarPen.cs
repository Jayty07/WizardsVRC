using UdonSharp;
using UnityEngine;
using VRC.SDK3.Components;
using VRC.SDKBase;
using VRC.Udon.Common.Interfaces;

namespace WizardsVRC
{
    /// <summary>
    /// A pen that draws on the air: pick it up and hold Use. Everyone sees the line; it fades after a few minutes. (Each
    /// player's own copy of the pen leaves the trail, so nothing but "pen down" and "pen up" is ever sent.)
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.NoVariableSync)]
    public class StarPen : UdonSharpBehaviour
    {
        public TrailRenderer line;
        public VRCObjectSync sync;
        private bool _down;

        private void Start() { if (line != null) line.emitting = false; }

        public override void OnPickupUseDown() { SendCustomNetworkEvent(NetworkEventTarget.All, nameof(PenDown)); }
        public override void OnPickupUseUp() { SendCustomNetworkEvent(NetworkEventTarget.All, nameof(PenUp)); }
        public override void OnDrop() { if (_down) SendCustomNetworkEvent(NetworkEventTarget.All, nameof(PenUp)); }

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
