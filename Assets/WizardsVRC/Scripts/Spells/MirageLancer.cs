using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Mirage Lancer: a charge of heavy cavalry (Tools/blender/spells/mirage_lancer.py, Editor/Spells/MirageLancerBuilder.cs).
    ///   arrival   the lists; hooves, out of the haze. It's an armadillo on a hobby horse, and his squire, who has a coconut
    ///   display   some practice. The dummy wins. The squire puts his head back on straight; and the lance gets longer, and longer
    ///   attack    clip-clop, clip-clop; there goes their shield; and up he goes, over the top
    ///   result    he's rather heavy, and he's round by then
    ///   exit      home on the second bounce. A bow. (Clop)
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class MirageLancer : UdonSharpBehaviour
    {
        public const int CARD = 161, SEGS = 6, SHARDS = 8;
        public const float ARRIVES = 3.6f, ATTACKS = 3.0f, LANDS = 1.7f, GOES = 3.2f, QUICK = 0.95f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform lists, tentL, tentR, flagL, flagR, post, arm, knight, helm, nag, grip, squire, lance, ball, ward;
        public Transform[] segs, shards;
        public Vector3[] segAt, shardAt;
        public Animator rides, claps;
        public ParticleSystem haze, dust, glass, stars, birds, bangs;
        public AudioSource fx, air;
        public AudioClip clip, clop, fanfare, knock, whirl, clout, birdies, squeak, visor, neigh, slide, pop, twang, whee, bonk, bounce, flump;

        private Vector3 _x, _to, _side, _from, _stop, _w, _dir;
        private float _far, _big, _spin;
        private int _n, _beat;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.70f + 0.42f * girth;
            _w = marks[0] - _to * (0.62f + 0.42f * girth) + Vector3.up * (0.95f * girth); _from = R(-1.85f, 0.095f, 0.34f); _stop = _w - _to * 3.25f; _stop.y = home.y; _dir = _stop - _from; _dir.y = 0f; _dir = _dir.normalized;
            _n = 0; _beat = -1; roll = 0f; _spin = 0f; rides.speed = 0f; claps.speed = 0f;
            lists.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); lists.gameObject.SetActive(!small); knight.gameObject.SetActive(false); squire.gameObject.SetActive(false); lance.gameObject.SetActive(false); ball.gameObject.SetActive(false); ward.gameObject.SetActive(false); arm.localRotation = Quaternion.identity;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.48f, tEnd - 0.03f, t); }
        private void Lists()
        {
            float off = Off(); lists.localScale = new Vector3(1f, Mathf.Max(0.01f, off), 1f) * Mathf.Max(0.01f, Ez(0f, 0.35f, t) * Ez(0f, 0.3f, off)); float a = Up((t - 0.15f) / 0.8f), b = Up((t - 0.32f) / 0.8f); tentL.localScale = new Vector3(a, a, a) + Vector3.one * 0.01f; tentR.localScale = new Vector3(b, b, b) + Vector3.one * 0.01f; post.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.4f) / 0.6f));
            flagL.localRotation = Quaternion.Euler(0f, 24f * Mathf.Sin(t * 3.1f), 4f * Mathf.Sin(t * 5f)); flagR.localRotation = Quaternion.Euler(0f, 24f * Mathf.Sin(t * 3.1f + 0.8f), 4f * Mathf.Sin(t * 5f + 1f));
        }
        private void Knight(string c, float k, Vector3 at, Vector3 face, float s) { knight.gameObject.SetActive(s > 0.02f); knight.SetPositionAndRotation(at, Quaternion.LookRotation(face)); knight.localScale = Vector3.one * Mathf.Max(0.01f, s); rides.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Squire(string c, float k, Vector3 at, Vector3 face, float s) { squire.gameObject.SetActive(s > 0.02f); squire.SetPositionAndRotation(at, Quaternion.LookRotation(face)); squire.localScale = Vector3.one * Mathf.Max(0.01f, s); claps.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        // rounds: how many times they've been all the way round it; two hooves to a round.
        private void Hooves(float rounds, float v) { int b = (int)((rounds - 0.2f) * 2f); if (b == _beat || rounds < 0.2f) return; _beat = b; Go(b % 2 == 0 ? clip : clop, squire.position + Vector3.up * 0.3f, v); dust.transform.position = squire.position; dust.Emit(1); }
        // ext: how far out it is (0 to 1); bend: degrees, a length; s: how much of it there is.
        private void Lance(Vector3 at, Vector3 d, float ext, float bend, float s)
        {
            lance.gameObject.SetActive(s > 0.02f); if (s <= 0.02f) return; lance.SetPositionAndRotation(at, Quaternion.LookRotation(d)); lance.localScale = new Vector3(s, s, 1f);
            for (int k = 1; k < SEGS; k++) { float e = Up(ext * 5f - (k - 1)); segs[k].localPosition = segAt[k] + new Vector3(0f, 0f, 0.42f * e); segs[k].localRotation = Quaternion.Euler(bend, 0f, 0f); }
        }
        private void Ball(Vector3 at, float turn, Vector3 along, float s) { ball.gameObject.SetActive(s > 0.02f); ball.SetPositionAndRotation(at, Quaternion.AngleAxis(turn, Vector3.Cross(Vector3.up, along)) * Quaternion.LookRotation(along)); ball.localScale = Vector3.one * Mathf.Max(0.01f, s); }

        public void Play()
        {
            if (small) { Quick(); return; }
            Lists();
            if (t < tShow) Arrives();
            else if (t < tHold) Practises(t - tShow);
            else if (t < tGo) { Knight("Ready", ((t - tHold) / 0.6f) % 1f, _from, _dir, 1f); Lance(grip.position, _dir, 1f, 2.2f + 0.5f * Mathf.Sin(t * 5f), 1f); Squire("Hold", (t - tHold) % 1f, Under(), -_dir, 1f); }
            else if (t < tHit) Charges(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Bows(t - tHit - LANDS);
        }

        private Vector3 Under() { Vector3 p = _from + _dir * 2.35f; p.y = home.y + 0.07f; return p; }

        private void Arrives()
        {
            if (Cue(0, t > 0.12f)) { air.transform.position = R(0f, 1.5f, -1.5f); air.PlayOneShot(fanfare, 1f); }
            float x = Mathf.Lerp(-3.1f, -0.95f, Mathf.Clamp01((t - 1.0f) / 2.5f)), go = (t - 1.0f) / 0.42f; bool still = t > 3.5f; Vector3 at = R(x, 0.095f, 0.30f);
            if (t < 1.85f && Mathf.Repeat(t * 24f, 1f) < 0.6f) { haze.transform.position = R(-2.15f + 0.45f * Mathf.Sin(t * 31f), 0.35f + 0.55f * Mathf.Abs(Mathf.Sin(t * 47f)), 0.30f + 0.45f * Mathf.Cos(t * 23f)); haze.Emit(1); }
            float s = Ez(1.15f, 1.35f, t); Knight(still ? "Ready" : "Trot", still ? 0f : Mathf.Repeat(go, 1f), at, _x, s); Squire(still ? "Stand" : "Clop", still ? 0f : Mathf.Repeat(go, 1f), R(x - 0.80f, 0.095f, 0.42f), _x, s); Lance(grip.position, _x + Vector3.up * 0.05f, 0f, 0f, s);
            if (t > 0.35f && !still) Hooves(t / 0.42f, Mathf.Lerp(0.5f, 1f, Ez(0.4f, 1.6f, t)));
            if (t < 2.05f) { float e = Ez(0f, 2.05f, t); eye = R(1.75f - 0.35f * e, 0.52f, 1.15f); look = R(-1.6f, 0.72f, 0.20f); fov = 56f; } else { float e = Ez(2.05f, ARRIVES, t); eye = R(-1.35f + 0.55f * e, 0.80f, 3.15f); look = R(x - 0.30f, 0.55f, 0.30f); fov = 48f; }
        }

        private void Practises(float s)
        {
            if (_n < 1) _n = 1;
            if (Cue(1, s > 0.62f)) { Go(knock, arm.position, 1f); Go(whirl, arm.position, 1f); bangs.transform.position = R(1.14f, 1.12f, 0.40f); bangs.Emit(1); }
            if (Cue(2, s > 1.02f)) { Go(clout, helm.position, 1f); stars.transform.position = helm.position; stars.Emit(8); }
            if (Cue(3, s > 1.45f)) Go(birdies, helm.position, 1f);
            if (Cue(4, s > 2.16f)) Go(squeak, helm.position, 1f);
            if (Cue(5, s > 2.86f)) Go(visor, helm.position, 1f);
            if (Cue(6, s > 3.14f)) Go(neigh, nag.position, 1f);
            for (int k = 0; k < 5; k++) if (Cue(7 + k, s > 3.58f + 0.23f * k)) Go(slide, lance.position + _dir * (1.0f + 0.42f * k), 0.8f + 0.05f * k);
            // The dummy: a knock, and round it comes.
            float w = s - 0.62f, turn = w < 0f ? 0f : w < 0.40f ? 152f * Mathf.Pow(w / 0.40f, 0.85f) : 152f + 620f * (1f - Mathf.Exp(-1.5f * (w - 0.40f))); arm.localRotation = Quaternion.Euler(0f, turn, 0f);
            if (s < 1.88f)
            {
                float x = s < 0.62f ? Mathf.Lerp(-0.95f, 0.02f, s / 0.62f) : Mathf.Lerp(0.02f, 1.02f, Ez(0.45f, 1.05f, s) * 1.35f - 0.35f); x = s < 0.62f ? x : Mathf.Max(0.02f, x); Vector3 at = R(x, 0.095f, 0.30f); if (s < 0.80f) { Knight("Trot", Mathf.Repeat(s / 0.36f, 1f), at, _x, 1f); Hooves(s / 0.36f + 20f, 1f); } else Knight("Clout", (s - 0.58f) / 1.3f, at, _x, 1f);
                Lance(grip.position, _x + Vector3.up * (0.03f + (s > 1.0f ? -0.55f * Ez(1.0f, 1.2f, s) : 0f)), 0f, 0f, 1f); float follow = Mathf.Min(x - 0.80f, 0.12f); Squire(s < 0.90f ? "Clop" : "Stand", s < 0.90f ? Mathf.Repeat(s / 0.36f, 1f) : (s - 0.9f) % 1f, R(follow, 0.095f, 0.46f), _x, 1f);
            }
            else if (s < 3.08f)
            {
                float k = (s - 1.88f) / 1.2f; Vector3 at = R(1.02f, 0.095f, 0.30f), by = R(0.98f, 0.095f, 0.80f); float hop = Ez(0.04f, 0.13f, k) - Ez(0.50f, 0.60f, k); Knight(k < 0.12f ? "Dazed" : "Steady", k < 0.12f ? Mathf.Repeat(s, 1f) : k, at, _x, 1f); if (k < 0.12f) { helm.localRotation = Quaternion.Euler(0f, 180f, 0f); }
                Squire("Fix", k, by + Vector3.up * (0.44f * hop) - ahead * (0.16f * hop), -ahead + _x * 0.15f, 1f); Lance(grip.position, _x - Vector3.up * (0.52f * (1f - Ez(0.6f, 0.8f, k))), 0f, 0f, 1f);
                if (k < 0.2f && Mathf.Repeat(t * 9f, 1f) < 0.3f) { birds.transform.position = helm.position + Vector3.up * 0.30f + _x * (0.22f * Mathf.Sin(t * 9f)) + ahead * (0.22f * Mathf.Cos(t * 9f)); birds.Emit(1); }
            }
            else
            {
                float ext = Mathf.Clamp01((s - 3.58f) / 1.15f); Knight("Ready", Mathf.Repeat((s - 3.08f) / 0.6f, 1f), _from, _dir, 1f); Lance(grip.position, _dir, ext, (2.6f + 1.2f * Mathf.Sin(s * 9f) * (1f - Ez(4.6f, 4.8f, s))) * ext * ext * (1f - 0.2f * Ez(4.6f, 4.75f, s)), 1f);
                Vector3 by = _from - _dir * 0.55f + Vector3.Cross(Vector3.up, _dir) * 0.45f; float run = Ez(4.05f, 4.62f, s); Vector3 at = Vector3.Lerp(by, Under(), run); at.y = home.y + 0.08f; if (run <= 0f) Squire("Stand", s % 1f, at, _dir, 1f); else if (run < 1f) Squire("Sprint", Mathf.Repeat(s / 0.3f, 1f), at, Under() - by, 1f); else Squire("Hold", s % 1f, at, -_dir, 1f);
            }
            if (s < 1.10f) { float j = s > 1.0f ? 0.05f : 0f; eye = R(0.15f + 0.45f * Ez(0f, 1f, s), 0.88f + j, 3.25f); look = R(0.10f + 0.70f * Ez(0.2f, 1f, s), 0.72f, 0.20f); fov = 48f; }
            else if (s < 1.88f) { eye = R(2.15f, 1.05f, 1.55f); look = R(1.02f, 0.82f, 0.30f); fov = 46f; }
            else if (s < 3.08f) { eye = R(2.0f, 1.08f, 1.95f); look = R(1.0f, 0.80f, 0.42f); fov = 42f; }
            else if (s < 3.55f) { eye = _from + _dir * 1.75f + Vector3.Cross(Vector3.up, _dir) * 0.55f + Vector3.up * 0.72f; look = _from + Vector3.up * 0.72f; fov = 44f; }
            else { float e = Ez(3.55f, 4.9f, s); Vector3 r = Vector3.Cross(Vector3.up, _dir); eye = _from + _dir * (1.2f + 0.7f * e) - r * (2.0f + 1.0f * e) + Vector3.up * 0.95f; look = _from + _dir * (0.35f + 1.05f * e) + Vector3.up * 0.55f; fov = 54f; }
        }

        private void Charges(float s)
        {
            if (_n < 12) _n = 12;
            if (Cue(12, s > 0.92f)) { glass.transform.position = _w; glass.Emit(4); }
            if (Cue(13, s > 1.42f)) { Go(pop, _w, 1f); glass.transform.position = _w; glass.Emit(18); }
            if (Cue(14, s > 1.50f)) Go(twang, _w, 1f);
            if (Cue(15, s > 2.02f)) Go(whee, _w + Vector3.up * 2f, 1f);
            float u = Mathf.Clamp01((s - 0.30f) / 1.12f); u = u * (0.55f + 0.45f * u); Vector3 at = Vector3.Lerp(_from, _stop, u); at.y = Mathf.Lerp(_from.y, home.y + 0.02f, Ez(0.5f, 0.7f, u)); Vector3 face = Vector3.Slerp(_dir, _to, Ez(0.4f, 1f, u));
            float form = Up((s - 0.90f) / 0.35f), broke = Mathf.Clamp01((s - 1.42f) / 0.55f); ward.gameObject.SetActive(form > 0.02f && broke < 1f); ward.SetPositionAndRotation(_w, Quaternion.LookRotation(-_to)); ward.localScale = Vector3.one * (1.25f * _big * Mathf.Max(0.01f, form));
            for (int k = 0; k < SHARDS; k++) { Vector3 d = shardAt[k]; shards[k].localPosition = d + new Vector3(d.x * 3.2f, d.y * 2.6f + 0.5f - 1.9f * broke, -1.3f - 0.3f * (k % 3)) * broke; shards[k].localRotation = Quaternion.Euler(broke * (260f + 40f * k), broke * 190f * (k % 2 == 0 ? 1f : -1f), broke * 120f); shards[k].localScale = Vector3.one * (1f - 0.8f * broke); }
            if (s < 1.42f)
            {
                if (s < 0.30f) Knight("Ready", s / 0.6f, _from, _dir, 1f); else { Knight("Charge", Mathf.Repeat((s - 0.30f) / 0.30f, 1f), at, face, 1f); Hooves((s - 0.30f) / 0.30f + 40f, 1f); }
                Vector3 aim = Vector3.Slerp(_dir, (_w - grip.position).normalized, Ez(0.35f, 1f, u)); Lance(grip.position, aim, 1f, 2.2f * (1f - Ez(0.3f, 1f, u)) + 0.6f * Mathf.Sin(s * 40f) * u, 1f);
                Vector3 r = Vector3.Cross(Vector3.up, _dir), b = Vector3.Lerp(Under(), at - face * 0.95f + r * 0.35f, Ez(0f, 0.45f, s)); b.y = at.y; Squire(s < 0.30f ? "Hold" : "Sprint", Mathf.Repeat(s / 0.30f, 1f), b, s < 0.12f ? -_dir : face, 1f);
            }
            else
            {
                // Up and over, on the end of it.
                float v = Mathf.Clamp01((s - 1.42f) / 0.62f), th = Mathf.Lerp(12f, 98f, v * v * (1.7f - 0.7f * v)) * Mathf.Deg2Rad, bend = Mathf.Sin(v * Mathf.PI), l = 3.1f * (1f - 0.26f * bend); Vector3 hand = _w + (-_to * Mathf.Cos(th) + Vector3.up * Mathf.Sin(th)) * l; Squire("Stand", s % 1f, _stop - _to * 1.0f + _side * 0.35f, _to, 1f);
                if (v < 1f) { Knight("Vault", v, hand - Vector3.up * 0.55f, _to, 1f); Vector3 d = Quaternion.AngleAxis(-34f * bend, Vector3.Cross(Vector3.up, _to)) * (_w - hand); Lance(hand, d, 1f, 14f * bend, 1f); }
                else
                {
                    knight.gameObject.SetActive(false); Lance(hand, _w - hand, 1f - Ez(2.04f, 2.3f, s), 0f, 1f - Ez(2.15f, 2.32f, s)); float f = Mathf.Clamp01((s - 2.04f) / (ATTACKS - 2.04f)); Vector3 a = _w + Vector3.up * 3.1f - _to * 0.4f, top = marks[0] + Vector3.up * (1.78f * girth + 0.24f);
                    Vector3 p = Vector3.Lerp(a, top, f); p.y = f < 0.42f ? Mathf.Lerp(a.y, Mathf.Max(a.y, top.y) + 0.9f, 1f - (1f - f / 0.42f) * (1f - f / 0.42f)) : Mathf.Lerp(Mathf.Max(a.y, top.y) + 0.9f, top.y, (f - 0.42f) * (f - 0.42f) / (0.58f * 0.58f)); _spin = 900f * f; Ball(p, _spin, _to, Up((s - 2.04f) / 0.2f));
                }
            }
            if (s < 0.34f) { eye = _from + _dir * 1.75f + Vector3.Cross(Vector3.up, _dir) * 0.55f + Vector3.up * 0.60f; look = _from + Vector3.up * 0.75f; fov = 46f; }
            else if (s < 0.98f) { Vector3 r = Vector3.Cross(Vector3.up, _dir); eye = at - r * 2.6f + _dir * 0.55f + Vector3.up * 0.52f; look = at - _dir * 0.10f + Vector3.up * 0.58f; fov = 56f; }
            else { float e = Ez(0.98f, ATTACKS, s); eye = _w - _to * (3.0f + 0.4f * girth) + _side * (3.4f + 0.5f * girth) + Vector3.up * (0.35f + 0.5f * e); look = _w - _to * (1.1f * (1f - e)) + Vector3.up * (0.35f + 1.15f * Ez(1.5f, 2.2f, s) + 0.25f * girth); fov = 64f; }
        }

        private void Lands(float s)
        {
            Vector3 top = marks[0] + Vector3.up * (1.78f * girth + 0.24f);
            if (Cue(16, true) || _n < 17) { _n = 17; Go(bonk, top, 1f); stars.transform.position = top - Vector3.up * 0.2f; stars.Emit(16); bangs.transform.position = top; bangs.Emit(2); }
            if (Cue(17, s > 0.45f)) Go(birdies, top, 1f);
            if (Cue(18, s > 0.78f)) { Go(bounce, marks[0] - _to * 2.4f, 1f); dust.transform.position = marks[0] - _to * 2.4f; dust.Emit(6); }
            if (Cue(19, s > 1.36f)) { Go(bounce, home, 0.8f); dust.transform.position = marks[0] - _to * 5.0f; dust.Emit(5); }
            ward.gameObject.SetActive(false); lance.gameObject.SetActive(false); knight.gameObject.SetActive(false);
            Vector3 a = marks[0] - _to * 2.4f + Vector3.up * 0.28f, b = marks[0] - _to * 5.0f + Vector3.up * 0.28f, c = R(0f, 0.37f, 0.55f), p; float u; if (s < 0.06f) p = top; else if (s < 0.78f) { u = (s - 0.06f) / 0.72f; p = Vector3.Lerp(top, a, u) + Vector3.up * (1.3f * 4f * u * (1f - u)); } else if (s < 1.36f) { u = (s - 0.78f) / 0.58f; p = Vector3.Lerp(a, b, u) + Vector3.up * (0.95f * 4f * u * (1f - u)); } else { u = (s - 1.36f) / 0.40f; p = Vector3.Lerp(b, c, u) + Vector3.up * (0.45f * 4f * u * (1f - u)); }
            float sq = s < 0.12f ? 0.25f * (1f - s / 0.12f) : 0f; Ball(p, 180f - 620f * s, _to, 1f); ball.localScale = new Vector3(1f + sq, 1f - sq, 1f + sq); Squire("Stand", s % 1f, _stop - _to * 1.0f + _side * 0.35f, _to, 1f);
            if (s < 1.5f && Mathf.Repeat(t * 11f, 1f) < 0.4f) { birds.transform.position = marks[0] + Vector3.up * (1.78f * girth + 0.18f) + (_side * Mathf.Sin(t * 8f) + _to * Mathf.Cos(t * 8f)) * (0.34f * girth); birds.Emit(1); }
            float j = 0.09f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 64f); roll = j * 12f; eye = _w - _to * (3.0f + 0.4f * girth) + _side * (3.4f + 0.5f * girth) + Vector3.up * (0.85f + j); look = _w - _to * (1.6f * Ez(0.1f, 1.2f, s)) + Vector3.up * (1.50f + 0.25f * girth - 0.75f * Ez(0.1f, 1.1f, s)); fov = 64f;
        }

        private void Bows(float s)
        {
            roll = 0f; if (_n < 20) _n = 20;
            if (Cue(20, s > 0.50f)) { Go(flump, R(0f, 0.3f, 0.55f), 1f); haze.transform.position = R(0f, 0.4f, 0.55f); haze.Emit(7); }
            if (Cue(21, s > 1.02f)) Go(visor, helm.position, 0.7f);
            if (Cue(22, s > 2.13f)) Go(clop, squire.position + Vector3.up * 0.3f, 1f);
            Vector3 at = R(0f, 0.095f, 0.55f); if (s < 0.50f) { float u = s / 0.5f; Ball(R(0.25f * Mathf.Sin(u * 3f), 0.37f, 0.55f), 500f * (1f - u) * (1f - u), ahead, 1f); } else ball.gameObject.SetActive(false);
            Knight(s < 2.2f ? "Bow" : "Ready", s < 2.2f ? (s - 0.55f) / 1.6f : 0f, at, ahead + _x * 0.35f, s < 0.5f ? 0f : Up((s - 0.5f) / 0.3f) * Ez(0.02f, 0.3f, Off()));
            if (s < 0.95f) { Vector3 a = R(1.7f, 0.08f, 1.9f), b = R(0.72f, 0.09f, 0.72f); Squire("Clop", Mathf.Repeat(s / 0.36f, 1f), Vector3.Lerp(a, b, s / 0.95f), b - a, 1f); } else Squire(s < 1.38f ? "Stand" : "Last", s < 1.38f ? 0f : (s - 1.38f) / 1.4f, R(0.72f, 0.09f, 0.72f), Vector3.Slerp(-_x - ahead * 0.2f, ahead - _x * 0.1f, Ez(0.95f, 1.2f, s)), Ez(0.02f, 0.3f, Off()));
            float e = Ez(0f, GOES, s); eye = R(0.45f - 0.1f * e, 0.82f, 3.25f + 0.4f * e); look = R(0.30f, 0.62f, 0.5f); fov = 48f;
        }

        // A minion's: just the lance, and what it does to a shield.
        private void Quick()
        {
            float after = t - tHit; Vector3 a = home + Vector3.up * 0.95f; Vector3 d = (_w - a).normalized; if (Cue(0, true)) { Go(clip, home, 0.5f); }
            if (Cue(1, t > 0.22f)) Go(clop, home, 0.5f); if (Cue(2, t > 0.44f)) Go(slide, home, 0.5f);
            float gap = Mathf.Max(0f, (_w - a).magnitude - 3.1f), u = Mathf.Clamp01(t / tHit); Lance(a + d * (gap * u * u), d, Mathf.Clamp01(t / (tHit * 0.8f)), 0f, Mathf.Clamp01(t * 10f) * (1f - Ez(0.30f, 0.55f, after)));
            if (Cue(3, after >= 0f)) { Go(pop, _w, 0.5f); Go(bonk, _w, 0.35f); glass.transform.position = _w; glass.Emit(10); stars.transform.position = _w; stars.Emit(5); }
        }
    }
}
