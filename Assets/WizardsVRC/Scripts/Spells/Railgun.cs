using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Railgun: a gun in three pieces, and there isn't room behind anybody's back for one of them (Tools/blender/spells/railgun.py, Editor/Spells/RailgunBuilder.cs).
    ///   arrival   from behind their back, a handle. From behind their back, something to go on the end of it. And from behind their back, a good deal more than there's room for there
    ///   display   six coils, one after another; the gravel gets up to look; and a needle that goes to the end of the dial and leans on it till the glass cracks. That's as good as it gets: up to the shoulder
    ///   attack    it winds itself up; and then there isn't a sound. And then there is
    ///   result    a line through the whole of the ring, and through whoever was standing in it; and at the other end of the line somebody's a yard further back than they were
    ///   exit      what a gun. The front falls off. They have a look at what's left, and it goes over their shoulder
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class Railgun : UdonSharpBehaviour
    {
        public const int CARD = 306, COILS = 6, WAVES = 7, GRAVEL = 12;
        public const float ARRIVES = 3.0f, ATTACKS = 1.42f, LANDS = 1.88f, GOES = 4.0f, QUICK = 0.9f, REST = ATTACKS + LANDS + GOES, SHOT = 1.38f, SLIDE = 0.92f, LOOSE = 4.28f, THROWN = 5.95f;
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
        public Transform gun, works, rails, heat, lever, needle, crack, ready, beam;
        public Transform[] coils, waves, gravel;
        public ParticleSystem sparks, dust, smoke, embers, glow, glass;
        public AudioSource fx, hum;
        public AudioClip pulled, longer, clack, on, whine, crackle, rise, fire, skid, hit, hiss, bits, rest, far, clap;
        public AudioClip[] notes;

        private Vector3 _to, _side, _aim, _works0, _rails0, _from, _line, _fell, _went;
        private Quaternion _fellQ, _wentQ;
        private int _n;
        private bool _known;

        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Puff(ParticleSystem p, Vector3 at, int n) { p.transform.position = at; p.Emit(n); }

        public void Ready() { }

        public void Open()
        {
            if (!_known) { _known = true; _works0 = works.localPosition; _rails0 = rails.localPosition; }
            _to = marks[0] - home; _to.y = 0f; _to /= Mathf.Max(0.01f, _to.magnitude); _side = Vector3.Cross(Vector3.up, _to); _aim = marks[0] + Vector3.up * (1.08f * girth);
            _n = 0; roll = 0f; gun.gameObject.SetActive(false); beam.gameObject.SetActive(false); foreach (Transform a in waves) a.gameObject.SetActive(false); foreach (Transform a in gravel) a.gameObject.SetActive(false); world.SetActive(true);
        }

        public void Shut() { hum.Stop(); world.SetActive(false); }

        private Vector3 Nose() { return rails.TransformPoint(0f, 0f, 0.94f); }
        private float Slid(float c) { return c < SHOT ? 0f : SLIDE * (1f - Mathf.Exp(-3.6f * (c - SHOT))); }

        // One of the pieces their left hand brings: at: where that hand has it; onto: how far it is from there to where it goes; much: how much of it's come out from behind them.
        private void Piece(Transform p, Vector3 home0, Vector3 at, float onto, float much)
        {
            p.localPosition = home0; p.localRotation = Quaternion.identity; p.localScale = new Vector3(Mathf.Min(1f, 0.001f + much * 3f), Mathf.Min(1f, 0.001f + much * 3f), Mathf.Max(0.001f, much)); if (onto >= 1f) return;
            Quaternion q = me.Grip(SpellActor.LEFT); p.SetPositionAndRotation(Vector3.Lerp(me.Palm(SpellActor.LEFT) + q * (at * me.size), p.position, onto), Quaternion.Slerp(q, p.rotation, onto));
        }

        // What's lit: how many of its coils (0 to 6), how far round the needle is (0 to 1; past 1, it's leaning on the pin), whether the glass has gone, and how hot the rails are.
        private void Lit(float n, float much, bool broken, float hot)
        {
            for (int i = 0; i < COILS; i++) { float k = Mathf.Clamp01(n - i); float s = Mathf.Lerp(0.55f, 1f, Up(k)) + (k > 0f ? 0.05f * Mathf.Sin(t * 37f - i * 1.1f) : 0f); coils[i].localScale = new Vector3(s, s, 1f); }
            needle.localRotation = Quaternion.Euler(-34f, 0f, 0f) * Quaternion.Euler(0f, -126f + 252f * much + (much > 0.04f ? (2f + 5f * much) * Mathf.Sin(t * 61f) * Mathf.Sin(t * 23f) : 0f), 0f) * Quaternion.Euler(34f, 0f, 0f); crack.localScale = Vector3.one * (broken ? 1f : 0.001f); ready.localScale = Vector3.one * (n >= 5.9f && Mathf.Repeat(t * 3f, 1f) < 0.6f ? 1f : 0.001f); heat.localScale = new Vector3(Mathf.Clamp(hot, 0.001f, 1f), 1f, 1f);
        }

        // The gravel: up, how high it's got (0 to 1); blown: seconds since it was blown away (under 0: it hasn't been); still: it's stopped where it was.
        private void Gravel(float up, float blown, bool still)
        {
            for (int i = 0; i < GRAVEL; i++)
            {
                float a = i * 2.4f, r = 0.55f + 0.22f * (i % 4), h = 0.18f + 0.16f * ((i * 5) % 7), w = still ? 0f : t; Vector3 p = me.At(Mathf.Cos(a) * r, 0.03f + h * up * Ez(0f, 0.25f, up) + 0.035f * up * Mathf.Sin(w * 2.6f + i), 0.15f + Mathf.Sin(a) * r); float s = Mathf.Clamp01(up * 9f) * (0.6f + 0.18f * (i % 4));
                if (blown > 0f) { Vector3 o = p - me.At(0f, 0f, 0.15f); o.y = 0f; p += o.normalized * (3.4f * blown * me.size) + Vector3.up * (1.4f * blown - 4.9f * blown * blown); if (p.y < home.y + 0.04f) p.y = home.y + 0.04f; s *= 1f - Ez(0.5f, 0.9f, blown); }
                gravel[i].gameObject.SetActive(s > 0.02f); gravel[i].SetPositionAndRotation(p, Quaternion.Euler(i * 47f + w * 40f * up, i * 91f + w * 55f * up, i * 23f)); gravel[i].localScale = Vector3.one * Mathf.Max(0.001f, s * me.size);
            }
        }

        // The line, a since it was drawn: from the end of the rails, through them, and on; and what it does to the air on its way.
        private void Line(float a)
        {
            bool there = a >= 0f && a < 0.46f; beam.gameObject.SetActive(there); float far = Vector3.Dot(_aim - _from, _line);
            if (there) { Vector3 start = _from + _line * Mathf.Min(0f, Vector3.Dot(Nose() - _from, _line)); float w = (a < 0.05f ? 0.35f + 0.65f * a / 0.05f : 1f - Ez(0.08f, 0.46f, a)) * (0.75f + 0.25f * girth); beam.SetPositionAndRotation(start, Quaternion.LookRotation(_line) * Quaternion.Euler(0f, 0f, 700f * a)); beam.localScale = new Vector3(w, w, far + 7f); }
            for (int i = 0; i < WAVES; i++) { float b = a - 0.012f * i, u = i / (WAVES - 1f); bool now = b > 0f && b < 0.55f; waves[i].gameObject.SetActive(now); if (!now) continue; float open = 1f - Mathf.Exp(-7f * b), big = i == WAVES - 2 ? 1.9f * girth : 0.55f + 0.6f * u; waves[i].SetPositionAndRotation(_from + _line * Mathf.Lerp(0.15f, far * 1.2f, u), Quaternion.LookRotation(_line) * Quaternion.Euler(0f, 0f, i * 40f)); waves[i].localScale = new Vector3(big * open, big * open, Mathf.Max(0.02f, 1f - b / 0.55f)); }
        }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tHold) me.Act("Build", t / tHold); else if (t < tGo) me.Act("Hold", Mathf.Repeat((t - tHold) / 1.2f, 1f)); else me.Act("Fire", (t - tGo) / REST);
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { me.Put(gun, SpellActor.RIGHT, 1f); Lit(6f, 1.03f, true, 0f); Gravel(1f, 0f, false); Behind(1f, 0f); Trembles(1f); }
            else if (t < tHit) Shoots(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.50f)) Go(pulled, me.At(0.15f, 1f, -0.1f), 1f);
            if (Cue(1, t > 1.00f)) Go(pulled, me.At(-0.15f, 1f, -0.1f), 1f);
            if (Cue(2, t > 1.50f)) { Go(clack, works.position, 1f); Puff(sparks, works.position, 8); }
            if (Cue(3, t > 1.98f)) Go(longer, me.At(-0.15f, 1.6f, 0f), 1f);
            if (Cue(4, t > 2.61f)) { Go(clack, rails.position, 1f); Puff(sparks, rails.position, 14); }
            if (Cue(5, t > 2.87f)) { Go(on, lever.position, 1f); hum.clip = whine; hum.loop = true; hum.volume = 0.2f; hum.pitch = 0.7f; hum.transform.position = works.position; hum.Play(); }
            float big = Ez(0.52f, 0.66f, t); gun.gameObject.SetActive(big > 0.02f); me.Put(gun, SpellActor.RIGHT, big); Lit(0f, 0f, false, 0f); lever.localRotation = Quaternion.Euler(0f, 0f, t > 2.86f ? 0f : -44f);
            Piece(works, _works0, new Vector3(0f, 0.10f, -0.304f), Ez(1.42f, 1.50f, t), Ez(1.02f, 1.18f, t)); Piece(rails, _rails0, new Vector3(0.04f, 0.043f, 0.05f), Ez(2.53f, 2.62f, t), Ez(1.98f, 2.26f, t));
            float e = Ez(0f, 3f, t); eye = me.At(-1.55f + 0.20f * e, 1.40f, 2.10f - 0.20f * e); look = me.At(0.02f, 1.20f + 0.12f * Ez(1.8f, 2.1f, t) - 0.12f * Ez(2.2f, 2.6f, t), 0.30f); fov = 47f;
        }

        // Everything near it, being shaken.
        private void Trembles(float k) { if (Mathf.Repeat(t * 9f, 1f) < 0.2f) { float a = t * 7.3f; Puff(dust, me.At(Mathf.Cos(a) * 0.6f, 0.05f, Mathf.Sin(a) * 0.6f), 1); } if (Mathf.Repeat(t * 13f, 1f) < 0.25f * k) Puff(glow, works.TransformPoint(0f, 0f, 0.06f + 0.3f * Mathf.Repeat(t * 1.7f, 1f)), 1); }
        // Over their shoulder, along it.
        private void Behind(float e, float j) { roll = 0f; eye = me.At(-0.74f + 0.06f * e, 1.56f - 0.04f * e + j, -1.02f + 0.12f * e); look = Vector3.Lerp(me.At(0.06f, 1.30f, 0.9f), _aim, 0.5f); fov = 46f - 3f * e; }

        private void Shows(float s)
        {
            if (_n < 6) _n = 6; float n = 0f; for (int i = 0; i < COILS; i++) n += Mathf.Clamp01((s - 0.40f - 0.36f * i) / 0.22f);
            for (int i = 0; i < COILS; i++) if (Cue(6 + i, s > 0.40f + 0.36f * i)) { Go(notes[i], coils[i].position, 0.9f); Puff(glow, coils[i].position, 5); }
            if (Cue(12, s > 2.44f)) { Go(crackle, needle.position, 1f); Puff(glass, needle.position, 10); }
            if (Cue(13, s > 3.92f)) Go(clack, gun.position, 0.35f);
            float much = 0.62f * Ez(0.4f, 2.05f, s) + 0.38f * Ez(2.10f, 2.40f, s) + (s > 2.44f ? 0.03f : 0f); me.Put(gun, SpellActor.RIGHT, 1f); Lit(n, much, s > 2.44f, 0f); Gravel(Ez(0.8f, 3.6f, s), 0f, false); if (s > 0.6f) Trembles(Ez(0.6f, 3f, s)); hum.transform.position = works.position; hum.pitch = 0.7f + 0.5f * much; hum.volume = 0.2f + 0.45f * Ez(0.2f, 2.4f, s);
            if (s < 0.72f) { float e = Ez(0f, 0.72f, s); eye = me.At(-1.75f + 0.1f * e, 0.52f, 1.95f); look = me.At(0f, 0.92f, 0.35f); fov = 52f; }
            else if (s < 2.02f) { float e = Ez(0.72f, 2.02f, s); eye = me.At(-1.02f + 0.16f * e, 1.36f - 0.04f * e, 0.98f - 0.10f * e); look = me.At(0.10f, 1.22f, 0.36f); fov = 44f; }
            else if (s < 2.62f) { Vector3 d = needle.position; eye = d + (Vector3.Cross(Vector3.up, ahead) * 0.25f + Vector3.up * 0.33f - ahead * 0.12f) * me.size; look = d; fov = 30f - 4f * Ez(2.02f, 2.62f, s); }
            else if (s < 3.50f) { float e = Ez(2.62f, 3.50f, s); eye = me.At(-0.46f, 1.44f, 2.35f - 0.15f * e); look = me.At(0.05f, 1.34f, 0.2f); fov = 38f; }
            else Behind(Ez(3.50f, 5f, s), 0f);
        }

        // From the side of the ring: both of them, and what's between them.
        private void Aside(float e) { roll = 0f; float far = Vector3.Distance(home, marks[0]); eye = home + _to * (far * 0.46f) - _side * (2.8f + 0.42f * far) + Vector3.up * 1.42f; look = home + _to * (far * 0.50f - 0.15f * e) + Vector3.up * 1.15f; fov = 58f - 2f * e; }

        private void Shoots(float s)
        {
            if (_n < 14) _n = 14; bool quiet = s > 1.02f, gone = s >= SHOT; me.Put(gun, SpellActor.RIGHT, 1f); float a = s - SHOT;
            if (Cue(14, s > 0.02f)) Go(rise, works.position, 1f);
            if (Cue(15, quiet)) hum.Stop();
            if (Cue(16, gone)) { _from = Nose(); _line = (_aim - _from).normalized; Go(fire, _from, 1f); Puff(sparks, _from, 30); Puff(smoke, _from, 6); Puff(dust, me.At(0f, 0.08f, -0.1f), 16); }
            if (!quiet) { hum.pitch = 1.22f + 0.6f * Ez(0f, 1f, s); hum.volume = 0.65f; Trembles(1f); if (Mathf.Repeat(t * 23f, 1f) < 0.5f) Puff(glow, Nose() - rails.forward * (0.8f * Mathf.Repeat(t * 5f, 1f)), 1); }
            Lit(gone ? 0f : quiet ? 6f : 6f * Mathf.Repeat(s * (3f + 5f * s), 1f) + 0.5f, 1.03f, true, gone ? 1f : 0.25f * Ez(0.3f, 1f, s)); Gravel(1f + 0.7f * Ez(0f, 1f, s), a, quiet); Line(gone ? a : -1f);
            if (!quiet) Behind(1f + 0.8f * Ez(0f, 1f, s), 0.010f * Ez(0.2f, 1f, s) * Mathf.Sin(s * 83f)); else Aside(Ez(1.02f, SHOT, s));
        }

        private void Lands(float s)
        {
            if (_n < 17) _n = 17; float a = s + ATTACKS - SHOT, c = s + ATTACKS; me.Put(gun, SpellActor.RIGHT, 1f); Lit(0f, 1.03f * (1f - Ez(0.2f, 1.6f, s)), true, 1f); Gravel(1.7f, a, true); Line(a);
            if (Cue(17, true)) { Go(hit, _aim, 1f); Go(skid, home, 0.8f); Puff(embers, _aim, 34); Puff(sparks, _aim, 26); Puff(smoke, _aim, 8); }
            if (Cue(18, s > 0.92f)) { Go(hit, _aim, 0.55f); Go(hiss, _aim, 1f); Puff(embers, _aim, 40); Puff(smoke, _aim, 16); Puff(sparks, _aim, 20); }
            if (a < 0.85f) Puff(dust, home - ahead * (Slid(c) * me.size) + Vector3.up * 0.06f + _side * (0.14f * Mathf.Sin(a * 90f)), 1);
            if (s > 0.3f && Mathf.Repeat(t * 11f, 1f) < 0.3f) Puff(smoke, _aim + _side * (0.2f * Mathf.Sin(t * 9f)), 1);
            Beats(s - 0.92f); float jolt = 0.13f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 61f) + (s > 0.92f ? 0.09f * Mathf.Exp(-6f * (s - 0.92f)) * Mathf.Sin(s * 57f) : 0f); if (s < 0.62f) { Aside(1f); eye += Vector3.up * jolt; look += Vector3.up * (jolt * 1.4f); roll = jolt * 10f; }
            else { float e = Ez(0.62f, LANDS, s); roll = 0f; eye = marks[0] - _to * (2.7f + 0.8f * girth) + _side * (2.2f + 0.5f * girth - 0.4f * e) + Vector3.up * (0.80f + 0.45f * girth + jolt); look = _aim + _to * 0.25f; fov = 54f - 3f * e; }
        }

        // It went through. Then what it went through finds out: a since it did.
        private void Beats(float a)
        {
            if (a < 0f) return;
            for (int i = 0; i < 4; i++) { float b = a - 0.07f * i; bool now = b > 0f && b < 0.5f; waves[i].gameObject.SetActive(now); if (!now) continue; float open = girth * (0.5f + 0.75f * i * 0.5f) * (1f - Mathf.Exp(-6f * b)); waves[i].SetPositionAndRotation(_aim + Vector3.up * (girth * (0.35f - 0.25f * i)), Quaternion.Euler(90f + 14f * Mathf.Sin(i * 2f), 0f, 40f * i)); waves[i].localScale = new Vector3(open, open, Mathf.Max(0.02f, 1f - b / 0.5f)); }
        }

        private void Leaves(float s)
        {
            roll = 0f; if (_n < 19) _n = 19; float c = s + ATTACKS + LANDS, a = c - LOOSE, b = c - THROWN; Line(-1f); Gravel(0f, 0f, true); Vector3 there = -ahead * (SLIDE * me.size);
            if (Cue(19, a > 0f)) { _fell = rails.position; _fellQ = rails.rotation; Go(clack, rails.position, 0.6f); Puff(sparks, rails.position, 6); }
            if (Cue(20, a > 0.46f)) { Go(bits, rails.position, 1f); Puff(dust, rails.position + ahead * 0.4f, 8); }
            if (Cue(21, b > 0f)) { _went = gun.position; _wentQ = gun.rotation; Go(pulled, gun.position, 0.8f); }
            if (Cue(22, c > 6.36f)) Go(clap, me.At(0f, 1.16f, 0.30f - SLIDE), 1f);
            if (Cue(23, c > 6.56f)) Go(clap, me.At(0f, 1.15f, 0.30f - SLIDE), 1f);
            if (Cue(24, b > 0.76f)) { Go(rest, gun.position, 1f); Puff(dust, gun.position, 8); }
            if (Cue(25, b > 1.12f)) Go(far, gun.position, 0.8f);
            if (b <= 0f) me.Put(gun, SpellActor.RIGHT, 1f); else { float f = Mathf.Min(b, 0.76f), after = Mathf.Max(0f, b - 0.76f), low = home.y + 0.10f * me.size; Vector3 p = _went - ahead * (2.1f * f * me.size) + Vector3.up * (1.72f * f - 4.9f * f * f); if (p.y < low || after > 0f) p.y = low + 0.14f * Mathf.Abs(Mathf.Sin(after * 12f)) * Mathf.Exp(-7f * after); gun.SetPositionAndRotation(p, Quaternion.Slerp(_wentQ * Quaternion.Euler(-520f * f, 0f, 0f), Quaternion.LookRotation(-ahead + _side * 0.5f) * Quaternion.Euler(4f, 0f, 84f), Ez(0.45f, 0.80f, b))); }
            float hot = 1f - Ez(3.4f, 6.6f, c); Lit(0f, 0f, true, hot); if (hot > 0.25f && Mathf.Repeat(t * 7f, 1f) < 0.25f) Puff(smoke, Nose(), 1);
            if (a > 0f) { float f = Mathf.Min(a, 0.46f), after = Mathf.Max(0f, a - 0.46f), low = home.y + 0.07f * me.size; Vector3 p = _fell + ahead * (0.35f * f) - Vector3.up * ((_fell.y - low) * f * f / 0.2116f); p.y += 0.10f * Mathf.Abs(Mathf.Sin(after * 13f)) * Mathf.Exp(-6f * after); rails.SetPositionAndRotation(p, Quaternion.Slerp(_fellQ, Quaternion.LookRotation(ahead + _side * 0.25f) * Quaternion.Euler(0f, 0f, 80f), Ez(0f, 0.46f, a))); }
            float e = Ez(3.3f, 7.3f, c); eye = me.At(-1.45f + 0.35f * e, 1.22f, 2.75f - SLIDE - 0.25f * e); look = me.At(0.02f, 0.86f + 0.14f * Ez(5.2f, 5.8f, c), 0.35f - SLIDE - 0.3f * Ez(5.6f, 6.4f, c)); fov = 49f;
        }

        // A minion's: it's a short line, but it's a straight one.
        private void Quick()
        {
            float a = t - tHit; if (Cue(0, true)) Go(notes[5], home, 0.4f); _from = home + Vector3.up * 1.05f; _line = (_aim - _from).normalized; bool there = a >= 0f && a < 0.3f; beam.gameObject.SetActive(there); if (t < tHit && Mathf.Repeat(t * 19f, 1f) < 0.4f) Puff(glow, _from, 1);
            if (there) { float w = 0.4f * (1f - Ez(0.05f, 0.3f, a)); beam.SetPositionAndRotation(_from, Quaternion.LookRotation(_line)); beam.localScale = new Vector3(w, w, Vector3.Distance(_from, _aim) + 2f); }
            if (Cue(1, a >= 0f)) { Go(hit, _aim, 0.4f); Puff(sparks, _aim, 14); Puff(embers, _aim, 8); }
        }
    }
}
