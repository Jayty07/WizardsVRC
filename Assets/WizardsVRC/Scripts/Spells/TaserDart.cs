using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Taser Dart: a little red light, and nobody can leave a light like that alone (Tools/blender/spells/taser_dart.py, Editor/Spells/TaserDartBuilder.cs).
    ///   arrival   is anybody looking? From inside their coat, something you wind up
    ///   display   it has a red light, and the light runs about on the floor, and nobody can leave a light like that alone: they're after it, on all but all fours. Ahem. How much? All of it
    ///   attack    out goes a plug, on a wire. Tok. And then they press the button
    ///   result    everything lights up: whoever's at one end of the wire, and whoever's at the other
    ///   exit      it reels itself in, and the end of it gets them on the fingers. It always does
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class TaserDart : UdonSharpBehaviour
    {
        public const int CARD = 301, WIRE = 16, ARCS = 4;
        public const float ARRIVES = 2.4f, ATTACKS = 1.7f, LANDS = 1.7f, GOES = 3.6f, QUICK = 0.9f, REST = ATTACKS + LANDS + GOES, SHOT = 0.50f, FLIGHT = 0.35f, HOME = 4.62f;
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
        public Transform gun, crank, prongL, prongR, lens, button, dial, loaded, plug, dot;
        public Transform[] wire, arcs;
        public Renderer cord;
        public ParticleSystem glints, puffs, sparks, smoke, rings, ouch, pips;
        public AudioSource fx, voice;
        public AudioClip rummage, pop, wind, pip, skitter, swat, tug, turn, ding, fire, tok, zap, fizz, reel, snap, shake;

        private Vector3 _x, _to, _side, _aim, _mark;
        private int _n;
        private float _gap;

        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Ready() { }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _to = marks[0] - home; _to.y = 0f; _to /= Mathf.Max(0.01f, _to.magnitude); _side = Vector3.Cross(Vector3.up, _to); _aim = marks[0] - _to * (0.34f * girth) + Vector3.up * (1.05f * girth); _gap = 0f;
            _n = 0; roll = 0f; gun.gameObject.SetActive(false); plug.gameObject.SetActive(false); cord.gameObject.SetActive(false); dot.gameObject.SetActive(false); foreach (Transform a in arcs) a.gameObject.SetActive(false); world.SetActive(true);
        }

        public void Shut() { voice.Stop(); world.SetActive(false); }

        // The thing itself, in their hand. big: how much of it there is; open: its prongs; wound: how many times round the handle's been; much: where the knob's pointing (0 to 1); full: the plug's still in it.
        private void Gun(float big, float open, float wound, float much, bool full, float press)
        {
            gun.gameObject.SetActive(big > 0.02f); me.Put(gun, SpellActor.RIGHT, 1.1f * big); prongL.localRotation = Quaternion.Euler(0f, 24f - 24f * open, 0f); prongR.localRotation = Quaternion.Euler(0f, -24f + 24f * open, 0f);
            crank.localRotation = Quaternion.Euler(360f * wound, 0f, 0f); dial.localRotation = Quaternion.Euler(-24f, 0f, 0f) * Quaternion.Euler(0f, -83f + 166f * much, 0f) * Quaternion.Euler(24f, 0f, 0f); loaded.localScale = Vector3.one * (full ? Mathf.Clamp(open, 0.001f, 1f) : 0.001f); button.localPosition = new Vector3(0f, 0.020f, 0.052f - 0.006f * press); lens.localScale = Vector3.one * (dot.gameObject.activeSelf ? 1.15f + 0.1f * Mathf.Sin(t * 31f) : 0.6f);
        }

        // The light: on the floor, or on somebody. off: which way whatever it's on faces.
        private void Light(Vector3 at, Vector3 off, float s) { dot.gameObject.SetActive(s > 0.02f); dot.SetPositionAndRotation(at, Quaternion.LookRotation(Mathf.Abs(off.y) > 0.9f ? ahead : Vector3.up, off)); dot.localScale = Vector3.one * s * (1f + 0.08f * Mathf.Sin(t * 23f)); }

        // Where on the floor it's got to, s seconds after it was switched on (x, z of theirs).
        private Vector3 Runs(float s)
        {
            float[] at = new float[] { 0f, 0.30f, 1.05f, 0.40f, -0.40f, 1.15f, 0.62f, -0.36f, 1.10f, 0.82f, 0.46f, 0.95f, 1.00f, 0.42f, 0.98f, 1.16f, -0.10f, 0.72f, 1.42f, -0.09f, 0.72f, 1.47f, 0.24f, 1.02f, 1.60f, 0.26f, 0.95f, 1.74f, 0.30f, 0.86f, 1.94f, 0.30f, 0.86f, 1.99f, -0.18f, 1.10f, 2.14f, -0.34f, 0.80f, 2.32f, 0.10f, 0.62f, 2.50f, 0.13f, 0.30f, 9f, 0.13f, 0.30f };
            int i = 0; while (i < at.Length / 3 - 2 && at[i * 3 + 3] < s) i++; float k = Ez(at[i * 3], at[i * 3 + 3], s); return me.At(Mathf.Lerp(at[i * 3 + 1], at[i * 3 + 4], k), 0.03f, Mathf.Lerp(at[i * 3 + 2], at[i * 3 + 5], k));
        }

        // The wire, from a to b: how far it hangs, and how it snakes about.
        private void Wire(Vector3 a, Vector3 b, float sag, float snake)
        {
            cord.gameObject.SetActive(true); Vector3 d = b - a, s = Vector3.Cross(Vector3.up, d).normalized, was = a;
            for (int i = 0; i < WIRE; i++) { float u = i / (WIRE - 1f), h = 4f * u * (1f - u); Vector3 p = a + d * u - Vector3.up * (sag * h) + (s * Mathf.Sin(u * 21f + t * 26f) + Vector3.up * Mathf.Cos(u * 17f - t * 31f)) * (snake * Mathf.Min(1f, 5f * u) * Mathf.Min(1f, 5f * (1f - u))); wire[i].position = p; if (i > 0 && (p - was).sqrMagnitude > 0.000001f) wire[i - 1].rotation = Quaternion.LookRotation(p - was); was = p; }
            wire[WIRE - 1].rotation = wire[WIRE - 2].rotation;
        }

        private Vector3 Nose() { return gun.TransformPoint(0f, 0.098f, 0.17f); }
        private void Plug(Vector3 at, Vector3 way, float spin) { plug.gameObject.SetActive(true); plug.SetPositionAndRotation(at, Quaternion.LookRotation(way) * Quaternion.Euler(0f, 0f, spin)); plug.localScale = Vector3.one * 1.7f; }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tHold) me.Act("Draw", t / tHold); else if (t < tGo) me.Act("Aim", Mathf.Repeat((t - tHold) / 2f, 1f)); else me.Act("Fire", (t - tGo) / REST);
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Gun(1f, 1f, 2.5f, 1f, true, 0f); Finds(1f); Over(1f); }
            else if (t < tHit) Shoots(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.74f)) Go(rummage, me.At(0f, 1.25f, 0.15f), 1f);
            if (Cue(1, t > 1.28f)) { Go(pop, gun.position, 1f); glints.transform.position = Nose(); glints.Emit(6); }
            if (Cue(2, t > 1.62f)) Go(wind, gun.position, 1f);
            Gun(Ez(0.98f, 1.05f, t), Up((t - 1.28f) / 0.35f) * (t > 1.28f ? 1f : 0f), 2.5f * Mathf.Clamp01((t - 1.62f) / 0.68f), 0f, true, 0f);
            float e = Ez(0f, 2.4f, t); eye = me.At(-0.42f + 0.22f * e, 1.36f, 2.35f - 0.75f * e); look = me.At(0.02f, 1.24f, 0.1f); fov = 45f;
        }

        private void Shows(float s)
        {
            if (_n < 3) _n = 3; float on = s - 0.10f, dash = 0f;
            if (Cue(3, s > 0.10f)) { Go(pip, gun.position, 1f); pips.transform.position = Runs(0f); pips.Emit(4); }
            if (Cue(4, s > 0.48f)) Go(skitter, dot.position, 1f);
            if (Cue(5, s > 1.12f)) Go(skitter, dot.position, 1f);
            if (Cue(6, s > 1.44f)) { Go(swat, me.At(-0.08f, 0.1f, 0.72f), 1f); puffs.transform.position = me.At(-0.09f, 0.06f, 0.72f); puffs.Emit(5); }
            if (Cue(7, s > 1.52f)) Go(skitter, dot.position, 1f);
            if (Cue(8, s > 1.95f)) { Go(swat, me.At(0.2f, 0.1f, 0.8f), 1f); puffs.transform.position = me.At(0.22f, 0.06f, 0.80f); puffs.Emit(5); }
            if (Cue(9, s > 2.05f)) Go(skitter, dot.position, 1f);
            if (Cue(10, s > 3.06f)) Go(tug, me.At(0f, 1.4f, 0.2f), 1f);
            if (Cue(11, s > 3.72f)) Go(turn, gun.position, 1f);
            if (Cue(12, s > 3.86f)) Go(turn, gun.position, 1f);
            if (Cue(13, s > 4.00f)) { Go(turn, gun.position, 1f); Go(ding, gun.position, 1f); glints.transform.position = dial.position; glints.Emit(5); }
            if (Cue(14, s > 4.42f)) Go(pip, gun.position, 1f);
            if (on > 0f && s < 3.05f) Light(Runs(on), Vector3.up, 1.5f * me.size * Mathf.Clamp01(on / 0.08f)); else if (s >= 3.05f && s < 4.42f) dot.gameObject.SetActive(false); else if (s >= 4.42f) Finds(Ez(4.42f, 4.95f, s));
            float much = 0.5f * Up((s - 3.72f) / 0.12f) * (s > 3.72f ? 1f : 0f) + 0.5f * Up((s - 3.98f) / 0.14f) * (s > 3.98f ? 1f : 0f); Gun(1f, 1f, 2.5f, much, true, on > 0f && on < 0.2f ? 1f : 0f);
            if (s < 0.95f) { float e = Ez(0f, 0.95f, s); eye = me.At(-0.95f + 0.1f * e, 1.10f, 2.55f); look = me.At(0f, 0.72f, 0.45f); fov = 46f; }
            else if (s < 2.42f) { float e = Ez(0.95f, 2.42f, s); eye = me.At(-1.05f + 0.35f * e, 0.42f, 2.35f - 0.1f * e); look = me.At(0.05f, 0.55f, 0.45f); fov = 46f; roll = -3f; }
            else if (s < 3.44f) { float e = Ez(2.42f, 3.44f, s); roll = 0f; eye = me.At(0.10f, 1.02f + 0.38f * Ez(0.5f, 1f, e), 1.90f); look = me.At(0.02f, 0.98f + 0.38f * Ez(0.5f, 1f, e), 0.15f); fov = 40f; }
            else if (s < 4.30f) { float e = Ez(3.44f, 4.30f, s); eye = dial.position + (_x * 0.27f + Vector3.up * 0.33f - ahead * 0.09f) * me.size; look = dial.position; fov = 38f - 4f * e; }
            else Over(Ez(4.30f, 5f, s));
        }

        // The light's on them now: up from their feet, a wander, and between the eyes. Over their own shoulder, at whoever it is.
        private void Finds(float k) { float w = Mathf.Repeat(t, 100f); Vector3 d = -_to; float y = Mathf.Lerp(0.05f, 1.40f, k) * girth; Light(marks[0] - _to * (0.40f * girth) + Vector3.up * (y + 0.03f * girth * Mathf.Sin(w * 2.7f)) + _side * (0.05f * girth * Mathf.Sin(w * 1.9f) + 0.22f * girth * Mathf.Sin(k * Mathf.PI)), d, 1.7f * girth); }
        private void Over(float e) { roll = 0f; eye = me.At(0.52f, 1.70f, -0.95f + 0.08f * e); look = Vector3.Lerp(me.At(0.02f, 1.42f, 0.7f), marks[0] + Vector3.up * (1.1f * girth), 0.6f); fov = 42f; }

        // Everything lit, at their end of it.
        private void Lit(float how) { for (int i = 0; i < ARCS; i++) { bool on = how > 0.02f && Mathf.Repeat(t * 23f + i * 0.37f, 1f) < 0.55f; arcs[i].gameObject.SetActive(on); if (!on) continue; int k = Mathf.FloorToInt(t * 23f + i * 0.37f) + i * 5; arcs[i].SetPositionAndRotation(marks[0] + Vector3.up * (girth * (0.45f + 0.33f * i)), Quaternion.Euler(24f * Mathf.Sin(k * 2.1f), k * 77f, 24f * Mathf.Cos(k * 3.3f))); arcs[i].localScale = Vector3.one * (girth * (0.62f + 0.10f * Mathf.Sin(k * 1.7f)) * how); } }

        private void Shoots(float s)
        {
            if (_n < 15) _n = 15; bool gone = s > SHOT; Gun(1f, gone ? 1f + 0.4f * Mathf.Exp(-12f * (s - SHOT)) : 1f, 2.5f, 1f, !gone, s > 1.16f ? 1f : 0f); if (!gone) { Finds(1f); Over(1f); } else dot.gameObject.SetActive(false);
            if (Cue(15, gone)) { _mark = _aim; Go(fire, Nose(), 1f); glints.transform.position = Nose(); glints.Emit(8); smoke.transform.position = Nose(); smoke.Emit(3); }
            if (Cue(16, s > SHOT + FLIGHT)) { Go(tok, _aim, 1f); glints.transform.position = _aim; glints.Emit(6); }
            if (Cue(17, s > 1.18f)) { voice.transform.position = Vector3.Lerp(gun.position, _aim, 0.5f); voice.PlayOneShot(zap, 1f); }
            float u = Mathf.Clamp01((s - SHOT) / FLIGHT); if (gone) { Vector3 at = Vector3.Lerp(Nose(), _aim, u) + Vector3.up * (0.25f * 4f * u * (1f - u)); float after = Mathf.Max(0f, s - SHOT - FLIGHT); Plug(at, u < 1f ? _aim - Nose() : _to + Vector3.up * (0.4f * Mathf.Exp(-9f * after) * Mathf.Sin(after * 55f)), 900f * u); Wire(Nose(), at - plug.forward * 0.12f, u < 1f ? 0f : 0.30f * Ez(0f, 0.25f, after), u < 1f ? 0.06f : 0f); }
            if (s > 1.18f) { Runs2(s - 1.18f); Lit(0.55f * Ez(1.18f, 1.3f, s)); }
            if (s < SHOT + 0.06f) Over(1f); else if (s < 1.02f) { Vector3 at = plug.position; eye = marks[0] - _to * (1.7f + 0.7f * girth) + _side * (0.75f * girth) + Vector3.up * (1.15f * girth); look = Vector3.Lerp(at, _aim, 0.6f); fov = 44f; } else { float e = Ez(1.02f, 1.7f, s), j = s > 1.2f ? 0.010f : 0f; eye = me.At(-0.62f, 1.36f + j * Mathf.Sin(s * 90f), 1.62f - 0.12f * e); look = me.At(0.04f, 1.36f, 0.28f); fov = 40f; }
        }

        // What runs along the wire, a since it was switched on.
        private void Runs2(float a) { if (Mathf.Repeat(t * 47f, 1f) < 0.7f) { float u = Mathf.Repeat(a * 3.3f, 1f); sparks.transform.position = Vector3.Lerp(Nose(), _aim, u) - Vector3.up * (0.30f * 4f * u * (1f - u)); sparks.Emit(2); } if (Mathf.Repeat(t * 29f, 1f) < 0.45f) { sparks.transform.position = me.Brow() + new Vector3(Mathf.Sin(t * 91f), Mathf.Cos(t * 67f), Mathf.Sin(t * 53f)) * (0.17f * me.size); sparks.Emit(1); } }

        private void Lands(float s)
        {
            if (_n < 18) _n = 18; bool on = s < 1.30f; float how = on ? 1f + 0.35f * Mathf.Exp(-4f * s) : Mathf.Clamp01(1f - (s - 1.30f) / 0.12f); Gun(1f, 1f, 2.5f, 1f, false, on ? 1f : 0f); Plug(_aim, _to, 0f); Wire(Nose(), _aim - _to * 0.12f, 0.30f, on ? 0.035f : 0f); Lit(how); if (on) Runs2(s);
            if (Cue(18, true)) { sparks.transform.position = _aim; sparks.Emit(26); rings.transform.position = _aim; rings.Emit(3); }
            if (Cue(19, s > 0.55f)) { rings.transform.position = _aim; rings.Emit(2); }
            if (Cue(20, s > 1.32f)) { Go(fizz, _aim, 1f); smoke.transform.position = marks[0] + Vector3.up * (1.5f * girth); smoke.Emit(7); }
            float jolt = (on ? 0.028f : 0f) * Mathf.Sin(s * 83f) + 0.10f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 61f), e = Ez(0f, LANDS, s); roll = jolt * 13f; eye = marks[0] - _to * (3.1f + 0.95f * girth - 0.3f * e) + _side * (1.75f - 0.4f * e) + Vector3.up * (0.95f + 0.40f * girth + jolt); look = marks[0] + Vector3.up * (1.02f * girth); fov = 56f;
        }

        private void Leaves(float s)
        {
            roll = 0f; if (_n < 21) _n = 21; float c = s + ATTACKS + LANDS; Lit(0f);
            if (Cue(21, c > 3.62f)) Go(reel, gun.position, 1f);
            if (Cue(22, c > HOME)) { Go(snap, gun.position, 1f); ouch.transform.position = me.Palm(SpellActor.LEFT); ouch.Emit(7); }
            if (Cue(23, c > 4.70f)) Go(shake, me.At(-0.3f, 1.3f, 0.2f), 1f);
            if (Cue(24, c > 6.30f)) Go(rummage, me.At(0f, 1.25f, 0.15f), 0.7f);
            bool back = c > HOME; float k = Ez(3.66f, HOME, c); Gun(1f - Ez(6.40f, 6.48f, c), back ? 1f - Ez(5.6f, 5.8f, c) : 1f, 2.5f + 9f * k, 1f - Ez(5.4f, 5.6f, c), back, 0f);
            if (!back) { Vector3 n = Nose(), end = Vector3.Lerp(_aim, n + ahead * 0.2f, k) + (Vector3.up * Mathf.Sin(c * 17f) + _side * Mathf.Cos(c * 13f)) * (0.32f * Mathf.Sin(k * Mathf.PI)); Plug(end, c < 3.62f ? _to : (end - n).normalized, 700f * k); Wire(n, end - plug.forward * 0.12f, 0.30f * (1f - k), 0.10f * Mathf.Sin(k * Mathf.PI)); } else { plug.gameObject.SetActive(false); cord.gameObject.SetActive(false); }
            if (c < HOME - 0.05f) { eye = me.At(0.62f, 1.66f, -0.92f); look = Vector3.Lerp(me.At(0f, 1.3f, 0.6f), _aim, 0.45f); fov = 48f; } else { float e = Ez(HOME, 7f, c), j = 0.03f * Mathf.Exp(-9f * (c - HOME)) * Mathf.Sin(c * 80f); eye = me.At(0.40f - 0.2f * e, 1.30f + Mathf.Max(-0.03f, j), 2.15f - 0.1f * e); look = me.At(-0.04f, 1.22f, 0.1f); fov = 42f; }
        }

        // A minion's: the plug, and one crack of it.
        private void Quick()
        {
            float after = t - tHit; Vector3 a = home + Vector3.up * 1.05f; if (Cue(0, true)) Go(fire, a, 0.5f); if (after < 0.35f) { float u = Mathf.Clamp01(t / QUICK); Vector3 at = Vector3.Lerp(a, _aim, u); Plug(at, _aim - a, 900f * u); Wire(a, at - plug.forward * 0.12f, 0f, u < 1f ? 0.05f : 0f); Lit(after >= 0f ? 0.8f : 0f); } else { plug.gameObject.SetActive(false); cord.gameObject.SetActive(false); Lit(0f); }
            if (Cue(1, after >= 0f)) { Go(tok, _aim, 0.5f); sparks.transform.position = _aim; sparks.Emit(12); rings.transform.position = _aim; rings.Emit(1); }
        }
    }
}
