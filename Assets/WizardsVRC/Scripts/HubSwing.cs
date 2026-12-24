using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>A garden swing: it stirs in the breeze, and swings high while somebody's on it. By the server's clock, so all see it alike.</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class HubSwing : UdonSharpBehaviour
    {
        public Transform seat;
        public float idle = 3f;
        public float high = 27f;
        public float period = 3.1f;
        private float _swing;
        private int _riders;
        private Quaternion _rest;

        private void Start() { if (seat != null) _rest = seat.localRotation; }
        public void Boarded() { _riders++; }
        public void Left() { _riders = Mathf.Max(0, _riders - 1); }

        private void Update()
        {
            if (seat == null) return;
            VRCPlayerApi me = Networking.LocalPlayer;
            if (_riders == 0 && Utilities.IsValid(me) && Vector3.SqrMagnitude(me.GetPosition() - transform.position) > 3600f) return;
            _swing = Mathf.MoveTowards(_swing, _riders > 0 ? high : idle, Time.deltaTime * 4f);
            float t = (float)((Networking.GetServerTimeInSeconds() / period) % 1.0) * 6.2832f;
            seat.localRotation = _rest * Quaternion.Euler(Mathf.Sin(t) * _swing, 0f, 0f);
        }
    }
}
