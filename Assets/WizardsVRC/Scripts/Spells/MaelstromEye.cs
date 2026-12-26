using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Maelstrom Eye: a drowned temple, and what lives at the bottom of the plughole (Tools/blender/spells/maelstrom_eye.py, Editor/Spells/MaelstromEyeBuilder.cs).
    ///   arrival   a bowl of sea, going round; six arms come up out of it, one after another
    ///   display   they put the temple back up, a column each; a light jumps to the top of every one; and in the middle of it all an eye opens
    ///   attack    it finds them. All six arms come down flat on the water, and under each of them there's a small one of these
    ///   result    everything that went down those comes up again, with lightning in it
    ///   exit      somebody's found the plug. The eye goes round, and round, and down. Two crabs are left on the floor. They dance
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class MaelstromEye : UdonSharpBehaviour
    {
        public const int CARD = 135;
        public const float ARRIVES = 3.4f, ATTACKS = 3.2f, LANDS = 2.0f, GOES = 4.6f, QUICK = 0.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform bowl, orb, socket, ball, pupil, lidA, lidB, plug;
        public Transform[] rings, arms, bends, columns, lights, gulfs, geysers, crabs, crabBits;      // (bends: nine to an arm; crabBits: claw, claw, eye, eye and six legs to a crab)
        public Renderer storm;
        public ParticleSystem spray, foam, arcs, sparks, mist, bubbles;
        public AudioSource water, fx;
        public AudioClip whirl, rise, set, open, arc, slap, suck, spouts, pulled, drain, tune;

        private const int ARMS = 6;
        private float[] _armAt = new float[] { 38f, -38f, 84f, -84f, 132f, -132f }, _colAt = new float[] { 61f, -61f, 107f, -107f, 157f, -157f };
        private Vector3 _x, _to, _mid, _gaze;
        private float _far, _flash, _turn;
        private Material _sky;
        private int _n;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private Vector3 Round(float deg, float r, float y) { return home + Quaternion.AngleAxis(deg, Vector3.up) * ahead * r + Vector3.up * y; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _mid = Vector3.zero;
            for (int i = 0; i < count; i++) _mid += marks[i] / count;
            _to = _mid - home; _to.y = 0f; _far = _to.magnitude; _to = _far > 0.5f ? _to / _far : ahead;
            if (_sky == null) _sky = storm.material;
            _n = 0; _flash = -9f; _turn = 0f; roll = 0f; _gaze = Vector3.up;
            bowl.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            orb.SetPositionAndRotation(home + Vector3.up * 0.32f, Quaternion.LookRotation(ahead));
            bowl.gameObject.SetActive(!small); orb.gameObject.SetActive(!small);
            storm.gameObject.SetActive(!small); storm.transform.position = home;
            for (int i = 0; i < ARMS; i++) { arms[i].gameObject.SetActive(!small); columns[i].gameObject.SetActive(false); lights[i].gameObject.SetActive(false); }
            for (int i = 0; i < 4; i++) { gulfs[i].gameObject.SetActive(false); geysers[i].gameObject.SetActive(false); }
            plug.gameObject.SetActive(false); crabs[0].gameObject.SetActive(false); crabs[1].gameObject.SetActive(false);
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        // An arm: how far up out of the water; how far it bends in to the middle (or out, under 0) at the foot, and at the tip; how much it winds; how far over to its left.
        private void Arm(int i, float up, float foot, float tip, float wind, float over)
        {
            arms[i].SetPositionAndRotation(Round(_armAt[i], 2.2f, Mathf.Lerp(-4.3f, 0.30f, up)), Quaternion.LookRotation(Quaternion.AngleAxis(_armAt[i], Vector3.up) * -ahead));
            for (int j = 0; j < 9; j++)
            {
                float k = j / 8f;
                bends[i * 9 + j].localRotation = Quaternion.Euler(Mathf.Lerp(foot, tip, k) + wind * Mathf.Sin(t * 2.3f - j * 0.75f + i * 1.7f) * (0.35f + k), 0f, over * (1f - 0.5f * k) + wind * 0.7f * Mathf.Sin(t * 1.7f - j * 0.6f + i * 2.3f));
            }
        }

        private void Lids(float wide) { lidA.localRotation = Quaternion.Euler(74f * wide, 0f, 0f); lidB.localRotation = Quaternion.Euler(-74f * wide, 0f, 0f); }

        // (its iris is on top of it, as it's made)
        private void Gaze(Vector3 at, float quick, float narrow)
        {
            Vector3 d = (at - orb.position).normalized;
            if (d.y < 0.42f) { d.y = 0f; d = d.normalized * 0.907f + Vector3.up * 0.42f; }
            _gaze = Vector3.Slerp(_gaze, d, Mathf.Clamp01(Time.deltaTime * quick)).normalized;
            ball.rotation = Quaternion.FromToRotation(Vector3.up, _gaze) * Quaternion.LookRotation(ahead);
            pupil.localScale = new Vector3(narrow, 1f, 0.75f + 0.25f * narrow);
        }

        private void Water(float full, float fast, float wide)
        {
            _turn += Time.deltaTime * fast;
            bowl.gameObject.SetActive(full > 0.01f);
            bowl.localScale = new Vector3(wide, Mathf.Max(0.01f, full), wide);
            rings[0].localRotation = Quaternion.Euler(0f, _turn * 26f, 0f); rings[1].localRotation = Quaternion.Euler(0f, _turn * 62f, 0f); rings[2].localRotation = Quaternion.Euler(0f, _turn * 118f, 0f);
        }

        public void Play()
        {
            if (small) { Puddle(); return; }
            float lit = Mathf.Max(0f, 1f - (t - _flash) / 0.2f), off = Ez(tHit + LANDS + 1.2f, tHit + LANDS + 2.6f, t);
            _sky.SetColor("_Color", lit > 0f ? new Color(0.70f, 0.90f, 1f, 0.55f * lit) : new Color(0.03f, 0.09f, 0.20f, 0.58f * Ez(0.1f, 1f, t) * (1f - off)));
            if (t < tShow) Arrives();
            else if (t < tHold) Builds(t - tShow);
            else if (t < tGo) { Water(1f, 1f, 1f); Lids(0.92f + 0.08f * Mathf.Sin(t * 2f) - Blink()); Gaze(R(1.5f * Mathf.Sin(t * 0.9f), 2f, 4f), 5f, 0.8f); for (int i = 0; i < ARMS; i++) { Arm(i, 1f, 2f, 9f, 6f, 0f); Column(i, 1f); } Alight(1f); }
            else if (t < tHit) Reaches(t - tGo);
            else if (t < tHit + LANDS) Bursts(t - tHit);
            else Drains(t - tHit - LANDS);
        }

        private float Blink() { float b = Mathf.Repeat(t, 2.7f); return b < 0.16f ? Mathf.Sin(b / 0.16f * Mathf.PI) * 0.9f : 0f; }

        private void Column(int i, float up)
        {
            columns[i].gameObject.SetActive(up > 0f);
            float over = 1f - Mathf.Clamp01(1f - Mathf.Exp(-4.5f * up) * Mathf.Cos(up * 9f) * (1f - up));
            columns[i].SetPositionAndRotation(Round(_colAt[i], 2.72f, Mathf.Lerp(-2.6f, 0.38f, Mathf.Clamp01(up * 2.2f))), Quaternion.AngleAxis(_colAt[i], Vector3.up) * Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, (i % 2 == 0 ? 44f : -44f) * over));
        }

        private void Alight(float on)
        {
            for (int i = 0; i < ARMS; i++)
            {
                lights[i].gameObject.SetActive(on > 0.02f);
                lights[i].SetPositionAndRotation(Round(_colAt[i], 2.72f, 2.90f + 0.04f * Mathf.Sin(t * 3f + i)), Quaternion.Euler(t * 310f + i * 50f, t * 230f, 0f));
                lights[i].localScale = Vector3.one * (on * (0.85f + 0.25f * Mathf.Sin(t * 37f + i * 2f)));
            }
            if (on > 0.5f && Mathf.Repeat(t * 9f, 1f) < 0.35f) Jump((int)(t * 23f) % ARMS);
        }

        // Lightning, from the top of one column to the next but one.
        private void Jump(int i)
        {
            Vector3 a = Round(_colAt[i], 2.72f, 2.9f), b = Round(_colAt[(i + 2) % ARMS], 2.72f, 2.9f);
            arcs.transform.SetPositionAndRotation(a, Quaternion.LookRotation(b - a)); arcs.Emit(2);
        }

        private void Arrives()
        {
            if (Cue(0, true)) { water.transform.position = home + Vector3.up; water.PlayOneShot(whirl, 1f); Go(rise, home, 1f); }
            Water(Ez(0f, 1.0f, t), Mathf.Lerp(3f, 1f, Ez(0f, 1.6f, t)), 0.45f + 0.55f * Ez(0f, 0.8f, t));
            orb.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0.5f, 1.2f, t)); Lids(0f); Gaze(home + Vector3.up * 9f, 9f, 0.3f);
            for (int i = 0; i < ARMS; i++)
            {
                float u = Ez(1.05f + 0.24f * i, 1.85f + 0.24f * i, t);
                Arm(i, u, -4f + 6f * u, 26f - 17f * u, 9f, 0f);
                if (Cue(1 + i, t > 1.12f + 0.24f * i)) { Go(rise, Round(_armAt[i], 2.2f, 0.8f), 0.8f); spray.transform.position = Round(_armAt[i], 2.2f, 0.7f); spray.Emit(18); }
            }
            if (Mathf.Repeat(t * 9f, 1f) < 0.4f) { foam.transform.position = Round(t * 211f, 3.2f, 0.8f); foam.Emit(1); }
            if (t < 1.35f) { float e = Ez(0f, 1.35f, t); eye = R(1.4f - 0.8f * e, 4.6f - 0.4f * e, 4.9f - 0.3f * e); look = R(0f, 0.35f, 0f); fov = 64f; }
            else { float e = Ez(1.35f, ARRIVES, t); eye = R(-0.9f + 1.1f * e, 1.55f + 0.35f * e, 5.2f); look = R(0f, 1.75f, 0f); fov = 70f; }
        }

        private void Builds(float s)
        {
            Water(1f, 1f, 1f); orb.localScale = Vector3.one;
            for (int i = 0; i < ARMS; i++)
            {
                float from = 0.10f + 0.32f * i, u = Mathf.Clamp01((s - from) / 0.62f), press = Mathf.Sin(Mathf.Clamp01((s - from - 0.05f) / 0.75f) * Mathf.PI);
                Arm(i, 1f, 2f - 7f * press, 9f - 3f * press, 6f, (i % 2 == 0 ? -9f : 9f) * press);
                Column(i, u);
                if (Cue(7 + i, s > from + 0.30f)) { Go(set, Round(_colAt[i], 2.7f, 1f), 1f); spray.transform.position = Round(_colAt[i], 2.72f, 0.9f); spray.Emit(16); }
            }
            float lights_ = Ez(2.15f, 2.35f, s); Alight(lights_);
            if (Cue(13, s > 2.15f)) { Go(arc, home + Vector3.up * 3f, 1f); _flash = t; for (int i = 0; i < ARMS; i++) Jump(i); }
            if (Cue(14, s > 2.55f)) Go(open, orb.position, 1f);
            float wide = Ez(2.6f, 3.05f, s) * 0.55f + 0.42f * Ez(3.2f, 3.35f, s);
            Lids(wide - (s > 3.7f ? Blink() * 0.6f : 0f));
            Gaze(s < 3.75f ? eye : s < 4.2f ? R(-4f, 1.5f, 1f) : s < 4.55f ? R(4f, 1.5f, 1f) : eye, s < 3.75f ? 7f : 13f, s < 3.15f ? 1.6f : Mathf.Lerp(1.6f, 0.45f, Ez(3.15f, 3.3f, s)));
            if (s > 2.2f && Cue(15, s > 4.0f)) Go(arc, home + Vector3.up * 3f, 0.8f);
            if (s < 2.25f) { float e = Ez(0f, 2.25f, s); eye = R(-1.9f + 2.4f * e, 2.35f, 4.9f); look = R(0f, 1.45f, -0.1f); fov = 68f; }
            else if (s < 3.7f) { float e = Ez(2.25f, 3.7f, s); eye = R(0f, 3.75f - 0.75f * e, 2.7f - 0.5f * e); look = R(0f, 0.75f, 0f); fov = 56f - 6f * e; }
            else { float e = Ez(3.7f, 5f, s); eye = R(1.5f - 0.7f * e, 2.5f, 4.9f); look = R(0f, 1.35f, 0f); fov = 68f; }
        }

        private void Reaches(float s)
        {
            if (_n < 16) _n = 16;
            // Up; and down flat on the water, all together.
            float up = Ez(0.45f, 1.05f, s), down = Ez(1.12f, 1.30f, s), back = Ez(1.8f, 2.4f, s);
            Water(1f - 0.12f * down * (1f - back), 1f + 1.6f * down, 1f + 0.03f * down);
            Lids(1f); Gaze(_mid + Vector3.up, 10f, Mathf.Lerp(0.8f, 0.30f, Ez(0.2f, 0.4f, s)));
            for (int i = 0; i < ARMS; i++) { Arm(i, 1f, Mathf.Lerp(Mathf.Lerp(2f, 5f, up), -17f, down) + 19f * back, Mathf.Lerp(Mathf.Lerp(9f, -7f, up), 4f, down) + 5f * back, 6f * (1f - down), 0f); Column(i, 1f); }
            Alight(1f);
            if (Cue(16, s > 1.27f))
            {
                Go(slap, home + Vector3.up, 1f); _flash = t;
                for (int i = 0; i < ARMS; i++) { spray.transform.position = Round(_armAt[i], 3.2f, 0.8f); spray.Emit(26); }
            }
            if (Cue(17, s > 1.55f)) { water.transform.position = _mid; water.PlayOneShot(suck, 1f); }
            for (int i = 0; i < 4 && i < count; i++)
            {
                float k = Ez(1.55f + 0.12f * i, 2.35f + 0.12f * i, s);
                gulfs[i].gameObject.SetActive(k > 0f);
                gulfs[i].SetPositionAndRotation(marks[i] + Vector3.up * 0.02f, Quaternion.Euler(0f, 60f * t + 330f * s * s, 0f)); gulfs[i].localScale = new Vector3(1f, 1.3f, 1f) * (k * (0.80f + 0.30f * girth) * (1f + 0.04f * Mathf.Sin(t * 21f)));
                if (k > 0.2f && Mathf.Repeat(t * 15f + i * 0.4f, 1f) < 0.4f) { float a = t * 13f + i; foam.transform.position = marks[i] + new Vector3(Mathf.Sin(a), 0.15f, Mathf.Cos(a)) * (0.9f * k); foam.Emit(1); }
            }
            roll = s > 1.27f && s < 1.7f ? 2f * Mathf.Exp(-7f * (s - 1.27f)) * Mathf.Sin(s * 70f) : 0f;
            if (s < 0.62f) { float e = Ez(0f, 0.62f, s); eye = home + _to * (2.7f - 0.35f * e) + Vector3.up * (2.35f - 0.2f * e); look = home + Vector3.up * 0.75f; fov = 50f; }
            else if (s < 1.62f) { eye = R(-2.6f, 2.6f, 4.5f); look = R(0f, 1.45f, 0f); fov = 72f; }
            else { float e = Ez(1.62f, ATTACKS, s); eye = home + _to * (1.5f + 0.5f * e) + Vector3.up * (3.9f - 0.2f * e); look = _mid + Vector3.up * (0.5f + 0.4f * e); fov = 66f; }
        }

        private void Bursts(float s)
        {
            if (Cue(18, true))
            {
                water.transform.position = _mid; water.PlayOneShot(spouts, 1f); _flash = t;
                for (int i = 0; i < 4 && i < count; i++) { spray.transform.position = marks[i] + Vector3.up * 0.4f; spray.Emit(44); sparks.transform.position = marks[i] + Vector3.up * 1.2f; sparks.Emit(22); }
            }
            Water(1f, 1f, 1f); Lids(1f); Gaze(_mid + Vector3.up, 10f, 0.4f);
            for (int i = 0; i < ARMS; i++) { Arm(i, 1f, 2f, 9f, 7f, 0f); Column(i, 1f); }
            Alight(1f);
            float up = Ez(0f, 0.13f, s) + 0.06f * Mathf.Sin(s * 30f) * Mathf.Exp(-3f * s), thin = 1f - Ez(1.05f, 1.75f, s);
            for (int i = 0; i < 4 && i < count; i++)
            {
                bool on = thin > 0.02f;
                geysers[i].gameObject.SetActive(on); gulfs[i].gameObject.SetActive(on);
                float w = (0.80f + 0.28f * girth) * (0.15f + 0.85f * thin);
                geysers[i].SetPositionAndRotation(marks[i], Quaternion.Euler(0f, -520f * t + i * 70f, 0f)); geysers[i].localScale = new Vector3(w, up * (0.9f + 0.1f * Mathf.Sin(t * 13f + i)) * (0.35f + 0.65f * thin), w);
                gulfs[i].rotation = Quaternion.Euler(0f, 500f * t, 0f); gulfs[i].localScale = new Vector3(1f, 1.3f, 1f) * (thin * (0.80f + 0.30f * girth));
                if (thin > 0.3f && Mathf.Repeat(t * 13f + i * 0.31f, 1f) < 0.35f) { sparks.transform.position = marks[i] + Vector3.up * (0.5f + 3f * Mathf.Repeat(t * 7f, 1f)); sparks.Emit(1); mist.transform.position = marks[i] + Vector3.up * 0.3f; mist.Emit(1); }
            }
            float jolt = 0.15f * Mathf.Exp(-3.5f * s) * Mathf.Sin(s * 64f), e = Ez(0f, LANDS, s);
            roll = jolt * 15f;
            eye = home + _to * (1.3f + 0.4f * e) + Vector3.Cross(Vector3.up, _to) * (0.8f - 0.6f * e) + Vector3.up * (3.6f + jolt); look = _mid + Vector3.up * (1.75f - 0.2f * e); fov = 72f;
        }

        // ------------------------------------------------------------------ the plug
        private void Drains(float s)
        {
            roll = 0f;
            for (int i = 0; i < 4; i++) { gulfs[i].gameObject.SetActive(false); geysers[i].gameObject.SetActive(false); }
            float down = Ez(1.15f, 2.55f, s), feel = Ez(0f, 0.55f, s), pull = Ez(0.85f, 1.1f, s);
            if (Cue(19, s > 0.88f)) { Go(pulled, home + Vector3.up * 0.6f, 1f); spray.transform.position = R(0.7f, 0.5f, 0.7f); spray.Emit(24); }
            if (Cue(20, s > 1.1f)) { water.Stop(); water.transform.position = home; water.PlayOneShot(drain, 1f); }
            Water(1f - 0.97f * Ez(1.3f, 2.6f, s), 1f + 5f * down, 1f - 0.86f * down);
            if (s > 2.62f) bowl.gameObject.SetActive(false);
            // It has a look at what's going on. It isn't pleased. Round it goes, and round.
            float whirl_ = s * s * 260f, r = 0.75f * Mathf.Sin(Mathf.Clamp01(down * 1.05f) * Mathf.PI);
            orb.gameObject.SetActive(s < 2.5f);
            orb.SetPositionAndRotation(Round(whirl_, r, 0.32f - 0.30f * down), Quaternion.LookRotation(ahead) * Quaternion.Euler(18f * r * Mathf.Sin(s * 20f), whirl_ * (s > 1.15f ? 1f : 0f), 14f * r));
            orb.localScale = Vector3.one * Mathf.Max(0.01f, 1f - 0.96f * Ez(1.5f, 2.5f, s)); Lids(1f);
            Gaze(plug.gameObject.activeSelf ? plug.position : eye, 11f, s < 0.6f ? 0.6f : 0.28f);
            for (int i = 0; i < ARMS; i++)
            {
                float gone = 1f - Ez(1.35f + 0.13f * i, 2.1f + 0.13f * i, s);
                if (i == 0) Arm(0, gone, Mathf.Lerp(2f, 7f, feel) - 13f * pull, Mathf.Lerp(9f, 21f, feel) - 16f * pull, 3f, 0f);
                else Arm(i, gone, 2f - 5f * (1f - gone), 9f + 12f * (1f - gone), 7f, 0f);
                columns[i].gameObject.SetActive(gone > 0f && s < 2.5f);
                float f = Ez(1.3f + 0.15f * i, 2.1f + 0.15f * i, s);
                columns[i].SetPositionAndRotation(Round(_colAt[i], 2.72f - 0.7f * f, Mathf.Lerp(0.38f, -3.0f, f * f)), Quaternion.AngleAxis(_colAt[i], Vector3.up) * Quaternion.LookRotation(ahead) * Quaternion.Euler(-34f * f, 0f, (i % 2 == 0 ? 24f : -24f) * f));
            }
            Alight(1f - Ez(1.1f, 1.25f, s));
            plug.gameObject.SetActive(s > 0.86f && s < 2.3f);
            Transform tip = bends[8]; plug.SetPositionAndRotation(tip.position + tip.up * 0.10f - Vector3.up * 1.38f, Quaternion.Euler(9f * Mathf.Sin(t * 6f), 30f, 9f * Mathf.Sin(t * 5f)));
            if (s > 1.2f && s < 2.6f) { bubbles.transform.position = Round(t * 500f, 0.7f * (1f - down), 0.4f); bubbles.Emit(1); }
            Crabs(s - 2.55f);
            if (s < 1.12f) { float e = Ez(0f, 1.12f, s); eye = R(-0.5f, 3.3f - 0.2f * e, 3.9f - 0.2f * e); look = R(0.15f, 0.9f, 0.2f); fov = 60f; }
            else if (s < 2.55f) { float e = Ez(1.12f, 2.55f, s); eye = R(-0.3f + 0.3f * e, 3.9f - 0.5f * e, 3.6f - 0.8f * e); look = R(0f, 0.45f - 0.3f * e, 0f); fov = 62f - 8f * e; }
            else { float e = Ez(2.55f, GOES, s); eye = R(0f, 0.42f, 2.75f - 0.15f * e); look = R(0f, 0.30f, 0.4f); fov = 46f; }
        }

        // They drop the last foot; look at each other; and there's only one thing for it.
        private void Crabs(float s)
        {
            bool on = s > 0f;
            crabs[0].gameObject.SetActive(on); crabs[1].gameObject.SetActive(on);
            if (!on) return;
            if (Cue(21, s > 0.40f)) { fx.Stop(); Go(tune, home, 1f); }
            float beat = (s - 0.40f) / 0.25f, dancing = Ez(0.38f, 0.45f, s) * (1f - Ez(1.55f, 1.62f, s)), off = Mathf.Clamp01((s - 1.62f) / 0.42f);
            for (int i = 0; i < 2; i++)
            {
                float way = i == 0 ? -1f : 1f, land = Mathf.Clamp01(s / 0.22f), hop = Mathf.Abs(Mathf.Sin(beat * Mathf.PI)) * dancing;
                float side = way * (0.50f + 1.9f * off * off) + 0.13f * dancing * Mathf.Sin(beat * Mathf.PI * 0.5f), turn = (s < 0.42f && s > 0.2f ? -way * 46f * Ez(0.2f, 0.26f, s) : 0f);
                crabs[i].SetPositionAndRotation(R(side, 0.02f + 0.35f * (1f - land * land) + 0.05f * hop, 0.45f), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, turn, 11f * dancing * Mathf.Sin(beat * Mathf.PI)));
                crabs[i].localScale = new Vector3(1f + 0.06f * hop, 1f - 0.10f * hop, 1f) * (1f - Ez(0.75f, 1f, off));
                int b = i * 10;
                // (one, two; one, two)
                float up = dancing * (Mathf.Repeat(beat, 2f) < 1f ? 1f : -1f);
                crabBits[b].localRotation = Quaternion.Euler(0f, 0f, 16f + 26f * up - 16f * Mathf.Abs(up)); crabBits[b + 1].localRotation = Quaternion.Euler(0f, 0f, -16f + 26f * up + 16f * Mathf.Abs(up));
                crabBits[b + 2].localRotation = Quaternion.Euler(0f, 0f, 14f * Mathf.Sin(t * 9f)); crabBits[b + 3].localRotation = Quaternion.Euler(0f, 0f, 14f * Mathf.Sin(t * 9f + 1f));
                for (int k = 0; k < 6; k++) crabBits[b + 4 + k].localRotation = Quaternion.Euler(0f, (16f * dancing + 40f * Mathf.Sin(off * Mathf.PI)) * Mathf.Sin(beat * Mathf.PI * (off > 0f ? 5f : 2f) + k * 1.9f), (off > 0f ? 18f : 9f * dancing) * Mathf.Sin(beat * Mathf.PI * (off > 0f ? 5f : 2f) + k * 2.6f));
            }
        }

        // A minion's: a small one of what it does, under each.
        private void Puddle()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit, thin = 1f - Mathf.Clamp01(after / 0.45f);
            if (Cue(0, true)) { water.transform.position = _mid; water.PlayOneShot(suck, 0.6f); }
            for (int i = 0; i < 4 && i < count; i++)
            {
                gulfs[i].gameObject.SetActive(thin > 0.02f); gulfs[i].SetPositionAndRotation(marks[i] + Vector3.up * 0.02f, Quaternion.Euler(0f, 400f * t, 0f)); gulfs[i].localScale = Vector3.one * (0.6f * Ez(0f, 0.6f, k) * thin + 0.01f);
                geysers[i].gameObject.SetActive(after > 0f && thin > 0.02f); geysers[i].SetPositionAndRotation(marks[i], Quaternion.Euler(0f, -600f * t, 0f)); geysers[i].localScale = new Vector3(0.45f * thin + 0.02f, 0.5f * Ez(0f, 0.1f, after) + 0.01f, 0.45f * thin + 0.02f);
            }
            if (Cue(1, after >= 0f)) { water.PlayOneShot(rise, 1f); for (int i = 0; i < count; i++) { spray.transform.position = marks[i] + Vector3.up * 0.3f; spray.Emit(16); sparks.transform.position = marks[i] + Vector3.up; sparks.Emit(6); } }
        }
    }
}
