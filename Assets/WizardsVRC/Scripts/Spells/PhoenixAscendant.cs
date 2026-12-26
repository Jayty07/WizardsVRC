using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Phoenix Ascendant: an egg, and what it has in it (Tools/blender/spells/phoenix_ascendant.py, Editor/Spells/PhoenixAscendantBuilder.cs).
    ///   arrival   it gets dark. An egg in a nest of ash; a crack with light in it; the staves of it fly off, and she unrolls up a pillar of fire
    ///   display   three phrases of a song, each from further off, and at the last of them everything she has is open
    ///   attack    off the nest over the lens, round, and along the whole row of them at head height, the camera on her tail; each is left with a spark
    ///   result    the sparks open like flowers, all together
    ///   exit      she comes home, folds up, and burns; one feather comes down on the ash and goes out
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class PhoenixAscendant : UdonSharpBehaviour
    {
        public const int CARD = 230;
        public const float ARRIVES = 2.4f, ATTACKS = 2.8f, LANDS = 1.2f, GOES = 2.3f, QUICK = 1.3f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform she, face, tipL, tipR, nestAll, ash, nest, egg, yolk, plume;
        public Animator bird;
        public Transform[] shells, trees, tails;
        public Renderer night;
        public ParticleSystem pillar, flareL, flareR, train, embers, notes, petals, bloom, motes, smoulder;
        public AudioSource sings;
        public AudioClip song1, song2, song3, crack, pillarSound, sweep, bloomSound, fades;

        private Vector3 _rt, _a, _b, _mid, _was, _dir;
        private Material _sky;
        private int _i, _lit;
        private float _dim;

        private Vector3 O(float x, float y, float z) { return home + _rt * x + Vector3.up * y + ahead * z; }
        private float Sw(float a, float b, float x) { x = Mathf.Clamp01((x - a) / (b - a)); return x * x * (3f - 2f * x); }
        private void Voice(AudioClip c, Vector3 p, float v) { if (c == null) return; sings.transform.position = p; sings.PlayOneShot(c, v); }

        public void Open()
        {
            _rt = Vector3.Cross(Vector3.up, ahead);
            _mid = Vector3.zero;
            for (int i = 0; i < count; i++) _mid += marks[i] / count;
            // Along the row of them, from the left end to the right; a single one is crossed the same way.
            Vector3 first = marks[0], last = marks[count - 1];
            if (Vector3.Dot(last - first, _rt) < 0f) { Vector3 q = first; first = last; last = q; }
            Vector3 along = last - first; along.y = 0f;
            along = along.magnitude > 0.5f ? along.normalized : _rt;
            _a = first - along * 3.4f; _b = last + along * 3.4f;
            _i = 0; _lit = 0; _dim = 0f; roll = 0f;
            _was = home; _dir = ahead;
            if (_sky == null) _sky = night.material;
            night.transform.position = home;
            night.gameObject.SetActive(!small);
            nestAll.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            nestAll.gameObject.SetActive(!small);
            yolk.gameObject.SetActive(true);
            plume.gameObject.SetActive(false);
            she.gameObject.SetActive(small);
            she.localScale = Vector3.one * (small ? 0.45f : 1f);
            world.SetActive(true);
            bird.speed = 0f;
            sings.pitch = small ? 1.3f : 1f;
        }

        public void Shut() { world.SetActive(false); }

        public void Play()
        {
            if (small) { Chick(); return; }
            float gone = Sw(tEnd - 0.5f, tEnd, t);
            float dark = 0.78f * Sw(0f, 0.45f, t) * (1f - gone) * (1f - 0.30f * Sw(0.95f, 1.3f, t) * (1f - Sw(tHit + LANDS + 0.6f, tHit + LANDS + 1.4f, t)));
            _sky.SetColor("_Color", new Color(0.09f, 0.03f, 0.10f, dark));
            float g = Sw(0f, 0.4f, t) * (1f - gone);
            ash.localScale = new Vector3(0.05f + 0.95f * g, 1f, 0.05f + 0.95f * g);
            nest.localScale = Vector3.one * Mathf.Max(0.01f, Sw(0.05f, 0.4f, t) * (1f - gone));
            for (int i = 0; i < trees.Length; i++)
            {
                // The burnt trees lean out as the light grows, and in again as it goes.
                float up = Sw(0.05f + 0.06f * i, 0.45f + 0.06f * i, t) * (1f - gone);
                Vector3 p = trees[i].localPosition, off = new Vector3(p.x, 0f, p.z).normalized;
                p.y = 0.02f - 2.9f * (1f - up); trees[i].localPosition = p;
                trees[i].localRotation = Quaternion.AngleAxis(13f * Sw(0.9f, 1.4f, t) * (1f - Sw(tHit + LANDS + 0.8f, tHit + LANDS + 1.8f, t)) + 1.5f * Mathf.Sin(t * 3f + i), Vector3.Cross(Vector3.up, off));
            }
            if (t < tShow) Hatch();
            else if (t < tHold) Sing(t - tShow);
            else if (t < tGo) { bird.Play("Hover", 0, ((t - tHold) / 2f) % 1f); Put(O(0f, 0.55f, 0f), ahead); }
            else if (t < tHit) Pass((t - tGo) / ATTACKS);
            else if (t < tHit + LANDS) Bloom(t - tHit);
            else Ash((t - tHit - LANDS) / GOES);
            train.transform.position = tails[2].position;
        }

        private void Put(Vector3 p, Vector3 facing) { she.SetPositionAndRotation(p, Quaternion.LookRotation(facing)); }

        private void Hatch()
        {
            float k = t / tShow, c = Sw(0.10f, 0.33f, k), off = Mathf.Clamp01((k - 0.34f) / 0.30f);
            // The staves ease apart, let the light out, and go.
            for (int i = 0; i < shells.Length; i++)
            {
                float a = 72f * (i + 0.5f);
                Vector3 d = Quaternion.Euler(0f, a, 0f) * Vector3.forward;
                float tremble = k < 0.34f ? 2.5f * Mathf.Sin(t * 55f + i * 2f) * c : 0f;
                shells[i].localPosition = d * (0.20f + 0.035f * c + 2.1f * off) + Vector3.up * (0.03f + 3.2f * off * (0.72f - off));
                shells[i].localRotation = Quaternion.AngleAxis(6f * c + 260f * off + tremble, Vector3.Cross(Vector3.up, d));
                shells[i].localScale = Vector3.one * (off >= 1f ? 0f : 1f);
            }
            float glow = 1f + 0.05f * Mathf.Sin(t * 30f) * c;
            yolk.localScale = Vector3.one * (k < 0.34f ? glow : 0f);
            if (_i == 0) { _i = 1; smoulder.Play(); }
            if (_i == 1 && k > 0.13f) { _i = 2; Voice(crack, egg.position, 0.9f); motes.transform.position = egg.position + Vector3.up * 0.5f; motes.Emit(8); }
            if (_i == 2 && k > 0.24f) { _i = 3; Voice(crack, egg.position, 1f); motes.Emit(16); }
            if (_i == 3 && k > 0.34f)
            {
                _i = 4; _dim = t;
                Voice(pillarSound, egg.position, 1f);
                she.gameObject.SetActive(true);
                pillar.Play(); embers.transform.position = home + Vector3.up * 0.8f; embers.Emit(90); motes.Emit(40);
            }
            if (_i == 4 && k > 0.72f) { _i = 5; pillar.Stop(); flareL.Play(); flareR.Play(); train.Play(); }
            Put(home + Vector3.up * (0.30f + 0.25f * Sw(0.4f, 0.9f, k)), ahead);
            bird.Play("Hatch", 0, k * 0.999f);
            // Down in the nest with it; then up and back, as fast as she goes up.
            float e = Sw(0.34f, 0.72f, k);
            float r = Mathf.Lerp(1.15f, 5.0f, e), an = Mathf.Lerp(38f, 12f, k) * Mathf.Deg2Rad;
            eye = O(Mathf.Sin(an) * r, Mathf.Lerp(0.98f, 1.15f, e), Mathf.Cos(an) * r); look = O(0f, Mathf.Lerp(0.72f, 1.85f, e), 0f); fov = Mathf.Lerp(46f, 58f, e);
        }

        private void Sing(float s)
        {
            bird.Play("Sing", 0, s / 5.001f);
            Put(O(0f, 0.55f, 0f), ahead);
            if (_i == 5 && s > 0.50f) { _i = 6; Voice(song1, face.position, 1f); notes.Play(); }
            if (_i == 6 && s > 1.50f) { _i = 7; Voice(song2, face.position, 1f); }
            if (_i == 7 && s > 2.90f) { _i = 8; Voice(song3, face.position, 1f); embers.transform.position = home + Vector3.up; embers.Emit(70); petals.transform.position = home + Vector3.up * 2.4f; petals.Play(); }
            if (_i == 8 && s > 4.5f) { _i = 9; notes.Stop(); petals.Stop(); }
            if (s < 1.35f) { eye = face.position + ahead * 1.25f + _rt * (-0.75f + 0.35f * s) + Vector3.down * 0.12f; look = face.position + Vector3.down * 0.04f; fov = 36f; }
            else if (s < 2.75f) { float a = Mathf.Lerp(-150f, -80f, (s - 1.35f) / 1.4f) * Mathf.Deg2Rad; eye = O(Mathf.Sin(a) * 4.6f, 2.7f, Mathf.Cos(a) * 4.6f); look = O(0f, 1.95f, 0f); fov = 54f; }
            else { float e = Sw(2.75f, 5f, s); eye = O(0.55f - 0.35f * e, 0.45f + 0.15f * e, 4.6f + 0.75f * e); look = O(0f, 2.35f, 0f); fov = 62f; }
        }

        // Off the nest, up and out to the left of them, down, and along the row.
        private Vector3 Flight(float k)
        {
            Vector3 p0 = O(0f, 0.55f, 0f), p1 = O(0f, 4.6f, 2.2f), p2 = _a + Vector3.up * 2.4f, p3 = _b + Vector3.up * 1.6f;
            if (k < 0.14f) return p0 + Vector3.down * (0.18f * Mathf.Sin(k / 0.14f * Mathf.PI));
            if (k < 0.52f) { float u = (k - 0.14f) / 0.38f, v = 1f - u; Vector3 bend = p1 - ahead * 0.5f, far = p2 - (_b - _a).normalized * 2.2f + Vector3.up * 1.4f; return p0 * (v * v * v) + bend * (3f * v * v * u) + far * (3f * v * u * u) + p2 * (u * u * u); }
            float w = (k - 0.52f) / 0.48f;
            return Vector3.Lerp(p2, p3, w) + Vector3.down * (0.55f * Mathf.Sin(w * Mathf.PI));
        }

        private void Pass(float k)
        {
            bird.Play("Pass", 0, k * 0.999f);
            Vector3 p = Flight(k), d = Flight(Mathf.Min(1f, k + 0.012f)) - p;
            if (d.sqrMagnitude > 0.00004f && k > 0.12f) _dir = Vector3.Slerp(_dir, d.normalized, 0.28f);
            Put(p, new Vector3(_dir.x, _dir.y * 0.45f, _dir.z));
            if (_i < 10) { _i = 10; Voice(sweep, p, 0.8f); }
            if (_i == 10 && k > 0.5f) { _i = 11; Voice(sweep, _a, 1f); }
            if (k > 0.14f) { motes.transform.position = p + Vector3.up * 1.2f; motes.Emit(2); }
            // A spark for each as she goes over.
            Vector3 along = (_b - _a).normalized;
            for (int i = 0; i < count; i++)
                if ((_lit & (1 << i)) == 0 && k > 0.52f && Vector3.Dot(p - marks[i], along) > 0f) { _lit |= 1 << i; embers.transform.position = marks[i] + Vector3.up * 1.6f; embers.Emit(20); }
            if (k < 0.30f) { eye = O(0.35f, 0.75f, 3.1f); look = Vector3.Lerp(O(0f, 1.8f, 0f), p + Vector3.up * 1.4f, 0.8f); fov = 64f; roll = 12f * Sw(0.15f, 0.3f, k); }
            else
            {
                roll = Mathf.Lerp(-16f, 8f, Sw(0.45f, 0.9f, k));
                float close = Mathf.Lerp(5.2f, 3.3f, Sw(0.3f, 0.6f, k));
                eye = p - _dir * close + Vector3.up * 1.75f - ahead * (1.6f * Sw(0.45f, 0.7f, k)); look = p + _dir * 2.2f + Vector3.up * 0.5f; fov = 68f;
            }
            _was = p;
        }

        private void Bloom(float s)
        {
            roll = 0f;
            if (_i < 12)
            {
                _i = 12;
                Voice(bloomSound, _mid, 1f);
                for (int i = 0; i < count; i++) { bloom.transform.position = marks[i] + Vector3.up * 0.9f; bloom.Emit(42); embers.transform.position = marks[i] + Vector3.up; embers.Emit(24); petals.transform.position = marks[i] + Vector3.up * 1.4f; petals.Emit(8); }
            }
            Vector3 d = (_b - _a).normalized;
            Put(_was + d * (3.2f * s) + Vector3.up * (2.2f * s * s), d);
            bird.Play("Pass", 0, 0.999f);
            float back = 3.2f + 0.95f * count;
            eye = _mid - ahead * (back + 0.4f * s) + Vector3.up * (1.6f + 0.35f * count); look = _mid + Vector3.up * 0.9f; fov = 60f;
        }

        private void Ash(float k)
        {
            k = Mathf.Clamp01(k);
            bird.Play("Ash", 0, k * 0.999f);
            if (_i < 13) { _i = 13; }
            Put(O(0f, 0.55f + 2.2f * (1f - Sw(0f, 0.22f, k)) - 0.2f * Sw(0.5f, 0.8f, k), -1.6f * (1f - Sw(0f, 0.22f, k))), ahead);
            if (_i == 13 && k > 0.20f) { _i = 14; Voice(song1, face.position, 0.6f); }
            if (_i == 14 && k > 0.40f) { _i = 15; pillar.Play(); Voice(fades, home, 1f); }
            if (_i == 15 && k > 0.58f) { _i = 16; pillar.Stop(); flareL.Stop(); flareR.Stop(); train.Stop(); embers.transform.position = home + Vector3.up; embers.Emit(50); plume.gameObject.SetActive(true); }
            if (_i == 16 && k > 0.97f) { _i = 17; plume.gameObject.SetActive(false); motes.transform.position = plume.position; motes.Emit(10); smoulder.Stop(); }
            float f = Mathf.Clamp01((k - 0.58f) / 0.36f), sway = Mathf.Sin(f * 9f) * (1f - f);
            Vector3 q = O(0.35f * sway, Mathf.Lerp(2.3f, 0.50f, f), 0.12f * Mathf.Cos(f * 9f));
            plume.SetPositionAndRotation(q, Quaternion.LookRotation(ahead) * Quaternion.Euler(70f * f, 0f, -90f + 34f * sway));
            plume.localScale = Vector3.one * (1f - 0.9f * Sw(0.95f, 1f, k));
            float e = Sw(0.45f, 0.75f, k);
            eye = O(1.3f - 0.6f * e, Mathf.Lerp(1.3f, 1.35f, e), Mathf.Lerp(5.2f, 1.9f, e)); look = Vector3.Lerp(O(0f, 1.8f, 0f), q, e); fov = Mathf.Lerp(58f, 42f, e);
        }

        // A minion's: a chick of it, once over them and out.
        private void Chick()
        {
            float k = Mathf.Clamp01(t / tHit), out_ = Mathf.Clamp01((t - tHit) / 0.4f);
            Vector3 p = Vector3.Lerp(home + Vector3.up * 0.6f, _mid + Vector3.up * 1.2f, k * k) + Vector3.up * (1.6f * Mathf.Sin(k * Mathf.PI)) + ahead * (2f * out_);
            Put(p + Vector3.down * 0.5f, ahead);
            she.localScale = Vector3.one * (0.45f * Mathf.Min(1f, t * 7f) * (1f - out_));
            bird.Play("Pass", 0, Mathf.Lerp(0.15f, 0.95f, k));
            motes.transform.position = p; motes.Emit(1);
            if (_i == 0) { _i = 1; Voice(sweep, home, 0.6f); }
            if (_i == 1 && t >= tHit) { _i = 2; Voice(bloomSound, _mid, 0.6f); for (int i = 0; i < count; i++) { bloom.transform.position = marks[i] + Vector3.up * 0.9f; bloom.Emit(16); } }
        }
    }
}
