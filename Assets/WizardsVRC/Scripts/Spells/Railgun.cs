using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Railgun: it's a gun, and it's on rails (Tools/blender/spells/railgun.py, Editor/Spells/RailgunBuilder.cs).
    ///   arrival   Little Wheeling, a halt. The signal drops; in it comes: a wagon, a gun, a hamster with a flag, a hamster in a wheel. The gun comes round
    ///   display   a sunflower seed, on a string. He's never run like it. The reading goes up; past eight thousand; the glass can't take it
    ///   attack    in goes the seed. The bell, the whistle, and paws over ears
    ///   result    a hole in the air. And (it was a seed) a sunflower
    ///   exit      he's stopped; the wheel hasn't. Round he goes. There was another seed all along, in somebody's cheek
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class Railgun : UdonSharpBehaviour
    {
        public const int CARD = 306, COILS = 6, ARCS = 3, SHOCKS = 3;
        public const float ARRIVES = 3.5f, ATTACKS = 2.3f, LANDS = 2.5f, GOES = 4.2f, QUICK = 0.8f, RAIL = 0.20f, DECK = 0.812f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform halt, signal, arm, gun, turret, recoil, wheel, lever, crack, chief, brow, paw, runner, nose, seed, rod, beam, flower, petals;
        public Transform[] axles, drums, hots, arcs, shocks;
        public Animator orders, runs;
        public ParticleSystem steam, zaps, bangs, dust, stars, dizzy, glass, leaves, hearts;
        public AudioSource fx, voice, hum;
        public AudioClip clunk, rumble, toot, squeal, motor, trot, run, sprint, ooh, whine, tally, cracks, gasp, load, chunk, rise, blast, boom, pop, flail, flop, give, munch;

        private Vector3 _x, _to, _side, _aim;
        private float _far, _w, _spin, _yaw;
        private int _n;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, Vector3 p, float v) { if (c == null) return; voice.transform.position = p; voice.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _aim = marks[0] + Vector3.up * girth; Vector3 from = R(1.25f, 0f, 0f); _to = marks[0] - from; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _yaw = Vector3.SignedAngle(ahead, _to, Vector3.up);
            _n = 0; _spin = 0f; roll = 0f; orders.speed = 0f; runs.speed = 0f; hum.Stop(); halt.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); signal.SetPositionAndRotation(R(2.62f, 0.05f, -0.82f), Quaternion.LookRotation(ahead)); halt.gameObject.SetActive(!small); signal.gameObject.SetActive(!small); gun.gameObject.SetActive(!small); chief.gameObject.SetActive(false); runner.gameObject.SetActive(false); seed.gameObject.SetActive(false); rod.gameObject.SetActive(false); beam.gameObject.SetActive(false); flower.gameObject.SetActive(false); for (int i = 0; i < SHOCKS; i++) shocks[i].gameObject.SetActive(false); lever.localRotation = Quaternion.identity; Cracked(0f); world.SetActive(true);
        }

        public void Shut() { hum.Stop(); world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        private void Stop() { float s = Mathf.Max(0.01f, Up(t / 0.7f) * Off()); halt.localScale = Vector3.one * s; signal.localScale = Vector3.one * s; }
        private void Arm(float down) { arm.localRotation = Quaternion.Euler(0f, 0f, -48f * down); }
        private void Cracked(float s) { crack.localScale = Vector3.one * Mathf.Max(0.001f, s); }

        // The wagon: how far along (x), how it's rocking, which way the gun's turned, how far it's kicked back.
        private void Wagon(float x, float rock, float turn, float kick)
        {
            _w = x; float s = Ez(0.60f, 0.85f, t) * Off(); gun.gameObject.SetActive(s > 0.02f); gun.SetPositionAndRotation(R(x, RAIL, 0f), Quaternion.LookRotation(ahead) * Quaternion.Euler(rock, 0f, 0f)); gun.localScale = Vector3.one * Mathf.Max(0.01f, s); for (int i = 0; i < axles.Length; i++) axles[i].localRotation = Quaternion.Euler(0f, 0f, -x / 0.215f * Mathf.Rad2Deg);
            turret.localRotation = Quaternion.Euler(0f, turn, 0f); recoil.localPosition = new Vector3(0f, 0.56f, -kick);
        }

        private Vector3 On(float x, float y, float z) { return R(_w + x, y, z); }
        private void Chief(string c, float k, float x, float z, Vector3 face) { float s = Ez(0.62f, 0.9f, t) * Off(); chief.gameObject.SetActive(s > 0.02f); chief.SetPositionAndRotation(On(x, DECK, z), Quaternion.LookRotation(face)); chief.localScale = Vector3.one * Mathf.Max(0.01f, s); orders.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        // Him in the wheel, going at so many turns a second; bend: leaning, his own way.
        private void Runs(string c, float k, float speed) { float s = Ez(0.62f, 0.9f, t) * Off(); _spin += speed * Time.deltaTime; wheel.localRotation = Quaternion.Euler(0f, 0f, 360f * _spin); runner.gameObject.SetActive(s > 0.02f); runner.SetPositionAndRotation(On(-1.25f + 0.10f * Mathf.Clamp01(speed), RAIL + 0.675f, 0f), Quaternion.LookRotation(_x)); runner.localScale = Vector3.one * Mathf.Max(0.01f, s); runs.Play(c, 0, Mathf.Repeat(k, 1f) * 0.999f); }
        private void Reads(float v) { v = Mathf.Clamp(v, 0f, 9999f); float d = 1000f; for (int i = 0; i < drums.Length; i++) { float q = v / d, whole = Mathf.Floor(q), part = Mathf.Clamp01((q - whole) * d - (d - 1f)); drums[i].localRotation = Quaternion.Euler(-36f * (i == drums.Length - 1 ? q : whole + part), 0f, 0f); d *= 0.1f; } }
        private void Lit(int n, float wild) { for (int i = 0; i < COILS; i++) hots[i].localScale = Vector3.one * (i < n ? 1f + 0.10f * Mathf.Sin(t * 40f + i * 2f) : 0.001f); int a = Mathf.FloorToInt(t * 21f) % ARCS; for (int i = 0; i < ARCS; i++) arcs[i].localScale = Vector3.one * (wild > 0f && i == a && Mathf.Repeat(t * 7.3f, 1f) < wild ? 1f : 0.001f); }
        private void Hung(float s, float swing) { rod.gameObject.SetActive(s > 0.02f); rod.SetPositionAndRotation(On(-0.60f, RAIL + 1.08f, 0.40f), Quaternion.LookRotation(ahead)); rod.localScale = new Vector3(0.62f, 0.72f, 1f) * Mathf.Max(0.01f, s); }
        private void Seed(Vector3 p, Quaternion q, float s) { seed.gameObject.SetActive(s > 0.02f); seed.SetPositionAndRotation(p, q); seed.localScale = Vector3.one * Mathf.Max(0.01f, s); }
        private void Dangles(float s) { Seed(On(-0.60f - 0.62f * 0.62f, RAIL + 1.08f + 0.31f * 0.72f - 0.07f, 0.40f), Quaternion.LookRotation(Vector3.up) * Quaternion.Euler(0f, 0f, 40f * Mathf.Sin(t * 3f)), s); }

        public void Play()
        {
            if (small) { Quick(); return; }
            Stop();
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) Over(t - tShow);
            else if (t < tHit) Fires(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.42f)) Go(clunk, arm.position, 1f);
            if (Cue(1, t > 0.62f)) { Go(rumble, R(-3f, 0.5f, 0f), 1f); steam.transform.position = R(-3.4f, 0.5f, 0.2f); steam.Emit(12); }
            if (Cue(2, t > 1.02f)) Go(toot, R(-1.5f, 1.5f, 0f), 1f);
            if (Cue(3, t > 1.72f)) { Go(squeal, R(0f, 0.3f, 0.5f), 1f); }
            if (Cue(4, t > 2.42f)) Go(motor, turret.position, 1f);
            float u = Mathf.Clamp01((t - 0.62f) / 1.68f), x = -3.9f * (1f - u) * (1f - u) * (1f + 0.4f * u); if (t > 2.30f) x = 0.05f * Mathf.Exp(-6f * (t - 2.30f)) * Mathf.Sin((t - 2.30f) * 22f); float turn = Mathf.LerpUnclamped(90f, _yaw, Up((t - 2.44f) / 0.95f) * Ez(2.44f, 2.75f, t));
            Arm(Mathf.Clamp01(Up((t - 0.36f) / 0.3f))); Wagon(x, 0f, turn, 0f); if (t < 2.35f) Chief("Ride", Mathf.Repeat(t / 0.8f, 1f), -0.02f, -0.29f, Vector3.Slerp(_x * 0.5f + ahead, ahead, Ez(1.8f, 2.3f, t))); else Chief("Stand", (t - 2.35f) / 1.6f, -0.02f, -0.29f, ahead); float v = 0.9f * (1f - u) + 0.001f; Runs("Trot", t / Mathf.Lerp(0.42f, 0.9f, u) * (u < 1f ? 1f : 0f), u < 1f ? v : 0f); Reads(0f); Lit(0, 0f);
            if (u > 0.55f && u < 1f && Mathf.Repeat(t * 27f, 1f) < 0.55f) { zaps.transform.position = R(x + (Mathf.Repeat(t * 9f, 1f) < 0.5f ? 1.55f : -0.85f), RAIL + 0.03f, 0.38f); zaps.Emit(1); }
            if (t < 1.10f) { float e = Ez(0f, 1.10f, t); eye = R(1.5f - 0.4f * e, 1.75f, 5.0f - 0.3f * e); look = R(-0.5f, 1.05f, -0.6f); fov = 58f; } else if (t < 2.35f) { float e = Ez(1.10f, 2.35f, t); eye = R(0.7f - 0.6f * e, 1.40f, 4.1f - 0.3f * e); look = R(x * 0.55f - 0.1f, 1.10f, 0f); fov = 54f; } else { float e = Ez(2.35f, ARRIVES, t); eye = R(-0.75f - 0.1f * e, 1.75f, 3.75f - 0.2f * e); look = R(0.20f, 1.12f, 0.3f); fov = 54f; }
        }

        private void Shows(float s)
        {
            if (_n < 5) _n = 5;
            if (Cue(5, s > 0.78f)) Go(load, On(-0.66f, 1.2f, 0.3f), 0.5f);
            if (Cue(6, s > 0.92f)) { Say(ooh, nose.position, 1f); hearts.transform.position = nose.position + Vector3.up * 0.34f; hearts.Emit(3); }
            if (Cue(7, s > 1.28f)) { Go(run, wheel.position, 1f); hum.clip = whine; hum.transform.position = turret.position; hum.Play(); }
            if (Cue(8, s > 1.75f)) Go(tally, On(0f, 1.0f, 0.5f), 1f);
            if (Cue(9, s > 2.20f)) Go(sprint, wheel.position, 1f);
            if (Cue(10, s > 3.15f)) Go(sprint, wheel.position, 1f);
            if (s > 1.25f) { Over(s); return; }
            Arm(1f); Wagon(0f, 0f, _yaw, 0f); Reads(0f); Lit(0, 0f); Chief("Rod", s / 1.2f, -0.02f - 0.16f * Ez(0f, 0.35f, s) * (1f - Ez(0.85f, 1.15f, s)), -0.28f, ahead); bool set = s > 0.80f; if (s < 0.18f) { rod.gameObject.SetActive(false); seed.gameObject.SetActive(false); } else { float k = Ez(0.55f, 0.80f, s); Hung(Ez(0.18f, 0.30f, s), 0f); Vector3 held = rod.position; if (!set) rod.position = Vector3.Lerp(paw.position + Vector3.up * 0.04f, held, k); Dangles(Ez(0.18f, 0.30f, s)); if (!set) seed.position += rod.position - held; }
            Runs(s > 0.90f ? "Run" : "Trot", s > 0.90f ? s / 0.5f : 0.02f, s > 0.90f ? 0.5f * Ez(0.9f, 1.25f, s) : 0f); { float e = Ez(0f, 1.25f, s); eye = R(-0.72f + 0.05f * e, 1.62f, 2.30f - 0.2f * e); look = R(-0.72f, 1.36f, 0f); fov = 52f; }
        }

        // From when he starts to run: and it goes on, for as long as it's let.
        private void Over(float s)
        {
            float g = Ez(1.25f, 3.0f, s), v = s < 3.30f ? 8999f * Mathf.Pow(Mathf.Clamp01((s - 1.25f) / 2.05f), 3.2f) : 9001f + (s > 3.75f ? 420f * (0.5f + 0.5f * Mathf.Sin(s * 2.3f)) + 60f * Mathf.Sin(s * 31f) : 0f); bool over = s >= 3.30f; if (over && _n < 11) _n = 11;
            if (Cue(11, s > 3.32f)) { Go(cracks, On(0f, 1.0f, 0.55f), 1f); glass.transform.position = On(0f, 1.02f, 0.58f); glass.Emit(12); }
            if (Cue(12, s > 3.55f)) Say(gasp, brow.position, 1f);
            Arm(1f); Wagon(0.012f * g * Mathf.Sin(t * 61f), 0.5f * g * Mathf.Sin(t * 47f), _yaw, 0f); Reads(v); Lit(Mathf.FloorToInt(Mathf.Clamp01((s - 1.6f) / 1.7f) * COILS), g * 0.75f); Cracked(over ? 1f : 0f); Hung(1f, 0f); Dangles(1f);
            if (s < 2.1f) Runs("Run", t / Mathf.Lerp(0.34f, 0.24f, g), 1.0f + 1.2f * g); else Runs("Sprint", t / 0.20f, 2.3f);
            if (s < 1.6f) Chief("Rod", 1f, -0.02f, -0.28f, ahead); else if (s < 3.38f) Chief("Look", Mathf.Repeat(s / 1.2f, 1f), -0.02f, -0.29f, ahead); else Chief("Shock", (s - 3.38f) / 1.0f, -0.02f, -0.29f, ahead);
            if (Mathf.Repeat(t * 31f, 1f) < 0.55f * g) { zaps.transform.position = recoil.position + recoil.forward * (0.3f + 1.6f * Mathf.Repeat(t * 5.7f, 1f)) + Vector3.up * 0.1f; zaps.Emit(1); } if (s > 2.1f && Mathf.Repeat(t * 11f, 1f) < 0.3f) { dust.transform.position = On(-1.45f, RAIL + 0.72f, 0.1f); dust.Emit(1); }
            if (s < 1.95f) { float e = Ez(1.25f, 1.95f, s); eye = R(-0.67f - 0.1f * e, 1.62f, 2.10f + 0.1f * e); look = R(-0.72f - 0.1f * e, 1.36f, 0f); fov = 52f; } else if (s < 3.42f) { float e = Ez(1.95f, 3.42f, s); eye = R(-0.10f + 0.05f * e, 1.34f, 2.05f - 0.35f * e); look = R(-0.08f, 1.22f, 0.2f); fov = 50f - 4f * e; } else { float e = Ez(3.42f, 5.2f, s); eye = R(-0.55f - 0.1f * e, 1.62f, 3.05f + 0.35f * e); look = R(0.02f, 1.20f, 0.1f); fov = 52f; }
        }

        private Vector3 Muzzle() { return recoil.position + recoil.forward * 2.16f; }

        private void Fires(float s)
        {
            if (_n < 13) _n = 13; Arm(1f); Reads(9001f + 60f * Mathf.Sin(s * 31f)); Cracked(1f); Hung(1f - Ez(0.12f, 0.24f, s), 0f); Runs("Sprint", t / 0.20f, 2.3f);
            if (Cue(13, s > 0.05f)) Go(ooh, nose.position, 0.6f);
            if (Cue(14, s > 0.42f)) Go(load, recoil.position, 1f);
            if (Cue(15, s > 0.92f)) { Go(chunk, lever.position, 1f); Go(rise, recoil.position, 1f); }
            if (Cue(16, s > 1.02f)) Say(toot, brow.position, 0.7f);
            if (Cue(17, s > 2.18f)) { hum.Stop(); Go(blast, Muzzle(), 1f); bangs.transform.SetPositionAndRotation(Muzzle(), Quaternion.LookRotation(_to)); bangs.Emit(16); dust.transform.position = R(1.25f, 0.4f, 1.0f); dust.Emit(10); }
            float hot = Ez(0.95f, 2.1f, s); bool off = s > 2.18f; float kick = off ? 0.34f * Mathf.Exp(-5f * (s - 2.18f)) : -0.0f + 0.10f * hot; Wagon(0.016f * (1f + hot) * Mathf.Sin(t * 61f), 0.7f * (1f + hot) * Mathf.Sin(t * 47f), _yaw, kick); if (s > 0.95f && s < 2.18f) { int c = Mathf.FloorToInt(Mathf.Repeat((s - 0.95f) * (2.2f + 3f * hot), 1f) * (COILS + 1)); Lit(c, 1f); } else Lit(off ? 0 : COILS, off ? 0f : 0.8f);
            Vector3 breech = recoil.position - recoil.forward * 0.62f; Vector3 face = _x; if (s < 0.52f) { float k = s / 0.52f; Vector3 p0 = On(-0.98f, RAIL + 1.23f, 0.40f), p1 = paw.position + chief.forward * 0.05f; Chief("Load", 0.05f + 0.8f * k, -0.02f + 0.66f * Ez(0.16f, 0.40f, s), -0.28f - 0.14f * Ez(0.16f, 0.40f, s), Vector3.Slerp(ahead, face, Ez(0.05f, 0.25f, s))); Seed(s < 0.40f ? Vector3.Lerp(p0, p1, Ez(0.08f, 0.20f, s)) : Vector3.Lerp(p1, breech, Ez(0.40f, 0.50f, s)), Quaternion.LookRotation(face), 1f - Ez(0.48f, 0.52f, s)); } else { seed.gameObject.SetActive(false); if (s < 0.70f) Chief("Load", 0.85f + 0.15f * (s - 0.52f) / 0.18f, 0.64f, -0.42f, face); else if (s < 1.30f) Chief("Pull", (s - 0.66f) / 0.60f, Mathf.Lerp(0.64f, 0.72f, Ez(0.66f, 0.82f, s)) - 0.22f * Ez(0.82f, 0.9f, s) * 0f, Mathf.Lerp(-0.42f, -0.10f, Ez(0.66f, 0.82f, s)), Vector3.Slerp(face, ahead, Ez(0.66f, 0.82f, s))); else Chief("Brace", Mathf.Repeat(s / 0.5f, 1f), 0.06f, -0.29f, ahead); }
            lever.localRotation = Quaternion.Euler(52f * Ez(0.86f, 0.98f, s), 0f, 0f); if (s > 2.18f) Shot(s - 2.18f);
            if (s < 0.72f) { float e = Ez(0f, 0.72f, s); eye = R(-0.05f + 0.35f * e, 1.62f, 2.55f - 0.15f * e); look = R(0.10f + 0.45f * e, 1.24f, 0f); fov = 52f; } else if (s < 1.28f) { eye = R(-0.45f, 1.60f, 2.45f); look = R(0.42f, 1.25f, 0.1f); fov = 52f; } else if (s < 1.80f) { float e = Ez(1.28f, 1.80f, s); eye = recoil.position - _to * (0.86f - 0.1f * e) + _side * (0.52f - 0.08f * e) + Vector3.up * (0.60f - 0.06f * e); look = _aim; fov = 54f - 6f * e; } else if (s < 2.16f) { eye = R(-0.32f, 1.50f, 1.75f); look = R(-0.10f, 1.34f, 0f); fov = 50f; } else Front(0f, 0.05f * Mathf.Sin(s * 90f));
        }

        // What's left hanging in the air. a: since it went.
        private void Shot(float a)
        {
            Vector3 m = Muzzle(), d = _aim - m; float n = d.magnitude, thin = Mathf.Clamp01(1f - (a - 0.12f) / 0.5f), g = 1.7f * girth * thin * (1f + 0.25f * Mathf.Sin(a * 90f)); beam.gameObject.SetActive(thin > 0.02f); beam.SetPositionAndRotation(m, Quaternion.LookRotation(d) * Quaternion.Euler(0f, 0f, a * 900f)); beam.localScale = new Vector3(g, g, n * Mathf.Clamp01(a / 0.05f));
            for (int i = 0; i < SHOCKS; i++) { float k = (a - 0.02f - 0.035f * i) / 0.55f; shocks[i].gameObject.SetActive(k > 0f && k < 1f); if (k <= 0f || k >= 1f) continue; shocks[i].SetPositionAndRotation(m + d * (0.60f + 0.15f * i), Quaternion.LookRotation(d) * Quaternion.Euler(0f, 0f, 60f * k + 30f * i)); float r = (0.5f + (0.8f + 0.5f * i) * (1f - (1f - k) * (1f - k))) * girth; shocks[i].localScale = new Vector3(r, r, r * (1f - 0.7f * k)) * (k > 0.7f ? 1f - 0.9f * Ez(0.7f, 1f, k) : 1f); }
        }

        private void Front(float e, float jolt) { roll = jolt * 13f; eye = marks[0] - _to * (3.5f + 0.95f * girth - 0.3f * e) + _side * (1.9f - 0.6f * e) + Vector3.up * (0.95f + 0.40f * girth + jolt); look = marks[0] + Vector3.up * (1.02f * girth); fov = 57f; }

        private void Lands(float s)
        {
            if (_n < 18) { _n = 18; hum.Stop(); } Vector3 at = marks[0] - _to * (0.92f * girth) - _side * (0.80f * girth); Shot(s + 0.12f); Arm(1f); Lit(0, 0f); Wagon(0f, -3.5f * Mathf.Exp(-4f * s) * Mathf.Cos(s * 16f), _yaw, 0.34f * Mathf.Exp(-5f * (s + 0.12f))); Chief("Brace", Mathf.Repeat(s / 0.5f, 1f), 0.06f, -0.29f, ahead); Runs("Sprint", t / 0.20f, 2.3f); Reads(9001f); Cracked(1f);
            if (Cue(18, true)) { Go(boom, _aim, 1f); bangs.transform.SetPositionAndRotation(_aim - _to * 0.5f * girth, Quaternion.LookRotation(-_to)); bangs.Emit(20); zaps.transform.position = _aim; zaps.Emit(26); dust.transform.position = marks[0] + Vector3.up * 0.3f; dust.Emit(16); }
            if (Cue(19, s > 1.18f)) { Go(pop, at, 1f); leaves.transform.position = at + Vector3.up * 0.1f; leaves.Emit(9); }
            if (Cue(20, s > 1.62f)) { stars.transform.position = petals.position + Vector3.up * 0.1f; stars.Emit(7); }
            if (s < 1.0f && Mathf.Repeat(t * 19f, 1f) < 0.6f) { zaps.transform.position = _aim + Vector3.up * (0.7f * girth * Mathf.Sin(t * 31f)) + _side * (0.5f * girth * Mathf.Sin(t * 23f)); zaps.Emit(1); }
            float f = Up((s - 1.18f) / 0.7f) * (1f - Ez(LANDS - 0.02f, LANDS, s)); flower.gameObject.SetActive(s > 1.18f && f > 0.01f); flower.SetPositionAndRotation(at, Quaternion.LookRotation(eye - at - Vector3.up * (eye.y - at.y)) * Quaternion.Euler(0f, 0f, 5f * Mathf.Sin(s * 7f))); flower.localScale = new Vector3(Mathf.Min(1f, f), f, Mathf.Min(1f, f)) * (0.55f + 0.45f * girth); petals.localRotation = Quaternion.Euler(8f * Mathf.Sin(s * 9f), 0f, 12f * Mathf.Sin(s * 6f));
            Front(Ez(0f, LANDS, s), 0.15f * Mathf.Exp(-5f * s) * Mathf.Sin(s * 63f));
        }

        private void Leaves(float s)
        {
            roll = 0f; if (_n < 21) _n = 21; beam.gameObject.SetActive(false); flower.gameObject.SetActive(false); for (int i = 0; i < SHOCKS; i++) shocks[i].gameObject.SetActive(false); Lit(0, 0f); Wagon(0f, 0f, _yaw, 0f); lever.localRotation = Quaternion.Euler(52f, 0f, 0f); Reads(9001f * (1f - Ez(0.2f, 1.7f, s))); Arm(1f - Ez(3.3f, 3.55f, s));
            if (Cue(21, s > 0.46f)) Go(flail, wheel.position, 1f);
            if (Cue(22, s > 1.86f)) { Go(flop, On(-1.1f, 0.9f, 0.4f), 1f); dust.transform.position = On(-1.15f, RAIL + 0.66f, 0.42f); dust.Emit(4); }
            if (Cue(23, s > 2.72f)) Go(give, brow.position, 1f);
            if (Cue(24, s > 3.05f)) { Go(munch, nose.position, 1f); hearts.transform.position = nose.position + Vector3.up * 0.32f; hearts.Emit(3); }
            if (Cue(25, s > 3.34f)) Go(clunk, arm.position, 0.8f);
            float o = Off(); runner.gameObject.SetActive(o > 0.02f); runner.localScale = Vector3.one * Mathf.Max(0.01f, o); Vector3 hub = On(-1.25f, RAIL + 1.26f, 0f);
            if (s < 0.45f) Runs("Sprint", t / 0.22f, 2.0f);
            else if (s < 1.62f) { float a = (s - 0.45f) / 1.17f, turns = 2.0f * (1f - (1f - a) * (1f - a)); float an = 360f * turns; wheel.localRotation = Quaternion.Euler(0f, 0f, 360f * _spin + an); Quaternion q = Quaternion.AngleAxis(an, ahead); runner.SetPositionAndRotation(hub + q * (Vector3.down * 0.585f), q * Quaternion.LookRotation(Vector3.Slerp(_x, ahead, Ez(0.45f, 0.6f, s)))); runs.Play("Splat", 0, Mathf.Repeat(s / 0.5f, 1f) * 0.999f); }
            else { float a = Ez(1.62f, 1.88f, s); wheel.localRotation = Quaternion.Euler(0f, 0f, 360f * _spin + 720f + 9f * Mathf.Exp(-3f * (s - 1.62f)) * Mathf.Sin((s - 1.62f) * 9f)); Vector3 p = Vector3.Lerp(hub + Vector3.down * 0.585f, On(-0.98f, RAIL + 0.612f, 0.40f), a) + Vector3.up * (0.22f * 4f * a * (1f - a)); runner.SetPositionAndRotation(p, Quaternion.LookRotation(ahead + _x * 0.25f)); if (s < 3.02f) runs.Play("Dizzy", 0, Mathf.Repeat(s / 1.0f, 1f) * 0.999f); else runs.Play("Munch", 0, Mathf.Repeat(s / 0.34f, 1f) * 0.999f); if (s > 1.9f && s < 2.75f && Mathf.Repeat(t * 11f, 1f) < 0.35f) { dizzy.transform.position = nose.position + Vector3.up * 0.30f + (_x * Mathf.Cos(t * 7f) + ahead * Mathf.Sin(t * 7f)) * 0.2f; dizzy.Emit(1); } }
            if (s < 0.45f) Chief("Brace", Mathf.Repeat(s / 0.5f, 1f), 0.06f, -0.29f, ahead); else if (s < 1.9f) Chief("Shock", 0.3f + 0.4f * Mathf.Repeat((s - 0.45f) / 0.6f, 1f), Mathf.Lerp(0.06f, -0.14f, Ez(0.45f, 0.8f, s)), -0.28f, (ahead - _x * 0.6f).normalized); else { float k = (s - 1.9f) / 1.35f; Chief("Give", k, -0.16f, -0.26f, (ahead * 0.75f - _x).normalized); if (s > 2.32f && s < 3.04f) { float w = Mathf.Clamp01((s - 2.70f) / 0.30f); Seed(Vector3.Lerp(paw.position + Vector3.up * 0.03f, nose.position + ahead * 0.16f - Vector3.up * 0.05f, w) + Vector3.up * (0.42f * 4f * w * (1f - w)), Quaternion.LookRotation(_x) * Quaternion.Euler(720f * w, 0f, 0f), 1f); } else if (s >= 3.04f) Seed(nose.position + ahead * 0.16f - Vector3.up * 0.06f, Quaternion.LookRotation(Vector3.up), (1f - 0.75f * Ez(3.1f, 3.9f, s)) * o); }
            float e = Ez(0f, GOES, s); eye = R(-0.62f - 0.1f * e, 1.66f, 2.75f - 0.35f * e); look = R(-0.72f, 1.34f - 0.14f * Ez(1.6f, 2.2f, s), 0f); fov = 53f;
        }

        // A minion's: a very small one.
        private void Quick()
        {
            float after = t - tHit; Vector3 m = home + Vector3.up * 1.05f, d = _aim - m; if (Cue(0, true)) Go(rise, m, 0.3f); if (after < 0f && Mathf.Repeat(t * 23f, 1f) < 0.6f) { zaps.transform.position = m; zaps.Emit(1); }
            if (Cue(1, after >= 0f)) { Go(boom, _aim, 0.35f); bangs.transform.SetPositionAndRotation(_aim, Quaternion.LookRotation(-d)); bangs.Emit(7); zaps.transform.position = _aim; zaps.Emit(8); } bool on = after >= 0f && after < 0.3f; beam.gameObject.SetActive(on); beam.SetPositionAndRotation(m, Quaternion.LookRotation(d)); float g = 0.7f * girth * (1f - after / 0.3f); beam.localScale = new Vector3(g, g, d.magnitude);
        }
    }
}
