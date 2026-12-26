using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Shade Siphon: a drink (Tools/blender/spells/shade_siphon.py, Editor/Spells/ShadeSiphonBuilder.cs).
    ///   arrival   an old gentleman with a book, by lamplight. Then we turn the right way up, and he doesn't
    ///   display   tea. It goes out of the cup and past his nose. He's got a thing for this somewhere, inside pocket: a straw
    ///   attack    it goes on, and on, and three times round, and in at the head of somebody's shadow. Which looks up
    ///   result    slurp
    ///   exit      it was a good one. Hic. He puts the lamp out
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class ShadeSiphon : UdonSharpBehaviour
    {
        public const int CARD = 148;
        public const float ARRIVES = 3.0f, ATTACKS = 2.7f, LANDS = 1.6f, GOES = 3.4f, QUICK = 1f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform belfry, bell, clapper, bat, head, handL, handR, straw, glass, drink, cup, book, shade, nob, armL, armR, eyeL, eyeR;
        public Transform[] gulps;
        public Animator sits;
        public Renderer night;
        public ParticleSystem tea, motes, wisps, splash, hiccup;
        public AudioSource fx, air;
        public AudioClip room, page, turns, spill, hmph, aha, telescopes, poke, slurp, pop, gulp, hic, click, tolls;

        private Vector3 _x, _to, _side;
        private float _far;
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
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to);
            if (_dim == null) _dim = night.material;
            _n = 0; roll = 0f;
            belfry.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); belfry.localScale = Vector3.one; belfry.gameObject.SetActive(!small); bat.gameObject.SetActive(!small); book.gameObject.SetActive(!small); night.gameObject.SetActive(!small); night.transform.position = home;
            straw.gameObject.SetActive(false); glass.gameObject.SetActive(false); cup.gameObject.SetActive(false); shade.gameObject.SetActive(false); for (int i = 0; i < gulps.Length; i++) gulps[i].gameObject.SetActive(false);
            sits.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private void Dark(float a) { _dim.SetColor("_Color", new Color(0.03f, 0.02f, 0.07f, a)); }
        // On the ceiling, in his chair.
        private void Bat(string clip, float k) { bat.SetPositionAndRotation(R(0f, 2.985f, 0.22f), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, 180f)); sits.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private Vector3 Mouth() { return head.position + head.rotation * new Vector3(0f, 0.022f, 0.125f); }
        private void InHand(Transform thing, Transform hand, Vector3 off, Quaternion turn) { thing.gameObject.SetActive(true); thing.SetPositionAndRotation(hand.position + bat.rotation * off, bat.rotation * turn); }

        // Along the straw (0-1), as it's bent: three loops in the middle.
        private Vector3 Along(float u) { float a = Mathf.Clamp01((u - 0.34f) / 0.30f), q = a * Mathf.PI * 6f, e = a > 0f && a < 1f ? Mathf.Sqrt(Mathf.Sin(Mathf.PI * a)) : 0f; return new Vector3(Mathf.Sin(q) * 0.20f * e, (1f - Mathf.Cos(q)) * 0.20f * e, u); }
        private void Straw(Vector3 from, Vector3 to, float wide) { Vector3 d = to - from; straw.gameObject.SetActive(true); straw.SetPositionAndRotation(from, Quaternion.LookRotation(d)); straw.localScale = new Vector3(wide, wide, Mathf.Max(0.02f, d.magnitude)); }

        public void Play()
        {
            if (small) { Sip(); return; }
            bell.localRotation = Quaternion.Euler(2f * Mathf.Sin(t * 1.4f), 0f, 3f * Mathf.Sin(t * 1.1f)); clapper.localRotation = Quaternion.Euler(0f, 0f, 6f * Mathf.Sin(t * 1.1f - 0.6f));
            if (Mathf.Repeat(t * 4f, 1f) < 0.08f) { motes.transform.position = R(1.2f * Mathf.Sin(t * 5f), 2.2f, 0.9f * Mathf.Cos(t * 3f)); motes.Emit(1); }
            if (t < tShow) Arrives();
            else if (t < tHold) Tea(t - tShow);
            else if (t < tGo) { Dark(0.42f); Bat("Wait", ((t - tHold) / 2.6f) % 1f); Holds(0f); Ready(); }
            else if (t < tHit) Siphons(t - tGo);
            else if (t < tHit + LANDS) Gone(t - tHit);
            else Merry(t - tHit - LANDS);
        }

        private void Holds(float full) { InHand(glass, handL, new Vector3(0f, -0.055f, 0.02f), Quaternion.identity); drink.localScale = new Vector3(1f, 1f, 1f) * Mathf.Max(0.001f, full); }
        private Vector3 Aim() { return Mouth() + (_to * 0.86f - Vector3.up * 0.42f) * 0.95f; }
        private void Ready() { Straw(Mouth(), Aim(), 0.36f); }

        private void Arrives()
        {
            if (Cue(0, true)) { air.transform.position = R(0f, 2f, 0.3f); air.PlayOneShot(room, 1f); }
            if (Cue(1, t > 1.05f)) Go(page, R(0f, 2.1f, 0.5f), 1f);
            if (Cue(2, t > 1.55f)) Go(turns, R(0f, 2f, 1f), 1f);
            if (Cue(3, t > 2.58f)) { Go(hmph, R(0f, 1.9f, 0.3f), 0.7f); }
            if (Cue(4, t > 2.98f)) Go(click, R(0.2f, 0.1f, 0.8f), 0.6f);
            Dark(Mathf.Lerp(1f, 0.42f, Ez(0.05f, 0.7f, t)));
            Bat("Read", Mathf.Repeat((t + 0.35f) / 2.4f, 1f));
            Vector3 lap = (handL.position + handR.position) * 0.5f + bat.rotation * new Vector3(0f, 0.045f, 0.02f);
            // He puts it down beside him. It goes the way that things go.
            float f = Mathf.Max(0f, t - 2.55f); book.gameObject.SetActive(true); book.SetPositionAndRotation(new Vector3(lap.x, Mathf.Max(home.y + 0.10f, lap.y - 4.9f * f * f), lap.z) + _x * (0.25f * Mathf.Min(1f, f * 2f)), bat.rotation * Quaternion.Euler(24f + 260f * Mathf.Min(f, 0.62f), 180f, 60f * Mathf.Min(f, 0.62f)));
            float r = Ez(1.5f, 2.45f, t); roll = 180f * (1f - r);
            eye = Vector3.Lerp(R(-0.34f, 1.98f, 1.95f), R(0.55f, 1.72f, 4.55f), r); look = Vector3.Lerp(R(0f, 2.02f, 0.2f), R(0f, 1.98f, 0f), r); fov = Mathf.Lerp(46f, 60f, r);
        }

        private void Tea(float s)
        {
            if (_n < 5) _n = 5;
            Dark(0.42f); book.gameObject.SetActive(s < 1.9f);
            if (Cue(5, s > 0.36f)) Go(spill, R(0f, 1.8f, 0.5f), 1f);
            if (Cue(6, s > 1.18f)) Go(hmph, R(0f, 1.9f, 0.3f), 1f);
            if (Cue(7, s > 2.10f)) Go(aha, R(0f, 1.9f, 0.3f), 1f);
            if (Cue(8, s > 2.92f)) Go(telescopes, R(0f, 1.9f, 0.5f), 0.8f);
            if (Cue(9, s > 4.15f)) Go(click, R(-0.2f, 2.2f, 0.5f), 0.7f);
            if (s < 1.95f)
            {
                float k = s / 1.95f; Bat("Tea", k); float tip = 70f * Ez(0.10f, 0.26f, k) * (1f - Ez(0.44f, 0.56f, k)), gone = Mathf.Max(0f, s - 1.72f);
                InHand(cup, handR, new Vector3(-0.030f, -0.03f, 0.045f), Quaternion.Euler(-tip, 0f, 0f)); cup.localScale = Vector3.one * 1.5f; cup.position -= Vector3.up * (4.9f * gone * gone);
                if (k > 0.13f && k < 0.42f) { tea.transform.position = cup.position; tea.Emit(2); }
            }
            else
            {
                float k = (s - 1.95f) / 2.0f; cup.gameObject.SetActive(false);
                if (k < 1f) { Bat("Idea", k); float out1 = Ez(0.34f, 0.44f, k), far = Ez(0.46f, 0.62f, k); if (k > 0.33f) { Vector3 a = handR.position + bat.rotation * new Vector3(-0.02f, 0.02f, 0f), d = Vector3.Slerp(bat.rotation * new Vector3(-0.15f, 1f, 0.25f), Aim() - Mouth(), Ez(0.72f, 0.95f, k)).normalized; a = Vector3.Lerp(a - d * 0.05f, Mouth(), Ez(0.72f, 0.98f, k)); Straw(a, a + d * Mathf.Lerp(0.10f + 0.20f * out1, 0.98f, far * 0.55f + 0.45f * Ez(0.72f, 1f, k)), 0.10f + 0.26f * far); } if (k > 0.56f) Holds(0f); }
                else { Bat("Wait", Mathf.Repeat((s - 5f) / 2.6f + 10f, 1f)); Holds(0f); Ready(); }
            }
            if (s < 1.95f) { roll = 180f; eye = R(-0.42f + 0.1f * s, 2.00f, 1.55f); look = R(0f, 1.98f, 0.25f); fov = 42f; }
            else if (s < 3.95f) { roll = 180f; float e = Ez(1.95f, 3.95f, s); eye = R(0.40f - 0.1f * e, 1.98f, 1.75f + 0.25f * e); look = R(0f, 2.0f, 0.3f); fov = 44f; }
            else { roll = 0f; float e = Ez(3.95f, 5f, s); eye = R(1.05f - 0.2f * e, 1.55f, 3.7f); look = R(-0.05f, 1.95f, 0.35f); fov = 50f; }
        }

        private Vector3 Crown() { return marks[0] - _to * (1.62f * (0.72f + 0.28f * girth)) + Vector3.up * 0.05f; }

        // Whoever it belongs to hasn't noticed. up: how much of it's there; fear: arms up, eyes wide; drawn: how much has gone up the straw.
        private void Shade(float up, float fear, float drawn)
        {
            float s = 0.72f + 0.28f * girth; shade.gameObject.SetActive(up > 0.01f && drawn < 0.99f); Vector3 at = Vector3.Lerp(marks[0], Crown() - Vector3.up * 0.05f, drawn);
            shade.SetPositionAndRotation(at + Vector3.up * 0.022f, Quaternion.LookRotation(-_to)); shade.localScale = new Vector3(s * (1f - 0.75f * drawn) * (1f + 0.10f * drawn * Mathf.Sin(t * 70f)), 1f, s * Mathf.Max(0.01f, up * (1f - drawn)));
            armL.localRotation = Quaternion.Euler(0f, -(70f * (1f - fear)) + fear * 24f * Mathf.Sin(t * 38f), 0f); armR.localRotation = Quaternion.Euler(0f, 70f * (1f - fear) + fear * 24f * Mathf.Sin(t * 38f + 1f), 0f); nob.localRotation = Quaternion.Euler(0f, fear * 9f * Mathf.Sin(t * 33f), 0f);
            float e = Mathf.Max(0.001f, fear); eyeL.localScale = new Vector3(e, 1f, e); eyeR.localScale = new Vector3(e, 1f, e);
        }

        private void Siphons(float s)
        {
            if (_n < 10) _n = 10;
            Dark(0.42f); Vector3 q = Crown(), m = Mouth(); float far = Ez(0.05f, 0.92f, s);
            if (s < 1.12f) Bat("Wait", 0.1f); else Bat("Suck", (s - 1.12f) / (ATTACKS - 1.12f)); m = Mouth();
            Holds(Ez(1.75f, ATTACKS, s) * 0.7f); Vector3 tip = Vector3.Lerp(Aim(), q, far); Straw(m, tip, Mathf.Lerp(0.36f, 1f, far));
            if (Cue(10, s > 0.05f)) Go(telescopes, tip, 1f);
            if (Cue(11, s > 0.94f)) { Go(poke, q, 1f); splash.transform.position = q; splash.Emit(5); }
            if (Cue(12, s > 1.34f)) { air.transform.position = Vector3.Lerp(q, m, 0.3f); air.PlayOneShot(slurp, 1f); }
            Shade(Ez(0.20f, 0.85f, s), Up((s - 0.98f) / 0.3f), Ez(1.42f, ATTACKS, s) * 0.92f);
            for (int i = 0; i < gulps.Length; i++) { float u = (s - 1.42f - 0.15f * i) / 0.62f; Gulp(i, u); }
            if (s < 0.98f) { roll = 0f; eye = tip - _to * 1.75f + _side * 0.55f + Vector3.up * (0.55f - 0.2f * far); look = tip + _to * 0.9f; fov = 60f; }
            else if (s < 1.95f) { roll = 0f; eye = q - _to * 0.55f + _side * 1.75f + Vector3.up * 1.35f; look = q + _to * 0.55f; fov = 58f; }
            else { roll = 180f; float e = Ez(1.95f, ATTACKS, s); eye = m + ahead * (1.15f - 0.1f * e) + _x * 0.42f; look = m - ahead * 0.10f - Vector3.up * 0.02f; fov = 46f; }
        }

        private void Gulp(int i, float u)
        {
            bool on = u > 0f && u < 1f; gulps[i].gameObject.SetActive(on); if (!on) return;
            gulps[i].SetPositionAndRotation(straw.TransformPoint(Along(1f - u)), straw.rotation); gulps[i].localScale = Vector3.one * (0.75f + 0.35f * Mathf.Sin(u * 40f) * 0.3f + 0.25f);
        }

        private void Gone(float s)
        {
            if (Cue(13, true) || _n < 14) { _n = 14; Go(pop, Crown(), 1f); splash.transform.position = Crown(); splash.Emit(22); wisps.transform.position = marks[0] + Vector3.up * girth; wisps.Emit(16); }
            roll = 0f; Dark(0.42f); shade.gameObject.SetActive(false); Bat("Suck", 0.999f); Holds(1f); Vector3 m = Mouth(), q = Crown(); float back = Ez(0.45f, 0.95f, s); Straw(m, Vector3.Lerp(q, Aim(), back), Mathf.Lerp(1f, 0.36f, back));
            if (Cue(14, s > 0.45f)) Go(telescopes, q, 0.8f);
            for (int i = 0; i < gulps.Length; i++) Gulp(i, s < 0.45f ? (s + 0.35f - 0.12f * i) / 0.62f : 2f);
            // What there was of them goes after it.
            if (s < 0.7f) { Vector3 p = marks[0] + Vector3.up * (1.2f * girth) + _side * (0.4f * Mathf.Sin(t * 33f)); wisps.transform.position = Vector3.Lerp(p, q, Mathf.Repeat(t * 5f, 1f)); wisps.Emit(1); }
            float e = Ez(0f, LANDS, s), jolt = 0.08f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 60f); eye = marks[0] - _to * (2.5f + 0.55f * girth) + _side * (2.1f + 0.45f * girth - 0.3f * e) + Vector3.up * (0.95f + 0.25f * girth + jolt); look = marks[0] - _to * 0.55f + Vector3.up * (0.72f * girth); fov = 58f;
        }

        private void Merry(float s)
        {
            straw.gameObject.SetActive(false); for (int i = 0; i < gulps.Length; i++) gulps[i].gameObject.SetActive(false);
            if (Cue(15, s > 0.22f)) Go(gulp, Mouth(), 1f);
            if (Cue(16, s > 1.36f)) { Go(hic, Mouth(), 1f); hiccup.transform.position = Mouth() + ahead * 0.08f; hiccup.Emit(1); }
            if (Cue(17, s > 2.55f)) Go(click, R(-0.55f, 2.3f, 0.2f), 1f);
            if (Cue(18, s > 2.62f)) Go(tolls, bell.position, 0.8f);
            float off = Ez(2.55f, 2.60f, s), last = Ez(GOES - 0.16f, GOES - 0.02f, s); Dark(Mathf.Lerp(0.42f, 0.985f, off) * (1f - last));
            if (last > 0f) { belfry.localScale = Vector3.one * 0.01f; bat.gameObject.SetActive(false); glass.gameObject.SetActive(false); }
            else if (s < 1.85f) { float k = s / 1.85f; Bat("Down", k); InHand(glass, handL, new Vector3(0f, -0.055f, 0.02f), Quaternion.Euler(-78f * Ez(0.10f, 0.22f, k) * (1f - Ez(0.50f, 0.62f, k)), 0f, 0f)); drink.localScale = Vector3.one * Mathf.Max(0.001f, 1f - Ez(0.18f, 0.48f, k)); }
            else { Bat("Cord", (s - 1.85f) / 1.5f); if (s < 2.3f) InHand(glass, handL, new Vector3(0f, -0.055f, 0.02f), Quaternion.identity); else glass.gameObject.SetActive(false); }
            if (s < 1.85f) { roll = 180f; eye = R(0.36f, 2.0f, 1.62f); look = R(0f, 1.98f, 0.25f); fov = 42f; }
            else { roll = 0f; eye = R(0.75f, 1.55f, 4.35f); look = R(-0.05f, 1.98f, 0.1f); fov = 54f; }
        }

        // A minion's: the straw, without the gentleman.
        private void Sip()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit; Vector3 m = home + Vector3.up * 1.2f, q = marks[0] - _to * 0.9f + Vector3.up * 0.05f;
            if (Cue(0, true)) Go(telescopes, m, 0.5f);
            if (Cue(1, k > 0.42f)) Go(slurp, q, 0.5f);
            float far = Ez(0f, 0.40f, k) * (1f - Ez(0.1f, 0.45f, after)); Straw(m, Vector3.Lerp(m + _to * 0.2f, q, far), 0.65f * Mathf.Max(0.05f, far)); if (after > 0.45f) straw.gameObject.SetActive(false);
            for (int i = 0; i < gulps.Length; i++) Gulp(i, (t - 0.42f * tHit - 0.09f * i) / 0.4f);
            if (Cue(2, after >= 0f)) { Go(pop, q, 0.6f); splash.transform.position = q; splash.Emit(8); wisps.transform.position = marks[0] + Vector3.up; wisps.Emit(6); }
        }
    }
}
