using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Frost Shard: the thinnest ice in the circus (Tools/blender/spells/frost_shard.py, Editor/Spells/FrostShardBuilder.cs).
    ///   arrival   a pond freezes over, a wagon comes sliding in on it and stops, its door bangs, and out he comes on skates; once round, and a spin
    ///   display   a snowman, strapped to a wheel, going round. One; two; a third after a turn; the last with his back to it, looking at his nails:
    ///             it takes off the hat. He bows
    ///   attack    one, two, and the camera goes with the third
    ///   result    whoever it's for is on a wheel of frost of their own, with blades all round them
    ///   exit      he bows to that as well. Something creaks. He looks at his feet; he looks at us. His hand comes back for the hat
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class FrostShard : UdonSharpBehaviour
    {
        public const int CARD = 112;
        public const float ARRIVES = 3.0f, ATTACKS = 2.4f, LANDS = 1.3f, GOES = 2.4f, QUICK = 0.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform thrower, face, palmR, palmL, pond, ice, bank, wagon, door, poles, stand, board, snowHat, bowler, flakeAll, flake;
        public Transform[] wheels, floes, lamps, fanR, fanL, blades, pins;
        public Animator he;
        public ParticleSystem frost, flurry, spray, snowfall, glint, chips, water, rime;
        public AudioSource ears, music;
        public AudioClip organ, glide, sprayed, rumble, whip, stick, drumroll, cymbal, freeze, creak, splash, bloop;

        private const float FLIGHT = 0.20f;
        private readonly Vector3 _boardAt = new Vector3(-2.15f, 1.20f, 0.62f);
        private Vector3 _side, _faces, _across, _way, _chest, _handAt, _face;
        private Vector3[] _floeAt = new Vector3[7];
        private Vector3[] _spots = new Vector3[4];
        private Vector3 _wagonAt, _hatAt;
        private bool _kept;
        private int _next, _stuck;
        private float _wheel, _speed;

        private Vector3 Pt(float x, float y, float z) { return home + _side * x + Vector3.up * y + ahead * z; }
        private float Curve(float x) { x = Mathf.Clamp01(x); return x * x * (3f - 2f * x); }
        private float Over(float x) { x = Mathf.Clamp01(x); float y = x - 1f; return 1f + y * y * (2.7f * y + 1.7f); }
        private void Hear(AudioClip c, Vector3 p, float v) { if (c == null) return; ears.transform.position = p; ears.PlayOneShot(c, v); }
        private bool Past(int step, bool now) { if (_next != step || !now) return false; _next = step + 1; return true; }

        public void Open()
        {
            if (!_kept)
            {
                _kept = true;
                _wagonAt = wagon.localPosition;
                _hatAt = snowHat.localPosition;
                for (int i = 0; i < 7; i++) _floeAt[i] = floes[i].localPosition;
            }
            _side = Vector3.Cross(Vector3.up, ahead);
            _faces = new Vector3(2.15f, 0f, -0.62f).normalized;           // the wheel's, in the pond's own axes
            _across = Vector3.Cross(Vector3.up, _faces);
            _spots[0] = _across * -0.40f + Vector3.up * 0.50f;
            _spots[1] = _across * 0.44f + Vector3.up * -0.12f;
            _spots[2] = _across * -0.42f + Vector3.up * -0.34f;
            _spots[3] = _across * 0.05f + Vector3.up * 0.86f;
            _way = marks[0] - home; _way.y = 0f; _way.Normalize();
            _chest = marks[0] + Vector3.up * (1.15f * girth);
            _next = 0; _stuck = 0; _wheel = 0f; _speed = 0f; roll = 0f;
            he.speed = 0f;
            pond.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            thrower.gameObject.SetActive(false);
            pond.gameObject.SetActive(!small);
            bowler.gameObject.SetActive(false);
            flakeAll.gameObject.SetActive(false);
            snowHat.localPosition = _hatAt; snowHat.localRotation = Quaternion.identity;
            for (int i = 0; i < 7; i++) { floes[i].localPosition = _floeAt[i]; floes[i].localRotation = Quaternion.identity; }
            for (int i = 0; i < 3; i++) { fanR[i].localScale = Vector3.zero; fanL[i].localScale = Vector3.zero; }
            for (int i = 0; i < blades.Length; i++) blades[i].gameObject.SetActive(false);
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        public void Play()
        {
            if (small) { Dart(); return; }
            Scene();
            if (t < tShow) Arrive();
            else if (t < tHold) Act(t - tShow);
            else if (t < tGo) { thrower.SetPositionAndRotation(Pt(0f, 0.05f, 0f), Quaternion.LookRotation(ahead)); he.Play("Wait", 0, ((t - tHold) / 2.4f) % 1f); }
            else if (t < tHit) Throws(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Falls((t - tHit - LANDS) / GOES);
        }

        // ------------------------------------------------------------------ the pond and what stands on it
        private void Scene()
        {
            float off = Curve((t - (tEnd - 0.45f)) / 0.4f), on = 1f - off;
            float f = Curve(t / 0.5f) * on;
            ice.localScale = new Vector3(0.03f + 0.97f * f, 1f, 0.03f + 0.97f * f);
            for (int i = 0; i < 7; i++) floes[i].localScale = Vector3.one * Mathf.Max(0.01f, Curve(t / 0.2f) * on);
            bank.localPosition = Vector3.down * (0.55f * (1f - Curve((t - 0.22f) / 0.4f) * on));
            poles.localPosition = Vector3.down * (3.1f * (1f - Over((t - 0.35f) / 0.45f) * on));
            stand.localPosition = new Vector3(_boardAt.x, -2.4f * (1f - Over((t - 0.5f) / 0.45f) * on), _boardAt.z);
            for (int i = 0; i < lamps.Length; i++)
            {
                lamps[i].localScale = Vector3.one * Mathf.Max(0.01f, Over((t - 0.85f - 0.08f * i) / 0.25f) * on);
                lamps[i].localRotation = Quaternion.Euler(5f * Mathf.Sin(t * 1.7f + i), 0f, 7f * Mathf.Sin(t * 1.3f + 1.7f * i));
            }
            // It slides the last of the way with its wheels locked, and rocks back.
            float in_ = Mathf.Clamp01((t - 0.12f) / 0.85f), gone = 1f - Mathf.Pow(1f - in_, 2.2f), x = -4.4f * (1f - gone);
            float rock = t > 0.97f ? 4.5f * Mathf.Exp(-(t - 0.97f) * 5f) * Mathf.Sin((t - 0.97f) * 17f) : -2.5f * in_;
            wagon.localPosition = _wagonAt + Vector3.right * x + Vector3.down * (3f * off);
            wagon.localRotation = Quaternion.Euler(0f, 0f, rock);
            wagon.localScale = Vector3.one * Mathf.Max(0.01f, Over((t - 0.05f) / 0.22f));
            for (int i = 0; i < 4; i++) wheels[i].localRotation = Quaternion.Euler(0f, 0f, -Mathf.Min(x, -0.7f) / 0.405f * Mathf.Rad2Deg);
            door.localRotation = Quaternion.Euler(0f, 118f * Over((t - 0.98f) / 0.14f), 0f);
            // The wheel.
            float want = t > tShow + 0.2f && t < tShow + 3.05f ? 400f : 0f;
            if (t < tShow + 3.05f) { _speed = Mathf.MoveTowards(_speed, want, Time.deltaTime * 900f); _wheel += _speed * Time.deltaTime; }
            else
            {
                // On to upright, and a little past.
                float s = t - tShow - 3.05f, stop = Mathf.Ceil((_wheel + 120f) / 360f) * 360f;
                if (_speed >= 0f) { _speed = -1f; _from = _wheel; _to = stop; }
                _wheel2 = Mathf.Lerp(_from, _to, 1f - Mathf.Pow(1f - Mathf.Clamp01(s / 0.7f), 2.5f)) + 9f * Mathf.Exp(-s * 3f) * Mathf.Sin(s * 13f);
            }
            board.localRotation = Quaternion.AngleAxis(t < tShow + 3.05f ? _wheel : _wheel2, _faces);
            for (int i = 0; i < _stuck; i++)
            {
                Vector3 n = -_faces + _across * (0.18f * Mathf.Sin(i * 2f)) + Vector3.up * (0.14f * Mathf.Cos(i * 3f));
                blades[i].SetPositionAndRotation(board.TransformPoint(_spots[i] + _faces * 0.19f), board.rotation * Quaternion.LookRotation(n));
                if (off > 0.5f) blades[i].gameObject.SetActive(false);
            }
        }

        private float _from, _to, _wheel2;

        private void Fan(Transform[] fan, int n) { for (int i = 0; i < 3; i++) fan[i].localScale = i < n ? Vector3.one : Vector3.zero; }

        // Out of the door, down over the steps, once round the ice, in to the middle.
        private Vector3 Way(float k)
        {
            if (k < 0.24f) { float u = k / 0.24f; Vector3 a = new Vector3(0f, 0.62f, -2.35f), b = new Vector3(0.62f, 0f, -1.42f); Vector3 q = Vector3.Lerp(a, b, u); q.y = 0.62f * (1f - u) + 1.5f * u * (1f - u); return q; }
            float v = (k - 0.24f) / 0.76f, r = 1.55f * (1f - Curve((v - 0.55f) / 0.45f)), g = Mathf.Lerp(156f, -176f, v) * Mathf.Deg2Rad;
            return new Vector3(Mathf.Sin(g) * r, 0f, Mathf.Cos(g) * r);
        }

        private void Arrive()
        {
            if (Past(0, true)) { Hear(freeze, home, 0.6f); frost.Play(); flurry.transform.position = Pt(-4.0f, 0.5f, -2.8f); flurry.Emit(30); music.transform.position = Pt(0f, 1.5f, -2.5f); music.clip = organ; music.Play(); snowfall.Play(); }
            if (Past(1, t > 0.12f)) Hear(rumble, Pt(-2f, 0.5f, -2.8f), 1f);
            if (Past(2, t > 0.5f)) frost.Stop();
            if (Past(3, t > 0.80f)) { spray.transform.position = Pt(-0.9f, 0.1f, -2.3f); spray.Emit(26); }
            if (Past(4, t > 1.0f)) { Hear(stick, Pt(0f, 1f, -2.4f), 0.7f); thrower.gameObject.SetActive(true); }
            if (Past(5, t > 1.28f)) { Hear(glide, home, 1f); spray.transform.position = Pt(0.6f, 0.08f, -1.4f); spray.Emit(16); }
            if (Past(6, t > 2.72f)) { Hear(sprayed, home, 1f); spray.transform.position = Pt(0f, 0.1f, 0f); spray.Emit(46); Fan(fanR, 3); Fan(fanL, 3); glint.transform.position = palmR.position; glint.Emit(5); }
            if (t < 2.05f)
            {
                float k = Mathf.Clamp01((t - 1.0f) / 1.05f);
                Vector3 p = Way(k), d = Way(Mathf.Min(1f, k + 0.02f)) - Way(Mathf.Max(0f, k - 0.02f)); d.y = 0f;
                _face = Vector3.Slerp(_face, (_side * d.x + ahead * d.z).normalized, k < 0.05f ? 1f : 0.35f);
                if (k >= 1f || d.sqrMagnitude < 0.0001f) _face = ahead;
                thrower.SetPositionAndRotation(Pt(p.x, p.y + 0.05f, p.z), Quaternion.LookRotation(_face));
                he.Play("Glide", 0, k * 0.999f);
                if (k > 0.3f && k < 0.95f) { spray.transform.position = thrower.position; spray.Emit(1); }
            }
            else
            {
                float k = Mathf.Clamp01((t - 2.05f) / 0.95f);
                _face = Vector3.Slerp(_face, ahead, 0.2f);
                thrower.SetPositionAndRotation(Pt(0f, 0.05f, 0f), Quaternion.LookRotation(_face));
                he.Play("Spin", 0, k * 0.999f);
                if (k > 0.2f && k < 0.62f) { spray.transform.position = Pt(0f, 0.08f, 0f); spray.Emit(2); }
            }
            if (t < 1.0f) { eye = Pt(1.75f, 0.28f + 0.25f * t, 2.55f); look = Pt(-0.35f, 0.85f, -1.8f); fov = 60f; }
            else if (t < 2.05f) { eye = Pt(0f, 0.55f, 0f); look = thrower.position + Vector3.up * 0.95f; fov = 66f; roll = 6f * Mathf.Sin((t - 1f) * 3f); }
            else { float e = Curve((t - 2.05f) / 0.95f); roll = 0f; eye = Pt(-0.55f + 0.3f * e, 0.70f + 0.3f * e, 2.35f + 0.25f * e); look = Pt(0f, 1.05f, 0f); fov = 50f; }
        }

        // Off his hand and into the wheel.
        private void Fly(int i, Vector3 from, float u)
        {
            Vector3 to = board.TransformPoint(_spots[i] + _faces * 0.19f);
            blades[i].gameObject.SetActive(true);
            blades[i].SetPositionAndRotation(Vector3.Lerp(from, to, u), Quaternion.LookRotation(to - from) * Quaternion.Euler(0f, 0f, 700f * u));
        }

        private void Act(float s)
        {
            thrower.SetPositionAndRotation(Pt(0f, 0.05f, 0f), Quaternion.LookRotation(ahead));
            he.Play("Show", 0, s / 5.001f);
            float off = s < 1.2f ? 0.90f : s < 1.7f ? 1.33f : s < 2.4f ? 1.83f : 2.88f;
            int which = s < 1.2f ? 0 : s < 1.7f ? 1 : s < 2.4f ? 2 : 3;
            if (Past(7, s > 0.90f)) { _handAt = palmR.position; Fan(fanR, 2); Hear(whip, _handAt, 0.9f); }
            if (Past(8, s > 0.90f + FLIGHT)) Struck(0);
            if (Past(9, s > 1.33f)) { _handAt = palmL.position; Fan(fanL, 2); Hear(whip, _handAt, 0.9f); }
            if (Past(10, s > 1.33f + FLIGHT)) Struck(1);
            if (Past(11, s > 1.83f)) { _handAt = palmR.position; Fan(fanR, 1); Hear(whip, _handAt, 1f); }
            if (Past(12, s > 1.83f + FLIGHT)) { Struck(2); Hear(drumroll, Pt(0f, 1f, -2f), 1f); }
            if (Past(13, s > 2.88f)) { _handAt = palmR.position; Fan(fanR, 0); Hear(whip, _handAt, 1f); }
            if (Past(14, s > 2.88f + FLIGHT)) { Struck(3); Hear(cymbal, Pt(0f, 1f, -2f), 1f); }
            if (Past(15, s > 4.70f)) { Fan(fanR, 1); Fan(fanL, 2); glint.transform.position = palmR.position; glint.Emit(4); }
            if (s >= off && s < off + FLIGHT && _stuck == which) Fly(which, _handAt, (s - off) / FLIGHT);
            if (_stuck == 4)
            {
                float q = Mathf.Clamp01((s - 2.88f - FLIGHT) / 0.07f);
                snowHat.localPosition = _hatAt + (Vector3.up * 0.27f + _across * 0.05f - _faces * 0.02f) * q;
                snowHat.localRotation = Quaternion.AngleAxis(24f * q, _faces);
            }
            if (s < 0.78f) { eye = Pt(0.15f, 1.20f, 3.15f); look = Pt(-1.05f, 1.02f, 0.25f); fov = 58f; }
            else if (s < 1.62f) { eye = Pt(1.25f, 1.50f, 1.25f); look = Pt(-1.15f, 1.10f, 0.40f); fov = 52f; }
            else if (s < 1.83f) { eye = palmR.position + _side * 0.55f + Vector3.up * 0.18f - ahead * 0.35f; look = palmR.position; fov = 52f; }
            else if (s < 2.42f)
            {
                // With it.
                Vector3 b = stand.position + Vector3.up * _boardAt.y, f = _side * _faces.x + ahead * _faces.z;
                float u = Mathf.Clamp01((s - 1.83f) / FLIGHT);
                eye = Vector3.Lerp(_handAt + f * 0.6f, b + f * 0.98f, u) + Vector3.up * 0.10f; look = b + Vector3.up * 0.1f; fov = 68f; roll = u >= 1f ? 0f : 10f;
            }
            else if (s < 3.28f) { eye = Pt(1.95f, 1.32f, -0.42f); look = Pt(-0.5f, 1.26f, 0.12f); fov = 44f; roll = 0f; }
            else if (s < 3.82f) { Vector3 b = stand.position + Vector3.up * _boardAt.y, f = _side * _faces.x + ahead * _faces.z; eye = b + f * 1.45f + Vector3.Cross(Vector3.up, f) * 0.35f + Vector3.up * 0.12f; look = b + Vector3.up * 0.32f; fov = 48f; }
            else { float e = Curve((s - 3.82f) / 1.18f); eye = Pt(0.75f - 0.45f * e, 0.78f + 0.2f * e, 3.1f - 0.5f * e); look = Pt(0f, 1.05f + 0.1f * e, 0f); fov = 52f; }
        }

        private void Struck(int i)
        {
            _stuck = i + 1;
            Vector3 p = board.TransformPoint(_spots[i] + _faces * 0.05f);
            Hear(stick, p, 1f);
            chips.transform.position = p; chips.Emit(9);
        }

        // One, two, three: the wheel of frost behind them grows as each gets there.
        private void Throws(float s)
        {
            thrower.SetPositionAndRotation(Pt(0f, 0.05f, 0f), Quaternion.LookRotation(_way));
            he.Play("Throw", 0, s / (ATTACKS + 0.001f));
            float third = ATTACKS;
            if (Past(16, s > 0.624f)) { _handAt = palmR.position; Fan(fanR, 0); blades[4].gameObject.SetActive(true); Hear(whip, _handAt, 1f); }
            if (Past(17, s > 1.104f)) { _handL = palmL.position; Fan(fanL, 0); Fan(fanR, 1); blades[5].gameObject.SetActive(true); Hear(whip, _handL, 1f); }
            if (Past(18, s > 1.30f)) { blades[4].gameObject.SetActive(false); Grow(0); }
            if (Past(19, s > 1.584f)) { _hand3 = palmR.position; Fan(fanR, 0); blades[6].gameObject.SetActive(true); Hear(whip, _hand3, 1f); }
            if (Past(20, s > 1.78f)) { blades[5].gameObject.SetActive(false); Grow(1); }
            Vector3 sd = Vector3.Cross(Vector3.up, _way), back = _way * (0.5f * girth);
            Soar(4, _handAt, _chest - sd * (0.86f * girth) + back, (s - 0.624f) / 0.676f, 0.10f);
            Soar(5, _handL, _chest + sd * (0.86f * girth) + back, (s - 1.104f) / 0.676f, 0.10f);
            Soar(6, _hand3, _chest - _way * (0.35f * girth), (s - 1.584f) / (third - 1.584f), 0.05f);
            Spread(s);
            if (s < 0.60f) { eye = Pt(-0.85f, 1.05f, 2.25f); look = thrower.position + Vector3.up * 1.15f; fov = 46f; }
            else if (s < 1.02f) { eye = thrower.position - _way * 1.25f + sd * 0.85f + Vector3.up * 1.72f; look = _chest; fov = 46f; }
            else if (s < 1.584f) { eye = thrower.position + sd * 1.65f + _way * 0.95f + Vector3.up * 0.95f; look = thrower.position + Vector3.up * 1.12f + _way * 0.15f; fov = 48f; }
            else
            {
                Vector3 p = blades[6].position;
                float left = Vector3.Dot(_chest - p, _way), room = Mathf.Max(left + 0.62f, 2.1f * girth);
                eye = _chest - _way * room + Vector3.up * (0.13f + 0.25f * (1f - Mathf.Clamp01(left / 3f))) + sd * 0.10f; look = _chest; fov = 62f; roll = -9f * (1f - Mathf.Clamp01((s - 1.584f) * 2f));
            }
        }

        private Vector3 _handL, _hand3;
        private float _grown, _wanted;

        private void Soar(int i, Vector3 from, Vector3 to, float u, float arch)
        {
            if (u < 0f || u > 1f) return;
            Vector3 p = Vector3.Lerp(from, to, u) + Vector3.up * (arch * 4f * u * (1f - u));
            blades[i].SetPositionAndRotation(p, Quaternion.LookRotation(to - from) * Quaternion.Euler(0f, 0f, 900f * u));
            blades[i].localScale = Vector3.one * Mathf.Lerp(1f, 1.5f * girth, u);
            glint.transform.position = p; glint.Emit(1);
        }

        private void Grow(int part)
        {
            Vector3 sd = Vector3.Cross(Vector3.up, _way);
            if (part == 0)
            {
                _grown = 0f; _wanted = 0f;
                flakeAll.SetPositionAndRotation(marks[0] + _way * (0.62f * girth), Quaternion.LookRotation(-_way));
                flakeAll.localScale = Vector3.one * girth;
                flakeAll.gameObject.SetActive(true);
                for (int i = 0; i < pins.Length; i++) pins[i].localScale = Vector3.zero;
            }
            _wanted = part == 0 ? 0.45f : part == 1 ? 0.72f : 1f;
            int upTo = part == 0 ? 3 : part == 1 ? 6 : pins.Length;
            for (int i = 0; i < upTo; i++) pins[i].localScale = Vector3.one * (1f / _wanted);
            Vector3 p = part == 2 ? _chest : _chest + sd * (part == 0 ? -0.8f * girth : 0.8f * girth);
            Hear(stick, p, 0.9f); Hear(freeze, p, part == 2 ? 1f : 0.45f);
            chips.transform.position = p; chips.Emit(part == 2 ? 30 : 10);
            rime.transform.position = p; rime.Emit(part == 2 ? 34 : 8);
        }

        private void Spread(float s)
        {
            if (!flakeAll.gameObject.activeSelf) return;
            _grown = Mathf.Lerp(_grown, _wanted, 1f - Mathf.Exp(-Time.deltaTime * 22f));
            flake.localScale = Vector3.one * Mathf.Max(0.01f, _grown);
            flake.localRotation = Quaternion.Euler(0f, 0f, 60f * (1f - _grown));
        }

        private void Lands(float s)
        {
            if (Past(21, true)) { blades[6].gameObject.SetActive(false); Grow(2); }
            thrower.SetPositionAndRotation(Pt(0f, 0.05f, 0f), Quaternion.LookRotation(_way));
            he.Play("Throw", 0, 0.999f);
            Spread(s);
            Vector3 sd = Vector3.Cross(Vector3.up, _way);
            float far = Vector3.Dot(marks[0] - home, _way), d = Mathf.Min((3.7f - 0.35f * s) * girth, far - 1.1f);
            roll = 0f;
            eye = _chest - _way * d + sd * (0.75f * girth) + Vector3.up * (0.10f + 0.05f * s); look = _chest + Vector3.up * 0.02f; fov = 52f;
        }

        private void Falls(float k)
        {
            k = Mathf.Clamp01(k);
            Spread(k);
            if (k > 0.35f) flakeAll.localScale = Vector3.one * (girth * Mathf.Max(0.01f, 1f - Curve((k - 0.35f) / 0.25f)));
            if (Past(22, k > 0.29f)) Hear(creak, home, 1f);
            if (Past(23, k > 0.52f)) { bowler.SetPositionAndRotation(face.position + Vector3.up * 0.10f, Quaternion.LookRotation(ahead)); bowler.gameObject.SetActive(true); }
            if (Past(24, k > 0.555f)) { Hear(splash, home, 1f); water.transform.position = Pt(0f, 0.08f, 0f); water.Emit(46); _hatY = bowler.position.y - home.y; }
            if (Past(25, k > 0.66f)) Hear(bloop, home, 1f);
            if (Past(26, k > 0.95f)) { water.Emit(10); Hear(bloop, home, 0.7f); snowfall.Stop(); }
            // Creaking, they shift; and then there's nothing under him.
            float shift = Curve((k - 0.29f) / 0.05f), drop = Mathf.Clamp01((k - 0.52f) / 0.10f), calm = Curve((k - 0.62f) / 0.2f);
            for (int i = 0; i < 7; i++)
            {
                Vector3 c = new Vector3(_floeAt[i].x, 0f, _floeAt[i].z).normalized, ax = Vector3.Cross(Vector3.up, c);
                float tip = 4f * shift * Mathf.Sin(i * 2.3f) + (drop > 0f ? -58f * Mathf.Sin(Mathf.Min(1f, drop * 1.2f) * Mathf.PI * 0.5f) * (1f - calm) - 7f * calm * Mathf.Sin(t * 2.4f + i) : 0f);
                floes[i].localPosition = _floeAt[i] + c * (0.10f * drop) + Vector3.down * (0.012f * shift + 0.05f * drop * (1f - calm) + 0.010f * calm);
                floes[i].localRotation = Quaternion.AngleAxis(tip, ax);
                if (calm > 0f) floes[i].localScale = Vector3.one * (1f - 0.25f * calm);
            }
            float y = k < 0.52f ? 0f : k < 0.78f ? -2.7f * drop * drop : k < 0.88f ? Mathf.Lerp(-2.7f, -1.93f, Curve((k - 0.78f) / 0.09f)) : Mathf.Lerp(-1.93f, -3f, Curve((k - 0.93f) / 0.07f));
            thrower.SetPositionAndRotation(Pt(0f, 0.05f + y, 0f), Quaternion.LookRotation(Vector3.Slerp(_way, ahead, Curve(k * 6f))));
            he.Play("Fall", 0, k * 0.999f);
            if (k > 0.52f)
            {
                // The hat stays where it was a moment, and comes down on the water.
                float f = Mathf.Clamp01((k - 0.555f) / 0.13f), h = k < 0.555f ? bowler.position.y - home.y : Mathf.Lerp(_hatY, 0.045f, f * f) + (f >= 1f ? 0.012f * Mathf.Sin(t * 5f) : 0f);
                if (k > 0.90f) h += Mathf.Min(0f, y + 1.93f);
                bowler.SetPositionAndRotation(Pt(0.10f * Mathf.Sin(f * 5f) * (1f - f) + 0.02f, h, 0.03f), Quaternion.LookRotation(ahead) * Quaternion.Euler(10f * Mathf.Sin(f * 7f) * (1f - f), 40f * f, 14f * Mathf.Sin(f * 9f) * (1f - f)));
                if (k > 0.985f) bowler.gameObject.SetActive(false);
            }
            if (k < 0.29f) { eye = Pt(0.35f, 1.0f, 2.75f); look = Pt(0f, 1.0f, 0f); fov = 50f; }
            else if (k < 0.395f) { eye = Pt(0.62f, 0.20f, 1.25f); look = Pt(0f, 0.10f, 0f); fov = 46f; }
            else if (k < 0.60f) { eye = Pt(0.1f, 1.25f, 2.6f); look = Pt(0f, 1.22f - 0.35f * drop, 0f); fov = 50f; }
            else { float e = Curve((k - 0.6f) / 0.4f); eye = Pt(0.6f - 0.15f * e, 1.05f - 0.2f * e, 1.75f - 0.3f * e); look = Pt(0f, 0.08f, 0f); fov = 44f; }
        }

        private float _hatY;

        // A minion's: one blade.
        private void Dart()
        {
            float k = Mathf.Clamp01(t / tHit);
            if (Past(0, true)) { for (int i = 0; i < count; i++) blades[4 + i % 4].gameObject.SetActive(true); Hear(whip, home, 0.7f); }
            for (int i = 0; i < count && i < 4; i++)
            {
                Vector3 a = home + Vector3.up * 1.2f, b = marks[i] + Vector3.up * 1.1f;
                Vector3 p = Vector3.Lerp(a, b, k * k);
                blades[4 + i].SetPositionAndRotation(p, Quaternion.LookRotation(b - a) * Quaternion.Euler(0f, 0f, 900f * k));
                blades[4 + i].localScale = Vector3.one * (k < 1f ? Mathf.Min(1.1f, 6f * t) : 0f);
                if (k < 1f) { glint.transform.position = p; glint.Emit(1); }
            }
            if (_next == 1 && t >= tHit) { _next = 2; for (int i = 0; i < count; i++) { Vector3 p = marks[i] + Vector3.up * 1.1f; chips.transform.position = p; chips.Emit(12); rime.transform.position = p; rime.Emit(10); Hear(freeze, p, 0.6f); } }
        }
    }
}
