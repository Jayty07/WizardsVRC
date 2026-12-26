using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Hoarfrost Gale: one breath in, one breath out (Tools/blender/spells/hoarfrost_gale.py, Editor/Spells/HoarfrostGaleBuilder.cs).
    ///   arrival   pack ice shoulders up through the floor, and a ship through that, horn going; something goes off like a cork in the hole in front
    ///             of her, bites the edge with both tusks and drags itself out
    ///   display   he shakes himself; he breathes in, and the snow, the flags and the camera all go with it; he holds it; he spends a mouthful on the
    ///             ship's lantern, whose flame freezes where it stands
    ///   attack    in again, all of it, right down his throat; and out. It goes white
    ///   result    it clears. They're all still there, in drifts, with ice growing off the back of them
    ///   exit      a hand to his cap; down the hole he goes; it freezes over; he knocks
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class HoarfrostGale : UdonSharpBehaviour
    {
        public const int CARD = 116;
        public const float ARRIVES = 2.8f, ATTACKS = 3.0f, LANDS = 1.5f, GOES = 2.6f, QUICK = 1.1f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform walrus, mouth, cap, pack, water, lid, drift, ship, lantern, flame, frozen;
        public Transform[] plates, flags, rimes;
        public Animator body;
        public Renderer sky;
        public ParticleSystem falling, drawn, blast, mist, spout, bits, beads, veil, glitter;
        public AudioSource near, wind;
        public AudioClip horn, breaks, tusks, flop, creak, tinkle, inward, puff, gale, sets, drain, knock, grunt;

        private Material _white;
        private Vector3 _r, _mid, _shipAt, _lidAt, _driftAt;
        private Vector3[] _plateAt = new Vector3[20];
        private float _pull, _bump, _bumpAt, _thick;
        private int _cue;
        private bool _known;

        private Vector3 L(float x, float y, float z) { return home + _r * x + Vector3.up * y + ahead * z; }
        private float Smooth(float a, float b, float x) { x = Mathf.Clamp01((x - a) / (b - a)); return x * x * (3f - 2f * x); }
        private bool At(int cue, bool when) { if (_cue != cue || !when) return false; _cue++; return true; }
        private void Say(AudioClip c, Vector3 p, float v) { if (c == null) return; near.transform.position = p; near.PlayOneShot(c, v); }

        public void Open()
        {
            _r = Vector3.Cross(Vector3.up, ahead);
            _mid = Vector3.zero;
            for (int i = 0; i < count; i++) _mid += marks[i] / count;
            if (!_known)
            {
                _known = true;
                _shipAt = ship.localPosition; _lidAt = lid.localPosition; _driftAt = drift.localPosition;
                for (int i = 0; i < plates.Length; i++) _plateAt[i] = plates[i].localPosition;
            }
            if (_white == null) _white = sky.material;
            _cue = 0; _pull = 0f; _bump = 0f; _bumpAt = -10f; _thick = 0f; roll = 0f;
            pack.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            walrus.SetPositionAndRotation(home + Vector3.up * 0.10f, Quaternion.LookRotation(ahead));
            pack.gameObject.SetActive(!small);
            walrus.gameObject.SetActive(false);
            sky.gameObject.SetActive(!small);
            sky.transform.position = home;
            for (int i = 0; i < rimes.Length; i++) rimes[i].gameObject.SetActive(false);
            flame.localScale = Vector3.one; frozen.localScale = Vector3.zero; lid.localScale = Vector3.zero;
            body.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        public void Play()
        {
            if (small) { Breath(); return; }
            float dt = Time.deltaTime;
            _pull = Mathf.MoveTowards(_pull, 0f, dt * 2.5f);
            if (t < tShow) Haul();
            else if (t < tHold) Draw(t - tShow);
            else if (t < tGo) body.Play("Wait", 0, ((t - tHold) / 2.8f) % 1f);
            else if (t < tHit) Blow(t - tGo);
            else if (t < tHit + LANDS) Clears(t - tHit);
            else Slip((t - tHit - LANDS) / GOES);
            Stage();
        }

        private void Knock(float size) { _bump = size; _bumpAt = t; }

        private void Stage()
        {
            float off = Smooth(tEnd - 0.55f, tEnd - 0.05f, t);
            float jump = _bump * Mathf.Exp(-(t - _bumpAt) * 9f) * Mathf.Sin((t - _bumpAt) * 32f);
            for (int i = 0; i < plates.Length; i++)
            {
                // From the hole outwards, each shoving up the next.
                float late = i < 9 ? 0.02f * i : 0.12f + 0.018f * (i - 9), up = Mathf.Clamp01((t - late) / 0.34f), over = 1f + 0.9f * (1f - up) * up;
                plates[i].localPosition = _plateAt[i] + Vector3.up * (-0.5f + 0.5f * (1f - (1f - up) * (1f - up)) * over - 0.6f * off + jump * (i % 3 == 0 ? 1f : 0.5f));
                plates[i].localRotation = Quaternion.Euler(18f * (1f - up) + 40f * jump * Mathf.Sin(i * 2f), 0f, 14f * (1f - up) * Mathf.Sin(i));
                plates[i].localScale = Vector3.one * Mathf.Max(0.01f, 1f - off);
            }
            water.localScale = Vector3.one * Mathf.Max(0.01f, Smooth(0.05f, 0.3f, t) * (1f - off));
            drift.localPosition = _driftAt + Vector3.down * (1.5f * (1f - Smooth(0.15f, 0.55f, t) + off));
            // The ship: up, bow first, and she settles back with a groan.
            float s = Smooth(0.12f, 0.95f, t), rock = 3.5f * Mathf.Exp(-Mathf.Max(0f, t - 0.95f) * 1.6f) * Mathf.Sin(Mathf.Max(0f, t - 0.95f) * 5f) + 1.2f * Mathf.Sin(t * 0.8f) * s;
            ship.localPosition = _shipAt + Vector3.down * (5.4f * (1f - s) + 5.4f * off) + Vector3.left * (0.8f * (1f - s));
            ship.localRotation = Quaternion.Euler(-_pull * 1.5f, 0f, 24f * (1f - s) + rock);
            lantern.localRotation = Quaternion.Euler(-26f * _pull + 6f * Mathf.Sin(t * 1.9f), 0f, 10f * Mathf.Sin(t * 1.5f) - 4f * rock);
            float beat = 1f + 0.10f * Mathf.Sin(t * 21f);
            if (flame.localScale.x > 0.5f) flame.localScale = new Vector3(1f, beat, 1f);
            // Her flags are frozen stiff: they swing like doors.
            for (int i = 0; i < flags.Length; i++) flags[i].localRotation = Quaternion.Euler(-52f * _pull * (0.8f + 0.2f * Mathf.Sin(t * 17f + i)) + 6f * Mathf.Sin(t * 1.4f + i), 0f, 0f);
            // The white of it.
            float dusk = 0.34f * Smooth(0f, 0.8f, t) * (1f - off);
            _white.SetColor("_Color", Color.Lerp(new Color(0.42f, 0.55f, 0.76f, dusk), new Color(0.93f, 0.97f, 1f, 1f), _thick));
        }

        private void Haul()
        {
            if (At(0, true)) { Say(breaks, home, 1f); falling.Play(); Knock(0.06f); bits.transform.position = L(0f, 0.2f, 0f); bits.Emit(40); }
            if (At(1, t > 0.30f)) Say(horn, L(1f, 2f, -3f), 1f);
            if (At(2, t > 0.62f)) { Knock(0.08f); Say(flop, L(0f, 0f, -1.5f), 0.4f); walrus.gameObject.SetActive(true); }
            if (At(3, t > 0.92f)) { spout.transform.position = L(0f, 0.1f, -1.5f); spout.Emit(80); Say(drain, L(0f, 0f, -1.5f), 1f); }
            if (At(4, t > 1.34f)) { Say(tusks, L(0f, 0.2f, -0.6f), 1f); Knock(0.10f); bits.transform.position = L(0f, 0.2f, -0.5f); bits.Emit(26); }
            if (At(5, t > 1.62f)) { Say(grunt, L(0f, 1f, 0f), 1f); Say(creak, L(0f, 2f, -3f), 0.8f); }
            if (At(6, t > 2.36f)) { Say(flop, home, 1f); Knock(0.09f); beads.transform.position = L(0f, 0.9f, 0.1f); beads.Emit(26); }
            body.Play("Haul", 0, Mathf.Clamp01((t - 0.62f) / 2.18f) * 0.999f);
            if (t < 0.80f) { eye = L(2.5f - 0.3f * t, 0.45f, 3.4f); look = L(0.1f, 1.45f - 0.2f * t, -2.6f); fov = 64f; }
            else if (t < 1.32f) { eye = L(1.75f, 0.42f, 0.35f); look = L(0f, 1.35f, -1.35f); fov = 66f; roll = -8f; }
            else { float e = Smooth(1.32f, 2.7f, t); eye = L(0.35f + 0.65f * e, 0.42f + 0.55f * e, 2.1f + 1.9f * e); look = L(0f, 0.75f + 0.55f * e, -0.45f + 0.3f * e); fov = 56f; roll = 0f; }
        }

        private void Draw(float s)
        {
            body.Play("Breath", 0, s / 5.001f);
            if (At(7, s > 0.12f)) { Say(tinkle, L(0f, 1.5f, 0f), 1f); }
            if (s > 0.12f && s < 0.95f) { beads.transform.position = mouth.position; beads.Emit(2); }
            if (At(8, s > 1.2f)) { wind.transform.position = mouth.position; wind.PlayOneShot(inward, 1f); drawn.Play(); }
            if (At(9, s > 2.9f)) { drawn.Stop(); Say(creak, L(0f, 2f, -3f), 1f); }
            if (At(10, s > 3.70f)) { Say(puff, lantern.position, 1f); }
            if (At(11, s > 3.95f)) { flame.localScale = Vector3.zero; frozen.localScale = Vector3.one; glitter.transform.position = lantern.position; glitter.Emit(16); }
            if (s > 1.2f && s < 2.95f) { _pull = Mathf.Max(_pull, Smooth(1.2f, 2.3f, s)); Suck(); }
            if (s > 3.70f && s < 4.0f) { mist.transform.SetPositionAndRotation(mouth.position, Quaternion.LookRotation(lantern.position + Vector3.down * 0.25f - mouth.position)); mist.Emit(3); }
            if (s < 1.05f) { eye = L(0.55f, 1.55f, 2.9f); look = L(0f, 1.80f, 0.35f); fov = 46f; }
            else if (s < 2.95f)
            {
                // It takes us with it.
                float e = Smooth(1.2f, 2.95f, s);
                eye = L(-1.9f * (1f - e), 1.9f + 1.25f * e, 4.7f - 1.9f * e); look = Vector3.Lerp(L(0f, 1.75f, 0.2f), mouth.position, e); fov = 58f + 8f * e; roll = 3f * e * Mathf.Sin(t * 23f);
            }
            else if (s < 3.55f) { float w = s - 2.95f; roll = 0f; eye = mouth.position + ahead * (1.55f - 0.2f * w) + _r * 0.42f + Vector3.up * 0.10f; look = mouth.position; fov = 44f; }
            else if (s < 4.35f) { Vector3 k = lantern.position; Vector3 from = (k - mouth.position); from.y = 0f; from.Normalize(); eye = k + from * 0.95f + Vector3.up * 0.12f + Vector3.Cross(Vector3.up, from) * 0.42f; look = Vector3.Lerp(k, mouth.position, 0.4f); fov = 52f; }
            else { float e = Smooth(4.35f, 5f, s); eye = L(-0.75f, 1.1f, 3.6f - 0.3f * e); look = L(0f, 1.55f, 0f); fov = 52f; }
        }

        private void Suck()
        {
            Vector3 m = mouth.position, d = ahead + _r * (0.5f * Mathf.Sin(t * 7f)) + Vector3.up * (0.25f + 0.35f * Mathf.Sin(t * 5f));
            d.Normalize();
            drawn.transform.SetPositionAndRotation(m + d * 3.4f, Quaternion.LookRotation(-d));
        }

        private void Blow(float s)
        {
            body.Play("Gale", 0, s / (ATTACKS + 0.001f));
            if (At(12, true)) { wind.transform.position = mouth.position; wind.PlayOneShot(inward, 1f); drawn.Play(); }
            if (At(13, s > 0.98f)) drawn.Stop();
            if (At(14, s > 1.30f)) { wind.PlayOneShot(gale, 1f); blast.Play(); mist.Play(); Knock(0.05f); }
            if (s < 1.0f) { _pull = Mathf.Max(_pull, Smooth(0f, 0.4f, s)); Suck(); }
            if (s > 1.30f)
            {
                _pull = -Smooth(1.3f, 1.5f, s);
                Vector3 to = Vector3.Slerp(ahead, ((s % 0.5f < 0.25f ? marks[0] : marks[count - 1]) - home).normalized, 0.65f); to.y = -0.03f;
                blast.transform.SetPositionAndRotation(mouth.position, Quaternion.LookRotation(to));
                mist.transform.SetPositionAndRotation(mouth.position, Quaternion.LookRotation(to));
            }
            if (s < 0.98f) { float e = Smooth(0f, 0.98f, s); eye = Vector3.Lerp(L(0.10f, 2.1f, 4.4f), mouth.position + ahead * 0.95f + Vector3.up * 0.42f, e * e); look = Vector3.Lerp(L(0f, 1.95f, 0.1f), mouth.position, e); fov = 52f + 16f * e; roll = 4f * e * Mathf.Sin(t * 27f); }
            else if (s < 1.34f) { roll = 0f; eye = mouth.position + ahead * 1.35f - _r * 0.60f + Vector3.up * 0.12f; look = mouth.position; fov = 46f; }
            else if (s < 2.35f)
            {
                float e = (s - 1.34f) / 1.0f;
                Vector3 to = _mid - home; to.y = 0f; to.Normalize();
                eye = home - to * (1.3f - 0.4f * e) + _r * 1.9f + Vector3.up * (3.15f - 0.35f * e); look = home + to * 5.2f + Vector3.up * 0.5f; fov = 60f;
                _thick = 0.35f * Smooth(0f, 1f, e);
            }
            else
            {
                // Among them, as it gets there.
                Vector3 to = _mid - home; to.y = 0f; float far = to.magnitude; to /= Mathf.Max(0.1f, far);
                float back = Mathf.Min(3.2f + 0.7f * count, far - 1.6f);
                eye = _mid - to * back + _r * 0.9f + Vector3.up * 1.7f; look = _mid + Vector3.up * 0.9f; fov = 60f;
                _thick = Mathf.Lerp(0.35f, 1f, Smooth(2.35f, 2.95f, s));
                roll = 2.5f * Mathf.Sin(t * 31f);
            }
            if (s > 1.7f) { Vector3 d = (look - eye).normalized; veil.transform.position = eye + d * 1.7f; veil.transform.rotation = Quaternion.LookRotation(_mid - home); veil.Emit(s > 2.35f ? 3 : 1); }
        }

        private void Clears(float s)
        {
            if (At(15, true))
            {
                blast.Stop(); mist.Stop(); wind.Stop();
                for (int i = 0; i < count && i < rimes.Length; i++)
                {
                    Vector3 to = marks[i] - home; to.y = 0f;
                    rimes[i].SetPositionAndRotation(marks[i], Quaternion.LookRotation(to));
                    rimes[i].localScale = Vector3.one * girth;
                    rimes[i].gameObject.SetActive(true);
                    glitter.transform.position = marks[i] + Vector3.up * 1.1f; glitter.Emit(14);
                }
                Say(sets, _mid, 1f);
            }
            body.Play("Gale", 0, 0.999f);
            _thick = 1f - Smooth(0.10f, 0.75f, s);
            roll = 0f;
            Vector3 q = _mid - home; q.y = 0f; float far = q.magnitude; q /= Mathf.Max(0.1f, far);
            float back = Mathf.Min(3.2f + 0.7f * count, far - 1.6f);
            eye = _mid - q * (back - 0.35f * s) + _r * (0.9f + 0.5f * s) + Vector3.up * (1.7f - 0.15f * s); look = _mid + Vector3.up * 0.9f; fov = 60f;
        }

        private void Slip(float k)
        {
            k = Mathf.Clamp01(k);
            float c = Mathf.Clamp01(k / 0.82f);
            body.Play("Slip", 0, c * 0.999f);
            _thick = 0f;
            if (k > 0.25f) for (int i = 0; i < count && i < rimes.Length; i++) rimes[i].localScale = Vector3.one * (girth * Mathf.Max(0.01f, 1f - Smooth(0.25f, 0.55f, k)));
            if (At(16, c > 0.42f)) Say(creak, home, 0.6f);
            if (At(17, c > 0.60f)) { Say(drain, L(0f, 0f, -1.5f), 1f); spout.transform.position = L(0f, 0.1f, -1.5f); spout.Emit(50); Knock(0.05f); }
            if (At(18, c > 0.80f)) { walrus.gameObject.SetActive(false); Say(sets, L(0f, 0f, -1.5f), 0.6f); glitter.transform.position = L(0f, 0.2f, -1.5f); glitter.Emit(12); }
            if (At(19, k > 0.79f)) { Say(knock, L(0f, 0f, -1.5f), 1f); falling.Stop(); }
            lid.localScale = Vector3.one * Smooth(0.655f, 0.74f, k);
            float rap = t - (tHit + LANDS + 0.79f * GOES);
            lid.localPosition = _lidAt + Vector3.up * ((rap > 0f && rap < 0.09f) || (rap > 0.20f && rap < 0.29f) ? 0.035f : 0f);
            if (k < 0.34f) { eye = L(0.65f, 1.45f, 3.4f); look = L(-0.05f, 1.75f, 0.2f); fov = 44f; }
            else { float e = Smooth(0.34f, 0.72f, k); eye = L(1.0f - 0.3f * e, 1.35f + 0.25f * e, 3.3f - 2.6f * e); look = L(0f, 1.25f - 1.1f * e, -0.2f - 1.3f * e); fov = 52f; }
        }

        // A minion's: a mouthful of it.
        private void Breath()
        {
            if (At(0, true)) { Say(puff, home, 0.7f); for (int i = 0; i < 2; i++) { mist.transform.SetPositionAndRotation(home + Vector3.up * 1.3f, Quaternion.LookRotation(_mid - home)); mist.Emit(10); blast.transform.SetPositionAndRotation(home + Vector3.up * 1.3f, Quaternion.LookRotation(_mid - home)); blast.Emit(26); } }
            if (t < 0.4f) { blast.Emit(3); mist.Emit(1); }
            if (At(1, t >= tHit))
            {
                Say(sets, _mid, 0.5f);
                for (int i = 0; i < count && i < rimes.Length; i++) { rimes[i].SetPositionAndRotation(marks[i], Quaternion.LookRotation(marks[i] - home)); rimes[i].gameObject.SetActive(true); glitter.transform.position = marks[i] + Vector3.up; glitter.Emit(8); }
            }
            if (_cue > 1) for (int i = 0; i < count && i < rimes.Length; i++) { float k = (t - tHit) / 0.6f; rimes[i].localScale = Vector3.one * (0.6f * Mathf.Max(0.01f, Mathf.Clamp01(k * 6f) * (1f - Smooth(0.6f, 1f, k)))); }
        }
    }
}
