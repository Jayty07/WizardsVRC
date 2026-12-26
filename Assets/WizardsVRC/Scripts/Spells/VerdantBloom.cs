using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Verdant Bloom: a harvest mouse, and it's early (Tools/blender/spells/verdant_bloom.py, Editor/Spells/VerdantBloomBuilder.cs).
    ///   arrival   a flower bed comes up in the dark, everything in it shut; the middle tulip's snoring. A drop of dew lands on it, and that's that
    ///   display   she stretches; yawns; rubs her eyes; sees who's poorly; and has hold of the dandelion she keeps for it
    ///   attack    in, and in, and in; and puff: we go along with the seeds
    ///   result    every one of them's a flower as soon as it's down, and a bit of light goes up from it
    ///   exit      she waves; yawns; and her petals shut one after another
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class VerdantBloom : UdonSharpBehaviour
    {
        public const int CARD = 137;
        public const float ARRIVES = 3.2f, ATTACKS = 2.6f, LANDS = 2.0f, GOES = 3.5f, QUICK = 0.8f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform bed, earth, cup, dand, neck, clock, lady, can, mouse, posy;
        public Transform[] stems, petals, tulips, daisies, grass, seeds, buds;
        public Animator she;
        public Renderer morning;
        public ParticleSystem zzz, dew, wet, fluff, motes, hearts, glow;
        public AudioSource fx, air;
        public AudioClip dawn, snore, drip, open, yawn, oh, inward, puff, land, shut;

        private const int SEEDS = 12;
        private Vector3 _x, _to, _side, _from;
        private Vector3 _ladyAt;
        private bool _known;
        private Material _light;
        private int _n;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Spring(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-4.5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _to = _to.magnitude > 0.5f ? _to.normalized : -ahead;
            _side = Vector3.Cross(Vector3.up, _to);
            if (!_known) { _known = true; _ladyAt = lady.localPosition; }
            if (_light == null) _light = morning.material;
            _n = 0; roll = 0f;
            bed.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); bed.gameObject.SetActive(!small);
            mouse.gameObject.SetActive(!small); posy.gameObject.SetActive(false);
            morning.gameObject.SetActive(!small); morning.transform.position = home;
            for (int i = 0; i < SEEDS; i++) seeds[i].gameObject.SetActive(false);
            she.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        // How far each petal's open (0-1), and how much the whole flower's rocking.
        private void Tulip(float wide, float rock, float breath)
        {
            float w = t * 1.3f;
            stems[0].localRotation = Quaternion.Euler(1.5f * Mathf.Sin(w), 0f, 2f * Mathf.Sin(w * 0.8f) + 2f * rock * Mathf.Sin(t * 30f));
            stems[1].localRotation = Quaternion.Euler(1.5f * Mathf.Sin(w - 0.6f), 0f, 2f * Mathf.Sin(w * 0.8f - 0.6f) + 4f * rock * Mathf.Sin(t * 30f - 1f));
            stems[2].localRotation = Quaternion.Euler(1.5f * Mathf.Sin(w - 1.2f), 0f, 2f * Mathf.Sin(w * 0.8f - 1.2f) + 5f * rock * Mathf.Sin(t * 30f - 2f));
            for (int i = 0; i < 6; i++)
            {
                float k = Mathf.Clamp01(wide * 1.6f - 0.12f * i), h = k <= 0f ? 0f : k >= 1f ? 1f : 1f - Mathf.Exp(-4f * k) * Mathf.Cos(k * 7f) * (1f - k), a = i * 1.0472f, deg = (i % 2 == 0 ? 62f : 44f) * h + 2f * Mathf.Sin(t * 1.9f + i);
                petals[i].localRotation = Quaternion.Euler(deg * Mathf.Cos(a), 0f, -deg * Mathf.Sin(a));
                petals[i].localScale = Vector3.one * (1f + 0.035f * breath * Mathf.Sin(t * 2.3f));
            }
            mouse.SetPositionAndRotation(cup.position + cup.up * 0.09f, cup.rotation);
        }

        private void Garden()
        {
            float off = Ez(tEnd - 0.55f, tEnd - 0.04f, t), g = Ez(0f, 0.35f, t) * (1f - off);
            bed.localScale = Vector3.one * Mathf.Max(0.01f, g);
            stems[0].localScale = new Vector3(1f, Mathf.Max(0.01f, Spring((t - 0.10f) / 0.9f)), 1f);
            mouse.localScale = Vector3.one * Mathf.Max(0.01f, g);
            for (int i = 0; i < tulips.Length; i++) { tulips[i].localScale = new Vector3(1f, 1f, 1f) * Mathf.Max(0.01f, Spring((t - 0.15f - 0.07f * i) / 0.8f)); tulips[i].localRotation = Quaternion.Euler(2.5f * Mathf.Sin(t * 1.2f + i), 0f, 3f * Mathf.Sin(t * 0.9f + i * 1.7f)); }
            for (int i = 0; i < daisies.Length; i++) { daisies[i].localScale = Vector3.one * Mathf.Max(0.01f, Spring((t - 0.45f - 0.09f * i) / 0.6f)); daisies[i].localRotation = Quaternion.Euler(4f * Mathf.Sin(t * 1.7f + i), 0f, 5f * Mathf.Sin(t * 1.4f + i * 2f)); }
            for (int i = 0; i < grass.Length; i++) { grass[i].localScale = Vector3.one * Mathf.Max(0.01f, Spring((t - 0.3f - 0.05f * i) / 0.6f)); grass[i].localRotation = Quaternion.Euler(3f * Mathf.Sin(t * 1.5f + i * 1.3f), 0f, 4f * Mathf.Sin(t * 1.1f + i)); }
            dand.localScale = Vector3.one * Mathf.Max(0.01f, Spring((t - 0.55f) / 0.7f));
            can.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0.2f, 0.6f, t));
            // A ladybird's going about her business.
            lady.localPosition = _ladyAt + new Vector3(0.055f * (t - 2f), 0f, 0.03f * Mathf.Sin(t * 1.3f)); lady.localRotation = Quaternion.Euler(0f, 74f + 12f * Mathf.Sin(t * 1.3f), 2f * Mathf.Sin(t * 19f));
            // Night; and then a good deal of pink; and night again.
            float day = Ez(1.4f, 3.2f, t) * (1f - Ez(tHit + LANDS + 1.4f, tEnd - 0.5f, t));
            _light.SetColor("_Color", new Color(Mathf.Lerp(0.05f, 1f, day), Mathf.Lerp(0.08f, 0.80f, day), Mathf.Lerp(0.24f, 0.58f, day), Mathf.Lerp(0.55f, 0.16f, day) * Ez(0f, 0.4f, t) * (1f - off)));
        }

        // The dandelion: how far over to her it's bent; how much there is left on it.
        private void Dandelion(float over, float left)
        {
            dand.localRotation = Quaternion.Euler(1.5f * Mathf.Sin(t * 1.6f), 0f, 11.5f * over + 2f * Mathf.Sin(t * 1.2f) * (1f - over)); neck.localRotation = Quaternion.Euler(-4f * over, 0f, 3f * over);
            clock.localScale = Vector3.one * Mathf.Max(0.001f, left);
        }

        public void Play()
        {
            if (small) { Few(); return; }
            Garden();
            if (t < tShow) Arrives();
            else if (t < tHold) Wakes(t - tShow);
            else if (t < tGo) { Tulip(1f, 0f, 0f); Dandelion(1f, 1f); she.Play("Wait", 0, ((t - tHold) / 2.8f) % 1f); }
            else if (t < tHit) Blows(t - tGo);
            else if (t < tHit + LANDS) Blooms(t - tHit);
            else Sleeps(t - tHit - LANDS);
        }

        private void Arrives()
        {
            if (Cue(0, true)) { air.transform.position = home + Vector3.up * 2f; air.PlayOneShot(dawn, 1f); }
            if (Cue(1, t > 0.75f)) Go(snore, R(0f, 2.3f, 0f), 1f);
            if (t > 0.9f && t < 2.0f && Mathf.Repeat(t, 0.32f) < Time.deltaTime) { zzz.transform.position = R(0.1f, 2.6f, 0.2f); zzz.Emit(1); }
            if (Cue(2, t > 1.62f)) { dew.transform.position = R(0f, 3.75f, 0.05f); dew.Emit(1); }
            if (Cue(3, t > 2.06f)) { Go(drip, R(0f, 2.55f, 0f), 1f); wet.transform.position = R(0f, 2.58f, 0f); wet.Emit(14); }
            if (Cue(4, t > 2.22f)) { Go(open, R(0f, 2f, 0f), 1f); motes.transform.position = R(0f, 1.9f, 0f); motes.Play(); }
            Tulip(Ez(2.2f, 2.95f, t), t > 2.06f ? Mathf.Exp(-5f * (t - 2.06f)) : 0f, 1f - Ez(2.0f, 2.2f, t));
            Dandelion(0f, 1f);
            she.Play("Wake", 0, Mathf.Clamp01((t - 1.6f) / 1.6f) * 0.999f);
            if (t < 1.02f) { float e = Ez(0f, 1.02f, t); eye = R(-1.5f + 0.5f * e, 0.65f + 0.25f * e, 4.6f); look = R(0f, 1.0f + 0.45f * e, 0f); fov = 60f; }
            else { float e = Ez(1.02f, 3.2f, t); eye = R(-0.5f + 0.7f * e, 1.75f + 0.45f * e, 3.6f - 0.15f * e); look = R(0f, 1.95f + 0.05f * e, 0f); fov = 50f; }
        }

        private void Wakes(float s)
        {
            Tulip(1f, 0f, 0f);
            Dandelion(Ez(3.35f, 3.85f, s), 1f);
            she.Play("Rise", 0, s / 5.001f);
            if (_n < 5) _n = 5;
            if (Cue(5, s > 0.55f)) Go(yawn, mouse.position + Vector3.up, 1f);
            if (Cue(6, s > 3.02f)) { Go(oh, mouse.position + Vector3.up, 1f); hearts.transform.position = mouse.position + Vector3.up * 1.3f; hearts.Emit(1); }
            if (s < 1.75f) { float e = Ez(0f, 1.75f, s); eye = R(0.2f + 0.3f * e, 2.2f, 3.35f - 0.2f * e); look = R(0f, 2.12f, 0f); fov = 48f; }
            else if (s < 2.85f) { eye = R(-0.55f, 2.10f, 2.55f); look = R(0f, 2.15f, 0f); fov = 44f; }
            else { float e = Ez(2.85f, 5f, s); eye = R(1.15f - 0.3f * e, 2.05f, 3.2f); look = R(0.10f, 2.05f, 0.25f); fov = 50f; }
        }

        // Where one of the seeds has got to, by u.
        private Vector3 Drift(int i, float u)
        {
            float a = i * 0.628f + 0.3f, r = (0.86f + 0.12f * Mathf.Sin(i * 2.6f)) * (0.72f + 0.28f * girth);
            Vector3 b = marks[0] + new Vector3(Mathf.Sin(a) * r, 0.42f, Mathf.Cos(a) * r), side = _side * (0.55f * Mathf.Sin(i * 1.9f));
            return Vector3.Lerp(_from, b, u) + Vector3.up * (1.15f * Mathf.Sin(u * Mathf.PI) + 0.10f * Mathf.Sin(u * 14f + i)) + side * Mathf.Sin(u * Mathf.PI) + _side * (0.06f * Mathf.Sin(t * 5f + i));
        }

        private void Fly(float s)
        {
            for (int i = 0; i < SEEDS; i++)
            {
                float u = Mathf.Clamp01((s - 1.36f - 0.035f * i) / (ATTACKS - 1.36f - 0.015f * i));
                seeds[i].gameObject.SetActive(u > 0f);
                if (u <= 0f) continue;
                Vector3 p = Drift(i, u), d = Drift(i, Mathf.Min(1f, u + 0.03f)) - p;
                seeds[i].SetPositionAndRotation(p, Quaternion.Euler(0f, t * 60f + i * 40f, 0f) * Quaternion.Euler(16f * Mathf.Sin(t * 3f + i), 0f, 16f * Mathf.Cos(t * 2.6f + i)));
                seeds[i].localScale = Vector3.one * Mathf.Lerp(0.5f, 1f, Mathf.Clamp01(u * 5f));
            }
        }

        private void Blows(float s)
        {
            Tulip(1f, 0f, 0f);
            Dandelion(1f, 1f - Ez(1.38f, 1.85f, s));
            she.Play("Puff", 0, s / (ATTACKS + 0.001f));
            _from = clock.position;
            if (_n < 7) _n = 7;
            if (Cue(7, s > 0.05f)) Go(inward, mouse.position + Vector3.up, 1f);
            if (Cue(8, s > 1.34f)) { Go(puff, clock.position, 1f); fluff.transform.position = clock.position; fluff.Emit(26); }
            Fly(s);
            if (s < 1.22f) { float e = Ez(0f, 1.22f, s); eye = R(0.70f - 0.15f * e, 2.15f, 3.1f - 0.5f * e); look = R(0.03f, 2.12f, 0.2f); fov = 46f; }
            else if (s < 1.72f) { eye = clock.position + _to * 1.9f + _side * 1.1f + Vector3.up * 0.35f; look = clock.position + Vector3.up * 0.05f; fov = 56f; }
            else if (s < 2.36f)
            {
                float u = Mathf.Clamp01((s - 1.36f) / (ATTACKS - 1.36f)); Vector3 p = Drift(0, u);
                eye = p - _to * 1.5f + Vector3.up * 0.55f; look = p + _to * 1.8f - Vector3.up * 0.15f; fov = 64f; roll = 5f * Mathf.Sin(s * 4f);
            }
            else { Ally(0f); }
        }

        private void Ally(float e) { roll = 0f; eye = marks[0] - _to * (3.0f + 0.6f * girth) + _side * (0.9f - 0.5f * e) + Vector3.up * (1.35f + 0.1f * e); look = marks[0] + Vector3.up * (1.0f * girth); fov = 52f; }

        private void Blooms(float s)
        {
            Tulip(1f, 0f, 0f); Dandelion(1f - Ez(0.2f, 0.8f, s), 0f); she.Play("Puff", 0, 0.999f);
            if (Cue(9, true)) { Go(land, marks[0], 1f); posy.gameObject.SetActive(true); glow.transform.position = marks[0] + Vector3.up * 0.2f; glow.Emit(30); }
            if (Cue(10, s > 0.45f)) { hearts.transform.position = marks[0] + Vector3.up * (1.5f * girth); hearts.Emit(7); }
            float off = 1f - Ez(LANDS - 0.3f, LANDS, s);
            for (int i = 0; i < SEEDS; i++) { float k = Mathf.Clamp01(s / 0.3f); seeds[i].gameObject.SetActive(k < 1f); seeds[i].SetPositionAndRotation(Drift(i, 1f) - Vector3.up * (0.42f * k), Quaternion.Euler(0f, i * 40f, 40f * k)); seeds[i].localScale = Vector3.one * (1f - 0.6f * k); }
            posy.SetPositionAndRotation(marks[0], Quaternion.identity); posy.localScale = Vector3.one * ((0.72f + 0.28f * girth) * Mathf.Max(0.01f, off));
            for (int i = 0; i < 10; i++)
            {
                float k = Spring((s - 0.05f * i) / 0.55f);
                buds[i].localScale = Vector3.one * Mathf.Max(0.001f, k * 1.15f); buds[i].localRotation = Quaternion.Euler(6f * Mathf.Sin(t * 2.4f + i), 0f, 6f * Mathf.Sin(t * 2.1f + i * 2f));
                if (s < 1.5f && Mathf.Repeat(t * 3.1f + i * 0.31f, 1f) < 0.05f) { glow.transform.position = buds[i].position + Vector3.up * 0.5f; glow.Emit(1); }
            }
            Ally(Ez(0f, LANDS, s));
        }

        private void Sleeps(float s)
        {
            posy.gameObject.SetActive(false); for (int i = 0; i < SEEDS; i++) seeds[i].gameObject.SetActive(false);
            roll = 0f;
            if (Cue(11, s > 1.35f)) Go(yawn, mouse.position + Vector3.up, 0.8f);
            if (Cue(12, s > 1.95f)) { Go(shut, mouse.position, 1f); motes.Stop(); }
            Tulip(1f - Ez(1.95f, 2.75f, s), 0f, Ez(2.6f, 2.8f, s)); Dandelion(0f, 0.55f * Ez(2.2f, 2.9f, s));
            if (s < 0.85f) she.Play("After", 0, s / 0.851f * 0.72f); else she.Play("Bed", 0, Mathf.Clamp01((s - 0.85f) / 1.75f) * 0.999f);
            if (s > 2.75f && Mathf.Repeat(t, 0.28f) < Time.deltaTime) { zzz.transform.position = R(0.1f, 2.6f, 0.2f); zzz.Emit(1); }
            if (s < 1.9f) { float e = Ez(0f, 1.9f, s); eye = R(-0.45f + 0.35f * e, 2.15f, 3.2f); look = R(0f, 2.08f, 0f); fov = 48f; }
            else { float e = Ez(1.9f, GOES, s); eye = R(-0.1f + 0.5f * e, 1.9f - 0.4f * e, 3.4f + 1.1f * e); look = R(0f, 1.95f - 0.35f * e, 0f); fov = 50f; }
        }

        // A minion's: three seeds and three flowers.
        private void Few()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit;
            _from = home + Vector3.up * 1.4f;
            if (Cue(0, true)) Go(puff, _from, 0.6f);
            for (int i = 0; i < 3; i++) { seeds[i].gameObject.SetActive(after < 0.1f); seeds[i].SetPositionAndRotation(Drift(i * 3, k), Quaternion.Euler(0f, t * 60f, 12f * Mathf.Sin(t * 5f + i))); seeds[i].localScale = Vector3.one * 0.8f; }
            if (Cue(1, after >= 0f)) { Go(land, marks[0], 0.7f); posy.gameObject.SetActive(true); glow.transform.position = marks[0] + Vector3.up * 0.3f; glow.Emit(10); hearts.transform.position = marks[0] + Vector3.up * 1.5f; hearts.Emit(2); }
            if (after >= 0f) { posy.SetPositionAndRotation(marks[0], Quaternion.identity); posy.localScale = Vector3.one * (0.7f * (1f - Ez(0.35f, 0.6f, after)) + 0.001f); for (int i = 0; i < 10; i++) { buds[i].localScale = Vector3.one * (i % 3 == 0 ? Mathf.Max(0.001f, Spring(after / 0.35f)) : 0.001f); buds[i].localRotation = Quaternion.identity; } }
        }
    }
}
