using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Winter's Wrath: what the stones were put up for (Tools/blender/spells/winters_wrath.py, Editor/Spells/WintersWrathBuilder.cs).
    ///   arrival   night on the tundra; a ring of stones; and a tread that you feel first. At each of them a mark lights on a stone. It walks in out of
    ///             the snow and over the camera
    ///   display   it paws; it goes up on its hind legs and calls, and the northern lights come out behind it, fold after fold; it comes down, and the
    ///             stones jump
    ///   attack    it draws the lights over to them with its trunk; holds up a foot; and stamps. They freeze where they hang. They fall
    ///   result    a mountain each
    ///   exit      back into the snow, till there's only the marks, and then not those
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class WintersWrath : UdonSharpBehaviour
    {
        public const int CARD = 123;
        public const float ARRIVES = 3.4f, ATTACKS = 3.3f, LANDS = 1.5f, GOES = 3.0f, QUICK = 1.0f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform beast, gaze, tip, place, land, sky;
        public Transform[] feet, stones, runes, folds, fangs, peaks;
        public Animator gait;
        public Renderer dark;
        public ParticleSystem drift, blizzard, tread, breath, sparks, shards, chunks, puff, veil;
        public AudioSource near, far;
        public AudioClip step, wind, lights, trumpet, snort, quake, freeze, falls, strike;

        private const float DOWN = 1.93f, DROP = 2.62f;
        private Vector3 _r, _m, _toThem;
        private Vector3[] _stoneAt = new Vector3[8], _foldAt = new Vector3[24];
        private Material _night;
        private int _on, _lit;
        private float _dist, _jolt, _joltAt, _unfurl;
        private bool _ready;

        private Vector3 Q(float x, float y, float z) { return home + _r * x + Vector3.up * y + ahead * z; }
        private float Ease(float a, float b, float x) { x = Mathf.Clamp01((x - a) / (b - a)); return x * x * (3f - 2f * x); }
        private float Rise(float x) { x = Mathf.Clamp01(x); return 1f - Mathf.Pow(1f - x, 3f) * (1f + 2.2f * x); }
        private bool Next(int n, bool when) { if (_on != n || !when) return false; _on = n + 1; return true; }
        private void Sound(AudioSource from, AudioClip c, Vector3 at, float v) { if (c == null) return; from.transform.position = at; from.PlayOneShot(c, v); }

        public void Open()
        {
            _r = Vector3.Cross(Vector3.up, ahead);
            _m = Vector3.zero;
            for (int i = 0; i < count; i++) _m += marks[i] / count;
            _toThem = _m - home; _toThem.y = 0f; _dist = _toThem.magnitude; _toThem /= Mathf.Max(0.1f, _dist);
            if (!_ready)
            {
                _ready = true;
                for (int i = 0; i < 8; i++) _stoneAt[i] = stones[i].localPosition;
                for (int i = 0; i < 24; i++) _foldAt[i] = folds[i].localPosition;
            }
            if (_night == null) _night = dark.material;
            _on = 0; _lit = 0; _jolt = 0f; _joltAt = -10f; _unfurl = -1f; roll = 0f;
            place.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            place.gameObject.SetActive(!small);
            sky.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            sky.gameObject.SetActive(!small);
            dark.gameObject.SetActive(!small); dark.transform.position = home;
            beast.gameObject.SetActive(false);
            for (int i = 0; i < 8; i++) runes[i].localScale = Vector3.zero;
            for (int i = 0; i < 24; i++) folds[i].localScale = Vector3.zero;
            for (int i = 0; i < fangs.Length; i++) fangs[i].gameObject.SetActive(false);
            for (int i = 0; i < peaks.Length; i++) peaks[i].gameObject.SetActive(false);
            gait.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        public void Play()
        {
            if (small) { Shard(); return; }
            Ring();
            Aurora();
            if (t < tShow) Comes();
            else if (t < tHold) Calls(t - tShow);
            else if (t < tGo) { Stands(); gait.Play("Wait", 0, ((t - tHold) / 3f) % 1f); }
            else if (t < tHit) Stamps(t - tGo);
            else if (t < tHit + LANDS) Mountains(t - tHit);
            else Goes((t - tHit - LANDS) / GOES);
            float j = _jolt * Mathf.Exp(-(t - _joltAt) * 4.5f);
            eye += Vector3.up * (j * Mathf.Sin(t * 57f)) + _r * (0.6f * j * Mathf.Sin(t * 43f));
        }

        private void Stands() { beast.SetPositionAndRotation(home + Vector3.up * 0.09f, Quaternion.LookRotation(ahead)); }
        private void Shake(float how) { _jolt = how; _joltAt = t; }

        private void Ring()
        {
            float off = Ease(tEnd - 0.5f, tEnd - 0.05f, t), f = Ease(0f, 0.45f, t) * (1f - off);
            _night.SetColor("_Color", new Color(0.03f, 0.05f, 0.15f, 0.84f * Ease(0f, 0.7f, t) * (1f - off)));
            land.localScale = new Vector3(Mathf.Max(0.01f, f), 1f, Mathf.Max(0.01f, f));
            float hop = Mathf.Max(0f, _jolt * Mathf.Exp(-(t - _joltAt) * 6f) * Mathf.Sin(Mathf.Clamp01((t - _joltAt) / 0.35f) * Mathf.PI)) * 2.6f;
            for (int i = 0; i < 8; i++)
            {
                stones[i].localPosition = _stoneAt[i] + Vector3.up * (-3.4f * (1f - Rise((t - 0.12f - 0.05f * i) / 0.5f) * (1f - off)) + hop * (0.7f + 0.3f * Mathf.Sin(i * 5f)));
                stones[i].localRotation = Quaternion.Euler(50f * hop * Mathf.Sin(i * 3f), 0f, 50f * hop * Mathf.Cos(i * 4f));
                float on = i < _lit ? 1f : 0f;
                if (t > tEnd - 1.5f) on = i < Mathf.FloorToInt((tEnd - 0.35f - t) / 1.15f * 8f) + 1 ? on : 0f;
                float s = Mathf.MoveTowards(runes[i].localScale.x, on, Time.deltaTime * 6f);
                runes[i].localScale = Vector3.one * s;
            }
        }

        private void Tread(Vector3 at, float how)
        {
            Sound(near, step, at, how); Shake(0.03f * how);
            tread.transform.position = at + Vector3.up * 0.08f; tread.Emit(10);
            if (_lit < 8) _lit++;
        }

        // It comes out of the middle, both ways; and once out, never holds still.
        private void Aurora()
        {
            if (_unfurl < 0f) return;
            float on = t - _unfurl, gone = 1f - Ease(tHit + LANDS + 0.2f, tHit + LANDS + 1.4f, t);
            float over = Ease(tGo + 0.25f, tGo + 1.7f, t), frozen = t > tGo + 1.92f ? 1f - 0.85f * Ease(tGo + 1.92f, tGo + 2.15f, t) * (1f - Ease(tHit + 0.3f, tHit + 1.2f, t)) : 1f;
            Vector3 slide = Quaternion.Inverse(sky.rotation) * _toThem * ((_dist + 2.6f) * over) + Vector3.down * (0.9f * over);
            for (int i = 0; i < 24; i++)
            {
                int c = i / 8, f = i % 8;
                float u = Ease(0.12f * c + 0.10f * Mathf.Abs(f - 3.5f), 0.12f * c + 0.10f * Mathf.Abs(f - 3.5f) + 0.6f, on);
                float w = Mathf.Sin(t * (2.1f + 0.3f * c) + f * 0.9f + c * 2f), h = u * gone * frozen * (0.85f + 0.30f * w + 0.15f * Mathf.Sin(t * 5.3f - f * 1.4f));
                folds[i].localPosition = _foldAt[i] + slide + new Vector3(0.10f * w, 0.22f * Mathf.Sin(t * 1.3f + f * 0.8f + c), 0.45f * Mathf.Sin(t * 1.1f + f * 0.7f + 2f * c));
                folds[i].localScale = new Vector3(u, Mathf.Max(0.001f, h), 1f);
                folds[i].localRotation = Quaternion.Euler(6f * Mathf.Sin(t * 1.7f + f), 10f * w, 0f);
            }
        }

        private void Comes()
        {
            if (Next(0, true)) { drift.Play(); blizzard.transform.position = Q(0f, 1.2f, -4.8f); blizzard.Play(); Sound(far, wind, home, 1f); }
            float at = t - 0.62f, z = -4.4f * (1f - Mathf.Clamp01(at / 2.78f));
            if (Next(1, t > 0.62f)) beast.gameObject.SetActive(true);
            for (int i = 0; i < 6; i++) if (Next(2 + i, t > 0.72f + 0.42f * i)) Tread(feet[(i * 3 + 1) % 4].position, 0.55f + 0.09f * i);
            beast.SetPositionAndRotation(Q(0f, 0.09f, z), Quaternion.LookRotation(ahead));
            gait.Play("Walk", 0, (Mathf.Max(0f, at) / 1.2f) % 1f);
            if (Next(8, t > 2.95f)) blizzard.Stop();
            if (Next(9, t > 3.1f)) { Sound(near, snort, gaze.position, 1f); breath.transform.SetPositionAndRotation(tip.position, Quaternion.LookRotation(ahead + Vector3.down * 0.3f)); breath.Emit(10); }
            if (t < 1.42f) { float e = Ease(0f, 1.42f, t); eye = Q(0.55f + 0.35f * e, 0.50f, 4.5f - 0.5f * e); look = Q(0f, 1.35f + 0.25f * e, -2.6f); fov = 58f; }
            else if (t < 2.35f) { eye = Q(1.35f, 0.20f, 0.65f); look = Q(-0.1f, 0.85f, -1.5f + 0.7f * (t - 1.42f)); fov = 66f; roll = -5f; }
            else { float e = Ease(2.35f, 3.4f, t); roll = 0f; eye = Q(-1.0f + 0.5f * e, 0.65f + 0.3f * e, 5.4f); look = Q(0f, 1.75f, 0.4f); fov = 58f; }
        }

        private void Calls(float s)
        {
            Stands();
            gait.Play("Call", 0, s / 5.001f);
            if (Next(10, s > 0.55f)) Tread(feet[1].position, 0.5f);
            if (Next(11, s > 1.02f)) { Sound(near, snort, tip.position, 0.8f); breath.transform.SetPositionAndRotation(tip.position, Quaternion.LookRotation(Vector3.down + ahead * 0.4f)); breath.Emit(12); }
            if (Next(12, s > 1.95f)) { Sound(far, trumpet, gaze.position, 1f); Sound(near, lights, Q(0f, 5f, -2f), 1f); _unfurl = t; }
            if (s > 1.95f && s < 3.05f) { breath.transform.SetPositionAndRotation(tip.position, Quaternion.LookRotation(Vector3.up + ahead * 0.5f)); breath.Emit(2); _jolt = 0.012f; _joltAt = t; }
            if (Next(13, s > 3.48f)) { Sound(far, quake, home, 1f); Shake(0.13f); puff.transform.position = Q(0f, 0.15f, 0.6f); puff.Emit(46); chunks.transform.position = Q(0f, 0.15f, 0.7f); chunks.Emit(30); _lit = 8; for (int i = 0; i < 8; i++) { sparks.transform.position = runes[i].position; sparks.Emit(3); } }
            if (s < 1.55f) { float e = Ease(0f, 1.55f, s); eye = Q(1.15f - 0.3f * e, 1.45f - 0.30f * e, 5.2f); look = Q(0f, 1.75f - 0.1f * e, 1.2f); fov = 50f; }
            else if (s < 3.36f) { float e = Ease(1.55f, 3.36f, s); eye = Q(-0.9f + 0.7f * e, 0.48f, 5.2f); look = Q(0f, 2.9f + 0.7f * e, -0.2f); fov = 66f; }
            else if (s < 4.12f) { eye = Q(-4.6f, 0.75f, 2.6f); look = Q(0.2f, 1.25f, 0.2f); fov = 58f; }
            else { float e = Ease(4.12f, 5f, s); eye = Q(0.5f, 3.1f + 0.35f * e, 9.6f + 0.4f * e); look = Q(0f, 3.0f, -1f); fov = 58f; }
        }

        private void Stamps(float s)
        {
            Stands();
            float k = s / (ATTACKS + 0.001f);
            gait.Play("Stamp", 0, k);
            if (Next(14, s > 0.35f)) Sound(near, lights, _m + Vector3.up * 4f, 0.8f);
            if (Next(15, s > DOWN))
            {
                Sound(far, quake, home, 1f); Sound(near, freeze, _m + Vector3.up * 4f, 1f); Shake(0.13f);
                puff.transform.position = Q(0f, 0.15f, 0.7f); puff.Emit(40); chunks.transform.position = Q(0f, 0.2f, 0.8f); chunks.Emit(24);
                for (int i = 0; i < fangs.Length; i++) fangs[i].gameObject.SetActive(i < count || i >= 4);
            }
            if (Next(16, s > DROP)) Sound(near, falls, _m + Vector3.up * 2f, 1f);
            if (s > DOWN) Hang(s, DOWN, DROP);
            Vector3 side = Vector3.Cross(Vector3.up, _toThem);
            if (s < 0.95f) { float e = Ease(0f, 0.95f, s); eye = Q(-0.8f + 0.3f * e, 0.85f, 5.4f); look = Q(0f, 2.4f + 0.5f * e, 0.6f); fov = 60f; }
            else if (s < 1.86f) { float e = Ease(0.95f, 1.86f, s); eye = home - _toThem * 2.9f + side * 1.6f + Vector3.up * (4.5f + 0.3f * e); look = _m + Vector3.up * (2.2f - 0.4f * e); fov = 66f; }
            else if (s < 2.6f) { float e = Ease(1.86f, 2.6f, s); eye = marks[0] - _toThem * 1.5f + side * (1.0f * (count > 1 ? Mathf.Sign(Vector3.Dot(_m - marks[0], side)) : 1f)) + Vector3.up * 0.45f; look = marks[0] + Vector3.up * (4.6f - 0.4f * e); fov = 72f; }
            else { float e = (s - 2.6f) / (ATTACKS - 2.6f); eye = _m - _toThem * (1.4f + 0.9f * count * 0.5f) + Vector3.up * (10.5f - 4.6f * e * e); look = _m - _toThem * 0.4f; fov = 64f; roll = 9f * e; }
        }

        // One over each of them; and a few more, for the look of it, where nobody is.
        private void Hang(float s, float down, float drop)
        {
            for (int i = 0; i < fangs.Length; i++)
            {
                if (!fangs[i].gameObject.activeSelf) continue;
                float a = i * 2.4f, d = 2.1f + 0.5f * (i % 3);
                Vector3 at = i < 4 ? marks[i] : _m + new Vector3(Mathf.Sin(a) * d, 0f, Mathf.Cos(a) * d) * (0.75f + 0.25f * count);
                float size = (i < 4 ? 1f : 0.55f) * Rise((s - down - 0.03f * i) / 0.4f), f = Mathf.Clamp01((s - drop) / (ATTACKS - drop)), high = i < 4 ? 4.6f : 5.4f + 0.3f * (i % 3);
                fangs[i].SetPositionAndRotation(at + Vector3.up * (high * (1f - f * f) + 0.05f + 0.05f * Mathf.Sin(s * 60f) * (1f - f) * Ease(drop - 0.3f, drop, s)), Quaternion.Euler(0f, 40f * i + 90f * f, 0f));
                fangs[i].localScale = Vector3.one * Mathf.Max(0.01f, size);
                if (f > 0f && f < 1f) { sparks.transform.position = fangs[i].position + Vector3.up * 1.8f; sparks.Emit(1); }
            }
        }

        private void Mountains(float s)
        {
            if (Next(17, true))
            {
                Sound(far, strike, _m, 1f); Shake(0.16f);
                for (int i = 0; i < fangs.Length; i++)
                {
                    if (!fangs[i].gameObject.activeSelf) continue;
                    Vector3 p = fangs[i].position; fangs[i].gameObject.SetActive(false);
                    shards.transform.position = p + Vector3.up * 0.6f; shards.Emit(i < 4 ? 16 : 6); chunks.transform.position = p + Vector3.up * 0.4f; chunks.Emit(i < 4 ? 20 : 8); puff.transform.position = p + Vector3.up * 0.2f; puff.Emit(i < 4 ? 14 : 5);
                }
                for (int i = 0; i < count && i < 4; i++) { peaks[i].SetPositionAndRotation(marks[i], Quaternion.Euler(0f, 57f * i, 0f)); peaks[i].gameObject.SetActive(true); }
            }
            Stands(); gait.Play("Stamp", 0, 0.999f);
            for (int i = 0; i < count && i < 4; i++) { float g = Rise((s - 0.03f * i) / 0.34f) * (0.62f + 0.4f * girth); peaks[i].localScale = new Vector3(g, Mathf.Max(0.01f, g * 1.04f), g); }
            float back = Mathf.Min(3.4f, _dist - 3.4f);          // (this side of it, and over its head)
            roll = 0f;
            eye = _m - _toThem * (back - 0.25f * s) + _r * (0.7f + 0.5f * s) + Vector3.up * (2.7f + 0.35f * count); look = _m + Vector3.up * 0.7f; fov = 68f;
        }

        private void Goes(float k)
        {
            k = Mathf.Clamp01(k);
            gait.Play("Turn", 0, k * 0.999f);
            float turn = Ease(0.02f, 0.52f, k), w = Mathf.Max(0f, k - 0.30f) / 0.70f;
            Vector3 way = Quaternion.AngleAxis(180f * turn, Vector3.up) * ahead;
            beast.SetPositionAndRotation(home + Vector3.up * 0.09f + _r * (0.7f * Mathf.Sin(turn * Mathf.PI)) - ahead * (4.4f * w * w), Quaternion.LookRotation(way));
            for (int i = 0; i < count && i < 4; i++) peaks[i].localScale = Vector3.one * Mathf.Max(0.01f, (0.62f + 0.4f * girth) * (1f - Ease(0.20f, 0.42f, k)));
            if (Next(18, true)) { Sound(far, wind, home, 1f); blizzard.transform.position = Q(0f, 1.3f, -4.2f); blizzard.Play(); }
            for (int i = 0; i < 6; i++) if (Next(19 + i, k > 0.10f + 0.135f * i)) Tread(feet[(i * 3 + 1) % 4].position, 0.9f - 0.13f * i);
            if (k > 0.45f) { veil.transform.position = Q(0f, 1.4f, -1.2f); veil.Emit(1); }
            if (k > 0.93f && beast.gameObject.activeSelf) beast.gameObject.SetActive(false);
            if (Next(25, k > 0.85f)) { blizzard.Stop(); drift.Stop(); }
            float e = Ease(0f, 1f, k);
            eye = Q(0.9f - 0.6f * e, 1.15f - 0.35f * e, 4.9f); look = Q(0f, 1.9f - 0.3f * e, -0.6f - 1.2f * e); fov = 58f;
        }

        // A minion's: a splinter of it each.
        private void Shard()
        {
            float k = Mathf.Clamp01(t / tHit);
            if (Next(0, true)) { Sound(near, falls, _m + Vector3.up, 0.5f); for (int i = 0; i < count && i < 4; i++) fangs[i].gameObject.SetActive(true); }
            for (int i = 0; i < count && i < 4 && _on < 2; i++) { fangs[i].SetPositionAndRotation(marks[i] + Vector3.up * (3.6f * (1f - k * k)), Quaternion.Euler(0f, 90f * k, 0f)); fangs[i].localScale = Vector3.one * (0.5f * Mathf.Min(1f, k * 5f)); }
            if (Next(1, t >= tHit))
            {
                Sound(near, strike, _m, 0.5f);
                for (int i = 0; i < count && i < 4; i++) { fangs[i].gameObject.SetActive(false); peaks[i].SetPositionAndRotation(marks[i], Quaternion.identity); peaks[i].gameObject.SetActive(true); chunks.transform.position = marks[i] + Vector3.up * 0.4f; chunks.Emit(9); shards.transform.position = marks[i] + Vector3.up * 0.4f; shards.Emit(6); }
            }
            if (_on > 1) for (int i = 0; i < count && i < 4; i++) peaks[i].localScale = Vector3.one * Mathf.Max(0.01f, 0.42f * Rise((t - tHit) / 0.2f) * (1f - Ease(tHit + 0.35f, tHit + 0.58f, t)));
        }
    }
}
