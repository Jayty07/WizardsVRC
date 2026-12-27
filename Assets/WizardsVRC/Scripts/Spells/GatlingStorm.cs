using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Gatling Storm: what was in the coin purse (Tools/blender/spells/gatling_storm.py, Editor/Spells/GatlingStormBuilder.cs).
    ///   arrival   a coin purse. In go two fingers. It's stuck. It's still stuck. And out it comes, and it's bigger than they are, and the front of it goes down on the floor
    ///   display   the purse goes back where it lives. There's a cord, like a boat's: nothing. Nothing. (A look.) And it's running; and up it goes on the hip, with everything on them shaking
    ///   attack    all of it, for as long as they can hang on; and it shoves them back on their heels the whole time, and the empties pile up round their feet
    ///   result    the last one's the big one
    ///   exit      it's red hot. It seems a waste. A marshmallow: nearly; nearly; it's on fire. Phoo. It's lovely all the same
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class GatlingStorm : UdonSharpBehaviour
    {
        public const int CARD = 307, SLUGS = 14, CASES = 16, HITS = 8, BARRELS = 6;
        public const float ARRIVES = 3.2f, ATTACKS = 2.6f, LANDS = 1.8f, GOES = 4.4f, QUICK = 0.9f, REST = ATTACKS + LANDS + GOES, OPENS = 0.25f, CLOSES = 2.52f, SHOVE = 0.52f, FLY = 0.16f;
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
        public Transform gun, spin, cord, rope, purse, jawF, jawB, stick, raw, toast, burnt, flash, heapL, heapR;
        public Transform[] hots, slugs, cases;
        public ParticleSystem dust, exhaust, puffs, sparks, embers, rings, stars, flame, crumbs;
        public AudioSource fx, engine, barrels, voice;
        public AudioClip snap, creak, creak2, pop, thud, cough, cough2, vroom, idle, whirr, brrt, tinkle, clink, last, down, swish, sizzle, whoomp, phoo, munch, dies;
        public AudioClip[] hits;

        private Vector3 _to, _side, _aim, _cord0;
        private int _n, _hit;
        private float _turned, _was;
        private bool _known;

        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Runs(AudioSource s, AudioClip c, float v, float pitch) { s.transform.position = gun.position; s.volume = v; s.pitch = pitch; if (s.isPlaying && s.clip == c) return; s.clip = c; s.loop = true; s.Play(); }
        private void Puff(ParticleSystem p, Vector3 at, int n) { p.transform.position = at; p.Emit(n); }

        public void Ready() { }

        public void Open()
        {
            if (!_known) { _known = true; _cord0 = cord.localPosition; }
            _to = marks[0] - home; _to.y = 0f; _to /= Mathf.Max(0.01f, _to.magnitude); _side = Vector3.Cross(Vector3.up, _to); _aim = marks[0] - _to * (0.25f * girth) + Vector3.up * (1.05f * girth); _n = 0; _hit = 0; _turned = 0f; _was = 0f; roll = 0f;
            gun.gameObject.SetActive(false); purse.gameObject.SetActive(false); stick.gameObject.SetActive(false); flash.gameObject.SetActive(false); rope.gameObject.SetActive(false); heapL.gameObject.SetActive(false); heapR.gameObject.SetActive(false);
            foreach (Transform a in slugs) a.gameObject.SetActive(false); foreach (Transform a in cases) a.gameObject.SetActive(false); world.SetActive(true);
        }

        public void Shut() { engine.Stop(); barrels.Stop(); voice.Stop(); world.SetActive(false); }

        private Vector3 Nose() { return spin.TransformPoint(0f, 0f, 0.86f); }
        private float Shoved(float c) { return c < 0.25f ? 0f : c > 2.6f ? SHOVE : c < 0.8f ? SHOVE * 0.20f * (c - 0.25f) / 0.55f : c < 1.4f ? SHOVE * (0.20f + 0.28f * (c - 0.8f) / 0.6f) : c < 2.0f ? SHOVE * (0.48f + 0.28f * (c - 1.4f) / 0.6f) : SHOVE * (0.76f + 0.24f * (c - 2.0f) / 0.6f); }

        // The gun. big: how much of it there is; fast: how fast its barrels go round (turns a second); hot: how much of them's red; shake: how hard it's running.
        private void Gun(float big, float fast, float hot, float shake)
        {
            float d = Mathf.Clamp(t - _was, 0f, 0.1f); _was = t; _turned = Mathf.Repeat(_turned + 360f * fast * d, 360f); gun.gameObject.SetActive(big > 0.02f); me.Put(gun, SpellActor.RIGHT, big); if (shake > 0f) { gun.position += (Vector3.up * Mathf.Sin(t * 91f) + _side * Mathf.Sin(t * 73f)) * (0.0045f * shake * me.size); gun.rotation = gun.rotation * Quaternion.Euler(0.5f * shake * Mathf.Sin(t * 83f), 0.4f * shake * Mathf.Sin(t * 67f), 0f); }
            spin.localRotation = Quaternion.Euler(0f, 0f, _turned); for (int i = 0; i < BARRELS; i++) hots[i].localScale = hot < 0.02f ? Vector3.one * 0.001f : new Vector3(1f, 1f, Mathf.Clamp(hot, 0.02f, 1f));
        }

        // The handle on the cord: where the left hand has it (held), or back against the drum; and the cord between the two.
        private void Cord(float held)
        {
            cord.localPosition = _cord0; Vector3 at = cord.position, way = me.Palm(SpellActor.LEFT) - at; float far = way.magnitude * held; bool pulled = held > 0f && far > 0.03f * me.size; rope.gameObject.SetActive(pulled); if (!pulled) return;
            cord.position = at + way.normalized * far; rope.SetPositionAndRotation(at, Quaternion.LookRotation(way)); rope.localScale = new Vector3(me.size, me.size, far);
        }

        // The purse, in their left hand; open: its mouth.
        private void Purse(float big, float open) { purse.gameObject.SetActive(big > 0.02f); me.Put(purse, SpellActor.LEFT, big); jawF.localRotation = Quaternion.Euler(38f * open, 0f, 0f); jawB.localRotation = Quaternion.Euler(-38f * open, 0f, 0f); }

        // Everything that's in the air, s seconds after the trigger: what's on its way to them, and what's on its way out of the side.
        private void Air(float s)
        {
            float each = 0.047f; for (int i = 0; i < SLUGS; i++)
            {
                float gone = s - OPENS - each * i, turn = each * SLUGS, k = Mathf.Floor(gone / turn); float a = gone - k * turn, left = OPENS + each * i + k * turn; bool on = gone >= 0f && left < CLOSES && a < FLY; slugs[i].gameObject.SetActive(on); if (!on) continue;
                float r = i * 2.4f + k * 1.7f, w = 0.30f * girth; Vector3 from = Nose(), to = _aim + _side * (w * Mathf.Sin(r * 1.9f)) + Vector3.up * (w * 1.2f * Mathf.Cos(r * 2.7f)), p = Vector3.Lerp(from, to, a / FLY); slugs[i].SetPositionAndRotation(p, Quaternion.LookRotation(to - from)); slugs[i].localScale = Vector3.one * (0.9f + 0.25f * girth);
            }
            for (int i = 0; i < CASES; i++)
            {
                float gone = s - OPENS - 0.055f * i, turn = 0.055f * CASES, k = Mathf.Floor(gone / turn); float a = gone - k * turn, left = OPENS + 0.055f * i + k * turn; bool on = gone >= 0f && left < CLOSES + 0.06f; cases[i].gameObject.SetActive(on); if (!on) continue;
                float r = i * 1.7f + k * 2.3f; Vector3 out_ = Vector3.Cross(Vector3.up, ahead), from = me.At(0.36f, 0.84f, 0.38f - Shoved(left)); Vector3 p = from + (out_ * (0.75f + 0.4f * Mathf.Sin(r)) + Vector3.up * (1.6f + 0.5f * Mathf.Cos(r * 1.3f)) + ahead * (0.35f * Mathf.Sin(r * 2.1f))) * (a * me.size) - Vector3.up * (4.9f * a * a); if (p.y < home.y + 0.05f) { p.y = home.y + 0.05f; cases[i].gameObject.SetActive(a < 0.8f); }
                cases[i].SetPositionAndRotation(p, Quaternion.Euler(r * 90f + a * 900f, r * 50f, a * 500f)); cases[i].localScale = Vector3.one * (1.5f * me.size);
            }
        }

        // What's round their feet.
        private void Empties(float k)
        {
            bool on = k > 0.02f; heapR.gameObject.SetActive(on); heapL.gameObject.SetActive(k > 0.3f); if (!on) return; float l = Ez(0.3f, 1f, k); heapR.SetPositionAndRotation(me.At(0.52f, 0f, 0.05f - 0.6f * SHOVE), Quaternion.LookRotation(ahead)); heapR.localScale = new Vector3(0.45f + 0.65f * k, 0.12f + 1.1f * k, 0.45f + 0.75f * k) * me.size; heapL.SetPositionAndRotation(me.At(-0.10f, 0f, 0.34f - SHOVE), Quaternion.LookRotation(-_side)); heapL.localScale = new Vector3(0.3f + 0.5f * l, 0.1f + 0.75f * l, 0.3f + 0.5f * l) * me.size;
        }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tHold) me.Act("Haul", t / tHold); else if (t < tGo) me.Act("Turning", Mathf.Repeat(t - tHold, 1f)); else me.Act("Fire", (t - tGo) / REST);
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Gun(1f, 2.2f, 0f, 1f); Cord(0f); Smokes(1f); Runs(engine, idle, 0.6f, 1.1f); Runs(barrels, whirr, 0.35f, 1.2f); Hip(1f); }
            else if (t < tHit) Fires(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.10f)) Go(swish, me.At(-0.25f, 0.9f, 0f), 1f);
            if (Cue(1, t > 0.66f)) Go(snap, purse.position, 1f);
            if (Cue(2, t > 1.04f)) Go(creak, purse.position, 0.8f);
            if (Cue(3, t > 1.42f)) Go(creak2, purse.position, 1f);
            if (Cue(4, t > 2.10f)) { Go(pop, purse.position, 1f); Puff(stars, purse.position, 14); Puff(dust, purse.position, 3); }
            if (Cue(5, t > 2.56f)) { Go(thud, Nose(), 1f); Puff(dust, Nose(), 14); }
            if (Cue(6, t > 2.72f)) Go(clink, gun.position, 0.5f);
            // (All there is of it is between their fingers and its mouth; until it's all there.)
            float big = 0f; if (t > 2.10f) big = Mathf.Lerp(0.30f, 1f, Up((t - 2.10f) / 0.34f)); else if (t > 1.86f) big = Mathf.Clamp(Vector3.Distance(me.Palm(SpellActor.RIGHT), purse.position + Vector3.up * (0.06f * me.size)) / (1.36f * me.size), 0f, 0.34f) * Ez(1.86f, 1.94f, t);
            Purse(Ez(0.26f, 0.36f, t), t > 0.66f ? Up((t - 0.66f) / 0.2f) : 0f); Gun(big, 0f, 0f, 0f); Cord(0f); if (t > 1.42f && t < 1.55f || t > 1.04f && t < 1.15f) purse.position += _side * (0.004f * Mathf.Sin(t * 120f));
            if (t < 1.72f) { float e = Ez(0f, 1.72f, t); eye = me.At(-0.62f + 0.18f * e, 1.44f, 1.85f - 0.62f * e); look = me.At(-0.03f, 1.28f, 0.22f); fov = 42f; } else { float e = Ez(1.72f, 3.2f, t), j = t > 2.56f ? 0.05f * Mathf.Exp(-7f * (t - 2.56f)) * Mathf.Sin(t * 62f) : 0f; eye = me.At(-1.35f + 0.15f * e, 1.20f + j, 2.45f); look = me.At(0.10f, 0.98f + j, 0.30f); fov = 50f; }
        }

        private void Hip(float e) { roll = 0f; eye = me.At(0.98f - 0.08f * e, 1.52f, -1.12f + 0.10f * e); look = Vector3.Lerp(me.At(0.22f, 1.05f, 0.9f), _aim, 0.45f); fov = 48f; }
        private void Smokes(float k) { if (Mathf.Repeat(t * 9f, 1f) < 0.35f * k) Puff(exhaust, gun.TransformPoint(0.126f, 0.24f, 0.098f), 1); }

        private void Shows(float s)
        {
            if (_n < 7) _n = 7; float c = s + ARRIVES;
            if (Cue(7, c > 3.35f)) Go(snap, purse.position, 1f);
            if (Cue(8, c > 3.62f)) Go(swish, me.At(-0.25f, 0.9f, 0f), 0.7f);
            if (Cue(9, c > 4.08f)) Go(cough, gun.position, 1f);
            if (Cue(10, c > 4.24f)) Puff(exhaust, gun.TransformPoint(0.126f, 0.24f, 0.098f), 2);
            if (Cue(11, c > 4.59f)) Go(cough2, gun.position, 1f);
            if (Cue(12, c > 4.76f)) Puff(exhaust, gun.TransformPoint(0.126f, 0.24f, 0.098f), 4);
            if (Cue(13, c > 5.67f)) Go(vroom, gun.position, 1f);
            if (Cue(14, c > 5.84f)) { Puff(exhaust, gun.TransformPoint(0.126f, 0.24f, 0.098f), 12); Puff(sparks, gun.TransformPoint(0.126f, 0.24f, 0.098f), 6); }
            if (Cue(15, c > 6.50f)) Puff(dust, Nose(), 4);
            float run = Ez(5.72f, 5.95f, c), jerk = c > 4.10f && c < 4.5f ? Mathf.Exp(-9f * (c - 4.10f)) : c > 4.62f && c < 5.05f ? 1.4f * Mathf.Exp(-7f * (c - 4.62f)) : 0f;
            Purse(1f - Ez(3.60f, 3.70f, c), c < 3.36f ? 1f : 1f - Ez(3.36f, 3.42f, c)); Gun(1f, c < 5.8f ? 0.5f * jerk : 0.4f + 1.8f * Ez(6.9f, 7.9f, c), 0f, run * 1.5f + jerk * 2f); Cord(c > 4.02f && c < 5.90f ? 1f : c > 5f && c < 6f ? 1f - Ez(5.90f, 5.98f, c) : 0f); if (run > 0f) { Smokes(run); Runs(engine, idle, 0.6f * run, 0.85f + 0.25f * Ez(6.7f, 7.8f, c)); if (c > 6.8f) Runs(barrels, whirr, 0.35f * Ez(6.8f, 7.6f, c), 0.6f + 0.6f * Ez(6.8f, 7.9f, c)); }
            if (c < 3.95f) { float e = Ez(3.2f, 3.95f, c); eye = me.At(-0.52f, 1.46f, 1.80f - 0.1f * e); look = me.At(0.0f, 1.24f, 0.15f); fov = 42f; }
            else if (c < 5.04f) { float e = Ez(3.95f, 5.04f, c); eye = me.At(-1.32f + 0.08f * e, 1.22f, 1.62f); look = me.At(0.06f, 0.98f, 0.12f); fov = 48f; }
            else if (c < 5.56f) { float e = Ez(5.04f, 5.56f, c); eye = me.At(-0.62f, 1.46f, 1.50f - 0.12f * e); look = me.At(0.0f, 1.38f, 0.08f); fov = 32f - 3f * e; }
            else if (c < 7.0f) { float e = Ez(5.56f, 7.0f, c); eye = me.At(-1.55f + 0.25f * e, 1.10f, 2.10f); look = me.At(0.08f, 1.04f, 0.15f); fov = 52f; }
            else Hip(Ez(7.0f, 8.2f, c));
        }

        private void Fires(float s)
        {
            if (_n < 16) _n = 16; bool on = s > OPENS && s < CLOSES; float heat = Ez(0.5f, 2.4f, s), j = on ? 0.012f : 0f;
            if (Cue(16, s > 0.02f)) Runs(barrels, whirr, 0.5f, 1.7f);
            if (Cue(17, s > OPENS)) { voice.clip = brrt; voice.loop = true; voice.volume = 1f; voice.pitch = 1f; voice.transform.position = gun.position; voice.Play(); }
            if (Cue(18, s > 0.7f)) Go(tinkle, me.At(0.5f, 0.1f, 0f), 1f);
            if (Cue(19, s > 1.35f)) Go(tinkle, me.At(0.5f, 0.1f, -0.2f), 1f);
            if (Cue(20, s > 2.0f)) Go(tinkle, me.At(0.5f, 0.1f, -0.3f), 1f);
            if (Cue(21, s > CLOSES)) voice.Stop();
            Gun(1f, 2.2f + 4f * Ez(0f, OPENS, s), heat, on ? 3.2f : 1f); Cord(0f); Smokes(1f); Runs(engine, idle, 0.7f, 1.35f); Air(s); Empties(Ez(0.4f, 2.6f, s)); Flash(on);
            if (on && Mathf.Repeat(t * 17f, 1f) < 0.4f) Puff(dust, me.At(0.1f * Mathf.Sin(t * 31f), 0.05f, 0.1f - Shoved(s)), 1); if (on && Mathf.Repeat(t * 21f, 1f) < 0.4f) Puff(sparks, Nose(), 2);
            for (int guard = 0; guard < HITS && _hit < HITS - 1 && s > 0.47f + 0.30f * _hit; guard++) { Vector3 p = _aim + _side * (0.28f * girth * Mathf.Sin(_hit * 2.4f)) + Vector3.up * (0.34f * girth * Mathf.Cos(_hit * 1.7f)); Go(hits[_hit % 3], p, 0.9f); Puff(embers, p, 9); Puff(rings, p, 1); Puff(puffs, p, 2); _hit++; }
            float shake = j * Mathf.Sin(s * 97f); if (s < 0.70f) { Hip(1f); eye += Vector3.up * shake; } else if (s < 1.55f) { float e = Ez(0.70f, 1.55f, s); eye = me.At(-1.30f + 0.1f * e, 1.30f + shake, 1.95f - 0.5f * SHOVE); look = me.At(0.12f, 0.88f, 0.20f - Shoved(s)); fov = 53f; roll = shake * 60f; } else { float e = Ez(1.55f, 2.6f, s); eye = marks[0] - _to * (3.5f + 1.0f * girth - 0.3f * e) + _side * (1.9f + 0.4f * girth) + Vector3.up * (1.10f + 0.40f * girth + shake); look = marks[0] + Vector3.up * (1.02f * girth); fov = 54f; roll = shake * 40f; }
        }

        private void Flash(bool on) { flash.gameObject.SetActive(on); if (!on) return; int k = Mathf.FloorToInt(t * 38f); flash.SetPositionAndRotation(Nose(), gun.rotation * Quaternion.Euler(0f, 0f, k * 73f)); flash.localScale = Vector3.one * (me.size * (0.62f + 0.34f * Mathf.Repeat(k * 0.618f, 1f))); }

        private void Lands(float s)
        {
            if (_n < 22) _n = 22; Gun(1f, 6.2f * (1f - Ez(0.1f, 1.8f, s)) + 0.5f, 1f, 1f); Cord(0f); Smokes(0.7f); Runs(engine, idle, 0.5f, 1.35f - 0.4f * Ez(0f, 1.2f, s)); Air(s + ATTACKS); Empties(1f); Flash(false);
            if (Cue(22, true)) { voice.Stop(); Go(last, _aim, 1f); Go(down, gun.position, 0.8f); barrels.Stop(); Puff(embers, _aim, 40); Puff(rings, _aim, 4); Puff(sparks, _aim, 24); Puff(puffs, _aim, 12); Puff(stars, _aim, 10); }
            if (Cue(23, s > 1.05f)) Go(clink, me.At(0.5f, 0.1f, -0.2f), 1f);
            if (Mathf.Repeat(t * 8f, 1f) < 0.3f) Puff(puffs, _aim + _side * (0.3f * girth * Mathf.Sin(t * 7f)), 1); if (Mathf.Repeat(t * 9f, 1f) < 0.3f) Puff(exhaust, Nose(), 1);
            float jolt = 0.13f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 61f), e = Ez(0f, LANDS, s); roll = jolt * 11f; eye = marks[0] - _to * (3.1f + 0.95f * girth - 0.3f * e) + _side * (1.8f - 0.4f * e) + Vector3.up * (0.95f + 0.42f * girth + jolt); look = marks[0] + Vector3.up * (1.05f * girth); fov = 57f;
        }

        private void Leaves(float s)
        {
            roll = 0f; if (_n < 24) _n = 24; float c = s + ATTACKS + LANDS; bool dead = c > 7.98f; Empties(1f); Air(99f); float hot = 1f - Ez(6.6f, 8.6f, c); Gun(1f, 0.5f * (1f - Ez(4.4f, 6f, c)), hot, dead ? 0f : 0.8f); Cord(0f);
            if (!dead) { Smokes(0.5f); Runs(engine, idle, 0.35f, 0.92f); }
            if (Cue(24, c > 4.86f)) Go(swish, me.At(-0.25f, 0.9f, -SHOVE), 0.8f);
            if (Cue(25, c > 5.30f)) Go(sizzle, Nose(), 1f);
            if (Cue(26, c > 6.22f)) { Go(whoomp, Marsh(), 1f); Puff(flame, Marsh(), 5); }
            if (Cue(27, c > 6.72f)) { Go(phoo, me.Brow(), 1f); Puff(puffs, Marsh(), 5); }
            if (Cue(28, c > 7.12f)) Go(munch, me.Brow(), 1f);
            if (Cue(29, c > 7.40f)) Puff(crumbs, me.Brow() - Vector3.up * (0.09f * me.size) + ahead * (0.12f * me.size), 5);
            if (Cue(30, dead)) { engine.Stop(); Go(dies, gun.position, 1f); Puff(exhaust, gun.TransformPoint(0.126f, 0.24f, 0.098f), 12); }
            if (Cue(31, c > 8.31f)) { Go(thud, Nose(), 0.7f); Puff(dust, Nose(), 8); }
            float big = Ez(4.80f, 4.92f, c), done = Ez(5.4f, 6.1f, c); bool black = c > 6.24f, eaten = c > 7.12f; stick.gameObject.SetActive(big > 0.02f); me.Put(stick, SpellActor.LEFT, big); stick.rotation = stick.rotation * Quaternion.Euler(0f, 0f, 260f * Mathf.Clamp(c - 5.3f, 0f, 0.95f)); raw.localScale = Vector3.one * (eaten || done > 0.5f ? 0.001f : 1f); toast.localScale = Vector3.one * (!eaten && !black && done > 0.5f ? 1f : 0.001f); burnt.localScale = Vector3.one * (!eaten && black ? 1f : 0.001f);
            if (black && c < 6.72f) { if (Mathf.Repeat(t * 23f, 1f) < 0.6f) Puff(flame, Marsh() + Vector3.up * 0.02f, 1); } else if (c > 5.35f && c < 6.2f && Mathf.Repeat(t * 9f, 1f) < 0.3f) Puff(exhaust, Marsh(), 1); if (c < 6.6f && Mathf.Repeat(t * 7f, 1f) < 0.25f) Puff(exhaust, Nose(), 1);
            if (c < 5.24f) { float e = Ez(4.4f, 5.24f, c); eye = me.At(-1.40f + 0.1f * e, 1.35f, 2.35f - SHOVE); look = me.At(0.08f, 1.02f, 0.42f - SHOVE); fov = 50f; } else if (c < 6.44f) { float e = Ez(5.24f, 6.44f, c); eye = me.At(-0.92f + 0.06f * e, 1.70f, 1.62f - SHOVE); look = me.At(0.05f, 1.50f, 0.78f - SHOVE); fov = 46f - 4f * e; } else { float e = Ez(6.44f, 8.8f, c); eye = me.At(-0.46f + 0.04f * e, 1.50f, 1.62f - SHOVE + 0.35f * e); look = me.At(-0.02f, 1.42f - 0.22f * Ez(7.7f, 8.4f, c), 0.06f - SHOVE); fov = 40f + 8f * Ez(7.6f, 8.4f, c); }
        }

        private Vector3 Marsh() { return stick.TransformPoint(0f, 0f, 0.58f); }

        // A minion's: three, and one of those is a tracer.
        private void Quick()
        {
            float a = t - tHit; Vector3 from = home + Vector3.up * 1.05f; for (int i = 0; i < 3; i++) { float k = (t - (tHit - 0.30f + 0.10f * i)) / 0.12f; bool on = k > 0f && k < 1f; slugs[i].gameObject.SetActive(on); if (!on) continue; Vector3 to = _aim + _side * (0.2f * (i - 1)); slugs[i].SetPositionAndRotation(Vector3.Lerp(from, to, k), Quaternion.LookRotation(to - from)); slugs[i].localScale = Vector3.one * 0.7f; }
            if (Cue(0, a > -0.30f)) Go(hits[0], from, 0.4f);
            if (Cue(1, a >= 0f)) { Go(hits[2], _aim, 0.5f); Puff(embers, _aim, 10); Puff(rings, _aim, 1); }
        }
    }
}
