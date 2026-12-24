using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// The stranded steamer's paddle wheel: the river's gone but it goes on turning, with seats hung in it. By the server's
    /// clock, so everybody sees every seat in the same place without anything being sent.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class HubWheel : UdonSharpBehaviour
    {
        [Tooltip("Turns about its own x.")]
        public Transform wheel;
        [Tooltip("Hung from it, evenly round; they keep the right way up (and their own place along the axle).")]
        public Transform[] seats;
        public float radius = 3.2f;
        public float secondsRound = 80f;
        [Tooltip("Only bothers when you're this near (m).")]
        public float near = 120f;

        private void Update()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (wheel == null || seats == null || (Utilities.IsValid(me) && Vector3.SqrMagnitude(me.GetPosition() - transform.position) > near * near)) return;
            double now = Networking.GetServerTimeInSeconds();
            float turned = (float)((now / Mathf.Max(1f, secondsRound)) % 1.0) * 360f;
            wheel.localRotation = Quaternion.Euler(turned, 0f, 0f);
            for (int i = 0; i < seats.Length; i++)
            {
                Transform s = seats[i];
                if (s == null) continue;
                float a = (turned + 360f * i / seats.Length) * Mathf.Deg2Rad;
                Vector3 p = s.localPosition;
                p.y = Mathf.Cos(a) * radius;
                p.z = Mathf.Sin(a) * radius;
                s.localPosition = p;
                s.localRotation = Quaternion.Euler(2.5f * Mathf.Sin((float)((now / 3.1 + i * 0.37) % 1.0) * 6.2832f), 0f, 0f);
            }
        }
    }
}
