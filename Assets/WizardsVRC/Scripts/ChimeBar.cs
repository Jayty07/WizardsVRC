using UdonSharp;
using UnityEngine;
using VRC.SDKBase;
using VRC.Udon.Common.Interfaces;

namespace WizardsVRC
{
    /// <summary>One bar of a set of star chimes: touch it and it rings its own note and swings, for everyone near.</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.NoVariableSync)]
    public class ChimeBar : UdonSharpBehaviour
    {
        public AudioSource note;
        [Tooltip("How far up the scale it is: semitones above the sound as recorded.")]
        public float semitones;
        private float _rung = -10f;
        private bool _still = true;
        private Quaternion _rest;

        private void Start() { _rest = transform.localRotation; }
        public override void Interact() { SendCustomNetworkEvent(NetworkEventTarget.All, nameof(Ring)); }

        public void Ring()
        {
            if (note != null)
            {
                note.pitch = Mathf.Pow(2f, semitones / 12f);
                note.PlayOneShot(note.clip, 1f);
            }
            _rung = Time.time;
            _still = false;
        }

        private void Update()
        {
            if (_still) return;
            float t = Time.time - _rung, w = 16f * Mathf.Exp(-t * 1.3f);
            if (w < 0.2f) { w = 0f; _still = true; }
            transform.localRotation = _rest * Quaternion.Euler(Mathf.Sin(t * 7f) * w, 0f, 0f);
        }
    }
}
