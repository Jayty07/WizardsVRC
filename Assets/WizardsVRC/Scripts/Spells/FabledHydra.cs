using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Fabled Hydra: once upon a time (Tools/blender/spells/fabled_hydra.py, Editor/Spells/FabledHydraBuilder.cs).
    ///   arrival   a book comes down, and opens. There's a worm in it, who tells it. Page one: a castle, and a knight
    ///   display   page two: a hydra. Snip! And there are more of them. Snip! And there are seven. And then there's no knight
    ///   attack    the page folds itself up, and flies; and unfolds, behind them
    ///   result    and that's that chapter: shut
    ///   exit      something disagrees with it. The knight, a bit chewed. The end
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class FabledHydra : UdonSharpBehaviour
    {
        public const int CARD = 170, HEADS = 7;
        public const float ARRIVES = 3.6f, ATTACKS = 3.0f, LANDS = 2.0f, GOES = 3.4f, QUICK = 0.95f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform book, left, right, leaf, castle, hydra, knight, sword, snipped, worm, plane, tome, halfL, halfR;
        public Transform[] bends, layers, necks, heads, jaws, tail, rings;
        public Transform wormJaw;
        public ParticleSystem dust, scraps, crumbs, bangs, stars, words;
        public AudioSource fx, air;
        public AudioClip thump, page, fwip, fwips, pop, ahem, tale, snip, eek, chomp, roar, fold, fly, bites, slam, creak, burp, clink;

        private Vector3 _x, _to, _side, _cutAt;
        private float _far, _big, _cutWhen;
        private int _n;
        private float[] _here = { 0f, 0f, 0f, 0f, 0f, 0f, 0f };

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.55f + 0.55f * girth;
            _n = 0; _cutWhen = -9f; roll = 0f; for (int i = 0; i < HEADS; i++) _here[i] = 0f;
            book.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); book.gameObject.SetActive(!small); worm.gameObject.SetActive(false); leaf.gameObject.SetActive(false); castle.gameObject.SetActive(false); hydra.gameObject.SetActive(false); knight.gameObject.SetActive(false); snipped.gameObject.SetActive(false); plane.gameObject.SetActive(false); tome.gameObject.SetActive(false);
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        // open: 0 shut, standing on its spine; 1 flat.
        private void Book(float high, float open, float s) { book.gameObject.SetActive(s > 0.02f); book.position = home + Vector3.up * high; book.localScale = Vector3.one * Mathf.Max(0.01f, s); left.localRotation = Quaternion.Euler(0f, 0f, -90f * (1f - open)); right.localRotation = Quaternion.Euler(0f, 0f, 90f * (1f - open)); }
        // A page going over: 0 on the right, 1 on the left.
        private void Leaf(float u)
        {
            bool on = u > 0f && u < 1f; leaf.gameObject.SetActive(on); if (!on) return; float e = Ez(0f, 1f, u), bow = Mathf.Sin(e * Mathf.PI), a = Mathf.Lerp(-1f, 181f, e); leaf.SetPositionAndRotation(R(0f, 0.262f, 0f), Quaternion.LookRotation(ahead)); bends[0].localRotation = Quaternion.Euler(0f, 0f, a); for (int k = 1; k < bends.Length; k++) bends[k].localRotation = Quaternion.Euler(0f, 0f, -26f * bow * (1f - 0.7f * e));
        }
        private void Castle(float up) { castle.gameObject.SetActive(up > 0.01f); if (up <= 0.01f) return; castle.SetPositionAndRotation(R(0.25f, 0.25f, -0.15f), Quaternion.LookRotation(ahead)); for (int k = 0; k < 3; k++) { float v = up >= 1f ? 1f : Up(up * 1.5f - 0.22f * k); layers[k].localRotation = Quaternion.Euler(-88f * (1f - v) + 1.2f * Mathf.Sin(t * 2.4f + k), 0f, 0f); } }

        // The hydra. up: off the page; reach: how far they're spread; bend: all of them, to the middle; jaw: how wide; grown: _here.
        private void Hydra(Vector3 at, Vector3 face, float s, float up, float spread, float bend, float jaw)
        {
            hydra.gameObject.SetActive(s > 0.02f && up > 0.01f); hydra.SetPositionAndRotation(at, Quaternion.LookRotation(face) * Quaternion.Euler(-88f * (1f - up), 0f, 0f)); hydra.localScale = Vector3.one * Mathf.Max(0.01f, s);
            for (int i = 0; i < HEADS; i++)
            {
                float side = 3 - i, g = _here[i], out_ = side == 0f ? 0f : Mathf.Sign(side), w = Mathf.Sin(t * 2.6f + i * 1.9f), w2 = Mathf.Sin(t * 3.7f + i * 1.1f); if (side == 0f) out_ = -0.35f; necks[i * 4].localScale = Vector3.one * Mathf.Max(0.001f, g);
                float a0 = 15f * side * spread + 4f * w, a1 = 5f * side * spread - 12f * out_ * bend + 5f * w2, a2 = -5f * side * spread - 44f * out_ * bend + 6f * w, a3 = -8f * side * spread - 56f * out_ * bend + 6f * w2; necks[i * 4].localRotation = Quaternion.Euler(0f, 0f, a0); necks[i * 4 + 1].localRotation = Quaternion.Euler(0f, 0f, a1); necks[i * 4 + 2].localRotation = Quaternion.Euler(0f, 0f, a2); necks[i * 4 + 3].localRotation = Quaternion.Euler(0f, 0f, a3);
                float dir = i < 3 ? 1f : -1f; heads[i].localRotation = Quaternion.Euler(0f, 0f, -(a0 + a1 + a2 + a3) * (1f - bend) + dir * (6f * w - 10f * jaw)); jaws[i].localRotation = Quaternion.Euler(0f, 0f, dir * (4f + 3f * w2 + 34f * jaw));
            }
            tail[0].localRotation = Quaternion.Euler(0f, 0f, 9f * Mathf.Sin(t * 2.1f)); tail[1].localRotation = Quaternion.Euler(0f, 0f, 14f * Mathf.Sin(t * 2.1f - 0.7f)); tail[2].localRotation = Quaternion.Euler(0f, 0f, 20f * Mathf.Sin(t * 2.1f - 1.4f));
        }
        private void Knight(Vector3 at, float turn, float lean, float cut, float s) { knight.gameObject.SetActive(s > 0.02f); knight.SetPositionAndRotation(at, Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, turn, lean)); knight.localScale = Vector3.one * Mathf.Max(0.01f, s); sword.localRotation = Quaternion.Euler(0f, 0f, cut); }
        // The worm: how far out; talk: his jaw; bow: him.
        private void Worm(float out_, float talk, float bow, float turn)
        {
            worm.gameObject.SetActive(out_ > 0.02f); if (out_ <= 0.02f) return; worm.SetPositionAndRotation(R(-1.196f, 0.262f, 0.42f), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, turn, 0f)); rings[0].localPosition = new Vector3(0f, -0.72f * (1f - out_), 0f); for (int k = 1; k < rings.Length; k++) rings[k].localRotation = Quaternion.Euler(bow * 11f + 4f * Mathf.Sin(t * 3f + k * 0.8f), 0f, 5f * Mathf.Sin(t * 2.3f + k)); wormJaw.localRotation = Quaternion.Euler(talk * (12f + 12f * Mathf.Sin(t * 29f)), 0f, 0f);
        }
        private void Snip(int head, Vector3 at) { _here[head] = 0f; _cutAt = at; _cutWhen = t; Go(snip, at, 1f); scraps.transform.position = at; scraps.Emit(8); }
        private void Falls() { float u = t - _cutWhen; bool on = u >= 0f && u < 0.75f; snipped.gameObject.SetActive(on); if (!on) return; snipped.SetPositionAndRotation(_cutAt + _x * (0.35f * Mathf.Sin(u * 9f)) + ahead * (0.25f + 0.5f * u) - Vector3.up * (2.6f * u * u), Quaternion.LookRotation(ahead) * Quaternion.Euler(20f * Mathf.Sin(u * 11f), 40f * u, 170f * u)); snipped.localScale = Vector3.one * (1f - Ez(0.6f, 0.75f, u)); }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Tells(t - tShow);
            else if (t < tGo) { Book(0f, 1f, 1f); Hydra(R(0.1f, 0.25f, -0.25f), ahead, 1f, 1f, 1.25f, 0f, 0.8f + 0.2f * Mathf.Sin(t * 12f)); Worm(0f, 0f, 0f, 0f); }
            else if (t < tHit) Flies(t - tGo);
            else if (t < tHit + LANDS) Shuts(t - tHit);
            else Ends(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.52f)) { Go(thump, home, 0.7f); for (int i = 0; i < 8; i++) { dust.transform.position = R(0.3f * Mathf.Sin(i * 0.8f), 0.1f, 1.5f * Mathf.Cos(i * 0.8f)); dust.Emit(1); } }
            if (Cue(1, t > 0.80f)) Go(creak, home + Vector3.up, 1f);
            if (Cue(2, t > 1.24f)) { Go(thump, home, 1f); for (int i = 0; i < 14; i++) { dust.transform.position = R(2.4f * Mathf.Sin(i * 0.45f), 0.12f, 1.5f * Mathf.Cos(i * 0.45f)); dust.Emit(1); } }
            if (Cue(3, t > 1.55f)) { Go(pop, R(-1.2f, 0.5f, 0.42f), 1f); crumbs.transform.position = R(-1.2f, 0.32f, 0.42f); crumbs.Emit(9); }
            if (Cue(4, t > 1.98f)) Go(ahem, R(-1.2f, 0.9f, 0.42f), 1f);
            if (Cue(5, t > 2.46f)) Go(page, R(0f, 1f, 0f), 1f);
            if (Cue(6, t > 2.92f)) Go(fwip, R(0f, 0.8f, 0f), 1f);
            if (Cue(7, t > 3.24f)) { Go(pop, R(-1.2f, 0.5f, 0.42f), 1f); crumbs.transform.position = R(-1.2f, 0.32f, 0.42f); crumbs.Emit(9); }
            float f = Mathf.Clamp01((t - 0.12f) / 0.40f), o = Mathf.Clamp01((t - 0.80f) / 0.44f), b = t > 1.24f ? 0.035f * Mathf.Exp(-8f * (t - 1.24f)) * Mathf.Abs(Mathf.Sin((t - 1.24f) * 22f)) : 0f; Book(5.5f * (1f - f * f), o * o - b, f > 0f ? 1f : 0f);
            float turn = (t - 2.44f) / 0.70f; Leaf(turn); Castle(Mathf.Clamp01((t - 2.80f) / 0.55f)); float duck = Ez(2.86f, 2.96f, t) * (1f - Ez(3.22f, 3.32f, t)); Worm(t < 1.55f ? 0f : Up((t - 1.55f) / 0.35f) * (1f - duck), t > 1.96f && t < 2.3f ? 1f : 0f, t > 1.9f && t < 2.35f ? Mathf.Sin((t - 1.9f) / 0.45f * Mathf.PI) : 0f, 12f);
            if (t < 1.50f) { float e = Ez(0f, 1.5f, t); eye = R(0.8f - 0.3f * e, 1.35f, 5.0f); look = R(0f, 1.05f - 0.45f * e, 0f); fov = 60f; } else if (t < 2.44f) { eye = R(-0.90f, 0.98f, 1.75f); look = R(-1.14f, 0.72f, 0.42f); fov = 44f; } else { float e = Ez(2.44f, ARRIVES, t); eye = R(-0.10f, 1.65f, 4.45f - 0.35f * e); look = R(0f, 0.95f, -0.1f); fov = 56f; }
        }

        private void Tells(float s)
        {
            if (_n < 8) _n = 8; Book(0f, 1f, 1f);
            if (Cue(8, s > 0.08f)) Go(tale, R(-1.2f, 0.9f, 0.42f), 1f);
            if (Cue(9, s > 0.92f)) Go(page, R(0f, 1f, 0f), 1f);
            if (Cue(10, s > 1.40f)) { Go(fwips, R(0f, 1f, 0f), 1f); scraps.transform.position = R(0f, 0.6f, 0f); scraps.Emit(6); }
            if (Cue(11, s > 1.62f)) Go(pop, R(-1.2f, 0.5f, 0.42f), 0.8f);
            if (Cue(12, s > 2.20f)) Snip(3, R(0.1f, 2.1f, -0.1f));
            if (Cue(13, s > 2.44f)) Go(fwips, R(0f, 1.5f, 0f), 1f);
            if (Cue(14, s > 2.80f)) Snip(4, R(0.4f, 2.0f, -0.1f));
            if (Cue(15, s > 3.02f)) Go(fwips, R(0f, 1.5f, 0f), 1f);
            if (Cue(16, s > 3.12f)) Go(fwips, R(0f, 1.5f, 0f), 0.9f);
            if (Cue(17, s > 3.42f)) { Go(eek, R(-0.45f, 0.9f, 0.55f), 1f); bangs.transform.position = R(-0.42f, 1.35f, 0.55f); bangs.Emit(1); }
            if (Cue(18, s > 3.80f)) { Go(chomp, R(-0.45f, 0.9f, 0.4f), 1f); scraps.transform.position = R(-0.45f, 0.8f, 0.5f); scraps.Emit(9); }
            if (Cue(19, s > 4.26f)) Go(roar, R(0f, 2f, 0f), 1f);
            Leaf((s - 0.90f) / 0.66f); Castle(1f - Ez(0.90f, 1.12f, s)); Falls();
            // How many there are by now.
            float a = Up((s - 1.42f) / 0.35f) * (s > 1.42f ? 1f : 0f), b = s > 2.44f ? Up((s - 2.44f) / 0.3f) : 0f, c = s > 3.02f ? Up((s - 3.02f) / 0.3f) : 0f, d = s > 3.12f ? Up((s - 3.12f) / 0.3f) : 0f; _here[2] = a; _here[3] = s < 2.20f ? a : c; _here[4] = s < 2.80f ? a : d; _here[1] = b; _here[5] = b; _here[0] = c; _here[6] = d;
            float down = Ez(3.25f, 3.55f, s) * (1f - Ez(3.95f, 4.2f, s)), snap = Mathf.Exp(-60f * (s - 3.80f) * (s - 3.80f)), rear = Ez(4.15f, 4.35f, s); Hydra(R(0.1f, 0.25f, -0.25f), ahead, 1f, Mathf.Clamp01(Up((s - 1.36f) / 0.45f)) * (s > 1.36f ? 1f : 0f), 1f + 0.25f * rear, 0.62f * down + 0.35f * snap, 0.5f * snap + rear * (0.8f + 0.2f * Mathf.Sin(t * 12f)));
            float walk = Ez(0.10f, 0.75f, s), hop = 0.05f * Mathf.Abs(Mathf.Sin(s * 11f)) * (s < 0.8f ? 1f : 0f), gone = s > 3.82f ? 0f : 1f, chop = Mathf.Exp(-90f * (s - 2.20f) * (s - 2.20f)) + Mathf.Exp(-90f * (s - 2.80f) * (s - 2.80f)), lift = Ez(1.8f, 2.05f, s) * (1f - Ez(3.2f, 3.4f, s)); Knight(R(Mathf.Lerp(-1.9f, -0.45f, walk), 0.25f + hop + 0.55f * chop, 0.55f), 170f * Ez(3.36f, 3.50f, s) * (s < 3.6f ? 0f : 0f) + 14f * Mathf.Sin(s * 40f) * Ez(3.42f, 3.5f, s), 5f * Mathf.Sin(s * 9f) - 14f * chop, 24f * lift - 120f * chop, gone * Ez(0.05f, 0.15f, s));
            float duck = Ez(1.36f, 1.46f, s) * (1f - Ez(1.60f, 1.70f, s)) + Ez(3.86f, 3.96f, s); Worm(1f - Mathf.Clamp01(duck), s < 1.3f || s > 1.75f && s < 2.1f ? 1f : 0f, 0f, 16f + 14f * Mathf.Sin(s * 2f)); if (s > 1.76f && s < 1.80f && Mathf.Repeat(t * 30f, 1f) < 0.5f) Go(tale, R(-1.2f, 0.9f, 0.42f), 0.5f);
            if (s < 1.30f) { float e = s / 1.3f; eye = R(-0.30f, 1.15f, 3.75f - 0.2f * e); look = R(-0.15f, 0.95f, 0f); fov = 54f; } else if (s < 3.24f) { eye = R(-0.15f, 1.35f, 4.35f); look = R(0.05f, 1.25f, 0f); fov = 54f; } else if (s < 3.98f) { eye = R(-1.05f, 0.95f, 2.75f); look = R(-0.32f, 1.10f, 0.2f); fov = 54f; } else { float e = Ez(3.98f, 5f, s); eye = R(-0.10f, 0.75f, 4.3f + 0.25f * e); look = R(0.05f, 1.45f, 0f); fov = 58f; roll = 0.7f * Mathf.Sin(s * 60f) * Ez(4.25f, 4.35f, s) * (1f - Ez(4.8f, 5f, s)); }
        }

        private Vector3 Way(float u) { Vector3 a = R(0f, 1.25f, 0.1f), b = marks[0] + _to * 0.4f + Vector3.up * (2.1f * girth + 0.5f); float w = Mathf.Clamp01((u - 0.30f) / 0.40f) * Mathf.PI * 2f; return Vector3.Lerp(a, b, u) + Vector3.up * (0.95f * (1f - Mathf.Cos(w))) + _to * (0.95f * Mathf.Sin(w)); }

        private void Flies(float s)
        {
            if (_n < 20) _n = 20; roll = 0f; Book(0f, 1f, 1f); knight.gameObject.SetActive(false); Worm(Ez(1.0f, 1.2f, s), 0f, 0f, 0f);
            if (Cue(20, s > 0.02f)) Go(fold, R(0f, 1.2f, 0f), 1f);
            if (Cue(21, s > 0.55f)) { air.transform.position = Vector3.Lerp(home, marks[0], 0.4f) + Vector3.up * 1.5f; air.PlayOneShot(fly, 1f); }
            if (Cue(22, s > 1.45f)) Go(fwips, marks[0] + Vector3.up * girth, 1f);
            if (Cue(23, s > 1.82f)) Go(bites, marks[0] + Vector3.up * girth, 1f);
            if (Cue(24, s > 2.32f)) Go(creak, marks[0] + Vector3.up * girth, 1f);
            // In half; and in half; and a dart.
            if (s < 0.50f) { float k = s / 0.50f, q = Mathf.Floor(k * 4f), f = Ez(0f, 0.7f, k * 4f - q); float x = q < 1f ? 1f - 0.5f * f : q < 2f ? 0.5f : q < 3f ? 0.5f - 0.3f * f : 0.2f, y = q < 1f ? 1f : q < 2f ? 1f - 0.45f * f : q < 3f ? 0.55f : 0.55f - 0.35f * f; Hydra(R(0.1f * (1f - k), 0.25f + 0.75f * k, -0.25f + 0.35f * k), Vector3.Slerp(ahead, _to, k), 1f, 1f, 1.25f * (1f - k), 0f, 0f); hydra.localScale = new Vector3(x, y, 1f); }
            float g = Mathf.Clamp01((s - 0.50f) / 0.95f), g2 = Mathf.Min(1f, g + 0.02f); bool flies = s >= 0.50f && s < 1.46f; plane.gameObject.SetActive(flies); if (flies) { Vector3 p = Way(g), d = Way(g2) - Way(Mathf.Max(0f, g2 - 0.04f)); if (d.sqrMagnitude > 0.0001f) plane.rotation = Quaternion.LookRotation(d, Mathf.Abs(g - 0.5f) < 0.10f ? -Vector3.up : Vector3.up) * Quaternion.Euler(0f, 0f, 18f * Mathf.Sin(s * 7f)); plane.position = p; plane.localScale = Vector3.one * (0.85f * Up((s - 0.50f) / 0.2f)); }
            if (s >= 1.44f)
            {
                float u = Up((s - 1.44f) / 0.32f), hits = Ez(1.78f, 1.86f, s), fade = 1f - Ez(2.72f, 2.90f, s); for (int i = 0; i < HEADS; i++) _here[i] = 1f; float strike = 0.75f + 0.25f * Mathf.Sin(s * 42f); Hydra(marks[0] + _to * (0.62f + 0.36f * girth), -_to, 1.22f * girth, Mathf.Clamp01(u) * fade, 1.35f - 0.35f * hits, 0.25f + hits * strike * (s < 2.40f ? 1f : 0.7f), hits * (0.5f - 0.5f * Mathf.Sin(s * 42f)));
                if (s > 1.80f && s < 2.36f && Mathf.Repeat(t * 13f, 1f) < 0.45f) { scraps.transform.position = marks[0] + Vector3.up * ((0.7f + 0.9f * Mathf.Abs(Mathf.Sin(t * 31f))) * girth) - _to * 0.4f + _side * (0.5f * girth * Mathf.Sin(t * 47f)); scraps.Emit(1); }
            }
            Tome(Ez(2.28f, 2.56f, s), Mathf.Clamp01((s - 2.60f) / 0.40f), s > 2.28f);
            if (s < 0.52f) { eye = R(-0.4f, 1.15f, 4.0f); look = R(0f, 1.15f, 0f); fov = 52f; } else if (s < 1.40f) { Vector3 p = Way(Mathf.Clamp01(g - 0.06f)); Vector3 mid = Vector3.Lerp(R(0f, 1.25f, 0.1f), marks[0] + Vector3.up * (1.8f * girth), g); eye = mid - _to * 3.4f + _side * 1.6f + Vector3.up * 0.45f; look = Vector3.Lerp(mid, p, 0.6f) + _to * 0.8f; fov = 58f; } else Front(Ez(1.40f, ATTACKS, s) * 0.5f, 0f);
        }

        // Round whoever it's about. up: out of the ground; shut: 0 open, 1 closed.
        private void Tome(float up, float shut, bool on) { tome.gameObject.SetActive(on && up > 0.01f); if (!on || up <= 0.01f) return; float a = 106f * (1f - shut * shut); tome.SetPositionAndRotation(marks[0] - Vector3.up * (2.4f * girth * (1f - up)), Quaternion.LookRotation(-_to)); tome.localScale = new Vector3(_big * 1.30f, girth * 1.06f, _big * 1.1f); halfL.localRotation = Quaternion.Euler(0f, a, 0f); halfR.localRotation = Quaternion.Euler(0f, -a, 0f); }
        private void Front(float e, float jolt) { roll = jolt * 12f; eye = marks[0] - _to * (4.1f + 1.1f * girth - 0.3f * e) + _side * (0.9f - 0.5f * e) + Vector3.up * (0.85f + 0.45f * girth + jolt); look = marks[0] + Vector3.up * (1.18f * girth); fov = 60f; }

        private void Shuts(float s)
        {
            if (Cue(25, true) || _n < 26) { _n = 26; Go(slam, marks[0] + Vector3.up, 1f); for (int i = 0; i < 14; i++) { dust.transform.position = marks[0] + Quaternion.Euler(0f, 26f * i, 0f) * Vector3.forward * (0.9f * _big) + Vector3.up * 0.15f; dust.Emit(1); } scraps.transform.position = marks[0] + Vector3.up * (1.9f * girth); scraps.Emit(14); }
            if (Cue(26, s > 0.98f)) Go(creak, marks[0] + Vector3.up, 1f);
            Book(0f, 1f, 1f); hydra.gameObject.SetActive(false); Worm(1f, 0f, 0f, 0f); float open = Ez(1.0f, 1.42f, s); Tome(1f - Ez(1.45f, 1.85f, s), Mathf.Sqrt(Mathf.Clamp01(1f - open)), s < 1.86f); float sq = 0.07f * Mathf.Exp(-9f * s) * Mathf.Cos(s * 44f); if (s < 1f) tome.localScale = new Vector3(_big * 1.30f * (1f - sq), girth * 1.06f * (1f + sq), _big * 1.1f * (1f + sq));
            if (s > 1.25f && Mathf.Repeat(t * 9f, 1f) < 0.35f) { stars.transform.position = marks[0] + Vector3.up * (1.95f * girth) + (_side * Mathf.Sin(t * 8f) + _to * Mathf.Cos(t * 8f)) * (0.35f * girth); stars.Emit(1); } Front(0.5f + 0.5f * Ez(0f, LANDS, s), 0.13f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 60f));
        }

        private void Ends(float s)
        {
            roll = 0f; tome.gameObject.SetActive(false); if (_n < 27) _n = 27;
            if (Cue(27, s > 0.10f)) Go(tale, R(-1.2f, 0.9f, 0.42f), 1f);
            if (Cue(28, s > 1.08f)) { Go(burp, R(0.7f, 0.4f, 0.2f), 1f); crumbs.transform.position = R(0.7f, 0.32f, 0.3f); crumbs.Emit(10); }
            if (Cue(29, s > 1.62f)) Go(clink, R(0.55f, 0.3f, 0.7f), 1f);
            if (Cue(30, s > 2.20f)) Go(creak, home + Vector3.up, 1f);
            if (Cue(31, s > 2.70f)) { Go(thump, home + Vector3.up, 1f); for (int i = 0; i < 8; i++) { dust.transform.position = R(0f, 0.3f + 0.25f * i, 1.4f); dust.Emit(1); } }
            float shut = Mathf.Clamp01((s - 2.22f) / 0.48f); Book(0f, 1f - shut * shut, 1f - Ez(2.92f, 3.32f, s)); Worm((1f - Ez(2.02f, 2.16f, s)), s < 1.0f || s > 1.75f && s < 2.0f ? 1f : 0f, s > 1.1f && s < 1.5f ? -0.5f : 0f, s < 1.05f ? 14f : 48f);
            float u = Mathf.Clamp01((s - 1.08f) / 0.54f); if (s > 1.08f && s < 2.3f) { Knight(Vector3.Lerp(R(0.7f, 0.26f, 0.25f), R(0.50f, 0.285f, 0.75f), u) + Vector3.up * (0.95f * 4f * u * (1f - u)), 0f, 700f * u, 40f, 0.95f * Ez(0f, 0.12f, u)); if (u >= 1f) knight.rotation = Quaternion.LookRotation(Vector3.up, -ahead + _x * 0.4f); else knight.rotation = Quaternion.LookRotation(ahead) * Quaternion.Euler(500f * u, 0f, 260f * u); } else knight.gameObject.SetActive(false);
            if (s < 2.15f) { float e = Ez(0f, 2.1f, s); eye = R(-0.75f + 0.45f * e, 1.25f, 2.75f + 0.2f * e); look = R(-1.0f + 0.65f * e, 0.70f, 0.40f); fov = 50f; } else { eye = R(0.4f, 1.35f, 4.9f); look = R(0f, 0.95f, 0f); fov = 58f; }
        }

        // A minion's: a paper dart.
        private void Quick()
        {
            float after = t - tHit; Vector3 a = home + Vector3.up * 1.1f, b = marks[0] + Vector3.up * (1.1f * girth); if (Cue(0, true)) Go(fold, a, 0.4f); if (Cue(1, t > 0.28f)) Go(fly, a, 0.4f);
            float u = Mathf.Clamp01((t - 0.25f) / (tHit - 0.25f)), v = Mathf.Min(1f, u + 0.03f); bool on = after < 0f; plane.gameObject.SetActive(on); if (on) { Vector3 p = Vector3.Lerp(a, b, u) + Vector3.up * (0.6f * 4f * u * (1f - u)), q = Vector3.Lerp(a, b, v) + Vector3.up * (0.6f * 4f * v * (1f - v)); if ((q - p).sqrMagnitude > 0.0001f) plane.rotation = Quaternion.LookRotation(q - p); plane.position = p; plane.localScale = Vector3.one * (0.55f * Ez(0f, 0.25f, t)); }
            if (Cue(2, after >= 0f)) { Go(bites, b, 0.5f); scraps.transform.position = b; scraps.Emit(12); }
        }
    }
}
