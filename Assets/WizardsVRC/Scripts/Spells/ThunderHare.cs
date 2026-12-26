using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Thunder Hare: the return match (Tools/blender/spells/thunder_hare.py, Editor/Spells/ThunderHareBuilder.cs).
    ///   arrival   a hill comes up with a course chalked across it; a tortoise walks to the line; the tree is struck, and the hare gets off the lightning
    ///   display   he touches his toes; they're off: seven laps to the tortoise's one yard; he stops short of the tape, looks at his wrist, and yawns
    ///   attack    there's time for an errand: a zigzag burnt into the floor, a corner at a time, and both feet
    ///   result    and then the lightning, which couldn't keep up
    ///   exit      behind his back the tape goes. He can't believe it. He goes home, head first
    /// The tortoise is never in any hurry: he's worked out where he has to be, and when, from how long the whole of it takes.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class ThunderHare : UdonSharpBehaviour
    {
        public const int CARD = 125;
        public const float ARRIVES = 2.6f, ATTACKS = 2.3f, LANDS = 1.3f, GOES = 3.0f, QUICK = 0.6f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform hill, knoll, fence, tree, halfL, halfR, burrow, finish, tapeL, tapeR, hare, tortoise, bolt;
        public Transform[] streaks;
        public Animator he, him;
        public Renderer sky;
        public ParticleSystem dust, turf, sparks, blast, smoke, paper;
        public AudioSource fx, crowd;
        public AudioClip struck, thunder, split, zip, screech, laps, gun, yawn, kick, bell, cheer, gasp, down, tick;

        private const float SET = 0.62f, KICKS = 1.80f;
        private const float OFF = 1.95f, LAP = 0.2f, STOPS = 3.42f;     // (seconds into the display: the gun, one time round, and pulling up)
        private Vector3 _x, _to, _side, _hit;
        private Vector3[] _turn = new Vector3[7];
        private float _far, _tape, _flash;
        private Material _dark;
        private int _n, _leg;

        private float Ground(float x, float z)
        {
            float r = Mathf.Sqrt(x * x + z * z * 1.18f);
            return r < 1.2f ? Mathf.Lerp(0.20f, 0.17f, r / 1.2f) : r < 2.2f ? Mathf.Lerp(0.17f, 0.09f, r - 1.2f) : Mathf.Lerp(0.09f, 0f, (r - 2.2f) / 0.7f);
        }
        private Vector3 On(float x, float z) { return home + _x * x + ahead * z + Vector3.up * Ground(x, z); }
        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 11f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= _far;
            _side = Vector3.Cross(Vector3.up, _to);
            _hit = marks[0] + Vector3.up * (1.25f * girth);
            if (_dark == null) _dark = sky.material;
            _n = 0; _leg = 0; _flash = -9f; roll = 0f;
            _tape = tHit + LANDS + 0.42f;
            hill.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            hill.gameObject.SetActive(!small);
            tortoise.gameObject.SetActive(!small);
            hare.gameObject.SetActive(false);
            hare.localScale = Vector3.one;
            sky.gameObject.SetActive(!small); sky.transform.position = home;
            bolt.gameObject.SetActive(false);
            for (int i = 0; i < streaks.Length; i++) streaks[i].gameObject.SetActive(false);
            tapeL.localRotation = Quaternion.identity; tapeR.localRotation = Quaternion.identity;
            // Where he turns on his way to them: wide, and less wide, and there.
            for (int i = 0; i < 7; i++)
            {
                float u = i / 6f, wide = i == 0 || i == 6 ? 0f : (i % 2 == 1 ? 1.55f : -1.55f) * (1f - 0.55f * u);
                _turn[i] = Vector3.Lerp(On(1.15f, 0.5f), marks[0] - _to * (1.5f * girth), u) + _side * wide;
                if (i > 1) _turn[i] += Vector3.up * (home.y + 0.03f - _turn[i].y);
            }
            he.speed = 0f; him.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        public void Play()
        {
            if (small) { Dart(); return; }
            Hill();
            Plods();
            for (int i = 0; i < streaks.Length; i++) if (t < tShow + OFF || t > tShow + STOPS && t < tGo) streaks[i].gameObject.SetActive(false);
            if (t < tShow) Arrives();
            else if (t < tHold) Races(t - tShow);
            else if (t < tGo) { Stand(1.15f, 0.5f, 24f); he.Play("Wait", 0, ((t - tHold) / 2.2f) % 1f); }
            else if (t < tHit) Errand(t - tGo);
            else if (t < tHit + LANDS) Late(t - tHit);
            else Beaten(t - tHit - LANDS);
        }

        private void Stand(float x, float z, float turn) { hare.SetPositionAndRotation(On(x, z), Quaternion.LookRotation(Quaternion.AngleAxis(turn, Vector3.up) * ahead)); }

        private void Hill()
        {
            float off = Ez(tEnd - 0.34f, tEnd - 0.02f, t), g = Ez(0f, 0.45f, t) * (1f - off);
            hill.localScale = new Vector3(Mathf.Max(0.01f, g), Mathf.Max(0.01f, g), Mathf.Max(0.01f, g));
            fence.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.35f) / 0.5f)), 1f);
            finish.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.45f) / 0.5f)), 1f);
            burrow.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.5f) / 0.5f));
            tree.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.3f) / 0.6f));
            // One tree till it's struck; then two, still shaking.
            float s = t - 1.0f, open = s < 0f ? 0f : 1f - Mathf.Exp(-6f * s) * Mathf.Cos(s * 13f);
            halfL.localRotation = Quaternion.Euler(0f, 0f, -15f * (1f - open)); halfR.localRotation = Quaternion.Euler(0f, 0f, 15f * (1f - open));
            float storm = 0.42f * Ez(0.5f, 0.95f, t) * (1f - Ez(1.6f, 2.4f, t)) + 0.56f * Ez(tGo, tGo + 0.5f, t) * (1f - Ez(tHit + 0.7f, tHit + LANDS, t)), lit = Mathf.Max(0f, 1f - (t - _flash) / 0.16f);
            _dark.SetColor("_Color", lit > 0f ? new Color(0.92f, 0.90f, 1f, 0.62f * lit) : new Color(0.10f, 0.07f, 0.22f, storm));
        }

        // Where the tortoise has got to. (His legs go by how far he's gone, not by the clock.)
        private void Plods()
        {
            float x = Mathf.Lerp(-2.35f, -1.62f, Ez(0.3f, 1.9f, t)) + (1.32f + 1.62f) * Mathf.Clamp01((t - tShow - OFF) / (_tape - tShow - OFF)) + 0.30f * Ez(_tape, _tape + 0.5f, t);
            float off = 1f - Ez(tEnd - 0.40f, tEnd - 0.06f, t);
            tortoise.SetPositionAndRotation(On(x, 1.0f), Quaternion.LookRotation(_x));
            tortoise.localScale = Vector3.one * Mathf.Max(0.01f, off * Ez(0.05f, 0.4f, t));
            if (t < _tape + 0.1f) him.Play("Plod", 0, Mathf.Repeat(x / 0.36f, 1f));
            else him.Play("Won", 0, Mathf.Min(0.999f, (t - _tape - 0.1f) / 2.2f));
        }

        private void Strike(Vector3 at, float tall, float half)
        {
            bolt.SetPositionAndRotation(at, Quaternion.Euler(0f, Mathf.Repeat(t * 977f, 360f), 0f));
            bolt.localScale = new Vector3(half, tall, half);
            bolt.gameObject.SetActive(true);
            _flash = t;
        }

        private void Fades(float since)
        {
            // (it flickers, twice, and it's gone)
            bolt.gameObject.SetActive(since < 0.10f || since > 0.15f && since < 0.24f || since > 0.28f && since < 0.33f);
        }

        private void Arrives()
        {
            if (Cue(0, true)) { dust.transform.position = home; dust.Emit(16); Go(split, home, 0.6f); }
            if (Cue(1, t > 1.0f)) { Go(struck, On(-1.35f, -1.15f), 1f); Strike(On(-1.35f, -1.15f) + Vector3.up * 0.9f, 1f, 1f); blast.transform.position = On(-1.35f, -1.15f) + Vector3.up * 1.3f; blast.Emit(30); smoke.transform.position = blast.transform.position; smoke.Emit(14); }
            if (t > 1.0f) Fades(t - 1.0f);
            if (Cue(2, t > 1.18f)) { Go(split, On(-1.35f, -1.15f), 1f); hare.gameObject.SetActive(true); Go(screech, On(-1.7f, 0.5f), 0.9f); }
            if (t > 1.18f)
            {
                // Off the lightning, down the trunk, and along to the line on his heels.
                float u = Mathf.Clamp01((t - 1.18f) / 0.42f), k = 1f - (1f - u) * (1f - u);
                Vector3 a = On(-1.35f, -0.75f), b = On(-1.70f, 0.5f);
                hare.SetPositionAndRotation(Vector3.Lerp(a, b, k), Quaternion.LookRotation(Quaternion.AngleAxis(Mathf.Lerp(-10f, 34f, Ez(1.5f, 1.9f, t)), Vector3.up) * ahead));
                he.Play("Skid", 0, Mathf.Clamp01((t - 1.18f) / 0.8f) * 0.999f);
                if (u < 1f) { turf.transform.position = hare.position + ahead * 0.3f; turf.Emit(1); sparks.transform.position = hare.position + Vector3.up * 0.1f; sparks.Emit(1); }
            }
            if (t < 0.92f) { float e = Ez(0f, 0.92f, t); eye = R(-0.35f - 0.25f * e, 0.55f, 3.1f - 0.5f * e); look = R(-1.55f, 0.55f + 0.1f * e, 0.6f); fov = 48f; }
            else if (t < 1.5f) { eye = R(0.9f, 1.15f, 4.4f); look = R(-0.75f, 1.75f, -0.4f); fov = 66f; }
            else { float e = Ez(1.5f, 2.6f, t); eye = R(-0.75f + 0.1f * e, 1.0f, 3.5f - 0.2f * e); look = R(-1.62f, 1.05f, 0.7f); fov = 52f; }
        }

        private Vector3 Round(float lap) { float a = lap * Mathf.PI * 2f; return On(-2.25f * Mathf.Cos(a), -0.72f + 1.25f * Mathf.Sin(a)); }

        private void Races(float s)
        {
            if (s < OFF)
            {
                Stand(-1.70f, 0.5f, Mathf.Lerp(34f, 90f, Ez(1.0f, 1.25f, s)));
                if (s < 1.12f) he.Play("Limber", 0, s / 1.121f); else he.Play("Ready", 0, Mathf.Min(0.999f, (s - 1.12f) / (OFF - 1.12f)));
                if (Cue(3, s > 1.25f)) Go(tick, tortoise.position, 0.6f);
                if (s < 1.10f) { eye = R(-0.65f, 1.0f, 3.3f); look = R(-1.62f, 1.05f, 0.7f); fov = 52f; }
                else { float e = Ez(1.1f, OFF, s); eye = R(-0.15f + 0.2f * e, 0.75f, 1.55f - 0.15f * e); look = R(-1.55f, 0.72f, 0.66f); fov = 54f; }
                return;
            }
            float r = s - OFF, laps_ = (STOPS - OFF) / LAP;
            if (Cue(3, true)) Go(tick, tortoise.position, 0.6f);
            if (Cue(4, true)) { Go(gun, On(-1.7f, 0.9f), 1f); crowd.transform.position = home; crowd.PlayOneShot(laps, 1f); dust.transform.position = On(-1.9f, 0.5f); dust.Emit(9); }
            if (s < STOPS)
            {
                float lap = Mathf.Repeat(r / LAP, 1f);
                Vector3 p = Round(lap), n = Round(lap + 0.02f) - p;
                hare.SetPositionAndRotation(p, Quaternion.LookRotation(n));
                he.Play("Run", 0, Mathf.Repeat(r / 0.18f, 1f));
                for (int i = 0; i < streaks.Length; i++)
                {
                    float back = lap - 0.055f - 0.105f * i;
                    bool on = r / LAP - 0.055f - 0.105f * i > 0f;
                    streaks[i].gameObject.SetActive(on);
                    if (!on) continue;
                    Vector3 q = Round(back), d = q - Round(back - 0.10f);
                    streaks[i].SetPositionAndRotation(q + Vector3.up * (0.25f + 0.06f * Mathf.Sin(t * 70f + i * 2f)), Quaternion.LookRotation(-d));
                    streaks[i].localScale = new Vector3(0.8f, 0.9f, d.magnitude * 1.1f);
                }
                sparks.transform.position = p + Vector3.up * 0.4f; sparks.Emit(1);
                if (Mathf.Repeat(r * 30f, 2f) < 1f) { turf.transform.position = p; turf.Emit(1); }
                // Down beside the tortoise, who doesn't look round.
                float e = Ez(0f, STOPS - OFF, r);
                eye = R(-0.05f + 0.55f * e, 0.50f, 3.0f - 0.2f * e); look = R(-0.75f + 0.45f * e, 0.66f, 0.3f); fov = 62f;
                return;
            }
            float w = s - STOPS;
            if (Cue(5, true)) { Go(screech, On(1f, 0.5f), 1f); dust.transform.position = On(1.2f, 0.5f); dust.Emit(9); }
            float u = Mathf.Clamp01(w / 0.35f), k = 1f - (1f - u) * (1f - u);
            Stand(Mathf.Lerp(-0.2f, 1.15f, k), 0.5f, Mathf.Lerp(90f, 24f, Ez(0.35f, 0.55f, w)));
            if (w < 0.5f) { he.Play("Skid", 0, w / 0.501f); if (u < 1f) { turf.transform.position = hare.position + _x * 0.3f; turf.Emit(1); } }
            else { if (Cue(6, w > 0.95f)) Go(yawn, hare.position + Vector3.up * 1.5f, 1f); he.Play("Yawn", 0, Mathf.Min(0.999f, (w - 0.5f) / 1.10f)); }
            if (w < 0.5f) { eye = R(2.9f, 0.70f, 2.3f); look = R(1.0f, 0.85f, 0.5f); fov = 54f; }
            else { float e = Ez(0.5f, 1.6f, w); eye = R(1.45f - 0.2f * e, 1.35f, 3.5f - 0.15f * e); look = R(0.72f, 1.10f, 0.5f); fov = 56f; }
        }

        // ------------------------------------------------------------------ an errand
        private void Errand(float s)
        {
            if (_n < 7) _n = 7;
            if (s < SET)
            {
                // Something's caught his eye.
                hare.SetPositionAndRotation(On(1.15f, 0.5f), Quaternion.LookRotation(Vector3.Slerp(Quaternion.AngleAxis(24f, Vector3.up) * ahead, _turn[1] - _turn[0], Ez(0f, 0.3f, s))));
                he.Play("Ready", 0, Mathf.Clamp01(s / SET) * 0.999f);
                sparks.transform.position = hare.position + Vector3.up * 1.6f; if (s > 0.2f) sparks.Emit(1);
                Vector3 fwd = (_turn[1] - _turn[0]).normalized;
                eye = hare.position + _to * 2.2f - _side * 0.95f + Vector3.up * 0.75f; look = hare.position + Vector3.up * 1.0f; fov = 50f; roll = 6f * Ez(0f, SET, s);
                return;
            }
            roll = 0f;
            float run = Mathf.Clamp01((s - SET) / (KICKS - SET)) * 6f;
            int leg = Mathf.Min(5, (int)run);
            if (s < KICKS)
            {
                // Corner to corner: most of the time in each he's already there.
                float u = Mathf.Clamp01((run - leg) / 0.55f), k = u * u * (3f - 2f * u);
                Vector3 d = _turn[leg + 1] - _turn[leg];
                hare.SetPositionAndRotation(Vector3.Lerp(_turn[leg], _turn[leg + 1], k), Quaternion.LookRotation(d));
                he.Play("Run", 0, Mathf.Repeat(s / 0.16f, 1f));
                if (_leg <= leg) { _leg = leg + 1; Go(zip, _turn[leg + 1], 0.9f); dust.transform.position = _turn[leg]; dust.Emit(5); sparks.transform.position = _turn[leg] + Vector3.up * 0.2f; sparks.Emit(8); }
            }
            // What he's burnt into the floor: it goes out from the far end.
            for (int i = 0; i < streaks.Length; i++)
            {
                bool on = i < 6 && i <= leg;
                float since = (s - SET) - (KICKS - SET) * i / 6f;
                float thin = 1f - Mathf.Clamp01((since - 0.55f) / 0.45f);
                streaks[i].gameObject.SetActive(on && thin > 0f);
                if (!on || thin <= 0f) continue;
                Vector3 a = _turn[i], b = i == leg && s < KICKS ? hare.position : _turn[i + 1], d = b - a;
                float len = Mathf.Max(0.05f, d.magnitude), shake = 0.10f * Mathf.Sin(t * 80f + i * 1.7f);
                streaks[i].SetPositionAndRotation(a + Vector3.up * (0.02f + shake * 0.3f) - Vector3.up * 0.10f, Quaternion.LookRotation(d));
                streaks[i].localScale = new Vector3(1.3f * thin, 0.62f * thin, len);
            }
            float lift = Mathf.Clamp01((s - KICKS) / (ATTACKS - KICKS));
            if (s >= KICKS)
            {
                if (Cue(7, true)) { Go(zip, hare.position, 1f); dust.transform.position = _turn[6]; dust.Emit(8); }
                Vector3 a = _turn[6], b = marks[0] - _to * (0.62f * girth + 0.55f);
                hare.SetPositionAndRotation(Vector3.Lerp(a, b, lift) + Vector3.up * (Mathf.Sin(lift * Mathf.PI * 0.62f) * 0.9f * Mathf.Max(1f, girth * 0.9f)), Quaternion.LookRotation(_to));
                he.Play("Kick", 0, 0.62f * lift);
            }
            if (s < 1.42f)
            {
                float e = Ez(SET, 1.42f, s); Vector3 mid = Vector3.Lerp(_turn[0], _turn[6], 0.35f + 0.35f * e);
                eye = home - _to * 2.2f + _side * 1.2f + Vector3.up * (4.6f - 0.3f * e); look = mid + Vector3.up * 0.3f; fov = 60f;
            }
            else
            {
                float e = Ez(1.42f, ATTACKS, s);
                eye = marks[0] - _to * (1.5f * girth + 0.6f) + _side * (2.9f + 0.4f * girth) + Vector3.up * (0.55f + 0.25f * e); look = Vector3.Lerp(hare.position + Vector3.up * 1.0f, _hit, 0.35f + 0.25f * e); fov = 62f;
            }
        }

        private void Late(float s)
        {
            if (Cue(8, true)) { Go(kick, _hit, 1f); blast.transform.position = _hit; blast.Emit(18); sparks.transform.position = _hit; sparks.Emit(24); }
            // He's off again before it's happened. Then it does.
            float away = Mathf.Clamp01((s - 0.10f) / 0.34f);
            hare.gameObject.SetActive(away < 1f);
            Vector3 b = marks[0] - _to * (0.62f * girth + 0.55f) + Vector3.up * (0.84f * Mathf.Max(1f, girth * 0.9f));
            hare.SetPositionAndRotation(b - _to * (1.2f * away) + Vector3.up * (0.5f * Mathf.Sin(away * Mathf.PI) - 0.84f * away * away), Quaternion.LookRotation(_to));
            he.Play("Kick", 0, Mathf.Min(0.999f, 0.62f + 0.38f * away));
            for (int i = 0; i < streaks.Length; i++) streaks[i].gameObject.SetActive(false);
            if (Cue(9, s > 0.46f)) { Go(thunder, _hit, 1f); Strike(marks[0], 1.1f, 0.8f + 0.5f * girth); blast.transform.position = _hit; blast.Emit(44); sparks.transform.position = marks[0] + Vector3.up * 0.3f; sparks.Emit(40); smoke.transform.position = marks[0] + Vector3.up * 0.5f; smoke.Emit(18); }
            if (s > 0.46f) Fades(s - 0.46f);
            float jolt = s > 0.46f ? 0.14f * Mathf.Exp(-(s - 0.46f) * 6f) * Mathf.Sin(s * 74f) : 0f, e = Ez(0f, LANDS, s);
            roll = jolt * 14f;
            eye = home + _to * Mathf.Max(1.4f, _far - (3.7f - 0.2f * e) * girth - 0.6f) + _side * (1.9f + 0.4f * girth) + Vector3.up * (1.0f * girth + jolt); look = _hit + Vector3.up * (0.25f * girth); fov = 62f;
        }

        // ------------------------------------------------------------------ slow and steady
        private void Beaten(float s)
        {
            roll = 0f;
            if (Cue(10, true)) { bolt.gameObject.SetActive(false); hare.gameObject.SetActive(true); Go(screech, On(1f, 0.5f), 0.8f); dust.transform.position = On(0.9f, 0.5f); dust.Emit(9); }
            float snap = t - _tape;
            float swing = snap < 0f ? 0f : 1f - Mathf.Exp(-3.2f * snap) * Mathf.Cos(snap * 9f);
            tapeL.localRotation = Quaternion.Euler(-28f * swing, 96f * swing, 0f); tapeR.localRotation = Quaternion.Euler(28f * swing, -96f * swing, 0f);
            if (Cue(11, snap > 0f)) { Go(bell, On(1.75f, 0.9f), 1f); crowd.PlayOneShot(cheer, 1f); paper.transform.position = R(1.75f, 2.5f, 0.87f); paper.Emit(46); }
            if (s < 0.45f) { float u = Mathf.Clamp01(s / 0.3f); Stand(Mathf.Lerp(-0.6f, 0.95f, 1f - (1f - u) * (1f - u)), 0.5f, 90f - 50f * Ez(0.3f, 0.45f, s)); he.Play("Skid", 0, s / 0.451f); }
            else if (s < 1.75f) { Stand(0.95f, 0.5f, Mathf.Lerp(40f, 74f, Ez(0.45f, 0.65f, s))); if (Cue(12, s > 0.62f)) Go(gasp, hare.position + Vector3.up * 1.5f, 1f); he.Play("Shock", 0, Mathf.Clamp01((s - 0.55f) / 1.2f) * 0.999f); }
            else
            {
                // Three strides, and in. (His feet are the last of him.)
                float u = Mathf.Clamp01((s - 1.75f) / 0.85f), go = Ez(0.10f, 0.52f, u);
                Vector3 a = On(0.95f, 0.5f), b = On(0.55f, -0.62f), d = b - a; d.y = 0f;
                if (Cue(13, u > 0.12f)) Go(down, On(0.55f, -0.95f), 1f);
                hare.SetPositionAndRotation(Vector3.Lerp(a, b, go), Quaternion.LookRotation(Vector3.Slerp(Quaternion.AngleAxis(74f, Vector3.up) * ahead, d, Ez(0f, 0.16f, u))));
                he.Play("Dive", 0, u * 0.999f);
                hare.gameObject.SetActive(u < 1f);
                if (Cue(14, u > 0.93f)) { turf.transform.position = On(0.55f, -0.95f) + Vector3.up * 0.1f; turf.Emit(12); dust.transform.position = turf.transform.position; dust.Emit(5); }
            }
            if (s < 1.05f) { float e = Ez(0f, 1.05f, s); eye = R(3.7f - 0.2f * e, 0.72f, 2.0f); look = R(1.45f, 0.78f, 0.75f); fov = 50f; }
            else if (s < 1.72f) { eye = R(0.05f, 1.30f, 2.45f); look = R(0.98f, 1.46f, 0.5f); fov = 42f; }
            else { float e = Ez(1.72f, 3f, s); eye = R(1.9f + 0.4f * e, 1.7f - 0.35f * e, 3.6f - 0.3f * e); look = R(0.9f + 0.4f * e, 0.75f - 0.15f * e, -0.1f + 0.6f * e); fov = 54f - 8f * e; }
        }

        // A minion's: only the streak of him, and a small one after.
        private void Dart()
        {
            float k = Mathf.Clamp01(t / tHit);
            if (Cue(0, true)) Go(zip, home, 0.7f);
            Vector3 aim = marks[0], d = aim - home; d.y = 0f; float far = d.magnitude; d /= far; Vector3 side = Vector3.Cross(Vector3.up, d);
            for (int i = 0; i < streaks.Length; i++)
            {
                streaks[i].gameObject.SetActive(i < 4 && t < tHit + 0.15f && k * 4f > i);
                if (i > 3) continue;
                Vector3 a = home + d * (far * i / 4f) + side * (i % 2 == 0 ? -0.35f : 0.35f) * (i == 0 ? 0f : 1f), b = home + d * (far * (i + 1) / 4f) + side * (i % 2 == 0 ? 0.35f : -0.35f) * (i == 3 ? 0f : 1f);
                float u = Mathf.Clamp01(k * 4f - i);
                streaks[i].SetPositionAndRotation(a, Quaternion.LookRotation(b - a)); streaks[i].localScale = new Vector3(0.8f, 0.8f, Mathf.Max(0.05f, u) * Vector3.Distance(a, b));
            }
            if (Cue(1, t >= tHit)) { Go(struck, aim, 0.8f); bolt.SetPositionAndRotation(aim, Quaternion.identity); bolt.localScale = new Vector3(0.6f, 0.6f, 0.6f); sparks.transform.position = _hit; sparks.Emit(16); }
            if (t >= tHit) Fades(t - tHit);
        }
    }
}
