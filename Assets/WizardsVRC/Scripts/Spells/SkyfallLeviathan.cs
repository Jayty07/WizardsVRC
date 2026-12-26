using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Skyfall Leviathan: the lighthouse (Tools/blender/spells/skyfall_leviathan.py, Editor/Spells/SkyfallLeviathanBuilder.cs).
    ///   arrival   a sea comes up, with a rock in it, a light on the rock, and a keeper fishing; behind them the mast of some wreck
    ///   display   he has a bite. The rock goes up. It's on the end of something; and here's the something, and that was its mast, and these are its teeth
    ///   attack    down it goes, and the sea's flat. Then there's a shadow round them, getting bigger
    ///   result    it lands on them mouth first, and goes on down through the floor as if that were the sea too
    ///   exit      up bobs the rock. The keeper puts his hat straight and casts again
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SkyfallLeviathan : UdonSharpBehaviour
    {
        public const int CARD = 134;
        public const float ARRIVES = 3.0f, ATTACKS = 3.0f, LANDS = 1.9f, GOES = 3.3f, QUICK = 0.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform beast, jaw, tongue, eyeL, eyeR, finL, finR, mast, isle, beam, keeper, hat, rod, sea, crown, shade;
        public Transform[] stalk, swells;
        public Renderer storm;
        public ParticleSystem pour, spray, foam, rain, bubbles, mist;
        public AudioSource fx, deep;
        public AudioClip waves, horn, bell, swell, roar, splash, crash, fall, gulp, pop, thunder;

        private const float UNDER = -2.42f, UP = 0.80f, BACK = -0.35f;
        private Vector3 _x, _to, _side;
        private float _far, _flash, _s;
        private Material _sky;
        private int _n;
        private Vector3 _isleAt;
        private bool _known;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private Vector3 Q(float u, float y, float v) { return marks[0] + _side * u + Vector3.up * y - _to * v; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= _far;
            _side = Vector3.Cross(Vector3.up, _to);
            _s = 0.80f + 0.25f * girth;
            if (_sky == null) _sky = storm.material;
            _n = 0; _flash = -9f; roll = 0f;
            if (!_known) { _known = true; _isleAt = isle.localPosition; }
            sea.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); sea.gameObject.SetActive(!small);
            storm.gameObject.SetActive(!small); storm.transform.position = home;
            crown.gameObject.SetActive(false); shade.gameObject.SetActive(false);
            beast.localScale = Vector3.one;
            beast.gameObject.SetActive(!small);
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        // In the sea: how far up out of it, how far her nose is down; how wide her mouth; how far back the stalk's laid (0: out in front of her).
        private void Float(float up, float nose, float gape, float laid)
        {
            beast.localScale = Vector3.one;
            beast.SetPositionAndRotation(R(0f, up + 0.05f * Mathf.Sin(t * 1.3f), BACK), Quaternion.LookRotation(ahead) * Quaternion.Euler(nose + 2f * Mathf.Sin(t * 0.9f), 0f, 2.5f * Mathf.Sin(t * 1.1f)));
            Face(gape, laid);
            // (sitting low, the rock's clear of the water though what it's on the end of isn't)
            isle.localPosition = _isleAt + Vector3.up * (0.42f * Mathf.Clamp01(1f - (up - UNDER) / 1.2f) * (up < UNDER - 1f ? 0.6f : 1f));
        }

        private void Face(float gape, float laid)
        {
            jaw.localRotation = Quaternion.Euler(gape, 0f, 0f);
            tongue.localRotation = Quaternion.Euler(-gape * 0.35f + 3f * Mathf.Sin(t * 5f), 4f * Mathf.Sin(t * 3f), 0f);
            for (int i = 0; i < 4; i++) stalk[i].localRotation = Quaternion.Euler(3f * Mathf.Sin(t * 1.7f - i * 0.7f) - (i == 0 ? 78f : i == 1 ? 40f : 16f) * laid, 0f, 4f * Mathf.Sin(t * 1.3f - i * 0.6f));
            finL.localRotation = Quaternion.Euler(0f, 0f, 16f * Mathf.Sin(t * 2.4f)); finR.localRotation = Quaternion.Euler(0f, 0f, -16f * Mathf.Sin(t * 2.4f));
            eyeL.localRotation = Quaternion.Euler(9f * Mathf.Sin(t * 1.9f), 22f * Mathf.Sin(t * 1.3f), 0f); eyeR.localRotation = Quaternion.Euler(-7f * Mathf.Sin(t * 1.5f), 20f * Mathf.Sin(t * 1.7f + 1f), 0f);
            mast.localRotation = Quaternion.Euler(2f * Mathf.Sin(t * 1.1f), 0f, 2f * Mathf.Sin(t * 0.8f));
            beam.localRotation = Quaternion.Euler(0f, t * 95f, 0f);
        }

        // What he's doing on his rock. pull: he has something; up: he's off his seat; wave
        private void Man(float pull, float up, float look_, float wave)
        {
            keeper.localRotation = Quaternion.Euler(-14f * pull, 0f, 10f * wave * Mathf.Sin(t * 11f));
            hat.localRotation = Quaternion.Euler(-10f * pull + 5f * Mathf.Sin(t * 1.3f), look_, 12f * wave * Mathf.Sin(t * 9f));
            rod.localRotation = Quaternion.Euler(-38f * pull + 6f * Mathf.Sin(t * 1.5f) - 60f * wave, 12f * pull * Mathf.Sin(t * 31f), 0f);
            keeper.localScale = Vector3.one * (1f + 0.08f * up);
        }

        public void Play()
        {
            if (small) { Sprat(); return; }
            float off = Ez(tEnd - 0.75f, tEnd - 0.05f, t), full = Ez(0f, 0.6f, t) * (1f - off);
            sea.localScale = new Vector3(0.3f + 0.7f * full, 1f, 0.3f + 0.7f * full);
            sea.position = home + Vector3.up * (-0.34f * (1f - full));
            float rough = 1f + 1.2f * Ez(tShow + 1.2f, tShow + 2.2f, t) * (1f - Ez(tGo + 0.8f, tGo + 1.8f, t));
            for (int i = 0; i < 4; i++) { swells[i].localPosition = Vector3.up * ((0.035f * rough + 0.01f * i) * Mathf.Sin(t * 1.9f - i * 1.1f)); swells[i].localRotation = Quaternion.Euler(1.3f * rough * Mathf.Sin(t * 1.5f + i), (i % 2 == 0 ? 7f : -7f) * t, 1.3f * rough * Mathf.Cos(t * 1.7f + i * 2f)); }
            float lit = Mathf.Max(0f, 1f - (t - _flash) / 0.18f);
            _sky.SetColor("_Color", lit > 0f ? new Color(0.86f, 0.92f, 1f, 0.5f * lit) : new Color(0.04f, 0.08f, 0.20f, 0.56f * Ez(0.1f, 0.9f, t) * (1f - off)));
            if (t > 0.6f && t < tEnd - 0.9f) { rain.transform.position = (t > tGo + 0.95f && t < tHit + LANDS ? marks[0] : home) + Vector3.up * 5f; if (!rain.isPlaying) rain.Play(); } else if (rain.isPlaying) rain.Stop();
            if (t < tShow) Arrives();
            else if (t < tHold) Bites(t - tShow);
            else if (t < tGo) { Float(UP, -6f, 16f + 6f * Mathf.Sin(t * 1.6f), 0f); Man(0f, 0f, 20f * Mathf.Sin(t), 1f); Drips(0.3f); }
            else if (t < tHit) Dives(t - tGo);
            else if (t < tHit + LANDS) Swallows(t - tHit);
            else Bobs(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, true)) { deep.transform.position = home; deep.PlayOneShot(waves, 1f); }
            if (Cue(1, t > 0.75f)) Go(horn, isle.position, 1f);
            if (Cue(2, t > 1.75f)) { _flash = t; Go(thunder, home + Vector3.up * 6f - ahead * 4f, 0.6f); }
            if (Cue(3, t > 2.2f)) Go(bell, isle.position, 1f);
            Float(Mathf.Lerp(UNDER - 1.5f, UNDER, Ez(0.15f, 1.1f, t)), 0f, 0f, 0f);
            Man(0f, 0f, 26f * Mathf.Sin(t * 1.4f), 0f);
            if (Mathf.Repeat(t * 5f, 1f) < 0.3f) { foam.transform.position = isle.position - Vector3.up * 0.1f; foam.Emit(1); }
            if (t < 1.35f) { float e = Ez(0f, 1.35f, t); eye = R(1.6f - 0.7f * e, 0.75f - 0.15f * e, 4.7f); look = R(0f, 0.55f + 0.1f * e, 1.0f); fov = 56f; }
            else { float e = Ez(1.35f, 3f, t); eye = R(-0.75f + 0.35f * e, 0.42f, 3.45f - 0.1f * e); look = R(-0.02f, 0.62f, 1.45f); fov = 42f; }
        }

        private void Bites(float s)
        {
            float bite = s < 1.5f ? Ez(0.72f, 0.80f, s) : 1f - Ez(2.6f, 3.0f, s), up = Mathf.Clamp01((s - 1.45f) / 1.55f); up = up * up * (3f - 2f * up);
            float open = Ez(2.85f, 3.2f, s) * (1f - 0.75f * Ez(4.1f, 4.6f, s));
            if (Cue(4, s > 0.72f)) { Go(pop, rod.position, 0.8f); }
            if (Cue(5, s > 1.1f)) { deep.PlayOneShot(swell, 1f); }
            if (Cue(6, s > 2.05f)) { Go(splash, home, 1f); spray.transform.position = R(0f, 0.2f, 0.4f); spray.Emit(50); }
            if (Cue(7, s > 2.92f)) { Go(roar, R(0f, 1f, 0.8f), 1f); _flash = t; mist.transform.position = R(0f, 0.6f, 1.0f); mist.Emit(14); }
            Float(Mathf.Lerp(UNDER, UP, up) + 0.10f * Mathf.Sin(up * Mathf.PI * 2f) * (up < 1f ? 1f : 0f), -14f * Mathf.Sin(up * Mathf.PI) - 12f * open, 4f + 40f * open + 3f * open * Mathf.Sin(t * 40f), 0f);
            Man(bite, up, s < 1.5f ? 10f : 0f, Ez(3.9f, 4.2f, s));
            Drips(Ez(1.7f, 2.2f, s) * (1f - 0.7f * Ez(3.2f, 4.4f, s)));
            if (s < 1.45f) { float e = Ez(0f, 1.45f, s); eye = R(-0.10f + 1.0f * e, 0.46f, 3.35f - 0.15f * e); look = R(0.12f, 0.55f, 1.55f); fov = 40f; }
            else if (s < 2.82f) { float e = Ez(1.45f, 2.82f, s); eye = R(0.9f + 0.7f * e, 0.55f + 0.75f * e, 3.9f + 1.4f * e); look = R(0f, 0.75f + 1.25f * e, 1.1f - 0.9f * e); fov = 56f + 16f * e; }
            else if (s < 3.95f) { float e = Ez(2.82f, 3.95f, s); eye = R(0.15f, 0.85f, 4.8f - 0.4f * e); look = R(0f, 1.45f, 0.3f); fov = 68f; roll = 1.5f * Mathf.Sin(s * 50f) * open * (1f - e); }
            else { float e = Ez(3.95f, 5f, s); eye = R(-2.5f + 0.4f * e, 1.9f, 4.8f); look = R(0f, 1.95f, 0.3f); fov = 68f; roll = 0f; }
        }

        // The sea coming off her.
        private void Drips(float much)
        {
            if (Mathf.Repeat(t * 47f, 1f) > much) return;
            float a = Mathf.Repeat(t * 71.3f, 6.283f), r = 1.35f;
            pour.transform.position = R(Mathf.Sin(a) * r, 0.9f + 0.4f * Mathf.Sin(a * 3f), BACK - 0.4f + Mathf.Cos(a) * r); pour.Emit(3);
            foam.transform.position = R(Mathf.Sin(a) * 1.7f, 0.12f, BACK - 0.3f + Mathf.Cos(a) * 1.7f); foam.Emit(1);
        }

        private void Wash(Vector3 p, float since, float size)
        {
            float up = Ez(0f, 0.14f, since) * (1f - Ez(0.35f, 1.0f, since));
            crown.gameObject.SetActive(up > 0.01f);
            crown.SetPositionAndRotation(p - Vector3.up * 0.05f, Quaternion.Euler(0f, 40f, 0f));
            crown.localScale = new Vector3(size * (0.85f + 0.35f * since), size * Mathf.Max(0.01f, up), size * (0.85f + 0.35f * since));
        }

        private void Dives(float s)
        {
            if (_n < 8) _n = 8;
            if (Cue(8, s > 0.40f)) { Go(splash, home, 1f); spray.transform.position = R(0f, 0.2f, 0.4f); spray.Emit(60); }
            if (Cue(9, s > 1.05f)) Go(fall, marks[0] + Vector3.up * 5f, 1f);
            float h = 1.02f * _s;       // (how high her root is when her teeth are on the floor)
            if (s < 1.15f)
            {
                float d = Mathf.Clamp01((s - 0.12f) / 0.95f);
                Float(UP + 0.45f * Mathf.Sin(Mathf.Clamp01(s / 0.4f) * Mathf.PI) - 6.2f * d * d, 58f * Ez(0.1f, 0.75f, s) - 12f * Mathf.Sin(Mathf.Clamp01(s / 0.3f) * Mathf.PI), 20f * (1f - Ez(0f, 0.3f, s)), 0.8f * Ez(0.3f, 0.8f, s));
                Man(0f, 1f, 0f, 1f);
                Wash(home, s - 0.40f, 1.55f);
            }
            else
            {
                // Out of the sky. She's nose down with her back to us, and the rock streams out behind.
                float d = Mathf.Clamp01((s - 1.45f) / (ATTACKS - 1.45f));
                crown.gameObject.SetActive(false);
                beast.localScale = Vector3.one * _s;
                beast.SetPositionAndRotation(marks[0] + Vector3.up * Mathf.Lerp(11f, h, d * d), Quaternion.LookRotation(Vector3.down, Quaternion.AngleAxis(24f, Vector3.up) * -_to));
                Face(16f + 40f * Ez(0.2f, 0.75f, d), 1f);
                Man(0f, 1f, 0f, 1f);
            }
            float dark = Ez(1.0f, ATTACKS, s);
            shade.gameObject.SetActive(s > 1.0f);
            shade.position = marks[0] + Vector3.up * 0.035f; shade.localScale = Vector3.one * (0.2f + 1.5f * _s * dark);
            if (s < 1.02f) { eye = R(-3.4f, 1.15f, 3.3f); look = R(0f, 1.6f - 0.7f * Ez(0.3f, 1f, s), 0.1f); fov = 68f; }
            else if (s < 1.75f) { float e = Ez(1.02f, 1.75f, s); eye = Q(1.5f, 0.75f, Mathf.Min(3.5f + 0.4f * girth, _far - 0.5f) - 0.2f * e); look = Q(0f, 1.05f * girth, 0f); fov = 56f; }
            else if (s < 2.45f) { eye = Q(0.95f, 0.30f, 1.5f + 0.35f * girth); look = Q(0f, 4.4f, 0.1f); fov = 78f; }
            else { eye = Q(-1.0f, 1.1f, Mathf.Min(4.4f + 0.6f * girth, _far - 0.3f)); look = Q(0f, 1.5f * _s, 0f); fov = 68f; }
        }

        private void Swallows(float s)
        {
            float h = 1.02f * _s, d = Mathf.Clamp01((s - 0.10f) / 0.62f);
            if (Cue(10, true)) { Go(gulp, marks[0] + Vector3.up, 1f); deep.transform.position = marks[0]; deep.PlayOneShot(crash, 1f); }
            if (Cue(11, s > 0.10f)) { spray.transform.position = marks[0] + Vector3.up * 0.3f; spray.Emit(110); mist.transform.position = marks[0] + Vector3.up * 0.5f; mist.Emit(20); }
            if (Cue(12, s > 0.78f)) { Go(pop, marks[0], 0.8f); bubbles.transform.position = marks[0] + Vector3.up * (1.6f * girth); bubbles.Emit(16); }
            beast.gameObject.SetActive(d < 1f);
            beast.localScale = Vector3.one * _s;
            beast.SetPositionAndRotation(marks[0] + Vector3.up * Mathf.Lerp(h, -4.4f * _s, d * (0.35f + 0.65f * d)), Quaternion.LookRotation(Vector3.down, Quaternion.AngleAxis(24f + 30f * d, Vector3.up) * -_to));
            Face(56f * (1f - Ez(0f, 0.09f, s)), 1f);
            Man(0f, 1f, 0f, 1f);
            Wash(marks[0], s - 0.06f, 1.25f * _s);
            shade.localScale = Vector3.one * (1.7f * _s * (1f - Ez(0.5f, 1.0f, s)) + 0.01f); shade.gameObject.SetActive(s < 1f);
            float jolt = 0.16f * Mathf.Exp(-4f * s) * Mathf.Sin(s * 62f), e = Ez(0.5f, LANDS, s);
            roll = jolt * 15f;
            eye = Q(-1.0f + 0.4f * e, 1.1f + jolt, Mathf.Min(4.4f + 0.6f * girth, _far - 0.3f) - 0.8f * e); look = Q(0f, 1.5f * _s - 0.3f * e, 0f); fov = 68f - 6f * e;
        }

        private void Bobs(float s)
        {
            roll = 0f;
            crown.gameObject.SetActive(false); shade.gameObject.SetActive(false);
            beast.gameObject.SetActive(true);
            // Like a cork.
            float off = Ez(GOES - 0.75f, GOES - 0.1f, s), k = s - 0.35f, up = k < 0f ? UNDER - 1.6f : UNDER - 1.6f * Mathf.Exp(-3.6f * k) * Mathf.Cos(k * 8f);
            if (Cue(13, k > 0.12f)) { Go(pop, isle.position, 1f); Go(splash, isle.position, 0.4f); spray.transform.position = isle.position; spray.Emit(22); deep.transform.position = home; deep.PlayOneShot(waves, 0.7f); }
            if (Cue(14, s > 1.6f)) Go(bell, isle.position, 0.9f);
            Float(up - 1.7f * off, 0f, 0f, 0f);
            float fuss = Ez(0.9f, 1.0f, s) * (1f - Ez(1.5f, 1.7f, s));
            Man(0.5f * fuss, 0f, 40f * fuss * Mathf.Sin(t * 16f), 0f);
            if (s > 0.9f && s < 2f && Mathf.Repeat(t * 6f, 1f) < 0.3f) { bubbles.transform.position = R(0.35f * Mathf.Sin(t * 9f), 0.2f, 0.9f); bubbles.Emit(1); }
            if (s < 0.95f) { eye = R(0.9f, 0.65f, 4.6f); look = R(0f, 0.7f, 1.2f); fov = 54f; }
            else if (s < 2.3f) { float e = Ez(0.95f, 2.3f, s); eye = R(0.80f - 0.35f * e, 0.42f, 3.30f + 0.1f * e); look = R(0.14f, 0.55f, 1.5f); fov = 38f; }
            else { float e = Ez(2.3f, GOES, s); eye = R(-1.0f, 1.0f + 0.7f * e, 4.9f); look = R(0f, 0.55f, 0.8f); fov = 56f; }
        }

        // A minion's: a small one. It's the same everywhere: she comes down on them out of nowhere.
        private void Sprat()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit, d = Mathf.Clamp01(after / 0.4f), s = 0.42f;
            beast.gameObject.SetActive(k > 0.15f && d < 1f);
            beast.localScale = Vector3.one * s;
            beast.SetPositionAndRotation(marks[0] + Vector3.up * (after < 0f ? Mathf.Lerp(5.5f, 1.4f, k * k) : Mathf.Lerp(1.4f, -2f, d * d)), Quaternion.LookRotation(Vector3.down, Quaternion.AngleAxis(24f, Vector3.up) * -_to));
            Face(after < 0f ? 16f + 36f * k : 0f, 1f); Man(0f, 0f, 0f, 1f);
            shade.gameObject.SetActive(after < 0.4f); shade.position = marks[0] + Vector3.up * 0.035f; shade.localScale = Vector3.one * (0.1f + 0.6f * k);
            if (Cue(0, true)) Go(fall, marks[0] + Vector3.up * 3f, 0.5f);
            if (Cue(1, after >= 0f)) { Go(splash, marks[0], 0.9f); spray.transform.position = marks[0] + Vector3.up * 0.3f; spray.Emit(30); }
            if (after > 0f) Wash(marks[0], after, 0.55f);
        }
    }
}
