using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Grove Stag: a tree with tenants (Tools/blender/spells/grove_stag.py, Editor/Spells/GroveStagBuilder.cs).
    ///   arrival   a deep wood; a hummock with a small oak on it, where four birds have built; it opens an eye, and gets up
    ///   display   the yellow one comes down to have a word with him, on the end of his nose, and is sneezed home; he paws the ground; he bells
    ///   attack    they hold on. We run alongside, with the wood going by between
    ///   result    under them, and up; and an oak's first year comes up all round them at once
    ///   exit      he walks back to where he was; turns out his knees; lies down; and it's a tree
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class GroveStag : UdonSharpBehaviour
    {
        public const int CARD = 142;
        public const float ARRIVES = 3.4f, ATTACKS = 2.7f, LANDS = 1.9f, GOES = 3.6f, QUICK = 0.8f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform wood, floor, stone, stag, head, antlers, shoots;
        public Transform[] trunks, caps, birds, wingL, wingR, poles, shoot;
        public Animator he;
        public Renderer shadow;
        public ParticleSystem leaves, dust, breath, motes, chirps, stars, soil;
        public AudioSource fx, air;
        public AudioClip birdsong, peck, fuss, groan, creak, snort, paw, bells, gallop, rush, toss, grow, cheer, sigh;

        private Vector3 _x, _to, _side, _sits;
        private Vector3[] _perch = new Vector3[4];
        private float _far, _run;
        private bool _known;
        private int _n;
        private Material _dim;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-4.5f * v) * Mathf.Cos(v * 9f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= _far;
            _side = Vector3.Cross(Vector3.up, _to);
            _run = Mathf.Max(0.5f, _far - 1.75f - 0.75f * girth);
            _sits = _x * 0.75f + ahead * 0.66f;
            if (!_known) { _known = true; for (int i = 0; i < 4; i++) _perch[i] = birds[i].localPosition; }
            if (_dim == null) _dim = shadow.material;
            _n = 0; roll = 0f;
            wood.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); wood.gameObject.SetActive(!small);
            stag.gameObject.SetActive(!small); stag.localScale = Vector3.one;
            shadow.gameObject.SetActive(!small); shadow.transform.position = home;
            shoots.gameObject.SetActive(false);
            for (int i = 0; i < poles.Length; i++) poles[i].gameObject.SetActive(false);
            he.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private void Wood()
        {
            float off = Ez(tEnd - 0.5f, tEnd - 0.03f, t), g = Ez(0f, 0.35f, t) * (1f - off);
            wood.localScale = Vector3.one * Mathf.Max(0.01f, g);
            stag.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0.05f, 0.5f, t) * (1f - off));
            for (int i = 0; i < 6; i++) trunks[i].localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.08f - 0.08f * i) / 0.8f)), 1f);
            for (int i = 0; i < caps.Length; i++) caps[i].localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.5f - 0.04f * i) / 0.4f));
            stone.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.45f) / 0.6f));
            _dim.SetColor("_Color", new Color(0.10f, 0.16f, 0.08f, 0.40f * Ez(0.1f, 0.9f, t) * (1f - off)));
            if (t > 0.5f && t < tEnd - 0.8f && Mathf.Repeat(t * 4f, 1f) < 0.12f) { leaves.transform.position = R(2f * Mathf.Sin(t * 5f), 3.8f, 1.6f * Mathf.Cos(t * 3.7f)); leaves.Emit(1); }
        }

        private void Stag(string clip, float k, Vector3 at, Vector3 facing) { stag.SetPositionAndRotation(at + Vector3.up * 0.11f, Quaternion.LookRotation(facing)); he.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }

        // hold: they've got hold of whatever there is (0-1); glad: they're all very pleased
        private void Tenants(float hold, float glad)
        {
            for (int i = 0; i < 4; i++)
            {
                float hop = Mathf.Abs(Mathf.Sin(t * (3.1f + 0.4f * i) + i * 1.7f)), peek = Mathf.Sin(t * 0.9f + i * 1.9f);
                birds[i].localPosition = _perch[i] + Vector3.up * (0.035f * hop * (1f - hold) + 0.07f * glad * Mathf.Abs(Mathf.Sin(t * 11f + i))) + Vector3.forward * (0.03f * peek * (1f - hold));
                birds[i].localRotation = Quaternion.Euler(-46f * hold + 5f * hold * Mathf.Sin(t * 47f + i), 40f * peek * (1f - hold), 7f * hold * Mathf.Sin(t * 53f + i * 2f));
                float w = 14f * hop * (1f - hold) + 62f * hold + 9f * hold * Mathf.Sin(t * 61f + i) + 60f * glad * Mathf.Abs(Mathf.Sin(t * 26f + i));
                wingL[i].localRotation = Quaternion.Euler(0f, 0f, -w); wingR[i].localRotation = Quaternion.Euler(0f, 0f, w);
            }
        }

        public void Play()
        {
            if (small) { Butt(); return; }
            Wood();
            if (t < tShow) Arrives();
            else if (t < tHold) Stands(t - tShow);
            else if (t < tGo) { Stag("Wait", ((t - tHold) / 2.8f) % 1f, home, _sits); Tenants(0f, 0f); }
            else if (t < tHit) Charges(t - tGo);
            else if (t < tHit + LANDS) Tosses(t - tHit);
            else Settles(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, true)) { air.transform.position = home + Vector3.up * 2f; air.PlayOneShot(birdsong, 1f); Go(grow, home, 0.9f); motes.transform.position = R(0f, 1.5f, 0f); motes.Play(); }
            if (Cue(1, t > 0.75f)) Go(peck, antlers.position, 1f);
            if (Cue(2, t > 1.25f)) Go(groan, stag.position + Vector3.up, 1f);
            if (Cue(3, t > 1.75f)) { Go(creak, stag.position, 1f); chirps.transform.position = antlers.position + Vector3.up * 0.6f; chirps.Emit(5); }
            if (Cue(4, t > 2.85f)) { Go(fuss, antlers.position, 1f); leaves.transform.position = antlers.position + Vector3.up * 0.6f; leaves.Emit(16); }
            if (t < 1.2f) Stag("Lie", Mathf.Repeat(t / 2.4f, 1f), home, _sits); else Stag("GetUp", (t - 1.2f) / 2.2f, home, _sits);
            float jolt = Ez(1.5f, 1.8f, t) * (1f - Ez(2.5f, 2.7f, t)) * 0.5f + Ez(2.8f, 2.9f, t) * (1f - Ez(3.25f, 3.4f, t));
            Tenants(jolt, 0f);
            if (t < 0.85f) { float e = Ez(0f, 0.85f, t); eye = R(1.0f - 0.4f * e, 1.3f, 4.8f); look = R(0.1f, 1.0f, 0f); fov = 64f; }
            else if (t < 1.42f) { eye = R(0.75f, 1.55f, 2.7f); look = R(0.40f, 1.42f, 0.35f); fov = 46f; }
            else { float e = Ez(1.42f, ARRIVES, t); eye = R(1.0f - 0.3f * e, 1.15f, 4.0f + 0.7f * e); look = R(0.25f, 1.15f + 0.65f * e, 0.2f); fov = 56f + 6f * e; }
        }

        private void Stands(float s)
        {
            if (_n < 5) _n = 5;
            Stag("Stand", s / 5.001f, home, _sits);
            Tenants(s > 2.15f && s < 2.5f ? 0.8f : 0f, 0f);
            // The yellow one.
            Vector3 nose = head.position + head.rotation * new Vector3(0f, 0.035f, 0.43f), sill = antlers.position + antlers.rotation * _perch[2];
            float down = Ez(0.85f, 1.18f, s), back = Mathf.Clamp01((s - 2.18f) / 0.42f);
            if (down > 0f && back < 1f)
            {
                Vector3 p = Vector3.Lerp(sill, nose, down) + Vector3.up * (0.22f * Mathf.Sin(down * Mathf.PI));
                if (back > 0f) p = Vector3.Lerp(nose, sill, back) + head.forward * (0.75f * Mathf.Sin(back * Mathf.PI)) + Vector3.up * (0.35f * Mathf.Sin(back * Mathf.PI));
                birds[2].position = p; birds[2].rotation = Quaternion.LookRotation(back > 0f ? head.forward : down < 1f ? nose - sill : -head.forward + Vector3.up * 0.2f) * Quaternion.Euler(back > 0f ? 900f * back : 0f, 0f, down >= 1f && back <= 0f ? 14f * Mathf.Sin(s * 5f) : 0f);
                float w = down < 1f || back > 0f ? 60f * Mathf.Sin(t * 60f) : 6f; wingL[2].localRotation = Quaternion.Euler(0f, 0f, -w); wingR[2].localRotation = Quaternion.Euler(0f, 0f, w);
            }
            if (Cue(5, s > 1.25f)) { Go(fuss, nose, 0.8f); chirps.transform.position = nose + Vector3.up * 0.2f; chirps.Emit(2); }
            if (Cue(6, s > 2.16f)) { Go(snort, nose, 1f); breath.transform.SetPositionAndRotation(nose, Quaternion.LookRotation(head.forward)); breath.Emit(12); }
            if (Cue(7, s > 2.98f)) { Go(paw, stag.position, 1f); soil.transform.position = stag.position + stag.forward * 0.35f + Vector3.up * 0.1f; soil.Emit(9); breath.transform.SetPositionAndRotation(nose, Quaternion.LookRotation(head.forward - Vector3.up)); breath.Emit(6); }
            if (Cue(8, s > 3.53f)) { Go(paw, stag.position, 1f); soil.transform.position = stag.position + stag.forward * 0.35f + Vector3.up * 0.1f; soil.Emit(9); breath.transform.SetPositionAndRotation(nose, Quaternion.LookRotation(head.forward - Vector3.up)); breath.Emit(6); }
            if (Cue(9, s > 4.25f)) { Go(bells, nose, 1f); breath.transform.SetPositionAndRotation(nose, Quaternion.LookRotation(head.forward)); breath.Emit(8); }
            Vector3 f = stag.forward, r = stag.right;
            if (s < 0.95f) { eye = R(0.7f, 1.35f, 4.7f); look = R(0.2f, 1.75f, 0.2f); fov = 62f; }
            else if (s < 2.55f) { float e = Ez(0.95f, 2.55f, s); eye = stag.position + f * (2.75f - 0.1f * e) - r * 0.95f + Vector3.up * 1.75f; look = stag.position + f * 1.05f + Vector3.up * 1.82f; fov = 42f; }
            else if (s < 3.95f) { eye = stag.position + f * 2.4f - r * 1.75f + Vector3.up * 0.55f; look = stag.position + f * 0.7f + Vector3.up * 0.95f; fov = 58f; }
            else { float e = Ez(3.95f, 5f, s); eye = R(1.2f - 0.4f * e, 0.95f, 4.6f); look = R(0.3f, 1.85f, 0.2f); fov = 64f; }
        }

        private float Gone(float s) { float u = Mathf.Clamp01((s - 0.22f) / (ATTACKS - 0.42f - 0.22f)); return _run * u * (0.42f + 0.58f * u); }

        private void Charges(float s)
        {
            if (_n < 10) _n = 10;
            if (Cue(10, s > 0.16f)) { Go(gallop, home, 1f); }
            if (Cue(11, s > 0.75f)) { air.transform.position = home + _to * 2f; air.PlayOneShot(rush, 1f); }
            if (Cue(12, s > 0.9f)) Go(fuss, antlers.position, 1f);
            float gone = Gone(s), hit = ATTACKS - 0.42f;
            Vector3 at = home + _to * gone;
            if (s < hit) Stag("Gallop", Mathf.Repeat(gone / 1.9f, 1f), at, Vector3.Slerp(_sits, _to, Ez(0f, 0.28f, s)));
            else Stag("Toss", (s - hit) / 1.4f, at + _to * (0.25f * (s - hit) / 0.42f), _to);
            Tenants(Ez(0.1f, 0.3f, s), 0f);
            if (s > 0.25f && Mathf.Repeat(gone * 1.3f, 1f) < 0.22f) { soil.transform.position = at + Vector3.up * 0.1f; soil.Emit(2); dust.transform.position = at + Vector3.up * 0.15f; dust.Emit(1); }
            if (Mathf.Repeat(t * 9f, 1f) < 0.35f) { leaves.transform.position = antlers.position; leaves.Emit(1); }
            // The rest of the wood, getting out of his way: five more trunks, between him and us.
            for (int i = 0; i < poles.Length; i++)
            {
                float d = 0.55f + 1.15f * i, up = Ez(0.40f + 0.10f * i, 0.72f + 0.10f * i, s) * (1f - Ez(1.95f, 2.25f, s));
                poles[i].gameObject.SetActive(up > 0.01f); poles[i].SetPositionAndRotation(home + _to * d + _side * (i % 2 == 0 ? 1.45f : 1.75f), Quaternion.Euler(0f, i * 70f, 0f)); poles[i].localScale = new Vector3(0.46f + 0.10f * (i % 3), up, 0.46f + 0.10f * (i % 3));
            }
            if (s < 0.62f) { eye = home + _to * 3.0f - _side * 1.2f + Vector3.up * 0.55f; look = home + _to * 0.5f + Vector3.up * 1.1f; fov = 62f; }
            else if (s < 1.98f) { eye = at + _side * 4.3f + _to * 0.35f + Vector3.up * 1.05f; look = at + _to * 0.55f + Vector3.up * 1.15f; fov = 54f; roll = 1.2f * Mathf.Sin(s * 24f); }
            else { roll = 0f; Beside(0f, 0f); }
        }

        private void Beside(float e, float jolt) { eye = marks[0] - _to * (1.6f + 0.5f * girth) - _side * (2.6f + 0.6f * girth - 0.4f * e) + Vector3.up * (0.9f + 0.25f * girth + jolt); look = marks[0] - _to * 0.75f + Vector3.up * (1.05f * girth + 0.25f); fov = 66f; }

        private void Tosses(float s)
        {
            Vector3 at = home + _to * (_run + 0.25f);
            Stag("Toss", 0.30f + s / 1.4f, at, _to);
            if (Cue(13, true)) { Go(toss, marks[0] + Vector3.up, 1f); stars.transform.position = marks[0] + Vector3.up * (1.2f * girth); stars.Emit(14); leaves.transform.position = marks[0] + Vector3.up * girth; leaves.Emit(46); dust.transform.position = marks[0] + Vector3.up * 0.2f; dust.Emit(14); }
            if (Cue(14, s > 0.35f)) { Go(grow, marks[0], 1f); shoots.gameObject.SetActive(true); soil.transform.position = marks[0] + Vector3.up * 0.1f; soil.Emit(24); }
            if (Cue(15, s > 0.75f)) { Go(cheer, antlers.position, 1f); chirps.transform.position = antlers.position + Vector3.up * 0.7f; chirps.Emit(9); }
            Tenants(1f - Ez(0.35f, 0.65f, s), Ez(0.7f, 0.85f, s) * (1f - Ez(1.6f, 1.8f, s)));
            float off = 1f - Ez(LANDS - 0.32f, LANDS - 0.02f, s);
            shoots.SetPositionAndRotation(marks[0], Quaternion.LookRotation(_to)); shoots.localScale = Vector3.one * ((0.70f + 0.36f * girth) * Mathf.Max(0.01f, off));
            for (int i = 0; i < 6; i++) { float k = Up((s - 0.35f - 0.05f * i) / 0.55f); shoot[i].localScale = new Vector3(0.6f + 0.4f * k, Mathf.Max(0.001f, k), 0.6f + 0.4f * k); shoot[i].localRotation = Quaternion.Euler(4f * Mathf.Sin(t * 2.6f + i), 90f * (1f - Mathf.Clamp01(k)), 4f * Mathf.Sin(t * 2.2f + i * 2f)); }
            float jolt = 0.13f * Mathf.Exp(-5f * s) * Mathf.Sin(s * 66f); roll = jolt * 15f;
            Beside(Ez(0f, LANDS, s), jolt);
        }

        private void Settles(float s)
        {
            roll = 0f; shoots.gameObject.SetActive(false);
            float u = Mathf.Clamp01(s / 1.15f);
            Vector3 from = R(-1.0f, 0f, 1.15f);
            if (s < 1.15f) Stag("Walk", Mathf.Repeat(u * 1.6f, 1f), Vector3.Lerp(from, home, u), Vector3.Slerp(home - from, _sits, Ez(0.35f, 1f, u))); else Stag("Down", (s - 1.15f) / 1.8f, home, _sits);
            Tenants(Ez(1.5f, 1.7f, s) * (1f - Ez(2.3f, 2.5f, s)) * 0.6f, 0f);
            if (Cue(16, s > 1.45f)) Go(creak, stag.position, 0.9f);
            if (Cue(17, s > 2.45f)) { Go(sigh, stag.position + Vector3.up, 1f); breath.transform.SetPositionAndRotation(head.position + head.forward * 0.45f, Quaternion.LookRotation(head.forward)); breath.Emit(5); dust.transform.position = stag.position + Vector3.up * 0.1f; dust.Emit(8); }
            if (Cue(18, s > GOES - 0.5f)) motes.Stop();
            if (s < 1.2f) { eye = R(0.9f, 1.2f, 4.5f); look = R(0f, 1.45f, 0.3f); fov = 62f; }
            else { float e = Ez(1.2f, GOES - 0.5f, s); eye = R(0.9f - 0.2f * e, 1.2f + 0.25f * e, 4.5f - 1.2f * e); look = R(0.05f + 0.25f * e, 1.45f - 0.2f * e, 0.3f); fov = 62f - 10f * e; }
        }

        // A minion's: the oak, without the stag.
        private void Butt()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit;
            if (Cue(0, true)) Go(rush, home, 0.6f);
            if (after < 0f && Mathf.Repeat(t * 24f, 1f) < 0.5f) { soil.transform.position = Vector3.Lerp(home, marks[0], k) + Vector3.up * 0.1f; soil.Emit(2); leaves.transform.position = soil.transform.position + Vector3.up * 0.5f; leaves.Emit(1); }
            if (Cue(1, after >= 0f)) { Go(toss, marks[0], 0.6f); shoots.gameObject.SetActive(true); leaves.transform.position = marks[0] + Vector3.up; leaves.Emit(14); stars.transform.position = marks[0] + Vector3.up; stars.Emit(5); }
            if (after >= 0f) { shoots.SetPositionAndRotation(marks[0], Quaternion.identity); shoots.localScale = Vector3.one * (0.62f * Up(after / 0.3f) * (1f - Ez(0.4f, 0.58f, after)) + 0.001f); for (int i = 0; i < 6; i++) { shoot[i].localScale = Vector3.one; shoot[i].localRotation = Quaternion.identity; } }
        }
    }
}
