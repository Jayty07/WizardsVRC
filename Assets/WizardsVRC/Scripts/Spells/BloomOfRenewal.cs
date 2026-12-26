using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Bloom of Renewal: a peacock with a rose window, and a peahen with the paper (Tools/blender/spells/bloom_of_renewal.py,
    /// Editor/Spells/BloomOfRenewalBuilder.cs).
    ///   arrival   a rose garden puts itself out; she turns a page; he comes in under the trellis as if there were trumpets
    ///   display   ahem. She looks; she goes back to the paper. So he shakes it out, all fifteen lights of it, and the sun comes through
    ///   attack    he turns it round, till it fills the trellis from side to side, and bows; and the window goes over the floor to a friend
    ///   result    and where it stops there's a bud the height of a person, and it opens
    ///   exit      it's shut with a snap, and a bit's come off. It lands in her hat. She thinks about it. She'll keep it
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class BloomOfRenewal : UdonSharpBehaviour
    {
        public const int CARD = 145;
        public const float ARRIVES = 3.6f, ATTACKS = 3.0f, LANDS = 2.2f, GOES = 3.6f, QUICK = 0.8f;
        public const float HX = -0.35f, HZ = 0.1f, STEP = 15.5f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform garden, floor, arch, cock, tail, lady, ladyHead, paper, quill, disc, blossom;
        public Transform[] boxes, tubs, plumes, lit, shanks, posies, petals;
        public Animator struts;
        public ParticleSystem petal, sparkle, motes, hearts, fluff, glints;
        public AudioSource fx, air;
        public AudioClip steps, ahem, rustle, rattle, opens, window, glide, bud, bloom, shut, hm, glad;

        private Vector3 _x, _to, _paperAt, _quillAt;
        private bool _known;
        private int _n;

        private Vector3 R(float x, float y, float z) { return home + _x * x + Vector3.up * y + ahead * z; }
        private float Ez(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3f - 2f * v); }
        private float Up(float v) { v = Mathf.Clamp01(v); return 1f - Mathf.Exp(-5f * v) * Mathf.Cos(v * 10f) * (1f - v); }
        private bool Cue(int n, bool now) { if (_n != n || !now) return false; _n++; return true; }
        private void Go(AudioClip c, Vector3 p, float v) { if (c == null) return; fx.transform.position = p; fx.PlayOneShot(c, v); }

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] - home; _to.y = 0f; _to = _to.magnitude > 0.5f ? _to.normalized : -ahead;
            if (!_known) { _known = true; _paperAt = paper.localPosition; _quillAt = quill.localPosition; }
            _n = 0; roll = 0f;
            garden.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); garden.gameObject.SetActive(!small);
            lady.SetPositionAndRotation(R(1.72f, 0.062f, -0.12f), Quaternion.LookRotation(ahead - _x * 0.5f)); lady.gameObject.SetActive(!small);
            cock.gameObject.SetActive(false); disc.gameObject.SetActive(false); blossom.gameObject.SetActive(false);
            for (int i = 0; i < posies.Length; i++) posies[i].gameObject.SetActive(false);
            quill.localPosition = _quillAt; quill.localRotation = Quaternion.identity; quill.localScale = Vector3.one * 0.001f;
            struts.speed = 0f; Train(0f, 0f, 0f, 0f);
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        // The train: raised (0 dragging behind him, 1 upright), opened, lit from behind, and leaned over the way he's facing (degrees).
        private void Train(float up, float open, float sun, float lean)
        {
            tail.localRotation = Quaternion.Euler(-118f * (1f - up) + lean, 0f, 0f);
            for (int i = 0; i < 15; i++)
            {
                float a = i - 7f, k = Mathf.Clamp01(open * 1.5f - 0.5f * (1f - Mathf.Abs(a) / 7f));
                plumes[i].localRotation = Quaternion.Euler(0f, 0f, a * STEP * k + 0.5f * open * Mathf.Sin(t * 2.4f + i * 0.8f));
                lit[i].localScale = Vector3.one * Mathf.Max(0.001f, Ez(0f, 1f, sun * 1.8f - 0.8f * Mathf.Abs(a) / 7f));
            }
        }

        // Her: lowered, the paper; nod, her head.
        private void Lady(float low, float turn, float nod)
        {
            paper.localPosition = _paperAt - Vector3.up * (0.20f * low); paper.localRotation = Quaternion.Euler(66f * low + 1.2f * Mathf.Sin(t * 1.7f), 0f, 0f);
            ladyHead.localRotation = Quaternion.Euler(6f * (1f - low) + nod, turn + (1f - low) * 9f * Mathf.Sin(t * 1.4f), 0f);
            shanks[0].localRotation = Quaternion.Euler(9f * Mathf.Sin(t * 2.6f), 0f, 0f); shanks[1].localRotation = Quaternion.Euler(-9f * Mathf.Sin(t * 2.6f), 0f, 0f);
        }

        private void Garden()
        {
            float off = 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t);
            garden.localScale = Vector3.one * Mathf.Max(0.01f, Ez(0f, 0.4f, t) * off);
            lady.localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.45f) / 0.5f) * off);
            arch.localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.25f) / 0.8f)), 1f);
            for (int i = 0; i < boxes.Length; i++) boxes[i].localScale = new Vector3(1f, Mathf.Max(0.01f, Up((t - 0.15f - 0.07f * i) / 0.55f)), 1f);
            for (int i = 0; i < tubs.Length; i++) tubs[i].localScale = Vector3.one * Mathf.Max(0.01f, Up((t - 0.4f - 0.1f * i) / 0.5f));
            if (t > 0.7f && off >= 1f && Mathf.Repeat(t * 3f, 1f) < 0.10f) { petal.transform.position = R(HX + 1.6f * Mathf.Sin(t * 5f), 2.2f, -1.5f); petal.Emit(1); }
        }

        private void Cock(string clip, float k, float z, Vector3 facing) { cock.gameObject.SetActive(true); cock.SetPositionAndRotation(R(HX, Mathf.Lerp(0.07f, 0.095f, Mathf.Clamp01((z + 1.6f) * 2f)), z), Quaternion.LookRotation(facing)); cock.localScale = Vector3.one * Mathf.Max(0.01f, 1f - Ez(tEnd - 0.5f, tEnd - 0.03f, t)); struts.Play(clip, 0, Mathf.Clamp01(k) * 0.999f); }

        public void Play()
        {
            if (small) { Sprig(); return; }
            Garden();
            if (t < tShow) Arrives();
            else if (t < tHold) Shows(t - tShow);
            else if (t < tGo) { Cock("Wait", ((t - tHold) / 2.6f) % 1f, HZ, ahead); Train(1f, 1f, 1f, 0f); Lady(1f, 24f, 0f); Glows(); }
            else if (t < tHit) Turns(t - tGo);
            else if (t < tHit + LANDS) Blooms(t - tHit);
            else Keeps(t - tHit - LANDS);
        }

        private void Glows() { if (Mathf.Repeat(t * 9f, 1f) < 0.4f) { glints.transform.position = R(HX + 1.2f * Mathf.Sin(t * 13f), 1.1f + 0.9f * Mathf.Abs(Mathf.Cos(t * 7f)), 0f); glints.Emit(1); } }

        private void Arrives()
        {
            if (Cue(0, true)) { Go(bud, home, 0.8f); motes.transform.position = R(0f, 1.3f, 0f); motes.Play(); }
            if (Cue(1, t > 1.05f)) Go(rustle, lady.position, 1f);
            if (Cue(2, t > 1.25f)) { air.transform.position = R(HX, 0.3f, -1.4f); air.PlayOneShot(steps, 1f); }
            float turn = t > 1.0f && t < 1.5f ? Mathf.Sin((t - 1.0f) * 2f * Mathf.PI) : 0f;
            Lady(0.08f * turn, 0f, 6f * turn);
            if (t > 1.1f) { float u = Mathf.Clamp01((t - 1.1f) / 2.35f), z = Mathf.Lerp(-2.35f, HZ, u); Cock("Strut", Mathf.Repeat((z + 2.35f) / 0.68f, 1f), z, ahead); Train(0.02f, 0f, 0f, 2f * Mathf.Sin(t * 9f)); if (t < 1.4f) cock.localScale = Vector3.one * Mathf.Max(0.01f, Ez(1.1f, 1.35f, t)); }
            if (t < 0.95f) { float e = Ez(0f, 0.95f, t); eye = R(0.9f - 0.3f * e, 1.7f - 0.2f * e, 4.8f); look = R(0f, 0.95f, -0.3f); fov = 62f; }
            else if (t < 1.75f) { eye = R(0.72f, 0.98f, 1.75f); look = R(1.64f, 0.86f, -0.05f); fov = 46f; }
            else { float e = Ez(1.75f, ARRIVES, t); eye = R(HX + 0.35f - 0.2f * e, 0.62f + 0.35f * e, 3.1f); look = R(HX, 1.0f + 0.1f * e, 0f); fov = 56f - 6f * e; }
        }

        private void Shows(float s)
        {
            if (_n < 3) _n = 3;
            Cock("Show", s / 5.001f, HZ, ahead);
            float up = Up((s - 2.20f) / 0.55f), open = Ez(2.62f, 3.42f, s), sun = Mathf.Clamp01((s - 3.48f) / 0.5f), shake = s > 1.78f && s < 2.4f ? 5f * Mathf.Sin(s * 90f) : 0f;
            Train(s < 2.20f ? 0.02f : up, open, sun, shake);
            Lady(0.72f * Ez(1.12f, 1.24f, s) * (1f - Ez(1.50f, 1.62f, s)) + Ez(4.05f, 4.25f, s), 34f * Ez(1.10f, 1.2f, s) * (1f - Ez(1.5f, 1.62f, s)) + 24f * Ez(4.05f, 4.25f, s), 0f);
            if (Cue(3, s > 0.42f)) Go(ahem, cock.position + Vector3.up * 1.5f, 1f);
            if (Cue(4, s > 1.08f)) Go(rustle, lady.position + Vector3.up, 0.8f);
            if (Cue(5, s > 1.50f)) Go(rustle, lady.position + Vector3.up, 1f);
            if (Cue(6, s > 1.78f)) { Go(rattle, cock.position + Vector3.up, 1f); fluff.transform.position = cock.position + Vector3.up * 0.8f; fluff.Emit(9); }
            if (Cue(7, s > 2.62f)) Go(opens, cock.position + Vector3.up, 1f);
            if (Cue(8, s > 3.48f)) { Go(window, cock.position + Vector3.up, 1f); for (int i = 0; i < 9; i++) { float a = Mathf.Deg2Rad * (-84f + 21f * i); glints.transform.position = R(HX + 1.2f * Mathf.Sin(a), 0.9f + 1.2f * Mathf.Cos(a), 0f); glints.Emit(3); } }
            if (Cue(9, s > 4.1f)) Go(rustle, lady.position + Vector3.up, 1f);
            if (s > 3.6f) Glows();
            if (s < 0.98f) { eye = R(HX + 0.45f, 1.30f, 2.65f); look = R(HX, 1.22f, 0.2f); fov = 44f; }
            else if (s < 1.72f) { eye = R(1.02f, 1.06f, 1.35f); look = R(1.70f, 1.02f, -0.05f); fov = 42f; }
            else if (s < 2.58f) { float e = Ez(1.72f, 2.58f, s); eye = R(-2.0f, 0.70f, 2.35f - 0.2f * e); look = R(HX - 0.05f, 0.95f + 0.25f * e, -0.1f); fov = 52f + 6f * e; }
            else if (s < 3.95f) { float e = Ez(2.58f, 3.95f, s); eye = R(HX, 0.72f + 0.15f * e, 3.15f + 0.35f * e); look = R(HX, 1.28f, 0f); fov = 58f; }
            else { float e = Ez(3.95f, 5f, s); eye = R(0.75f, 1.25f, 4.2f + 0.3f * e); look = R(0.40f, 1.12f, 0f); fov = 54f; }
        }

        private Vector3 Path(float u) { return Vector3.Lerp(R(HX, 0f, -0.95f), marks[0], u); }

        private void Turns(float s)
        {
            if (_n < 10) _n = 10;
            if (Cue(10, s > 0.05f)) Go(steps, cock.position, 1f);
            if (Cue(11, s > 1.15f)) { air.transform.position = R(HX, 1f, -1f); air.PlayOneShot(glide, 1f); }
            float turn = Ez(0.02f, 0.80f, s);
            if (s < 0.85f) Cock("Strut", Mathf.Repeat(s * 2.6f, 1f), HZ, Quaternion.Euler(0f, 180f * turn, 0f) * ahead); else Cock("Bow", (s - 0.85f) / 2.001f, HZ, -ahead);
            Train(1f, 1f, 1f, 16f * Ez(1.0f, 1.5f, s)); Lady(1f, 24f, 0f); Glows();
            float u = Ez(1.2f, ATTACKS - 0.12f, s), on = Up((s - 1.12f) / 0.4f);
            disc.gameObject.SetActive(s > 1.12f); disc.SetPositionAndRotation(Path(u) + Vector3.up * 0.045f, Quaternion.Euler(0f, t * 34f, 0f)); disc.localScale = new Vector3(1f, 1f, 1f) * Mathf.Max(0.01f, on * Mathf.Lerp(0.75f, 1.15f, u));
            if (s > 1.2f && Mathf.Repeat(t * 22f, 1f) < 0.5f) { sparkle.transform.position = Path(u) + Vector3.up * 0.15f; sparkle.Emit(1); petal.transform.position = Path(u) + Vector3.up * 0.5f; petal.Emit(1); }
            Strewn(u, 1f);
            if (Cue(12, s > ATTACKS - 0.55f)) Go(bud, marks[0], 1f);
            Bud(Up((s - ATTACKS + 0.55f) / 0.5f), 1f);
            if (s < 0.72f) { eye = R(0.5f, 1.25f, 4.5f); look = R(0f, 1.15f, 0f); fov = 56f; }
            else if (s < 1.85f) { float e = Ez(0.72f, 1.85f, s); eye = R(HX, 1.05f - 0.25f * e, -4.7f - 0.4f * e); look = R(HX, 1.08f - 0.12f * e, 0f); fov = 54f; }
            else To(Ez(1.85f, ATTACKS, s) * 0.5f);
        }

        // What came up in its way.
        private void Strewn(float u, float k)
        {
            Vector3 along = marks[0] - R(HX, 0f, -0.95f); along.y = 0f; Vector3 sd = Vector3.Cross(Vector3.up, along.normalized);
            for (int i = 0; i < posies.Length; i++)
            {
                float at = 0.14f + 0.093f * i, up = Up((u - at) * 6f) * k; bool on = u > at && up > 0.02f; posies[i].gameObject.SetActive(on); if (!on) continue;
                posies[i].SetPositionAndRotation(Path(at) + sd * (i % 2 == 0 ? 0.62f : -0.58f) * (1f + 0.25f * Mathf.Sin(i * 2f)), Quaternion.Euler(4f * Mathf.Sin(t * 2f + i), i * 77f, 4f * Mathf.Cos(t * 1.7f + i))); posies[i].localScale = Vector3.one * (up * (0.9f + 0.25f * Mathf.Sin(i * 3f)));
            }
        }

        private void To(float e) { Vector3 sd = Vector3.Cross(Vector3.up, _to); eye = marks[0] - _to * (3.9f - 0.3f * e) + sd * (1.0f - 0.3f * e) + Vector3.up * (1.9f - 0.35f * e); look = marks[0] + Vector3.up * 0.95f - _to * (0.5f * (1f - e)); fov = 58f; }

        // The big one: how much of it's there; how shut it is.
        private void Bud(float k, float closed)
        {
            blossom.gameObject.SetActive(k > 0.02f); blossom.SetPositionAndRotation(marks[0] + Vector3.up * 0.02f, Quaternion.LookRotation(-_to)); blossom.localScale = Vector3.one * Mathf.Max(0.01f, k);
            for (int i = 0; i < 16; i++) { float a = Mathf.PI * 2f * (i % 8 + (i < 8 ? 0f : 0.5f)) / 8f, th = -(i < 8 ? 84f : 78f) * closed + (1f - closed) * 3f * Mathf.Sin(t * 2.2f + i); petals[i].localRotation = Quaternion.Euler(th * Mathf.Cos(a), 0f, -th * Mathf.Sin(a)); }
        }

        private void Blooms(float s)
        {
            if (Cue(13, true) || _n < 14) { _n = 14; Go(bloom, marks[0] + Vector3.up, 1f); petal.transform.position = marks[0] + Vector3.up; petal.Emit(46); sparkle.transform.position = marks[0] + Vector3.up; sparkle.Emit(30); }
            if (Cue(14, s > 0.65f)) { hearts.transform.position = marks[0] + Vector3.up * 1.8f; hearts.Emit(6); }
            Cock("Bow", 0.9f, HZ, -ahead); Train(1f, 1f, 1f, 16f); Lady(1f, 24f, 0f);
            float off = 1f - Ez(LANDS - 0.35f, LANDS - 0.03f, s);
            disc.gameObject.SetActive(off > 0.02f); disc.SetPositionAndRotation(marks[0] + Vector3.up * 0.045f, Quaternion.Euler(0f, t * 34f, 0f)); disc.localScale = Vector3.one * Mathf.Max(0.01f, (1.15f + 0.75f * Ez(0f, 0.5f, s)) * off);
            Strewn(1f, off); Bud(Mathf.Max(0.01f, off), 1f - Up(s / 0.75f));
            if (s < 1.7f && Mathf.Repeat(t * 14f, 1f) < 0.4f) { sparkle.transform.position = marks[0] + Vector3.up * 0.4f; sparkle.Emit(1); }
            To(0.5f + 0.5f * Ez(0f, LANDS, s));
        }

        private void Keeps(float s)
        {
            disc.gameObject.SetActive(false); blossom.gameObject.SetActive(false); for (int i = 0; i < posies.Length; i++) posies[i].gameObject.SetActive(false);
            if (Cue(15, s > 0.28f)) { Go(shut, cock.position + Vector3.up, 1f); fluff.transform.position = R(HX, 1.7f, -0.1f); fluff.Emit(12); }
            float open = 1f - Ez(0.26f, 0.56f, s), up = 1f - Ez(0.62f, 0.95f, s), fell = Mathf.Clamp01((s - 0.45f) / 1.15f), kept = Ez(1.60f, 1.62f, s);
            Train(Mathf.Max(0.02f, up), open, open, 0f);
            // The bit that came off: this way, that way, and down on her.
            if (s > 0.45f)
            {
                Vector3 hat = quill.parent.TransformPoint(_quillAt), from = R(0.05f, 2.25f, 0.05f), p = Vector3.Lerp(from, hat, fell) + _x * (0.34f * Mathf.Sin(fell * 11f) * (1f - fell)) + Vector3.up * (0.12f * Mathf.Cos(fell * 22f) * (1f - fell));
                quill.localScale = Vector3.one * Mathf.Max(0.001f, Ez(0.45f, 0.55f, s) * (1f + 0.35f * (1f - fell)));
                if (fell < 1f) { quill.position = p; quill.rotation = lady.rotation * Quaternion.Euler(30f * (1f - fell), 0f, 60f * Mathf.Cos(fell * 11f) * (1f - fell)); } else { quill.localPosition = _quillAt; quill.localRotation = Quaternion.Euler(0f, 0f, 9f * Mathf.Exp(-5f * (s - 1.6f)) * Mathf.Sin((s - 1.6f) * 24f)); }
            }
            float looks = Ez(1.66f, 1.80f, s) * (1f - Ez(1.98f, 2.08f, s)); Lady(1f, 24f * (1f - looks), -26f * looks + 14f * Mathf.Sin(Mathf.Clamp01((s - 2.12f) / 0.36f) * Mathf.PI * 2f) * (s < 2.48f ? 1f : 0f));
            if (Cue(16, s > 1.66f)) Go(hm, ladyHead.position, 1f);
            if (Cue(17, s > 2.30f)) { hearts.transform.position = R(HX, 1.9f, 0.1f); hearts.Emit(3); }
            if (Cue(18, s > 2.42f)) { Go(glad, cock.position + Vector3.up, 1f); fluff.transform.position = R(HX, 1.1f, 0.2f); fluff.Emit(6); }
            if (Cue(19, s > GOES - 0.5f)) motes.Stop();
            if (s < 1.35f) Cock("Wait", 0f, HZ, ahead); else if (s < 2.05f) Cock("Glad", 0.01f, HZ, ahead); else Cock("Glad", (s - 2.05f) / 1.5f, HZ, ahead);
            if (s < 0.98f) { eye = R(0.75f, 1.25f, 4.4f); look = R(0.30f, 1.12f, 0f); fov = 54f; }
            else if (s < 2.20f) { eye = R(0.98f, 1.12f, 1.45f); look = R(1.66f, 1.20f, -0.08f); fov = 48f; }
            else { float e = Ez(2.20f, GOES, s); eye = R(0.62f, 1.05f + 0.2f * e, 3.6f + 0.6f * e); look = R(0.42f, 1.02f, 0f); fov = 52f; }
        }

        // A minion's: the flower, without the garden.
        private void Sprig()
        {
            float k = Mathf.Clamp01(t / tHit), after = t - tHit;
            if (Cue(0, true)) Go(bud, home, 0.5f);
            if (after < 0f && Mathf.Repeat(t * 22f, 1f) < 0.5f) { petal.transform.position = Vector3.Lerp(home, marks[0], k) + Vector3.up * 0.6f; petal.Emit(1); sparkle.transform.position = petal.transform.position; sparkle.Emit(1); }
            if (Cue(1, after >= 0f)) { Go(bloom, marks[0], 0.5f); petal.transform.position = marks[0] + Vector3.up; petal.Emit(12); hearts.transform.position = marks[0] + Vector3.up * 1.6f; hearts.Emit(2); }
            Bud(0.62f * Up((t - tHit + 0.3f) / 0.25f) * (1f - Ez(0.42f, 0.58f, after)), 1f - Up(after / 0.3f));
        }
    }
}
