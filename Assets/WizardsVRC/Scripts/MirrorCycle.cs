using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// A mirror's gem: each click goes on to the next kind of mirror (off, just people, everything), for you alone. A mirror
    /// you walk away from goes off by itself, since each one draws the world a second time.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class MirrorCycle : UdonSharpBehaviour
    {
        [Tooltip("The mirrors to go through; the click after the last is off.")]
        public GameObject[] mirrors;
        public string[] names = new string[] { "People only", "Everything" };
        public Text label;
        [Tooltip("Goes off when you're further from it than this (m).")]
        public float reach = 16f;
        private int _on = -1;
        private float _next;

        private void Start() { Show(); }

        public override void Interact()
        {
            if (mirrors == null) return;
            _on = _on + 1 >= mirrors.Length ? -1 : _on + 1;
            Show();
        }

        private void Show()
        {
            if (mirrors != null) for (int i = 0; i < mirrors.Length; i++) if (mirrors[i] != null) mirrors[i].SetActive(i == _on);
            if (label != null) label.text = _on < 0 ? "Mirror" : names != null && _on < names.Length ? names[_on] : "On";
        }

        private void Update()
        {
            if (_on < 0 || Time.time < _next) return;
            _next = Time.time + 1f;
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || Vector3.Distance(me.GetPosition(), transform.position) < reach) return;
            _on = -1;
            Show();
        }
    }
}
