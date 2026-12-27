using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Titan of Legends: your move (Tools/blender/spells/titan_of_legends.py, Editor/Spells/TitanOfLegendsBuilder.cs).
    ///   arrival   the top of a mountain. A titan, thinking; something's had time to nest on him. It's a dormouse that he's playing
    ///   display   he has it! A mountain, two across. He folds his arms. The dormouse pushes a pawn. Now, let's see... He sees
    ///   attack    he's taking it very well. No, he isn't: over goes the table
    ///   result    the pieces come down on everybody; and then the table
    ///   exit      a pat on the head. He's got another table somewhere. Best of three
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class TitanOfLegends : UdonSharpBehaviour
    {
        public const int CARD = 171, MOST = 4, PIECES = 12;
        public const float ARRIVES = 3.6f, ATTACKS = 3.0f, LANDS = 2.2f, GOES = 4.2f, QUICK = 0.95f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform terrace, titan, head, handR, dormouse, table, pieces;
        public Transform[] columns, legs, braziers, piece;
        public Animator broods, schemes;
        public ParticleSystem dust, grit, steam, embers, chips, sweat, bangs;
        public AudioSource fx, air;
        public AudioClip wind, rise, tap, hmm, tok, ha, scoot, tk, squeak, what, tremble, flip, over, crash, fall, pat, sigh, drag;

        private Vector3 _x, _to, _side, _mid, _at;
        private float _far, _wide, _big;
        private int _n, _many;
        private Vector3[] _from = new Vector3[PIECES];
        // Where the pieces stand at first, on the board (x, z).
        private float[] _px = { 0.1025f, -0.5125f, 0.7175f, 0.3075f, -0.3075f, 0.5125f, -0.7175f, -0.1025f, 0.7175f, -0.5125f, -0.3075f, -0.5125f }, _pz = { 0.1025f, -0.5125f, -0.5125f, -0.5125f, -0.3075f, -0.1025f, 0.5125f, 0.5125f, 0.1025f, 0.3075f, 0.3075f, 0.1025f };
        private int[] _falls = { 3, 1, 2, 5 };     // (who gets which)

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _many = Mathf.Min(count, MOST); _mid = Vector3.zero; for (int i = 0; i < _many; i++) _mid += marks[i]; _mid /= Mathf.Max(1, _many); _wide = 0f; for (int i = 0; i < _many; i++) _wide = Mathf.Max(_wide, Vector3.Distance(marks[i], _mid));
            _to = _mid - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.70f + 0.42f * girth; _at = R(0f, 0.18f, -1.05f);
            _n = 0; roll = 0f; broods.speed = 0f; schemes.speed = 0f; terrace.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); terrace.gameObject.SetActive(!small); titan.gameObject.SetActive(!small); dormouse.gameObject.SetActive(false); table.gameObject.SetActive(!small);
            pieces.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); pieces.gameObject.SetActive(true); for (int k = 0; k < PIECES; k++) piece[k].localScale = Vector3.one * 0.001f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.55f, tEnd - 0.03f, t); }
        private void Terrace()
        {
            float off = Off(), s = Mathf.Max(0.01f, Ez(0f, 0.4f, t) * Ez(0f, 0.3f, off)); terrace.localScale = new Vector3(s, s * off, s); for (int i = 0; i < columns.Length; i++) columns[i].localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.15f - 0.12f * i) / 0.8f)), 1f); for (int i = 0; i < 2; i++) { legs[i].localScale = new Vector3(1f, Mathf.Max(0.01f, Ez(0.35f, 0.7f, t)), 1f); braziers[i].localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.5f) / 0.5f)); }
            if (off >= 1f && t > 0.7f && Mathf.Repeat(t * 7f, 1f) < 0.25f) { embers.transform.position = R(Mathf.Repeat(t * 3f, 1f) < 0.5f ? -1.75f : 1.75f, 0.92f, 0.95f); embers.Emit(1); }
        }
        private void Titan(string c, float k, Vector3 face) { float s = Ez(0f, 0.3f, Off()) * Ez(0.2f, 0.75f, t); titan.gameObject.SetActive(s > 0.02f); titan.SetPositionAndRotation(_at - Vector3.up * (2.2f * (1f - Ez(0.25f, 0.95f, t))), Quaternion.LookRotation(face)); titan.localScale = Vector3.one * Mathf.Max(0.01f, s); broods.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Mouse(string c, float k, Vector3 at, Vector3 face, float s) { dormouse.gameObject.SetActive(s > 0.02f); dormouse.SetPositionAndRotation(at, Quaternion.LookRotation(face)); dormouse.localScale = Vector3.one * Mathf.Max(0.01f, s); schemes.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private Vector3 Board(float x, float z) { return R(x, 0.905f, 0.42f + z); }
        // Everything where it stands. s: how much of it there is; moved: his mountain, on its way; nudge: the pawn, ditto; jump: how it's all rattling.
        private void Game(float s, float lifted, float nudge, float jump)
        {
            table.SetPositionAndRotation(R(0f, 0.695f, 0.42f) + Vector3.up * (0.4f * (1f - s) + 0.012f * jump * Mathf.Sin(t * 71f)), Quaternion.LookRotation(ahead)); table.localScale = Vector3.one * Mathf.Max(0.01f, s); float up = 0.695f;
            for (int k = 0; k < PIECES; k++)
            {
                Vector3 p = Board(_px[k], k == 0 ? Mathf.Lerp(0.1025f, -0.1025f, nudge) : _pz[k]); if (k == 3) { Vector3 b = Board(-0.1025f, -0.3075f); if (lifted > 0f) p = lifted >= 1f ? b : handR.position - Vector3.up * 0.40f; }
                p += Vector3.up * (0.05f * jump * Mathf.Abs(Mathf.Sin(t * 47f + k * 1.7f)) + up * 0f); _from[k] = p; piece[k].SetPositionAndRotation(p, Quaternion.LookRotation(ahead) * Quaternion.Euler(5f * jump * Mathf.Sin(t * 53f + k), 25f * k, 5f * jump * Mathf.Cos(t * 59f + k))); piece[k].localScale = Vector3.one * Mathf.Max(0.001f, s * Up((t - 0.75f - 0.04f * k) / 0.35f));
            }
        }
        private Vector3 Nest() { return head.position + head.up * 0.72f; }

        public void Play()
        {
            if (small) { Quick(); return; }
            Terrace();
            if (t < tShow) Arrives();
            else if (t < tHold) Plays(t - tShow);
            else if (t < tGo) { Titan("Shake", ((t - tHold) / 0.4f) % 1f, ahead); Game(1f, 1f, 1f, 1f); Mouse("Bye", 0.9f, Board(0.1025f, 0.23f), -ahead, 1f); }
            else if (t < tHit) Flips(t - tGo);
            else if (t < tHit + LANDS) Falls(t - tHit);
            else Again(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.05f)) { air.transform.position = R(0f, 3f, -2f); air.PlayOneShot(wind, 1f); Go(rise, home, 1f); }
            if (Cue(1, t > 1.42f)) Go(tap, Board(-0.6f, -0.3f), 1f);
            if (Cue(2, t > 1.95f)) Go(hmm, head.position, 1f);
            if (Cue(3, t > 2.60f)) Go(tap, Board(-0.6f, -0.3f), 1f);
            if (Cue(4, t > 3.02f)) Go(squeak, Board(0.1f, 0.5f), 1f);
            if (t > 0.1f && t < 0.9f && Mathf.Repeat(t * 21f, 1f) < 0.5f) { dust.transform.position = R(2.4f * Mathf.Sin(t * 41f), 0.2f, 2.0f * Mathf.Cos(t * 37f)); dust.Emit(1); }
            Titan("Think", Mathf.Repeat((t - 1.18f) / 2f + 1f, 1f), ahead); Game(Ez(0.55f, 0.85f, t), 0f, 0f, 0f); Mouse("Wait", Mathf.Repeat(t, 1f), Board(0.1025f, 0.36f), -ahead, Ez(1.0f, 1.2f, t));
            if (t < 1.35f) { float e = Ez(0f, 1.35f, t); eye = R(-1.3f + 0.4f * e, 1.0f + 0.3f * e, 5.2f); look = R(0f, 1.8f, -0.9f); fov = 64f; } else if (t < 2.55f) { float e = Ez(1.35f, 2.55f, t); eye = R(-0.85f + 0.2f * e, 1.75f, 2.35f); look = R(0f, 1.75f, -0.75f); fov = 54f; } else { float e = Ez(2.55f, ARRIVES, t); eye = R(1.15f - 0.15f * e, 1.35f, 1.75f - 0.15f * e); look = R(0.02f, 1.10f, 0.35f); fov = 50f; }
        }

        private void Plays(float s)
        {
            if (_n < 5) _n = 5;
            if (Cue(5, s > 1.00f)) { Go(tok, Board(-0.10f, -0.31f), 1f); grit.transform.position = Board(-0.10f, -0.31f); grit.Emit(5); }
            if (Cue(6, s > 1.44f)) Go(ha, head.position, 1f);
            if (Cue(7, s > 1.98f)) Go(scoot, Board(0.1f, 0f), 1f);
            if (Cue(8, s > 2.50f)) { Go(tk, Board(0.1f, -0.1f), 1f); }
            if (Cue(9, s > 3.48f)) { Go(what, head.position, 1f); bangs.transform.position = Nest() + Vector3.up * 0.35f; bangs.Emit(1); }
            if (Cue(10, s > 3.74f)) { air.transform.position = R(0f, 1f, 0.4f); air.PlayOneShot(tremble, 1f); }
            if (Cue(11, s > 4.05f)) Go(squeak, dormouse.position, 1f);
            float shake = Ez(3.75f, 4.9f, s), k = s / 1.6f, lifted = k < 0.36f ? 0f : k < 0.63f ? 0.5f : 1f, nudge = Ez(1.95f, 2.50f, s);
            if (s < 1.6f) Titan("Move", k, ahead); else if (s < 2.55f) Titan("Smug", Mathf.Repeat(s, 1f), ahead); else if (s < 3.75f) Titan("Lean", (s - 2.55f) / 1.2f, ahead); else Titan("Shake", Mathf.Repeat(s / 0.4f, 1f), ahead);
            Game(1f, lifted, nudge, shake); Vector3 m = Board(0.1025f, 0.36f - 0.13f * 0f); float z = Mathf.Lerp(0.36f, 0.24f, Ez(1.75f, 1.95f, s)) - 0.205f * nudge; m = Board(0.1025f, z + 0.20f * Ez(2.6f, 2.8f, s)); if (s < 1.75f) Mouse("Wait", Mathf.Repeat(s, 1f), m, -ahead, 1f); else if (s < 2.65f) Mouse("Push", (s - 1.75f) / 0.9f, m, -ahead, 1f); else if (s < 3.5f) Mouse("Dust", (s - 2.65f) / 0.85f, m, -ahead + _x * 0.4f, 1f); else Mouse("Bye", (s - 3.8f) / 1.2f, m, -ahead + _x * 0.3f, 1f);
            if (shake > 0.2f && Mathf.Repeat(t * 13f, 1f) < 0.55f * shake) { float q = Mathf.Repeat(t * 7f, 1f) < 0.5f ? 1f : -1f; steam.transform.SetPositionAndRotation(head.position + _x * (0.42f * q) + Vector3.up * 0.62f, Quaternion.LookRotation(_x * q + Vector3.up * 0.5f)); steam.Emit(1); }
            if (s < 1.55f) { float e = s / 1.55f; eye = R(-0.95f, 1.70f, 2.15f); look = R(0f, 1.35f + 0.1f * e, -0.3f); fov = 52f; } else if (s < 2.62f) { float e = Ez(1.55f, 2.62f, s); eye = R(0.85f - 0.1f * e, 1.28f, 1.35f); look = R(0.05f, 1.06f, 0.30f); fov = 48f; } else if (s < 3.75f) { float e = Ez(2.62f, 3.75f, s); eye = R(-0.45f, 1.45f, 2.05f - 0.3f * e); look = R(0f, 1.75f, -0.6f); fov = 54f; } else { float e = Ez(3.75f, 5f, s), j = 0.018f * shake * Mathf.Sin(s * 83f); roll = j * 30f; eye = R(0.25f, 1.62f + j, 1.75f - 0.35f * e); look = R(0f, 1.95f, -0.6f); fov = 54f; }
        }

        private Vector3 Lands(int k) { return _mid + _side * ((_wide + 1.5f) * Mathf.Sin(k * 2.7f)) + _to * (1.5f * Mathf.Cos(k * 1.9f)) - Vector3.up * 0.04f; }

        private void Flips(float s)
        {
            if (_n < 12) _n = 12;
            if (Cue(12, s > 0.76f)) { air.transform.position = head.position; air.PlayOneShot(flip, 1f); }
            if (Cue(13, s > 1.10f)) Go(over, Vector3.Lerp(home, _mid, 0.5f) + Vector3.up * 3f, 1f);
            if (Cue(14, s > 0.84f)) { for (int i = 0; i < 6; i++) { dust.transform.position = R(-1.1f + 0.44f * i, 0.8f, 0.3f); dust.Emit(1); } }
            Vector3 face = Vector3.Slerp(ahead, _to, Ez(0.2f, 0.6f, s)); if (s < 0.60f) { Titan("Shake", Mathf.Repeat(s / 0.4f, 1f), ahead); float j = 1f + s; Game(1f, 1f, 1f, j); } else if (s < 1.70f) Titan("Flip", (s - 0.60f) / 1.1f, face); else Titan("Rage", Mathf.Repeat(s / 0.5f, 1f), face);
            // The dormouse has seen this before.
            float h = Mathf.Clamp01((s - 0.42f) / 0.48f); Vector3 a = Board(0.1025f, 0.235f); if (h <= 0f) Mouse("Bye", 0.9f, a, -ahead, 1f); else if (h < 1f) Mouse("Hop", h, Vector3.Lerp(a, Nest(), h) + Vector3.up * (0.75f * 4f * h * (1f - h)), -ahead, 1f); else Mouse("Wait", Mathf.Repeat(t, 1f), Nest(), titan.forward, 1f);
            if (s >= 0.60f)
            {
                // The table: up by his edge of it, and then all of it, end over end, and into the ground behind them.
                float g = Mathf.Clamp01((s - 0.74f) / 0.26f), f = Mathf.Clamp01((s - 1.00f) / (ATTACKS + 0.06f - 1.00f)); Vector3 far = R(0f, 0.695f, 0.42f) + _to * 0.72f; Quaternion q0 = Quaternion.LookRotation(_to) * Quaternion.Euler(78f * g * g, 0f, 0f); Vector3 lift = far + q0 * new Vector3(0f, 0f, -0.72f) + Vector3.up * (0.5f * g * g);
                Vector3 end = _mid + _to * 1.75f + Vector3.up * 0.62f; Quaternion q = Quaternion.LookRotation(_to) * Quaternion.Euler(78f + 732f * f, 0f, 0f); if (f <= 0f) table.SetPositionAndRotation(lift, q0); else table.SetPositionAndRotation(Vector3.Lerp(lift, end, f) + Vector3.up * (3.6f * 4f * f * (1f - f)), q); table.localScale = Vector3.one * (1f + 0.15f * f);
                for (int k = 0; k < PIECES; k++) Flung(k, s);
            }
            if (s < 0.60f) { float j = 0.022f * Mathf.Sin(s * 83f); roll = j * 30f; eye = R(0.10f, 1.75f + j, 1.40f - 0.2f * s); look = R(0f, 2.05f, -0.5f); fov = 56f; } else if (s < 1.46f) { float e = Ez(0.60f, 1.46f, s); roll = 0f; eye = home - _side * 5.0f + _to * (0.3f + 0.5f * e) + Vector3.up * (1.25f + 0.2f * e); look = home + _to * (-0.1f + 0.7f * e) + Vector3.up * (1.45f + 0.65f * e); fov = 62f; } else Front(Ez(1.46f, ATTACKS, s) * 0.5f, 0f);
        }

        // Which of them it's coming down on; -1: nobody.
        private int Whose(int k) { for (int i = 0; i < _many; i++) if (_falls[i] == k) return i; return -1; }
        private void Flung(int k, float s)
        {
            float off = 0.80f + 0.02f * (k % 5); int w = Whose(k); float at = w >= 0 ? ATTACKS : 2.35f + 0.06f * k, f = Mathf.Clamp01((s - off) / (at - off)), grow = w >= 0 ? 4.6f * _big / 1.12f : 2.1f; Vector3 b = w >= 0 ? marks[w] + Vector3.up * (1.76f * girth) : Lands(k); Quaternion turn = Quaternion.AngleAxis((w >= 0 ? 720f : 540f + 50f * k) * f, Vector3.Cross(Vector3.up, _to)) * Quaternion.Euler(0f, 25f * k, w >= 0 ? 0f : 80f * f);
            if (f <= 0f) { Quaternion tip = Quaternion.LookRotation(_to) * Quaternion.Euler(78f * Mathf.Clamp01((s - 0.74f) / 0.26f), 0f, 0f); piece[k].SetPositionAndRotation(_from[k], Quaternion.Euler(0f, 25f * k, 0f)); return; }
            piece[k].SetPositionAndRotation(Vector3.Lerp(_from[k], b, f) + Vector3.up * ((3.4f + 0.35f * (k % 4)) * 4f * f * (1f - f)), turn); piece[k].localScale = Vector3.one * Mathf.Lerp(1f, grow, Ez(0.1f, 0.9f, f));
            if (w < 0 && f >= 1f && s < at + 0.05f) { dust.transform.position = b; dust.Emit(1); }
        }

        private void Front(float e, float jolt) { roll = jolt * 14f; float d = Mathf.Min(4.0f + 0.9f * girth + 0.8f * _wide, Mathf.Max(3f, _far - 2.9f)); eye = _mid - _to * (d - 0.3f * e) + _side * (1.1f - 0.4f * e) + Vector3.up * (1.05f + 0.30f * girth + jolt); look = _mid + Vector3.up * (0.95f * _big + 1.3f * Mathf.Max(0f, 1f - 2f * e)); fov = Mathf.Clamp(2f * Mathf.Rad2Deg * Mathf.Atan((_wide + 1.7f) / d) * 0.66f, 60f, 80f); }

        private void Falls(float s)
        {
            if (Cue(15, true) || _n < 16) { _n = 16; Go(crash, _mid + Vector3.up, 1f); for (int i = 0; i < _many; i++) { Vector3 h = marks[i] + Vector3.up * (1.7f * girth); dust.transform.position = h; dust.Emit(6); chips.transform.position = h; chips.Emit(12); } dust.transform.position = _mid + _to * 1.75f; dust.Emit(9); }
            if (Cue(16, s > 1.12f)) { Go(fall, _mid + _to * 2.6f, 1f); for (int i = 0; i < 8; i++) { dust.transform.position = _mid + _to * 2.5f + _side * (0.4f * (i - 3.5f)); dust.Emit(1); } }
            Titan("Rage", Mathf.Repeat(s / 0.5f, 1f), _to); Mouse("Wait", Mathf.Repeat(t, 1f), Nest(), _to, 1f); float gone = Ez(1.85f, 2.18f, s);
            // It stands there on its edge for a bit. Then it doesn't.
            float lean = 7f * Mathf.Sin(s * 9f) * Mathf.Exp(-1.2f * s) * (s < 0.7f ? 1f : 0f), over_ = Mathf.Clamp01((s - 0.70f) / 0.42f); over_ *= over_; Vector3 foot = _mid + _to * 1.75f - Vector3.up * 0.20f; float a = -90f + lean + 90f * over_; Quaternion q = Quaternion.LookRotation(_to) * Quaternion.Euler(a, 0f, 0f); table.SetPositionAndRotation(foot + q * new Vector3(0f, 0f, 0.82f) + Vector3.up * (0.24f * over_), q); table.localScale = Vector3.one * (1.15f * (1f - gone));
            for (int k = 0; k < PIECES; k++)
            {
                int w = Whose(k); if (w < 0) { Flung(k, 9f); piece[k].localScale = Vector3.one * (2.1f * (1f - gone)); continue; }
                float r = w % 2 == 0 ? 1f : -1f, u = Mathf.Clamp01((s - 0.10f) / 0.60f), sc = 4.6f * _big / 1.12f; Vector3 top = marks[w] + Vector3.up * (1.76f * girth - 0.10f * Mathf.Exp(-9f * s)), low = marks[w] + _side * (r * 1.45f * _big) + Vector3.up * (0.09f * sc); piece[k].SetPositionAndRotation(Vector3.Lerp(top, low, u) + Vector3.up * (0.35f * Mathf.Sin(u * Mathf.PI)), Quaternion.AngleAxis(-r * 96f * u * u, _to) * Quaternion.Euler(0f, 25f * k, 0f)); piece[k].localScale = Vector3.one * (sc * (1f - gone));
            }
            Front(0.5f + 0.5f * Ez(0f, LANDS, s), 0.16f * Mathf.Exp(-5f * s) * Mathf.Sin(s * 60f) + (s > 1.12f ? 0.05f * Mathf.Exp(-7f * (s - 1.12f)) * Mathf.Sin(s * 60f) : 0f));
        }

        private void Again(float s)
        {
            roll = 0f; if (_n < 17) _n = 17;
            if (Cue(17, s > 0.16f)) Go(sigh, head.position, 1f);
            if (Cue(18, s > 0.80f)) Go(pat, Nest(), 1f);
            if (Cue(19, s > 1.34f)) Go(pat, Nest(), 1f);
            if (Cue(20, s > 2.16f)) Go(drag, R(1.0f, 0.5f, -1.2f), 1f);
            if (Cue(21, s > 2.86f)) { Go(tok, R(0f, 0.3f, 0.2f), 1f); dust.transform.position = R(0f, 0.22f, 0.2f); dust.Emit(4); }
            if (Cue(22, s > 3.44f)) { Go(tk, R(0.1f, 0.3f, 0.3f), 1f); Go(squeak, dormouse.position, 0.7f); }
            Vector3 face = Vector3.Slerp(_to, ahead, Ez(0f, 0.4f, s)); if (s < 1.6f) Titan("Sorry", s / 1.6f, face); else Titan("Set", (s - 1.6f) / 1.9f, face);
            // It was behind him all the time.
            float k = (s - 1.6f) / 1.9f, put = Ez(0.56f, 0.60f, k), off = Ez(0f, 0.3f, Off()); Vector3 rest = R(0f, 0.185f, 0.22f), held = handR.position - Vector3.up * 0.12f + titan.forward * 0.18f; bool there = k > 0.27f; table.gameObject.SetActive(there && off > 0.02f); table.SetPositionAndRotation(Vector3.Lerp(held, rest, put), Quaternion.Slerp(Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 60f, -24f), Quaternion.LookRotation(ahead), put)); table.localScale = Vector3.one * (0.46f * Ez(0.27f, 0.36f, k) * Mathf.Max(0.01f, off));
            for (int i = 0; i < PIECES; i++) { bool on = i < 6; float u = Up((k - 0.62f - 0.035f * i) / 0.14f) * (k > 0.62f + 0.035f * i ? 1f : 0f); piece[i].SetPositionAndRotation(rest + _x * (_px[i] * 0.46f) + Vector3.up * 0.097f + ahead * ((i == 0 ? 0.31f - 0.205f * Ez(0.95f, 0.98f, k) : _pz[i]) * 0.46f), Quaternion.LookRotation(ahead)); piece[i].localScale = Vector3.one * Mathf.Max(0.001f, on ? 0.52f * u * off : 0f); }
            float h = Mathf.Clamp01((s - 2.92f) / 0.40f); Vector3 b = R(0.05f, 0.19f, 0.72f); if (h <= 0f) Mouse(s > 0.7f ? "Pat" : "Wait", Mathf.Repeat(s > 0.7f ? s / 0.6f : s, 1f), Nest() + titan.forward * 0.02f, titan.forward, 1f); else if (h < 1f) Mouse("Hop", h, Vector3.Lerp(Nest(), b, h) + Vector3.up * (0.35f * 4f * h * (1f - h)), ahead, 1f); else Mouse("Push", Mathf.Clamp01((s - 3.32f) / 0.5f), b, -ahead, off);
            if (s < 1.6f) { float e = Ez(0f, 1.6f, s); eye = R(-0.60f + 0.1f * e, 2.05f, 2.0f - 0.15f * e); look = R(0f, 2.15f, -0.8f); fov = 52f; } else if (s < 3.62f) { float e = Ez(1.6f, 3.6f, s); eye = R(-0.55f + 0.2f * e, 1.35f, 3.1f - 0.2f * e); look = R(0f, 1.15f - 0.2f * e, -0.4f); fov = 54f; } else { eye = R(-0.7f, 1.4f, 5.0f); look = R(0f, 1.4f, -0.8f); fov = 62f; }
        }

        // A minion's: a few of the pieces.
        private void Quick()
        {
            float after = t - tHit; Vector3 a = home + Vector3.up * 1.2f; if (Cue(0, true)) Go(tk, a, 0.6f); if (Cue(1, t > 0.12f)) Go(over, a, 0.4f);
            for (int i = 0; i < _many; i++) { int k = _falls[i]; float f = Mathf.Clamp01(t / tHit), r = i % 2 == 0 ? 1f : -1f, u = Mathf.Clamp01(after / 0.4f); Vector3 top = marks[i] + Vector3.up * (1.76f * girth); piece[k].SetPositionAndRotation(after < 0f ? Vector3.Lerp(a, top, f) + Vector3.up * (1.5f * 4f * f * (1f - f)) : Vector3.Lerp(top, marks[i] + _side * r, u) + Vector3.up * (0.25f * Mathf.Sin(u * Mathf.PI)), Quaternion.AngleAxis(720f * f + 200f * u, _side)); piece[k].localScale = Vector3.one * (2.4f * Ez(0f, 0.3f, f) * (1f - Ez(0.35f, 0.55f, after))); }
            if (Cue(2, after >= 0f)) { Go(crash, _mid, 0.45f); for (int i = 0; i < _many; i++) { dust.transform.position = marks[i] + Vector3.up * (1.6f * girth); dust.Emit(3); chips.transform.position = dust.transform.position; chips.Emit(4); } }
        }
    }
}
