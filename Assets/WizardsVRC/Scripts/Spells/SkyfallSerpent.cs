using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Skyfall Serpent: a street corner, in the rain (Tools/blender/spells/skyfall_serpent.py, Editor/Spells/SkyfallSerpentBuilder.cs).
    ///   arrival   clouds come together round a hole, a spout comes down out of it to the puddle; somebody looks out of the hole, upside down, and thinks about it
    ///   display   he comes down round the spout, and goes on coming; at last the other end of him, with an umbrella. It opens. He has the hiccups
    ///   attack    shuts it; goes into the puddle; and comes out of a hole over them, round and round, till he's looking them in the eye
    ///   result    he lets go of what's in him; then the cloud lets go of all of what's in it
    ///   exit      back through the puddle and up the spout; and the umbrella's still open
    /// He's twenty-two lengths on three tracks: down and into the puddle (0), out of the other hole and round them (1), and home (2). Where one ends he's
    /// under the ground or over the clouds, so nobody sees him go from it to the next.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SkyfallSerpent : UdonSharpBehaviour
    {
        public const int CARD = 130;
        public const float ARRIVES = 3.0f, ATTACKS = 3.2f, LANDS = 1.8f, GOES = 3.4f, QUICK = 0.8f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform serpent, skull, jaw, corner, flame, over, over2, spout, brolly, canopy, pool, burst;
        public Transform[] segs, barbL, barbR, crest, lumps, lumps2;
        public Renderer dusk;
        public ParticleSystem rain, drips, spray, sparks, steam;
        public AudioSource weather, fx;
        public AudioClip raining, slide, rush, fwup, shut, splash, cloudburst, zap, hic, mmm, tug, pop, rumble;

        private const int SEGS = 22;
        private const float STEP = 0.40f, GAP = 0.15f, HOLE = 5.2f, LONG = 8.7f;
        private Vector3[] _c = new Vector3[40], _p0 = new Vector3[260], _p1 = new Vector3[220], _p2 = new Vector3[120];
        private Vector3[] _lumpAt = new Vector3[14];
        private Vector3 _x, _to, _side, _at, _drain;
        private float _l0, _l1, _l2, _rest, _face, _g, _far, _jaw, _nod, _turn, _flare, _curl, _open;
        private int _k, _n, _laid;
        private bool _known;
        private Material _dim;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        // About the target: to its left, up, and towards us.
        private Vector3 Q(float u, float y, float v) { return _at + _side * u + Vector3.up * y - _to * v; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Put(Vector3 p) { _c[_k] = p; _k++; }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _at = marks[0]; _g = girth;
            _to = _at - home; _to.y = 0f; _far = _to.magnitude; _to /= _far;
            _side = Vector3.Cross(Vector3.up, _to);
            if (!_known) { _known = true; for (int i = 0; i < 14; i++) _lumpAt[i] = lumps[i].localPosition; }
            if (_dim == null) _dim = dusk.material;
            _n = 0; _laid = 0; _jaw = 0f; _nod = 0f; _turn = 0f; _flare = 0f; _curl = 0f; _open = 0f; roll = 0f;
            _drain = Q(-1.05f - 0.28f * _g, 0f, 1.10f);
            serpent.gameObject.SetActive(!small); corner.gameObject.SetActive(!small); over.gameObject.SetActive(!small); spout.gameObject.SetActive(!small); dusk.gameObject.SetActive(!small);
            brolly.gameObject.SetActive(false); pool.gameObject.SetActive(false); burst.gameObject.SetActive(false); over2.gameObject.SetActive(false);
            corner.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            over.SetPositionAndRotation(home + Vector3.up * HOLE, Quaternion.LookRotation(ahead));
            dusk.transform.position = home;
            over2.SetPositionAndRotation(_at + Vector3.up * (HOLE + 0.1f), Quaternion.LookRotation(_to));
            if (!small)
            {
                _k = 0;
                Put(R(0f, 9.5f, 0.42f)); Put(R(0f, 7.6f, 0.42f)); Put(R(0f, 6.2f, 0.44f)); Put(R(0f, 4.75f, 0.50f));
                for (int j = 1; j <= 12; j++)
                {
                    float a = -1.31f - (12 - j) * (Mathf.PI * 3.2f / 12f), r = Mathf.Lerp(0.55f, 1.02f, Mathf.Clamp01(j / 3.5f));
                    Put(R(Mathf.Sin(a) * r, Mathf.Lerp(4.3f, 0.60f, j / 12f), Mathf.Cos(a) * r));
                }
                Put(R(-0.72f, 0.66f, 0.80f)); Put(R(-0.08f, 0.74f, 1.12f)); Put(R(0.16f, 1.18f, 1.02f)); Put(R(0.06f, 1.66f, 1.12f)); Put(R(0f, 1.74f, 1.58f));
                _rest = (Lay(_p0) - 1) * GAP;
                Put(R(0f, 1.80f, 1.95f)); Put(R(0f, 2.35f, 2.10f)); Put(R(0f, 2.65f, 1.45f)); Put(R(0f, 2.25f, 0.70f)); Put(R(0f, 1.2f, 0.20f)); Put(R(0f, 0.1f, 0f)); Put(R(0f, -1.6f, 0f));
                _l0 = (Lay(_p0) - 1) * GAP;
            }
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        /// <summary>A smooth way through the points put down, written into 'to' a step (GAP) at a time. Returns how many.</summary>
        private int Lay(Vector3[] to)
        {
            int n = 1;
            to[0] = _c[0];
            Vector3 last = _c[0];
            float gone = 0f;
            for (int i = 0; i < _k - 1; i++)
            {
                Vector3 a = _c[Mathf.Max(0, i - 1)], b = _c[i], c = _c[i + 1], d = _c[Mathf.Min(_k - 1, i + 2)];
                for (int j = 1; j <= 9; j++)
                {
                    float u = j / 9f;
                    Vector3 p = 0.5f * (2f * b + (c - a) * u + (2f * a - 5f * b + 4f * c - d) * (u * u) + (3f * b - a - 3f * c + d) * (u * u * u));
                    float len = Vector3.Distance(last, p);
                    while (gone + len >= GAP && n < to.Length)
                    {
                        last = Vector3.Lerp(last, p, (GAP - gone) / Mathf.Max(0.0001f, len));
                        to[n] = last; n++;
                        len = Vector3.Distance(last, p); gone = 0f;
                    }
                    gone += len; last = p;
                }
            }
            return n;
        }

        // The other two tracks, a frame each, while he's still behind the clouds.
        private void LayTheRest()
        {
            _laid++;
            _k = 0;
            if (_laid == 1)
            {
                float r1 = 0.60f + 0.28f * _g;
                Put(Q(0f, 8f, 0f)); Put(Q(0f, 6.6f, 0f)); Put(Q(0f, 5.4f, 0f));
                for (int j = 1; j <= 10; j++)
                {
                    float a = -2.4f - (10 - j) * (Mathf.PI * 3f / 10f), r = r1 * Mathf.Clamp01(0.2f + j / 3.5f);
                    Put(Q(Mathf.Sin(a) * r, Mathf.Lerp(4.8f, 0.55f + 0.25f * _g, j / 10f), Mathf.Cos(a) * r));
                }
                // (out to one side of them, up, and back: so that they're both seen from the side)
                Put(Q(-1.25f * r1 - 0.25f, 0.70f + 0.30f * _g, 0.15f)); Put(Q(-r1 - 1.30f, 0.75f + 0.62f * _g, 0.45f)); Put(Q(-r1 - 1.55f, 0.70f + 1.02f * _g, 0.55f)); Put(Q(-r1 - 1.15f, 0.62f + 1.34f * _g, 0.52f)); Put(Q(-r1 - 0.55f, 0.55f + 1.32f * _g, 0.45f));
                _face = _l0 + (Lay(_p1) - 1) * GAP;
                Put(Q(-r1 - 0.12f, 0.50f + 1.10f * _g, 0.62f)); Put(Q(-r1 - 0.20f, 0.75f, 0.98f)); Put(Q(-r1 - 0.45f, -0.2f, 1.10f)); Put(Q(-r1 - 0.45f, -1.6f, 1.10f));
                _l1 = (Lay(_p1) - 1) * GAP;
            }
            else
            {
                Put(R(0f, -1.6f, 0f)); Put(R(0f, -0.4f, 0f)); Put(R(0.42f, 0.9f, 0.10f)); Put(R(-0.46f, 2.1f, 0.05f)); Put(R(0.40f, 3.4f, -0.05f)); Put(R(0f, 4.7f, 0f)); Put(R(0f, 6.2f, 0f)); Put(R(0f, 9.5f, 0f));
                _l2 = (Lay(_p2) - 1) * GAP;
            }
        }

        private Vector3 On(Vector3[] p, float s, float all) { s = Mathf.Clamp(s, 0f, all - 0.001f) / GAP; int i = (int)s; return Vector3.Lerp(p[i], p[i + 1], s - i); }

        private Vector3 Way(float s)
        {
            if (s < 0f) return _p0[0] + Vector3.up * -s;
            if (s < _l0 || _laid < 2) return On(_p0, s, _l0);
            s -= _l0;
            if (s < _l1) return On(_p1, s, _l1);
            s -= _l1;
            return s < _l2 ? On(_p2, s, _l2) : _p2[(int)(_l2 / GAP)] + Vector3.up * (s - _l2);
        }

        // One length of him, 's' along: which way it lies, and which way up: his back's to the sky, or to the outside of a coil when he's going straight up or down.
        private void Set(Transform part, float s, float size)
        {
            Vector3 p = Way(s), d = Way(s + 0.14f) - Way(s - 0.14f);
            if (d.sqrMagnitude < 0.0001f || d.sqrMagnitude > 0.2f) d = Vector3.down * 0.1f;
            d.Normalize();
            Vector3 o = p - (s > _l0 && s < _l0 + _l1 && _laid > 1 ? _at : home); o.y = 0f;
            float far = Mathf.Clamp01(o.magnitude * 2f);
            Vector3 back = o * 2f - ahead * (1f - far), up = Vector3.up * (1f - d.y * d.y) + back * Mathf.Abs(d.y);
            bool seen = p.y > home.y - 0.35f && p.y < home.y + HOLE + 0.55f;
            part.localScale = Vector3.one * (seen ? size : 0.001f);
            part.SetPositionAndRotation(p, Quaternion.LookRotation(d, up));
        }

        private void Lie(float h)
        {
            Set(skull, h, 1.12f);
            skull.rotation = skull.rotation * Quaternion.Euler(_nod, _turn, 0f);
            jaw.localRotation = Quaternion.Euler(_jaw, 0f, 0f);
            for (int i = 0; i < SEGS; i++) Set(segs[i], h - 0.30f - STEP * i, 1f);
            for (int k = 0; k < 3; k++)
            {
                float a = 12f * Mathf.Sin(t * 2.6f - k * 0.9f);
                barbL[k].localRotation = Quaternion.Euler(a - 22f * _flare, -a * 0.6f, 0f); barbR[k].localRotation = Quaternion.Euler(a * 0.9f - 22f * _flare, a * 0.7f, 0f);
            }
            for (int k = 0; k < crest.Length; k++) crest[k].localRotation = Quaternion.Euler(-16f + 5f * Mathf.Sin(t * 3f - k * 0.6f) + 34f * _flare, 0f, 0f);
            if (_curl > 0f) Tail();
            Brolly(h);
        }

        // The end of him comes up over his head, with what it's holding.
        private void Tail()
        {
            Vector3 a = segs[16].position, c = R(0.62f, 1.62f + 0.03f * Mathf.Sin(t * 1.9f), 0.85f), b = (a + c) * 0.5f + Vector3.up * 0.9f + _x * 0.55f;
            for (int i = 17; i < SEGS; i++)
            {
                float u = (i - 16f) / (SEGS - 17f), v = u + 0.05f;
                Vector3 p = Vector3.Lerp(Vector3.Lerp(a, b, u), Vector3.Lerp(b, c, u), u), q = Vector3.Lerp(Vector3.Lerp(a, b, v), Vector3.Lerp(b, c, v), v);
                segs[i].SetPositionAndRotation(Vector3.Lerp(segs[i].position, p, _curl), Quaternion.Slerp(segs[i].rotation, Quaternion.LookRotation(p - q, Vector3.up), _curl));
                segs[i].localScale = Vector3.one * Mathf.Lerp(segs[i].localScale.x, 1f, _curl);
            }
        }

        private void Brolly(float h)
        {
            Transform end = segs[SEGS - 1];
            bool on = end.localScale.x > 0.5f;
            brolly.gameObject.SetActive(on);
            if (!on) return;
            Vector3 up = Vector3.Slerp(-end.forward, (Vector3.up + ahead * 0.38f - _x * (0.46f + 0.05f * Mathf.Sin(t * 1.4f))).normalized, _curl);
            brolly.SetPositionAndRotation(end.position - end.forward * 0.20f, Quaternion.LookRotation(Vector3.Cross(Vector3.Cross(up, ahead), up), up));
            canopy.localScale = new Vector3(Mathf.Lerp(0.13f, 1f, _open), Mathf.Lerp(2.1f, 1f, _open), Mathf.Lerp(0.13f, 1f, _open));
        }

        private void Clouds(Transform[] l, float k, float turn)
        {
            for (int i = 0; i < 14; i++)
            {
                float u = Mathf.Clamp01(k * 1.35f - 0.35f * (i % 7) / 7f); u = u * u * (3f - 2f * u);
                Vector3 p = _lumpAt[i], o = new Vector3(p.x, 0f, p.z).normalized;
                l[i].localPosition = p + o * (2.4f * (1f - u)) + Vector3.up * (0.06f * Mathf.Sin(t * 1.2f + i));
                l[i].localScale = Vector3.one * Mathf.Max(0.001f, u * (1f + 0.04f * Mathf.Sin(t * 1.7f + i * 2f)));
                l[i].localRotation = Quaternion.Euler(0f, turn + 8f * Mathf.Sin(t * 0.5f + i), 0f);
            }
        }

        // ------------------------------------------------------------------ the weather, and then him
        public void Play()
        {
            if (small) { Shower(); return; }
            if (_laid < 2 && t > 0.25f) LayTheRest();
            float off = Ez(tEnd - 0.55f, tEnd - 0.05f, t), g = Ez(0f, 0.4f, t) * (1f - off), part = Ez(tEnd - 0.95f, tEnd - 0.25f, t);
            corner.localScale = new Vector3(Mathf.Max(0.01f, g), Mathf.Max(0.01f, Ez(0.05f, 0.6f, t) * (1f - off)), Mathf.Max(0.01f, g));
            flame.localScale = Vector3.one * (t > 0.7f ? 0.94f + 0.06f * Mathf.Sin(t * 23f) * Mathf.Sin(t * 7f) : 0.2f);
            Clouds(lumps, Ez(0.1f, 0.95f, t) * (1f - part), 0f);
            float down = Ez(0.45f, 0.95f, t) * (1f - 0.75f * Ez(tGo + 1.0f, tGo + 1.6f, t) * (1f - Ez(tHit + LANDS - 0.6f, tHit + LANDS - 0.1f, t))) * (1f - Ez(tEnd - 1.0f, tEnd - 0.6f, t)), wide = 1f + 0.08f * Mathf.Sin(t * 9f);
            spout.SetPositionAndRotation(home + Vector3.up * (HOLE * (1f - down) + 0.06f), Quaternion.Euler(0f, -430f * t, 0f));
            spout.localScale = new Vector3(wide, Mathf.Max(0.001f, down * 0.99f), wide);
            float bright = t > tHit && t < tHit + 0.7f ? (Mathf.Repeat(t * 13f, 1f) < 0.45f ? 1f : 0f) : 0f;
            _dim.SetColor("_Color", bright > 0f ? new Color(0.80f, 0.88f, 1f, 0.34f) : new Color(0.07f, 0.09f, 0.22f, 0.46f * Ez(0.1f, 0.9f, t) * (1f - part)));
            if (t > 0.5f && t < tEnd - 0.9f)
            {
                rain.transform.position = R(0f, HOLE - 0.5f, 0f); if (!rain.isPlaying) rain.Play();
                float a = Mathf.Repeat(t * 77.7f, 6.28f), r = 2.3f * Mathf.Sqrt(Mathf.Repeat(t * 31.3f, 1f));
                drips.transform.position = R(Mathf.Sin(a) * r, 0.12f, Mathf.Cos(a) * r * 0.9f); if (Mathf.Repeat(t * 14f, 1f) < 0.5f) drips.Emit(1);
            }
            else if (rain.isPlaying) rain.Stop();
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { _curl = 1f; _open = 1f; Rests(); }
            else if (t < tHit) Comes(t - tGo);
            else if (t < tHit + LANDS) Lets(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, true)) { weather.transform.position = home + Vector3.up * 2f; weather.PlayOneShot(raining, 1f); Go(rumble, home + Vector3.up * 4f, 0.9f); }
            if (Cue(1, t > 0.92f)) { Go(splash, home, 0.8f); spray.transform.position = R(0f, 0.15f, 0f); spray.Emit(14); }
            if (Cue(2, t > 1.32f)) Go(mmm, R(0f, 4.5f, 0f), 0.9f);
            if (Cue(3, t > 2.05f)) Go(slide, R(0f, 3.5f, 0f), 1f);
            float h = t < 1.0f ? 2f : t < 1.3f ? Mathf.Lerp(2f, 5.45f, Ez(1.0f, 1.3f, t)) : t < 1.85f ? 5.45f : t < 2.02f ? Mathf.Lerp(5.45f, 3.0f, Ez(1.85f, 2.02f, t)) : Down();
            float peek = Ez(1.1f, 1.35f, t) * (1f - Ez(1.82f, 1.95f, t));
            _nod = -62f * peek; _turn = peek * 30f * Mathf.Sin((t - 1.3f) * 9f); _jaw = 6f * peek;
            Lie(h);
            if (t < 0.95f) { float e = Ez(0f, 0.95f, t); eye = R(1.7f - 0.4f * e, 1.0f + 0.1f * e, 4.6f); look = R(-0.1f, 1.7f + 0.6f * e, 0f); fov = 70f; }
            else if (t < 2.05f) { eye = R(0.35f, 2.7f, 3.0f); look = R(0f, 4.35f, 0.1f); fov = 54f; }
            else { float e = Ez(2.05f, 3.0f, t); eye = R(1.3f - 0.3f * e, 1.5f, 4.7f); look = R(0f, 2.7f - 0.4f * e, 0.2f); fov = 68f; }
        }

        // Round and down till he's sitting: from the second look (2.02 s in) to 1.75 s into the display.
        private float Down() { return Mathf.Lerp(3.0f, _rest, Ez(2.02f, tShow + 1.75f, t)); }

        private void Rests()
        {
            _nod = 3f * Mathf.Sin(t * 1.7f); _turn = 7f * Mathf.Sin(t * 1.1f); _jaw = 2f + 2f * Mathf.Sin(t * 1.7f);
            Lie(_rest + 0.05f * Mathf.Sin(t * 1.7f));
        }

        private void Shows(float s)
        {
            _curl = Ez(1.75f, 2.45f, s); _open = s < 2.62f ? 0f : Mathf.Clamp01(1f - Mathf.Exp(-16f * (s - 2.62f)) * Mathf.Cos((s - 2.62f) * 30f));
            if (Cue(4, s > 2.62f)) { Go(fwup, R(0.1f, 3f, 1f), 1f); spray.transform.position = R(0.1f, 3.4f, 0.9f); spray.Emit(18); }
            // (hup.)
            float a = s - 3.72f, b = s - 4.36f, h1 = a > 0f ? Mathf.Exp(-9f * a) : 0f, h2 = b > 0f ? Mathf.Exp(-9f * b) : 0f, hicced = Mathf.Max(h1, h2);
            if (Cue(5, a > 0f)) { Go(hic, skull.position, 1f); sparks.transform.position = skull.position + skull.forward * 0.6f; sparks.Emit(9); }
            if (Cue(6, b > 0f)) { Go(hic, skull.position, 1f); sparks.transform.position = skull.position + skull.forward * 0.6f; sparks.Emit(14); }
            _flare = hicced; _jaw = 30f * hicced + (s > 1.9f && s < 2.6f ? 10f * Mathf.Sin((s - 1.9f) * 4.5f) : 2f);
            _nod = -22f * hicced + (s > 1.75f ? -24f * Ez(1.8f, 2.1f, s) * (1f - Ez(2.8f, 3.1f, s)) + 3f * Mathf.Sin(t * 1.7f) : 0f);
            _turn = s > 1.75f ? 26f * Ez(1.8f, 2.1f, s) * (1f - Ez(2.8f, 3.1f, s)) + 7f * Mathf.Sin(t * 1.1f) * Ez(3f, 3.5f, s) : 0f;
            Lie(s < 1.75f ? Down() : _rest + 0.05f * Mathf.Sin(t * 1.7f) + 0.16f * hicced);
            if (s < 1.75f) { float e = Ez(0f, 1.75f, s); eye = R(1.0f - 1.5f * e, 1.5f, 4.7f - 0.1f * e); look = R(0f, 2.3f - 0.3f * e, 0.3f); fov = 68f - 6f * e; }
            else if (s < 3.1f) { float e = Ez(1.75f, 3.1f, s); eye = R(-1.0f + 0.3f * e, 1.75f, 4.6f - 0.2f * e); look = R(0f, 2.3f + 0.1f * e, 0.7f); fov = 58f; }
            else { float e = Ez(3.1f, 5f, s); eye = R(-0.75f + 0.25f * e, 1.70f, 4.75f - 0.25f * e); look = R(0.08f, 1.95f, 1.2f); fov = 50f; }
        }

        private void Comes(float s)
        {
            if (_n < 7) _n = 7;
            _open = 1f - Ez(0f, 0.14f, s); _curl = 1f - Ez(0.12f, 0.5f, s);
            if (Cue(7, true)) Go(shut, R(0f, 2.6f, 0.8f), 1f);
            if (Cue(8, s > 1.02f)) { Go(splash, home, 1f); spray.transform.position = R(0f, 0.15f, 0f); spray.Emit(26); }
            if (Cue(9, s > 0.9f)) { over2.gameObject.SetActive(true); weather.PlayOneShot(rumble, 1f); }
            if (Cue(10, s > 1.35f)) Go(rush, _at + Vector3.up * 3f, 1f);
            Clouds(lumps2, Ez(0.9f, 1.45f, s), t * 25f);
            over2.localScale = Vector3.one * 0.72f;
            float h = s < 0.35f ? _rest - 0.25f * Mathf.Sin(s / 0.35f * Mathf.PI) : s < 1.3f ? Mathf.Lerp(_rest, _l0, Mathf.Pow((s - 0.35f) / 0.95f, 1.6f)) : Mathf.Lerp(_l0, _face, Ez(1.12f, 2.62f, s));
            if (s >= 1.3f) h = Mathf.Max(h, _l0);
            float set = Ez(2.45f, 2.8f, s), full = Ez(2.7f, ATTACKS, s);
            _flare = set; _jaw = 44f * full + 10f * Mathf.Sin(s * 40f) * full * 0.3f; _nod = -8f * full; _turn = 0f;
            Lie(h);
            if (s > 2.4f && Mathf.Repeat(s * 26f, 1f) < 0.6f) { sparks.transform.position = segs[(int)(s * 47f) % SEGS].position; sparks.Emit(1); }
            if (s < 1.22f) { float e = Ez(0f, 1.22f, s); eye = R(-2.3f, 1.25f - 0.2f * e, 3.5f - 0.2f * e); look = R(0f, 1.75f - 1.0f * e, 0.9f - 0.7f * e); fov = 62f; }
            else if (s < 1.95f) { float e = Ez(1.22f, 1.95f, s); eye = Q(1.9f, 0.55f, Mathf.Min(4.6f, _far - 0.8f)); look = Q(0f, 3.5f - 0.7f * e, 0f); fov = 68f; }
            else { float e = Ez(1.95f, ATTACKS, s); eye = Q(-0.9f - 0.2f * _g + 0.3f * e, 0.9f + 0.50f * _g, Mathf.Min(3.5f + 0.9f * _g - 0.4f * e, _far - 0.6f)); look = Q(-0.45f - 0.25f * _g, 0.45f + 0.90f * _g, 0.2f); fov = 60f; }
        }

        private void Lets(float s)
        {
            if (Cue(11, true)) { Go(zap, _at + Vector3.up, 1f); }
            Clouds(lumps2, 1f - Ez(1.25f, LANDS, s), t * 25f);
            float shock = s < 0.62f ? 1f : 0f, h = s < 0.66f ? _face : Mathf.Lerp(_face, _l0 + _l1 + 5.5f, Ez(0.66f, LANDS + 0.3f, s));
            _flare = shock; _jaw = 50f * shock + 4f; _nod = shock * 4f * Mathf.Sin(t * 90f); _turn = shock * 3f * Mathf.Sin(t * 70f);
            Lie(h);
            if (shock > 0f)
            {
                for (int i = 0; i < SEGS; i++) segs[i].position += new Vector3(Mathf.Sin(t * 95f + i * 2f), Mathf.Sin(t * 83f + i), Mathf.Cos(t * 89f + i * 3f)) * 0.028f;
                for (int k = 0; k < 2; k++) { sparks.transform.position = segs[(int)(t * 61f + k * 7f) % SEGS].position; sparks.Emit(2); }
                sparks.transform.position = _at + Vector3.up * (1.2f * _g); sparks.Emit(2);
            }
            // Then there's a puddle at their feet, and he's away down it; and the cloud empties itself.
            pool.gameObject.SetActive(s > 0.55f);
            pool.SetPositionAndRotation(_drain + Vector3.up * 0.02f, Quaternion.identity);
            pool.localScale = Vector3.one * Mathf.Max(0.01f, 0.85f * Ez(0.55f, 0.75f, s));
            if (Cue(12, s > 0.86f)) { Go(splash, _drain, 0.9f); spray.transform.position = _drain + Vector3.up * 0.1f; spray.Emit(18); }
            if (Cue(13, s > 0.95f)) { Go(cloudburst, _at, 1f); burst.gameObject.SetActive(true); }
            Falls(s - 0.95f);
            if (Cue(14, s > 1.1f)) { spray.transform.position = _at + Vector3.up * 0.2f; spray.Emit(60); steam.transform.position = _at + Vector3.up * 0.4f; steam.Emit(16); }
            float jolt = s > 1.08f ? 0.10f * Mathf.Exp(-5f * (s - 1.08f)) * Mathf.Sin(s * 66f) : 0.03f * shock * Mathf.Sin(s * 90f), e = Ez(0f, LANDS, s);
            roll = jolt * 16f;
            eye = Q(-0.6f - 0.2f * _g, 0.9f + 0.50f * _g + jolt, Mathf.Min(3.1f + 0.9f * _g + 0.5f * e, _far - 0.6f)); look = Q(-0.45f - 0.25f * _g + 0.3f * e, 0.45f + 0.90f * _g + 0.4f * e, 0.2f); fov = 60f + 6f * e;
        }

        // A column of water: down out of the cloud, and then no more of it.
        private void Falls(float s)
        {
            if (s < 0f) return;
            float k = Ez(-0.05f, 0.09f, s), thin = 1f - Ez(0.45f, 0.85f, s);
            burst.gameObject.SetActive(thin > 0.01f);
            burst.SetPositionAndRotation(_at + Vector3.up * (HOLE * (1f - k)), Quaternion.Euler(0f, t * 160f, 0f));
            burst.localScale = new Vector3((0.7f + 0.35f * _g) * Mathf.Max(0.01f, thin), Mathf.Max(0.01f, k * 1.03f), (0.7f + 0.35f * _g) * Mathf.Max(0.01f, thin));
        }

        private void Leaves(float s)
        {
            roll = 0f;
            over2.gameObject.SetActive(false); burst.gameObject.SetActive(false);
            pool.gameObject.SetActive(s < 0.9f); pool.localScale = Vector3.one * Mathf.Max(0.01f, 0.85f * (1f - Ez(0.5f, 0.9f, s)));
            float stuck = _l0 + _l1 + 6.15f + LONG, h;
            if (Cue(15, true)) { Go(slide, R(0f, 2f, 0f), 1f); spray.transform.position = R(0f, 0.15f, 0f); spray.Emit(16); }
            float from = Mathf.Lerp(_face, _l0 + _l1 + 5.5f, Ez(0.66f, LANDS + 0.3f, LANDS + s));
            h = s < 1.55f ? Mathf.Lerp(from, stuck, Ez(0.05f, 1.55f, s)) : stuck;
            // It's open. It would be. One; two; and
            float a = s - 1.72f, b = s - 2.05f, c = s - 2.40f, pull = (a > 0f ? Mathf.Exp(-9f * a) : 0f) + (b > 0f ? Mathf.Exp(-9f * b) : 0f);
            if (Cue(16, a > 0f)) Go(tug, R(0f, 4.6f, 0f), 1f);
            if (Cue(17, b > 0f)) Go(tug, R(0f, 4.6f, 0f), 1f);
            if (Cue(18, c > 0f)) { Go(pop, R(0f, 4.6f, 0f), 1f); spray.transform.position = R(0f, 4.7f, 0f); spray.Emit(26); weather.Stop(); }
            h += 0.16f * pull + (c > 0f ? 14f * c : 0f);
            _curl = 0f; _open = c > 0f ? 1f - Ez(0f, 0.08f, c) : Ez(0.9f, 1.25f, s);
            _flare = 0f; _jaw = 3f; _nod = 0f; _turn = 0f;
            Lie(h);
            over.position = home + Vector3.up * (HOLE - 0.14f * pull);
            if (s < 1.45f) { float e = Ez(0f, 1.45f, s); eye = R(1.9f - 0.3f * e, 1.0f + 0.2f * e, 4.6f); look = R(0f, 1.6f + 1.5f * e, 0f); fov = 68f; }
            else if (s < 2.62f) { eye = R(0.8f, 2.3f, 3.3f); look = R(0f, 4.35f, 0f); fov = 60f; }
            else { float e = Ez(2.62f, GOES, s); eye = R(-0.8f, 1.25f, 4.8f); look = R(0f, 2.6f - 1.2f * e, 0f); fov = 66f; }
        }

        // A minion's: a small cloud, and a bucketful out of it.
        private void Shower()
        {
            float k = Mathf.Clamp01(t / tHit);
            over2.gameObject.SetActive(t < tHit + 0.5f); over2.position = _at + Vector3.up * 3.2f; over2.localScale = Vector3.one * 0.36f;
            Clouds(lumps2, Ez(0f, 0.5f, k) * (1f - Ez(tHit + 0.1f, tHit + 0.5f, t)), t * 60f);
            if (Cue(0, true)) Go(rush, _at + Vector3.up * 2f, 0.7f);
            float d = t - tHit + 0.12f;
            if (d > 0f)
            {
                float down = Ez(0f, 0.12f, d), thin = 1f - Ez(0.2f, 0.45f, d);
                burst.gameObject.SetActive(thin > 0.01f); burst.SetPositionAndRotation(_at + Vector3.up * (3.1f * (1f - down)), Quaternion.Euler(0f, t * 200f, 0f)); burst.localScale = new Vector3(0.5f * thin + 0.01f, 0.62f * down + 0.01f, 0.5f * thin + 0.01f);
            }
            if (Cue(1, t >= tHit)) { Go(splash, _at, 1f); spray.transform.position = _at + Vector3.up * 0.2f; spray.Emit(24); }
        }
    }
}
