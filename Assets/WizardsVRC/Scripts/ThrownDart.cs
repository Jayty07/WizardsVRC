using UdonSharp;
using UnityEngine;
using VRC.SDK3.Components;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>A dart to throw: let go of it as you swing and it flies point first; the board scores it where it sticks.</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.NoVariableSync)]
    public class ThrownDart : UdonSharpBehaviour
    {
        public DartBoard board;
        public Rigidbody body;
        public VRCObjectSync sync;
        public AudioSource thud;
        [Tooltip("How much harder it flies than it was thrown (a dart weighs nothing in VR).")]
        public float zest = 1.5f;
        private bool _flying;
        private float _since;

        public override void OnPickup()
        {
            _flying = false;
            if (sync != null) { sync.SetKinematic(false); sync.SetGravity(true); }
        }

        public override void OnDrop()
        {
            if (body == null) return;
            body.velocity = body.velocity * zest;
            // On a desktop there's no swing to throw it with: it goes where you look.
            VRCPlayerApi me = Networking.LocalPlayer;
            if (Utilities.IsValid(me) && !me.IsUserInVR())
                body.velocity = me.GetTrackingData(VRCPlayerApi.TrackingDataType.Head).rotation * new Vector3(0f, 1.1f, 9f);
            _flying = body.velocity.magnitude > 1.5f;
            _since = 0f;
        }

        private void FixedUpdate()
        {
            if (!_flying || body == null || !Networking.IsOwner(gameObject)) return;
            _since += Time.fixedDeltaTime;
            Vector3 v = body.velocity;
            if (_since > 6f || v.sqrMagnitude < 0.3f) { _flying = false; return; }
            body.MoveRotation(Quaternion.LookRotation(v));
            if (board == null) return;
            if (!board.Hits(transform.position, v * Time.fixedDeltaTime * 1.5f)) return;
            Vector3 hit = board.struck;
            _flying = false;
            if (sync != null) { sync.SetGravity(false); sync.SetKinematic(true); }
            body.velocity = Vector3.zero;
            transform.position = hit;
            transform.rotation = Quaternion.LookRotation(v);
            if (thud != null) thud.Play();
            board.Score(hit);
        }

        public void PutBack()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || sync == null) return;
            Networking.SetOwner(me, gameObject);
            _flying = false;
            sync.SetKinematic(false);
            sync.SetGravity(true);
            sync.Respawn();
        }
    }
}
