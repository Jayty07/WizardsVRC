using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Orbital Strike: somebody up there was asleep (Tools/blender/spells/orbital_strike.py, Editor/Spells/OrbitalStrikeBuilder.cs).
    ///   arrival   a box, with an aerial. It goes up. It goes up some more. And some more
    ///   display   ping. There's somebody at the other end of it, a long way over their heads, asleep, with its tea beside it. It's awake; it's looking; and there goes the tea. Down here: rings round everybody. A pair of dark glasses. And the lid comes up off the button
    ///   attack    one finger. They turn their back on it, and walk
    ///   result    one, two, three, four, and then the one that does it. They don't look round
    ///   exit      it's the tea. (Then they look round)
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class OrbitalStrike : UdonSharpBehaviour
    {
        public const int CARD = 313, MOST = 4, STRIKES = 4, STEPS = 6, WAVES = 3;
        public const float ARRIVES = 2.6f, ATTACKS = 3.0f, LANDS = 1.9f, GOES = 3.6f, QUICK = 0.9f, REST = ATTACKS + LANDS + GOES, HIGH = 70f, GLASSES = 6.38f, ROUND = 1.64f, CLONK = 4.92f;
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
        public Transform box, sweep, joy, go, flap, tip, shades, armL, armR, watcher, pupil, lidU, lidD, mask, cup, heavens, globe;
        public Transform[] lengths, blips, panels, farPanels, reticles, rays, domes, scorches, waves;
        public ParticleSystem pings, glints, zeds, sparks, dust, embers, smoke, steam;
        public AudioSource fx, air;
        public AudioClip swish, ping, snore, wake, panel, oops, locks, flick, cool, lid, click, charge, great, wind, step, falls, clonk, hm, down, crackle;
        public AudioClip[] ups, strikes;

        private Vector3 _x, _to, _mid, _sky, _cupAt;
        private float _wide;
        private int _n, _many, _hit, _foot;

        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Puff(ParticleSystem p, Vector3 at, int n) { p.transform.position = at; p.Emit(n); }
        private Vector3 S(float x, float y, float z) { return _sky + _x * x + Vector3.up * y + ahead * z; }

        public void Ready() { }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _many = Mathf.Clamp(count, 1, MOST); _mid = Vector3.zero; for (int i = 0; i < _many; i++) _mid += marks[i]; _mid /= _many; _wide = 0f; for (int i = 0; i < _many; i++) _wide = Mathf.Max(_wide, Vector3.Distance(marks[i], _mid)); _to = _mid - home; _to.y = 0f; _to /= Mathf.Max(0.01f, _to.magnitude); _sky = home + Vector3.up * HIGH; _cupAt = _sky;
            _n = 0; _hit = 0; _foot = 0; roll = 0f; box.gameObject.SetActive(false); shades.gameObject.SetActive(false); cup.gameObject.SetActive(false); Space(false); Off(reticles); Off(rays); Off(domes); Off(scorches); Off(waves); world.SetActive(true);
        }

        public void Shut() { air.Stop(); world.SetActive(false); }

        private void Off(Transform[] l) { foreach (Transform a in l) a.gameObject.SetActive(false); }
        private void Space(bool on) { watcher.gameObject.SetActive(on); heavens.gameObject.SetActive(on); globe.gameObject.SetActive(on); if (!on) return; heavens.SetPositionAndRotation(_sky, Quaternion.Euler(0f, t * 1.5f, 0f)); globe.SetPositionAndRotation(_sky, Quaternion.Euler(0f, t * 5f, 0f)); }

        // The box, in their left hand. big: how much of it there is; high: how much of its aerial's out (0 to 1); sway: how far that's swinging; open: the lid; press: the button; way: the stick.
        private void Box(float big, float high, float sway, float open, float press, Vector2 way)
        {
            box.gameObject.SetActive(big > 0.02f); me.Put(box, SpellActor.LEFT, big); float h = Mathf.Clamp(high, 0.03f, 1f); lengths[0].localScale = new Vector3(1f, h, 1f); lengths[0].localRotation = Quaternion.Euler(0.4f * sway * Mathf.Sin(t * 9f), 0f, 0.3f * sway * Mathf.Sin(t * 7f)); for (int i = 1; i < lengths.Length; i++) { lengths[i].localPosition = new Vector3(0f, 0.30f, 0f); lengths[i].localRotation = Quaternion.Euler(sway * h * Mathf.Sin(t * 9f - i * 0.5f), 0f, 0.7f * sway * h * Mathf.Sin(t * 7f - i * 0.5f)); }
            float lit = Mathf.Repeat(t * 1.5f, 1f) < 0.35f ? 1.35f : 0.9f; tip.localScale = new Vector3(lit, lit / h, lit); flap.localRotation = Quaternion.Euler(150f * open, 0f, 0f); go.localPosition = new Vector3(0f, -0.012f, -0.038f + 0.007f * press); joy.localRotation = Quaternion.Euler(way.y * 24f, 0f, -way.x * 24f); sweep.localRotation = Quaternion.Euler(0f, 0f, -t * 210f);
        }
        private void Blips(float k) { for (int i = 0; i < blips.Length; i++) blips[i].localScale = Vector3.one * (k > 0.02f && i < Mathf.Max(1, _many) ? k * (0.75f + 0.35f * Mathf.Sin(t * 11f + i)) : 0.001f); }

        // The glasses: in their fingers, or on; lift: up on their forehead; skew: knocked askew.
        private void Shades(float big, float on, float open, float lift, float skew)
        {
            shades.gameObject.SetActive(big > 0.02f); armL.localRotation = Quaternion.Euler(0f, -84f * (1f - open), 0f); armR.localRotation = Quaternion.Euler(0f, 84f * (1f - open), 0f); Quaternion q = me.Nod(), hand = me.Grip(SpellActor.RIGHT); float s = me.size * Mathf.Lerp(1f, me.Apart(), on);
            Vector3 face = me.Eyes() + q * new Vector3(0f, 0.004f + 0.075f * lift, 0.052f - 0.012f * lift) * s; shades.SetPositionAndRotation(Vector3.Lerp(me.Palm(SpellActor.RIGHT) + hand * new Vector3(0f, 0.02f, 0.05f) * me.size, face, on), Quaternion.Slerp(hand, q, on) * Quaternion.Euler(-40f * lift, 0f, 13f * skew)); shades.localScale = Vector3.one * Mathf.Max(0.001f, s * big);
        }

        // The one up there. open: its eye; masked: the mask's still on (1), or up on its forehead (0); out_: its panels; down_: it's turned to look at us; hot: what's behind its eye; gaze: where it's looking.
        private void Watcher(float open, float masked, float out_, float down_, float hot, Vector2 gaze)
        {
            Space(true); Quaternion asleep = Quaternion.LookRotation(-ahead - _x * 0.30f + Vector3.up * 0.05f) * Quaternion.Euler(0f, 0f, 13f * masked), over = Quaternion.LookRotation(Vector3.down, -ahead); watcher.SetPositionAndRotation(_sky + Vector3.up * (0.10f * Mathf.Sin(t * 1.3f)), Quaternion.Slerp(asleep, over, down_)); watcher.localScale = Vector3.one * (1f + 0.012f * hot * Mathf.Sin(t * 77f));
            lidU.localRotation = Quaternion.Euler(-74f * open, 0f, 0f); lidD.localRotation = Quaternion.Euler(74f * open, 0f, 0f); mask.localPosition = new Vector3(0f, 0.02f + 0.40f * (1f - masked), 0.56f - 0.10f * (1f - masked)); mask.localRotation = Quaternion.Euler(-32f * (1f - masked), 0f, 6f * (1f - masked)); pupil.localRotation = Quaternion.Euler(gaze.y, gaze.x, 0f); pupil.localScale = new Vector3(1f + 0.45f * hot, 1f + 0.45f * hot, 1f + 0.05f * hot);
            for (int i = 0; i < 2; i++) { float sd = i == 0 ? -1f : 1f; panels[i].localRotation = Quaternion.Euler(0f, 0f, sd * 100f * (1f - out_)); farPanels[i].localRotation = Quaternion.Euler(0f, 0f, -sd * 176f * (1f - Mathf.Clamp01(out_ * 1.6f - 0.6f))); }
        }

        private void Rings(float k, float locked) { for (int i = 0; i < MOST; i++) { bool on = i < _many && k > 0.02f; reticles[i].gameObject.SetActive(on); if (!on) continue; float s = girth * Mathf.Lerp(1.9f, 0.95f, locked) * k * (1f + 0.04f * Mathf.Sin(t * 13f)); reticles[i].SetPositionAndRotation(marks[i] + Vector3.up * 0.05f, Quaternion.Euler(0f, 210f * t * (1f - 0.75f * locked), 0f)); reticles[i].localScale = new Vector3(s, 1f, s); } }

        // Where the k-th of the four comes down.
        private Vector3 Spot(int k) { Vector3 m = marks[k % _many]; if (_many > 1) return m; float a = 1.1f + k * 2.2f; return m + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * (0.75f * girth); }
        private float When(int k) { return 1.22f + 0.38f * k; }

        // Everything that's come down so far, c seconds after the button.
        private void Sky(float c)
        {
            float great = c - ATTACKS; for (int k = 0; k < MOST; k++)
            {
                float a = c - When(k), g = great; bool big = g >= -0.02f && k < _many; Vector3 at = big ? marks[k] : Spot(k); if (big) a = g + 0.02f; float w = big ? 2.0f * girth : 0.85f, life = big ? 0.75f : 0.30f;
                bool there = a >= 0f && a < life; rays[k].gameObject.SetActive(there); if (there) { float n = w * (a < 0.05f ? a / 0.05f : 1f - Ez(0.35f, 1f, a / life)); rays[k].SetPositionAndRotation(at, Quaternion.Euler(0f, t * 800f, 0f)); rays[k].localScale = new Vector3(n, 40f, n); }
                float r = big ? 1.75f * girth : 0.80f, b = a / (big ? 0.85f : 0.40f); bool burst = a >= 0f && b < 1f; domes[k].gameObject.SetActive(burst); if (burst) { float o = r * (1f - Mathf.Exp(-6f * b)); domes[k].SetPositionAndRotation(at + Vector3.up * 0.02f, Quaternion.Euler(0f, k * 70f + t * 90f, 0f)); domes[k].localScale = new Vector3(o, o * (1f - 0.92f * Ez(0.35f, 1f, b)) * 1.15f, o); }
                bool mark = g > 0.15f && k < _many; scorches[k].gameObject.SetActive(mark); if (mark) { scorches[k].SetPositionAndRotation(marks[k] + Vector3.up * 0.045f, Quaternion.Euler(0f, k * 100f, 0f)); float o = 1.25f * girth * Ez(0.15f, 0.4f, g); scorches[k].localScale = new Vector3(o, 1f, o); }
            }
            for (int i = 0; i < WAVES; i++) { float a = great - 0.12f * i; bool on = a > 0f && a < 0.9f; waves[i].gameObject.SetActive(on); if (!on) continue; float o = (1.2f + 1.0f * i) * girth + 6.5f * (1f - Mathf.Exp(-3.2f * a)); waves[i].SetPositionAndRotation(_mid + Vector3.up * 0.08f, Quaternion.Euler(0f, i * 45f + 30f, 0f)); waves[i].localScale = new Vector3(o, 5f * (1f - a / 0.9f) + 0.1f, o); }
        }
        private float Shakes(float c) { float j = 0f; for (int k = 0; k < STRIKES; k++) { float a = c - When(k); if (a > 0f && a < 0.6f) j += 0.018f * Mathf.Exp(-9f * a) * Mathf.Sin(a * 70f); } float g = c - ATTACKS; if (g > 0f) j += 0.10f * Mathf.Exp(-3.6f * g) * Mathf.Sin(g * 63f); return j; }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tHold) me.Act("Dial", t / tHold); else if (t < tGo) me.Act("Wait", Mathf.Repeat((t - tHold) / 1.6f, 1f)); else me.Act("Walk", (t - tGo) / REST);
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Box(1f, 1f, 1.2f, 1f, 0f, Vector2.zero); Blips(1f); Shades(1f, 1f, 1f, 0f, 0f); Rings(1f, 1f); Aims(1f); }
            else Walks(t - tGo);
        }

        private float Aerial(float s) { return 0.30f * Ez(0.82f, 1.08f, s) + 0.40f * Ez(1.28f, 1.52f, s) + 0.30f * Ez(1.72f, 2.02f, s); }

        private void Arrives()
        {
            if (Cue(0, t > 0.28f)) Go(swish, me.At(-0.25f, 0.9f, -0.05f), 1f);
            if (Cue(1, t > 0.82f)) Go(ups[0], box.position, 0.9f);
            if (Cue(2, t > 1.28f)) Go(ups[1], box.position, 1f);
            if (Cue(3, t > 1.74f)) Go(ups[2], box.position, 1f);
            Box(Ez(0.26f, 0.36f, t), Aerial(t), t > 2.0f ? 1.2f + 6f * Mathf.Exp(-4f * (t - 2.0f)) : 1f, 0f, 0f, Vector2.zero); Blips(0f);
            float e = Ez(1.10f, 2.1f, t); eye = me.At(-0.58f - 0.16f * e, 1.44f - 0.42f * e, 1.95f + 0.62f * e); look = me.At(0f, 1.24f + 0.38f * e, 0.22f); fov = 43f + 13f * e;
        }

        // Over their shoulder: the button; and what it's for.
        private void Aims(float e) { roll = 0f; eye = me.At(-0.52f + 0.03f * e, 1.70f, -0.20f + 0.04f * e); look = Vector3.Lerp(me.At(-0.04f, 1.19f, 0.40f), _mid, 0.05f); fov = 44f - 3f * e; }

        private void Shows(float s)
        {
            if (_n < 4) _n = 4; float c = s + ARRIVES;
            if (Cue(4, s > 0.10f)) { Go(ping, tip.position, 1f); Puff(pings, tip.position, 3); }
            if (Cue(5, s > 0.64f)) Go(snore, S(0f, 0f, -2.6f), 1f);
            if (Cue(6, s > 1.02f)) { Go(ping, S(0f, 0f, -2.6f), 0.5f); Puff(pings, S(-0.5f, -0.9f, -1.0f), 3); }
            if (Cue(7, s > 1.14f)) { Go(wake, S(0f, 0f, -2.6f), 1f); Puff(glints, watcher.TransformPoint(0f, 0.4f, 0.6f), 8); }
            if (Cue(8, s > 1.42f)) Go(panel, S(0f, 0f, -2.6f), 1f);
            if (Cue(9, s > 1.86f)) { _cupAt = cup.position; Go(oops, S(0f, 0f, -2.6f), 1f); Puff(steam, _cupAt, 5); }
            if (Cue(10, s > 2.62f)) Go(locks, box.position, 1f);
            if (Cue(11, s > 3.44f)) Go(flick, me.Palm(SpellActor.RIGHT), 1f);
            if (Cue(12, s > 3.80f)) { Go(cool, me.Eyes(), 1f); Puff(glints, me.Eyes() + me.Nod() * new Vector3(-0.05f, 0.02f, 0.09f) * me.size, 4); }
            if (Cue(13, s > 4.42f)) Go(lid, box.position, 1f);
            float round = Ez(2.40f, 2.55f, s) * (1f - Ez(2.80f, 2.90f, s)); Box(1f, 1f, 1.2f, Up((s - 4.40f) / 0.25f) * (s > 4.40f ? 1f : 0f), 0f, new Vector2(Mathf.Sin(s * 22f), Mathf.Cos(s * 22f)) * round); Blips(Ez(2.5f, 2.6f, s)); Rings(Ez(2.48f, 2.62f, s), Ez(2.62f, 3.0f, s)); Shades(Ez(3.20f, 3.28f, s), Ez(3.60f, 3.76f, s), Ez(3.40f, 3.48f, s), 0f, 0f);
            if (s >= 0.62f && s < 2.36f) { Wakes(s); return; }
            cup.gameObject.SetActive(false); Space(false);
            if (s < 0.62f) { float e = Ez(0f, 0.62f, s); eye = me.At(-0.42f, 1.36f, 1.30f); look = Vector3.Lerp(me.At(0f, 1.70f, 0.3f), tip.position + Vector3.up * 0.2f, e); fov = 56f; }
            else if (s < 3.06f) Aims(0.5f * Ez(2.36f, 3.06f, s));
            else if (s < 4.22f) { float e = Ez(3.06f, 4.22f, s); eye = me.At(-0.30f, 1.55f, 1.42f - 0.12f * e); look = me.At(0f, 1.50f, 0.12f); fov = 36f - 2f * e; }
            else Aims(Ez(4.22f, 5f, s));
        }

        // Up there.
        private void Wakes(float s)
        {
            float on = Up((s - 1.14f) / 0.35f) * (s > 1.14f ? 1f : 0f), turned = Ez(1.70f, 2.05f, s); Vector2 gaze = s < 1.40f ? new Vector2(-16f * Mathf.Sin((s - 1.14f) * 16f), 0f) : new Vector2(0f, 9f * Ez(1.9f, 2.1f, s)); Watcher(on, 1f - Mathf.Clamp01(on), Up((s - 1.42f) / 0.35f) * (s > 1.42f ? 1f : 0f), turned, 0f, gaze);
            if (s < 1.10f && Mathf.Repeat(t * 3f, 1f) < 0.10f) Puff(zeds, watcher.TransformPoint(0.35f, 0.45f, 0.5f), 1); if (s < 1.80f && Mathf.Repeat(t * 7f, 1f) < 0.15f) Puff(steam, watcher.TransformPoint(0.50f, -0.17f, 0.60f), 1);
            cup.gameObject.SetActive(true); float a = s - 1.86f; if (a < 0f) cup.SetPositionAndRotation(watcher.TransformPoint(0.50f, -0.288f, 0.60f), watcher.rotation * Quaternion.Euler(0f, 40f, 0f)); else cup.SetPositionAndRotation(_cupAt + (_x * -0.5f - ahead * 0.5f) * a - Vector3.up * (0.2f * a + 3.2f * a * a), Quaternion.Euler(a * 340f, 40f, a * 260f)); cup.localScale = Vector3.one * 1.5f;
            float e = Ez(0.62f, 2.36f, s); eye = S(-1.05f + 0.25f * e, 0.42f, -3.15f + 0.1f * e); look = S(0.05f, -0.10f - 0.35f * Ez(1.8f, 2.3f, s), 0f); fov = 50f;
        }

        private void Walks(float c)
        {
            if (_n < 14) _n = 14; bool above = c > 0.36f && c < 1.02f; float z = -Mathf.Min(ROUND, c < 0.95f ? 0f : (c - 0.95f) * 0.74f);
            if (Cue(14, c > 0.13f)) Go(click, box.position, 1f);
            if (Cue(15, c > 0.40f)) Go(charge, above ? S(0f, 0f, -2f) : home, 0.9f);
            for (int g = 0; g < STEPS && _foot < STEPS && c > 1.35f + 0.45f * _foot; g++) { Vector3 f = me.At(0.08f * (_foot % 2 == 0 ? -1f : 1f), 0.03f, z - 0.1f); Go(step, f, 0.8f); Puff(dust, f, 1); _foot++; }
            for (int g = 0; g < STRIKES && _hit < STRIKES && c > When(_hit); g++) { Vector3 p = Spot(_hit); Go(strikes[_hit % 2], p, 0.95f); Puff(embers, p + Vector3.up * 0.3f, 12); Puff(dust, p + Vector3.up * 0.2f, 6); Puff(sparks, p + Vector3.up * 0.4f, 8); _hit++; }
            if (Cue(16, c >= ATTACKS)) { Go(great, _mid, 1f); air.clip = wind; air.loop = false; air.volume = 1f; air.transform.position = home; air.Play(); for (int i = 0; i < _many; i++) { Puff(embers, marks[i] + Vector3.up * girth, 26); Puff(smoke, marks[i] + Vector3.up * (0.5f * girth), 10); Puff(sparks, marks[i] + Vector3.up * girth, 14); } }
            if (Cue(17, c > ATTACKS + 0.30f)) Puff(dust, home + ahead * 0.6f + Vector3.up * 0.3f, 14);
            if (Cue(18, c > 4.40f)) Go(falls, me.At(0f, 3f, -ROUND), 1f);
            if (Cue(19, c > CLONK)) { Go(clonk, me.Brow(), 1f); Puff(glints, me.Brow() + Vector3.up * (0.14f * me.size), 6); }
            if (Cue(20, c > 6.96f)) { Go(hm, me.Brow(), 1f); Go(crackle, _mid, 1f); }
            if (Cue(21, c > 7.88f)) Go(down, box.position, 1f);
            float sway = 2f + 5f * Mathf.Exp(-5f * Mathf.Abs(c - 3.1f)) + 6f * Mathf.Exp(-6f * Mathf.Abs(c - CLONK - 0.1f)), lift = Ez(6.60f, 6.82f, c) * (1f - Ez(7.22f, 7.38f, c)), skew = c > CLONK ? 1f - Ez(6.55f, 6.62f, c) : 0f; Box(1f, 1f - 0.97f * Ez(7.84f, 8.20f, c), sway, 1f - Ez(0.6f, 0.7f, c), c < 0.3f ? Mathf.Clamp01(1f - Mathf.Abs(c - 0.16f) / 0.05f) : 0f, Vector2.zero); Blips(c < 3f ? 1f : 0f); Shades(1f, 1f, 1f, lift, skew); Rings(1f - Ez(ATTACKS - 0.05f, ATTACKS + 0.05f, c), 1f); Sky(c); Tea(c);
            if (c > 3.4f && Mathf.Repeat(t * 5f, 1f) < 0.25f) for (int i = 0; i < _many; i++) Puff(smoke, marks[i] + Vector3.up * (0.3f * girth), 1); if (c > 3.1f && c < 5f && Mathf.Repeat(t * 9f, 1f) < 0.3f) Puff(embers, home + ahead * 1.2f + Vector3.up * 2.4f, 1);
            float j = Shakes(c); roll = 0f; if (above) { float hot = Ez(0.40f, 0.95f, c); Watcher(1f - 0.45f * hot, 0f, 1f, 1f, hot, Vector2.zero); bool out_ = c > 0.93f; float e = Ez(0.36f, 1.02f, c); eye = S(1.55f - 0.2f * e, -1.75f, -2.3f + 0.2f * e); look = S(0f, -0.15f, 0f); fov = 50f; if (out_) { rays[3].gameObject.SetActive(true); rays[3].SetPositionAndRotation(S(0f, -9f, 0f), Quaternion.Euler(0f, t * 800f, 0f)); rays[3].localScale = new Vector3(0.9f, 8.4f, 0.9f); } return; }
            Space(false); if (c <= 0.36f) Aims(1f);
            else if (c < 4.16f) { float e = Ez(1.0f, 4.16f, c); eye = me.At(0.52f - 0.14f * e, 0.98f + j, -3.55f - 0.35f * e); look = Vector3.Lerp(me.At(0f, 1.20f + j * 1.3f, -0.9f), _mid + Vector3.up * girth, 0.10f); fov = 54f; roll = j * 60f; }
            else if (c < 6.22f) { float e = Ez(5.1f, 5.6f, c); eye = me.At(0.46f, 1.46f - 0.1f * e, -3.70f); look = me.At(0f, 1.46f - 0.40f * e + 0.34f * Ez(5.80f, 6.0f, c), -ROUND); fov = 42f + 6f * e; }
            else if (c < 6.98f) { float e = Ez(6.22f, 6.98f, c); eye = me.At(-1.85f + 0.12f * e, 1.52f, -1.30f); look = me.At(0f, 1.50f, -ROUND); fov = 36f; }
            else if (c < 7.56f) { eye = me.At(0.55f, 1.86f, -ROUND - 0.55f); look = _mid + Vector3.up * (0.35f * girth); fov = 50f; }
            else { eye = me.At(-0.42f, 1.42f, -3.60f); look = me.At(0f, 1.36f, -ROUND); fov = 46f; }
        }

        // The tea. It's been a long way.
        private void Tea(float c)
        {
            float a = c - CLONK; bool on = a > -0.42f; if (!on) { cup.gameObject.SetActive(false); return; } cup.gameObject.SetActive(true); cup.localScale = Vector3.one * (1.15f * me.size); Vector3 head = me.Brow() + Vector3.up * (0.13f * me.size), floor = me.At(0.24f, 0.012f, -ROUND - 0.62f);
            if (a < 0f) { cup.SetPositionAndRotation(head - Vector3.up * (a * 14f), Quaternion.Euler(a * 700f, 30f, a * 500f)); return; } if (_cupAt.y > home.y + 20f) _cupAt = head;
            float k = Mathf.Clamp01(a / 0.72f), after = Mathf.Max(0f, a - 0.72f); Vector3 p = Vector3.Lerp(_cupAt, floor, k); p.y = Mathf.Lerp(_cupAt.y, floor.y, k * k) + 0.62f * me.size * 4f * k * (1f - k) * 0.55f; p.y += 0.10f * me.size * Mathf.Abs(Mathf.Sin(after * 14f)) * Mathf.Exp(-7f * after); float w = Mathf.Exp(-3.2f * after) * 26f; cup.SetPositionAndRotation(p, k < 1f ? Quaternion.Euler(-560f * (1f - k), 40f, 330f * (1f - k)) : Quaternion.Euler(w * Mathf.Sin(after * 21f), 40f, w * Mathf.Cos(after * 21f)));
        }

        // A minion's: one, from not all that high.
        private void Quick()
        {
            float a = t - tHit; reticles[0].gameObject.SetActive(a < 0f); reticles[0].SetPositionAndRotation(marks[0] + Vector3.up * 0.05f, Quaternion.Euler(0f, t * 300f, 0f)); float s = girth * Mathf.Lerp(1.5f, 0.7f, Mathf.Clamp01(t / QUICK)); reticles[0].localScale = new Vector3(s, 1f, s); bool on = a >= -0.03f && a < 0.25f; rays[0].gameObject.SetActive(on); if (on) { float n = 0.45f * girth * (1f - Ez(0.05f, 0.25f, a)); rays[0].SetPositionAndRotation(marks[0], Quaternion.identity); rays[0].localScale = new Vector3(n, 20f, n); }
            if (Cue(0, true)) Go(ping, home, 0.25f); if (Cue(1, a >= 0f)) { Go(strikes[1], marks[0], 0.4f); Puff(embers, marks[0] + Vector3.up * girth, 10); Puff(dust, marks[0] + Vector3.up * 0.2f, 4); }
        }
    }
}
