using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Night Leech: the doctor will see you now (Tools/blender/spells/night_leech.py, Editor/Spells/NightLeechBuilder.cs).
    ///   arrival   a surgery, two planks above the mud. The nurse rings; and up through his own coat, which was hanging there, comes the doctor
    ///   display   he does his mirror; he reads the notes; oh dear, oh dear. He puts a glove on
    ///   attack    he goes under, and something under the mud goes to visit the patient, and gets up behind them
    ///   result    glug, glug, glug. There go his buttons
    ///   exit      he comes home the only way he can now, which is bouncing. She's got the barrow ready
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class NightLeech : UdonSharpBehaviour
    {
        public const int CARD = 154;
        public const float ARRIVES = 3.6f, ATTACKS = 2.9f, LANDS = 2.4f, GOES = 4.1f, QUICK = 0.95f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform surgery, tree, lamp, chart, rail, curtain, shelf, doctor, head, belly, notes, mirror, nurse, barrow, wheel, coat, mound;
        public Animator treats, helps;
        public Renderer night;
        public ParticleSystem bubbles, splash, drips, buttons, glint, blood, burps, puffs;
        public AudioSource fx, air;
        public AudioClip swamp, rings, bursts, dives, squeaks, hmm, snap, rush, bite, glug, ping, pop, boing, plop, burp, wheels;

        private Vector3 _x, _to, _side;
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
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.72f + 0.42f * girth;
            if (_dim == null) _dim = night.material;
            _n = 0; roll = 0f;
            surgery.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); surgery.gameObject.SetActive(!small); nurse.gameObject.SetActive(!small); night.gameObject.SetActive(!small); night.transform.position = home; coat.gameObject.SetActive(!small);
            doctor.gameObject.SetActive(false); barrow.gameObject.SetActive(false); mound.gameObject.SetActive(false); belly.localScale = Vector3.one * 0.001f; notes.localScale = Vector3.one * 0.001f;
            treats.speed = 0f; helps.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t); }

        private void Swamp()
        {
            float off = Off(); surgery.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * off);
            tree.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.15f) / 0.7f)); chart.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.40f) / 0.5f)), 1f); rail.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.30f) / 0.5f)), 1f); shelf.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.5f) / 0.5f)), 1f);
            curtain.localScale = new Vector3(Mathf.Lerp(1f, 0.32f, Ez(0.95f, 1.35f, t)), 1f, 1f); lamp.localRotation = Quaternion.Euler(3f * Mathf.Sin(t * 1.7f), 0f, 5f * Mathf.Sin(t * 1.3f));
            _dim.SetColor("_Color", new Color(0.04f, 0.09f, 0.08f, 0.60f * Ez(0.05f, 0.7f, t) * off));
            if (off >= 1f && Mathf.Repeat(t * 9f, 1f) < 0.13f) { bubbles.transform.position = R(1.6f * Mathf.Sin(t * 7.1f), 0.07f, 0.9f + 1.1f * Mathf.Cos(t * 5.3f)); bubbles.Emit(1); }
        }

        private void Doctor(string clip, float k, Vector3 at, Quaternion turn, float s) { doctor.gameObject.SetActive(s > 0.01f); doctor.SetPositionAndRotation(at, turn); doctor.localScale = Vector3.one * Mathf.Max(0.01f, s); treats.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Nurse(string clip, float k, Vector3 at, Vector3 face) { nurse.SetPositionAndRotation(at, Quaternion.LookRotation(face)); nurse.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.55f) / 0.4f) * Off()); helps.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private Vector3 Spot() { return R(-0.15f, 0.05f, 0.55f); }

        public void Play()
        {
            if (small) { Nips(); return; }
            Swamp();
            if (t < tShow) Arrives();
            else if (t < tHold) Reads(t - tShow);
            else if (t < tGo) { Doctor("Wait", ((t - tHold) / 2.6f) % 1f, Spot(), Quaternion.LookRotation(ahead), 1f); Nurse("Hold", ((t - tHold) / 2.4f) % 1f, R(-1.10f, 0.06f, 0.42f), ahead + _x * 0.7f); }
            else if (t < tHit) Visits(t - tGo);
            else if (t < tHit + LANDS) Glugs(t - tHit);
            else Bounces(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, true)) { air.transform.position = R(0f, 1f, 0f); air.PlayOneShot(swamp, 1f); }
            if (Cue(1, t > 1.05f)) Go(rings, R(-0.95f, 1f, -1.4f), 1f);
            if (Cue(2, t > 2.38f)) { Go(bursts, Spot(), 1f); splash.transform.position = Spot() + Vector3.up * 0.1f; splash.Emit(46); }
            Nurse("Ring", Mathf.Repeat(t, 1f), R(-0.95f, 0.285f, -1.42f), ahead + _x * 0.2f);
            coat.gameObject.SetActive(t < 2.44f); coat.SetPositionAndRotation(Spot(), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, 1.5f * Mathf.Sin(t * 1.9f) + (t > 2.0f ? 4f * Mathf.Sin(t * 40f) * Ez(2f, 2.35f, t) : 0f))); coat.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.7f) / 0.4f));
            if (t > 1.95f && t < 2.4f && Mathf.Repeat(t * 30f, 1f) < 0.6f) { bubbles.transform.position = Spot() + _x * (0.25f * Mathf.Sin(t * 50f)) + ahead * (0.25f * Mathf.Cos(t * 41f)) + Vector3.up * 0.03f; bubbles.Emit(1); }
            if (t > 2.36f) { float k = (t - 2.36f) / 1.5f; Doctor("Up", k, Spot() - Vector3.up * (1.75f * (1f - Mathf.Min(1f, k / 0.16f))) + Vector3.up * (0.24f * Mathf.Sin(Mathf.Clamp01((k - 0.16f) / 0.30f) * Mathf.PI)), Quaternion.LookRotation(ahead), 1f); if (k < 0.7f && Mathf.Repeat(t * 24f, 1f) < 0.6f) { drips.transform.position = Spot() + Vector3.up * (0.5f + 0.9f * Mathf.Abs(Mathf.Sin(t * 31f))) + _x * (0.25f * Mathf.Sin(t * 43f)); drips.Emit(1); } }
            if (t < 1.02f) { float e = Ez(0f, 1.02f, t); eye = R(0.8f - 0.3f * e, 1.75f - 0.2f * e, 4.8f); look = R(0f, 0.95f, -0.3f); fov = 60f; }
            else if (t < 1.92f) { eye = R(-0.50f, 1.20f, 0.30f); look = R(-0.93f, 0.98f, -1.42f); fov = 44f; }
            else { float e = Ez(1.92f, ARRIVES, t); eye = R(0.45f - 0.15f * e, 0.80f + 0.15f * e, 3.35f); look = R(-0.15f, 0.95f + 0.1f * e, 0.55f); fov = 54f; }
        }

        private void Reads(float s)
        {
            if (_n < 3) _n = 3;
            Doctor("Round", s / 5.001f, Spot(), Quaternion.LookRotation(ahead), 1f); Nurse("Hold", Mathf.Repeat(s / 2.4f, 1f), R(-1.10f, 0.06f, 0.42f), ahead + _x * 0.7f);
            notes.localScale = Vector3.one * Mathf.Max(0.001f, Up((s - 1.36f) / 0.2f) * (1f - Ez(2.72f, 2.86f, s)));
            if (Cue(3, s > 0.42f)) Go(squeaks, head.position, 1f);
            if (Cue(4, s > 1.60f)) Go(hmm, head.position, 1f);
            if (Cue(5, s > 3.30f)) Go(snap, head.position, 1f);
            if (Cue(6, s > 3.67f)) { puffs.transform.position = Spot() + ahead * 0.45f + Vector3.up * 1.14f + _x * 0.1f; puffs.Emit(4); }
            if (Cue(7, s > 4.02f)) { glint.transform.position = head.position + ahead * 0.30f + Vector3.up * 0.10f; glint.Emit(2); }
            if (s < 1.32f) { eye = R(0.40f, 1.52f, 2.35f); look = R(-0.15f, 1.47f, 0.65f); fov = 42f; }
            else if (s < 2.86f) { float e = Ez(1.32f, 2.86f, s); eye = R(0.75f - 0.15f * e, 1.22f, 2.95f); look = R(-0.50f, 0.98f, 0.5f); fov = 48f; }
            else if (s < 3.95f) { eye = R(-0.05f, 1.22f, 2.25f); look = R(-0.15f, 1.24f, 0.6f); fov = 46f; }
            else { float e = Ez(3.95f, 5f, s); eye = R(0.15f, 0.72f - 0.1f * e, 3.0f + 0.9f * e); look = R(-0.12f, 1.12f, 0.4f); fov = 56f; }
        }

        private Vector3 Behind() { return marks[0] + _side * (0.62f * girth + 0.42f) - _to * (0.10f * girth); }
        private Vector3 Under(float u) { Vector3 a = Spot() + ahead * 0.95f, b = Behind(); a.y = home.y; return Vector3.Lerp(a, b, u) + _side * (0.35f * Mathf.Sin(Mathf.Clamp01((u - 0.25f) / 0.75f) * Mathf.PI) + 0.35f * Mathf.Sin(u * 13f) * (1f - u) * u * 2f); }

        private void Visits(float s)
        {
            if (_n < 8) _n = 8; notes.localScale = Vector3.one * 0.001f;
            Nurse("Hold", Mathf.Repeat(s / 2.4f, 1f), R(-1.10f, 0.06f, 0.42f), ahead + _x * 0.3f);
            if (Cue(8, s > 0.50f)) { Go(dives, Spot() + ahead * 0.8f, 1f); splash.transform.position = Spot() + ahead * 0.75f + Vector3.up * 0.1f; splash.Emit(40); }
            if (Cue(9, s > 0.72f)) { air.transform.position = Vector3.Lerp(home, marks[0], 0.5f); air.PlayOneShot(rush, 1f); }
            if (Cue(10, s > 2.02f)) { Go(bursts, Behind(), 1f); splash.transform.position = Behind() + Vector3.up * 0.1f; splash.Emit(40); }
            float u = Ez(0.70f, 2.05f, s);
            if (s < 0.85f) Doctor("Dive", s / 0.72f, Spot() + ahead * (0.42f * Ez(0.15f, 0.5f, s)) - Vector3.up * (2.3f * Ez(0.34f, 0.80f, s)) + Vector3.up * (0.22f * Mathf.Sin(Mathf.Clamp01(s / 0.4f) * Mathf.PI)), Quaternion.LookRotation(ahead), 1f);
            else if (s < 2.0f) doctor.gameObject.SetActive(false);
            else { float k = (s - 2.0f) / 0.9f; Doctor("Rear", k, Behind() - Vector3.up * (1.8f * _big * (1f - Mathf.Min(1f, k / 0.30f))), Quaternion.LookRotation(-_side - _to * 0.25f), _big); }
            float m = Up((s - 0.62f) / 0.2f) * (1f - Ez(2.55f, 2.85f, s)); mound.gameObject.SetActive(m > 0.02f); Vector3 p = Under(u), d = Under(Mathf.Min(1f, u + 0.02f)) - Under(Mathf.Max(0f, u - 0.02f)); d.y = 0f; if (d.sqrMagnitude < 0.0001f) d = _to;
            mound.SetPositionAndRotation(p, Quaternion.LookRotation(d) * Quaternion.Euler(0f, 9f * Mathf.Sin(s * 21f), 0f)); mound.localScale = new Vector3(1.05f, 1f + 0.15f * Mathf.Sin(s * 30f), 1.05f) * Mathf.Max(0.02f, m);
            if (m > 0.3f && s < 2.1f && Mathf.Repeat(t * 24f, 1f) < 0.7f) { drips.transform.position = p + Vector3.up * 0.15f; drips.Emit(1); bubbles.transform.position = p - d.normalized * 0.6f + _side * (0.3f * Mathf.Sin(t * 50f)) + Vector3.up * 0.03f; bubbles.Emit(1); }
            if (s < 0.80f) { eye = R(0.55f, 1.05f, 4.4f); look = R(-0.1f, 0.85f, 0.7f); fov = 56f; }
            else if (s < 1.80f) { Vector3 q = Under(Mathf.Max(0f, u - 0.05f)); eye = q - d.normalized * 1.9f + Vector3.up * 0.80f; look = q + d.normalized * 1.8f + Vector3.up * 0.35f; fov = 64f; }
            else Beside(Ez(1.8f, ATTACKS, s) * 0.3f, 0f);
        }

        private void Beside(float e, float jolt) { roll = jolt * 12f; eye = marks[0] - _to * (2.7f + 0.75f * girth - 0.3f * e) + _side * (0.55f * girth + 0.55f) + Vector3.up * (1.05f + 0.30f * girth + jolt); look = marks[0] + _side * (0.40f * girth + 0.10f) + Vector3.up * (0.82f * girth + 0.12f); fov = 58f; }

        // How much he's had: one swallow at a time.
        private float Full(float s) { float g = Mathf.Clamp(s / 0.28f, 0f, 7f); int n = (int)g; float f = g - n; return (n + Up(f * 1.4f)) / 7f; }

        private void Glugs(float s)
        {
            if (Cue(11, true) || _n < 12) { _n = 12; Go(bite, head.position, 1f); blood.transform.position = head.position; blood.Emit(8); }
            if (Cue(12, s > 0.08f)) { air.transform.position = Behind() + Vector3.up; air.PlayOneShot(glug, 1f); }
            if (Cue(13, s > 1.38f)) { Go(ping, belly.position, 1f); }
            Nurse("Hold", Mathf.Repeat(s / 2.4f, 1f), R(-1.10f, 0.06f, 0.42f), ahead + _x * 0.3f); mound.gameObject.SetActive(false);
            float f = Mathf.Min(1f, Full(s)); Doctor("Suck", Mathf.Repeat(s / 2.4f, 1f), Behind(), Quaternion.LookRotation(-_side - _to * 0.25f), _big); belly.localScale = Vector3.one * Mathf.Max(0.001f, f * (0.92f + 0.03f * Mathf.Sin(s * 44f)));
            if (s > 1.38f && s < 2.0f && Mathf.Repeat((s - 1.38f) / 0.25f, 1f) < 0.12f) { buttons.transform.position = belly.position + doctor.forward * 0.4f; buttons.Emit(1); }
            if (s < 2.0f && Mathf.Repeat(t * 15f, 1f) < 0.5f) { blood.transform.position = marks[0] + Vector3.up * (0.7f * girth) + _side * (0.3f * Mathf.Sin(t * 23f)); blood.Emit(1); }
            Beside(0.3f + 0.7f * Ez(0f, LANDS, s), 0.09f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 60f));
        }

        // The middle of the ball he's become, on his way home: three bounces, and the barrow.
        private Vector3 Ball(float s, float r)
        {
            Vector3 a = Behind() + Vector3.up * (1.35f * _big), b = Vector3.Lerp(home, marks[0], 0.60f), c = home + _to * 2.7f, e = R(0.35f, 0.88f, 1.35f); b.y = home.y + r; c.y = home.y + r;
            if (s < 0.55f) { float u = s / 0.55f; return Vector3.Lerp(a, b, u) + Vector3.up * (0.9f * 4f * u * (1f - u) * 0.6f); }
            if (s < 1.0f) { float u = (s - 0.55f) / 0.45f; return Vector3.Lerp(b, c, u) + Vector3.up * (1.5f * 4f * u * (1f - u)); }
            float v = Mathf.Clamp01((s - 1.0f) / 0.42f); return Vector3.Lerp(c, e, v) + Vector3.up * (1.15f * 4f * v * (1f - v));
        }

        private void Bounces(float s)
        {
            roll = 0f; Vector3 cart = R(0.35f, 0.06f, 1.35f), way = _x * 0.94f - ahead * 0.34f; float off = Off(), go = Mathf.Max(0f, s - 2.75f), sag = s > 1.42f ? Mathf.Exp(-4f * (s - 1.42f)) * Mathf.Cos((s - 1.42f) * 15f) : 0f;
            if (Cue(14, true)) { Go(pop, Behind() + Vector3.up * _big, 1f); puffs.transform.position = Behind() + Vector3.up * _big; puffs.Emit(6); }
            if (Cue(15, s > 0.55f) || Cue(16, s > 1.0f)) { Vector3 p = Ball(s, 0f); Go(boing, p, 1f); p.y = home.y + 0.1f; puffs.transform.position = p; puffs.Emit(7); }
            if (Cue(17, s > 1.42f)) { Go(plop, cart, 1f); splash.transform.position = cart; splash.Emit(16); }
            if (Cue(18, s > 2.40f)) { Go(burp, head.position, 1f); burps.transform.SetPositionAndRotation(head.position + ahead * 0.25f, Quaternion.LookRotation(ahead + Vector3.up * 0.5f)); burps.Emit(5); }
            if (Cue(19, s > 2.78f)) { air.transform.position = cart; air.PlayOneShot(wheels, 1f); }
            Vector3 roll_ = way * (1.05f * go); barrow.gameObject.SetActive(s > 0.7f); barrow.SetPositionAndRotation(cart + roll_ - Vector3.up * (0.03f * Mathf.Abs(sag)), Quaternion.LookRotation(way) * Quaternion.Euler(-3f * sag, 0f, (go > 0f ? 1.6f * Mathf.Sin(s * 19f) : 0f))); barrow.localScale = Vector3.one * Mathf.Max(0.01f, Up((s - 0.7f) / 0.3f) * off); wheel.localRotation = Quaternion.Euler(go * 1.05f / 0.12f * Mathf.Rad2Deg, 0f, 0f);
            Vector3 hands = cart + roll_ - way.normalized * 0.92f; Nurse(s < 0.85f ? "Hold" : s < 2.05f ? "Ready" : go > 0f ? "Shove" : "Ready", s < 0.85f ? 0f : s < 2.05f ? (s - 0.85f) / 1.2f : go > 0f ? Mathf.Repeat(go / 0.8f, 1f) : 0.999f, hands, way);
            float sz = Mathf.Lerp(_big, 0.86f, Ez(0f, 1.3f, s)), r = 0.61f * 0.92f * sz; belly.localScale = Vector3.one * 0.92f;
            if (s < 1.42f) { Vector3 m = Ball(s, r); float near = Mathf.Max(0f, 1f - Mathf.Abs(s - 0.55f) / 0.07f) + Mathf.Max(0f, 1f - Mathf.Abs(s - 1.0f) / 0.07f); Quaternion q = Quaternion.AngleAxis(360f * 1.0f * Mathf.Clamp01(s / 1.42f), Vector3.Cross(Vector3.up, -_to)) * Quaternion.Slerp(Quaternion.LookRotation(-_to), Quaternion.LookRotation(ahead), Ez(0.8f, 1.4f, s)); Doctor("Sag", 0f, m - q * (Vector3.up * (0.72f * sz)), q, sz); doctor.localScale = new Vector3(sz * (1f + 0.14f * near), sz * (1f - 0.22f * near), sz * (1f + 0.14f * near)); }
            else { Quaternion q = Quaternion.Slerp(Quaternion.LookRotation(ahead), Quaternion.LookRotation(way), 0.35f); Vector3 seat = barrow.TransformPoint(new Vector3(0f, 0.27f, 0.12f)); Doctor("Sag", (s - 1.42f) / 2.4f, seat + Vector3.up * (0.60f * 0.92f * sz * (1f - 0.18f * sag) - 0.72f * sz) , q * Quaternion.Euler(0f, 0f, 3f * sag), sz * off); doctor.localScale = new Vector3(sz * (1f + 0.10f * sag), sz * (1f - 0.12f * sag), sz * (1f + 0.10f * sag)) * off; }
            if (s < 0.86f) { Vector3 m = Ball(Mathf.Max(0.05f, s), r); eye = home - _to * 0.4f + _side * 0.9f + Vector3.up * 1.25f; look = Vector3.Lerp(m, _mid(), 0.3f); fov = 58f; }
            else { float e = Ez(0.86f, GOES, s); eye = R(-0.55f + 0.25f * e, 1.10f, 4.55f); look = R(0.20f + 0.35f * e, 0.72f, 1.15f); fov = 54f; }
        }
        private Vector3 _mid() { return Vector3.Lerp(home, marks[0], 0.55f) + Vector3.up * 0.8f; }

        // A minion's: a house call.
        private void Nips()
        {
            float after = t - tHit, k = Mathf.Clamp01(t / (tHit * 0.62f)); Vector3 back = marks[0] - _to * (0.62f * girth + 0.55f);
            if (Cue(0, true)) Go(rush, home, 0.4f);
            float m = Mathf.Clamp01(t * 10f) * (1f - Ez(0f, 0.2f, after)); mound.gameObject.SetActive(m > 0.02f); mound.SetPositionAndRotation(Vector3.Lerp(home, back, k), Quaternion.LookRotation(_to)); mound.localScale = Vector3.one * Mathf.Max(0.02f, 0.55f * m);
            if (k < 1f && Mathf.Repeat(t * 22f, 1f) < 0.6f) { drips.transform.position = mound.position + Vector3.up * 0.1f; drips.Emit(1); }
            if (t > tHit * 0.62f) { float r = (t - tHit * 0.62f) / (tHit * 0.38f); if (after < 0f) Doctor("Rear", r, back - Vector3.up * (1.1f * (1f - Mathf.Min(1f, r / 0.35f))), Quaternion.LookRotation(_to), 0.62f); else { Doctor("Suck", Mathf.Repeat(after, 1f), back - Vector3.up * (1.2f * Ez(0.34f, 0.56f, after)), Quaternion.LookRotation(_to), 0.62f); belly.localScale = Vector3.one * Mathf.Max(0.001f, 0.55f * Ez(0f, 0.3f, after)); } }
            if (Cue(1, after >= 0f)) { Go(bite, marks[0], 0.6f); blood.transform.position = marks[0] + Vector3.up * 0.8f; blood.Emit(6); }
        }
    }
}
