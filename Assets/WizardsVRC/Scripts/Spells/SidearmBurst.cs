using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Sidearm Burst: it runs on a firefly, and the firefly's asleep (Tools/blender/spells/sidearm_burst.py, Editor/Spells/SidearmBurstBuilder.cs).
    ///   arrival   a wide stance, a hand over the hip. From behind their back, a pistol; twice round the finger with it
    ///   display   click. Click? It runs on a firefly, and he's asleep, in his cap. Tink, tink, on the glass. He's up; he's not pleased; he's very bright
    ///   attack    pew; pew; and one that takes their arm up with it
    ///   result    three, all in the same place
    ///   exit      they blow the smoke off it, and he coughs; his cap's back on. Round the finger again, and away with it: at the second try
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SidearmBurst : UdonSharpBehaviour
    {
        public const int CARD = 300, BOLTS = 3, COILS = 4;
        public const float ARRIVES = 2.6f, ATTACKS = 1.6f, LANDS = 1.5f, GOES = 3.4f, QUICK = 0.9f, FLIGHT = 0.30f, REST = ATTACKS + LANDS + GOES;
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
        public Transform gun, trigger, hammer, fly, wingL, wingR, dim, lamp, awake, asleep, cap;
        public Transform[] hots, bolts;
        public ParticleSystem zzz, wake, flash, sparks, smoke, rings, dots, cough;
        public AudioSource fx, voice, hum;
        public AudioClip wind, swish, twirl, click, snore, tink, eep, grumble, charge, drone, hit, bang, phoo, ahem, miss, tuck;
        public AudioClip[] pews;

        private Vector3 _x, _to, _side, _aim, _nest, _brim;
        private int _n;

        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, float v) { if (c == null) return; voice.transform.position = fly.position; voice.PlayOneShot(c, v); }

        public void Ready() { }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _to = marks[0] - home; _to.y = 0f; _to /= Mathf.Max(0.01f, _to.magnitude); _side = Vector3.Cross(Vector3.up, _to); _aim = marks[0] - _to * (0.30f * girth) + Vector3.up * (1.12f * girth);
            if (_nest == Vector3.zero) { _nest = fly.localPosition; _brim = cap.localPosition; }
            _n = 0; roll = 0f; hum.Stop(); gun.gameObject.SetActive(false); for (int i = 0; i < BOLTS; i++) bolts[i].gameObject.SetActive(false); world.SetActive(true);
        }

        public void Shut() { hum.Stop(); world.SetActive(false); }

        // The pistol, in their hand: big, how much of it there is; round, how far round the finger it's gone.
        private void Gun(float big, float round)
        {
            gun.gameObject.SetActive(big > 0.02f); me.Put(gun, SpellActor.RIGHT, big); if (Mathf.Abs(round) < 0.1f) return;
            Vector3 pin = gun.TransformPoint(0f, 0.012f, 0.05f); gun.rotation = gun.rotation * Quaternion.Euler(round, 0f, 0f); gun.position += pin - gun.TransformPoint(0f, 0.012f, 0.05f);
        }

        private Vector3 Muzzle() { return gun.TransformPoint(0f, 0.086f, 0.38f); }
        private void On(Transform a, bool on) { a.localScale = Vector3.one * (on ? 1f : 0.001f); }

        // Him: up is 1 if he's awake; lit, how bright; turned, how far he's turned to whoever's looking; jump, off his feet.
        private void Him(bool up, float lit, float turned, float jump, bool capped)
        {
            On(awake, up); On(asleep, !up); On(cap, capped); On(dim, lit < 0.05f); lamp.localScale = Vector3.one * (lit < 0.05f ? 0.001f : (0.9f + 0.35f * lit) * (1f + 0.08f * lit * Mathf.Sin(t * 47f)));
            float beat = up ? 42f * Mathf.Sin(t * (lit > 0.5f ? 90f : 60f)) * Mathf.Clamp01(jump * 4f + (lit > 0.5f ? 0.5f : 0f)) : 0f; wingL.localRotation = Quaternion.Euler(0f, 0f, -beat); wingR.localRotation = Quaternion.Euler(0f, 0f, beat);
            fly.localPosition = _nest + Vector3.up * (jump * 0.018f + (up ? 0f : 0.0022f * Mathf.Sin(t * 2.6f))); Vector3 d = eye - fly.position; Quaternion face = gun.rotation; if (turned > 0.01f && d.sqrMagnitude > 0.0001f) face = Quaternion.Slerp(face, Quaternion.LookRotation(d, gun.up), turned); fly.rotation = face * Quaternion.Euler(up ? 0f : 9f, 0f, up ? 0f : 7f);
        }

        private void Coils(float n, float wild) { for (int i = 0; i < COILS; i++) hots[i].localScale = Vector3.one * (n > i ? 1f + 0.10f * wild * Mathf.Sin(t * 50f + i * 1.7f) : 0.001f); }
        private void Pull(float k) { trigger.localRotation = Quaternion.Euler(24f * k, 0f, 0f); hammer.localRotation = Quaternion.Euler(-26f * k, 0f, 0f); }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tHold) me.Act("Draw", t / tHold); else if (t < tGo) me.Act("Aim", Mathf.Repeat((t - tHold) / 2f, 1f)); else me.Act("Fire", (t - tGo) / REST);
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Gun(1f, 0f); Him(true, 1f, 0f, 0.2f, false); Coils(4f, 1f); Hero(1f); }
            else if (t < tHit) Shoots(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.10f)) Go(wind, me.At(0.5f, 0.6f, 1.5f), 1f);
            if (Cue(1, t > 1.24f)) Go(swish, me.At(0.2f, 1f, 0f), 1f);
            if (Cue(2, t > 1.70f)) Go(twirl, me.At(0.3f, 1.3f, 0.3f), 1f);
            Gun(Ez(1.25f, 1.33f, t), t > 1.72f && t < 2.44f ? 720f * Ez(1.72f, 2.44f, t) : 0f); Him(false, 0f, 0f, 0f, true); Coils(0f, 0f); Pull(0f);
            if (t < 1.20f) { float e = Ez(0f, 1.2f, t); eye = me.At(0.66f - 0.05f * e, 0.80f, -0.86f + 0.08f * e); look = me.At(0.20f, 0.96f, 1.6f); fov = 56f; } else { float e = Ez(1.20f, 2.6f, t); eye = me.At(0.52f - 0.10f * e, 1.20f + 0.10f * e, 2.45f - 0.35f * e); look = me.At(0.06f, 1.20f, 0.1f); fov = 46f; }
        }

        private void Shows(float s)
        {
            if (_n < 3) _n = 3;
            if (Cue(3, s > 0.44f)) Go(click, gun.position, 1f);
            if (Cue(4, s > 0.86f)) Go(click, gun.position, 1f);
            if (Cue(5, s > 1.30f)) Say(snore, 1f);
            if (Cue(6, s > 2.18f)) Go(tink, fly.position, 1f);
            if (Cue(7, s > 2.51f)) Go(tink, fly.position, 1f);
            if (Cue(8, s > 2.92f)) { Say(eep, 1f); wake.transform.position = fly.position; wake.Emit(9); }
            if (Cue(9, s > 3.32f)) Say(grumble, 1f);
            if (Cue(10, s > 3.70f)) { Go(charge, gun.position, 1f); hum.clip = drone; hum.transform.position = gun.position; hum.Play(); }
            float jerk = Mathf.Max(0f, 1f - Mathf.Abs(s - 0.46f) / 0.07f) + Mathf.Max(0f, 1f - Mathf.Abs(s - 0.88f) / 0.07f); Pull(jerk); Gun(1f, 0f); bool up = s > 2.92f; float jump = up ? Mathf.Exp(-3.2f * (s - 2.92f)) * Mathf.Abs(Mathf.Cos((s - 2.92f) * 9f)) : 0f, lit = up ? Mathf.Clamp01(1.4f * Mathf.Exp(-5f * (s - 2.92f)) + 0.35f + 0.65f * Ez(3.7f, 4.3f, s)) : 0f;
            if (!up && s > 1.1f && Mathf.Repeat(t * 1.15f, 1f) < Time.deltaTime * 1.15f) { zzz.transform.position = fly.position + Vector3.up * (0.07f * me.size); zzz.Emit(1); }
            Coils((s - 3.72f) / 0.15f, 1f); if (s > 3.8f && Mathf.Repeat(t * 23f, 1f) < 0.4f) { dots.transform.position = gun.TransformPoint(0f, 0.086f, 0.15f + 0.1f * Mathf.Repeat(t * 7f, 1f)); dots.Emit(1); }
            if (s < 1.02f) { float e = Ez(0f, 1.02f, s); eye = me.At(-0.34f, 1.43f, 1.62f - 0.12f * e); look = me.At(0.08f, 1.42f, 0.1f); fov = 42f; }
            else if (s < 3.70f) { float e = Ez(1.02f, 3.70f, s), shake = up ? 0.012f * Mathf.Exp(-6f * (s - 2.92f)) * Mathf.Sin(s * 70f) : 0f; eye = me.At(0.02f - 0.05f * e, 1.58f + shake, 0.98f - 0.10f * e); look = Vector3.Lerp(fly.position, me.At(0.03f, 1.56f, 0.12f), 0.28f); fov = 25f - 2f * e; }
            else Hero(Ez(3.70f, 5f, s));
            Him(up, lit, 0.82f * Ez(0.95f, 1.1f, s) * (1f - Ez(3.55f, 3.9f, s)), jump, s < 2.92f); if (up && s < 3.5f) { float a = s - 2.92f; On(cap, true); cap.localPosition = _brim + Vector3.up * (0.75f * a - 1.6f * a * a) + Vector3.right * (0.14f * a); cap.localRotation = Quaternion.Euler(0f, 0f, -900f * a); cap.localScale = Vector3.one * Mathf.Max(0.001f, 1f - Ez(0.25f, 0.5f, a)); } else { cap.localPosition = _brim; cap.localRotation = Quaternion.identity; }
        }

        private void Hero(float e) { eye = me.At(0.98f - 0.12f * e, 1.06f + 0.06f * e, 1.72f - 0.12f * e); look = me.At(0.05f, 1.36f, 0.22f); fov = 40f; }

        private float When(int i) { return i == 0 ? 0.35f : i == 1 ? 0.80f : 1.30f; }

        // One on its way: from its mouth to where they are.
        private void Bolt(int i, float after)
        {
            bool on = after >= 0f && after < FLIGHT; bolts[i].gameObject.SetActive(on); if (!on) return; float u = after / FLIGHT; Vector3 from = me.At(0.04f, 1.46f, 0.95f), to = _aim + (i == 0 ? _side * (0.15f * girth) : i == 1 ? Vector3.up * (0.20f * girth) - _side * (0.13f * girth) : Vector3.zero);
            bolts[i].SetPositionAndRotation(Vector3.Lerp(from, to, u), Quaternion.LookRotation(to - from) * Quaternion.Euler(0f, 0f, 700f * u)); bolts[i].localScale = Vector3.one * (i == 2 ? 2.1f : 1.25f); if (Mathf.Repeat(t * 60f, 1f) < 0.7f) { dots.transform.position = bolts[i].position; dots.Emit(1); }
        }

        private void Shoots(float s)
        {
            if (_n < 11) _n = 11; Gun(1f, 0f); float since = s < When(1) ? s - When(0) : s < When(2) ? s - When(1) : s - When(2); Pull(since >= 0f && since < 0.10f ? 1f : 0f); Him(true, since >= 0f ? 1f - 0.8f * Mathf.Exp(-9f * since) : 1f, 0f, since >= 0f ? Mathf.Exp(-6f * since) : 0.2f, false); Coils(since >= 0f ? since / 0.09f : 4f, 1f);
            for (int i = 0; i < BOLTS; i++) if (Cue(11 + i, s > When(i))) { Go(pews[i], Muzzle(), 1f); flash.transform.position = Muzzle(); flash.Emit(i == 2 ? 4 : 2); smoke.transform.position = Muzzle(); smoke.Emit(i == 2 ? 5 : 1); rings.transform.position = Muzzle(); rings.Emit(1); if (i == 2) hum.Stop(); }
            for (int i = 0; i < BOLTS; i++) Bolt(i, s - When(i)); if (s - Time.deltaTime < When(0) + FLIGHT && s >= When(0) + FLIGHT) Struck(0); if (s - Time.deltaTime < When(1) + FLIGHT && s >= When(1) + FLIGHT) Struck(1);
            if (s < 0.98f) { float e = Ez(0f, 0.98f, s); eye = me.At(0.50f, 1.66f, -0.98f + 0.06f * e); look = Vector3.Lerp(me.At(0.05f, 1.42f, 0.6f), marks[0] + Vector3.up * (1.0f * girth), 0.55f); fov = 44f; } else { float e = Ez(0.98f, ATTACKS, s); eye = me.At(1.75f, 1.30f, 0.62f + 0.1f * e); look = me.At(0f, 1.38f, 0.30f); fov = 47f; roll = s > 1.3f ? 2.4f * Mathf.Exp(-7f * (s - 1.3f)) * Mathf.Sin(s * 60f) : 0f; }
        }

        private void Struck(int i) { Vector3 p = _aim + (i == 0 ? _side * (0.15f * girth) : Vector3.up * (0.20f * girth) - _side * (0.13f * girth)); Go(hit, p, 1f); sparks.transform.position = p; sparks.Emit(9); rings.transform.position = p; rings.Emit(1); }

        private void Lands(float s)
        {
            if (_n < 14) _n = 14; hum.Stop(); for (int i = 0; i < BOLTS; i++) bolts[i].gameObject.SetActive(false); Gun(1f, 0f); Pull(0f); Him(true, 0.3f, 0f, 0.1f, false); Coils(4f * (1f - Ez(0.1f, 0.9f, s)), 0f);
            if (Cue(14, true)) { Go(bang, _aim, 1f); sparks.transform.position = _aim; sparks.Emit(34); rings.transform.position = _aim; rings.Emit(3); flash.transform.position = _aim; flash.Emit(4); dots.transform.position = _aim; dots.Emit(24); smoke.transform.position = _aim; smoke.Emit(6); }
            if (s < 0.8f && Mathf.Repeat(t * 21f, 1f) < 0.4f) { dots.transform.position = _aim + Vector3.up * (0.3f * girth * Mathf.Sin(s * 23f)); dots.Emit(1); }
            float jolt = 0.12f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 64f), e2 = Ez(0f, LANDS, s); roll = jolt * 14f; eye = marks[0] - _to * (3.2f + 0.9f * girth - 0.3f * e2) + _side * (1.6f - 0.4f * e2) + Vector3.up * (0.95f + 0.38f * girth + jolt); look = marks[0] + Vector3.up * (1.05f * girth); fov = 56f;
        }

        private void Leaves(float s)
        {
            roll = 0f; if (_n < 15) _n = 15; float c = s + ATTACKS + LANDS;
            if (Cue(15, c > 3.64f)) { Go(phoo, Muzzle(), 1f); smoke.transform.position = Muzzle(); smoke.Emit(6); }
            if (Cue(16, c > 4.38f)) { Say(ahem, 1f); cough.transform.position = fly.position + Vector3.up * (0.06f * me.size); cough.Emit(2); }
            if (Cue(17, c > 4.60f)) { cough.transform.position = fly.position + Vector3.up * (0.06f * me.size); cough.Emit(2); }
            if (Cue(18, c > 5.10f)) Go(twirl, gun.position, 1f);
            if (Cue(19, c > 5.86f)) Go(miss, gun.position, 1f);
            if (Cue(20, c > 6.27f)) Go(tuck, me.At(0.18f, 0.95f, -0.1f), 1f);
            if (c > 3.2f && c < 3.64f && Mathf.Repeat(t * 9f, 1f) < 0.35f) { smoke.transform.position = Muzzle(); smoke.Emit(1); }
            Gun(1f - Ez(6.23f, 6.31f, c), c > 5.12f && c < 5.60f ? 360f * Ez(5.12f, 5.60f, c) : 0f); Pull(0f); Coils(0f, 0f); bool up = c < 4.92f; float hack = Mathf.Max(0f, 1f - Mathf.Abs(c - 4.42f) / 0.10f) + Mathf.Max(0f, 1f - Mathf.Abs(c - 4.64f) / 0.10f);
            Vector3 at = c < 4.24f ? me.At(0.62f, 1.46f, 1.32f) : c < 5.06f ? me.At(0.02f, 1.58f, 0.95f) : me.At(0.55f - 0.08f * Ez(5.06f, 6.5f, c), 1.16f, 2.55f - 0.15f * Ez(5.06f, 6.5f, c)); eye = at; look = c < 4.24f ? me.At(0.02f, 1.52f, 0.12f) : c < 5.06f ? Vector3.Lerp(fly.position, me.At(0.03f, 1.56f, 0.12f), 0.28f) : me.At(0.04f, 1.05f, 0f); fov = c < 4.24f ? 36f : c < 5.06f ? 24f : 47f;
            Him(up, up ? 0.3f * (1f - Ez(4.70f, 4.9f, c)) : 0f, 0.82f * Ez(4.1f, 4.24f, c), 0.6f * hack, c > 4.78f); cap.localPosition = _brim + Vector3.up * (0.05f * (1f - Ez(4.78f, 4.88f, c))); cap.localRotation = Quaternion.identity;
        }

        // A minion's: just the light.
        private void Quick()
        {
            float after = t - tHit; Vector3 m = home + Vector3.up * 1.05f; if (Cue(0, true)) Go(pews[0], m, 0.35f); float u = Mathf.Clamp01(t / Mathf.Max(0.1f, tHit)); bolts[0].gameObject.SetActive(after < 0f); bolts[0].SetPositionAndRotation(Vector3.Lerp(m, _aim, u), Quaternion.LookRotation(_aim - m)); bolts[0].localScale = Vector3.one * 0.8f;
            if (Cue(1, after >= 0f)) { Go(hit, _aim, 0.4f); sparks.transform.position = _aim; sparks.Emit(8); rings.transform.position = _aim; rings.Emit(1); }
        }
    }
}
