using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Pyre Hawk: the beacon and what lights it (Tools/blender/spells/pyre_hawk.py, Editor/Spells/PyreHawkBuilder.cs).
    ///   arrival   from the foot of a cold watch-tower, looking up: a spark falls out of the sun, and lands, and the beacon goes up
    ///   display   eye to eye with it on the parapet; it screams; it goes once round the tower and the camera goes round the other way
    ///   attack    it climbs till it's gone. From between the target's own feet: a point of light, getting bigger
    ///   result    talons, and the blast
    ///   exit      it rings the bell on its way past, and the beacon burns down
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class PyreHawk : UdonSharpBehaviour
    {
        public const int CARD = 106;
        public const float ARRIVES = 1.9f, ATTACKS = 2.3f, LANDS = 1.0f, GOES = 2.0f, QUICK = 1.1f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject scene;
        public Transform hawk, brow, tower, keep, crag, beacon, logs, bell, banner, tipL, tipR;
        public Animator wings;
        public ParticleSystem beaconFire, beaconSmoke, plumeL, plumeR, comet, burst, burning, quills, gust;
        public AudioSource at;
        public AudioClip scream, cry, flaps, light, dive, strike, bellSound;

        private Vector3 _right, _perch, _pos, _prey, _up;
        private Quaternion _turn;
        private int _n;
        private float _rung, _shock, _litAt, _outAt;
        private const float TOP = 2.36f;

        private Vector3 L(float x, float y, float z) { return home + _right * x + ahead * z + new Vector3(0f, y, 0f); }
        private void Play1(AudioClip c, Vector3 p, float v) { if (c != null) { at.transform.position = p; at.PlayOneShot(c, v); } }
        private float Sm(float v) { v = Mathf.Clamp01(v); return v * v * (3f - 2f * v); }
        private void Pose(string clip, float k) { wings.Play(clip, 0, Mathf.Clamp(k, 0f, 0.999f)); }

        public void Open()
        {
            _right = Vector3.Cross(Vector3.up, ahead);
            _perch = L(0f, TOP, 0.42f);
            _prey = marks[0] + Vector3.up * (1.0f * girth);
            _n = 0; _rung = -9f; _shock = -9f; _litAt = 1000f; _outAt = 1000f; roll = 0f;
            tower.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            tower.gameObject.SetActive(!small);
            hawk.localScale = Vector3.one * (small ? 0.5f : 1f);
            beacon.localRotation = Quaternion.identity;
            scene.SetActive(true);
            wings.speed = 0f;
            at.pitch = small ? 1.4f : 1f;
        }

        public void Shut() { scene.SetActive(false); }

        public void Play()
        {
            if (small) { Kestrel(); return; }
            float sink = Mathf.Clamp01((t - (tEnd - 0.6f)) / 0.55f);
            crag.localPosition = Vector3.down * (1.6f * (1f - Sm(t / 0.35f)) + 1.8f * sink * sink);
            keep.localPosition = Vector3.down * (3.9f * (1f - Sm((t - 0.05f) / 0.45f)) + 4.2f * sink * sink);
            banner.localRotation = Quaternion.Euler(10f * Mathf.Sin(t * 3.1f), 0f, 5f * Mathf.Sin(t * 2.3f));
            bell.localRotation = Quaternion.Euler(0f, 0f, 38f * Mathf.Exp(-(t - _rung) * 1.1f) * Mathf.Sin((t - _rung) * 9f) * (t >= _rung ? 1f : 0f));
            // (Cold until it lands, and cold again once it has rung the bell.)
            float lit = Sm((t - _litAt) / 0.35f) * (1f - Sm((t - _outAt) / 0.7f));
            logs.localScale = new Vector3(0.6f + 0.4f * lit, lit * (1f + 0.14f * Mathf.Sin(t * 17f) + 0.1f * Mathf.Sin(t * 29f)), 0.6f + 0.4f * lit) * (lit > 0.01f ? 1f : 0f);
            if (t < tShow) Fall();
            else if (t < tHold) Round(t - tShow);
            else if (t < tGo) { Set(_perch, ahead, Vector3.up); Pose("Perch", ((t - tHold) / 2.4f) % 1f); }
            else if (t < tHit) Stoop(t - tGo);
            else Leave(t - tHit);
            hawk.SetPositionAndRotation(_pos, _turn);
            comet.transform.position = _pos + _turn * Vector3.up * 0.9f;
            float j = Mathf.Exp(-(t - _shock) * 5f) * 0.16f;
            if (j > 0.003f) { eye.x += j * Mathf.Sin(t * 77f); eye.y += j * Mathf.Sin(t * 91f); }
        }

        private void Set(Vector3 p, Vector3 facing, Vector3 up) { _pos = p; _turn = Quaternion.LookRotation(facing, up); }

        private void Fall()
        {
            // The spark is on its way before you know what it is: 14 m up, straight down on the parapet.
            float k = t / tShow, d = Mathf.Clamp01(k / 0.80f);
            Set(_perch + Vector3.up * (15f * (1f - d) * (1f - d)) + ahead * (1.6f * (1f - d)), ahead, Vector3.up);
            Pose("Stoop", k);
            if (_n == 0) { _n = 1; comet.Play(); Play1(cry, L(0f, 12f, 0f), 0.8f); }
            if (_n == 1 && k > 0.30f) { _n = 2; Play1(dive, L(0f, 5f, 0f), 0.8f); }
            if (_n == 2 && k > 0.79f) { _n = 3; _litAt = t; comet.Stop(); beaconFire.Play(); plumeL.Play(); plumeR.Play(); burst.transform.position = beacon.position + Vector3.up * 0.8f; burst.Emit(36); gust.transform.position = _perch; gust.Emit(14); _shock = t; Play1(light, beacon.position, 1f); }
            eye = L(1.15f - 0.35f * k, 0.55f + 0.35f * k, 3.55f - 0.3f * k); look = L(-0.05f, Mathf.Lerp(4.6f, 2.95f, Sm((k - 0.45f) / 0.35f)), 0.2f); fov = 62f;
        }

        private void Round(float s)
        {
            Pose("Blaze", s / 5f);
            if (_n == 3 && s > 0.95f) { _n = 4; Play1(scream, brow.position, 1f); quills.transform.position = _perch + Vector3.up; quills.Emit(8); }
            if (_n == 4 && s > 1.9f) { _n = 5; Play1(flaps, _pos, 1f); gust.transform.position = _perch; gust.Emit(12); }
            if (_n == 5 && s > 4.4f) { _n = 6; Play1(cry, brow.position, 1f); }
            float w = Mathf.Clamp01((s - 1.95f) / 1.95f), a = Sm(w) * 360f;
            if (w > 0f && w < 1f)
            {
                // Out over the ring and round the tower, leaning in.
                float far = 0.42f + 2.1f * Mathf.Sin(w * Mathf.PI);
                Vector3 r = Quaternion.Euler(0f, a, 0f) * ahead;
                Set(home + r * far + Vector3.up * (TOP + 0.85f * Mathf.Sin(w * Mathf.PI)), Quaternion.Euler(0f, a + 90f * Mathf.Sin(Mathf.Clamp01(w * 1.02f) * Mathf.PI), 0f) * ahead, Vector3.up);
            }
            else Set(_perch, ahead, Vector3.up);
            if (s < 0.85f) { eye = _perch + ahead * 1.45f + _right * (-0.55f + 0.2f * s) + Vector3.up * 1.10f; look = brow.position; fov = 34f; }
            else if (s < 1.9f) { float k = (s - 0.85f) / 1.05f; eye = L(-0.6f, 1.75f, 4.9f - 0.5f * k); look = L(0f, 3.35f, 0.3f); fov = 50f; roll = -4f * k; }
            else if (s < 3.95f)
            {
                float k = Sm((s - 1.9f) / 2.05f), b = Mathf.Lerp(28f, -160f, k);
                roll = Mathf.Sin(k * Mathf.PI) * 12f;
                eye = home + Quaternion.Euler(0f, b, 0f) * ahead * 4.3f + Vector3.up * (3.6f - 0.8f * Mathf.Sin(k * Mathf.PI)); look = Vector3.Lerp(L(0f, 2.7f, 0f), _pos + Vector3.up * 0.8f, 0.55f); fov = 58f;
            }
            else { float k = (s - 3.95f) / 1.05f; roll = 0f; eye = L(1.5f - 0.5f * k, 2.05f, 3.5f - 0.5f * k); look = L(0f, 3.15f, 0.1f); fov = 46f; }
        }

        private void Stoop(float s)
        {
            float k = s / ATTACKS;
            Pose("Strike", k);
            Vector3 way = _prey - _perch; way.y = 0f; Vector3 f = way.normalized;
            Vector3 over = _prey + Vector3.up * 11.5f - f * 2.2f;
            if (_n < 7) { _n = 7; Play1(flaps, _perch, 1f); gust.transform.position = _perch; gust.Emit(12); comet.Play(); }
            if (_n == 7 && k > 0.50f) { _n = 8; Play1(cry, over, 1f); }
            if (_n == 8 && k > 0.56f) { _n = 9; Play1(dive, over * 0.5f + _prey * 0.5f, 1f); }
            if (k < 0.52f)
            {
                float c = Sm((k - 0.05f) / 0.47f);
                Vector3 p = Vector3.Lerp(_perch, over, c * c * 0.6f + c * 0.4f) + Vector3.up * (2.6f * Mathf.Sin(c * Mathf.PI));
                Set(p, f, Vector3.up);
                eye = L(-1.4f, 0.75f, -2.3f + 0.6f * k); look = Vector3.Lerp(_perch + Vector3.up * 0.8f, _pos + Vector3.up * 0.5f, Sm(k * 6f)); fov = 58f - 14f * c;
            }
            else
            {
                float d = (k - 0.52f) / 0.48f;
                Set(Vector3.Lerp(over, _prey + Vector3.up * 0.35f - f * 0.25f, d * d), f, Vector3.up);
                // On the ground by whoever it is, looking up the way it's coming.
                eye = marks[0] - f * (1.0f * girth) + Vector3.up * 0.22f + Vector3.Cross(Vector3.up, f) * (0.75f * girth); look = Vector3.Lerp(_pos, _prey + Vector3.up * 1.2f, 0.12f); fov = 62f; roll = 14f * d;
            }
        }

        private void Leave(float s)
        {
            Vector3 way = _prey - _perch; way.y = 0f; Vector3 f = way.normalized, side = Vector3.Cross(Vector3.up, f);
            if (_n < 10)
            {
                _n = 10; _shock = t;
                comet.Stop(); Play1(strike, _prey, 1f);
                burst.transform.position = _prey; burst.Emit(80); quills.transform.position = _prey; quills.Emit(22);
                burning.transform.position = marks[0] + Vector3.up * 0.15f; burning.Play();
            }
            if (s < LANDS)
            {
                Pose("Strike", 0.999f);
                Set(_prey + new Vector3(0f, 0.35f, 0f) - f * 0.25f + Vector3.up * (0.9f * s * s), f, Vector3.up);
                eye = marks[0] - f * (2.7f * girth) + side * (-1.9f * girth) + Vector3.up * (1.25f - 0.3f * s); look = _prey + Vector3.up * 0.35f; fov = 56f; roll = 0f;
                return;
            }
            float k = Mathf.Clamp01((s - LANDS) / GOES);
            Pose("Away", k);
            if (_n == 10) { _n = 11; burning.Stop(); Play1(flaps, _prey, 0.8f); }
            // Back over the tower, a wingtip to the bell on its way, and away behind the camera.
            Vector3 a = _prey + Vector3.up * 1.2f, b = L(1.9f, 3.6f, 1.6f), c = L(-0.6f, 7.5f, -9f);
            float u = k * 1.02f;
            Vector3 p1 = Vector3.Lerp(a, b, Mathf.Clamp01(u * 1.9f)), p2 = Vector3.Lerp(b, c, Mathf.Clamp01(u * 1.9f - 0.75f));
            Vector3 q = Vector3.Lerp(p1, p2, Sm((u - 0.40f) / 0.35f)), d = q - _pos;
            if (d.sqrMagnitude > 0.00001f && k > 0.02f) _up = d.normalized; else _up = -f;
            Set(q, Vector3.Slerp(_turn * Vector3.forward, new Vector3(_up.x, _up.y * 0.4f, _up.z), 0.25f), Vector3.up);
            if (_n == 11 && k > 0.50f) { _n = 12; _rung = t; _outAt = t + 0.1f; Play1(bellSound, bell.position, 1f); beaconFire.Stop(); beaconSmoke.Play(); }
            if (_n == 12 && k > 0.62f) { _n = 13; plumeL.Stop(); plumeR.Stop(); Play1(cry, _pos, 0.6f); }
            if (k > 0.75f) beaconSmoke.Stop();
            eye = L(3.1f, 2.1f + 0.3f * k, -2.9f); look = Vector3.Lerp(L(0.3f, 2.9f, 0f), _pos + Vector3.up * 0.4f, k < 0.7f ? 0.35f : 0.35f * (1f - Sm((k - 0.7f) / 0.2f))); fov = 54f;
        }

        // A minion's: a kestrel of it, straight in.
        private void Kestrel()
        {
            float k = Mathf.Clamp01(t / tHit);
            Vector3 from = home + Vector3.up * 1.1f, f = _prey - from; f.y = 0f; f.Normalize();
            Vector3 p = Vector3.Lerp(from, _prey, k * k) + Vector3.up * (2.4f * Mathf.Sin(k * Mathf.PI) * (1f - 0.4f * k));
            wings.Play("Strike", 0, Mathf.Lerp(0.2f, 0.999f, k));
            hawk.SetPositionAndRotation(p + Vector3.down * 0.45f, Quaternion.LookRotation(f));
            hawk.localScale = Vector3.one * (0.5f * Mathf.Min(1f, t * 7f) * (1f - Sm((t - tHit - 0.05f) / 0.3f)));
            comet.transform.position = p;
            if (_n == 0) { _n = 1; comet.Play(); Play1(cry, from, 0.6f); }
            if (_n == 1 && t >= tHit) { _n = 2; comet.Stop(); burst.transform.position = _prey; burst.Emit(30); quills.transform.position = _prey; quills.Emit(6); Play1(strike, _prey, 0.6f); }
        }
    }
}
