using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Dark Tithe: a loan shark (Tools/blender/spells/dark_tithe.py, Editor/Spells/DarkTitheBuilder.cs).
    ///   arrival   a counting-house, after hours; a fin, going round the desk through the floorboards; and there he is, behind it
    ///   display   he finds your page. He does the sum. He writes something down. And business? Business is up. It's off the chart
    ///   attack    he rings for it, and it comes: out of your pockets and over the floor, in a line, to the chest
    ///   result    PAID
    ///   exit      the chest's very pleased. He goes home the way he came
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class DarkTithe : UdonSharpBehaviour
    {
        public const int CARD = 157, COINS = 16, LINES = 10;
        public const float ARRIVES = 3.5f, ATTACKS = 2.9f, LANDS = 2.2f, GOES = 3.6f, QUICK = 0.95f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform office, wall, point, shark, head, desk, flame, bell, knob, ledger, right, chest, lid, hoard, eyes, fin, stamp, mark;
        public Transform[] lines, leaves, beads, coins;
        public Animator banks;
        public Renderer night;
        public ParticleSystem chips, splash, glints, dust, drain, notes;
        public AudioSource fx, air;
        public AudioClip clocks, finning, leaps, ahem, opens, pages, bead, quill, chart, glass, ding, clinks, falls, stamps, unstick, gulp, burp, snap;

        private Vector3 _x, _to, _side;
        private float _far, _big;
        private int _n;
        private Vector3[] _knots = new Vector3[LINES + 1];
        private bool _known;
        private Material _dim;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.55f + 0.60f * girth;
            if (_dim == null) _dim = night.material;
            if (!_known) { _known = true; for (int k = 0; k < LINES; k++) _knots[k] = lines[k].localPosition; _knots[LINES] = _knots[LINES - 1] + new Vector3(0.18f, 0.34f, 0f); }
            _n = 0; roll = 0f;
            office.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); office.gameObject.SetActive(!small); desk.gameObject.SetActive(!small); ledger.gameObject.SetActive(!small); chest.gameObject.SetActive(!small); night.gameObject.SetActive(!small); night.transform.position = home;
            shark.gameObject.SetActive(false); fin.gameObject.SetActive(false); stamp.gameObject.SetActive(false); mark.gameObject.SetActive(false); for (int i = 0; i < COINS; i++) coins[i].gameObject.SetActive(false);
            banks.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t); }

        // Everything but him. up: business (how many lengths of the line there are); open: the book.
        private void Office(float up, float open, float full, float jaw)
        {
            float off = Off(); office.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * off); wall.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.15f) / 0.7f)), 1f);
            desk.SetPositionAndRotation(R(0f, 0.08f, 0.55f), Quaternion.LookRotation(ahead)); desk.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.35f) / 0.5f) * off);
            ledger.SetPositionAndRotation(R(-0.01f, 1.10f, 0.52f), Quaternion.LookRotation(ahead)); ledger.localScale = Vector3.one * (0.86f * Mathf.Max(0.01f, Up((t - 0.7f) / 0.4f) * off)); right.localRotation = Quaternion.Euler(0f, 0f, -180f * open);
            chest.SetPositionAndRotation(R(1.42f, 0.08f, 1.45f), Quaternion.LookRotation(ahead - _x * 0.35f + _to * 0.2f)); chest.localScale = Vector3.one * (1.15f * Mathf.Max(0.01f, Up((t - 0.55f) / 0.5f) * off)); lid.localRotation = Quaternion.Euler(-62f * jaw, 0f, 0f); hoard.localScale = new Vector3(1f, 0.5f + 1.3f * full, 1f);
            flame.localScale = new Vector3(1f, 1f + 0.18f * Mathf.Sin(t * 17f), 1f);
            int whole = (int)up; float part = up - whole;
            for (int k = 0; k < LINES; k++) lines[k].localScale = Vector3.one * Mathf.Max(0.001f, k < whole ? 1f : k == whole ? part : 0f);
            int at = Mathf.Min(LINES - 1, whole); Vector3 a = _knots[at], b = _knots[at + 1], d = b - a; point.localPosition = Vector3.Lerp(a, b, whole >= LINES ? 1f : part) + Vector3.forward * 0.02f; point.localRotation = Quaternion.Euler(0f, 0f, -Mathf.Atan2(d.x, d.y) * Mathf.Rad2Deg);
            _dim.SetColor("_Color", new Color(0.05f, 0.04f, 0.10f, 0.62f * Ez(0.05f, 0.7f, t) * off));
        }
        private void Leaves(float open, float turned) { for (int k = 0; k < leaves.Length; k++) leaves[k].localRotation = Quaternion.Euler(0f, 0f, -178f * open * (1f - Mathf.Clamp01(turned - (leaves.Length - 1 - k)))); }

        private void Shark(string clip, float k, Vector3 at, Vector3 face) { shark.gameObject.SetActive(true); shark.SetPositionAndRotation(at, Quaternion.LookRotation(face)); banks.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private Vector3 Stand() { return R(0f, 0.08f, -0.18f); }
        private void Swims(Vector3 p, Vector3 d, float up) { fin.gameObject.SetActive(up > 0.02f); if (d.sqrMagnitude < 0.0001f) d = ahead; fin.SetPositionAndRotation(p - Vector3.up * (0.62f * (1f - up)), Quaternion.LookRotation(d) * Quaternion.Euler(0f, 0f, 4f * Mathf.Sin(t * 5f))); if (up > 0.5f && Mathf.Repeat(t * 18f, 1f) < 0.5f) { chips.transform.position = p + Vector3.up * 0.08f; chips.Emit(1); } }

        public void Play()
        {
            if (small) { Collects(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Audits(t - tShow);
            else if (t < tGo) { Office(LINES, 1f, 0f, 0.5f + 0.1f * Mathf.Sin(t * 3f)); Leaves(1f, 4f); Shark("Drum", ((t - tHold) / 1.6f) % 1f, Stand(), ahead); }
            else if (t < tHit) Rings(t - tGo);
            else if (t < tHit + LANDS) Paid(t - tHit);
            else Closes(t - tHit - LANDS);
        }

        private Vector3 Circle(float a) { return R(1.85f * Mathf.Sin(a), 0.085f, 0.35f + 1.55f * Mathf.Cos(a)); }

        private void Arrives()
        {
            if (Cue(0, true)) { air.transform.position = R(0f, 1f, 0f); air.PlayOneShot(clocks, 1f); }
            if (Cue(1, t > 0.95f)) Go(finning, R(0f, 0.2f, 1.9f), 1f);
            if (Cue(2, t > 2.32f)) { Go(leaps, Stand(), 1f); splash.transform.position = Stand() + Vector3.up * 0.1f; splash.Emit(34); }
            if (Cue(3, t > 3.0f)) Go(opens, ledger.position, 1f);
            float open = Ez(3.02f, 3.42f, t); Office(4f, open, 0f, 0.5f * Up((t - 1.6f) / 0.4f)); Leaves(open, 0f);
            float a = Mathf.Lerp(-2.5f, 3.35f, Ez(0.55f, 2.3f, t)); Swims(Circle(a), Circle(a + 0.05f) - Circle(a - 0.05f), Ez(0.6f, 0.85f, t) * (1f - Ez(2.08f, 2.25f, t)));
            if (t > 2.26f) Shark("Rise", (t - 2.26f) / 1.7f, Stand(), ahead);
            if (t < 0.98f) { float e = Ez(0f, 0.98f, t); eye = R(0.8f - 0.3f * e, 1.85f - 0.2f * e, 4.8f); look = R(0f, 1.15f, -0.2f); fov = 60f; }
            else if (t < 2.05f) { eye = R(-0.9f, 0.55f, 4.1f); look = Vector3.Lerp(R(0.1f, 0.55f, 0.8f), fin.position + Vector3.up * 0.3f, 0.45f); fov = 56f; }
            else { float e = Ez(2.05f, ARRIVES, t); eye = R(0.30f - 0.1f * e, 1.30f + 0.1f * e, 3.35f - 0.2f * e); look = R(0f, 1.50f - 0.05f * e, 0f); fov = 56f; }
        }

        private void Audits(float s)
        {
            if (_n < 4) _n = 4;
            if (Cue(4, s > 0.60f)) Go(pages, ledger.position, 1f);
            if (Cue(5, s > 1.66f)) Go(ahem, head.position, 1f);
            if (Cue(6, s > 2.08f)) Go(bead, desk.position + Vector3.up, 1f);
            if (Cue(7, s > 2.54f)) Go(quill, ledger.position, 1f);
            if (Cue(8, s > 3.32f)) Go(chart, wall.position + Vector3.up * 2f, 1f);
            if (Cue(9, s > 3.92f)) { Go(glass, wall.position + Vector3.up * 2.6f, 1f); chips.transform.position = wall.TransformPoint(_knots[7]); chips.Emit(8); }
            if (Cue(10, s > 4.38f)) { glints.transform.position = head.position + ahead * 0.35f + Vector3.up * 0.18f + _x * 0.18f; glints.Emit(1); }
            Office(4f + 6f * Ez(3.32f, 4.18f, s), 1f, 0f, 0.45f + 0.1f * Mathf.Sin(t * 3f)); Leaves(1f, 4f * Mathf.Clamp01((s - 0.62f) / 1.0f));
            for (int k = 0; k < beads.Length; k++) { Vector3 p = beads[k].localPosition; p.x = -0.12f - 0.42f + 0.036f * (k % 5) + (k % 5 > 2 ? 0.10f * Ez(2.1f + 0.05f * k, 2.16f + 0.05f * k, s) : 0f); beads[k].localPosition = p; }
            Shark("Audit", s / 5.001f, Stand(), ahead);
            if (s < 0.62f) { eye = R(0.2f, 1.42f, 3.15f - 0.4f * s); look = R(0f, 1.48f, 0f); fov = 50f; }
            else if (s < 1.75f) { float e = Ez(0.62f, 1.75f, s); eye = R(0.62f - 0.15f * e, 2.02f, 1.75f); look = R(0f, 1.24f, 0.35f); fov = 50f; }
            else if (s < 3.28f) { float e = Ez(1.75f, 3.28f, s); eye = R(-1.05f + 0.25f * e, 1.42f, 2.15f); look = R(-0.02f, 1.36f, 0.25f); fov = 48f; }
            else if (s < 3.98f) { eye = R(1.35f, 2.05f, 1.35f); look = R(0.20f, 2.05f, -1.4f); fov = 46f; }
            else { float e = Ez(3.98f, 5f, s); eye = R(-0.10f, 1.35f, 3.05f + 0.45f * e); look = R(0.12f, 1.75f, -0.3f); fov = 54f; }
        }

        // The i-th of it, on its way: out of their pocket, down on its edge, over the floor and up into the chest.
        private void Coin(int i, float s)
        {
            float u = s - 0.13f * i; bool on = u > 0f && u < 2.05f; coins[i].gameObject.SetActive(on); if (!on) return;
            Vector3 a = marks[0] + Vector3.up * (0.95f * girth) + _side * (0.22f * girth * Mathf.Sin(i * 2.4f)), b = marks[0] - _to * (0.95f + 0.45f * girth) + _side * (0.16f * Mathf.Sin(i * 1.7f)), c = chest.position + chest.forward * 0.62f, e = chest.position + Vector3.up * 0.52f; b.y = home.y + 0.107f; c.y = home.y + 0.19f; Vector3 p, d;
            if (u < 0.30f) { float v = u / 0.30f; p = Vector3.Lerp(a, b, v) + Vector3.up * (0.45f * 4f * v * (1f - v)); d = b - a; }
            else if (u < 1.70f) { float v = (u - 0.30f) / 1.40f; Vector3 q = c - b; Vector3 n = Vector3.Cross(Vector3.up, q.normalized); p = Vector3.Lerp(b, c, v) + n * (0.45f * Mathf.Sin(v * 7f) * (1f - v) * v * 2f); p.y += 0.05f * Mathf.Abs(Mathf.Sin(v * 19f + i)) * (1f - v); d = q; }
            else { float v = (u - 1.70f) / 0.35f; p = Vector3.Lerp(c, e, v) + Vector3.up * (0.42f * 4f * v * (1f - v)); d = e - c; }
            d.y = 0f; coins[i].SetPositionAndRotation(p, Quaternion.LookRotation(d) * Quaternion.Euler(u * 900f, 0f, 0f)); coins[i].localScale = Vector3.one * 1.15f;
            if (u < 0.05f) { glints.transform.position = a; glints.Emit(1); }
        }

        private void Rings(float s)
        {
            if (_n < 11) _n = 11;
            if (Cue(11, s > 0.47f)) { Go(ding, bell.position, 1f); glints.transform.position = bell.position + Vector3.up * 0.15f; glints.Emit(2); }
            if (Cue(12, s > 0.62f)) { air.transform.position = Vector3.Lerp(home, marks[0], 0.6f); air.PlayOneShot(clinks, 1f); }
            if (Cue(13, s > 2.28f)) Go(falls, marks[0] + Vector3.up * 3f, 1f);
            float k = Mathf.Max(0f, 1f - Mathf.Abs(s - 0.49f) / 0.10f); knob.localScale = new Vector3(1f, 1f - 0.5f * k, 1f); bell.localScale = Vector3.one * (1f + 0.06f * Mathf.Exp(-5f * Mathf.Max(0f, s - 0.48f)) * Mathf.Sin(s * 90f) * (s > 0.48f ? 1f : 0f));
            Office(LINES, 1f, 0.15f * Ez(2.4f, 2.9f, s), 0.62f + 0.25f * Mathf.Abs(Mathf.Sin(s * 9f)) * Ez(1.8f, 2.2f, s)); Leaves(1f, 4f); if (s < 1.4f) Shark("Ring", s / 1.4f, Stand(), ahead); else Shark("Watch", Mathf.Repeat((s - 1.4f) / 2.2f, 1f), Stand(), ahead);
            for (int i = 0; i < COINS; i++) Coin(i, s - 0.60f);
            float f = Mathf.Clamp01((s - 2.30f) / 0.60f); stamp.gameObject.SetActive(f > 0f); stamp.SetPositionAndRotation(marks[0] + Vector3.up * (8.5f * (1f - f * f)), Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, 0f, 9f * (1f - f))); stamp.localScale = Vector3.one * _big;
            mark.gameObject.SetActive(false);
            if (s < 0.72f) { eye = R(1.15f, 1.55f, 2.35f); look = R(0.30f, 1.35f, 0.3f); fov = 48f; }
            else if (s < 1.45f) { eye = marks[0] - _to * (2.6f + 0.6f * girth) + _side * 1.35f + Vector3.up * 0.95f; look = marks[0] - _to * 0.5f + Vector3.up * (0.62f * girth); fov = 56f; }
            else if (s < 2.18f) { eye = home + _to * 3.4f - _side * 0.35f + Vector3.up * 0.24f; look = marks[0] + Vector3.up * (0.62f * girth); fov = 58f; }
            else Below(0f, 0f);
        }

        private void Below(float e, float jolt) { roll = jolt * 15f; eye = marks[0] - _to * (3.0f + 0.75f * girth - 0.2f * e) - _side * 0.85f + Vector3.up * (1.0f + 0.25f * girth + 0.9f * e + jolt); look = marks[0] + Vector3.up * (1.05f * girth * (1f - 0.55f * e)); fov = 64f; }

        private void Paid(float s)
        {
            if (Cue(14, true) || _n < 15) { _n = 15; Go(stamps, marks[0] + Vector3.up, 1f); for (int i = 0; i < 10; i++) { dust.transform.position = marks[0] + Quaternion.Euler(0f, 36f * i, 0f) * Vector3.forward * (1.05f * _big) + Vector3.up * 0.1f; dust.Emit(2); } }
            if (Cue(15, s > 0.42f)) Go(unstick, marks[0] + Vector3.up, 1f);
            if (Cue(16, s > 1.45f)) Go(gulp, chest.position, 1f);
            Office(LINES, 1f, 0.15f + 0.85f * Ez(0f, 2f, s), 0.62f + 0.3f * Mathf.Abs(Mathf.Sin(s * 12f))); Leaves(1f, 4f); Shark("Watch", Mathf.Repeat((s + 1.5f) / 2.2f, 1f), Stand(), ahead);
            for (int i = 0; i < COINS; i++) Coin(i, s + ATTACKS - 0.60f);
            float lift = Mathf.Clamp01((s - 0.45f) / 0.60f), sq = Mathf.Exp(-9f * s) * Mathf.Cos(s * 40f); stamp.gameObject.SetActive(lift < 1f); stamp.SetPositionAndRotation(marks[0] + Vector3.up * (9f * lift * lift), Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, 0f, 6f * lift)); stamp.localScale = new Vector3(_big * (1f + 0.05f * sq), _big * (1f - 0.12f * sq), _big * (1f + 0.05f * sq));
            float m = 1f - Ez(LANDS - 0.35f, LANDS - 0.03f, s); mark.gameObject.SetActive(m > 0.02f); mark.SetPositionAndRotation(marks[0] + Vector3.up * 0.02f, Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, -14f, 0f)); mark.localScale = new Vector3(_big * m, 1f, _big * m);
            if (s > 0.5f && s < 1.6f && Mathf.Repeat(t * 14f, 1f) < 0.5f) { drain.transform.position = marks[0] + Vector3.up * (0.9f * girth); drain.Emit(1); }
            if (s < 1.38f) Below(Ez(0f, 1.38f, s), 0.20f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 60f)); else { roll = 0f; eye = R(0.35f, 0.80f, 3.75f); look = R(1.28f, 0.52f, 1.35f); fov = 48f; }
        }

        private void Closes(float s)
        {
            roll = 0f; stamp.gameObject.SetActive(false); mark.gameObject.SetActive(false); for (int i = 0; i < COINS; i++) Coin(i, s + LANDS + ATTACKS - 0.60f);
            if (Cue(17, s > 0.42f)) { Go(burp, chest.position + Vector3.up * 0.5f, 1f); notes.transform.position = chest.position + Vector3.up * 0.75f; notes.Emit(3); }
            if (Cue(18, s > 0.78f)) Go(snap, chest.position, 0.7f);
            if (Cue(19, s > 1.96f)) { Vector3 p = R(0f, 0.1f, 1.45f); Go(leaps, p, 1f); splash.transform.position = p; splash.Emit(34); }
            if (Cue(20, s > 2.30f)) { Go(snap, ledger.position, 1f); dust.transform.position = ledger.position; dust.Emit(4); }
            float jaw = s < 0.40f ? 0.35f : s < 0.72f ? 1f : 1f - Up((s - 0.72f) / 0.12f), shut = 1f - Mathf.Clamp01((s - 2.18f) / 0.14f); Office(LINES, shut, 1f, Mathf.Clamp01(jaw)); Leaves(shut, 4f);
            if (s > 0.4f && s < 0.8f) chest.localScale *= 1f + 0.05f * Mathf.Sin(s * 50f);
            if (s < 1.02f) Shark("Watch", Mathf.Repeat(s / 2.2f, 1f), Stand(), ahead); else if (s < 2.22f) Shark("Dive", (s - 1.02f) / 1.2f, Stand(), ahead); else shark.gameObject.SetActive(false);
            float a = Mathf.Lerp(0.15f, 2.3f, Ez(2.15f, GOES - 0.3f, s)); Swims(Circle(a), Circle(a + 0.05f) - Circle(a - 0.05f), Ez(2.15f, 2.35f, s) * Off());
            if (s < 0.98f) { eye = R(0.35f - 0.1f * s, 0.80f, 3.75f); look = R(1.28f, 0.56f, 1.35f); fov = 48f; }
            else { float e = Ez(0.98f, GOES, s); eye = R(-0.75f + 0.2f * e, 1.15f, 4.7f); look = R(0.15f, 1.15f - 0.25f * e, 0.4f); fov = 58f; }
        }

        // A minion's: a small debt.
        private void Collects()
        {
            float after = t - tHit;
            if (Cue(0, true)) Go(falls, marks[0], 0.4f);
            float f = Mathf.Clamp01(t / tHit), lift = Mathf.Clamp01((after - 0.18f) / 0.35f); stamp.gameObject.SetActive(lift < 1f); stamp.SetPositionAndRotation(marks[0] + Vector3.up * (after < 0f ? 5f * (1f - f * f) : 5f * lift * lift), Quaternion.LookRotation(-_to)); stamp.localScale = Vector3.one * (0.62f * _big * Mathf.Clamp01(t * 6f));
            if (Cue(1, after >= 0f)) { Go(stamps, marks[0], 0.5f); Go(clinks, marks[0], 0.4f); dust.transform.position = marks[0] + Vector3.up * 0.1f; dust.Emit(6); glints.transform.position = marks[0] + Vector3.up; glints.Emit(4); }
            float m = after < 0f ? 0f : 1f - Ez(0.4f, 0.58f, after); mark.gameObject.SetActive(m > 0.02f); mark.SetPositionAndRotation(marks[0] + Vector3.up * 0.02f, Quaternion.LookRotation(-_to)); mark.localScale = new Vector3(0.62f * _big * m, 1f, 0.62f * _big * m);
            for (int i = 0; i < 5; i++) { float u = (after + 0.30f - 0.05f * i) / 0.60f; bool on = u > 0f && u < 1f; coins[i].gameObject.SetActive(on); if (!on) continue; Vector3 a = marks[0] + Vector3.up * 0.8f, b = home + Vector3.up * 0.6f; coins[i].SetPositionAndRotation(Vector3.Lerp(a, b, u) + Vector3.up * (1.1f * 4f * u * (1f - u)) + _side * (0.2f * (i - 2)), Quaternion.LookRotation(-_to) * Quaternion.Euler(700f * u, 0f, 0f)); coins[i].localScale = Vector3.one * 1.1f; }
        }
    }
}
