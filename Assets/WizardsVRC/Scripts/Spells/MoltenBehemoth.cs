using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Molten Behemoth: a rhinoceros of half-cooled lava (Tools/blender/spells/molten_behemoth.py, Editor/Spells/MoltenBehemothBuilder.cs).
    ///   arrival   a crust, knocking from underneath; a horn; and the middle of the floor goes up in five pieces
    ///   display   it shakes itself, whets the horn on a column until it's white, and says so
    ///   attack    up on its hind legs over the lens, and down; the floor splits towards them and columns come up along the split, one after another
    ///   result    the last of them come up under whoever it's for
    ///   exit      the fire goes out of it, it's grey, it's a stone, and the crust closes
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class MoltenBehemoth : UdonSharpBehaviour
    {
        public const int CARD = 110;
        public const float ARRIVES = 2.1f, ATTACKS = 2.7f, LANDS = 1.2f, GOES = 1.7f, QUICK = 1.2f;
        private const int LINE = 6;          // columns on the way; the rest (three) come up round the target

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject place;
        public Transform rhino, statue, horn, brow, jaw, field, pool, fall, whet;
        public Animator acting;
        public Transform[] lids, slabs, cliff, stubs, spurs;
        public ParticleSystem chunks, dust, filings, breath, gush, spray, steam, haze;
        public AudioSource from;
        public AudioClip breaks, bellow, grate, snort, slam, spur, cool;

        private Vector3 _side, _way;
        private float _far, _shake;
        private int _done, _up;
        private Vector3[] _lidRest, _at;
        private float[] _when;

        private Vector3 P(float x, float y, float z) { return home + _side * x + Vector3.up * y + ahead * z; }
        private float Ramp(float a, float b, float v) { return Mathf.Clamp01((v - a) / (b - a)); }
        private float Round(float a, float b, float v) { v = Ramp(a, b, v); return v * v * (3f - 2f * v); }
        private void Out(AudioClip c, Vector3 p, float v, float pitch) { if (c == null) return; from.transform.position = p; from.pitch = pitch; from.PlayOneShot(c, v); }

        public void Open()
        {
            _side = Vector3.Cross(Vector3.up, ahead);
            _way = marks[0] - home; _way.y = 0f; _far = _way.magnitude; _way = _far > 0.1f ? _way / _far : ahead;
            _done = 0; _up = 0; _shake = 0f; roll = 0f;
            if (_at == null) { _at = new Vector3[spurs.Length]; _when = new float[spurs.Length]; }
            for (int i = 0; i < spurs.Length; i++)
            {
                float f = (i + 1f) / LINE;
                Vector3 wander = Vector3.Cross(Vector3.up, _way) * (i % 2 == 0 ? 0.28f : -0.28f);
                _at[i] = i < LINE ? home + _way * Mathf.Lerp(2.2f, _far - 1.0f * girth, (float)i / (LINE - 1)) + wander : marks[0] + Quaternion.Euler(0f, 60f + 120f * (i - LINE), 0f) * _way * (0.95f * girth);
                _when[i] = i < LINE ? Mathf.Lerp(0.44f, 0.94f, (float)i / (LINE - 1)) : 1f + 0.03f * (i - LINE);
                spurs[i].gameObject.SetActive(false);
            }
            field.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            field.gameObject.SetActive(!small);
            rhino.gameObject.SetActive(true); statue.gameObject.SetActive(false);
            rhino.localScale = Vector3.one * (small ? 0.42f : 1f);
            place.SetActive(true);
            acting.speed = 0f;
        }

        public void Shut() { place.SetActive(false); }

        public void Play()
        {
            if (small) { Calf(); return; }
            Field();
            if (t < tShow) Break();
            else if (t < tHold) Whet(t - tShow);
            else if (t < tGo) acting.Play("Paw", 0, ((t - tHold) / 2.4f) % 1f);
            else if (t < tHit) Quake(t - tGo);
            else Set(t - tHit);
            Spurs(t < tHit ? (t - tGo) / ATTACKS : 1f + (t - tHit) / ATTACKS);
            if (_shake > 0.001f)
            {
                _shake *= Mathf.Exp(-Time.deltaTime * 4.5f);
                eye += _side * (_shake * Mathf.Sin(t * 81f)) + Vector3.up * (_shake * Mathf.Sin(t * 103f));
            }
        }

        // The crust: a ring of slabs that jolt, and five in the middle that go up and lie back round it.
        private void Field()
        {
            float spread = Round(0f, 0.4f, t), closing = Round(tEnd - 0.95f, tEnd - 0.45f, t), sink = Ramp(tEnd - 0.42f, tEnd, t);
            pool.localScale = new Vector3(0.05f + 0.95f * spread, 1f, 0.05f + 0.95f * spread) * (1f - 0.98f * sink);
            float knock = t < tShow ? Mathf.Exp(-Mathf.Repeat(t, 0.42f) * 9f) * Ramp(0.2f, 0.5f, t) * (t < tShow * 0.5f ? 1f : 0f) : 0f;
            for (int i = 0; i < slabs.Length; i++)
            {
                Vector3 p = slabs[i].localPosition;
                float far = new Vector2(p.x, p.z).magnitude, late = Ramp(0.02f + 0.10f * far, 0.22f + 0.10f * far, t);
                p.y = 0.03f + 0.09f * knock * ((i % 3) - 1) - 0.6f * (1f - late) - 0.8f * sink + 0.03f * Mathf.Sin(t * 1.6f + i * 1.3f);
                slabs[i].localPosition = p;
                slabs[i].localScale = Vector3.one * Mathf.Max(0.01f, late * (1f - sink));
                slabs[i].localRotation = Quaternion.Euler(4f * Mathf.Sin(t * 1.3f + i) + 8f * knock * (i % 2 == 0 ? 1f : -1f), 0f, 4f * Mathf.Sin(t * 1.1f + 2f * i));
            }
            float k = t / tShow, open = Round(0.40f, 0.50f, k) * 1.25f - 0.95f * Round(0.52f, 0.86f, k);
            if (k < 0.40f) open = 0.10f * knock;
            for (int i = 0; i < lids.Length; i++)
            {
                float a = 72f * (i + 0.5f);
                Vector3 outward = Quaternion.Euler(0f, a, 0f) * Vector3.forward;
                lids[i].localRotation = Quaternion.AngleAxis(open * (68f + 9f * (i % 3)) * (1f - closing), Vector3.Cross(Vector3.up, outward));
                Vector3 p = outward * (0.92f + 0.55f * Round(0.42f, 0.62f, k) * (1f - closing));
                p.y = 0.03f - 0.8f * sink - 0.6f * (1f - Ramp(0f, 0.2f, t)) + 0.9f * Mathf.Sin(Ramp(0.42f, 0.72f, k) * Mathf.PI) * (0.6f + 0.2f * (i % 3));
                lids[i].localPosition = p;
                lids[i].localScale = Vector3.one * Mathf.Max(0.01f, Ramp(0f, 0.2f, t) * (1f - sink));
            }
            for (int i = 0; i < cliff.Length; i++) Rear(cliff[i], 0.25f + 0.035f * ((i * 7) % cliff.Length), 3.4f, sink);
            for (int i = 0; i < stubs.Length; i++) Rear(stubs[i], 0.45f + 0.06f * i, 1.3f, sink);
            Rear(whet, 0.5f, 2.1f, sink);
            fall.localScale = new Vector3(1f, Mathf.Max(0.01f, Round(0.7f, 1.3f, t) * (1f - Ramp(tEnd - 0.8f, tEnd - 0.4f, t))), 1f);
        }

        private void Rear(Transform c, float at, float tall, float sink)
        {
            float k = Ramp(at, at + 0.2f, t);
            Vector3 p = c.localPosition; p.y = -tall * (1f - k * (2f - k)) - tall * sink * sink; c.localPosition = p;
        }

        private void Spurs(float k)
        {
            for (int i = 0; i < spurs.Length; i++)
            {
                if (k < _when[i]) continue;
                if (_up == i)
                {
                    _up++;
                    spurs[i].gameObject.SetActive(true);
                    spurs[i].rotation = Quaternion.LookRotation(_way) * Quaternion.Euler(0f, i * 83f, 0f);
                    gush.transform.position = _at[i]; gush.Emit(i < LINE ? 16 : 26); spray.transform.position = _at[i] + Vector3.up * 0.2f; spray.Emit(i < LINE ? 14 : 30);
                    if (i <= LINE) Out(spur, _at[i], 1f, 0.85f + 0.04f * i);
                    _shake = Mathf.Max(_shake, 0.05f);
                }
                float s = (k - _when[i]) * ATTACKS, r = Mathf.Clamp01(s / 0.13f), big = (i < LINE ? 0.55f + 0.09f * i : 1.15f) * (small ? 0.6f : 1f), back = small ? Ramp(tHit + 0.25f, tEnd, t) : Ramp(tHit + LANDS + 0.1f + 0.05f * i, tHit + LANDS + 0.6f + 0.05f * i, t);
                spurs[i].position = _at[i] - Vector3.up * (1.8f * big * (1f - r * (2f - r)) + 1.9f * big * back * back - 0.12f * Mathf.Exp(-s * 9f) * r);
                spurs[i].localScale = Vector3.one * big;
            }
        }

        private void Break()
        {
            float k = t / tShow;
            acting.Play("Break", 0, k * 0.999f);
            rhino.SetPositionAndRotation(home + Vector3.up * (-3.1f * (1f - Round(0.16f, 0.34f, k) * 0.42f - Round(0.42f, 0.60f, k) * 0.58f) + 0.35f * Mathf.Sin(Ramp(0.52f, 0.72f, k) * Mathf.PI)), Quaternion.LookRotation(ahead));
            haze.transform.position = home; haze.Play();
            if (_done == 0) { _done = 1; Out(breaks, home, 1f, 1f); }
            if (_done == 1 && k > 0.42f) { _done = 2; _shake = 0.22f; chunks.transform.position = home + Vector3.up * 0.3f; chunks.Emit(70); spray.transform.position = home + Vector3.up * 0.3f; spray.Emit(80); gush.transform.position = home; gush.Emit(40); }
            if (_done == 2 && k > 0.69f) { _done = 3; _shake = 0.14f; dust.transform.position = home + Vector3.up * 0.1f; dust.Emit(30); Out(slam, home, 0.6f, 1.2f); }
            float e = Round(0.40f, 0.75f, k);
            eye = P(1.7f + 0.5f * e, 0.55f + 0.15f * e, 3.6f + 1.2f * e); look = P(0f, 0.25f + 1.25f * e, 0.3f); fov = 54f;
        }

        private void Whet(float s)
        {
            acting.Play("Whet", 0, s / 5.001f);
            rhino.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            if (_done == 3 && s > 0.15f) { _done = 4; Out(snort, brow.position, 1f, 0.9f); chunks.transform.position = home + Vector3.up * 1.8f; chunks.Emit(34); breath.Play(); }
            if (_done == 4 && s > 0.55f) { _done = 5; chunks.transform.position = home + Vector3.up * 1.8f; chunks.Emit(26); }
            if (_done == 5 && s > 1.60f) { _done = 6; Out(grate, horn.position, 1f, 0.9f); }
            if (_done == 6 && s > 2.25f) { _done = 7; Out(grate, horn.position, 1f, 1.1f); }
            if ((s > 1.60f && s < 1.92f) || (s > 2.25f && s < 2.62f)) { filings.transform.position = horn.position + Vector3.up * 0.35f; filings.Emit(5); }
            if (_done == 7 && s > 3.62f) { _done = 8; Out(bellow, brow.position, 1f, 1f); }
            if (_done == 8 && s > 3.70f) { _done = 9; _shake = 0.16f; dust.transform.position = P(0.6f, 0.1f, 1.1f); dust.Emit(24); gush.transform.position = home; gush.Emit(22); }
            if (s < 1.35f) { eye = P(-1.5f, 1.05f + 0.2f * s, 4.15f); look = P(0.05f, 1.45f, 0.4f); fov = 48f; }
            else if (s < 2.85f) { float k = (s - 1.35f) / 1.5f; eye = P(0.55f - 0.4f * k, 1.15f, 4.45f - 0.3f * k); look = P(-1.05f, 1.35f, 1.5f); fov = 42f; }
            else if (s < 3.55f) { eye = brow.position + ahead * 1.0f + _side * 0.95f + Vector3.up * 0.10f; look = brow.position + ahead * 0.15f; fov = 40f; roll = -5f; }
            else { float k = Ramp(3.55f, 5f, s); roll = 0f; eye = P(-0.8f + 0.5f * k, 0.32f, 4.9f - 0.7f * k); look = P(0f, 1.75f, 0.6f); fov = 56f - 6f * k; }
        }

        private void Quake(float s)
        {
            float k = s / ATTACKS;
            acting.Play("Quake", 0, k * 0.999f);
            rhino.SetPositionAndRotation(home, Quaternion.LookRotation(Vector3.Slerp(ahead, _way, k * 4f)));
            if (_done < 10) { _done = 10; Out(snort, brow.position, 1f, 0.75f); }
            if (_done == 10 && k > 0.415f) { _done = 11; _shake = 0.34f; Vector3 p = home + _way * 1.5f; Out(slam, p, 1f, 1f); dust.transform.position = p + Vector3.up * 0.1f; dust.Emit(46); chunks.transform.position = p + Vector3.up * 0.2f; chunks.Emit(40); }
            if (k < 0.47f)
            {
                // Under it.
                eye = home + _way * 3.75f + Vector3.Cross(Vector3.up, _way) * 0.85f + Vector3.up * 0.28f; look = home + _way * 0.8f + Vector3.up * Mathf.Lerp(1.4f, 2.15f, Round(0.05f, 0.30f, k) * (1f - Round(0.38f, 0.43f, k))); fov = 66f;
            }
            else
            {
                float f = Ramp(0.47f, 1f, k), d = Mathf.Lerp(3.4f, _far + 0.2f, f);
                Vector3 off = Vector3.Cross(Vector3.up, _way);
                eye = home + _way * d + off * Mathf.Lerp(1.9f, 2.6f, f) + Vector3.up * (0.75f + 0.5f * f); look = home + _way * (d - 1.9f + 1.4f * f) + Vector3.up * 0.7f; fov = 62f; roll = 7f * (1f - f);
            }
        }

        private void Set(float s)
        {
            roll = 0f;
            if (_done < 12) { _done = 12; _shake = 0.38f; Vector3 at = marks[0] + Vector3.up * 0.4f; chunks.transform.position = at; chunks.Emit(60); spray.transform.position = at; spray.Emit(90); gush.transform.position = marks[0]; gush.Emit(60); Out(slam, at, 1f, 1.15f); }
            if (s < LANDS)
            {
                acting.Play("Quake", 0, 0.999f);
                Vector3 off = Vector3.Cross(Vector3.up, _way);
                eye = marks[0] - _way * (3.6f * girth) + off * ((1.3f - 0.5f * s) * girth) + Vector3.up * (0.9f + 0.45f * s); look = marks[0] + Vector3.up * (0.95f * girth); fov = 54f;
                return;
            }
            float k = Mathf.Clamp01((s - LANDS) / GOES);
            acting.Play("Cool", 0, Mathf.Clamp(k * 1.22f, 0f, 0.999f));
            if (_done == 12) { _done = 13; Out(cool, home, 1f, 1f); breath.Stop(); }
            steam.transform.position = home + Vector3.up * 1.2f;
            if (k > 0.12f && k < 0.62f) steam.Play(); else steam.Stop();
            if (_done == 13 && k > 0.44f)
            {
                // Grey; and it isn't an animal any more.
                _done = 14;
                statue.SetPositionAndRotation(home, Quaternion.LookRotation(_way));
                statue.gameObject.SetActive(true); rhino.gameObject.SetActive(false);
                Out(spur, home, 0.7f, 0.6f);
            }
            float down = Ramp(0.56f, 0.90f, k);
            Vector3 p = home + Vector3.up * (-3.3f * down * down) + _side * (down > 0f && down < 1f ? 0.025f * Mathf.Sin(t * 60f) : 0f);
            if (_done >= 14) statue.position = p;
            if (k > 0.6f) haze.Stop();
            eye = P(2.3f - 0.4f * k, 1.0f + 0.4f * k, 4.7f - 0.5f * k); look = P(0f, 1.35f - 0.6f * down, 0.3f); fov = 48f;
        }

        // A minion's: a calf of it, a stamp, and three columns.
        private void Calf()
        {
            float k = Mathf.Clamp01(t / tHit);
            rhino.SetPositionAndRotation(home, Quaternion.LookRotation(_way));
            rhino.localScale = Vector3.one * (0.42f * Round(0f, 0.15f, t) * (1f - Round(tHit + 0.2f, tEnd, t)));
            acting.Play("Quake", 0, Mathf.Lerp(0.2f, 0.95f, k));
            if (_done == 0 && k > 0.30f) { _done = 1; Out(slam, home, 0.6f, 1.5f); for (int i = 0; i < LINE; i++) _when[i] = 9f; _up = LINE; }
            Spurs(t < tHit ? 0f : 1f + (t - tHit) / ATTACKS);
            if (_done == 1 && t >= tHit) { _done = 2; Out(spur, marks[0], 0.8f, 1.1f); }
        }
    }
}
