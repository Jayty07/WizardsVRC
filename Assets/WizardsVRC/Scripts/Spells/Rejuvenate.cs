using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Rejuvenate: a spring that takes years off you (Tools/blender/spells/rejuvenate.py, Editor/Spells/RejuvenateBuilder.cs).
    ///   arrival   birches, a rock, water coming down over it; and somebody very old, with a stick
    ///   display   oh, her back. A toe in it. Well: in she goes; and out the front of it comes the same person, forty years ago, and dances
    ///   attack    four wreaths come down out of the trees to her arms, and she bowls them, one hand and then the other, like hoops
    ///   result    each of them hops up over somebody's head and comes down round their shoulders
    ///   exit      she'd like just a little more off. It's quiet in there for a moment. Oh dear
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class Rejuvenate : UdonSharpBehaviour
    {
        public const int CARD = 140;
        public const float ARRIVES = 3.0f, ATTACKS = 2.6f, LANDS = 2.0f, GOES = 4.1f, QUICK = 0.8f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform grove, glade, rocks, fall, pool, granny, doe, fawn, handL, handR;
        public Transform[] birches, wreaths;
        public Animator old, young, oops;
        public Renderer light_;
        public ParticleSystem water, spray, foam, petals, years, motes, hearts, bits;
        public AudioSource fx, brook;
        public AudioClip runs, stick, creak, dip, magic, splash, dance, whirr, rolls, crown, bleat, bump;

        private float[] _let = new float[] { 0.42f, 0.73f, 1.04f, 1.35f };
        private Vector3[] _from = new Vector3[4];
        private Vector3 _x, _to, _mid;
        private float _bright;
        private int _n, _tap;
        private Material _glow;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-4.5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _mid = Vector3.zero;
            for (int i = 0; i < count; i++) _mid += marks[i] / count;
            _to = _mid - home; _to.y = 0f; _to = _to.magnitude > 0.5f ? _to.normalized : -ahead;
            if (_glow == null) _glow = light_.material;
            _n = 0; _tap = 0; _bright = 0f; roll = 0f;
            grove.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); grove.gameObject.SetActive(!small);
            granny.gameObject.SetActive(false); doe.gameObject.SetActive(false); fawn.gameObject.SetActive(false);
            light_.gameObject.SetActive(!small); light_.transform.position = home;
            for (int i = 0; i < 4; i++) wreaths[i].gameObject.SetActive(false);
            old.speed = 0f; young.speed = 0f; oops.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private void Grove()
        {
            float off = Ez(tEnd - 0.5f, tEnd - 0.03f, t), g = Ez(0f, 0.35f, t) * (1f - off);
            grove.localScale = Vector3.one * Mathf.Max(0.01f, g);
            rocks.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.10f) / 0.6f)), 1f);
            for (int i = 0; i < 3; i++) { birches[i].localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.22f - 0.10f * i) / 0.8f)); birches[i].localRotation = Quaternion.Euler(1.2f * Mathf.Sin(t * 1.1f + i), 0f, 1.4f * Mathf.Sin(t * 0.9f + i * 2f)); }
            float run = Ez(0.55f, 0.95f, t);
            fall.localScale = new Vector3(1f + 0.03f * Mathf.Sin(t * 13f), Mathf.Max(0.001f, run), 1f + 0.25f * Mathf.Sin(t * 11f)); fall.localRotation = Quaternion.Euler(0f, 1.5f * Mathf.Sin(t * 9f), 0.6f * Mathf.Sin(t * 17f));
            pool.localScale = new Vector3(Mathf.Max(0.01f, run) * (1f + 0.01f * Mathf.Sin(t * 5f)), 1f, Mathf.Max(0.01f, run));
            if (run > 0.9f && off < 0.1f)
            {
                float a = Mathf.Repeat(t * 37.7f, 1f) * 1.1f - 0.55f;
                water.transform.position = R(a, 2.50f, -0.82f); water.Emit(1); water.transform.position = R(-a * 0.8f, 1.9f, -0.80f); water.Emit(1);
                if (Mathf.Repeat(t * 9f, 1f) < 0.4f) { foam.transform.position = R(a, 0.22f, -0.76f); foam.Emit(1); }
            }
            // (gold in the water, when it's working)
            _glow.SetColor("_Color", new Color(1f, 0.96f, 0.70f, 0.10f * Ez(0.2f, 1f, t) * (1f - off) + 0.32f * _bright));
        }

        public void Play()
        {
            if (small) { Posy(); return; }
            _bright = 0f;
            if (t < tShow) Arrives();
            else if (t < tHold) Bathes(t - tShow);
            else if (t < tGo) { Dances("Wait", ((t - tHold) / 2.4f) % 1f, 0.15f, 0.45f, ahead); for (int i = 0; i < 4; i++) Hangs(i); }
            else if (t < tHit) Bowls(t - tGo);
            else if (t < tHit + LANDS) Crowns(t - tHit);
            else Again(t - tHit - LANDS);
            Grove();
        }

        private void Hobbles(string clip, float k, float x, float z, Vector3 facing) { granny.gameObject.SetActive(true); granny.SetPositionAndRotation(R(x, 0.14f, z), Quaternion.LookRotation(facing)); old.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Dances(string clip, float k, float x, float z, Vector3 facing) { doe.gameObject.SetActive(true); doe.SetPositionAndRotation(R(x, 0.14f, z), Quaternion.LookRotation(facing)); young.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }

        private void Arrives()
        {
            if (Cue(0, true)) { brook.transform.position = R(0f, 1f, -1f); brook.PlayOneShot(runs, 1f); motes.transform.position = R(0f, 1.4f, 0f); motes.Play(); }
            if (t > 0.85f)
            {
                float u = Mathf.Clamp01((t - 0.85f) / 2.1f), walked = u * 1.75f;
                Vector3 d = R(-0.62f, 0f, 0.05f) - R(-2.05f, 0f, 0.75f);
                Hobbles("Hobble", Mathf.Repeat(walked / 0.40f, 1f), Mathf.Lerp(-2.05f, -0.62f, u), Mathf.Lerp(0.75f, 0.05f, u), Vector3.Slerp(d, _x + ahead * 0.35f, Ez(0.5f, 1f, u)));
                if ((int)(walked / 0.40f) > _tap) { _tap++; Go(stick, granny.position, 1f); }
            }
            if (t < 1.15f) { float e = Ez(0f, 1.15f, t); eye = R(1.3f - 0.6f * e, 1.7f - 0.3f * e, 4.8f); look = R(0f, 1.1f, -0.6f); fov = 62f; }
            else { float e = Ez(1.15f, 3f, t); eye = R(-1.1f + 0.5f * e, 1.05f, 3.6f); look = R(-1.2f + 0.6f * e, 0.95f, 0.2f); fov = 46f; }
        }

        private void Bathes(float s)
        {
            if (_n < 1) _n = 1;
            if (Cue(1, s > 0.14f)) Go(creak, granny.position + Vector3.up, 1f);
            if (Cue(2, s > 0.95f)) { Go(dip, R(-0.2f, 0.2f, -0.3f), 1f); spray.transform.position = R(-0.2f, 0.2f, -0.25f); spray.Emit(4); }
            if (Cue(3, s > 1.92f)) { Go(magic, R(0f, 1f, -0.9f), 1f); spray.transform.position = R(0f, 0.6f, -0.75f); spray.Emit(14); }
            if (Cue(4, s > 2.48f)) { Go(splash, R(0f, 1f, -0.7f), 1f); fx.PlayOneShot(dance, 1f); spray.transform.position = R(0f, 0.9f, -0.7f); spray.Emit(46); petals.transform.position = R(0f, 1.2f, -0.4f); petals.Emit(22); }
            _bright = Ez(1.95f, 2.4f, s) * (1f - Ez(2.5f, 2.9f, s));
            if (s > 1.95f && s < 2.55f) { years.transform.position = R(0.3f * Mathf.Sin(s * 30f), 0.4f + 1.6f * Mathf.Repeat(s * 3f, 1f), -0.78f); years.Emit(2); }
            if (s < 1.48f) Hobbles("Dither", s / 1.48f, -0.62f, 0.05f, _x + ahead * 0.35f);
            else if (s < 2.02f) { float u = (s - 1.48f) / 0.54f; Hobbles("In", u, Mathf.Lerp(-0.62f, -0.05f, u), Mathf.Lerp(0.05f, -0.96f, u), Vector3.Slerp(_x + ahead * 0.35f, _x * 0.5f - ahead, u * 2.5f)); }
            else granny.gameObject.SetActive(false);
            if (s > 2.46f)
            {
                float u = Mathf.Clamp01((s - 2.46f) / 0.55f), z = Mathf.Lerp(-0.92f, 0.45f, u);
                if (s < 3.26f) Dances("Leap", (s - 2.46f) / 0.80f, 0.15f * u, z, ahead);
                else if (s < 4.20f) Dances("Twirl", (s - 3.26f) / 0.94f, 0.15f, 0.45f, ahead);
                else Dances("Take", (s - 4.20f) / 0.80f, 0.15f, 0.45f, ahead);
                if (s < 4.2f && Mathf.Repeat(s * 13f, 1f) < 0.4f) { petals.transform.position = doe.position + new Vector3(Mathf.Sin(s * 14f), 0.4f, Mathf.Cos(s * 14f)) * 0.7f + Vector3.up * 0.3f; petals.Emit(1); }
            }
            if (s > 4.25f)
            {
                if (Cue(5, true)) Go(whirr, R(0f, 2.5f, -0.5f), 1f);
                // Off the birches, on to her arms.
                for (int i = 0; i < 4; i++)
                {
                    float u = Mathf.Clamp01((s - 4.25f - 0.05f * i) / 0.52f), k = u * u;
                    Vector3 a = R(i % 2 == 0 ? 1.55f + 0.2f * i : -1.5f - 0.2f * i, 2.9f, -0.8f), b = Arm(i);
                    wreaths[i].gameObject.SetActive(u > 0f); wreaths[i].SetPositionAndRotation(Vector3.Lerp(a, b, k) + Vector3.up * (0.5f * Mathf.Sin(u * Mathf.PI)), Quaternion.LookRotation(ahead) * Quaternion.Euler(420f * (1f - u), 0f, 70f * (1f - k))); wreaths[i].localScale = Vector3.one * 0.82f * Mathf.Clamp01(u * 4f);
                }
            }
            if (s < 1.5f) { eye = R(-0.10f, 1.12f, 2.65f); look = R(-0.48f, 0.98f, 0.0f); fov = 44f; }
            else if (s < 3.2f) { float e = Ez(1.5f, 3.2f, s); eye = R(-0.35f + 0.35f * e, 1.15f, 3.3f + 0.5f * e); look = R(0f, 1.15f, -0.4f + 0.5f * e); fov = 48f + 6f * e; }
            else { float e = Ez(3.2f, 5f, s); eye = R(0.5f - 0.3f * e, 1.25f, 3.8f); look = R(0.12f, 1.15f, 0.3f); fov = 54f; }
        }

        private Vector3 Arm(int i) { Transform h = i % 2 == 0 ? handR : handL; return Vector3.Lerp(h.position, doe.position + Vector3.up * 1.42f, 0.08f + 0.24f * (i / 2)) - Vector3.up * 0.33f; }

        private void Hangs(int i)
        {
            wreaths[i].gameObject.SetActive(true);
            wreaths[i].SetPositionAndRotation(Arm(i), Quaternion.LookRotation(ahead) * Quaternion.Euler(9f * Mathf.Sin(t * 3f + i), 6f * Mathf.Sin(t * 2f + i * 2f), 9f * Mathf.Sin(t * 2.6f + i))); wreaths[i].localScale = Vector3.one * 0.82f;
            _from[i] = wreaths[i].position;
        }

        private int Whose(int i) { return count > 0 ? i % count : 0; }

        // One of them, rolling: u, how far there.
        private Vector3 Way(int i, float u)
        {
            Vector3 b = marks[Whose(i)], a = _from[i], d = b - a; d.y = 0f; Vector3 side = Vector3.Cross(Vector3.up, d.normalized);
            Vector3 p = Vector3.Lerp(a, b, u) + side * ((i % 2 == 0 ? 0.7f : -0.7f) * Mathf.Sin(u * Mathf.PI));
            float ground = home.y + 0.36f, drop = Mathf.Max(0f, a.y - ground) * Mathf.Max(0f, 1f - u * 9f);
            return new Vector3(p.x, ground + drop + 0.10f * Mathf.Abs(Mathf.Sin(u * 11f)) * (1f - u), p.z);
        }

        private void Bowls(float s)
        {
            Vector3 face = Vector3.Slerp(ahead, _to, Ez(0f, 0.3f, s));
            Dances("Bowl", s / (ATTACKS + 0.001f), 0.15f, 0.45f, face);
            if (_n < 6) _n = 6;
            for (int i = 0; i < 4; i++)
            {
                if (s < _let[i] || i >= count && i > 0) { if (i < count || s < _let[i]) Hangs(i); else wreaths[i].gameObject.SetActive(false); continue; }
                float u = Mathf.Clamp01((s - _let[i]) / (ATTACKS - _let[i])), k = u * (1.5f - 0.5f * u);
                Vector3 p = Way(i, k), d = Way(i, Mathf.Min(1f, k + 0.02f)) - Way(i, Mathf.Max(0f, k - 0.02f)); d.y = 0f;
                float gone = Vector3.Distance(_from[i], p);
                wreaths[i].SetPositionAndRotation(p, Quaternion.LookRotation(d) * Quaternion.Euler(gone / 0.36f * Mathf.Rad2Deg, 0f, 0f)); wreaths[i].localScale = Vector3.one * 0.86f;
                if (Mathf.Repeat(t * 17f + i * 0.4f, 1f) < 0.35f) { petals.transform.position = p - Vector3.up * 0.2f; petals.Emit(1); }
            }
            for (int i = 0; i < 4 && i < count; i++) if (Cue(6 + i, s > _let[i])) Go(i == 0 ? rolls : whirr, _from[i], 1f);
            if (s < 0.95f) { float e = Ez(0f, 0.95f, s); eye = doe.position + _to * 3.3f + Vector3.Cross(Vector3.up, _to) * (0.9f - 0.3f * e) + Vector3.up * 0.75f; look = doe.position + Vector3.up * 0.85f; fov = 54f; }
            else if (s < 2.12f)
            {
                float u = Mathf.Clamp01((s - _let[0]) / (ATTACKS - _let[0])), k = u * (1.5f - 0.5f * u); Vector3 p = Way(0, k), d = (Way(0, k + 0.03f) - Way(0, k - 0.03f)); d.y = 0f; d.Normalize();
                eye = p - d * 1.7f + Vector3.up * 0.30f + Vector3.Cross(Vector3.up, d) * 0.45f; look = p + d * 2f + Vector3.up * 0.15f; fov = 64f; roll = 4f * Mathf.Sin(s * 5f);
            }
            else Over(0f);
        }

        private void Over(float e) { roll = 0f; eye = home + _to * (1.7f + 0.5f * e) + Vector3.up * (2.3f - 0.2f * e); look = _mid + Vector3.up * 0.95f; fov = 62f; }

        private void Crowns(float s)
        {
            Dances("Bowl", 0.999f, 0.15f, 0.45f, _to);
            if (Cue(10, true) || _n < 10) { _n = 11; Go(crown, _mid + Vector3.up, 1f); for (int i = 0; i < 4 && i < count; i++) { bits.transform.position = marks[i] + Vector3.up * 0.3f; bits.Emit(8); } }
            if (Cue(11, s > 0.62f)) for (int i = 0; i < 4 && i < count; i++) { hearts.transform.position = marks[i] + Vector3.up * 1.7f; hearts.Emit(4); petals.transform.position = marks[i] + Vector3.up * 1.8f; petals.Emit(10); }
            for (int i = 0; i < 4; i++)
            {
                bool on = i < count;
                wreaths[i].gameObject.SetActive(on);
                if (!on) continue;
                // Up, over, and down, turning.
                float up = Ez(0f, 0.30f, s), lie = Ez(0.05f, 0.35f, s), down = Ez(0.34f, 0.80f, s), off = 1f - Ez(LANDS - 0.35f, LANDS - 0.02f, s), tall = 1.05f + 0.75f * girth;
                float y = Mathf.Lerp(0.36f, tall + 0.65f, up) - (0.65f + 0.42f * girth) * down + 0.03f * Mathf.Sin(t * 3f + i);
                wreaths[i].SetPositionAndRotation(marks[i] + Vector3.up * y, Quaternion.Euler(0f, 260f * s + i * 60f, 90f * lie + 4f * Mathf.Sin(t * 2f + i))); wreaths[i].localScale = Vector3.one * (Mathf.Lerp(0.86f, 0.85f + 0.35f * girth, up) * Mathf.Max(0.01f, off));
                if (off > 0.5f && Mathf.Repeat(t * 11f + i * 0.3f, 1f) < 0.4f) { float a = t * 9f + i; years.transform.position = marks[i] + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * 0.55f + Vector3.up * 0.2f; years.Emit(1); }
            }
            Over(Ez(0f, LANDS, s));
        }

        // ------------------------------------------------------------------ just a little more
        private void Again(float s)
        {
            roll = 0f;
            for (int i = 0; i < 4; i++) wreaths[i].gameObject.SetActive(false);
            if (_n < 12) _n = 12;
            if (s < 1.0f)
            {
                float u = Mathf.Clamp01((s - 0.42f) / 0.55f);
                Dances("Again", s / 1.0f, 0.15f * (1f - u), Mathf.Lerp(0.45f, -0.95f, u), ahead);
            }
            else doe.gameObject.SetActive(false);
            if (Cue(12, s > 0.92f)) { Go(splash, R(0f, 1f, -0.7f), 0.9f); spray.transform.position = R(0f, 0.8f, -0.75f); spray.Emit(26); }
            if (Cue(13, s > 1.12f)) Go(magic, R(0f, 1f, -0.9f), 0.8f);
            _bright = Ez(1.1f, 1.45f, s) * (1f - Ez(1.55f, 1.8f, s));
            if (s > 1.1f && s < 1.6f) { years.transform.position = R(0.3f * Mathf.Sin(s * 30f), 0.4f + 1.2f * Mathf.Repeat(s * 3f, 1f), -0.78f); years.Emit(2); }
            if (s > 1.55f)
            {
                float u = Mathf.Clamp01((s - 1.55f) / 0.50f);
                fawn.gameObject.SetActive(true); fawn.SetPositionAndRotation(R(0.02f, 0.14f, Mathf.Lerp(-0.92f, 0.10f, u)), Quaternion.LookRotation(ahead)); oops.Play("Oh", 0, Mathf.Clamp01((s - 1.55f) / 2.1f) * 0.999f);
                if (Cue(14, true)) { spray.transform.position = R(0f, 0.4f, -0.7f); spray.Emit(10); }
                if (Cue(15, s > 1.75f)) Go(bleat, fawn.position + Vector3.up * 0.8f, 1f);
                if (Cue(16, s > 2.65f)) { Go(bump, fawn.position, 1f); bits.transform.position = fawn.position + Vector3.up * 0.1f; bits.Emit(6); }
                if (Cue(17, s > 3.28f)) Go(bleat, fawn.position + Vector3.up * 0.8f, 0.8f);
            }
            if (Cue(18, s > GOES - 0.5f)) motes.Stop();
            if (s < 1.5f) { float e = Ez(0f, 1.5f, s); eye = R(-0.3f + 0.2f * e, 1.2f, 3.7f - 0.3f * e); look = R(0.05f, 1.05f, 0f); fov = 52f; }
            else { float e = Ez(1.5f, 2.9f, s); eye = R(0.10f, 1.0f - 0.25f * e, 3.2f - 0.7f * e); look = R(0.02f, 0.85f - 0.20f * e, -0.1f + 0.1f * e); fov = 48f - 4f * e; }
        }

        // A minion's: one wreath, over there.
        private void Posy()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit;
            if (Cue(0, true)) { Go(whirr, home, 0.7f); for (int i = 0; i < 4; i++) _from[i] = home + Vector3.up * 0.4f; }
            for (int i = 0; i < 4; i++)
            {
                bool on = i < count && after < 0.55f; wreaths[i].gameObject.SetActive(on); if (!on) continue;
                Vector3 d = marks[i] - home; d.y = 0f;
                if (after < 0f) wreaths[i].SetPositionAndRotation(Way(i, k), Quaternion.LookRotation(d) * Quaternion.Euler(900f * k, 0f, 0f));
                else wreaths[i].SetPositionAndRotation(marks[i] + Vector3.up * (0.4f + 1.2f * Ez(0f, 0.3f, after)), Quaternion.Euler(0f, 300f * after, 90f * Ez(0f, 0.2f, after)));
                wreaths[i].localScale = Vector3.one * (0.7f * (1f - Ez(0.4f, 0.55f, after)));
            }
            if (Cue(1, after >= 0f)) { Go(crown, _mid + Vector3.up, 0.6f); for (int i = 0; i < count; i++) { petals.transform.position = marks[i] + Vector3.up * 1.4f; petals.Emit(5); hearts.transform.position = marks[i] + Vector3.up * 1.5f; hearts.Emit(1); } }
        }
    }
}
