using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Celestial Bloom: five more minutes (Tools/blender/spells/celestial_bloom.py, Editor/Spells/CelestialBloomBuilder.cs).
    ///   arrival   a garden wall with a round door in it, and the moon in the door. A caterpillar finishes its leaf, yawns, does itself up in a quilt;
    ///             and the moon goes round, and round, and the leaves come down, and the snow, and the petals
    ///   display   the alarm. The zip. Wings, rather crumpled, then not; the moon behind her. The clock's dealt with
    ///   attack    up, and she shakes the stars off them; they come down one to a friend
    ///   result    lamps have come up to catch them: they light, one from the next
    ///   exit      the clock comes back along the branch. She winds it. She's got till next year
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class CelestialBloom : UdonSharpBehaviour
    {
        public const int CARD = 233;
        public const float ARRIVES = 4.2f, ATTACKS = 3.0f, LANDS = 2.4f, GOES = 3.8f, QUICK = 0.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform garden, wall, tree, moon, grub, bag, flapL, flapR, zip, clock, hand, hammer, key, moth;
        public Transform[] stars, cups, stalks, glows;
        public Animator eats, flies;
        public Renderer night;
        public ParticleSystem petals, leaves, snow, sparkle, dust, hearts, fireflies, rings, zeds, halos;
        public AudioSource fx, air;
        public AudioClip crickets, munch, yawn, wrap, years, alarm, tap, unzip, unfold, flap, shed, lamps, winds;

        private Vector3 _x, _to, _mid;
        private int _n;
        private Material _dim;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _mid = Vector3.zero; int n = Mathf.Max(1, Mathf.Min(4, count)); for (int i = 0; i < n; i++) _mid += marks[i] / n;
            _to = _mid - home; _to.y = 0f; _to = _to.magnitude > 0.5f ? _to.normalized : -ahead;
            if (_dim == null) _dim = night.material;
            _n = 0; roll = 0f;
            garden.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); garden.gameObject.SetActive(!small); night.gameObject.SetActive(!small); night.transform.position = home;
            moon.gameObject.SetActive(!small); clock.gameObject.SetActive(!small); grub.gameObject.SetActive(!small); bag.gameObject.SetActive(false); moth.gameObject.SetActive(false);
            for (int i = 0; i < 4; i++) { stars[i].gameObject.SetActive(false); cups[i].gameObject.SetActive(false); }
            eats.speed = 0f; flies.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t); }

        private void Garden(float dark)
        {
            float off = Off(); garden.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * off);
            wall.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.08f) / 0.7f)), 1f); tree.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.2f) / 0.75f)), 1f);
            _dim.SetColor("_Color", new Color(0.05f, 0.07f, 0.22f, dark * Ez(0.05f, 0.7f, t) * off));
            if (t > 0.8f && off >= 1f && Mathf.Repeat(t * 5f, 1f) < 0.10f) { fireflies.transform.position = R(1.8f * Mathf.Sin(t * 5f), 0.7f + 0.5f * Mathf.Sin(t * 3f), 0.6f * Mathf.Cos(t * 7f)); fireflies.Emit(1); }
        }

        // Where the moon's got to: 0 behind the left of the wall, 0.5 in the middle of the door, 1 behind the right of it.
        private void Moon(float u, float big) { float a = Mathf.Lerp(-1.45f, 1.45f, u); moon.SetPositionAndRotation(R(1.75f * Mathf.Sin(a), 0.62f + 0.86f * Mathf.Cos(a), -1.95f), Quaternion.LookRotation(ahead)); moon.localScale = Vector3.one * (big * Mathf.Max(0.01f, Ez(0.3f, 0.8f, t) * Off())); }

        // On its two feet, on the branch. x along it.
        private void Clock(float x, float up, float shake, float turned) { clock.gameObject.SetActive(true); clock.SetPositionAndRotation(R(x, Mathf.Lerp(2.555f, 2.625f, Mathf.InverseLerp(0.3f, 0.95f, x)) + up, -0.77f), Quaternion.LookRotation(ahead - _x * 0.25f) * Quaternion.Euler(0f, 0f, 9f * shake)); clock.localScale = Vector3.one * (0.92f * Mathf.Max(0.01f, Up((t - 0.6f) / 0.4f) * Off())); hammer.localRotation = Quaternion.Euler(0f, 0f, 34f * shake); hand.localRotation = Quaternion.Euler(0f, 0f, turned); }
        private void Moth(string clip, float k, Vector3 at, float s) { moth.gameObject.SetActive(s > 0.01f); moth.SetPositionAndRotation(at, Quaternion.LookRotation(ahead)); moth.localScale = Vector3.one * Mathf.Max(0.01f, s); flies.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Bag(float turn, float swing, float open) { bag.gameObject.SetActive(true); bag.SetPositionAndRotation(R(0.10f, 2.47f, -0.75f), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, turn, swing)); flapL.localRotation = Quaternion.Euler(0f, 62f * open, 0f); flapR.localRotation = Quaternion.Euler(0f, -62f * open, 0f); }

        public void Play()
        {
            if (small) { Spark(); return; }
            if (t < tShow) { Garden(0.70f); Arrives(); }
            else if (t < tHold) { Garden(0.70f); Rises(t - tShow); }
            else if (t < tGo) { Garden(0.70f); Moon(0.5f, 1.0f); Moth("Hover", ((t - tHold) / 1.1f) % 1f, R(0f, 1.10f, -0.25f), 1f); Empty(1f); clock.gameObject.SetActive(false); Glitter(6f); }
            else if (t < tHit) { Garden(0.70f); Sheds(t - tGo); }
            else if (t < tHit + LANDS) { Garden(0.70f); Lamps(t - tHit); }
            else { Garden(0.70f); Winds(t - tHit - LANDS); }
        }

        private void Empty(float k) { Bag(0f, 3f * Mathf.Sin(t * 1.7f), 1f); bag.localScale = new Vector3(0.86f, 0.94f, 0.86f) * Mathf.Max(0.01f, k); zip.localPosition = new Vector3(0f, -0.98f, 0.17f); }
        private void Glitter(float n) { if (Mathf.Repeat(t * n, 1f) < 0.4f) { dust.transform.position = moth.position + Vector3.up * 0.7f + _x * (1.1f * Mathf.Sin(t * 17f)) + Vector3.up * (0.4f * Mathf.Cos(t * 11f)); dust.Emit(1); } }

        private void Arrives()
        {
            if (Cue(0, true)) { air.transform.position = R(0f, 1f, 1f); air.PlayOneShot(crickets, 1f); }
            if (Cue(1, t > 0.75f)) Go(munch, R(0f, 2.9f, -0.7f), 1f);
            if (Cue(2, t > 1.62f)) Go(yawn, R(0f, 3f, -0.7f), 1f);
            if (Cue(3, t > 2.30f)) { Go(wrap, R(0.1f, 2f, -0.7f), 1f); sparkle.transform.position = R(0.1f, 2.1f, -0.6f); sparkle.Emit(10); }
            if (Cue(4, t > 2.62f)) Go(years, R(0f, 1.6f, -0.5f), 1f);
            float y = Mathf.Clamp01((t - 2.62f) / 1.5f), gone = y * y * (3f - 2f * y);
            Moon(t < 2.62f ? Mathf.Lerp(0.20f, 0.5f, Ez(0.2f, 1.6f, t)) : gone >= 1f ? 0.5f : Mathf.Repeat(0.5f + 3f * gone, 1f), 0.62f); Clock(0.66f, 0f, 0f, -360f * gone);
            if (t < 2.42f) { grub.gameObject.SetActive(true); grub.SetPositionAndRotation(R(0.02f, 2.565f, -0.80f), Quaternion.LookRotation(ahead + _x * 0.1f)); grub.localScale = new Vector3(1f, 1f - 0.6f * Ez(2.28f, 2.42f, t), 1f) * (0.72f * Mathf.Max(0.01f, Up((t - 0.45f) / 0.4f))); if (t < 1.55f) eats.Play("Munch", 0, Mathf.Repeat(t / 1.2f, 1f) * 0.999f); else eats.Play("Yawn", 0, Mathf.Clamp01((t - 1.55f) / 0.85f) * 0.999f); }
            else grub.gameObject.SetActive(false);
            if (t > 2.30f) { float w = Up((t - 2.30f) / 0.4f); Bag(720f * (1f - Ez(2.30f, 2.72f, t)), 5f * Mathf.Sin(t * 6f) * (1f - y) + 1.5f * Mathf.Sin(t * 21f) * y * (1f - y) * 4f, 0f); bag.localScale = new Vector3(0.86f, 0.94f * Mathf.Max(0.01f, w), 0.86f); zip.localPosition = new Vector3(0f, -0.12f, 0.17f); }
            // Summer; and the leaves; and the snow; and it's spring.
            if (y > 0.05f && y < 0.98f) { ParticleSystem p = gone < 0.42f ? leaves : gone < 0.80f ? snow : petals; for (int i = 0; i < 2; i++) { p.transform.position = R(1.7f * Mathf.Sin(t * 61f + i * 2f), 2.7f, 0.3f + 0.8f * Mathf.Cos(t * 47f + i)); p.Emit(1); } }
            if (t < 0.95f) { float e = Ez(0f, 0.95f, t); eye = R(0.7f - 0.3f * e, 1.5f, 4.8f); look = R(0f, 1.62f, -0.7f); fov = 60f; }
            else if (t < 2.62f) { float e = Ez(0.95f, 2.62f, t); eye = R(0.55f, 2.72f - 0.15f * Ez(2.2f, 2.5f, t), 1.0f); look = R(0.14f, 2.80f - 0.45f * Ez(2.2f, 2.5f, t), -0.78f); fov = 48f + 4f * e; }
            else { float e = Ez(2.62f, ARRIVES, t); eye = R(0.1f, 1.55f, 3.35f + 0.25f * e); look = R(0.05f, 1.72f, -0.9f); fov = 56f; }
        }

        private void Rises(float s)
        {
            if (_n < 5) _n = 5;
            if (Cue(5, s > 0.05f)) Go(alarm, clock.position, 1f);
            if (Cue(6, s > 1.10f)) Go(unzip, R(0.1f, 2f, -0.5f), 1f);
            if (Cue(7, s > 1.62f)) { Go(alarm, clock.position, 0.55f); }
            if (Cue(8, s > 2.35f)) { air.transform.position = R(0f, 1.8f, 0f); air.PlayOneShot(unfold, 1f); }
            if (Cue(9, s > 4.12f)) { Go(flap, R(0f, 1.8f, 0f), 1f); }
            if (Cue(10, s > 4.20f)) { Go(tap, clock.position, 1f); sparkle.transform.position = clock.position + Vector3.up * 0.2f; sparkle.Emit(6); }
            if (Cue(11, s > 4.78f)) Go(tap, R(3.2f, 0.2f, -1f), 0.6f);
            Moon(0.5f, Mathf.Lerp(0.62f, 1.0f, Ez(2.3f, 3.5f, s)));
            // It's a good clock. It's a very good clock.
            bool on = s > 0.05f && s < 4.2f; float shake = on ? Mathf.Sin(t * 150f) : 0f, bounce = on ? 0.05f * Mathf.Abs(Mathf.Sin(t * 23f)) : 0f;
            if (s < 4.2f) { Clock(0.66f, bounce, shake, 0f); if (on && Mathf.Repeat(t * 12f, 1f) < 0.3f) { rings.transform.position = clock.position + Vector3.up * 0.38f; rings.Emit(1); } }
            else { float u = (s - 4.2f) / 0.6f; if (u < 1f) { Clock(0.66f, 0f, 0f, 0f); clock.position = R(0.66f + 2.9f * u, 2.6f + 1.2f * u - 3.2f * u * u, -0.77f + 0.3f * u); clock.rotation = Quaternion.LookRotation(ahead) * Quaternion.Euler(300f * u, 0f, -900f * u); } else clock.gameObject.SetActive(false); }
            float rip = Ez(1.10f, 1.52f, s), open = Up((s - 1.50f) / 0.4f), cross = s < 1.5f ? Mathf.Sin(s * 19f) * 7f * Ez(0.25f, 0.5f, s) : 3f * Mathf.Sin(s * 5f);
            if (s < 1.5f) { Bag(0f, cross, 0f); bag.localScale = new Vector3(0.86f + 0.05f * Mathf.Sin(s * 31f) * Ez(0.3f, 0.6f, s), 0.94f, 0.86f); zip.localPosition = new Vector3(0f, Mathf.Lerp(-0.12f, -0.98f, rip), 0.17f + 0.13f * Mathf.Sin(rip * Mathf.PI)); } else { Empty(1f); flapL.localRotation = Quaternion.Euler(0f, 62f * open, 0f); flapR.localRotation = Quaternion.Euler(0f, -62f * open, 0f); }
            if (s > 1.5f)
            {
                float u = Ez(1.75f, 3.1f, s); Vector3 at = Vector3.Lerp(R(0.10f, 1.52f, -0.62f), R(0f, 1.10f, -0.25f), u) + Vector3.up * (0.12f * Mathf.Sin(u * Mathf.PI));
                if (s < 4.0f) Moth("Out", (s - 1.5f) / 2.5f, at, Mathf.Lerp(0.72f, 1f, Ez(1.5f, 2.6f, s)));
                else { float up = Ez(4.0f, 4.16f, s) * (1f - Ez(4.3f, 4.8f, s)); Moth("Hover", Mathf.Repeat((s - 5f) / 1.1f + 10f, 1f), at + (_x * 0.10f + Vector3.up * 0.62f) * up, 1f); }
                if (s > 2.6f) Glitter(6f); if (s > 2.4f && s < 3.4f && Mathf.Repeat(s * 14f, 1f) < 0.5f) { sparkle.transform.position = at + Vector3.up * 0.7f + _x * (1.2f * (s - 2.4f) * Mathf.Sin(s * 40f)); sparkle.Emit(1); }
            }
            if (s < 0.95f) { eye = R(0.42f, 2.62f, 0.55f); look = R(0.50f, 2.66f, -0.78f); fov = 46f; }
            else if (s < 1.62f) { eye = R(-0.35f, 1.92f, 1.10f); look = R(0.10f, 1.98f, -0.75f); fov = 46f; }
            else if (s < 2.75f) { float e = Ez(1.62f, 2.75f, s); eye = R(0.42f - 0.2f * e, 1.95f, 1.35f + 0.9f * e); look = R(0.06f, 2.02f - 0.15f * e, -0.6f); fov = 48f; }
            else if (s < 4.02f) { float e = Ez(2.75f, 4.02f, s); eye = R(0f, 1.30f, 3.4f + 0.9f * e); look = R(0f, 1.72f, -0.4f); fov = 56f; }
            else { eye = R(-0.5f, 1.62f, 3.5f); look = R(0.32f, 2.0f, -0.5f); fov = 58f; }
        }

        private Vector3 Fall(int i, float u) { Vector3 a = R(0.8f * (i % 2 == 0 ? 1f : -1f) * (0.5f + 0.4f * (i / 2)), 2.75f, -0.1f), b = marks[i] + Vector3.up * 1.05f; return Vector3.Lerp(a, b, u) + Vector3.up * (1.7f * 4f * u * (1f - u)); }

        private void Sheds(float s)
        {
            if (_n < 12) _n = 12;
            if (Cue(12, s > 0.10f)) Go(flap, moth.position + Vector3.up, 1f);
            if (Cue(13, s > 0.42f)) { air.transform.position = moth.position + Vector3.up; air.PlayOneShot(shed, 1f); }
            if (Cue(14, s > 1.46f)) { for (int i = 0; i < 9; i++) { sparkle.transform.position = R(1.3f * Mathf.Sin(i * 0.8f - 3f), 2.3f + 0.5f * Mathf.Cos(i * 1.7f), -0.1f); sparkle.Emit(5); dust.transform.position = sparkle.transform.position; dust.Emit(5); } }
            Moon(0.5f, 1.0f); Empty(1f); clock.gameObject.SetActive(false); Moth(s < 2.8f ? "Shed" : "Hover", s < 2.8f ? s / 2.801f : Mathf.Repeat((s - 2.8f) / 1.1f, 1f), R(0f, 1.10f, -0.25f), 1f); Glitter(s > 1.3f ? 16f : 7f);
            for (int i = 0; i < 4 && i < count; i++)
            {
                float from = 1.46f + 0.04f * i, u = Mathf.Clamp01((s - from) / (ATTACKS - from)); Grown(i, i, Mathf.Clamp01((s - 1.75f - 0.05f * i) / 0.8f), 0f, 1f);
                stars[i].gameObject.SetActive(u > 0f); if (u <= 0f) continue; Vector3 p = Fall(i, u);
                stars[i].SetPositionAndRotation(p, Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 160f * s, 420f * u)); stars[i].localScale = Vector3.one * (Mathf.Clamp01(u * 8f) * (1.15f + 0.15f * Mathf.Sin(t * 20f + i))); if (Mathf.Repeat(t * 26f + i * 0.3f, 1f) < 0.6f) { sparkle.transform.position = p; sparkle.Emit(1); }
            }
            if (s < 1.02f) { float e = Ez(0f, 1.02f, s); eye = R(0.25f, 1.35f, 4.2f - 0.4f * e); look = R(0f, 1.75f, -0.3f); fov = 58f; }
            else if (s < 1.80f) { float e = Ez(1.02f, 1.80f, s); eye = R(0f, 0.75f, 3.3f); look = R(0f, 2.0f + 0.5f * e, -0.3f); fov = 66f; }
            else Over(Ez(1.8f, ATTACKS, s) * 0.4f);
        }

        private void Over(float e) { Vector3 sd = Vector3.Cross(Vector3.up, _to); eye = home + _to * (1.8f + 1.3f * e) + sd * (0.7f - 0.3f * e) + Vector3.up * (2.1f - 1.0f * e); look = _mid + Vector3.up * (0.95f + 0.1f * e); fov = 62f; }

        // Round the m-th friend: how tall; how many are lit.
        private void Grown(int c, int m, float up, float lit, float big)
        {
            cups[c].gameObject.SetActive(up > 0.01f); if (up <= 0.01f) return;
            cups[c].SetPositionAndRotation(marks[m], Quaternion.LookRotation(_to) * Quaternion.Euler(0f, 25f * c, 0f)); cups[c].localScale = Vector3.one * big;
            for (int k = 0; k < 7; k++) { float g = Up(up * 1.5f - 0.07f * k), on = Up(lit * 7f - k); Transform st = stalks[c * 7 + k]; st.localScale = new Vector3(0.6f + 0.4f * g, Mathf.Max(0.001f, g), 0.6f + 0.4f * g); st.localRotation = Quaternion.Euler(3f * Mathf.Sin(t * 2.4f + k), 0f, 3f * Mathf.Cos(t * 2.1f + k * 2f)); glows[c * 7 + k].localScale = Vector3.one * Mathf.Max(0.001f, on * (1.12f + 0.12f * Mathf.Sin(t * 8f + k))); }
        }

        private void Lamps(float s)
        {
            if (Cue(15, true) || _n < 16) { _n = 16; Go(lamps, _mid + Vector3.up, 1f); for (int i = 0; i < 4 && i < count; i++) { stars[i].gameObject.SetActive(false); sparkle.transform.position = marks[i] + Vector3.up * 1.05f; sparkle.Emit(16); } }
            if (Cue(16, s > 0.70f)) for (int i = 0; i < 4 && i < count; i++) { hearts.transform.position = marks[i] + Vector3.up * 1.8f; hearts.Emit(4); }
            Moon(0.5f, 1.0f); Empty(1f); Moth("Hover", Mathf.Repeat((ATTACKS - 2.8f + s) / 1.1f, 1f), R(0f, 1.10f, -0.25f), 1f);
            float off = 1f - Ez(LANDS - 0.45f, LANDS - 0.03f, s);
            for (int i = 0; i < 4 && i < count; i++) { Grown(i, i, off, Mathf.Clamp01(s / 0.45f) * off, 1f); if (s < 1.9f && Mathf.Repeat(t * 12f + i * 0.4f, 1f) < 0.4f) { dust.transform.position = marks[i] + new Vector3(Mathf.Sin(t * 9f), 1.0f, Mathf.Cos(t * 9f)) * 0.8f + Vector3.up * 0.2f; dust.Emit(1); } }
            if (off > 0.6f) { int k = (int)(t * 60f) % 28; if (k / 7 < count && s > 0.06f * (k % 7)) { halos.transform.position = glows[k].position; halos.Emit(1); } }
            Over(0.4f + 0.6f * Ez(0f, LANDS, s));
        }

        private void Winds(float s)
        {
            roll = 0f; for (int i = 0; i < 4; i++) { stars[i].gameObject.SetActive(false); cups[i].gameObject.SetActive(false); }
            if (Cue(17, s > 0.05f)) Go(flap, R(0f, 2.8f, -0.7f), 0.9f);
            // tik, tik, tik, tik
            float u = Mathf.Clamp01((s - 0.15f) / 0.75f), hop = Mathf.Repeat(u * 4f, 1f); bool here = u > 0f;
            if (here) Clock(Mathf.Lerp(1.02f, 0.60f, u), u < 1f ? 0.10f * Mathf.Sin(hop * Mathf.PI) : 0f, u < 1f ? 0.8f * Mathf.Sin(u * 4f * Mathf.PI) : 0f, -60f * Ez(1.05f, 2.0f, s)); else clock.gameObject.SetActive(false);
            if (Cue(18, s > 0.34f) || Cue(19, s > 0.53f) || Cue(20, s > 0.72f) || Cue(21, s > 0.90f)) Go(tap, clock.position, 0.5f);
            if (Cue(22, s > 1.05f)) Go(winds, clock.position, 1f);
            if (Cue(23, s > 2.12f)) Go(yawn, R(0f, 3.1f, -0.6f), 1f);
            key.localRotation = Quaternion.Euler(0f, 0f, 720f * Ez(1.05f, 2.0f, s));
            Moon(Mathf.Lerp(0.5f, 1f, Ez(1.0f, GOES - 0.4f, s)), Mathf.Lerp(1.0f, 0.62f, Ez(0.4f, 1.8f, s))); Empty(1f - Ez(0f, 0.4f, s)); if (s > 0.42f) bag.gameObject.SetActive(false);
            Moth("Sit", (s - 0.02f) / 3.2f, R(0.10f, 2.575f, -0.72f), 0.86f * Off());
            if (s > 2.7f && Mathf.Repeat(s * 2.2f, 1f) < 0.05f) { zeds.transform.position = R(0.2f, 3.2f, -0.5f); zeds.Emit(1); }
            if (s < 1.0f) { float e = Ez(0f, 1f, s); eye = R(0.2f, 1.75f, 4.1f - 0.6f * e); look = R(0.15f, 2.15f, -0.6f); fov = 58f; }
            else { float e = Ez(1.0f, GOES - 0.4f, s); eye = R(0.62f - 0.2f * e, 2.72f, 1.25f + 0.9f * e); look = R(0.24f, 2.80f - 0.12f * e, -0.75f); fov = 52f; }
        }

        // A minion's: a star, and lamps to put it in.
        private void Spark()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit;
            if (Cue(0, true)) Go(flap, home, 0.5f);
            if (after < 0f) { Vector3 p = Vector3.Lerp(home + Vector3.up * 0.8f, marks[0] + Vector3.up * 1.0f, k) + Vector3.up * (4f * 0.9f * k * (1f - k)); stars[0].gameObject.SetActive(true); stars[0].SetPositionAndRotation(p, Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, 420f * k)); stars[0].localScale = Vector3.one * Mathf.Clamp01(k * 6f); if (Mathf.Repeat(t * 24f, 1f) < 0.6f) { sparkle.transform.position = p; sparkle.Emit(1); } }
            if (Cue(1, after >= 0f)) { stars[0].gameObject.SetActive(false); Go(lamps, marks[0], 0.5f); sparkle.transform.position = marks[0] + Vector3.up; sparkle.Emit(10); hearts.transform.position = marks[0] + Vector3.up * 1.6f; hearts.Emit(2); }
            Grown(0, 0, Mathf.Clamp01((k - 0.4f) / 0.5f) * (1f - Ez(0.42f, 0.58f, after)), Mathf.Clamp01(after / 0.25f), 0.72f);
        }
    }
}
