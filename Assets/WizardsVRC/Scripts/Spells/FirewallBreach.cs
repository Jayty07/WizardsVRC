using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Firewall Breach: a computer, and it keeps on folding out (Tools/blender/spells/firewall_breach.py, Editor/Spells/FirewallBreachBuilder.cs).
    ///   arrival   from behind their back, a computer. It folds out on the flat of one hand; and out; and out; and up goes the mast
    ///   display   BREAKING IN. Ninety-nine per cent. ...Ninety-nine per cent. They tap a foot. They tap the glass. They thump it. I'M IN; and a finger goes up over the one key that matters
    ///   attack    ENTER. So that's what their wall looks like. They point, and a pointer a yard long goes where they're pointing. Click
    ///   result    there's an error. There are four. And whatever they'd got ready comes away with it
    ///   exit      it goes away a lot less easily than it came out
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class FirewallBreach : UdonSharpBehaviour
    {
        public const int CARD = 304, WALL = 28, ACROSS = 4, PANES = 4, LOOT = 6;
        public const float ARRIVES = 2.8f, ATTACKS = 2.4f, LANDS = 2.0f, GOES = 3.6f, QUICK = 0.9f, REST = ATTACKS + LANDS + GOES;
        public const bool STAYS = true;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, stature = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public SpellActor me;
        public Transform deck, lid, fill, mast, mast1, wingL, wingR, dish, enter, pointer;
        public Transform[] said, bricks, fires, panes, loot;
        public ParticleSystem bits, dust, embers, rings, stars, jolts;
        public AudioSource fx, voice;
        public AudioClip swish, fold, up, boot, typing, stuck, tapping, rap, smack, yes, press, wall, glide, click, crumble, hit, error, took, creak, shut, tuck;

        private Vector3 _x, _to, _side, _stands, _aim, _tip, _lidAt;
        private Vector3 _mast0, _mast1;
        private int _n;

        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Ready() { }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _to = marks[0] - home; _to.y = 0f; _to /= Mathf.Max(0.01f, _to.magnitude); _side = Vector3.Cross(Vector3.up, _to); _stands = marks[0] - _to * (0.75f + 0.75f * girth); _aim = marks[0] - _to * (0.35f * girth) + Vector3.up * (1.12f * girth);
            if (_mast0 == Vector3.zero) { _mast0 = mast.localPosition; _mast1 = mast1.localPosition; }
            _n = 0; roll = 0f; deck.gameObject.SetActive(false); pointer.gameObject.SetActive(false); foreach (Transform a in bricks) a.gameObject.SetActive(false); foreach (Transform a in fires) a.gameObject.SetActive(false); foreach (Transform a in panes) a.gameObject.SetActive(false); foreach (Transform a in loot) a.gameObject.SetActive(false); world.SetActive(true);
        }

        public void Shut() { voice.Stop(); world.SetActive(false); }

        // The computer. big: how much of it there is; on: how far it's on the flat of their left hand rather than in the other one; open, left, right, tall: its lid, its two wings, its mast; bump: how hard it's just been hit.
        private void Deck(float big, float on, float open, float left, float right, float tall, float bump)
        {
            deck.gameObject.SetActive(big > 0.02f); Quaternion lies = me.Grip(SpellActor.LEFT) * Quaternion.Euler(0f, 0f, -90f), swings = Quaternion.LookRotation(ahead) * Quaternion.Euler(-20f, 25f, -65f);
            deck.SetPositionAndRotation(Vector3.Lerp(me.Palm(SpellActor.RIGHT), me.Palm(SpellActor.LEFT), on), Quaternion.Slerp(swings, lies, on) * Quaternion.Euler(0f, 0f, 9f * bump * Mathf.Sin(t * 71f))); deck.localScale = Vector3.one * Mathf.Max(0.001f, me.size * big);
            lid.localRotation = Quaternion.Euler(-104f * (1f - open), 0f, 0f); wingL.localRotation = Quaternion.Euler(0f, 0f, -176f * (1f - left)); wingR.localRotation = Quaternion.Euler(0f, 0f, 176f * (1f - right)); mast.localPosition = _mast0 - Vector3.up * (0.085f * (1f - tall)); mast1.localPosition = _mast1 - Vector3.up * (0.088f * (1f - tall)); dish.localRotation = Quaternion.Euler(0f, tall > 0.9f ? 70f * Mathf.Sin(t * 1.9f) : 0f, 0f);
        }

        // What it says, and how far it's got.
        private void Says(int what, float done, float key) { for (int i = 0; i < said.Length; i++) said[i].localScale = Vector3.one * (i == what ? 1f : 0.001f); fill.localScale = new Vector3(Mathf.Clamp(done, 0.001f, 1f), 1f, 1f); enter.localScale = Vector3.one * (1f + 0.07f * key * Mathf.Sin(t * 9f)); }

        // The pointer: where its point is; it always lies flat to whoever's looking.
        private void Points(Vector3 tip, float size, float dip) { pointer.gameObject.SetActive(size > 0.02f); Vector3 d = tip - eye; if (d.sqrMagnitude < 0.01f) return; pointer.SetPositionAndRotation(tip, Quaternion.LookRotation(d) * Quaternion.Euler(18f * dip, 0f, 10f * dip)); pointer.localScale = Vector3.one * Mathf.Max(0.001f, size * (1f - 0.14f * dip)); _tip = tip; }

        // Their wall: up, how much of it's there; down, how long since it was clicked on (less than 0: it hasn't been); lit, somebody's pointing at it.
        private void Wall(float up, float down, bool lit)
        {
            float w = 0.50f * girth, h = 0.248f * girth; for (int i = 0; i < WALL; i++)
            {
                int row = i / ACROSS, col = i % ACROSS; float k = up * 1.6f - 0.6f * i / WALL, s = Up((k - 0.05f) / 0.5f) * (k > 0.05f ? 1f : 0f); Vector3 p = _stands + _side * (w * (col - (ACROSS - 1) * 0.5f + (row % 2 == 0 ? 0.25f : -0.25f))) + Vector3.up * (h * (row + 0.5f)); Quaternion q = Quaternion.LookRotation(_to); float fade = 1f;
                if (down > 0f) { float a = Mathf.Max(0f, down - 0.03f * (6 - row) - 0.02f * col); float r = Mathf.Sin(i * 12.9f); p += (_to * (0.9f + 0.7f * r) + _side * (1.5f * Mathf.Sin(i * 7.7f)) + Vector3.up * (1.2f + 0.9f * Mathf.Cos(i * 3.1f))) * (a * girth) - Vector3.up * (4.9f * a * a); if (p.y < _stands.y + 0.08f) p.y = _stands.y + 0.08f; q *= Quaternion.Euler(320f * a * r, 260f * a * Mathf.Cos(i), 400f * a * Mathf.Sin(i * 5f)); fade = 1f - Ez(0.55f, 0.95f, a); }
                bricks[i].gameObject.SetActive(s * fade > 0.02f); bricks[i].SetPositionAndRotation(p, q); bricks[i].localScale = Vector3.one * Mathf.Max(0.001f, girth * s * fade * (lit ? 1.03f + 0.02f * Mathf.Sin(t * 40f) : 1f));
            }
            for (int i = 0; i < fires.Length; i++) { float s = Ez(0.7f, 1f, up) * (down > 0f ? 1f - Ez(0f, 0.18f, down) : 1f); fires[i].gameObject.SetActive(s > 0.02f); fires[i].SetPositionAndRotation(_stands + _side * (w * (i - (fires.Length - 1) * 0.5f)) + Vector3.up * (h * 7f), Quaternion.LookRotation(_to) * Quaternion.Euler(0f, 0f, 6f * Mathf.Sin(t * 7f + i * 2f))); fires[i].localScale = new Vector3(1f, (0.9f + 0.25f * Mathf.Sin(t * 13f + i * 1.9f)) * s, 1f) * (girth * Mathf.Max(0.02f, s)); }
        }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tHold) me.Act("Draw", t / tHold); else if (t < tGo) me.Act("Hover", Mathf.Repeat((t - tHold) / 1.6f, 1f)); else me.Act("Fire", (t - tGo) / REST);
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Deck(1f, 1f, 1f, 1f, 1f, 1f, 0f); Says(2, 1f, 1f); Finger(1f); }
            else if (t < tHit) Breaks(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.66f)) Go(swish, me.At(0.2f, 1f, 0f), 1f);
            if (Cue(1, t > 1.10f)) Go(fold, deck.position, 0.7f);
            if (Cue(2, t > 1.38f)) Go(fold, deck.position, 1f);
            if (Cue(3, t > 1.70f)) Go(fold, deck.position, 1f);
            if (Cue(4, t > 1.88f)) Go(fold, deck.position, 1f);
            if (Cue(5, t > 2.02f)) Go(up, deck.position, 1f);
            if (Cue(6, t > 2.36f)) { Go(boot, deck.position, 1f); bits.transform.SetPositionAndRotation(lid.position, Quaternion.LookRotation(Vector3.up)); bits.Emit(6); }
            Deck(Ez(0.60f, 0.72f, t), Ez(0.94f, 1.10f, t), t > 1.36f ? Up((t - 1.36f) / 0.42f) : 0f, t > 1.70f ? Up((t - 1.70f) / 0.35f) : 0f, t > 1.86f ? Up((t - 1.86f) / 0.35f) : 0f, Ez(2.02f, 2.18f, t), 0f); Says(t > 2.4f ? 0 : -1, 0f, 0f);
            if (t < 2.30f) { float e = Ez(0f, 2.3f, t); eye = me.At(0.62f - 0.12f * e, 1.40f, 2.35f - 0.55f * e); look = me.At(0f, 1.20f, 0.15f); fov = 45f; } else Reads(Ez(2.30f, 2.8f, t) * 0.2f);
        }

        // Over their shoulder, at what it says.
        private void Reads(float e) { eye = me.At(0.40f - 0.05f * e, 1.63f - 0.02f * e, -0.24f + 0.07f * e); look = me.At(-0.055f, 1.27f, 0.44f); fov = 37f; }
        // (And over the other one, when there's an arm in the way.)
        private void Other(float e) { eye = me.At(-0.50f + 0.04f * e, 1.62f, -0.16f + 0.05f * e); look = me.At(-0.03f, 1.28f, 0.42f); fov = 38f; }
        private void Finger(float e) { eye = me.At(0.72f - 0.06f * e, 1.02f, 1.42f - 0.08f * e); look = me.At(0.06f, 1.44f, 0.24f); fov = 46f; }

        private void Shows(float s)
        {
            if (_n < 7) _n = 7;
            if (Cue(7, s > 0.02f)) { voice.transform.position = deck.position; voice.PlayOneShot(typing, 1f); }
            if (Cue(8, s > 1.62f)) Go(stuck, deck.position, 1f);
            if (Cue(9, s > 1.86f)) Go(tapping, me.At(0.1f, 0.1f, 0.1f), 1f);
            if (Cue(10, s > 2.88f)) Go(rap, deck.position, 1f);
            if (Cue(11, s > 3.56f)) { Go(smack, deck.position, 1f); jolts.transform.position = wingR.position; jolts.Emit(12); dust.transform.position = deck.position; dust.Emit(4); }
            if (Cue(12, s > 3.74f)) { Go(yes, deck.position, 1f); stars.transform.position = lid.position + Vector3.up * (0.2f * me.size); stars.Emit(8); }
            float[] step = new float[] { 0f, 0.03f, 0.25f, 0.10f, 0.50f, 0.22f, 0.75f, 0.41f, 1.00f, 0.58f, 1.20f, 0.73f, 1.40f, 0.90f, 1.55f, 0.985f }; float done = 0f; for (int i = 0; i < step.Length; i += 2) if (s >= step[i]) done = i + 2 < step.Length ? Mathf.Lerp(step[i + 1], step[i + 3], Ez(step[i] + 0.12f, step[i + 2], s)) : step[i + 1];
            bool there = s > 3.74f; if (s > 1.55f) done = there ? 1f : 0.985f; float bump = s > 3.56f ? Mathf.Exp(-9f * (s - 3.56f)) : 0f; Deck(1f, 1f, 1f - 0.10f * bump, 1f, 1f, 1f, bump); Says(there ? 2 : s < 1.62f ? 0 : Mathf.Repeat(s * 2.2f, 1f) < 0.68f ? 1 : -1, done, there ? 0.6f : 0f);
            if (s < 1.60f && Mathf.Repeat(t * 11f, 1f) < 0.45f) { bits.transform.SetPositionAndRotation(me.Palm(SpellActor.RIGHT) - Vector3.up * (0.05f * me.size), Quaternion.LookRotation(Vector3.up)); bits.Emit(1); }
            if (s < 1.72f) Reads(0.2f + 0.8f * Ez(0f, 1.72f, s)); else if (s < 2.66f) { float e = Ez(1.72f, 2.66f, s); eye = me.At(0.24f, 1.40f, 1.95f - 0.12f * e); look = me.At(0f, 1.30f, 0.2f); fov = 40f; } else if (s < 3.30f) Other(Ez(2.66f, 3.30f, s)); else if (s < 3.76f) { eye = me.At(0.85f, 1.22f, 1.55f); look = me.At(0.04f, 1.32f, 0.2f); fov = 44f; roll = 3f * bump * Mathf.Sin(s * 60f); } else if (s < 4.26f) { roll = 0f; Reads(1f); } else Finger(Ez(4.26f, 5f, s));
        }

        private void Breaks(float s)
        {
            roll = 0f; if (_n < 13) _n = 13; bool hitIt = s > 0.27f; enter.localPosition = new Vector3(enter.localPosition.x, 0.026f - (hitIt ? 0.012f * Mathf.Exp(-6f * (s - 0.27f)) : 0f), enter.localPosition.z);
            if (Cue(13, hitIt)) { Go(press, enter.position, 1f); jolts.transform.position = enter.position; jolts.Emit(8); bits.transform.SetPositionAndRotation(lid.position, Quaternion.LookRotation(Vector3.up + _to)); bits.Emit(26); }
            if (Cue(14, s > 0.42f)) { Go(wall, _stands, 1f); dust.transform.position = _stands + Vector3.up * 0.1f; dust.Emit(6); }
            if (Cue(15, s > 0.64f)) Go(glide, _stands, 1f);
            if (Cue(16, s > 1.33f)) { Go(click, _tip, 1f); rings.transform.position = _tip; rings.Emit(2); }
            if (Cue(17, s > 1.44f)) { Go(crumble, _stands, 1f); dust.transform.position = _stands + Vector3.up * (0.8f * girth); dust.Emit(12); embers.transform.position = _stands + Vector3.up * girth; embers.Emit(20); }
            if (Cue(18, s > 2.18f)) { Go(click, _tip, 1f); rings.transform.position = _tip; rings.Emit(1); }
            Deck(1f, 1f, 1f, 1f, 1f, 1f, hitIt ? 0.5f * Mathf.Exp(-9f * (s - 0.27f)) : 0f); Says(2, 1f, hitIt ? 0f : 1f);
            if (s < 0.40f) { eye = me.At(0.88f, 1.44f, 0.62f); look = Vector3.Lerp(enter.position, me.At(0.05f, 1.34f, 0.30f), 0.3f); fov = 40f; } else if (s < 1.38f) { float e = Ez(0.40f, 1.38f, s); eye = me.At(0.80f, 1.80f, -1.25f + 0.15f * e); look = Vector3.Lerp(me.At(0f, 1.35f, 0.6f), _stands + Vector3.up * (0.9f * girth), 0.62f); fov = 50f; } else { float e = Ez(1.38f, 2.4f, s); eye = marks[0] - _to * (3.6f + 1.1f * girth - 0.3f * e) + _side * (2.1f + 0.5f * girth) + Vector3.up * (1.35f + 0.35f * girth); look = Vector3.Lerp(_stands, marks[0], 0.3f + 0.4f * e) + Vector3.up * (0.95f * girth); fov = 52f; }
            Wall(Ez(0.42f, 0.95f, s), s - 1.42f, s > 1.05f && s < 1.42f);
            Vector3 a = lid.position + Vector3.up * (0.15f * me.size), b = _stands - _side * (0.75f * girth) + Vector3.up * (1.75f * girth) - _to * 0.3f, c = _stands + Vector3.up * (1.05f * girth) - _to * (0.18f * girth), d = _stands + _side * (1.35f * girth) + Vector3.up * (1.65f * girth), over = marks[0] - _to * (0.7f * girth) + Vector3.up * (2.15f * girth);
            float dip = Mathf.Max(0f, 1f - Mathf.Abs(s - 1.35f) / 0.06f) + Mathf.Max(0f, 1f - Mathf.Abs(s - 2.19f) / 0.05f) + Mathf.Max(0f, 1f - Mathf.Abs(s - 2.38f) / 0.05f); Vector3 at = s < 1.0f ? Vector3.Lerp(a, b, Ez(0.48f, 1.0f, s)) : s < 1.4f ? Vector3.Lerp(b, c, Ez(1.0f, 1.24f, s)) : s < 1.75f ? Vector3.Lerp(c, d, Ez(1.45f, 1.75f, s)) : s < 2.10f ? Vector3.Lerp(d, over, Ez(1.75f, 2.05f, s)) : Vector3.Lerp(over, _aim, Ez(2.20f, 2.36f, s));
            Points(at, girth * Mathf.Lerp(0.12f, 0.95f, Ez(0.48f, 0.95f, s)) * Ez(0.44f, 0.52f, s), dip);
        }

        private void Lands(float s)
        {
            if (_n < 19) _n = 19; Wall(0f, 0f, false); Deck(1f, 1f, 1f, 1f, 1f, 1f, 0f); Says(2, 1f, 0f);
            if (Cue(19, true)) { Go(hit, _aim, 1f); Go(click, _aim, 1f); rings.transform.position = _aim; rings.Emit(3); embers.transform.position = _aim; embers.Emit(22); stars.transform.position = _aim; stars.Emit(12); jolts.transform.position = _aim; jolts.Emit(16); }
            if (Cue(20, s > 0.14f)) Go(error, _aim, 1f);
            if (Cue(21, s > 1.02f)) Go(took, _aim, 1f);
            float jolt = 0.10f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 61f), e = Ez(0f, LANDS, s); roll = jolt * 13f; eye = marks[0] - _to * (3.2f + 0.95f * girth - 0.3f * e) + _side * (1.7f - 0.4f * e) + Vector3.up * (0.95f + 0.42f * girth + jolt); look = marks[0] + Vector3.up * (1.08f * girth); fov = 57f;
            for (int i = 0; i < PANES; i++) { float a = s - 0.14f - 0.15f * i, k = Up(a / 0.3f) * (a > 0f ? 1f : 0f) * (1f - Ez(1.55f, 1.75f, s)); panes[i].gameObject.SetActive(k > 0.02f); Vector3 p = marks[0] - _to * ((0.55f + 0.12f * i) * girth) + _side * (girth * (i == 0 ? -0.55f : i == 1 ? 0.50f : i == 2 ? -0.30f : 0.42f)) + Vector3.up * (girth * (i == 0 ? 1.55f : i == 1 ? 1.25f : i == 2 ? 0.85f : 1.80f)); panes[i].SetPositionAndRotation(p, Quaternion.LookRotation(p - eye) * Quaternion.Euler(0f, 0f, 3f * Mathf.Sin(a * 40f) * Mathf.Exp(-6f * Mathf.Max(0f, a)))); panes[i].localScale = Vector3.one * Mathf.Max(0.001f, 1.25f * girth * k); }
            Points(_aim + (_side * 0.5f + Vector3.up * 0.3f) * (girth * Ez(0.25f, 0.6f, s)), girth * 0.95f * (1f - Ez(0.45f, 0.7f, s)), 0f); Take(s - 0.95f);
        }

        // What they'd got ready, coming away: s seconds of it.
        private void Take(float s)
        {
            for (int i = 0; i < LOOT; i++) { float a = s - 0.05f * i, k = Mathf.Clamp01(a / 1.15f); bool on = a > 0f && k < 1f; loot[i].gameObject.SetActive(on); if (!on) continue; Vector3 from = marks[0] + Vector3.up * (1.1f * girth) + Quaternion.AngleAxis(60f * i, Vector3.up) * _to * (0.6f * girth), into = lid.position + Vector3.up * (0.08f * me.size); float u = Ez(0.35f, 1f, k); Vector3 p = Vector3.Lerp(from + Vector3.up * (0.7f * girth * Ez(0f, 0.35f, k)), into, u) + Vector3.up * (1.1f * 4f * u * (1f - u)); loot[i].SetPositionAndRotation(p, Quaternion.LookRotation(p - eye) * Quaternion.Euler(0f, 0f, 40f * Mathf.Sin(a * 7f + i))); loot[i].localScale = Vector3.one * (Mathf.Lerp(1.1f * girth, 0.35f * me.size, u) * Ez(0f, 0.12f, k)); if (Mathf.Repeat(t * 31f + i * 0.4f, 1f) < 0.3f) { stars.transform.position = p; stars.Emit(1); } }
        }

        private void Leaves(float s)
        {
            roll = 0f; if (_n < 22) _n = 22; float c = s + ATTACKS + LANDS; pointer.gameObject.SetActive(false); foreach (Transform a in panes) a.gameObject.SetActive(false); Take(c - 3.35f);
            if (Cue(22, c > 4.62f)) { stars.transform.position = lid.position; stars.Emit(6); }
            if (Cue(23, c > 5.08f)) Go(fold, deck.position, 0.9f);
            if (Cue(24, c > 5.24f)) Go(fold, deck.position, 0.9f);
            if (Cue(25, c > 5.53f)) { Go(shut, deck.position, 0.5f); Go(creak, deck.position, 1f); }
            if (Cue(26, c > 5.79f)) { Go(shut, deck.position, 0.6f); Go(creak, deck.position, 1f); }
            if (Cue(27, c > 6.12f)) { Go(shut, deck.position, 1f); dust.transform.position = deck.position; dust.Emit(5); }
            if (Cue(28, c > 6.92f)) Go(tuck, me.At(0.18f, 0.95f, -0.1f), 1f);
            float right = 1f - Ez(5.02f, 5.12f, c), left = 1f - Ez(5.18f, 5.28f, c), open = c < 5.40f ? 1f : c < 5.53f ? 1f - Ez(5.40f, 5.53f, c) : c < 5.70f ? 0.34f * Up((c - 5.53f) / 0.15f) : c < 5.79f ? 0.34f * (1f - Ez(5.70f, 5.79f, c)) : c < 6.02f ? 0.46f * Up((c - 5.79f) / 0.18f) : 0.46f * (1f - Ez(6.02f, 6.12f, c));
            Deck(1f - Ez(6.90f, 7.00f, c), 1f - Ez(6.42f, 6.60f, c), open, left, right, 1f - Ez(4.95f, 5.05f, c), 0f); Says(c < 5.3f ? 2 : -1, c < 5.3f ? 1f : 0f, 0f);
            float e = Ez(4.4f, 8f, c); eye = me.At(0.34f - 0.08f * e, 1.36f, 2.10f - 0.12f * e); look = me.At(0f, 1.20f, 0.15f); fov = 42f;
        }

        // A minion's: a small one, and it only clicks.
        private void Quick()
        {
            float after = t - tHit; Vector3 a = home + Vector3.up * 1.05f; eye = home - _to * 3f + Vector3.up * 1.5f; if (Cue(0, true)) Go(glide, a, 0.4f); float u = Ez(0f, QUICK, t); Points(Vector3.Lerp(a, _aim, u), 0.5f * girth * (1f - Ez(0.2f, 0.45f, after)), Mathf.Max(0f, 1f - Mathf.Abs(after) / 0.06f));
            if (Cue(1, after >= 0f)) { Go(click, _aim, 0.6f); rings.transform.position = _aim; rings.Emit(2); jolts.transform.position = _aim; jolts.Emit(8); }
        }
    }
}
