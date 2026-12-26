using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Grave Ghast: a funeral, and a party (Tools/blender/spells/grave_ghast.py, Editor/Spells/GraveGhastBuilder.cs).
    ///   arrival   a churchyard at the bad end of the evening. The gate; eight small mourners, in step; a coffin
    ///   display   and then the band strikes up. They can't help it. Nor can whoever's inside
    ///   attack    out, and along the floor, with its arms in front of it
    ///   result    four long tears, and what comes out of them goes up its sleeves
    ///   exit      back in the box. Hats. And away they go with it, if anything rather better than before
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class GraveGhast : UdonSharpBehaviour
    {
        public const int CARD = 149;
        public const float ARRIVES = 3.5f, ATTACKS = 2.6f, LANDS = 1.8f, GOES = 4.0f, QUICK = 0.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform yard, stone, gateL, gateR, tree, coffin, lid, ghast, claws;
        public Transform[] slabs, mourners, hands;
        public Animator[] dances;
        public Animator haunts;
        public Renderer night;
        public ParticleSystem fog, wisps, stream, notes, bangs, sparks;
        public AudioSource fx, air;
        public AudioClip gate, band, march, knock, lids, moan, glide, swipe, drain, squeak;

        private Vector3 _x, _to, _side, _at;
        private float _far;
        private int _n;
        private Material _dim;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to);
            if (_dim == null) _dim = night.material;
            _n = 0; roll = 0f; air.volume = 1f;
            yard.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); yard.gameObject.SetActive(!small); coffin.gameObject.SetActive(!small); night.gameObject.SetActive(!small); night.transform.position = home;
            for (int i = 0; i < 8; i++) { mourners[i].gameObject.SetActive(!small); dances[i].speed = 0f; }
            ghast.gameObject.SetActive(false); claws.gameObject.SetActive(false); haunts.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t); }

        private void Yard()
        {
            float off = Off(); yard.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * off); stone.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.25f) / 0.6f)), 1f); tree.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.2f) / 0.7f));
            for (int i = 0; i < slabs.Length; i++) { slabs[i].localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.3f - 0.07f * i) / 0.5f)), 1f); slabs[i].localRotation = Quaternion.Euler(0f, 0f, 14f * (1f - Up((t - 0.3f - 0.07f * i) / 0.9f))); }
            _dim.SetColor("_Color", new Color(0.05f, 0.05f, 0.14f, 0.66f * Ez(0.05f, 0.7f, t) * off));
            if (off >= 1f && Mathf.Repeat(t * 7f, 1f) < 0.14f) { fog.transform.position = R(2.2f * Mathf.Sin(t * 5.1f), 0.12f, 1.7f * Mathf.Cos(t * 3.7f)); fog.Emit(1); }
            float open = 96f * Ez(0.55f, 1.35f, t) + 5f * Mathf.Sin(t * 1.9f) * Ez(1.35f, 2f, t); gateL.localRotation = Quaternion.Euler(0f, open, 0f); gateR.localRotation = Quaternion.Euler(0f, -open, 0f);
        }

        // All eight: the middle of them, which way the box points, which way they do.
        private void Bearers(string clip, float k, Vector3 mid, Vector3 along, Vector3 face, float lag, float s)
        {
            Vector3 across = Vector3.Cross(Vector3.up, along); Quaternion q = Quaternion.LookRotation(face);
            for (int i = 0; i < 8; i++)
            {
                mourners[i].gameObject.SetActive(s > 0.02f); mourners[i].SetPositionAndRotation(mid + along * (-0.57f + 0.38f * (i % 4)) + across * (i < 4 ? 0.17f : -0.17f), q); mourners[i].localScale = Vector3.one * Mathf.Max(0.02f, s);
                float u = k - lag * (i % 4); dances[i].Play(clip, 0, Mathf.Repeat(u + 8f, 1f) * 0.999f);
            }
        }
        // The box, on all those hands. tossed: how far up off them, and how far round.
        private void Box(Vector3 along, float tossed, float round, float open, float s)
        {
            Vector3 m = Vector3.zero, a = Vector3.zero, b = Vector3.zero; for (int i = 0; i < 16; i++) { m += hands[i].position; if ((i / 2) % 4 < 2) a += hands[i].position; else b += hands[i].position; }
            m /= 16f; Vector3 d = b / 8f - a / 8f; d = d.sqrMagnitude > 0.01f ? d.normalized : along; if (Vector3.Dot(d, along) < 0f) d = -d;
            _at = m + Vector3.up * (0.035f + tossed); coffin.SetPositionAndRotation(_at, Quaternion.LookRotation(d) * Quaternion.Euler(0f, 0f, round)); coffin.localScale = Vector3.one * Mathf.Max(0.02f, s); lid.localRotation = Quaternion.Euler(0f, 0f, open);
        }
        private void Ghast(string clip, float k, Vector3 at, Vector3 face, float s, float stretch) { ghast.gameObject.SetActive(s > 0.03f); ghast.SetPositionAndRotation(at, Quaternion.LookRotation(face)); ghast.localScale = new Vector3(s, s * stretch, s); haunts.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }

        public void Play()
        {
            if (small) { Swat(); return; }
            Yard();
            if (t < tShow) Arrives();
            else if (t < tHold) Dances(t - tShow);
            else if (t < tGo) { float w = t - tHold; Bearers("Vamp", w, R(0f, 0.09f, 1.45f), _x, ahead, 0f, 1f); Box(-_x, 0f, 0f, 104f, 1f); Ghast("Nod", (w / 1.5f) % 1f, _at + Vector3.up * 0.12f, ahead, 0.8f, 1f); }
            else if (t < tHit) Glides(t - tGo);
            else if (t < tHit + LANDS) Tears(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, true)) { air.transform.position = R(0f, 1f, -2f); air.PlayOneShot(gate, 1f); }
            if (Cue(1, t > 1.0f)) Go(march, R(0f, 0.3f, -2.4f), 1f);
            if (Cue(2, t > 2.62f)) Go(march, R(-0.5f, 0.3f, 1.4f), 1f);
            if (t < 2.5f) { float u = Mathf.Clamp01((t - 0.85f) / 1.65f); Bearers("Carry", t, R(0f, 0.06f, Mathf.Lerp(-3.7f, -2.45f, u)), ahead, ahead, 0f, Ez(0.8f, 0.95f, t)); Box(ahead, 0f, 0f, 0f, Ez(0.8f, 0.95f, t)); }
            else { float u = Mathf.Clamp01((t - 2.5f) / 0.95f); Bearers(u < 1f ? "Carry" : "Tip", u < 1f ? t : 0f, R(Mathf.Lerp(-1.05f, 0f, u), 0.09f, 1.45f), _x, u < 1f ? _x : ahead, 0f, 1f); if (u >= 1f) Bearers("Vamp", 0f, R(0f, 0.09f, 1.45f), _x, ahead, 0f, 1f); Box(-_x, 0f, 0f, 0f, 1f); }
            if (t < 1.0f) { float e = Ez(0f, 1f, t); eye = R(-0.8f + 0.3f * e, 1.65f - 0.2f * e, 4.8f); look = R(0f, 0.75f, -0.5f); fov = 62f; }
            else if (t < 2.5f) { float e = Ez(1f, 2.5f, t); eye = R(0.46f, 0.40f + 0.05f * e, -1.50f); look = R(-0.06f, 0.66f, -2.9f + 0.3f * e); fov = 62f; }
            else { eye = R(-0.25f, 0.62f, 3.65f); look = R(-0.1f, 0.62f, 1.4f); fov = 52f; }
        }

        private void Dances(float s)
        {
            if (_n < 3) _n = 3;
            if (Cue(3, true)) { air.transform.position = R(0f, 1f, 1.4f); air.PlayOneShot(band, 1f); }
            if (Cue(4, s > 3.02f)) { bangs.transform.position = _at; bangs.Emit(2); }
            if (Cue(5, s > 3.62f)) { Go(knock, _at, 0.9f); }
            if (Cue(6, s > 4.02f)) Go(lids, _at, 1f);
            if (Cue(7, s > 4.12f)) { Go(moan, _at, 1f); Go(squeak, _at, 0.8f); for (int i = 0; i < 4; i++) { wisps.transform.position = _at + _x * (0.4f * (i - 1.5f)) + Vector3.up * 0.3f; wisps.Emit(3); } }
            Vector3 mid = R(0f, 0.09f, 1.45f);
            // One bar to think about it.
            if (s < 0.5f) Bearers("Vamp", 0f, mid, _x, ahead, 0f, 1f); else if (s < 1f) Bearers("Vamp", s - 0.5f, mid, _x, ahead, 0f, 1f); else if (s < 4.1f) Bearers("Groove", (s - 1f) / 2f, mid, _x, ahead, s > 2f && s < 3f ? 0.06f : 0f, 1f); else Bearers("Fright", 0.9f, mid, _x, ahead, 0f, 1f);
            if (s >= 4.1f) for (int i = 0; i < 8; i++) dances[i].Play(s < 4.75f ? "Fright" : "Vamp", 0, s < 4.75f ? Mathf.Clamp01((s - 4.1f) / 1.1f) * 0.999f : Mathf.Repeat(s - 5f + 1f, 1f) * 0.999f);
            if (s < 4.1f || s >= 4.75f) { float u = Mathf.Clamp01((s - 3.0f) / 0.62f), peep = s < 3.0f ? 9f * Mathf.Max(0f, Mathf.Sin((s - 1.5f) * 2f * Mathf.PI)) * Ez(1.4f, 1.6f, s) : 0f; Box(-_x, u < 1f ? 1.05f * 4f * u * (1f - u) : 0f, 360f * u, s > 4.1f ? 104f : peep, 1f); }
            else { coffin.position = _at + Vector3.up * (0.03f * Mathf.Sin(s * 30f) * (4.75f - s)); lid.localRotation = Quaternion.Euler(0f, 0f, 104f * Up((s - 4.05f) / 0.4f)); }
            if (s > 1f && s < 4f && Mathf.Repeat(s * 4f, 1f) < 0.12f) { notes.transform.position = _at + _x * (0.7f * Mathf.Sin(s * 9f)) + Vector3.up * 0.4f; notes.Emit(1); }
            if (s > 4.12f) { float k = (s - 4.12f) / 0.88f; Ghast("Rise", Mathf.Lerp(0.30f, 1f, k), _at + Vector3.up * 0.12f, ahead, 0.8f * Ez(0f, 0.45f, k), 1f + 0.35f * Mathf.Sin(k * Mathf.PI)); }
            if (s < 1f) { float e = Ez(0f, 1f, s); eye = R(-0.25f + 0.2f * e, 0.62f, 3.65f - 0.35f * e); look = R(-0.05f, 0.64f, 1.4f); fov = 52f; }
            else if (s < 2f) { eye = R(-0.95f, 0.38f, 2.75f); look = R(0.05f, 0.66f, 1.45f); fov = 58f; }
            else if (s < 3f) { float e = s - 2f; eye = R(1.35f - 0.3f * e, 1.35f, 3.35f); look = R(0f, 0.72f, 1.4f); fov = 48f; }
            else if (s < 4f) { eye = R(0f, 0.55f, 4.1f); look = R(0f, 1.0f, 1.4f); fov = 54f; }
            else { float e = Ez(4f, 5f, s); eye = R(0.45f, 0.75f, 4.15f + 0.2f * e); look = R(0f, 1.0f + 0.4f * e, 1.4f); fov = 56f; }
        }

        private Vector3 Trail(float u) { Vector3 a = R(0f, 1.15f, 1.7f), b = marks[0] - _to * (1.05f + 0.35f * girth); b.y = home.y + 0.05f; Vector3 p = Vector3.Lerp(a, b, u); p.y = Mathf.Lerp(a.y, b.y, Ez(0f, 0.28f, u)) + 0.05f * Mathf.Sin(u * 14f); return p + _side * (0.8f * Mathf.Sin(u * 6.6f) * (1f - u)); }

        private void Glides(float s)
        {
            if (_n < 8) _n = 8; air.volume = Mathf.Max(0f, air.volume - 0.04f);
            Bearers("Vamp", s, R(0f, 0.09f, 1.45f), _x, ahead, 0f, 1f); Box(-_x, 0f, 0f, 104f, 1f);
            if (Cue(8, s > 0.10f)) Go(glide, ghast.position + Vector3.up, 1f);
            if (Cue(9, s > 1.62f)) Go(moan, ghast.position + Vector3.up, 0.9f);
            float from = 0.34f, hit = ATTACKS - 0.46f, u = Mathf.Clamp01((s - from) / (hit - from)), k = u * u * (1.6f - 0.6f * u);
            if (s < from) Ghast("Rise", Mathf.Lerp(1f, 0.72f, s / from), _at + Vector3.up * 0.12f, Vector3.Slerp(ahead, _to, s / from), 0.8f, 1f);
            else if (s < hit) { Vector3 p = Trail(k), d = Trail(Mathf.Min(1f, k + 0.03f)) - Trail(Mathf.Max(0f, k - 0.03f)); d.y = 0f; Ghast("Glide", Mathf.Repeat(s / 0.9f, 1f), p, d.sqrMagnitude > 0.001f ? d : _to, 0.8f + 0.25f * u, 1f); if (Mathf.Repeat(t * 24f, 1f) < 0.6f) { fog.transform.position = p + Vector3.up * 0.1f; fog.Emit(1); wisps.transform.position = p + Vector3.up * 0.5f; wisps.Emit(1); } }
            else Ghast("Swipe", (s - hit) / 1.1f, Trail(1f), _to, 0.95f + 0.10f * girth, 1f);
            if (s < 0.75f) { eye = R(0.55f, 0.85f, 4.5f); look = R(0f, 1.25f, 1.5f); fov = 58f; }
            else if (s < 1.75f) { Vector3 p = Trail(k); eye = p + _side * 2.7f + _to * (0.9f - 0.8f * u) + Vector3.up * 0.55f; look = p + _to * 0.35f + Vector3.up * 0.50f; fov = 58f; roll = 3f * Mathf.Sin(s * 5f); }
            else Beside(0f, 0f);
        }

        private void Beside(float e, float jolt) { roll = jolt * 14f; eye = marks[0] - _to * (1.7f + 0.55f * girth) + _side * (2.7f + 0.6f * girth - 0.4f * e) + Vector3.up * (0.9f + 0.22f * girth + jolt); look = marks[0] - _to * 0.75f + Vector3.up * (0.8f * girth + 0.2f); fov = 62f; }

        private void Tears(float s)
        {
            Bearers("Vamp", s, R(0f, 0.09f, 1.45f), _x, ahead, 0f, 1f); Box(-_x, 0f, 0f, 104f, 1f);
            if (Cue(10, true) || _n < 11) { _n = 11; Go(swipe, marks[0] + Vector3.up, 1f); sparks.transform.position = marks[0] - _to * (0.4f * girth) + Vector3.up * girth; sparks.Emit(18); }
            if (Cue(11, s > 0.28f)) Go(drain, marks[0] + Vector3.up, 1f);
            Vector3 p = Trail(1f) - _to * (0.35f * Ez(0.35f, 0.9f, s)); if (s < 0.64f) Ghast("Swipe", (0.46f + s) / 1.1f, p, _to, 0.95f + 0.10f * girth, 1f); else Ghast("Lurk", Mathf.Repeat((s - 0.64f) / 2.6f, 1f), p, _to, 0.95f + 0.10f * girth + 0.12f * Ez(0.5f, 1.4f, s), 1f);
            float c = Mathf.Clamp01(s / 0.10f) * (1f - Ez(0.35f, 0.7f, s)); claws.gameObject.SetActive(c > 0.02f); claws.SetPositionAndRotation(marks[0] - _to * (0.42f * girth + 0.12f) + Vector3.up * (0.95f * girth), Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, 0f, -34f)); claws.localScale = new Vector3(1f + 0.3f * s, Mathf.Clamp01(s / 0.10f), Mathf.Max(0.02f, c)) * (0.75f + 0.45f * girth);
            // It's got quite big sleeves.
            if (s > 0.25f && s < 1.5f) for (int i = 0; i < 2; i++) { float v = Mathf.Repeat(t * 2.7f + i * 0.5f, 1f); Vector3 a = marks[0] - _to * (0.35f * girth) + Vector3.up * (0.95f * girth), b = p + _to * 0.5f + _side * (i == 0 ? 0.42f : -0.42f) + Vector3.up * 1.0f; stream.transform.position = Vector3.Lerp(a, b, v) + Vector3.up * (0.35f * Mathf.Sin(v * Mathf.PI)); stream.Emit(1); }
            Beside(Ez(0f, LANDS, s), 0.10f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 62f));
        }

        private void Leaves(float s)
        {
            roll = 0f; claws.gameObject.SetActive(false); air.volume = s < GOES - 0.5f ? 1f : Mathf.Clamp01((GOES - s) / 0.5f);
            if (Cue(12, true)) Go(moan, R(0f, 1.2f, 1.4f), 0.7f);
            if (Cue(13, s > 0.88f)) { Go(lids, R(0f, 1f, 1.4f), 1f); fog.transform.position = _at; fog.Emit(3); }
            if (Cue(14, s > 1.05f)) { air.Stop(); air.PlayOneShot(band, 1f); }
            if (Cue(15, s > 1.0f)) Go(knock, _at, 0.8f);
            float off = Off(), go = Mathf.Clamp01((s - 2.35f) / 1.6f);
            if (s < 1.05f) { Bearers("Vamp", s, R(0f, 0.09f, 1.45f), _x, ahead, 0f, 1f); Box(-_x, 0f, 0f, 104f * (1f - Ez(0.62f, 0.92f, s)), 1f); if (s < 0.75f) Ghast("Sink", s / 1.0f, _at + Vector3.up * 0.12f, ahead, 0.88f * (1f - Ez(0.35f, 0.74f, s)), 1f + 0.4f * Ez(0.2f, 0.7f, s)); else ghast.gameObject.SetActive(false); }
            else
            {
                // (the two at the ends have a hand free for it)
                Vector3 mid = R(-2.6f * go * go, 0.09f, 1.45f); if (s < 2.35f) Bearers("Groove", (s - 1.05f) / 2f, mid, _x, ahead, 0f, off); else Bearers("Carry", s * 1.5f, mid, _x, -_x, 0f, off);
                Box(-_x, go > 0f ? 0.05f * Mathf.Abs(Mathf.Sin(s * 1.5f * Mathf.PI * 2f)) : 0f, go > 0f ? 5f * Mathf.Sin(s * 1.5f * Mathf.PI * 2f) : 0f, 0f, off);
                if (Mathf.Repeat(s * 4f, 1f) < 0.12f) { notes.transform.position = _at + _x * (0.7f * Mathf.Sin(s * 9f)) + Vector3.up * 0.4f; notes.Emit(1); }
            }
            if (s < 1.05f) { eye = R(0.45f, 0.75f, 4.35f); look = R(0f, 1.05f, 1.4f); fov = 54f; }
            else if (s < 2.35f) { float e = Ez(1.05f, 2.35f, s); eye = R(0.75f - 0.2f * e, 0.45f, 3.1f); look = R(0f, 0.68f, 1.45f); fov = 56f; }
            else { float e = Ez(2.35f, GOES, s); eye = R(0.2f, 0.95f + 0.4f * e, 4.3f); look = R(-0.35f - 0.5f * e, 0.65f, 1.0f); fov = 58f; }
        }

        // A minion's: four tears, and a hand to make them.
        private void Swat()
        {
            float after = t - tHit, from = tHit - 0.46f; Vector3 near = marks[0] - _to * (1.05f + 0.35f * girth);
            if (Cue(0, true)) Go(glide, home, 0.5f);
            if (t < from) { Vector3 p = Vector3.Lerp(home, near, t / from); Ghast("Glide", Mathf.Repeat(t / 0.9f, 1f), p + Vector3.up * 0.05f, _to, 0.62f * Mathf.Clamp01(t * 8f), 1f); wisps.transform.position = p + Vector3.up * 0.4f; if (Mathf.Repeat(t * 20f, 1f) < 0.5f) wisps.Emit(1); } else Ghast("Swipe", (t - from) / 1.1f, near + Vector3.up * 0.05f, _to, 0.62f * (1f - Ez(0.35f, 0.58f, after)), 1f);
            if (Cue(1, after >= 0f)) { Go(swipe, marks[0], 0.6f); sparks.transform.position = marks[0] + Vector3.up; sparks.Emit(7); }
            float c = after < 0f ? 0f : Mathf.Clamp01(after / 0.08f) * (1f - Ez(0.25f, 0.5f, after)); claws.gameObject.SetActive(c > 0.02f); if (c > 0.02f) { claws.SetPositionAndRotation(marks[0] - _to * (0.42f * girth + 0.12f) + Vector3.up * (0.95f * girth), Quaternion.LookRotation(-_to) * Quaternion.Euler(0f, 0f, -34f)); claws.localScale = new Vector3(0.7f, 0.7f, 0.7f * c); }
        }
    }
}
