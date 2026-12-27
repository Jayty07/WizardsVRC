using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Gatling Storm: eight, fresh (Tools/blender/spells/gatling_storm.py, Editor/Spells/GatlingStormBuilder.cs).
    ///   arrival   a barn. Something wants to be let out of it. Out it comes, stops, and puts its arms straight out: it's still loading
    ///   display   it's loaded. The whole of her goes round and round; not her head. A door in her front, and what's behind that; and eight lamps
    ///   attack    one a lamp. (Her head still hasn't moved)
    ///   result    the last one's the big one. They look like breakfast
    ///   exit      she sits. There's one left. It hatches; and puts its arms straight out
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class GatlingStorm : UdonSharpBehaviour
    {
        public const int CARD = 307, SHOTS = 8, DOTS = 8, AIR = 3;
        public const float ARRIVES = 3.7f, ATTACKS = 2.9f, LANDS = 2.4f, GOES = 4.3f, QUICK = 0.8f, G = 0.06f, FIRST = 0.42f, EACH = 0.30f, FLY = 0.38f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform barn, yard, doorL, doorR, vane, hen, collar, gun, barrels, vent, crest, gyro, bellows, loader, sight, laser, shells, low, top, chick, wingL, wingR, key;
        public Transform[] dots, lamps, eggs, fried;
        public Animator works, looks;
        public ParticleSystem dust, flash, smoke, cases, yolk, bangs, feathers, bits;
        public AudioSource fx, voice, hum;
        public AudioClip rattle, doors, thud, servo, boot, load, ding, buk, bukbuk, sway, locks, hatch, spin, whirr, tick, shot, splat, bang, down, gawk, plop, hatches, peep, tiny;

        private Vector3 _x, _to, _side, _stand, _still, _aim;
        private float _far, _turns;
        private int _n, _shot, _hit, _lit;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, float v) { if (c == null) return; voice.transform.position = crest.position; voice.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _stand = R(0f, G, -0.15f); _still = _stand + Vector3.up * 1.90f + ahead * 0.50f; _aim = marks[0] + Vector3.up * girth;
            _n = 0; _shot = 0; _hit = 0; _lit = 0; _turns = 0f; roll = 0f; works.speed = 0f; looks.speed = 0f; hum.Stop(); Quaternion q = Quaternion.LookRotation(ahead); barn.SetPositionAndRotation(home, q); yard.SetPositionAndRotation(home, q); barn.gameObject.SetActive(!small); yard.gameObject.SetActive(!small); hen.gameObject.SetActive(false); crest.gameObject.SetActive(false); bellows.gameObject.SetActive(false); loader.gameObject.SetActive(false); sight.gameObject.SetActive(false); laser.gameObject.SetActive(false); shells.gameObject.SetActive(false); chick.gameObject.SetActive(false); for (int i = 0; i < AIR; i++) eggs[i].gameObject.SetActive(false); for (int i = 0; i < SHOTS; i++) { fried[i].gameObject.SetActive(false); lamps[i].localScale = Vector3.one * 0.001f; } world.SetActive(true);
        }

        public void Shut() { hum.Stop(); world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        private void Farm(float open) { float s = Mathf.Max(0.01f, Up(t / 0.7f) * Off()); barn.localScale = Vector3.one * s; yard.localScale = Vector3.one * s; doorL.localRotation = Quaternion.Euler(0f, -open, 0f); doorR.localRotation = Quaternion.Euler(0f, open, 0f); vane.localRotation = Quaternion.Euler(0f, 24f * Mathf.Sin(t * 0.9f) + 9f * Mathf.Sin(t * 2.3f), 0f); }
        private void Hen(string c, float k, Vector3 at, Vector3 face, float s) { hen.gameObject.SetActive(s > 0.02f); hen.SetPositionAndRotation(at, Quaternion.LookRotation(face)); hen.localScale = Vector3.one * Mathf.Max(0.01f, s); works.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        // Her head goes where it's put (after the rest of her has), and the bellows make up the difference.
        private void Head(string c, float k, Vector3 at, Quaternion q, float s) { crest.gameObject.SetActive(s > 0.02f); crest.SetPositionAndRotation(at, q); crest.localScale = Vector3.one * Mathf.Max(0.01f, s); looks.Play(c, 0, Mathf.Clamp01(k) * 0.999f); gyro.localRotation = Quaternion.Euler(0f, t * 400f, 0f); Vector3 a = collar.position, d = at - a; float n = Mathf.Max(0.02f, d.magnitude); bellows.gameObject.SetActive(s > 0.02f); bellows.SetPositionAndRotation(a, Quaternion.LookRotation(d, ahead)); bellows.localScale = new Vector3(s, s, n); }
        private void Loads(Vector3 at, float s) { loader.gameObject.SetActive(s > 0.02f); loader.SetPositionAndRotation(at, Quaternion.LookRotation(eye - at)); loader.localScale = Vector3.one * Mathf.Max(0.01f, s); float p = t * 11f; for (int i = 0; i < DOTS; i++) dots[i].localScale = Vector3.one * (0.30f + 0.85f * Mathf.Repeat(i - p, DOTS) / DOTS); }
        private void Lamps(int n) { for (int i = 0; i < SHOTS; i++) lamps[i].localScale = Vector3.one * (i < n ? 1f : 0.001f); }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { if (_n < 17) _n = 17; if (Cue(17, true)) { hum.clip = whirr; hum.transform.position = _stand + Vector3.up; hum.Play(); } Farm(115f); Armed(t - tShow); }
            else if (t < tHit) Fires(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Sits(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.60f)) Go(rattle, R(0f, 1.2f, -1.7f), 1f);
            if (Cue(1, t > 1.02f)) { Go(doors, R(0f, 1.2f, -1.7f), 1f); dust.transform.position = R(0f, 0.4f, -1.3f); dust.Emit(16); bits.transform.position = R(0f, 1.2f, -1.4f); bits.Emit(14); }
            for (int i = 0; i < 4; i++) if (Cue(2 + i, t > 1.36f + 0.34f * i)) { Go(thud, _stand, 1f); dust.transform.position = hen.position + Vector3.up * 0.05f; dust.Emit(3); }
            if (Cue(6, t > 2.62f)) Go(boot, _still, 1f);
            if (Cue(7, t > 2.98f)) Go(load, _still, 1f);
            float shut = t < 1.02f ? (t > 0.60f ? 3.5f * Mathf.Abs(Mathf.Sin(t * 41f)) * Mathf.Abs(Mathf.Sin(t * 7f)) : 0f) : 115f * Up((t - 1.02f) / 0.5f); Farm(shut); float u = Mathf.Clamp01((t - 1.14f) / 1.40f), bump = 0f; Lamps(0);
            if (t < 2.55f) { Vector3 p = Vector3.Lerp(R(0f, G, -2.62f), _stand, u); float w = Mathf.Repeat(u * 2f, 1f); Hen("Walk", w, p, ahead, Ez(0.95f, 1.05f, t)); float nod = 0.075f * Mathf.Sin(w * 12.566f); Head("Still", w, p + Vector3.up * (1.84f + 0.02f * Mathf.Sin(w * 12.566f + 1f)) + ahead * (0.50f + nod), Quaternion.LookRotation(ahead), Ez(0.95f, 1.05f, t)); bump = 0.03f * Mathf.Exp(-9f * Mathf.Repeat(t - 1.36f, 0.34f)) * (t > 1.36f ? 1f : 0f); }
            else { Hen("Tee", Mathf.Repeat(t, 1f), _stand, ahead, 1f); Head("Boot", 0f, _stand + Vector3.up * 1.88f + ahead * 0.46f, Quaternion.LookRotation(ahead), 1f); }
            if (t < 1.0f) { float e = Ez(0f, 1.0f, t); eye = R(1.7f - 0.4f * e, 1.7f, 5.2f - 0.5f * e); look = R(0f, 1.55f, -1.5f); fov = 58f; } else if (t < 2.55f) { float e = Ez(1.0f, 2.55f, t); eye = R(-0.80f + 0.2f * e, 0.70f + bump, 3.75f); look = R(0f, 1.42f + bump, -0.7f + 0.4f * e); fov = 60f; } else { float e = Ez(2.55f, ARRIVES, t); eye = R(0f, 1.62f, 4.75f - 0.45f * e); look = R(0f, 1.42f, 0f); fov = 56f; } if (t > 2.72f) Loads(_stand + Vector3.up * 2.66f + ahead * 0.4f, 1.5f * Up((t - 2.72f) / 0.3f)); else loader.gameObject.SetActive(false);
        }

        private void Shows(float s)
        {
            if (_n < 8) _n = 8; Farm(115f);
            if (Cue(8, s > 0.50f)) Go(ding, _still, 1f);
            if (Cue(9, s > 0.58f)) Go(servo, _stand + Vector3.up, 1f);
            if (Cue(10, s > 0.98f)) Say(buk, 1f);
            if (Cue(11, s > 1.24f)) Say(bukbuk, 0.8f);
            if (Cue(12, s > 1.55f)) Go(sway, _stand + Vector3.up, 1f);
            if (Cue(13, s > 2.62f)) Go(locks, _still, 1f);
            if (Cue(14, s > 3.10f)) Go(hatch, _stand + Vector3.up * 1.1f, 1f);
            if (Cue(15, s > 3.80f)) Go(spin, _stand + Vector3.up * 1.1f, 1f);
            Quaternion q = Quaternion.LookRotation(ahead); bool aims = s > 2.30f && s < 3.05f; Loads(_stand + Vector3.up * 2.66f + ahead * 0.4f, s < 0.6f ? 1.5f * (1f - Ez(0.48f, 0.58f, s)) : 0f); if (s < 3.80f) Lamps(0);
            if (s < 0.52f) { Hen("Tee", s, _stand, ahead, 1f); Head("Boot", 0f, _stand + Vector3.up * 1.88f + ahead * 0.46f, q, 1f); float e = Ez(0f, 0.52f, s); eye = R(0f, 1.62f, 4.30f - 0.1f * e); look = R(0f, 1.42f, 0f); fov = 56f; }
            else if (s < 1.45f) { Hen("Ready", (s - 0.52f) / 0.9f, _stand, ahead, 1f); float one = Up((s - 0.95f) / 0.12f) * (1f - Ez(1.20f, 1.24f, s)), two = Up((s - 1.22f) / 0.12f) * (1f - Ez(1.40f, 1.45f, s)); Head(s < 0.95f ? "Still" : "Buk", s < 0.95f ? 0f : (s < 1.22f ? (s - 0.95f) / 0.27f : (s - 1.22f) / 0.23f), Vector3.Lerp(_stand + Vector3.up * 1.88f + ahead * 0.46f, _still, Ez(0.55f, 0.9f, s)), q * Quaternion.Euler(0f, 30f * one - 34f * two, 26f * one - 30f * two), 1f); float e = Ez(0.52f, 1.45f, s); eye = R(-0.45f + 0.1f * e, 1.70f, 3.0f - 0.2f * e); look = R(0f, 1.52f, 0f); fov = 52f; }
            else if (s < 3.05f) { Hen("Sway", Mathf.Repeat((s - 1.45f) / 1.15f, 1f), _stand, ahead, 1f); Head("Still", s, _still, aims ? Quaternion.LookRotation(_aim - _still - Vector3.up * 0.1f) : q, 1f); if (!aims) { eye = R(0.62f, 1.86f, 2.62f); look = _still - Vector3.up * 0.34f; fov = 50f; } else { eye = _still - _to * 1.30f + Vector3.up * 0.42f + _side * 0.55f; look = Vector3.Lerp(_still + _to * 2f, _aim, 0.75f); fov = 50f; } }
            else if (s < 3.80f) { Hen("Open", (s - 3.05f) / 0.7f, _stand, ahead, 1f); Head("Still", 0f, _still, q, 1f); float e = Ez(3.05f, 3.8f, s); eye = R(-0.70f + 0.1f * e, 1.12f, 2.65f - 0.15f * e); look = R(0f, 1.32f, 0.2f); fov = 52f; }
            else Armed(s);
            sight.gameObject.SetActive(aims); laser.gameObject.SetActive(aims); if (aims) { float g = Mathf.Lerp(2.4f, 1.25f, Up((s - 2.32f) / 0.3f)) * girth; Vector3 p = _aim - _to * (0.75f * girth); sight.SetPositionAndRotation(p, Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, 0f, 90f * (1f - Ez(2.32f, 2.62f, s)))); sight.localScale = Vector3.one * (s > 2.62f && Mathf.Repeat(s * 12f, 1f) < 0.35f && s < 2.88f ? 0.01f : g); Vector3 a = _still + Vector3.up * 0.10f + _to * 0.30f; laser.SetPositionAndRotation(a, Quaternion.LookRotation(p - a)); laser.localScale = new Vector3(1.2f, 1.2f, (p - a).magnitude); }
        }

        // The gun's out, and going round; the lamps come on. s: since the display began.
        private void Armed(float s)
        {
            float f = Ez(3.8f, 4.9f, s); _turns += Time.deltaTime * (0.2f + 5.5f * f); barrels.localRotation = Quaternion.Euler(0f, 0f, 360f * Mathf.Repeat(_turns, 1f)); int n = Mathf.Clamp(Mathf.FloorToInt((s - 3.90f) / 0.12f) + 1, 0, SHOTS); if (n > _lit) { _lit = n; Go(tick, lamps[n - 1].position, 1f); } Lamps(n); sight.gameObject.SetActive(false); laser.gameObject.SetActive(false);
            Hen("Fire", 0.99f, _stand + _x * (0.05f * Mathf.Sin(s * 3.1f)) + Vector3.up * (0.006f * f * Mathf.Sin(t * 70f)), ahead, 1f); Head("Still", 0f, _still, Quaternion.LookRotation(ahead), 1f); float e = Ez(3.8f, 5.4f, s); eye = R(-0.60f - 0.35f * e, 1.12f + 0.12f * e, 2.50f - 0.1f * e); look = R(0f, 1.32f, 0.2f); fov = 52f - 4f * e;
        }

        private Vector3 Muzzle() { return barrels.position + _to * 0.58f; }
        private Vector3 Struck(int i) { float a = (i * 137.5f + 30f) * Mathf.Deg2Rad, r = 0.17f + 0.05f * (i % 4); return marks[0] - _to * (0.44f * girth) + _side * (Mathf.Cos(a) * r * 1.25f * girth) + Vector3.up * ((1.02f + Mathf.Sin(a) * r * 2.0f) * girth); }

        private void Fires(float s)
        {
            if (_n < 18) _n = 18; Farm(115f);
            if (Cue(18, true)) { hum.clip = whirr; hum.transform.position = _stand + Vector3.up; hum.Play(); Say(buk, 1f); }
            _turns += Time.deltaTime * 5.7f; int last = Mathf.Clamp(Mathf.FloorToInt((s - FIRST) / EACH), -1, SHOTS - 1); float k = last < 0 ? 0.99f : Mathf.Min(0.99f, (s - FIRST - last * EACH) / EACH); Vector3 to = Vector3.Slerp(ahead, _to, Ez(0f, 0.3f, s)); Hen("Fire", k, _stand, to, 1f); Head("Still", 0f, _still, Quaternion.LookRotation(to), 1f); barrels.localRotation = Quaternion.Euler(0f, 0f, 360f * Mathf.Repeat(_turns, 1f)); Lamps(SHOTS - 1 - last); Eggs(s, 1.35f);
            if (last >= _shot) { _shot = last + 1; Vector3 m = Muzzle(); Go(shot, m, 1f); flash.transform.SetPositionAndRotation(m, Quaternion.LookRotation(_to)); flash.Emit(9); smoke.transform.position = m; smoke.Emit(2); cases.transform.position = gun.position + _to * 0.15f - _side * 0.2f; cases.Emit(2); feathers.transform.position = _stand + Vector3.up * 1.3f; feathers.Emit(1); }
            if (s < 1.12f) { float e = Ez(0f, 1.12f, s); eye = R(-1.45f - 0.1f * e, 1.35f, 2.25f); look = R(0.06f, 1.36f, 0.42f); fov = 52f; } else if (s < 1.98f) { float e = Ez(1.12f, 1.98f, s); eye = _stand - _to * (1.12f - 0.1f * e) + _side * (0.62f - 0.08f * e) + Vector3.up * 2.50f; look = Vector3.Lerp(_stand + Vector3.up * 1.4f, _aim, 0.72f); fov = 56f; } else Front(Ez(1.98f, ATTACKS, s) * 0.4f, 0.03f * Mathf.Sin(s * 70f) * Mathf.Exp(-9f * Mathf.Repeat(s - FIRST - FLY, EACH)));
        }

        // What's in the air, and what's got there.
        private void Eggs(float s, float big)
        {
            for (int i = 0; i < AIR; i++) eggs[i].gameObject.SetActive(false);
            for (int i = 0; i < SHOTS; i++) { float u = (s - FIRST - EACH * i) / FLY; if (u <= 0f || u >= 1f) continue; Transform e = eggs[i % AIR]; Vector3 a = barrels.position + _to * 0.5f, b = Struck(i); e.gameObject.SetActive(true); e.SetPositionAndRotation(Vector3.Lerp(a, b, u) + Vector3.up * (0.12f * 4f * u * (1f - u)), Quaternion.LookRotation(b - a) * Quaternion.Euler(0f, 0f, 1300f * u)); e.localScale = Vector3.one * (big * (0.6f + 0.4f * Mathf.Clamp01(u * 4f))); }
            int hit = Mathf.Clamp(Mathf.FloorToInt((s - FIRST - FLY) / EACH + 0.001f), -1, SHOTS - 1); if (hit >= _hit && hit < SHOTS - 1) Splats(hit);
        }

        private void Splats(int i) { _hit = i + 1; Vector3 p = Struck(i); Go(splat, p, 1f); yolk.transform.SetPositionAndRotation(p - _to * 0.1f, Quaternion.LookRotation(-_to)); yolk.Emit(8); bits.transform.position = p; bits.Emit(4); }

        // They stay where they've landed, and then they start to slide.
        private void Breakfast(float s) { for (int i = 0; i < SHOTS; i++) { float a = s - (FIRST + EACH * i + FLY - ATTACKS); bool on = a > 0f && s < 2.3f; fried[i].gameObject.SetActive(on); if (!on) continue; float slide = Mathf.Max(0f, s - 0.75f - 0.05f * (i % 5)); fried[i].SetPositionAndRotation(Struck(i) - _to * (0.012f * i * girth) - Vector3.up * ((0.10f + 0.05f * (i % 3)) * slide * slide * girth), Quaternion.LookRotation(-_to) * Quaternion.Euler(-9f + 6f * Mathf.Sin(i * 2f), 10f * Mathf.Sin(i * 1.7f), i * 67f)); fried[i].localScale = Vector3.one * (Mathf.Max(0.01f, Up(a / 0.25f) * (1f - Ez(1.95f, 2.25f, s - 0.02f * i))) * (0.40f + 0.46f * girth)); } }

        private void Front(float e, float jolt) { roll = jolt * 12f; eye = marks[0] - _to * (3.4f + 0.95f * girth - 0.3f * e) + _side * (1.7f - 0.5f * e) + Vector3.up * (0.95f + 0.40f * girth + jolt); look = marks[0] + Vector3.up * (1.05f * girth); fov = 56f; if (t < tHit) Breakfast(t - tHit); }

        private void Lands(float s)
        {
            if (_n < 19) { _n = 19; hum.Stop(); } Farm(115f); for (int i = 0; i < AIR; i++) eggs[i].gameObject.SetActive(false); Lamps(0); Hen("Fire", 0.99f, _stand, _to, 1f); Head("Still", 0f, _still, Quaternion.LookRotation(_to), 1f); _turns += Time.deltaTime * 5.7f * Mathf.Exp(-1.5f * s); barrels.localRotation = Quaternion.Euler(0f, 0f, 360f * Mathf.Repeat(_turns, 1f));
            if (Cue(19, true)) { Splats(SHOTS - 1); Go(bang, _aim, 1f); bangs.transform.position = _aim - _to * 0.4f * girth; bangs.Emit(20); smoke.transform.position = _aim; smoke.Emit(12); feathers.transform.position = _aim + Vector3.up * 0.5f; feathers.Emit(14); yolk.Emit(16); }
            Breakfast(s); if (s > 0.9f && s < 1.9f && Mathf.Repeat(t * 13f, 1f) < 0.4f) { yolk.transform.SetPositionAndRotation(marks[0] - _to * (0.5f * girth) + Vector3.up * (0.6f * girth) + _side * (0.4f * girth * Mathf.Sin(t * 19f)), Quaternion.LookRotation(Vector3.down)); yolk.Emit(1); } Front(0.4f + 0.6f * Ez(0f, LANDS, s), 0.13f * Mathf.Exp(-5f * s) * Mathf.Sin(s * 63f));
        }

        private void Sits(float s)
        {
            roll = 0f; if (_n < 20) _n = 20; for (int i = 0; i < SHOTS; i++) fried[i].gameObject.SetActive(false); Farm(115f); Lamps(0); float o = Off();
            if (Cue(20, true)) Go(down, gun.position, 1f);
            if (Cue(21, s > 0.42f)) Go(hatch, _stand + Vector3.up * 1.1f, 0.6f);
            if (Cue(22, s > 0.98f)) Say(buk, 1f);
            if (Cue(23, s > 1.32f)) Say(bukbuk, 0.8f);
            if (Cue(24, s > 1.80f)) Say(gawk, 1f);
            if (Cue(25, s > 2.10f)) { Go(plop, vent.position, 1f); feathers.transform.position = vent.position; feathers.Emit(4); }
            if (Cue(26, s > 2.62f)) Go(hatches, shells.position, 1f);
            if (Cue(27, s > 2.94f)) { Go(peep, chick.position, 1f); bits.transform.position = shells.position + Vector3.up * 0.25f; bits.Emit(8); }
            if (Cue(28, s > 3.18f)) Go(tiny, chick.position, 1f);
            if (Cue(29, s > 3.50f)) Go(boot, _still, 0.6f);
            Vector3 turned = Vector3.Slerp(_to, (_x + ahead * 0.35f).normalized, Ez(0.95f, 1.25f, s) * (1f - Ez(2.45f, 2.8f, s))); if (s >= 2.45f) turned = Vector3.Slerp((_x + ahead * 0.35f).normalized, ahead, Ez(2.45f, 2.8f, s)); string h = "Still"; float hk = 0f; Quaternion hq = Quaternion.LookRotation(turned);
            if (s < 1.0f) { Hen("Shut", (s - 0.25f) / 0.7f, _stand, turned, o); _turns += Time.deltaTime * 2f * Mathf.Exp(-4f * s); barrels.localRotation = Quaternion.Euler(0f, 0f, 360f * Mathf.Repeat(_turns, 1f)); if (s < 0.4f && Mathf.Repeat(t * 13f, 1f) < 0.5f) { smoke.transform.position = Muzzle(); smoke.Emit(1); } }
            else if (s < 2.45f) { Hen("Sit", (s - 1.15f) / 1.3f, _stand, turned, o); if (s < 1.80f) { if (s > 1.2f) { h = "Strain"; hk = Mathf.Repeat(s / 0.5f, 1f); } } else { h = "Gawk"; hk = (s - 1.80f) / 0.75f; } } else if (s < 3.48f) { Hen("Ready", 1f, _stand, turned, o); if (s > 2.8f) hq = Quaternion.LookRotation(Vector3.Slerp(ahead, (chick.position + Vector3.up * 0.3f - _still).normalized, Ez(2.8f, 3.0f, s) * (1f - Ez(3.3f, 3.45f, s)))); }
            else { Hen("Proud", Mathf.Repeat(s, 1f), _stand, ahead, o); hq = Quaternion.LookRotation(ahead); } if (s > 0.98f && s < 1.18f) { h = "Buk"; hk = (s - 0.98f) / 0.2f; hq *= Quaternion.Euler(0f, 0f, 24f); }
            Vector3 near = collar.position + Vector3.up * 0.38f + hen.forward * 0.12f; Head(h, hk, Vector3.Lerp(_still, near, Ez(0.95f, 1.2f, s)), hq, o);
            // the one that was left
            float a = Mathf.Clamp01((s - 2.10f) / 0.42f); Vector3 lies = R(-0.98f, G, 0.62f); bool out_ = s > 2.10f; shells.gameObject.SetActive(out_ && o > 0.02f); if (out_) { Vector3 from = a < 0.02f ? vent.position : R(-0.62f, 0.55f, -0.30f); Vector3 p = Vector3.Lerp(from, lies, a) + Vector3.up * (0.34f * 4f * a * (1f - a)); float wob = s > 2.52f && s < 2.92f ? 9f * Mathf.Sin((s - 2.52f) * 46f) : 0f; shells.SetPositionAndRotation(p, Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, 360f * a + wob)); shells.localScale = Vector3.one * (Mathf.Lerp(0.45f, 1f, a) * Mathf.Max(0.01f, o)); }
            float b = s - 2.92f; if (b < 0f) { top.localPosition = Vector3.up * 0.20f; top.localRotation = Quaternion.identity; } else { float f = Mathf.Min(b, 0.62f); top.localPosition = new Vector3(0.85f * f, Mathf.Max(0.04f, 0.20f + 2.6f * f - 4.9f * f * f), 0.25f * f); top.localRotation = Quaternion.Euler(0f, 0f, -290f * f); }
            chick.gameObject.SetActive(b > 0f && o > 0.02f); if (b > 0f) { float r = Up(b / 0.28f); chick.SetPositionAndRotation(lies + Vector3.up * (0.02f + 0.05f * Mathf.Min(1f, r)), Quaternion.LookRotation(ahead)); chick.localScale = new Vector3(1f, Mathf.Max(0.2f, r), 1f) * Mathf.Max(0.01f, 0.95f * o); float tee = s > 3.18f ? Up((s - 3.18f) / 0.12f) : 0f; wingL.localRotation = Quaternion.Euler(0f, 0f, 74f * (1f - tee)); wingR.localRotation = Quaternion.Euler(0f, 0f, -74f * (1f - tee)); key.localRotation = Quaternion.Euler(0f, 0f, t * 260f); }
            if (s < 1.0f) { float e = Ez(0f, 1.0f, s); eye = R(-0.55f + 0.1f * e, 1.45f, 3.05f); look = R(0f, 1.42f, 0f); fov = 53f; } else if (s < 2.40f) { float e = Ez(1.0f, 2.4f, s); eye = R(-0.30f - 0.15f * e, 1.28f, 3.55f - 0.1f * e); look = R(-0.18f, 1.10f, 0f); fov = 54f; } else { float e = Ez(2.40f, GOES, s); eye = R(-0.86f + 0.12f * e, 0.72f + 0.1f * e, 3.05f + 0.35f * e); look = R(-0.62f + 0.3f * e, 0.72f + 0.24f * e, 0.2f); fov = 53f; }
            Loads(chick.position + Vector3.up * 0.60f, s > 3.20f ? 0.55f * o : 0f);
        }

        // A minion's: one, not very fresh.
        private void Quick()
        {
            float u = t / QUICK, after = t - tHit; Vector3 a = home + Vector3.up * 1.05f, b = Struck(0); if (Cue(0, true)) { Go(shot, a, 0.35f); flash.transform.SetPositionAndRotation(a, Quaternion.LookRotation(b - a)); flash.Emit(4); } bool on = u < 1f; eggs[0].gameObject.SetActive(on); if (on) { eggs[0].SetPositionAndRotation(Vector3.Lerp(a, b, u) + Vector3.up * (0.4f * u * (1f - u) * 4f), Quaternion.Euler(700f * u, 200f * u, 0f)); eggs[0].localScale = Vector3.one * 1.3f; }
            if (Cue(1, after >= 0f)) { Splats(0); } fried[0].gameObject.SetActive(after >= 0f && after < 0.55f); fried[0].SetPositionAndRotation(b - Vector3.up * (0.6f * Mathf.Max(0f, after) * Mathf.Max(0f, after)), Quaternion.LookRotation(-_to)); fried[0].localScale = Vector3.one * Mathf.Max(0.01f, 0.8f * girth * Up(after / 0.2f) * (1f - Ez(0.35f, 0.55f, after)));
        }
    }
}
