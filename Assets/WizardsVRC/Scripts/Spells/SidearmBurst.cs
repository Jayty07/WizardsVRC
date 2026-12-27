using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Sidearm Burst: the fastest there is (Tools/blender/spells/sidearm_burst.py, Editor/Spells/SidearmBurstBuilder.cs).
    ///   arrival   an alley, a neon sign, something blowing by. There's somebody in one of the bins; he's wearing the lid
    ///   display   eyes. Hand. He draws: it's a banana. He draws the other: it's a duck. Well... he's still got these
    ///   attack    (tsk, tsk) pew; pew; pew
    ///   result    three, all in the same place
    ///   exit      he blows the smoke off them, and puts them away; and steps back, onto the banana. The lid's the last to settle
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SidearmBurst : UdonSharpBehaviour
    {
        public const int CARD = 300, BOLTS = 4;
        public const float ARRIVES = 3.4f, ATTACKS = 2.3f, LANDS = 1.5f, GOES = 4.0f, QUICK = 0.9f, FLIGHT = 0.45f, G = 0.05f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform alley, him, head, hat, handL, handR, banana, duck, tin, tumble;
        public Transform[] bolts;
        public Animator draws;
        public Renderer night;
        public ParticleSystem puffs, flash, sparks, smoke, rings, dots;
        public AudioSource fx, voice;
        public AudioClip neon, wind, rattle, pop, lands, whistle, tense, swish, huh, quack, mm, tsk, hit, bang, phoo, twirl, slip, bin, spin;
        public AudioClip[] pews;

        private Vector3 _x, _to, _side, _spot, _bin, _aim;
        private float _far;
        private int _n;
        private Material _dim;
        private float[] _shot = new float[] { 0.55f, 1.15f, 1.85f };

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, float v) { if (c == null) return; voice.transform.position = head.position; voice.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _spot = R(0f, G, 0.35f); _bin = R(0.95f, G + 0.05f, -0.55f); _aim = marks[0] - _to * (0.30f * girth) + Vector3.up * (1.15f * girth);
            if (_dim == null) _dim = night.material;
            _n = 0; roll = 0f; draws.speed = 0f; alley.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); night.transform.position = home; alley.gameObject.SetActive(!small); night.gameObject.SetActive(!small); him.gameObject.SetActive(false); banana.gameObject.SetActive(false); duck.gameObject.SetActive(false); tin.gameObject.SetActive(false); tumble.gameObject.SetActive(false); for (int i = 0; i < BOLTS; i++) bolts[i].gameObject.SetActive(false); world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        private void Alley() { float off = Off(); alley.localScale = Vector3.one * Mathf.Max(0.01f, Up(t / 0.75f) * off); float flick = t > 0.5f && t < 0.62f ? 0.6f : t > 0.68f && t < 0.75f ? 0.7f : 1f; _dim.SetColor("_Color", new Color(0.05f, 0.04f, 0.15f, 0.50f * Ez(0.1f, 0.8f, t) * off * flick)); }
        private void Him(string c, float k, Vector3 at, Vector3 face, float s) { him.gameObject.SetActive(s > 0.02f); him.SetPositionAndRotation(at, Quaternion.LookRotation(face)); him.localScale = Vector3.one * Mathf.Max(0.01f, s); draws.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private Vector3 Tip(bool left) { Transform h = left ? handL : handR; return h.position + h.forward * 0.13f + h.up * 0.015f; }
        private void Hold(Transform what, Transform hand, Quaternion turn) { what.gameObject.SetActive(true); what.SetPositionAndRotation(hand.position + hand.up * 0.035f + hand.forward * 0.02f, hand.rotation * turn); what.localScale = Vector3.one; }

        public void Play()
        {
            if (small) { Quick(); return; }
            Alley();
            if (t < tShow) Arrives();
            else if (t < tHold) Draws(t - tShow);
            else if (t < tGo) { Him("Cocked", ((t - tHold) / 0.8f) % 1f, _spot, _to, 1f); Rest(9f); Hands(1f); }
            else if (t < tHit) Shoots(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Hands(float e) { eye = R(-0.05f, 1.16f, 2.12f - 0.22f * e); look = R(0f, 0.98f, 0.35f); fov = 44f; }

        // Where the banana and the duck have got to, s after he drew the one.
        private void Rest(float s)
        {
            float b = s - 0.94f, d = s - 1.92f; Vector3 over = R(0.36f, 1.05f, 0.18f), lies = R(0.26f, G + 0.10f, -0.06f);
            if (b > 0f) { float u = Mathf.Clamp01(b / 0.55f), v = Mathf.Clamp01((b - 0.55f) / 0.25f); banana.gameObject.SetActive(true); banana.localScale = Vector3.one * Mathf.Max(0.01f, Off()); banana.SetPositionAndRotation(Vector3.Lerp(over, lies, u) + Vector3.up * (0.55f * 4f * u * (1f - u) + 0.05f * Mathf.Sin(v * Mathf.PI)), Quaternion.LookRotation(ahead) * Quaternion.Euler(-620f * (1f - u), 40f * u, 90f * u)); }
            if (d > 0f) { float u = Mathf.Clamp01(d / 0.60f), v = Mathf.Clamp01((d - 0.60f) / 0.3f); duck.gameObject.SetActive(true); duck.localScale = Vector3.one * Mathf.Max(0.01f, Off()); duck.SetPositionAndRotation(Vector3.Lerp(R(-0.36f, 1.0f, 0.18f), R(-0.62f, G + 0.44f, -0.86f), u) + Vector3.up * (0.75f * 4f * u * (1f - u) + 0.08f * Mathf.Sin(v * Mathf.PI)), Quaternion.LookRotation(ahead + _x * 0.3f) * Quaternion.Euler(-720f * (1f - u), 0f, 0f)); }
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.48f)) Go(neon, R(0.5f, 2.1f, -1.3f), 1f);
            if (Cue(1, t > 0.72f)) Go(wind, R(-1f, 0.6f, 1f), 1f);
            if (Cue(2, t > 1.20f)) Go(rattle, _bin + Vector3.up * 0.6f, 1f);
            if (Cue(3, t > 1.72f)) { Go(pop, _bin + Vector3.up * 0.7f, 1f); puffs.transform.position = _bin + Vector3.up * 0.65f; puffs.Emit(4); }
            if (Cue(4, t > 2.95f)) { Go(lands, _spot, 1f); for (int i = 0; i < 6; i++) { puffs.transform.position = _spot + Quaternion.Euler(0f, 60f * i, 0f) * Vector3.forward * 0.22f + Vector3.up * 0.05f; puffs.Emit(1); } }
            if (Cue(5, t > 3.05f)) Go(whistle, R(0f, 2f, -1f), 1f);
            float w = (t - 0.85f) / 2.3f; tumble.gameObject.SetActive(w > 0f && w < 1f); if (w > 0f && w < 1f) { tumble.SetPositionAndRotation(R(-2.6f + 5.2f * w, G + 0.18f + 0.20f * Mathf.Abs(Mathf.Sin(w * 14f)), 1.05f + 0.15f * Mathf.Sin(w * 5f)), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, -1500f * w)); tumble.localScale = Vector3.one * Ez(0f, 0.06f, w) * (1f - Ez(0.94f, 1f, w)); }
            if (t < 2.32f) Him("Pop", (t - 1.10f) / 1.2f, _bin, ahead - _x * 0.25f, t > 0.9f ? 1f : 0f); else if (t < 3.02f) { float k = (t - 2.32f) / 0.7f; Him("Out", k, Vector3.Lerp(_bin, _spot, Ez(0.2f, 0.86f, k)), Vector3.Slerp(ahead - _x * 0.25f, _to, k), 1f); } else Him("Ready", (t - 3.02f) / 2f, _spot, _to, 1f);
            if (t < 1.06f) { float e = Ez(0f, 1.06f, t); eye = R(-1.1f + 0.2f * e, 1.55f, 5.1f - 0.4f * e); look = R(0.15f, 1.35f, -0.4f); fov = 56f; } else if (t < 2.32f) { float e = Ez(1.06f, 2.32f, t); eye = R(0.32f + 0.05f * e, 1.12f + 0.12f * e, 1.70f); look = R(0.92f, 0.82f + 0.20f * e, -0.5f); fov = 50f; } else { float e = Ez(2.32f, ARRIVES, t); eye = R(-0.95f + 0.15f * e, 0.42f, 2.75f - 0.1f * e); look = R(0.10f, 0.95f, 0.1f); fov = 58f; }
        }

        private void Draws(float s)
        {
            if (_n < 6) _n = 6; Rest(s - 1.45f);
            if (Cue(6, s > 0.02f)) Say(tense, 1f);
            if (Cue(7, s > 1.58f)) Go(swish, handR.position, 1f);
            if (Cue(8, s > 1.98f)) Say(huh, 1f);
            if (Cue(9, s > 2.62f)) Go(swish, handL.position, 1f);
            if (Cue(10, s > 2.78f)) Go(quack, handL.position, 1f);
            if (Cue(11, s > 3.42f)) Say(mm, 1f);
            if (Cue(12, s > 4.62f)) { Go(tsk, handR.position, 1f); dots.transform.position = Tip(false); dots.Emit(4); dots.transform.position = Tip(true); dots.Emit(4); }
            if (s < 1.45f) Him("Ready", Mathf.Repeat((s + 0.38f) / 2f, 1f), _spot, _to, 1f); else if (s < 2.35f) { float k = (s - 1.45f) / 0.9f; Him("Draw", k, _spot, _to, 1f); if (k > 0.13f) Hold(banana, handR, Quaternion.Euler(90f, 0f, 0f)); } else if (s < 3.25f) { float k = (s - 2.35f) / 0.9f; Him("Other", k, _spot, _to, 1f); if (k < 0.045f) Hold(banana, handR, Quaternion.Euler(90f, 0f, 0f)); if (k > 0.24f) Hold(duck, handL, Quaternion.Euler(0f, 0f, 0f)); } else if (s < 4.25f) { float k = s - 3.25f; Him("Shrug", k, _spot, _to, 1f); if (k < 0.12f) Hold(duck, handL, Quaternion.Euler(0f, 0f, 0f)); } else Him("Guns", (s - 4.25f) / 0.75f, _spot, _to, 1f);
            if (s < 0.75f) { eye = R(0.03f, 1.19f, 1.55f - 0.10f * s); look = R(0f, 1.18f, 0.3f); fov = 24f; } else if (s < 1.45f) { eye = R(0.92f, 0.66f, 1.12f); look = R(0.30f, 0.56f, 0.40f); fov = 34f; } else if (s < 3.25f) { float e = Ez(1.45f, 3.25f, s); eye = R(0.12f - 0.24f * e, 1.18f, 2.20f); look = R(0f, 0.92f, 0.35f); fov = 45f; } else Hands(Ez(3.25f, 5f, s));
        }

        // One on its way: from where his finger was to where they are. after: seconds since it left.
        private void Bolt(int i, Vector3 from, float after, Vector3 off) { bool on = after >= 0f && after < FLIGHT; bolts[i].gameObject.SetActive(on); if (!on) return; float u = after / FLIGHT; Vector3 to = _aim + off; bolts[i].SetPositionAndRotation(Vector3.Lerp(from, to, u), Quaternion.LookRotation(to - from) * Quaternion.Euler(0f, 0f, 900f * u)); float g = 0.35f + 0.65f * Mathf.Clamp01(u * 2.5f); bolts[i].localScale = new Vector3(1.3f, 1.3f, 1.8f) * g; if (Mathf.Repeat(t * 37f, 1f) < 0.6f) { dots.transform.position = bolts[i].position; dots.Emit(1); } }
        private Vector3 Muzzle(bool left) { return _spot + Vector3.up * 0.95f + _to * 0.52f + _side * (left ? -0.21f : 0.21f); }

        private void Shoots(float s)
        {
            if (_n < 13) _n = 13; Rest(9f); int j = s < 0.51f ? -1 : s < 1.11f ? 0 : s < 1.81f ? 1 : 2; float k = j < 0 ? 0f : (s - _shot[j] + 0.042f) / 0.42f; if (j < 0 || k >= 1f) Him("Cocked", Mathf.Repeat(s / 0.8f, 1f), _spot, _to, 1f); else Him("Pew", k, _spot, _to, 1f);
            for (int i = 0; i < 3; i++) if (Cue(13 + i * 2, s > _shot[i])) { Go(pews[i], Muzzle(false), 1f); if (i != 1) { flash.transform.position = Muzzle(false); flash.Emit(2); smoke.transform.position = Muzzle(false); smoke.Emit(1); } if (i != 0) { flash.transform.position = Muzzle(true); flash.Emit(2); smoke.transform.position = Muzzle(true); smoke.Emit(1); } } else if (Cue(14 + i * 2, i < 2 && s > _shot[i] + FLIGHT)) { Struck(i); }
            Vector3 u = Vector3.up * (0.22f * girth); Bolt(0, Muzzle(false), s - _shot[0], _side * (0.16f * girth)); Bolt(1, Muzzle(true), s - _shot[1], u - _side * (0.14f * girth)); Bolt(2, Muzzle(false), s - _shot[2], Vector3.zero); Bolt(3, Muzzle(true), s - _shot[2], Vector3.zero);
            if (s < 0.80f) { float e = Ez(0f, 0.8f, s); eye = _spot - _to * (0.85f - 0.1f * e) - _side * 0.52f + Vector3.up * 1.42f; look = marks[0] + Vector3.up * (0.95f * girth); fov = 46f; } else if (s < 1.34f) { eye = _spot + _to * 1.35f - _side * 1.25f + Vector3.up * 0.92f; look = _spot + _to * 0.15f + Vector3.up * 0.92f; fov = 48f; } else Front(Ez(1.34f, ATTACKS, s) * 0.5f, s > 1.60f ? 0.05f * Mathf.Exp(-9f * (s - 1.60f)) * Mathf.Sin(s * 70f) : 0f);
        }
        private void Struck(int i) { Vector3 p = _aim + (i == 0 ? _side * (0.16f * girth) : Vector3.up * (0.22f * girth) - _side * (0.14f * girth)); Go(hit, p, 1f); sparks.transform.position = p; sparks.Emit(9); rings.transform.position = p; rings.Emit(1); flash.transform.position = p; flash.Emit(1); }

        private void Front(float e, float jolt) { roll = jolt * 14f; eye = marks[0] - _to * (3.3f + 0.9f * girth - 0.3f * e) + _side * (1.7f - 0.5f * e) + Vector3.up * (0.95f + 0.38f * girth + jolt); look = marks[0] + Vector3.up * (1.08f * girth); fov = 56f; }

        private void Lands(float s)
        {
            if (_n < 19) _n = 19; Rest(9f); Him("Pew", 0.5f + s, _spot, _to, 1f); for (int i = 0; i < BOLTS; i++) bolts[i].gameObject.SetActive(false);
            if (Cue(19, true)) { Go(bang, _aim, 1f); sparks.transform.position = _aim; sparks.Emit(34); rings.transform.position = _aim; rings.Emit(3); flash.transform.position = _aim; flash.Emit(4); dots.transform.position = _aim; dots.Emit(20); smoke.transform.position = _aim; smoke.Emit(6); }
            if (s < 0.8f && Mathf.Repeat(t * 21f, 1f) < 0.4f) { dots.transform.position = _aim + Vector3.up * (0.3f * girth * Mathf.Sin(s * 23f)); dots.Emit(1); }
            Front(0.5f + 0.5f * Ez(0f, LANDS, s), 0.12f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 64f));
        }

        private void Leaves(float s)
        {
            roll = 0f; if (_n < 20) _n = 20; duck.localScale = Vector3.one * Mathf.Max(0.01f, Off());
            if (Cue(20, s > 0.24f)) Go(phoo, handR.position, 1f);
            if (Cue(21, s > 0.56f)) Go(twirl, handR.position, 1f);
            if (Cue(22, s > 1.32f)) { Go(slip, _spot + Vector3.up, 1f); }
            if (Cue(23, s > 2.14f)) { Go(bin, _bin + Vector3.up * 0.5f, 1f); puffs.transform.position = _bin + Vector3.up * 0.7f; puffs.Emit(7); }
            if (Cue(24, s > 2.62f)) Go(spin, _bin + Vector3.up * 0.7f, 1f);
            if (s > 0.22f && s < 0.55f && Mathf.Repeat(t * 17f, 1f) < 0.4f) { smoke.transform.position = Vector3.Lerp(Tip(false), Tip(true), 0.5f); smoke.Emit(1); }
            float f = s - 1.32f; if (f < 0f) { Him("Blow", s / 1.2f, _spot, _to, 1f); Rest(9f); }
            else
            {
                float k = f / 0.82f; Vector3 to = _bin; if (s < 2.14f) Him("Slip", k, Vector3.Lerp(_spot, to, Ez(0.05f, 1f, k)), Vector3.Slerp(_to, ahead + _x * 0.4f, k), 1f); else { float d = Mathf.Clamp01((s - 2.14f) / 0.30f); Him("Slip", 1f, to - Vector3.up * (0.95f * d), ahead + _x * 0.4f, d < 0.98f ? 1f : 0f); }
                bool off_ = k > 0.42f; hat.localScale = Vector3.one * (off_ ? 0.001f : 1f); tin.gameObject.SetActive(off_ && Off() > 0.05f);
                if (off_) { float g = (s - 1.664f) / 0.956f; Vector3 rim = R(0.95f, G + 0.668f, -0.55f); if (g < 1f) tin.SetPositionAndRotation(Vector3.Lerp(_spot + Vector3.up * 1.62f, rim, g) + Vector3.up * (1.25f * 4f * g * (1f - g)), Quaternion.Euler(640f * g + 0f, 200f * g, 80f * Mathf.Sin(g * 6.28f))); else { float w = s - 2.62f, tilt = 17f * Mathf.Exp(-1.9f * w), a = 7f * w + 9f * w * w * 1.3f; tin.SetPositionAndRotation(rim + Vector3.up * (0.33f * Mathf.Sin(tilt * Mathf.Deg2Rad)), Quaternion.AngleAxis(a * Mathf.Rad2Deg, Vector3.up) * Quaternion.Euler(tilt, 0f, 0f) * Quaternion.AngleAxis(-a * Mathf.Rad2Deg * 0.9f, Vector3.up)); } tin.localScale = Vector3.one * Mathf.Max(0.01f, Off()); }
                float b = Mathf.Clamp01(f / 0.95f); banana.gameObject.SetActive(Off() > 0.05f); banana.localScale = Vector3.one * Mathf.Max(0.01f, Off()); banana.SetPositionAndRotation(Vector3.Lerp(R(0.26f, G + 0.05f, 0.30f), R(-0.55f, G + 0.10f, 1.05f), b) + Vector3.up * (1.35f * 4f * b * (1f - b)), Quaternion.LookRotation(ahead) * Quaternion.Euler(900f * (1f - b), 60f, 90f));
            }
            if (s < 1.22f) { float e = Ez(0f, 1.2f, s); eye = R(-0.12f, 1.18f, 2.05f - 0.15f * e); look = R(0f, 0.98f, 0.35f); fov = 44f; } else { float e = Ez(1.22f, GOES, s); eye = R(-0.55f + 0.35f * e, 1.30f, 3.35f - 0.75f * e); look = R(0.42f + 0.28f * e, 0.88f, -0.1f); fov = 54f; }
            if (s < 1.32f || Off() < 0.05f) hat.localScale = Vector3.one;
        }

        // A minion's: two, from the hip.
        private void Quick()
        {
            float after = t - tHit; Vector3 a = home + Vector3.up * 1.05f; if (Cue(0, true)) { Go(pews[0], a, 0.5f); flash.transform.position = a; flash.Emit(1); } if (Cue(1, t > QUICK - FLIGHT)) { Go(pews[1], a, 0.5f); flash.transform.position = a; flash.Emit(1); } Bolt(0, a, t, _side * (0.1f * girth)); Bolt(1, a, t - QUICK + FLIGHT, Vector3.zero);
            if (Cue(2, after >= 0f)) { Go(hit, _aim, 0.7f); sparks.transform.position = _aim; sparks.Emit(10); rings.transform.position = _aim; rings.Emit(1); }
        }
    }
}
