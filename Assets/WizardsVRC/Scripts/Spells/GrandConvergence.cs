using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Grand Convergence: seven plates on seven poles (Tools/blender/spells/grand_convergence.py, Editor/Spells/GrandConvergenceBuilder.cs).
    ///   arrival   the lights go down and the stars come out; a panda takes his bow, and up go the plates, a note each
    ///   display   one's slowing: he runs; so's another: he runs. There's a world painted on every one of them; and then it isn't paint
    ///   attack    he has them line up, one behind the other, with the sun behind the lot. And he brings his arms down
    ///   result    all of them
    ///   exit      there's one plate still to come. He catches it on a finger... and has his supper off it
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class GrandConvergence : UdonSharpBehaviour
    {
        public const int CARD = 183, MOST = 4, SEVEN = 7;
        public const float ARRIVES = 3.6f, ATTACKS = 3.3f, LANDS = 2.2f, GOES = 4.6f, QUICK = 1.1f, FLOOR = 0.235f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform stage, sky, panda, finger, act, worlds, corona, rays, dish;
        public Transform[] poles, plates, globes;
        public Animator works;
        public Renderer night;
        public ParticleSystem puffs, stars, rings, sparks, trails, dust;
        public AudioSource fx, song;
        public AudioClip opens, clap, busy, wobble, pop, floats, hum, flash, fall, crash, thud, whirr, caught, munch, mm;
        public AudioClip[] notes, lines;

        private Vector3 _x, _to, _side, _mid;
        private float _far, _wide, _hummed;
        private int _n, _many, _note, _line, _pops, _thuds;
        private Material _dim;
        private Vector3[] _rest = new Vector3[SEVEN];
        private int[] _call = new int[] { 1, 5, 0, 6, 3 };              // (which pole he runs to, one after another)
        private float[] _when = new float[] { 0.36f, 0.86f, 1.34f, 1.94f, 2.36f };

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _many = Mathf.Min(count, MOST); _mid = Vector3.zero; for (int i = 0; i < _many; i++) _mid += marks[i]; _mid /= Mathf.Max(1, _many); _wide = 0f; for (int i = 0; i < _many; i++) _wide = Mathf.Max(_wide, Vector3.Distance(marks[i], _mid));
            _to = _mid - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to);
            if (_dim == null) { _dim = night.material; for (int i = 0; i < SEVEN; i++) _rest[i] = plates[i].localPosition; }
            _n = 0; _note = 0; _line = 0; _pops = 0; _thuds = 0; _hummed = -9f; roll = 0f; works.speed = 0f; Quaternion q = Quaternion.LookRotation(ahead); stage.SetPositionAndRotation(home, q); act.SetPositionAndRotation(R(0f, FLOOR, 0f), q); worlds.SetPositionAndRotation(home, q); sky.SetPositionAndRotation(home, q); night.transform.position = home;
            stage.gameObject.SetActive(!small); act.gameObject.SetActive(!small); panda.gameObject.SetActive(!small); sky.gameObject.SetActive(!small); night.gameObject.SetActive(!small); corona.gameObject.SetActive(false); dish.gameObject.SetActive(false); for (int i = 0; i < SEVEN; i++) { globes[i].localScale = Vector3.one * 0.001f; plates[i].localPosition = _rest[i]; plates[i].localScale = Vector3.one * 0.001f; }
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        private void House(float dark) { float off = Off(); stage.localScale = act.localScale = Vector3.one * Mathf.Max(0.01f, Up(t / 0.8f) * off); act.position = R(0f, FLOOR * stage.localScale.x, 0f); float d = Ez(0.15f, 1.0f, t) * off; _dim.SetColor("_Color", new Color(0.03f, 0.03f, 0.13f, dark * d)); sky.gameObject.SetActive(d > 0.35f); sky.localScale = Vector3.one * (0.8f + 0.2f * d); sky.rotation = Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, t * 1.1f, 0f); }
        private void Panda(string c, float k, Vector3 at, Vector3 face) { panda.SetPositionAndRotation(at, Quaternion.LookRotation(face)); panda.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0.3f, 0.7f, t) * Off()); works.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        // A plate on its pole. shy: how far it's leaning about; on: how much of it there is.
        private void Plate(int i, float shy, float on) { float a = t * (9f + i) + i; poles[i].localRotation = Quaternion.Euler(shy * 5f * Mathf.Sin(a * 0.31f), 0f, shy * 6f * Mathf.Cos(a * 0.37f)); plates[i].localRotation = Quaternion.Euler(shy * 21f * Mathf.Sin(a), 0f, shy * 21f * Mathf.Cos(a)) * Quaternion.Euler(0f, t * (900f - 620f * Mathf.Clamp01(shy)), 0f); plates[i].localScale = Vector3.one * Mathf.Max(0.001f, on); }
        private Vector3 Round(int i) { float a = i * 2.35f + t * (1.7f - 0.13f * i), r = 0.62f + 0.24f * i; return R(r * Mathf.Cos(a), 3.05f + 0.16f * Mathf.Sin(t * 1.3f + i * 1.9f), 0.35f + r * 0.85f * Mathf.Sin(a)); }
        private void Globe(int i, Vector3 p, float s) { if (s <= 0.01f) { globes[i].localScale = Vector3.one * 0.001f; return; } globes[i].position = p; globes[i].rotation = Quaternion.Euler(12f * i - 30f, t * (70f + 9f * i), 8f * i); globes[i].localScale = Vector3.one * s; }
        private float Size(int i) { return 0.36f + 0.035f * i; }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Spins(t - tShow);
            else if (t < tGo) { House(0.80f); Orbits(); Panda("Conduct", ((t - tHold) / 1.8f) % 1f, R(0f, FLOOR, -0.50f), ahead); Under(1f); }
            else if (t < tHit) Lines(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Sups(t - tHit - LANDS);
        }

        private void Under(float e) { eye = R(0.55f - 0.3f * e, 1.25f - 0.10f * e, 3.45f + 0.45f * e); look = R(0f, 2.05f + 0.20f * e, 0f); fov = 64f; }
        private void Orbits() { for (int i = 0; i < SEVEN; i++) { Plate(i, 0f, 0f); Globe(i, Round(i), Size(i)); } if (t > _hummed + 1.7f) { _hummed = t; song.transform.position = R(0f, 2.8f, 0f); song.PlayOneShot(hum, 1f); } if (Mathf.Repeat(t * 13f, 1f) < 0.3f) { sparks.transform.position = globes[Mathf.FloorToInt(t * 13f) % SEVEN].position; sparks.Emit(1); } }

        private void Arrives()
        {
            if (Cue(0, t > 0.08f)) Go(opens, R(0f, 1.5f, 0f), 1f);
            if (Cue(1, t > 1.10f)) Go(clap, home - ahead * 3f + Vector3.up * 1.5f, 1f);
            House(0.80f); while (_note < SEVEN && t > 2.30f + 0.19f * _note) { Go(notes[_note], plates[_note].position, 1f); sparks.transform.position = plates[_note].position; sparks.Emit(3); _note++; }
            for (int i = 0; i < SEVEN; i++) { float u = Mathf.Clamp01((t - 1.98f - 0.19f * i) / 0.32f); if (u < 1f) { Plate(i, 0f, u > 0f ? 0.5f + 0.5f * u : 0f); Vector3 a = R(0f, 1.35f, -0.2f), b = poles[i].TransformPoint(_rest[i]); plates[i].position = Vector3.Lerp(a, b, u) + Vector3.up * (0.55f * 4f * u * (1f - u)); } else { plates[i].localPosition = _rest[i]; Plate(i, 0.25f * Mathf.Exp(-4f * (t - 2.30f - 0.19f * i)), 1f); } }
            if (t < 2.0f) Panda("Bow", (t - 0.85f) / 1.05f, R(0f, FLOOR, 0.55f - 1.05f * Ez(1.72f, 2.0f, t)), ahead); else Panda("Toss", Mathf.Repeat((t - 1.95f) / 0.38f, 1f), R(0f, FLOOR, -0.50f), ahead);
            if (t < 0.85f) { float e = Ez(0f, 0.85f, t); eye = R(0.6f - 0.3f * e, 2.0f, 5.9f - 0.7f * e); look = R(0f, 1.55f, 0f); fov = 60f; } else if (t < 1.85f) { float e = Ez(0.85f, 1.85f, t); eye = R(0.45f - 0.1f * e, 1.45f, 3.15f - 0.2f * e); look = R(0f, 1.10f, 0.4f); fov = 52f; } else { float e = Ez(1.85f, ARRIVES, t); eye = R(-0.3f + 0.3f * e, 1.70f, 4.25f + 0.1f * e); look = R(0f, 1.62f, 0f); fov = 62f; }
        }

        private void Spins(float s)
        {
            if (_n < 2) _n = 2; House(0.80f);
            if (Cue(2, true)) { song.transform.position = R(0f, 1.5f, 0f); song.PlayOneShot(busy, 1f); }
            if (Cue(3, s > 0.62f)) Go(wobble, plates[5].position, 1f);
            if (Cue(4, s > 1.62f)) Go(wobble, plates[6].position, 1f);
            if (Cue(5, s > 3.35f)) { song.transform.position = R(0f, 2.6f, 0f); song.PlayOneShot(floats, 1f); _hummed = t; }
            if (s < 2.55f)
            {
                // Where he is, and where he's got to be.
                int j = 0; while (j < 4 && s > _when[j]) j++; float x1 = (_call[j] - 3) * 0.61f, x0 = j == 0 ? 0f : (_call[j - 1] - 3) * 0.61f, t0 = j == 0 ? 0f : _when[j - 1] + 0.12f, u = Ez(t0, _when[j] - 0.04f, s), x = Mathf.Lerp(x0, x1, u); bool runs = u > 0.03f && u < 0.97f && s > t0; float way = x1 > x0 ? 1f : -1f;
                if (runs) Panda("Run", Mathf.Repeat(t / 0.30f, 1f), R(x, FLOOR, -0.50f), ahead * 0.35f + _x * way); else Panda("Twirl", s < t0 && j > 0 ? 0.3f + (s - _when[j - 1]) / 0.12f * 0.6f : 0.3f, R(x, FLOOR, -0.50f), ahead);
                for (int i = 0; i < SEVEN; i++) { float shy = 0.08f, due = -1f; for (int k = 0; k < 5; k++) if (_call[k] == i) due = _when[k]; if (due > 0f) shy = s < due ? 0.08f + 0.95f * Ez(due - 1.1f, due, s) : 0.05f + 0.95f * Mathf.Exp(-14f * (s - due)); Plate(i, shy, 1f); Globe(i, home, 0f); if (due > 0f && s >= due && s < due + 0.05f && _note < SEVEN + 5 && _note - SEVEN == j - 1) { Go(notes[i], plates[i].position, 0.8f); _note++; } }
                if (s < 1.56f) { float e = Ez(0f, 1.6f, s); eye = R(0.25f * x, 1.68f, 4.0f - 0.25f * e); look = R(0.30f * x, 1.55f, 0f); fov = 62f; } else { float e = Ez(1.56f, 2.55f, s); eye = R(-0.45f + 0.45f * e, 3.85f, 1.75f - 0.15f * e); look = R(0f, 1.55f, -0.15f); fov = 66f; } return;
            }
            Panda("Conduct", Mathf.Repeat((s - 2.55f) / 1.8f, 1f), R(0f, FLOOR, -0.50f), ahead);
            while (_pops < SEVEN && s > 2.62f + 0.11f * _pops) { Go(pop, plates[_pops].position, 0.8f); puffs.transform.position = plates[_pops].position; puffs.Emit(4); _pops++; }
            for (int i = 0; i < SEVEN; i++) { float u = s - 2.62f - 0.11f * i, lift = Ez(3.35f + 0.05f * i, 4.35f + 0.05f * i, s); Plate(i, 0.05f, 1f - Ez(-0.02f, 0.06f, u)); Vector3 a = R((i - 3) * 0.61f, FLOOR, 0f); a = poles[i].TransformPoint(_rest[i]) + Vector3.up * 0.16f; Globe(i, Vector3.Lerp(a, Round(i), lift) + Vector3.up * (0.5f * lift * (1f - lift)), Size(i) * Up(u / 0.35f) * (u > 0f ? 1f : 0f)); }
            if (s < 3.55f) { float e = Ez(2.55f, 3.55f, s); eye = R(-1.75f + 0.6f * e, 1.35f - 0.1f * e, 2.75f); look = R(0.10f, 2.02f, 0f); fov = 60f; } else Under(Ez(3.55f, 5f, s));
        }

        private void Lines(float s)
        {
            if (_n < 6) _n = 6; House(0.86f); for (int i = 0; i < SEVEN; i++) Plate(i, 0f, 0f);
            while (_line < SEVEN && s > 0.14f + 0.14f * _line) { Go(lines[_line], home + _to * 3f + Vector3.up * 3f, 1f); _line++; }
            if (Cue(6, s > 1.16f)) { Go(flash, home + _to * 3f + Vector3.up * 3f, 1f); }
            if (Cue(7, s > 1.70f)) { Go(fall, _mid + Vector3.up * 4f, 1f); stars.transform.position = panda.position + Vector3.up * 0.5f; stars.Emit(10); }
            if (s < 1.42f)
            {
                // From where we're standing, they're all in the same place.
                Vector3 e = home + _to * 2.95f + Vector3.up * 1.70f, d = (_to * 0.90f + Vector3.up * 0.435f).normalized, up = Vector3.Cross(d, _side); Quaternion face = Quaternion.LookRotation(d, Vector3.up); for (int i = 0; i < SEVEN; i++) { float g = 3.2f + 1.5f * i, r = (0.046f + 0.027f * i) * g, a = 1f - Ez(-0.35f + 0.14f * i, 0.16f + 0.14f * i, s), way = i % 2 == 0 ? 1f : -1f; Globe(i, e + d * g + _side * (way * a * (0.55f * g + r)) + up * (0.22f * a * g * (i % 3 - 1)), r * 2f); }
                float sun = Up((s - 1.16f) / 0.26f) * (s > 1.16f ? 1f : 0f); corona.gameObject.SetActive(sun > 0.02f); corona.SetPositionAndRotation(e + d * 16f, face); corona.localScale = Vector3.one * (16f * 0.52f * Mathf.Max(0.01f, sun)); rays.localRotation = Quaternion.Euler(0f, 0f, 40f * s); Panda("Conduct", Mathf.Repeat(s / 1.8f, 1f), R(0f, FLOOR, -0.50f), ahead);
                eye = e; look = e + d * 5f; fov = 44f - 5f * Ez(0.2f, 1.2f, s); return;
            }
            corona.gameObject.SetActive(false); Panda("Down", (s - 1.24f) / 1.1f, R(0f, FLOOR, 0.62f), _to);
            if (s < 1.86f) { for (int i = 0; i < SEVEN; i++) Globe(i, home, 0f); float j = s > 1.71f ? 0.05f * Mathf.Exp(-9f * (s - 1.71f)) * Mathf.Sin(s * 80f) : 0f; eye = home + _to * 3.05f + _side * 0.45f + Vector3.up * (1.15f + j); look = home + _to * 0.6f + Vector3.up * 1.20f; fov = 50f; return; }
            for (int i = 0; i < SEVEN; i++) Globe(i, Falls(i, (s - ATTACKS)), 0.95f + 0.05f * i);
            if (Mathf.Repeat(t * 41f, 1f) < 0.8f) { int k = Mathf.FloorToInt(t * 41f) % SEVEN; trails.transform.position = globes[k].position + Vector3.up * 0.4f; trails.Emit(2); }
            Front(Ez(1.86f, ATTACKS, s) * 0.5f, 0.012f * Mathf.Sin(s * 90f) * Ez(2.4f, 3.3f, s), 1f - Ez(2.6f, 3.25f, s));
        }

        // Where the i-th of them comes down; the first few on somebody, the rest between; and where it's got to, after (before: less than nothing) it was due.
        private Vector3 Lands_(int i) { if (i < _many) return marks[i] + Vector3.up * (1.45f * girth); return _mid + _side * ((_wide * 0.6f + 1.0f) * Mathf.Sin(i * 2.7f)) + _to * (1.35f * Mathf.Cos(i * 1.9f)) + Vector3.up * 0.4f; }
        private float Late(int i) { return i < _many ? 0f : 0.09f + 0.10f * (i - _many); }
        private Vector3 Falls(int i, float after) { float u = Mathf.Max(0f, Late(i) - after); return Lands_(i) + (Vector3.up * 1f - _to * 0.30f + _side * (0.10f * (i % 3 - 1))) * (5.2f * u + 1.3f * u * u); }

        private void Front(float e, float jolt, float high) { roll = jolt * 14f; float d = Mathf.Min(4.0f + 0.9f * girth + 0.8f * _wide, Mathf.Max(3f, _far - 3.0f)); eye = _mid - _to * (d - 0.3f * e) + _side * (1.1f - 0.4f * e) + Vector3.up * (1.0f + 0.35f * girth + jolt); look = _mid + Vector3.up * (1.0f * girth + 3.4f * high); fov = Mathf.Clamp(2f * Mathf.Rad2Deg * Mathf.Atan((_wide + 1.6f) / d) * 0.66f, 60f, 80f); }

        private void Lands(float s)
        {
            if (_n < 8) _n = 8; House(0.80f - 0.45f * Ez(0f, 0.06f, s) * (1f - Ez(0.9f, 1.8f, s))); Panda("Down", 0.9f, R(0f, FLOOR, 0.62f), _to);
            if (Cue(8, true)) { Go(crash, _mid + Vector3.up, 1f); for (int i = 0; i < _many; i++) Bursts(i, 16); }
            while (_thuds < SEVEN - _many && s > Late(_many + _thuds)) { Go(thud, Lands_(_many + _thuds), 0.9f); Bursts(_many + _thuds, 9); _thuds++; }
            for (int i = 0; i < SEVEN; i++) { float a = s - Late(i); Globe(i, Falls(i, s), a < 0f ? 0.95f + 0.05f * i : (0.95f + 0.05f * i) * (1.35f - 0.35f * Ez(0f, 0.05f, a)) * (1f - Ez(0.03f, 0.22f, a))); }
            float j = 0.15f * Mathf.Exp(-4f * s) * Mathf.Sin(s * 57f); Front(0.5f + 0.5f * Ez(0f, LANDS, s), j, 0f);
        }
        private void Bursts(int i, int n) { Vector3 p = Lands_(i); stars.transform.position = p; stars.Emit(n); rings.transform.position = p; rings.Emit(2); dust.transform.position = new Vector3(p.x, home.y + 0.25f, p.z); dust.Emit(4); trails.transform.position = p; trails.Emit(6); }

        private void Sups(float s)
        {
            roll = 0f; if (_n < 9) _n = 9; House(0.80f - 0.25f * Ez(1.6f, 2.4f, s)); for (int i = 0; i < SEVEN; i++) { Plate(i, 0f, 0f); Globe(i, home, 0f); }
            if (Cue(9, true)) Go(whirr, R(0.2f, 2.5f, 0.4f), 1f);
            if (Cue(10, s > 0.62f)) { Go(caught, finger.position, 1f); sparks.transform.position = finger.position; sparks.Emit(6); }
            if (Cue(11, s > 2.64f)) Go(munch, panda.position + Vector3.up * 0.7f, 1f);
            if (Cue(12, s > 3.62f)) Go(munch, panda.position + Vector3.up * 0.7f, 1f);
            if (Cue(13, s > 4.02f)) Go(mm, panda.position + Vector3.up * 0.7f, 1f);
            if (s < 1.88f)
            {
                Panda("Catch", (s - 0.06f) / 1.65f, R(0f, FLOOR, 0.35f), ahead); float u = Mathf.Clamp01(s / 0.62f); Vector3 p = finger.position + Vector3.up * 0.10f; dish.gameObject.SetActive(true); dish.SetPositionAndRotation(u < 1f ? Vector3.Lerp(R(0.9f, 5.2f, 1.2f), p, u * u) : p, Quaternion.Euler(17f * Mathf.Sin(t * 8f), 0f, 17f * Mathf.Cos(t * 8f)) * Quaternion.Euler(0f, t * 800f, 0f)); dish.localScale = Vector3.one * 1.25f;
                float e = Ez(0f, 1.8f, s); eye = R(-0.55f + 0.2f * e, 1.35f, 3.20f - 0.25f * e); look = R(0.10f, 1.62f - 0.10f * e, 0.35f); fov = 56f;
            }
            else { dish.gameObject.SetActive(false); Panda("Eat", (s - 1.88f) / 2.4f, R(0f, FLOOR, 0.62f), ahead); float e = Ez(1.88f, GOES, s); eye = R(0.42f - 0.2f * e, 1.10f, 2.65f - 0.35f * e); look = R(0f, 0.86f, 0.62f); fov = 48f; }
        }

        // A minion's: one each, and no act.
        private void Quick()
        {
            float after = t - tHit; if (Cue(0, true)) Go(fall, _mid + Vector3.up * 3f, 0.4f); for (int i = 0; i < _many; i++) { Globe(i, Falls(i, after), after < 0f ? 0.5f : 0.5f * (1f - Ez(0f, 0.2f, after))); if (after < 0f && Mathf.Repeat(t * 17f + i * 0.3f, 1f) < 0.4f) { trails.transform.position = globes[i].position; trails.Emit(1); } }
            if (Cue(1, after >= 0f)) { Go(thud, _mid, 0.6f); for (int i = 0; i < _many; i++) { stars.transform.position = Lands_(i); stars.Emit(6); rings.transform.position = Lands_(i); rings.Emit(1); } }
        }
    }
}
