using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Gale Mark: flamenco, by a flamingo (Tools/blender/spells/gale_mark.py, Editor/Spells/GaleMarkBuilder.cs).
    ///   arrival   the courtyard opens, like a fan; the wind drops, and somebody's left standing in it on one leg, asleep. A guitar wakes her
    ///   display   heels; an arm at a time; round and round till her dress stands out flat; more heels; olé
    ///   attack    a sweep of one fan, a sweep of the other: a whirlwind out of each, going round by either side; and up goes a heel
    ///   result    down it comes. There's a mark under them, and that's where the two winds meet
    ///   exit      she thanks them; yawns; tucks her head under her wing; and the courtyard shuts
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class GaleMark : UdonSharpBehaviour
    {
        public const int CARD = 132;
        public const float ARRIVES = 3.0f, ATTACKS = 2.4f, LANDS = 1.5f, GOES = 3.2f, QUICK = 0.7f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform patio, arch, chair, lemons, dancer, footR, mark;
        public Transform[] slabs, lanterns, winds;
        public Animator she;
        public Renderer evening;
        public ParticleSystem petals, dust, sparks, motes, blow;
        public AudioSource fx, guitar;
        public AudioClip strum, dance, heel, snap, ole, gust, twister, breeze, yawn, click;

        private float[] _heels = new float[] { 0.30f, 0.50f, 0.70f, 1.10f, 1.30f, 1.50f, 3.30f, 3.39f, 3.49f, 3.58f, 3.67f, 3.76f, 3.86f, 3.95f, 4.04f, 4.13f };
        private Vector3 _x, _to, _side;
        private float _far;
        private int _n, _heel;
        private Material _sky;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Hop(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 11f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _far = _to.magnitude; _to /= _far;
            _side = Vector3.Cross(Vector3.up, _to);
            if (_sky == null) _sky = evening.material;
            _n = 0; _heel = 0; roll = 0f;
            patio.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); patio.gameObject.SetActive(!small);
            dancer.SetPositionAndRotation(home + Vector3.up * 0.071f, Quaternion.LookRotation(ahead)); dancer.gameObject.SetActive(false);
            evening.gameObject.SetActive(!small); evening.transform.position = home;
            mark.gameObject.SetActive(false);
            for (int i = 0; i < 3; i++) winds[i].gameObject.SetActive(false);
            she.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        // One of the winds: where its foot is, how big, how solid (it's drawn thinner as it goes), which way round.
        private void Wind(int i, Vector3 foot, float wide, float tall, float way)
        {
            bool on = wide > 0.02f;
            winds[i].gameObject.SetActive(on);
            if (!on) return;
            winds[i].SetPositionAndRotation(foot + Vector3.up * 0.04f, Quaternion.Euler(5f * Mathf.Sin(t * 5f + i), way * 620f * t, 5f * Mathf.Cos(t * 4.3f + i)));
            winds[i].localScale = new Vector3(wide * way, tall, wide);
        }

        public void Play()
        {
            if (small) { Puff(); return; }
            Court();
            if (t < tShow) Arrives();
            else if (t < tHold) Dances(t - tShow);
            else if (t < tGo) { she.Play("Wait", 0, ((t - tHold) / 2.4f) % 1f); }
            else if (t < tHit) Throws(t - tGo);
            else if (t < tHit + LANDS) Meets(t - tHit);
            else Rests(t - tHit - LANDS);
        }

        private void Court()
        {
            float shut = Ez(tEnd - 0.75f, tEnd - 0.12f, t), open = Ez(0.08f, 0.95f, t) * (1f - shut), gone = Ez(tEnd - 0.14f, tEnd, t);
            patio.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.12f, t) * (1f - gone));
            for (int i = 0; i < 12; i++) { slabs[i].localRotation = Quaternion.Euler(0f, -30f * i * (1f - open), 0f); slabs[i].localPosition = Vector3.up * (open < 0.999f ? 0.004f * i * (1f - open) - 0.03f * (1f - open) : 0f); }
            float away = 1f - Ez(tEnd - 1.0f, tEnd - 0.7f, t);
            arch.localScale = new Vector3(1f, Mathf.Max(0.001f, Hop((t - 0.75f) / 0.6f) * away), 1f);
            chair.localScale = Vector3.one * Mathf.Max(0.001f, Hop((t - 0.70f) / 0.45f) * away);
            lemons.localScale = Vector3.one * Mathf.Max(0.001f, Hop((t - 0.82f) / 0.45f) * away);
            for (int i = 0; i < 3; i++) lanterns[i].localRotation = Quaternion.Euler(7f * Mathf.Sin(t * 1.7f + i), 0f, 9f * Mathf.Sin(t * 2.1f + i * 2f) * (1f + 2f * Ez(tShow + 1.8f, tShow + 2.4f, t) * (1f - Ez(tShow + 2.8f, tShow + 3.6f, t))));
            _sky.SetColor("_Color", new Color(0.16f, 0.06f, 0.26f, 0.44f * Ez(0.2f, 1.1f, t) * (1f - Ez(tEnd - 0.5f, tEnd - 0.05f, t))));
        }

        private void Arrives()
        {
            if (Cue(0, true)) { Go(gust, home, 1f); guitar.transform.position = R(-1.5f, 0.9f, -0.5f); }
            float spin = Ez(0f, 0.25f, t) * (1f - Ez(0.75f, 1.15f, t));
            Wind(0, home, 1.35f * spin, 1.15f * (0.4f + 0.6f * spin), 1f);
            if (t < 1f) { petals.transform.position = R(0f, 0.6f, 0f); if (Mathf.Repeat(t * 30f, 1f) < 0.5f) petals.Emit(1); }
            if (Cue(1, t > 0.32f)) dancer.gameObject.SetActive(true);
            if (Cue(2, t > 0.95f)) { Go(click, R(0f, 2.6f, -1.5f), 1f); motes.transform.position = R(0f, 1.6f, -0.4f); motes.Play(); }
            if (Cue(3, t > 1.30f)) guitar.PlayOneShot(strum, 1f);
            she.Play("Wake", 0, Mathf.Clamp01((t - 0.2f) / 2.8f) * 0.999f);
            if (Cue(4, t > 2.29f)) Go(snap, dancer.position + Vector3.up * 1.5f, 1f);
            if (Cue(5, t > 2.54f)) Go(snap, dancer.position + Vector3.up * 1.5f, 1f);
            if (t < 1.08f) { float e = Ez(0f, 1.08f, t); eye = R(0.9f - 0.6f * e, 4.1f - 0.5f * e, 3.9f - 0.2f * e); look = R(0f, 0.25f + 0.35f * e, 0f); fov = 60f; }
            else if (t < 2.18f) { float e = Ez(1.08f, 2.18f, t); eye = R(-0.75f + 0.2f * e, 1.15f, 3.2f - 0.2f * e); look = R(-0.05f, 1.15f + 0.25f * e, 0f); fov = 50f; }
            else { eye = R(0.25f, 1.35f, 3.35f); look = R(0f, 1.45f, 0f); fov = 54f; }
        }

        private void Dances(float s)
        {
            if (_n < 6) _n = 6;
            if (Cue(6, true)) guitar.PlayOneShot(dance, 1f);
            while (_heel < _heels.Length && s >= _heels[_heel])
            {
                Vector3 p = R(_heel % 2 == 0 ? 0.08f : -0.08f, 0.1f, 0f);
                Go(heel, p, _heel < 6 ? 1f : 0.55f + 0.04f * (_heel - 6)); dust.transform.position = p; dust.Emit(_heel < 6 ? 4 : 2); _heel++;
            }
            she.Play("Dance", 0, s / 5.001f);
            if (Cue(7, s > 1.85f)) Go(gust, home + Vector3.up, 1f);
            float turning = Ez(1.8f, 2.2f, s) * (1f - Ez(2.7f, 3.2f, s));
            if (turning > 0.1f) { float a = t * 14f; petals.transform.position = R(Mathf.Sin(a) * 1.1f, 0.7f, Mathf.Cos(a) * 1.1f); petals.Emit(1); }
            if (Cue(8, s > 4.42f)) { Go(ole, dancer.position + Vector3.up * 1.9f, 1f); petals.transform.position = R(0f, 2.6f, 0f); petals.Emit(24); }
            if (s < 0.95f) { float e = Ez(0f, 0.95f, s); eye = R(0.55f - 0.25f * e, 0.32f + 0.1f * e, 2.0f + 0.15f * e); look = R(0f, 0.40f + 0.25f * e, 0f); fov = 52f; }
            else if (s < 1.78f) { float e = Ez(0.95f, 1.78f, s); eye = R(-0.55f - 0.2f * e, 1.45f, 3.0f); look = R(0f, 1.5f, 0f); fov = 52f; }
            else if (s < 3.18f) { float e = Ez(1.78f, 3.18f, s); eye = R(0.9f - 0.8f * e, 3.75f - 0.4f * e, 2.6f + 0.5f * e); look = R(0f, 0.95f, 0f); fov = 54f; }
            else if (s < 4.32f) { float e = Ez(3.18f, 4.32f, s); eye = R(0.4f - 0.25f * e, 0.30f + 0.85f * e, 2.0f + 0.9f * e); look = R(0f, 0.35f + 1.05f * e, 0f); fov = 52f; }
            else { eye = R(0.30f, 1.15f, 3.35f); look = R(0f, 1.55f, 0f); fov = 54f; }
        }

        private void Throws(float s)
        {
            if (_n < 9) _n = 9;
            she.Play("Throw", 0, s / ATTACKS * 0.999f);
            dancer.rotation = Quaternion.LookRotation(Vector3.Slerp(ahead, _to, Ez(0f, 0.5f, s)));
            if (Cue(9, s > 0.62f)) { Go(gust, home + _side, 1f); Go(snap, home + Vector3.up, 0.8f); }
            if (Cue(10, s > 1.24f)) Go(gust, home - _side, 1f);
            Throw(0, Mathf.Clamp01((s - 0.70f) / (ATTACKS - 0.70f)), 1f, s > 0.70f);
            Throw(1, Mathf.Clamp01((s - 1.32f) / (ATTACKS - 1.32f)), -1f, s > 1.32f);
            float m = Ez(1.4f, 2.1f, s);
            mark.gameObject.SetActive(m > 0f);
            mark.SetPositionAndRotation(marks[0] + Vector3.up * 0.05f, Quaternion.Euler(0f, t * 70f, 0f)); mark.localScale = new Vector3(1f, 1f, 1f) * (m * (0.75f + 0.35f * girth));
            if (s < 0.98f) { float e = Ez(0f, 0.98f, s); eye = home + _to * (3.2f + 0.2f * e) + _side * (1.1f - 0.5f * e) + Vector3.up * 1.15f; look = home + Vector3.up * 1.25f; fov = 56f; }
            else if (s < 1.52f) { eye = home + _to * 3.3f - _side * 0.9f + Vector3.up * 1.15f; look = home + Vector3.up * 1.25f; fov = 56f; }
            else if (s < 2.10f) { float e = Ez(1.52f, 2.10f, s); eye = home + _to * (0.9f + 0.6f * e) + Vector3.up * (2.9f - 0.3f * e); look = marks[0] + Vector3.up * (0.9f * girth); fov = 66f; }
            else { eye = dancer.position + dancer.right * 0.75f + dancer.forward * 1.55f + Vector3.up * 0.22f; look = dancer.position + Vector3.up * 0.32f; fov = 44f; }
        }

        private void Throw(int i, float u, float way, bool on)
        {
            if (!on) { Wind(i, home, 0f, 0f, 1f); return; }
            Vector3 a = home + _side * (0.8f * way) + _to * 0.6f, p = Vector3.Lerp(a, marks[0], u * (0.55f + 0.45f * u)) + _side * (way * 2.0f * Mathf.Sin(u * Mathf.PI));
            float big = Mathf.Lerp(0.35f, 0.95f, Ez(0f, 0.5f, u)) * (0.75f + 0.25f * girth);
            Wind(i, p, big, big * (0.9f + 0.1f * Mathf.Sin(t * 8f)), way);
            if (Mathf.Repeat(t * 20f + i, 2f) < 1f) { dust.transform.position = p + Vector3.up * 0.1f; dust.Emit(1); petals.transform.position = p + Vector3.up; petals.Emit(1); }
        }

        private void Meets(float s)
        {
            she.Play("Hold", 0, Mathf.Min(0.999f, s / LANDS));
            if (Cue(11, true))
            {
                Go(heel, dancer.position, 1f); Go(twister, marks[0] + Vector3.up, 1f); guitar.PlayOneShot(strum, 0.8f);
                blow.transform.position = marks[0] + Vector3.up * 0.4f; blow.Emit(20); sparks.transform.position = marks[0] + Vector3.up * (1.1f * girth); sparks.Emit(34);
            }
            float up = Ez(0f, 0.16f, s), thin = 1f - Ez(0.75f, 1.35f, s), g = 0.8f + 0.45f * girth;
            Wind(0, marks[0], (0.95f + 1.25f * up) * g * thin, (1f + 0.55f * up) * g * (0.5f + 0.5f * thin), 1f);
            Wind(1, marks[0], (0.95f + 0.65f * up) * g * thin, (1f + 0.35f * up) * g * (0.5f + 0.5f * thin), -1f);
            float flash = 1f + 0.45f * Mathf.Exp(-6f * s);
            mark.gameObject.SetActive(true); mark.rotation = Quaternion.Euler(0f, t * 70f + 400f * s * s, 0f); mark.localScale = Vector3.one * ((0.75f + 0.35f * girth) * flash * (1f - Ez(1.15f, LANDS, s)));
            if (thin > 0.2f)
            {
                float a = t * 17f, r = 0.7f * g; petals.transform.position = marks[0] + new Vector3(Mathf.Sin(a) * r, 0.4f + Mathf.Repeat(t * 3f, 2f) * girth, Mathf.Cos(a) * r); petals.Emit(1);
                if (Mathf.Repeat(t * 12f, 1f) < 0.4f) { sparks.transform.position = petals.transform.position; sparks.Emit(1); }
            }
            float jolt = 0.10f * Mathf.Exp(-6f * s) * Mathf.Sin(s * 70f), e = Ez(0f, LANDS, s);
            roll = jolt * 16f;
            eye = home + _to * Mathf.Max(1.2f, _far - (3.6f + 0.2f * e) * girth - 0.7f) - _side * (1.2f - 0.5f * e) + Vector3.up * (0.9f * girth + jolt); look = marks[0] + Vector3.up * (1.2f * girth); fov = 62f;
        }

        private void Rests(float s)
        {
            roll = 0f;
            mark.gameObject.SetActive(false); Wind(1, home, 0f, 0f, 1f);
            dancer.rotation = Quaternion.LookRotation(Vector3.Slerp(_to, ahead, Ez(0f, 0.3f, s)));
            she.Play("Rest", 0, Mathf.Min(0.999f, s / 2.5f));
            if (Cue(12, s > 0.45f)) Go(breeze, home, 1f);
            if (Cue(13, s > 1.08f)) Go(yawn, dancer.position + Vector3.up * 1.9f, 1f);
            if (Cue(14, s > 2.15f)) { Go(click, R(0f, 2.6f, -1.5f), 1f); motes.Stop(); }
            float spin = Ez(GOES - 0.85f, GOES - 0.55f, s) * (1f - Ez(GOES - 0.35f, GOES - 0.02f, s));
            Wind(0, home, 1.35f * spin, 1.15f * (0.4f + 0.6f * spin), 1f);
            if (Cue(15, s > GOES - 0.85f)) Go(gust, home, 0.8f);
            if (Cue(16, s > GOES - 0.5f)) { dancer.gameObject.SetActive(false); petals.transform.position = R(0f, 1f, 0f); petals.Emit(16); }
            if (s < 1.0f) { float e = Ez(0f, 1f, s); eye = R(-0.35f + 0.2f * e, 1.35f - 0.2f * e, 3.4f); look = R(0f, 1.35f - 0.15f * e, 0f); fov = 54f; }
            else if (s < 2.2f) { float e = Ez(1f, 2.2f, s); eye = R(0.65f - 0.2f * e, 1.35f, 2.75f + 0.2f * e); look = R(0f, 1.35f - 0.1f * e, 0f); fov = 48f; }
            else { float e = Ez(2.2f, GOES, s); eye = R(0.3f, 3.3f + 0.8f * e, 4.0f); look = R(0f, 0.5f, 0f); fov = 58f; }
        }

        // A minion's: one small wind, straight there.
        private void Puff()
        {
            float k = Mathf.Clamp01(t / tHit), after = Mathf.Max(0f, t - tHit), thin = 1f - Mathf.Clamp01(after / 0.45f);
            if (Cue(0, true)) Go(gust, home, 0.7f);
            Wind(0, Vector3.Lerp(home, marks[0], k * k), Mathf.Lerp(0.2f, 0.6f, k) * thin, Mathf.Lerp(0.3f, 0.65f, k), 1f);
            mark.gameObject.SetActive(after > 0f && thin > 0.02f); mark.position = marks[0] + Vector3.up * 0.05f; mark.localScale = Vector3.one * (0.6f * thin);
            if (Cue(1, t >= tHit)) { Go(heel, marks[0], 1f); sparks.transform.position = marks[0] + Vector3.up; sparks.Emit(10); petals.transform.position = marks[0] + Vector3.up; petals.Emit(8); }
        }
    }
}
