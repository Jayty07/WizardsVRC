using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>The steamer's whistle: whoever pulls the cord, everybody in the canyon hears it, and steam comes out of her chimneys.</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.NoVariableSync)]
    public class HubWhistle : UdonSharpBehaviour
    {
        public AudioSource whistle;
        public ParticleSystem[] steam;
        [Tooltip("How long before it will blow again (s).")]
        public float rest = 5f;
        private float _next;

        public void Use()
        {
            if (Time.time < _next) return;
            SendCustomNetworkEvent(VRC.Udon.Common.Interfaces.NetworkEventTarget.All, nameof(Blow));
        }

        public void Blow()
        {
            if (Time.time < _next) return;
            _next = Time.time + rest;
            if (whistle != null && whistle.gameObject.activeInHierarchy) whistle.Play();
            if (steam != null) foreach (ParticleSystem p in steam) if (p != null && p.gameObject.activeInHierarchy) p.Play();
        }
    }
}
