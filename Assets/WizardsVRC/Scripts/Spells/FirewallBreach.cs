using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Firewall Breach: he's in (Tools/blender/spells/firewall_breach.py, Editor/Spells/FirewallBreachBuilder.cs).
    ///   arrival   a cellar, at whatever time it is. A chair, from behind. It turns round, slowly. It's a ram, in a hood
    ///   display   he types; with everything he's got. His sister helps, on the same keyboard. 97. 98. 99
    ///   attack    there's a way to press ENTER. He's in; and what's in's going for their wall
    ///   result    through it. And they've eight windows open that they can't shut
    ///   exit      feet up. Then somebody puts the light on, and there are biscuits
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class FirewallBreach : UdonSharpBehaviour
    {
        public const int CARD = 304, WALL = 24, ACROSS = 6, WINDOWS = 8;
        public const float ARRIVES = 3.4f, ATTACKS = 2.8f, LANDS = 2.4f, GOES = 4.2f, QUICK = 0.9f, SEAT = 0.215f, CRATE = 0.27f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform den, chair, ram, brow, lamb, curl, screen, bar, fill, inn, bricks, charger, windows, mum;
        public Transform[] pages, nums, wall, panes;
        public Animator types, helps;
        public Renderer night;
        public ParticleSystem keys, bits, embers, dust, pops, stars, crumbs;
        public AudioSource fx, voice;
        public AudioClip boot, creak, knuckles, type, mash, baa, tick, stuck, drum, butt, yes, build, charge, breach, pop, err, door, click, call, munch;

        private Vector3 _x, _to, _side, _stands, _at;
        private Material _dim;
        private float _far;
        private int _n, _open;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, Vector3 p, float v) { if (c == null) return; voice.transform.position = p; voice.PlayOneShot(c, v); }

        public void Open()
        {
            if (_dim == null) _dim = night.material;
            _x = Vector3.Cross(Vector3.up, ahead); _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _stands = marks[0] - _to * (0.75f + 0.75f * girth); _stands.y = home.y; _at = marks[0] + Vector3.up * girth;
            _n = 0; _open = 0; roll = 0f; types.speed = 0f; helps.speed = 0f; den.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); screen.SetPositionAndRotation(R(0f, 2.02f, -1.565f), Quaternion.LookRotation(ahead)); night.transform.position = home; den.gameObject.SetActive(!small); night.gameObject.SetActive(!small); screen.gameObject.SetActive(!small); chair.gameObject.SetActive(!small); ram.gameObject.SetActive(!small); lamb.gameObject.SetActive(false); bricks.gameObject.SetActive(false); charger.gameObject.SetActive(false); windows.gameObject.SetActive(false); mum.gameObject.SetActive(false); world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        private void Den(float dark) { float s = Mathf.Max(0.01f, Up(t / 0.7f) * Off()); den.localScale = Vector3.one * s; screen.localScale = Vector3.one * s; Dark(dark); }
        private void Dark(float a) { night.gameObject.SetActive(a > 0.01f); _dim.SetColor("_Color", new Color(0.03f, 0.02f, 0.09f, a)); }
        // Him, and what he's sitting on.
        private void Ram(string c, float k, float z, float turn) { float s = Mathf.Max(0.01f, Ez(0.15f, 0.55f, t) * Off()); Quaternion q = Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, turn, 0f); ram.SetPositionAndRotation(R(0f, SEAT, z), q); ram.localScale = Vector3.one * s; chair.SetPositionAndRotation(R(0f, 0.06f, z) - q * Vector3.forward * 0.03f, q); chair.localScale = Vector3.one * s; types.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Lamb(string c, float k, float turn) { float s = Off(); lamb.gameObject.SetActive(s > 0.02f); lamb.SetPositionAndRotation(R(0.44f, CRATE, 0.25f), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, turn, 0f)); lamb.localScale = Vector3.one * Mathf.Max(0.01f, s); helps.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        // What's on the wall. page: code (-1 for none); done: the bar (below 0 for none); n: 97, 98, 99, 100; and I'M IN.
        private void Shown(int page, float done, int n, float in_) { for (int i = 0; i < pages.Length; i++) pages[i].localScale = Vector3.one * (i == page ? 1f : 0.001f); bar.localScale = Vector3.one * (done >= 0f ? 1f : 0.001f); fill.localScale = new Vector3(Mathf.Max(0.001f, done), 1f, 1f); for (int i = 0; i < nums.Length; i++) nums[i].localScale = Vector3.one * (i == n ? 1f : 0.001f); inn.localScale = Vector3.one * Mathf.Max(0.001f, in_); }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Types(t - tShow);
            else if (t < tGo) { Den(0.72f); Sticks(t - tHold + 1.6f); }
            else if (t < tHit) Enters(t - tGo);
            else if (t < tHit + LANDS) Breaks(t - tHit);
            else Rests(t - tHit - LANDS);
        }

        private void Arrives()
        {
            Den(0.72f * Ez(0.1f, 0.7f, t)); if (Cue(0, t > 0.45f)) Go(boot, screen.position, 1f);
            if (Cue(1, t > 1.05f)) Go(creak, chair.position + Vector3.up * 0.5f, 1f);
            if (Cue(2, t > 1.72f)) { Go(baa, brow.position, 0.8f); stars.transform.position = brow.position + ahead * 0.21f + _x * 0.095f + Vector3.up * 0.15f; stars.Emit(1); }
            if (Cue(3, t > 2.30f)) Go(knuckles, brow.position - Vector3.up * 0.2f, 1f);
            if (Cue(4, t > 2.98f)) Go(type, R(0f, 0.75f, 0.56f), 1f);
            Shown(t < 0.75f ? -1 : (t < 0.95f ? 0 : Mathf.FloorToInt(t * 3f) % 2), -1f, -1, 0f);
            if (t < 2.05f) Ram("Sit", t / 1.6f, -0.35f, 180f * (1f - Ez(1.05f, 1.90f, t))); else if (t < 2.92f) Ram("Crack", (t - 2.08f) / 0.8f, Mathf.Lerp(-0.35f, 0.20f, Ez(2.62f, 2.90f, t)), 0f); else Ram("Type", Mathf.Repeat(t / 0.4f, 1f), 0.20f, 0f);
            if (t < 1.0f) { float e = Ez(0f, 1.0f, t); eye = R(-0.9f + 0.3f * e, 1.9f, 4.9f - 0.5f * e); look = R(0f, 1.30f, -0.4f); fov = 54f; } else if (t < 2.25f) { float e = Ez(1.0f, 2.25f, t); eye = R(-0.22f + 0.15f * e, 1.42f, 2.05f - 0.35f * e); look = R(0f, 1.34f, -0.35f); fov = 50f; } else { float e = Ez(2.25f, ARRIVES, t); eye = R(0.30f + 0.2f * e, 1.62f, 2.25f + 0.1f * e); look = R(0.04f, 1.30f, 0f); fov = 52f; }
        }

        private void Types(float s)
        {
            if (_n < 5) _n = 5; Den(0.72f);
            if (Cue(5, s > 0.05f)) Go(type, R(0f, 0.75f, 0.56f), 1f);
            if (Cue(6, s > 0.95f)) Go(mash, R(0f, 0.75f, 0.56f), 1f);
            if (Cue(7, s > 1.72f)) Go(baa, curl.position, 1f);
            if (Cue(8, s > 1.90f)) Go(mash, R(0f, 0.75f, 0.56f), 1f);
            if (Cue(9, s > 2.62f)) Go(tick, screen.position, 1f);
            if (Cue(10, s > 2.86f)) Go(tick, screen.position, 1f);
            if (Cue(11, s > 3.12f)) Go(tick, screen.position, 1f);
            if (Cue(12, s > 3.55f)) { Go(stuck, screen.position, 1f); }
            if (s > 3.4f) { Sticks(s - 3.4f); return; }
            if (s < 0.95f) Ram("Type", Mathf.Repeat(s / 0.36f, 1f), 0.20f, 0f); else if (s < 1.85f) Ram("Horns", Mathf.Repeat(s / 0.42f, 1f), 0.20f, 0f); else Ram("Type", Mathf.Repeat(s / 0.26f, 1f), 0.20f, 0f);
            if (s > 1.62f) { if (s < 2.2f) Lamb("Pop", (s - 1.62f) / 0.58f, -26f); else Lamb("Type", Mathf.Repeat(s / 0.24f, 1f), -26f); }
            if (Mathf.Repeat(t * 23f, 1f) < 0.35f) { bits.transform.position = R(0.7f * Mathf.Sin(t * 41f), 1.95f + 0.35f * Mathf.Sin(t * 29f), -1.45f); bits.Emit(1); } if (s > 0.95f && s < 1.85f && Mathf.Repeat(t * 9f, 1f) < 0.25f) { keys.transform.position = R(0.1f * Mathf.Sin(t * 13f), 0.78f, 0.56f); keys.Emit(1); }
            if (s < 2.45f) Shown(Mathf.FloorToInt(t * (4f + 3f * s)) % 2, -1f, -1, 0f); else Shown(-1, 0.97f * Ez(2.45f, 2.62f, s) + 0.01f * (s > 2.86f ? 1f : 0f) + 0.007f * (s > 3.12f ? 1f : 0f), s < 2.60f ? -1 : (s < 2.86f ? 0 : (s < 3.12f ? 1 : 2)), 0f);
            if (s < 0.95f) { float e = Ez(0f, 0.95f, s); eye = R(0.50f - 0.7f * e, 1.62f - 0.1f * e, 2.35f - 0.35f * e); look = R(0.04f, 1.30f, 0f); fov = 52f; } else if (s < 1.72f) { float e = Ez(0.95f, 1.72f, s); eye = R(-0.34f + 0.1f * e, 1.32f, 1.80f - 0.1f * e); look = R(0f, 0.98f, 0.35f); fov = 50f; } else { float e = Ez(1.72f, 3.4f, s); eye = R(-0.10f + 0.2f * e, 1.58f, 2.45f - 0.1f * e); look = R(0.12f, 1.42f, 0f); fov = 54f; }
        }

        // Ninety-nine.
        private void Sticks(float s) { Shown(-1, 0.987f, Mathf.Repeat(s, 0.8f) < 0.6f ? 2 : -1, 0f); Ram("Stare", Mathf.Repeat(s / 2f, 1f), 0.20f, 0f); Lamb("Stare", Mathf.Repeat(s / 2f, 1f), -26f); float e = Ez(0f, 1.6f, s); eye = R(0.10f + 0.08f * e, 1.58f - 0.06f * e, 2.35f - 0.35f * e); look = R(0.14f, 1.42f + 0.04f * e, 0f); fov = 54f - 2f * e; }

        private void Wall(float s)
        {
            bricks.gameObject.SetActive(true); bricks.SetPositionAndRotation(_stands, Quaternion.LookRotation(-_to)); bricks.localScale = new Vector3(0.80f + 0.25f * girth, 0.95f + 0.45f * girth, 1f);
            for (int i = 0; i < WALL; i++) { float a = s - 0.022f * i, k = Mathf.Clamp01(a / 0.22f); Vector3 p = new Vector3(((i % ACROSS) - (ACROSS - 1) * 0.5f + (i / ACROSS % 2 == 1 ? 0.25f : -0.25f)) * 0.5f, 0.27f * (i / ACROSS + 0.5f) + 1.6f * (1f - k) * (1f - k), 0f); wall[i].localPosition = p; wall[i].localRotation = Quaternion.identity; wall[i].localScale = Vector3.one * (a > 0f ? 1f : 0.001f); }
            if (s > 0.1f && Mathf.Repeat(t * 31f, 1f) < 0.7f) { embers.transform.position = _stands + _side * (1.5f * Mathf.Sin(t * 37f)) + Vector3.up * (0.2f + 1.2f * Mathf.Repeat(t * 3.3f, 1f)); embers.Emit(1); }
        }

        private void Enters(float s)
        {
            if (_n < 13) _n = 13;
            if (Cue(13, s > 0.02f)) Go(drum, R(0f, 0.8f, 0.5f), 0.9f);
            if (Cue(14, s > 0.52f)) { Go(butt, R(0f, 0.75f, 0.56f), 1f); keys.transform.position = R(0f, 0.80f, 0.56f); keys.Emit(18); }
            if (Cue(15, s > 0.74f)) Go(yes, screen.position, 1f);
            if (Cue(16, s > 1.22f)) Go(build, _stands, 1f);
            if (Cue(17, s > 1.78f)) Go(charge, home + _to * 2.5f + Vector3.up, 1f);
            Den(0.72f); Ram("Butt", s / 0.9f, 0.20f, 0f); if (s < 0.4f) Lamb("Stare", 0.6f, -26f); else Lamb("Duck", (s - 0.38f) / 0.6f, -26f); Shown(-1, s < 0.54f ? 0.987f : (s < 0.74f ? 1f : -1f), s < 0.54f ? 2 : (s < 0.74f ? 3 : -1), s < 0.74f ? 0f : Up((s - 0.74f) / 0.25f));
            if (s > 1.18f) { Wall(s - 1.20f); Den2(false); lamb.gameObject.SetActive(false); }
            float u = (s - 1.72f) / (ATTACKS - 1.72f); bool on = u > 0f; charger.gameObject.SetActive(on); if (on) { Vector3 a = home + _to * 1.0f + Vector3.up * 1.15f, b = _stands - _to * 0.15f + Vector3.up * (0.42f + 0.42f * girth); float g = Mathf.Lerp(0.35f, 0.75f + 0.35f * girth, Ez(0f, 0.7f, u)); charger.SetPositionAndRotation(Vector3.Lerp(a, b, u * u * (0.35f + 0.65f * u)) + Vector3.up * (0.14f * Mathf.Abs(Mathf.Sin(u * 15f))), Quaternion.LookRotation(_to) * Quaternion.Euler(14f * Mathf.Sin(u * 15f), 0f, 0f)); charger.localScale = Vector3.one * g; bits.transform.position = charger.position - _to * (1.4f * g) + _side * (0.4f * Mathf.Sin(t * 53f)); bits.Emit(1); }
            if (s < 0.50f) { eye = R(0.16f, 1.50f, 2.00f); look = R(0.12f, 1.36f, 0f); fov = 52f; } else if (s < 1.18f) { float e = Ez(0.5f, 1.18f, s), j = 0.05f * Mathf.Exp(-7f * (s - 0.5f)) * Mathf.Sin(s * 70f); eye = R(0.04f, 1.66f + j, 2.55f - 0.3f * e); look = R(0f, 1.62f + j, 0f); fov = 54f; } else if (s < 1.74f) Front(Ez(1.18f, 1.74f, s) * 0.3f, 0f); else { float e = Ez(1.74f, ATTACKS, s); eye = charger.position - _to * (2.7f + 0.4f * girth) + _side * (1.25f - 0.5f * e) + Vector3.up * (0.75f + 0.1f * girth); look = charger.position + _to * 2.2f + Vector3.up * 0.1f; fov = 60f + 6f * e; roll = 2f * Mathf.Sin(s * 9f); }
        }

        private void Front(float e, float jolt) { roll = jolt * 12f; eye = _stands - _to * (3.1f + 0.35f * girth - 0.5f * e) + _side * (1.7f - 0.6f * e) + Vector3.up * (1.0f + 0.35f * girth + jolt); look = marks[0] - _to * 0.4f + Vector3.up * (0.98f * girth); fov = 58f; }

        private float Some(int i, float k) { float v = Mathf.Sin(i * k + 1.3f) * 43758.5f; return v - Mathf.Floor(v); }

        private void Breaks(float s)
        {
            if (_n < 18) _n = 18; Dark(0.72f * (1f - Ez(0f, 0.3f, s))); Den2(false); lamb.gameObject.SetActive(false);
            if (Cue(18, true)) { Go(breach, _stands + Vector3.up, 1f); dust.transform.position = _stands + Vector3.up * 0.7f; dust.Emit(12); embers.transform.position = _stands + Vector3.up * 0.8f; embers.Emit(26); bits.transform.position = _at; bits.Emit(22); }
            float g = Mathf.Clamp01(1f - s / 0.28f); charger.gameObject.SetActive(g > 0.02f); charger.position = Vector3.Lerp(_stands + Vector3.up * (0.42f + 0.42f * girth), _at + _to * 0.9f * girth, s / 0.28f); charger.localScale = new Vector3(1f + 0.6f * (1f - g), 1f + 0.6f * (1f - g), Mathf.Max(0.02f, g)) * (0.75f + 0.35f * girth);
            // the wall, in bits: away from where it was hit; down; one bounce; gone
            for (int i = 0; i < WALL; i++) { int c = i % ACROSS, r = i / ACROSS; Vector3 p0 = new Vector3((c - (ACROSS - 1) * 0.5f + (r % 2 == 1 ? 0.25f : -0.25f)) * 0.5f, 0.27f * (r + 0.5f), 0f); Vector3 v = new Vector3(p0.x * 1.7f + (Some(i, 12.9f) - 0.5f) * 1.6f, 1.2f + 2.4f * Some(i, 78.2f) + 0.6f * r, (Some(i, 37.7f) - 0.62f) * 4.6f); float fall = (v.y + Mathf.Sqrt(v.y * v.y + 19.6f * Mathf.Max(0.02f, p0.y - 0.12f))) / 9.8f, a = Mathf.Min(s, fall), h = Mathf.Max(0f, s - fall), up = 0.9f * h - 4.9f * h * h; Vector3 p = p0 + new Vector3(v.x, 0f, v.z) * (a + 0.35f * Mathf.Min(h, 0.5f)); p.y = Mathf.Max(0.12f, p0.y + v.y * a - 4.9f * a * a) + Mathf.Max(0f, up); wall[i].localPosition = p; float turn = (a + 0.3f * Mathf.Min(h, 0.3f)); wall[i].localRotation = Quaternion.Euler(360f * (Some(i, 5.1f) - 0.5f) * turn * 2f * (h > 0.3f ? 0f : 1f), 300f * (Some(i, 9.7f) - 0.5f) * turn, 0f); wall[i].localScale = Vector3.one * Mathf.Max(0.001f, 1f - Ez(1.3f, 1.65f, s - 0.012f * i)); }
            bricks.gameObject.SetActive(s < 1.95f);
            // and what they've got open
            windows.gameObject.SetActive(s < 2.33f); windows.SetPositionAndRotation(marks[0], Quaternion.LookRotation(-_to)); windows.localScale = Vector3.one; Quaternion q = Quaternion.LookRotation(eye - _at); int n = 0; for (int i = 0; i < WINDOWS; i++) { float a = s - 0.30f - 0.155f * i; if (a > 0f) n = i + 1; float turn = (i * 137.5f + 20f) * Mathf.Deg2Rad, up = (0.62f + 0.115f * ((i * 5) % 8)) * 1.35f * girth; Vector3 p = marks[0] + _side * (Mathf.Cos(turn) * 0.78f * girth) - _to * ((0.55f + 0.05f * i) * girth) + Vector3.up * up; float k = Up(a / 0.22f) * (1f - Ez(2.18f, 2.30f, s)); panes[i].SetPositionAndRotation(p, q * Quaternion.Euler(0f, 0f, 5f * Mathf.Sin(i * 2.1f) + (s > 1.75f ? 3f * Mathf.Sin(t * 60f + i) : 0f))); panes[i].localScale = Vector3.one * Mathf.Max(0.001f, a > 0f ? k * (0.72f + 0.42f * girth) : 0f); }
            if (n > _open) { _open = n; Go(pop, _at, 1f); pops.transform.position = panes[n - 1].position; pops.Emit(4); } if (Cue(19, s > 1.75f)) Go(err, _at, 1f); if (Cue(20, s > 2.18f)) { pops.transform.position = _at; pops.Emit(16); }
            Front(0.3f + 0.7f * Ez(0f, LANDS, s), 0.13f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 63f));
        }

        // (it's all still there, while we're not: only out of the way of anything that's looking)
        private void Den2(bool on) { den.gameObject.SetActive(on); screen.gameObject.SetActive(on); chair.gameObject.SetActive(on); ram.gameObject.SetActive(on); }

        private void Rests(float s)
        {
            if (_n < 21) _n = 21; Den2(true); bricks.gameObject.SetActive(false); windows.gameObject.SetActive(false); charger.gameObject.SetActive(false); roll = 0f; bool lit = s > 1.42f; Den(lit ? 0f : 0.72f * Ez(0f, 0.12f, s)); Shown(-1, -1f, -1, lit && s < 1.62f && Mathf.Repeat(s * 14f, 1f) < 0.5f ? 0f : 1f);
            if (Cue(21, s > 0.10f)) Go(baa, curl.position, 0.8f);
            if (Cue(22, s > 0.92f)) Go(door, R(2.0f, 2.2f, -1.2f), 1f);
            if (Cue(23, s > 1.42f)) Go(click, R(2.0f, 1.6f, -1.2f), 1f);
            if (Cue(24, s > 1.72f)) Say(call, R(1.9f, 1.4f, 0.3f), 1f);
            if (Cue(25, s > 2.62f)) Go(baa, brow.position, 0.6f);
            if (Cue(26, s > 3.02f)) { Go(munch, curl.position, 1f); crumbs.transform.position = curl.position + Vector3.up * 0.08f + ahead * 0.2f; crumbs.Emit(5); }
            if (Cue(27, s > 3.35f)) { crumbs.transform.position = curl.position + Vector3.up * 0.08f + ahead * 0.2f; crumbs.Emit(5); }
            if (s < 1.45f) Ram("Done", (s + 0.35f) / 1.6f, 0.20f, 0f); else Ram("Caught", s - 1.45f, 0.20f, 0f);
            if (s < 1.45f) Lamb("Cheer", Mathf.Repeat(s / 0.42f, 1f), -10f); else if (s < 2.35f) Lamb("Stare", 0.3f + 0.25f * Ez(1.45f, 1.7f, s), 0f); else Lamb("Biscuit", (s - 2.35f) / 1.3f, 8f);
            float a = Ez(1.70f, 2.15f, s) * (1f - Ez(3.55f, 3.90f, s)); mum.gameObject.SetActive(a > 0.01f); mum.SetPositionAndRotation(R(0.90f + 1.75f * (1f - a), 1.06f + 0.30f * (1f - a) + 0.012f * Mathf.Sin(s * 5f), 0.52f), Quaternion.LookRotation(ahead)); mum.localScale = Vector3.one * Mathf.Max(0.01f, Off());
            float e = Ez(0f, GOES, s); eye = R(-0.12f + 0.2f * e, 1.60f, 2.62f - 0.15f * e); look = R(0.12f, 1.42f, 0f); fov = 55f; if (lit) { float f = Ez(1.42f, GOES, s); eye = R(0.10f + 0.12f * f, 2.02f, 2.55f - 0.12f * f); look = R(0.30f, 1.22f, 0f); fov = 53f; }
        }

        // A minion's: only the ram, and not so much of him.
        private void Quick()
        {
            float u = Mathf.Clamp01(t / QUICK), after = t - tHit; if (Cue(0, true)) Go(charge, home + Vector3.up, 0.35f); bool on = after < 0.2f; charger.gameObject.SetActive(on); if (on) { charger.SetPositionAndRotation(Vector3.Lerp(home + Vector3.up * 0.9f, _at, u * u), Quaternion.LookRotation(_at - home - Vector3.up * 0.9f)); charger.localScale = Vector3.one * (0.55f * Ez(0f, 0.2f, u) * (1f - Ez(0f, 0.2f, after))); bits.transform.position = charger.position; bits.Emit(1); }
            if (Cue(1, after >= 0f)) { Go(breach, _at, 0.35f); bits.transform.position = _at; bits.Emit(14); embers.transform.position = _at; embers.Emit(8); }
        }
    }
}
