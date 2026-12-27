using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Mend: a nurse, and what comes off the roll (Tools/blender/spells/mend.py, Editor/Spells/MendBuilder.cs). It's laid out so that whoever's poorly can
    /// be seen beyond her: z is away from them.
    ///   arrival   a red tin comes down on a rug, and undoes itself; up she comes, and sees to her cap. Theirs is a broken heart
    ///   display   she'll need a length of plaster. It's on one paw; it's on the other; it's on her foot; her nose. Ah! But if it's as strong as that...
    ///   attack    ...she can go by it
    ///   result    slap: and it's whole, and it's going
    ///   exit      she's stuck to it. She isn't. Back in the tin
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class Mend : UdonSharpBehaviour
    {
        public const int CARD = 201, FIVE = 5;
        public const float ARRIVES = 3.1f, ATTACKS = 2.1f, LANDS = 2.2f, GOES = 3.3f, QUICK = 0.8f, RUG = 0.036f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform ward, kit, lidL, lidR, nurse, head, pawL, pawR, foot, heart, halfL, halfR, plaster, reel, tapeA, tapeB;
        public Transform[] segA, segB;
        public Animator nurses;
        public Renderer flesh;
        public ParticleSystem dust, hearts, motes, sparks, bangs, tears;
        public AudioSource fx, voice;
        public AudioClip thud, opens, pop, oh, ache, rip, stick, flap, peel, mmf, idea, creak, twang, whee, slap, mended, beat, kick, off, slam, pip;

        private Vector3 _f, _x, _to, _heart, _halfL, _halfR;
        private float _far, _creaks;
        private int _n;
        private bool _known;
        private Material _red;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + _f * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, float v) { if (c == null) return; voice.transform.position = head.position; voice.PlayOneShot(c, v); }

        public void Open()
        {
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to = _far > 0.5f ? _to / _far : ahead; _f = -_to; _x = Vector3.Cross(Vector3.up, _f); _heart = marks[0] + Vector3.up * (1.95f * girth + 0.62f);
            if (!_known) { _known = true; _halfL = halfL.localPosition; _halfR = halfR.localPosition; _red = flesh.material; }
            _n = 0; _creaks = -9f; roll = 0f; nurses.speed = 0f; ward.SetPositionAndRotation(home, Quaternion.LookRotation(_f)); ward.gameObject.SetActive(!small); kit.gameObject.SetActive(!small); nurse.gameObject.SetActive(false); heart.gameObject.SetActive(false); plaster.gameObject.SetActive(false); reel.gameObject.SetActive(false); tapeA.gameObject.SetActive(false); tapeB.gameObject.SetActive(false); _red.SetColor("_Color", Color.white); world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        private void Ward(float y, float squash, float open) { float off = Off(), s = Mathf.Max(0.01f, Up(t / 0.6f) * off); ward.localScale = Vector3.one * s; kit.SetPositionAndRotation(R(0f, RUG + y, -0.35f), Quaternion.LookRotation(_f)); float k = Mathf.Max(0.01f, off); kit.localScale = new Vector3(k * (1f + 0.5f * squash), k * (1f - squash), k * (1f + 0.5f * squash)); lidR.localRotation = Quaternion.Euler(0f, 0f, -158f * open); lidL.localRotation = Quaternion.Euler(0f, 0f, 158f * open); }
        private void Nurse(string c, float k, Vector3 at, Vector3 face, float s) { nurse.gameObject.SetActive(s > 0.02f); nurse.SetPositionAndRotation(at, Quaternion.LookRotation(face)); nurse.localScale = Vector3.one * Mathf.Max(0.01f, s); nurses.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        // A length of it from a to b, hanging down in the middle by sag.
        private void Tape(Transform tape, Transform[] seg, Vector3 a, Vector3 b, float sag, float wide) { tape.gameObject.SetActive(true); Vector3 p = a; for (int i = 0; i < FIVE; i++) { float u = (i + 1f) / FIVE; Vector3 q = Vector3.Lerp(a, b, u) - Vector3.up * (sag * 4f * u * (1f - u)), d = q - p; float n = Mathf.Max(0.004f, d.magnitude); seg[i].SetPositionAndRotation(p, Quaternion.LookRotation(n > 0.005f ? d : Vector3.down, _f)); seg[i].localScale = new Vector3(wide, 1f, n); p = q; } }
        // Theirs. gap: how far apart the halves are; s: how big it is.
        private void Heart(Vector3 p, float gap, float s) { heart.gameObject.SetActive(s > 0.02f); heart.SetPositionAndRotation(p, Quaternion.LookRotation(_f)); heart.localScale = Vector3.one * Mathf.Max(0.01f, s); halfL.localPosition = _halfL - Vector3.right * gap; halfR.localPosition = _halfR + Vector3.right * gap; halfL.localRotation = Quaternion.Euler(0f, 0f, 150f * gap); halfR.localRotation = Quaternion.Euler(0f, 0f, -150f * gap); }
        private void Sore() { float a = Mathf.Repeat(t - 2.65f, 1.25f), throb = Mathf.Exp(-8f * a) + 0.6f * Mathf.Exp(-8f * Mathf.Max(0f, a - 0.24f)) * (a > 0.24f ? 1f : 0f); Heart(_heart + Vector3.up * (0.04f * Mathf.Sin(t * 1.7f)), 0.055f + 0.022f * throb, 0.80f * Up((t - 2.35f) / 0.4f) * (1f + 0.05f * throb)); if (Mathf.Repeat(t * 3.1f, 1f) < 0.05f) { tears.transform.position = _heart - Vector3.up * 0.3f; tears.Emit(1); } }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Sticks(t - tShow);
            else if (t < tGo) { Ward(0f, 0f, 1f); Sore(); Sling(1.72f, 1f); Behind(1f); }
            else if (t < tHit) Flies(t - tGo);
            else if (t < tHit + LANDS) Mends(t - tHit);
            else Goes(t - tHit - LANDS);
        }

        private void Behind(float e) { eye = R(0.75f - 0.15f * e, 0.95f + 0.05f * e, 3.45f + 0.25f * e); look = R(0f, 1.12f, -1.6f); fov = 50f; }
        private void Front(float e) { eye = R(-0.35f + 0.25f * e, 0.92f, 2.45f - 0.10f * e); look = R(0f, 0.52f, 0.5f); fov = 48f; }

        private void Arrives()
        {
            if (Cue(0, t > 0.72f)) { Go(thud, R(0f, 0.3f, -0.35f), 1f); for (int i = 0; i < 8; i++) { dust.transform.position = R(0.75f * Mathf.Cos(i * 0.785f), 0.1f, -0.35f + 0.5f * Mathf.Sin(i * 0.785f)); dust.Emit(1); } }
            if (Cue(1, t > 1.22f)) Go(opens, R(0f, 0.6f, 0f), 1f);
            if (Cue(2, t > 1.82f)) Say(pop, 1f);
            if (Cue(3, t > 2.65f)) Go(ache, _heart, 1f);
            float fall = Mathf.Clamp01(t / 0.72f), a = t - 0.72f; Ward(t < 0.72f ? 3.4f * (1f - fall * fall) : 0.10f * Mathf.Abs(Mathf.Sin(a * 15f)) * Mathf.Exp(-7f * a), a > 0f ? 0.20f * Mathf.Exp(-9f * a) * Mathf.Cos(a * 30f) : 0f, Up((t - 1.44f) / 0.5f) * (t > 1.44f ? 1f : 0f)); if (t > 2.35f) Sore();
            if (t > 1.62f) Nurse("PopUp", (t - 1.62f) / 1.1f, R(0f, 0.30f, -0.35f), _f, 1f);
            if (t < 1.30f) { float e = Ez(0f, 1.3f, t); eye = R(1.0f - 0.3f * e, 1.35f, 4.0f - 0.3f * e); look = R(0f, 0.70f, -0.2f); fov = 55f; } else { float e = Ez(1.30f, ARRIVES, t); eye = R(-0.75f + 0.25f * e, 1.15f, 2.45f - 0.3f * e); look = R(0f, 0.74f, -0.3f); fov = 50f; }
        }

        private void Sticks(float s)
        {
            if (_n < 4) _n = 4; Ward(0f, 0f, 1f); Sore(); float k = (s - 1.90f) / 2.15f;
            if (Cue(4, s > 0.34f)) Go(ache, _heart, 1f);
            if (Cue(5, s > 0.62f)) Say(oh, 1f);
            if (Cue(6, s > 1.50f)) Go(rip, pawL.position, 1f);
            if (Cue(7, k > 0.02f)) Go(flap, pawL.position, 1f);
            if (Cue(8, k > 0.20f)) Go(stick, pawR.position, 1f);
            if (Cue(9, k > 0.27f)) Go(peel, pawL.position, 1f);
            if (Cue(10, k > 0.30f)) Go(flap, pawR.position, 1f);
            if (Cue(11, k > 0.47f)) Go(stick, foot.position, 1f);
            if (Cue(12, k > 0.54f)) Go(peel, foot.position, 0.8f);
            if (Cue(13, k > 0.69f)) { Go(stick, head.position, 1f); Say(mmf, 1f); }
            if (Cue(14, k > 0.80f)) Go(stick, pawL.position, 1f);
            if (Cue(15, s > 4.16f)) { Go(idea, head.position, 1f); bangs.transform.position = head.position + Vector3.up * 0.42f; bangs.Emit(1); }
            if (Cue(16, s > 4.60f)) { Go(creak, R(0f, 0.6f, 1f), 1f); _creaks = t; }
            Vector3 on = R(0f, RUG, 0.62f); Vector3 nose = head.position + nurse.forward * 0.17f + Vector3.up * 0.04f, hang = -Vector3.up * 0.36f + _x * (0.10f * Mathf.Sin(t * 27f)); tapeB.gameObject.SetActive(false);
            if (s < 1.02f) Nurse("Look", s / 1.02f, R(0f, 0.30f, -0.35f), _to, 1f);
            else if (s < 1.36f) { float u = Ez(1.02f, 1.36f, s); Nurse("Look", 1f, Vector3.Lerp(R(0f, 0.30f, -0.35f), on, u) + Vector3.up * (0.42f * 4f * u * (1f - u)), Vector3.Slerp(_to, _f, u), 1f); }
            else if (s < 1.90f) { Nurse("Rip", (s - 1.36f) / 0.54f, on, _f, 1f); Tape(tapeA, segA, pawL.position, pawR.position, 0.02f, 1f); }
            else if (s < 4.05f)
            {
                Nurse("Stuck", k, on, _f, 1f); if (k < 0.20f) Tape(tapeA, segA, pawL.position, pawL.position + hang, -0.01f, 1f); else if (k < 0.28f) Tape(tapeA, segA, pawL.position, pawR.position, 0.01f, 1f); else if (k < 0.47f) Tape(tapeA, segA, pawR.position, pawR.position + hang, -0.01f, 1f); else if (k < 0.67f) Tape(tapeA, segA, pawR.position, foot.position, 0.02f, 1f); else if (k < 0.80f) Tape(tapeA, segA, nose, k < 0.72f ? foot.position : pawR.position, 0.01f, 1f); else { Tape(tapeA, segA, pawL.position + _x * -0.06f, pawR.position, 0.07f, 1f); Tape(tapeB, segB, nose, pawL.position, 0.03f, 1f); }
            }
            else if (s < 4.58f) { Nurse("Idea", (s - 4.05f) / 0.53f, on, _f, 1f); Tape(tapeA, segA, pawL.position, pawL.position + hang, -0.01f, 1f); }
            else Sling(1.10f + 0.62f * Ez(4.58f, 5.0f, s), Ez(4.58f, 4.7f, s));
            bool rolls = s > 1.36f && s < 3.0f; reel.gameObject.SetActive(rolls); if (rolls) { if (s < 1.90f) reel.SetPositionAndRotation(pawR.position + _x * 0.04f, Quaternion.LookRotation(_x)); else { float u = (s - 1.9f) / 1.1f; reel.SetPositionAndRotation(R(0.32f + 1.5f * u, RUG + 0.10f + 0.24f * Mathf.Max(0f, 1f - 5f * u) + 0.06f * Mathf.Abs(Mathf.Sin(u * 12f)) * (1f - u), 0.75f), Quaternion.LookRotation(_x) * Quaternion.Euler(1500f * u, 0f, 0f)); reel.localScale = Vector3.one * (1f - Ez(0.85f, 1f, u)); } if (s < 1.90f) reel.localScale = Vector3.one; }
            if (s < 1.10f) { float e = Ez(0f, 1.1f, s); eye = R(0.62f, 1.30f, 1.65f - 0.15f * e); look = R(-0.10f, 1.45f, -3.5f); fov = 44f; } else if (s < 4.58f) Front(Ez(1.1f, 4.5f, s)); else Behind(Ez(4.58f, 5f, s));
        }

        // Between the two halves of the lid, and as far back as she'll go.
        private void Sling(float z, float on)
        {
            Nurse("Strain", Mathf.Repeat(t / 0.5f, 1f), R(0.006f * Mathf.Sin(t * 61f), RUG, z), _to, 1f); Vector3 waist = nurse.position + Vector3.up * 0.33f + _f * 0.10f; Tape(tapeA, segA, lidL.TransformPoint(new Vector3(0.70f, 0.09f, 0.20f)), waist - _x * 0.10f, 0f, 1.4f); Tape(tapeB, segB, lidR.TransformPoint(new Vector3(-0.70f, 0.09f, 0.20f)), waist + _x * 0.10f, 0f, 1.4f);
            plaster.gameObject.SetActive(true); plaster.SetPositionAndRotation(Vector3.Lerp(pawL.position, pawR.position, 0.5f) + _to * 0.06f, Quaternion.LookRotation(_f)); plaster.localScale = Vector3.one * (0.42f * Mathf.Max(0.01f, on)); if (t > _creaks + 0.95f) { _creaks = t; Go(creak, nurse.position, 0.8f); }
        }

        private void Flies(float s)
        {
            if (_n < 17) _n = 17; Ward(0f, 0f, 1f); Sore(); if (s < 0.30f) { Sling(1.72f + 0.38f * Ez(0f, 0.28f, s), 1f); Behind(1f); return; }
            if (Cue(17, true)) { Go(twang, nurse.position, 1f); Say(whee, 1f); dust.transform.position = R(0f, 0.15f, 2.0f); dust.Emit(5); }
            float u = Mathf.Clamp01((s - 0.30f) / (ATTACKS - 0.30f)), after = s - 0.30f; Vector3 a = R(0f, RUG, 2.1f), b = _heart + _f * 0.42f - Vector3.up * 0.42f, p = Vector3.Lerp(a, b, u) + Vector3.up * (0.75f * 4f * u * (1f - u)), q = Vector3.Lerp(a, b, u + 0.02f) + Vector3.up * (0.75f * 4f * (u + 0.02f) * (0.98f - u)); Vector3 way = (q - p).normalized;
            Nurse("Fly", Mathf.Repeat(s / 0.25f, 1f), p, _to, 1f); nurse.rotation = Quaternion.LookRotation(way) * Quaternion.Euler(Mathf.Lerp(64f, 0f, Ez(0.86f, 1f, u)), 0f, 12f * Mathf.Sin(s * 9f)); nurse.position = p + Vector3.up * 0.42f - nurse.up * 0.42f;
            plaster.gameObject.SetActive(true); plaster.SetPositionAndRotation(Vector3.Lerp(pawL.position, pawR.position, 0.5f) + way * 0.10f, Quaternion.LookRotation(-way) * Quaternion.Euler(0f, 0f, -14f * Ez(0.6f, 1f, u))); plaster.localScale = Vector3.one * Mathf.Lerp(0.42f, 0.92f, Ez(0.5f, 0.95f, u)); float slack = Mathf.Exp(-5f * after) * Mathf.Cos(after * 31f); Vector3 mid = R(0f, 0.75f, -0.35f - 0.9f * slack); Tape(tapeA, segA, lidL.TransformPoint(new Vector3(0.70f, 0.09f, 0.20f)), mid, 0.04f, 1.4f); Tape(tapeB, segB, lidR.TransformPoint(new Vector3(-0.70f, 0.09f, 0.20f)), mid, 0.04f, 1.4f); if (Mathf.Repeat(t * 23f, 1f) < 0.5f) { sparks.transform.position = nurse.position; sparks.Emit(1); }
            if (s < 0.62f) Behind(1f); else if (s < 1.42f) { eye = nurse.position + _x * 1.75f + _f * 0.10f + Vector3.up * 0.42f; look = nurse.position + _to * 0.25f + Vector3.up * 0.32f; fov = 50f; roll = 4f * Mathf.Sin(s * 5f); } else By(Ez(1.42f, ATTACKS, s) * 0.3f, 0f);
        }

        private void By(float e, float jolt) { roll = jolt * 10f; eye = _heart + _f * (3.35f - 0.35f * e) + _x * (1.25f - 0.4f * e) + Vector3.up * (0.05f + jolt - 0.25f * e); look = _heart - Vector3.up * (0.30f + 0.12f * e); fov = 48f; }

        private void Mends(float s)
        {
            if (_n < 18) _n = 18; Ward(0f, 0f, 1f); tapeA.gameObject.SetActive(false); tapeB.gameObject.SetActive(false);
            if (Cue(18, true)) { Go(slap, _heart, 1f); sparks.transform.position = _heart + _f * 0.3f; sparks.Emit(14); dust.transform.position = _heart + _f * 0.3f; dust.Emit(3); }
            if (Cue(19, s > 0.14f)) { Go(mended, _heart, 1f); hearts.transform.position = _heart; hearts.Emit(9); }
            if (Cue(20, s > 0.62f)) { Go(beat, _heart, 1f); hearts.transform.position = _heart; hearts.Emit(5); }
            if (Cue(21, s > 0.92f)) Say(kick, 1f);
            if (Cue(22, s > 1.40f)) { Go(beat, _heart, 1f); hearts.transform.position = _heart; hearts.Emit(5); }
            float pulse = 0f; if (s > 0.62f) { float a = Mathf.Repeat(s - 0.62f, 0.78f); pulse = Mathf.Exp(-9f * a) + (a > 0.17f ? 0.7f * Mathf.Exp(-9f * (a - 0.17f)) : 0f); } float glow = Ez(0.05f, 0.3f, s); _red.SetColor("_Color", new Color(1f + 0.35f * glow * (0.5f + pulse), 1f + 0.25f * glow * (0.5f + pulse), 1f + 0.25f * glow * (0.5f + pulse), 1f)); Whole(_heart + Vector3.up * (0.03f * Mathf.Sin(s * 2f)), 0.055f * (1f - Ez(0f, 0.10f, s)), 0.80f * (1f + 0.10f * pulse + 0.12f * Mathf.Exp(-8f * s)));
            if (Mathf.Repeat(t * 19f, 1f) < 0.45f && s > 0.2f) { motes.transform.position = marks[0] + Vector3.up * (1.9f * girth); motes.Emit(1); }
            if (s < 0.48f) Nurse("Slap", s / 0.48f, _heart + _f * 0.40f - Vector3.up * 0.42f, _to, 1f); else Hangs(s); By(0.3f + 0.7f * Ez(0f, LANDS, s), 0.05f * Mathf.Exp(-7f * s) * Mathf.Sin(s * 60f));
        }
        private void Whole(Vector3 p, float gap, float s) { Heart(p, gap, s); plaster.gameObject.SetActive(s > 0.02f); plaster.SetPositionAndRotation(p + _f * (0.225f * s) + Vector3.up * (0.03f * s), Quaternion.LookRotation(_f) * Quaternion.Euler(0f, 0f, -14f)); plaster.localScale = Vector3.one * (1.15f * s); }
        private void Hangs(float s) { Nurse("Dangle", Mathf.Repeat(s / 0.7f, 1f), _heart + _f * 0.40f - Vector3.up * (0.42f + 0.42f * Ez(0.48f, 0.62f, s)) + _x * (0.05f * Mathf.Sin(s * 6f)), _to, 1f); }

        private void Goes(float s)
        {
            roll = 0f; if (_n < 23) _n = 23; float slams = Ez(1.62f, 1.70f, s), b = s - 1.70f; Ward(b > 0f ? 0.14f * Mathf.Abs(Mathf.Sin(b * 11f)) * Mathf.Exp(-5f * b) : 0f, s > 1.46f ? 0.12f * Mathf.Exp(-9f * (s - 1.46f)) * Mathf.Cos((s - 1.46f) * 32f) : 0f, 1f - slams);
            if (Cue(23, s > 0.05f)) Say(kick, 1f);
            if (Cue(24, s > 0.70f)) { Go(off, _heart, 1f); Say(pip, 1f); sparks.transform.position = pawL.position; sparks.Emit(4); }
            if (Cue(25, s > 1.46f)) Go(thud, R(0f, 0.4f, -0.35f), 0.5f);
            if (Cue(26, s > 1.70f)) { Go(slam, R(0f, 0.6f, -0.35f), 1f); dust.transform.position = R(0f, 0.62f, -0.35f); dust.Emit(6); }
            if (Cue(27, s > 2.20f)) Say(pip, 0.6f);
            float sink = Ez(0.35f, 1.05f, s); Whole(Vector3.Lerp(_heart, marks[0] + Vector3.up * (1.15f * girth), sink), 0f, 0.80f * (1f - sink) * (1f + 0.06f * Mathf.Sin(s * 16f))); if (s < 1.1f && Mathf.Repeat(t * 19f, 1f) < 0.5f) { motes.transform.position = marks[0] + Vector3.up * (1.6f * girth); motes.Emit(1); hearts.transform.position = marks[0] + Vector3.up * (1.3f * girth); if (s > 0.8f) hearts.Emit(1); }
            if (s < 0.70f) Hangs(2.2f + s); else if (s < 1.12f) { float f = s - 0.70f; Nurse("Drop", f / 0.4f, _heart + _f * (0.40f + 0.5f * f) - Vector3.up * (0.84f + 4.9f * f * f), _to, 1f); } else if (s < 1.62f) { float f = Mathf.Clamp01((s - 1.12f) / 0.34f); Nurse("Drop", 0.5f, R(0f, 0.30f + 2.6f * (1f - f * f), -0.35f), _f, 1f); } else nurse.gameObject.SetActive(false);
            if (s > 1.70f && Off() > 0.5f) Tape(tapeA, segA, R(0.18f, RUG + 0.60f + kit.position.y - home.y - RUG, 0.10f), R(0.22f + 0.05f * Mathf.Sin(t * 5f), RUG + 0.34f + kit.position.y - home.y - RUG, 0.19f), 0f, 1f); else tapeA.gameObject.SetActive(false); tapeB.gameObject.SetActive(false);
            if (s < 1.12f) By(1f, 0f); else { float e = Ez(1.12f, GOES, s); eye = R(-0.70f + 0.2f * e, 1.10f, 2.55f - 0.2f * e); look = R(0f, 0.55f, -0.3f); fov = 50f; }
        }

        // A minion's: a small one, thrown.
        private void Quick()
        {
            float after = t - tHit, u = Mathf.Clamp01(t / QUICK); Vector3 a = home + Vector3.up * 1.0f, b = marks[0] + Vector3.up * (1.25f * girth) + _f * (0.28f * girth); if (Cue(0, true)) Go(twang, a, 0.4f);
            float gone = 1f - Ez(0.25f, 0.55f, after); plaster.gameObject.SetActive(gone > 0.02f); plaster.SetPositionAndRotation(Vector3.Lerp(a, b, u) + Vector3.up * (0.5f * 4f * u * (1f - u)), Quaternion.LookRotation(_f) * Quaternion.Euler(0f, 0f, 700f * (1f - u) - 14f)); plaster.localScale = Vector3.one * (0.55f * Mathf.Max(0.01f, gone));
            if (Cue(1, after >= 0f)) { Go(slap, b, 0.5f); Go(mended, b, 0.4f); hearts.transform.position = b; hearts.Emit(5); }
        }
    }
}
