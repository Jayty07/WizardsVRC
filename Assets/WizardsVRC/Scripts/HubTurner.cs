using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// Things that go round for ever by the server's clock, so everybody sees them in the same place without anything being
    /// sent: the carousel and its beasts, swan boats drifting on the canal.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class HubTurner : UdonSharpBehaviour
    {
        [Header("Round and round (a carousel)")]
        public Transform turns;
        public float degreesPerSecond = 14f;
        [Tooltip("These rise and fall as it goes.")]
        public Transform[] bob;
        public float bobHeight = 0.35f;
        public float bobSeconds = 3.2f;

        [Header("To and fro (a boat)")]
        [Tooltip("Drifts round a long oval: its middle, and how far along (x) and across (z) it goes, in this object's own frame.")]
        public Transform drifts;
        public Vector2 oval = new Vector2(8f, 1.2f);
        public float ovalSeconds = 70f;
        public float phase;

        [Tooltip("Only bothers when you're this near (m).")]
        public float near = 90f;
        private Vector3[] _rest;
        private Quaternion _turned;

        private void Start()
        {
            if (turns != null) _turned = turns.localRotation;
            if (bob == null) return;
            _rest = new Vector3[bob.Length];
            for (int i = 0; i < bob.Length; i++) if (bob[i] != null) _rest[i] = bob[i].localPosition;
        }

        private void Update()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (Utilities.IsValid(me) && Vector3.SqrMagnitude(me.GetPosition() - transform.position) > near * near) return;
            double now = Networking.GetServerTimeInSeconds();
            if (turns != null)
            {
                turns.localRotation = _turned * Quaternion.Euler(0f, (float)((now * degreesPerSecond) % 360.0), 0f);
                if (_rest != null)
                    for (int i = 0; i < bob.Length; i++)
                        if (bob[i] != null)
                            bob[i].localPosition = _rest[i] + new Vector3(0f, bobHeight * Mathf.Sin((float)((now / bobSeconds + i * 0.38) % 1.0) * 6.2832f), 0f);
            }
            if (drifts != null)
            {
                float a = (float)((now / Mathf.Max(1f, ovalSeconds) + phase) % 1.0) * 6.2832f;
                drifts.localPosition = new Vector3(Mathf.Sin(a) * oval.x, 0.03f * Mathf.Sin((float)(now % 100.0) * 1.7f), Mathf.Cos(a) * oval.y);
                Vector3 go = new Vector3(Mathf.Cos(a) * oval.x, 0f, -Mathf.Sin(a) * oval.y);
                drifts.localRotation = Quaternion.LookRotation(go) * Quaternion.Euler(1.2f * Mathf.Sin((float)(now % 100.0) * 1.1f), 0f, 1.6f * Mathf.Sin((float)(now % 100.0) * 1.4f));
            }
        }
    }
}
