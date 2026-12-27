using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Sundering Gaze: now, is it better with one, or with two (Tools/blender/spells/sundering_gaze.py, Editor/Spells/SunderingGazeBuilder.cs).
    ///   arrival   a spectacle-case, five metres long; there's a shop in it. The optician winds himself up on the stool. All but his head
    ///   display   one? Or two? One? Or two? Oneortwo? There
    ///   attack    he looks at them, properly, along the line, and whatever they had up has a crack in it
    ///   result    and then it hasn't
    ///   exit      ding: next! His head goes right round, looking for them. The case shuts
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SunderingGaze : UdonSharpBehaviour
    {
        public const int CARD = 168, MOST = 4, EACH = 7, HALOS = 9;
        public const float ARRIVES = 3.7f, ATTACKS = 2.6f, LANDS = 1.7f, GOES = 3.4f, QUICK = 0.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform case_, lid, counter, bell, stool, seat, lamp, owl, head, stand, wheel, bigEye, iris, pupil, eyelid;
        public Transform[] wards, panes, cracks, halos;
        public Vector3[] paneAt;
        public Animator tests;
        public ParticleSystem dust, glints, bits, looks, shine;
        public AudioSource fx, air;
        public AudioClip thud, hinge, ding, spin, hoot, swing, one, two, lock_, gaze, crack, shatter, whirl, snap;

        private Vector3 _x, _to, _side, _mid;
        private float _far, _wide, _big, _turn, _aimed;
        private int _n, _many, _done;
        private float[] _when = { 0.72f, 1.36f, 2.00f, 2.50f, 2.96f, 3.26f, 3.52f, 3.74f, 3.92f, 4.06f, 4.18f, 4.28f };     // when each lens comes round

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _many = Mathf.Min(count, MOST); _mid = Vector3.zero; for (int i = 0; i < _many; i++) _mid += marks[i]; _mid /= Mathf.Max(1, _many); _wide = 0f; for (int i = 0; i < _many; i++) _wide = Mathf.Max(_wide, Vector3.Distance(marks[i], _mid));
            _to = _mid - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.70f + 0.42f * girth;
            _n = 0; _done = 0; _turn = 0f; roll = 0f; tests.speed = 0f;
            case_.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); case_.gameObject.SetActive(!small); owl.gameObject.SetActive(false); stand.gameObject.SetActive(false); bigEye.gameObject.SetActive(false); wheel.localRotation = Quaternion.identity;
            for (int i = 0; i < MOST; i++) wards[i].gameObject.SetActive(false); for (int i = 0; i < HALOS; i++) halos[i].gameObject.SetActive(false);
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        // The case: how far it's open; how much of what's in it's up.
        private void Case(Vector3 at, float open, float up, float s) { case_.gameObject.SetActive(s > 0.02f); case_.position = at; case_.localScale = Vector3.one * Mathf.Max(0.01f, s); lid.localRotation = Quaternion.Euler(90f * (1f - open), 0f, 0f); Vector3 u = Vector3.one * Mathf.Max(0.01f, up); counter.localScale = u; stool.localScale = u; lamp.localRotation = Quaternion.Euler(0f, 0f, 9f * Mathf.Sin(t * 2.3f) * up); }
        private Vector3 Seat(float high) { return R(0f, 0.455f + high, -0.25f); }
        private void Owl(string c, float k, float high, float s) { owl.gameObject.SetActive(s > 0.02f); seat.localPosition = new Vector3(0f, high, 0f); owl.SetPositionAndRotation(Seat(high), Quaternion.LookRotation(ahead)); owl.localScale = Vector3.one * Mathf.Max(0.01f, s); tests.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        // The wheel: how far it's swung round in front of him; how much of it there is.
        private void Wheel(float round, float s) { stand.gameObject.SetActive(s > 0.02f); stand.localScale = Vector3.one * Mathf.Max(0.01f, s); Quaternion q = Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, -84f * (1f - round), 0f); Vector3 post = R(-0.92f, 0.10f, 0.30f); stand.SetPositionAndRotation(post + q * new Vector3(0.92f * s, 0f, 0f), q); wheel.localRotation = Quaternion.Euler(0f, 0f, -60f * _turn); }
        private Vector3 Glass() { return R(0f, 1.34f, 0.29f); }
        // What's to be seen in it. big: how large it looks; shut: how much of a blink.
        private void Eye(float big, float shut, float s) { bigEye.gameObject.SetActive(s > 0.02f); if (s <= 0.02f) return; bigEye.SetPositionAndRotation(Glass(), Quaternion.LookRotation(ahead)); bigEye.localScale = Vector3.one * (0.31f * s); iris.localScale = Vector3.one * big; pupil.localScale = Vector3.one * (1f + 0.12f * Mathf.Sin(t * 7f)); eyelid.localScale = new Vector3(1f, Mathf.Max(0.02f, shut), 1f); }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Tests(t - tShow);
            else if (t < tGo) { Case(home, 1f, 1f, 1f); _turn = 12f; Owl("Stare", ((t - tHold) / 0.6f) % 1f, 0.15f, 1f); Wheel(1f, 1f); Eye(1.32f, 0f, 1f); }
            else if (t < tHit) Gazes(t - tGo);
            else if (t < tHit + LANDS) Breaks(t - tHit);
            else Next(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.72f)) { Go(thud, home, 1f); for (int i = 0; i < 12; i++) { dust.transform.position = R(2.5f * Mathf.Sin(i * 0.52f), 0.12f, 1.4f * Mathf.Cos(i * 0.52f)); dust.Emit(1); } }
            if (Cue(1, t > 0.98f)) Go(hinge, R(0f, 0.6f, -1.4f), 1f);
            if (Cue(2, t > 1.86f)) Go(ding, counter.position + Vector3.up * 0.7f, 0.8f);
            if (Cue(3, t > 2.10f)) Go(spin, Seat(0f), 1f);
            float f = Mathf.Clamp01((t - 0.30f) / 0.42f), sq = t > 0.72f ? Mathf.Exp(-7f * (t - 0.72f)) * Mathf.Sin((t - 0.72f) * 30f) : 0f, open = Up((t - 1.0f) / 0.85f); if (t < 1.0f) open = 0.05f * Mathf.Max(0f, sq);
            Case(home + Vector3.up * (5.5f * (1f - f * f)), open, Up((t - 1.55f) / 0.45f) * (t > 1.55f ? 1f : 0f), f > 0f ? 1f : 0f);
            Owl("Spun", (t - 2.05f) / 1.3f, -0.10f + 0.25f * Ez(2.15f, 3.20f, t), Up((t - 1.72f) / 0.3f) * (t > 1.72f ? 1f : 0f)); _turn = 0f; Wheel(0f, Up((t - 1.62f) / 0.5f) * (t > 1.62f ? 1f : 0f));
            if (t < 1.92f) { float e = Ez(0f, 1.9f, t); eye = R(0.9f - 0.5f * e, 1.15f + 0.15f * e, 5.0f - 0.2f * e); look = R(0f, 0.75f + 0.55f * e, -0.4f); fov = 60f; } else { float e = Ez(1.92f, ARRIVES, t); eye = R(0.45f, 1.30f, 2.75f - 0.35f * e); look = R(0f, 1.02f + 0.08f * e, -0.25f); fov = 46f; }
        }

        private void Tests(float s)
        {
            if (_n < 4) _n = 4;
            if (Cue(4, s > 0.06f)) Go(hoot, head.position, 1f);
            if (Cue(5, s > 0.30f)) Go(swing, stand.position + Vector3.up, 1f);
            while (_done < _when.Length && s > _when[_done]) { Go(_done == _when.Length - 1 ? lock_ : _done % 2 == 0 ? one : two, Glass(), _done > 5 ? 0.6f : 1f); if (_done == _when.Length - 1) { glints.transform.position = Glass() + ahead * 0.05f; glints.Emit(9); shine.transform.position = Glass() + ahead * 0.03f; shine.Emit(2); } _done++; }
            // Which one he's got in front of him: each comes round just before it clicks.
            _turn = 0f; float since = 9f; for (int i = 0; i < _when.Length; i++) { float w = _when[i], lead = i < 5 ? 0.16f : 0.09f; if (i > 0) _turn += Ez(w - lead, w, s); if (s >= w) since = s - w; }
            float next = 9f; for (int i = _when.Length - 1; i >= 0; i--) if (s < _when[i]) next = _when[i] - s; bool turning = _done > 0 && _done < _when.Length && next < (_done < 5 ? 0.16f : 0.09f);
            int k = Mathf.Max(0, _done - 1); float big = _done >= _when.Length ? 1.32f : k % 2 == 0 ? 1.18f : 0.42f, shows = _done == 0 || turning ? 0f : Up(since / 0.16f);
            Case(home, 1f, 1f, 1f); Wheel(Ez(0.26f, 0.62f, s), 1f); Eye(big, s > 1.0f && s < 1.12f || s > 1.72f && s < 1.84f ? 1f : 0f, shows);
            if (s < 0.70f) Owl("Reach", s / 0.7f, 0.15f, 1f); else if (s < 1.36f) Owl("One", (s - 0.70f) / 0.66f, 0.15f, 1f); else if (s < 2.0f) Owl("Two", (s - 1.36f) / 0.64f, 0.15f, 1f); else if (s < 2.5f) Owl("One", (s - 2.0f) / 0.5f, 0.15f, 1f); else if (s < 2.96f) Owl("Two", (s - 2.5f) / 0.46f, 0.15f, 1f); else if (s < 4.28f) Owl("Peer", Mathf.Repeat(s, 1f), 0.15f, 1f); else Owl("Stare", Mathf.Repeat(s / 0.6f, 1f), 0.15f, 1f);
            if (s < 0.70f) { eye = R(0.55f, 1.40f, 2.45f); look = R(-0.10f, 1.22f, 0f); fov = 48f; }
            else if (s < 2.96f) { float e = Ez(0.7f, 2.96f, s); eye = R(0.10f - 0.10f * e, 1.42f, 1.75f - 0.10f * e); look = R(0f, 1.38f, 0f); fov = 46f; }
            else { float e = Ez(2.96f, 5f, s); eye = R(-0.05f, 1.40f, 1.60f - 0.38f * e); look = R(0f, 1.37f, 0f); fov = 44f; }
        }

        private int First() { int b = 0; for (int i = 1; i < _many; i++) if (Vector3.Dot(marks[i] - _mid, _side) < Vector3.Dot(marks[b] - _mid, _side)) b = i; return b; }
        // How far along the line somebody is: 0 to 1, from the left.
        private float Along(int i) { return _wide < 0.05f ? 0.5f : Mathf.Clamp01(0.5f + 0.5f * Vector3.Dot(marks[i] - _mid, _side) / _wide); }
        private void Ward(int i, float up, float crackd, float broke)
        {
            wards[i].gameObject.SetActive(up > 0.02f && broke < 1f); if (up <= 0.02f || broke >= 1f) return; Vector3 d = home - marks[i]; d.y = 0f; d = d.normalized;
            wards[i].SetPositionAndRotation(marks[i] + d * (0.80f * _big) + Vector3.up * (1.02f * girth), Quaternion.LookRotation(d)); wards[i].localScale = Vector3.one * (1.25f * _big * up * (1f + 0.02f * Mathf.Sin(t * 5f + i))); cracks[i].localScale = Vector3.one * Mathf.Max(0.01f, broke > 0f ? 0.001f : crackd);
            for (int k = 0; k < EACH; k++) { Vector3 p = paneAt[k]; Transform q = panes[i * EACH + k]; q.localPosition = p + new Vector3(p.x * 2.8f, p.y * 2.4f + 0.45f - 2.0f * broke, 0.9f + 0.35f * (k % 3)) * broke; q.localRotation = Quaternion.Euler(broke * (240f + 50f * k), broke * 170f * (k % 2 == 0 ? 1f : -1f), broke * 90f); q.localScale = Vector3.one * (1f - 0.85f * broke); }
        }

        private void Gazes(float s)
        {
            if (_n < 6) { _n = 6; _turn = 12f; _done = 0; _aimed = 0f; }
            if (Cue(6, s > 0.12f)) { air.transform.position = Glass(); air.PlayOneShot(gaze, 1f); shine.transform.position = Glass() + ahead * 0.03f; shine.Emit(2); }
            Case(home, 1f, 1f, 1f); Owl("Stare", Mathf.Repeat(s / 0.6f, 1f), 0.15f, 1f); Wheel(1f, 1f); Eye(1.32f + 0.10f * Mathf.Sin(s * 21f), 0f, 1f);
            float sweep = Ez(0.35f, 1.75f, s); _aimed = sweep; Vector3 a = Glass() + ahead * 0.06f, b = _mid + _side * ((sweep * 2f - 1f) * _wide) + Vector3.up * (1.0f * girth);
            for (int i = 0; i < HALOS; i++) { float u = Mathf.Repeat(s * 1.55f - (float)i / HALOS, 1f); bool on = s > 0.14f && s - u / 1.55f > 0.12f && s < 2.0f + u * 0.2f && s < 2.2f; halos[i].gameObject.SetActive(on); if (!on) continue; halos[i].SetPositionAndRotation(Vector3.Lerp(a, b, u), Quaternion.LookRotation(b - a) * Quaternion.Euler(0f, 0f, 60f * i)); float w = (0.24f + 1.5f * u) * (1f - Ez(0.88f, 1f, u)); halos[i].localScale = new Vector3(w, w, 1f); }
            if (s > 0.2f && s < 2.0f && Mathf.Repeat(t * 11f, 1f) < 0.3f) { float u = Mathf.Repeat(t * 3.7f, 1f); looks.transform.position = Vector3.Lerp(a, b, u); looks.Emit(1); }
            for (int i = 0; i < _many; i++) { float at = 0.42f + 1.25f * Along(i); Ward(i, Up((s - 0.25f - 0.08f * i) / 0.4f) * (s > 0.25f + 0.08f * i ? 1f : 0f), Ez(at + 0.04f, at + 0.26f, s), 0f); if ((_done & (1 << i)) == 0 && s > at) { _done |= 1 << i; Go(crack, wards[i].position, 0.9f); glints.transform.position = wards[i].position; glints.Emit(6); } }
            if (s < 0.62f) { float e = Ez(0f, 0.62f, s); eye = R(-0.05f + 0.75f * e, 1.40f + 0.1f * e, 1.22f + 0.6f * e); look = R(0f, 1.36f, 0.1f); fov = 44f; } else Front(Ez(0.62f, ATTACKS, s) * 0.5f, s > 2.0f ? 0.012f * Mathf.Sin(s * 90f) * Ez(2.0f, 2.6f, s) : 0f);
        }

        private void Front(float e, float jolt) { roll = jolt * 14f; float d = Mathf.Min(3.7f + 0.85f * girth + 0.8f * _wide, Mathf.Max(3f, _far - 2.6f)); eye = _mid - _to * (d - 0.3f * e) + _side * (0.9f - 0.3f * e) + Vector3.up * (1.45f + 0.25f * girth + jolt); look = _mid + Vector3.up * (0.95f * _big); fov = Mathf.Clamp(2f * Mathf.Rad2Deg * Mathf.Atan((_wide + 1.5f) / d) * 0.64f, 56f, 78f); }

        private void Breaks(float s)
        {
            if (Cue(7, true) || _n < 8) { _n = 8; Go(shatter, _mid + Vector3.up, 1f); for (int i = 0; i < _many; i++) { bits.transform.position = wards[i].position; bits.Emit(16); glints.transform.position = wards[i].position; glints.Emit(8); } for (int i = 0; i < HALOS; i++) halos[i].gameObject.SetActive(false); }
            Case(home, 1f, 1f, 1f); Owl("Peer", Mathf.Repeat(s, 1f), 0.15f, 1f); Wheel(1f, 1f); Eye(1.18f, 0f, 1f);
            for (int i = 0; i < _many; i++) Ward(i, 1f, 1f, Mathf.Clamp01(s / 0.85f + 0.001f)); Front(0.5f + 0.5f * Ez(0f, LANDS, s), 0.10f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 62f));
        }

        private void Next(float s)
        {
            roll = 0f; if (_n < 9) _n = 9; for (int i = 0; i < MOST; i++) wards[i].gameObject.SetActive(false);
            if (Cue(9, s > 0.53f)) { Go(ding, bell.position, 1f); glints.transform.position = bell.position + Vector3.up * 0.1f; glints.Emit(3); }
            if (Cue(10, s > 0.80f)) Go(hoot, head.position, 1f);
            if (Cue(11, s > 1.48f)) Go(whirl, head.position, 1f);
            if (Cue(12, s > 2.42f)) Go(hinge, R(0f, 0.8f, -1.2f), 0.6f);
            if (Cue(13, s > 2.90f)) { Go(snap, home + Vector3.up * 0.4f, 1f); for (int i = 0; i < 10; i++) { dust.transform.position = R(2.5f * Mathf.Sin(i * 0.63f), 0.2f, 1.4f * Mathf.Cos(i * 0.63f)); dust.Emit(1); } }
            float down = 1f - Ez(2.40f, 2.62f, s), close = Mathf.Clamp01((s - 2.50f) / 0.40f); close *= close; float ring = s > 0.53f && s < 0.8f ? 0.10f * Mathf.Exp(-9f * (s - 0.53f)) * Mathf.Sin((s - 0.53f) * 60f) : 0f; bell.localRotation = Quaternion.Euler(0f, 0f, 60f * ring);
            Case(home, 1f - close, down, 1f - Ez(3.10f, 3.36f, s)); Wheel(1f - Ez(0f, 0.3f, s), down); bigEye.gameObject.SetActive(false); if (s < 1.45f) Owl("Ring", s / 1.6f, 0.15f, 1f); else Owl("Whirl", (s - 1.45f) / 1.15f, 0.15f, down);
            if (s < 2.35f) { float e = Ez(0f, 2.35f, s); eye = R(0.85f - 0.30f * e, 1.32f, 2.45f - 0.15f * e); look = R(0.32f - 0.25f * e, 1.10f, -0.05f); fov = 48f; } else { eye = R(0.4f, 1.35f, 4.9f); look = R(0f, 0.85f, -0.3f); fov = 58f; }
        }

        // A minion's: one lens, no choice.
        private void Quick()
        {
            float after = t - tHit; Vector3 a = home + Vector3.up * 1.15f; _big = 0.62f * (0.70f + 0.42f * girth); if (Cue(0, true)) Go(one, a, 0.6f);
            Vector3 b = _mid + Vector3.up * girth; for (int i = 0; i < 5; i++) { float u = (t - 0.08f * i) / (tHit - 0.30f); bool on = u > 0f && u < 1f; halos[i].gameObject.SetActive(on); if (!on) continue; halos[i].SetPositionAndRotation(Vector3.Lerp(a, b, u), Quaternion.LookRotation(b - a)); float w = (0.2f + (0.9f + _wide) * u) * (1f - Ez(0.85f, 1f, u)); halos[i].localScale = new Vector3(w, w, 1f); }
            for (int i = 0; i < _many; i++) Ward(i, Up((t - 0.15f) / 0.3f) * (t > 0.15f ? 1f : 0f), Ez(-0.35f, -0.1f, after), after > 0f ? Mathf.Clamp01(after / 0.5f + 0.001f) : 0f);
            if (Cue(1, after >= 0f)) { Go(shatter, _mid, 0.45f); for (int i = 0; i < _many; i++) { bits.transform.position = marks[i] + Vector3.up * girth; bits.Emit(6); } }
        }
    }
}
