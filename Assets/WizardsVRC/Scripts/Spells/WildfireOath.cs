using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Wildfire Oath: a fox, a shrine, three lanterns (Tools/blender/spells/wildfire_oath.py, Editor/Spells/WildfireOathBuilder.cs).
    ///   arrival   dusk, from behind the shrine's own bell: somebody comes trotting up the path, and a lantern lights each time a tail goes by
    ///   display   she sits, and bows twice; and up behind her come the tails, one, two, three
    ///   attack    she spins, and lets three rings go; they come over the camera like hoops, and then you're looking down the middle of them
    ///   result    they close, one inside the other, each with the sound of the bell; and it's sworn
    ///   exit      a breath for each lantern, and in the dark a handful of leaves
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class WildfireOath : UdonSharpBehaviour
    {
        public const int CARD = 109;
        public const float ARRIVES = 2.1f, ATTACKS = 2.2f, LANDS = 1.1f, GOES = 1.8f, QUICK = 1.1f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject wood;
        public Transform fox, shrine, ground, house, gate, bell;
        public Animator her;
        public Transform[] lamps, wicks, trees, crowns, papers, tails, rings;
        public Renderer dusk;
        public ParticleSystem[] tailFire, lampGlow;
        public ParticleSystem leaves, whirl, sworn, sparks, wisps;
        public AudioSource sound;
        public AudioClip lamp, chime, bark, ring, oath, puff, rustle;

        private Vector3 _x, _way, _heart;
        private Material _dark;
        private int _beat;
        private float _ringing, _far;

        private Vector3 Pt(float right, float up, float fore) { return home + _x * right + Vector3.up * up + ahead * fore; }
        private float Glide(float from, float to, float v) { v = Mathf.Clamp01((v - from) / (to - from)); return v * v * (3f - 2f * v); }
        private void Sing(AudioClip c, Vector3 p, float v, float pitch) { if (c == null) return; sound.transform.position = p; sound.pitch = pitch; sound.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _way = marks[0] - home; _way.y = 0f; _far = _way.magnitude; _way.Normalize();
            _heart = marks[0] + Vector3.up * (0.9f * girth);
            _beat = 0; _ringing = -9f; roll = 0f;
            if (_dark == null) _dark = dusk.material;
            dusk.transform.position = home;
            dusk.gameObject.SetActive(!small);
            shrine.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            shrine.gameObject.SetActive(!small);
            fox.localScale = Vector3.one * (small ? 0.5f : 1f);
            for (int i = 0; i < 3; i++) { rings[i].gameObject.SetActive(false); wicks[i].localScale = Vector3.zero; }
            wood.SetActive(true);
            her.speed = 0f;
        }

        public void Shut() { wood.SetActive(false); }

        public void Play()
        {
            if (small) { Kit(); return; }
            float leaving = Glide(tEnd - 0.4f, tEnd, t);
            _dark.SetColor("_Color", new Color(0.10f, 0.05f, 0.16f, 0.62f * Mathf.Min(Glide(0f, 0.6f, t), 1f - leaving) * (1f - 0.35f * Glide(tHit - 0.1f, tHit, t) * (1f - Glide(tHit + 0.6f, tHit + 1.1f, t)))));
            Grow(leaving);
            Breeze();
            if (t < tShow) Trot();
            else if (t < tHold) Bow(t - tShow);
            else if (t < tGo) her.Play("Sit", 0, ((t - tHold) / 2.4f) % 1f);
            else if (t < tHit) Whirl(t - tGo);
            else if (t < tHit + LANDS) Swear(t - tHit);
            else Snuff((t - tHit - LANDS) / GOES);
        }

        // The wood comes up the way a stage does: ground, gate, shrine, then the trees unfold.
        private void Grow(float leaving)
        {
            float g = Glide(0f, 0.35f, t) * (1f - leaving);
            ground.localScale = new Vector3(0.1f + 0.9f * g, 1f, 0.1f + 0.9f * g);
            Lift(gate, 2.9f, Glide(0.05f, 0.5f, t) * (1f - leaving));
            Lift(house, 2.6f, Glide(0f, 0.4f, t) * (1f - leaving));
            for (int i = 0; i < 3; i++)
            {
                Lift(lamps[i], 1.8f, Glide(0.15f + 0.08f * i, 0.55f + 0.08f * i, t) * (1f - leaving));
                Lift(trees[i], 1.2f, Glide(0.1f, 0.4f, t) * (1f - leaving));
                crowns[i].localScale = Vector3.one * Mathf.Max(0.01f, Glide(0.25f + 0.1f * i, 0.75f + 0.1f * i, t) * (1f + 0.02f * Mathf.Sin(t * 2.3f + i)) * (1f - leaving));
            }
        }

        private void Lift(Transform it, float deep, float k) { Vector3 p = it.localPosition; p.y = -deep * (1f - k); it.localPosition = p; }

        private void Breeze()
        {
            leaves.transform.position = home + Vector3.up * 2.4f;
            leaves.Play();
            for (int i = 0; i < papers.Length; i++) papers[i].localRotation = Quaternion.Euler(14f * Mathf.Sin(t * 2.6f + i * 0.9f) - 8f, 10f * Mathf.Sin(t * 1.9f + i), 0f);
            float swing = 16f * Mathf.Exp(-(t - _ringing) * 1.3f);
            bell.localRotation = Quaternion.Euler((2f + swing) * Mathf.Sin(t * 4.2f), 0f, 0f);
            for (int i = 0; i < 3; i++)
                if (wicks[i].localScale.x > 0.02f) wicks[i].localScale = Vector3.one * (1f + 0.03f * Mathf.Sin(t * 13f + i * 2f));
        }

        private void Wick(int i, bool lit)
        {
            wicks[i].localScale = lit ? Vector3.one : Vector3.zero;
            if (lit) { lampGlow[i].Play(); wisps.transform.position = wicks[i].position; wisps.Emit(8); }
            else lampGlow[i].Stop();
        }

        private void Trot()
        {
            float k = t / tShow, go = Mathf.Clamp01((k - 0.08f) / 0.70f), turn = Glide(0.76f, 0.98f, k);
            her.Play("Trot", 0, k * 0.999f);
            fox.SetPositionAndRotation(Pt(0f, 0.10f, 3.4f * (1f - go)), Quaternion.LookRotation(-ahead) * Quaternion.Euler(0f, 180f * turn, 0f));
            for (int i = 0; i < 3; i++) tailFire[i].Play();
            if (_beat == 0) { _beat = 1; Sing(rustle, home + Vector3.up * 2f, 0.7f, 1f); }
            for (int i = 0; i < 3; i++)
                if (_beat == 1 + i && k > 0.24f + 0.22f * i) { _beat++; Wick(i, true); Sing(lamp, wicks[i].position, 0.9f, 0.9f + 0.15f * i); }
            eye = Pt(0.42f - 0.2f * k, 1.46f + 0.1f * k, -1.18f); look = Pt(-0.05f, 0.85f - 0.1f * k, 1.6f - 1.3f * k); fov = 58f;
        }

        private void Bow(float s)
        {
            her.Play("Bow", 0, s / 5.001f);
            fox.SetPositionAndRotation(Pt(0f, 0.10f, 0f), Quaternion.LookRotation(ahead));
            if (_beat < 4) _beat = 4;
            if (_beat == 4 && s > 1.1f) { _beat = 5; _ringing = t; Sing(chime, bell.position, 0.8f, 1f); }
            if (_beat == 5 && s > 1.65f) { _beat = 6; _ringing = t; Sing(chime, bell.position, 0.9f, 1.12f); }
            for (int i = 0; i < 3; i++)
                if (_beat == 6 + i && s > 2.8f + 0.35f * i) { _beat++; int q = i == 0 ? 0 : i == 1 ? 2 : 1; wisps.transform.position = tails[q].position; wisps.Emit(18); Sing(lamp, tails[q].position, 1f, 0.7f + 0.1f * i); }
            if (_beat == 9 && s > 3.98f) { _beat = 10; Sing(bark, fox.position + Vector3.up * 1.2f, 1f, 1f); whirl.transform.position = home + Vector3.up * 0.3f; whirl.Emit(24); }
            if (s < 0.85f) { eye = Pt(0f, 0.62f + 0.1f * s, 3.35f); look = Pt(0f, 1.05f, 0f); fov = 44f; }                                                  // framed in the gate
            else if (s < 2.15f) { float k = (s - 0.85f) / 1.3f; eye = Pt(1.35f - 0.3f * k, 0.42f, 1.55f); look = Pt(0f, 0.62f, 0.45f); fov = 42f; }        // down there with her
            else if (s < 2.72f) { eye = Pt(0.5f, 1.45f, 1.55f); look = Pt(0f, 1.18f, 0.2f); fov = 38f; }
            else if (s < 3.9f) { float k = (s - 2.72f) / 1.18f; eye = Pt(-1.05f + 0.25f * k, 0.85f + 0.5f * k, -1.25f); look = Pt(0f, 1.55f, -0.25f); fov = 60f; }     // the tails, from behind, against the lanterns
            else { float k = Glide(3.9f, 5f, s); eye = Pt(-0.55f + 0.75f * k, 0.52f + 0.2f * k, 2.75f - 0.35f * k); look = Pt(0f, 1.30f, 0f); fov = 52f - 4f * k; roll = 5f * (1f - k); }
        }

        private void Whirl(float s)
        {
            float k = s / ATTACKS, gone = 0f;
            roll = 0f;
            her.Play("Whirl", 0, k * 0.999f);
            fox.SetPositionAndRotation(Pt(0f, 0.10f, 0f), Quaternion.LookRotation(_way));
            for (int i = 0; i < 3; i++)
            {
                float at = 0.34f + 0.16f * i;
                if (k < at) continue;
                if (_beat == 10 + i) { _beat++; rings[i].gameObject.SetActive(true); Sing(ring, fox.position + Vector3.up, 1f, 0.85f + 0.12f * i); }
                // Each stands up on its edge as it flies, big enough to jump through, and lies down round them.
                float f = Mathf.Clamp01((k - at) / (0.98f - at)), e = 1f - (1f - f) * (1f - f);
                Vector3 to = _heart + Vector3.up * ((i - 1) * 0.46f * girth);
                float lie = Glide(0.60f, 0.95f, f), wide = Mathf.Lerp(1.2f, 3.1f - 0.35f * i, Glide(0f, 0.5f, f)) * girth;
                rings[i].SetPositionAndRotation(Vector3.Lerp(home + Vector3.up * 1.0f, to, e) + Vector3.up * (0.7f * f * (1f - f)), Quaternion.LookRotation(_way) * Quaternion.Euler(90f * (1f - lie) + (i - 1) * 12f * lie, 0f, 0f) * Quaternion.Euler(0f, t * (360f + 90f * i), 0f));
                rings[i].localScale = new Vector3(wide, 1.6f, wide);
                gone = f;
            }
            if (k < 0.30f) { eye = Pt(0.62f, 0.55f, 3.1f); look = Pt(0f, 0.95f, 0f); fov = 46f; }
            else if (k < 0.70f)
            {
                // In the way of them: they go by all round the lens.
                float q = (k - 0.30f) / 0.40f;
                eye = home + _way * (3.6f + 0.5f * q) + Vector3.up * (1.25f + 0.15f * q); look = home + Vector3.up * 1.05f; fov = 62f; roll = 10f * q;
            }
            else
            {
                float q = (k - 0.70f) / 0.30f;
                eye = home + _way * Mathf.Max(2.35f + 0.3f * q, _far - (4.6f - 0.7f * q) * girth) + Vector3.up * (1.60f - 0.10f * q); look = _heart; fov = 50f; roll = -6f * (1f - q);
            }
        }

        private void Swear(float s)
        {
            her.Play("Whirl", 0, 0.999f);
            roll = 0f;
            for (int i = 0; i < 3; i++)
            {
                // Shut, shut, shut.
                float shut = Glide(0.13f * i, 0.13f * i + 0.10f, s), burnt = Glide(0.62f, 0.95f, s);
                Vector3 to = _heart + Vector3.up * ((i - 1) * 0.46f * girth);
                rings[i].SetPositionAndRotation(to, Quaternion.LookRotation(_way) * Quaternion.Euler((i - 1) * 12f, 0f, 0f) * Quaternion.Euler(0f, t * 500f, 0f));
                float w = Mathf.Lerp(3.1f - 0.35f * i, 1.35f, shut) * girth * (1f + 0.6f * burnt);
                rings[i].localScale = new Vector3(w, 1.6f * (1f - burnt) + 0.02f, w);
                if (_beat == 13 + i && s > 0.13f * i + 0.06f) { _beat++; sparks.transform.position = to; sparks.Emit(26); }
                if (burnt >= 1f && rings[i].gameObject.activeSelf) rings[i].gameObject.SetActive(false);
            }
            if (s < 0.05f && _beat == 13) { _ringing = t; Sing(oath, _heart, 1f, 1f); }
            if (_beat == 16 && s > 0.42f) { _beat = 17; sworn.transform.position = _heart; sworn.Emit(70); sparks.transform.position = _heart; sparks.Emit(50); }
            float kick = s > 0.42f ? 0.10f * Mathf.Exp(-(s - 0.42f) * 6f) * Mathf.Sin(s * 90f) : 0f;
            eye = home + _way * Mathf.Max(2.65f, _far - (3.9f - 0.7f * s) * girth) + _x * (1.1f * s) + Vector3.up * (1.5f + 0.5f * s + kick); look = _heart; fov = 50f;
        }

        private void Snuff(float k)
        {
            k = Mathf.Clamp01(k);
            her.Play("Snuff", 0, k * 0.999f);
            if (_beat < 17) _beat = 17;
            for (int i = 0; i < 3; i++)
            {
                rings[i].gameObject.SetActive(false);
                int l = i == 0 ? 1 : i == 1 ? 0 : 2;
                if (_beat == 17 + i && k > 0.17f + 0.20f * i) { _beat++; Wick(l, false); Sing(puff, wicks[l].position, 1f, 1f + 0.1f * i); }
            }
            if (_beat == 20 && k > 0.70f) { _beat = 21; whirl.transform.position = home + Vector3.up * 0.8f; whirl.Emit(60); Sing(rustle, home + Vector3.up, 1f, 1.3f); for (int i = 0; i < 3; i++) tailFire[i].Stop(); }
            eye = Pt(0.7f, 1.25f + 0.25f * k, 3.75f + 0.5f * k); look = Pt(0f, 1.0f, -0.3f); fov = 50f;
        }

        // A minion's: a cub, one ring.
        private void Kit()
        {
            float k = Mathf.Clamp01(t / tHit), f = Mathf.Clamp01((k - 0.3f) / 0.7f);
            fox.SetPositionAndRotation(home, Quaternion.LookRotation(_way));
            fox.localScale = Vector3.one * (0.5f * Glide(0f, 0.15f, t) * (1f - Glide(tHit + 0.2f, tEnd, t)));
            her.Play("Whirl", 0, Mathf.Lerp(0.18f, 0.9f, k));
            if (_beat == 0 && k > 0.3f) { _beat = 1; rings[0].gameObject.SetActive(true); Sing(ring, home, 0.7f, 1.3f); }
            if (_beat >= 1)
            {
                float after = Glide(tHit, tHit + 0.3f, t), w = Mathf.Lerp(0.7f, 1.5f, f) * girth * (1f - 0.3f * after);
                rings[0].SetPositionAndRotation(Vector3.Lerp(home + Vector3.up * 0.7f, _heart, f), Quaternion.Euler(0f, t * 500f, 0f));
                rings[0].localScale = new Vector3(w, 1.2f * (1f - after) + 0.01f, w);
            }
            if (_beat == 1 && t >= tHit) { _beat = 2; sworn.transform.position = _heart; sworn.Emit(26); sparks.transform.position = _heart; sparks.Emit(20); Sing(oath, _heart, 0.6f, 1.25f); }
        }
    }
}
