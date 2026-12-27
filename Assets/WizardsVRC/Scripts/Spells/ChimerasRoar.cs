using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Chimera's Roar: one of the three has a gift (Tools/blender/spells/chimeras_roar.py, Editor/Spells/ChimerasRoarBuilder.cs).
    ///   arrival   a crag with an echo, and a sign asking you not to. The chimera comes down on it; the goat eats half the sign
    ///   display   the lion shows them how it's done. The snake does its best. Then they both look at the goat. She swallows. "Meh"
    ///   attack    she breathes in. They cover their ears
    ///   result    the crag comes down on everybody
    ///   exit      nobody says anything. (An echo does.) They go on looking at her. She goes on chewing
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class ChimerasRoar : UdonSharpBehaviour
    {
        public const int CARD = 165, MOST = 4, JAGS = 8;
        public const float ARRIVES = 3.4f, ATTACKS = 2.8f, LANDS = 1.9f, GOES = 3.4f, QUICK = 0.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform crag, bite, board, beast, lion, jaw, goat, bleats, snake;
        public Transform[] stones, boulders, rounds, jags;
        public Animator sings;
        public ParticleSystem dust, chips, notes, grit, spit, bangs;
        public AudioSource fx, air;
        public AudioClip land, crunch, chew, ahem, roar, hiss, gulp, meh, slap, inhale, scream, echo, rumble, crash, wind;

        private Vector3 _x, _to, _side, _mid, _at;
        private float _far, _wide, _big;
        private int _n, _many;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _many = Mathf.Min(count, MOST); _mid = Vector3.zero; for (int i = 0; i < _many; i++) _mid += marks[i]; _mid /= Mathf.Max(1, _many); _wide = 0f; for (int i = 0; i < _many; i++) _wide = Mathf.Max(_wide, Vector3.Distance(marks[i], _mid));
            _to = _mid - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.70f + 0.42f * girth; _at = R(0f, 0.20f, -0.15f);
            _n = 0; roll = 0f; sings.speed = 0f; crag.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); crag.gameObject.SetActive(!small); beast.gameObject.SetActive(false); bite.localScale = Vector3.one;
            for (int i = 0; i < MOST; i++) boulders[i].gameObject.SetActive(false); for (int i = 0; i < rounds.Length; i++) rounds[i].gameObject.SetActive(false); for (int i = 0; i < JAGS; i++) jags[i].gameObject.SetActive(false);
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t); }
        private void Crag(float shake) { float off = Off(); crag.localScale = new Vector3(1f, Mathf.Max(0.01f, off), 1f) * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * Ez(0f, 0.25f, off)); for (int i = 0; i < stones.Length; i++) { stones[i].localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.15f - 0.08f * i) / 0.6f)), 1f); stones[i].localRotation = Quaternion.Euler(shake * 5f * Mathf.Sin(t * 41f + i * 2f), 0f, shake * 5f * Mathf.Cos(t * 37f + i)); } }
        private void Beast(string c, float k, Vector3 at, Vector3 face, float s) { beast.gameObject.SetActive(s > 0.02f); beast.SetPositionAndRotation(at, Quaternion.LookRotation(face)); beast.localScale = Vector3.one * Mathf.Max(0.01f, s); sings.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Ring(Transform r, Vector3 at, Vector3 d, float s) { r.gameObject.SetActive(s > 0.03f); if (s <= 0.03f) return; r.SetPositionAndRotation(at, Quaternion.LookRotation(d)); r.localScale = new Vector3(s, s, Mathf.Min(s, 1.6f)); }
        private Vector3 Mouth() { return bleats.position + goat.forward * 0.18f - goat.up * 0.02f; }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Crag(0f); Beast("Full", ((t - tHold) / 0.4f) % 1f, _at, _to, 1f); }
            else if (t < tHit) Screams(t - tGo);
            else if (t < tHit + LANDS) Falls(t - tHit);
            else Stares(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.1f)) { air.transform.position = R(0f, 2f, -1f); air.PlayOneShot(wind, 1f); }
            if (Cue(1, t > 1.05f)) { Go(land, _at, 1f); for (int i = 0; i < 10; i++) { dust.transform.position = _at + Quaternion.Euler(0f, 36f * i, 0f) * Vector3.forward * 0.55f; dust.Emit(2); } }
            if (Cue(2, t > 1.75f)) Go(chew, goat.position, 1f);
            if (Cue(3, t > 2.78f)) { Go(crunch, bite.position, 1f); chips.transform.position = bite.position; chips.Emit(12); bite.localScale = Vector3.one * 0.001f; }
            Crag(t > 1.05f ? 0.5f * Mathf.Exp(-5f * (t - 1.05f)) : 0f); float f = Mathf.Clamp01((t - 0.70f) / 0.34f);
            if (t < 1.04f) Beast("Land", 0f, _at + Vector3.up * (6f * (1f - f * f)), ahead, f > 0f ? 1f : 0f); else if (t < 1.65f) Beast("Land", 0.18f + (t - 1.04f) / 0.7f, _at, ahead, 1f); else if (t < 2.38f) Beast("Idle", (t - 1.65f) / 2f, _at, ahead, 1f); else Beast("Munch", (t - 2.38f) / 1.02f, _at, ahead, 1f);
            if (t < 1.65f) { float j = t > 1.05f ? 0.08f * Mathf.Exp(-6f * (t - 1.05f)) * Mathf.Sin(t * 66f) : 0f; roll = j * 12f; eye = R(-0.7f, 0.62f + j, 4.9f); look = R(0f, 1.25f, -0.3f); fov = 58f; } else { float e = Ez(1.65f, ARRIVES, t); roll = 0f; eye = R(0.10f + 0.45f * e, 1.35f, 3.35f - 0.35f * e); look = R(0.10f + 0.50f * e, 1.30f, 0f); fov = 48f; }
        }

        private void Shows(float s)
        {
            if (_n < 4) { _n = 4; bite.localScale = Vector3.one * 0.001f; }
            if (Cue(4, s > 0.10f)) Go(ahem, lion.position, 1f);
            if (Cue(5, s > 0.64f)) { Go(roar, lion.position, 1f); }
            if (Cue(6, s > 1.92f)) Go(hiss, snake.position, 1f);
            if (Cue(7, s > 3.22f)) Go(gulp, goat.position, 1f);
            if (Cue(8, s > 3.88f)) { Go(meh, goat.position, 1f); notes.transform.position = Mouth() + Vector3.up * 0.15f; notes.Emit(1); }
            if (Cue(9, s > 4.34f)) Go(slap, lion.position, 1f);
            if (Cue(10, s > 4.52f)) Go(inhale, goat.position, 1f);
            float r = s - 0.66f; Crag(r > 0f && r < 0.9f ? 0.22f : 0f); if (r > 0f && r < 0.6f && Mathf.Repeat(t * 20f, 1f) < 0.4f) { grit.transform.position = R(1.6f * Mathf.Sin(t * 31f), 2.3f, -1.9f); grit.Emit(1); }
            Vector3 throat = jaw.position + lion.forward * 0.22f; for (int i = 0; i < rounds.Length; i++) { float u = (r - 0.14f * i) / 0.75f; Ring(rounds[i], throat + ahead * (2.6f * u) + Vector3.up * 0.05f, ahead, u > 0f && u < 1f ? (0.25f + 2.6f * u) * (1f - Ez(0.75f, 1f, u)) : 0f); }
            if (s < 1.5f) Beast("Roar", s / 1.5f, _at, ahead, 1f); else if (s < 2.6f) Beast("Hiss", (s - 1.5f) / 1.1f, _at, ahead, 1f); else if (s < 3.7f) Beast("Wait", (s - 2.6f) / 1.1f, _at, ahead, 1f); else if (s < 4.5f) Beast("Meh", (s - 3.7f) / 0.9f, _at, ahead, 1f); else Beast("Breathe", (s - 4.5f) / 0.5f, _at, Vector3.Slerp(ahead, _to, Ez(4.5f, 5f, s)), 1f);
            if (s < 1.5f) { float j = r > 0f && r < 0.6f ? 0.035f * Mathf.Sin(s * 71f) : 0f; roll = j * 22f; float e = Ez(0f, 1.4f, s); eye = R(-0.30f, 1.05f + j, 3.05f - 0.35f * e); look = R(0.05f, 1.38f, 0f); fov = 48f; }
            else if (s < 2.6f) { roll = 0f; eye = R(-0.65f, 1.38f, 2.75f); look = R(-0.18f, 1.36f, 0f); fov = 46f; }
            else if (s < 3.7f) { float e = Ez(2.6f, 3.7f, s); eye = R(0.42f, 1.58f, 2.75f - 0.4f * e); look = R(0.12f, 1.52f, 0f); fov = 46f; }
            else { float e = Ez(3.7f, 5f, s); eye = R(0.62f, 1.62f, 2.25f - 0.25f * e); look = R(0.26f, 1.56f, 0f); fov = 46f; }
        }

        private void Screams(float s)
        {
            if (_n < 11) _n = 11; float on = Mathf.Clamp01((s - 0.38f) / 0.05f) * (1f - Ez(1.85f, 1.95f, s));
            if (Cue(11, s > 0.38f)) { air.transform.position = Mouth(); air.PlayOneShot(scream, 1f); spit.transform.SetPositionAndRotation(Mouth(), Quaternion.LookRotation(_to)); spit.Emit(8); }
            if (Cue(12, s > 1.30f)) Go(rumble, _mid + Vector3.up * 3f, 1f);
            Crag(on); if (s < 0.38f) Beast("Full", (s / 0.4f) % 1f, _at, _to, 1f); else if (s < 1.93f) Beast("Scream", Mathf.Repeat((s - 0.38f) / 0.4f, 1f), _at, _to, 1f); else Beast("After", (s - 1.93f) / 1.3f * 0.3f, _at, _to, 1f);
            if (on > 0.5f && Mathf.Repeat(t * 23f, 1f) < 0.5f) { grit.transform.position = R(2f * Mathf.Sin(t * 31f), 2.4f, -1.9f); grit.Emit(1); if (Mathf.Repeat(t * 7f, 1f) < 0.3f) { spit.transform.SetPositionAndRotation(Mouth(), Quaternion.LookRotation(_to)); spit.Emit(1); } }
            Vector3 a = Mouth(), b = _mid + Vector3.up * (1.1f * girth); for (int i = 0; i < JAGS; i++) { float u = (s - 0.40f - 0.19f * i) / 1.05f; Ring(jags[i], Vector3.Lerp(a, b + _to * 0.8f, u), b - a, u > 0f && u < 1f ? (0.22f + (2.4f + 1.5f * _wide) * u) * (1f - Ez(0.86f, 1f, u)) * (1f + 0.05f * Mathf.Sin(t * 60f + i)) : 0f); }
            // It wasn't there for show, that sign.
            for (int i = 0; i < _many; i++) { float f = Mathf.Clamp01((s - (ATTACKS - 0.62f + 0.05f * i)) / (0.62f - 0.05f * i)); boulders[i].gameObject.SetActive(f > 0f); if (f <= 0f) continue; boulders[i].SetPositionAndRotation(marks[i] + Vector3.up * (1.72f * girth + 0.42f * _big + 7.5f * (1f - f * f)), Quaternion.Euler(40f * f + 50f * i, 70f * i, 90f * f)); boulders[i].localScale = Vector3.one * (1.15f * _big); if (Mathf.Repeat(t * 29f + i * 0.3f, 1f) < 0.5f) { dust.transform.position = boulders[i].position; dust.Emit(1); } }
            if (s < 0.38f) { eye = goat.position + _to * 1.25f + Vector3.up * 0.02f; look = goat.position; fov = 46f; }
            else if (s < 1.05f) { float j = 0.030f * Mathf.Sin(s * 113f), k = 0.030f * Mathf.Cos(s * 97f); roll = j * 60f; eye = goat.position + _to * (0.92f - 0.12f * (s - 0.38f)) + _side * j + Vector3.up * (k - 0.02f); look = goat.position + Vector3.up * (-0.03f + k); fov = 56f; }
            else if (s < 1.62f) { float j = 0.05f * Mathf.Sin(s * 88f); roll = j * 20f; eye = home + _to * 4.6f - _side * 0.7f + Vector3.up * (0.95f + j); look = _at + Vector3.up * 1.2f; fov = 58f; }
            else Front(Ez(1.62f, ATTACKS, s) * 0.5f, s < 1.95f ? 0.03f * Mathf.Sin(s * 80f) : 0f);
        }

        private void Front(float e, float jolt) { roll = jolt * 14f; float d = Mathf.Min(3.9f + 0.9f * girth + 0.8f * _wide, Mathf.Max(3f, _far - 3.1f)); eye = _mid - _to * (d - 0.3f * e) + _side * (1.3f - 0.4f * e) + Vector3.up * (0.95f + 0.35f * girth + jolt); look = _mid + Vector3.up * (1.05f * _big + 0.55f * (1f - e)); fov = Mathf.Clamp(2f * Mathf.Rad2Deg * Mathf.Atan((_wide + 1.5f) / d) * 0.64f, 58f, 78f); }

        private void Falls(float s)
        {
            if (Cue(13, true) || _n < 14) { _n = 14; Go(crash, _mid + Vector3.up, 1f); for (int i = 0; i < _many; i++) { Vector3 h = marks[i] + Vector3.up * (1.72f * girth); bangs.transform.position = h; bangs.Emit(1); dust.transform.position = h; dust.Emit(5); chips.transform.position = h; chips.Emit(4); grit.transform.position = h; grit.Emit(8); } }
            if (Cue(14, s > 0.62f)) { for (int i = 0; i < _many; i++) { dust.transform.position = Rolled(i, 0.62f); dust.Emit(6); } Go(rumble, _mid, 0.6f); }
            Crag(0f); Beast("After", 0.3f + 0.7f * Mathf.Clamp01(s / 1.6f) * 0.3f, _at, _to, 1f); for (int i = 0; i < JAGS; i++) jags[i].gameObject.SetActive(false);
            for (int i = 0; i < _many; i++) { boulders[i].gameObject.SetActive(s < 1.75f); float r = i % 2 == 0 ? 1f : -1f; boulders[i].SetPositionAndRotation(Rolled(i, s), Quaternion.AngleAxis(-r * 230f * Mathf.Min(s, 1.3f), _to) * Quaternion.Euler(40f + 50f * i, 70f * i, 90f)); boulders[i].localScale = Vector3.one * (1.15f * _big * (1f - Ez(1.35f, 1.7f, s))); }
            Front(0.5f + 0.5f * Ez(0f, LANDS, s), 0.13f * Mathf.Exp(-5f * s) * Mathf.Sin(s * 62f));
        }
        // Off their heads, and away to one side.
        private Vector3 Rolled(int i, float s) { float r = i % 2 == 0 ? 1f : -1f, u = Mathf.Clamp01(s / 0.62f), top = 1.72f * girth + 0.42f * _big, low = 0.42f * _big; return marks[i] + _side * (r * (1.35f * _big * u + 0.8f * (1f - Mathf.Exp(-2f * Mathf.Max(0f, s - 0.62f))))) - _to * (0.3f * u) + Vector3.up * (Mathf.Lerp(top, low, u * u) + 0.45f * Mathf.Sin(u * Mathf.PI) + (s > 0.62f ? 0.14f * Mathf.Exp(-5f * (s - 0.62f)) * Mathf.Abs(Mathf.Sin((s - 0.62f) * 11f)) : 0f)); }

        private void Stares(float s)
        {
            roll = 0f; if (_n < 15) _n = 15; for (int i = 0; i < MOST; i++) boulders[i].gameObject.SetActive(false);
            if (Cue(15, s > 0.95f)) { air.transform.position = R(0f, 4f, -6f); air.PlayOneShot(echo, 1f); }
            if (Cue(16, s > 1.35f)) Go(chew, goat.position, 1f);
            if (Cue(17, s > 2.46f)) { Go(meh, goat.position, 0.8f); notes.transform.position = Mouth() + Vector3.up * 0.15f; notes.Emit(1); }
            float gone = Ez(3.0f, 3.25f, s); Crag(0f); Vector3 at = _at + Vector3.up * (5f * gone * gone);
            if (s < 0.9f) Beast("After", 0.5f + 0.5f * s / 0.9f, _at, Vector3.Slerp(_to, ahead, Ez(0f, 0.5f, s)), 1f); else if (s < 2.35f) Beast("Stare", Mathf.Repeat((s - 0.9f) / 1.6f, 1f), _at, ahead, 1f); else if (s < 2.95f) Beast("Meh", (s - 2.35f) / 0.9f * 0.70f, _at, ahead, 1f); else Beast("Land", 0f, at, ahead, 1f - Ez(3.22f, 3.3f, s));
            float e = Ez(0f, 2.9f, s); if (s < 2.95f) { eye = R(0.42f, 1.55f, 3.1f - 0.75f * e); look = R(0.12f, 1.50f, 0f); fov = 46f; } else { eye = R(0.42f, 1.35f, 4.6f); look = R(0f, 1.3f, 0f); fov = 56f; }
        }

        // A minion's: only the goat's part of it, and not all of that.
        private void Quick()
        {
            float after = t - tHit; Vector3 a = home + Vector3.up * 1.1f, b = _mid + Vector3.up * girth; _big = 0.62f * (0.70f + 0.42f * girth); if (Cue(0, true)) Go(meh, a, 0.8f);
            for (int i = 0; i < 5; i++) { float u = (t - 0.10f - 0.10f * i) / (tHit - 0.35f); Ring(jags[i], Vector3.Lerp(a, b, u), b - a, u > 0f && u < 1f ? (0.2f + (1.2f + _wide) * u) * (1f - Ez(0.86f, 1f, u)) : 0f); }
            for (int i = 0; i < _many; i++) { float f = Mathf.Clamp01((after + 0.32f) / 0.32f); boulders[i].gameObject.SetActive(f > 0f && after < 0.55f); if (f <= 0f) continue; boulders[i].SetPositionAndRotation(after < 0f ? marks[i] + Vector3.up * (1.72f * girth + 0.3f + 3.5f * (1f - f * f)) : Rolled(i, after * 1.5f), Quaternion.Euler(60f * f, 70f * i, 200f * after)); boulders[i].localScale = Vector3.one * (0.9f * _big * (1f - Ez(0.4f, 0.55f, after))); }
            if (Cue(1, after >= 0f)) { Go(crash, _mid, 0.5f); for (int i = 0; i < _many; i++) { dust.transform.position = marks[i] + Vector3.up * (1.6f * girth); dust.Emit(3); } }
        }
    }
}
