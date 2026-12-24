using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// The settings lectern by the front door, for yourself only: the floating magic, the sparkles and weather, the firelight's
    /// flicker, and the castle's own sounds, each on or off (less to draw on a slow machine, less to distract).
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class HubComforts : UdonSharpBehaviour
    {
        [Tooltip("Everything that moves by itself (books, moths, brooms, lanterns).")]
        public Renderer[] magic;
        [Tooltip("The objects the sparkles, steam, rain, snow and petals hang on.")]
        public GameObject[] sparkles;
        public Material[] flickers;
        public float flicker = 0.35f;
        public AudioSource[] sounds;
        public Text magicLabel;
        public Text sparkleLabel;
        public Text flickerLabel;
        public Text soundLabel;
        private bool _magic = true;
        private bool _sparkles = true;
        private bool _flicker = true;
        private bool _sounds = true;

        private void Start() { Show(); }

        public void ToggleMagic()
        {
            _magic = !_magic;
            if (magic != null) foreach (Renderer r in magic) if (r != null) r.enabled = _magic;
            Show();
        }

        public void ToggleSparkles()
        {
            _sparkles = !_sparkles;
            if (sparkles != null) foreach (GameObject g in sparkles) if (g != null) g.SetActive(_sparkles);
            Show();
        }

        public void ToggleFlicker()
        {
            _flicker = !_flicker;
            if (flickers != null) foreach (Material m in flickers) if (m != null) m.SetFloat("_Flicker", _flicker ? flicker : 0f);
            Show();
        }

        public void ToggleSounds()
        {
            _sounds = !_sounds;
            if (sounds != null) foreach (AudioSource a in sounds) if (a != null) a.mute = !_sounds;
            Show();
        }

        private void Show()
        {
            if (magicLabel != null) magicLabel.text = "Floating magic: " + (_magic ? "on" : "off");
            if (sparkleLabel != null) sparkleLabel.text = "Sparkles and weather: " + (_sparkles ? "on" : "off");
            if (flickerLabel != null) flickerLabel.text = "Firelight flicker: " + (_flicker ? "on" : "off");
            if (soundLabel != null) soundLabel.text = "Fires and water: " + (_sounds ? "on" : "off");
        }
    }
}
