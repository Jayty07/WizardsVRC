using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Astral Scales: stars by the pound (Tools/blender/spells/astral_scales.py, Editor/Spells/AstralScalesBuilder.cs).
    ///   arrival   a stall, at night; up from behind the counter comes a pangolin in a flat cap, and tells the street about it
    ///   display   a scoop of stars. A bit over: he takes one out. A bit under: he puts it back. (And one for luck.) And the moon? He'll have to fetch it down
    ///   attack    the needle goes round, and round; the scale's only a small one. Boing
    ///   result    everything that was on it
    ///   exit      he does the bill. It's rather long
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class AstralScales : UdonSharpBehaviour
    {
        public const int CARD = 236, MOST = 4, STARS = 7, LENGTHS = 11;
        public const float ARRIVES = 3.3f, ATTACKS = 3.3f, LANDS = 2.1f, GOES = 4.8f, QUICK = 1.0f, TOP = 0.93f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform stall, grocer, face, tip, scale, needle, pan, spring, goods, moon, bill, paper;
        public Transform[] stars, lengths, big;
        public Animator serves;
        public Renderer night;
        public ParticleSystem glints, dust, bits, rings, trails;
        public AudioSource fx, voice;
        public AudioClip sets, pops, cry, scoop, pour, tick, one, hm, wink, hook, moonlit, whirl, boing, fall, smash, thunk, rock, crank, till, print, lick, ta;

        private Vector3 _x, _to, _side, _mid, _box, _hang, _from;
        private float _far, _wide, _weigh;
        private int _n, _many, _tick;
        private Material _dim;
        private Vector3[] _lie = new Vector3[STARS], _ends = new Vector3[LENGTHS];

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, float v) { if (c == null) return; voice.transform.position = face.position; voice.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _many = Mathf.Min(count, MOST); _mid = Vector3.zero; for (int i = 0; i < _many; i++) _mid += marks[i]; _mid /= Mathf.Max(1, _many); _wide = 0f; for (int i = 0; i < _many; i++) _wide = Mathf.Max(_wide, Vector3.Distance(marks[i], _mid));
            _to = _mid - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _box = R(0f, 0.27f, -0.32f); _hang = R(0.52f, 2.72f, 1.32f);
            if (_dim == null) { _dim = night.material; for (int i = 0; i < STARS; i++) _lie[i] = stars[i].localPosition; for (int i = 0; i < LENGTHS; i++) _ends[i] = lengths[i].localPosition; }
            _n = 0; _tick = 0; _weigh = 0f; roll = 0f; serves.speed = 0f; Quaternion q = Quaternion.LookRotation(ahead); stall.SetPositionAndRotation(home, q); scale.SetPositionAndRotation(R(0.40f, TOP, 0.16f), q); night.transform.position = home; bill.SetPositionAndRotation(R(-0.58f, 0f, 0f), q);
            stall.gameObject.SetActive(!small); scale.gameObject.SetActive(!small); grocer.gameObject.SetActive(false); goods.gameObject.SetActive(!small); moon.gameObject.SetActive(!small); night.gameObject.SetActive(!small); bill.gameObject.SetActive(false); for (int i = 0; i < STARS; i++) { stars[i].localPosition = _lie[i]; stars[i].localRotation = Quaternion.identity; stars[i].localScale = Vector3.one * 0.001f; } for (int i = 0; i < MOST; i++) big[i].gameObject.SetActive(false); world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        private void Stall(float dark) { float off = Off(), s = Mathf.Max(0.01f, Up(t / 0.75f) * off); stall.localScale = Vector3.one * s; scale.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0.45f, 0.65f, t) * off); scale.position = R(0.40f, TOP * s, 0.16f); _dim.SetColor("_Color", new Color(0.04f, 0.05f, 0.17f, dark * Ez(0.1f, 0.9f, t) * off)); }
        private void Grocer(string c, float k) { float s = Ez(0.2f, 0.7f, Off()); grocer.gameObject.SetActive(s > 0.02f); grocer.SetPositionAndRotation(_box, Quaternion.LookRotation(ahead)); grocer.localScale = Vector3.one * Mathf.Max(0.01f, s); serves.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        // The scale. w: what it says (1 is the top of the dial: a pound, exactly); out: how far its spring's come out of it.
        private void Weigh(float w, float jig, float gone) { _weigh = Mathf.Lerp(_weigh, w, 0.22f); needle.localRotation = Quaternion.Euler(0f, 0f, -150f + 150f * _weigh + jig); float d = 0.040f * Mathf.Clamp01(_weigh); pan.localPosition = new Vector3(0f, 0.41f - d + 0.62f * gone, 0f); pan.localRotation = Quaternion.Euler(0f, 0f, -24f * gone + jig * 0.12f); spring.localScale = gone > 0.02f ? new Vector3(1f, 0.6f + 3.4f * gone, 1f) : Vector3.one * 0.01f; goods.SetPositionAndRotation(pan.position + scale.up * 0.055f, scale.rotation); }
        private void Star(int i, float s) { stars[i].localPosition = _lie[i]; stars[i].localScale = Vector3.one * Mathf.Max(0.001f, s); }
        // It hangs by nothing; it's the moon.
        private void Moon(Vector3 p, float tilt, float s) { moon.gameObject.SetActive(s > 0.02f); moon.SetPositionAndRotation(p, Quaternion.LookRotation(-ahead) * Quaternion.Euler(0f, 0f, tilt)); moon.localScale = Vector3.one * Mathf.Max(0.01f, s); }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Serves(t - tShow);
            else if (t < tGo) { Stall(0.74f); Grocer("Hold", ((t - tHold) / 1.6f) % 1f); Weigh(1.10f, 0f, 0f); for (int i = 0; i < STARS; i++) Star(i, 1f); Moon(Held(), -38f + 3f * Mathf.Sin(t * 2.4f), 1f); Under(1f); }
            else if (t < tHit) Weighs(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Bills(t - tHit - LANDS);
        }

        private Vector3 Held() { return tip.position + ahead * 0.16f + Vector3.up * 0.44f - _x * 0.06f; }
        private void Under(float e) { eye = R(-1.15f + 0.15f * e, 1.20f, 4.25f - 0.15f * e); look = R(0.12f, 1.90f - 0.10f * e, 0.5f); fov = 58f; }
        private void Close(float e) { eye = R(0.16f - 0.10f * e, 1.68f, 1.92f - 0.10f * e); look = R(0.20f, 1.40f, -0.05f); fov = 52f; }

        private void Arrives()
        {
            if (Cue(0, t > 0.10f)) Go(sets, R(0f, 1f, 0.4f), 1f);
            if (Cue(1, t > 1.12f)) { Go(pops, R(0f, 1.4f, 0f), 1f); glints.transform.position = R(-0.12f, 1.1f, 0.2f); glints.Emit(5); }
            if (Cue(2, t > 2.02f)) Say(cry, 1f);
            Stall(0.56f); Weigh(0f, 0f, 0f); Moon(_hang + Vector3.up * (0.04f * Mathf.Sin(t * 1.4f) + 2.5f * (1f - Ez(0.2f, 1.0f, t))), 8f + 2f * Mathf.Sin(t * 1.1f), Ez(0.2f, 0.9f, t)); if (t > 0.80f) { if (t < 1.98f) Grocer("Up", (t - 0.80f) / 1.18f); else Grocer("Cry", (t - 1.98f) / 1.25f); }
            if (t < 1.45f) { float e = Ez(0f, 1.45f, t); eye = R(1.3f - 0.5f * e, 1.65f, 5.2f - 0.5f * e); look = R(0.05f, 1.62f, 0.3f); fov = 60f; } else { float e = Ez(1.45f, ARRIVES, t); eye = R(-0.55f + 0.15f * e, 1.72f, 2.75f - 0.35f * e); look = R(0.10f, 1.45f, 0f); fov = 54f; }
        }

        private void Serves(float s)
        {
            if (_n < 3) _n = 3;
            if (Cue(3, s > 0.26f)) Go(scoop, R(-0.12f, 1.0f, 0.2f), 1f);
            if (Cue(4, s > 0.66f)) Go(pour, pan.position, 1f);
            if (Cue(5, s > 1.58f)) Go(one, pan.position, 0.8f);
            if (Cue(6, s > 1.92f)) Say(hm, 1f);
            if (Cue(7, s > 2.38f)) Go(one, pan.position, 1f);
            if (Cue(8, s > 3.02f)) { Go(wink, face.position, 1f); glints.transform.position = face.position + ahead * 0.1f; glints.Emit(4); Go(one, pan.position, 0.7f); }
            if (Cue(9, s > 4.20f)) { Go(hook, tip.position, 1f); glints.transform.position = tip.position; glints.Emit(3); }
            if (Cue(10, s > 4.32f)) Go(moonlit, _hang, 1f);
            float took = Ez(1.54f, 1.60f, s) * (1f - Ez(2.36f, 2.42f, s)), w = s < 0.66f ? 0f : s < 1.56f ? 1.16f * Ez(0.66f, 0.95f, s) : s < 2.38f ? 0.84f : s < 3.02f ? 1.0f : 1.10f; Weigh(w, s < 3.3f ? 5f * Mathf.Exp(-5f * Mathf.Repeat(s - 0.78f, 0.8f)) * Mathf.Sin(s * 40f) * (s > 0.8f ? 1f : 0f) : 0f, 0f);
            for (int i = 0; i < 6; i++) { float u = (s - 0.62f - 0.045f * i) / 0.16f; Star(i, u > 0f ? 1f : 0f); if (u > 0f && u < 1f) stars[i].position = Vector3.Lerp(R(0.20f, 1.62f, 0.10f), goods.TransformPoint(_lie[i]), u); } if (took > 0.01f && s < 2.42f) stars[5].position = Vector3.Lerp(goods.TransformPoint(_lie[5]), grocer.TransformPoint(new Vector3(0.10f, 1.38f, 0.36f)), took); Star(6, 0f); if (s > 3.02f) { Star(6, 1f); stars[6].position = goods.TransformPoint(_lie[6]) + Vector3.up * (0.25f * (1f - Ez(3.02f, 3.12f, s))); }
            float got = Ez(4.20f, 5.0f, s); Stall(0.56f + 0.18f * got); if (s < 4.20f) Moon(_hang + Vector3.up * (0.04f * Mathf.Sin((s + ARRIVES) * 1.4f)), 8f + 2f * Mathf.Sin((s + ARRIVES) * 1.1f), 1f); else Moon(Vector3.Lerp(_hang + Vector3.up * (0.04f * Mathf.Sin((4.2f + ARRIVES) * 1.4f)), Held(), Ez(4.2f, 4.7f, s)), Mathf.Lerp(8f, -38f, got) + 9f * Mathf.Exp(-4f * (s - 4.2f)) * Mathf.Sin((s - 4.2f) * 19f), 1f);
            if (s < 1.10f) Grocer("Scoop", s / 1.1f); else if (s < 2.70f) Grocer("Fuss", (s - 1.10f) / 1.6f); else if (s < 3.36f) Grocer("Wink", (s - 2.70f) / 0.66f); else Grocer("Hook", (s - 3.36f) / 1.64f);
            if (s < 1.36f) Close(Ez(0f, 1.36f, s)); else if (s < 2.70f) { float e = Ez(1.36f, 2.7f, s); eye = R(0.42f - 0.08f * e, 1.46f + 0.03f * e, 1.42f - 0.08f * e); look = R(0.26f, 1.36f, 0f); fov = 46f; } else if (s < 3.36f) { float e = Ez(2.7f, 3.36f, s); eye = R(0.05f, 1.62f, 1.55f - 0.10f * e); look = R(0.04f, 1.46f, -0.2f); fov = 44f; } else Under(Ez(3.36f, 5f, s));
        }

        private void Weighs(float s)
        {
            if (_n < 11) _n = 11; bool gone = s > 1.30f; float f = s - 1.30f;
            if (Cue(11, s > 0.58f)) { Go(thunk, pan.position, 0.5f); Go(whirl, scale.position, 1f); }
            if (Cue(12, gone)) { Go(boing, pan.position, 1f); glints.transform.position = pan.position; glints.Emit(16); _from = moon.position; }
            if (Cue(13, s > 1.86f)) Go(fall, _mid + Vector3.up * 4f, 1f);
            Stall(0.74f); float load = Ez(0.54f, 0.60f, s); if (load > 0.5f && !gone) Weigh(1.1f + 9f * (s - 0.56f), 9f * Mathf.Sin(s * 71f), 0f); else if (gone) { float g = Up(f / 0.8f); Weigh(0f, 0f, g); } else Weigh(1.10f, 0f, 0f);
            Vector3 on = pan.position + Vector3.up * 0.52f + _x * (0.02f * load * Mathf.Sin(s * 67f)); Moon(gone ? Vector3.Lerp(_from, _mid + _to * 1.6f + Vector3.up * 9f, Mathf.Clamp01(f / 1.1f)) + Vector3.up * (5f * Mathf.Clamp01(f / 1.1f)) : Vector3.Lerp(Held(), on, Ez(0.10f, 0.57f, s)), Mathf.Lerp(-38f, 62f, Ez(0.05f, 0.5f, s)) + (gone ? 420f * f : 4f * load * Mathf.Sin(s * 53f)), 1f);
            for (int i = 0; i < STARS; i++) { Star(i, 1f); if (gone) { float a = i * 2.4f; stars[i].position = _from + (Vector3.up * (8.5f + 0.5f * i) + _to * (2.2f + 0.5f * i) + _side * (1.3f * Mathf.Sin(a))) * f; stars[i].rotation = Quaternion.Euler(300f * f + 40f * i, 420f * f, 0f); stars[i].localScale = Vector3.one * (1f + 1.2f * f) * (f < 1.0f ? 1f : 0.001f); } }
            if (s < 0.80f) Grocer("Place", 0.18f + s / 0.80f * 0.58f); else if (!gone) Grocer("Eek", (s - 0.80f) / 0.5f); else Grocer("Hide", f / 0.45f);
            if (s > 2.0f) Shower(s - ATTACKS);
            if (!gone) { float e = Ez(0f, 1.3f, s); eye = R(-0.05f + 0.15f * e, 1.70f, 2.25f - 0.25f * e); look = R(0.26f, 1.58f - 0.06f * e, 0f); fov = 55f; roll = s > 0.6f ? 0.8f * Mathf.Sin(s * 67f) : 0f; } else if (s < 1.62f) { roll = 0f; eye = R(0.10f, 1.70f, 2.05f); look = Vector3.Lerp(R(0.26f, 1.52f, 0f), moon.position, Ez(1.30f, 1.56f, s)); fov = 58f; } else if (s < 2.16f) { eye = home + _to * (_far * 0.36f) + _side * 1.9f + Vector3.up * 1.2f; look = Vector3.Lerp(moon.position, stars[3].position, 0.45f); fov = 62f; } else Front(Ez(2.16f, ATTACKS, s) * 0.5f, 0f, 1f - Ez(2.55f, 3.25f, s));
        }

        // Down they come, one apiece. after: seconds past when they were due (before: less than nothing).
        private void Shower(float after)
        {
            for (int i = 0; i < _many; i++) { float u = -after; Vector3 p = marks[i] + Vector3.up * (1.55f * girth) + (Vector3.up - _to * 0.28f + _side * (0.12f * (i - 1))) * (6.2f * Mathf.Max(0f, u) + 1.2f * u * u * (u > 0f ? 1f : 0f)); float s = after < 0f ? 1f : (1.3f - 0.3f * Ez(0f, 0.05f, after)) * (1f - Ez(0.04f, 0.20f, after)); big[i].gameObject.SetActive(s > 0.02f); big[i].SetPositionAndRotation(p, Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, 0f, 420f * after + 30f * i)); big[i].localScale = Vector3.one * (0.95f * girth * Mathf.Max(0.01f, s)); if (after < 0f && Mathf.Repeat(t * 21f + i * 0.31f, 1f) < 0.5f) { trails.transform.position = p + Vector3.up * 0.3f; trails.Emit(1); } }
            if (after < 0.1f && Mathf.Repeat(t * 37f, 1f) < 0.6f) { bits.transform.position = _mid + Vector3.up * 5.5f + _side * ((_wide + 1.5f) * Mathf.Sin(t * 31f)); bits.Emit(1); }
        }

        private void Front(float e, float jolt, float high) { roll = jolt * 14f; float d = Mathf.Min(4.0f + 0.9f * girth + 0.8f * _wide, Mathf.Max(3f, _far - 3.0f)); eye = _mid - _to * (d - 0.3f * e) + _side * (1.1f - 0.4f * e) + Vector3.up * (1.0f + 0.35f * girth + jolt); look = _mid + Vector3.up * (1.05f * girth + 2.6f * high); fov = Mathf.Clamp(2f * Mathf.Rad2Deg * Mathf.Atan((_wide + 1.6f) / d) * 0.66f, 60f, 80f); }

        private void Lands(float s)
        {
            if (_n < 14) _n = 14; Stall(0.74f - 0.34f * Ez(0f, 0.08f, s)); Grocer("Hide", 1f); Weigh(0f, 0f, 1f + 0.05f * Mathf.Sin(s * 9f) * Mathf.Exp(-s)); for (int i = 0; i < STARS; i++) Star(i, 0f); Shower(s);
            if (Cue(14, true)) { Go(smash, _mid + Vector3.up, 1f); for (int i = 0; i < _many; i++) { Vector3 p = marks[i] + Vector3.up * (1.5f * girth); glints.transform.position = p; glints.Emit(22); rings.transform.position = p; rings.Emit(2); dust.transform.position = marks[i] + Vector3.up * 0.25f; dust.Emit(4); } }
            // ...and the moon, a little after.
            float d = 0.52f, u = Mathf.Clamp01(s / d), a = s - d; Vector3 g = _mid + _to * 1.75f; if (Cue(15, a > 0f)) { Go(thunk, g, 1f); dust.transform.position = g + Vector3.up * 0.2f; dust.Emit(10); rings.transform.position = g + Vector3.up * 0.3f; rings.Emit(1); } if (Cue(16, a > 0.30f)) Go(rock, g, 1f);
            float sway = a > 0f ? 17f * Mathf.Exp(-1.8f * a) * Mathf.Cos(a * 9.5f) : 0f; moon.gameObject.SetActive(true); moon.SetPositionAndRotation(g + Vector3.up * (0.82f + 8f * (1f - u * u)) + _side * (0.010f * sway), Quaternion.LookRotation(_to) * Quaternion.Euler(0f, 0f, 90f + sway + 200f * (1f - u))); moon.localScale = Vector3.one * 1.5f;
            Front(0.5f + 0.5f * Ez(0f, LANDS, s), 0.13f * Mathf.Exp(-5f * s) * Mathf.Sin(s * 58f) + (a > 0f ? 0.07f * Mathf.Exp(-6f * a) * Mathf.Sin(a * 58f) : 0f), 0f);
        }

        private void Bills(float s)
        {
            roll = 0f; if (_n < 17) _n = 17; Stall(0.40f); Weigh(0f, 0f, 1f); moon.localScale = Vector3.one * (1.5f * Mathf.Max(0.01f, 1f - Ez(0.1f, 0.5f, s))); if (s > 0.55f) moon.gameObject.SetActive(false); for (int i = 0; i < MOST; i++) big[i].gameObject.SetActive(false);
            if (Cue(17, s > 0.22f)) Go(crank, R(-0.3f, 1.2f, 0.2f), 1f);
            if (Cue(18, s > 0.92f)) { Go(till, R(-0.58f, 1.2f, 0.2f), 1f); glints.transform.position = R(-0.58f, 1.35f, 0.3f); glints.Emit(4); }
            if (Cue(19, s > 1.26f)) Say(lick, 1f);
            if (Cue(20, s > 1.36f)) Go(print, R(-0.58f, 1.1f, 0.3f), 1f);
            if (Cue(21, s > 2.98f)) Say(ta, 1f);
            if (s < 1.0f) Grocer("Till", s / 0.95f); else Grocer("Bill", (s - 1.0f) / 2.5f);
            // The roll goes ahead; there's paper as far as it's got.
            float done = Mathf.Clamp01((s - 1.36f) / 1.70f) * LENGTHS; bill.gameObject.SetActive(done > 0.01f && Off() > 0.35f); if (done > 0.01f) { for (int i = 0; i < LENGTHS; i++) { float u = Mathf.Clamp01(done - i); lengths[i].localPosition = _ends[i]; lengths[i].localScale = u >= 1f ? Vector3.one : new Vector3(u > 0.02f ? 1f : 0.001f, Mathf.Max(0.001f, u), Mathf.Max(0.001f, u)); } int k = Mathf.Min(LENGTHS - 1, Mathf.FloorToInt(done)); Vector3 a = _ends[k], b = k < LENGTHS - 1 ? _ends[k + 1] : _ends[k] + new Vector3(0f, 0.01f, 0.5f); float left = 1f - 0.55f * done / LENGTHS; paper.localPosition = Vector3.Lerp(a, b, done - k) + new Vector3(0f, 0.062f * left, k >= 3 && k < 5 ? 0.062f * left : 0f); paper.localScale = new Vector3(1f, left, left); paper.localRotation = Quaternion.Euler(done * 520f, 0f, 0f); }
            if (s < 1.30f) { float e = Ez(0f, 1.3f, s); eye = R(0.10f, 1.72f, 2.25f - 0.1f * e); look = R(-0.12f, 1.38f, 0f); fov = 52f; } else { float e = Ez(1.3f, 3.0f, s); eye = R(0.30f - 0.10f * e, 1.62f - 0.25f * e, 2.55f + 1.85f * e); look = R(-0.22f, 1.15f - 0.18f * e, 0.4f + 0.6f * e); fov = 56f; }
        }

        // A minion's: a star each, loose.
        private void Quick()
        {
            float after = t - tHit; if (Cue(0, true)) Go(fall, _mid + Vector3.up * 3f, 0.4f); Shower(after); for (int i = 0; i < _many; i++) big[i].localScale *= 0.55f;
            if (Cue(1, after >= 0f)) { Go(smash, _mid, 0.4f); for (int i = 0; i < _many; i++) { glints.transform.position = marks[i] + Vector3.up * (1.5f * girth); glints.Emit(6); rings.transform.position = glints.transform.position; rings.Emit(1); } }
        }
    }
}
