using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Skybreaker Roc: the sky's only a shell (Tools/blender/spells/skybreaker_roc.py, Editor/Spells/SkybreakerRocBuilder.cs).
    ///   arrival   a shadow goes over a mountain top; there's an egg up there, in a nest made of ships; tap, tap, and somebody's out; and here's his mother
    ///   display   she sees to her feathers, and to him; and stands up in all of herself and says so. He goes back under his bit of shell till it's over
    ///   attack    up she goes, out of sight. It's quiet. Then something's tapping, over their heads, and it's the sky that's cracking
    ///   result    her beak, a good deal of lightning, and some of the sky. She has a look at the hole. Somebody puts a plaster on it
    ///   exit      her shadow goes over; he yawns, and pulls his shell down
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SkybreakerRoc : UdonSharpBehaviour
    {
        public const int CARD = 232;
        public const float ARRIVES = 3.6f, ATTACKS = 3.8f, LANDS = 2.4f, GOES = 3.0f, QUICK = 0.8f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform crag, nest, egg, rag, roc, chick, shade, hole, peck, beakUp, beakDown, strike;
        public Transform[] cracks, shards, plasters;
        public Animator she, he;
        public Renderer sky;
        public ParticleSystem snow, feathers, sparks, blast, grit, dust;
        public AudioSource fx, air;
        public AudioClip wind, flap, landed, tap, knock, hatch, crackle, cheep, yawn, cry, smash, tinkle, slap;

        private Vector3 _x, _to, _side, _at, _face, _up;
        private Vector3[] _p = new Vector3[8], _v = new Vector3[8];
        private float _far, _flash, _s, _beat;
        private Material _dark;
        private int _n;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private Vector3 Q(float u, float y, float v) { return marks[0] + _side * u + Vector3.up * y - _to * v; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= _far;
            _side = Vector3.Cross(Vector3.up, _to);
            if (_dark == null) _dark = sky.material;
            _n = 0; _flash = -9f; _beat = 0f; roll = 0f;
            _s = 0.72f + 0.20f * girth;
            _at = Q(0.1f, 3.0f + 1.4f * girth, -0.9f);
            _face = (-_to * 0.80f + Vector3.down * 0.60f).normalized;
            _up = Vector3.Cross(Vector3.Cross(_face, Vector3.up), _face).normalized;
            crag.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); crag.gameObject.SetActive(!small);
            chick.gameObject.SetActive(!small); roc.gameObject.SetActive(false);
            sky.gameObject.SetActive(!small); sky.transform.position = home;
            shade.gameObject.SetActive(false); hole.gameObject.SetActive(false); peck.gameObject.SetActive(false); strike.gameObject.SetActive(false);
            for (int i = 0; i < 3; i++) cracks[i].gameObject.SetActive(false);
            for (int i = 0; i < 8; i++) shards[i].gameObject.SetActive(false);
            plasters[0].gameObject.SetActive(false); plasters[1].gameObject.SetActive(false);
            she.speed = 0f; he.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private void Him(string clip, float k)
        {
            chick.SetPositionAndRotation(nest.position + Vector3.up * 0.17f + ahead * 0.10f, Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 10f, 0f));
            chick.localScale = crag.localScale;
            he.Play(clip, 0, Mathf.Clamp01(k) * 0.999f);
        }

        private void Begs(float s) { Him("Beg", Mathf.Repeat(s, 0.5f) / 0.5f); if (s > _beat) { _beat = s + 0.98f; Go(cheep, chick.position + Vector3.up * 0.6f, 0.8f); } }

        // Her shadow, over the floor: from one side of the ring to the other.
        private void Over(float k)
        {
            bool on = k > 0f && k < 1f;
            shade.gameObject.SetActive(on);
            if (!on) return;
            shade.SetPositionAndRotation(R(Mathf.Lerp(-10f, 10f, k), 0.05f, Mathf.Lerp(5.5f, 0.6f, k)), Quaternion.LookRotation(_x - ahead * 0.35f));
            shade.localScale = new Vector3(1.25f * (0.72f + 0.28f * Mathf.Cos(t * 8f)), 1f, 1.25f);
        }

        public void Play()
        {
            if (small) { Peck(); return; }
            float off = Ez(tEnd - 0.55f, tEnd - 0.03f, t), up = Ez(0f, 0.75f, t) * (1f - off);
            crag.localScale = new Vector3(0.4f + 0.6f * up, Mathf.Max(0.01f, up), 0.4f + 0.6f * up);
            rag.localRotation = Quaternion.Euler(9f * Mathf.Sin(t * 6f), 16f * Mathf.Sin(t * 4.1f), 7f * Mathf.Sin(t * 5f));
            float lit = Mathf.Max(0f, 1f - (t - _flash) / 0.2f), storm = 0.30f * Ez(0.2f, 1.2f, t) + 0.26f * Ez(tShow + 2.4f, tShow + 3f, t) - 0.10f * Ez(tHit + 1.4f, tHit + 2.2f, t);
            _dark.SetColor("_Color", lit > 0f ? new Color(1f, 0.97f, 0.88f, 0.66f * lit) : new Color(0.09f, 0.07f, 0.24f, storm * (1f - off)));
            if (t > 0.6f && t < tEnd - 0.7f) { snow.transform.position = R(0f, 3.2f, 0f); if (!snow.isPlaying) snow.Play(); } else if (snow.isPlaying) snow.Stop();
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Perch(); she.Play("Wait", 0, ((t - tHold) / 2.8f) % 1f); Begs(t - tShow); }
            else if (t < tHit) Climbs(t - tGo);
            else if (t < tHit + LANDS) Breaks(t - tHit);
            else Sleeps(t - tHit - LANDS);
        }

        private void Perch() { roc.gameObject.SetActive(true); roc.SetPositionAndRotation(R(0f, 0.90f, -1.18f), Quaternion.LookRotation(ahead)); }

        private void Arrives()
        {
            if (Cue(0, true)) { air.transform.position = home + Vector3.up * 2f; air.PlayOneShot(wind, 1f); dust.transform.position = home; dust.Emit(12); }
            Over((t - 0.45f) / 1.25f);
            // Tap. Tap tap.
            float shake = (t > 0.95f ? Mathf.Exp(-9f * (t - 0.95f)) : 0f) + (t > 1.25f ? Mathf.Exp(-9f * (t - 1.25f)) : 0f) + (t > 1.42f ? Mathf.Exp(-9f * (t - 1.42f)) : 0f);
            egg.localRotation = Quaternion.Euler(0f, 0f, 13f * shake * Mathf.Sin(t * 60f));
            if (Cue(1, t > 0.95f)) Go(tap, egg.position, 1f);
            if (Cue(2, t > 1.25f)) Go(tap, egg.position, 1f);
            if (Cue(3, t > 1.42f)) Go(tap, egg.position, 1f);
            if (Cue(4, t > 1.62f)) { Go(hatch, egg.position, 1f); grit.transform.position = egg.position + Vector3.up * 0.35f; grit.Emit(12); }
            if (Cue(5, t > 1.95f)) Go(cheep, egg.position, 1f);
            Him("Hatch", (t - 0.86f) / 1.5f);
            chick.rotation = chick.rotation * Quaternion.Euler(0f, 0f, 13f * shake * Mathf.Sin(t * 60f));
            if (t > 2.0f)
            {
                float k = Mathf.Clamp01((t - 2.0f) / 0.82f), d = 1f - (1f - k) * (1f - k);
                Perch(); roc.position = Vector3.Lerp(R(0.6f, 6.5f, -5.5f), R(0f, 0.90f, -1.18f), d);
                she.Play("Land", 0, Mathf.Clamp01((t - 2.0f) / 1.6f) * 0.999f);
                if (Cue(6, t > 2.12f)) Go(flap, roc.position, 1f);
                if (Cue(7, t > 2.45f)) Go(flap, roc.position, 1f);
                if (Cue(8, t > 2.80f)) { Go(landed, roc.position, 1f); dust.transform.position = R(0f, 0.95f, -1.1f); dust.Emit(18); feathers.transform.position = R(0f, 2.6f, -1f); feathers.Emit(7); }
            }
            if (t < 0.92f) { float e = Ez(0f, 0.92f, t); eye = R(-1.6f + 0.5f * e, 3.7f - 0.8f * e, 4.6f); look = R(0f, 0.6f + 0.4f * e, 0.2f); fov = 64f; }
            else if (t < 2.05f) { float e = Ez(0.92f, 2.05f, t); eye = R(0.45f - 0.2f * e, 1.75f - 0.1f * e, 2.45f); look = R(0f, 1.18f + 0.18f * e, 0.35f); fov = 46f; }
            else { float e = Ez(2.05f, ARRIVES, t); eye = R(-0.5f + 0.5f * e, 1.5f, 5.3f); look = R(0f, 2.15f, -0.7f); fov = 74f; }
        }

        private void Shows(float s)
        {
            Perch();
            she.Play("Show", 0, s / 5.001f);
            if (_n < 9) { _n = 9; _beat = 0.5f; }
            if (s < 2.72f) Begs(s); else if (s < 3.95f) Him("Duck", (s - 2.72f) / 1.22f); else Begs(s);
            if (Cue(9, s > 2.05f)) Go(flap, roc.position + Vector3.up, 1f);
            if (Cue(10, s > 2.85f)) { Go(cry, roc.position + Vector3.up * 2.2f, 1f); _flash = t; feathers.transform.position = R(0f, 2.8f, -1f); feathers.Emit(12); }
            if (Cue(11, s > 3.35f)) _flash = t;
            if (s > 2.8f && s < 3.8f) { float a = Mathf.Repeat(t * 7.7f, 1f) * 2f - 1f; sparks.transform.position = R(a * 4.0f, 3.2f + 0.6f * Mathf.Abs(a), -1.2f); sparks.Emit(2); }
            if (s < 1.25f) { float e = Ez(0f, 1.25f, s); eye = R(1.15f - 0.2f * e, 1.75f, 3.5f - 0.1f * e); look = R(0f, 1.95f, -0.7f); fov = 60f; }
            else if (s < 2.15f) { eye = R(0.95f, 1.75f, 2.35f); look = R(-0.05f, 1.75f, -0.2f); fov = 56f; }
            else if (s < 4.05f) { float e = Ez(2.15f, 4.05f, s); eye = R(0f, 1.55f - 0.25f * e, 5.35f); look = R(0f, 2.35f, -0.7f); fov = 78f; roll = s > 2.85f && s < 3.7f ? 0.8f * Mathf.Sin(s * 60f) : 0f; }
            else { float e = Ez(4.05f, 5f, s); eye = R(-1.0f + 0.2f * e, 2.35f, 2.7f - 0.2f * e); look = R(0f, 2.85f, -0.85f); fov = 50f; roll = 0f; }
        }

        private void Climbs(float s)
        {
            if (_n < 12) _n = 12;
            roll = 0f;
            if (Cue(12, s > 0.48f)) { Go(flap, roc.position, 1f); dust.transform.position = R(0f, 0.95f, -1.1f); dust.Emit(16); feathers.transform.position = R(0f, 2.4f, -1f); feathers.Emit(8); }
            if (Cue(13, s > 0.88f)) Go(flap, roc.position, 0.8f);
            if (Cue(14, s > 1.22f)) Go(flap, roc.position, 0.5f);
            if (Cue(15, s > 1.62f)) Go(cheep, chick.position, 0.6f);
            float r = Mathf.Max(0f, s - 0.44f);
            roc.gameObject.SetActive(s < 1.9f);
            roc.SetPositionAndRotation(R(0f, 0.90f, -1.18f) + Vector3.up * (4.2f * r + 5.0f * r * r) + ahead * (1.6f * r), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 60f * r * r, 0f));
            if (s < 1.4f) she.Play("Rise", 0, s / 1.401f); else she.Play("Fly", 0, Mathf.Repeat((s - 1.4f) / 0.7f, 1f));
            if (s < 1.45f) Begs(s + 60f); else Him("Beg", 0.24f);
            // Somebody's knocking.
            for (int i = 0; i < 3; i++)
            {
                float at = 2.12f + 0.46f * i, since = s - at;
                if (Cue(16 + i, since > 0f)) { Go(knock, _at, 1f); Go(crackle, _at, 0.8f); grit.transform.position = _at + _face * 0.2f; grit.Emit(8 + 6 * i); cracks[i].gameObject.SetActive(true); }
                if (since > 0f)
                {
                    float pop = 1f + 0.35f * Mathf.Exp(-14f * since);
                    cracks[i].SetPositionAndRotation(_at, Quaternion.LookRotation(_face, _up)); cracks[i].localScale = Vector3.one * (_s * pop * Mathf.Min(1f, since / 0.05f));
                    if (i > 0) cracks[i - 1].gameObject.SetActive(false);
                }
            }
            if (s < 1.5f) { float e = Ez(0.4f, 1.5f, s); eye = R(-2.4f, 1.15f, 4.5f); look = R(0f, 2.2f + 3.6f * e, -0.8f); fov = 72f; }
            else if (s < 1.98f) { eye = R(0.42f, 1.60f, 2.5f); look = R(0f, 1.42f, 0.35f); fov = 44f; }
            else { float e = Ez(1.98f, ATTACKS, s), jar = 0f; for (int i = 0; i < 3; i++) { float since = s - 2.12f - 0.46f * i; if (since > 0f) jar += Mathf.Exp(-12f * since) * Mathf.Sin(since * 80f); } eye = Q(1.1f - 0.4f * e, 0.65f + 0.05f * jar, Mathf.Min(3.4f + 0.5f * girth, _far - 0.6f) - 0.3f * e); look = Q(0f, 2.1f + 0.95f * girth, -0.3f); fov = 76f - 6f * e; roll = 1.5f * jar; }
        }

        private void Breaks(float s)
        {
            float g = 0.8f + 0.3f * girth;
            if (Cue(19, true))
            {
                Go(smash, _at, 1f); _flash = t; for (int i = 0; i < 3; i++) cracks[i].gameObject.SetActive(false);
                hole.gameObject.SetActive(true); peck.gameObject.SetActive(true);
                blast.transform.position = marks[0] + Vector3.up * (1.2f * girth); blast.Emit(46); sparks.transform.position = marks[0] + Vector3.up * girth; sparks.Emit(40); grit.transform.position = _at + _face * 0.3f; grit.Emit(40);
                Vector3 r = Vector3.Cross(_up, _face);
                for (int i = 0; i < 8; i++)
                {
                    float a = i * 0.785f + 0.3f; Vector3 o = r * Mathf.Cos(a) + _up * Mathf.Sin(a);
                    _p[i] = _at + o * (0.75f * _s) + _face * 0.1f; _v[i] = o * (1.5f + 0.5f * (i % 3)) + _face * (2.2f + 0.7f * (i % 4)) + Vector3.up * 1.2f; shards[i].gameObject.SetActive(true);
                }
            }
            bool on = s < 0.13f || s > 0.19f && s < 0.31f || s > 0.38f && s < 0.44f || s > 0.62f && s < 0.68f;
            strike.gameObject.SetActive(on); strike.SetPositionAndRotation(marks[0], Quaternion.Euler(0f, Mathf.Floor(s * 9f) * 70f, 0f)); strike.localScale = new Vector3(g, _at.y / 5f - marks[0].y / 5f, g);
            if (Cue(20, s > 0.55f)) Go(tinkle, marks[0], 1f);
            Bits(s);
            // Out as far as she goes; a word with them; a look round at what she's done; and in again.
            float outs = Ez(0f, 0.10f, s) * (1f - Ez(1.02f, 1.28f, s)), wag = Mathf.Sin(Ez(0.55f, 1.0f, s) * Mathf.PI * 2f);
            peck.gameObject.SetActive(s < 1.32f);
            peck.SetPositionAndRotation(_at - _face * (2.3f * _s * (1f - outs)), Quaternion.LookRotation(_face, _up) * Quaternion.Euler(8f * Mathf.Sin(s * 30f) * Mathf.Exp(-4f * s) - 12f * Mathf.Abs(wag), 26f * wag, 9f * wag)); peck.localScale = Vector3.one * _s;
            float gape = Mathf.Max(1f - Ez(0.40f, 0.60f, s), 0.3f * Mathf.Abs(wag)); beakUp.localRotation = Quaternion.Euler(-16f * gape, 0f, 0f); beakDown.localRotation = Quaternion.Euler(24f * gape, 0f, 0f);
            float mend = Ez(1.40f, 1.52f, s) * 0.30f + Ez(1.74f, 1.84f, s) * 0.18f;
            hole.SetPositionAndRotation(_at, Quaternion.LookRotation(_face, _up)); hole.localScale = Vector3.one * (_s * (1f + 0.25f * Mathf.Exp(-10f * s) - mend) * (1f - Ez(LANDS - 0.16f, LANDS, s)));
            for (int i = 0; i < 2; i++)
            {
                float since = s - (i == 0 ? 1.42f : 1.76f);
                if (Cue(21 + i, since > 0f)) { Go(slap, _at, 1f); plasters[i].gameObject.SetActive(true); dust.transform.position = _at + _face * 0.2f; dust.Emit(4); }
                if (since > 0f) { plasters[i].SetPositionAndRotation(_at + _face * (0.16f + 0.03f * i), Quaternion.LookRotation(_face, _up) * Quaternion.Euler(0f, 0f, i == 0 ? 38f : -41f)); plasters[i].localScale = Vector3.one * (1.25f * _s * (1f + 0.5f * Mathf.Exp(-22f * since)) * (1f - Ez(LANDS - 0.16f, LANDS, s))); }
            }
            float jolt = 0.17f * Mathf.Exp(-4f * s) * Mathf.Sin(s * 66f), e = Ez(0.9f, 1.6f, s);
            roll = jolt * 15f;
            eye = Q(0.7f - 0.3f * e, 0.65f + 0.35f * e + jolt, Mathf.Min(3.1f + 0.5f * girth, _far - 0.6f)); look = Q(0f, 2.1f + 0.95f * girth + 0.45f * e, -0.3f); fov = 70f - 12f * e;
        }

        // Pieces of sky, coming down on the floor.
        private void Bits(float s)
        {
            float dt = Mathf.Min(Time.deltaTime, 0.05f), floor = marks[0].y + 0.05f;
            for (int i = 0; i < 8; i++)
            {
                if (!shards[i].gameObject.activeSelf) continue;
                _v[i] += Vector3.down * (9f * dt);
                _p[i] += _v[i] * dt;
                if (_p[i].y < floor)
                {
                    _p[i] += Vector3.up * (floor - _p[i].y);
                    _v[i] = new Vector3(_v[i].x * 0.5f, _v[i].y < -1.5f ? -_v[i].y * 0.32f : 0f, _v[i].z * 0.5f);
                }
                float lie = Mathf.Clamp01((_p[i].y - floor) / 0.4f), size = (0.75f + 0.12f * (i % 4)) * _s * (1f - Ez(1.5f + 0.05f * i, 2.0f + 0.05f * i, s));
                shards[i].SetPositionAndRotation(_p[i], Quaternion.Euler(Mathf.Lerp(-90f, 200f * s + 40f * i, lie), i * 57f, 170f * s * lie)); shards[i].localScale = Vector3.one * Mathf.Max(0.01f, size);
            }
        }

        private void Sleeps(float s)
        {
            roll = 0f;
            hole.gameObject.SetActive(false); peck.gameObject.SetActive(false); strike.gameObject.SetActive(false); plasters[0].gameObject.SetActive(false); plasters[1].gameObject.SetActive(false); for (int i = 0; i < 8; i++) shards[i].gameObject.SetActive(false);
            egg.localRotation = Quaternion.identity;
            if (Cue(23, true)) { air.transform.position = home; air.PlayOneShot(wind, 0.7f); feathers.transform.position = R(0.1f, 2.5f, 0.6f); feathers.Emit(3); }
            if (Cue(24, s > 0.55f)) Go(yawn, chick.position + Vector3.up * 0.6f, 1f);
            Over((s - 0.1f) / 1.3f);
            if (s < 0.4f) Him("Beg", 0f); else Him("Sleep", (s - 0.4f) / 2.0f);
            if (s < 2.3f) { float e = Ez(0f, 2.3f, s); eye = R(0.55f - 0.2f * e, 1.75f - 0.1f * e, 2.7f - 0.2f * e); look = R(0f, 1.32f - 0.12f * e, 0.35f); fov = 46f; }
            else { float e = Ez(2.3f, GOES, s); eye = R(-0.7f, 2.2f, 4.6f); look = R(0f, 0.9f, 0.2f); fov = 54f; }
        }

        // A minion's: she can't have been far off.
        private void Peck()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit, s = 0.45f;
            if (Cue(0, true)) { Go(knock, _at, 0.6f); cracks[0].gameObject.SetActive(true); }
            if (Cue(1, k > 0.5f)) { Go(knock, _at, 0.6f); cracks[0].gameObject.SetActive(false); cracks[1].gameObject.SetActive(true); }
            Vector3 at = marks[0] + Vector3.up * 3.1f;
            for (int i = 0; i < 2; i++) { cracks[i].SetPositionAndRotation(at, Quaternion.LookRotation(_face, _up)); cracks[i].localScale = Vector3.one * (s * (1f - Ez(0.1f, 0.4f, after))); }
            if (Cue(2, after >= 0f)) { Go(crackle, at, 1f); sparks.transform.position = marks[0] + Vector3.up; sparks.Emit(14); grit.transform.position = at; grit.Emit(10); }
            strike.gameObject.SetActive(after >= 0f && (after < 0.1f || after > 0.16f && after < 0.24f)); strike.SetPositionAndRotation(marks[0], Quaternion.identity); strike.localScale = new Vector3(0.5f, 0.62f, 0.5f);
        }
    }
}
