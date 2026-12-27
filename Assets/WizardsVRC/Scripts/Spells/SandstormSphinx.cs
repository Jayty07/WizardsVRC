using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Sandstorm Sphinx: what happened to the nose (Tools/blender/spells/sandstorm_sphinx.py, Editor/Spells/SandstormSphinxBuilder.cs).
    ///   arrival   up out of the sand it comes, whole, a great stone tapir; and somebody small on a platform, with a feather duster
    ///   display   he does the end of its nose. It twitches. Its eyes open. Ah... ah... no, it's gone. (Phew.) He gives it one last dab
    ///   attack    choo
    ///   result    the storm, and in the middle of the storm, the nose
    ///   exit      it looks for it; it feels for it. He's put it back! He's very proud. It slides... (He pulls down his hat)
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SandstormSphinx : UdonSharpBehaviour
    {
        public const int CARD = 182;
        public const float ARRIVES = 3.5f, ATTACKS = 2.2f, LANDS = 1.9f, GOES = 5.1f, QUICK = 1.0f, DEEP = 3.35f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform dig, statue, head, tip, shrew, snout, blast;
        public Animator tickles, dusts;
        public Renderer haze;
        public ParticleSystem spill, puffs, drawn, gale, grit, chips, specks;
        public AudioSource fx, voice;
        public AudioClip rise, wind, dusting, hum, twitch, lids, gasp, almost, aah, phew, dab, choo, bonk, drop, snap, pat, moan, tada, creep, eep;

        private Vector3 _x, _to, _side, _at, _his, _hit;
        private float _far;
        private int _n, _loop;
        private Material _air;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, float v) { if (c == null) return; voice.transform.position = head.position; voice.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _at = R(0f, 0f, -0.85f); _his = R(0.74f, 1.05f, 0.86f); _hit = marks[0] - _to * (0.36f * girth) + Vector3.up * (1.15f * girth);
            if (_air == null) _air = haze.material;
            _n = 0; _loop = 0; roll = 0f; tickles.speed = 0f; dusts.speed = 0f; dig.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); statue.SetPositionAndRotation(_at - Vector3.up * DEEP, Quaternion.LookRotation(ahead)); haze.transform.position = home;
            dig.gameObject.SetActive(!small); statue.gameObject.SetActive(false); shrew.gameObject.SetActive(false); snout.gameObject.SetActive(false); blast.gameObject.SetActive(false); haze.gameObject.SetActive(!small); world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.55f, tEnd - 0.03f, t); }
        // The sand; how far up out of it the statue is (0-1); how much of it's in the air.
        private void Sands(float up, float thick)
        {
            float off = Off(); dig.localScale = Vector3.one * Mathf.Max(0.01f, Up(t / 0.7f) * Ez(0f, 0.45f, off)); up *= Ez(0.25f, 1f, off); statue.gameObject.SetActive(up > 0.02f); statue.position = _at - Vector3.up * (DEEP * (1f - up)) + _x * (0.02f * Mathf.Sin(t * 61f) * (up > 0.02f && up < 0.98f ? 1f : 0f));
            _air.SetColor("_Color", new Color(0.96f, 0.74f, 0.42f, thick * off));
        }
        private void Tickle(string c, float k) { tickles.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Shrew(string c, float k, float turn) { float s = Ez(0.1f, 0.6f, Off()); shrew.gameObject.SetActive(s > 0.02f); shrew.SetPositionAndRotation(_his, Quaternion.LookRotation(ahead * Mathf.Cos(turn) - _x * Mathf.Sin(turn))); shrew.localScale = Vector3.one * Mathf.Max(0.01f, s * Ez(1.75f, 2.0f, t)); dusts.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void DrawIn(float much) { if (Mathf.Repeat(t * 31f, 1f) < much) { drawn.transform.position = tip.position; drawn.Emit(2); } }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Dusts(t - tShow);
            else if (t < tGo) { Sands(1f, 0.10f); Tickle("Aah", ((t - tHold) / 0.5f) % 1f); Shrew("Freeze", 1f, 1.45f); DrawIn(1f); Under(1f); }
            else if (t < tHit) Sneezes(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Mends(t - tHit - LANDS);
        }

        private void Under(float e) { eye = R(-1.05f, 1.15f + 0.1f * e, 3.15f - 0.35f * e); look = R(0.10f, 2.05f, 0.1f); fov = 58f; }
        private void Face(float e) { eye = R(-0.10f, 2.0f, 2.75f - 0.25f * e); look = R(0f, 2.02f, 0f); fov = 50f; }

        private void Arrives()
        {
            if (Cue(0, t > 0.05f)) Go(wind, home + Vector3.up * 2f, 1f);
            if (Cue(1, t > 0.30f)) Go(rise, home + Vector3.up, 1f);
            if (Cue(2, t > 2.05f)) { Go(hum, _his + Vector3.up * 0.6f, 1f); fx.PlayOneShot(dusting, 1f); }
            float up = Ez(0.35f, 1.80f, t); Sands(up, 0.06f + 0.10f * (1f - Ez(1.5f, 2.2f, t))); Tickle("Stone", 0f); if (t > 1.75f) Shrew("Dust", Mathf.Repeat(t / 0.6f, 1f), 1.45f);
            if (t > 0.35f && t < 1.95f) { spill.transform.position = _at + Vector3.up * 0.15f + _x * (1.1f * Mathf.Sin(t * 43f)) + ahead * (0.6f + 0.5f * Mathf.Cos(t * 29f)); spill.Emit(3); if (Mathf.Repeat(t * 17f, 1f) < 0.35f) { puffs.transform.position = spill.transform.position; puffs.Emit(1); } }
            if (t < 1.92f) { float e = Ez(0f, 1.92f, t), j = 0.02f * Mathf.Sin(t * 57f) * (t > 0.4f && t < 1.85f ? 1f : 0f); eye = R(1.7f - 0.9f * e, 0.75f + 0.35f * e + j, 5.1f - 0.5f * e); look = R(0f, 0.9f + 0.7f * e, -0.3f); fov = 60f; } else { float e = Ez(1.92f, ARRIVES, t); eye = R(-1.30f + 0.2f * e, 1.85f, 2.75f - 0.2f * e); look = R(0.34f, 1.58f, 0.5f); fov = 52f; }
        }

        private void Dusts(float s)
        {
            if (_n < 3) _n = 3;
            if (Cue(3, s > 0.05f)) { Go(dusting, _his, 1f); Say(twitch, 1f); }
            if (Cue(4, s > 1.55f)) Say(lids, 1f);
            if (Cue(5, s > 1.72f)) Go(gasp, _his + Vector3.up * 0.6f, 1f);
            if (Cue(6, s > 2.02f)) Say(almost, 1f);
            if (Cue(7, s > 3.42f)) Go(phew, _his + Vector3.up * 0.6f, 1f);
            if (Cue(8, s > 4.20f)) { Go(dab, tip.position, 1f); specks.transform.position = tip.position; specks.Emit(3); }
            if (Cue(9, s > 4.28f)) Go(gasp, _his + Vector3.up * 0.6f, 0.7f);
            if (Cue(10, s > 4.62f)) Say(aah, 1f);
            Sands(1f, 0.05f + 0.05f * Ez(4.5f, 5f, s)); if (s < 1.2f && Mathf.Repeat(t * 9f, 1f) < 0.12f) { specks.transform.position = tip.position; specks.Emit(1); }
            if (s < 1.2f) Tickle("Twitch", s / 1.2f); else if (s < 2.0f) Tickle("Wakes", (s - 1.2f) / 0.8f); else if (s < 3.6f) Tickle("Almost", (s - 2.0f) / 1.6f); else if (s < 4.60f) Tickle("Oh", (s - 3.85f) / 0.75f); else Tickle("Aah", Mathf.Repeat((s - 4.6f) / 0.5f, 1f));
            if (s < 1.55f) Shrew("Dust", Mathf.Repeat(t / 0.6f, 1f), 1.45f); else if (s < 3.05f) Shrew("Freeze", (s - 1.55f) / 0.8f, 1.45f); else if (s < 3.72f) Shrew("Phew", (s - 3.05f) / 0.67f, 1.45f); else if (s < 4.45f) Shrew("Dab", (s - 3.72f) / 0.68f, 1.45f); else Shrew("Freeze", 1f, 1.45f);
            if ((s > 2.1f && s < 2.95f) || s > 4.65f) DrawIn(s > 4.65f ? 1f : 0.6f);
            if (s < 1.2f) { float e = s / 1.2f; eye = R(-0.75f + 0.15f * e, 1.74f, 2.05f - 0.15f * e); look = R(0.20f, 1.52f, 0.75f); fov = 48f; } else if (s < 3.05f) Face(Ez(1.2f, 3.05f, s)); else if (s < 4.38f) { float e = Ez(3.05f, 4.38f, s); eye = R(-0.20f + 0.05f * e, 1.78f, 2.25f - 0.2f * e); look = R(0.46f - 0.08f * e, 1.58f, 0.8f); fov = 46f; } else Under(Ez(4.38f, 5f, s));
        }

        private void Nose(Vector3 p, Quaternion q, float s) { snout.gameObject.SetActive(true); snout.SetPositionAndRotation(p, q); snout.localScale = Vector3.one * s; }

        private void Sneezes(float s)
        {
            if (_n < 11) _n = 11;
            if (Cue(11, s > 0.40f)) { Say(choo, 1f); Go(snap, head.position, 1f); chips.transform.position = head.position + _to * 0.6f; chips.Emit(14); puffs.transform.position = head.position + _to * 0.8f; puffs.Emit(8); }
            Sands(1f, 0.10f + 0.34f * Ez(0.40f, 0.75f, s)); if (s < 0.25f) { Tickle("Aah", Mathf.Repeat(s / 0.5f, 1f)); DrawIn(1f); } else Tickle("Choo", (s - 0.25f) / 1.0f); if (s < 0.42f) Shrew("Freeze", 1f, 1.45f); else Shrew("Cling", Mathf.Repeat(s / 0.4f, 1f), 3.14159f);
            float f = s - 0.40f; Vector3 a = R(0f, 1.95f, 0.05f); bool gone = f > 0f; blast.gameObject.SetActive(gone); if (!gone) { eye = R(-1.05f, 1.25f, 2.80f - 0.3f * s); look = R(0.10f, 2.05f, 0.1f); fov = 58f; return; }
            float u = Mathf.Clamp01(f / (ATTACKS - 0.40f)); Vector3 p = Vector3.Lerp(a, _hit, u) + Vector3.up * (0.9f * 4f * u * (1f - u)); Nose(p, Quaternion.LookRotation(_to) * Quaternion.Euler(-430f * f, 60f * f, 200f * f), 1f);
            Vector3 b = _hit + _to * 1.5f; float reach = Ez(0f, 0.55f, f), w = (2.0f + 0.9f * girth) * (0.5f + 0.5f * reach); blast.SetPositionAndRotation(a - _to * 0.3f, Quaternion.LookRotation(b - a) * Quaternion.Euler(0f, 0f, -900f * f)); blast.localScale = new Vector3(w, w, Mathf.Max(0.05f, (b - a).magnitude * reach));
            gale.transform.SetPositionAndRotation(a, Quaternion.LookRotation(b - a)); gale.Emit(3); if (Mathf.Repeat(t * 23f, 1f) < 0.5f) { grit.transform.position = Vector3.Lerp(a, b, reach * Mathf.Repeat(t * 5.3f, 1f)); grit.Emit(1); }
            if (s < 0.92f) { float j = 0.10f * Mathf.Exp(-4f * f) * Mathf.Sin(s * 73f); roll = j * 20f; eye = R(-2.75f, 1.55f + j, 2.7f); look = R(0.25f, 1.65f, 0.6f); fov = 62f; }
            else if (s < 1.50f) { roll = 5f * Mathf.Sin(s * 7f); eye = p - _to * 1.75f + Vector3.up * 0.30f + _side * 0.35f; look = p + _to * 2.5f; fov = 72f; }
            else Front(Ez(1.5f, ATTACKS, s) * 0.4f, 0.02f * Mathf.Sin(s * 83f));
        }

        private void Front(float e, float jolt) { roll = jolt * 14f; eye = marks[0] - _to * (3.5f + 0.95f * girth - 0.2f * e) + _side * (2.1f - 0.4f * e) + Vector3.up * (1.0f + 0.40f * girth + jolt); look = marks[0] + _side * (0.25f * girth) + Vector3.up * (1.05f * girth); fov = 60f; }

        private void Lands(float s)
        {
            if (_n < 12) _n = 12; float fade = 1f - Ez(0.10f, 0.75f, s); Sands(1f, 0.44f * fade + 0.05f); Tickle("Choo", 0.9f); Shrew("Peek", s / 1.2f, 3.14159f);
            if (Cue(12, true)) { Go(bonk, _hit, 1f); puffs.transform.position = _hit; puffs.Emit(12); grit.transform.position = _hit; grit.Emit(26); chips.transform.position = _hit; chips.Emit(8); }
            if (Cue(13, s > 0.74f)) { Vector3 q_ = marks[0] + _side * (1.35f * girth) + Vector3.up * 0.15f; Go(drop, q_, 1f); puffs.transform.position = q_; puffs.Emit(5); }
            Vector3 a = R(0f, 1.95f, 0.05f), b = _hit + _to * 1.5f; blast.gameObject.SetActive(fade > 0.03f); blast.SetPositionAndRotation(Vector3.Lerp(a, b, Ez(0f, 0.7f, s) * 0.8f), Quaternion.LookRotation(b - a) * Quaternion.Euler(0f, 0f, -900f * (s + 1.8f))); float w = (2.0f + 0.9f * girth) * fade; blast.localScale = new Vector3(w, w, Mathf.Max(0.05f, (b - a).magnitude * (1f - Ez(0f, 0.7f, s) * 0.8f)));
            if (s < 0.6f) { gale.transform.SetPositionAndRotation(_hit - _to * 4f, Quaternion.LookRotation(_to)); gale.Emit(3); }
            // Up it goes off their chest, over, and down on its end beside them.
            float u = Mathf.Clamp01(s / 0.74f), v = Mathf.Clamp01((s - 0.74f) / 0.55f); Vector3 to = marks[0] + _side * (1.35f * girth) - _to * 0.35f + Vector3.up * 0.80f; Quaternion stands = Quaternion.LookRotation(-_to) * Quaternion.Euler(-90f, 0f, 0f); Nose(Vector3.Lerp(_hit, to, u) + Vector3.up * (1.25f * girth * 4f * u * (1f - u)), stands * Quaternion.Euler(540f * (1f - u) + 9f * Mathf.Exp(-4f * v) * Mathf.Sin(v * 22f) * (v > 0f ? 1f : 0f), 0f, 120f * (1f - u)), 1f);
            Front(0.4f + 0.6f * Ez(0f, LANDS, s), 0.13f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 60f));
        }

        private void Mends(float s)
        {
            roll = 0f; blast.gameObject.SetActive(false); if (_n < 14) _n = 14; Sands(1f, 0.04f);
            if (Cue(14, s > 0.72f)) Say(moan, 1f);
            if (Cue(15, s > 1.80f)) Say(pat, 1f);
            if (Cue(16, s > 2.02f)) Say(pat, 0.9f);
            if (Cue(17, s > 2.23f)) Say(pat, 0.8f);
            if (Cue(18, s > 2.60f)) { Go(tada, _his + Vector3.up * 0.6f, 1f); specks.transform.position = head.position + ahead * 0.7f; specks.Emit(8); }
            if (Cue(19, s > 3.18f)) Say(creep, 1f);
            if (Cue(20, s > 3.84f)) { Go(drop, R(-0.05f, 0.3f, 0.9f), 1f); puffs.transform.position = R(-0.05f, 0.15f, 0.9f); puffs.Emit(8); }
            if (Cue(21, s > 4.02f)) Go(eep, _his + Vector3.up * 0.6f, 1f);
            if (s < 1.30f) Tickle("Look", s / 1.3f); else if (s < 2.50f) Tickle("Pat", (s - 1.3f) / 1.2f); else Tickle("Mended", (s - 2.5f) / 1.7f); if (s < 2.5f) Shrew("Peek", 1f, 3.14159f); else if (s < 3.72f) Shrew("Proud", (s - 2.5f) / 1.1f, 0.95f); else Shrew("Oops", (s - 3.72f) / 1.10f, 1.25f);
            float f = s - 2.5f - 0.64f * 1.7f; if (f < 0f) snout.gameObject.SetActive(false); else { float g = Mathf.Clamp01(f / 0.26f), r = Mathf.Clamp01((f - 0.26f) / 0.35f); Nose(Vector3.Lerp(R(0f, 1.86f, 0.05f), R(-0.05f, 0.38f, 0.75f), g * g * 0.999f) + Vector3.up * (0.10f * Mathf.Sin(r * Mathf.PI)), Quaternion.LookRotation(ahead) * Quaternion.Euler(20f + 44f * g - 12f * r, 0f, 14f + 30f * g), Ez(0.05f, 0.5f, Off())); if (Off() < 0.06f) snout.gameObject.SetActive(false); }
            if (s < 2.50f) Face(1f - 0.5f * Ez(0f, 2.5f, s)); else { float e = Ez(2.5f, GOES, s), d = Ez(3.62f, 3.9f, s); eye = R(-1.05f + 0.35f * e, 1.80f, 3.05f - 0.25f * e); look = R(0.30f, 1.72f - 0.18f * d, 0.35f); fov = 54f; }
        }

        // A minion's: a small one, and only the nose.
        private void Quick()
        {
            float after = t - tHit, u = Mathf.Clamp01(t / QUICK), v = Mathf.Clamp01(after / 0.5f); Vector3 a = home + Vector3.up * 1.2f; if (Cue(0, true)) { Go(choo, a, 0.4f); puffs.transform.position = a; puffs.Emit(4); }
            if (after < 0f) Nose(Vector3.Lerp(a, _hit, u) + Vector3.up * (0.8f * 4f * u * (1f - u)), Quaternion.LookRotation(_to) * Quaternion.Euler(-900f * u, 0f, 300f * u), 0.55f); else Nose(Vector3.Lerp(_hit, marks[0] + _side * girth + Vector3.up * 0.3f, v) + Vector3.up * (0.7f * 4f * v * (1f - v)), Quaternion.LookRotation(_to) * Quaternion.Euler(500f * v, 0f, 0f), 0.55f * (1f - Ez(0.8f, 1f, v)));
            if (t < QUICK) { gale.transform.SetPositionAndRotation(a, Quaternion.LookRotation(_hit - a)); if (Mathf.Repeat(t * 19f, 1f) < 0.5f) gale.Emit(1); } if (Cue(1, after >= 0f)) { Go(bonk, _hit, 0.5f); grit.transform.position = _hit; grit.Emit(12); puffs.transform.position = _hit; puffs.Emit(3); }
        }
    }
}
