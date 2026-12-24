using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// A shooting gallery with a bell: say you're ready, wait for it, and hit the target the moment the bell goes. How quick you
    /// were is only shown to you; the quickest anybody's been is on the board for everyone.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
    public class QuickDraw : UdonSharpBehaviour
    {
        public Text label;
        public Text best;
        [Tooltip("Lit while it's time to shoot.")]
        public GameObject lamp;
        public AudioSource bell, clang, tick;
        public Vector2 waitSeconds = new Vector2(1.8f, 6f);
        [Tooltip("Too slow after this (s).")]
        public float patience = 3f;

        [UdonSynced] private int _bestMs;
        [UdonSynced] private string _bestName = "";
        private int _state;                     // 0 idle, 1 waiting for the bell, 2 draw!
        private float _at;                      // when the bell goes, or when it went
        private float _showUntil;

        private void Start()
        {
            if (lamp != null) lamp.SetActive(false);
            Idle();
            ShowBest();
        }

        /// <summary>The bell push: "ready".</summary>
        public void Ready()
        {
            if (_state != 0) return;
            _state = 1;
            _at = Time.time + Random.Range(waitSeconds.x, waitSeconds.y);
            Say("Steady...");
            Play(tick);
        }

        /// <summary>The target.</summary>
        public void Shoot()
        {
            if (_state == 0) { Say("Ring for the bell first"); _showUntil = Time.time + 3f; return; }
            if (_state == 1)
            {
                _state = 0;
                Say("Too soon!");
                _showUntil = Time.time + 4f;
                Play(tick);
                return;
            }
            int ms = Mathf.Max(1, Mathf.RoundToInt((Time.time - _at) * 1000f));
            _state = 0;
            if (lamp != null) lamp.SetActive(false);
            Play(clang);
            bool first = _bestMs == 0 || ms < _bestMs;
            Say(ms + " thousandths" + (first ? "\nQuickest in the canyon!" : ms < 350 ? "\nMarshal material" : ms < 600 ? "\nNot bad, stranger" : "\nThe duck yawned"));
            _showUntil = Time.time + 7f;
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!first || !Utilities.IsValid(me)) return;
            if (!Networking.IsOwner(me, gameObject)) Networking.SetOwner(me, gameObject);
            _bestMs = ms;
            _bestName = me.displayName;
            RequestSerialization();
            ShowBest();
        }

        private void Update()
        {
            if (_state == 1 && Time.time >= _at)
            {
                _state = 2;
                _at = Time.time;
                if (lamp != null) lamp.SetActive(true);
                Say("DRAW!");
                Play(bell);
            }
            else if (_state == 2 && Time.time > _at + patience)
            {
                _state = 0;
                if (lamp != null) lamp.SetActive(false);
                Say("Too slow!");
                _showUntil = Time.time + 4f;
            }
            else if (_state == 0 && _showUntil > 0f && Time.time > _showUntil) Idle();
        }

        public override void OnDeserialization() { ShowBest(); }

        private void Idle() { _showUntil = 0f; Say("Quick draw\n(ring the bell, then wait for it)"); }
        private void Say(string s) { if (label != null) label.text = s; }
        private void ShowBest() { if (best != null) best.text = _bestMs == 0 ? "" : "Quickest: " + _bestName + ", " + _bestMs; }
        private void Play(AudioSource a) { if (a != null && a.gameObject.activeInHierarchy) a.Play(); }
    }
}
