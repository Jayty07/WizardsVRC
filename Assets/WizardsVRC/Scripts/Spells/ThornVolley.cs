using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Thorn Volley: the champion of the green (Tools/blender/spells/thorn_volley.py, Editor/Spells/ThornVolleyBuilder.cs).
    ///   arrival   a hedge grows round a bit of common, three butts get up, something's looking out of the hedge; and out he comes, and raises his hand
    ///   display   he pulls an arrow out of himself (ow); one in the gold; two at a time; and then with his hood over his eyes, at the apple on a snail
    ///   attack    he turns his back on them, bends down, holds his breath, and lets go of every quill he's got. We go along with one
    ///   result    down they come; and where they stick they grow
    ///   exit      there's a draught. He has a feel. He looks at us; tips his hood; and goes off in a ball, down the green and over the edge
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class ThornVolley : UdonSharpBehaviour
    {
        public const int CARD = 136;
        public const float ARRIVES = 2.7f, ATTACKS = 2.6f, LANDS = 1.7f, GOES = 3.7f, QUICK = 0.7f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform green, sod, stump, archer, nocked, snail, front, shell, stalkL, stalkR, apple, eyes, briar;
        public Transform[] hedge, butts, quills, stems;
        public Animator he;
        public Renderer day;
        public ParticleSystem leaves, dust, bits, stars, sweat, petals;
        public AudioSource fx, air;
        public AudioClip rustle, grow, up, ow, draw, loose, thud, strain, volley, whistle, rain, quiet, birds, munch;

        private const int N = 12;
        private Vector3[] _to12 = new Vector3[N];
        private Vector3 _x, _to, _side, _from, _appleAt;
        private float _far;
        private Material _light;
        private int _n;

        private float Ground(float x, float z) { float r = Mathf.Sqrt(x * x + z * z * 1.18f); return r < 1f ? 0.195f : r < 2f ? Mathf.Lerp(0.19f, 0.16f, r - 1f) : Mathf.Lerp(0.16f, 0.08f, (r - 2f) / 0.65f); }
        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private Vector3 On(float x, float z) { return R(x, Ground(x, z), z); }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Pop(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 12f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private Vector3 Gold(int i) { return i == 0 ? R(-2.05f, 0.95f, 0.95f) : i == 1 ? R(-2.23f, 0.95f, 0.18f) : R(-2.11f, 0.95f, -0.62f); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= _far;
            _side = Vector3.Cross(Vector3.up, _to);
            if (_light == null) _light = day.material;
            _n = 0; roll = 0f;
            green.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); green.gameObject.SetActive(!small);
            archer.gameObject.SetActive(false); snail.gameObject.SetActive(!small); eyes.gameObject.SetActive(false); briar.gameObject.SetActive(false);
            day.gameObject.SetActive(!small); day.transform.position = home;
            for (int i = 0; i < N; i++)
            {
                quills[i].gameObject.SetActive(false);
                float a = i * 2.4f, r = i == 0 ? 0.25f : 0.35f + 0.75f * Mathf.Repeat(i * 0.618f, 1f);
                _to12[i] = marks[0] + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * (r * (0.7f + 0.3f * girth)) + Vector3.up * 0.10f;
            }
            _from = R(0.2f, Ground(0.2f, 0.4f) + 0.85f, 0.4f);
            he.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        public void Play()
        {
            if (small) { Few(); return; }
            Common();
            if (t < tShow) Arrives();
            else if (t < tHold) Shoots(t - tShow);
            else if (t < tGo) { Stand(1.15f, 0.25f, _x * -0.5f + ahead); he.Play("Wait", 0, ((t - tHold) / 2.6f) % 1f); Snail(0f, 0f, false); }
            else if (t < tHit) Turns(t - tGo);
            else if (t < tHit + LANDS) Grows(t - tHit);
            else Hides(t - tHit - LANDS);
        }

        private void Stand(float x, float z, Vector3 facing) { archer.SetPositionAndRotation(On(x, z), Quaternion.LookRotation(facing)); }

        private void Common()
        {
            float off = Ez(tEnd - 0.5f, tEnd - 0.03f, t), g = Ez(0f, 0.35f, t) * (1f - off);
            green.localScale = Vector3.one * Mathf.Max(0.01f, g);
            for (int i = 0; i < 9; i++)
            {
                float k = Pop((t - 0.22f - 0.055f * i) / 0.45f), shake = i == 4 ? _shake : i == 3 || i == 5 ? _shake * 0.4f : 0f;
                hedge[i].localScale = new Vector3(0.6f + 0.4f * k + 0.05f * shake * Mathf.Sin(t * 41f), Mathf.Max(0.01f, k), 0.6f + 0.4f * k);
                hedge[i].localRotation = Quaternion.Euler(3f * shake * Mathf.Sin(t * 37f), 0f, 1.5f * Mathf.Sin(t * 1.6f + i * 0.8f) + 4f * shake * Mathf.Sin(t * 33f));
            }
            for (int i = 0; i < 3; i++)
            {
                float k = Pop((t - 0.72f - 0.13f * i) / 0.42f), hit = t - tShow - (i == 0 ? 1.47f : 2.18f), jar = hit > 0f ? Mathf.Exp(-7f * hit) * Mathf.Sin(hit * 50f) : 0f;
                butts[i].localRotation = Quaternion.Euler(0f, 0f, 84f * (1f - k) + 5f * jar);
            }
            stump.localScale = Vector3.one * Mathf.Max(0.01f, Pop((t - 0.5f) / 0.4f));
            _light.SetColor("_Color", new Color(1f, 0.92f, 0.62f, 0.13f * Ez(0.1f, 0.8f, t) * (1f - off)));
        }
        private float _shake;

        // in: how far she's gone into her shell; look: which way her eyes are; pinned: the apple's not hers any more
        private void Snail(float into, float worry, bool pinned)
        {
            float g = green.localScale.x * Mathf.Clamp01(stump.localScale.x);
            snail.SetPositionAndRotation(R(-1.02f, 0.50f, 1.12f), Quaternion.LookRotation(-ahead) * Quaternion.Euler(0f, -14f, 0f));
            snail.localScale = Vector3.one * Mathf.Max(0.01f, g);
            front.localScale = Vector3.one * Mathf.Lerp(1f, 0.12f, into); front.localRotation = Quaternion.Euler(0f, 0f, -20f * into + 3f * worry * Mathf.Sin(t * 47f));
            float e = 9f * Mathf.Sin(t * 1.7f) + 20f * worry * Mathf.Sin(t * 21f);
            stalkL.localRotation = Quaternion.Euler(e, 0f, 8f * Mathf.Sin(t * 1.3f)); stalkR.localRotation = Quaternion.Euler(-e * 0.8f, 0f, 8f * Mathf.Sin(t * 1.5f + 1f));
            if (!pinned) { apple.localPosition = _appleRest - Vector3.up * (0.055f * into); apple.localRotation = Quaternion.Euler(0f, 0f, 4f * worry * Mathf.Sin(t * 39f)); }
            else apple.SetPositionAndRotation(_appleAt, Quaternion.LookRotation(ahead));
        }
        private Vector3 _appleRest;
        private bool _known;

        private void Arrives()
        {
            if (!_known) { _known = true; _appleRest = apple.localPosition; }
            if (Cue(0, true)) { Go(grow, home, 1f); air.transform.position = home + Vector3.up * 2f; air.PlayOneShot(birds, 1f); }
            for (int i = 0; i < 3; i++) if (Cue(1 + i, t > 0.80f + 0.13f * i)) { Go(up, Gold(i), 1f); dust.transform.position = R(-2.3f, 0.2f, 0.95f - 0.8f * i); dust.Emit(4); }
            if (Cue(4, t > 1.15f)) Go(rustle, R(0f, 1f, -1.5f), 1f);
            bool peers = t > 1.10f && t < 1.62f;
            Eyes(peers, t < 1.24f || t > 1.40f && t < 1.46f ? 0.1f : 1f, 0.03f * Mathf.Sin((t - 1.24f) * 14f));
            _shake = Ez(1.1f, 1.2f, t) * (1f - Ez(1.95f, 2.15f, t)); if (_shake > 0.3f && Mathf.Repeat(t * 14f, 1f) < 0.4f) { leaves.transform.position = R(0f, 1.0f, -1.25f); leaves.Emit(1); }
            if (t > 1.6f)
            {
                archer.gameObject.SetActive(true); archer.localScale = Vector3.one;
                float u = Mathf.Clamp01((t - 1.6f) / 0.55f), z = Mathf.Lerp(-1.75f, 0.10f, u);
                Stand(0f, z, ahead);
                if (u < 1f) he.Play("Walk", 0, Mathf.Repeat((z + 1.75f) / 0.62f, 1f)); else he.Play("Hail", 0, Mathf.Clamp01((t - 2.15f) / 0.62f) * 0.999f);
            }
            Snail(0f, 0f, false);
            if (t < 1.02f) { float e = Ez(0f, 1.02f, t); eye = R(1.2f - 0.5f * e, 2.1f - 0.4f * e, 4.8f - 0.2f * e); look = R(-0.1f, 0.55f, -0.3f); fov = 58f; }
            else { float e = Ez(1.02f, 2.3f, t); eye = R(0.25f - 0.1f * e, 1.10f, 1.9f + 1.2f * e); look = R(0f, 1.12f - 0.12f * e, -1.2f + 1.2f * e); fov = 44f + 4f * e; }
        }

        private void Eyes(bool on, float wide, float aside)
        {
            eyes.gameObject.SetActive(on);
            if (!on) return;
            eyes.SetPositionAndRotation(R(aside, 1.32f, -1.20f), Quaternion.LookRotation(ahead)); eyes.localScale = new Vector3(1.05f, 1.05f * wide, 1.05f);
        }

        // One of them from here to there, by u: 0, it's not gone yet; 1, it's in.
        private void Flies(int i, Vector3 a, Vector3 b, float u)
        {
            quills[i].gameObject.SetActive(u > 0f);
            if (u <= 0f) return;
            quills[i].SetPositionAndRotation(Vector3.Lerp(a, b, u), Quaternion.LookRotation(b - a));
            quills[i].localScale = Vector3.one * 1.15f;
        }

        private void Shoots(float s)
        {
            if (_n < 5) _n = 5;
            _shake = 0f; eyes.gameObject.SetActive(false);
            Stand(1.15f, 0.25f, Vector3.Slerp(-_x * 0.6f + ahead, -_x, Ez(0.6f, 0.95f, s) - Ez(3.75f, 3.95f, s)));
            Vector3 bow = archer.position + Vector3.up * 1.03f - _x * 0.75f;
            if (Cue(5, s > 0.42f)) { Go(ow, archer.position + Vector3.up * 1.2f, 1f); stars.transform.position = archer.position + Vector3.up * 1.2f - ahead * 0.3f; stars.Emit(5); }
            if (Cue(6, s > 1.02f)) Go(draw, bow, 1f);
            if (Cue(7, s > 1.37f)) Go(loose, bow, 1f);
            if (Cue(8, s > 1.47f)) { Go(thud, Gold(0), 1f); bits.transform.position = Gold(0); bits.Emit(8); }
            if (Cue(9, s > 1.72f)) Go(draw, bow, 1f);
            if (Cue(10, s > 2.07f)) Go(loose, bow, 1f);
            if (Cue(11, s > 2.18f)) { Go(thud, Gold(1), 1f); for (int i = 1; i < 3; i++) { bits.transform.position = Gold(i); bits.Emit(8); } }
            if (Cue(12, s > 2.80f)) Go(draw, bow, 1f);
            if (Cue(13, s > 3.47f)) Go(loose, bow, 1f);
            if (Cue(14, s > 3.55f)) { Go(thud, Gold(0), 1f); bits.transform.position = Gold(0); bits.Emit(6); stars.transform.position = snail.position + Vector3.up * 0.7f; stars.Emit(4); }
            if (s < 0.95f) he.Play("Pull", 0, s / 0.951f);
            else if (s < 1.65f) he.Play("Shoot", 0, (s - 0.95f) / 0.701f);
            else if (s < 2.35f) he.Play("Shoot", 0, (s - 1.65f) / 0.701f);
            else if (s < 3.75f) he.Play("Blind", 0, (s - 2.35f) / 1.401f);
            else if (s < 4.65f) he.Play("Thanks", 0, (s - 3.75f) / 0.901f);
            else he.Play("Wait", 0, (s - 4.65f) / 2.6f);
            Flies(0, bow, Gold(0), Mathf.Clamp01((s - 1.37f) / 0.10f));
            Flies(1, bow, Gold(1), Mathf.Clamp01((s - 2.07f) / 0.11f)); Flies(2, bow, Gold(2), Mathf.Clamp01((s - 2.07f) / 0.11f));
            // Through the apple, and into the gold beside the first; the apple goes too.
            Vector3 core = R(-0.80f, 1.10f, 1.05f), end = Gold(0) + Vector3.up * 0.10f - ahead * 0.06f;
            float fly = (s - 3.47f) / 0.14f;
            if (fly < 0.5f) Flies(3, bow, core, Mathf.Clamp01(fly * 2f)); else Flies(3, core, end, Mathf.Clamp01(fly * 2f - 1f));
            _appleAt = Vector3.Lerp(core, end + _x * 0.22f, Mathf.Clamp01(fly * 2f - 1f));
            float into = Ez(3.30f, 3.40f, s) * (1f - Ez(4.15f, 4.45f, s));
            Snail(into, Ez(2.35f, 2.6f, s) * (1f - Ez(3.3f, 3.4f, s)), fly > 0.5f);
            if (s > 2.35f && s < 3.3f && Mathf.Repeat(t * 5f, 1f) < 0.15f) { sweat.transform.position = snail.position + Vector3.up * 0.5f + _x * 0.2f; sweat.Emit(1); }
            if (s < 0.95f) { eye = R(0.75f, 1.05f, 2.9f); look = R(1.12f, 0.92f, 0.25f); fov = 42f; }
            else if (s < 2.32f) { float e = Ez(0.95f, 2.32f, s); eye = R(0.35f - 0.5f * e, 1.35f, 4.5f); look = R(-0.5f, 0.85f, 0.1f); fov = 58f; }
            else if (s < 2.88f) { eye = R(-0.40f, 0.85f, 2.45f); look = R(-1.0f, 0.78f, 1.1f); fov = 38f; }
            else if (s < 3.44f) { eye = R(0.50f, 1.15f, 2.4f); look = R(1.08f, 1.0f, 0.25f); fov = 46f; }
            else if (s < 3.98f) { eye = R(-0.35f, 1.10f, 3.4f); look = R(-1.45f, 0.82f, 1.0f); fov = 48f; }
            else { float e = Ez(3.98f, 5f, s); eye = R(-0.1f, 1.15f, 4.3f - 0.2f * e); look = R(0.1f, 0.78f, 0.5f); fov = 52f; }
        }

        private Vector3 Arc(int i, float u) { Vector3 a = _from + new Vector3(Mathf.Sin(i * 2.4f), 0.4f, Mathf.Cos(i * 2.4f)) * 0.22f; return Vector3.Lerp(a, _to12[i], u) + Vector3.up * ((2.9f + 0.7f * Mathf.Repeat(i * 0.618f, 1f)) * 4f * u * (1f - u)); }

        private void Rains(float s, float at)
        {
            for (int i = 0; i < N; i++)
            {
                float u = Mathf.Clamp01((s - 1.14f - 0.012f * i) / (at - 1.14f + 0.010f * i));
                quills[i].gameObject.SetActive(u > 0f);
                if (u <= 0f) continue;
                Vector3 p = Arc(i, u), d = Arc(i, Mathf.Min(1f, u + 0.01f)) - Arc(i, Mathf.Min(0.99f, u));
                quills[i].SetPositionAndRotation(p, Quaternion.LookRotation(d)); quills[i].localScale = Vector3.one * 1.5f;
            }
        }

        private void Turns(float s)
        {
            if (_n < 15) _n = 15;
            Stand(0.2f, 0.4f, _to);
            he.Play("Volley", 0, Mathf.Min(0.999f, s / 2.2f));
            Snail(Ez(1.05f, 1.15f, s), 0f, true);
            if (Cue(15, s > 0.45f)) Go(strain, archer.position + Vector3.up, 1f);
            if (Cue(16, s > 1.14f)) { Go(volley, _from, 1f); air.PlayOneShot(whistle, 1f); dust.transform.position = _from; dust.Emit(16); leaves.transform.position = _from; leaves.Emit(14); }
            if (s < 1.14f) { for (int i = 0; i < 4; i++) quills[i].gameObject.SetActive(s < 0.4f); }
            else Rains(s, ATTACKS);
            if (s < 1.22f) { float e = Ez(0f, 1.1f, s); eye = archer.position + _to * (2.9f - 0.5f * e) + _side * (0.9f - 0.3f * e) + Vector3.up * (0.95f - 0.1f * e); look = archer.position + Vector3.up * 0.75f; fov = 46f; roll = s > 0.7f && s < 1.14f ? 0.5f * Mathf.Sin(s * 90f) * (s - 0.7f) : 0f; }
            else if (s < 2.28f)
            {
                // Riding one.
                float u = Mathf.Clamp01((s - 1.14f) / (ATTACKS - 1.14f)); Vector3 p = Arc(0, u), d = (Arc(0, Mathf.Min(1f, u + 0.02f)) - Arc(0, Mathf.Max(0f, u - 0.02f))).normalized;
                eye = p - d * 1.35f + Vector3.up * 0.32f + _side * 0.12f; look = p + d * 1.6f; fov = 74f; roll = 7f * Mathf.Sin(s * 5f);
            }
            else { eye = marks[0] - _to * Mathf.Min(3.2f + 0.6f * girth, _far - 0.6f) + _side * 1.6f + Vector3.up * 1.1f; look = marks[0] + Vector3.up * (1.15f * girth); fov = 60f; roll = 0f; }
        }

        private void Grows(float s)
        {
            Rains(ATTACKS + s, ATTACKS);
            if (Cue(17, true)) { Go(rain, marks[0], 1f); dust.transform.position = marks[0] + Vector3.up * 0.1f; dust.Emit(18); bits.transform.position = marks[0] + Vector3.up * girth; bits.Emit(14); stars.transform.position = marks[0] + Vector3.up * girth; stars.Emit(8); }
            if (Cue(18, s > 0.14f)) { Go(grow, marks[0], 1f); briar.gameObject.SetActive(true); }
            if (Cue(19, s > 0.62f)) { petals.transform.position = marks[0] + Vector3.up * (1.3f * girth); petals.Emit(26); }
            float off = 1f - Ez(LANDS - 0.3f, LANDS, s), g = 0.78f + 0.30f * girth;
            briar.SetPositionAndRotation(marks[0], Quaternion.LookRotation(_to)); briar.localScale = Vector3.one * (g * Mathf.Max(0.01f, off));
            for (int i = 0; i < 8; i++)
            {
                float k = Mathf.Clamp01((s - 0.14f - 0.045f * i) / 0.5f), h = 1f - Mathf.Exp(-6f * k) * Mathf.Cos(k * 9f) * (1f - k);
                stems[i].localScale = Vector3.one * Mathf.Max(0.001f, h); stems[i].localRotation = Quaternion.Euler(0f, -120f * (1f - Mathf.Clamp01(h)), 4f * Mathf.Sin(t * 3f + i));
            }
            if (off < 1f) for (int i = 0; i < N; i++) quills[i].localScale = Vector3.one * (1.5f * off + 0.001f);
            Stand(0.2f, 0.4f, _to); he.Play("Volley", 0, 0.999f); Snail(1f, 0f, true);
            float jolt = 0.08f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 70f), e = Ez(0f, LANDS, s);
            roll = jolt * 14f;
            eye = marks[0] - _to * Mathf.Min(3.2f + 0.6f * girth - 0.2f * e, _far - 0.6f) + _side * (1.6f - 0.7f * e) + Vector3.up * (1.1f + jolt); look = marks[0] + Vector3.up * (1.0f * girth); fov = 60f;
        }

        // ------------------------------------------------------------------ a draught
        private void Hides(float s)
        {
            roll = 0f; _shake = 0f;
            briar.gameObject.SetActive(false); eyes.gameObject.SetActive(false); for (int i = 0; i < N; i++) quills[i].gameObject.SetActive(false);
            Snail(1f - Ez(2.55f, 2.9f, s), 0f, true);
            if (Cue(20, s > 0.30f)) Go(quiet, archer.position + Vector3.up, 1f);
            if (s < 1.15f) { Stand(0.2f, 0.4f, -ahead); he.Play("Oh", 0, s / 1.151f * 0.62f); }
            else if (s < 1.55f) { Stand(0.2f, 0.4f, Quaternion.AngleAxis(180f * (1f - Ez(1.15f, 1.42f, s)), Vector3.up) * ahead); he.Play("Oh", 0, 0.62f + 0.379f * (s - 1.15f) / 0.4f); }
            else if (s < 2.35f) { Stand(0.2f, 0.4f, Vector3.Slerp(ahead, _x, Ez(1.95f, 2.2f, s))); he.Play("Tuck", 0, (s - 1.55f) / 0.801f); }
            else
            {
                // Off he goes, over the edge of the green, and a bounce.
                float u = Mathf.Clamp01((s - 2.35f) / 0.80f), x = 0.2f + 3.2f * u * (0.45f + 0.55f * u), drop = x > 2.75f ? Mathf.Abs(Mathf.Sin((x - 2.75f) * 4.6f)) * 0.12f : 0f;
                archer.SetPositionAndRotation(R(x, Mathf.Lerp(Ground(x, 0.4f), 0f, Mathf.Clamp01((x - 2.55f) * 4f)) + drop, 0.4f), Quaternion.LookRotation(_x));
                he.Play("Roll", 0, Mathf.Repeat((x - 0.2f) / 2.9f, 1f));
                archer.gameObject.SetActive(u < 1f);
            }
            if (Cue(21, s > 2.32f)) { Go(rustle, archer.position, 0.9f); dust.transform.position = On(0.3f, 0.4f); dust.Emit(6); }
            if (Cue(22, s > 3.14f)) { leaves.transform.position = R(3.4f, 0.4f, 0.4f); leaves.Emit(18); Go(thud, R(3.4f, 0.4f, 0.4f), 0.5f); }
            if (s < 1.45f) { float e = Ez(0f, 1.45f, s); eye = R(0.75f - 0.4f * e, 1.05f, 3.0f); look = R(0.2f, 0.88f, 0.4f); fov = 42f; }
            else if (s < 3.02f) { float e = Ez(2.3f, 3.02f, s); eye = R(0.35f + 0.3f * e, 1.05f, 3.3f + 0.7f * e); look = R(0.2f + 2.2f * e, 0.85f - 0.3f * e, 0.4f); fov = 44f + 6f * e; }
            else { eye = R(-0.45f, 0.95f, 2.75f); look = R(-0.95f, 0.72f, 1.0f); fov = 42f; }
        }

        // A minion's: four of them, over there, and a small bush.
        private void Few()
        {
            if (Cue(0, true)) { Go(loose, home + Vector3.up, 0.7f); _from = home + Vector3.up * 1.1f; }
            float k = Mathf.Clamp01(t / tHit), after = t - tHit;
            for (int i = 0; i < 4; i++)
            {
                Vector3 a = _from, b = _to12[i]; float u = Mathf.Clamp01(k * (1.2f - 0.05f * i));
                Vector3 p = Vector3.Lerp(a, b, u) + Vector3.up * (1.2f * 4f * u * (1f - u)), q = Vector3.Lerp(a, b, u + 0.02f) + Vector3.up * (1.2f * 4f * (u + 0.02f) * (1f - u - 0.02f));
                quills[i].gameObject.SetActive(after < 0.4f); quills[i].SetPositionAndRotation(p, Quaternion.LookRotation(q - p)); quills[i].localScale = Vector3.one;
            }
            if (Cue(1, after >= 0f)) { Go(rain, marks[0], 0.7f); briar.gameObject.SetActive(true); bits.transform.position = marks[0] + Vector3.up; bits.Emit(6); }
            if (after >= 0f) { briar.SetPositionAndRotation(marks[0], Quaternion.LookRotation(_to)); briar.localScale = Vector3.one * (0.55f * Pop(after / 0.3f) * (1f - Ez(0.4f, 0.6f, after)) + 0.001f); for (int i = 0; i < 8; i++) { stems[i].localScale = Vector3.one; stems[i].localRotation = Quaternion.identity; } }
        }
    }
}
