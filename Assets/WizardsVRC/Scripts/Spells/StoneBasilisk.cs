using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Stone Basilisk: he works from life (Tools/blender/spells/stone_basilisk.py, Editor/Spells/StoneBasiliskBuilder.cs).
    ///   arrival   a sculpture garden. How surprised they all look. The sculptor's dusting one of them, in dark glasses
    ///   display   he sees somebody he likes the look of. He frames them; he measures them; he looks over the top of the glasses; and that was a pigeon
    ///   attack    off come the glasses
    ///   result    plinth, plaque, and all; and the other pigeon finds it to its taste
    ///   exit      he folds his arms. The glasses come down out of the sky, in their own time, onto his nose
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class StoneBasilisk : UdonSharpBehaviour
    {
        public const int CARD = 166, PLATES = 18;
        public const float ARRIVES = 3.6f, ATTACKS = 2.6f, LANDS = 2.2f, GOES = 3.8f, QUICK = 0.95f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform garden, artist, head, handR, duster, shades, beam, plinth, cast, base_;
        public Transform[] hedges, works, plates, birdA, birdB;     // (a bird: itself, its neck, its left wing, its right)
        public Transform stoneBird;
        public Animator acts;
        public ParticleSystem lint, dust, chips, glints, feathers, flash;
        public AudioSource fx, air;
        public AudioClip whistle, dusting, turn, hmm, aha, gleam, zap, clonk, flap, whip, gaze, sets, done, coo, drops, ting, sigh;

        private Vector3 _x, _to, _side, _at, _pig;
        private float _far, _big;
        private int _n;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.62f + 0.40f * girth;
            _at = R(-0.62f, 0.095f, -0.42f); _pig = R(-1.28f, 0.95f, -1.0f);
            _n = 0; roll = 0f; acts.speed = 0f; garden.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); garden.gameObject.SetActive(!small); artist.gameObject.SetActive(false); shades.gameObject.SetActive(false); beam.gameObject.SetActive(false); cast.gameObject.SetActive(false); birdA[0].gameObject.SetActive(false); birdB[0].gameObject.SetActive(false); stoneBird.gameObject.SetActive(false);
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t); }
        private void Garden()
        {
            float off = Off(); garden.localScale = new Vector3(1f, Mathf.Max(0.01f, off), 1f) * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * Ez(0f, 0.25f, off)); for (int i = 0; i < hedges.Length; i++) { float g = Up((t - 0.10f - 0.07f * i) / 0.7f); hedges[i].localScale = new Vector3(1f, Mathf.Max(0.01f, g), 1f); }
            for (int i = 0; i < works.Length; i++) works[i].localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.10f - 0.10f * i) / 0.5f)); plinth.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.6f) / 0.5f));
        }
        private void Artist(string c, float k, Vector3 at, Vector3 face) { float s = Ez(0f, 0.3f, Off()); artist.gameObject.SetActive(s > 0.02f); artist.SetPositionAndRotation(at, Quaternion.LookRotation(face)); artist.localScale = Vector3.one * Mathf.Max(0.01f, s); acts.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        // On his nose; and how far down it.
        private void Worn(float down, float s) { shades.gameObject.SetActive(s > 0.02f); shades.SetPositionAndRotation(head.position + head.rotation * new Vector3(0f, 0.165f - 0.050f * down, 0.160f + 0.040f * down), head.rotation * Quaternion.Euler(16f * down, 0f, 0f)); shades.localScale = Vector3.one * Mathf.Max(0.01f, s); }
        private Vector3 Eyes() { return head.position + head.rotation * new Vector3(0f, 0.135f, 0.15f); }
        private void Bird(Transform[] b, Vector3 at, Vector3 d, float flaps, float nod, float s)
        {
            b[0].gameObject.SetActive(s > 0.02f); if (s <= 0.02f) return; b[0].SetPositionAndRotation(at, Quaternion.LookRotation(d)); b[0].localScale = Vector3.one * s; b[1].localRotation = Quaternion.Euler(nod, 0f, 0f);
            float f = flaps * 46f * Mathf.Sin(t * 44f); b[2].localRotation = Quaternion.AngleAxis(f, Vector3.forward) * Quaternion.Euler(0f, -84f * flaps, 0f); b[3].localRotation = Quaternion.AngleAxis(-f, Vector3.forward) * Quaternion.Euler(0f, 84f * flaps, 0f);
        }
        private void Ray(Vector3 a, Vector3 b, float w, float on) { beam.gameObject.SetActive(on > 0.02f); if (on <= 0.02f) return; beam.SetPositionAndRotation(a, Quaternion.LookRotation(b - a) * Quaternion.Euler(0f, 0f, t * 340f)); beam.localScale = new Vector3(w * on, w * on, (b - a).magnitude); }
        // The plinth, and all he's got on. up: the plinth; n: plates on so far.
        private void Cast(float up, float n)
        {
            cast.gameObject.SetActive(up > 0.01f); if (up <= 0.01f) return; cast.SetPositionAndRotation(marks[0], Quaternion.LookRotation(-_to)); float high = 1.38f * girth * (small ? 0.62f : 1f), flat = _big / high; cast.localScale = new Vector3(_big, high, _big); base_.localPosition = new Vector3(0f, -0.42f * flat * (1f - up), 0f); base_.localScale = new Vector3(1f, flat, 1f);
            for (int k = 0; k < PLATES; k++) { float v = Mathf.Clamp01((n - k) / 1.6f); float s = Mathf.Max(0.01f, v <= 0f ? 0.001f : 1.12f + 0.8f * (1f - v)); plates[k].localScale = new Vector3(s, s * Mathf.Lerp(flat, 1f, 0.35f) * 1.15f, s); }
        }

        public void Play()
        {
            if (small) { Quick(); return; }
            Garden();
            if (t < tShow) Arrives();
            else if (t < tHold) Measures(t - tShow);
            else if (t < tGo) { Artist("Grip", ((t - tHold) / 0.8f) % 1f, _at, _to); Worn(0f, 1f); }
            else if (t < tHit) Looks(t - tGo);
            else if (t < tHit + LANDS) Stands(t - tHit);
            else Folds(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.35f)) { air.transform.position = _at + Vector3.up; air.PlayOneShot(whistle, 1f); }
            if (Cue(1, t > 1.9f)) Go(dusting, _pig, 1f);
            if (Cue(2, t > 2.7f)) Go(dusting, _pig, 1f);
            Artist("Dust", Mathf.Repeat(t / 0.9f, 1f), _at, _pig - _at - Vector3.up * (_pig.y - _at.y)); Worn(0f, Ez(0.5f, 0.6f, t)); if (t < 0.5f) artist.gameObject.SetActive(false);
            if (t > 0.7f && Mathf.Repeat(t * 9f, 1f) < 0.4f) { lint.transform.position = _pig + ahead * 0.12f; lint.Emit(1); }
            if (t < 2.15f) { float u = Ez(0.25f, 2.05f, t), a = Mathf.Lerp(126f, 226f, u) * Mathf.Deg2Rad; eye = R(0.55f - 0.55f * u, 1.10f, 0.42f - 0.05f * u); look = R(Mathf.Sin(a) * 1.7f, 0.92f, Mathf.Cos(a) * 1.7f); fov = 50f; } else { float e = Ez(2.15f, ARRIVES, t); eye = R(0.50f - 0.1f * e, 1.22f, 0.55f + 0.15f * e); look = R(-0.88f, 0.98f, -0.68f); fov = 46f; }
        }

        private void Measures(float s)
        {
            if (_n < 3) _n = 3;
            if (Cue(3, s > 0.18f)) Go(turn, head.position, 1f);
            if (Cue(4, s > 1.05f)) Go(hmm, head.position, 1f);
            if (Cue(5, s > 2.55f)) Go(aha, head.position, 1f);
            if (Cue(6, s > 3.05f)) Go(flap, R(0.8f, 1.6f, 0.6f), 1f);
            if (Cue(7, s > 3.68f)) { Go(gleam, Eyes(), 1f); glints.transform.position = Eyes(); glints.Emit(5); }
            if (Cue(8, s > 3.80f)) { Go(zap, Hit(), 1f); flash.transform.position = Hit(); flash.Emit(2); dust.transform.position = Hit(); dust.Emit(3); feathers.transform.position = Hit(); feathers.Emit(5); }
            if (Cue(9, s > 4.06f)) { Go(clonk, Rest(), 1f); dust.transform.position = Rest(); dust.Emit(4); }
            Vector3 pig = _pig - _at; pig.y = 0f; Vector3 f = Vector3.Slerp(pig, ahead, Ez(0.25f, 0.70f, s)); f = Vector3.Slerp(f, _to, Ez(4.5f, 4.8f, s));
            if (s < 0.8f) Artist("Notice", s / 0.8f, _at, f); else if (s < 2.35f) Artist("Frame", (s - 0.8f) / 1.55f, _at, f); else if (s < 3.2f) Artist("Thumb", (s - 2.35f) / 0.85f, _at, f); else if (s < 4.55f) Artist("Peek", (s - 3.2f) / 1.35f, _at, f); else Artist("Grip", (s - 4.55f) / 0.8f, _at, f);
            float k = (s - 3.2f) / 1.35f, down = Ez(0.30f, 0.40f, k) - Ez(0.60f, 0.66f, k); Worn(down, 1f);
            // It was only passing.
            if (s > 3.0f && s < 3.80f) { float u = (s - 3.0f) / 0.80f; Vector3 a = R(2.3f, 1.75f, 1.0f), b = Hit(); Bird(birdA, Vector3.Lerp(a, b, u) + Vector3.up * (0.10f * Mathf.Sin(u * 9f)), b - a, 1f, 0f, Ez(0f, 0.1f, u)); } else birdA[0].gameObject.SetActive(false);
            if (s >= 3.80f) { float u = Mathf.Clamp01((s - 3.80f) / 0.26f), bump = s > 4.06f ? 0.07f * Mathf.Abs(Mathf.Sin((s - 4.06f) * 17f)) * Mathf.Exp(-9f * (s - 4.06f)) : 0f; stoneBird.gameObject.SetActive(true); stoneBird.SetPositionAndRotation(Vector3.Lerp(Hit(), Rest(), u * u) + Vector3.up * bump, Quaternion.LookRotation(-_x) * Quaternion.Euler(0f, 0f, bump * 160f)); stoneBird.localScale = Vector3.one; }
            Ray(Eyes(), Hit(), 0.20f, Ez(3.68f, 3.72f, s) - Ez(3.98f, 4.04f, s));
            if (s < 0.8f) { eye = R(0.05f, 1.32f, 1.35f); look = R(-0.70f, 1.12f, -0.45f); fov = 46f; }
            else if (s < 2.35f) { float e = Ez(0.8f, 2.35f, s); eye = R(-0.42f + 0.10f * e, 1.40f, 1.15f - 0.25f * e); look = R(-0.62f, 1.30f, -0.4f); fov = 46f; }
            else if (s < 3.02f) { eye = R(0.85f, 1.28f, 1.25f); look = R(-0.70f, 1.05f, -0.15f); fov = 50f; }
            else { float e = Ez(3.02f, 5f, s); eye = R(0.55f - 0.15f * e, 1.22f, 2.15f - 0.25f * e); look = R(-0.80f, 1.10f, 0f); fov = 48f; }
        }
        private Vector3 Hit() { return R(-1.02f, 1.52f, 0.46f); }
        private Vector3 Rest() { return R(-1.18f, 0.555f, 0.52f); }

        private void Looks(float s)
        {
            if (_n < 10) { _n = 10; stoneBird.gameObject.SetActive(true); stoneBird.SetPositionAndRotation(Rest(), Quaternion.LookRotation(-_x)); }
            if (Cue(10, s > 0.05f)) Go(whip, head.position, 1f);
            if (Cue(11, s > 0.20f)) { air.transform.position = Eyes(); air.PlayOneShot(gaze, 1f); glints.transform.position = Eyes(); glints.Emit(8); }
            if (Cue(12, s > 1.40f)) Go(sets, marks[0] + Vector3.up, 1f);
            if (s < 0.5f) Artist("Off", s / 0.5f, _at, _to); else Artist("Gaze", Mathf.Repeat((s - 0.5f) / 0.6f, 1f), _at, _to);
            if (s < 0.07f) Worn(0f, 1f); else { shades.gameObject.SetActive(true); shades.SetPositionAndRotation(handR.position + handR.forward * 0.05f, Quaternion.Slerp(head.rotation, handR.rotation * Quaternion.Euler(-30f, 70f, 20f), Ez(0.07f, 0.2f, s))); }
            Vector3 b = marks[0] + Vector3.up * (1.15f * girth), a = Eyes(); float reach = Ez(0.16f, 0.52f, s); Ray(a, Vector3.Lerp(a, b, Mathf.Max(0.05f, reach)), 1.55f * girth * Mathf.Max(0.2f, reach), Ez(0.16f, 0.20f, s) * (1f - Ez(2.42f, 2.56f, s)));
            Cast(Up((s - 0.62f) / 0.5f), (s - 1.36f) / 0.055f); if (s > 0.6f && Mathf.Repeat(t * 21f, 1f) < 0.5f) { dust.transform.position = marks[0] + Quaternion.Euler(0f, t * 700f, 0f) * Vector3.forward * (0.75f * _big) + Vector3.up * (0.15f + 1.1f * _big * Ez(1.3f, 2.4f, s)); dust.Emit(1); if (s > 1.36f) { chips.transform.position = dust.transform.position; chips.Emit(1); } }
            if (s < 0.52f) { float e = s / 0.52f; eye = _at + _to * (1.15f - 0.15f * e) - _side * 0.25f + Vector3.up * 1.32f; look = _at + Vector3.up * 1.30f; fov = 46f; }
            else if (s < 1.08f) { eye = _at - _to * 0.75f - _side * 0.72f + Vector3.up * 1.72f; look = marks[0] + Vector3.up * girth; fov = 52f; }
            else Front(Ez(1.08f, ATTACKS, s) * 0.5f, 0f);
        }

        private void Front(float e, float jolt) { roll = jolt * 12f; eye = marks[0] - _to * (3.5f + 1.0f * girth - 0.4f * e) + _side * (1.95f - 0.5f * e) + Vector3.up * (0.85f + 0.40f * girth + jolt); look = marks[0] + Vector3.up * (1.08f * girth); fov = 56f; }

        private void Stands(float s)
        {
            if (Cue(13, true) || _n < 14) { _n = 14; Go(done, marks[0] + Vector3.up, 1f); for (int i = 0; i < 10; i++) { dust.transform.position = marks[0] + Quaternion.Euler(0f, 36f * i, 0f) * Vector3.forward * _big + Vector3.up * 0.2f; dust.Emit(2); } flash.transform.position = marks[0] + Vector3.up * girth; flash.Emit(3); chips.transform.position = marks[0] + Vector3.up * girth; chips.Emit(12); }
            if (Cue(14, s > 0.45f)) Go(flap, marks[0] + Vector3.up * 2.2f, 1f);
            if (Cue(15, s > 1.42f)) Go(coo, marks[0] + Vector3.up * 2f, 1f);
            beam.gameObject.SetActive(false); Artist("Gaze", Mathf.Repeat(s / 0.6f, 1f), _at, _to); shades.SetPositionAndRotation(handR.position + handR.forward * 0.05f, handR.rotation * Quaternion.Euler(-30f, 70f, 20f)); Cast(1f, 99f);
            Vector3 top = plates[13].position + Vector3.up * (0.235f * girth), a = top + _side * 4.2f + Vector3.up * 1.1f - _to * 0.6f; float u = Mathf.Clamp01((s - 0.40f) / 0.85f), e = Ez(0f, 1f, u); Vector3 p = Vector3.Lerp(a, top, e) + Vector3.up * (0.35f * Mathf.Sin(u * Mathf.PI)); float sit = Ez(0.94f, 1f, u);
            Bird(birdB, p, Vector3.Slerp(top - a, -_to - _side * 0.7f, Ez(0.8f, 1f, u)), 1f - sit, s > 1.42f ? 20f * Mathf.Max(0f, Mathf.Sin((s - 1.42f) * 16f)) : 0f, s > 0.4f ? 1.25f * Mathf.Max(0.02f, Ez(0f, 0.05f, u)) : 0f);
            Front(0.5f + 0.5f * Ez(0f, LANDS, s), 0.09f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 62f)); look += Vector3.up * (0.35f * girth * Ez(0.4f, 1.2f, s));
        }

        private void Folds(float s)
        {
            roll = 0f; if (_n < 16) _n = 16; Cast(1f, 99f); birdB[0].gameObject.SetActive(false); if (Off() < 0.5f) cast.gameObject.SetActive(false);
            if (Cue(16, s > 0.10f)) Go(sigh, head.position, 1f);
            if (Cue(17, s > 0.72f)) { Go(clonk, _at + Vector3.up, 0.25f); dust.transform.position = _at + ahead * 0.3f + Vector3.up * 0.9f; dust.Emit(2); }
            if (Cue(18, s > 1.22f)) Go(drops, _at + Vector3.up * 2f, 1f);
            if (Cue(19, s > 2.62f)) { Go(ting, head.position, 1f); glints.transform.position = head.position + head.rotation * new Vector3(0.10f, 0.15f, 0.20f); glints.Emit(6); }
            Vector3 face = Vector3.Slerp(_to, ahead + _x * 0.22f, Ez(0f, 0.4f, s)); if (s < 1.0f) Artist("Cover", s, _at, face); else Artist("Fold", (s - 1.0f) / 2.6f, _at, face);
            stoneBird.gameObject.SetActive(Off() > 0.6f);
            // Down they come. There's no hurry.
            if (s < 0.05f) shades.SetPositionAndRotation(handR.position, handR.rotation); else if (s < 1.15f) shades.gameObject.SetActive(false);
            else { float f = Mathf.Clamp01((s - 1.15f) / 1.46f); Worn(0f, Ez(0f, 0.3f, Off())); shades.position += Vector3.up * (1.05f * (1f - f)); shades.rotation = Quaternion.Slerp(shades.rotation, Quaternion.LookRotation(face), 1f - Ez(0.9f, 1f, f)); }
            float e = Ez(0f, 2.6f, s), n = s > 2.62f ? 0.12f * Ez(2.62f, 2.70f, s) : 0f; if (s < 3.25f) { eye = R(-0.30f + 0.05f * e, 1.36f, 1.35f - 0.35f * e - n); look = R(-0.66f, 1.34f - 0.02f * e, -0.42f); fov = 46f; } else { eye = R(0.35f, 1.25f, 3.6f); look = R(-0.35f, 0.95f, -0.3f); fov = 52f; }
        }

        // A minion's: a look, and half a suit of it.
        private void Quick()
        {
            float after = t - tHit; Vector3 a = home + Vector3.up * 1.25f, b = marks[0] + Vector3.up * (1.05f * girth); _big = 0.62f * (0.62f + 0.40f * girth); if (Cue(0, true)) Go(gleam, a, 0.5f);
            float reach = Ez(0.05f, 0.30f, t); Ray(a, Vector3.Lerp(a, b, Mathf.Max(0.05f, reach)), 0.8f * girth * Mathf.Max(0.2f, reach), 1f - Ez(-0.05f, 0.05f, after)); Cast(Up((t - 0.25f) / 0.35f) * (1f - Ez(0.40f, 0.58f, after)), (t - 0.45f) / 0.025f);
            if (Cue(1, after >= 0f)) { Go(done, marks[0], 0.45f); dust.transform.position = marks[0] + Vector3.up * 0.3f; dust.Emit(6); chips.transform.position = b; chips.Emit(5); }
        }
    }
}
