using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// A shared "are you sure?" box: a title, a few lines of warning and two buttons. It opens in front of your face
    /// (nearer in VR, and nearer still when something solid is in the way), and closes by itself when you walk off.
    /// Whoever asks gives the event to send themselves on a yes; a no just closes it. Local: only you see your question.
    /// Used by the large dungeons' sigils (DungeonSigil.warnOnEnter).
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class ConfirmPrompt : UdonSharpBehaviour
    {
        public GameObject root;
        public Text titleLabel;
        public Text bodyLabel;
        public Text yesLabel;
        public Text noLabel;
        public float distance = 1.3f;
        [Tooltip("In VR the box opens at most this far away (m), within easy reach of a controller.")]
        public float vrDistance = 0.75f;
        [Tooltip("Walking this far (m) from where it opened closes it.")]
        public float closeDistance = 4f;
        public UiAudio uiAudio;

        private UdonSharpBehaviour _target;
        private string _yesEvent = "";
        private Vector3 _openPos;
        private Vector3 _baseScale = Vector3.zero;

        private void Start()
        {
            if (root != null) { _baseScale = root.transform.localScale; root.SetActive(false); }
        }

        public bool IsOpen() { return root != null && root.activeSelf; }

        /// <summary>Asks the local player; on yes, 'yesEvent' is sent to 'target'.</summary>
        public void Ask(string title, string body, string yes, string no, UdonSharpBehaviour target, string yesEvent)
        {
            if (root == null) return;
            _target = target;
            _yesEvent = yesEvent;
            if (titleLabel != null) titleLabel.text = title;
            if (bodyLabel != null) bodyLabel.text = body;
            if (yesLabel != null) yesLabel.text = yes;
            if (noLabel != null) noLabel.text = no;

            VRCPlayerApi local = Networking.LocalPlayer;
            if (Utilities.IsValid(local))
            {
                VRCPlayerApi.TrackingData head = local.GetTrackingData(VRCPlayerApi.TrackingDataType.Head);
                Vector3 forward = head.rotation * Vector3.forward;
                forward.y = 0f;
                if (forward.sqrMagnitude < 0.001f) forward = Vector3.forward;
                forward.Normalize();
                root.SetActive(false);   // not in its own way
                float d = ClearDistance(local, head.position, forward, distance);
                root.transform.position = head.position + forward * d + Vector3.down * 0.15f * d / distance;
                // Nearer, smaller: it looks the same size wherever it ends up.
                if (_baseScale == Vector3.zero) _baseScale = root.transform.localScale;
                root.transform.localScale = _baseScale * (d / Mathf.Max(0.1f, distance));
                root.transform.rotation = Quaternion.LookRotation(forward, Vector3.up);
                _openPos = local.GetPosition();
            }
            root.SetActive(true);
            if (uiAudio != null) uiAudio.PlayPopup();
        }

        // Everything solid except players, UI and walk-through layers (as InteractionMenu).
        private const int BlockMask = ~((1 << 2) | (1 << 5) | (1 << 9) | (1 << 10) | (1 << 12) | (1 << 17) | (1 << 18));

        /// <summary>How far ahead of your head the box can float with nothing solid between you and it.</summary>
        private float ClearDistance(VRCPlayerApi local, Vector3 head, Vector3 forward, float want)
        {
            if (local.IsUserInVR()) want = Mathf.Min(want, vrDistance);
            float d = want;
            RaycastHit hit;
            if (Physics.SphereCast(head, 0.18f, forward, out hit, want + 0.3f, BlockMask, QueryTriggerInteraction.Ignore)) d = Mathf.Min(d, hit.distance - 0.12f);
            Vector3 hands = head + Vector3.down * 0.55f;
            if (Physics.SphereCast(hands, 0.12f, forward, out hit, want + 0.3f, BlockMask, QueryTriggerInteraction.Ignore)) d = Mathf.Min(d, hit.distance - 0.1f);
            return Mathf.Max(0.35f, d);
        }

        /// <summary>The yes button.</summary>
        public void Yes()
        {
            UdonSharpBehaviour target = _target;
            string yesEvent = _yesEvent;
            Close();
            if (target != null && yesEvent != "") target.SendCustomEvent(yesEvent);
        }

        /// <summary>The no button.</summary>
        public void No() { Close(); }

        public void Close()
        {
            _target = null;
            _yesEvent = "";
            if (root != null) root.SetActive(false);
        }

        private void Update()
        {
            if (_target == null) return;
            VRCPlayerApi local = Networking.LocalPlayer;
            if (Utilities.IsValid(local) && Vector3.Distance(local.GetPosition(), _openPos) > closeDistance) Close();
        }
    }
}
