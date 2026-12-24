using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>A pair of dice on a table: click them and they tumble up and land, the same way up for everyone.</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
    public class DiceTable : UdonSharpBehaviour
    {
        public Transform[] dice;
        public Text label;
        public AudioSource rattle;
        public float seconds = 1.3f;

        [UdonSynced] private int _rolls;        // counts the rolls, so the same numbers twice still tumble
        [UdonSynced] private int _faces;        // two faces, base 6
        [UdonSynced] private int _turns;        // how each came to rest (degrees)
        private int _seen;
        private float _since = 99f;
        private Vector3[] _home;

        private void Start()
        {
            if (dice == null) return;
            _home = new Vector3[dice.Length];
            for (int i = 0; i < dice.Length; i++) if (dice[i] != null) _home[i] = dice[i].localPosition;
            _seen = _rolls;
            Rest();
        }

        /// <summary>The table was clicked.</summary>
        public void Use()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || _since < seconds) return;
            if (!Networking.IsOwner(me, gameObject)) Networking.SetOwner(me, gameObject);
            _faces = Random.Range(0, 36);
            _turns = Random.Range(0, 360);
            _rolls++;
            RequestSerialization();
            OnDeserialization();
        }

        public override void OnDeserialization()
        {
            if (_rolls == _seen) return;
            _seen = _rolls;
            _since = 0f;
            if (rattle != null && rattle.gameObject.activeInHierarchy) rattle.Play();
            if (label != null) label.text = "...";
        }

        /// <summary>Which way up a die is with this number on top.</summary>
        private Quaternion Shows(int face)
        {
            if (face == 1) return Quaternion.identity;
            if (face == 6) return Quaternion.Euler(180f, 0f, 0f);
            if (face == 2) return Quaternion.Euler(-90f, 0f, 0f);
            if (face == 5) return Quaternion.Euler(90f, 0f, 0f);
            if (face == 3) return Quaternion.Euler(0f, 0f, 90f);
            return Quaternion.Euler(0f, 0f, -90f);
        }

        private int Face(int i) { return i == 0 ? _faces % 6 + 1 : _faces / 6 + 1; }

        private void Rest()
        {
            if (dice == null || _home == null) return;
            for (int i = 0; i < dice.Length; i++)
                if (dice[i] != null)
                {
                    dice[i].localPosition = _home[i];
                    dice[i].localRotation = Quaternion.Euler(0f, _turns * (i + 1), 0f) * Shows(Face(i));
                }
            if (label != null) label.text = _rolls == 0 ? "Roll" : Face(0) + " and " + Face(1) + (Face(0) == Face(1) ? ": doubles!" : "");
        }

        private void Update()
        {
            if (_since >= seconds || dice == null || _home == null) return;
            _since += Time.deltaTime;
            if (_since >= seconds) { Rest(); return; }
            float u = _since / seconds, left = 1f - u;
            for (int i = 0; i < dice.Length; i++)
            {
                if (dice[i] == null) continue;
                // Up, over, and two little bounces.
                float up = Mathf.Abs(Mathf.Sin(u * Mathf.PI * (u < 0.6f ? 1.667f : 5f))) * (u < 0.6f ? 0.55f : 0.12f * left * 2.5f);
                dice[i].localPosition = _home[i] + new Vector3(Mathf.Sin(u * 5f + i * 2f) * 0.1f * left, up, Mathf.Cos(u * 4f + i) * 0.1f * left);
                dice[i].localRotation = Quaternion.Euler(0f, _turns * (i + 1), 0f) * Shows(Face(i)) * Quaternion.Euler(left * left * (900f + 200f * i), left * left * 640f, 0f);
            }
        }
    }
}
