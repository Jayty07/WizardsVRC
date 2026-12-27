using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// The book's Sound check (Settings): four chimes, each higher than the last, two at your ears and two in front of you, then
    /// what the music is doing, in words. Whoever hears three of the four, or is told that the music is playing and hears none,
    /// knows where to look. (The first and third are set up as every sound in the world is, the second and fourth plain.)
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SoundCheck : UdonSharpBehaviour
    {
        public MusicDirector music;
        [Tooltip("Flat, flat and plain, in front of you, in front of you and plain.")]
        public AudioSource[] chimes;
        [Tooltip("Where it says how it's going (the book's Settings page).")]
        public Text label;

        private int _at = -1;

        public void Run()
        {
            if (_at >= 0) return;
            _at = 0;
            _Next();
        }

        public void _Next()
        {
            if (_at < 0 || chimes == null) return;
            if (_at >= chimes.Length)
            {
                _at = -1;
                Say("That was four chimes, each higher than the last.\n" + (music != null ? music.Report() : ""));
                return;
            }
            AudioSource s = chimes[_at];
            VRCPlayerApi me = Networking.LocalPlayer;
            if (s != null && Utilities.IsValid(me))
            {
                VRCPlayerApi.TrackingData head = me.GetTrackingData(VRCPlayerApi.TrackingDataType.Head);
                s.transform.position = head.position + (s.spatialBlend > 0f ? head.rotation * Vector3.forward * 2f : Vector3.zero);
                s.gameObject.SetActive(true);
                s.Play();
            }
            _at++;
            Say("Listen: " + _at + " of " + chimes.Length + (_at <= 2 ? ", at your ears" : ", in front of you"));
            SendCustomEventDelayedSeconds(nameof(_Next), 1.1f);
        }

        private void Say(string s) { if (label != null) label.text = s; }
    }
}
