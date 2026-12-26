using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Aurora Glacier: a day out for three penguins (Tools/blender/spells/aurora_glacier.py, Editor/Spells/AuroraGlacierBuilder.cs).
    ///   arrival   the floor turns to sea; the penguins come up on to the best floe and stand behind their table; something very large goes by
    ///             underneath; a range of mountains comes up in the middle, breathes, and goes down again
    ///   display   nothing; then all of it at once, straight up, over, and down; the penguins get wet; it puts its head out and sings
    ///   attack    it goes under, comes out running, and goes over the camera with the lights in its throat; and down, on them
    ///   result    the wave it makes gets as far as over their heads, and freezes there
    ///   exit      it waves with its tail. Ten; ten; nine. The other two look at him
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class AuroraGlacier : UdonSharpBehaviour
    {
        public const int CARD = 231;
        public const float ARRIVES = 3.2f, ATTACKS = 3.3f, LANDS = 1.5f, GOES = 4.0f, QUICK = 0.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform whale, chest, blowhole, mouth, fluke, sea, pennant, shade;
        public Transform[] swells, floes, judges, crests, tens, nines;
        public Animator swims;
        public Animator[] judging;
        public Renderer dusk;
        public ParticleSystem spout, splash, fountain, foam, song, glow, drip, sparkle, mist;
        public AudioSource nearby, deep;
        public AudioClip waves, plip, honk, blow, rumble, breach, crash, sings, rush, wall, points;

        private const float UP = 1.30f;
        private Vector3 _right, _to, _mid, _seat;
        private Vector3[] _swellAt = new Vector3[21], _floeAt = new Vector3[5];
        private Material _night;
        private float _dist, _slosh, _sloshAt, _shake, _shakeAt;
        private int _cue;
        private bool _seen;

        private Vector3 S(float x, float y, float z) { return home + _right * x + Vector3.up * y + ahead * z; }
        private float Soft(float a, float b, float x) { x = Mathf.Clamp01((x - a) / (b - a)); return x * x * (3f - 2f * x); }
        private bool When(int cue, bool now) { if (_cue != cue || !now) return false; _cue++; return true; }
        private void Hear(AudioSource from, AudioClip c, Vector3 at, float v) { if (c == null) return; from.transform.position = at; from.PlayOneShot(c, v); }
        private void Slosh(float how) { _slosh = how; _sloshAt = t; }
        private void Shake(float how) { _shake = how; _shakeAt = t; }

        public void Open()
        {
            _right = Vector3.Cross(Vector3.up, ahead);
            _mid = Vector3.zero;
            for (int i = 0; i < count; i++) _mid += marks[i] / count;
            _to = _mid - home; _to.y = 0f; _dist = _to.magnitude; _to /= Mathf.Max(0.1f, _dist);
            if (!_seen)
            {
                _seen = true;
                for (int i = 0; i < 21; i++) _swellAt[i] = swells[i].localPosition;
                for (int i = 0; i < 5; i++) _floeAt[i] = floes[i].localPosition;
            }
            if (_night == null) _night = dusk.material;
            _cue = 0; _slosh = 0f; _sloshAt = -10f; _shake = 0f; _shakeAt = -10f; roll = 0f;
            sea.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            sea.gameObject.SetActive(!small);
            dusk.gameObject.SetActive(!small); dusk.transform.position = home;
            whale.gameObject.SetActive(false); shade.gameObject.SetActive(false);
            for (int i = 0; i < 3; i++) { judges[i].gameObject.SetActive(false); judging[i].speed = 0f; tens[i].localScale = i < 2 ? Vector3.one : Vector3.zero; nines[i].localScale = i < 2 ? Vector3.zero : Vector3.one; }
            for (int i = 0; i < crests.Length; i++) crests[i].gameObject.SetActive(false);
            swims.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        public void Play()
        {
            if (small) { Ripple(); return; }
            Water();
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Rests(); swims.Play("Wait", 0, ((t - tHold) / 3f) % 1f); Judges("Look", (t / 2.4f) % 1f); }
            else if (t < tHit) Leaps(t - tGo);
            else if (t < tHit + LANDS) Breaks(t - tHit);
            else Waves((t - tHit - LANDS) / GOES);
            float j = _shake * Mathf.Exp(-(t - _shakeAt) * 4.5f);
            eye += Vector3.up * (j * Mathf.Sin(t * 59f)) + _right * (0.7f * j * Mathf.Sin(t * 41f));
        }

        private void Rests() { whale.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); }

        // The sea, and whatever's on it.
        private float Swell(float x, float z)
        {
            float d = Mathf.Sqrt(x * x + z * z), w = t - _sloshAt, big = _slosh * Mathf.Exp(-w * 1.5f) * Mathf.Sin(Mathf.Clamp(w * 6.5f - d * 1.5f, 0f, 30f));
            return 0.055f * Mathf.Sin(t * 2.1f + x * 1.6f) + 0.045f * Mathf.Sin(t * 1.7f - z * 1.9f + 1f) + big;
        }

        private void Water()
        {
            float off = Soft(tEnd - 0.55f, tEnd - 0.05f, t);
            _night.SetColor("_Color", new Color(0.05f, 0.06f, 0.24f, 0.66f * Soft(0f, 0.7f, t) * (1f - off)));
            for (int i = 0; i < 21; i++)
            {
                float d = i == 0 ? 0f : i < 8 ? 1.4f : 2.75f, up = Soft(0.09f * d, 0.09f * d + 0.4f, t) * (1f - Soft(tEnd - 0.55f + 0.07f * (2.75f - d), tEnd - 0.12f + 0.03f * (2.75f - d), t));
                swells[i].localPosition = _swellAt[i] + Vector3.up * (Swell(_swellAt[i].x, _swellAt[i].z) - 0.5f * (1f - up));
                swells[i].localScale = new Vector3(0.2f + 0.8f * up, Mathf.Max(0.05f, up), 0.2f + 0.8f * up);
            }
            for (int i = 0; i < 5; i++)
            {
                float x = _floeAt[i].x, z = _floeAt[i].z, y = Swell(x, z), up = Soft(0.35f + 0.08f * i, 0.75f + 0.08f * i, t) * (1f - off);
                floes[i].localPosition = _floeAt[i] + Vector3.up * (y * 1.1f - 0.9f * (1f - up));
                floes[i].localRotation = Quaternion.Euler((Swell(x, z + 0.5f) - Swell(x, z - 0.5f)) * -46f, 4f * Mathf.Sin(t * 0.6f + i), (Swell(x + 0.5f, z) - Swell(x - 0.5f, z)) * 46f);
            }
            pennant.localRotation = Quaternion.Euler(0f, 24f * Mathf.Sin(t * 5f) + 10f * Mathf.Sin(t * 8.3f), 0f);
            // They're on the second floe, behind the table, and go where it goes.
            for (int i = 0; i < 3; i++)
            {
                Vector3 p = floes[1].TransformPoint(new Vector3(0.10f - 0.24f * (i - 1) * 0.83f - 0.05f, 0.155f, 0.02f + 0.24f * (i - 1) * 0.56f + 0.05f) + new Vector3(0.10f, 0f, 0.10f));
                Quaternion q = floes[1].rotation * Quaternion.Euler(0f, 237f + (i == 2 ? 0f : _scorn * (i == 0 ? -72f : -78f)), 0f);
                judges[i].SetPositionAndRotation(p, q);
            }
        }

        private float _scorn;

        private void Judges(string clip, float k) { for (int i = 0; i < 3; i++) judging[i].Play(clip, 0, Mathf.Clamp(k, 0f, 0.999f)); }

        private void Spray(Vector3 at, int drops, int foams) { splash.transform.position = at; splash.Emit(drops); foam.transform.position = at; foam.Emit(foams); }

        private void Arrives()
        {
            if (When(0, true)) { Hear(deep, waves, home, 1f); mist.Play(); _scorn = 0f; }
            for (int i = 0; i < 3; i++)
            {
                float at = 1.0f + 0.17f * i;
                if (When(1 + i, t > at)) { judges[i].gameObject.SetActive(true); Hear(nearby, plip, judges[i].position, 1f); drip.transform.position = judges[i].position; drip.Emit(9); }
                if (t > at) judging[i].Play(t < at + 0.7f ? "Hop" : "Look", 0, t < at + 0.7f ? (t - at) / 0.701f : ((t - at) / 2.4f) % 1f);
            }
            float u = (t - 1.25f) / 0.75f;
            bool passing = u > 0f && u < 1f;
            if (shade.gameObject.activeSelf != passing) shade.gameObject.SetActive(passing);
            if (passing)
            {
                Vector3 a = S(2.2f, 0.29f, 2.4f), b = S(-1.7f, 0.29f, -2.5f);
                shade.SetPositionAndRotation(Vector3.Lerp(a, b, u), Quaternion.LookRotation(b - a));
                shade.localScale = new Vector3(2.2f, 1f, 2.2f) * Mathf.Sin(Mathf.Clamp01(u * 1.02f) * Mathf.PI);
            }
            if (When(4, t > 1.28f)) Hear(deep, rumble, home, 1f);
            if (When(5, t > 1.62f)) { whale.gameObject.SetActive(true); Slosh(0.10f); }
            Rests();
            float k = Mathf.Clamp01((t - 1.62f) / 1.58f);
            swims.Play("Blow", 0, k * 0.999f);
            if (When(6, k > 0.22f)) { Spray(S(0f, 0.25f, 0f), 30, 26); }
            if (When(7, k > 0.32f)) { Hear(nearby, blow, blowhole.position, 1f); spout.transform.position = blowhole.position; spout.Emit(60); glow.transform.position = blowhole.position; glow.Emit(26); Honk(0.6f); }
            if (When(8, k > 0.86f)) { Spray(S(0f, 0.25f, -0.6f), 34, 20); Slosh(0.12f); }
            if (t < 0.98f) { float e = Soft(0f, 0.98f, t); eye = S(-1.7f + 0.4f * e, 3.7f - 0.7f * e, 3.9f); look = S(0.2f, 0.1f, 0.2f); fov = 58f; }
            else if (t < 1.78f) { eye = S(0.95f, 0.95f, 2.6f + 0.1f * t); look = floes[1].position + Vector3.up * 0.42f; fov = 40f; }
            else { float e = Soft(1.78f, 3.2f, t); eye = S(-2.1f + 0.5f * e, 0.75f + 0.3f * e, 4.5f); look = S(0f, 1.0f, -0.2f); fov = 58f; }
        }

        private void Honk(float v) { Hear(nearby, honk, floes[1].position, v); }

        private void Shows(float s)
        {
            Rests();
            if (s < 2.95f) swims.Play("Breach", 0, Mathf.Clamp01((s - 0.70f) / 2.2f) * 0.999f); else swims.Play("Sing", 0, Mathf.Clamp01((s - 3.0f) / 2.0f) * 0.999f);
            if (s < 0.70f && whale.gameObject.activeSelf) whale.gameObject.SetActive(false);
            Judges(s > 2.56f && s < 3.26f ? "Hop" : "Look", s > 2.56f && s < 3.26f ? (s - 2.56f) / 0.7f * 0.7f + 0.3f : (s / 2.4f) % 1f);
            if (When(9, true)) Hear(deep, rumble, home, 0.9f);
            if (When(10, s > 0.70f)) { whale.gameObject.SetActive(true); Slosh(0.16f); }
            if (When(11, s > 1.05f)) { Hear(deep, breach, home, 1f); Shake(0.05f); fountain.transform.position = S(0f, 0.2f, 0.4f); fountain.Emit(90); Spray(S(0f, 0.3f, 0.4f), 60, 40); }
            if (s > 1.05f && s < 2.3f) { drip.transform.position = chest.position; drip.Emit(4); glow.transform.position = mouth.position; glow.Emit(1); }
            if (When(12, s > 2.46f)) { Hear(deep, crash, home, 1f); Shake(0.15f); Slosh(0.34f); fountain.transform.position = S(0f, 0.2f, -0.2f); fountain.Emit(130); Spray(S(0f, 0.3f, -0.3f), 90, 70); glow.transform.position = S(0f, 0.6f, -0.2f); glow.Emit(40); }
            if (When(13, s > 2.75f)) Honk(1f);
            if (When(14, s > 3.35f)) Spray(S(0f, 0.25f, 0.4f), 24, 20);
            if (When(15, s > 3.72f)) Hear(deep, sings, mouth.position, 1f);
            if (s > 3.72f && s < 4.75f && Mathf.Repeat(s, 0.17f) < Time.deltaTime) { song.transform.position = mouth.position + ahead * 0.2f; song.Emit(1); glow.transform.position = mouth.position; glow.Emit(4); }
            if (s < 0.9f) { float e = Soft(0f, 0.9f, s); eye = S(0.35f + 0.2f * e, 0.95f, 4.5f); look = Vector3.Lerp(floes[1].position + Vector3.up * 0.5f, S(0.7f, 0.5f, 0.4f), e); fov = 46f; }
            else if (s < 2.3f) { eye = S(-1.0f, 0.42f, 5.2f); look = Vector3.Lerp(S(0f, 1.2f, 0f), chest.position, 0.75f); fov = 62f; roll = -4f; }
            else if (s < 3.1f) { roll = 0f; eye = S(-3.3f, 1.9f, 4.1f); look = S(0.4f, 0.9f, 0f); fov = 62f; }
            else { float e = Soft(3.1f, 5f, s); eye = S(0.9f - 0.5f * e, 0.70f + 0.15f * e, 5.2f - 0.4f * e); look = S(0f, 1.0f + 0.1f * e, 0.6f); fov = 50f; }
        }

        private void Leaps(float s)
        {
            Judges("Look", (s / 2.4f) % 1f);
            if (s < 0.75f)
            {
                swims.Play("Wait", 0, 0f);
                float d = Soft(0f, 0.7f, s);
                whale.SetPositionAndRotation(home + Vector3.down * (3.2f * d), Quaternion.LookRotation(Vector3.Slerp(ahead, _to, d)) * Quaternion.Euler(30f * d, 0f, 0f));
            }
            else
            {
                // Out of the sea by them (well, by us), over, and down on their heads: a parabola with a whale on it.
                float u = Mathf.Clamp01((s - UP) / (ATTACKS - UP)), h = -2.4f + 24.4f * u - 23.2f * u * u;
                whale.SetPositionAndRotation(home + _to * (-1.2f + (_dist + 1.0f) * u) + Vector3.up * (s < UP ? -4f : h), Quaternion.LookRotation(_to));
                swims.Play("Leap", 0, Mathf.Clamp01(u) * 0.999f);
            }
            if (When(16, s > 0.15f)) { Spray(S(0f, 0.25f, 0.5f), 20, 24); Slosh(0.10f); }
            if (When(17, s > 0.55f)) Hear(deep, rush, home, 1f);
            if (When(18, s > UP + 0.16f)) { Hear(deep, breach, home, 1f); Shake(0.06f); Slosh(0.30f); fountain.transform.position = S(0f, 0.2f, 0f); fountain.Emit(110); Spray(S(0f, 0.3f, 0.5f), 70, 50); }
            if (When(19, s > UP + 0.55f)) Honk(1f);
            if (s > UP + 0.2f) { drip.transform.position = chest.position; drip.Emit(5); glow.transform.position = chest.position + Vector3.down * 0.5f; glow.Emit(2); }
            Vector3 side = Vector3.Cross(Vector3.up, _to);
            roll = 0f;
            if (s < 0.6f) { eye = S(0.4f, 0.85f, 4.8f); look = S(0f, 0.9f, 0.5f); fov = 50f; }
            else if (s < 1.72f) { float e = Soft(0.6f, 1.72f, s); eye = home + _to * (_dist - 1.6f) + side * 0.5f + Vector3.up * (0.75f - 0.2f * e); look = home + _to * 0.6f + Vector3.up * (0.7f + 2.0f * Soft(UP, 1.72f, s)); fov = 50f + 8f * e; }
            else if (s < 2.55f) { eye = home + _to * (_dist * 0.5f + 0.1f) + side * 0.55f + Vector3.up * 0.30f; look = Vector3.Lerp(whale.position + Vector3.up * 0.9f, home + _to * (_dist * 0.55f) + Vector3.up * 4f, 0.3f); fov = 80f; roll = -10f; }
            else { eye = home + _to * (_dist * 0.42f) + side * 4.3f + Vector3.up * 1.7f; look = _mid + Vector3.up * 1.5f; fov = 64f; }
        }

        private void Breaks(float s)
        {
            Judges("Look", (s / 2.4f) % 1f);
            if (When(20, true))
            {
                Hear(deep, wall, _mid, 1f); Shake(0.18f);
                whale.gameObject.SetActive(false);
                fountain.transform.position = _mid; fountain.Emit(120);
                for (int i = 0; i < count && i < 4; i++) { Spray(marks[i] + Vector3.up * 0.3f, 60, 40); glow.transform.position = marks[i] + Vector3.up; glow.Emit(16); crests[i].gameObject.SetActive(true); }
            }
            if (When(21, s > 0.45f)) for (int i = 0; i < count && i < 4; i++) { sparkle.transform.position = marks[i] + Vector3.up * 1.8f; sparkle.Emit(24); }
            // Up behind them, and over; and it stops.
            float r = Mathf.Clamp01(s / 0.42f), rise = 1f - (1f - r) * (1f - r);
            for (int i = 0; i < count && i < 4; i++)
            {
                float size = 0.62f + 0.30f * girth;
                Vector3 to = Away(i);
                crests[i].SetPositionAndRotation(marks[i] - to * (0.9f * (1f - rise)), Quaternion.LookRotation(to));
                crests[i].localScale = new Vector3(size * (0.7f + 0.3f * rise), size * Mathf.Max(0.05f, rise), size * (0.6f + 0.4f * rise));
            }
            Vector3 side = Vector3.Cross(Vector3.up, _to);
            roll = 0f;
            // From this side as it comes; and then from beyond, where it was going.
            if (s < 0.62f) { eye = home + _to * (_dist * 0.36f + 0.2f * s) + side * (1.6f - 0.3f * s) + Vector3.up * 1.35f; look = _mid + Vector3.up * 1.25f; fov = 66f; }
            else { eye = _mid + _to * (4.7f - 0.35f * s) + side * (1.5f - 0.5f * s) + Vector3.up * 3.75f; look = _mid + Vector3.up * 0.95f - _to * 0.4f; fov = 60f; }
        }

        // Which way it runs at each of them: outwards from where the whale came down.
        private Vector3 Away(int i)
        {
            Vector3 d = marks[i] - _mid; d.y = 0f;
            return d.magnitude > 0.6f ? d.normalized : Vector3.Cross(Vector3.up, _to);
        }

        private void Waves(float k)
        {
            k = Mathf.Clamp01(k);
            float sec = k * GOES;
            for (int i = 0; i < count && i < 4; i++) crests[i].localScale = Vector3.one * ((0.62f + 0.30f * girth) * Mathf.Max(0.01f, 1f - Soft(0.10f, 0.25f, k)));
            if (When(22, true)) { whale.gameObject.SetActive(true); }
            Rests();
            swims.Play("Wave", 0, Mathf.Clamp01(sec / 2.0f) * 0.999f);
            if (When(23, sec > 0.25f)) { Spray(S(0f, 0.25f, -1.7f), 34, 26); Slosh(0.10f); }
            if (When(24, sec > 1.5f)) { Spray(S(0f, 0.25f, -1.7f), 40, 30); Slosh(0.14f); }
            if (When(25, sec > 1.78f)) { whale.gameObject.SetActive(false); }
            if (When(26, sec > 2.05f)) Hear(nearby, points, floes[1].position, 1f);
            if (When(27, sec > 3.0f)) Honk(1f);
            _scorn = Soft(2.75f, 2.95f, sec);
            if (sec < 1.72f) Judges("Look", (sec / 2.4f) % 1f);
            else for (int i = 0; i < 3; i++) judging[i].Play("Score", 0, Mathf.Clamp((sec - 1.80f - 0.16f * i - (i == 2 ? 0.14f : 0f)) / 2.0f, 0f, 0.999f));
            if (sec < 1.72f) { eye = S(-0.7f, 1.0f, 3.6f); look = S(0.25f, 1.35f, -1.5f); fov = 54f; }
            else
            {
                Vector3 c = floes[1].position + Vector3.up * 0.62f, d = (home - floes[1].position); d.y = 0f; d.Normalize();
                eye = c + d * (1.75f - 0.10f * sec) + Vector3.up * 0.12f + Vector3.Cross(Vector3.up, d) * 0.12f; look = c; fov = 44f;
            }
            if (When(28, sec > 3.4f)) mist.Stop();
        }

        // A minion's: a wave off a much smaller fish.
        private void Ripple()
        {
            float k = Mathf.Clamp01(t / tHit), gone = 1f - Soft(tHit + 0.3f, tHit + 0.58f, t);
            if (When(0, true)) { Hear(deep, rush, home, 0.5f); for (int i = 0; i < count && i < 4; i++) crests[i].gameObject.SetActive(true); }
            for (int i = 0; i < count && i < 4; i++)
            {
                Vector3 to = marks[i] - home; to.y = 0f; float d = to.magnitude; to /= Mathf.Max(0.1f, d);
                Vector3 p = home + to * Mathf.Lerp(0.4f, d, k);
                crests[i].SetPositionAndRotation(p, Quaternion.LookRotation(to));
                crests[i].localScale = Vector3.one * Mathf.Max(0.01f, 0.40f * (0.25f + 0.75f * k * k) * gone);
                if (k < 1f) { foam.transform.position = p + Vector3.up * 0.15f; foam.Emit(1); }
            }
            if (When(1, t >= tHit)) { Hear(deep, wall, _mid, 0.5f); for (int i = 0; i < count; i++) { Spray(marks[i] + Vector3.up * 0.3f, 14, 8); sparkle.transform.position = marks[i] + Vector3.up; sparkle.Emit(6); } }
        }
    }
}
