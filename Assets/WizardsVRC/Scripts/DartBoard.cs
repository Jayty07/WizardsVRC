using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// The dart board: a gold eye in the middle (50) and five rings round it (25, 20, 15, 10, 5). It adds up the last three darts, and
    /// remembers the best three anybody's thrown today. Click its frame to call the darts back.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
    public class DartBoard : UdonSharpBehaviour
    {
        [Tooltip("The middle of its face; +Z comes out of the wall.")]
        public Transform face;
        public float radius = 0.55f;
        public ThrownDart[] darts;
        public Text label;
        [HideInInspector] public Vector3 struck;
        [UdonSynced] private int _total;
        [UdonSynced] private int _thrown;
        [UdonSynced] private int _last;
        [UdonSynced] private int _best;
        [UdonSynced] private string _who = "";

        private void Start() { Show(); }
        public override void OnDeserialization() { Show(); }

        /// <summary>Whether something at 'from', moving by 'step', goes into the board (and leaves where in 'struck').</summary>
        public bool Hits(Vector3 from, Vector3 step)
        {
            if (face == null) return false;
            Vector3 p = Quaternion.Inverse(face.rotation) * (from - face.position), d = Quaternion.Inverse(face.rotation) * step;
            if (d.z >= 0f || p.z < 0f || p.z + d.z > 0.06f) return false;
            float t = Mathf.Clamp01((p.z - 0.05f) / -d.z);
            Vector3 q = p + d * t;
            if (q.x * q.x + q.y * q.y > radius * radius * 1.3f) return false;
            struck = face.position + face.rotation * new Vector3(q.x, q.y, 0.05f);
            return true;
        }

        public void Score(Vector3 at)
        {
            if (face == null) return;
            Vector3 p = Quaternion.Inverse(face.rotation) * (at - face.position);
            float r = Mathf.Sqrt(p.x * p.x + p.y * p.y) / Mathf.Max(0.01f, radius);
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            if (!Networking.IsOwner(me, gameObject)) Networking.SetOwner(me, gameObject);
            if (_thrown >= 3) { _thrown = 0; _total = 0; }
            _last = r < 0.1f ? 50 : r < 0.22f ? 25 : r < 0.4f ? 20 : r < 0.6f ? 15 : r < 0.8f ? 10 : r <= 1.02f ? 5 : 0;
            _total += _last;
            _thrown++;
            if (_thrown == 3 && _total > _best) { _best = _total; _who = me.displayName; }
            RequestSerialization();
            Show();
        }

        /// <summary>The board was clicked: the darts come back to their ledge.</summary>
        public void Use() { if (darts != null) foreach (ThrownDart d in darts) if (d != null) d.PutBack(); }

        private void Show()
        {
            if (label == null) return;
            label.text = (_thrown == 0 ? "Three darts each" : _last + "!   " + _total + " with " + _thrown + (_thrown == 1 ? " dart" : " darts")) + (_best > 0 ? "\nBest: " + _best + "  " + _who : "");
        }
    }
}
