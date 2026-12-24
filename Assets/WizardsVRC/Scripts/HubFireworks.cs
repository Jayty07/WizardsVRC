using UdonSharp;
using UnityEngine;
using VRC.SDKBase;
using VRC.Udon.Common.Interfaces;

namespace WizardsVRC
{
    /// <summary>The lectern at the top of the great tree: touch it and rockets go up over the castle, for everyone. It needs a moment between shows.</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.NoVariableSync)]
    public class HubFireworks : UdonSharpBehaviour
    {
        [Tooltip("Rockets, each a particle system that bursts by itself; they go off one after another.")]
        public ParticleSystem[] rockets;
        public AudioSource bang;
        public float between = 0.55f;
        public float rest = 14f;
        private float _began = -99f;
        private int _next = 99;

        public override void Interact() { if (Time.time - _began > rest) SendCustomNetworkEvent(NetworkEventTarget.All, nameof(Launch)); }

        public void Launch()
        {
            if (Time.time - _began <= rest * 0.5f) return;
            _began = Time.time;
            _next = 0;
        }

        private void Update()
        {
            if (rockets == null || _next >= rockets.Length || Time.time < _began + _next * between) return;
            if (rockets[_next] != null) rockets[_next].Play();
            if (bang != null) { bang.pitch = 0.8f + 0.1f * (_next % 5); bang.PlayOneShot(bang.clip, 0.8f); }
            _next++;
        }
    }
}
