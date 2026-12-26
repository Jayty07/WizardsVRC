using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Thunderclap: eight drums and a belly (Tools/blender/spells/thunderclap.py, Editor/Spells/ThunderclapBuilder.cs).
    ///   arrival   clouds roll in with a festival tower on them; the ring goes up and a drum pops on to it at a time; a leaf comes down, and poof
    ///   display   a tanuki, and he can play: round the ring, both hands over his head, and twice on himself
    ///   attack    clicks his sticks for silence; up the ring at the run, and with every stroke more cloud over each of them; up he goes, yo-oh
    ///   result    and down on the biggest drum there is. A bolt for everybody. It was louder than he'd meant
    ///   exit      holds both sticks out; lets go; and is a leaf again
    /// What he hits and when is written down once (STROKES), and the drums' light, the lanterns' swing and the noise all go by it.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class Thunderclap : UdonSharpBehaviour
    {
        public const int CARD = 128;
        public const float ARRIVES = 3.0f, ATTACKS = 2.6f, LANDS = 1.7f, GOES = 3.0f, QUICK = 0.7f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform stage, deck, hoop, player, leaf, batL, batR;
        public Transform[] drums, glows, lamps, puffs, flags, heads, bolts, sticks;
        public Animator he;
        public Renderer night;
        public ParticleSystem mist, notes, sparks, poof, rings, motes, blast;
        public AudioSource fx, band;
        public AudioClip don, tan, great, click, belly, puff, yoo, clap, clatter, drift, rumble;

        // The piece: seconds into the display, and what's struck (a drum, going up the ring by pairs, right then left; 8: himself).
        private float[] _when = new float[] { 0.5f, 1.0f, 1.25f, 1.5f, 2.0f, 2.0f, 3.0f, 3.25f, 4.0f, 4.125f, 4.25f, 4.375f, 4.5f, 4.5f };
        private int[] _what = new int[] { 4, 5, 2, 3, 6, 7, 8, 8, 2, 3, 4, 5, 0, 1 };
        private float[] _hit = new float[9];
        private Vector3[] _puffAt = new Vector3[12], _drop = new Vector3[2], _fall = new Vector3[2];
        private Vector3 _x, _to, _mid;
        private float _far, _beat, _flash;
        private Material _dark;
        private int _n, _stroke;
        private bool _known;
        private const float UP = 0.59f, BACK = -0.15f;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Pop(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 12f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _mid = Vector3.zero;
            for (int i = 0; i < count; i++) _mid += marks[i] / count;
            _to = _mid - home; _to.y = 0f; _far = _to.magnitude; _to = _far > 0.5f ? _to / _far : ahead;
            if (!_known) { _known = true; for (int i = 0; i < 12; i++) _puffAt[i] = puffs[i].localPosition; }
            if (_dark == null) _dark = night.material;
            _n = 0; _stroke = 0; _beat = -9f; _flash = -9f; roll = 0f;
            for (int i = 0; i < 9; i++) _hit[i] = -9f;
            stage.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            stage.gameObject.SetActive(!small);
            player.SetPositionAndRotation(R(0f, UP, BACK), Quaternion.LookRotation(ahead));
            player.gameObject.SetActive(false);
            leaf.gameObject.SetActive(!small);
            night.gameObject.SetActive(!small); night.transform.position = home;
            for (int i = 0; i < 4; i++) { heads[i].gameObject.SetActive(false); bolts[i].gameObject.SetActive(false); }
            sticks[0].gameObject.SetActive(false); sticks[1].gameObject.SetActive(false);
            he.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        public void Play()
        {
            if (small) { Little(); return; }
            Tower();
            if (t < tShow) Arrives();
            else if (t < tHold) Concert(t - tShow);
            else if (t < tGo) Vamp(t - tHold);
            else if (t < tHit) Calls(t - tGo);
            else if (t < tHit + LANDS) Lands(t - tHit);
            else Leaves(t - tHit - LANDS);
        }

        private void Struck(int i, float loud)
        {
            _hit[i] = t; _beat = t;
            Vector3 p = i < 8 ? drums[i].position + ahead * 0.22f : player.position + Vector3.up * 0.85f + ahead * 0.55f;
            Go(i == 8 ? belly : i < 2 || i > 5 ? don : tan, p, loud);
            notes.transform.position = p; notes.Emit(i == 8 ? 5 : 2);
            sparks.transform.position = p; sparks.Emit(i == 8 ? 4 : 7);
        }

        private void Tower()
        {
            float off = Ez(tEnd - 0.75f, tEnd - 0.05f, t);
            for (int i = 0; i < 12; i++)
            {
                // The clouds come in from all sides, over each other, and go out the way they came.
                float u = 1f - Mathf.Pow(1f - Mathf.Clamp01((t - 0.03f * i) / 0.9f), 3f), k = u * (1f - off);
                Vector3 p = _puffAt[i], o = new Vector3(p.x, 0f, p.z).normalized;
                puffs[i].localPosition = p + o * (2.6f * (1f - k)) + Vector3.up * (0.05f * Mathf.Sin(t * 1.7f + i * 1.3f) - 0.35f * (1f - k));
                puffs[i].localScale = Vector3.one * Mathf.Max(0.01f, k * (1f + 0.05f * Mathf.Sin(t * 2.3f + i)));
            }
            deck.localPosition = Vector3.up * (-3.6f * (1f - Pop((t - 0.4f) / 0.7f)) - 3.8f * off * off + 0.02f * Mathf.Sin(t * 1.4f));
            hoop.localScale = new Vector3(1f, Mathf.Max(0.01f, Pop((t - 0.95f) / 0.4f)), 1f);
            for (int i = 0; i < 8; i++)
            {
                float on = Pop((t - 1.18f - 0.11f * i) / 0.3f), lit = Mathf.Max(0f, 1f - (t - _hit[i]) / 0.42f);
                drums[i].localScale = Vector3.one * Mathf.Max(0.01f, on * (1f + 0.16f * lit));
                glows[i].localScale = Vector3.one * Mathf.Max(0.001f, lit * (1.05f + 0.15f * Mathf.Sin(t * 60f)));
                glows[i].localRotation = Quaternion.Euler(0f, 0f, -420f * (t - _hit[i]) * (lit > 0f ? 1f : 0f));
            }
            float kick = Mathf.Exp(-3.2f * (t - _beat)) * Mathf.Sin((t - _beat) * 15f);
            for (int i = 0; i < lamps.Length; i++) lamps[i].localRotation = Quaternion.Euler(5f * Mathf.Sin(t * 1.6f + i) + 20f * kick, 0f, 6f * Mathf.Sin(t * 1.9f + i * 1.7f) + (i % 2 == 0 ? 13f : -13f) * kick);
            flags[0].localRotation = Quaternion.Euler(5f * Mathf.Sin(t * 1.8f) + 12f * kick, 0f, 0f); flags[1].localRotation = Quaternion.Euler(5f * Mathf.Sin(t * 1.8f + 2f) + 12f * kick, 0f, 0f);
            float storm = 0.30f * Ez(0.2f, 1f, t) * (1f - off) + 0.30f * Ez(tGo + 0.6f, tGo + 1.6f, t) * (1f - Ez(tHit + 1f, tHit + LANDS, t)), lit2 = Mathf.Max(0f, 1f - (t - _flash) / 0.22f);
            _dark.SetColor("_Color", lit2 > 0f ? new Color(1f, 0.97f, 0.86f, 0.7f * lit2) : new Color(0.12f, 0.08f, 0.28f, storm));
        }

        // A leaf coming down the way they do: a long way to one side, and a long way to the other.
        private void Flutter(float u, float from, float to)
        {
            float a = u * 11f;
            leaf.gameObject.SetActive(true);
            leaf.SetPositionAndRotation(R(0.42f * Mathf.Sin(a) * (1f - 0.8f * u), Mathf.Lerp(from, to, u) + 0.07f * Mathf.Cos(a * 2f) * (1f - u), 0.15f + 0.2f * Mathf.Cos(a * 0.5f) * (1f - u)), Quaternion.LookRotation(ahead) * Quaternion.Euler(18f * Mathf.Cos(a * 0.5f) * (1f - u), a * 40f, -42f * Mathf.Cos(a) * (1f - u)));
            leaf.localScale = Vector3.one * 1.25f;
        }

        private void Arrives()
        {
            if (Cue(0, true)) { Go(drift, home, 1f); motes.transform.position = R(0f, 1.8f, 0f); motes.Play(); }
            if (t < 0.8f && Mathf.Repeat(t, 0.05f) < Time.deltaTime) { float a = t * 9f; mist.transform.position = R(2.6f * Mathf.Sin(a), 0.2f, 2.4f * Mathf.Cos(a)); mist.Emit(2); }
            if (Cue(1, t > 0.62f)) Go(don, R(0f, 0.6f, 0f), 0.8f);
            for (int i = 0; i < 8; i++) if (Cue(2 + i, t > 1.24f + 0.11f * i)) { _hit[i] = t; _beat = t; Go(tan, drums[i].position, 0.55f + 0.05f * i); sparks.transform.position = drums[i].position; sparks.Emit(4); }
            if (t < 2.15f) Flutter(Mathf.Clamp01(t / 2.15f), 3.5f, UP + 0.05f);
            if (Cue(10, t > 2.15f)) { leaf.gameObject.SetActive(false); player.gameObject.SetActive(true); Go(puff, R(0f, 1.4f, BACK), 1f); poof.transform.position = R(0f, 1.3f, BACK); poof.Emit(26); }
            if (t > 2.15f) he.Play("Poof", 0, Mathf.Min(0.999f, (t - 2.15f) / 0.86f));
            if (t < 1.05f) { float e = Ez(0f, 1.05f, t); eye = R(-1.3f + 0.6f * e, 3.9f - 0.6f * e, 5.2f - 0.3f * e); look = R(0f, 0.7f + 0.5f * e, 0f); fov = 62f; }
            else if (t < 2.05f) { float e = Ez(1.05f, 2.05f, t); eye = R(0.75f - 0.4f * e, 1.35f + 0.1f * e, 4.6f - 0.6f * e); look = R(0f, 1.85f - 0.35f * e, -0.3f); fov = 62f - 8f * e; }
            else { float e = Ez(2.05f, 3f, t); eye = R(0.35f - 0.1f * e, 1.45f, 3.7f - 0.35f * e); look = R(0f, 1.45f, 0f); fov = 52f; }
        }

        private void Concert(float s)
        {
            while (_stroke < _when.Length && s >= _when[_stroke]) { Struck(_what[_stroke], 1f); _stroke++; }
            he.Play("Play", 0, s / 5.001f);
            if (s < 1.72f) { float e = Ez(0f, 1.72f, s); eye = R(-0.9f + 0.7f * e, 1.55f, 3.9f - 0.2f * e); look = R(0f, 1.65f, -0.1f); fov = 58f; }
            else if (s < 2.82f) { float e = Ez(1.72f, 2.82f, s); eye = R(0.75f - 0.35f * e, 0.95f + 0.2f * e, 2.75f - 0.15f * e); look = R(0f, 1.85f - 0.15f * e, -0.1f); fov = 64f; }
            else if (s < 3.82f) { eye = R(0.45f, 1.42f, 2.35f); look = R(0f, 1.42f, 0f); fov = 50f; }
            else { float e = Ez(3.82f, 5f, s); eye = R(-1.5f + 0.5f * e, 1.35f, 4.1f - 0.3f * e); look = R(0f, 1.62f, -0.1f); fov = 58f; }
        }

        // Keeping time till it's his turn.
        private void Vamp(float s)
        {
            float k = Mathf.Repeat(s, 1f);
            he.Play("Wait", 0, k * 0.999f);
            int b = Mathf.FloorToInt((s + 0.25f) * 2f);
            if (b > _stroke - _when.Length && s > 0.2f) { _stroke = _when.Length + b; Struck(b % 2 == 1 ? 2 : 3, 0.35f); }
        }

        private void Calls(float s)
        {
            float k = s / ATTACKS;
            while (_n < 11) _n++;
            he.Play("Call", 0, k * 0.999f);
            if (Cue(11, k > 0.10f)) { Go(click, R(0f, 2.6f, 0.3f), 1f); band.transform.position = _mid + Vector3.up * 3f; band.PlayOneShot(rumble, 1f); }
            // Up the ring, faster and faster.
            if (Cue(12, k > 0.32f)) Struck(0, 1f); if (Cue(13, k > 0.36f)) Struck(1, 1f); if (Cue(14, k > 0.42f)) Struck(2, 1f); if (Cue(15, k > 0.46f)) Struck(3, 1f);
            if (Cue(16, k > 0.50f)) Struck(4, 1f); if (Cue(17, k > 0.54f)) Struck(5, 1f); if (Cue(18, k > 0.57f)) Struck(6, 1f); if (Cue(19, k > 0.60f)) Struck(7, 1f);
            if (Cue(20, k > 0.68f)) Go(yoo, player.position + Vector3.up * 1.6f, 1f);
            Over(Mathf.Clamp01((_n - 12) / 8f), 0f);
            if (k < 0.29f) { float e = k / 0.29f; eye = R(0.5f - 0.2f * e, 2.0f, 2.8f - 0.2f * e); look = R(0f, 2.15f, 0f); fov = 52f; }
            else if (k < 0.64f) { float e = Ez(0.29f, 0.64f, k); eye = home - _to * (3.3f - 0.2f * e) + Vector3.up * (2.45f + 0.15f * e); look = _mid + Vector3.up * (2.2f + 0.2f * e); fov = 60f; }
            else if (k < 0.90f) { float e = Ez(0.64f, 0.90f, k); eye = R(-0.6f + 0.2f * e, 0.95f, 3.4f - 0.2f * e); look = R(0f, 1.7f + 0.55f * e, 0f); fov = 58f; }
            else { eye = R(0.2f, 1.35f, 2.6f); look = R(0f, 1.5f, 0f); fov = 54f; }
        }

        // What's gathering over each of them: how much of it (0-1), and how much it's shaking.
        private void Over(float much, float shake)
        {
            for (int i = 0; i < 4 && i < count; i++)
            {
                heads[i].gameObject.SetActive(much > 0.01f);
                if (much <= 0.01f) continue;
                float size = (0.35f + 0.65f * much) * (0.85f + 0.12f * girth) * (1f + 0.07f * Mathf.Exp(-7f * (t - _beat)));
                heads[i].SetPositionAndRotation(marks[i] + Vector3.up * (4.25f + 0.05f * Mathf.Sin(t * 2f + i)) + new Vector3(Mathf.Sin(t * 91f + i), 0f, Mathf.Cos(t * 83f + i)) * (0.05f * shake), Quaternion.Euler(0f, t * 60f + i * 70f, 0f));
                heads[i].localScale = new Vector3(size, size * 0.9f, size);
                if (Mathf.Repeat(t * 5f + i * 0.37f, 1f) < 0.12f * much) { sparks.transform.position = heads[i].position + Vector3.down * 0.35f; sparks.Emit(1); }
            }
        }

        private void Lands(float s)
        {
            he.Play("Boom", 0, Mathf.Min(0.999f, s / LANDS));
            if (Cue(21, true))
            {
                Go(great, home + Vector3.up, 1f); band.transform.position = _mid; band.PlayOneShot(clap, 1f); _flash = t;
                rings.transform.position = player.position + Vector3.up * 0.85f + ahead * 0.5f; rings.Emit(4);
                for (int i = 0; i < 4 && i < count; i++) { blast.transform.position = marks[i] + Vector3.up * (1.1f * girth); blast.Emit(26); sparks.transform.position = marks[i] + Vector3.up * 0.3f; sparks.Emit(18); }
                for (int i = 0; i < 8; i++) _hit[i] = t;
                _beat = t;
            }
            bool on = s < 0.12f || s > 0.17f && s < 0.27f || s > 0.33f && s < 0.38f;
            for (int i = 0; i < 4 && i < count; i++)
            {
                bolts[i].gameObject.SetActive(on);
                Vector3 to = eye - marks[i]; to.y = 0f;
                bolts[i].SetPositionAndRotation(marks[i], Quaternion.LookRotation(to));
                bolts[i].localScale = new Vector3((s > 0.15f && s < 0.3f ? -1f : 1f) * (0.75f + 0.25f * girth), 1f, 1f);
            }
            Over(1f - Ez(0.35f, 1.0f, s), 1f - Ez(0f, 0.4f, s));
            float jolt = 0.12f * Mathf.Exp(-5f * s) * Mathf.Sin(s * 70f);
            roll = jolt * 20f;
            if (s < 0.72f) { Vector3 side = Vector3.Cross(Vector3.up, _to); eye = home + _to * (1.7f - 0.4f * s) + side * 0.9f + Vector3.up * (3.8f + jolt); look = _mid + Vector3.up * 1.75f; fov = 68f; }
            else { float e = Ez(0.72f, LANDS, s); eye = R(0.35f - 0.15f * e, 1.50f, 3.0f - 0.2f * e); look = R(0f, 1.45f, 0f); fov = 50f; roll = 0f; }
        }

        private void Leaves(float s)
        {
            roll = 0f;
            for (int i = 0; i < 4; i++) { heads[i].gameObject.SetActive(false); bolts[i].gameObject.SetActive(false); }
            float k = Mathf.Min(0.999f, s / 2.0f);
            if (player.gameObject.activeSelf) he.Play("Drop", 0, k);
            if (Cue(22, k > 0.30f))
            {
                for (int i = 0; i < 2; i++) { sticks[i].gameObject.SetActive(true); _fall[i] = Vector3.zero; }
                _drop[0] = batL.position; _drop[1] = batR.position;
            }
            if (_n == 23 || _n == 24) Falls();
            if (Cue(24, s > 1.72f)) { player.gameObject.SetActive(false); Go(puff, R(0f, 1.4f, BACK), 1f); poof.transform.position = R(0f, 1.3f, BACK); poof.Emit(26); }
            if (_n > 24) { Flutter(Mathf.Clamp01((s - 1.72f) / 0.95f), 2.3f, UP + 0.05f); leaf.localScale = Vector3.one * (1.25f * (1f - Ez(GOES - 0.35f, GOES - 0.1f, s))); }
            if (Cue(25, s > GOES - 0.8f)) { Go(drift, home, 0.8f); motes.Stop(); }
            if (s > GOES - 0.6f) { sticks[0].gameObject.SetActive(false); sticks[1].gameObject.SetActive(false); }
            if (s < 0.95f) { float e = Ez(0f, 0.95f, s); eye = R(-0.45f + 0.15f * e, 1.30f, 3.55f - 0.25f * e); look = R(0f, 1.42f, 0.1f); fov = 52f; }
            else if (s < 1.62f) { eye = R(0.55f, 1.55f, 2.6f); look = R(0f, 1.55f, 0f); fov = 46f; }
            else { float e = Ez(1.62f, GOES, s); eye = R(0.2f - 0.4f * e, 1.35f + 0.9f * e, 3.6f + 1.4f * e); look = R(0f, 1.25f - 0.35f * e, 0f); fov = 54f; }
        }

        // Two sticks on a wooden floor.
        private void Falls()
        {
            float dt = Mathf.Min(Time.deltaTime, 0.05f), floor = deck.position.y + UP + 0.03f, since = t - (tHit + LANDS + 0.6f);
            for (int i = 0; i < 2; i++)
            {
                _fall[i] += Vector3.down * (9.8f * dt);
                _drop[i] += _fall[i] * dt;
                if (_drop[i].y < floor)
                {
                    _drop[i] += Vector3.up * (floor - _drop[i].y);
                    if (_fall[i].y < -1.6f && _n == 23) { Go(clatter, _drop[i], 1f); mist.transform.position = _drop[i]; mist.Emit(1); _n = 24; }
                    _fall[i] = new Vector3(_fall[i].x * 0.6f, -_fall[i].y * 0.34f, _fall[i].z * 0.6f) + (i == 0 ? -_x : _x) * (Mathf.Abs(_fall[i].y) * 0.08f);
                    if (_fall[i].y < 0.35f) _fall[i] = Vector3.zero;
                }
                float up = Mathf.Clamp01((_drop[i].y - floor) / 0.4f);
                sticks[i].SetPositionAndRotation(_drop[i], Quaternion.LookRotation(Quaternion.AngleAxis((i == 0 ? -34f : 47f) + since * 90f * up, Vector3.up) * ahead) * Quaternion.Euler(62f * up * Mathf.Sin(since * 9f + i), 0f, 0f));
            }
        }

        // A minion's: one little cloud each, and one stroke.
        private void Little()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit;
            if (Cue(0, true)) Go(tan, home, 0.6f);
            for (int i = 0; i < 4 && i < count; i++)
            {
                heads[i].gameObject.SetActive(after < 0.4f);
                heads[i].SetPositionAndRotation(marks[i] + Vector3.up * 3.0f, Quaternion.Euler(0f, t * 90f, 0f));
                heads[i].localScale = Vector3.one * (0.5f * Pop(k) * Mathf.Clamp01(1f - after / 0.4f));
                bolts[i].gameObject.SetActive(after >= 0f && (after < 0.10f || after > 0.15f && after < 0.22f));
                bolts[i].SetPositionAndRotation(marks[i], Quaternion.LookRotation(home - marks[i])); bolts[i].localScale = new Vector3(0.6f, 0.7f, 0.6f);
            }
            if (Cue(1, after >= 0f)) { Go(don, _mid, 0.8f); for (int i = 0; i < count; i++) { sparks.transform.position = marks[i] + Vector3.up; sparks.Emit(8); } }
        }
    }
}
