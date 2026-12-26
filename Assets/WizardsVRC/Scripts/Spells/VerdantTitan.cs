using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Verdant Titan: a hill, and a banana for scale (Tools/blender/spells/verdant_titan.py, Editor/Spells/VerdantTitanBuilder.cs).
    ///   arrival   a hill with old stones on it; a mole with a camera; she stands a banana up beside it, so people can tell how big it is
    ///   display   the flash wakes it. It's a sloth. It stands up, a hill and all, and picks up the banana between two claws
    ///   attack    much better. It reaches over its shoulder for the top of itself, and throws it
    ///   result    the ground stands on end, and what was under it gets hold of everybody
    ///   exit      it lies down again, and it's a hill. She's got another banana
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class VerdantTitan : UdonSharpBehaviour
    {
        public const int CARD = 147;
        public const float ARRIVES = 3.8f, ATTACKS = 3.0f, LANDS = 2.4f, GOES = 3.8f, QUICK = 1f, LETS = 1.56f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform meadow, rod, titan, head, jaw, handL, handR, knoll, mole, helmet, tripod, banana, peel, boulder, shade, quake;
        public Transform[] clods, grasps, roots;
        public Animator wakes, surveys;
        public ParticleSystem soil, dust, leaves, flash, crumbs, petals, zeds;
        public AudioSource fx, air;
        public AudioClip birds, snap, peek, rise, yawn, hm, mmm, munch, squeak, flop, grab, heave, fly, crash, rooted, settle, snore;

        private Vector3 _x, _to, _mid, _from, _mouth;
        private Quaternion _turned;
        private int _n;
        private bool _let;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _mid = Vector3.zero; int n = Mathf.Max(1, Mathf.Min(4, count)); for (int i = 0; i < n; i++) _mid += marks[i] / n;
            _to = _mid - home; _to.y = 0f; _to = _to.magnitude > 0.5f ? _to.normalized : ahead;
            _n = 0; roll = 0f; _let = false;
            meadow.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); meadow.gameObject.SetActive(!small);
            titan.gameObject.SetActive(!small); mole.gameObject.SetActive(!small); tripod.gameObject.SetActive(!small); banana.gameObject.SetActive(!small);
            peel.gameObject.SetActive(false); boulder.gameObject.SetActive(false); shade.gameObject.SetActive(false); quake.gameObject.SetActive(false);
            for (int i = 0; i < 4; i++) grasps[i].gameObject.SetActive(false);
            knoll.localScale = Vector3.one; wakes.speed = 0f; surveys.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t); }
        private void Titan(string clip, float k, Vector3 facing) { titan.SetPositionAndRotation(R(0f, 0.02f, -0.10f), Quaternion.LookRotation(facing)); titan.localScale = Vector3.one * Mathf.Max(0.01f, Off()); wakes.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Mole(string clip, float k, float x, float z, Vector3 facing, float up) { mole.SetPositionAndRotation(R(x, 0.055f + up, z), Quaternion.LookRotation(facing)); mole.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.5f) / 0.4f) * Off()); surveys.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Fruit(Vector3 at, Quaternion turn, float s) { banana.gameObject.SetActive(s > 0.02f); banana.SetPositionAndRotation(at, turn); banana.localScale = Vector3.one * Mathf.Max(0.02f, s); }
        private void Stood(float s) { Fruit(R(0.86f, 0.045f, 1.24f), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, 3f * Mathf.Sin(t * 30f) * Mathf.Exp(-4f * Mathf.Repeat(t, 9f))), s); }
        private void Hat() { peel.gameObject.SetActive(true); peel.SetPositionAndRotation(helmet.TransformPoint(new Vector3(0.01f, 0.085f, -0.01f)), helmet.rotation * Quaternion.Euler(6f, 25f, 4f)); peel.localScale = Vector3.one * 0.95f * mole.localScale.x; }

        public void Play()
        {
            if (small) { Lob(); return; }
            float off = Off(); meadow.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * off); rod.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.5f) / 0.4f)), 1f);
            tripod.SetPositionAndRotation(R(-0.62f, 0.055f, 2.32f), Quaternion.LookRotation(R(0.35f, 0f, 0.6f) - R(-0.62f, 0f, 2.32f))); tripod.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.55f) / 0.4f) * off);
            if (t < tShow) Arrives();
            else if (t < tHold) Wakes(t - tShow);
            else if (t < tGo) { Titan("Wait", ((t - tHold) / 3f) % 1f, ahead); Cowers(0f); Hat(); banana.gameObject.SetActive(false); }
            else if (t < tHit) Throws(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Lies(t - tHit - LANDS);
        }

        private void Cowers(float up) { Mole("Under", Mathf.Repeat(t / 1.4f, 1f), -0.98f, 2.36f, _x * 0.5f - ahead, up); }

        private void Arrives()
        {
            if (Cue(0, true)) { air.transform.position = R(0f, 1.6f, 0f); air.PlayOneShot(birds, 1f); }
            if (Cue(1, t > 1.5f)) Go(flop, R(0.86f, 0.1f, 1.24f), 0.7f);
            if (Cue(2, t > 2.10f)) Go(snore, R(0f, 0.6f, 0.9f), 1f);
            if (Cue(3, t > 3.12f)) { Go(snap, tripod.position + Vector3.up * 0.6f, 1f); flash.transform.position = tripod.TransformPoint(new Vector3(0.115f, 0.665f, 0.06f)); flash.Emit(5); }
            if (Cue(4, t > 3.38f)) Go(peek, R(0f, 0.4f, 1.1f), 1f);
            float g = Up((t - 0.08f) / 0.75f);
            if (t < 3.3f) Titan("Sleep", Mathf.Repeat(t / 3.6f, 1f), ahead); else Titan("Peek", (t - 3.3f) / 2f, ahead);
            titan.localScale = new Vector3(Mathf.Clamp01(t * 3f), Mathf.Max(0.01f, g), Mathf.Clamp01(t * 3f)); if (t < 0.7f && Mathf.Repeat(t * 20f, 1f) < 0.5f) { soil.transform.position = R(1.3f * Mathf.Sin(t * 40f), 0.1f, 1.3f * Mathf.Cos(t * 40f)); soil.Emit(2); }
            if (t > 1.9f && t < 3.0f && Mathf.Repeat(t * 1.6f, 1f) < 0.05f) { zeds.transform.position = R(0f, 0.9f, 1.2f); zeds.Emit(1); }
            if (t < 1.88f) { Mole("Place", (t - 0.98f) / 1.0f, 0.62f, 1.62f, _x * 0.55f - ahead, 0f); if (t > 1.42f) Stood(1f); else banana.gameObject.SetActive(false); }
            else { if (t < 2.86f) Mole("Peer", Mathf.Repeat((t - 1.72f) / 2f, 1f), -0.80f, 2.62f, _x * 0.55f - ahead, 0f); else Mole("Snap", (t - 2.86f) / 0.8f, -0.98f, 2.36f, _x * 0.55f - ahead, 0f); Stood(1f); }
            if (t < 0.95f) { float e = Ez(0f, 0.95f, t); eye = R(0.7f - 0.3f * e, 1.9f - 0.3f * e, 4.8f); look = R(0f, 1.05f, 0f); fov = 62f; }
            else if (t < 1.88f) { eye = R(1.75f, 0.72f, 2.65f); look = R(0.72f, 0.30f, 1.35f); fov = 40f; }
            else if (t < 3.32f) { float e = Ez(1.88f, 3.32f, t); eye = R(-1.72f + 0.1f * e, 0.95f, 3.55f); look = R(0.05f, 0.72f, 1.0f); fov = 58f; }
            else { float e = Ez(3.32f, ARRIVES, t); eye = R(0.25f, 0.62f, 3.1f - 0.2f * e); look = R(0f, 0.48f, 0.9f); fov = 52f; }
        }

        private void Wakes(float s)
        {
            if (_n < 5) _n = 5;
            if (Cue(5, s > 0.45f)) Go(hm, R(0f, 0.5f, 1.2f), 1f);
            if (Cue(6, s > 0.70f)) Go(squeak, mole.position + Vector3.up * 0.4f, 1f);
            if (Cue(7, s > 0.92f)) { air.transform.position = R(0f, 1f, 0f); air.PlayOneShot(rise, 1f); }
            if (Cue(8, s > 1.62f)) Go(yawn, R(0f, 2.4f, 0.3f), 1f);
            if (Cue(9, s > 2.62f)) Go(hm, R(0f, 2.4f, 0.3f), 0.9f);
            if (Cue(10, s > 3.78f)) Go(munch, R(0f, 2.3f, 0.5f), 1f);
            if (Cue(11, s > 4.10f)) Go(mmm, R(0f, 2.3f, 0.5f), 1f);
            if (Cue(12, s > 4.52f)) Go(flop, helmet.position, 1f);
            if (s < 0.90f) Titan("Peek", (0.5f + s) / 2f, ahead);
            else if (s < 2.50f) { Titan("Rise", (s - 0.90f) / 1.6f, ahead); if (Mathf.Repeat(s * 24f, 1f) < 0.6f) { soil.transform.position = R(1.1f * Mathf.Sin(s * 37f), 0.9f + 0.5f * (s - 0.9f), 0.2f + 0.7f * Mathf.Cos(s * 23f)); soil.Emit(2); } if (Mathf.Repeat(s * 10f, 1f) < 0.4f) { dust.transform.position = R(1.2f * Mathf.Sin(s * 29f), 0.2f, 0.6f); dust.Emit(1); } }
            else Titan("Snack", (s - 2.5f) / 2.501f, ahead);
            if (s < 0.68f) Mole("Snap", 0.9f, -0.98f, 2.36f, _x * 0.55f - ahead, 0f); else if (s < 2.3f) Mole("Agog", (s - 0.68f) / 1.6f, -0.98f, 2.36f, _x * 0.55f - ahead, 0f); else Cowers(0f);
            // Between two claws. Quite gently.
            float k = (s - 2.5f) / 2.5f; Vector3 pinch = handR.position + handR.rotation * new Vector3(0f, -0.34f, 0.12f);
            if (k < 0.245f) Stood(1f);
            else if (k < 0.575f) { float u = Ez(0.245f, 0.29f, k); Fruit(Vector3.Lerp(R(0.86f, 0.045f, 1.24f), pinch - Vector3.up * 0.20f, u), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, 20f * u), 1f - 0.5f * Ez(0.50f, 0.575f, k)); }
            else banana.gameObject.SetActive(false);
            if (k > 0.60f)
            {
                float f = Mathf.Clamp01((k - 0.62f) / 0.185f); Vector3 a = R(0.05f, 2.15f, 0.75f), b = helmet.TransformPoint(new Vector3(0.01f, 0.085f, -0.01f));
                if (f < 1f) { peel.gameObject.SetActive(true); peel.SetPositionAndRotation(Vector3.Lerp(a, b, f) + Vector3.up * (0.7f * f * (1f - f) * 4f * 0.5f), Quaternion.Euler(300f * f, 200f * f, 0f)); peel.localScale = Vector3.one * 0.95f; } else Hat();
            }
            if (s < 0.95f) { eye = R(0.25f, 0.62f, 2.9f - 0.15f * s); look = R(0f, 0.50f, 0.9f); fov = 50f; }
            else if (s < 2.45f) { float e = Ez(0.95f, 2.45f, s); eye = R(-1.55f + 0.2f * e, 0.50f, 4.0f + 0.3f * e); look = R(-0.15f, 0.85f + 0.55f * e, 0.3f); fov = 60f + 6f * e; }
            else if (s < 3.35f) { eye = R(1.95f, 0.62f, 2.75f); look = R(0.62f, 0.85f, 0.75f); fov = 58f; }
            else if (s < 4.42f) { eye = R(0.75f, 1.95f, 3.35f); look = R(0.05f, 2.12f, 0.2f); fov = 46f; }
            else { eye = R(-0.42f, 0.42f, 1.42f); look = R(-0.98f, 0.36f, 2.36f); fov = 48f; }
        }

        private Vector3 Arc(float u) { Vector3 b = _mid + Vector3.up * 0.22f; return Vector3.Lerp(_from, b, u) + Vector3.up * (3.1f * 4f * u * (1f - u)); }

        private void Throws(float s)
        {
            if (_n < 13) _n = 13;
            float k = s / 2.3f; Vector3 face = Vector3.Slerp(ahead, _to, Ez(0.5f, 1.1f, s)); Titan(k < 1f ? "Throw" : "Wait", k < 1f ? k : Mathf.Repeat((s - 2.3f) / 3f, 1f), face); Cowers(0f); Hat(); banana.gameObject.SetActive(false);
            if (Cue(13, s > 0.62f)) { Go(grab, knoll.position, 1f); }
            if (Cue(14, s > 1.36f)) Go(heave, R(0f, 2.4f, 0.4f), 1f);
            if (Cue(15, s > 1.75f)) { air.transform.position = _mid + Vector3.up * 3f; air.PlayOneShot(fly, 1f); }
            bool off = k >= 0.335f; knoll.localScale = Vector3.one * (off ? 0.001f : 1f);
            if (off)
            {
                boulder.gameObject.SetActive(true); boulder.localScale = Vector3.one;
                if (s < LETS) { Vector3 held = (handL.position + handR.position) * 0.5f + Vector3.up * 0.10f; float g = Ez(0.335f, 0.46f, k); boulder.SetPositionAndRotation(Vector3.Lerp(knoll.position, held, Mathf.Max(0.35f, g)), Quaternion.Slerp(knoll.rotation, Quaternion.LookRotation(face) * Quaternion.Euler(-14f, 0f, 0f), g)); _from = boulder.position; _turned = boulder.rotation; if (Mathf.Repeat(s * 20f, 1f) < 0.6f) { soil.transform.position = boulder.position - Vector3.up * 0.25f; soil.Emit(2); } }
                else { float u = (s - LETS) / (ATTACKS - LETS); boulder.SetPositionAndRotation(Arc(u), Quaternion.AngleAxis(-395f * u, Vector3.Cross(Vector3.up, _to) * -1f) * _turned); boulder.localScale = Vector3.one * Mathf.Lerp(1f, 1.35f, u); if (Mathf.Repeat(s * 22f, 1f) < 0.6f) { soil.transform.position = boulder.position; soil.Emit(1); dust.transform.position = boulder.position; dust.Emit(1); } }
            }
            else if (k > 0.24f && Mathf.Repeat(s * 20f, 1f) < 0.6f) { soil.transform.position = knoll.position; soil.Emit(2); }
            float fall = Mathf.Clamp01((s - LETS) / (ATTACKS - LETS)); shade.gameObject.SetActive(fall > 0.02f); shade.SetPositionAndRotation(_mid + Vector3.up * 0.022f, Quaternion.identity); shade.localScale = new Vector3(0.25f + 0.85f * fall * fall, 1f, 0.25f + 0.85f * fall * fall);
            if (s < 0.92f) { float e = Ez(0f, 0.92f, s); eye = R(3.65f, 1.95f, 2.1f - 0.5f * e); look = R(0f, 1.95f, -0.45f); fov = 58f; }
            else if (s < 1.86f) { eye = R(-0.7f, 0.55f, 4.4f); look = R(0f, 2.15f + 0.25f * Ez(0.92f, 1.5f, s), 0.1f); fov = 68f; }
            else if (s < 2.55f) { float u = Mathf.Clamp01((s - LETS) / (ATTACKS - LETS)); eye = _mid + _to * 2.6f + Vector3.up * 1.0f; look = Vector3.Lerp(Arc(u), _mid + Vector3.up * 1.5f, 0.25f); fov = 64f; }
            else High(0f, 0f);
        }

        private void High(float e, float jolt) { roll = jolt * 14f; Vector3 sd = Vector3.Cross(Vector3.up, _to); eye = home + _to * (2.55f - 0.25f * e) + sd * 1.2f + Vector3.up * (3.6f - 0.5f * e + jolt); look = _mid + Vector3.up * 0.55f; fov = 60f; }

        private void Lands(float s)
        {
            if (Cue(16, true) || _n < 17)
            {
                _n = 17; Go(crash, _mid + Vector3.up * 0.5f, 1f); soil.transform.position = _mid + Vector3.up * 0.3f; soil.Emit(60); for (int i = 0; i < 9; i++) { dust.transform.position = _mid + Quaternion.Euler(0f, 40f * i, 0f) * Vector3.forward * 0.9f + Vector3.up * 0.2f; dust.Emit(2); }
                crumbs.transform.position = _mid + Vector3.up * 0.4f; crumbs.Emit(26); leaves.transform.position = _mid + Vector3.up; leaves.Emit(24);
            }
            if (Cue(17, s > 0.16f)) Go(rooted, _mid, 1f);
            if (Cue(18, s > 0.55f)) for (int i = 0; i < 4 && i < count; i++) { petals.transform.position = marks[i] + Vector3.up * 1.1f; petals.Emit(7); }
            Titan("Wait", Mathf.Repeat((ATTACKS - 2.3f + s) / 3f, 1f), _to); Cowers(0f); Hat();
            float off = 1f - Ez(LANDS - 0.4f, LANDS - 0.03f, s), sink = 1.7f * (1f - off);
            shade.gameObject.SetActive(false); boulder.SetPositionAndRotation(_mid + Vector3.up * (0.22f - sink), Quaternion.LookRotation(_to) * Quaternion.Euler(14f + 5f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 40f), 25f, -17f)); boulder.localScale = Vector3.one * 1.35f;
            quake.gameObject.SetActive(off > 0.02f); quake.SetPositionAndRotation(_mid, Quaternion.LookRotation(_to)); quake.localScale = Vector3.one * 1.25f;
            for (int i = 0; i < 12; i++) clods[i].localScale = Vector3.one * Mathf.Max(0.001f, Up((s - 0.02f * (i % 3)) / 0.35f) * off);
            for (int i = 0; i < 4; i++) Roots(i, i, s - 0.12f - 0.05f * i, off, 1f);
            High(Ez(0f, LANDS, s), 0.22f * Mathf.Exp(-4f * s) * Mathf.Sin(s * 62f));
        }

        private void Roots(int g, int m, float s, float off, float big)
        {
            bool on = m < count && s > 0f && off > 0.02f; grasps[g].gameObject.SetActive(on); if (!on) return;
            grasps[g].SetPositionAndRotation(marks[m], Quaternion.Euler(0f, 50f * g, 0f)); grasps[g].localScale = Vector3.one * (0.8f + 0.25f * girth) * big;
            for (int k = 0; k < 6; k++) { float up = Up((s - 0.05f * k) / 0.5f) * off; Transform r = roots[g * 6 + k]; r.localScale = new Vector3(0.6f + 0.4f * up, Mathf.Max(0.001f, up), 0.6f + 0.4f * up); r.localRotation = Quaternion.Euler(3f * Mathf.Sin(t * 5f + k), -70f * (1f - Mathf.Clamp01(up)), 3f * Mathf.Cos(t * 4f + k)); }
        }

        private void Lies(float s)
        {
            roll = 0f; boulder.gameObject.SetActive(false); quake.gameObject.SetActive(false); for (int i = 0; i < 4; i++) grasps[i].gameObject.SetActive(false);
            if (Cue(19, s > 0.10f)) Go(yawn, R(0f, 2.3f, 0.3f), 0.8f);
            if (Cue(20, s > 0.78f)) Go(settle, home, 1f);
            if (Cue(21, s > 1.38f)) { soil.transform.position = R(0f, 0.2f, 1.2f); soil.Emit(14); for (int i = 0; i < 6; i++) { dust.transform.position = R(1.4f * Mathf.Sin(i - 2.5f), 0.15f, 1.4f * Mathf.Cos((i - 2.5f) * 0.6f)); dust.Emit(1); } Go(squeak, mole.position, 0.8f); }
            if (Cue(22, s > 2.42f)) Go(flop, R(0.86f, 0.1f, 1.24f), 0.7f);
            if (Cue(23, s > 2.66f)) Go(peek, R(0f, 0.4f, 1.1f), 0.8f);
            if (s < 1.95f) Titan("Down", s / 1.95f, ahead); else if (s < 2.62f) Titan("Sleep", Mathf.Repeat(s / 3.6f, 1f), ahead); else Titan("Peek", Mathf.Min(0.78f, (s - 2.62f) / 1.3f), ahead);
            float hop = s > 1.38f && s < 1.70f ? 0.16f * Mathf.Sin((s - 1.38f) / 0.32f * Mathf.PI) : 0f;
            if (s < 1.95f) { Cowers(hop); banana.gameObject.SetActive(false); }
            else { if (s < 2.95f) Mole("Place", (s - 1.95f) / 1.0f, 0.62f, 1.62f, _x * 0.55f - ahead, 0f); else Mole("Peer", 0.05f, 0.62f, 1.62f, Vector3.Slerp(_x * 0.55f - ahead, _x * 0.3f - ahead, (s - 2.95f) * 3f), 0f); if (s > 2.38f) Stood(Off()); }
            Hat();
            if (s < 1.95f) { float e = Ez(0f, 1.95f, s); eye = R(-0.45f, 1.25f, 4.75f); look = R(0f, 1.45f - 0.45f * e, 0.2f); fov = 64f - 4f * e; }
            else { float e = Ez(1.95f, GOES - 0.4f, s); eye = R(1.55f - 0.35f * e, 0.72f, 3.35f + 0.25f * e); look = R(0.45f - 0.15f * e, 0.52f, 1.1f); fov = 48f; }
        }

        // A minion's: a stone off the top, and what's under it.
        private void Lob()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit; if (!_let) { _let = true; _from = home + Vector3.up * 0.9f; }
            if (Cue(0, true)) Go(grab, home, 0.5f);
            if (after < 0f) { boulder.gameObject.SetActive(true); boulder.SetPositionAndRotation(Vector3.Lerp(_from, marks[0] + Vector3.up * 0.15f, k) + Vector3.up * (4f * 1.5f * k * (1f - k)), Quaternion.Euler(300f * k, 40f, 0f)); boulder.localScale = Vector3.one * 0.55f * Mathf.Clamp01(k * 6f); if (Mathf.Repeat(t * 18f, 1f) < 0.5f) { soil.transform.position = boulder.position; soil.Emit(1); } }
            if (Cue(1, after >= 0f)) { boulder.gameObject.SetActive(false); Go(crash, marks[0], 0.45f); crumbs.transform.position = marks[0] + Vector3.up * 0.3f; crumbs.Emit(12); soil.transform.position = marks[0] + Vector3.up * 0.2f; soil.Emit(18); dust.transform.position = marks[0] + Vector3.up * 0.2f; dust.Emit(4); }
            if (after >= 0f) Roots(0, 0, after * 1.8f, 1f - Ez(0.42f, 0.58f, after), 0.75f);
        }
    }
}
