using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Taser Dart: a demonstration (Tools/blender/spells/taser_dart.py, Editor/Spells/TaserDartBuilder.cs).
    ///   arrival   a range, very tidy; its instructor, very tidy. He takes the cover off it
    ///   display   there are three rules, and he's a chart of them. Behind him, somebody comes up from under the table; and it goes. He turns round: it's gone
    ///   attack    honk
    ///   result    it sticks; and then it's switched on
    ///   exit      there's a wire, and she's got the other end of it. She doesn't mind. She has his cap
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class TaserDart : UdonSharpBehaviour
    {
        public const int CARD = 301, GOES_ = 4;
        public const float ARRIVES = 3.3f, ATTACKS = 2.6f, LANDS = 2.1f, GOES = 4.1f, QUICK = 0.9f, G = 0.06f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform lab, dog, brow, pawL, goose, bill, crown, taser, dart, wire, cage, dome;
        public Transform[] bolts;
        public Animator orders, honks;
        public ParticleSystem puffs, plumes, sparks, whats, glints, smoke, rings;
        public AudioSource fx, voice;
        public AudioClip lights, boots, ahem, lecture, tap, glass, tense, snatch, pad, what, honk, honk2, yelp, charge, fire, stick, zap, fizz, ruffle, gulp;

        private Vector3 _x, _to, _side, _stand, _perch, _aim, _shows, _box;
        private float _far;
        private int _n;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, float v) { if (c == null) return; voice.transform.position = brow.position; voice.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _stand = R(0.08f, G, -0.30f); _perch = R(0.10f, 0.80f, 0.55f); _shows = R(0.10f, 0.845f, 0.55f); _box = R(0.70f, 0.44f, -0.80f); _aim = marks[0] - _to * (0.30f * girth) + Vector3.up * (1.10f * girth);
            _n = 0; roll = 0f; orders.speed = 0f; honks.speed = 0f; lab.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); lab.gameObject.SetActive(!small); dome.gameObject.SetActive(!small); taser.gameObject.SetActive(!small); dog.gameObject.SetActive(false); goose.gameObject.SetActive(false); dart.gameObject.SetActive(false); wire.gameObject.SetActive(false); cage.gameObject.SetActive(false); world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        private void Lab() { lab.localScale = Vector3.one * Mathf.Max(0.01f, Up(t / 0.7f) * Off()); }
        private void Dog(string c, float k, Vector3 at, Vector3 face) { float s = Ez(0.45f, 0.75f, t) * Off(); dog.gameObject.SetActive(s > 0.02f); dog.SetPositionAndRotation(at, Quaternion.LookRotation(face)); dog.localScale = Vector3.one * Mathf.Max(0.01f, s); orders.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Goose(string c, float k, Vector3 at, Vector3 face, float s) { goose.gameObject.SetActive(s > 0.02f); goose.SetPositionAndRotation(at, Quaternion.LookRotation(face)); goose.localScale = Vector3.one * Mathf.Max(0.01f, s); honks.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Shown() { taser.gameObject.SetActive(true); taser.SetPositionAndRotation(_shows, Quaternion.LookRotation(-_x) * Quaternion.Euler(0f, 0f, 82f)); taser.localScale = Vector3.one * Mathf.Max(0.01f, 1.15f * Ez(0.5f, 0.7f, t) * Off()); }
        private void Taken(float s) { taser.gameObject.SetActive(s > 0.02f); taser.SetPositionAndRotation(bill.position - bill.up * 0.055f + bill.forward * 0.015f, bill.rotation); taser.localScale = Vector3.one * Mathf.Max(0.01f, 1.15f * s); }
        // The glass: on, or in his hand, or put down.
        private void Glass(float s) { float k = Ez(0.5f, 0.7f, t) * Off(); dome.localScale = Vector3.one * Mathf.Max(0.01f, k); Vector3 on = R(0.10f, 0.797f, 0.55f), off = R(-0.40f, 0.742f, 0.55f); if (s < 0.30f) dome.position = on; else if (s < 1f) dome.position = Vector3.Lerp(Vector3.Lerp(on, pawL.position - Vector3.up * 0.33f, Ez(0.30f, 0.42f, s)), off, Ez(0.78f, 1f, s)); else dome.position = off; }

        public void Play()
        {
            if (small) { Quick(); return; }
            Lab();
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Glass(1f); Dog("Hunt", 1f, _stand, ahead); Goose("Loom", 1f, _box, ahead, 1f); Taken(1f); Behind(1f); }
            else if (t < tHit) Honks(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Behind(float e) { eye = R(-0.10f + 0.1f * e, 1.38f, 2.35f - 0.2f * e); look = R(0.24f, 1.06f, -0.1f); fov = 50f; }

        private void Arrives()
        {
            if (Cue(0, t > 0.30f)) Go(lights, R(0f, 2.6f, -1.4f), 1f);
            if (Cue(1, t > 0.92f)) { Go(boots, _stand, 1f); puffs.transform.position = _stand + Vector3.up * 0.05f; puffs.Emit(2); }
            if (Cue(2, t > 1.72f)) Say(ahem, 1f);
            if (Cue(3, t > 2.62f)) { Go(glass, _shows, 1f); glints.transform.position = _shows + Vector3.up * 0.06f; glints.Emit(7); }
            Shown(); if (t < 2.30f) { Dog("Salute", (t - 1.0f) / 1.3f, _stand, ahead); Glass(0f); } else { Dog("Lift", t - 2.30f, _stand, ahead); Glass(t - 2.30f); }
            if (t < 0.98f) { float e = Ez(0f, 0.98f, t); eye = R(1.0f - 0.2f * e, 1.7f, 5.1f - 0.5f * e); look = R(0f, 1.15f, -0.2f); fov = 56f; } else if (t < 2.28f) { float e = Ez(0.98f, 2.28f, t); eye = R(-0.35f + 0.1f * e, 1.32f, 2.75f - 0.15f * e); look = R(0.06f, 1.06f, 0f); fov = 50f; } else { float e = Ez(2.28f, ARRIVES, t); eye = R(0.42f, 1.30f, 2.05f - 0.2f * e); look = R(0.06f, 0.98f, 0.25f); fov = 50f; }
        }

        private void Shows(float s)
        {
            if (_n < 4) _n = 4; Glass(1f);
            if (Cue(4, s > 0.16f)) Say(lecture, 1f);
            if (Cue(5, s > 0.58f)) { Go(tap, R(-1.1f, 1.6f, -0.3f), 1f); fx.PlayOneShot(tense, 1f); }
            if (Cue(6, s > 1.24f)) Go(tap, R(-1.1f, 1.2f, -0.3f), 1f);
            if (Cue(7, s > 2.16f)) Go(snatch, _shows, 1f);
            if (Cue(8, s > 2.68f)) { Say(lecture, 0.45f); Go(pad, R(0.8f, 0.2f, -1f), 1f); }
            if (Cue(9, s > 3.36f)) { Say(what, 1f); whats.transform.position = brow.position + Vector3.up * 0.55f; whats.Emit(1); }
            Vector3 left_ = R(-0.36f, G, -0.24f); if (s < 1.80f) Dog("Chart", s / 1.8f, Vector3.Lerp(_stand, left_, Ez(0f, 0.25f, s)), Vector3.Slerp(ahead, -_x, Ez(0f, 0.22f, s))); else if (s < 2.60f) Dog("Chart", 0.40f + 0.30f * (s - 1.8f), left_, -_x); else if (s < 3.80f) Dog("Back", (s - 2.60f) / 1.2f, Vector3.Lerp(left_, _stand, Ez(2.6f, 2.85f, s)), Vector3.Slerp(-_x, ahead, Ez(2.58f, 2.80f, s))); else Dog("Hunt", (s - 3.80f) / 1.1f, _stand, ahead);
            Vector3 under = R(0.47f, G, 0.02f), way = (_shows - under); way.y = 0f; way.Normalize(); if (s < 2.18f) Shown();
            if (s > 0.50f && s < 1.80f) Goose("Rise", (s - 0.52f) / 1.28f, under, Vector3.Slerp(ahead, way, Ez(1.5f, 1.75f, s)), 1f); else if (s >= 1.80f && s < 2.62f) { Goose("Steal", (s - 1.80f) / 0.70f, under - Vector3.up * (0.95f * Ez(2.40f, 2.62f, s)), way, 1f); if (s >= 2.12f) Taken(1f); } else if (s >= 2.62f && s < 3.86f) { float u = Mathf.Clamp01((s - 2.66f) / 1.16f); Goose("Sneak", Mathf.Repeat(s / 0.36f, 1f), R(1.95f - 1.25f * u, G + (0.44f - G) * Ez(0.72f, 0.92f, u) + 0.16f * Mathf.Sin(Mathf.PI * Mathf.Clamp01((u - 0.72f) / 0.2f)), -0.80f), u < 0.93f ? -_x : ahead, s > 2.66f ? Ez(2.66f, 2.76f, s) : 0f); Taken(goose.localScale.x); } else if (s >= 3.86f) { Goose("Loom", (s - 3.90f) / 0.9f, _box, ahead, 1f); Taken(1f); }
            if (s < 1.80f) { float e = Ez(0f, 1.8f, s); eye = R(0.78f - 0.15f * e, 1.38f, 2.75f - 0.2f * e); look = R(-0.18f + 0.1f * e, 1.08f, 0f); fov = 56f; } else if (s < 2.60f) { eye = R(0.20f, 1.12f, 1.85f); look = R(0.24f, 0.90f, 0.3f); fov = 42f; } else Behind(Ez(2.6f, 5f, s));
        }

        private Vector3 Muzzle() { return taser.position + taser.up * 0.086f + taser.forward * 0.24f; }

        private void Honks(float s)
        {
            if (_n < 10) _n = 10; Glass(1f);
            if (Cue(10, s > 0.20f)) { Go(honk, bill.position, 1f); rings.transform.position = bill.position; rings.Emit(2); }
            if (Cue(11, s > 0.32f)) { Say(yelp, 1f); puffs.transform.position = _stand + Vector3.up * 0.05f; puffs.Emit(4); }
            if (Cue(12, s > 0.80f)) Go(charge, _perch, 1f);
            if (Cue(13, s > 1.62f)) { Go(fire, Muzzle(), 1f); glints.transform.position = Muzzle(); glints.Emit(6); smoke.transform.position = Muzzle(); smoke.Emit(3); }
            if (Cue(14, s > 2.30f)) { Go(stick, _aim, 1f); sparks.transform.position = _aim; sparks.Emit(4); }
            Vector3 aside = R(-0.95f, G, -0.15f); if (s < 1.22f) Dog("Jump", (s - 0.24f) / 0.95f, Vector3.Lerp(_stand, aside, Ez(0.32f, 0.78f, s)), ahead); else Dog("Cower", Mathf.Repeat(s, 1f), aside, (ahead + _x * 0.6f).normalized);
            Vector3 was = _box; if (s < 0.80f) Goose("Honk", s / 0.8f, was, Vector3.Slerp(ahead, (ahead - _x * 0.5f).normalized, Ez(0.05f, 0.2f, s)), 1f); else if (s < 1.56f) { float u = Ez(0.80f, 1.04f, s); Goose("Aim", Mathf.Repeat(s / 0.8f, 1f), Vector3.Lerp(was, _perch, u) + Vector3.up * (0.55f * 4f * u * (1f - u)), _to, 1f); } else Goose("Shoot", (s - 1.56f) / 0.6f, _perch, _to, 1f); Taken(1f);
            if (s > 0.95f && s < 1.60f && Mathf.Repeat(t * 23f, 1f) < 0.5f) { sparks.transform.position = Muzzle(); sparks.Emit(1); }
            float d = (s - 1.62f) / 0.68f; if (d > 0f) { Vector3 a = Muzzle(), p = Vector3.Lerp(a, _aim, Mathf.Clamp01(d)) + Vector3.up * (0.18f * 4f * Mathf.Clamp01(d) * (1f - Mathf.Clamp01(d))); Flies(p, a, _aim - a, d < 1f ? 900f * d : 0f); }
            if (s < 0.80f) { Behind(1f); eye += Vector3.up * (0.04f * Mathf.Exp(-6f * Mathf.Max(0f, s - 0.2f)) * Mathf.Sin(s * 70f) * (s > 0.2f ? 1f : 0f)); } else if (s < 1.56f) { float e = Ez(0.8f, 1.56f, s); eye = R(-0.62f + 0.15f * e, 1.42f, 2.15f - 0.35f * e); look = R(0.05f, 1.42f, 0.55f); fov = 48f; } else if (s < 1.92f) { eye = _perch - _to * 1.10f + Vector3.up * 1.02f - _side * 0.50f; look = marks[0] + Vector3.up * (0.9f * girth); fov = 50f; } else Front(Ez(1.92f, ATTACKS, s) * 0.4f, 0f);
        }

        private void Flies(Vector3 p, Vector3 from, Vector3 way, float spin) { dart.gameObject.SetActive(true); dart.SetPositionAndRotation(p, Quaternion.LookRotation(way) * Quaternion.Euler(0f, 0f, spin)); dart.localScale = Vector3.one * 1.5f; Wire(from, p - way.normalized * 0.15f, 1f); }
        private void Wire(Vector3 a, Vector3 b, float s) { Vector3 d = b - a; float n = d.magnitude; bool on = n > 0.1f && s > 0.02f; wire.gameObject.SetActive(on); if (!on) return; wire.SetPositionAndRotation(a, Quaternion.LookRotation(d) * Quaternion.Euler(0f, 0f, t * 700f)); wire.localScale = new Vector3(s, s, n); }

        private void Front(float e, float jolt) { roll = jolt * 14f; eye = marks[0] - _to * (3.4f + 0.95f * girth - 0.3f * e) + _side * (1.8f - 0.5f * e) + Vector3.up * (0.95f + 0.40f * girth + jolt); look = marks[0] + Vector3.up * (1.08f * girth); fov = 56f; }

        // One go of four at a time, twenty-odd to the second.
        private void Cage(Vector3 at, float s, float tall, float on) { cage.gameObject.SetActive(on > 0.02f); cage.SetPositionAndRotation(at, Quaternion.Euler(0f, 90f * Mathf.Floor(t * 22f), 0f)); cage.localScale = new Vector3(s, tall, s) * Mathf.Max(0.01f, on); int k = Mathf.FloorToInt(t * 22f) % GOES_; for (int i = 0; i < GOES_; i++) bolts[i].localScale = Vector3.one * (i == k ? 1f : 0.001f); }

        private void Lands(float s)
        {
            if (_n < 15) _n = 15; Glass(1f); Dog("Cower", Mathf.Repeat(s, 1f), R(-0.95f, G, -0.15f), (ahead + _x * 0.6f).normalized); Goose("Aim", Mathf.Repeat(s / 0.8f, 1f), _perch, _to, 1f); Taken(1f); Flies(_aim, Muzzle(), _aim - Muzzle(), 0f); wire.localScale = new Vector3(1.6f + 0.6f * Mathf.Sin(t * 90f), 1.6f, wire.localScale.z);
            if (Cue(15, true)) { Go(zap, _aim, 1f); sparks.transform.position = _aim; sparks.Emit(18); rings.transform.position = _aim; rings.Emit(2); }
            float on = Ez(0f, 0.05f, s) * (1f - Ez(1.75f, 1.95f, s)); Cage(marks[0] + Vector3.up * 0.03f, 1.75f * girth * (1f + 0.06f * Mathf.Sin(t * 70f)), 2.25f * girth, on); if (s < 1.8f && Mathf.Repeat(t * 29f, 1f) < 0.6f) { sparks.transform.position = marks[0] + Vector3.up * (girth * (0.4f + 1.5f * Mathf.Repeat(t * 3.7f, 1f))) + _side * (0.5f * girth * Mathf.Sin(t * 41f)); sparks.Emit(1); } if (s > 1.8f && Mathf.Repeat(t * 13f, 1f) < 0.4f) { smoke.transform.position = marks[0] + Vector3.up * (1.7f * girth); smoke.Emit(1); }
            Front(0.4f + 0.6f * Ez(0f, LANDS, s), 0.030f * on * Mathf.Sin(s * 83f) + 0.10f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 61f));
        }

        private void Leaves(float s)
        {
            roll = 0f; if (_n < 16) _n = 16; Glass(1f); dart.gameObject.SetActive(false); wire.gameObject.SetActive(false); bool on = s < 0.92f;
            if (Cue(16, true)) Go(zap, _perch, 0.6f);
            if (Cue(17, s > 0.95f)) { voice.Stop(); Go(fizz, _perch + Vector3.up * 0.8f, 1f); smoke.transform.position = _perch + Vector3.up * 0.9f; smoke.Emit(8); }
            if (Cue(18, s > 1.44f)) { Go(ruffle, _perch + Vector3.up * 0.8f, 1f); plumes.transform.position = _perch + Vector3.up * 0.9f; plumes.Emit(14); }
            if (Cue(19, s > 2.06f)) Go(pad, R(0.9f, 0.2f, 1.2f), 1f);
            if (Cue(20, s > 2.44f)) { Go(honk2, bill.position, 1f); rings.transform.position = bill.position; rings.Emit(1); }
            if (Cue(21, s > 2.92f)) Say(gulp, 1f);
            Cage(_perch, 0.95f, 1.15f, on ? 1f : 0f); Vector3 aside = R(-0.95f, G, -0.15f); if (s < 1.95f) Dog("Cower", Mathf.Repeat(s, 1f), aside, (ahead + _x * 0.6f).normalized); else Dog("Bald", (s - 2.05f) / 1.4f, _stand, ahead);
            if (on) Goose("Zapped", Mathf.Repeat(s / 0.4f, 1f), _perch, _to, 1f); else if (s < 1.92f) Goose("Smug", s - 0.92f, _perch, Vector3.Slerp(_to, ahead, s - 0.92f), 1f); else { float u = (s - 1.96f) / 2.1f; Goose("Walk", Mathf.Repeat(s / 0.42f, 1f), R(0.55f + 2.0f * u, G, 1.38f), _x + ahead * 0.12f, Off()); } Taken(s < 1.92f ? 1f : Off());
            if (s < 1.94f) { float e = Ez(0f, 1.94f, s); eye = R(-0.55f + 0.2f * e, 1.46f, 2.35f - 0.25f * e); look = R(-0.02f, 1.32f, 0.5f); fov = 50f; } else { float e = Ez(1.94f, GOES, s); eye = R(0.30f + 0.15f * e, 1.10f, 3.75f - 0.2f * e); look = R(0.42f + 0.1f * e, 0.86f, 0.4f); fov = 52f; }
        }

        // A minion's: the dart, and a moment of it.
        private void Quick()
        {
            float after = t - tHit; Vector3 a = home + Vector3.up * 1.05f; if (Cue(0, true)) Go(fire, a, 0.5f); if (after < 0.35f) { float u = Mathf.Clamp01(t / QUICK); Flies(Vector3.Lerp(a, _aim, u), a, _aim - a, 900f * (1f - u)); } else { dart.gameObject.SetActive(false); wire.gameObject.SetActive(false); }
            if (Cue(1, after >= 0f)) { Go(stick, _aim, 0.6f); fx.PlayOneShot(fizz, 1f); sparks.transform.position = _aim; sparks.Emit(9); } if (after >= 0f) Cage(marks[0], 1.5f * girth, 2.0f * girth, 1f - Ez(0.25f, 0.45f, after));
        }
    }
}
