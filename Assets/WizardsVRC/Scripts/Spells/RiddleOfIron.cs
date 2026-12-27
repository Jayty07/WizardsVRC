using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Riddle of Iron: three square corners, and it's a triangle (Tools/blender/spells/riddle_of_iron.py, Editor/Spells/RiddleOfIronBuilder.cs).
    ///   arrival   a forge, and the smith at it
    ///   display   out of the fire, over the anvil, into the bucket; and he holds it up. That can't be right. He turns it, and it isn't; and back, and it is
    ///   attack    he knocks one over to each of them. They'd do better not to think about it
    ///   result    and while they're doing the sums, three hoops and four posts
    ///   exit      he has a proper look at it himself. No. Over his shoulder it goes, with the others
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class RiddleOfIron : UdonSharpBehaviour
    {
        public const int CARD = 169, MOST = 4;
        public const float ARRIVES = 3.4f, ATTACKS = 2.8f, LANDS = 2.0f, GOES = 4.1f, QUICK = 0.95f, FROM = 1.5f;      // (how far off it has to be looked at from)

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform forge, bellows, lantern, bucket, smith, head, handL, hammer, billet, glowing;
        public Transform[] riddles, hoops, hoop, posts, sums, sum;
        public Animator works;
        public ParticleSystem sparks, embers, steam, smoke, glints, whats;
        public AudioSource fx, air;
        public AudioClip clang, fire, quench, ting, huh, turn, turnback, swing, smack, think, locks, laugh, scratch, clatter;

        private Vector3 _x, _to, _side, _mid, _at, _from;
        private float _far, _wide, _big;
        private int _n, _many, _beat;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _many = Mathf.Min(count, MOST); _mid = Vector3.zero; for (int i = 0; i < _many; i++) _mid += marks[i]; _mid /= Mathf.Max(1, _many); _wide = 0f; for (int i = 0; i < _many; i++) _wide = Mathf.Max(_wide, Vector3.Distance(marks[i], _mid));
            _to = _mid - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.62f + 0.34f * girth; _at = R(0f, 0.07f, -0.04f);
            _n = 0; _beat = 0; roll = 0f; works.speed = 0f; forge.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); forge.gameObject.SetActive(!small); smith.gameObject.SetActive(!small); billet.gameObject.SetActive(false); glowing.gameObject.SetActive(false);
            for (int i = 0; i < riddles.Length; i++) riddles[i].gameObject.SetActive(false); for (int i = 0; i < MOST; i++) { hoops[i].gameObject.SetActive(false); sums[i].gameObject.SetActive(false); }
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t); }
        private void Forge()
        {
            float off = Off(), s = Mathf.Max(0.01f, Ez(0f, 0.45f, t) * Ez(0f, 0.3f, off)); forge.localScale = new Vector3(s, s * Mathf.Max(0.01f, Up(t / 0.9f)) * off, s); bellows.localRotation = Quaternion.Euler(0f, 0f, -9f - 9f * Mathf.Sin(t * 3.4f)); lantern.localRotation = Quaternion.Euler(7f * Mathf.Sin(t * 2.1f), 0f, 5f * Mathf.Sin(t * 1.7f));
            if (off >= 1f && t > 0.6f) { if (Mathf.Repeat(t * 9f, 1f) < 0.25f) { embers.transform.position = R(1.22f + 0.35f * Mathf.Sin(t * 13f), 0.98f, -1.40f); embers.Emit(1); } if (Mathf.Repeat(t * 5f, 1f) < 0.2f) { smoke.transform.position = R(1.22f, 3.2f, -1.54f); smoke.Emit(1); } }
        }
        private void Smith(string c, float k, Vector3 face) { float s = Ez(0f, 0.3f, Off()) * Up((t - 0.15f) / 0.4f); smith.gameObject.SetActive(s > 0.02f); smith.SetPositionAndRotation(_at, Quaternion.LookRotation(face)); smith.localScale = Vector3.one * Mathf.Max(0.01f, s); works.Play(c, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Riddle(Transform r, Vector3 at, Quaternion q, float s) { r.gameObject.SetActive(s > 0.02f); if (s <= 0.02f) return; r.SetPositionAndRotation(at, q); r.localScale = Vector3.one * s; }
        // Every stroke of it: how long he's been at it.
        private void Strikes(float s) { int b = (int)((s + 0.27f) / 0.56f); if (b == _beat) return; _beat = b; Vector3 p = R(0.10f, 0.76f, 0.46f); Go(clang, p, 1f); sparks.transform.position = p; sparks.Emit(14); }

        public void Play()
        {
            if (small) { Quick(); return; }
            Forge();
            if (t < tShow) Arrives();
            else if (t < tHold) Makes(t - tShow);
            else if (t < tGo) { Smith("Show", (t - tHold) % 1f, ahead); Held(0f); }
            else if (t < tHit) Asks(t - tGo);
            else if (t < tHit + LANDS) Locks(t - tHit);
            else Puzzles(t - tHit - LANDS);
        }

        // It's in his hand, square on to whoever's looking, or turned so far from it.
        private void Held(float round) { Vector3 p = handL.position + Vector3.up * 0.20f + ahead * 0.02f; eye = p + (ahead * 0.985f + _x * -0.10f + Vector3.up * 0.10f).normalized * FROM; look = Vector3.Lerp(p, head.position + Vector3.up * 0.10f, 0.42f); fov = 42f; Riddle(riddles[0], p, Quaternion.LookRotation(eye - p) * Quaternion.Euler(0f, round, 0f), 1f); }

        private void Arrives()
        {
            if (Cue(0, t > 0.2f)) { air.transform.position = R(1.2f, 1f, -1.4f); air.PlayOneShot(fire, 1f); }
            Smith("Hammer", Mathf.Repeat(t / 0.56f, 1f), ahead); billet.gameObject.SetActive(t > 0.4f); billet.SetPositionAndRotation(R(-0.02f, 0.715f, 0.46f), Quaternion.LookRotation(ahead)); if (t > 0.5f) Strikes(t); else _beat = (int)((t + 0.27f) / 0.56f);
            if (t < 1.45f) { float e = Ez(0f, 1.45f, t); eye = R(-1.0f + 0.3f * e, 1.15f, 4.9f - 0.5f * e); look = R(0.15f, 1.25f, -0.5f); fov = 60f; } else { float e = Ez(1.45f, ARRIVES, t); eye = R(-0.85f + 0.15f * e, 1.22f, 2.15f - 0.25f * e); look = R(0.06f, 0.86f, 0.28f); fov = 48f; }
        }

        private void Makes(float s)
        {
            if (_n < 1) _n = 1;
            if (Cue(1, s > 1.02f)) { Go(quench, R(-0.52f, 0.5f, 0.26f), 1f); for (int i = 0; i < 9; i++) { steam.transform.position = R(-0.52f + 0.12f * Mathf.Sin(i * 2f), 0.46f, 0.26f + 0.12f * Mathf.Cos(i * 2f)); steam.Emit(2); } }
            if (Cue(2, s > 2.10f)) { Go(ting, handL.position, 1f); glints.transform.position = handL.position + Vector3.up * 0.38f + ahead * 0.1f; glints.Emit(3); }
            if (Cue(3, s > 3.00f)) Go(turn, handL.position, 1f);
            if (Cue(4, s > 3.36f)) { Go(huh, head.position, 1f); whats.transform.position = head.position + Vector3.up * 0.34f; whats.Emit(1); }
            if (Cue(5, s > 3.92f)) Go(turnback, handL.position, 1f);
            if (Cue(6, s > 4.42f)) { Go(ting, handL.position, 0.8f); glints.transform.position = handL.position + Vector3.up * 0.38f + ahead * 0.1f; glints.Emit(3); }
            if (s < 0.56f)
            {
                float k = Mathf.Repeat((ARRIVES + s) / 0.56f, 1f); Smith("Hammer", k, ahead); Strikes(t); bool bent = s > 0.24f; if (s > 0.22f && s < 0.30f) { sparks.transform.position = R(0f, 0.80f, 0.46f); sparks.Emit(5); }
                billet.gameObject.SetActive(!bent); billet.SetPositionAndRotation(R(-0.02f, 0.715f, 0.46f), Quaternion.LookRotation(ahead)); Riddle(glowing, R(-0.02f, 0.90f, 0.46f), Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 110f, 0f), bent ? Up((s - 0.24f) / 0.25f) : 0f); eye = R(-0.70f, 1.22f, 1.90f); look = R(0.06f, 0.86f, 0.28f); fov = 48f;
            }
            else if (s < 1.90f)
            {
                float k = (s - 0.56f) / 1.30f; Smith("Quench", k, ahead); billet.gameObject.SetActive(false); Vector3 p = handL.position + Vector3.up * Mathf.Lerp(0.16f, -0.10f, Ez(0.14f, 0.30f, k) - Ez(0.70f, 0.84f, k)) + ahead * 0.03f; Quaternion q = Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 110f + 160f * Ez(0.70f, 1f, k), 0f); bool cold = k > 0.55f; Riddle(glowing, p, q, cold ? 0f : 1f); Riddle(riddles[0], p, q, cold ? 1f : 0f);
                if (k > 0.36f && k < 0.80f && Mathf.Repeat(t * 25f, 1f) < 0.6f) { steam.transform.position = R(-0.52f + 0.14f * Mathf.Sin(t * 43f), 0.50f, 0.26f + 0.14f * Mathf.Cos(t * 37f)); steam.Emit(1); }
                float e = Ez(0.56f, 1.9f, s); eye = R(-0.55f - 0.15f * e, 1.10f, 2.05f - 0.2f * e); look = R(-0.24f, 0.80f, 0.25f); fov = 48f;
            }
            else { glowing.gameObject.SetActive(false); Smith("Show", (s - 1.90f) % 1f, ahead); Held(74f * (Ez(3.0f, 3.55f, s) - Ez(3.92f, 4.42f, s))); }
        }

        private Vector3 Face(int i) { Vector3 d = home - marks[i]; d.y = 0f; return marks[i] + d.normalized * (0.95f + 0.25f * girth) + Vector3.up * (1.45f * girth); }

        private void Asks(float s)
        {
            if (_n < 7) _n = 7;
            if (Cue(7, s > 0.44f)) Go(swing, hammer.position, 1f);
            if (Cue(8, s > 0.63f)) { Go(smack, riddles[0].position, 1f); sparks.transform.position = riddles[0].position; sparks.Emit(22); glints.transform.position = riddles[0].position; glints.Emit(4); }
            if (Cue(9, s > 1.55f)) Go(think, _mid + Vector3.up * 1.7f, 1f);
            Smith(s < 1.0f ? "Toss" : "Lean", s < 1.0f ? s : (s - 1.0f) % 1f, Vector3.Slerp(ahead, _to, Ez(0.1f, 0.5f, s)));
            // Up; and across: one each.
            if (s < 0.16f) { Vector3 p = handL.position + Vector3.up * 0.20f; _from = p; Riddle(riddles[0], p, Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 60f * s / 0.16f, 0f), 1f); }
            else if (s < 0.64f) { float u = (s - 0.16f) / 0.48f; Vector3 b = _at + _to * 0.78f + Vector3.up * 1.22f; Riddle(riddles[0], Vector3.Lerp(_from, b, u) + Vector3.up * (0.95f * 4f * u * (1f - u)), Quaternion.Euler(300f * u, 420f * u, 0f), 1f); }
            else for (int i = 0; i < _many; i++)
            {
                Vector3 a = _at + _to * 0.78f + Vector3.up * 1.22f, b = Face(i); float u = Mathf.Clamp01((s - 0.64f) / (0.86f + 0.06f * i)), h = Mathf.Max(0f, s - 1.50f - 0.06f * i); Vector3 p = Vector3.Lerp(a, b, u) + Vector3.up * (1.1f * 4f * u * (1f - u) + (h > 0f ? 0.05f * Mathf.Sin(h * 5f) : 0f)), d = b - marks[i]; d.y = 0f;
                Riddle(riddles[i], p, u < 1f ? Quaternion.Euler(700f * u, 500f * u + 90f * i, 0f) : Quaternion.LookRotation(-d) * Quaternion.Euler(0f, 74f * Mathf.Sin(h * 4.5f), 0f), Mathf.Lerp(1f, 0.85f + 0.35f * girth, u) * (1f - Ez(2.50f, 2.72f, s)));
                Sums(i, Up((s - 1.62f - 0.08f * i) / 0.5f) * (s > 1.62f + 0.08f * i ? 1f : 0f)); if (_n == 10 + i && s > 1.62f + 0.10f * i) { _n++; whats.transform.position = marks[i] + Vector3.up * (2.15f * girth); whats.Emit(1); }
                Hoops(i, s - (ATTACKS - 0.52f), 0f);
            }
            if (s < 0.98f) { float j = s > 0.63f ? 0.05f * Mathf.Exp(-7f * (s - 0.63f)) * Mathf.Sin(s * 66f) : 0f; roll = j * 14f; eye = _at + _to * 3.1f - _side * 0.85f + Vector3.up * (1.05f + j); look = _at + _to * 0.2f + Vector3.up * 1.15f; fov = 54f; }
            else Front(Ez(0.98f, ATTACKS, s) * 0.5f, 0f);
        }

        // What they're thinking.
        private void Sums(int i, float s)
        {
            sums[i].gameObject.SetActive(s > 0.02f); if (s <= 0.02f) return; sums[i].SetPositionAndRotation(marks[i] + Vector3.up * (1.72f * girth), Quaternion.Euler(0f, t * 95f + 60f * i, 0f)); sums[i].localScale = Vector3.one * (s * (0.55f + 0.55f * girth));
            for (int k = 0; k < 8; k++) { sum[i * 8 + k].localPosition = new Vector3(sum[i * 8 + k].localPosition.x, 0.16f * Mathf.Sin(t * 2.3f + k * 2.2f), sum[i * 8 + k].localPosition.z); sum[i * 8 + k].localScale = Vector3.one * (1.15f + 0.25f * Mathf.Sin(t * 5f + k * 1.7f)); }
        }

        // f: seconds since they began to come down (they're there at .52); up: the posts.
        private void Hoops(int i, float f, float up)
        {
            hoops[i].gameObject.SetActive(f > 0f); if (f <= 0f) return; hoops[i].SetPositionAndRotation(marks[i], Quaternion.LookRotation(home - marks[i])); hoops[i].localScale = new Vector3(_big * 1.15f, 1.12f * girth * (small ? 0.62f : 1f), _big * 1.15f);
            for (int k = 0; k < 3; k++) { float u = Mathf.Clamp01((f - 0.07f * k) / 0.38f), y = k == 0 ? 0.52f : k == 1 ? 0.92f : 1.30f; hoop[i * 3 + k].localPosition = new Vector3(0f, y + 3.2f * (1f - u * u), 0f); hoop[i * 3 + k].localRotation = Quaternion.Euler(62f * (1f - u), 540f * (1f - u), 0f); hoop[i * 3 + k].localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.15f, u)); }
            posts[i].localScale = new Vector3(1f, Mathf.Max(0.01f, up), 1f);
        }

        private void Front(float e, float jolt) { roll = jolt * 14f; float d = Mathf.Min(3.8f + 0.9f * girth + 0.8f * _wide, Mathf.Max(3f, _far - 2.8f)); eye = _mid - _to * (d - 0.3f * e) + _side * (1.0f - 0.4f * e) + Vector3.up * (1.35f + 0.30f * girth + jolt); look = _mid + Vector3.up * (1.12f * girth); fov = Mathf.Clamp(2f * Mathf.Rad2Deg * Mathf.Atan((_wide + 1.5f) / d) * 0.64f, 56f, 78f); }

        private void Locks(float s)
        {
            if (Cue(14, true) || _n < 15) { _n = 15; Go(locks, _mid + Vector3.up, 1f); for (int i = 0; i < _many; i++) { sparks.transform.position = marks[i] + Vector3.up * girth; sparks.Emit(14); } }
            if (Cue(15, s > 0.75f)) Go(think, _mid + Vector3.up * 1.7f, 0.7f);
            Smith("Laugh", (s / 0.6f) % 1f, _to); float gone = Ez(1.75f, 1.98f, s); for (int i = 0; i < MOST; i++) riddles[i].gameObject.SetActive(false); for (int i = 0; i < _many; i++) { Hoops(i, 9f, Up(s / 0.22f)); Sums(i, 1f - gone); if (gone > 0.9f) hoops[i].gameObject.SetActive(false); }
            Front(0.5f + 0.5f * Ez(0f, LANDS, s), 0.09f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 62f));
        }

        private void Puzzles(float s)
        {
            roll = 0f; if (_n < 16) _n = 16; for (int i = 1; i < MOST; i++) { hoops[i].gameObject.SetActive(false); sums[i].gameObject.SetActive(false); } hoops[0].gameObject.SetActive(false);
            if (Cue(16, s > 0.02f)) Go(laugh, head.position, 1f);
            if (Cue(17, s > 1.52f)) Go(huh, head.position, 1f);
            if (Cue(18, s > 2.02f)) Go(scratch, head.position, 1f);
            if (Cue(19, s > 2.96f)) Go(swing, handL.position, 0.7f);
            if (Cue(20, s > 3.40f)) { Go(clatter, R(-0.7f, 0.3f, -1.0f), 1f); smoke.transform.position = R(-0.7f, 0.2f, -1.0f); smoke.Emit(2); }
            Vector3 face = Vector3.Slerp(_to, ahead - _x * 0.45f, Ez(0f, 0.4f, s)); if (s < 0.85f) Smith("Laugh", (s / 0.6f) % 1f, face); else Smith("Puzzle", (s - 0.85f) / 2.8f, face);
            // The ones that he's had this trouble with before.
            for (int i = 1; i < 4; i++) Riddle(riddles[i], R(-0.62f - 0.16f * i, 0.14f + 0.05f * (i % 2), -0.92f - 0.13f * (i % 3)), Quaternion.Euler(58f + 40f * i, 130f * i, 25f * i), 0.75f * Ez(0f, 0.25f, Off()) * Ez(0f, 0.1f, s));
            float k = (s - 0.85f) / 2.8f; Vector3 p = handL.position + Vector3.up * 0.18f; float spin = 50f + 200f * Ez(0.14f, 0.60f, k); if (k < 0.765f) { _from = p; Riddle(riddles[0], p, Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, spin, 0f), Ez(0.02f, 0.10f, k)); }
            else { float u = Mathf.Clamp01((k - 0.765f) / 0.145f); Riddle(riddles[0], Vector3.Lerp(_from, R(-0.70f, 0.34f, -1.02f), u) + Vector3.up * (0.75f * 4f * u * (1f - u)), Quaternion.Euler(520f * u, 250f, 160f * u), Ez(0f, 0.25f, Off())); }
            float on = Ez(1.45f, 1.70f, s) * (1f - Ez(2.72f, 2.95f, s)); sums[0].gameObject.SetActive(on > 0.02f); if (on > 0.02f) { sums[0].SetPositionAndRotation(head.position + Vector3.up * 0.26f, Quaternion.Euler(0f, t * 95f, 0f)); sums[0].localScale = Vector3.one * (0.72f * on); for (int i = 0; i < 8; i++) sum[i].localScale = Vector3.one * (1.0f + 0.2f * Mathf.Sin(t * 5f + i * 1.7f)); }
            float e = Ez(0f, 3.4f, s); if (s < 3.55f) { eye = R(-0.55f + 0.1f * e, 1.18f, 2.35f + 0.25f * e); look = R(-0.10f, 1.05f, 0f); fov = 46f; } else { eye = R(-0.55f, 1.25f, 4.3f); look = R(0f, 1.0f, -0.4f); fov = 56f; }
        }

        // A minion's: the hoops, without the question.
        private void Quick()
        {
            float after = t - tHit; _big = 0.62f * (0.62f + 0.34f * girth); Vector3 a = home + Vector3.up * 1.1f; if (Cue(0, true)) Go(smack, a, 0.4f);
            for (int i = 0; i < _many; i++) { float u = Mathf.Clamp01(t / (tHit - 0.30f)); Riddle(riddles[i], Vector3.Lerp(a, Face(i), u) + Vector3.up * (0.7f * 4f * u * (1f - u)), Quaternion.Euler(700f * u, 500f * u, 0f), 0.8f * (1f - Ez(0.92f, 1f, u))); Hoops(i, after < 0.55f ? after + 0.42f : -1f, Up(after / 0.2f) * (after > 0f ? 1f : 0f)); }
            if (Cue(1, after >= 0f)) { Go(locks, _mid, 0.45f); for (int i = 0; i < _many; i++) { sparks.transform.position = marks[i] + Vector3.up * 0.8f; sparks.Emit(5); } }
        }
    }
}
