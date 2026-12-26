using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Eclipse Wraith: night-time, daytime (Tools/blender/spells/eclipse_wraith.py, Editor/Spells/EclipseWraithBuilder.cs).
    ///   arrival   noon on the sundial; and down on the pool, under its own umbrella, a black heron
    ///   display   it opens its wings over the fish: night. It shuts them: day. Night. Day. And then the sun does it without being asked
    ///   attack    very low, and very still, in front of what's left of the sun. One line, in ink. Nothing's happened. It puts its beak away: (click)
    ///   result    now it has; and the light that comes out goes up to the sun, which was short of some
    ///   exit      day. Lunch. Night. And there's nobody there
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class EclipseWraith : UdonSharpBehaviour
    {
        public const int CARD = 234, QUILLS = 14, FISH = 3;
        public const float ARRIVES = 3.6f, ATTACKS = 2.75f, LANDS = 2.5f, GOES = 3.6f, QUICK = 0.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform plaza, shade, wraith, body, back, head, disc, rays, corona, moon, fire, fire2, cut, ink;
        public Transform[] pillars, quills, fish, fins;
        public Animator bird;
        public Renderer night;
        public ParticleSystem feathers, drops, motes, stream, burst, stars;
        public AudioSource fx, air;
        public AudioClip noon, down, step, crickets, birds, whoomp, shut, eclipse, stance, drip, slash, click, bursts, light_, snap, gulp, splash;

        private Vector3 _x, _to, _side, _f, _p;
        private float _far, _big;
        private int _n;
        private Material _dim;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _f = (ahead * 0.55f - _x * 0.84f).normalized;
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.70f + 0.42f * girth;
            if (_dim == null) _dim = night.material;
            _n = 0; roll = 0f; bird.speed = 0f;
            plaza.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); plaza.gameObject.SetActive(!small); wraith.gameObject.SetActive(false); disc.gameObject.SetActive(!small); corona.gameObject.SetActive(false); night.gameObject.SetActive(!small); night.transform.position = home;
            for (int i = 0; i < QUILLS; i++) quills[i].gameObject.SetActive(false); for (int i = 0; i < FISH; i++) fish[i].gameObject.SetActive(!small);
            cut.gameObject.SetActive(false); ink.gameObject.SetActive(false);
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }

        // The light. dark: how much of the night there is; white: how much of nothing at all.
        private void Sky(float dark, float white)
        {
            float on = Ez(0.05f, 0.6f, t) * Off(), l = white, d = dark;
            float r = Mathf.Lerp(Mathf.Lerp(0.86f, 0.02f, d), 0.95f, l), g = Mathf.Lerp(Mathf.Lerp(0.93f, 0.02f, d), 0.93f, l), b = Mathf.Lerp(Mathf.Lerp(1f, 0.09f, d), 0.89f, l), a = Mathf.Lerp(Mathf.Lerp(0.17f, 0.84f, d), 1f, l);
            _dim.SetColor("_Color", new Color(r, g, b, a * on));
            if (d > 0.7f && l < 0.1f && on > 0.9f && Mathf.Repeat(t * 13f, 1f) < 0.3f) { stars.transform.position = R(7f * Mathf.Sin(t * 41f), 2.6f + 2.6f * Mathf.Abs(Mathf.Sin(t * 23f)), -7.5f + 1.2f * Mathf.Cos(t * 17f)); stars.Emit(1); }
        }

        // The sun: how far up; how big; and how far the moon's got across it.
        private void Sun(float up, float size, float across)
        {
            float whole = Ez(0.86f, 1f, across), s = size * Mathf.Max(0.01f, Off()); Vector3 at = R(0f, Mathf.Lerp(-1.8f, 3.5f, up), -8.2f); Quaternion q = Quaternion.LookRotation(ahead);
            disc.gameObject.SetActive(Off() > 0.03f); disc.SetPositionAndRotation(at, q); disc.localScale = Vector3.one * s; rays.localRotation = Quaternion.Euler(0f, 0f, t * 14f); rays.localScale = Vector3.one * (Mathf.Lerp(1f, 0.55f, across) * (1f + 0.03f * Mathf.Sin(t * 7f)));
            corona.gameObject.SetActive(across > 0.01f); if (across <= 0.01f) return;
            corona.SetPositionAndRotation(at + ahead * 0.12f, q); corona.localScale = Vector3.one * (s * 1.03f); moon.localPosition = new Vector3(2.7f * (1f - across), 0.9f * (1f - across), 0.10f);
            fire.localScale = Vector3.one * Mathf.Max(0.01f, whole * (1f + 0.05f * Mathf.Sin(t * 11f))); fire2.localScale = Vector3.one * Mathf.Max(0.01f, whole * (1f + 0.07f * Mathf.Sin(t * 7.3f + 1f))); fire.localRotation = Quaternion.Euler(0f, 0f, t * 9f); fire2.localRotation = Quaternion.Euler(0f, 0f, -t * 6f);
        }

        private void Plaza(float hour)
        {
            float off = Off(); plaza.gameObject.SetActive(off > 0.02f); plaza.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.45f, t) * off); for (int i = 0; i < pillars.Length; i++) pillars[i].localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.2f - 0.07f * i) / 0.6f)), 1f); shade.localRotation = Quaternion.Euler(0f, hour * 30f, 0f);
        }

        // Three fish. near: how much they'd sooner be under the umbrella.
        private void Fish(float near, int from)
        {
            for (int i = 0; i < FISH; i++)
            {
                bool on = i >= from && Off() > 0.05f; fish[i].gameObject.SetActive(on); if (!on) continue;
                float w = t * (0.9f + 0.17f * i) * (1f + 0.6f * near) + i * 2.1f, r = Mathf.Lerp(1.02f - 0.12f * i, 0.42f - 0.06f * i, near) + 0.07f * Mathf.Sin(t * 1.7f + i); Vector3 p = home + new Vector3(Mathf.Sin(w) * r, 0.075f + 0.008f * Mathf.Sin(t * 5f + i), Mathf.Cos(w) * r), d = new Vector3(Mathf.Cos(w), 0f, -Mathf.Sin(w));
                fish[i].SetPositionAndRotation(p, Quaternion.LookRotation(d) * Quaternion.Euler(0f, 9f * Mathf.Sin(t * 13f + i), 0f)); fish[i].localScale = Vector3.one * (Ez(0.5f, 0.8f, t) * Off()); fins[i].localRotation = Quaternion.Euler(0f, 32f * Mathf.Sin(t * 13f + i - 1f), 0f);
            }
        }

        private void Bird(string clip, float k, Vector3 at, Vector3 face, float s) { wraith.gameObject.SetActive(s > 0.02f); wraith.SetPositionAndRotation(at, Quaternion.LookRotation(face)); wraith.localScale = Vector3.one * Mathf.Max(0.01f, s); bird.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }

        // Its wings: along its back (0), or all round it (1).
        private void Wings(float open)
        {
            float s = wraith.localScale.y; bool on = wraith.gameObject.activeSelf; Vector3 at = back.position; Quaternion shutq = body.rotation, openq = wraith.rotation;
            for (int i = 0; i < QUILLS; i++)
            {
                quills[i].gameObject.SetActive(on); if (!on) continue;
                int j = i % 7; float side = i < 7 ? 1f : -1f, o = Mathf.Clamp01(open * 1.25f - 0.04f * (6 - j)); if (open >= 1f) o = 1f; float over = Mathf.Max(0f, open - 1f);
                Quaternion turn = Quaternion.Euler(Mathf.Lerp(15f + 4f * j, -5f - 16f * over, o), side * Mathf.Lerp(177f - 3.2f * j, 167.2f - 25.7f * j, o), side * (1f - o) * (18f + 5f * j)); Quaternion q = Quaternion.Slerp(shutq, openq, o);
                quills[i].SetPositionAndRotation(at + q * (Quaternion.Euler(0f, side * Mathf.Lerp(150f - 9f * j, 167.2f - 25.7f * j, o), 0f) * new Vector3(0f, Mathf.Lerp(0.055f, 0.10f, o) - 0.008f * j, Mathf.Lerp(0.09f, 0.03f, o))) * s, q * turn); quills[i].localScale = new Vector3(Mathf.Lerp(0.44f, 1.08f, o), 1f, Mathf.Lerp(0.74f, 1f, o)) * s;
            }
        }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Plaza(0f); Sky(1f, 0f); Sun(1f, 1.35f, 1f); Fish(0f, 0); Bird("Cocked", (t - tHold) % 1f, _p, _to, 1f); Wings(0f); }
            else if (t < tHit) Strikes(t - tGo);
            else if (t < tHit + LANDS) Lights(t - tHit);
            else Lunch(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.15f)) { air.transform.position = R(0f, 2f, -3f); air.PlayOneShot(noon, 1f); }
            if (Cue(1, t > 1.15f)) Go(down, R(0.4f, 2f, 0f), 1f);
            if (Cue(2, t > 2.12f)) { Go(splash, _p, 0.7f); drops.transform.position = _p + Vector3.up * 0.1f; drops.Emit(10); }
            if (Cue(3, t > 2.32f)) Go(shut, _p + Vector3.up, 1f);
            if (Cue(4, t > 2.95f)) Go(step, _p, 1f);
            float up = Ez(0.1f, 1.15f, t); Plaza(-3f * (1f - Ez(0.2f, 1.2f, t))); Sky(0.35f * Ez(1.3f, 1.9f, t) * (1f - Ez(2.3f, 2.5f, t)), 0f); Sun(up, 1.35f, 0f); Fish(0f, 0);
            Vector3 from = R(0.62f, 0.015f, -0.36f), to = R(0f, 0.015f, 0f);
            if (t < 2.10f) { float u = Mathf.Clamp01((t - 1.05f) / 1.05f); _p = from + Vector3.up * (4.2f * (1f - u) * (1f - 0.25f * u)) + _x * (0.35f * Mathf.Sin(u * 5f) * (1f - u)); Bird("Land", 0f, _p, _f, Ez(1.02f, 1.2f, t)); Wings(1f + 0.35f * (1f - u) + 0.08f * Mathf.Sin(t * 9f)); }
            else if (t < 2.62f) { _p = from; Bird("Land", (t - 2.10f) / 0.52f, _p, _f, 1f); Wings(1f - Ez(2.24f, 2.46f, t)); }
            else { float u = Mathf.Clamp01((t - 2.62f) / 0.98f); _p = Vector3.Lerp(from, to, u); Vector3 d = to - from; Bird("Wade", Mathf.Repeat(u * 1.0f + 0.25f, 1f), _p, u < 0.15f ? Vector3.Slerp(_f, d, u / 0.15f) : u > 0.8f ? Vector3.Slerp(d, _f, (u - 0.8f) / 0.2f) : d, 1f); Wings(0f); }
            if (t < 1.35f) { float e = Ez(0f, 1.35f, t); eye = R(-0.7f, 0.95f - 0.2f * e, 4.9f); look = R(0f, 1.0f + 0.9f * e, -2f); fov = 62f; }
            else if (t < 2.6f) { eye = R(-0.75f, 0.70f, 3.6f); look = Vector3.Lerp(_p + Vector3.up * 0.9f, R(0.3f, 1.2f, 0f), 0.4f); fov = 60f; }
            else { float e = Ez(2.6f, ARRIVES, t); eye = R(0.55f - 0.4f * e, 0.62f, 3.05f); look = R(0.25f - 0.2f * e, 0.98f, 0f); fov = 54f; }
        }

        private void Shows(float s)
        {
            if (_n < 5) _n = 5; _p = R(0f, 0.015f, 0f);
            if (Cue(5, s > 0.22f)) Go(whoomp, _p + Vector3.up, 1f);
            if (Cue(6, s > 0.42f)) Go(crickets, _p + Vector3.up * 0.3f, 1f);
            if (Cue(7, s > 1.16f)) Go(shut, _p + Vector3.up, 1f);
            if (Cue(8, s > 1.34f)) Go(birds, _p + Vector3.up, 1f);
            if (Cue(9, s > 1.96f)) Go(whoomp, _p + Vector3.up, 1f);
            if (Cue(10, s > 2.16f)) Go(crickets, _p + Vector3.up * 0.3f, 1f);
            if (Cue(11, s > 2.84f)) Go(shut, _p + Vector3.up, 1f);
            if (Cue(12, s > 3.02f)) Go(birds, _p + Vector3.up, 1f);
            if (Cue(13, s > 3.56f)) { air.transform.position = R(0f, 3f, -5f); air.PlayOneShot(eclipse, 1f); }
            if (Cue(14, s > 4.46f)) { Go(stance, _p + Vector3.up * 0.5f, 1f); drops.transform.position = _p; drops.Emit(5); }
            float open = Ez(0.20f, 0.48f, s) - Ez(1.12f, 1.36f, s) + Ez(1.92f, 2.18f, s) - Ez(2.80f, 3.04f, s), over = open + 0.16f * (Mathf.Exp(-8f * Mathf.Abs(s - 0.52f)) + Mathf.Exp(-8f * Mathf.Abs(s - 2.22f))), dark = Mathf.Max(Ez(0.45f, 0.75f, open), Ez(3.70f, 4.42f, s));
            Plaza(0f); Sky(dark, 0f); Sun(1f, 1.35f, Ez(3.45f, 4.40f, s)); Fish(open, 0);
            if (s < 0.55f) Bird("Dip", s / 0.55f, _p, _f, 1f); else if (s < 1.10f) Bird("Under", (s - 0.55f) % 1f, _p, _f, 1f); else if (s < 1.46f) Bird("Dip", 1f - (s - 1.10f) / 0.36f, _p, _f, 1f); else if (s < 1.86f) Bird("Dip", 0f, _p, _f, 1f); else if (s < 2.24f) Bird("Dip", (s - 1.86f) / 0.38f, _p, _f, 1f); else if (s < 2.78f) Bird("Under", (s - 2.24f + 0.25f) % 1f, _p, _f, 1f); else if (s < 3.06f) Bird("Dip", 1f - (s - 2.78f) / 0.28f, _p, _f, 1f); else if (s < 3.66f) Bird("Look", 0.28f + (s - 3.06f) / 1.2f, _p, _f, 1f); else if (s < 4.42f) Bird("Dip", 0f, _p, _f, 1f); else Bird("Draw", (s - 4.42f) / 0.58f, _p, Vector3.Slerp(_f, _to, Ez(4.42f, 4.7f, s)), 1f);
            Wings(over); if (dark > 0.5f && s < 3.5f && Mathf.Repeat(t * 9f, 1f) < 0.25f) { motes.transform.position = home + new Vector3(0.8f * Mathf.Sin(t * 7f), 0.12f, 0.8f * Mathf.Cos(t * 5f)); motes.Emit(1); }
            if (s < 1.88f) { eye = R(-0.30f, 0.66f, 3.25f); look = R(-0.05f, 0.88f, 0f); fov = 54f; }
            else if (s < 3.00f) { float e = Ez(1.88f, 3.0f, s); eye = R(-0.75f + 0.05f * e, 0.30f, 1.62f - 0.1f * e); look = R(-0.12f, 0.74f, 0f); fov = 60f; }
            else if (s < 3.62f) { float e = Ez(3.0f, 3.62f, s); eye = R(-0.18f, 1.62f, 1.55f - 0.2f * e); look = R(-0.16f, 1.60f, 0f); fov = 44f; }
            else if (s < 4.42f) { float e = Ez(3.62f, 4.42f, s); eye = R(-0.95f, 0.42f, 3.0f); look = R(0f, 1.75f + 0.2f * e, -3.0f); fov = 60f; }
            else { eye = home - _side * 0.95f + _to * 2.35f + Vector3.up * 0.55f; look = _p + Vector3.up * 0.75f; fov = 54f; }
        }

        private void Strikes(float s)
        {
            if (_n < 15) _n = 15; _p = R(0f, 0.015f, 0f);
            if (Cue(15, s > 0.45f)) { Go(drip, _p, 1f); drops.transform.position = head.position + _to * 0.4f; drops.Emit(1); }
            if (Cue(16, s > 1.00f)) Go(slash, marks[0] + Vector3.up, 1f);
            if (Cue(17, s > 1.12f)) { feathers.transform.position = _p + Vector3.up * 0.9f; feathers.Emit(7); }
            if (Cue(18, s > 2.66f)) Go(click, head.position, 1f);
            float white = Ez(0.99f, 1.05f, s) * (1f - Ez(1.30f, 1.44f, s)); Plaza(0f); Sky(1f, white); Sun(1f, s < 0.95f ? 1.35f : 2.1f, 1f); if (white > 0.5f) { disc.gameObject.SetActive(false); corona.gameObject.SetActive(false); } Fish(0f, 0); if (white > 0.3f) for (int i = 0; i < FISH; i++) fish[i].gameObject.SetActive(false);
            Vector3 past = marks[0] + _to * (1.35f + 0.9f * girth); float u = Ez(1.02f, 1.16f, s);
            if (s < 1.02f) Bird("Cocked", s % 1f, _p, _to, 1f); else if (s < 1.42f) Bird("Strike", (s - 1.02f) / 0.40f, Vector3.Lerp(_p, past, u), _to, 1f); else Bird("Sheathe", (s - 1.42f) / 1.33f, past, _to, 1f);
            Wings(s > 1.02f && s < 1.6f ? 0.24f * (1f - Ez(1.42f, 1.6f, s)) : 0f);
            // The line. It's the only thing there is, for as long as it takes.
            float draws = Ez(1.03f, 1.15f, s); ink.gameObject.SetActive(white > 0.02f && draws > 0.01f); float half = 3.6f + girth; ink.SetPositionAndRotation(marks[0] - _to * (half * (1f - draws)) + _side * (0.4f + 0.8f * girth) + Vector3.up * (1.02f * girth), Quaternion.LookRotation(-_side) * Quaternion.Euler(0f, 0f, 7f)); ink.localScale = new Vector3(half * Mathf.Max(0.02f, draws), 2.2f * white, 2f);
            if (s < 0.98f) { float e = s / 0.98f; eye = R(0f, 0.38f + 0.04f * e, 2.95f - 0.35f * e); look = R(0f, 1.15f, -1.2f); fov = 50f; }
            else if (s < 1.42f) { eye = marks[0] - _to * 0.4f + _side * (4.4f + 0.8f * girth) + Vector3.up * (0.9f + 0.2f * girth); look = marks[0] + Vector3.up * (0.95f * girth); fov = 62f; }
            else { float e = Ez(1.42f, ATTACKS, s); eye = past + _to * (2.7f - 0.35f * e) + _side * (0.75f - 0.1f * e) + Vector3.up * 0.95f; look = past + Vector3.up * 1.2f - _side * 0.15f; fov = 56f; }
        }

        private void Lights(float s)
        {
            Vector3 past = marks[0] + _to * (1.35f + 0.9f * girth), at = marks[0] + Vector3.up * (1.02f * girth);
            if (Cue(19, true) || _n < 20) { _n = 20; Go(bursts, at, 1f); burst.transform.position = at - _to * 0.3f; burst.Emit(3); motes.transform.position = at; motes.Emit(24); }
            if (Cue(20, s > 1.10f)) Go(light_, at + Vector3.up, 1f);
            if (Cue(21, s > 0.92f)) { feathers.transform.position = past + Vector3.up; feathers.Emit(14); }
            ink.gameObject.SetActive(false); float day = Ez(1.45f, 2.25f, s); Plaza(0f); Sky(1f - day, 0f); Sun(1f, s < 1.12f ? 1.35f : 2.6f, 1f - Ez(1.40f, 2.30f, s)); Fish(0f, 0);
            Bird("Sheathe", 0.95f + 0.05f * Mathf.Clamp01(s), past, _to, 1f - Ez(0.85f, 1.05f, s)); Wings(0f);
            float shows = 1f - Ez(1.3f, 1.8f, s); cut.gameObject.SetActive(shows > 0.02f); cut.SetPositionAndRotation(at - _to * (0.50f * girth + 0.25f), Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, 0f, -26f)); cut.localScale = new Vector3(1.55f * _big * Ez(0f, 0.08f, s), 1.7f * _big * shows * (1f + 0.5f * Mathf.Exp(-9f * s) + 0.06f * Mathf.Sin(t * 47f)), 2f);
            if (s > 0.10f && s < 1.95f)
            {
                Vector3 sun = disc.position, from = at - _to * (0.3f * girth);
                for (int i = 0; i < 4; i++) { float v = Mathf.Repeat(t * 0.95f + 0.25f * i, 1f), w = v * 6f + i * 1.7f; if (v > s * 1.3f) continue; Vector3 p = Vector3.Lerp(from, sun, v * v * 0.94f) + Vector3.up * (2.2f * Mathf.Sin(v * Mathf.PI)) + (_side * Mathf.Sin(w) + Vector3.up * Mathf.Cos(w)) * (0.35f * (1f - v)); stream.transform.position = p; stream.Emit(1); }
                if (Mathf.Repeat(t * 15f, 1f) < 0.4f) { motes.transform.position = at + _x * (0.7f * Mathf.Sin(t * 31f)); motes.Emit(1); }
            }
            if (s < 1.12f) { float j = 0.10f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 62f), e = Ez(0f, 1.12f, s); roll = j * 14f; eye = marks[0] - _to * (3.5f + 0.95f * girth - 0.3f * e) - _side * (1.7f - 0.4f * e) + Vector3.up * (0.85f + 0.35f * girth + j); look = at - Vector3.up * 0.05f; fov = 58f; }
            else { float e = Ez(1.12f, LANDS, s); roll = 0f; eye = marks[0] + _to * (3.9f + 1.0f * girth + 0.3f * e) + _side * (1.5f + 0.2f * e) + Vector3.up * (0.95f + 0.2f * girth); look = marks[0] - _to * 1.5f + Vector3.up * (1.35f * girth + 0.35f); fov = 60f; }
        }

        private void Lunch(float s)
        {
            roll = 0f; cut.gameObject.SetActive(false); _p = R(0f, 0.015f, 0f); if (_n < 22) _n = 22;
            if (Cue(22, s > 0.12f)) Go(shut, _p + Vector3.up, 1f);
            if (Cue(23, s > 0.30f)) Go(birds, _p + Vector3.up, 1f);
            if (Cue(24, s > 0.72f)) { Go(splash, fish[0].position, 1f); drops.transform.position = R(-0.75f, 0.1f, 0.45f); drops.Emit(8); }
            if (Cue(25, s > 1.09f)) Go(snap, head.position, 1f);
            if (Cue(26, s > 1.62f)) Go(gulp, head.position - Vector3.up * 0.2f, 1f);
            if (Cue(27, s > 2.66f)) Go(whoomp, _p + Vector3.up, 1f);
            if (Cue(28, s > 2.84f)) Go(crickets, _p + Vector3.up * 0.3f, 1f);
            if (Cue(29, s > 3.08f)) { feathers.transform.position = _p + Vector3.up * 0.8f; feathers.Emit(12); }
            float open = 1f - Ez(0.08f, 0.34f, s) + Ez(2.62f, 2.88f, s), dark = Ez(2.72f, 2.92f, s); Plaza(0f); Sky(dark, 0f); Sun(1f, 1.35f, 0f); Fish(open, s > 0.70f ? 1 : 0);
            float gone = 1f - Ez(3.02f, 3.14f, s);
            if (s < 0.36f) Bird("Dip", 1f - s / 0.36f, _p, _f, gone); else if (s < 0.88f) Bird("Dip", 0f, _p, _f, 1f); else if (s < 2.36f) Bird("Gulp", (s - 0.88f) / 1.48f, _p, _f, 1f); else if (s < 2.60f) Bird("Dip", 0f, _p, _f, 1f); else Bird("Dip", (s - 2.60f) / 0.34f, _p, _f, gone);
            Wings(open);
            // Up it comes, for reasons of its own; and that's that.
            if (s > 0.70f && s < 1.55f)
            {
                Vector3 beak = head.position + head.forward * 0.44f - head.up * 0.02f, a = R(-0.75f, 0.05f, 0.45f); float v = Mathf.Clamp01((s - 0.70f) / 0.40f), into = Ez(1.28f, 1.50f, s); fish[0].gameObject.SetActive(true);
                Vector3 p = Vector3.Lerp(a, beak, v) + Vector3.up * (0.30f * 4f * v * (1f - v)); if (v >= 1f) p = Vector3.Lerp(beak, head.position + head.forward * 0.08f, into);
                fish[0].SetPositionAndRotation(p, v < 1f ? Quaternion.LookRotation(beak - a + Vector3.up * (1.2f * (0.5f - v))) : Quaternion.LookRotation(-head.forward, head.up) * Quaternion.Euler(0f, 16f * Mathf.Sin(s * 60f) * (1f - into), 0f)); fish[0].localScale = Vector3.one * (1f - 0.75f * into); fins[0].localRotation = Quaternion.Euler(0f, 40f * Mathf.Sin(s * 50f), 0f);
            }
            if (s < 0.70f) { eye = R(-0.30f, 0.66f, 3.25f); look = R(-0.05f, 0.88f, 0f); fov = 54f; }
            else if (s < 2.40f) { float e = Ez(0.7f, 2.4f, s); eye = R(-0.15f + 0.2f * e, 1.12f, 2.25f); look = R(-0.30f + 0.12f * e, 1.20f + 0.25f * Ez(1.1f, 1.3f, s), 0f); fov = 54f; }
            else { float e = Ez(2.4f, GOES, s); eye = R(-0.30f, 0.80f, 3.4f + 0.9f * e); look = R(-0.05f, 0.90f, 0f); fov = 56f; }
        }

        // A minion's: the line, and then the click.
        private void Quick()
        {
            float after = t - tHit; Vector3 at = marks[0] + Vector3.up * (1.02f * girth); _big = 0.62f * (0.70f + 0.42f * girth);
            if (Cue(0, t > 0.05f)) Go(shut, home + Vector3.up, 0.5f);
            if (Cue(1, t > tHit - 0.42f)) Go(slash, at, 0.5f);
            if (after < -0.40f) { float u = Mathf.Clamp01(t / (tHit - 0.42f)); feathers.transform.position = Vector3.Lerp(home + Vector3.up * 0.9f, at, u); if (Mathf.Repeat(t * 30f, 1f) < 0.5f) feathers.Emit(1); }
            float d = Ez(-0.42f, -0.34f, after), off = 1f - Ez(-0.12f, -0.02f, after); ink.gameObject.SetActive(d > 0.01f && off > 0.02f); ink.SetPositionAndRotation(at, Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, 0f, -26f)); ink.localScale = new Vector3(1.6f * _big * Mathf.Max(0.01f, d), 1.3f * off, 1.5f);
            float on = Ez(0f, 0.04f, after) * (1f - Ez(0.25f, 0.55f, after)); cut.gameObject.SetActive(on > 0.02f); cut.SetPositionAndRotation(at - _to * (0.5f * girth), Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, 0f, -26f)); cut.localScale = new Vector3(1.6f * _big, 1.6f * on, 1.5f);
            if (Cue(2, after >= 0f)) { Go(bursts, at, 0.45f); motes.transform.position = at; motes.Emit(10); stream.transform.position = at; stream.Emit(3); }
        }
    }
}
