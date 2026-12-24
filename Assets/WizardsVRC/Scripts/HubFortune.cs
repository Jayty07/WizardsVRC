using UdonSharp;
using UnityEngine;
using UnityEngine.UI;

namespace WizardsVRC
{
    /// <summary>A fortune-telling machine: put a hand on the glass and it tells you yours (only you). It knows more than it lets on.</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class HubFortune : UdonSharpBehaviour
    {
        public Text label;
        public string invitation = "Your fortune, stranger?";
        [TextArea] public string[] fortunes;
        public AudioSource hum;
        public float showSeconds = 11f;
        private float _until;
        private int _last = -1;

        private void Start() { if (label != null) label.text = invitation; }

        public void Use()
        {
            if (fortunes == null || fortunes.Length == 0 || label == null) return;
            int k = Random.Range(0, fortunes.Length);
            if (k == _last) k = (k + 1) % fortunes.Length;
            _last = k;
            label.text = fortunes[k];
            _until = Time.time + showSeconds;
            if (hum != null && hum.gameObject.activeInHierarchy) hum.Play();
        }

        private void Update()
        {
            if (_until <= 0f || Time.time < _until) return;
            _until = 0f;
            if (label != null) label.text = invitation;
        }
    }
}
