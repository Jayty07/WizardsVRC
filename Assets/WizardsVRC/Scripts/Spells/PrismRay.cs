using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Prism Ray: somebody who's only ever been black and white (Tools/blender/spells/prism_ray.py, Editor/Spells/PrismRayBuilder.cs).
    ///   arrival   a dark room; a zebra, in a white coat. He pulls a cord, and lets the sun in; and there's a crystal on a hook in the way of it
    ///   display   seven colours, into seven bottles, a note each; and all seven into the one flask. He shakes it. One oughtn't to
    ///   attack    off comes his thumb
    ///   result    every colour there is
    ///   exit      and he's them too, by turns. He looks at one hand; he looks at the other. He shuts the shutters. (Blink)
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class PrismRay : UdonSharpBehaviour
    {
        public const int CARD = 172, SEVEN = 7;
        public const float ARRIVES = 3.4f, ATTACKS = 2.3f, LANDS = 1.6f, GOES = 3.4f, QUICK = 0.85f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform lab, sun, shutL, shutR, cord, crystal, lit, chemist, head, holds, bottles, flask, mix, beams, shaft, twist;
        public Transform[] fills, corks, rays;
        public Animator mixes;
        public Renderer skin, glass, night;
        public ParticleSystem motes, glints, fizz, splash, greens, blues, rings, bubbles;
        public AudioSource fx, air;
        public AudioClip hum, shutter, sunny, corkage, shake, strain, pop, ray, burst, bloop, huh, blink;
        public AudioClip[] notes;

        private Vector3 _x, _to, _side, _at, _aim;
        private float _far;
        private int _n, _note;
        private Material _hide, _glass, _dim;
        private Vector3[] _cork = new Vector3[SEVEN];

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        // Round the colours: 0 red, and back to red at 1. pale: how much white there is in it.
        private Color Round(float h, float pale) { h = Mathf.Repeat(h, 1f) * 6f; return new Color(Mathf.Lerp(Mathf.Clamp01(Mathf.Abs(h - 3f) - 1f), 1f, pale), Mathf.Lerp(Mathf.Clamp01(2f - Mathf.Abs(h - 2f)), 1f, pale), Mathf.Lerp(Mathf.Clamp01(2f - Mathf.Abs(h - 4f)), 1f, pale), 1f); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _aim = marks[0] - _to * (0.30f * girth) + Vector3.up * (1.05f * girth); _at = R(0f, 0.415f, -0.30f);
            if (_hide == null) { _hide = skin.material; _glass = glass.material; _dim = night.material; for (int i = 0; i < SEVEN; i++) _cork[i] = corks[i].localPosition; }
            _n = 0; _note = 0; roll = 0f; mixes.speed = 0f; Quaternion q = Quaternion.LookRotation(ahead);
            lab.SetPositionAndRotation(home, q); bottles.SetPositionAndRotation(R(0f, 0.99f, 0.42f), q); beams.SetPositionAndRotation(home, q); lab.gameObject.SetActive(!small); chemist.gameObject.SetActive(!small); bottles.gameObject.SetActive(!small); flask.gameObject.SetActive(!small); night.gameObject.SetActive(!small); night.transform.position = home;
            shaft.gameObject.SetActive(false); twist.gameObject.SetActive(false); for (int i = 0; i < SEVEN; i++) { rays[i].localScale = Vector3.one * 0.001f; fills[i].localScale = new Vector3(1f, 0.001f, 1f); corks[i].localPosition = _cork[i]; } _hide.SetColor("_Color", Color.white); _glass.SetColor("_Color", Color.white);
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        // The room. light: how far the shutters are open; dark: how dark it is.
        private void Room(float light, float dark)
        {
            float off = Off(), s = Mathf.Max(0.01f, Ez(0f, 0.45f, t) * off); lab.localScale = Vector3.one * s; bottles.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0.4f, 0.7f, t) * off); bottles.position = R(0f, 0.955f * s + 0.0f, 0.42f); shutL.localRotation = Quaternion.Euler(0f, -128f * light, 0f); shutR.localRotation = Quaternion.Euler(0f, 128f * light, 0f); sun.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.3f, light));
            crystal.localRotation = Quaternion.Euler(3f * Mathf.Sin(t * 1.3f), t * 34f, 3f * Mathf.Cos(t * 1.1f)); lit.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0.5f, 1f, light) * (1f + 0.03f * Mathf.Sin(t * 23f))); _dim.SetColor("_Color", new Color(0.05f, 0.04f, 0.12f, dark * Ez(0.05f, 0.6f, t) * off));
            Vector3 a = R(1.05f, 3.02f, -1.68f), b = crystal.position + crystal.up * -0.55f; float on = Ez(0.35f, 0.9f, light) * off; shaft.gameObject.SetActive(on > 0.02f); if (on > 0.02f) { shaft.SetPositionAndRotation(a, Quaternion.LookRotation(b - a) * Quaternion.Euler(0f, 0f, 9f * Mathf.Sin(t * 0.9f))); shaft.localScale = new Vector3(on * 1.5f, on * 1.5f, (b - a).magnitude); if (Mathf.Repeat(t * 11f, 1f) < 0.3f) { motes.transform.position = Vector3.Lerp(a, b, Mathf.Repeat(t * 3.7f, 1f)); motes.Emit(1); } }
        }
        private Vector3 Gem() { return crystal.position - crystal.up * 0.55f; }
        private void Strip(int i, Vector3 a, Vector3 b, float w) { if (w <= 0.02f) { rays[i].localScale = Vector3.one * 0.001f; return; } rays[i].SetPositionAndRotation(a, Quaternion.LookRotation(b - a)); rays[i].localScale = new Vector3(w, w, (b - a).magnitude); }
        private Vector3 Bottle(int i) { return R(0.90f - 0.30f * i, 1.18f, 0.42f); }
        private void Chemist(string c, float k, Vector3 face, float s) { chemist.gameObject.SetActive(s > 0.02f); chemist.SetPositionAndRotation(_at, Quaternion.LookRotation(face)); chemist.localScale = Vector3.one * Mathf.Max(0.01f, s); mixes.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Flask(bool held, float full, Color c) { flask.gameObject.SetActive(Off() > 0.3f && t > 0.7f); if (held) flask.SetPositionAndRotation(holds.position, holds.rotation); else flask.SetPositionAndRotation(R(0f, 1.235f, 0.26f), Quaternion.LookRotation(ahead)); mix.localScale = Vector3.one * Mathf.Max(0.01f, full); _glass.SetColor("_Color", c); }

        public void Play()
        {
            if (small) { Quick(); return; }
            if (t < tShow) Arrives();
            else if (t < tHold) Mixes(t - tShow);
            else if (t < tGo) { Room(1f, 0.52f); Chemist("Hold", ((t - tHold) / 0.5f) % 1f, _to, 1f); Flask(true, 1.1f, Round(t * 1.6f, 0.45f)); _hide.SetColor("_Color", Round(t * 0.9f, 0.45f)); }
            else if (t < tHit) Fires(t - tGo);
            else if (t < tHit + LANDS) Bursts(t - tHit);
            else Hues(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.35f)) Go(hum, _at + Vector3.up, 1f);
            if (Cue(1, t > 1.88f)) Go(shutter, R(1.05f, 3f, -1.6f), 1f);
            if (Cue(2, t > 2.02f)) { air.transform.position = Gem(); air.PlayOneShot(sunny, 1f); glints.transform.position = Gem(); glints.Emit(9); }
            float open = Up((t - 1.88f) / 0.55f) * (t > 1.88f ? 1f : 0f); Room(open, Mathf.Lerp(0.70f, 0.50f, open)); float s = Ez(0.35f, 0.6f, t); _hide.SetColor("_Color", Color.Lerp(new Color(0.82f, 0.84f, 0.98f, 1f), Color.white, open)); Flask(false, 0f, Color.white);
            if (t < 1.35f) Chemist("Idle", Mathf.Repeat(t / 1.6f, 1f), ahead, s); else if (t < 2.35f) Chemist("Cord", t - 1.35f, ahead, 1f); else Chemist("Look", (t - 2.35f) / 1.05f, ahead, 1f); float pull = t > 1.75f ? 0.30f * Ez(1.75f, 1.88f, t) * (1f - Ez(2.0f, 2.25f, t)) : 0f; cord.localPosition = new Vector3(cord.localPosition.x, 2.50f - pull, cord.localPosition.z);
            // It goes everywhere, to begin with.
            for (int i = 0; i < SEVEN; i++) { float on = Ez(2.12f, 2.22f, t), a = i * 0.9f + t * 1.7f, b = 0.5f + 0.45f * Mathf.Sin(t * 1.3f + i * 2.1f); Vector3 wander = home + new Vector3(Mathf.Sin(a) * 2.2f, 0.1f + 0.9f * b, Mathf.Cos(a) * 2.0f); Strip(i, Gem(), Vector3.Lerp(wander, Bottle(i), Ez(2.95f, 3.38f, t)), 1.1f * on * (1f - 0.75f * Ez(3.0f, 3.38f, t))); }
            if (t < 1.30f) { float e = Ez(0f, 1.3f, t); eye = R(-0.55f + 0.2f * e, 1.35f, 5.0f - 0.5f * e); look = R(0.1f, 1.60f, -0.6f); fov = 60f; } else if (t < 2.25f) { eye = R(-0.50f, 1.72f, 1.95f); look = R(0.26f, 1.92f, -0.5f); fov = 58f; } else { float e = Ez(2.25f, ARRIVES, t); eye = R(-0.50f + 0.25f * e, 1.45f + 0.25f * e, 2.45f); look = R(0.12f, 2.10f - 0.30f * e, -0.3f); fov = 66f; }
        }

        private void Mixes(float s)
        {
            if (_n < 3) _n = 3;
            // A note for every bottle.
            while (_note < SEVEN && s > 0.15f + 0.20f * _note) { Go(notes[_note], Bottle(_note), 1f); glints.transform.position = Bottle(_note); glints.Emit(4); _note++; }
            if (Cue(3, s > 2.16f)) Go(corkage, R(0f, 1.3f, 0.42f), 1f);
            if (Cue(4, s > 3.36f)) Go(shake, flask.position, 1f);
            if (Cue(5, s > 4.20f)) { air.transform.position = flask.position; air.PlayOneShot(strain, 1f); }
            Room(1f, 0.50f);
            for (int i = 0; i < SEVEN; i++)
            {
                float on = s - 0.15f - 0.20f * i, fill = Ez(0f, 0.30f, on), pour = s - 2.16f - 0.125f * (6 - i), left_ = 1f - Ez(0f, 0.28f, pour); fills[i].localScale = new Vector3(1f, Mathf.Max(0.001f, fill * left_ * (1f + 0.10f * Mathf.Sin(t * 13f + i))), 1f);
                float up = pour > 0f ? Mathf.Clamp01(pour / 0.5f) : 0f; corks[i].localPosition = _cork[i] + new Vector3(0.10f * up * (i % 2 == 0 ? 1f : -1f), 0.55f * 4f * up * (1f - up) * (up < 1f ? 1f : 0f) - (up >= 1f ? 0f : 0f), 0.05f * up); corks[i].localRotation = Quaternion.Euler(500f * up, 0f, 300f * up); if (up >= 1f) corks[i].localScale = Vector3.one * 0.001f; else corks[i].localScale = Vector3.one;
                if (s < 1.86f) Strip(i, Gem(), Bottle(i), on > 0f ? 1.5f * Mathf.Exp(-5f * on) + 0.75f * (1f - Ez(1.62f, 1.84f, s)) : 0.25f); else if (pour > 0f && pour < 0.42f) Strip(i, Bottle(i) + Vector3.up * 0.12f, flask.position + Vector3.up * 0.10f, 1.3f * Mathf.Sin(pour / 0.42f * Mathf.PI)); else Strip(i, home, home + ahead, 0f);
            }
            float k = Mathf.Clamp01((s - 2.30f) / 0.95f); bool held = s > 2.0f + 0.10f; Color c = s < 3.2f ? Round(0.80f * (1f - k), 0.35f) : Round(t * 1.6f, 0.40f); Flask(held, k * (1f + 0.12f * Ez(4.3f, 5f, s)), c); if (k > 0f && k < 1f && Mathf.Repeat(t * 19f, 1f) < 0.5f) { fizz.transform.position = flask.position + Vector3.up * 0.1f; fizz.Emit(1); }
            _hide.SetColor("_Color", s < 1.8f ? Round((s - 0.15f) / 1.4f * 0.8f, 0.72f) : s < 3.4f ? Color.white : Round(t * 0.9f, Mathf.Lerp(1f, 0.45f, Ez(3.4f, 4.6f, s))));
            if (s < 1.72f) Chemist("Point", s / 1.7f, ahead, 1f); else if (s < 1.98f) Chemist("Point", 1f, ahead, 1f); else if (s < 3.36f) Chemist("Gather", (s - 1.98f) / 1.38f, ahead, 1f); else if (s < 4.42f) Chemist("Shake", Mathf.Repeat((s - 3.36f) / 0.26f, 1f), ahead, 1f); else Chemist("Hold", Mathf.Repeat((s - 4.42f) / 0.5f, 1f), Vector3.Slerp(ahead, _to, Ez(4.42f, 4.7f, s)), 1f);
            if (s > 4.4f && Mathf.Repeat(t * 17f, 1f) < 0.5f) { fizz.transform.position = flask.position + Vector3.up * 0.1f; fizz.Emit(1); }
            if (s < 1.90f) { float e = s / 1.9f; eye = R(0.42f - 0.84f * e, 1.82f, 2.20f); look = R(0.14f - 0.28f * e, 1.62f, 0.0f); fov = 60f; } else if (s < 3.36f) { float e = Ez(1.9f, 3.36f, s); eye = R(-0.55f + 0.15f * e, 1.86f, 1.90f - 0.15f * e); look = R(0.02f, 1.52f, -0.05f); fov = 56f; } else { float e = Ez(3.36f, 5f, s); eye = R(-0.30f + 0.15f * e, 1.84f, 1.65f - 0.35f * e); look = R(0.05f, 1.70f, -0.25f); fov = 50f; }
        }

        private void Fires(float s)
        {
            if (_n < 6) _n = 6; Room(1f, 0.52f); for (int i = 0; i < SEVEN; i++) Strip(i, home, home + ahead, 0f); air.volume = 1f;
            if (Cue(6, s > 0.30f)) { Go(pop, flask.position, 1f); fizz.transform.position = flask.position; fizz.Emit(12); }
            if (Cue(7, s > 0.33f)) { air.transform.position = flask.position; air.PlayOneShot(ray, 1f); }
            Chemist("Fire", s / 2.3f * 0.90f + (s < 0.30f ? 0.02f : 0.02f), _to, 1f); Flask(true, 1.1f - 0.6f * Ez(0.35f, 2.2f, s), Round(t * 2.4f, 0.4f)); _hide.SetColor("_Color", Round(t * 1.3f, 0.40f));
            float reach = Ez(0.32f, 0.72f, s), on = Ez(0.31f, 0.38f, s) * (1f - Ez(2.16f, 2.29f, s)); Vector3 a = holds.position + holds.up * 0.10f, b = Vector3.Lerp(a, _aim, Mathf.Max(0.03f, reach)); twist.gameObject.SetActive(on > 0.02f); if (on > 0.02f) { float w = on * (0.42f + 0.26f * girth * reach) * (1f + 0.06f * Mathf.Sin(s * 41f)); twist.SetPositionAndRotation(a, Quaternion.LookRotation(b - a) * Quaternion.Euler(0f, 0f, -s * 520f)); twist.localScale = new Vector3(w, w, (b - a).magnitude * 1.02f); }
            if (reach > 0.95f && s < 2.2f) { splash.transform.position = _aim; splash.Emit(1); if (Mathf.Repeat(t * 9f, 1f) < 0.25f) { rings.transform.position = _aim - _to * 0.15f; rings.Emit(1); } }
            if (s < 0.42f) { eye = _at + _to * 2.0f - _side * 0.75f + Vector3.up * 1.42f; look = _at + _to * 0.15f + Vector3.up * 1.28f; fov = 50f; } else if (s < 1.05f) { float e = Ez(0.42f, 1.05f, s); eye = home + _side * (2.6f - 0.4f * e) - _to * 0.2f + Vector3.up * 1.75f; look = home + _to * (1.2f + 2.4f * e) + Vector3.up * 1.2f; fov = 62f; } else Front(Ez(1.05f, ATTACKS, s) * 0.5f, 0.012f * Mathf.Sin(s * 90f));
        }

        private void Front(float e, float jolt) { roll = jolt * 14f; eye = marks[0] - _to * (3.6f + 0.95f * girth - 0.3f * e) + _side * (1.9f - 0.4f * e) + Vector3.up * (0.95f + 0.35f * girth + jolt); look = marks[0] + Vector3.up * (1.08f * girth); fov = 58f; }

        private void Bursts(float s)
        {
            if (Cue(8, true) || _n < 9) { _n = 9; Go(burst, _aim, 1f); splash.transform.position = greens.transform.position = blues.transform.position = _aim - _to * (0.2f * girth); splash.Emit(18); greens.Emit(18); blues.Emit(18); rings.transform.position = _aim - _to * (0.2f * girth); rings.Emit(4); glints.transform.position = _aim; glints.Emit(14); }
            Room(1f, 0.52f * (1f - Ez(0.4f, 1.2f, s)) + 0.30f * Ez(0.4f, 1.2f, s)); twist.gameObject.SetActive(false); Chemist("Hold", 0f, _to, 1f); Flask(true, 0.4f, Round(t * 2f, 0.5f)); for (int i = 0; i < SEVEN; i++) { float a = i / 7f * 6.2832f + 0.35f + 0.5f * s; Vector3 d = _side * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a), c = _aim - _to * (0.25f * girth); Strip(i, c + d * (0.10f + 1.35f * girth * Ez(0.10f, 0.55f, s)), c + d * (0.30f + 1.55f * girth * Ez(0f, 0.32f, s)), 4.5f * (1f - Ez(0.28f, 0.58f, s))); }
            if (s < 0.6f) { splash.transform.position = _aim; splash.Emit(1); if (Mathf.Repeat(t * 7f, 1f) < 0.3f) rings.Emit(1); } Front(0.5f + 0.5f * Ez(0f, LANDS, s), 0.11f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 62f));
        }

        private void Hues(float s)
        {
            roll = 0f; if (_n < 10) _n = 10;
            if (Cue(10, s > 0.10f)) { Go(blink, head.position, 1f); }
            if (Cue(11, s > 0.62f)) { Go(bloop, flask.position, 1f); bubbles.transform.position = flask.position + Vector3.up * 0.12f; bubbles.Emit(3); }
            if (Cue(12, s > 1.02f)) Go(huh, head.position, 1f);
            if (Cue(13, s > 2.34f)) Go(shutter, R(1.05f, 3f, -1.6f), 1f);
            if (Cue(14, s > 2.72f)) Go(blink, head.position, 1f);
            float shut = Ez(2.34f, 2.46f, s); Room(1f - shut, Mathf.Lerp(0.40f, 0.95f, shut)); Vector3 face = Vector3.Slerp(_to, ahead, Ez(0f, 0.3f, s)); float dark = 1f - 0.94f * shut;
            if (s < 1.80f) Chemist("Hues", s / 1.8f, face, 1f); else if (s < 2.72f) Chemist("Cord", (s - 1.80f) / 1f, face, 1f); else Chemist("Cord", 0.99f, face, Ez(0.2f, 0.5f, Off())); Flask(s < 1.80f, 0.35f, s < 1.80f ? Round(t * 0.8f, 0.6f) : Color.white * dark); if (shut > 0.5f) { flask.gameObject.SetActive(false); lab.localScale = Vector3.one * 0.01f; bottles.gameObject.SetActive(false); }
            Color c = Round(t * 0.55f, 0.32f); _hide.SetColor("_Color", new Color(c.r * dark, c.g * dark, c.b * dark, 1f)); float pull = 0.30f * Ez(2.20f, 2.34f, s) * (1f - Ez(2.46f, 2.6f, s)); cord.localPosition = new Vector3(cord.localPosition.x, 2.50f - pull, cord.localPosition.z);
            if (s < 1.80f) { float e = Ez(0f, 1.8f, s); eye = R(-0.25f, 1.86f, 1.75f - 0.15f * e); look = R(0.02f, 1.66f, -0.2f); fov = 50f; } else { float e = Ez(1.8f, GOES, s); eye = R(-0.35f, 1.80f, 2.15f + 0.2f * e); look = R(0.12f, 1.72f, -0.3f); fov = 54f; }
        }

        // A minion's: a smaller flask.
        private void Quick()
        {
            float after = t - tHit; Vector3 a = home + Vector3.up * 1.1f; if (Cue(0, true)) Go(notes[2], a, 0.6f); if (Cue(1, t > 0.25f)) Go(pop, a, 0.5f);
            float reach = Ez(0.26f, tHit, t), on = Ez(0.24f, 0.30f, t) * (1f - Ez(0.12f, 0.30f, after)); Vector3 b = Vector3.Lerp(a, _aim, Mathf.Max(0.03f, reach)); twist.gameObject.SetActive(on > 0.02f); if (on > 0.02f) { twist.SetPositionAndRotation(a, Quaternion.LookRotation(b - a) * Quaternion.Euler(0f, 0f, -t * 520f)); twist.localScale = new Vector3(on * 0.42f, on * 0.42f, (b - a).magnitude); }
            if (Cue(2, after >= 0f)) { Go(burst, _aim, 0.45f); splash.transform.position = _aim; splash.Emit(16); rings.transform.position = _aim; rings.Emit(1); }
        }
    }
}
