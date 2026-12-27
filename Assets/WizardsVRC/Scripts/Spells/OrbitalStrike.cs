using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Orbital Strike: YES, and ALSO YES (Tools/blender/spells/orbital_strike.py, Editor/Spells/OrbitalStrikeBuilder.cs).
    ///   arrival   up. Stars; a cabin; and in it, from overhead (there isn't one), its commander, who's a water bear. He buckles himself down
    ///   display   two keys, that take two people, or one with eight limbs. Two buttons. He can't decide
    ///   attack    both. Outside, something opens like a flower. One, two, three, four; and a silence
    ///   result    five
    ///   exit      he doesn't look round at it. There's a thing for that, with dark glass. Then a button comes back up, and it's all been a bit much
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class OrbitalStrike : UdonSharpBehaviour
    {
        public const int CARD = 313, MOST = 4, PETALS = 5, RINGS = 4, VOLLEYS = 4;
        public const float ARRIVES = 3.9f, ATTACKS = 3.7f, LANDS = 2.8f, GOES = 4.5f, QUICK = 0.9f, FIRST = 1.86f, EACH = 0.31f, LASTS = 0.27f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform cabin, globe, stars, console, btnL, btnR, lidL, lidR, keyL, keyR, coil, him, head, shades, sandwich, dish, lens, big, blast;
        public Transform[] petals, rays, ripples, bursts, targets;
        public Animator serves;
        public Renderer night;
        public ParticleSystem sweat, glints, sparks, dust, embers, smoke;
        public AudioSource fx, voice, hum;
        public AudioClip space, radio, belt, turn, lids, gulp, mm, wipe, alert, slam, charge, ray, hush, five, rumble, cool, boing, eek, curl;

        private Vector3 _x, _to, _side, _mid, _seat, _up, _first, _last;
        private Material _dim;
        private float _far, _wide;
        private int _n, _many, _volley;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, float v) { if (c == null) return; voice.transform.position = head.position; voice.PlayOneShot(c, v); }

        public void Open()
        {
            if (_dim == null) _dim = night.material;
            _x = Vector3.Cross(Vector3.up, ahead); _many = Mathf.Max(1, Mathf.Min(count, MOST)); _mid = Vector3.zero; for (int i = 0; i < _many; i++) _mid += marks[i]; _mid /= _many; _wide = 0f; for (int i = 0; i < _many; i++) _wide = Mathf.Max(_wide, Vector3.Distance(marks[i], _mid)); _to = _mid - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _first = _last = marks[0]; for (int i = 1; i < _many; i++) { if (Vector3.Dot(marks[i] - _first, _side) < 0f) _first = marks[i]; if (Vector3.Dot(marks[i] - _last, _side) > 0f) _last = marks[i]; } _seat = R(0f, 0.42f, 0.02f); _up = home + _to * 2.2f + Vector3.up * 10.5f;
            _n = 0; _volley = 0; roll = 0f; serves.speed = 0f; hum.Stop(); Quaternion q = Quaternion.LookRotation(ahead); cabin.SetPositionAndRotation(home, q); console.SetPositionAndRotation(home, q); night.transform.position = home; stars.position = home; keyL.localRotation = keyR.localRotation = Quaternion.identity; lidL.localRotation = lidR.localRotation = Quaternion.identity; coil.localScale = Vector3.one * 0.001f; btnL.localPosition = new Vector3(-0.20f, 0.91f, 0.40f); btnR.localPosition = new Vector3(0.20f, 0.91f, 0.40f);
            Aboard(!small); shades.gameObject.SetActive(false); sandwich.gameObject.SetActive(false); dish.gameObject.SetActive(false); big.gameObject.SetActive(false); blast.gameObject.SetActive(false); night.gameObject.SetActive(!small); stars.gameObject.SetActive(!small); for (int i = 0; i < MOST; i++) { rays[i].gameObject.SetActive(false); bursts[i].gameObject.SetActive(false); targets[i].gameObject.SetActive(false); } for (int i = 0; i < RINGS; i++) ripples[i].gameObject.SetActive(false); world.SetActive(true);
        }

        public void Shut() { hum.Stop(); world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        private void Aboard(bool yes) { cabin.gameObject.SetActive(yes); globe.gameObject.SetActive(yes); console.gameObject.SetActive(yes); him.gameObject.SetActive(yes); }
        private void Dark(float a) { night.gameObject.SetActive(a > 0.01f); _dim.SetColor("_Color", new Color(0.015f, 0.02f, 0.07f, a)); float s = Mathf.Clamp01(a * 1.6f - 0.35f); stars.gameObject.SetActive(s > 0.02f); stars.localScale = new Vector3(1f, Mathf.Max(0.01f, s), 1f); stars.rotation = Quaternion.Euler(0f, t * 0.7f, 0f); }
        private void Cabin() { float s = Mathf.Max(0.01f, Up(t / 0.8f) * Off()); cabin.localScale = Vector3.one * s; console.localScale = Vector3.one * s; globe.SetPositionAndRotation(R(-0.7f, -0.75f * s, -5.2f), Quaternion.LookRotation(ahead) * Quaternion.Euler(18f, t * 2.2f, 0f)); globe.localScale = Vector3.one * s; Dark(0.94f * Ez(0f, 0.6f, t) * Off()); }
        private void Him(string c, float k, Vector3 at, Quaternion q) { float s = Ez(0.55f, 0.85f, t) * Off(); him.gameObject.SetActive(s > 0.02f); him.SetPositionAndRotation(at, q); him.localScale = Vector3.one * Mathf.Max(0.01f, s); serves.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Seated(string c, float k) { Him(c, k, _seat, Quaternion.LookRotation(ahead)); }
        private void Drifts(float a) { sandwich.gameObject.SetActive(Off() > 0.02f); sandwich.SetPositionAndRotation(R(-1.05f + 0.060f * a, 1.75f + 0.05f * Mathf.Sin(a * 0.8f), 0.10f), Quaternion.Euler(a * 31f, a * 47f, 20f)); sandwich.localScale = Vector3.one * Mathf.Max(0.01f, 1.05f * Ez(0.5f, 0.8f, t) * Off()); }
        // What's outside. open: its petals; hot: what's between them.
        private void Flower(Vector3 p, float s, float open, float hot) { dish.gameObject.SetActive(s > 0.01f); dish.SetPositionAndRotation(p, Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, t * 16f, 0f)); dish.localScale = Vector3.one * Mathf.Max(0.01f, s); for (int i = 0; i < PETALS; i++) { Quaternion a = Quaternion.AngleAxis(-72f * i, Vector3.up); petals[i].localRotation = a * Quaternion.Euler(0f, 0f, 78f * (1f - open) * -1f + 2f * hot * Mathf.Sin(t * 60f + i)) * Quaternion.Inverse(a); } lens.localScale = Vector3.one * (0.6f + 1.1f * hot + 0.15f * hot * Mathf.Sin(t * 50f)); }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Cabin(); Doubts(t - tShow); }
            else if (t < tHit) Strikes(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Rests(t - tHit - LANDS);
        }

        private void Arrives()
        {
            Cabin(); Drifts(t); Flower(R(0.46f, 1.86f, -3.0f), 0.001f, 0f, 0f);
            if (Cue(0, t > 0.10f)) { hum.clip = space; hum.transform.position = R(0f, 1.4f, -0.6f); hum.Play(); }
            if (Cue(1, t > 1.05f)) Go(radio, console.position + Vector3.up, 1f);
            if (Cue(2, t > 2.62f)) { Go(gulp, _seat, 0.5f); }
            if (Cue(3, t > 3.20f)) { Go(belt, _seat + Vector3.up * 0.3f, 1f); }
            float u = Ez(0.75f, 2.58f, t); if (t < 2.58f) { Vector3 a = R(1.15f, 2.75f, -0.35f), b = R(0.55f, 1.55f, 0.05f), p = (1f - u) * (1f - u) * a + 2f * u * (1f - u) * b + u * u * (_seat + Vector3.up * 0.06f); Him("Swim", Mathf.Repeat(t / 0.9f, 1f), p, Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, 195f * (1f - u)) * Quaternion.Euler(30f * (1f - u), 0f, 0f)); } else Seated("Buckle", (t - 2.58f) / 1.0f);
            if (t < 1.05f) { float e = Ez(0f, 1.05f, t); eye = R(1.6f - 0.3f * e, 2.3f, 5.1f - 0.4f * e); look = R(0f, 1.45f, -0.6f); fov = 56f; } else if (t < 2.62f) { float e = Ez(1.05f, 2.62f, t); eye = R(-0.55f + 0.2f * e, 1.62f, 3.05f - 0.2f * e); look = R(0.12f, 1.62f - 0.2f * e, -0.2f); fov = 53f; } else { float e = Ez(2.62f, ARRIVES, t); eye = R(0.35f - 0.1f * e, 1.52f, 2.25f - 0.1f * e); look = R(0f, 1.12f, 0f); fov = 50f; }
        }

        private void Shows(float s)
        {
            if (_n < 4) _n = 4; Cabin();
            if (Cue(4, s > 0.50f)) Go(turn, R(0f, 0.9f, 0.35f), 1f);
            if (Cue(5, s > 1.12f)) Go(lids, R(0f, 0.95f, 0.4f), 1f);
            if (Cue(6, s > 1.72f)) Say(mm, 1f);
            if (Cue(7, s > 2.55f)) Say(gulp, 1f);
            if (Cue(8, s > 3.72f)) Say(wipe, 1f);
            if (s < 1.42f) { Drifts(t); Seated("Keys", s / 1.5f); Panel(s); Flower(R(0.46f, 1.86f, -3.0f), 0.42f * Ez(0.2f, 1.2f, s), 0f, 0f); float e = Ez(0f, 1.42f, s); eye = R(0.10f - 0.1f * e, 1.62f, 1.95f); look = R(0f, 1.08f, 0.1f); fov = 50f; } else Doubts(s);
        }

        private void Panel(float s) { float k = 90f * Ez(0.50f, 0.64f, s), l = -112f * Up((s - 1.10f) / 0.3f); keyL.localRotation = Quaternion.Euler(0f, k, 0f); keyR.localRotation = Quaternion.Euler(0f, k, 0f); lidL.localRotation = Quaternion.Euler(l, 0f, 0f); lidR.localRotation = Quaternion.Euler(l, 0f, 0f); }

        // This one? Or that one.
        private void Doubts(float s)
        {
            float k = Mathf.Repeat((s - 1.42f) / 3.2f, 1f); Panel(9f); Drifts(t); Seated("Dither", k); Flower(R(0.46f, 1.86f, -3.0f), 0.42f, Ez(3.2f, 4.8f, s), 0f); bool wipes = k > 0.74f && k < 0.93f; if (Mathf.Repeat(t * 3.1f, 1f) < 0.06f && !wipes) { sweat.transform.position = head.TransformPoint(new Vector3(0.13f * (Mathf.Repeat(t, 2f) < 1f ? 1f : -1f), 0.20f, 0.09f)); sweat.Emit(1); }
            if (k < 0.34f) { float e = Ez(0f, 0.34f, k); eye = R(0.05f, 1.55f, 1.72f - 0.12f * e); look = R(0f, 1.03f, 0.22f); fov = 48f; } else if (k < 0.72f) { float e = Ez(0.34f, 0.72f, k); eye = R(-0.04f, 1.42f, 1.42f - 0.08f * e); look = R(0f, 0.97f, 0.34f); fov = 46f; } else { float e = Ez(0.72f, 1f, k); eye = R(-0.42f + 0.1f * e, 1.42f, 1.78f); look = R(0f, 1.24f, 0f); fov = 46f; }
        }

        private void Strikes(float s)
        {
            if (_n < 9) _n = 9; Panel(9f);
            if (Cue(9, s > 0.44f)) { hum.Stop(); Go(slam, R(0f, 0.95f, 0.4f), 1f); sparks.transform.position = R(0f, 1.0f, 0.42f); sparks.Emit(12); }
            if (Cue(10, s > 0.82f)) Go(charge, _up - Vector3.up * 5f, 1f);
            if (Cue(11, s > FIRST + EACH * VOLLEYS + 0.02f)) Go(hush, _mid + Vector3.up * 2f, 1f);
            if (Cue(12, s > FIRST + EACH * VOLLEYS + 0.10f)) Go(alert, _mid + Vector3.up, 1f);
            if (s < 0.82f) { Cabin(); Drifts(t); Seated("Slam", s / 0.8f); float d = 0.048f * Ez(0.42f, 0.46f, s); btnL.localPosition = new Vector3(-0.20f, 0.91f - d, 0.40f); btnR.localPosition = new Vector3(0.20f, 0.91f - d, 0.40f); Flower(R(0.46f, 1.86f, -3.0f), 0.42f, 1f, 0f); float j = s > 0.44f ? 0.05f * Mathf.Exp(-7f * (s - 0.44f)) * Mathf.Sin(s * 73f) : 0f; eye = R(0.05f, 1.56f + j, 1.90f); look = R(0f, 1.12f + j, 0.15f); fov = 50f; return; }
            if (cabin.gameObject.activeSelf) { Aboard(false); sandwich.gameObject.SetActive(false); }
            if (s < FIRST - 0.06f) { float e = Ez(0.82f, FIRST, s); Dark(0.62f); Flower(_up, 1.0f, 0.35f + 0.65f * Up((s - 0.84f) / 0.45f), Ez(1.0f, FIRST - 0.1f, s)); if (Mathf.Repeat(t * 29f, 1f) < 0.6f) { sparks.transform.position = lens.position + Random.insideUnitSphere * 0.4f; sparks.Emit(1); } eye = _up - _to * (3.0f - 0.5f * e) + _side * (1.7f - 0.4f * e) + Vector3.up * (1.5f + 0.3f * e); look = Vector3.Lerp(_up, _mid, 0.22f + 0.1f * e); fov = 60f; return; }
            dish.gameObject.SetActive(false); Dark(0.70f); float w = 0f; int v = Mathf.FloorToInt((s - FIRST) / EACH); for (int i = 0; i < _many; i++) targets[i].gameObject.SetActive(false); for (int i = 0; i < MOST; i++) { rays[i].gameObject.SetActive(false); bursts[i].gameObject.SetActive(false); } for (int i = 0; i < RINGS; i++) ripples[i].gameObject.SetActive(false);
            if (v >= 0 && v < VOLLEYS) { float a = s - FIRST - EACH * v; if (v >= _volley) { _volley = v + 1; Go(ray, _mid + Vector3.up, 0.9f); for (int i = 0; i < _many; i++) { Vector3 g = Struck(i, v); dust.transform.position = g + Vector3.up * 0.2f; dust.Emit(5); sparks.transform.position = g + Vector3.up * 0.4f; sparks.Emit(9); } } w = 0.06f * Mathf.Exp(-9f * a) * Mathf.Sin(s * 80f); for (int i = 0; i < _many; i++) { Vector3 g = Struck(i, v); float r = 1.05f * girth * Mathf.Max(0.01f, 1f - a / LASTS); rays[i].gameObject.SetActive(a < LASTS); rays[i].SetPositionAndRotation(g + Vector3.up * (18f * (1f - Mathf.Clamp01(a / 0.05f))), Quaternion.Euler(0f, a * 900f, 0f)); rays[i].localScale = new Vector3(r, 18f, r); float b = Up(a / 0.14f) * (1f - Ez(0.16f, LASTS, a)); bursts[i].gameObject.SetActive(b > 0.02f); bursts[i].SetPositionAndRotation(g, Quaternion.Euler(0f, 70f * v + 50f * i, 0f)); bursts[i].localScale = Vector3.one * (0.95f * girth * Mathf.Max(0.01f, b)); ripples[i].gameObject.SetActive(true); ripples[i].SetPositionAndRotation(g + Vector3.up * 0.03f, Quaternion.identity); float o = (0.5f + 1.7f * Ez(0f, EACH, a)) * girth; ripples[i].localScale = new Vector3(o, 1f - 0.9f * a / EACH, o); } }
            float q = s - FIRST - EACH * VOLLEYS; if (q > 0.02f) { float on = Mathf.Repeat(q * 6.5f, 1f) < 0.62f ? 1f : 0.001f; for (int i = 0; i < _many; i++) { targets[i].gameObject.SetActive(true); targets[i].SetPositionAndRotation(marks[i] + Vector3.up * 0.05f, Quaternion.Euler(0f, 90f * q, 0f)); targets[i].localScale = Vector3.one * (on * girth * Mathf.Lerp(1.9f, 1.15f, Up(q / 0.3f))); } }
            float f = Mathf.Clamp01((s - (ATTACKS - 0.10f)) / 0.10f); big.gameObject.SetActive(f > 0f); if (f > 0f) Five(1f, f);
            if (q < 0.34f) Front(Ez(FIRST, ATTACKS, s) * 0.5f, w, 0f); else Far(0f, 0f);
        }

        private Vector3 Struck(int i, int v) { float a = (v * 137.5f + i * 60f) * Mathf.Deg2Rad; return marks[i] + (_side * Mathf.Cos(a) + _to * (0.6f * Mathf.Sin(a) - 0.4f)) * (0.45f * girth); }
        // The last of them. w: how wide, of what it might be; down: how far down it's got.
        private void Five(float w, float down) { float r = (0.95f * _wide + 1.9f * girth) * w; big.SetPositionAndRotation(_mid + Vector3.up * (24f * (1f - down)), Quaternion.Euler(0f, t * 500f, 0f)); big.localScale = new Vector3(r, 24f, r); }

        // Down the line of them, from by one end of it. (Or, if there's only one of them, at them.)
        private void Front(float e, float jolt, float high) { roll = jolt * 13f; if ((_last - _first).sqrMagnitude < 1f) { eye = _mid - _to * (4.4f - 0.3f * e) + _side * (1.7f - 0.5f * e) + Vector3.up * (1.35f + jolt); look = _mid + Vector3.up * (1.1f * girth + high); } else { eye = _first - _to * (5.3f - 0.3f * e) - _side * (1.40f - 0.25f * e) + Vector3.up * (1.95f + jolt); look = Vector3.Lerp(_first, _last, 0.17f + 0.04f * e) + Vector3.up * (1.0f * girth + high); } fov = 56f; }
        // From right back, for the one that needs it.
        private void Far(float e, float jolt) { roll = jolt * 10f; eye = home - _to * (6.2f - 0.4f * e) + _side * (1.9f - 0.5f * e) + Vector3.up * (6.6f + 0.6f * e + jolt); look = _mid + Vector3.up * (1.6f - 0.8f * e); fov = 60f; }

        private void Lands(float s)
        {
            if (_n < 13) _n = 13; for (int i = 0; i < MOST; i++) { targets[i].gameObject.SetActive(false); rays[i].gameObject.SetActive(false); bursts[i].gameObject.SetActive(false); } Dark(0.70f - 0.45f * Ez(0.8f, 2.4f, s));
            if (Cue(13, true)) { Go(five, _mid + Vector3.up, 1f); hum.clip = rumble; hum.transform.position = _mid; hum.Play(); for (int i = 0; i < _many; i++) { embers.transform.position = marks[i] + Vector3.up * 0.5f; embers.Emit(20); dust.transform.position = marks[i] + Vector3.up * 0.3f; dust.Emit(8); } }
            float thin = 1f - Ez(0.30f, 0.75f, s); big.gameObject.SetActive(thin > 0.02f); Five(Mathf.Max(0.01f, thin * (1f + 0.08f * Mathf.Sin(s * 90f))), 1f); float r = 0.42f * _wide + 1.2f * girth, g = Mathf.Clamp01(s / 0.28f), k = (0.25f + 0.75f * (1f - (1f - g) * (1f - g))) * (1f - Ez(0.62f, 0.98f, s)); blast.gameObject.SetActive(k > 0.02f); blast.SetPositionAndRotation(_mid, Quaternion.Euler(0f, s * 40f, 0f)); blast.localScale = new Vector3(r, r * 0.82f, r) * Mathf.Max(0.01f, k * (1f + 0.03f * Mathf.Sin(s * 70f)));
            for (int i = 0; i < RINGS; i++) { float a = (s - 0.16f * i) / 1.0f; ripples[i].gameObject.SetActive(a > 0f && a < 1f); if (a <= 0f || a >= 1f) continue; float o = r * (0.7f + 1.5f * (1f - (1f - a) * (1f - a))); ripples[i].SetPositionAndRotation(_mid + Vector3.up * 0.04f, Quaternion.Euler(0f, 24f * i, 0f)); ripples[i].localScale = new Vector3(o, 2.4f * (1f - a) + 0.02f, o); }
            if (s > 0.6f && s < 2.3f && Mathf.Repeat(t * 23f, 1f) < 0.6f) { int i = Mathf.FloorToInt(t * 11f) % _many; smoke.transform.position = marks[i] + Vector3.up * 0.3f + _side * (0.7f * Mathf.Sin(t * 31f)); smoke.Emit(1); embers.transform.position = smoke.transform.position; embers.Emit(1); }
            if (s < 1.25f) Far(Ez(0f, 1.25f, s), 0.22f * Mathf.Exp(-3.2f * s) * Mathf.Sin(s * 61f)); else Front(0.4f + 0.6f * Ez(1.25f, LANDS, s), 0f, 0f);
        }

        private void Rests(float s)
        {
            roll = 0f; if (_n < 14) _n = 14; if (!cabin.gameObject.activeSelf) { Aboard(true); big.gameObject.SetActive(false); for (int i = 0; i < RINGS; i++) ripples[i].gameObject.SetActive(false); hum.clip = space; hum.transform.position = R(0f, 1.4f, -0.6f); hum.Play(); } Cabin(); Panel(9f); Drifts(t); Flower(R(0.46f, 1.86f, -3.0f), 0.42f * Off(), 1f - Ez(0.6f, 1.8f, s), 0f); float o = Off();
            if (Cue(14, s > 0.92f)) { Go(cool, head.position, 1f); glints.transform.position = shades.position + ahead * 0.05f + _x * 0.06f; glints.Emit(2); }
            if (Cue(15, s > 2.02f)) Go(boing, btnL.position, 1f);
            if (Cue(16, s > 2.10f)) Say(eek, 1f);
            if (Cue(17, s > 2.72f)) Go(curl, him.position + Vector3.up * 0.5f, 1f);
            // (there: on the world, over his shoulder)
            float b = Up((s - 0.05f) / 0.5f) * (1f - Ez(1.1f, 1.7f, s)); blast.gameObject.SetActive(b > 0.02f); blast.SetPositionAndRotation(R(-0.62f, 1.62f, -2.55f), Quaternion.LookRotation(ahead) * Quaternion.Euler(8f, 0f, 14f)); blast.localScale = Vector3.one * (0.30f * Mathf.Max(0.01f, b) * (1f + 0.05f * Mathf.Sin(t * 60f)));
            float p = s - 2.02f; if (p > 0f) { float h = Up(p / 0.8f) + 0.10f * Mathf.Exp(-1.6f * p) * Mathf.Sin(p * 21f); coil.localScale = new Vector3(1f, Mathf.Max(0.02f, h), 1f); btnL.localPosition = new Vector3(-0.20f, 0.91f + 0.29f * h, 0.40f); btnL.localRotation = Quaternion.Euler(9f * Mathf.Exp(-2f * p) * Mathf.Sin(p * 17f), 0f, 12f * Mathf.Exp(-2f * p) * Mathf.Cos(p * 13f)); } else { coil.localScale = Vector3.one * 0.001f; btnL.localPosition = new Vector3(-0.20f, 0.862f, 0.40f); btnL.localRotation = Quaternion.identity; } btnR.localPosition = new Vector3(0.20f, 0.862f + 0.048f * Ez(0.2f, 0.3f, s), 0.40f);
            if (s < 2.08f) Seated("Cool", s / 1.5f); else if (s < 2.66f) Seated("Startle", (s - 2.08f) / 0.55f); else { float a = s - 2.66f; Him("Curl", a / 1.0f, _seat + Vector3.up * (0.12f * Ez(0f, 0.3f, a) + 0.40f * a * a / (1f + a)) - _x * (0.10f * a), Quaternion.LookRotation(ahead) * Quaternion.Euler(24f * a * a, 0f, 46f * a * a)); }
            // and what he's got on
            float down = Ez(0.30f, 0.92f, s); Vector3 on = head.TransformPoint(new Vector3(0f, 0.126f, 0.176f)); Quaternion hq = head.rotation; float slip = s > 2.08f ? Mathf.Clamp01((s - 2.08f) / 0.15f) : 0f; shades.gameObject.SetActive(s > 0.28f && o > 0.02f); shades.SetPositionAndRotation(on + Vector3.up * (1.15f * (1f - down)) + hq * new Vector3(0f, 0.035f * slip, 0f), Quaternion.Slerp(Quaternion.LookRotation(ahead), hq, down) * Quaternion.Euler(0f, 0f, 17f * slip)); shades.localScale = Vector3.one * Mathf.Max(0.01f, 1.05f * o);
            if (s < 1.96f) { float e = Ez(0f, 1.96f, s); eye = R(0.22f - 0.12f * e, 1.46f, 2.30f - 0.35f * e); look = R(0f, 1.30f, -0.1f); fov = 49f; } else { float e = Ez(1.96f, GOES, s); eye = R(-0.10f - 0.15f * e, 1.52f, 2.15f + 0.45f * e); look = R(0f, 1.24f + 0.16f * e, 0f); fov = 51f; }
        }

        // A minion's: from not so far up.
        private void Quick()
        {
            float after = t - tHit; if (Cue(0, true)) Go(alert, _mid, 0.3f); for (int i = 0; i < _many; i++) { bool aims = after < 0f; targets[i].gameObject.SetActive(aims && Mathf.Repeat(t * 7f, 1f) < 0.7f); targets[i].SetPositionAndRotation(marks[i] + Vector3.up * 0.05f, Quaternion.Euler(0f, 120f * t, 0f)); targets[i].localScale = Vector3.one * (girth * Mathf.Lerp(1.4f, 0.9f, t / QUICK)); float a = after + 0.05f; bool on = a > 0f && a < 0.30f; rays[i].gameObject.SetActive(on); if (on) { float r = 0.75f * girth * (1f - a / 0.30f); rays[i].SetPositionAndRotation(marks[i] + Vector3.up * (12f * (1f - Mathf.Clamp01(a / 0.05f))), Quaternion.Euler(0f, a * 900f, 0f)); rays[i].localScale = new Vector3(r, 12f, r); } }
            if (Cue(1, after >= 0f)) { Go(ray, _mid + Vector3.up, 0.4f); for (int i = 0; i < _many; i++) { sparks.transform.position = marks[i] + Vector3.up * 0.4f; sparks.Emit(6); dust.transform.position = marks[i] + Vector3.up * 0.2f; dust.Emit(2); } }
        }
    }
}
