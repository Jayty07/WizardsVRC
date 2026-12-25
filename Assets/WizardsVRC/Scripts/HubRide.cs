using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// Something you ride from one place to another: the lifts up the great tree, the balloon over the gardens. Get on and it
    /// sets off a moment later, along its way; at the other end it puts you down. A balloon comes back by itself. Everybody
    /// sees it in the same place: only when it set off is sent, and each player's own clock does the rest.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
    public class HubRide : UdonSharpBehaviour
    {
        [Tooltip("What moves (its places are children of it).")]
        public Transform car;
        public RidePlace[] places;
        [Tooltip("Points along the way, from the foot to the top.")]
        public Transform[] way;
        public float seconds = 14f;
        [Tooltip("How long it waits, once someone's on, before it goes (s).")]
        public float waits = 2.5f;
        [Tooltip("It turns round at the top and brings you back (a balloon), after hanging there this long (s). 0 = it stays there and puts you down.")]
        public float hang;
        [Tooltip("Turns the car to face the way it's going.")]
        public bool faces;
        [Tooltip("Turns the car, as it goes, from the way its first point faces to the way its last does (a lift that lets you off on the other side).")]
        public bool turns;
        public float sway = 2f;
        public AudioSource sound;

        [UdonSynced] private double _left;          // the server's clock when it last set off
        [UdonSynced] private bool _toTop;           // which way it went
        [UdonSynced] private bool _gone;            // it has set off at least once
        private bool _atTop;
        private bool _moving;
        private bool _asked;
        private Quaternion _rest;

        private void Start()
        {
            if (car != null) _rest = car.localRotation;
            Place(Along());
        }

        /// <summary>How far along its way it is now: 0 the foot, 1 the top.</summary>
        private float Along()
        {
            _moving = false;
            if (!_gone) { _atTop = false; return 0f; }
            float t = (float)(Networking.GetServerTimeInSeconds() - _left) - waits, s = Mathf.Max(0.5f, seconds);
            if (hang > 0f)
            {
                _atTop = false;
                if (t <= 0f || t >= s * 2f + hang) { _moving = t <= 0f; return 0f; }
                _moving = true;
                return Ease(t < s ? t / s : t < s + hang ? 1f : 1f - (t - s - hang) / s);
            }
            float u = Mathf.Clamp01(t / s);
            _moving = u < 1f;
            _atTop = _toTop ? u >= 1f : u <= 0f;
            u = Ease(u);
            return _toTop ? u : 1f - u;
        }

        private float Ease(float u) { return u * u * (3f - 2f * u); }

        private void Place(float u)
        {
            if (car == null || way == null || way.Length < 2) return;
            float f = Mathf.Clamp01(u) * (way.Length - 1);
            int i = Mathf.Min((int)f, way.Length - 2);
            float k = f - i;
            // A smooth curve through its points.
            Vector3 a = way[Mathf.Max(0, i - 1)].position, b = way[i].position, c = way[i + 1].position, d = way[Mathf.Min(way.Length - 1, i + 2)].position;
            Vector3 p = 0.5f * (2f * b + (c - a) * k + (2f * a - 5f * b + 4f * c - d) * k * k + (3f * b - a - 3f * c + d) * k * k * k);
            car.position = p;
            float w = _moving ? Mathf.Sin(Time.time * 1.3f) * sway : 0f;
            Quaternion turn = _rest;
            if (turns) turn = Quaternion.Inverse(car.parent.rotation) * Quaternion.Slerp(way[0].rotation, way[way.Length - 1].rotation, Mathf.Clamp01(u));
            if (faces)
            {
                Vector3 go = c - b;
                go.y = 0f;
                if (go.sqrMagnitude > 0.04f) turn = Quaternion.Slerp(car.localRotation, Quaternion.Inverse(car.parent.rotation) * Quaternion.LookRotation(go), Time.deltaTime * 1.5f);
            }
            car.localRotation = turn * Quaternion.Euler(faces ? 0f : w, 0f, faces ? 0f : w * 0.7f);
        }

        private void Update()
        {
            // (The hub is switched off while you're out in the streets; this isn't, so that who rides what stays right.)
            if (car == null || !car.gameObject.activeInHierarchy) return;
            bool was = _moving;
            Place(Along());
            if (was && !_moving)
            {
                Sound();
                if (places != null) foreach (RidePlace r in places) if (r != null && r.mine) r.GetOff();
            }
        }

        /// <summary>Someone got on (heard on every side; the one who did it sends it off).</summary>
        public void Boarded()
        {
            bool mine = false;
            if (places != null) foreach (RidePlace r in places) if (r != null && r.mine) mine = true;
            if (mine && !_moving) SetOff(!_atTop);
        }

        public void Left() { }

        /// <summary>A call button at the foot, and one at the top.</summary>
        public void CallDown() { if (!_moving && _atTop) SetOff(false); }
        public void CallUp() { if (!_moving && !_atTop) SetOff(true); }

        private void SetOff(bool toTop)
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            if (!Networking.IsOwner(me, gameObject)) Networking.SetOwner(me, gameObject);
            _toTop = toTop;
            _gone = true;
            _left = Networking.GetServerTimeInSeconds();
            RequestSerialization();
            Sound();
        }

        private void Sound() { if (sound != null && sound.gameObject.activeInHierarchy) sound.Play(); }
    }
}
