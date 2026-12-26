using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Cinder Rain: a volcano asleep on a tortoise (Tools/blender/spells/cinder_rain.py, Editor/Spells/CinderRainBuilder.cs).
    ///   arrival   a small smoking hill on a black beach; then it gets up, sand pouring off it
    ///   display   it looks one way and the other, yawns; from straight above, down into its crater, something gives; it looks up at itself
    ///   attack    it squats, it goes off, and the camera goes up with the cinders, over the top, and comes down among them
    ///   result    a pit of fire under every one of them, all at once
    ///   exit      a nod, a smoke ring, and it's a hill again; the sea has it
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class CinderRain : UdonSharpBehaviour
    {
        public const int CARD = 104;
        public const float ARRIVES = 2.0f, ATTACKS = 2.6f, LANDS = 1.2f, GOES = 1.6f, QUICK = 1.3f;
        private const int PAIR = 2;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject stage;
        public Transform beast, summit, face, islet, beach;
        public Animator body;
        public Transform[] rocks, palms, fronds, runs, bombs, pits;
        public ParticleSystem fumes, spout, spray, trail, sand, splash, blaze, puff;
        public AudioSource ear;
        public AudioClip wake, yawn, belch, erupt, falling, land;

        private Vector3 _r, _mid;
        private int _step;
        private float _quake, _drip;

        private Vector3 To(float x, float y, float z) { return home + _r * x + new Vector3(0f, y, 0f) + ahead * z; }
        private float S(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private void Noise(AudioClip c, Vector3 p, float v) { if (c == null) return; ear.transform.position = p; ear.pitch = small ? 1.5f : 1f; ear.PlayOneShot(c, small ? v * 0.6f : v); }

        public void Open()
        {
            _r = Vector3.Cross(Vector3.up, ahead);
            _mid = Vector3.zero;
            for (int i = 0; i < count; i++) _mid += marks[i] / count;
            _step = 0;
            _quake = 0f;
            _drip = 0f;
            roll = 0f;
            islet.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            islet.gameObject.SetActive(!small);
            beast.localScale = Vector3.one * (small ? 0.42f : 1f);
            beast.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            for (int i = 0; i < bombs.Length; i++) bombs[i].gameObject.SetActive(false);
            for (int i = 0; i < pits.Length; i++) pits[i].gameObject.SetActive(false);
            stage.SetActive(true);
            body.speed = 0f;
        }

        public void Shut() { stage.SetActive(false); }

        public void Play()
        {
            if (small) { Cough(); return; }
            float drown = S(tEnd - 0.7f, tEnd, t);
            // The islet spreads out of the floor like something spilt.
            float spread = S(0f, 0.5f, t) * (1f - drown);
            beach.localScale = new Vector3(0.05f + 0.95f * spread, 1f, 0.05f + 0.95f * spread);
            for (int i = 0; i < rocks.Length; i++) { Vector3 p = rocks[i].localPosition; p.y = -0.9f * (1f - S(0.2f + 0.05f * i, 0.55f + 0.05f * i, t)) - 1.2f * drown; rocks[i].localPosition = p; }
            for (int i = 0; i < palms.Length; i++)
            {
                palms[i].localScale = Vector3.one * (0.02f + 0.98f * S(0.25f, 0.8f, t) * (1f - drown));
                fronds[i].localRotation = Quaternion.Euler(5f * Mathf.Sin(t * 2.1f + i), 8f * Mathf.Sin(t * 1.4f + i * 2f), 6f * Mathf.Sin(t * 2.6f));
            }
            for (int i = 0; i < runs.Length; i++) { float g = S(3.4f + 0.2f * i, 4.6f + 0.2f * i, t - tShow + 0.6f); runs[i].localScale = new Vector3(0.6f + 0.4f * g, 1f, 0.05f + 0.95f * g); }
            fumes.transform.position = summit.position;
            fumes.Play();
            if (t < tShow) Rise();
            else if (t < tHold) Grumble(t - tShow);
            else if (t < tGo) body.Play("Simmer", 0, ((t - tHold) / 2.6f) % 1f);
            else if (t < tHit) Erupt(t - tGo);
            else Settle(t - tHit);
            if (_quake > 0f)
            {
                _quake = Mathf.Max(0f, _quake - Time.deltaTime * 0.35f);
                float q = _quake * 0.5f;
                eye += new Vector3(Mathf.Sin(t * 61f), Mathf.Sin(t * 73f + 2f), Mathf.Sin(t * 57f + 4f)) * q * q;
            }
        }

        private void Rise()
        {
            float k = t / tShow;
            body.Play("Wake", 0, k * 0.999f);
            beast.position = home + Vector3.up * (0.09f - 1.15f * (1f - S(0f, 0.16f, k)) - 0.30f * (1f - S(0.36f, 0.62f, k)));
            if (_step == 0) { _step = 1; Noise(wake, home, 1f); }
            if (_step == 1 && k > 0.38f) { _step = 2; sand.transform.position = home + Vector3.up * 0.75f; sand.Play(); _quake = 0.5f; }
            if (_step == 2 && k > 0.85f) { _step = 3; sand.Stop(); }
            // From the waterline, tipping up as it stands.
            float a = Mathf.Lerp(38f, 8f, S(0f, 1f, k)) * Mathf.Deg2Rad;
            eye = To(Mathf.Sin(a) * 4.7f, 0.42f + 0.25f * k, Mathf.Cos(a) * 4.7f); look = To(0f, Mathf.Lerp(0.75f, 1.25f, S(0.35f, 0.7f, k)), 0f); fov = 52f;
        }

        private void Grumble(float s)
        {
            beast.position = home + Vector3.up * 0.09f;
            body.Play("Grumble", 0, s / 5.001f);
            if (_step == 3 && s > 1.95f) { _step = 4; Noise(yawn, face.position, 1f); }
            if (_step == 4 && s > 2.95f) { _step = 5; Noise(belch, summit.position, 0.9f); spray.transform.position = summit.position; spray.Emit(26); _quake = 0.5f; }
            if (_step == 5 && s > 4.12f) { _step = 6; Noise(belch, summit.position, 1f); spray.transform.position = summit.position; spray.Emit(48); _quake = 0.7f; spout.Play(); }
            if (s < 1.75f)
            {
                // The camera has got too close to its face; it looks into it, first with one eye.
                eye = face.position + (ahead * 1.75f + _r * (0.75f - 0.55f * s) + Vector3.up * 0.12f); look = face.position + Vector3.down * 0.08f; fov = 40f;
            }
            else if (s < 2.85f) { eye = To(1.85f, 0.62f, 3.55f - 0.2f * s); look = face.position + Vector3.down * 0.05f; fov = 40f; }
            else if (s < 3.75f)
            {
                // Straight down its throat, so to say: turning over the crater.
                float a = (s - 2.85f) * 55f; Vector3 rim = summit.position;
                eye = rim + new Vector3(0f, 2.15f - 0.5f * (s - 2.85f), 0f) + Quaternion.Euler(0f, a, 0f) * ahead * 0.35f; look = rim; fov = 52f;
            }
            else { float k = (s - 3.75f) / 1.25f; eye = To(-1.55f + 0.5f * k, 0.30f, 3.7f - 0.4f * k); look = To(0f, 1.45f + 0.25f * k, -0.2f); fov = 58f; }
        }

        private Vector3 Way(int i, float k)
        {
            Vector3 a = summit.position, b = marks[(i / PAIR) % count] + Quaternion.Euler(0f, i * 137f, 0f) * Vector3.forward * (i % PAIR == 0 ? 0.12f : 0.75f);
            float high = 6.2f + 0.7f * (i % 3);
            return Vector3.Lerp(a, b, k) + Vector3.up * (4f * high * k * (1f - k));
        }

        private void Erupt(float s)
        {
            float k = s / ATTACKS, go = 0.30f * ATTACKS, f = Mathf.Clamp01((s - go) / (ATTACKS - go));
            beast.position = home + Vector3.up * 0.09f;
            body.Play("Erupt", 0, k * 0.999f);
            if (_step < 7) { _step = 7; spout.Stop(); }
            if (_step == 7 && s > go) { _step = 8; Noise(erupt, summit.position, 1f); spray.transform.position = summit.position; spray.Emit(130); spout.Play(); puff.transform.position = summit.position; puff.Emit(24); _quake = 1.3f; }
            if (_step == 8 && s > go + 1.0f) { _step = 9; Noise(falling, _mid + Vector3.up * 3f, 1f); spout.Stop(); }
            int n = Mathf.Min(bombs.Length, count * PAIR);
            Vector3 swarm = Vector3.zero;
            for (int i = 0; i < n; i++)
            {
                if (s < go) break;
                if (!bombs[i].gameObject.activeSelf) bombs[i].gameObject.SetActive(true);
                // (They go up in a bunch, and spread as they come down.)
                float late = Mathf.Clamp01(f * (1f + 0.05f * (i % 3)));
                Vector3 p = Way(i, late);
                bombs[i].SetPositionAndRotation(p, Quaternion.Euler(s * (300f + 40f * i), s * 220f + i * 50f, 0f));
                trail.transform.position = p;
                trail.Emit(2);
                swarm += p / n;
            }
            if (s < go) { eye = To(2.6f, 0.55f, 3.6f); look = To(0f, 1.35f, -0.1f); fov = 54f - 8f * k; }
            else if (f < 0.42f)
            {
                // Up with them, looking back down at it: the mountain, the islet, the ring, smaller and smaller.
                float u = f / 0.42f;
                eye = swarm + Vector3.up * (1.8f + 1.6f * u) - ahead * 0.6f; look = Vector3.Lerp(summit.position, home + ahead * 2.5f, u); fov = 62f; roll = 18f * u;
            }
            else
            {
                float u = (f - 0.42f) / 0.58f;
                roll = 0f;
                eye = swarm - ahead * (2.9f - 0.6f * u) + Vector3.up * (1.5f - 0.2f * u); look = Vector3.Lerp(swarm, _mid, 0.55f + 0.45f * u); fov = 60f;
            }
        }

        private void Settle(float s)
        {
            if (_step < 10)
            {
                _step = 10;
                _quake = 1.2f;
                Noise(land, _mid, 1f);
                for (int i = 0; i < bombs.Length; i++) bombs[i].gameObject.SetActive(false);
                for (int i = 0; i < count && i < pits.Length; i++)
                {
                    pits[i].SetPositionAndRotation(marks[i] + Vector3.up * 0.02f, Quaternion.Euler(0f, i * 77f, 0f));
                    pits[i].gameObject.SetActive(true);
                    splash.transform.position = marks[i] + Vector3.up * 0.3f; splash.Emit(34);
                    blaze.transform.position = marks[i] + Vector3.up * 0.3f; blaze.Emit(16);
                }
            }
            for (int i = 0; i < count && i < pits.Length; i++)
            {
                float g = 1f - Mathf.Exp(-s * 14f), shut = 1f - S(LANDS + 0.2f, LANDS + 0.9f, s);
                pits[i].localScale = Vector3.one * Mathf.Max(0.01f, g * shut * 1.05f);
                _drip += Time.deltaTime * 14f * shut;
                if (_drip >= 1f) { _drip -= 1f; blaze.transform.position = marks[i] + Vector3.up * 0.15f; blaze.Emit(1); }
            }
            if (s < LANDS)
            {
                body.Play("Erupt", 0, 0.999f);
                // The whole side of them, from high in the middle of the ring, easing back.
                float wide = 3.2f + 0.9f * count;
                eye = _mid - ahead * (wide + 0.5f * s) + Vector3.up * (2.0f + 0.55f * count + 0.3f * s); look = _mid + Vector3.up * 0.7f; fov = 60f;
                return;
            }
            float d = Mathf.Clamp01((s - LANDS) / GOES);
            body.Play("Doze", 0, d * 0.999f);
            beast.position = home + Vector3.up * (0.09f - 0.30f * S(0.36f, 0.66f, d) - 2.6f * S(0.74f, 1f, d));
            if (_step == 10 && d > 0.62f) { _step = 11; puff.transform.position = summit.position; puff.Emit(18); }
            if (d > 0.7f) fumes.Stop();
            eye = To(-2.35f + 0.5f * d, 1.0f + 0.9f * d, 4.1f + 0.5f * d); look = To(0f, 1.0f - 0.35f * d, -0.2f); fov = 50f;
        }

        // A minion's: a hill the size of a footstool coughs up two or three.
        private void Cough()
        {
            body.Play("Erupt", 0, Mathf.Clamp01(0.12f + 0.55f * t));
            beast.localScale = Vector3.one * (0.42f * Mathf.Min(1f, t * 6f) * (1f - S(tHit + 0.2f, tEnd, t)));
            int n = Mathf.Min(bombs.Length, Mathf.Max(count, 2));
            for (int i = 0; i < n; i++)
            {
                float f = Mathf.Clamp01((t - 0.3f) / (tHit - 0.3f));
                bool up = f > 0f && t < tHit;
                if (bombs[i].gameObject.activeSelf != up) bombs[i].gameObject.SetActive(up);
                if (!up) continue;
                Vector3 p = Vector3.Lerp(home + Vector3.up * 1f, marks[i % count] + Vector3.up * 0.4f, f) + Vector3.up * (8f * f * (1f - f));
                bombs[i].SetPositionAndRotation(p, Quaternion.Euler(t * 500f, i * 90f, 0f));
                trail.transform.position = p; trail.Emit(1);
            }
            if (_step == 0 && t > 0.3f) { _step = 1; Noise(belch, home, 1f); spray.transform.position = home + Vector3.up; spray.Emit(20); }
            if (_step == 1 && t >= tHit) { _step = 2; Noise(land, marks[0], 1f); for (int i = 0; i < count; i++) { splash.transform.position = marks[i] + Vector3.up * 0.4f; splash.Emit(16); blaze.transform.position = splash.transform.position; blaze.Emit(8); } }
        }
    }
}
