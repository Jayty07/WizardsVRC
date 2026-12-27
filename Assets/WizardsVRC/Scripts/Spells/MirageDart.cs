using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Mirage Dart: it's a very good likeness (Tools/blender/spells/mirage_dart.py, Editor/Spells/MirageDartBuilder.cs).
    ///   arrival   an oasis! Palms, a pool, the sun. A fly. Two eyes, in the middle of the sky
    ///   display   a chameleon tests the wind. The oasis falls on him, all but the sun, which he's standing in. He loads; he breathes in; and in
    ///   attack    one dart, and then five. Four of them were never there. The last one stops to make sure
    ///   result    boing
    ///   exit      the fly. And the pool turns out to be quite deep
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class MirageDart : UdonSharpBehaviour
    {
        public const int CARD = 160, DARTS = 5;
        public const float ARRIVES = 3.4f, ATTACKS = 2.5f, LANDS = 1.6f, GOES = 3.2f, QUICK = 0.85f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform oasis, flat, paper, pool, sign, cactusA, cactusB, hunter, head, jaw, finger, pipe, fly, wingL, wingR, tongue, tip;
        public Transform[] darts;
        public Animator acts;
        public Renderer skin;
        public ParticleSystem sand, scraps, haze, poofs, drops, stars, puff;
        public AudioSource fx, air;
        public AudioClip desert, buzz, blink, lick, creak, falls, load, inhale, blow, shimmer, poof, brake, boing, zip, gulp, splash;

        private Vector3 _x, _to, _side, _stand, _tip, _aim;
        private float _far;
        private int _n;
        private Material _hide;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _aim = marks[0] - _to * (0.42f * girth) + Vector3.up * (1.05f * girth);
            if (_hide == null) _hide = skin.material;
            _n = 0; roll = 0f; acts.speed = 0f; _stand = R(0f, 0.095f, 0.16f);
            oasis.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); oasis.gameObject.SetActive(!small); hunter.gameObject.SetActive(!small); fly.gameObject.SetActive(false); tongue.gameObject.SetActive(false); tip.gameObject.SetActive(false);
            flat.localRotation = Quaternion.identity; paper.localScale = Vector3.one; pool.localScale = Vector3.one;
            for (int i = 0; i < DARTS; i++) darts[i].gameObject.SetActive(false);
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        private void Tint(float r, float g, float b, float r2, float g2, float b2, float k) { _hide.SetColor("_Color", new Color(Mathf.Lerp(r, r2, k), Mathf.Lerp(g, g2, k), Mathf.Lerp(b, b2, k), 1f)); }
        private void Hunter(string clip, float k, Vector3 at, Vector3 face, float s) { hunter.gameObject.SetActive(s > 0.02f); hunter.SetPositionAndRotation(at, Quaternion.LookRotation(face)); hunter.localScale = Vector3.one * Mathf.Max(0.01f, s); acts.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Oasis()
        {
            float off = Off(); oasis.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * off); cactusA.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.30f) / 0.6f)), 1f); cactusB.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.42f) / 0.6f)), 1f); sign.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.5f) / 0.5f)); sign.localRotation = Quaternion.Euler(0f, 5f * Mathf.Sin(t * 1.7f), 0f);
        }
        private void Fly(Vector3 at, Vector3 to_, float s) { fly.gameObject.SetActive(s > 0.02f); if (to_.sqrMagnitude > 0.0001f) fly.rotation = Quaternion.LookRotation(to_); fly.position = at; fly.localScale = Vector3.one * (1.35f * Mathf.Max(0.01f, s)); float f = 48f * Mathf.Sin(t * 170f); wingL.localRotation = Quaternion.Euler(0f, 0f, f); wingR.localRotation = Quaternion.Euler(0f, 0f, -f); }
        private Vector3 Round(float u) { return R(0.95f * Mathf.Sin(u * 2.1f + 0.4f), 1.12f + 0.20f * Mathf.Sin(u * 4.3f), 0.62f + 0.35f * Mathf.Cos(u * 2.9f)); }
        private Vector3 Lips() { return head.position + head.forward * 0.20f + head.up * 0.055f; }
        private void Tongue(Vector3 to_, float out_)
        {
            bool on = out_ > 0.03f; tongue.gameObject.SetActive(on); tip.gameObject.SetActive(on); if (!on) return;
            Vector3 a = Lips() - head.forward * 0.06f, d = (to_ - a) * out_; tongue.SetPositionAndRotation(a, Quaternion.LookRotation(d)); tongue.localScale = new Vector3(1f, 1f, d.magnitude); tip.SetPositionAndRotation(a + d, Quaternion.LookRotation(d)); tip.localScale = Vector3.one;
        }

        public void Play()
        {
            if (small) { Quick(); return; }
            Oasis();
            if (t < tShow) Arrives();
            else if (t < tHold) Tests(t - tShow);
            else if (t < tGo) { Hunter("Full", ((t - tHold) / 0.5f) % 1f, _stand, _to, 1f); Tint(0.80f, 0.42f, 0.92f, 1f, 0.40f, 0.42f, 0.5f + 0.5f * Mathf.Sin(t * 9f)); }
            else if (t < tHit) Flies(t - tGo);
            else if (t < tHit + LANDS) Sticks(t - tHit);
            else Dives(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.1f)) { air.transform.position = R(0f, 1f, 0f); air.PlayOneShot(desert, 1f); }
            if (Cue(1, t > 0.62f)) Go(buzz, Round(0f), 1f);
            if (Cue(2, t > 1.18f)) Go(blink, head.position, 1f);
            if (Cue(3, t > 2.05f)) Go(buzz, Round(2f), 1f);
            flat.localRotation = Quaternion.Euler(-88f * (1f - Up((t - 0.22f) / 0.75f)), 0f, 0f);
            float own = Ez(2.55f, 2.95f, t); Hunter(t < 1.1f ? "Still" : "Eyes", t < 1.1f ? Mathf.Repeat(t / 2f, 1f) : (t - 1.1f) / 1.8f, _stand, ahead, Ez(0.45f, 0.5f, t)); Tint(0.62f, 0.86f, 1f, 0.60f, 0.92f, 0.44f, own);
            float u = (t - 0.6f) * 1.5f; Fly(Round(u), Round(u + 0.05f) - Round(u), Ez(0.6f, 0.7f, t));
            if (t < 1.95f) { float e = t / 1.95f; eye = R(0f, 1.10f, 4.5f - 0.6f * e); look = R(0f, 1.12f, -1.2f); fov = 40f; } else { float e = Ez(1.95f, ARRIVES, t); eye = R(0.10f, 1.02f, 1.62f - 0.1f * e); look = R(0f, 0.92f, 0.16f); fov = 44f; }
        }

        private void Tests(float s)
        {
            if (_n < 4) _n = 4;
            if (Cue(4, s > 0.22f)) Go(lick, head.position, 1f);
            if (Cue(5, s > 0.72f)) Go(creak, R(0f, 1.2f, -1.2f), 1f);
            if (Cue(6, s > 1.50f)) Go(falls, R(0f, 0.8f, -0.4f), 1f);
            if (Cue(7, s > 1.84f)) { scraps.transform.position = head.position + Vector3.up * 0.2f; scraps.Emit(14); }
            if (Cue(8, s > 2.11f)) { for (int i = 0; i < 12; i++) { float a = i / 12f * Mathf.PI * 2f; sand.transform.position = R(1.6f * Mathf.Sin(a), 0.15f, -0.12f + 1.25f * Mathf.Cos(a)); sand.Emit(2); } }
            if (Cue(9, s > 2.98f)) Go(load, pipe.position, 1f);
            if (Cue(10, s > 3.42f)) Go(inhale, head.position, 1f);
            // It creaks. It thinks about it. It goes.
            float sway = 1.8f * Mathf.Sin((s - 0.6f) * 6f) * Ez(0.6f, 0.9f, s) * (1f - Ez(1.4f, 1.5f, s)), f = Mathf.Clamp01((s - 1.48f) / 0.62f), bang = s > 2.10f ? 2.2f * Mathf.Exp(-9f * (s - 2.10f)) * Mathf.Abs(Mathf.Sin((s - 2.10f) * 24f)) : 0f; flat.localRotation = Quaternion.Euler(sway + 90f * f * f - bang, 0f, 0f); paper.localScale = Vector3.one * (s < 1.84f ? 1f : 0.001f);
            Vector3 face = Vector3.Slerp(ahead, _to, Ez(2.5f, 2.9f, s));
            if (s < 2.45f) Hunter("Wind", s < 1.05f ? s / 1.4f : 0.75f + 0.11f * Mathf.Clamp01((s - 1.05f) / 1.4f), _stand, face, 1f); else if (s < 3.36f) Hunter("Load", (s - 2.45f) / 0.91f, _stand, face, 1f); else Hunter("Puff", (s - 3.36f) / 1.64f, _stand, face, 1f);
            if (s < 0.5f) Tongue(finger.position, Ez(0.16f, 0.24f, s) - Ez(0.38f, 0.46f, s)); else Tongue(finger.position, 0f);
            if (s < 3.5f) Tint(0.60f, 0.92f, 0.44f, 0.60f, 0.92f, 0.44f, 0f); else if (s < 4.3f) Tint(0.60f, 0.92f, 0.44f, 1f, 0.42f, 0.38f, Ez(3.5f, 4.3f, s)); else Tint(1f, 0.42f, 0.38f, 0.80f, 0.42f, 0.92f, Ez(4.3f, 5f, s));
            if (s < 1.4f) { float u = (t - 0.6f) * 1.5f; Fly(Round(u), Round(u + 0.05f) - Round(u), 1f); } else fly.gameObject.SetActive(false);
            if (s < 0.62f) { eye = R(-0.55f, 1.05f, 1.35f); look = R(0f, 0.93f, 0.16f); fov = 44f; }
            else if (s < 1.46f) { float e = Ez(0.62f, 1.46f, s); eye = R(2.85f, 1.15f, -0.05f - 0.15f * e); look = R(0f, 0.98f, -0.42f); fov = 54f; }
            else if (s < 2.46f) { float j = s > 2.10f ? 0.06f * Mathf.Exp(-6f * (s - 2.10f)) * Mathf.Sin(s * 66f) : 0f; roll = j * 16f; eye = R(0.75f, 1.05f + j, 3.95f); look = R(0f, 0.95f, -0.2f); fov = 54f; }
            else if (s < 3.40f) { roll = 0f; eye = R(-0.85f, 0.92f, 1.65f); look = R(0f, 0.70f, 0.22f); fov = 44f; }
            else { float e = Ez(3.40f, 5f, s); eye = _stand + _to * (1.75f - 0.35f * e) - _side * (0.62f - 0.1f * e) + Vector3.up * (0.86f + 0.04f * e); look = _stand + Vector3.up * 0.86f; fov = 48f; }
        }

        private void Dart(int i, Vector3 at, Vector3 d, float s) { darts[i].gameObject.SetActive(s > 0.02f); if (s <= 0.02f) return; darts[i].SetPositionAndRotation(at, Quaternion.LookRotation(d)); darts[i].localScale = Vector3.one * s; }
        private Vector3 Way(float u) { return Vector3.Lerp(_tip, _aim, u) + Vector3.up * (0.55f * 4f * u * (1f - u)); }

        private void Flies(float s)
        {
            if (_n < 11) { _n = 11; flat.localRotation = Quaternion.Euler(90f, 0f, 0f); paper.localScale = Vector3.one * 0.001f; }
            if (s < 0.05f) _tip = pipe.position + pipe.forward * 0.42f;
            if (Cue(11, s > 0.04f)) { Go(blow, _tip, 1f); puff.transform.SetPositionAndRotation(_tip, Quaternion.LookRotation(_to)); puff.Emit(9); }
            if (Cue(12, s > 0.42f)) Go(shimmer, Way(0.3f), 1f);
            if (Cue(13, s > 1.34f)) Go(poof, _aim, 1f);
            if (Cue(14, s > 1.40f)) Go(brake, _aim, 1f);
            Hunter("Blow", s / 0.6f, _stand, _to, 1f); Tint(0.80f, 0.42f, 0.92f, 0.74f, 0.96f, 0.66f, Ez(0.05f, 0.5f, s));
            float u = Mathf.Clamp01((s - 0.05f) / 1.32f), split = Ez(0.24f, 0.55f, u) * (1f - 0.55f * Ez(0.75f, 1f, u));
            for (int i = 0; i < DARTS; i++)
            {
                float w = i * Mathf.PI * 0.5f + u * 4.2f; Vector3 off = i == 0 ? Vector3.zero : (_side * Mathf.Cos(w) + Vector3.up * (0.75f * Mathf.Sin(w))) * (0.62f * split); Vector3 p = Way(u) + off, d = Way(Mathf.Min(1f, u + 0.02f)) - Way(Mathf.Max(0f, u - 0.02f));
                if (s < 0.05f) { Dart(i, p, _to, 0f); continue; }
                if (i > 0) { float past = s - 1.37f; if (past > 0f) p += _to * (past * 6f); float live = split > 0.02f ? (1f - Ez(0.10f, 0.22f, past)) * (0.94f + 0.10f * Mathf.Sin(t * 37f + i * 2f)) : 0f; Dart(i, p, d, live); if (past > 0.10f && _n < 15 + i) { _n = 15 + i; poofs.transform.position = p; poofs.Emit(5); } if (live > 0f && Mathf.Repeat(t * 17f + i * 0.3f, 1f) < 0.4f) { haze.transform.position = p; haze.Emit(1); } continue; }
                // The real one. It pulls up; it looks about it; it takes a step back.
                if (s < 1.37f) { Dart(0, p, d, 1f); continue; }
                float h = s - 1.37f, stop = 0.95f * Mathf.Exp(-9f * h) * Mathf.Sin(h * 26f) * 0.10f, back = 0.42f * Ez(0.66f, 0.92f, h), poke = Mathf.Clamp01((h - 0.98f) / 0.15f); Vector3 at = _aim - _to * (0.75f + stop + back - (0.75f + back - 0.02f) * poke * poke) + Vector3.up * (0.03f * Mathf.Sin(h * 9f)); float turn = 38f * (Ez(0.16f, 0.26f, h) - 2f * Ez(0.36f, 0.48f, h) + Ez(0.56f, 0.66f, h));
                Dart(0, at, Quaternion.AngleAxis(turn, Vector3.up) * _to, 1f + 0.95f * Ez(0f, 0.2f, h));
            }
            if (s < 0.34f) { eye = _stand + _to * 0.55f + _side * 1.85f + Vector3.up * 0.95f; look = _stand + _to * 0.55f + Vector3.up * 0.86f; fov = 50f; }
            else if (s < 1.34f) { Vector3 p = Way(u); eye = p - _to * 1.75f + _side * 0.45f + Vector3.up * 0.32f; look = p + _to * 1.2f; fov = 58f; }
            else Near(Ez(1.34f, ATTACKS, s));
        }

        private void Near(float e) { eye = _aim - _to * (1.35f - 0.15f * e) + _side * (1.85f + 0.30f * girth - 0.3f * e) + Vector3.up * 0.10f; look = _aim - _to * (0.62f - 0.12f * e); fov = 52f; }

        private void Sticks(float s)
        {
            if (Cue(19, true) || _n < 20) { _n = 20; Go(boing, _aim, 1f); stars.transform.position = _aim; stars.Emit(9); sand.transform.position = _aim; sand.Emit(3); }
            float k = 26f * Mathf.Exp(-2.6f * s) * Mathf.Sin(s * 69f); Hunter("Empty", (s / 1.6f) % 1f, _stand, _to, 1f); Tint(0.74f, 0.96f, 0.66f, 0.60f, 0.92f, 0.44f, Ez(0f, 1.5f, s)); for (int i = 1; i < DARTS; i++) darts[i].gameObject.SetActive(false);
            Dart(0, _aim - _to * 0.02f, Quaternion.AngleAxis(k, Vector3.up) * Quaternion.AngleAxis(0.6f * k, _side) * _to, 1.95f * (1f - Ez(1.25f, 1.55f, s))); float j = 0.05f * Mathf.Exp(-7f * s) * Mathf.Sin(s * 60f); Near(1f); eye += Vector3.up * j; roll = j * 12f;
        }

        private void Dives(float s)
        {
            roll = 0f; darts[0].gameObject.SetActive(false); if (_n < 21) _n = 21;
            if (Cue(21, s > 0.05f)) Go(buzz, _stand + Vector3.up, 1f);
            if (Cue(22, s > 0.92f)) Go(zip, head.position, 1f);
            if (Cue(23, s > 1.60f)) Go(gulp, head.position, 1f);
            if (Cue(24, s > 2.46f)) { Go(splash, R(0.75f, 0.1f, 1.62f), 1f); drops.transform.position = R(0.75f, 0.15f, 1.62f); drops.Emit(26); }
            Vector3 snap = _stand + _to * 0.95f + _side * 0.10f + Vector3.up * 1.12f, hole = R(0.75f, 0.10f, 1.62f);
            if (s < 1.30f) { float u = s * 1.6f; Vector3 wander = snap + _side * (0.55f * Mathf.Sin(u * 3.3f) * (1f - Ez(0.5f, 0.9f, s))) + Vector3.up * (0.12f * Mathf.Sin(u * 5.1f)); bool got = s > 0.99f; if (!got) Fly(wander, _side * Mathf.Cos(u * 3.3f) - _to * 0.4f, Ez(0f, 0.1f, s)); }
            if (s < 0.6f) Hunter("Empty", s / 1.6f, _stand, _to, 1f); else if (s < 1.82f) Hunter("Snap", (s - 0.6f) / 1.22f, _stand, _to, 1f);
            else
            {
                float h = (s - 1.82f) / 0.8f, u = Mathf.Clamp01((h - 0.27f) / 0.53f), sink = Mathf.Clamp01((h - 0.80f) / 0.35f); Vector3 d = hole - _stand; d.y = 0f; Vector3 p = Vector3.Lerp(_stand, hole, u) + Vector3.up * (0.95f * 4f * u * (1f - u) - 1.5f * sink); Hunter("Hop", h, p, Vector3.Slerp(_to, d, Ez(0f, 0.25f, h)), sink < 1f ? 1f : 0f);
            }
            float o = Ez(0.93f, 0.99f, s) - Ez(1.03f, 1.16f, s); Tongue(snap, o); if (s > 0.99f && s < 1.16f) Fly(tip.position + _to * 0.03f, -_to, 1f); else if (s >= 1.16f) fly.gameObject.SetActive(false);
            Tint(0.60f, 0.92f, 0.44f, 0.55f, 0.80f, 0.96f, Ez(2.1f, 2.4f, s));
            float rip = s > 2.46f ? 0.14f * Mathf.Exp(-4f * (s - 2.46f)) * Mathf.Sin((s - 2.46f) * 26f) : 0f; pool.localScale = new Vector3(1f + rip, 1f, 1f - rip) * (1f - Ez(2.72f, 2.95f, s)) + Vector3.one * 0.001f;
            if (s < 0.6f) { eye = _stand + _to * 2.3f - _side * 0.9f + Vector3.up * 1.0f; look = _stand + Vector3.up * 0.85f; fov = 50f; }
            else if (s < 1.80f) { eye = _stand + _to * 0.62f + _side * 2.05f + Vector3.up * 1.05f; look = _stand + _to * 0.40f + Vector3.up * 0.95f; fov = 50f; }
            else { float e = Ez(1.8f, GOES, s); eye = R(-0.55f - 0.2f * e, 1.25f, 4.4f + 0.3f * e); look = R(0.25f, 0.65f, 0.7f); fov = 54f; }
        }

        // A minion's: one, and it was always the real one.
        private void Quick()
        {
            float after = t - tHit; Vector3 a = home + Vector3.up * 1.0f; if (Cue(0, true)) Go(blow, a, 0.5f);
            if (after < 0f) { float u = t / tHit; Vector3 p = Vector3.Lerp(a, _aim, u) + Vector3.up * (0.4f * 4f * u * (1f - u)); Dart(0, p, _aim - a + Vector3.up * (1.6f * (1f - 2f * u)), Mathf.Clamp01(t * 12f)); for (int i = 1; i < 3; i++) Dart(i, p + _side * ((i * 2 - 3) * 0.35f * Mathf.Sin(u * Mathf.PI)), _aim - a, u > 0.2f && u < 0.9f ? 0.9f : 0f); if (Mathf.Repeat(t * 15f, 1f) < 0.4f) { haze.transform.position = p; haze.Emit(1); } return; }
            if (Cue(1, true)) { Go(boing, _aim, 0.45f); stars.transform.position = _aim; stars.Emit(5); }
            float k = 26f * Mathf.Exp(-4f * after) * Mathf.Sin(after * 69f); for (int i = 1; i < 3; i++) darts[i].gameObject.SetActive(false); Dart(0, _aim, Quaternion.AngleAxis(k, Vector3.up) * _to, 1f - Ez(0.40f, 0.56f, after));
        }
    }
}
