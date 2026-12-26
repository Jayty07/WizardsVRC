using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Wellspring: somebody having a bath (Tools/blender/spells/wellspring.py, Editor/Spells/WellspringBuilder.cs).
    ///   arrival   boulders, hot water, a bamboo that goes tok. A mandarin's floating in the middle; it rises; it's on somebody's head
    ///   display   another falls on that one. A duckling gets up on them both. He's a capybara: he hasn't noticed, or he has and it's nice
    ///   attack    he pats the water, once; and out of it, over his head, goes a warm wave for everybody, with a mandarin on
    ///   result    up round them in a ring, steaming, and the mandarin goes round on it
    ///   exit      he lets himself down an inch at a time until there's only the fruit
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class Wellspring : UdonSharpBehaviour
    {
        public const int CARD = 144;
        public const float ARRIVES = 3.3f, ATTACKS = 2.8f, LANDS = 2.1f, GOES = 3.0f, QUICK = 0.9f;
        public const float DEEP = -0.97f, TOK = 3.65f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform spring, water, tip, he, head, snout, lidL, lidR, earL, earR, pawL, pawR;
        public Transform[] rocks, fruit, ducks, nobs, waves, lifts;
        public ParticleSystem steam, drops, sparkle, hearts, leaves, bubbles, pour;
        public AudioSource fx, brook;
        public AudioClip trickle, tok, fill, plip, hop, quack, mmm, blub, rises, soothe;

        private Vector3 _x, _to, _mid, _tipAt;
        private int _n, _toks;
        private bool _known;
        private float _waterAt, _up;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 9f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _mid = Vector3.zero; int n = Mathf.Max(1, Mathf.Min(4, count)); for (int i = 0; i < n; i++) _mid += marks[i] / n;
            _to = _mid - home; _to.y = 0f; _to = _to.magnitude > 0.5f ? _to.normalized : -ahead;
            if (!_known) { _known = true; _waterAt = water.localPosition.y; }
            _n = 0; _toks = 0; roll = 0f; _up = DEEP;
            spring.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); spring.gameObject.SetActive(!small);
            he.gameObject.SetActive(false);
            for (int i = 0; i < fruit.Length; i++) fruit[i].gameObject.SetActive(false);
            for (int i = 0; i < ducks.Length; i++) ducks[i].gameObject.SetActive(false);
            for (int i = 0; i < 4; i++) { waves[i].gameObject.SetActive(false); lifts[i].gameObject.SetActive(false); }
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Level() { return 0.20f + _off() * -0.2f; }
        private float _off() { return Ez(tEnd - 0.45f, tEnd - 0.03f, t); }

        private void Basin()
        {
            float off = _off();
            spring.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * (1f - off));
            for (int i = 0; i < rocks.Length; i++) rocks[i].localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.12f - 0.035f * i) / 0.5f));
            Vector3 w = water.localPosition; w.y = _waterAt - 0.22f * (1f - Ez(0.3f, 1.0f, t)); water.localPosition = w; water.localRotation = Quaternion.Euler(0f, t * 9f, 0f);
            // The bamboo. It fills; it tips; and back it goes on its stone.
            float v = t - 1.35f - TOK * _toks;
            if (v >= 0f && t < tEnd - 0.4f) { Go(tok, tip.position, 1f); _toks++; v -= TOK; }
            float a = v < -0.42f ? 30f * Ez(-0.85f, -0.60f, v) : 30f * (1f - Ez(-0.16f, 0f, v)); if (v < -TOK + 0.25f) a = 5f * Mathf.Sin((v + TOK) / 0.25f * Mathf.PI);
            tip.localRotation = Quaternion.Euler(0f, 0f, -a);
            if (v > -0.66f && v < -0.2f) { pour.transform.position = tip.TransformPoint(new Vector3(0.63f, 0.12f, 0f)); pour.Emit(2); }
            if (Mathf.Repeat(t * 5f, 1f) < 0.12f && t > 0.6f && off <= 0f) { steam.transform.position = R(1.1f * Mathf.Sin(t * 7f), 0.3f, 0.9f * Mathf.Cos(t * 5f)); steam.Emit(1); }
        }

        // Up: how far he is out of it. nod: his head, down. wink: his eyes, shut.
        private void Sits(float up, float nod, float wink, float pat)
        {
            _up = up; he.gameObject.SetActive(true);
            float breath = Mathf.Sin(t * 1.7f);
            he.SetPositionAndRotation(R(0f, Level() + up + 0.012f * breath, -0.12f), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, 0.6f * breath)); he.localScale = Vector3.one * Mathf.Max(0.01f, 1f - _off());
            head.localRotation = Quaternion.Euler(nod + 1.2f * breath, 0f, 0f); snout.localScale = new Vector3(1f + 0.05f * Mathf.Sin(t * 9f) * Mathf.Clamp01(Mathf.Sin(t * 2f)), 1f, 1f);
            lidR.localRotation = Quaternion.Euler(0f, 0f, -70f * wink); lidL.localRotation = Quaternion.Euler(0f, 0f, 70f * wink);
            float flick = Mathf.Repeat(t * 0.6f, 1f) < 0.10f ? 22f * Mathf.Sin(t * 60f) : 0f; earR.localRotation = Quaternion.Euler(0f, flick, 0f); earL.localRotation = Quaternion.Euler(0f, 0f, flick * 0.3f);
            pawR.localRotation = Quaternion.Euler(-pat, 0f, 0f); pawL.localRotation = Quaternion.Euler(2f * breath, 0f, 0f);
        }

        private Vector3 Crown(float h) { return head.position + head.rotation * new Vector3(0f, 0.415f + h, -0.105f); }
        private void Fruit(int i, Vector3 at, float yaw, float s) { fruit[i].gameObject.SetActive(s > 0.02f); fruit[i].SetPositionAndRotation(at, Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, yaw, 0f)); fruit[i].localScale = Vector3.one * Mathf.Max(0.02f, s); }

        // One of them, paddling round him.
        private void Paddles(int i, float r, float phase, float s)
        {
            float a = t * 0.55f + phase; Vector3 p = R(Mathf.Sin(a) * r, Level() + 0.012f * Mathf.Sin(t * 5f + i), Mathf.Cos(a) * r * 0.9f - 0.1f);
            ducks[i].gameObject.SetActive(s > 0.02f); ducks[i].SetPositionAndRotation(p, Quaternion.LookRotation(_x * Mathf.Cos(a) - ahead * Mathf.Sin(a)) * Quaternion.Euler(0f, 0f, 4f * Mathf.Sin(t * 7f + i))); ducks[i].localScale = Vector3.one * Mathf.Max(0.02f, s);
            nobs[i].localRotation = Quaternion.Euler(14f * Mathf.Max(0f, Mathf.Sin(t * 6f + i * 2f)), 25f * Mathf.Sin(t * 1.3f + i * 2f), 0f);
        }

        private void Stack(float wobble)
        {
            Quaternion lean = Quaternion.Euler(0f, 0f, wobble);
            Fruit(0, Crown(0f), 30f, 1f); Fruit(1, Crown(0f) + lean * (Vector3.up * 0.155f), -70f, 0.94f);
            ducks[0].gameObject.SetActive(true); ducks[0].localScale = Vector3.one; ducks[0].SetPositionAndRotation(Crown(0f) + lean * (Vector3.up * 0.325f), Quaternion.LookRotation(ahead + _x * 0.35f) * Quaternion.Euler(0f, 0f, wobble * 1.6f));
            nobs[0].localRotation = Quaternion.Euler(6f * Mathf.Sin(t * 2.3f), 30f * Mathf.Sin(t * 0.9f), 0f);
        }

        public void Play()
        {
            if (small) { Dash(); return; }
            Basin();
            if (t < tShow) Arrives();
            else if (t < tHold) Bears(t - tShow);
            else if (t < tGo) { Sits(0f, 2f, 1f, 0f); Stack(1.5f * Mathf.Sin(t * 1.9f)); Paddles(1, 1.12f, 2.2f, 1f); }
            else if (t < tHit) Pats(t - tGo);
            else if (t < tHit + LANDS) Warms(t - tHit);
            else Sinks(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, true)) { Go(fill, home, 1f); brook.transform.position = R(0f, 0.4f, 0f); brook.PlayOneShot(trickle, 1f); }
            if (Cue(1, t > 1.75f)) { Go(blub, R(0f, 0.3f, 0f), 1f); }
            float up = Mathf.Lerp(DEEP, 0f, Ez(1.7f, 2.95f, t));
            if (t > 1.45f && t < 2.0f && Mathf.Repeat(t * 14f, 1f) < 0.4f) { bubbles.transform.position = R(0.3f * Mathf.Sin(t * 40f), 0.22f, 0.45f + 0.15f * Mathf.Cos(t * 31f)); bubbles.Emit(1); }
            if (up > DEEP + 0.03f && t < 3.2f && Mathf.Repeat(t * 16f, 1f) < 0.5f) { drops.transform.position = R(0.45f * Mathf.Sin(t * 50f), 0.3f + 0.5f * (1f + up), 0.3f); drops.Emit(1); }
            Sits(up, 0f, t < 2.6f ? 1f : 1f - Ez(2.75f, 3.1f, t), 0f); if (t < 1.0f) he.gameObject.SetActive(false);
            float s = Up((t - 0.75f) / 0.4f);
            Fruit(0, up <= DEEP + 0.001f ? R(0f, Level() - 0.035f + 0.012f * Mathf.Sin(t * 4f), -0.03f) : Crown(0f), 30f, s);
            Paddles(0, 1.0f, 0.4f, Up((t - 0.9f) / 0.4f)); Paddles(1, 1.12f, 2.2f, Up((t - 1.0f) / 0.4f));
            if (t < 1.45f) { float e = Ez(0f, 1.45f, t); eye = R(0.6f - 0.3f * e, 1.9f - 0.3f * e, 4.6f); look = R(-0.1f, 0.65f, 0f); fov = 60f; }
            else { float e = Ez(1.45f, ARRIVES, t); eye = R(0.35f - 0.2f * e, 0.72f + 0.1f * e, 3.0f + 0.35f * e); look = R(0f, 0.34f + 0.40f * e, 0f); fov = 42f + 4f * e; }
        }

        private void Bears(float s)
        {
            if (_n < 2) _n = 2;
            Transform tree = spring;
            float hit = 1.55f, ride = 3.0f, b = s > hit ? Mathf.Exp(-9f * (s - hit)) * Mathf.Sin((s - hit) * 30f) : 0f, c = s > ride ? Mathf.Exp(-9f * (s - ride)) * Mathf.Sin((s - ride) * 26f) : 0f;
            float wink = Ez(hit + 0.35f, hit + 0.50f, s) * (1f - Ez(hit + 0.75f, hit + 0.95f, s)) + 0.35f * Ez(ride + 0.05f, ride + 0.15f, s) * (1f - Ez(ride + 0.3f, ride + 0.4f, s)) + Ez(3.75f, 4.2f, s);
            Sits(-0.03f * Mathf.Abs(b) - 0.03f * Mathf.Abs(c), 5f * b + 4f * c + 2f * Ez(3.75f, 4.3f, s), wink, 0f);
            Fruit(0, Crown(0f), 30f, 1f);
            if (s > hit - 0.42f)
            {
                float u = Mathf.Clamp01((s - hit + 0.42f) / 0.42f);
                if (Cue(2, true)) { leaves.transform.position = Crown(1.7f); leaves.Emit(6); }
                Fruit(1, Crown(0.155f + 1.7f * (1f - u * u)) + Vector3.up * (0.05f * Mathf.Abs(b)), -70f + 200f * (1f - u), 0.94f);
            }
            if (Cue(3, s > hit)) { Go(plip, head.position, 1f); drops.transform.position = Crown(0.1f); drops.Emit(4); }
            Paddles(1, 1.12f, 2.2f, 1f);
            if (s < ride - 0.45f) Paddles(0, 1.0f, 0.4f, 1f);
            else
            {
                float u = Mathf.Clamp01((s - ride + 0.45f) / 0.45f); float a = (tShow + ride - 0.45f) * 0.55f + 0.4f;
                Vector3 from = R(Mathf.Sin(a) * 1.0f, Level(), Mathf.Cos(a) * 0.9f - 0.1f), at = Crown(0.325f);
                if (Cue(4, true)) { Go(hop, from, 1f); drops.transform.position = from + Vector3.up * 0.05f; drops.Emit(7); }
                if (u < 1f) { ducks[0].SetPositionAndRotation(Vector3.Lerp(from, at, u) + Vector3.up * (0.75f * Mathf.Sin(u * Mathf.PI)), Quaternion.LookRotation(at - from + Vector3.up * (0.4f - u)) * Quaternion.Euler(0f, 0f, 20f * Mathf.Sin(s * 60f))); } else Stack(9f * c + 1.5f * Mathf.Sin(t * 1.9f) * Ez(ride, ride + 1f, s));
            }
            if (Cue(5, s > ride + 0.35f)) Go(quack, ducks[0].position, 1f);
            if (Cue(6, s > 3.9f)) Go(mmm, head.position, 1f);
            if (s > 3.95f && s < 4.7f && Mathf.Repeat(s * 9f, 1f) < 0.4f) { steam.transform.position = head.position + head.rotation * new Vector3(0f, 0.2f, 0.75f); steam.Emit(1); }
            if (s < 1.05f) { eye = R(1.5f - 0.3f * s, 0.95f, 3.55f); look = R(0f, 0.80f, 0f); fov = 50f; }
            else if (s < 2.55f) { eye = R(1.30f, 1.08f, 2.20f); look = R(0.08f, 1.06f, 0.1f); fov = 44f; }
            else if (s < 3.7f) { eye = R(-1.25f, 0.85f, 3.0f); look = R(0f, 1.02f, 0.1f); fov = 52f; }
            else { float e = Ez(3.7f, 5f, s); eye = R(1.15f - 0.25f * e, 1.10f, 2.65f - 0.65f * e); look = R(0.05f, 1.08f - 0.02f * e, 0.15f); fov = 46f; }
        }

        private Vector3 Way(int i, float u)
        {
            Vector3 a = R(0.55f * (i - 1.5f), Level(), 0.55f - 0.12f * i), b = marks[i];
            return Vector3.Lerp(a, b, u) + Vector3.up * ((2.5f + 0.15f * i) * Mathf.Sin(Mathf.PI * Mathf.Pow(u, 0.85f)) + 0.35f * u);
        }

        private void Pats(float s)
        {
            if (_n < 7) _n = 7;
            float pat = 34f * Ez(0.10f, 0.42f, s) * (1f - Ez(0.50f, 0.60f, s)) - 5f * Ez(0.50f, 0.60f, s) * (1f - Ez(0.75f, 1f, s));
            Sits(0f, 2f, 1f - Ez(0.05f, 0.25f, s) * 0.75f * (1f - Ez(0.8f, 1.1f, s)), pat); Stack(1.5f * Mathf.Sin(t * 1.9f)); Paddles(1, 1.12f, 2.2f, 1f);
            if (Cue(7, s > 0.58f)) { Go(plip, pawR.position, 1f); drops.transform.position = R(0.42f, 0.25f, 0.45f); drops.Emit(6); }
            if (Cue(8, s > 0.70f)) { Go(rises, home, 1f); drops.transform.position = R(0f, 0.3f, 0.5f); drops.Emit(40); sparkle.transform.position = R(0f, 0.6f, 0.3f); sparkle.Emit(18); }
            for (int i = 0; i < 4; i++)
            {
                if (i >= count) continue;
                float from = 0.70f + 0.07f * i, u = Mathf.Clamp01((s - from) / (ATTACKS - from)); if (u <= 0f) continue;
                Vector3 p = Way(i, u), d = Way(i, Mathf.Min(1f, u + 0.02f)) - Way(i, Mathf.Max(0f, u - 0.02f));
                waves[i].gameObject.SetActive(true); waves[i].SetPositionAndRotation(p, Quaternion.LookRotation(d) * Quaternion.Euler(0f, 0f, t * 200f)); waves[i].localScale = new Vector3(1.25f, 1.25f, 1.5f) * Mathf.Clamp01(u * 8f);
                Fruit(2 + i, p + Vector3.up * 0.20f, t * 90f, 0.9f * Mathf.Clamp01(u * 8f));
                if (Mathf.Repeat(t * 20f + i * 0.3f, 1f) < 0.4f) { drops.transform.position = p; drops.Emit(1); if (i % 2 == 0) { steam.transform.position = p; steam.Emit(1); } }
            }
            if (s < 0.68f) { eye = R(1.25f, 0.62f, 2.55f); look = R(0.22f, 0.62f, 0.2f); fov = 46f; }
            else if (s < 1.55f) { float e = Ez(0.68f, 1.55f, s); eye = R(0.1f, 0.85f, 3.9f); look = R(0f, 0.9f + 1.0f * e, -0.2f - e); fov = 58f; }
            else Over((s - 1.55f) / 3f);
        }

        private void Over(float e) { Vector3 sd = Vector3.Cross(Vector3.up, _to); eye = home + _to * (1.6f + 0.6f * e) + sd * 0.6f + Vector3.up * (2.2f - 0.3f * e); look = _mid + Vector3.up * 1.0f; fov = 62f; }

        private void Warms(float s)
        {
            if (Cue(9, true) || _n < 10) { _n = 10; Go(soothe, _mid + Vector3.up, 1f); for (int i = 0; i < 4 && i < count; i++) { waves[i].gameObject.SetActive(false); drops.transform.position = marks[i] + Vector3.up * 0.4f; drops.Emit(18); } }
            if (Cue(10, s > 0.85f)) for (int i = 0; i < 4 && i < count; i++) { hearts.transform.position = marks[i] + Vector3.up * 1.9f; hearts.Emit(4); sparkle.transform.position = marks[i] + Vector3.up * 1.4f; sparkle.Emit(14); }
            Sits(-0.25f * Ez(0f, 1.2f, s), 2f, 1f, 0f); Stack(1.5f * Mathf.Sin(t * 1.9f)); Paddles(1, 1.12f, 2.2f, 1f);
            for (int i = 0; i < 4 && i < count; i++) Ring(i, i, 2 + i, s - 0.05f * i, 1f);
            Over(0.4f + s / 4f);
        }

        private void Ring(int l, int m, int f, float s, float big)
        {
            float h = 1.55f * Ez(0f, 0.75f, s) * (1f - 0.93f * Ez(1.30f, 1.85f, s)), w = big * (0.80f + 0.10f * Mathf.Sin(s * 4f) + 0.45f * Ez(1.45f, 1.9f, s)), k = Up(s / 0.35f) * (1f - Ez(1.70f, 1.98f, s)), a = s * 4.2f + m;
            lifts[l].gameObject.SetActive(k > 0.02f); lifts[l].SetPositionAndRotation(marks[m] + Vector3.up * (0.30f + h), Quaternion.Euler(4f * Mathf.Sin(s * 5f), a * Mathf.Rad2Deg, 4f * Mathf.Cos(s * 5f))); lifts[l].localScale = new Vector3(w, Mathf.Max(0.02f, k) * 1.1f, w);
            fruit[f].gameObject.SetActive(k > 0.02f); fruit[f].SetPositionAndRotation(marks[m] + Vector3.up * (0.30f + h + 0.20f * k + 0.03f * Mathf.Sin(s * 13f)) + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * w, Quaternion.Euler(0f, a * 80f, 8f * Mathf.Sin(s * 11f))); fruit[f].localScale = Vector3.one * Mathf.Max(0.02f, Mathf.Min(1f, k));
            if (Mathf.Repeat(t * 13f + l * 0.4f, 1f) < 0.4f && k > 0.5f) { steam.transform.position = marks[m] + Vector3.up * (0.4f + h) + new Vector3(Mathf.Sin(a + 2f), 0f, Mathf.Cos(a + 2f)) * w; steam.Emit(1); }
        }

        private void Sinks(float s)
        {
            for (int i = 0; i < 4; i++) { lifts[i].gameObject.SetActive(false); fruit[2 + i].gameObject.SetActive(false); }
            float up = Mathf.Lerp(-0.25f, DEEP, Ez(0.35f, 1.95f, s)), k = 1f - _off(); Sits(up, 0f, 1f, 0f);
            if (Cue(11, s > 0.7f)) Go(blub, R(0f, 0.3f, 0.3f), 1f);
            if (Cue(12, s > 1.25f)) Go(quack, ducks[0].position, 0.9f);
            if (s > 0.6f && s < 2.1f && Mathf.Repeat(s * 12f, 1f) < 0.35f) { bubbles.transform.position = R(0.15f * Mathf.Sin(s * 40f), Level() + 0.02f, 0.62f); bubbles.Emit(1); }
            // What was on him's left on the water: a fruit, a fruit, and a duckling who'd been told he was a rock.
            float apart = Ez(1.55f, 2.25f, s); Vector3 top = Crown(0f); float floor = Level() - 0.035f;
            Vector3 a = new Vector3(top.x, Mathf.Max(top.y, home.y + floor), top.z), b = a + Vector3.up * 0.155f, c = a + Vector3.up * 0.325f;
            Fruit(0, a - _x * (0.12f * apart), 30f, k); Fruit(1, Vector3.Lerp(b, new Vector3(a.x, home.y + floor, a.z) + _x * 0.34f, apart), -70f, 0.94f * k);
            ducks[0].gameObject.SetActive(k > 0.02f); ducks[0].localScale = Vector3.one * Mathf.Max(0.02f, k); ducks[0].SetPositionAndRotation(Vector3.Lerp(c, new Vector3(a.x, home.y + Level(), a.z) + ahead * 0.42f, apart) + Vector3.up * (0.10f * Mathf.Sin(apart * Mathf.PI)), Quaternion.LookRotation(ahead + _x * 0.35f) * Quaternion.Euler(0f, 0f, 10f * Mathf.Sin(s * 11f) * (1f - apart)));
            Paddles(1, 1.12f, 2.2f, k);
            float e = Ez(0f, GOES, s); eye = R(0.45f - 0.3f * e, 0.95f + 0.25f * e, 3.2f + 0.7f * e); look = R(0f, 0.62f - 0.25f * e, 0f); fov = 46f;
        }

        // A minion's: the wave, without the bath.
        private void Dash()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit;
            if (Cue(0, true)) Go(rises, home, 0.5f);
            if (after < 0f)
            {
                Vector3 a = home + Vector3.up * 0.6f, b = marks[0] + Vector3.up * 0.5f, p = Vector3.Lerp(a, b, k) + Vector3.up * (0.8f * Mathf.Sin(k * Mathf.PI)), d = b - a + Vector3.up * (0.8f * Mathf.PI * Mathf.Cos(k * Mathf.PI)); if (d.sqrMagnitude < 0.01f) d = Vector3.up;
                waves[0].gameObject.SetActive(true); waves[0].SetPositionAndRotation(p, Quaternion.LookRotation(d)); waves[0].localScale = Vector3.one * Mathf.Clamp01(k * 6f); if (Mathf.Repeat(t * 20f, 1f) < 0.4f) { drops.transform.position = p; drops.Emit(1); }
            }
            if (Cue(1, after >= 0f)) { waves[0].gameObject.SetActive(false); Go(soothe, marks[0], 0.5f); drops.transform.position = marks[0] + Vector3.up * 0.4f; drops.Emit(10); hearts.transform.position = marks[0] + Vector3.up * 1.6f; hearts.Emit(2); }
            if (after >= 0f) Ring(0, 0, 2, after * 3.3f, 0.75f);
        }
    }
}
