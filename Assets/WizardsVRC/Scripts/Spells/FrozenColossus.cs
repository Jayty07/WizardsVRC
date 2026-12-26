using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Frozen Colossus: what they dug up (Tools/blender/spells/frozen_colossus.py, Editor/Spells/FrozenColossusBuilder.cs).
    ///   arrival   a glacier, a camp in front of it, and a block of ice with a shape in. It opens its eyes. One crack; another; the ladder goes; and
    ///             it isn't in there any more
    ///   display   it gets the crick out of its neck; picks up a piece of its bed and puts its head through it; knocks its fists together; folds its arms
    ///   attack    straight up. Nothing, for a bit. Then a shadow, round whoever it's for, getting bigger
    ///   result    both fists
    ///   exit      it walks away. Behind it something enormous blows up. It doesn't look. Its glasses come down
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class FrozenColossus : UdonSharpBehaviour
    {
        public const int CARD = 122;
        public const float ARRIVES = 3.1f, ATTACKS = 3.0f, LANDS = 1.3f, GOES = 4.0f, QUICK = 1.0f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform bear, head, brow, fistL, fistR, camp, ground, ladder, scaffold, crates, glare, boulder, shadow, crater, cask, glasses;
        public Transform[] cliffs, chunks, cracks, lamps;
        public Animator acts;
        public ParticleSystem snow, shards, crumbs, puff, roar, flash, ping, blast, embers;
        public AudioSource ears, ears2;
        public AudioClip creak, thud, burst, bellow, neck, smash, fists, spring, falling, slam, boom, step, cool, freeze;

        private Vector3 _s, _w, _c, _walk;
        private Vector3[] _cliffAt = new Vector3[9], _chunkAt = new Vector3[12], _lampAt = new Vector3[2];
        private Vector3 _ladderAt, _scaffoldAt, _cratesAt;
        private float _far, _shake, _shakeAt, _rate;
        private int _i;
        private bool _met;

        private Vector3 A(float x, float y, float z) { return home + _s * x + Vector3.up * y + ahead * z; }
        private float E(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Thump(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Pow(1f - v, 3f) * (1f + 1.6f * v); }
        private bool Then(int i, bool now) { if (_i != i || !now) return false; _i++; return true; }
        private void Play1(AudioClip c, Vector3 at, float v) { if (c == null) return; ears.transform.position = at; ears.PlayOneShot(c, v); }
        private void Quake(float size, float rate) { _shake = size; _shakeAt = t; _rate = rate; }

        public void Open()
        {
            _s = Vector3.Cross(Vector3.up, ahead);
            _w = marks[0] - home; _w.y = 0f; _far = _w.magnitude; _w /= Mathf.Max(0.1f, _far);
            _c = home + _w * (_far - 1.15f - 0.55f * girth);
            if (!_met)
            {
                _met = true;
                for (int i = 0; i < 9; i++) _cliffAt[i] = cliffs[i].localPosition;
                for (int i = 0; i < 12; i++) _chunkAt[i] = chunks[i].localPosition;
                _lampAt[0] = lamps[0].localPosition; _lampAt[1] = lamps[1].localPosition;
                _ladderAt = ladder.localPosition; _scaffoldAt = scaffold.localPosition; _cratesAt = crates.localPosition;
            }
            _i = 0; _shake = 0f; _shakeAt = -10f; _rate = 6f; roll = 0f;
            camp.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            camp.gameObject.SetActive(!small);
            for (int i = 0; i < 12; i++) { chunks[i].localPosition = _chunkAt[i]; chunks[i].localRotation = Quaternion.identity; chunks[i].localScale = Vector3.one; }
            for (int i = 0; i < 4; i++) cracks[i].localScale = Vector3.zero;
            glare.localScale = Vector3.zero;
            ladder.localPosition = _ladderAt; ladder.localRotation = Quaternion.identity;
            bear.gameObject.SetActive(false); boulder.gameObject.SetActive(false); shadow.gameObject.SetActive(false); crater.gameObject.SetActive(false); cask.gameObject.SetActive(false); glasses.gameObject.SetActive(false);
            acts.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        public void Play()
        {
            if (small) { Lump(); return; }
            Camp();
            if (t < tShow) Thaws();
            else if (t < tHold) Limbers(t - tShow);
            else if (t < tGo) { Stand(home, ahead); acts.Play("Wait", 0, ((t - tHold) / 2.8f) % 1f); }
            else if (t < tHit) Leaps(t - tGo);
            else if (t < tHit + LANDS) Slams(t - tHit);
            else Walks((t - tHit - LANDS) / GOES);
            float q = _shake * Mathf.Exp(-(t - _shakeAt) * _rate);
            eye += Vector3.up * (q * Mathf.Sin(t * 63f)) + _s * (0.7f * q * Mathf.Sin(t * 51f + 1f));
        }

        private void Stand(Vector3 at, Vector3 facing) { bear.SetPositionAndRotation(at + Vector3.up * 0.05f, Quaternion.LookRotation(facing)); }

        private void Camp()
        {
            float off = E(tEnd - 0.45f, tEnd - 0.05f, t), f = E(0f, 0.4f, t) * (1f - off);
            ground.localScale = new Vector3(Mathf.Max(0.01f, f), 1f, Mathf.Max(0.01f, f));
            for (int i = 0; i < 9; i++) cliffs[i].localPosition = _cliffAt[i] + Vector3.down * (4.9f * (1f - Thump((t - 0.05f - 0.04f * Mathf.Abs(i - 4)) / 0.55f) * (1f - off)));
            float up = -2.6f * (1f - Thump((t - 0.50f) / 0.4f) * (1f - off));
            scaffold.localPosition = _scaffoldAt + Vector3.up * up;
            crates.localPosition = _cratesAt + Vector3.up * (-1.2f * (1f - Thump((t - 0.62f) / 0.35f) * (1f - off)));
            for (int i = 0; i < 2; i++)
            {
                lamps[i].localPosition = _lampAt[i] + Vector3.up * (-2.1f * (1f - Thump((t - 0.68f - 0.1f * i) / 0.35f) * (1f - off)));
                float q = _shake * Mathf.Exp(-(t - _shakeAt) * 3f) * 90f;
                // (when it goes up, they go over)
                float over = Mathf.Clamp01((t - tGo - 0.55f - 0.08f * i) / 0.4f);
                lamps[i].localRotation = Quaternion.Euler(q * Mathf.Sin(t * 13f + i) + 86f * over * over, (i == 0 ? -50f : 50f) * over, q * Mathf.Sin(t * 11f + 2f * i));
            }
            if (t < 1.72f) ladder.localPosition = _ladderAt + Vector3.up * up;
            else
            {
                // It goes over sideways, and lies there.
                float d = Mathf.Min(1f, (t - 1.72f) / 0.75f);
                ladder.localRotation = Quaternion.Euler(-10f * d, 0f, 83f * d * d);
                ladder.localPosition = _ladderAt + new Vector3(-0.15f * d, -3f * off, 0.35f * d);
            }
        }

        private void Thaws()
        {
            if (Then(0, true)) { snow.Play(); Play1(thud, home, 0.5f); }
            float rise = -3.7f * (1f - Thump((t - 0.22f) / 0.5f));
            if (Then(1, t > 0.62f)) { Play1(thud, home, 0.9f); Quake(0.03f, 6f); puff.transform.position = A(0f, 0.1f, 0.4f); puff.Emit(18); }
            if (Then(2, t > 1.22f)) { Play1(creak, A(0f, 2.6f, 1f), 0.9f); }
            for (int i = 0; i < 4; i++)
                if (Then(3 + i, t > (i == 0 ? 1.40f : i == 1 ? 1.60f : i == 2 ? 1.76f : 1.90f))) { Play1(thud, home, 1f); Play1(creak, A(0f, 2f, 1f), 0.8f); Quake(0.035f + 0.01f * i, 8f); crumbs.transform.position = A(0.2f * i - 0.3f, 2.4f - 0.4f * i, 1f); crumbs.Emit(9); }
            float blink = 1f - 0.95f * Mathf.Clamp01(1f - Mathf.Abs(t - 1.52f) * 20f);
            glare.localScale = t < 2.2f ? new Vector3(1f, E(1.22f, 1.34f, t) * blink, 1f) : Vector3.zero;
            glare.localPosition = new Vector3(0f, 2.68f + rise, 0.98f);
            for (int i = 0; i < 4; i++) cracks[i].localScale = t < 2.2f ? Vector3.one * Thump((t - (i == 0 ? 1.40f : i == 1 ? 1.60f : i == 2 ? 1.76f : 1.90f)) / 0.12f) : Vector3.zero;
            float jog = _shake * Mathf.Exp(-(t - _shakeAt) * 14f) * 0.8f;
            if (t < 2.2f) for (int i = 0; i < 12; i++) chunks[i].localPosition = _chunkAt[i] + Vector3.up * rise + new Vector3(_chunkAt[i].x, 0f, _chunkAt[i].z) * jog;
            if (Then(7, t > 2.2f))
            {
                bear.gameObject.SetActive(true);
                Play1(burst, A(0f, 1.6f, 0.4f), 1f); ears2.transform.position = A(0f, 2.5f, 0f); ears2.PlayOneShot(bellow, 1f); Quake(0.11f, 4f);
                shards.transform.position = A(0f, 1.6f, 0f); shards.Emit(70); crumbs.transform.position = A(0f, 1.8f, 0.2f); crumbs.Emit(60); puff.transform.position = A(0f, 0.3f, 0f); puff.Emit(26);
            }
            if (t >= 2.2f)
            {
                float d = t - 2.2f;
                for (int i = 0; i < 12; i++)
                {
                    Vector3 o = new Vector3(_chunkAt[i].x, 0f, _chunkAt[i].z * 0.9f).normalized;
                    Vector3 p = _chunkAt[i] + o * (6.2f * d) + Vector3.up * ((1.5f + _chunkAt[i].y * 0.9f) * d - 5.6f * d * d);
                    chunks[i].localPosition = p;
                    chunks[i].localRotation = Quaternion.AngleAxis(260f * d, Vector3.Cross(Vector3.up, o)) * Quaternion.Euler(0f, 90f * d * (i % 2 == 0 ? 1f : -1f), 0f);
                    chunks[i].localScale = Vector3.one * Mathf.Max(0.001f, 0.72f - 0.9f * d);
                }
                if (t < 3.0f) { roar.transform.SetPositionAndRotation(head.position + ahead * 0.5f, Quaternion.LookRotation(ahead + Vector3.up * 0.4f)); roar.Emit(2); }
            }
            Stand(home, ahead);
            acts.Play("Break", 0, Mathf.Clamp01((t - 1.98f) / 1.12f) * 0.999f);
            if (t < 1.12f) { eye = A(1.7f - 0.4f * t, 0.65f + 0.3f * t, 4.3f); look = A(0f, 1.6f, 0f); fov = 62f; }
            else if (t < 1.98f) { float e = E(1.12f, 1.98f, t); eye = A(0.45f - 0.3f * e, 2.25f, 3.35f - 0.5f * e); look = A(0f, 2.48f, 0.9f); fov = 42f; }
            else { eye = A(-0.35f, 0.55f, 4.2f); look = A(0f, 1.75f, 0f); fov = 60f; }
        }

        private void Limbers(float s)
        {
            Stand(home, ahead);
            acts.Play("Limber", 0, s / 5.001f);
            if (Then(8, true)) for (int i = 0; i < 12; i++) chunks[i].localScale = Vector3.zero;
            if (Then(9, s > 0.31f)) Play1(neck, head.position, 1f);
            if (Then(10, s > 0.72f)) Play1(neck, head.position, 1f);
            Vector3 between = (fistL.position + fistR.position) * 0.5f + Vector3.up * 0.10f, lies = A(0f, 0.36f, 1.12f);
            if (s < 2.05f)
            {
                boulder.gameObject.SetActive(true);
                boulder.localScale = Vector3.one * Mathf.Min(1f, 0.05f + 4f * s);
                boulder.SetPositionAndRotation(s < 1.22f ? lies : Vector3.Lerp(lies, between, E(1.22f, 1.40f, s)), Quaternion.LookRotation(ahead) * Quaternion.Euler(20f * E(1.3f, 1.9f, s), 0f, 0f));
            }
            if (Then(11, s > 2.05f)) { boulder.gameObject.SetActive(false); Play1(smash, between, 1f); Quake(0.07f, 6f); crumbs.transform.position = between; crumbs.Emit(60); shards.transform.position = between; shards.Emit(24); puff.transform.position = between; puff.Emit(12); }
            if (Then(12, s > 3.0f)) Knuckles(between, 0.05f);
            if (Then(13, s > 3.4f)) Knuckles(between, 0.08f);
            if (s < 0.95f) { eye = A(-0.62f, 2.62f, 2.35f); look = head.position + Vector3.up * 0.05f; fov = 40f; roll = s < 0.62f ? -7f * E(0.24f, 0.34f, s) : 7f * E(0.66f, 0.76f, s); }
            else if (s < 2.45f) { roll = 0f; float e = E(0.95f, 2.0f, s); eye = A(-1.75f + 0.5f * e, 1.0f + 0.4f * e, 3.6f - 0.5f * e); look = A(0f, 1.45f + 0.65f * e, 0.35f); fov = 54f; }
            else if (s < 3.75f) { eye = A(0.75f, 0.85f, 3.2f); look = A(0f, 2.0f, 0.2f); fov = 56f; }
            else { float e = E(3.75f, 5f, s); eye = A(-0.55f + 0.25f * e, 1.25f, 4.2f - 0.5f * e); look = A(0f, 1.95f, 0f); fov = 50f; }
        }

        private void Knuckles(Vector3 at, float how)
        {
            Play1(fists, at, 1f); Quake(how, 7f);
            shards.transform.position = at; shards.Emit(26); flash.transform.position = at; flash.Emit(1); crumbs.transform.position = at; crumbs.Emit(14);
        }

        private void Leaps(float s)
        {
            float drop = ATTACKS - 0.6f;                            // when it has to start coming down for its fists to be there on time
            if (s < 1.0f)
            {
                acts.Play("Jump", 0, Mathf.Min(0.999f, s / 0.85f));
                float h = Mathf.Max(0f, s - 0.49f);
                Stand(home + Vector3.up * (17f * h + 8f * h * h), Vector3.Slerp(ahead, _w, E(0f, 0.3f, s)));
                if (Then(14, s > 0.49f)) { Play1(spring, home, 1f); Quake(0.06f, 6f); puff.transform.position = A(0f, 0.1f, 0f); puff.Emit(40); crumbs.transform.position = A(0f, 0.1f, 0f); crumbs.Emit(20); }
            }
            else
            {
                if (Then(15, true)) { bear.gameObject.SetActive(false); shadow.gameObject.SetActive(true); Play1(falling, marks[0], 1f); }
                float b = E(1.0f, ATTACKS, s);
                shadow.SetPositionAndRotation(Vector3.Lerp(marks[0], _c, 0.45f) + Vector3.up * 0.035f, Quaternion.LookRotation(_w));
                shadow.localScale = Vector3.one * (0.12f + (1.15f + 0.45f * girth) * b * b);
                if (s > drop)
                {
                    if (Then(16, true)) bear.gameObject.SetActive(true);
                    float d = (ATTACKS - s) / 0.6f;
                    acts.Play("Land", 0, Mathf.Min(0.399f, 0.40f * (1f - d)));
                    Stand(_c + Vector3.up * (15f * d), _w);
                }
            }
            Vector3 side = Vector3.Cross(Vector3.up, _w);
            if (s < 1.0f) { eye = A(0.9f, 0.75f, 4.3f); look = A(0f, 1.4f + 2.6f * E(0.49f, 0.95f, s), 0f); fov = 58f; }
            else if (s < 2.18f) { float e = E(1f, 2.18f, s); eye = marks[0] - _w * (2.3f + 0.5f * girth) + side * (1.1f * girth) + Vector3.up * (3.1f + 0.7f * girth - 0.3f * e); look = marks[0] + Vector3.up * 0.35f; fov = 54f; }
            else if (s < 2.86f) { eye = marks[0] - _w * (0.5f + 1.55f * girth) + side * (1.25f * girth) + Vector3.up * 0.32f; look = Vector3.Lerp(marks[0] + Vector3.up * (1.4f * girth), _c + Vector3.up * 9f, 0.62f); fov = 70f; }
            else Beside(0f);
        }

        private void Beside(float s)
        {
            Vector3 side = Vector3.Cross(Vector3.up, _w), mid = Vector3.Lerp(_c, marks[0], 0.5f);
            eye = mid - side * (3.6f + 1.0f * girth) - _w * 0.9f + Vector3.up * (1.1f + 0.35f * girth); look = mid + Vector3.up * (1.05f + 0.2f * girth); fov = 58f; roll = 0f;
        }

        private void Slams(float s)
        {
            if (Then(17, true))
            {
                shadow.gameObject.SetActive(false);
                Play1(slam, _c, 1f); Quake(0.16f, 3.6f);
                crater.SetPositionAndRotation(Vector3.Lerp(_c, marks[0], 0.38f) + Vector3.up * 0.03f, Quaternion.LookRotation(_w)); crater.gameObject.SetActive(true);
                cask.SetPositionAndRotation(marks[0], Quaternion.LookRotation(_w)); cask.gameObject.SetActive(true);
                Vector3 p = Vector3.Lerp(_c, marks[0], 0.4f);
                puff.transform.position = p + Vector3.up * 0.2f; puff.Emit(60); crumbs.transform.position = p + Vector3.up * 0.3f; crumbs.Emit(90); shards.transform.position = p + Vector3.up * 0.4f; shards.Emit(50); flash.transform.position = p + Vector3.up * 0.5f; flash.Emit(2);
            }
            acts.Play("Land", 0, Mathf.Min(0.999f, 0.40f + s / 1.5f));
            Stand(_c, Quaternion.AngleAxis(180f * E(0.72f, 1.24f, s), Vector3.up) * _w);
            float g = Thump(s / 0.2f);
            crater.localScale = new Vector3(g, g, g) * (0.75f + 0.25f * girth);
            float k = Thump((s - 0.06f) / 0.26f) * (0.55f + 0.55f * girth);
            cask.localScale = new Vector3(k, Mathf.Max(0.01f, k), k);
            Beside(s);
        }

        private void Walks(float k)
        {
            k = Mathf.Clamp01(k);
            float c = Mathf.Min(0.999f, k * 1.10f);
            acts.Play("Walk", 0, c);
            Vector3 p = _c - _w * (2.55f * Mathf.Clamp01((c - 0.02f) / 0.70f));
            Stand(p, -_w);
            for (int i = 0; i < 4; i++) if (Then(18 + i, c > 0.165f + 0.175f * i)) Play1(step, p, 1f);
            Vector3 side = Vector3.Cross(Vector3.up, _w), face = brow.position;
            if (_i >= 18 && c > 0.555f && cask.gameObject.activeSelf)
            {
                // Behind it. It doesn't look.
                cask.gameObject.SetActive(false); crater.gameObject.SetActive(false);
                ears2.transform.position = marks[0]; ears2.PlayOneShot(boom, 1f); Quake(0.07f, 3f);
                Vector3 b = marks[0] + Vector3.up * (1f * girth);
                blast.transform.position = b; blast.Emit(60); shards.transform.position = b; shards.Emit(60); crumbs.transform.position = b; crumbs.Emit(80); flash.transform.position = b; flash.Emit(3); embers.transform.position = b; embers.Emit(70);
            }
            if (Then(22, c > 0.80f)) { ears2.PlayOneShot(cool, 1f); ping.transform.position = face + bear.right * 0.26f + bear.forward * 0.12f; ping.Emit(1); }
            if (c > 0.60f)
            {
                // Down they come, a pixel at a time.
                if (!glasses.gameObject.activeSelf && c < 0.98f) glasses.gameObject.SetActive(true);
                float down = Mathf.Floor(Mathf.Clamp01((c - 0.60f) / 0.19f) * 9f) / 9f;
                glasses.SetPositionAndRotation(face + head.up * (1.25f * (1f - down)) + head.up * 0.05f + head.forward * 0.13f, head.rotation);
                glasses.localScale = Vector3.one;
            }
            if (Then(23, c > 0.93f)) { Play1(freeze, p, 1f); }
            if (c > 0.93f)
            {
                // And back in the ice.
                float u = Thump((c - 0.93f) / 0.05f), sink = E(tEnd - 0.30f, tEnd, t);
                for (int i = 0; i < 12; i++)
                {
                    Vector3 q = p + bear.rotation * _chunkAt[i];
                    chunks[i].position = q + Vector3.down * (3.6f * (1f - u) + 4f * sink);
                    chunks[i].rotation = bear.rotation; chunks[i].localScale = Vector3.one;
                }
                if (u > 0.98f) { bear.gameObject.SetActive(false); glasses.gameObject.SetActive(false); }
            }
            float e = E(0.55f, 0.92f, c);
            eye = p - _w * (4.1f - 1.3f * e) + side * (0.55f - 0.35f * e) + Vector3.up * (0.95f + 1.35f * e); look = Vector3.Lerp(p + Vector3.up * 1.75f, face + Vector3.down * 0.22f, e); fov = 52f - 12f * e; roll = 0f;
            if (Then(24, k > 0.96f)) snow.Stop();
        }

        // A minion's: a lump of it, dropped on them from a height.
        private void Lump()
        {
            float k = Mathf.Clamp01(t / tHit);
            if (Then(0, true)) { boulder.gameObject.SetActive(true); shadow.gameObject.SetActive(true); Play1(falling, marks[0], 0.4f); }
            boulder.SetPositionAndRotation(marks[0] + Vector3.up * (0.4f + 5.5f * (1f - k * k)), Quaternion.Euler(260f * k, 80f * k, 0f)); boulder.localScale = Vector3.one * 0.8f;
            shadow.SetPositionAndRotation(marks[0] + Vector3.up * 0.03f, Quaternion.identity); shadow.localScale = Vector3.one * (0.15f + 0.5f * k);
            if (Then(1, t >= tHit)) { boulder.gameObject.SetActive(false); shadow.gameObject.SetActive(false); Play1(smash, marks[0], 0.8f); crumbs.transform.position = marks[0] + Vector3.up * 0.6f; crumbs.Emit(26); puff.transform.position = marks[0] + Vector3.up * 0.2f; puff.Emit(10); }
        }
    }
}
