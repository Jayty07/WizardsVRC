using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>The hall of welcome's boards that change: the time where you are, and who's here.</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class HubBoards : UdonSharpBehaviour
    {
        public Text clock;
        public Text players;
        [Tooltip("The clock's hands, if it has any.")]
        public Transform hour;
        public Transform minute;
        private float _next;
        private float _came;

        private void Start() { _came = Time.time; }
        public override void OnPlayerJoined(VRCPlayerApi p) { _next = 0f; }
        public override void OnPlayerLeft(VRCPlayerApi p) { _next = 0f; }

        private void Update()
        {
            if (Time.time < _next) return;
            _next = Time.time + 5f;
            System.DateTime now = System.DateTime.Now;
            if (hour != null) hour.localRotation = Quaternion.Euler(0f, 0f, -30f * (now.Hour % 12 + now.Minute / 60f));
            if (minute != null) minute.localRotation = Quaternion.Euler(0f, 0f, -6f * now.Minute);
            int mins = (int)((Time.time - _came) / 60f);
            if (clock != null)
                clock.text = now.ToString("HH:mm") + "\n" + now.ToString("dddd d MMMM") + "\n\nYou've been here " + (mins < 1 ? "less than a minute" : mins < 60 ? mins + (mins == 1 ? " minute" : " minutes") : (mins / 60) + " h " + (mins % 60) + " min");
            if (players == null) return;
            int n = VRCPlayerApi.GetPlayerCount();
            VRCPlayerApi[] all = new VRCPlayerApi[n];
            VRCPlayerApi.GetPlayers(all);
            string s = n == 1 ? "Just you, so far\n" : n + " here now\n";
            int shown = 0;
            foreach (VRCPlayerApi p in all)
            {
                if (!Utilities.IsValid(p)) continue;
                if (shown == 14) { s += "\nand " + (n - shown) + " more"; break; }
                s += "\n" + p.displayName + (p.isMaster ? "  (host)" : "");
                shown++;
            }
            players.text = s;
        }
    }
}
