using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Frost Wyvern: something asleep in an icicle (Tools/blender/spells/frost_wyvern.py, Editor/Spells/FrostWyvernBuilder.cs).
    ///   arrival   an arch of ice grows from both ends and meets; an icicle grows down from the middle of it; two eyes open in that; it bursts
    ///   display   once round everything as fast as it can, taking the top off a spire with a wing; on to the arch with all its claws; it screams, and
    ///             whatever was hanging off the arch comes down; then it leans over to look at them with its head on one side
    ///   attack    up, over, and shut; down behind the arch and through it with its claws in the ground; blades stand up out of the furrow all the way
    ///   result    the row gets there a moment after it does
    ///   exit      back overhead with one cry, the arch comes down behind it, and it's a speck
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class FrostWyvern : UdonSharpBehaviour
    {
        public const int CARD = 118;
        public const float ARRIVES = 2.7f, ATTACKS = 2.7f, LANDS = 1.2f, GOES = 2.4f, QUICK = 0.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform beast, head, muzzle, clawL, clawR, arch, floor, icicle, glare, wall;
        public Transform[] blocks, spires, tips, husks, blades;
        public Animator moves;
        public Renderer dusk;
        public ParticleSystem rime, shards, breath, trail, chips, powder, fall, glint;
        public AudioSource sfx, cry;
        public AudioClip grow, meet, eyesOpen, burst, scream, chirp, call, flap, swoop, grip, scrape, row, wallUp, collapse;

        private Vector3 _x, _to, _last, _facing;
        private Vector3[] _blockAt = new Vector3[14], _huskAt = new Vector3[6], _spireAt = new Vector3[6];
        private Vector3 _tipAt;
        private Material _night;
        private bool _seen;
        private int _n, _up, _beats;
        private float _far, _shake, _tipOff, _downAt;

        private Vector3 P(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float S(float x) { x = Mathf.Clamp01(x); return x * x * (3f - 2f * x); }
        private float Pop(float x) { x = Mathf.Clamp01(x); return 1f - Mathf.Pow(1f - x, 3f) * Mathf.Cos(x * 5f); }
        private bool Once(int n, bool now) { if (_n != n || !now) return false; _n = n + 1; return true; }
        private void Sound(AudioClip c, Vector3 at, float v) { if (c == null) return; sfx.transform.position = at; sfx.PlayOneShot(c, v); }
        private Vector3 Spline(Vector3 a, Vector3 b, Vector3 c, Vector3 d, float u) { return 0.5f * (2f * b + (c - a) * u + (2f * a - 5f * b + 4f * c - d) * (u * u) + (3f * b - a - 3f * c + d) * (u * u * u)); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.1f, _far);
            if (!_seen)
            {
                _seen = true;
                for (int i = 0; i < 14; i++) _blockAt[i] = blocks[i].localPosition;
                for (int i = 0; i < 6; i++) { _huskAt[i] = husks[i].localPosition; _spireAt[i] = spires[i].localPosition; }
                _tipAt = tips[4].localPosition;
            }
            if (_night == null) _night = dusk.material;
            _n = 0; _up = 0; _beats = 0; _shake = 0f; _tipOff = -1f; _downAt = -1f; roll = 0f;
            _facing = ahead; _last = P(0f, 0f, -1.15f);
            arch.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            arch.gameObject.SetActive(!small);
            dusk.gameObject.SetActive(!small); dusk.transform.position = home;
            beast.gameObject.SetActive(false);
            wall.gameObject.SetActive(false);
            icicle.gameObject.SetActive(true);
            for (int i = 0; i < 6; i++) { husks[i].localPosition = _huskAt[i]; husks[i].localRotation = Quaternion.identity; husks[i].localScale = Vector3.one; }
            tips[4].localPosition = _tipAt; tips[4].localRotation = Quaternion.identity; tips[4].localScale = Vector3.one;
            for (int i = 0; i < blades.Length; i++) blades[i].gameObject.SetActive(false);
            moves.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        public void Play()
        {
            if (small) { Furrow(t / tHit, true); return; }
            _shake *= Mathf.Exp(-Time.deltaTime * 5f);
            Grown();
            if (t < tShow) Wakes();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Sit(); moves.Play("Wait", 0, ((t - tHold) / 2.6f) % 1f); }
            else if (t < tHit) Dives((t - tGo) / ATTACKS);
            else if (t < tHit + LANDS) Stands(t - tHit);
            else Leaves((t - tHit - LANDS) / GOES);
            eye += Vector3.up * (_shake * Mathf.Sin(t * 67f)) + _x * (_shake * Mathf.Sin(t * 53f));
        }

        private void Grown()
        {
            float off = S((t - (tEnd - 0.5f)) / 0.45f);
            _night.SetColor("_Color", new Color(0.05f, 0.09f, 0.26f, 0.55f * S(t / 0.7f) * (1f - off)));
            float f = S(t / 0.4f) * (1f - off);
            floor.localScale = new Vector3(Mathf.Max(0.01f, f), 1f, Mathf.Max(0.01f, f));
            for (int i = 0; i < 6; i++)
            {
                float u = Pop((t - 0.14f - 0.05f * i) / 0.42f) * (1f - off);
                spires[i].localPosition = _spireAt[i] + Vector3.down * (2.7f * (1f - u));
            }
            if (_tipOff >= 0f && _tipOff < 1.2f)
            {
                _tipOff += Time.deltaTime;
                tips[4].localPosition = _tipAt + new Vector3(-0.5f, 1.4f, -0.6f) * _tipOff + Vector3.down * (5.2f * _tipOff * _tipOff);
                tips[4].localRotation = Quaternion.Euler(300f * _tipOff, 60f * _tipOff, 180f * _tipOff);
                if (_tipOff > 0.98f) { tips[4].localScale = Vector3.zero; _tipOff = 2f; chips.transform.position = tips[4].position; chips.Emit(18); Sound(grip, tips[4].position, 0.7f); }
            }
            // The arch: block out of block, from the feet of it up; and at the end of all this, down again from the top.
            for (int i = 0; i < 14; i++)
            {
                int k = Mathf.Min(i, 13 - i);
                float u = Pop((t - 0.08f - 0.062f * k) / 0.2f);
                Vector3 from = _blockAt[k == 0 ? i : (i < 7 ? i - 1 : i + 1)];
                Vector3 p = Vector3.Lerp(k == 0 ? from + Vector3.down * 0.8f : from, _blockAt[i], u);
                Quaternion q = Quaternion.identity;
                float size = Mathf.Max(0.01f, u);
                if (_downAt > 0f)
                {
                    float d = t - _downAt - 0.045f * (6 - k);
                    if (d > 0f)
                    {
                        float side = i < 7 ? -1f : 1f;
                        p = _blockAt[i] + new Vector3(side * (0.35f + 0.10f * k) * d, 0f, (0.3f + 0.25f * Mathf.Sin(i * 3f)) * d) + Vector3.down * (4.9f * d * d);
                        q = Quaternion.Euler(140f * d * Mathf.Sin(i * 2f), 60f * d, side * -150f * d);
                        if (p.y < 0.05f) { p.y = 0.05f - (d - Mathf.Sqrt(Mathf.Max(0f, _blockAt[i].y) / 4.9f)) * 0.7f; size = Mathf.Max(0.01f, 1f - off); }
                    }
                }
                blocks[i].localPosition = p; blocks[i].localRotation = q; blocks[i].localScale = Vector3.one * size;
            }
        }

        private void Pose(Vector3 at, float bank)
        {
            Vector3 d = at - _last;
            if (d.sqrMagnitude > 0.0004f) _facing = Vector3.Slerp(_facing, d.normalized, 1f - Mathf.Exp(-Time.deltaTime * 14f));
            _last = at;
            beast.SetPositionAndRotation(at, Quaternion.LookRotation(new Vector3(_facing.x, _facing.y * 0.7f, _facing.z)) * Quaternion.Euler(0f, 0f, bank));
        }

        private void Sit() { _last = P(0f, 2.86f, -1.15f); _facing = ahead; beast.SetPositionAndRotation(_last, Quaternion.LookRotation(ahead)); }

        private void Wakes()
        {
            if (Once(0, true)) { Sound(grow, home, 1f); rime.Play(); }
            if (Once(1, t > 0.52f)) { Sound(meet, P(0f, 2.7f, -1.1f), 1f); chips.transform.position = P(0f, 2.7f, -1.1f); chips.Emit(26); _shake = 0.03f; rime.Stop(); }
            if (Once(2, t > 1.16f)) Sound(eyesOpen, glare.position, 1f);
            if (Once(3, t > 1.62f))
            {
                Sound(burst, icicle.position, 1f); _shake = 0.07f;
                shards.transform.position = P(0f, 1.6f, -1.15f); shards.Emit(70); chips.transform.position = shards.transform.position; chips.Emit(40);
                beast.gameObject.SetActive(true);
                glare.localScale = Vector3.zero;
                cry.transform.position = P(0f, 2f, -1f); cry.PlayOneShot(call, 1f);
                trail.Play();
            }
            float g = S((t - 0.62f) / 0.42f);
            icicle.localScale = new Vector3(0.35f + 0.65f * g, Mathf.Max(0.01f, g), 0.35f + 0.65f * g);
            if (t < 1.62f) glare.localScale = new Vector3(1f, Mathf.Max(0.01f, S((t - 1.16f) / 0.10f) * (1f - 0.95f * Mathf.Clamp01(1f - Mathf.Abs(t - 1.38f) * 22f))), 1f);
            else
            {
                float b = t - 1.62f;
                for (int i = 0; i < 6; i++)
                {
                    Vector3 o = new Vector3(_huskAt[i].x, 0f, _huskAt[i].z).normalized;
                    husks[i].localPosition = _huskAt[i] + o * (5.5f * b) + Vector3.up * (1.6f * b - 4.9f * b * b);
                    husks[i].localRotation = Quaternion.AngleAxis(420f * b, Vector3.Cross(Vector3.up, o)) * Quaternion.Euler(0f, 200f * b, 0f);
                    husks[i].localScale = Vector3.one * Mathf.Max(0f, 1f - b * 1.3f);
                }
                if (b > 0.8f) icicle.gameObject.SetActive(false);
                moves.Play("Out", 0, Mathf.Clamp01(b / 1.0f) * 0.999f);
                Pose(Spline(P(0f, 0.3f, -2f), P(0f, 0.25f, -1.15f), P(0.5f, 0.55f, 1.4f), P(2.6f, 0.9f, 3.2f), S(Mathf.Max(0f, b - 0.22f) / 1.1f)), 0f);
            }
            if (t < 1.02f) { eye = P(1.55f - 0.3f * t, 0.42f, 3.35f); look = P(0f, 1.45f, -1.1f); fov = 62f; }
            else if (t < 1.60f) { float e = S((t - 1.02f) / 0.55f); eye = P(0.42f - 0.2f * e, 1.30f, 1.0f - 0.45f * e); look = glare.position; fov = 40f; }
            else { eye = P(-1.0f, 0.50f, 2.7f); look = beast.position + Vector3.up * 1.5f; fov = 66f; }
        }

        private void Shows(float s)
        {
            if (s < 1.80f)
            {
                // Once round, outside of all of it, on one wing.
                float k = s / 1.80f, a = Mathf.Lerp(38f, 344f, k) * Mathf.Deg2Rad, r = 3.75f - 0.9f * S((k - 0.8f) / 0.2f);
                Vector3 p = P(Mathf.Sin(a) * r, 0.75f + 0.5f * Mathf.Sin(k * Mathf.PI) + 2.4f * S((k - 0.72f) / 0.28f), -0.35f + Mathf.Cos(a) * r);
                if (k < 0.12f) p = Vector3.Lerp(_last, p, 0.35f);
                Pose(p, -44f * S(k * 6f) * (1f - S((k - 0.85f) / 0.15f)));
                float w = (s / 0.60f) % 1f;
                moves.Play("Fly", 0, w);
                if ((int)(s / 0.60f) >= _beats) { _beats++; Sound(flap, p, 0.9f); }
                if (Once(4, true)) Sound(swoop, p, 1f);
                if (_tipOff < 0f && Mathf.Lerp(38f, 344f, k) > 262f) { _tipOff = 0f; Sound(grip, tips[4].position, 1f); shards.transform.position = tips[4].position; shards.Emit(16); }
                eye = P(0f, 0.85f, 0.35f); look = p + Vector3.up * 1.35f; fov = 68f; roll = 10f;
                return;
            }
            roll = 0f;
            if (s < 2.55f)
            {
                float k = (s - 1.80f) / 0.75f;
                Vector3 p = Spline(P(2.6f, 1.6f, -2.2f), P(-1.0f, 3.55f, -2.6f), P(0f, 2.86f, -1.15f), P(0.1f, 2.80f, -1.1f), S(k / 0.46f));
                _last = p; _facing = Vector3.Slerp(_facing, ahead, 0.25f);
                beast.SetPositionAndRotation(p, Quaternion.LookRotation(new Vector3(_facing.x, 0f, _facing.z)));
                moves.Play("Land", 0, k * 0.999f);
                if (Once(5, k > 0.46f)) { Sound(grip, p, 1f); _shake = 0.05f; chips.transform.position = p; chips.Emit(22); fall.Emit(14); }
            }
            else
            {
                Sit();
                float k = (s - 2.55f) / 2.451f;
                moves.Play("Scream", 0, k * 0.999f);
                if (Once(6, k > 0.05f)) Sound(chirp, head.position, 0.8f);
                if (Once(7, k > 0.36f)) { cry.transform.position = head.position; cry.PlayOneShot(scream, 1f); fall.Emit(60); trail.Stop(); }
                if (Once(8, k > 0.88f)) Sound(chirp, head.position, 1f);
                if (k > 0.36f && k < 0.64f) { _shake = Mathf.Max(_shake, 0.022f); breath.transform.SetPositionAndRotation(muzzle.position, muzzle.rotation * Quaternion.Euler(-14f, 0f, 0f)); breath.Emit(3); }
            }
            if (s < 3.40f) { float e = S((s - 1.8f) / 1.6f); eye = P(1.35f - 0.5f * e, 0.62f, 4.1f - 0.5f * e); look = P(0f, 3.75f, -1.15f); fov = 60f; }
            else if (s < 4.35f) { eye = P(-0.85f, 4.05f, 1.25f - 0.15f * (s - 3.4f)); look = head.position + Vector3.down * 0.10f; fov = 58f; }
            else { float e = S((s - 4.35f) / 0.65f); eye = P(0.45f, 2.75f, 1.15f + 0.25f * e); look = head.position; fov = 46f; }
        }

        // Where it is, k of the way through: off the arch, up and back, down behind it, through it, along the ground, and up over them.
        private Vector3 Flight(float k)
        {
            Vector3 top = P(0f, 2.86f, -1.15f), high = P(0.4f, 3.9f, -3.3f), low = P(0f, 0.75f, -3.1f), gate = P(0f, 0.12f, -1.15f), near = home + _to * (_far - 1.4f * girth) + Vector3.up * 0.10f, over = marks[0] + Vector3.up * (2.1f + 0.6f * girth), gone = home + _to * (_far + 2.6f) + Vector3.up * 5.2f;
            if (k < 0.12f) return top;
            if (k < 0.34f) return Spline(top - ahead * 0.6f, top, high, low, S((k - 0.12f) / 0.22f));
            if (k < 0.44f) return Spline(top, high, low, gate, (k - 0.34f) / 0.10f);
            if (k < 0.50f) return Spline(high, low, gate, near, (k - 0.44f) / 0.06f);
            if (k < 0.76f) return Vector3.Lerp(gate, near, (k - 0.50f) / 0.26f);
            if (k < 0.87f) return Spline(gate, near, over, gone, (k - 0.76f) / 0.11f);
            return Spline(near, over, gone, gone + (gone - over), (k - 0.87f) / 0.13f);
        }

        private void Dives(float k)
        {
            Vector3 p = Flight(k);
            if (k < 0.12f) Sit(); else if (k < 0.36f) { _last = p; beast.SetPositionAndRotation(p, Quaternion.LookRotation(ahead)); } else Pose(p, 0f);
            moves.Play("Drop", 0, k * 0.999f);
            if (Once(9, k > 0.11f)) { Sound(flap, p, 1f); chips.transform.position = P(0f, 2.8f, -1.1f); chips.Emit(16); }
            if (Once(10, k > 0.24f)) Sound(flap, p, 1f);
            if (Once(11, k > 0.36f)) { Sound(swoop, p, 1f); trail.Play(); }
            if (Once(12, k > 0.50f)) { Sound(scrape, p, 1f); Sound(row, home, 1f); cry.transform.position = p; cry.PlayOneShot(call, 0.8f); }
            if (k > 0.49f && k < 0.77f) { powder.transform.position = clawL.position; powder.Emit(2); powder.transform.position = clawR.position; powder.Emit(2); _shake = Mathf.Max(_shake, 0.012f); }
            if (Once(13, k > 0.80f)) Sound(flap, p, 1f);
            Furrow((k - 0.53f) / 0.47f, false);
            Vector3 side = Vector3.Cross(Vector3.up, _to);
            if (k < 0.33f) { eye = P(0.35f, 0.80f, 3.6f); look = p + Vector3.up * 1.3f; fov = 60f; }
            else if (k < 0.53f) { eye = P(0.22f, 0.34f, 2.5f); look = Vector3.Lerp(p + Vector3.up * 1.2f, P(0f, 1.2f, -1.15f), 0.35f); fov = 62f; }
            else if (k < 0.755f)
            {
                // Just ahead of it, looking back at what's coming up behind.
                float along = Mathf.Min(Vector3.Dot(p - home, _to) + 3.0f, _far - 0.6f * girth);
                eye = home + _to * along + side * (0.75f + 0.8f * S((k - 0.68f) / 0.07f)) + Vector3.up * 0.42f; look = p + Vector3.up * 1.0f; fov = 66f; roll = -5f;
            }
            else { float e = S((k - 0.755f) / 0.1f); roll = 0f; eye = home + _to * Mathf.Max(1.4f, _far - 3.7f * girth) + side * (2.1f * girth) + Vector3.up * (0.75f + 0.3f * e); look = marks[0] + Vector3.up * (1.35f * girth) - _to * 0.6f; fov = 62f; }
        }

        // The ground stands up, blade by blade, from here to there; the last of it is where they are at u = 1.
        private void Furrow(float u, bool quick)
        {
            int all = quick ? 6 : blades.Length;
            float reach = quick ? _far - 0.6f : _far - 0.95f * girth, start = quick ? 0.5f : -0.6f;
            Vector3 side = Vector3.Cross(Vector3.up, _to);
            while (_up < all && u > 0.04f + 0.90f * _up / all)
            {
                Vector3 at = home + _to * Mathf.Lerp(start, reach, (_up + 0.5f) / all) + side * (0.26f * Mathf.Sin(_up * 2.4f));
                blades[_up].SetPositionAndRotation(at + Vector3.down * 0.02f, Quaternion.LookRotation(_to) * Quaternion.Euler(0f, 24f * Mathf.Sin(_up * 1.7f), 0f));
                blades[_up].gameObject.SetActive(true);
                chips.transform.position = at + Vector3.up * 0.2f; chips.Emit(quick ? 3 : 5);
                if (quick) Sound(grip, at, 0.35f);
                _up++;
            }
            float off = quick ? S((t - tHit - 0.3f) / 0.3f) : 0f;
            for (int i = 0; i < _up; i++)
            {
                float since = (u - 0.04f - 0.90f * i / all) * (quick ? tHit : 0.47f * ATTACKS), g = Pop(since / 0.24f) * (quick ? 0.42f : 0.62f + 0.5f * i / all) * (1f - off);
                blades[i].localScale = new Vector3(0.7f * g + 0.3f * g * girth, Mathf.Max(0.01f, g), g);
            }
            if (quick && u >= 1f)
            {
                if (Once(0, true)) { wall.gameObject.SetActive(true); wall.SetPositionAndRotation(marks[0], Quaternion.LookRotation(_to)); Sound(wallUp, marks[0], 0.5f); chips.transform.position = marks[0] + Vector3.up; chips.Emit(14); }
                wall.localScale = Vector3.one * (0.5f * Mathf.Max(0.01f, Pop((t - tHit) / 0.2f) * (1f - off)));
            }
        }

        private void Stands(float s)
        {
            if (Once(14, true))
            {
                Sound(wallUp, marks[0], 1f); _shake = 0.09f;
                wall.SetPositionAndRotation(marks[0], Quaternion.LookRotation(_to));
                wall.gameObject.SetActive(true);
                shards.transform.position = marks[0] + Vector3.up; shards.Emit(40); powder.transform.position = marks[0] + Vector3.up * 0.3f; powder.Emit(30); chips.transform.position = marks[0] + Vector3.up * 0.5f; chips.Emit(40);
            }
            Furrow(2f, false);
            float g = Pop(s / 0.26f) * (0.45f + 0.62f * girth);
            wall.localScale = new Vector3(g, g * (0.94f + 0.06f * girth), g);
            Vector3 p = home + _to * (_far + 2.6f + 3f * s) + Vector3.up * (5.2f + 2.4f * s);
            Pose(p, 0f); moves.Play("Fly", 0, (s / 0.72f) % 1f);
            Vector3 side = Vector3.Cross(Vector3.up, _to);
            eye = home + _to * Mathf.Max(1.4f, _far - 3.7f * girth) + side * (2.1f * girth + 0.3f * s) + Vector3.up * 1.05f; look = marks[0] + Vector3.up * (1.25f * girth) - _to * (0.6f - 0.4f * s); fov = 62f;
        }

        private void Leaves(float k)
        {
            k = Mathf.Clamp01(k);
            float off = S((k - 0.30f) / 0.25f);
            wall.localScale = Vector3.one * Mathf.Max(0.01f, (0.45f + 0.62f * girth) * (1f - off));
            for (int i = 0; i < _up; i++) blades[i].localScale = Vector3.one * Mathf.Max(0.01f, (0.62f + 0.5f * i / blades.Length) * (1f - off));
            // From behind us, over our heads and the arch, and away.
            Vector3 a = home + _to * (_far + 3f) + Vector3.up * 6.5f, b = P(-0.6f, 3.5f, 1.8f), c = P(0.4f, 5.0f, -5f), d = P(3f, 11f, -20f);
            float u = k * 2.6f;
            Vector3 p = u < 1f ? Vector3.Lerp(a, b, u) + Vector3.down * (0.8f * Mathf.Sin(u * Mathf.PI)) : u < 1.5f ? Spline(a, b, c, d, (u - 1f) / 0.5f) : Spline(b, c, d, d + (d - c), (u - 1.5f) / 1.1f);
            Pose(p, 14f * Mathf.Sin(k * 7f));
            moves.Play("Fly", 0, (k * GOES / 0.66f) % 1f);
            if ((int)(k * GOES / 0.66f) + 100 > _beats && k > 0.2f) { _beats = (int)(k * GOES / 0.66f) + 101; Sound(flap, p, 1f - 0.7f * k); }
            if (Once(15, k > 0.36f)) { cry.transform.position = p; cry.PlayOneShot(call, 1f); }
            if (Once(16, k > 0.46f)) { _downAt = t; Sound(collapse, P(0f, 1.5f, -1f), 1f); _shake = 0.05f; chips.transform.position = P(0f, 2.6f, -1.1f); chips.Emit(40); }
            if (Once(17, k > 0.60f)) { powder.transform.position = P(-1.2f, 0.2f, -1.1f); powder.Emit(20); powder.transform.position = P(1.2f, 0.2f, -1.1f); powder.Emit(20); trail.Stop(); }
            if (Once(18, k > 0.96f)) { glint.transform.position = p + Vector3.up * 1.3f; glint.Emit(2); beast.gameObject.SetActive(false); }
            eye = P(1.05f, 0.62f, 3.7f); look = Vector3.Lerp(P(0f, 1.9f, -1.15f), P(0.3f, 4.6f, -5f), S((k - 0.55f) / 0.35f)); fov = 64f;
        }
    }
}
