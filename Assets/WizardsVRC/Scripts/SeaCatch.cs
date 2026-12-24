using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>The sea round an island: anyone who falls in is set back on the shore, at the nearest of these places.</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SeaCatch : UdonSharpBehaviour
    {
        public Transform[] shores;
        [Tooltip("The sea's level (world height): below it, this far out from here (m), you're in it.")]
        public float level = -8f;
        public float beyond = 100f;
        public float within = 420f;
        public AudioSource splash;
        private float _next;

        private void Update()
        {
            if (Time.time < _next) return;
            _next = Time.time + 0.25f;
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || shores == null) return;
            Vector3 p = me.GetPosition();
            float dx = p.x - transform.position.x, dz = p.z - transform.position.z, r = Mathf.Sqrt(dx * dx + dz * dz);
            if (p.y > level || p.y < level - 120f || r > within || r < beyond) return;
            Transform best = null;
            float near = 1e9f;
            foreach (Transform s in shores)
            {
                if (s == null) continue;
                float d = Vector3.SqrMagnitude(s.position - p);
                if (d < near) { near = d; best = s; }
            }
            if (best == null) return;
            if (splash != null) splash.Play();
            me.SetVelocity(Vector3.zero);
            me.TeleportTo(best.position, best.rotation);
        }
    }
}
