using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Sphinx of Scales: which is the heavier (Tools/blender/spells/sphinx_of_scales.py, Editor/Spells/SphinxOfScalesBuilder.cs).
    ///   arrival   the court; the judge is asleep. The clerk rings his bell; she wakes, and shakes out her wings
    ///   display   a pound of iron in one pan; in the other a pound of feathers, rather more to look at. Dead level. He looks from one to the other... She puts a paw over her face
    ///   attack    she hooks out the iron, and flicks it away; it's got a good deal heavier by the time it's over them
    ///   result    down it comes. A feather comes down after it, and that's what does it
    ///   exit      he's tried it himself: level. He's very pleased. She puts her paw on the feathers
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SphinxOfScales : UdonSharpBehaviour
    {
        public const int CARD = 178;
        public const float ARRIVES = 3.4f, ATTACKS = 2.8f, LANDS = 2.2f, GOES = 3.9f, QUICK = 1.0f, FLOOR = 0.055f, PAN = 0.822f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform court, sphinx, brow, clerk, balance, beam, panL, panR, iron, ton, down, feather, cracks, shade;
        public Animator judges, puzzles;
        public ParticleSystem zeds, whats, plumes, dust, chips, glints, puff;
        public AudioSource fx, voice;
        public AudioClip snore, bells, wings, growl, huh, hm, scratch, sigh, slap, creak, ting, fluff, fall, dong, tik, crack, pop, whee, downs;

        private Vector3 _x, _to, _side, _from, _over;
        private float _far, _big, _swing, _tilt;
        private int _n;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, Vector3 p, float v) { if (c == null) return; voice.transform.position = p; voice.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 2.35f * girth; _over = marks[0] + Vector3.up * (_big + 6.5f);
            _n = 0; roll = 0f; _tilt = 0f; judges.speed = 0f; puzzles.speed = 0f; Quaternion q = Quaternion.LookRotation(ahead);
            court.SetPositionAndRotation(home, q); sphinx.SetPositionAndRotation(R(0f, 0.78f, -0.52f), q); balance.SetPositionAndRotation(R(0f, FLOOR, 0.36f), q); court.gameObject.SetActive(!small); sphinx.gameObject.SetActive(!small); clerk.gameObject.SetActive(!small); balance.gameObject.SetActive(!small); down.gameObject.SetActive(!small); iron.gameObject.SetActive(!small);
            ton.gameObject.SetActive(false); feather.gameObject.SetActive(false); cracks.gameObject.SetActive(false); shade.gameObject.SetActive(false); world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        // The court and the balance; tilt: how far the right side of it's down (degrees). heap: how much is left in that pan, and how squashed it is.
        private void Court(float tilt, float heap, float squash)
        {
            float off = Off(), s = Mathf.Max(0.01f, Up(t / 0.8f) * off), b = Mathf.Max(0.01f, Ez(0.35f, 0.65f, t) * off); court.localScale = Vector3.one * s; sphinx.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0.2f, 0.6f, t) * off); sphinx.position = R(0f, 0.78f * s, -0.52f); balance.localScale = Vector3.one * b;
            _tilt = tilt; beam.localRotation = Quaternion.Euler(0f, 0f, -tilt); panL.localRotation = Quaternion.Euler(0f, 0f, tilt); panR.localRotation = Quaternion.Euler(0f, 0f, tilt); Quaternion q = Quaternion.LookRotation(ahead);
            down.gameObject.SetActive(heap > 0.02f); down.SetPositionAndRotation(panR.position - Vector3.up * (PAN * b), q); down.localScale = new Vector3(heap * b * (1f + 0.35f * (1f - squash)), heap * b * squash, heap * b * (1f + 0.35f * (1f - squash)));
        }
        private void Iron(bool on) { iron.gameObject.SetActive(on); if (!on) return; iron.SetPositionAndRotation(panL.position - Vector3.up * (PAN * balance.localScale.x), Quaternion.LookRotation(ahead)); iron.localScale = balance.localScale; }
        private void Judge(string c, float k) { judges.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Clerk(string c, float k, Vector3 at, Quaternion q, float s) { clerk.gameObject.SetActive(s > 0.02f); clerk.SetPositionAndRotation(at, q); clerk.localScale = Vector3.one * Mathf.Max(0.01f, s); puzzles.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private Vector3 Crate() { return R(0f, 0.31f, 0.97f); }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Weighs(t - tShow);
            else if (t < tGo) { Court(0f, 1f, 1f); Iron(true); Judge("Idle", ((t - tHold) / 2.6f) % 1f); Clerk("Scratch", 1f, Crate(), Quaternion.LookRotation(ahead), 1f); Face(1f); }
            else if (t < tHit) Flicks(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Settles(t - tHit - LANDS);
        }

        private void Face(float e) { eye = R(0.22f - 0.12f * e, 2.02f, 1.62f - 0.16f * e); look = R(0f, 1.86f, -0.12f); fov = 50f; }

        private void Arrives()
        {
            if (Cue(0, t > 0.30f)) Say(snore, brow.position, 1f);
            if (Cue(1, t > 1.02f)) Go(bells, R(0.40f, 0.7f, 1.04f), 1f);
            if (Cue(2, t > 1.70f)) Say(growl, brow.position, 1f);
            if (Cue(3, t > 2.18f)) Go(wings, R(0f, 1.6f, -0.6f), 1f);
            Court(0f, 1f, 1f); Iron(true); if (t < 1.35f && Mathf.Repeat(t * 2.6f, 1f) < 0.06f) { zeds.transform.position = brow.position + Vector3.up * 0.3f; zeds.Emit(1); }
            if (t < 1.42f) Judge("Sleep", Mathf.Repeat(t / 2.6f, 1f)); else Judge("Wake", (t - 1.42f) / 1.98f); Clerk("Bell", (t - 0.85f) / 1.0f, Crate(), Quaternion.LookRotation(ahead), Ez(0.45f, 0.7f, t)); if (t > 2.2f && t < 2.6f && Mathf.Repeat(t * 23f, 1f) < 0.5f) { dust.transform.position = R(0f, 1.0f, -0.8f); dust.Emit(1); }
            if (t < 0.92f) { float e = Ez(0f, 0.92f, t); eye = R(1.4f - 0.4f * e, 1.8f, 5.2f - 0.6f * e); look = R(0f, 1.35f, -0.3f); fov = 60f; } else if (t < 1.46f) { eye = R(0.55f, 1.15f, 2.55f); look = R(0.12f, 1.02f, 0.6f); fov = 52f; } else { float e = Ez(1.46f, ARRIVES, t); eye = R(-1.15f + 0.20f * e, 1.30f + 0.30f * e, 2.65f - 0.35f * e); look = R(0.02f, 1.78f, -0.35f); fov = 60f; }
        }

        private void Weighs(float s)
        {
            if (_n < 4) _n = 4;
            if (Cue(4, s > 0.10f)) Go(creak, balance.position + Vector3.up * 1.6f, 0.7f);
            if (Cue(5, s > 1.52f)) Say(hm, clerk.position, 1f);
            if (Cue(6, s > 2.62f)) { Say(huh, clerk.position, 1f); whats.transform.position = clerk.position + Vector3.up * 1.02f; whats.Emit(1); }
            if (Cue(7, s > 2.72f)) Go(scratch, clerk.position + Vector3.up * 0.8f, 1f);
            if (Cue(8, s > 3.92f)) Go(slap, brow.position, 1f);
            if (Cue(9, s > 4.04f)) Say(sigh, brow.position, 1f);
            Court(0.7f * Mathf.Sin(s * 2.4f) * Mathf.Exp(-0.9f * s), 1f, 1f); Iron(true); if (s < 3.15f) Judge("Idle", Mathf.Repeat(s / 2.6f, 1f)); else Judge("Palm", (s - 3.15f) / 1.85f);
            Quaternion q = Quaternion.LookRotation(ahead); if (s < 1.30f) Clerk("Bell", 1f, Crate(), q, 1f); else if (s < 2.60f) Clerk("Look", (s - 1.30f) / 1.30f, Crate(), q, 1f); else Clerk("Scratch", (s - 2.60f) / 1.2f, Crate(), q, 1f);
            if (s < 1.30f) { float e = Ez(0.15f, 1.15f, s); eye = R(-0.80f + 1.65f * e, 1.22f + 0.08f * e, 1.62f + 0.20f * e); look = R(-0.98f + 1.96f * e, 1.02f + 0.06f * e, 0.36f); fov = 46f; } else if (s < 3.15f) { float e = Ez(1.3f, 3.15f, s); eye = R(0.10f - 0.10f * e, 1.10f, 2.45f - 0.45f * e); look = R(0f, 0.98f, 0.9f); fov = 58f - 6f * e; } else Face(Ez(3.15f, 5f, s));
        }

        // How far the iron's gone. Up it goes, and away over the foe.
        private Vector3 Path(float u) { return Vector3.Lerp(_from, _over, u) + Vector3.up * (3.0f * 4f * u * (1f - u)); }

        private void Flicks(float s)
        {
            if (_n < 10) _n = 10;
            if (Cue(10, s > 0.58f)) { Go(ting, _from, 1f); glints.transform.position = _from + Vector3.up * 0.15f; glints.Emit(10); }
            if (Cue(11, s > 0.70f)) { Go(fluff, panR.position, 1f); plumes.transform.position = panR.position - Vector3.up * 0.35f; plumes.Emit(16); }
            if (Cue(12, s > 1.22f)) { Go(pop, iron.position, 1f); puff.transform.position = iron.position; puff.Emit(5); }
            if (Cue(13, s > 1.52f)) Go(fall, _over, 1f);
            float f = s - 0.58f, u = Mathf.Clamp01(f / 0.95f), drop = f > 0f ? 17f * Up(f / 0.55f) : 0f; Court(drop, 1f, f > 0.10f ? 1f - 0.30f * Mathf.Exp(-5f * (f - 0.10f)) : 1f); if (f <= 0f) { Iron(true); _from = iron.position; }
            Judge("Flick", s / 0.58f * 0.54f + (s > 0.58f ? 0f : 0f)); if (s > 0.58f) Judge("Flick", 0.54f + f * 0.9f); Clerk("Duck", (s - 0.50f) / 0.7f, Crate(), Quaternion.LookRotation(ahead), 1f);
            bool heavy = s > 1.22f; Vector3 p = Path(u); if (f > 0f) { iron.gameObject.SetActive(!heavy); iron.SetPositionAndRotation(p, Quaternion.LookRotation(_to) * Quaternion.Euler(-300f * f, 90f, 40f * f)); iron.localScale = Vector3.one * (1f + 2.6f * u); }
            float d = Mathf.Clamp01((s - 2.18f) / (ATTACKS - 2.18f)); ton.gameObject.SetActive(heavy);
            if (heavy) { float g = Mathf.Lerp(0.30f, 1f, Up((s - 1.22f) / 0.30f)); ton.localScale = Vector3.one * (g * (s < 1.60f ? 1.15f : _big)); if (s < 1.60f) ton.SetPositionAndRotation(p - Vector3.up * 0.3f, Quaternion.LookRotation(-_to) * Quaternion.Euler(-90f * (1f - Ez(1.2f, 1.6f, s)), 60f * (1f - Ez(1.2f, 1.6f, s)), 0f)); else ton.SetPositionAndRotation(marks[0] + Vector3.up * ((_big + 6.5f) * (1f - d * d)), Quaternion.LookRotation(-_to)); }
            shade.gameObject.SetActive(s > 1.60f); if (s > 1.60f) { shade.SetPositionAndRotation(marks[0] + Vector3.up * 0.03f, Quaternion.identity); shade.localScale = new Vector3(1f, 1f, 1f) * (_big * 0.56f * Ez(1.5f, ATTACKS, s) + 0.01f); }
            if (s < 0.95f) { float e = Ez(0.62f, 0.95f, s); eye = R(-1.75f, 1.40f - 0.25f * e, 2.15f); look = Vector3.Lerp(R(-0.72f, 1.18f, 0.1f), p, e); fov = 56f; } else if (s < 1.60f) { eye = home + _to * (_far * 0.42f) + _side * 2.3f + Vector3.up * 1.0f; look = p; fov = 30f; } else Front(Ez(1.6f, ATTACKS, s) * 0.4f, 0f);
        }

        private void Front(float e, float jolt) { roll = jolt * 12f; eye = marks[0] - _to * (3.9f + 1.35f * girth - 0.3f * e) + _side * (1.5f - 0.5f * e) + Vector3.up * (0.95f + 0.45f * girth + jolt); look = marks[0] + Vector3.up * (0.52f * _big); fov = 60f; }

        private void Lands(float s)
        {
            if (_n < 14) _n = 14; Court(17f, 1f, 1f); iron.gameObject.SetActive(false); Judge("Idle", Mathf.Repeat(s / 2.6f, 1f)); Vector3 top = marks[0] + Vector3.up * (1.335f * _big);
            if (Cue(14, true)) { Go(dong, marks[0] + Vector3.up, 1f); for (int i = 0; i < 12; i++) { dust.transform.position = marks[0] + Quaternion.Euler(0f, 30f * i, 0f) * Vector3.forward * (0.62f * _big) + Vector3.up * 0.15f; dust.Emit(1); } chips.transform.position = marks[0] + Vector3.up * 0.1f; chips.Emit(16); plumes.transform.position = top + Vector3.up * 0.4f; plumes.Emit(9); }
            if (Cue(15, s > 1.22f)) Go(tik, top, 1f);
            if (Cue(16, s > 1.36f)) { Go(crack, marks[0], 1f); chips.transform.position = marks[0] + Vector3.up * 0.1f; chips.Emit(26); for (int i = 0; i < 8; i++) { dust.transform.position = marks[0] + Quaternion.Euler(0f, 45f * i, 0f) * Vector3.forward * (0.66f * _big) + Vector3.up * 0.15f; dust.Emit(1); } }
            if (Cue(17, s > 1.92f)) { Go(pop, marks[0] + Vector3.up, 0.8f); puff.transform.position = marks[0] + Vector3.up * (0.5f * _big); puff.Emit(9); }
            float sag = 0.14f * _big * Ez(1.36f, 1.41f, s), q_ = 0.16f * Mathf.Exp(-7f * s) * Mathf.Cos(s * 34f) + 0.05f * (s > 1.36f ? Mathf.Exp(-9f * (s - 1.36f)) * Mathf.Cos((s - 1.36f) * 40f) : 0f), gone = s < 1.93f ? 1f : 0f; ton.gameObject.SetActive(gone > 0.02f); ton.SetPositionAndRotation(marks[0] - Vector3.up * sag, Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, 0f, 1.6f * Ez(1.36f, 1.41f, s))); ton.localScale = new Vector3(_big * (1f + 0.6f * q_), _big * (1f - q_), _big * (1f + 0.6f * q_)) * Mathf.Max(0.01f, gone);
            shade.gameObject.SetActive(false); cracks.gameObject.SetActive(true); cracks.SetPositionAndRotation(marks[0] + Vector3.up * 0.02f, Quaternion.LookRotation(_to)); cracks.localScale = new Vector3(1f, 1f, 1f) * (_big * (0.62f * Ez(0f, 0.08f, s) + 0.30f * Ez(1.36f, 1.42f, s)) + 0.01f);
            float u = Mathf.Clamp01(s / 1.22f), w = (1f - u) * 0.55f * girth; bool lone = s < 1.93f; feather.gameObject.SetActive(lone); Vector3 at = top - Vector3.up * (sag - 0.02f) + Vector3.up * (1.35f * girth * (1f - u)) + _side * (w * Mathf.Sin(s * 7f)) + _side * (0.05f * girth * u); feather.SetPositionAndRotation(at, Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, 24f * Mathf.Sin(s * 5f) * (1f - u) + 12f, 26f * Mathf.Cos(s * 7f) * (1f - u))); feather.localScale = Vector3.one * (0.42f * girth);
            Front(0.4f + 0.6f * Ez(0f, LANDS, s), 0.16f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 58f) + (s > 1.36f ? 0.10f * Mathf.Exp(-7f * (s - 1.36f)) * Mathf.Sin((s - 1.36f) * 62f) : 0f)); if (s > 0.42f && s < 1.36f) { float e = Ez(0.42f, 1.3f, s); roll = 0f; eye = top - _to * ((2.3f - 0.3f * e) * girth) + _side * (0.9f * girth) + Vector3.up * (0.10f * girth); look = top + Vector3.up * (0.42f * girth * (1f - e)); fov = 48f; }
        }

        private void Settles(float s)
        {
            roll = 0f; if (_n < 18) _n = 18; ton.gameObject.SetActive(false); feather.gameObject.SetActive(false); cracks.localScale = Vector3.one * (_big * 0.92f * (1f - Ez(0.3f, 1.4f, s)) + 0.01f); if (s > 1.45f) cracks.gameObject.SetActive(false);
            if (Cue(18, s > 0.28f)) Say(hm, clerk.position, 1f);
            if (Cue(19, s > 1.60f)) { Go(fluff, panR.position, 1f); plumes.transform.position = panR.position - Vector3.up * 0.4f; plumes.Emit(30); }
            if (Cue(20, s > 1.63f)) Say(whee, R(-1f, 2f, 0.36f), 1f);
            if (Cue(21, s > 2.62f)) { Go(downs, R(-2.4f, 2f, 1f), 0.8f); }
            if (Cue(22, s > 2.86f)) Say(sigh, brow.position, 0.7f);
            float f = s - 1.58f, tilt = f > 0f ? 18f * Up(f / 0.6f) : 0.5f * Mathf.Sin(s * 5f) * Mathf.Exp(-1.5f * s); Court(tilt, 0.94f, f > 0f ? Mathf.Lerp(1f, 0.34f, Ez(0f, 0.06f, f)) : 1f);
            if (s < 0.98f) Judge("Idle", Mathf.Repeat((s + 0.3f) / 2.6f, 1f)); else if (s < 2.36f) Judge("Press", (s - 0.98f) / 1.0f); else Judge("Rest", (s - 2.36f) / 1.1f);
            Vector3 seat = panL.position - Vector3.up * (PAN * balance.localScale.x) + Vector3.up * 0.0f; if (f < 0f) Clerk("Sit", Mathf.Repeat(s / 1.6f, 1f), seat, Quaternion.LookRotation(ahead + _x * 0.35f), Off()); else { float h = 0.30f + 11f * f - 4.0f * f * f; Clerk("Flung", Mathf.Repeat(f / 0.5f, 1f), R(-1.0f - 0.7f * f, 0.82f + h, 0.36f + 0.4f * f), Quaternion.LookRotation(ahead + _x * 0.35f) * Quaternion.Euler(300f * f, 0f, 220f * f), f < 0.8f ? 1f : 0f); }
            if (s < 1.86f) { float e = Ez(0f, 1.5f, s); eye = R(-0.45f + 0.35f * e, 1.35f + 0.05f * e, 3.25f - 0.25f * e); look = R(-0.10f + 0.10f * e, 1.28f + 0.25f * Ez(1.58f, 1.86f, s), 0.2f); fov = 58f; } else { float e = Ez(1.86f, GOES, s); eye = R(0.45f, 2.20f - 0.10f * e, 1.70f - 0.15f * e); look = R(0f, 1.86f - 0.42f * Ez(2.4f, 3.3f, s), -0.12f); fov = 54f; }
        }

        // A minion's: a small one, and no court.
        private void Quick()
        {
            float after = t - tHit, d = Mathf.Clamp01(t / QUICK), z = 0.62f * girth; Vector3 top = marks[0] + Vector3.up * (1.80f * girth); if (Cue(0, true)) Go(fall, top, 0.4f);
            ton.gameObject.SetActive(after < 0.55f); if (after < 0f) { ton.SetPositionAndRotation(top + Vector3.up * (6f * (1f - d * d)), Quaternion.LookRotation(-_to)); ton.localScale = Vector3.one * z; } else { float u = after / 0.55f; ton.SetPositionAndRotation(Vector3.Lerp(top, marks[0] + _side * (1.2f * girth), u) + Vector3.up * (0.9f * 4f * u * (1f - u) - 0f), Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, 0f, -260f * u)); ton.localScale = Vector3.one * (z * (1f - Ez(0.75f, 1f, u))); }
            if (Cue(1, after >= 0f)) { Go(dong, top, 0.45f); plumes.transform.position = top; plumes.Emit(5); }
        }
    }
}
