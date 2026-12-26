using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Requiem of Ash: the concert will now be concluded (Tools/blender/spells/requiem_of_ash.py, Editor/Spells/RequiemOfAshBuilder.cs).
    ///   arrival   a burned-out hall; the pipes come up one at a time, each on its own note; and the organist, by thread. (Ding.) He has eight hands
    ///   display   he cracks all their knuckles. He tries one key. It won't do. So he pulls out all the stops. All of them
    ///   attack    up go eight hands. Wait for it
    ///   result    the ash goes over everybody, and pipes come up round each of them; and what's played out of them goes home along a stave
    ///   exit      one last very small note. He pushes the stops back in, and goes up for his tea
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class RequiemOfAsh : UdonSharpBehaviour
    {
        public const int CARD = 159, MOST = 4, REEDS = 9;
        public const float ARRIVES = 3.8f, ATTACKS = 3.0f, LANDS = 2.6f, GOES = 3.8f, QUICK = 0.95f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform hall, organ, player, head, grip, cup, thread, key, flameL, flameR;
        public Transform[] pipes, stops, rings, reeds, cracks, drifts, staves;
        public Vector3[] stopAt;
        public Animator hands;
        public Renderer night;
        public ParticleSystem ash, flakes, puffs, notes, rays, glints, embers;
        public AudioSource fx, air;
        public AudioClip rise, lift, ding, sit, crack, plink, stop, slurp, play, chord, wave, comes, blast, drain, toll, sweep, crumble;

        private int[] _order = { 0, 8, 1, 7, 2, 6, 3, 5, 4 };
        private Vector3 _x, _to, _side, _mid;
        private float _far, _wide, _big, _full;
        private int _n, _pop, _many;
        private Material _dim;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }
        // When he gets to the jth stop.
        private float Pull(int j) { return j == 0 ? 0.10f : j == 1 ? 0.38f : j == 2 ? 0.58f : 0.72f + 0.0425f * (j - 3); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead); _many = Mathf.Min(count, MOST); _mid = Vector3.zero; for (int i = 0; i < _many; i++) _mid += marks[i]; _mid /= Mathf.Max(1, _many); _wide = 0f; for (int i = 0; i < _many; i++) _wide = Mathf.Max(_wide, Vector3.Distance(marks[i], _mid));
            _to = _mid - home; _to.y = 0f; _far = _to.magnitude; _to /= Mathf.Max(0.01f, _far); _side = Vector3.Cross(Vector3.up, _to); _big = 0.70f + 0.42f * girth;
            if (_dim == null) _dim = night.material;
            _n = 0; _pop = 0; _full = 0f; roll = 0f; hands.speed = 0f;
            hall.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); organ.SetPositionAndRotation(R(0f, 0.13f, -0.45f), Quaternion.LookRotation(ahead)); hall.gameObject.SetActive(!small); organ.gameObject.SetActive(!small); player.gameObject.SetActive(!small); thread.gameObject.SetActive(false); night.gameObject.SetActive(!small); night.transform.position = home;
            for (int i = 0; i < MOST; i++) { rings[i].gameObject.SetActive(false); staves[i].gameObject.SetActive(false); }
            for (int j = 0; j < stops.Length; j++) stops[j].localPosition = stopAt[j];
            key.localRotation = Quaternion.identity;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        private float Off() { return 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t); }

        private void Hall()
        {
            float off = Off(), s = Mathf.Max(0.01f, Ez(0f, 0.45f, t) * off), f = 1f + 0.12f * Mathf.Sin(t * 17f) + 0.08f * Mathf.Sin(t * 41f) + 0.5f * _full; hall.localScale = Vector3.one * s; organ.localScale = Vector3.one * s; flameL.localScale = new Vector3(1f, f, 1f); flameR.localScale = new Vector3(1f, 2.1f - f + _full, 1f);
            _dim.SetColor("_Color", new Color(0.06f, 0.04f, 0.10f, 0.70f * Ez(0.05f, 0.7f, t) * off));
            if (off >= 1f && Mathf.Repeat(t * 9f, 1f) < 0.16f) { flakes.transform.position = R(2.6f * Mathf.Sin(t * 5.3f), 3.4f, 0.4f + 2.2f * Mathf.Cos(t * 3.9f)); flakes.Emit(1); }
        }

        // How the pipes stand: up: how many are up yet (0 to 9 and a bit); hop: how hard they're going.
        private void Pipes(float up, float hop)
        {
            for (int k = 0; k < 9; k++) { int g = _order[k]; float s = Up((up - k) / 3.4f), h = hop * Mathf.Max(0f, Mathf.Sin(t * 21f + g * 2.4f)); pipes[g].localScale = new Vector3(1f - 0.25f * h, Mathf.Max(0.01f, s * (1f + 0.16f * _full + 0.09f * h)), 1f - 0.25f * h); }
        }
        private Vector3 Top(int g) { return pipes[g].position + Vector3.up * (pipes[g].localScale.y * (1.05f + 0.42f * Mathf.Abs(g - 4))) + ahead * 0.1f; }
        private void Player(string clip, float k, float y) { player.gameObject.SetActive(Off() > 0.05f); player.SetPositionAndRotation(R(0f, 0.13f + y, -0.45f), Quaternion.LookRotation(ahead)); player.localScale = Vector3.one * Mathf.Max(0.02f, Off()); hands.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }
        // The thread: from the stone at the top of the arch to so far short of his hand.
        private void Thread(float short_) { Vector3 top = R(0f, 4.55f, -0.42f), a = grip.position, d = top - a; float l = d.magnitude * (1f - short_); thread.gameObject.SetActive(l > 0.05f); thread.SetPositionAndRotation(Vector3.Lerp(a, top, short_), Quaternion.FromToRotation(Vector3.up, d)); thread.localScale = new Vector3(1f, l, 1f); }

        public void Play()
        {
            if (small) { Few(); return; }
            Hall();
            if (t < tShow) Arrives();
            else if (t < tHold) Tries(t - tShow);
            else if (t < tGo) { Player("Hold", ((t - tHold) / 0.5f) % 1f, 0f); Pipes(20f, 0f); }
            else if (t < tHit) Plays(t - tGo);
            else if (t < tHit + LANDS) Takes(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, t > 0.32f)) { air.transform.position = R(0f, 1.5f, -2f); air.PlayOneShot(rise, 1f); }
            if (Cue(1, t > 1.40f)) Go(lift, R(0f, 2.5f, -0.4f), 1f);
            if (Cue(2, t > 2.72f)) Go(ding, player.position + Vector3.up, 1f);
            if (Cue(3, t > 3.05f)) { Go(sit, player.position + Vector3.up * 0.5f, 1f); ash.transform.position = R(0f, 0.7f, -0.5f); ash.Emit(4); }
            Pipes((t - 0.35f) / 0.14f, 0f); if (t > 0.35f && t < 1.7f && Mathf.Repeat(t / 0.14f, 1f) < 0.3f) { int k = Mathf.Clamp((int)((t - 0.35f) / 0.14f), 0, 8); puffs.transform.position = Top(_order[k]); puffs.Emit(1); }
            if (t < 2.86f) { Player("Lift", Mathf.Repeat((t - 1.40f) / 2f + 0.70f, 1f), 3.1f * (1f - Ez(1.35f, 2.72f, t))); player.localScale = Vector3.one * Mathf.Max(0.02f, Ez(1.25f, 1.38f, t)); if (t > 1.3f) Thread(0f); }
            else { Player("Sit", (t - 2.86f) / 0.94f, 0f); Thread(Ez(2.92f, 3.25f, t)); }
            if (t < 1.75f) { float e = Ez(0f, 1.75f, t); eye = R(0.5f - 0.3f * e, 1.0f + 0.1f * e, 4.9f); look = R(0f, 1.75f, -1f); fov = 66f; }
            else if (t < 2.95f) { eye = R(1.15f, 1.55f, 2.35f); look = Vector3.Lerp(player.position + Vector3.up * 1.0f, R(0f, 1.3f, -0.4f), 0.35f); fov = 58f; }
            else { float e = Ez(2.95f, ARRIVES, t); eye = R(0.62f - 0.1f * e, 1.72f, 1.75f - 0.15f * e); look = R(0f, 1.10f, -0.45f); fov = 52f; }
        }

        private void Knock(int i) { Go(crack, player.position + Vector3.up * (1.0f - 0.05f * i) + ahead * 0.35f, 1f); glints.transform.position = player.position + Vector3.up * (1.02f - 0.05f * i) + ahead * 0.42f; glints.Emit(3); }

        private void Tries(float s)
        {
            if (_n < 4) _n = 4;
            thread.gameObject.SetActive(false);
            if (Cue(4, s > 0.20f)) Knock(0); if (Cue(5, s > 0.47f)) Knock(1); if (Cue(6, s > 0.75f)) Knock(2);
            if (Cue(7, s > 1.56f)) { Go(plink, Top(4), 1f); puffs.transform.position = Top(4); puffs.Emit(1); }
            if (Cue(8, s > 3.42f)) { air.transform.position = R(0f, 1.6f, -1.5f); air.PlayOneShot(play, 1f); }
            if (Cue(9, s > 3.78f)) Go(slurp, head.position, 1f);
            float into = s - 2.12f;
            for (int j = 0; j < stops.Length; j++) { float p = Ez(Pull(j) - 0.01f, Pull(j) + 0.05f, into); Stop(j, p); }
            while (_pop < stops.Length && into > Pull(_pop)) { Go(stop, stops[_pop].position, 0.75f); glints.transform.position = stops[_pop].position; glints.Emit(2); puffs.transform.position = Top(_order[_pop % 9]); puffs.Emit(1); _pop++; }
            _full = _pop < stops.Length ? (float)_pop / stops.Length : 1f;
            key.localRotation = Quaternion.Euler(4f * (Ez(1.50f, 1.55f, s) - Ez(1.78f, 1.86f, s)), 0f, 0f);
            bool on = s > 3.42f && s < 4.60f; Pipes(20f, on ? 1f : s > 1.55f && s < 1.8f ? 0.15f : 0f); if (on) Smoke();
            if (s < 1.2f) Player("Crack", s / 1.2f, 0f); else if (s < 2.12f) Player("Plink", (s - 1.2f) / 0.92f, 0f); else if (s < 3.44f) Player("Stops", into / 1.4f, 0f); else if (s < 4.55f) Player("Play", Mathf.Repeat((s - 3.44f) / 0.8f, 1f), 0f); else Player("Raise", (s - 4.55f) / 0.45f, 0f);
            if (s < 1.2f) { float e = s / 1.2f; eye = R(-0.40f + 0.12f * e, 1.52f, 1.12f); look = R(0f, 1.17f, -0.40f); fov = 50f; }
            else if (s < 2.12f) { float e = Ez(1.60f, 1.80f, s); eye = R(-0.62f, 1.62f, 1.55f); look = R(0.05f, 1.32f + 0.30f * e, -0.7f); fov = 54f; }
            else if (s < 3.44f) { float e = Ez(2.12f, 3.44f, s); eye = R(0.80f - 0.15f * e, 1.98f, -1.22f); look = R(-0.22f, 1.00f, 0.10f); fov = 66f; }
            else if (s < 4.02f) { eye = R(1.30f, 1.62f, 0.72f); look = R(0f, 1.08f, -0.30f); fov = 56f; }
            else { float e = Ez(4.02f, 5f, s); eye = R(-0.45f, 1.20f - 0.10f * e, 2.5f + 1.1f * e); look = R(0f, 1.70f, -0.9f); fov = 66f; }
        }

        private void Stop(int j, float p) { float side = j % 2 == 0 ? 1f : -1f; stops[j].localPosition = stopAt[j] + new Vector3(side * 0.57f, 0f, -0.82f) * (0.075f * p); }
        private void Smoke() { int g = (int)Mathf.Repeat(t * 37f, 9f); puffs.transform.position = Top(g); puffs.Emit(1); if (Mathf.Repeat(t * 3.1f, 1f) < 0.10f) { rays.transform.position = R(0f, 3.42f, -2.40f); rays.Emit(1); } if (Mathf.Repeat(t * 8f, 1f) < 0.3f) { notes.transform.position = Top((g * 4 + 1) % 9) + Vector3.up * 0.1f; notes.Emit(1); } }

        // Pipes round each of them. up: how many; blow: how much they're shaken by it; sink: going again.
        private void Reeds(float up, float blow, float sink, float drift)
        {
            for (int i = 0; i < _many; i++)
            {
                bool on = (up > 0f || drift > 0f) && sink < 1f; rings[i].gameObject.SetActive(on); if (!on) continue;
                rings[i].SetPositionAndRotation(marks[i] - Vector3.up * (0.02f + 1.3f * _big * sink), Quaternion.LookRotation(-_to)); rings[i].localScale = Vector3.one * _big; cracks[i].localScale = Vector3.one * Mathf.Max(0.01f, Up(up * 0.5f)); drifts[i].localScale = new Vector3(0.9f + 0.1f * drift, Mathf.Max(0.01f, drift), 0.9f + 0.1f * drift);
                for (int k = 0; k < REEDS; k++) { float s = Up((up - 0.8f * ((k * 4) % 9) - 0.6f * i) / 3f), h = blow * Mathf.Sin(t * 43f + k * 2f); reeds[i * REEDS + k].localScale = new Vector3(1f - 0.10f * h, Mathf.Max(0.01f, s * (1.25f + 0.10f * h)), 1f - 0.10f * h); }
            }
        }
        private void Blow(int each) { for (int i = 0; i < _many; i++) for (int k = 0; k < REEDS; k++) { puffs.transform.position = reeds[i * REEDS + k].position + Vector3.up * (1.05f * _big); puffs.Emit(each); } }

        private void Plays(float s)
        {
            if (_n < 10) { _n = 10; _full = 1f; for (int j = 0; j < stops.Length; j++) Stop(j, 1f); }
            if (Cue(10, s > 0.74f)) { air.transform.position = R(0f, 1.6f, -1.5f); air.PlayOneShot(chord, 1f); for (int g = 0; g < 9; g++) { puffs.transform.position = Top(g); puffs.Emit(3); embers.transform.position = Top(g); embers.Emit(3); } rays.transform.position = R(0f, 3.42f, -2.40f); rays.Emit(3); }
            if (Cue(11, s > 0.80f)) Go(wave, R(0f, 0.5f, 1f), 1f);
            if (Cue(12, s > 2.02f)) Go(comes, _mid + Vector3.up * 0.5f, 1f);
            float hush = 0.70f; if (s < hush) Player("Hold", (s / 0.5f) % 1f, 0f); else Player("Chord", (s - hush) / 1.2f, 0f);
            float on = Mathf.Clamp01(1f - (s - 0.74f) / 1.9f); Pipes(20f, s > 0.74f ? 1.7f * on : 0f); if (s > 0.74f && s < 1.9f) Smoke();
            // It goes over the floor, and them.
            if (s > 0.78f && s < 2.5f) for (int i = 0; i < 6; i++) { float r = 1.0f + (_far + 0.6f) * Mathf.Clamp01((s - 0.78f) / 1.45f), a = 55f * Mathf.Sin(t * 91f + i * 2.1f); ash.transform.position = home + Quaternion.Euler(0f, a, 0f) * _to * (r + 0.4f * Mathf.Sin(i * 5f + t * 60f)) + Vector3.up * (0.25f + 0.30f * Mathf.Abs(Mathf.Sin(i * 3f + t * 40f))); ash.Emit(1); }
            Reeds((s - 2.02f) / 0.075f, 0f, 0f, Ez(1.95f, 2.4f, s));
            if (s < hush) { float e = s / hush; eye = R(0.10f, 1.62f, 1.15f - 0.22f * e); look = R(0f, 1.42f, -0.45f); fov = 44f; }
            else if (s < 1.62f) { float j = 0.07f * Mathf.Exp(-3f * (s - hush)) * Mathf.Sin(s * 70f); eye = R(-0.15f, 1.05f + j, 3.9f + 0.5f * (s - hush)); look = R(0f, 1.60f, -0.8f); fov = 70f; roll = j * 16f; }
            else Front(Ez(1.62f, ATTACKS, s) * 0.4f, 0f);
        }

        private void Front(float e, float jolt) { roll = jolt * 14f; float back = Mathf.Min(3.6f + 0.85f * girth + 0.75f * _wide, Mathf.Max(3f, _far - 3.3f)); eye = _mid - _to * (back - 0.3f * e) + _side * (1.1f - 0.5f * e) + Vector3.up * (1.35f + 0.30f * girth + jolt + 1.3f * Mathf.Max(0f, e - 0.4f)); look = _mid + Vector3.up * (0.85f * _big); fov = Mathf.Clamp(2f * Mathf.Rad2Deg * Mathf.Atan((_wide + 1.4f) / back) * 0.62f, 58f, 78f); }

        private void Takes(float s)
        {
            if (Cue(13, true) || _n < 14) { _n = 14; _full = 1f; Go(blast, _mid + Vector3.up, 1f); Blow(2); for (int i = 0; i < _many; i++) { embers.transform.position = marks[i] + Vector3.up * girth; embers.Emit(8); ash.transform.position = marks[i] + Vector3.up * 0.5f; ash.Emit(8); } }
            if (Cue(14, s > 0.42f)) Go(drain, _mid + Vector3.up, 1f);
            if (Cue(15, s > 1.42f)) { air.transform.position = R(0f, 1.6f, -1.5f); air.PlayOneShot(play, 0.8f); }
            Reeds(20f, Mathf.Exp(-2.2f * s), Ez(2.2f, 2.6f, s), 1f); if (s < 1.2f && Mathf.Repeat(t * 11f, 1f) < 0.35f) Blow(1);
            Player("Play", Mathf.Repeat(t / 0.8f, 1f), 0f); Pipes(20f, 0.8f); if (s > 1.3f) Smoke();
            // What was in them, by the bar.
            Vector3 to = R(0f, 1.45f, -0.10f); float grow = Ez(0.30f, 0.80f, s), gone = Ez(2.0f, 2.5f, s);
            for (int i = 0; i < _many; i++)
            {
                Vector3 a = marks[i] + Vector3.up * (1.05f * girth), d = to - a; float l = d.magnitude; staves[i].gameObject.SetActive(grow > 0.02f && gone < 0.98f); if (grow <= 0.02f || gone >= 0.98f) continue;
                staves[i].SetPositionAndRotation(a + d * gone, Quaternion.LookRotation(d)); staves[i].localScale = new Vector3(1f + 0.4f * Mathf.Sin(t * 5f + i), 1f, l * Mathf.Max(0.02f, grow - gone));
                for (int k = 0; k < 3; k++) { float v = Mathf.Repeat(t * 0.95f + k / 3f + 0.13f * i, 1f); if (v < gone || v > grow) continue; if (Mathf.Repeat(t * 13f + k * 0.37f, 1f) < 0.45f) { notes.transform.position = a + d * v + Vector3.up * (0.16f * Mathf.Sin(v * 9.4f + k * 2f)); notes.Emit(1); } }
            }
            if (s < 1.40f) Front(0.4f + 0.6f * Ez(0f, 1.4f, s), 0.12f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 62f)); else { float e = Ez(1.40f, LANDS, s); roll = 0f; eye = R(1.35f - 0.25f * e, 1.55f, 2.35f - 0.3f * e); look = R(0.05f, 1.35f, -0.55f); fov = 58f; }
        }

        private void Leaves(float s)
        {
            roll = 0f; for (int i = 0; i < MOST; i++) { rings[i].gameObject.SetActive(false); staves[i].gameObject.SetActive(false); }
            if (_n < 16) _n = 16;
            if (Cue(16, s > 0.06f)) Go(toll, R(0f, 4f, -2f), 1f);
            if (Cue(17, s > 0.49f)) { Go(plink, Top(4), 1f); puffs.transform.position = Top(4); puffs.Emit(1); }
            if (Cue(18, s > 1.47f)) Go(sweep, R(0f, 1f, 0f), 1f);
            if (Cue(19, s > 2.45f)) { Go(lift, player.position + Vector3.up * 2f, 1f); }
            if (Cue(20, s > 2.75f)) { Go(crumble, R(0f, 0.5f, -1.5f), 1f); for (int i = 0; i < 8; i++) { ash.transform.position = R(-2.1f + 0.6f * i, 0.7f, -1.6f); ash.Emit(1); } }
            key.localRotation = Quaternion.Euler(4f * (Ez(0.43f, 0.48f, s) - Ez(0.76f, 0.84f, s)), 0f, 0f); for (int j = 0; j < stops.Length; j++) Stop(j, 1f - Ez(1.47f + 0.045f * ((j / 2) % 4), 1.55f + 0.045f * ((j / 2) % 4), s)); _full = 1f - Ez(1.47f, 1.75f, s);
            Pipes(20f - 1f, s > 0.48f && s < 0.7f ? 0.15f : 0f); if (s > 2.5f) for (int k = 0; k < 9; k++) { int g = _order[8 - k]; pipes[g].localScale = new Vector3(1f, Mathf.Max(0.01f, 1f - Ez(2.5f + 0.07f * k, 2.9f + 0.07f * k, s)), 1f); }
            if (s < 2.42f) { Player("Last", s / 2.4f, 0f); if (s > 2.15f) Thread(1f - Ez(2.15f, 2.36f, s)); } else { Player("Lift", Mathf.Repeat((s - 2.42f) / 2f + 0.02f, 1f), 3.1f * Ez(2.42f, 3.45f, s)); float seen = 1f - Ez(3.22f, 3.42f, s); player.localScale = Vector3.one * Mathf.Max(0.01f, seen); player.gameObject.SetActive(seen > 0.02f); Thread(0f); if (seen <= 0.02f) thread.gameObject.SetActive(false); }
            if (s < 1.40f) { float e = Ez(0.62f, 0.80f, s); eye = R(-0.62f, 1.62f, 1.60f); look = R(0.05f, 1.32f + 0.26f * e * (1f - Ez(0.95f, 1.1f, s)), -0.7f); fov = 54f; }
            else if (s < 2.42f) { eye = R(0.72f, 1.66f, 1.45f); look = R(0f, 1.05f, -0.35f); fov = 56f; }
            else { float e = Ez(2.42f, GOES, s); eye = R(0.6f - 0.3f * e, 1.25f, 3.5f + 1.2f * e); look = Vector3.Lerp(player.position + Vector3.up * 1.0f, R(0f, 1.6f, -0.8f), 0.55f); fov = 62f; }
        }

        // A minion's: just the pipes.
        private void Few()
        {
            float after = t - tHit; _big = 0.62f * (0.70f + 0.42f * girth);
            if (Cue(0, true)) Go(plink, home + Vector3.up, 0.6f);
            if (t < tHit - 0.35f) { float u = t / (tHit - 0.35f); ash.transform.position = Vector3.Lerp(home, _mid, u) + Vector3.up * 0.3f; ash.Emit(1); if (Mathf.Repeat(t * 14f, 1f) < 0.3f) { notes.transform.position = ash.transform.position + Vector3.up * 0.5f; notes.Emit(1); } }
            Reeds((t - tHit + 0.42f) / 0.035f, after > 0f ? Mathf.Exp(-4f * after) : 0f, Ez(0.38f, 0.58f, after), Ez(-0.4f, -0.1f, after));
            if (Cue(1, after >= 0f)) { Go(blast, _mid, 0.5f); for (int i = 0; i < _many; i++) for (int k = 0; k < REEDS; k += 2) { puffs.transform.position = reeds[i * REEDS + k].position + Vector3.up * _big; puffs.Emit(1); } }
        }
    }
}
