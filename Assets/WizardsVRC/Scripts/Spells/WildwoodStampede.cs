using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Wildwood Stampede: a wood, coming through (Tools/blender/spells/wildwood_stampede.py, Editor/Spells/WildwoodStampedeBuilder.cs).
    ///   arrival   a field gate, a road sign with a running tree on it, and a wood. The oak opens its eyes. So does everybody
    ///   display   they pull their roots up. The oak paws the ground like a bull; a seedling in a pot gets out in front and does it too
    ///   attack    the gate goes; we're lying in the road; over the top of us
    ///   result    leaves, up to the knees. Then the seedling gets there, and does its bit
    ///   exit      the wood's where it was. It's whistling. The gate's held open for somebody
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class WildwoodStampede : UdonSharpBehaviour
    {
        public const int CARD = 146;
        public const float ARRIVES = 3.5f, ATTACKS = 2.7f, LANDS = 2.8f, GOES = 3.5f, QUICK = 0.95f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform field, gateL, gateR, latch, sign, heap, sprout;
        public Transform[] trees, eyes, prints;
        public Animator[] acts;
        public Animator pot;
        public ParticleSystem leaves, soil, dust, snorts, bits, stars, puffs;
        public AudioSource fx, air;
        public AudioClip wind, wakes, leans, roots, paws, snort, rattle, burst, run, over, crash, pots, tok, bonk, shut, whistle;

        private Vector3 _x, _to, _side;
        private float _far;
        private int _n, _hops;
        // where they grow, how big they are, how deep; and in the run, how far to the side of the first, and behind
        private float[] _sx = { 0f, -1.32f, 1.38f, -0.72f, 0.80f, -2.02f }, _sz = { -0.38f, -0.42f, -0.62f, -1.50f, -1.62f, -1.20f }, _big = { 1f, 0.92f, 1.02f, 1f, 0.92f, 0.80f }, _deep = { 0.56f, 0.52f, 0.52f, 0.86f, 0.86f, 0.52f };
        private float[] _wide = { 0.35f, -0.95f, 1.05f, -0.55f, 0.70f, -1.35f }, _late = { 0f, 0.75f, 0.95f, 1.75f, 2.0f, 2.35f };

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to);
            _n = 0; _hops = 0; roll = 0f;
            field.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); field.gameObject.SetActive(!small);
            for (int i = 0; i < 6; i++) { trees[i].gameObject.SetActive(!small); acts[i].speed = 0f; }
            sprout.gameObject.SetActive(!small); pot.speed = 0f; heap.gameObject.SetActive(false);
            for (int i = 0; i < prints.Length; i++) prints[i].gameObject.SetActive(false);
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t); }
        private void Tree(int i, string clip, float k, Vector3 at, Vector3 facing, float lean, float s) { trees[i].gameObject.SetActive(s > 0.02f); trees[i].SetPositionAndRotation(at, Quaternion.LookRotation(facing) * Quaternion.Euler(lean, 0f, 0f)); trees[i].localScale = Vector3.one * Mathf.Max(0.02f, _big[i] * s); acts[i].Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Looks(int i, float open) { eyes[i].localScale = new Vector3(1f, Mathf.Max(0.06f, open), 1f); }
        private Vector3 Spot(int i, float up) { return R(_sx[i], 0.07f - _deep[i] * _big[i] * (1f - up), _sz[i]); }
        private void Sprout(string clip, float k, Vector3 at, Vector3 facing, float s) { sprout.gameObject.SetActive(s > 0.02f); sprout.SetPositionAndRotation(at, Quaternion.LookRotation(facing)); sprout.localScale = Vector3.one * Mathf.Max(0.02f, s); pot.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Gates(float l, float r) { gateL.localRotation = Quaternion.Euler(0f, -l, 0f); gateR.localRotation = Quaternion.Euler(0f, r, 0f); }

        public void Play()
        {
            if (small) { Alone(); return; }
            field.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * Off());
            sign.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.45f) / 0.5f)), 1f); sign.localRotation = Quaternion.Euler(0f, 0f, 5f * Mathf.Exp(-3f * Mathf.Max(0f, t - 0.5f)) * Mathf.Sin(t * 22f));
            if (t < tShow) Arrives();
            else if (t < tHold) Uproots(t - tShow);
            else if (t < tGo) { for (int i = 0; i < 6; i++) { Tree(i, "Strain", Mathf.Repeat((t - tHold) / 2.2f + i * 0.17f, 1f), Spot(i, 1f), ahead, 0f, 1f); Looks(i, 1f); } Sprout("Puff", Mathf.Repeat((t - tHold) / 1.6f, 1f), R(0.42f, 0.075f, 0.60f), ahead, 1f); Shakes(); }
            else if (t < tHit) Runs(t - tGo);
            else if (t < tHit + LANDS) Tramples(t - tHit);
            else Whistles(t - tHit - LANDS);
        }

        private void Shakes() { float k = Mathf.Max(0f, Mathf.Sin(t * 5.3f)) * Mathf.Sin(t * 70f); Gates(1.6f * k, -1.4f * k); latch.localRotation = Quaternion.Euler(0f, 0f, 7f * k); }

        private void Arrives()
        {
            if (Cue(0, true)) { air.transform.position = R(0f, 1.5f, -0.5f); air.PlayOneShot(wind, 1f); Go(roots, home, 0.6f); }
            if (Cue(1, t > 1.55f)) Go(wakes, trees[0].position + Vector3.up, 1f);
            if (Cue(2, t > 2.75f)) Go(leans, home + Vector3.up, 1f);
            Gates(0f, 0f); latch.localRotation = Quaternion.identity;
            for (int i = 0; i < 6; i++)
            {
                float s = Up((t - 0.10f - 0.09f * i) / 0.7f), open = i == 0 ? Ez(1.55f, 1.75f, t) : Ez(2.05f + 0.09f * i, 2.13f + 0.09f * i, t);
                Tree(i, "Rooted", Mathf.Repeat(t / 3.2f + i * 0.21f, 1f), Spot(i, 0f), ahead, 9f * Ez(2.75f, 3.3f, t), s); Looks(i, open);
                if (s < 1f && s > 0.2f && Mathf.Repeat(t * 12f + i, 1f) < 0.2f) { soil.transform.position = R(_sx[i], 0.12f, _sz[i]); soil.Emit(1); }
            }
            Sprout("Rooted", Mathf.Repeat(t / 3.2f, 1f), R(0.60f, 0.075f, -0.15f), ahead, Up((t - 0.7f) / 0.4f));
            if (Mathf.Repeat(t * 3f, 1f) < 0.08f && t > 0.8f) { leaves.transform.position = R(Mathf.Sin(t * 5f), 2.4f, -0.4f); leaves.Emit(1); }
            if (t < 1.35f) { float e = Ez(0f, 1.35f, t); eye = R(-0.9f + 0.3f * e, 1.30f, 4.75f - 0.35f * e); look = R(-0.25f, 1.15f, 0f); fov = 62f; }
            else if (t < 2.05f) { eye = R(0.28f, 1.34f, 1.75f); look = R(0f, 0.72f, -0.15f); fov = 44f; }
            else { float e = Ez(2.05f, ARRIVES, t); eye = R(0f, 0.95f - 0.25f * e, 3.3f - 0.2f * e); look = R(0f, 0.95f, -0.5f); fov = 60f; }
        }

        private void Uproots(float s)
        {
            if (_n < 3) _n = 3;
            if (Cue(3, s > 0.08f)) Go(roots, home, 1f);
            if (Cue(4, s > 1.72f)) Go(paws, trees[0].position, 1f);
            if (Cue(5, s > 2.35f)) { Go(snort, trees[0].position + Vector3.up * 1.2f, 1f); }
            if (Cue(6, s > 3.22f)) Go(pots, sprout.position, 1f);
            if (Cue(7, s > 3.72f)) Go(paws, sprout.position, 0.6f);
            if (Cue(8, s > 4.45f)) Go(rattle, R(0f, 0.8f, 1.2f), 1f);
            if (Cue(9, s > 4.5f)) Go(snort, trees[1].position + Vector3.up, 0.9f);
            for (int i = 0; i < 6; i++)
            {
                float a = 0.08f + 0.06f * i, up = Ez(a, a + 0.95f, s); Vector3 at = Spot(i, up); Looks(i, 1f);
                if (up < 1f && up > 0f && Mathf.Repeat(t * 14f + i * 0.3f, 1f) < 0.4f) { soil.transform.position = R(_sx[i], 0.15f, _sz[i]); soil.Emit(2); }
                if (s < a + 1.7f) Tree(i, "Up", (s - a) / 1.7f, at, ahead, 9f * (1f - up), 1f);
                else if (i == 0 && s < 3.65f) Tree(0, "Paw", (s - 1.78f) / 1.9f, at, ahead, 0f, 1f);
                else Tree(i, "Strain", Mathf.Repeat((s - 5f) / 2.2f + i * 0.17f + 10f, 1f), at, ahead, 0f, 1f);
            }
            if (s > 1.95f && s < 3.0f && Mathf.Repeat((s - 1.97f) / 0.56f, 1f) < 0.45f) { soil.transform.position = R(-0.15f, 0.12f, 0.05f); soil.Emit(1); }
            if (s > 2.35f && s < 2.6f) { snorts.transform.SetPositionAndRotation(R(0f, 0.95f, 0.05f), Quaternion.LookRotation(ahead - Vector3.up * 0.4f)); snorts.Emit(1); }
            // Excuse me. Excuse me.
            if (s < 3.18f) Sprout("Rooted", Mathf.Repeat((t) / 3.2f, 1f), R(0.60f, 0.075f, -0.15f), ahead, 1f);
            else if (s < 3.62f) { float u = (s - 3.18f) / 0.44f; Sprout("Hop", Mathf.Repeat(u * 2f, 1f), Vector3.Lerp(R(0.60f, 0.075f, -0.15f), R(0.42f, 0.075f, 0.60f), u), ahead, 1f); }
            else { Sprout("Paw", (s - 3.62f) / 1.4f, R(0.42f, 0.075f, 0.60f), ahead, 1f); if (s < 4.4f && Mathf.Repeat(s * 5f, 1f) < 0.3f) { soil.transform.position = R(0.42f, 0.1f, 0.5f); soil.Emit(1); } }
            if (s > 4.35f) Shakes(); else Gates(0f, 0f);
            if (s < 1.72f) { float e = Ez(0f, 1.72f, s); eye = R(-0.85f + 0.4f * e, 0.45f + 0.15f * e, 3.9f - 0.3f * e); look = R(0f, 0.95f + 0.25f * e, 0f); fov = 64f; }
            else if (s < 3.1f) { eye = R(1.30f, 0.52f, 1.00f); look = R(-0.05f, 0.78f, -0.25f); fov = 64f; }
            else if (s < 4.35f) { float e = Ez(3.1f, 4.35f, s); eye = R(-0.78f + 0.08f * e, 0.40f, 1.02f); look = R(0.36f, 0.42f, 0.45f); fov = 56f; }
            else { eye = R(0.3f, 0.85f, 4.5f); look = R(0f, 1.15f, 0f); fov = 62f; }
        }

        private float Gone(float s) { float u = Mathf.Max(0f, (s - 0.22f) / (ATTACKS - 0.22f)), L = _far + 0.38f - 0.95f - 0.45f * girth; return u < 1f ? L * u * (0.38f + 0.62f * u) : L + 1.62f * L * (u - 1f); }

        // The i-th of them, when the first has gone so far. Round whoever's in the way.
        private void Herd(float s, float gone)
        {
            for (int i = 0; i < 6; i++)
            {
                float d = Mathf.Max(0f, gone - _late[i] * Ez(0f, 2.5f, gone)), join = Ez(0f, 2.2f, d), near = Ez(_far - 2.6f - (i == 0 ? -1.75f : 0f), _far - 0.5f - (i == 0 ? -0.9f : 0f), d), w = Mathf.Lerp(_wide[i] * 0.62f, Mathf.Sign(_wide[i]) * (0.75f * girth + 0.55f + 0.25f * Mathf.Abs(_wide[i])), near);
                Vector3 start = Spot(i, 1f), at = Vector3.Lerp(start + _to * d, home + _to * (d + _sz[0]) + _side * w, join); at.y = Mathf.Lerp(home.y + 0.07f, home.y, Ez(1.6f, 2.6f, d));
                float off = 1f - Ez(_far + 2.0f, _far + 3.6f, d), leap = Mathf.Max(0f, 1f - Mathf.Abs(d + _sz[i] - 2.15f) / 0.85f); at += Vector3.up * (0.62f * leap * (2f - leap));
                Tree(i, "Run", Mathf.Repeat(d / 1.45f + i * 0.31f, 1f), at, d > 0.05f ? _to : ahead, 4f - 9f * leap * (d + _sz[i] < 2.15f ? 1f : -0.6f), off); Looks(i, 1f);
                if (d > 0.1f && off > 0.05f && Mathf.Repeat(t * 11f + i * 0.37f, 1f) < 0.35f) { dust.transform.position = at + Vector3.up * 0.15f; dust.Emit(1); if (i % 2 == 0) { leaves.transform.position = at + Vector3.up * 2f; leaves.Emit(1); } }
            }
            for (int i = 0; i < prints.Length; i++) { float at = 2.9f + 1.35f * i; bool on = gone > at - 0.4f; prints[i].gameObject.SetActive(on); if (on) { prints[i].SetPositionAndRotation(home + _to * at + Vector3.up * 0.022f, Quaternion.LookRotation(_to) * Quaternion.Euler(0f, i % 2 * 180f, 0f)); prints[i].localScale = Vector3.one * 1.05f; } }
        }

        private void Runs(float s)
        {
            if (_n < 10) _n = 10;
            if (Cue(10, s > 0.20f)) { Go(burst, R(0f, 0.7f, 1.2f), 1f); bits.transform.position = R(0f, 0.75f, 1.25f); bits.Emit(26); dust.transform.position = R(0f, 0.3f, 1.2f); dust.Emit(8); }
            if (Cue(11, s > 0.30f)) { air.transform.position = home + _to * 2f; air.PlayOneShot(run, 1f); }
            if (Cue(12, s > 1.42f)) Go(over, home + _to * 2.2f, 1f);
            if (Cue(13, s > 1.75f)) Go(over, home + _to * 2.2f, 0.8f);
            float g = Mathf.Clamp01((s - 0.18f) / 0.22f), swing = 118f * (1f - Mathf.Exp(-4f * g) * Mathf.Cos(g * 6f) * (1f - g)); if (s > 0.18f) Gates(-swing, -swing); else Shakes();
            if (s < 0.22f) for (int i = 0; i < 6; i++) { Tree(i, "Strain", Mathf.Repeat(s + i * 0.17f, 1f), Spot(i, 1f), ahead, 6f * (s / 0.22f), 1f); Looks(i, 1f); } else Herd(s, Gone(s));
            // It's coming. It's not very fast.
            float u = Mathf.Clamp01((s - 0.5f) / (ATTACKS - 0.5f)); Sprout("Hop", Mathf.Repeat(u * 5f, 1f), Vector3.Lerp(R(0.42f, 0.075f, 0.60f), home + _to * 2.7f + _side * 0.3f, u), ahead, 1f);
            if (s < 0.62f) { eye = R(0.3f, 0.85f, 4.5f); look = R(0f, 1.05f, 0f); fov = 62f; }
            else if (s < 1.98f) { roll = 2f * Mathf.Sin(t * 41f); eye = home + _to * 2.75f + _side * 0.12f + Vector3.up * (0.16f + 0.02f * Mathf.Sin(t * 63f)); look = home + _to * 0.2f + Vector3.up * (0.85f + 0.9f * Ez(1.1f, 1.9f, s)); fov = 72f; }
            else Beside(0f, 0.03f * Mathf.Sin(t * 57f));
        }

        private void Beside(float e, float jolt) { roll = jolt * 16f; eye = marks[0] - _to * (2.35f + 0.55f * girth - 0.4f * e) + _side * (2.5f + 0.75f * girth) + Vector3.up * (0.95f + 0.2f * girth + jolt); look = marks[0] - _to * 0.55f + Vector3.up * (0.85f * girth + 0.15f); fov = 64f; }

        private void Tramples(float s)
        {
            if (Cue(14, true) || _n < 15) { _n = 15; Go(crash, marks[0] + Vector3.up, 1f); stars.transform.position = marks[0] + Vector3.up * girth; stars.Emit(14); leaves.transform.position = marks[0] + Vector3.up * girth; leaves.Emit(60); dust.transform.position = marks[0] + Vector3.up * 0.3f; dust.Emit(16); bits.transform.position = marks[0] + Vector3.up * girth; bits.Emit(18); }
            float gone = Gone(ATTACKS + s); if (s < 1.6f) Herd(s, gone); else for (int i = 0; i < 6; i++) trees[i].gameObject.SetActive(false);
            if (s < 0.9f && Mathf.Repeat(t * 15f, 1f) < 0.5f) { leaves.transform.position = marks[0] + Vector3.up * (1.6f * girth); leaves.Emit(2); }
            float off = 1f - Ez(LANDS - 0.3f, LANDS - 0.02f, s), h = Up((s - 0.12f) / 0.5f) * off; heap.gameObject.SetActive(h > 0.02f && s > 0.12f); heap.SetPositionAndRotation(marks[0], Quaternion.LookRotation(_to)); heap.localScale = new Vector3(0.62f + 0.40f * girth, (0.55f + 0.50f * girth) * Mathf.Max(0.02f, h), 0.62f + 0.40f * girth);
            for (int i = 0; i < prints.Length; i++) prints[i].localScale = Vector3.one * (1.05f * Mathf.Max(0.02f, off));
            // And here it is.
            Vector3 stop = marks[0] - _to * (0.62f * girth + 0.72f), from = home + _to * 2.7f + _side * 0.3f;
            if (s < 1.35f) { float u = s / 1.35f, hop = u * 4f; Sprout("Hop", Mathf.Repeat(hop, 1f), Vector3.Lerp(from, stop, u), _to, 1f); if ((int)hop > _hops) { _hops = (int)hop; Go(tok, sprout.position, 0.8f); puffs.transform.position = sprout.position + Vector3.up * 0.05f; puffs.Emit(2); } }
            else if (s < 1.72f) Sprout("Puff", (s - 1.35f) / 1.6f, stop, _to, 1f);
            else if (s < 2.62f) Sprout("Kick", (s - 1.72f) / 0.9f, stop, _to, off); else Sprout("Rooted", 0f, stop, _to, off);
            if (Cue(15, s > 2.10f)) { Vector3 p = stop + _to * 0.38f + Vector3.up * 0.30f; Go(bonk, p, 1f); stars.transform.position = p; stars.Emit(4); leaves.transform.position = p; leaves.Emit(4); }
            if (s < 1.05f) Beside(Ez(0f, 1.05f, s), 0.14f * Mathf.Exp(-3.5f * s) * Mathf.Sin(s * 64f));
            else { roll = 0f; float e = Ez(1.05f, LANDS, s); eye = stop - _to * (1.45f - 0.15f * e) + _side * (1.55f - 0.1f * e) + Vector3.up * 0.52f; look = stop + _to * (0.25f + 0.10f * girth) + Vector3.up * (0.38f + 0.12f * girth); fov = 54f; }
        }

        private void Whistles(float s)
        {
            roll = 0f; heap.gameObject.SetActive(false); for (int i = 0; i < prints.Length; i++) prints[i].gameObject.SetActive(false);
            if (Cue(16, s > 0.05f)) { air.transform.position = R(0f, 1.4f, -0.4f); air.PlayOneShot(whistle, 1f); }
            if (Cue(17, s > 0.72f)) Go(pots, R(0.6f, 0.2f, 1.8f), 0.9f);
            if (Cue(18, s > 1.72f)) Go(shut, R(0f, 0.7f, 1.2f), 1f);
            float peeps = Ez(2.32f, 2.40f, s) * (1f - Ez(2.80f, 2.92f, s));
            for (int i = 0; i < 6; i++) { Tree(i, "Rooted", Mathf.Repeat(t / 3.2f + i * 0.21f, 1f), Spot(i, 0f), ahead, i == 0 ? 5f * peeps : 0f, Off()); Looks(i, i == 0 ? peeps : 0f); }
            if (s < 1.5f && Mathf.Repeat(t * 4f, 1f) < 0.10f) { leaves.transform.position = R(1.2f * Mathf.Sin(t * 5f), 2.4f, -0.4f); leaves.Emit(1); }
            // One side's shut already. The other's being held.
            float held = 1f - Ez(1.95f, 2.40f, s); Gates(0f, -96f * held); latch.localRotation = Quaternion.Euler(0f, 0f, s > 2.40f ? 12f * Mathf.Exp(-6f * (s - 2.4f)) * Mathf.Sin((s - 2.4f) * 30f) : -20f);
            float u = Mathf.Clamp01((s - 0.70f) / 1.20f); Vector3 a = R(1.0f, 0.03f, 2.55f), b = R(0.34f, 0.08f, 1.25f), c = R(0.60f, 0.075f, 0.25f), p = u < 0.55f ? Vector3.Lerp(a, b, u / 0.55f) : Vector3.Lerp(b, c, (u - 0.55f) / 0.45f), d = u < 0.55f ? b - a : c - b;
            if (u < 1f) Sprout("Hop", Mathf.Repeat(u * 4f, 1f), p, d, Mathf.Clamp01(u * 12f)); else Sprout("Rooted", Mathf.Repeat(t / 3.2f, 1f), c, Vector3.Slerp(c - b, ahead + _x * 0.01f, Ez(1.9f, 2.15f, s)), Off());
            if (s < 2.22f) { float e = Ez(0f, 2.22f, s); eye = R(-0.35f, 1.05f, 4.6f - 0.2f * e); look = R(0f, 1.0f, 0f); fov = 60f; }
            else { eye = R(-0.30f, 1.36f, 2.05f); look = R(0.18f, 0.66f, -0.05f); fov = 48f; }
        }

        // A minion's: the seedling, by itself. It's been practising.
        private void Alone()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit; Vector3 stop = marks[0] - _to * (0.62f * girth + 0.72f);
            if (after < -0.40f) { float u = Mathf.Clamp01(t / (tHit - 0.40f)); Sprout("Hop", Mathf.Repeat(u * 3f, 1f), Vector3.Lerp(home, stop, u), _to, Mathf.Clamp01(t * 10f)); } else Sprout("Kick", (after + 0.40f) / 0.9f, stop, _to, 1f - Ez(0.42f, 0.58f, after));
            if (Cue(0, true)) Go(pots, home, 0.7f);
            if (Mathf.Repeat(k * 6f, 1f) < 0.2f && after < 0f) { puffs.transform.position = sprout.position; puffs.Emit(1); }
            if (Cue(1, after >= 0f)) { Go(bonk, marks[0], 0.8f); stars.transform.position = stop + _to * 0.38f + Vector3.up * 0.3f; stars.Emit(6); leaves.transform.position = stars.transform.position; leaves.Emit(8); }
        }
    }
}
