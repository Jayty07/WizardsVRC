using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Soul Swarm: counting sheep (Tools/blender/spells/soul_swarm.py, Editor/Spells/SoulSwarmBuilder.cs).
    ///   arrival   a fold of headstones at night. They come over the stile one at a time and he puts each of them on the slate. (They go round
    ///             the back and come over again. He's been at it since the spring.)
    ///   display   and it's that kind of work. They stop; they come and look at him; one of them has a bell
    ///   attack    he's up, he's awake, he was never asleep. The crook, and they're off, and we're in among them
    ///   result    they graze. They're not after the grass
    ///   exit      back over, a good deal fatter; one of them sticks. Then he sits down to see if they're all here
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SoulSwarm : UdonSharpBehaviour
    {
        public const int CARD = 152, FLOCK = 14;
        public const float ARRIVES = 3.3f, ATTACKS = 2.9f, LANDS = 2.1f, GOES = 4.1f, QUICK = 0.9f, RATE = 1.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform fold, stile, tomb, tree, wolf, head, lantern, bell;
        public Transform[] graves, chalk, flock, faces;
        public Animator counts;
        public Renderer night;
        public ParticleSystem mist, wool, souls, zeds, bangs, lights;
        public AudioSource fx, air;
        public AudioClip hill, over, baa, rings, snore, wakes, howl, swarm, graze, fat, pop;

        private Vector3 _x, _to, _mid;
        private Vector3[] _was = new Vector3[FLOCK];
        // Round the fold and back to the stile, where they aren't jumping it: x, z.
        private float[] _wx = { -1.33f, -1.05f, 0.10f, 1.55f, 2.20f, 1.75f, 0.70f, -0.38f }, _wz = { 1.65f, 2.12f, 2.12f, 1.85f, 0.40f, -0.75f, -0.85f, -0.32f };
        private int _n, _hops;
        private Material _dim;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private float Ground(float x, float z) { float r = Mathf.Sqrt(x * x + z * z); return r < 0.8f ? 0.225f : r < 1.7f ? Mathf.Lerp(0.22f, 0.16f, (r - 0.8f) / 0.9f) : r < 2.64f ? Mathf.Lerp(0.16f, 0.06f, (r - 1.7f) / 0.94f) : 0f; }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _mid = Vector3.zero; int n = Mathf.Max(1, Mathf.Min(4, count)); for (int i = 0; i < n; i++) _mid += marks[i] / n;
            _to = _mid - home; _to.y = 0f; _to = _to.magnitude > 0.5f ? _to.normalized : ahead;
            if (_dim == null) _dim = night.material;
            _n = 0; _hops = 0; roll = 0f;
            fold.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); fold.gameObject.SetActive(!small); wolf.gameObject.SetActive(!small); night.gameObject.SetActive(!small); night.transform.position = home;
            for (int i = 0; i < FLOCK; i++) { flock[i].gameObject.SetActive(!small); _was[i] = home; }
            counts.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t); }

        private void Hill()
        {
            float off = Off(); fold.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * off);
            for (int i = 0; i < graves.Length; i++) graves[i].localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.10f - 0.035f * i) / 0.5f)), 1f);
            stile.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.4f) / 0.5f)); tomb.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.3f) / 0.5f)); tree.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.2f) / 0.7f));
            for (int k = 0; k < chalk.Length; k++) chalk[k].localScale = Vector3.one * (k < _hops ? 1f : 0.001f);
            _dim.SetColor("_Color", new Color(0.04f, 0.06f, 0.16f, 0.66f * Ez(0.05f, 0.7f, t) * off));
            if (off >= 1f && Mathf.Repeat(t * 6f, 1f) < 0.12f) { mist.transform.position = R(2.1f * Mathf.Sin(t * 5.1f), 0.2f, 1.6f * Mathf.Cos(t * 3.7f)); mist.Emit(1); }
        }

        private void Wolf(string clip, float k, float x, float z, Vector3 face) { wolf.SetPositionAndRotation(R(x, Ground(x, z), z), Quaternion.LookRotation(face)); wolf.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.45f) / 0.4f) * Off()); counts.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private Vector3 Seat() { return ahead - _x * 0.25f; }

        // Where one is that's got so far round (0-1): over the stile, and then the long way back.
        private Vector3 Round(float v)
        {
            v = Mathf.Repeat(v, 1f); Vector2 a = new Vector2(-0.38f, -0.32f), b = new Vector2(-1.33f, 1.65f);
            if (v < 0.24f) { float u = v / 0.24f, x = Mathf.Lerp(a.x, b.x, u), z = Mathf.Lerp(a.y, b.y, u); return R(x, Ground(x, z) + 0.34f + 0.80f * 4f * u * (1f - u) * (u < 0.5f ? 1f : 0.96f), z); }
            float w = (v - 0.24f) / 0.76f * 7f; int i = Mathf.Min(6, (int)w); float f = w - i; int i0 = Mathf.Max(0, i - 1), i2 = i + 1, i3 = Mathf.Min(7, i + 2);
            float px = Turn(_wx[i0], _wx[i], _wx[i2], _wx[i3], f), pz = Turn(_wz[i0], _wz[i], _wz[i2], _wz[i3], f); return R(px, Ground(px, pz) + 0.34f + 0.05f * Mathf.Abs(Mathf.Sin(w * 8f)), pz);
        }
        private float Turn(float a, float b, float c, float d, float u) { return 0.5f * (2f * b + (c - a) * u + (2f * a - 5f * b + 4f * c - d) * u * u + (3f * b - a - 3f * c + d) * u * u * u); }

        private void Lamb(int i, Vector3 at, Vector3 face, float s, float squash) { flock[i].gameObject.SetActive(s > 0.02f); if (face.sqrMagnitude < 0.0001f) face = ahead; flock[i].SetPositionAndRotation(at, Quaternion.LookRotation(face)); flock[i].localScale = new Vector3(s / Mathf.Sqrt(squash), s * squash, s / Mathf.Sqrt(squash)); _was[i] = at; }

        // Everybody, going round. hops: how many have been over.
        private void Files(float hops, float s, float fatness)
        {
            for (int i = 0; i < FLOCK; i++) { float v = Mathf.Repeat(hops / FLOCK + 0.10f - (float)i / FLOCK, 1f); Vector3 p = Round(v), q = Round(v + 0.012f); float u = v / 0.24f; Lamb(i, p, q - p, s * fatness, v < 0.24f ? 1f + 0.18f * Mathf.Cos(u * Mathf.PI * 2f) * (u < 0.15f || u > 0.85f ? -1f : 0.6f) : 1f); faces[i].localRotation = Quaternion.Euler(0f, 8f * Mathf.Sin(t * 3f + i * 2f), 0f); }
            if ((int)hops > _hops) { _hops = (int)hops; Go(over, stile.position + Vector3.up * 0.7f, 0.9f); wool.transform.position = stile.position + Vector3.up * 0.85f; wool.Emit(2); }
        }

        public void Play()
        {
            if (small) { Three(); return; }
            Hill();
            if (t < tShow) Arrives();
            else if (t < tHold) Drops(t - tShow);
            else if (t < tGo) { Wolf("Wait", ((t - tHold) / 2.4f) % 1f, 0.83f, 1.08f, ahead); Whirl(t - tShow, 1f); }
            else if (t < tHit) Goes(t - tGo);
            else if (t < tHit + LANDS) Grazes(t - tHit);
            else Counts(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, true)) { air.transform.position = R(0f, 1f, 0f); air.PlayOneShot(hill, 1f); }
            if (Cue(1, t > 2.2f)) Go(baa, flock[0].position, 0.8f);
            float h = Mathf.Max(0f, t - 0.75f) * RATE; Files(h, Ez(0.6f, 0.95f, t), 1f); Wolf("Count", Mathf.Repeat(h + 0.55f, 1f), 0.83f, 0.97f, Seat());
            if (t < 1.25f) { float e = Ez(0f, 1.25f, t); eye = R(0.6f - 0.3f * e, 1.75f - 0.25f * e, 4.8f); look = R(0f, 0.75f, 0f); fov = 60f; }
            else if (t < 2.35f) { float e = Ez(1.25f, 2.35f, t); eye = R(-2.0f + 0.15f * e, 0.62f, 2.9f); look = R(-0.75f, 0.92f, 0.7f); fov = 56f; }
            else { eye = R(0.10f, 1.18f, 3.0f); look = R(0.72f, 0.98f, 0.8f); fov = 48f; }
        }

        private void Drops(float s)
        {
            if (_n < 2) _n = 2;
            float went = (tShow - 0.75f) * RATE + RATE * (Mathf.Min(s, 1.9f) - Mathf.Min(s, 1.9f) * Mathf.Min(s, 1.9f) / 3.8f);
            if (Cue(2, s > 1.30f)) Go(snore, head.position, 1f);
            if (Cue(3, s > 2.55f)) Go(rings, flock[0].position, 1f);
            if (Cue(4, s > 2.86f)) { Go(baa, flock[0].position, 1f); bangs.transform.position = flock[0].position + Vector3.up * 0.3f; bangs.Emit(2); }
            if (Cue(5, s > 3.05f)) { Go(wakes, head.position, 1f); bangs.transform.position = head.position + Vector3.up * 0.45f; bangs.Emit(1); }
            if (Cue(6, s > 4.20f)) Go(howl, head.position, 1f);
            if (s < 1.6f) Wolf("Doze", s / 1.6f, 0.83f, 0.97f, Seat()); else if (s < 3.05f) Wolf("Asleep", Mathf.Repeat((s - 1.6f) / 2.6f, 1f), 0.83f, 0.97f, Seat()); else if (s < 3.95f) Wolf("Start", (s - 3.05f) / 0.9f, 0.83f, 1.08f - 0.11f * (1f - Ez(3.2f, 3.6f, s)), Vector3.Slerp(Seat(), ahead, Ez(3.4f, 3.9f, s))); else Wolf("Call", (s - 3.95f) / 1.051f * 0.62f, 0.83f, 1.08f, ahead);
            if (s > 1.4f && s < 3.0f && Mathf.Repeat(s * 1.7f, 1f) < 0.05f) { zeds.transform.position = head.position + Vector3.up * 0.35f; zeds.Emit(1); }
            if (s < 1.9f) Files(went, 1f, 1f);
            else if (s < 3.05f)
            {
                float come = Ez(1.9f, 2.45f, s); Vector3 nose = head.position;
                for (int i = 0; i < FLOCK; i++)
                {
                    float v = Mathf.Repeat(went / FLOCK + 0.10f - (float)i / FLOCK, 1f), a = i == 0 ? -0.18f : -1.35f + 2.5f * ((i - 1) % 7) / 6f + (i > 7 ? 0.2f : 0f), r = i == 0 ? 0.62f : i < 8 ? 0.98f : 1.45f; Vector3 f = Quaternion.Euler(0f, a * 57.3f, 0f) * Seat().normalized;
                    Vector3 at = nose + f * (r - 0.10f * Ez(2.45f, 2.9f, s)); at.y = home.y + (i == 0 ? 0.86f : i < 8 ? 0.62f + 0.12f * (i % 3) : 0.88f + 0.12f * (i % 2)) + 0.03f * Mathf.Sin(t * 4f + i); Vector3 p = Vector3.Lerp(Round(v), at, come); if (i == 0 && s > 2.5f) p += Vector3.up * (0.05f * Mathf.Abs(Mathf.Sin(s * 26f)));
                    Lamb(i, p, Vector3.Slerp(Round(v + 0.012f) - Round(v), nose - p, come), 1f, 1f); faces[i].localRotation = Quaternion.Euler(i == 0 && s > 2.5f ? 22f * Mathf.Sin(s * 40f) : 0f, 0f, 12f * Mathf.Sin(t * 1.7f + i * 2f));
                }
                bell.localRotation = Quaternion.Euler(s > 2.5f ? 40f * Mathf.Sin(s * 40f) : 0f, 0f, 0f);
            }
            else Whirl(s, Ez(3.05f, 4.2f, s));
            if (s < 1.6f) { float e = Ez(0f, 1.6f, s); eye = R(0.22f, 1.20f - 0.05f * e, 2.75f - 0.35f * e); look = R(0.78f, 1.02f - 0.06f * e, 0.85f); fov = 46f - 3f * e; }
            else if (s < 3.02f) { float e = Ez(1.6f, 3.02f, s); eye = R(-0.55f + 0.2f * e, 1.38f, 3.05f); look = R(0.68f, 0.85f, 1.05f); fov = 50f; }
            else if (s < 3.92f) { eye = R(2.05f, 1.28f, 2.25f); look = R(0.76f, 1.12f, 1.05f); fov = 54f; }
            else { float e = Ez(3.92f, 5f, s); eye = R(-0.35f, 0.55f, 4.4f + 0.2f * e); look = R(0.55f, 1.15f + 0.4f * e, 0.8f); fov = 62f; }
        }

        private Vector3 Wheel(int i, float s) { float a = s * 3.4f + i * Mathf.PI * 2f / FLOCK * 2f, h = 0.45f + 1.75f * i / (FLOCK - 1f); return R(0.83f, 0.2f + h + 0.08f * Mathf.Sin(s * 5f + i), 1.02f) + (_x * Mathf.Sin(a) + ahead * Mathf.Cos(a)) * (1.12f + 0.16f * Mathf.Sin(i * 2.1f)); }

        private void Whirl(float s, float k)
        {
            for (int i = 0; i < FLOCK; i++) { Vector3 a = R(0.83f, 0f, 1.02f) + (_was[i] - R(0.83f, 0f, 1.02f)) * 1f, p = Wheel(i, s), d = Wheel(i, s + 0.05f) - p; Vector3 at = k >= 1f ? p : Vector3.Lerp(_was[i], p, Mathf.Clamp01(k * 0.35f)) + Vector3.up * (k < 0.15f ? 0.02f : 0f); Lamb(i, at, k > 0.3f ? d : at - a + d, 1f, 1f); faces[i].localRotation = Quaternion.identity; }
            if (k > 0.5f && Mathf.Repeat(t * 12f, 1f) < 0.4f) { lights.transform.position = lantern.position; lights.Emit(1); wool.transform.position = flock[(int)(t * 9f) % FLOCK].position; wool.Emit(1); }
        }

        private Vector3 Nibbles(int i, float s) { int n = Mathf.Max(1, Mathf.Min(4, count)), f = i % n, own = (FLOCK + n - 1 - f) / n; float a = s * 2.6f + (i / n) * Mathf.PI * 2f / own, r = 0.62f + 0.40f * girth; return marks[f] + Vector3.up * ((0.45f + 0.28f * ((i / n) % 4)) * (0.55f + 0.45f * girth) + 0.05f * Mathf.Sin(t * 13f + i)) + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * r; }

        private void Goes(float s)
        {
            if (_n < 7) _n = 7;
            Wolf(s < 1.5f ? "Send" : "Send", Mathf.Min(1f, s / 1.5f), 0.83f, 1.08f, Vector3.Slerp(ahead, _to, Ez(0f, 0.4f, s)));
            if (Cue(7, s > 0.55f)) { Go(swarm, head.position, 1f); lights.transform.position = lantern.position; lights.Emit(8); }
            Vector3 all = Vector3.zero;
            for (int i = 0; i < FLOCK; i++)
            {
                float from = 0.60f + 0.035f * i, u = Mathf.Clamp01((s - from) / (ATTACKS - from)), k = u * u * (3f - 2f * u); Vector3 a = Wheel(i, 5f + s), b = Nibbles(i, s - ATTACKS), side = Vector3.Cross(Vector3.up, _to);
                Vector3 p = Vector3.Lerp(a, b, k) + side * (0.75f * Mathf.Sin(u * 9f + i) * u * (1f - u) * 2f) + Vector3.up * (0.9f * 4f * u * (1f - u) * (0.6f + 0.4f * Mathf.Sin(i * 1.7f))); Lamb(i, p, u <= 0f ? Wheel(i, 5.05f + s) - a : p - _was[i], 1f, 1f); all += p / FLOCK;
                if (u > 0f && Mathf.Repeat(t * 9f + i * 0.31f, 1f) < 0.25f) { wool.transform.position = p - _to * 0.2f; wool.Emit(1); }
            }
            if (s < 0.95f) { eye = R(-0.45f, 0.95f, 4.5f); look = R(0.5f, 1.4f, 0.9f); fov = 60f; }
            else if (s < 1.95f) { eye = all - _to * 1.35f + Vector3.up * 0.15f; look = all + _to * 3f - Vector3.up * 0.25f; fov = 66f; roll = 6f * Mathf.Sin(s * 5f); }
            else Over(Ez(1.95f, ATTACKS, s) * 0.4f, 0f);
        }

        private void Over(float e, float jolt) { roll = jolt * 12f; Vector3 sd = Vector3.Cross(Vector3.up, _to); eye = home + _to * (2.2f + 0.6f * e) + sd * (0.9f - 0.3f * e) + Vector3.up * (2.1f - 0.3f * e + jolt); look = _mid + Vector3.up * 0.75f; fov = 60f; }

        private void Grazes(float s)
        {
            if (Cue(8, true) || _n < 9) { _n = 9; Go(graze, _mid + Vector3.up, 1f); for (int i = 0; i < 4 && i < count; i++) { wool.transform.position = marks[i] + Vector3.up * girth; wool.Emit(12); souls.transform.position = marks[i] + Vector3.up; souls.Emit(8); } }
            if (Cue(9, s > 0.9f)) Go(baa, _mid + Vector3.up, 0.9f);
            Wolf("Send", 1f, 0.83f, 1.08f, _to); int n = Mathf.Max(1, Mathf.Min(4, count));
            for (int i = 0; i < FLOCK; i++) { float leave = Ez(1.55f + 0.02f * i, LANDS, s), g = 1f + 0.42f * Ez(0.1f + 0.05f * i, 1.4f, s); Vector3 p = Nibbles(i, s), c = marks[i % n]; c.y = p.y; Vector3 q = Vector3.Lerp(p, p - _to * 3.2f + Vector3.up * 1.2f, leave); Lamb(i, q, leave > 0.05f ? -_to : c - p, g, 1f - 0.10f * Ez(0.1f, 1.4f, s)); faces[i].localRotation = Quaternion.Euler(leave > 0.05f ? 0f : 26f * Mathf.Abs(Mathf.Sin(t * 14f + i)), 0f, 0f); }
            if (s < 1.6f && Mathf.Repeat(t * 26f, 1f) < 0.7f) { int f = (int)(t * 13f) % n; souls.transform.position = marks[f] + Vector3.up * (0.9f * girth); souls.Emit(1); }
            Over(0.4f + 0.6f * Ez(0f, LANDS, s), 0.07f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 60f));
        }

        private void Counts(float s)
        {
            roll = 0f;
            // Six more to come. Number three's had more than he should.
            for (int i = 0; i < FLOCK; i++)
            {
                float v = i < 7 ? 0.24f * (s / 0.55f - 0.55f * i) : 0f; if (i > 2) v -= 0.24f * 0.95f / 0.55f * Ez(1.12f, 2.2f, s) * (i > 3 ? 1f : 0f);
                if (i == 3) { float k = (s - 1.10f) / 0.55f; if (s > 1.10f && s < 2.26f) { Vector3 plank = stile.position + Vector3.up * 0.80f, d = Quaternion.Euler(0f, -26f, 0f) * ahead; Lamb(3, plank + _x * 0f + Vector3.up * (0.015f * Mathf.Sin(s * 30f)), d, 1.55f, 0.84f + 0.04f * Mathf.Sin(s * 22f)); flock[3].rotation *= Quaternion.Euler(9f * Mathf.Sin(s * 9f), 0f, 7f * Mathf.Sin(s * 13f)); continue; } v = s <= 1.10f ? 0.12f * Mathf.Clamp01((s - 0.70f) / 0.40f) : 0.12f + 0.12f * (s - 2.26f) / 0.28f; if (s > 2.26f) v = Mathf.Min(0.42f, v); }
                Vector3 p = Round(Mathf.Clamp(v, 0f, 0.62f)), q = Round(Mathf.Clamp(v, 0f, 0.62f) + 0.012f); bool seen = v > 0.004f && i < 7; if (i >= 7) { float a = i * 1.1f; p = R(-0.2f + 0.45f * Mathf.Sin(a) + 0.1f * (i - 10), 0.58f, -0.65f + 0.35f * Mathf.Cos(a)); q = p + ahead * 0.1f; seen = true; }
                Lamb(i, p, q - p, (seen ? 1.38f : 0.01f) * Off() * (i == 3 ? 1.12f : 1f), 0.92f + 0.05f * Mathf.Sin(t * 9f + i)); faces[i].localRotation = Quaternion.Euler(0f, 10f * Mathf.Sin(t * 2f + i), 0f);
            }
            if (Cue(10, s > 0.30f) || Cue(11, s > 0.62f)) Go(fat, stile.position + Vector3.up, 1f);
            if (Cue(12, s > 1.12f)) { Go(baa, stile.position + Vector3.up, 1f); bangs.transform.position = stile.position + Vector3.up * 1.3f; bangs.Emit(1); }
            if (Cue(13, s > 2.26f)) { Go(pop, stile.position + Vector3.up * 0.8f, 1f); wool.transform.position = stile.position + Vector3.up * 0.8f; wool.Emit(14); }
            if (Cue(14, s > 2.56f)) Go(fat, stile.position + Vector3.up, 0.9f);
            if (Cue(15, s > 3.30f)) Go(snore, head.position, 0.9f);
            if (s < 2.72f) { Vector3 d = stile.position - R(-0.05f, 0f, 1.55f); d.y = 0f; Wolf("Prod", s < 1.12f ? 0f : (s - 1.12f) / 1.54f, -0.05f, 1.55f, d); }
            else if (s < 3.2f) Wolf("Count", (s - 2.72f) / 0.5f, 0.83f, 0.97f, Seat()); else { Wolf(s < 3.62f ? "Doze" : "Asleep", s < 3.62f ? 0.62f + 0.38f * (s - 3.2f) / 0.42f : Mathf.Repeat((s - 3.62f) / 2.6f, 1f), 0.83f, 0.97f, Seat()); if (Mathf.Repeat(s * 2.2f, 1f) < 0.06f) { zeds.transform.position = head.position + Vector3.up * 0.35f; zeds.Emit(1); } }
            if (s < 2.72f) { float e = Ez(0f, 2.7f, s); eye = R(-1.75f + 0.25f * e, 0.95f, 3.35f - 0.2f * e); look = R(-0.62f, 0.88f, 0.95f); fov = 54f; }
            else { float e = Ez(2.72f, GOES, s); eye = R(0.15f, 1.15f + 0.1f * e, 3.1f + 0.5f * e); look = R(0.62f, 0.88f, 0.7f); fov = 50f; }
        }

        // A minion's: three of them.
        private void Three()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit; if (Cue(0, true)) Go(baa, home, 0.7f);
            for (int i = 0; i < 3; i++) { flock[i].gameObject.SetActive(true); float a = t * 3f + i * 2.1f; Vector3 b = marks[0] + Vector3.up * (0.6f + 0.25f * i) + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * (0.5f + 0.4f * girth), p = Vector3.Lerp(home + Vector3.up * (0.5f + 0.3f * i), b, k) + Vector3.up * (0.6f * 4f * k * (1f - k)); Lamb(i, p, after < 0f ? marks[0] - home : marks[0] + Vector3.up * (p.y - marks[0].y) - p, 0.8f * Mathf.Clamp01(t * 8f) * (1f - Ez(0.4f, 0.58f, after)) * (1f + 0.3f * Mathf.Clamp01(after * 3f)), 1f); }
            if (Cue(1, after >= 0f)) { Go(graze, marks[0], 0.5f); wool.transform.position = marks[0] + Vector3.up; wool.Emit(8); souls.transform.position = marks[0] + Vector3.up; souls.Emit(5); }
        }
    }
}
