using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Bone Dragon: please do not touch the exhibits (Tools/blender/spells/bone_dragon.py, Editor/Spells/BoneDragonBuilder.cs).
    ///   arrival   the museum, at night; the pride of the collection; the night watchman, on his rounds. He's a dachshund. He's only having a sniff
    ///   display   one of them comes off. He's got it in his mouth when somebody looks over his shoulder. It shakes itself: there's a tune in it
    ///   attack    up off its stand, and over; and it comes to bits
    ///   result    round them. It's its ribs they're in, and its skull that's looking down at them
    ///   exit      it gets home, more or less. He gives back the last piece. Nobody will notice
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class BoneDragon : UdonSharpBehaviour
    {
        public const int CARD = 158, LOOSE = 14;
        public const float ARRIVES = 3.5f, ATTACKS = 3.0f, LANDS = 2.4f, GOES = 4.0f, QUICK = 0.95f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform museum, plinth, egg, pillarL, pillarR, dragon, head, tip, heart, guard, dog, lamp, cage, skull, chin;
        public Transform[] posts, ribsL, ribsR, loose;
        public Animator bones, rounds;
        public Renderer night;
        public ParticleSystem dust, souls, sparks, bangs, stream;
        public AudioSource fx, air;
        public AudioClip patrol, sniff, tug, lights, creak, rattle, roar, flight, clamp, drain, crash, tink, whimper;

        private Vector3 _x, _to, _side, _f;
        private float _far, _big;
        private int _n;
        private Material _dim;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _f = (ahead * 0.36f - _x * 0.93f).normalized;
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.70f + 0.42f * girth;
            if (_dim == null) _dim = night.material;
            _n = 0; roll = 0f;
            museum.SetPositionAndRotation(home, Quaternion.LookRotation(_f)); museum.gameObject.SetActive(!small); dragon.gameObject.SetActive(!small); guard.gameObject.SetActive(!small); night.gameObject.SetActive(!small); night.transform.position = home;
            cage.gameObject.SetActive(false); for (int i = 0; i < LOOSE; i++) loose[i].gameObject.SetActive(false);
            tip.localScale = Vector3.one; bones.speed = 0f; rounds.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t); }

        private void Museum()
        {
            float off = Off(); museum.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * off); plinth.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.2f) / 0.5f)), 1f); egg.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.45f) / 0.5f));
            pillarL.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.15f) / 0.8f)), 1f); pillarR.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.25f) / 0.8f)), 1f);
            for (int i = 0; i < posts.Length; i++) posts[i].localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.35f - 0.06f * i) / 0.4f));
            _dim.SetColor("_Color", new Color(0.05f, 0.04f, 0.13f, 0.66f * Ez(0.05f, 0.7f, t) * off));
        }

        private Vector3 Stand() { return home + _f * 0.10f + Vector3.up * 0.48f; }
        private void Dragon(string clip, float k, Vector3 at, Vector3 face, float s) { dragon.gameObject.SetActive(s > 0.02f); dragon.SetPositionAndRotation(at, Quaternion.LookRotation(face)); dragon.localScale = Vector3.one * Mathf.Max(0.01f, s); bones.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        private void Guard(string clip, float k, Vector3 at, Vector3 face) { guard.SetPositionAndRotation(at, Quaternion.LookRotation(face)); guard.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.6f) / 0.3f) * Off()); rounds.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        // Where he can get at the end of its tail.
        private Vector3 Post() { return Stand() - _f * 2.38f - Vector3.up * 0.41f + ahead * 0.10f; }

        public void Play()
        {
            if (small) { Few(); return; }
            Museum();
            if (t < tShow) Arrives();
            else if (t < tHold) Wakes(t - tShow);
            else if (t < tGo) { Dragon("Rear", ((t - tHold) / 2.4f) % 1f, Stand(), _f, 1f); tip.localScale = Vector3.one * 0.001f; Guard("Quake", Mathf.Repeat(t - tHold, 1f), Post(), _f); }
            else if (t < tHit) Flies(t - tGo);
            else if (t < tHit + LANDS) Holds(t - tHit);
            else Mends(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, true)) { air.transform.position = R(1.5f, 0.5f, 0.5f); air.PlayOneShot(patrol, 1f); }
            if (Cue(1, t > 2.35f)) Go(sniff, dog.position, 1f);
            Dragon("Stand", Mathf.Repeat(t / 2f, 1f), Stand() + Vector3.up * (0.42f * (Up((t - 0.2f) / 0.5f) - 1f)), _f, Up((t - 0.35f) / 0.6f));
            Vector3 a = R(2.45f, 0.075f, 1.35f), b = Post(); float u = Mathf.Clamp01((t - 0.7f) / 1.5f);
            if (u < 1f) Guard("Walk", Mathf.Repeat(u * 4.6f, 1f), Vector3.Lerp(a, b, u), Vector3.Slerp(b - a, _f, Ez(0.8f, 1f, u))); else Guard("Sniff", (t - 2.2f) / 2.0f, b, _f);
            if (t < 1.05f) { float e = Ez(0f, 1.05f, t); eye = R(0.7f - 0.3f * e, 1.75f - 0.2f * e, 4.8f); look = R(0.05f, 1.15f, -0.2f); fov = 62f; }
            else if (t < 2.2f) { eye = R(1.05f, 1.15f, 3.55f); look = Vector3.Lerp(R(1.4f, 1.0f, 0f), dog.position, 0.6f); fov = 56f; }
            else { float e = Ez(2.2f, ARRIVES, t); eye = R(1.28f - 0.05f * e, 1.25f, 1.05f - 0.1f * e); look = Vector3.Lerp(dog.position, tip.position, 0.35f); fov = 46f; }
        }

        private void Wakes(float s)
        {
            if (_n < 2) _n = 2;
            if (Cue(2, s > 0.98f)) Go(tug, tip.position, 1f);
            if (Cue(3, s > 1.24f)) { sparks.transform.position = dog.position; sparks.Emit(5); }
            if (Cue(4, s > 1.48f)) { Go(lights, head.position, 1f); }
            if (Cue(5, s > 1.72f)) Go(creak, head.position, 1f);
            if (Cue(6, s > 2.62f)) { Go(whimper, dog.position, 1f); bangs.transform.position = dog.position + Vector3.up * 0.42f; bangs.Emit(1); }
            if (Cue(7, s > 2.95f)) Go(rattle, heart.position, 1f);
            if (Cue(8, s > 3.85f)) Go(roar, head.position, 1f);
            Dragon(s < 1.35f ? "Stand" : "Wake", s < 1.35f ? Mathf.Repeat((ARRIVES + s) / 2f, 1f) : (s - 1.35f) / 3.65f, Stand(), _f, 1f); tip.localScale = Vector3.one * (s < 1.22f ? 1f : 0.001f);
            if (s < 0.70f) Guard("Sniff", (ARRIVES - 2.2f + s) / 2.0f, Post(), _f); else if (s < 1.90f) Guard("Pull", (s - 0.70f) / 1.2f, Post(), _f); else if (s < 3.9f) Guard("Who", (s - 1.90f) / 2.0f, Post(), _f); else Guard("Quake", Mathf.Repeat(s, 1f), Post() - _f * (0.35f * Ez(3.9f, 4.2f, s)), _f);
            if (s > 2.95f && s < 3.7f && Mathf.Repeat(s * 20f, 1f) < 0.6f) { dust.transform.position = heart.position + _f * (0.9f * Mathf.Sin(s * 37f)) + Vector3.up * 0.3f; dust.Emit(1); }
            if (s < 1.45f) { eye = R(1.22f, 1.22f, 0.95f); look = Vector3.Lerp(dog.position, tip.position, 0.25f); fov = 46f; }
            else if (s < 2.92f) { float e = Ez(1.45f, 2.92f, s); eye = R(0.55f + 0.1f * e, 1.20f, 3.05f); look = R(0.72f + 0.2f * e, 1.72f, -0.3f); fov = 62f; }
            else if (s < 3.82f) { eye = R(0.25f, 1.05f, 4.2f); look = R(0.15f, 1.30f, -0.1f); fov = 58f; }
            else { float e = Ez(3.82f, 5f, s); eye = R(-1.2f, 0.55f, 3.7f + 0.3f * e); look = R(-0.15f, 1.75f, 0f); fov = 68f; roll = 1.2f * Mathf.Sin(s * 47f) * (1f - e); }
        }

        private Vector3 Way(float u) { Vector3 a = Stand() + Vector3.up * 0.7f, b = marks[0] - _to * (0.4f * girth) + Vector3.up * (1.35f * girth); return Vector3.Lerp(a, b, u) + Vector3.up * (1.5f * 4f * u * (1f - u)); }

        private void Flies(float s)
        {
            if (_n < 9) _n = 9; roll = 0f; tip.localScale = Vector3.one * 0.001f; Guard("Quake", Mathf.Repeat(s, 1f), Post() - _f * 0.35f, _f);
            if (Cue(9, s > 0.28f)) { air.transform.position = Vector3.Lerp(home, marks[0], 0.4f) + Vector3.up; air.PlayOneShot(flight, 1f); }
            if (Cue(10, s > 0.40f)) { dust.transform.position = Stand(); dust.Emit(8); }
            if (Cue(11, s > 2.55f)) { sparks.transform.position = marks[0] + Vector3.up * (1.3f * girth); sparks.Emit(10); }
            if (Cue(12, s > 2.70f)) Go(clamp, marks[0] + Vector3.up, 1f);
            float u = Ez(0.45f, 2.62f, s), u2 = Mathf.Clamp01((s - 0.45f) / 2.17f); u = 0.35f * u2 + 0.65f * u; Vector3 p = Way(u), d = Way(Mathf.Min(1f, u + 0.03f)) - Way(Mathf.Max(0f, u - 0.03f)); d.y *= 0.6f;
            if (s < 0.9f) Dragon("Leap", s / 0.9f, s < 0.45f ? Stand() : p, Vector3.Slerp(_f, d, Ez(0.25f, 0.85f, s)), 1f); else if (s < 2.62f) Dragon("Fly", Mathf.Repeat((s - 0.9f) / 0.62f, 1f), p, d, 1f); else dragon.gameObject.SetActive(false);
            // In bits, and round them.
            Cage(Up((s - 2.55f) / 0.22f), 1f - Ez(2.72f, 2.97f, s), 0f, 0.6f);
            for (int i = 0; i < LOOSE; i++) { float v = (s - 2.52f - 0.015f * i) / 0.34f; bool on = v > 0f && v < 1f; loose[i].gameObject.SetActive(on); if (!on) continue; Vector3 a = Way(1f), b = marks[0] + Quaternion.Euler(0f, 360f / LOOSE * i, 0f) * Vector3.forward * (0.8f * _big) + Vector3.up * (0.3f + 0.12f * i) * _big; loose[i].SetPositionAndRotation(Vector3.Lerp(a, b, v) + (b - marks[0]) * (0.6f * Mathf.Sin(v * Mathf.PI)), Quaternion.Euler(v * 500f + i * 40f, i * 70f, v * 300f)); loose[i].localScale = Vector3.one * 1.3f; }
            if (s < 0.95f) { eye = R(-0.75f, 0.85f, 4.5f); look = R(-0.05f, 1.75f + 0.5f * Ez(0.4f, 0.95f, s), 0f); fov = 66f; }
            else if (s < 2.12f) { eye = p - _to * 3.1f + _side * 1.6f + Vector3.up * 0.55f; look = p + _to * 0.9f - Vector3.up * 0.1f; fov = 62f; }
            else Front(0f, 0f);
        }

        private void Front(float e, float jolt) { roll = jolt * 14f; eye = marks[0] - _to * (3.9f + 1.0f * girth - 0.35f * e) + _side * (1.5f - 0.4f * e) + Vector3.up * (1.05f + 0.35f * girth + jolt); look = marks[0] + Vector3.up * (1.42f * _big); fov = 60f; }

        // up: how much of it's there; open: its ribs; drop: letting go; chatter: its jaw.
        private void Cage(float up, float open, float drop, float chatter)
        {
            cage.gameObject.SetActive(up > 0.02f); if (up <= 0.02f) return;
            cage.SetPositionAndRotation(marks[0], Quaternion.LookRotation(-_to)); cage.localScale = new Vector3(_big, _big * Mathf.Max(0.02f, up), _big);
            for (int k = 0; k < 5; k++) { float a = 78f * Mathf.Clamp01(open * 1.6f - 0.15f * k) + 95f * drop + 2.5f * Mathf.Sin(t * 31f + k * 2f) * (1f - open); ribsR[k].localRotation = Quaternion.Euler(50f * drop, a, 0f); ribsL[k].localRotation = Quaternion.Euler(50f * drop, -a, 0f); }
            skull.localRotation = Quaternion.Euler(4f * Mathf.Sin(t * 5f), 7f * Mathf.Sin(t * 3.1f), 0f); chin.localRotation = Quaternion.Euler(chatter * (10f + 9f * Mathf.Sin(t * 40f)), 0f, 0f);
        }

        private void Holds(float s)
        {
            if (Cue(13, true) || _n < 14) { _n = 14; dust.transform.position = marks[0] + Vector3.up * 0.2f; dust.Emit(8); sparks.transform.position = marks[0] + Vector3.up * girth; sparks.Emit(12); }
            if (Cue(14, s > 0.25f)) Go(drain, marks[0] + Vector3.up, 1f);
            if (Cue(15, s > 0.75f)) Go(rattle, skull.position, 0.6f);
            if (Cue(16, s > 1.98f)) { Go(crash, marks[0], 0.6f); dust.transform.position = marks[0] + Vector3.up * 0.3f; dust.Emit(5); }
            dragon.gameObject.SetActive(false); for (int i = 0; i < LOOSE; i++) loose[i].gameObject.SetActive(false); Guard("Quake", Mathf.Repeat(s, 1f), Post() - _f * 0.35f, _f);
            float go = Ez(1.95f, LANDS - 0.03f, s); Cage(1f - go, 0.10f * Mathf.Exp(-7f * s) * Mathf.Cos(s * 40f), go, 1f);
            if (s > 0.2f && s < 1.85f) for (int i = 0; i < 4; i++) { float v = Mathf.Repeat(t * 1.9f + 0.25f * i, 1f); Vector3 a = marks[0] + Vector3.up * (0.8f * girth), b = skull.position - _to * 0.1f; float w = v * 7f + i * Mathf.PI; stream.transform.position = Vector3.Lerp(a, b, v) + (_side * Mathf.Sin(w) - _to * Mathf.Cos(w)) * (0.55f * _big * (1f - v)); stream.Emit(1); }
            Front(Ez(0f, LANDS, s), 0.12f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 62f));
        }

        private void Mends(float s)
        {
            roll = 0f; cage.gameObject.SetActive(false);
            if (Cue(17, s > 0.34f)) { Go(crash, Stand(), 1f); for (int i = 0; i < 5; i++) { dust.transform.position = Stand() + _f * (0.6f * (i - 2)); dust.Emit(3); } }
            if (Cue(18, s > 2.32f)) Go(tink, Stand() + ahead * 0.5f, 1f);
            if (Cue(19, s > 3.35f)) Go(patrol, dog.position, 0.7f);
            float fall = Mathf.Clamp01(s / 0.34f); Dragon("Crash", (s - 0.05f) / 1.8f, Stand() + Vector3.up * (3.4f * (1f - fall * fall)), _f, Off()); tip.localScale = Vector3.one * 0.001f;
            // Some of it on the plinth, some of it not; and, last of all, the bit he had.
            for (int i = 0; i < LOOSE; i++)
            {
                bool his = i == LOOSE - 1; float v = his ? Mathf.Clamp01((s - 2.26f) / 0.10f) : Mathf.Clamp01((s - 0.34f - 0.01f * i) / 0.45f); loose[i].gameObject.SetActive(v > 0f); if (v <= 0f) continue;
                float a = i * 2.4f, r = his ? 0f : 0.55f + 0.09f * i; Vector3 rest = his ? R(0.42f, 0.545f, 0.50f) : Stand() + new Vector3(Mathf.Sin(a) * r, 0f, Mathf.Cos(a) * r); bool on = Mathf.Abs(Vector3.Dot(rest - home, _f) - 0.1f) < 1.35f && Mathf.Abs(Vector3.Dot(rest - home, Vector3.Cross(Vector3.up, _f))) < 0.55f; if (!his) rest.y = home.y + (on ? 0.52f : 0.11f);
                loose[i].SetPositionAndRotation(Vector3.Lerp(his ? rest + Vector3.up * 0.16f : Stand() + Vector3.up * 0.3f, rest, v) + Vector3.up * ((his ? 0f : 0.7f) * 4f * v * (1f - v)), Quaternion.Euler((1f - v) * 400f, i * 67f, 0f)); loose[i].localScale = Vector3.one * Off();
            }
            Vector3 spot = R(0.52f, 0.075f, 1.18f), at = Vector3.Lerp(R(1.75f, 0.075f, 0.75f), spot, Ez(0.7f, 1.3f, s));
            if (s < 0.7f) Guard("Quake", Mathf.Repeat(s, 1f), at, -_x); else if (s < 1.3f) Guard("Off", Mathf.Repeat((s - 0.7f) / 0.45f, 1f), at, spot - R(1.75f, 0.075f, 0.75f)); else if (s < 3.4f) Guard("Sorry", (s - 1.3f) / 2.4f, spot, s < 2.7f ? -ahead - _x * 0.1f : Vector3.Slerp(-ahead - _x * 0.1f, ahead * 0.4f - _x, Ez(2.7f, 2.95f, s))); else Guard("Off", Mathf.Repeat((s - 3.4f) / 0.5f, 1f), spot - _x * (1.6f * (s - 3.4f)) + ahead * (0.7f * (s - 3.4f)), -_x + ahead * 0.4f);
            if (s < 1.25f) { eye = R(0.45f, 1.55f, 4.6f); look = R(0f, 0.95f, 0f); fov = 60f; }
            else { float e = Ez(1.25f, GOES, s); eye = R(-0.65f - 0.1f * e, 1.05f + 0.1f * e, 3.35f + 0.5f * e); look = R(0.30f, 0.78f, 0.6f); fov = 50f; }
        }

        // A minion's: a few of them, and the ribs.
        private void Few()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit;
            if (Cue(0, true)) Go(rattle, home, 0.5f);
            for (int i = 0; i < 8; i++) { float u = Mathf.Clamp01((k - 0.03f * i) / 0.76f); bool on = u > 0f && after < 0f; loose[i].gameObject.SetActive(on); if (!on) continue; Vector3 b = marks[0] + Quaternion.Euler(0f, 45f * i, 0f) * Vector3.forward * (0.6f * _big) + Vector3.up * 0.8f; loose[i].SetPositionAndRotation(Vector3.Lerp(home + Vector3.up * 0.9f, b, u) + Vector3.up * (0.8f * 4f * u * (1f - u)), Quaternion.Euler(u * 600f + i * 40f, i * 50f, u * 400f)); loose[i].localScale = Vector3.one; }
            float open = 1f - Ez(-0.12f, 0f, after); _big = 0.62f * (0.70f + 0.42f * girth); Cage(Up((after + 0.22f) / 0.18f) * (1f - Ez(0.42f, 0.58f, after)), open, 0f, 1f);
            if (Cue(1, after >= 0f)) { Go(clamp, marks[0], 0.5f); sparks.transform.position = marks[0] + Vector3.up; sparks.Emit(6); stream.transform.position = marks[0] + Vector3.up; stream.Emit(5); }
        }
    }
}
