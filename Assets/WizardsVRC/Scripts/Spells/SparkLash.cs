using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Spark Lash: the greatest storm on earth (Tools/blender/spells/spark_lash.py, Editor/Spells/SparkLashBuilder.cs).
    ///   arrival   dark; a drum-roll; a light; somebody with his back to it, who turns round. All the bulbs go on round the ring
    ///   display   out of his hat, three small storm clouds. Hup: the first through the hoop and on to its tub. Hup: the second. The third would rather
    ///             not; is pointed at; goes; and sticks. Between them they light the whip
    ///   attack    round his head, and all nine yards of it at once; the camera goes with the end
    ///   result    the instant of it, standing still, as you'd see it; and then the noise
    ///   exit      he blows on it; he bows; the bulbs go out one after another, with him holding up his hand for a bit longer
    /// The whip is fourteen links that the film throws about by hand: each goes on the way it was going, and is pulled back to its neighbours.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SparkLash : UdonSharpBehaviour
    {
        public const int CARD = 124;
        public const float ARRIVES = 2.6f, ATTACKS = 2.2f, LANDS = 1.2f, GOES = 2.6f, QUICK = 0.7f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform master, neck, brim, tip, ring, floor, drapeL, drapeR, frame, hoop, lash, crackle;
        public Transform[] kerbs, bulbs, tubs, clouds, links;
        public Animator he;
        public Renderer dark;
        public ParticleSystem pool, motes, sparks, puffs, rain, jab, burst, smoke;
        public AudioSource band, fx;
        public AudioClip drums, switched, fanfare, crack, swish, pop, grumble, squeak, charge, thunder;

        private const float LET = 1.14f;
        private const int N = 14;
        private const float LINK = 0.19f;
        private Vector3 _x, _to, _aim;
        private Vector3[] _at = new Vector3[N], _was = new Vector3[N];
        private Vector3[] _kerbAt = new Vector3[12], _tubAt = new Vector3[3];
        private Vector3 _hoopAt, _frameAt;
        private Material _black;
        private int _n;
        private bool _known;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Boing(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 12f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _to.Normalize();
            _aim = marks[0] + Vector3.up * (1.1f * girth);
            if (!_known)
            {
                _known = true;
                for (int i = 0; i < 12; i++) _kerbAt[i] = kerbs[i].localPosition;
                for (int i = 0; i < 3; i++) _tubAt[i] = tubs[i].localPosition;
                _hoopAt = hoop.localPosition; _frameAt = frame.localPosition;
            }
            if (_black == null) _black = dark.material;
            _n = 0; roll = 0f;
            ring.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            ring.gameObject.SetActive(!small);
            master.SetPositionAndRotation(home + Vector3.up * 0.05f, Quaternion.LookRotation(ahead));
            master.gameObject.SetActive(!small);
            dark.gameObject.SetActive(!small); dark.transform.position = home;
            for (int i = 0; i < 3; i++) clouds[i].gameObject.SetActive(false);
            for (int i = 0; i < 12; i++) bulbs[i].localScale = Vector3.zero;
            lash.gameObject.SetActive(false);
            crackle.gameObject.SetActive(false);
            he.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        public void Play()
        {
            if (small) { Snap(); return; }
            House();
            if (t < tShow) Enters();
            else if (t < tHold) Performs(t - tShow);
            else if (t < tGo) { he.Play("Wait", 0, ((t - tHold) / 2.4f) % 1f); Trail(tip.position, 1f); Idle(); }
            else if (t < tHit) Whips(t - tGo);
            else if (t < tHit + LANDS) Stands(t - tHit);
            else Closes((t - tHit - LANDS) / GOES);
        }

        private void House()
        {
            float off = Ez(tEnd - 0.4f, tEnd - 0.03f, t), up = Ez(0.75f, 1.2f, t) * (1f - off);
            _black.SetColor("_Color", new Color(0.03f, 0.02f, 0.07f, (0.96f - 0.26f * Ez(1.7f, 2.1f, t) + 0.24f * Ez(tEnd - 1.6f, tEnd - 0.8f, t)) * Ez(0f, 0.18f, t) * (1f - off)));
            float f = Ez(0f, 0.25f, t) * (1f - off);
            floor.localScale = new Vector3(Mathf.Max(0.01f, f), 1f, Mathf.Max(0.01f, f));
            float outAt = tEnd - 1.75f;
            for (int i = 0; i < 12; i++)
            {
                kerbs[i].localPosition = _kerbAt[i] + Vector3.down * (0.55f * (1f - Boing((t - 0.85f - 0.03f * i) / 0.4f) * (1f - off)));
                float lit = t > 1.72f + 0.05f * i && t < outAt + 0.085f * i ? 1f : 0f;
                // (chasing each other round, while the show's on)
                if (t > tShow && t < tHold && Mathf.Repeat(t * 6f - i, 4f) < 1f) lit = 0.45f;
                bulbs[i].localScale = Vector3.one * Mathf.Max(0.001f, lit);
            }
            for (int i = 0; i < 3; i++) tubs[i].localPosition = _tubAt[i] + Vector3.down * (1.2f * (1f - Boing((t - 1.05f - 0.1f * i) / 0.4f) * (1f - off)));
            hoop.localPosition = _hoopAt + Vector3.down * (2.4f * (1f - Boing((t - 1.1f) / 0.45f) * (1f - off)));
            frame.localPosition = _frameAt + Vector3.down * (3.5f * (1f - up));
            drapeL.localScale = new Vector3(1f, Mathf.Max(0.01f, up), 1f); drapeR.localScale = drapeL.localScale;
            if (t > 0.55f && t < tEnd - 0.55f && Mathf.Repeat(t, 0.12f) < Time.deltaTime) { pool.transform.position = R(0f, 0.09f, 0f); pool.Emit(1); }
        }

        private void Enters()
        {
            if (Cue(0, true)) { band.transform.position = R(0f, 1.5f, -2f); band.PlayOneShot(drums, 1f); }
            if (Cue(1, t > 0.55f)) { Go(switched, R(0f, 4f, 0f), 1f); motes.Play(); }
            if (Cue(2, t > 1.42f)) { band.PlayOneShot(fanfare, 1f); }
            he.Play("Reveal", 0, Mathf.Clamp01((t - 0.75f) / 1.3f) * 0.999f);
            if (t < 0.72f) { eye = R(0.2f, 1.1f, 4.3f); look = R(0f, 0.55f, 0f); fov = 46f; }
            else if (t < 1.65f) { float e = Ez(0.72f, 1.65f, t); eye = R(-0.45f + 0.35f * e, 0.95f + 0.25f * e, 2.7f - 0.4f * e); look = R(0f, 1.35f, 0f); fov = 42f; }
            else { float e = Ez(1.65f, 2.6f, t); eye = R(-0.1f, 1.2f + 0.7f * e, 2.3f + 2.7f * e); look = R(0f, 1.35f - 0.25f * e, -0.2f); fov = 42f + 16f * e; }
        }

        // From the hat to the left of the hoop; through it; on to its tub.
        private Vector3 Jump(int i, float s, float from, float leap)
        {
            Vector3 hat = R(0.35f, 1.75f, 0.45f), wait = R(-2.25f + 0.42f * i, 1.25f + 0.10f * i, 1.55f - 0.35f * i), through = R(-1.35f, 1.36f, 0.95f), tub = ring.TransformPoint(new Vector3(_tubAt[2 - i].x, i == 0 ? 1.28f : i == 1 ? 0.96f : 0.68f, _tubAt[2 - i].z));
            if (s < leap) { float u = Ez(from, from + 0.55f, s); return Vector3.Lerp(hat, wait, u) + Vector3.up * (0.7f * Mathf.Sin(u * Mathf.PI) + 0.05f * Mathf.Sin(t * 5f + i)); }
            float v = (s - leap) / 0.55f;
            if (v < 0.35f) return Vector3.Lerp(wait, through, v / 0.35f) + Vector3.up * (0.10f * Mathf.Sin(v / 0.35f * Mathf.PI));
            float w = Mathf.Clamp01((v - 0.35f) / 0.65f);
            return Vector3.Lerp(through, tub, w) + Vector3.up * (0.75f * Mathf.Sin(w * Mathf.PI)) + Vector3.up * (v > 1f ? 0.03f * Mathf.Sin(t * 4f + i) : 0f);
        }

        private float Big(int i) { return i == 0 ? 1.05f : i == 1 ? 0.80f : 0.58f; }

        private void Set(int i, Vector3 p, float squash, float turn)
        {
            clouds[i].SetPositionAndRotation(p, Quaternion.LookRotation(Quaternion.AngleAxis(turn, Vector3.up) * ahead));
            float b = Big(i);
            clouds[i].localScale = new Vector3(b * (2f - squash), b * squash, b * (2f - squash));
        }

        private void Idle() { for (int i = 0; i < 3; i++) Set(i, Jump(i, 9f, 0f, 1f), 1f + 0.05f * Mathf.Sin(t * 6f + i), 8f); }

        private void Performs(float s)
        {
            he.Play("Act", 0, s / 5.001f);
            for (int i = 0; i < 3; i++) if (Cue(3 + i, s > 0.42f + 0.16f * i)) { clouds[i].gameObject.SetActive(true); Go(pop, brim.position, 1f); puffs.transform.position = R(0.35f, 1.65f, 0.45f); puffs.Emit(7); }
            if (Cue(6, s > 1.16f)) { lash.gameObject.SetActive(true); Coil(tip.position); }
            if (Cue(7, s > 1.30f)) Cracks();
            if (Cue(8, s > 1.80f)) Cracks();
            if (Cue(9, s > 2.36f)) { Go(grumble, clouds[2].position, 1f); }
            if (Cue(10, s > 3.0f)) Cracks();
            if (Cue(11, s > 3.20f)) { Go(squeak, clouds[2].position, 1f); }
            if (Cue(12, s > 3.62f)) { Go(pop, clouds[2].position, 1f); puffs.transform.position = clouds[2].position; puffs.Emit(6); Go(charge, tip.position, 1f); }
            if (s > 1.16f) Trail(tip.position, s > 3.72f && s < 4.5f ? 2.2f : 1f);
            // They're all of them small, coming out of a hat.
            for (int i = 0; i < 3; i++)
            {
                float from = 0.42f + 0.16f * i, leap = i == 0 ? 1.36f : i == 1 ? 1.86f : 3.06f;
                if (s < from) continue;
                Vector3 p = Jump(i, s, from, leap);
                float squash = 1f + 0.05f * Mathf.Sin(t * 6f + i), turn = s < leap ? 40f : 8f;
                if (i == 2)
                {
                    // It stops at the hoop. It has a look. It goes, and it's fatter than it thought.
                    if (s > 2.2f && s < leap) { p = R(-2.05f + 0.25f * Ez(2.2f, 2.5f, s), 1.36f, 0.98f) + _x * (0.02f * Mathf.Sin(s * 50f)); turn = s > 2.62f && s < 3.0f ? -34f : 70f; squash = 0.94f; }
                    else if (s >= leap && s < 3.62f) { float w = s - leap; p = R(-1.35f - 0.35f * (1f - Mathf.Clamp01(w / 0.10f)), 1.36f, 0.95f) + Vector3.up * (0.05f * Mathf.Sin(w * 34f)); squash = 1.25f - 0.16f * Mathf.Sin(w * 30f); turn = 60f; }
                    else if (s >= 3.62f) p = Jump(2, leap + 0.19f + (s - 3.62f) * 1.0f, from, leap);
                }
                Set(i, p, squash, turn);
                clouds[i].localScale *= 0.25f + 0.75f * Ez(from, from + 0.45f, s);
                float land = i == 2 ? 3.98f : leap + 0.55f;
                if (s > land && s < land + 0.05f) { sparks.transform.position = p + Vector3.down * 0.3f; sparks.Emit(4); }
            }
            if (s > 3.72f && s < 4.45f)
            {
                // Everything they've got, into the whip, while it goes round.
                int i = (int)(s * 23f) % 3;
                jab.transform.SetPositionAndRotation(clouds[i].position, Quaternion.LookRotation(tip.position - clouds[i].position)); jab.Emit(1);
                sparks.transform.position = links[(int)(s * 41f) % N].position; sparks.Emit(2);
            }
            if (s > 0.9f) { rain.transform.position = clouds[(int)(s * 7f) % 3].position + Vector3.down * 0.25f; rain.Emit(1); }
            if (s < 1.12f) { float e = Ez(0f, 1.1f, s); eye = R(0.85f - 0.2f * e, 1.55f, 3.0f - 0.2f * e); look = R(0.1f, 1.55f, 0.2f); fov = 46f; }
            else if (s < 2.42f) { eye = R(0.15f, 1.35f, 4.6f); look = R(0.05f, 1.15f, 0.4f); fov = 62f; }
            else if (s < 3.02f) { eye = R(-1.15f, 1.40f, 2.75f); look = R(-1.65f, 1.33f, 0.95f); fov = 44f; }
            else if (s < 3.62f) { eye = R(-0.15f, 1.30f, 2.45f); look = R(-1.30f, 1.34f, 0.92f); fov = 42f; }
            else { float e = Ez(3.62f, 5f, s); eye = R(-0.6f + 0.4f * e, 0.55f, 4.2f - 0.5f * e); look = R(0.35f * (1f - e), 1.75f - 0.3f * e, 0.1f); fov = 62f - 6f * e; }
        }

        private void Cracks()
        {
            Go(crack, links[N - 1].position, 1f);
            sparks.transform.position = links[N - 1].position; sparks.Emit(18);
            // (a jerk at the end of it: that's what does it)
            for (int i = 6; i < N; i++) _was[i] = _at[i] - (ahead * 0.10f + Vector3.up * 0.05f) * (i - 5f) / 8f;
        }

        // ------------------------------------------------------------------ the whip
        private void Coil(Vector3 from)
        {
            for (int i = 0; i < N; i++) { _at[i] = from + ahead * (0.05f * i) + Vector3.down * (LINK * i * 0.6f); _was[i] = _at[i]; }
        }

        private void Trail(Vector3 hand, float life)
        {
            float dt = Mathf.Min(Time.deltaTime, 0.05f), ground = home.y + 0.07f;
            for (int i = 1; i < N; i++)
            {
                Vector3 v = (_at[i] - _was[i]) * 0.965f;
                _was[i] = _at[i];
                _at[i] += v + Vector3.down * (6.5f * dt * dt);
            }
            for (int k = 0; k < 4; k++)
            {
                _at[0] = hand;
                for (int i = 1; i < N; i++)
                {
                    Vector3 d = _at[i] - _at[i - 1];
                    float len = d.magnitude;
                    if (len < 0.0001f) continue;
                    Vector3 fix = d * ((len - LINK) / len);
                    if (i == 1) _at[i] -= fix; else { _at[i] -= fix * 0.55f; _at[i - 1] += fix * 0.45f; }
                    if (_at[i].y < ground) _at[i] += Vector3.up * (ground - _at[i].y);
                }
            }
            Lay(life);
        }

        private void Lay(float life)
        {
            lash.position = home;
            for (int i = 0; i < N; i++)
            {
                Vector3 d = i < N - 1 ? _at[i + 1] - _at[i] : _at[i] - _at[i - 1];
                if (d.sqrMagnitude < 0.000001f) d = ahead;
                links[i].SetPositionAndRotation(_at[i] + Vector3.up * (0.012f * life * Mathf.Sin(t * 90f + i * 2.4f)), Quaternion.LookRotation(d));
            }
        }

        private void Whips(float s)
        {
            Idle();
            he.Play("Lash", 0, s / (ATTACKS + 0.001f));
            master.rotation = Quaternion.LookRotation(Vector3.Slerp(ahead, _to, Ez(0f, 0.4f, s)));
            if (Cue(13, s > 0.62f)) Go(swish, tip.position, 1f);
            if (Cue(14, s > LET)) { Go(swish, tip.position, 1f); for (int i = 0; i < N; i++) _was[i] = _at[i]; }
            if (s < LET) Trail(tip.position, 1.6f);
            else
            {
                // It unrolls: a loop runs out along it, and everything the loop has passed is straight.
                float u = Mathf.Clamp01((s - LET) / (ATTACKS - LET)), front = Mathf.Pow(u, 0.85f);
                Vector3 a = tip.position, d = _aim - a, up = Vector3.up;
                float far = d.magnitude; d /= far;
                for (int i = 0; i < N; i++)
                {
                    float q = i / (N - 1f), along = Mathf.Min(q, front) * far, past = Mathf.Max(0f, q - front);
                    float curl = past * 9f, r = 0.55f * Mathf.Min(1f, past * 6f);
                    Vector3 straight = a + d * along + up * (0.55f * Mathf.Sin(Mathf.Clamp01(q / Mathf.Max(0.05f, front)) * Mathf.PI) * (1f - u));
                    Vector3 rolled = straight + d * (Mathf.Sin(curl) * r) + up * ((1f - Mathf.Cos(curl)) * r * 0.9f);
                    _at[i] = Vector3.Lerp(_was[i], rolled, Mathf.Clamp01((s - LET) / 0.12f));
                }
                Lay(2.2f);
                sparks.transform.position = _at[Mathf.Clamp((int)(front * N), 0, N - 1)]; sparks.Emit(2);
            }
            Vector3 side = Vector3.Cross(Vector3.up, _to);
            if (s < 0.95f) { float e = Ez(0f, 0.95f, s); eye = home + _to * 3.3f - side * (1.1f - 0.3f * e) + Vector3.up * 0.85f; look = home + Vector3.up * 1.65f; fov = 50f; roll = 0f; }
            else if (s < LET + 0.10f) { eye = home - _to * 1.7f + side * 0.95f + Vector3.up * 1.85f; look = _aim; fov = 56f; }
            else
            {
                float u = Mathf.Clamp01((s - LET - 0.10f) / (ATTACKS - LET - 0.10f)), far = Vector3.Dot(_aim - home, _to), p = Mathf.Lerp(-1.2f, far - 2.5f * girth, u * u);
                eye = home + _to * p + side * (0.95f - 0.25f * u) + Vector3.up * Mathf.Lerp(1.85f, 1.15f * girth + 0.15f, u); look = Vector3.Lerp(_at[N - 1], _aim, 0.4f + 0.6f * u); fov = 56f + 14f * Mathf.Sin(u * Mathf.PI); roll = 14f * Mathf.Sin(u * Mathf.PI);
            }
        }

        private void Stands(float s)
        {
            he.Play("Lash", 0, 0.999f);
            Idle();
            if (Cue(15, true)) { Go(crack, _aim, 1f); crackle.SetPositionAndRotation(_aim, Quaternion.LookRotation(-_to)); crackle.localScale = Vector3.one * (0.7f + 0.35f * girth); crackle.gameObject.SetActive(true); }
            // A third of a second of nothing at all; then the rest of it.
            if (Cue(16, s > 0.34f)) { Go(thunder, _aim, 1f); burst.transform.position = _aim; burst.Emit(46); sparks.transform.position = _aim; sparks.Emit(50); smoke.transform.position = marks[0] + Vector3.up * 0.3f; smoke.Emit(16); lash.gameObject.SetActive(false); }
            if (s > 0.34f) { float f = (s - 0.34f) / 0.3f; crackle.localScale = Vector3.one * ((0.7f + 0.35f * girth) * (1f + 0.35f * f) * Mathf.Max(0f, 1f - f * f)); crackle.Rotate(0f, 0f, 700f * Time.deltaTime); if (f > 1f) crackle.gameObject.SetActive(false); }
            Vector3 side = Vector3.Cross(Vector3.up, _to);
            float far = Vector3.Dot(marks[0] - home, _to), kick = s > 0.34f ? 0.10f * Mathf.Exp(-(s - 0.34f) * 7f) * Mathf.Sin(s * 70f) : 0f;
            roll = 0f;
            eye = home + _to * Mathf.Max(1.2f, far - (3.2f + 0.10f * s) * girth) + side * (0.70f * girth) + Vector3.up * (1.25f * girth + kick); look = _aim; fov = 54f;
        }

        private void Closes(float k)
        {
            k = Mathf.Clamp01(k);
            he.Play("Bow", 0, k * 0.999f);
            master.rotation = Quaternion.LookRotation(Vector3.Slerp(_to, ahead, Ez(0f, 0.15f, k)));
            if (Cue(17, k > 0.13f)) { smoke.transform.position = tip.position; smoke.Emit(5); }
            // They go home to their hat one by one, all but the last.
            for (int i = 0; i < 3; i++)
            {
                float u = Ez(0.62f + 0.06f * i, 0.76f + 0.06f * i, k);
                Set(i, Vector3.Lerp(Jump(i, 9f, 0f, 1f), brim.position, u) + Vector3.up * (0.5f * Mathf.Sin(u * Mathf.PI)), 1f, 8f);
                clouds[i].localScale *= Mathf.Max(0.01f, 1f - 0.9f * u);
                if (u >= 1f && clouds[i].gameObject.activeSelf) { clouds[i].gameObject.SetActive(false); Go(pop, brim.position, 0.7f); }
            }
            if (Cue(18, k > 0.90f)) { Go(switched, R(0f, 4f, 0f), 1f); motes.Stop(); }
            float e = Ez(0.1f, 0.9f, k);
            roll = 0f;
            eye = R(0.4f - 0.3f * e, 1.35f, 4.1f - 1.4f * e); look = R(0f, 1.25f + 0.25f * e, 0f); fov = 50f - 6f * e;
        }

        // A minion's: the end of somebody else's whip.
        private void Snap()
        {
            float k = Mathf.Clamp01(t / tHit);
            if (Cue(0, true)) { lash.gameObject.SetActive(true); Go(swish, home, 0.6f); }
            Vector3 a = home + Vector3.up * 1.2f, d = _aim - a;
            for (int i = 0; i < N; i++) { float q = i / (N - 1f) * k; _at[i] = a + d * q + Vector3.up * (0.35f * Mathf.Sin(q * 6f - k * 5f) * (1f - k)); }
            if (_n < 2) Lay(1.5f);
            if (Cue(1, t >= tHit)) { lash.gameObject.SetActive(false); Go(crack, _aim, 0.7f); crackle.SetPositionAndRotation(_aim, Quaternion.LookRotation(-_to)); crackle.gameObject.SetActive(true); sparks.transform.position = _aim; sparks.Emit(14); }
            if (_n > 1) { float f = (t - tHit) / 0.3f; crackle.localScale = Vector3.one * (0.45f * Mathf.Max(0f, 1f - f * f)); }
        }
    }
}
