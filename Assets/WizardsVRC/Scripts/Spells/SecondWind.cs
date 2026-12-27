using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Second Wind: between rounds (Tools/blender/spells/second_wind.py, Editor/Spells/SecondWindBuilder.cs).
    ///   arrival   ding ding ding: a corner (turned a little, so it isn't the other side standing at the back of it), and in hops who's in it: a kangaroo, with the stool; and there's somebody in the pouch
    ///   display   a word of advice (one, two, duck). What he'd do to a bucket. And the towel, which is longer than you'd think
    ///   attack    he fans; he winds right up; and lets them have it
    ///   result    round and round them it goes, up from their feet
    ///   exit      he sits down. ROUND 2, says the card. And the small one throws in the towel
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SecondWind : UdonSharpBehaviour
    {
        public const int CARD = 204, AIRS = 3;
        public const float ARRIVES = 3.2f, ATTACKS = 2.1f, LANDS = 2.3f, GOES = 3.4f, QUICK = 0.8f, MAT = 0.232f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform ring, roo, head, pawL, pawR, joey, stool, bucket, waist, towel, whirl, whirl2;
        public Transform[] folds, airs;
        public Animator coaches;
        public ParticleSystem puffs, lines, leaves, hearts, motes, chips;
        public AudioSource fx, voice;
        public AudioClip up, bell, hop, sets, peep, talk, jab, crunch, clang, pull, flap, whoosh, gale, fresh, ding, card, phew, flump;

        private Vector3 _f, _x, _to, _side, _seat, _turn;
        private float _far;
        private int _n, _flaps;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + _f * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, float v) { if (c == null) return; voice.transform.position = head.position; voice.PlayOneShot(c, v); }

        public void Open()
        {
            _f = Quaternion.Euler(0f, 46f, 0f) * ahead; _x = Vector3.Cross(Vector3.up, _f); _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to = _far > 0.5f ? _to / _far : ahead; _side = Vector3.Cross(Vector3.up, _to); _seat = R(0f, MAT, -0.35f); _turn = _f;
            _n = 0; _flaps = 0; roll = 0f; coaches.speed = 0f; ring.SetPositionAndRotation(home, Quaternion.LookRotation(_f)); ring.gameObject.SetActive(!small); roo.gameObject.SetActive(false); stool.gameObject.SetActive(false); bucket.gameObject.SetActive(false); towel.gameObject.SetActive(false); whirl.gameObject.SetActive(false); whirl2.gameObject.SetActive(false); for (int i = 0; i < AIRS; i++) airs[i].gameObject.SetActive(false); world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        private void Corner() { ring.localScale = Vector3.one * Mathf.Max(0.01f, Up(t / 0.7f) * Off()); }
        private void Roo(string c, float k, Vector3 at, Vector3 face) { float s = Ez(0.2f, 0.7f, Off()); roo.gameObject.SetActive(s > 0.02f); roo.SetPositionAndRotation(at, Quaternion.LookRotation(face)); roo.localScale = Vector3.one * Mathf.Max(0.01f, s); coaches.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Stool(Vector3 p, float turn) { float s = Ez(0.1f, 0.6f, Off()); stool.gameObject.SetActive(s > 0.02f); stool.SetPositionAndRotation(p, Quaternion.LookRotation(_f) * Quaternion.Euler(0f, 0f, turn)); stool.localScale = Vector3.one * Mathf.Max(0.01f, s); }
        // Tin. c: how much he's crushed it.
        private void Bucket(Vector3 p, Quaternion q, float c, float s) { bucket.gameObject.SetActive(s > 0.02f); bucket.SetPositionAndRotation(p, q); bucket.localScale = Vector3.one * Mathf.Max(0.01f, s); waist.localScale = new Vector3(1f - 0.66f * c, 1f, 1f + 0.18f * c); waist.localRotation = Quaternion.Euler(0f, 38f * c, 9f * c); }
        // The towel, from between his paws. swing: which way it hangs (0 straight down, 90 straight out _f); wave: how much it's rippling, and how far through that it is.
        private void Towel(Vector3 p, Vector3 face, float swing, float wave, float at, float bends) { towel.gameObject.SetActive(true); towel.SetPositionAndRotation(p, Quaternion.LookRotation(face) * Quaternion.Euler(-swing, 0f, 0f)); towel.localScale = Vector3.one; for (int i = 1; i < folds.Length; i++) folds[i].localRotation = Quaternion.Euler(bends + wave * Mathf.Sin(at * 6.2832f - i * 0.95f), 0f, 0f); }
        private Vector3 Grip() { return Vector3.Lerp(pawL.position, pawR.position, 0.5f) + _turn * 0.06f; }

        public void Play()
        {
            if (small) { Quick(); return; }
            Corner();
            if (t < tShow) Arrives();
            else if (t < tHold) Coaches(t - tShow);
            else if (t < tGo) { Fans(t - tHold + 1.15f); Fanned(1f); }
            else if (t < tHit) Blows(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Sits(t - tHit - LANDS);
        }

        private void Pail(float s) { Bucket(R(-0.66f, MAT, 0.16f), Quaternion.LookRotation(_f + _x * 0.4f), 0f, s); }

        private void Arrives()
        {
            if (Cue(0, t > 0.12f)) Go(up, R(0f, 0.8f, -1f), 1f);
            if (Cue(1, t > 0.52f)) Go(bell, R(1.45f, 0.9f, 0.6f), 1f);
            if (Cue(2, t > 0.95f)) Go(hop, R(-1.4f, 0.4f, 0.8f), 1f);
            if (Cue(3, t > 1.40f)) { puffs.transform.position = R(-0.9f, MAT + 0.05f, 0.5f); puffs.Emit(4); }
            if (Cue(4, t > 1.50f)) Go(hop, R(-0.5f, 0.4f, 0f), 1f);
            if (Cue(5, t > 1.95f)) { puffs.transform.position = _seat; puffs.Emit(5); }
            if (Cue(6, t > 2.41f)) { Go(sets, stool.position, 1f); puffs.transform.position = stool.position; puffs.Emit(3); }
            if (Cue(7, t > 2.62f)) Go(peep, joey.position, 1f);
            Pail(Up((t - 0.45f) / 0.3f)); Vector3 a = R(-2.05f, MAT, 1.55f), b = R(-0.95f, MAT, 0.55f);
            if (t > 0.95f) { if (t < 1.50f) { float k = (t - 0.95f) / 0.55f; Roo("Hop", k, Vector3.Lerp(a, b, Ez(0.14f, 0.84f, k)), _x * 0.8f - _f * 0.45f + _f * 0.5f); roo.localScale = Vector3.one * Ez(0f, 0.25f, k); } else if (t < 2.05f) { float k = (t - 1.50f) / 0.55f; Roo("Hop", k, Vector3.Lerp(b, _seat, Ez(0.14f, 0.84f, k)), Vector3.Slerp(_x * 0.8f + _f * 0.05f, _f, k)); } else Roo("Set", (t - 2.05f) / 0.8f, _seat, _f); Vector3 held = pawR.position - Vector3.up * 0.44f, down = R(0.58f, MAT, -0.02f); if (t < 2.41f) Stool(Vector3.Lerp(held, down, Ez(2.30f, 2.41f, t)), 16f * (1f - Ez(2.2f, 2.41f, t)) * Mathf.Sin(t * 9f)); else Stool(down, 0f); }
            if (t < 0.95f) { float e = Ez(0f, 0.95f, t); eye = R(1.2f - 0.3f * e, 1.7f, 5.0f - 0.4f * e); look = R(0f, 0.95f, -0.2f); fov = 56f; } else if (t < 2.05f) { float e = Ez(0.95f, 2.05f, t); eye = R(0.9f - 0.3f * e, 1.35f, 3.95f - 0.2f * e); look = R(-0.35f + 0.3f * e, 1.10f, 0.1f); fov = 56f; } else { float e = Ez(2.05f, ARRIVES, t); eye = R(-0.60f + 0.2f * e, 1.40f, 2.75f - 0.2f * e); look = R(0.10f, 1.12f, -0.3f); fov = 53f; }
        }

        private void Coaches(float s)
        {
            if (_n < 8) _n = 8; Stool(R(0.58f, MAT, -0.02f), 0f); float k = (s - 1.50f) / 1.6f;
            if (Cue(8, s > 0.05f)) Say(talk, 1f);
            if (Cue(9, s > 0.50f)) Say(jab, 1f);
            if (Cue(10, s > 0.95f)) Go(peep, joey.position, 0.8f);
            if (Cue(11, k > 0.43f)) { Go(crunch, bucket.position, 1f); chips.transform.position = bucket.position; chips.Emit(6); }
            if (Cue(12, k > 0.90f)) Say(whoosh, 0.5f);
            if (Cue(13, s > 3.22f)) Go(pull, joey.position, 1f);
            if (Cue(14, s > 3.42f)) Go(clang, R(-0.3f, 0.6f, -2.6f), 1f);
            if (s < 1.5f) { Roo("Talk", s / 1.5f, _seat, _f); Pail(1f); float e = Ez(0f, 1.5f, s); eye = R(0.22f - 0.15f * e, 1.42f, 2.15f - 0.1f * e); look = R(0f, 1.25f, -0.3f); fov = 52f; return; }
            if (s < 3.1f)
            {
                Roo("Crush", k, _seat, _f); Vector3 mid = Vector3.Lerp(pawL.position, pawR.position, 0.5f) - Vector3.up * 0.15f; Quaternion q = Quaternion.LookRotation(_f); float c = Ez(0.42f, 0.55f, k);
                if (k < 0.12f) Pail(1f); else if (k < 0.72f) Bucket(Vector3.Lerp(R(-0.66f, MAT, 0.16f), mid, Ez(0.10f, 0.22f, k)), q, c, 1f); else if (k < 0.90f) Bucket(Vector3.Lerp(mid, pawR.position - Vector3.up * 0.12f, Ez(0.72f, 0.80f, k)), q * Quaternion.Euler(-60f * Ez(0.74f, 0.9f, k), 0f, 0f), 1f, 1f); else { float f = (k - 0.90f) * 1.6f; Bucket(R(0.24f, MAT + 1.45f, -0.48f) + (-_f * 3.0f + Vector3.up * 3.2f - _x * 0.8f) * f - Vector3.up * (4.9f * f * f), q * Quaternion.Euler(-600f * f, 0f, 0f), 1f, 1f); }
                float e = Ez(1.5f, 3.1f, s); eye = R(-0.32f + 0.2f * e, 1.36f, 1.95f); look = R(0f, 1.18f, -0.2f); fov = 52f; return;
            }
            bucket.gameObject.SetActive(false); float p = (s - 3.1f) / 0.75f;
            if (p < 1f)
            {
                Roo("Pull", p, _seat, _f); if (p > 0.30f) { Vector3 from = joey.position + _f * 0.10f + Vector3.up * 0.02f, to = Vector3.Lerp(pawR.position, Grip(), Ez(0.72f, 0.95f, p)); if (p < 0.76f) { Vector3 d = from - to; towel.gameObject.SetActive(true); towel.SetPositionAndRotation(to, Quaternion.FromToRotation(Vector3.down, d.normalized) * Quaternion.LookRotation(_f)); towel.localScale = new Vector3(0.5f, Mathf.Max(0.05f, d.magnitude / 0.84f), 1f); for (int i = 1; i < folds.Length; i++) folds[i].localRotation = Quaternion.identity; } else Towel(to, _f, 25f * Ez(0.76f, 1f, p), 10f, p * 2f, 0f); }
                eye = R(-0.05f, 1.32f, 2.25f); look = R(0f, 1.16f, -0.2f); fov = 52f; return;
            }
            Fans(s - 3.85f); Fanned(Ez(3.85f, 5f, s));
        }

        private void Fanned(float e) { eye = R(0.55f + 0.35f * e, 1.20f - 0.15f * e, 2.45f + 0.3f * e); look = R(0f, 1.18f, -0.1f); fov = 53f; }
        // One beat of it's .44 of a second.
        private void Fans(float f) { float k = Mathf.Repeat(f / 0.44f, 1f); Roo("Flap", k, _seat, _f); Stool(R(0.58f, MAT, -0.02f), 0f); Towel(Grip(), _f, 38f + 42f * Mathf.Cos((k - 0.18f) * 6.2832f), 13f, k, 0f); int n = Mathf.FloorToInt(f / 0.44f) + 1; if (n != _flaps && k > 0.15f) { _flaps = n; Go(flap, towel.position, 1f); } lines.transform.SetPositionAndRotation(R(0f, 1.15f, 0.5f), Quaternion.LookRotation(_f)); if (Mathf.Repeat(t * 23f, 1f) < 0.4f) lines.Emit(1); }

        private void Air(int i, float u, float s) { bool on = u > 0f && u < 1f; airs[i].gameObject.SetActive(on); if (!on) return; Vector3 a = _seat + _to * 0.6f + Vector3.up * 1.05f, b = marks[0] + Vector3.up * (1.0f * girth); Vector3 p = Vector3.Lerp(a, b, u) + _side * (0.55f * (i - 1) * Mathf.Sin(u * Mathf.PI)) + Vector3.up * (0.16f * Mathf.Sin(u * 9f + i * 2f)); float g = s * Ez(0f, 0.18f, u) * (1f - Ez(0.9f, 1f, u)); airs[i].SetPositionAndRotation(p, Quaternion.LookRotation(b - a) * Quaternion.Euler(0f, 0f, 50f * i + 90f * u)); airs[i].localScale = new Vector3(1.7f, 1.7f, 2.1f) * Mathf.Max(0.01f, g); }

        private void Blows(float s)
        {
            if (_n < 15) _n = 15; Stool(R(0.58f, MAT, -0.02f), 0f); float w = Mathf.Clamp01(s / 0.55f), b = (s - 0.55f) / 0.9f; Vector3 d = Vector3.Slerp(_f, _to, Ez(0f, 0.4f, s)); _turn = d;
            if (Cue(15, true)) Say(whoosh, 1f);
            if (Cue(16, s > 0.60f)) { Go(gale, R(0f, 1.2f, 0.4f), 1f); puffs.transform.position = _seat + _to * 0.8f + Vector3.up * 0.3f; puffs.Emit(6); }
            if (b < 0f) { Roo("Wind", w, _seat, d); Towel(Grip(), d, Mathf.Lerp(40f, -128f, Ez(0f, 0.9f, w)), 9f, s * 2f, -5f * w); } else { Roo("Blow", b, _seat, d); Towel(Grip(), d, Mathf.Lerp(-128f, 88f, Ez(0f, 0.26f, b)) - 60f * Ez(0.35f, 0.9f, b), 16f * (1f - b), s * 3f, Mathf.Lerp(-12f, 6f, Ez(0f, 0.3f, b))); }
            float u = (s - 0.66f) / (ATTACKS - 0.66f); for (int i = 0; i < AIRS; i++) Air(i, u * 1.08f - 0.04f * i, 1f); Vector3 p = Vector3.Lerp(_seat + _to * 0.6f + Vector3.up * 1.05f, marks[0] + Vector3.up * girth, Mathf.Clamp01(u)); if (u > 0f) { leaves.transform.position = p; if (Mathf.Repeat(t * 29f, 1f) < 0.6f) leaves.Emit(1); lines.transform.SetPositionAndRotation(p - _to * 0.6f, Quaternion.LookRotation(_to)); lines.Emit(1); }
            if (s < 0.80f) { float e = Ez(0f, 0.75f, s); eye = R(-0.62f + 0.15f * e, 0.95f, 2.55f + 0.3f * e); look = R(0f, 1.38f, -0.2f); fov = 58f; } else if (s < 1.52f) { eye = p - _to * 1.9f + Vector3.up * 0.55f + _side * 0.9f; look = p + _to * 1.6f; fov = 62f; roll = 3f * Mathf.Sin(s * 8f); } else Front(Ez(1.52f, ATTACKS, s) * 0.4f);
        }

        private void Front(float e) { roll = 0f; eye = marks[0] - _to * (3.55f - 0.3f * e) + _side * (0.9f - 0.3f * e) + Vector3.up * (1.15f + 0.1f * e); look = marks[0] + Vector3.up * (1.12f * girth); fov = 52f; }

        private void Lands(float s)
        {
            if (_n < 17) _n = 17; _turn = _f; Stool(R(0.58f, MAT, -0.02f), 0f); Roo("Flap", 0f, _seat, _f); Towel(Grip(), _f, 10f, 4f, s, 0f); for (int i = 0; i < AIRS; i++) airs[i].gameObject.SetActive(false);
            if (Cue(17, true)) { Go(fresh, marks[0] + Vector3.up, 1f); hearts.transform.position = marks[0] + Vector3.up * (1.2f * girth); hearts.Emit(8); }
            if (Cue(18, s > 0.85f)) { hearts.transform.position = marks[0] + Vector3.up * (1.2f * girth); hearts.Emit(6); }
            if (Cue(19, s > 1.55f)) Go(ding, R(1.45f, 0.9f, 0.6f), 1f);
            for (int i = 0; i < 2; i++) { Transform w = i == 0 ? whirl : whirl2; float a = s - 0.55f * i, up_ = Ez(0f, 0.7f, a), go = Ez(1.15f, 1.65f, a), g = 1.45f * girth * (1f + 0.25f * i + 0.35f * go); w.gameObject.SetActive(a > 0f && go < 0.98f); w.SetPositionAndRotation(marks[0] + Vector3.up * (0.05f + 1.5f * girth * go), Quaternion.Euler(0f, -430f * a + 90f * i, 0f)); w.localScale = new Vector3(g, Mathf.Max(0.02f, 2.05f * girth * up_ * (1f - 0.7f * go)), g); }
            if (Mathf.Repeat(t * 31f, 1f) < 0.7f && s < 1.7f) { float a = s * 9f; Vector3 p = marks[0] + Quaternion.Euler(0f, a * 57f, 0f) * Vector3.forward * (0.75f * girth) + Vector3.up * (2.0f * girth * Mathf.Repeat(s * 1.3f, 1f)); motes.transform.position = p; motes.Emit(1); leaves.transform.position = p; if (Mathf.Repeat(t * 9f, 1f) < 0.4f) leaves.Emit(1); }
            Front(0.4f + 0.6f * Ez(0f, LANDS, s));
        }

        private void Sits(float s)
        {
            if (_n < 20) _n = 20; whirl.gameObject.SetActive(false); whirl2.gameObject.SetActive(false); Stool(R(0f, MAT, -0.45f), 0f); Roo("Sit", s / 2.6f, R(0f, MAT, -0.32f), _f);
            if (Cue(20, s > 0.04f)) Say(phew, 1f);
            if (Cue(21, s > 0.28f)) Go(card, joey.position + Vector3.up * 0.4f, 1f);
            if (Cue(22, s > 0.50f)) Go(peep, joey.position, 1f);
            if (Cue(23, s > 1.56f)) Go(peep, joey.position, 0.8f);
            if (Cue(24, s > 1.98f)) { Go(flump, head.position, 1f); puffs.transform.position = head.position; puffs.Emit(2); }
            if (Cue(25, s > 2.75f)) Go(ding, R(1.45f, 0.9f, 0.6f), 0.7f);
            float u = Mathf.Clamp01((s - 1.55f) / 0.43f); if (s < 1.55f) towel.gameObject.SetActive(false); else { Vector3 a = joey.position + _f * 0.2f + Vector3.up * 0.2f, b = head.position + Vector3.up * 0.235f + _f * 0.115f; if (u < 1f) Towel(Vector3.Lerp(a, b, u) + Vector3.up * (0.55f * 4f * u * (1f - u)), _f, 130f * (1f - u), 30f, s * 3f, 0f); else Towel(b, _f, -4f * Mathf.Exp(-4f * (s - 1.98f)) * Mathf.Cos(s * 16f), 3f * Mathf.Exp(-3f * (s - 1.98f)), s, 1.5f); towel.localScale = Vector3.one * (0.86f * Mathf.Max(0.01f, Ez(0.2f, 0.7f, Off()))); }
            float e = Ez(0f, 2.4f, s); eye = R(0.28f - 0.2f * e, 1.36f, 2.45f - 0.25f * e); look = R(0f, 1.16f, -0.3f); fov = 50f;
        }

        // A minion's: a breath of it.
        private void Quick()
        {
            float after = t - tHit, u = Mathf.Clamp01(t / QUICK); if (Cue(0, true)) Go(gale, home + Vector3.up, 0.35f); for (int i = 0; i < AIRS; i++) Air(i, u * 1.05f - 0.05f * i, 0.6f); if (Cue(1, after >= 0f)) { Go(fresh, marks[0] + Vector3.up, 0.4f); hearts.transform.position = marks[0] + Vector3.up * (1.2f * girth); hearts.Emit(4); }
            whirl.gameObject.SetActive(after > 0f && after < 0.55f); whirl.SetPositionAndRotation(marks[0] + Vector3.up * 0.05f, Quaternion.Euler(0f, -500f * after, 0f)); whirl.localScale = new Vector3(1.2f * girth, 1.6f * girth * Mathf.Max(0.02f, Ez(0f, 0.25f, after) * (1f - Ez(0.35f, 0.55f, after))), 1.2f * girth);
        }
    }
}
