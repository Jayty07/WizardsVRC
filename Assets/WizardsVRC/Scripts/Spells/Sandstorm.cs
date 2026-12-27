using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Sandstorm: a camel plays it (Tools/blender/spells/sandstorm.py, Editor/Spells/SandstormBuilder.cs). 126 to the minute; the first beat falls at FIRST.
    ///   arrival   two palms, a rope of lights, a desk; up he comes behind it and puts the needle down
    ///   display   the speakers thump, the cacti dance, so does the sand. Down at the front somebody small has a sign up: SONG NAME? He's his eyes shut
    ///   attack    one hand up. Quiet... and down
    ///   result    it goes over the lot of them
    ///   exit      he lifts one side of his headphones, and holds up the sleeve. (Oh)
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class Sandstorm : UdonSharpBehaviour
    {
        public const int CARD = 176, MOST = 4, BARS = 9;
        public const float ARRIVES = 3.33f, ATTACKS = 2.3f, LANDS = 1.8f, GOES = 3.8f, QUICK = 1.0f, FIRST = 1.90f, BEAT = 0.476f, G = 0.10f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform dune, camel, jerboa, cactus, pear, beams, wave, top, discL, discR;
        public Transform[] ripples, cones, bars, beam, drifts;
        public Animator plays, asks, dances, bobs;
        public Renderer night;
        public ParticleSystem grains, gale, dust, spit, stars;
        public AudioSource fx, deck;
        public AudioClip beat, drop, build, drum, needle, pops, squeak, scratch, rush, whump, huff, card, oh;

        private Vector3 _x, _to, _side, _mid, _at, _his;
        private float _far, _wide, _size;
        private int _n, _many, _bar, _puff;
        private Material _dim;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _many = Mathf.Min(count, MOST); _mid = Vector3.zero; for (int i = 0; i < _many; i++) _mid += marks[i]; _mid /= Mathf.Max(1, _many); _wide = 0f; for (int i = 0; i < _many; i++) _wide = Mathf.Max(_wide, Vector3.Distance(marks[i], _mid));
            _to = _mid - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _size = 0.70f + 0.42f * girth; _at = R(0f, 0.02f, -0.12f); _his = R(0.86f, G, 1.62f);
            if (_dim == null) _dim = night.material;
            _n = 0; _bar = -1; _puff = -1; roll = 0f; plays.speed = 0f; asks.speed = 0f; dances.speed = 0f; bobs.speed = 0f; Quaternion q = Quaternion.LookRotation(ahead);
            dune.SetPositionAndRotation(home, q); camel.SetPositionAndRotation(_at, q); cactus.SetPositionAndRotation(R(1.82f, G - 0.02f, 1.28f), Quaternion.LookRotation(ahead - _x * 0.25f)); pear.SetPositionAndRotation(R(-1.48f, G - 0.02f, 1.62f), Quaternion.LookRotation(ahead + _x * 0.25f)); beams.SetPositionAndRotation(home, q); night.transform.position = home;
            dune.gameObject.SetActive(!small); camel.gameObject.SetActive(false); jerboa.gameObject.SetActive(false); cactus.gameObject.SetActive(!small); pear.gameObject.SetActive(!small); beams.gameObject.SetActive(!small); night.gameObject.SetActive(!small); wave.gameObject.SetActive(false); for (int i = 0; i < drifts.Length; i++) drifts[i].gameObject.SetActive(false); for (int i = 0; i < beam.Length; i++) beam[i].localScale = Vector3.one * 0.001f;
            deck.volume = 1f; world.SetActive(true);
        }

        public void Shut() { deck.Stop(); world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.50f, tEnd - 0.03f, t); }
        // The bank of sand and what's on it. b: beats since the first one; loud: how much it's all moving; spin: how fast the records go round; dark: how dark it's got.
        private void Bank(float b, float loud, float spin, float dark)
        {
            float off = Off(), s = Mathf.Max(0.01f, Up(t / 0.8f) * off), kick = loud * Mathf.Exp(-5f * Mathf.Repeat(b, 1f)); dune.localScale = Vector3.one * s; cactus.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0.5f, 0.8f, t) * off); pear.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0.6f, 0.9f, t) * off * 0.92f); _dim.SetColor("_Color", new Color(0.07f, 0.03f, 0.14f, dark * Ez(0.1f, 0.8f, t) * off));
            discL.localRotation = Quaternion.Euler(0f, spin, 0f); discR.localRotation = Quaternion.Euler(0f, spin * 0.96f + 80f, 0f);
            for (int i = 0; i < cones.Length; i++) { Vector3 p = cones[i].localPosition; p.z = (i % 2 == 0 ? 0.35f : 0.28f) + 0.075f * kick; cones[i].localPosition = p; }
            for (int i = 0; i < BARS; i++) bars[i].localScale = new Vector3(1f, 0.06f + loud * (0.30f + 0.70f * Mathf.Abs(Mathf.Sin(b * 2.9f + i * 1.9f))) * (0.45f + 0.55f * Mathf.Exp(-3f * Mathf.Repeat(b + 0.13f * (i % 3), 1f))), 1f);
            for (int i = 0; i < ripples.Length; i++) { float r = loud * Mathf.Exp(-4f * Mathf.Repeat(b - 0.16f * i, 1f)); ripples[i].localScale = new Vector3(1f + 0.10f * r, 0.7f + 3.4f * r, 1f + 0.10f * r); ripples[i].localRotation = Quaternion.Euler(0f, 60f * Mathf.Floor(b) * 0.5f, 0f); }
            dances.Play("Dance", 0, Mathf.Repeat(b * 0.5f, 1f) * 0.999f * (loud > 0f ? 1f : 0f)); bobs.Play("Dance", 0, Mathf.Repeat(b * 0.5f + 0.5f, 1f) * 0.999f * (loud > 0f ? 1f : 0f));
            int n = Mathf.FloorToInt(b); if (loud > 0f && n != _puff) { _puff = n; grains.transform.position = R(-0.25f, G, 1.78f); grains.Emit(14); }
        }
        // The lights on top of the speakers, going about. n: how many there are; far: how far they reach.
        private void Lights(float b, float far, float w) { for (int i = 0; i < beam.Length; i++) { float x = (i < 2 ? -1.42f : 1.42f) + (i % 2 == 0 ? -0.16f : 0.16f), a = b * 1.57f + i * 1.3f; if (far <= 0.05f || w <= 0.02f) { beam[i].localScale = Vector3.one * 0.001f; continue; } beam[i].SetPositionAndRotation(R(x, G + 1.80f, 0.16f), Quaternion.LookRotation(Vector3.up * (1.0f + 0.45f * Mathf.Sin(a * 0.7f)) + ahead * (0.75f + 0.5f * Mathf.Cos(a)) + _x * (0.9f * Mathf.Sin(a) + (i < 2 ? 0.25f : -0.25f)))); beam[i].localScale = new Vector3(w, w, far); } }
        private void Camel(string c, float k) { camel.gameObject.SetActive(Off() > 0.25f); camel.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0.25f, 0.8f, Off())); plays.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Fan(string c, float k, float s) { jerboa.gameObject.SetActive(s > 0.02f); jerboa.SetPositionAndRotation(_his, Quaternion.LookRotation(R(0.10f, G, 0f) - R(0.86f, G, 1.62f))); jerboa.localScale = Vector3.one * Mathf.Max(0.01f, s); asks.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }

        // What's on. Two beats a record, till the build-up; a roll for as long as they keep him waiting.
        private void Music(float b) { int n = Mathf.FloorToInt(b); if (n < 0 || n == _bar) return; if (n < 10) { if (n % 2 == 0 || _bar < 0) { deck.transform.position = R(0f, 1.2f, 0.4f); deck.PlayOneShot(beat, 1f); } } else if (n == 10) deck.PlayOneShot(build, 1f); else if (t >= tHold) deck.PlayOneShot(drum, 1f); _bar = n; }

        public void Play()
        {
            if (small) { Quick(); return; }
            float b = (t - FIRST) / BEAT;
            if (t < tShow) Arrives(b);
            else if (t < tHold) Plays(t - tShow, b);
            else if (t < tGo) { Music(b); Bank(b * 2f, 0.7f, t * 300f, 0.50f); Lights(b * 3f, 6f, 1.8f); Camel("Build", Mathf.Repeat(b, 1f)); Fan("Still", Mathf.Repeat(t * 2f, 1f), 1f); Rising(); High(1f, 0f); }
            else if (t < tHit) Drops(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Tells(t - tHit - LANDS);
        }

        private void Rising() { if (Mathf.Repeat(t * 29f, 1f) < 0.7f) { spit.transform.position = R(0f, G, 1.3f); spit.Emit(1); } }
        private void High(float e, float jolt) { eye = R(-0.80f + 0.40f * e, 1.50f + 0.20f * e + jolt, 2.55f - 0.65f * e); look = R(0.06f, 1.74f, 0f); fov = 56f - 3f * e; }

        private void Arrives(float b)
        {
            if (Cue(0, t > 0.98f)) Go(pops, _at + Vector3.up, 1f);
            if (Cue(1, t > 1.40f)) Go(needle, R(0.4f, 1.1f, 0.4f), 1f);
            Music(b); float on = Ez(1.86f, 1.94f, t); Bank(b, on, 300f * Mathf.Max(0f, t - 1.0f) * Ez(1.0f, 1.6f, t), 0.50f); Lights(b, 6f * Ez(1.88f, 2.1f, t), 1.5f);
            if (t > 0.95f) { if (b < 0f) Camel("PopUp", (t - 0.95f) / 0.95f); else Camel("Groove", Mathf.Repeat(b * 0.5f, 1f)); }
            if (t > 2.65f) Fan("Hop", Mathf.Repeat(b, 1f), Up((t - 2.65f) / 0.4f));
            if (t < 0.95f) { float e = Ez(0f, 0.95f, t); eye = R(1.7f - 0.4f * e, 1.7f, 5.3f - 0.5f * e); look = R(0f, 1.35f, -0.2f); fov = 60f; } else if (t < FIRST - 0.02f) { float e = Ez(0.95f, 1.9f, t); eye = R(-0.55f + 0.1f * e, 1.62f, 2.35f - 0.15f * e); look = R(0.02f, 1.50f, 0f); fov = 54f; } else { float e = Ez(1.88f, ARRIVES, t); eye = R(-0.4f + 0.5f * e, 1.35f, 4.75f - 0.25f * e); look = R(0f, 1.42f, 0f); fov = 62f; }
        }

        private void Plays(float s, float b)
        {
            if (_n < 2) _n = 2;
            if (Cue(2, s > 2.42f)) Go(squeak, _his + Vector3.up * 0.5f, 1f);
            Music(b); float up = Ez(3.30f, 4.9f, s); Bank(b * (s < 3.35f ? 1f : 2f), 1f - 0.3f * up, t * 300f, 0.50f); Lights(b * (1f + up), 6f, 1.5f + 0.4f * up);
            if (s < 3.34f) Camel("Groove", Mathf.Repeat(b * 0.5f, 1f)); else { Camel("Build", Mathf.Repeat(b, 1f)); Rising(); }
            Fan("Hop", Mathf.Repeat(b, 1f), 1f);
            if (s < 1.30f) { float e = Ez(0f, 1.3f, s); eye = R(0.85f - 0.55f * e, 1.72f, 1.75f + 0.10f * e); look = R(-0.02f, 1.64f, 0f); fov = 52f; }
            else if (s < 2.40f) { float e = Ez(1.3f, 2.4f, s); eye = R(-2.1f + 1.3f * e, 0.62f, 3.35f + 0.35f * e); look = R(0f, 0.95f, 0.8f); fov = 62f; }
            else if (s < 3.34f) { float e = Ez(2.4f, 3.34f, s); eye = R(0.34f, 1.42f + 0.06f * e, 0.62f); look = R(0.90f, 0.98f, 1.62f); fov = 62f; }
            else High(Ez(3.34f, 5f, s), 0f);
        }

        private void Wave(float z, float tall, float curl) { bool on = tall > 0.02f; wave.gameObject.SetActive(on); if (!on) return; wave.SetPositionAndRotation(home + _to * z + Vector3.up * -0.02f, Quaternion.LookRotation(_to)); wave.localScale = new Vector3(Mathf.Max(0.85f, (_wide + 2.3f) / 3.7f), tall * _size, 0.9f + 0.2f * tall); top.localRotation = Quaternion.Euler(curl, 0f, 0f); }

        private void Drops(float s)
        {
            if (_n < 3) _n = 3; float b = (s - 0.50f) / BEAT; if (Cue(3, true)) deck.Stop();
            if (Cue(4, s > 0.50f)) { deck.transform.position = R(0f, 1.2f, 0.6f); deck.PlayOneShot(drop, 1f); dust.transform.position = R(0f, 0.3f, 1.3f); dust.Emit(10); stars.transform.position = R(0f, 1.3f, 0.5f); stars.Emit(16); }
            if (Cue(5, s > 0.62f)) Go(rush, R(0f, 1f, 1.5f), 1f);
            bool hush = s < 0.50f; Bank(hush ? 0.9f : b, hush ? 0f : 1f, t * 300f, hush ? 0.62f : 0.42f); Lights(hush ? 2f : b * 2f, 6f, hush ? 0f : 2.0f);
            if (s < 0.38f) Camel("Still", s / 0.38f); else if (s < 1.28f) Camel("Slam", (s - 0.38f) / 0.9f); else Camel("Bang", Mathf.Repeat(b, 1f)); if (hush) Fan("Still", s * 2f, 1f); else Fan("Hop", Mathf.Repeat(b, 1f), 1f);
            float run = Mathf.Pow(Mathf.Clamp01((s - 0.56f) / (ATTACKS - 0.56f)), 1.3f), z = Mathf.Lerp(2.4f, _far - 0.6f, run); Wave(z, s > 0.52f ? 0.05f + 0.95f * Ez(0.52f, 1.35f, s) : 0f, -26f + 40f * run);
            if (!hush) { gale.transform.SetPositionAndRotation(home + _to * (z - 1.5f) + Vector3.up * 1.6f, Quaternion.LookRotation(_to)); gale.Emit(3); dust.transform.position = home + _to * (z + 0.8f) + _side * (2.6f * Mathf.Sin(t * 37f)) + Vector3.up * 0.3f; if (Mathf.Repeat(t * 31f, 1f) < 0.6f) dust.Emit(1); }
            if (s < 0.50f) { eye = R(-0.42f, 1.62f, 1.72f); look = R(0.08f, 1.82f, 0f); fov = 52f; }
            else if (s < 1.02f) { float e = Ez(0.5f, 1.02f, s), j = 0.06f * Mathf.Exp(-5f * (s - 0.5f)) * Mathf.Sin(s * 70f); eye = R(-0.42f - 0.5f * e, 1.62f - 0.55f * e + j, 1.72f + 3.0f * e); look = R(0.08f - 0.1f * e, 1.82f - 0.30f * e, 0f); fov = 52f + 12f * e; roll = j * 20f; }
            else if (s < 1.62f) { roll = 0f; eye = home + _to * (_far * 0.52f) + _side * Mathf.Min(5.0f, _wide + 3.7f) + Vector3.up * 1.9f; look = home + _to * (z + 0.9f) + Vector3.up * 1.0f; fov = 66f; }
            else { float e = Ez(1.62f, ATTACKS, s); eye = _mid + _to * (2.3f + 0.35f * _wide) + _side * (1.7f - 0.5f * e) + Vector3.up * (3.75f - 0.05f * e); look = _mid - _to * (1.6f - 0.9f * e) + Vector3.up * 0.9f; fov = Mathf.Clamp(60f + 7f * _wide, 60f, 80f); roll = 1.2f * Mathf.Sin(s * 60f) * e; }
        }

        private void Front(float e, float jolt) { roll = jolt * 14f; float d = Mathf.Min(3.9f + 0.9f * girth + 0.8f * _wide, Mathf.Max(3f, _far - 3.4f)); eye = _mid - _to * (d - 0.3f * e) + _side * (1.2f - 0.4f * e) + Vector3.up * (1.05f + 0.35f * girth + jolt); look = _mid + Vector3.up * (0.95f * _size); fov = Mathf.Clamp(2f * Mathf.Rad2Deg * Mathf.Atan((_wide + 1.5f) / d) * 0.64f, 58f, 78f); }

        private void Lands(float s)
        {
            if (_n < 6) _n = 6; float b = (s + ATTACKS - 0.50f) / BEAT, kick = Mathf.Exp(-5f * Mathf.Repeat(b, 1f));
            if (Cue(6, true)) { Go(whump, _mid, 1f); for (int i = 0; i < _many; i++) { dust.transform.position = marks[i] + Vector3.up * 0.7f; dust.Emit(7); spit.transform.position = marks[i]; spit.Emit(10); } }
            Bank(b, 1f, t * 300f, 0.42f * (1f - 0.4f * Ez(0.2f, 1f, s))); Lights(b * 2f, 6f, 2.0f); Camel("Bang", Mathf.Repeat(b, 1f)); Fan("Hop", Mathf.Repeat(b, 1f), 1f);
            Wave(_far - 0.6f + 3.4f * Mathf.Clamp01(s / 0.55f), 1f - Ez(-0.10f, 0.52f, s), 14f + 50f * Ez(0f, 0.5f, s)); if (s < 0.7f) { gale.transform.SetPositionAndRotation(home + _to * (_far - 3f) + Vector3.up * 1.6f, Quaternion.LookRotation(_to)); gale.Emit(3); }
            for (int i = 0; i < _many; i++) { drifts[i].gameObject.SetActive(true); drifts[i].SetPositionAndRotation(marks[i] - Vector3.up * 0.02f, Quaternion.LookRotation(_to) * Quaternion.Euler(0f, 77f * i, 0f)); float g = Mathf.Max(0.02f, Ez(0f, 0.25f, s)); drifts[i].localScale = new Vector3(g * _size * (1f + 0.05f * kick), g * _size * (0.9f + 0.45f * kick), g * _size * (1f + 0.05f * kick)); if (kick > 0.85f && s > 0.4f) { spit.transform.position = marks[i] + Vector3.up * 0.2f; spit.Emit(1); } }
            Front(Ez(0f, LANDS, s), 0.12f * Mathf.Exp(-5f * s) * Mathf.Sin(s * 60f) + 0.012f * kick);
        }

        private void Tells(float s)
        {
            roll = 0f; if (_n < 7) _n = 7; wave.gameObject.SetActive(false); for (int i = 0; i < _many; i++) { drifts[i].localScale = Vector3.one * (_size * Mathf.Max(0.01f, 1f - Ez(0.2f, 1.2f, s))); if (s > 1.2f) drifts[i].gameObject.SetActive(false); }
            if (Cue(7, true)) { deck.Stop(); Go(scratch, R(0f, 1.1f, 0.4f), 1f); }
            if (Cue(8, s > 0.42f)) Go(huff, camel.position + Vector3.up * 1.7f, 1f);
            if (Cue(9, s > 1.06f)) Go(card, R(-0.2f, 1.4f, 0.4f), 1f);
            if (Cue(10, s > 2.42f)) Go(oh, _his + Vector3.up * 0.5f, 1f);
            Bank(0.95f, 0f, tHit * 300f + 300f * LANDS + 40f * Mathf.Sin(Mathf.Min(1f, s * 4f) * 3f), 0.34f); Lights(3f, 5f, 1.1f * Off()); Camel("Show", s / 1.8f); if (s < 1.95f) Fan("Still", Mathf.Repeat(s * 2f, 1f), 1f); else Fan("Droop", (s - 1.95f) / 1.4f, Ez(0.2f, 0.7f, Off()));
            if (s < 1.02f) { float e = Ez(0f, 1.02f, s); eye = R(-0.62f + 0.1f * e, 1.22f, 3.15f - 0.15f * e); look = R(0.36f, 1.25f, 0.3f); fov = 56f; } else if (s < 2.02f) { float e = Ez(1.02f, 2.02f, s); eye = R(0.02f, 1.74f, 1.75f - 0.12f * e); look = R(-0.14f, 1.60f, 0f); fov = 50f; } else { float e = Ez(2.02f, 3.4f, s); eye = R(0.36f, 1.30f + 0.05f * e, 0.72f); look = R(0.90f, 0.86f, 1.62f); fov = 60f; }
        }

        // A minion's: a small wave, and no music.
        private void Quick()
        {
            float after = t - tHit, run = Mathf.Clamp01(t / QUICK); if (Cue(0, true)) Go(rush, home, 0.5f); Wave(Mathf.Lerp(0.8f, _far - 0.4f, run * run) + 2f * Ez(0f, 0.5f, after), after < 0f ? 0.08f + 0.47f * Ez(0f, 0.5f, t) : 0.55f * (1f - Ez(0f, 0.45f, after)), -20f + 45f * run);
            if (Cue(1, after >= 0f)) { Go(whump, _mid, 0.5f); for (int i = 0; i < _many; i++) { dust.transform.position = marks[i] + Vector3.up * 0.6f; dust.Emit(4); spit.transform.position = marks[i]; spit.Emit(5); } }
        }
    }
}
