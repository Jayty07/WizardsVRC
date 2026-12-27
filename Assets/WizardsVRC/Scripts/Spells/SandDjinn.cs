using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Sand Djinn: a cat (Tools/blender/spells/sand_djinn.py, Editor/Spells/SandDjinnBuilder.cs).
    ///   arrival   a stall in a bazaar; on its table a jug, a glass of tea, a lamp. The lamp rattles. Out he comes, all sand, and stretches
    ///   display   the jug's on the table. He looks at you. He goes on looking at you, and it isn't. The lamp's on the table... he lives in that
    ///   attack    up beside them comes a paw of his, a good deal bigger. He looks at you
    ///   result    off
    ///   exit      he washes; the lamp has him back; the lid clinks. The tea's still on the table. An arm comes out
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SandDjinn : UdonSharpBehaviour
    {
        public const int CARD = 173;
        public const float ARRIVES = 3.3f, ATTACKS = 3.1f, LANDS = 1.7f, GOES = 4.5f, QUICK = 0.95f, TOP = 0.822f, MOUTH = 0.172f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform bazaar, cat, head, pawR, lamp, lid, jug, cup, poke, giant, heap, pad;
        public Animator moods, pokes, looms;
        public ParticleSystem grains, puff, shards, drops, pour, spray, glints;
        public AudioSource fx, voice;
        public AudioClip rattle, outs, yawn, slide, crash, tink, clang, mrow, mrrp, hop, lidded, rumble, whoosh, whump, pat, purr, suck;

        private Vector3 _x, _to, _side, _hit, _base, _jug, _cup;
        private float _far, _big, _fall;
        private int _n;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        private void Say(AudioClip c, float v) { if (c == null) return; voice.transform.position = head.position; voice.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.70f + 0.42f * girth;
            _hit = marks[0] - _side * (0.42f * girth) + Vector3.up * (1.45f * _big); _base = marks[0] - _side * (1.16f * _big + 0.40f * girth);
            _jug = new Vector3(0.26f, TOP, 0.10f); _cup = new Vector3(-0.08f, TOP, 0.40f); _n = 0; _fall = -1f; roll = 0f; moods.speed = 0f; pokes.speed = 0f; looms.speed = 0f; Quaternion q = Quaternion.LookRotation(ahead);
            bazaar.SetPositionAndRotation(home, q); bazaar.gameObject.SetActive(!small); jug.gameObject.SetActive(!small); cup.gameObject.SetActive(!small); lamp.gameObject.SetActive(!small); cat.gameObject.SetActive(false); poke.gameObject.SetActive(false); giant.gameObject.SetActive(false); lid.localRotation = Quaternion.identity;
            heap.localScale = Vector3.one * 0.01f; world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.45f, tEnd - 0.03f, t); }
        // The stall, and what's still on the table. x: how far along it the lamp is.
        private void Stall()
        {
            float off = Off(), s = Mathf.Max(0.01f, Up(t / 0.7f) * off), on = Mathf.Max(0.01f, Ez(0.45f, 0.65f, t) * off); bazaar.localScale = Vector3.one * s; Quaternion q = Quaternion.LookRotation(ahead); jug.localScale = cup.localScale = lamp.localScale = Vector3.one * on;
            jug.SetPositionAndRotation(R(_jug.x, _jug.y * s, _jug.z), q); cup.SetPositionAndRotation(R(_cup.x, _cup.y * s, _cup.z), q);
        }
        private void Lamp(float x, float y, float tilt, float open) { lamp.SetPositionAndRotation(R(x, y, 0f), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, tilt)); lid.localRotation = Quaternion.Euler(-112f * open, 0f, 0f); lid.localPosition = new Vector3(0f, 0.176f + 0.012f * open, -0.055f * open); }
        private void Cat(string c, float k, Vector3 face, float s) { cat.gameObject.SetActive(s > 0.02f); cat.SetPositionAndRotation(lamp.position + lamp.up * MOUTH, Quaternion.Slerp(Quaternion.identity, Quaternion.FromToRotation(Vector3.up, lamp.up), 0.6f) * Quaternion.LookRotation(face)); cat.localScale = Vector3.one * Mathf.Max(0.01f, s); moods.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }

        public void Play()
        {
            if (small) { Quick(); return; }
            Stall();
            if (t < tShow) Arrives();
            else if (t < tHold) Displays(t - tShow);
            else if (t < tGo) { Lamp(0f, TOP, 0f, 1f); Cat("Idle", ((t - tHold) / 1.8f) % 1f, ahead, 1f); jug.gameObject.SetActive(false); Near(0.5f); }
            else if (t < tHit) Pushes(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Near(float e) { eye = R(-0.30f + 0.25f * e, 1.62f, 1.95f - 0.10f * e); look = R(0.02f, 1.42f, 0f); fov = 56f; }

        private void Arrives()
        {
            if (Cue(0, t > 0.85f)) Go(rattle, lamp.position, 1f);
            if (Cue(1, t > 1.60f)) { Go(outs, lamp.position, 1f); glints.transform.position = lamp.position + Vector3.up * 0.2f; glints.Emit(12); }
            if (Cue(2, t > 2.12f)) Say(yawn, 1f);
            float shake = Ez(0.8f, 1.5f, t) * (t < 1.62f ? 1f : 0f), open = Ez(1.56f, 1.70f, t); Lamp(0.012f * shake * Mathf.Sin(t * 71f), TOP * bazaar.localScale.x + 0.016f * shake * Mathf.Abs(Mathf.Sin(t * 38f)), 7f * shake * Mathf.Sin(t * 47f), Mathf.Max(open, 0.14f * shake * Mathf.Abs(Mathf.Sin(t * 53f))));
            if (t > 0.9f && t < 2.0f && Mathf.Repeat(t * 23f, 1f) < 0.6f) { grains.transform.position = lamp.position + lamp.up * 0.19f; grains.Emit(2); }
            if (t > 1.62f) Cat("Rise", (t - 1.62f) / (ARRIVES - 1.62f), ahead, 1f);
            if (t < 1.05f) { float e = Ez(0f, 1.05f, t); eye = R(1.4f - 0.5f * e, 1.75f, 4.9f - 1.0f * e); look = R(0f, 1.15f, -0.2f); fov = 58f; } else if (t < 1.66f) { eye = R(0.42f, 1.28f, 1.15f); look = R(0.03f, 0.98f, 0f); fov = 50f; } else { float e = Ez(1.66f, 2.2f, t); eye = R(0.42f - 0.72f * e, 1.28f + 0.34f * e, 1.15f + 1.10f * e); look = R(0f, 1.05f + 0.52f * e, 0f); fov = 54f + 5f * e; }
        }

        // What was on the table, on its way down past the edge of it.
        private void Drop(Transform what, Vector3 from, Vector3 way, float s, float turn) { what.gameObject.SetActive(s < 0.40f); what.SetPositionAndRotation(from + way * (0.55f * s) + Vector3.up * (-4.9f * s * s), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, turn * s)); }

        private void Displays(float s)
        {
            if (_n < 3) _n = 3;
            if (Cue(3, s > 0.42f)) Go(slide, jug.position, 1f);
            if (s < 1.66f)
            {
                Lamp(0f, TOP, 0f, 1f); Cat("Push", s / 1.55f, ahead, 1f); float along = (Vector3.Dot(pawR.position - home, _x)) + 0.125f; if (s > 0.30f && _fall < 0f) _jug.x = Mathf.Clamp(along, _jug.x, 0.80f); if (_fall < 0f && _jug.x > 0.70f) _fall = s;
                if (_fall >= 0f) Drop(jug, R(_jug.x, TOP, _jug.z), _x, s - _fall, -330f);
            }
            else if (s < 2.46f) { Lamp(0f, TOP, 0f, 1f); jug.gameObject.SetActive(false); Cat("Stare", (s - 1.66f) / 0.80f, ahead, 1f); }
            if (_fall >= 0f && s > 0.5f && s < 3f && Cue(4, s > _fall + 0.40f)) { Vector3 p = R(1.02f, 0.1f, 0.12f); Go(crash, p, 1f); shards.transform.position = p; shards.Emit(16); puff.transform.position = p; puff.Emit(4); }
            if (s >= 2.46f && s < 3.86f)
            {
                // Three shoves. It's him he's pushing.
                float k = (s - 2.46f) / 0.45f; int i = Mathf.FloorToInt(k); float x = -0.23f * (i + Ez(0.12f, 0.42f, k - i)); if (_n < 5) _n = 5; if (i < 3 && Cue(5 + i, k - i > 0.12f)) { fx.transform.position = lamp.position; fx.PlayOneShot(slide, 0.5f); fx.PlayOneShot(hop, 0f); }
                if (k < 3f) { Lamp(x, TOP, 0f, 1f); Cat("Nudge", k - i, ahead, 1f); } else { float o = Mathf.Clamp01(k - 3f); Lamp(-0.69f, TOP - 0.03f * o, 34f * o * o, 1f); Cat("Oh", o * 1.0f, ahead, 1f); }
            }
            else if (s >= 3.86f)
            {
                float f = s - 3.86f; if (_n < 8) _n = 8;
                if (Cue(8, true)) Say(mrow, 1f);
                if (Cue(9, f > 0.34f)) { Vector3 p = R(-1.0f, 0.15f, 0f); Go(clang, p, 1f); puff.transform.position = p; puff.Emit(7); }
                if (Cue(10, f > 0.56f)) Go(hop, R(-0.7f, 0.8f, 0f), 1f);
                if (f < 0.36f) { Lamp(-0.69f - 0.75f * f, TOP - 0.03f - 5.4f * f * f, 34f + 260f * f, 1f); Cat("Oh", 1f, ahead, 1f - 0.5f * Ez(0.1f, 0.36f, f)); }
                else if (f < 0.60f) { Lamp(-1.0f, 0.04f, 0f, 0f); cat.gameObject.SetActive(false); }
                else { float h = Mathf.Clamp01((f - 0.60f) / 0.26f), c = Mathf.Clamp01((f - 0.86f) / 0.14f); Lamp(Mathf.Lerp(-1.0f, 0f, h), Mathf.Lerp(0.04f, TOP, h) + 1.35f * 4f * h * (1f - h) * 0.42f + 0.02f * Mathf.Abs(Mathf.Sin(c * 6.3f)) * (1f - c), -360f * h, Ez(0f, 0.5f, c)); if (c > 0.02f) Cat("Idle", 0.1f, ahead, Up(c)); else cat.gameObject.SetActive(false); }
            }
            if (s < 1.62f) { float e = Ez(0f, 1.62f, s); eye = R(-0.30f + 0.38f * e, 1.62f - 0.02f * e, 2.25f - 0.45f * e); look = R(0.14f, 1.30f, 0f); fov = 59f - 5f * e; } else if (s < 2.46f) { float e = Ez(1.62f, 2.46f, s); eye = R(0.04f, 1.60f, 1.30f - 0.18f * e); look = R(0.03f, 1.58f, 0f); fov = 46f; } else if (s < 3.86f) { float e = Ez(2.46f, 3.86f, s); eye = R(-0.18f - 0.24f * e, 1.55f, 1.95f); look = R(-0.12f - 0.34f * e, 1.32f, 0f); fov = 56f; } else { float e = Ez(4.4f, 5f, s); eye = R(-0.42f + 0.12f * e, 1.55f + 0.07f * e, 1.95f); look = R(-0.34f + 0.34f * e, 1.18f + 0.24f * e, 0f); fov = 58f; }
        }

        private void Giant(string c, float k, float s) { giant.gameObject.SetActive(s > 0.02f); giant.SetPositionAndRotation(_base, Quaternion.LookRotation(_side)); giant.localScale = Vector3.one * (_big * Mathf.Max(0.01f, s)); looms.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }

        private void Pushes(float s)
        {
            if (_n < 11) _n = 11; jug.gameObject.SetActive(false); Lamp(0f, TOP, 0f, 1f);
            if (Cue(11, s > 0.05f)) Say(mrrp, 1f);
            if (Cue(12, s > 0.52f)) Go(rumble, _base, 1f);
            if (Cue(13, s > 2.72f)) Go(whoosh, _hit, 1f);
            Cat("Shove", s < 0.70f ? s / 0.70f * 0.24f : 0.24f + (s - 0.70f) / 2.40f * 0.66f, _to, 1f);
            heap.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0.45f, 1.0f, s)); if (s < 1.42f) Giant("Up", (s - 0.55f) / 0.87f, s > 0.42f ? 1f : 0f); else if (s < 2.72f) Giant("Push", (s - 1.42f) / 1.25f, 1f); else Giant("Shove", (s - 2.72f) / 0.38f * 0.60f, 1f);
            if (s > 0.5f && s < 1.5f) { spray.transform.position = _base + Vector3.up * 0.25f; spray.Emit(1); } if (s > 0.7f && s < 2.8f && Mathf.Repeat(t * 19f, 1f) < 0.4f) { pour.transform.position = pad.position; pour.Emit(1); }
            if (s < 0.50f) { eye = home + _to * 1.75f + _side * 0.25f + Vector3.up * 1.60f; look = home + Vector3.up * 1.50f; fov = 50f; }
            else if (s < 1.62f) Front(Ez(0.5f, 1.62f, s), 0.025f * Mathf.Exp(-2f * Mathf.Max(0f, s - 0.7f)) * Mathf.Sin(s * 71f));
            else if (s < 2.42f) { float e = Ez(1.62f, 2.42f, s); eye = home + _to * (1.35f - 0.22f * e) + _side * 0.10f + Vector3.up * 1.62f; look = home + Vector3.up * 1.62f; fov = 44f; }
            else Front(1f, 0f);
        }

        private void Front(float e, float jolt) { roll = jolt * 16f; eye = marks[0] - _to * (3.3f + 0.95f * girth) - _side * (0.55f - 0.35f * e) + Vector3.up * (1.0f + 0.45f * girth + jolt); look = marks[0] - _side * (0.52f * _big) + Vector3.up * (1.12f * girth); fov = 62f; }

        private void Lands(float s)
        {
            Lamp(0f, TOP, 0f, 1f); Cat("Shove", 0.90f + 0.10f * Mathf.Clamp01(s / 0.3f), _to, 1f); if (_n < 14) _n = 14;
            if (Cue(14, true)) { Go(whump, _hit, 1f); drops.transform.SetPositionAndRotation(_hit - _to * (0.45f * girth), Quaternion.LookRotation(_side * 0.5f + Vector3.up - _to * 0.5f)); drops.Emit(70); puff.transform.position = _hit - _to * (0.5f * girth); puff.Emit(16); }
            if (Cue(15, s > 0.68f)) { Go(pat, _hit, 1f); drops.Emit(8); }
            if (Cue(16, s > 0.90f)) { Go(pat, _hit, 0.8f); drops.Emit(8); }
            if (Cue(17, s > 1.12f)) Go(rumble, _base, 0.6f);
            if (s < 0.22f) Giant("Shove", 0.60f + s / 0.22f * 0.40f, 1f); else if (s < 0.50f) Giant("Shove", 1f, 1f); else if (s < 1.06f) Giant("Pat", Mathf.Repeat((s - 0.50f) / 0.25f, 1f) * (s < 1.0f ? 1f : 0f), 1f); else Giant("Down", (s - 1.06f) / 0.55f, s < 1.66f ? 1f : 0f); heap.localScale = Vector3.one * Mathf.Max(0.01f, 1f - Ez(1.3f, 1.64f, s)); Front(1f, 0.10f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 64f));
        }

        private void Leaves(float s)
        {
            roll = 0f; giant.gameObject.SetActive(false); if (_n < 18) _n = 18;
            if (Cue(18, s > 0.05f)) Say(purr, 1f);
            if (Cue(19, s > 1.42f)) Go(suck, lamp.position, 1f);
            if (Cue(20, s > 2.20f)) Go(lidded, lamp.position, 1f);
            if (Cue(21, s > 2.62f)) Go(lidded, lamp.position, 0.4f);
            if (Cue(22, s > 3.05f)) Go(slide, cup.position, 0.8f);
            float gone = s - 1.42f, shake = gone > 0f && s < 2.2f ? 1f : 0f, open = s < 2.14f ? 1f : 1f - Ez(2.14f, 2.20f, s) + 0.72f * Ez(2.60f, 2.74f, s) * (1f - Ez(4.02f, 4.10f, s)); Lamp(0.008f * shake * Mathf.Sin(t * 67f), TOP + 0.012f * shake * Mathf.Abs(Mathf.Sin(t * 41f)), 4f * shake * Mathf.Sin(t * 53f), open);
            if (s < 1.42f) Cat("Lick", s / 1.42f, ahead, 1f); else if (s < 2.16f) { Cat("Sucked", gone / 0.74f, ahead, 1f); if (Mathf.Repeat(t * 23f, 1f) < 0.7f) { grains.transform.position = head.position; grains.Emit(1); } } else cat.gameObject.SetActive(false);
            // There was still the tea.
            float p = (s - 2.62f) / 1.35f; bool arm = p > 0f && s < 4.08f; poke.gameObject.SetActive(arm);
            if (arm) { poke.SetPositionAndRotation(lamp.position + lamp.up * MOUTH, Quaternion.LookRotation(R(_cup.x, 0f, 0.40f) - R(0f, 0f, 0f))); poke.localScale = Vector3.one * (1f - Ez(3.92f, 4.06f, s)); pokes.Play("Out", 0, Mathf.Clamp01(p) * 0.999f); }
            float slid = Ez(0.44f, 0.90f, p); if (slid > 0f) { Vector3 way = (ahead * 0.40f + _x * _cup.x).normalized, from = R(_cup.x, TOP, _cup.z); float fell = s - 2.62f - 0.90f * 1.35f; if (fell > 0f) { Drop(cup, from + way * 0.29f, way, fell, 0f); cup.rotation = Quaternion.AngleAxis(420f * fell, _x) * Quaternion.LookRotation(ahead); } else cup.position = from + way * (0.29f * slid); if (Cue(23, fell > 0.36f)) { Vector3 q = R(-0.1f, 0.1f, 0.95f); Go(tink, q, 1f); shards.transform.position = q; shards.Emit(8); } }
            if (s < 1.42f) Near(Ez(0f, 1.4f, s)); else if (s < 2.25f) { eye = R(-0.05f, 1.62f, 1.90f); look = R(0.02f, 1.36f, 0f); fov = 58f; } else { float e = Ez(2.25f, 3.0f, s); eye = R(0.52f * e - 0.02f, 1.55f - 0.08f * e, 1.85f - 0.20f * e); look = R(0f, 1.10f - 0.12f * e, 0.12f); fov = 52f; }
        }

        // A minion's: just the paw.
        private void Quick()
        {
            float after = t - tHit; if (Cue(0, true)) Go(rumble, _base, 0.5f); if (Cue(1, t > QUICK - 0.38f)) Go(whoosh, _hit, 0.6f);
            heap.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.3f, t) * (1f - Ez(0.35f, 0.55f, after))); if (t < 0.55f) Giant("Up", t / 0.55f, 0.72f); else if (after < 0f) Giant("Shove", 0.2f + (t - 0.55f) / (QUICK - 0.55f) * 0.40f, 0.72f); else if (after < 0.15f) Giant("Shove", 0.60f + after / 0.15f * 0.40f, 0.72f); else Giant("Down", (after - 0.15f) / 0.4f, after < 0.56f ? 0.72f : 0f);
            if (Cue(2, after >= 0f)) { Go(whump, _hit, 0.5f); drops.transform.SetPositionAndRotation(_hit - _to * (0.45f * girth), Quaternion.LookRotation(_side * 0.5f + Vector3.up - _to * 0.5f)); drops.Emit(20); }
        }
    }
}
