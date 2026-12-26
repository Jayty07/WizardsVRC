using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Stoke the Embers: the toad who minds the boiler (Tools/blender/spells/stoke_the_embers.py, Editor/Spells/StokeTheEmbersBuilder.cs).
    ///   arrival   a lid rattles, two eyes look out from under it, and it goes flying; up he hops
    ///   display   a coal, a coal, another coal: his tongue, the furnace, and every time the needle and the toad go up a bit
    ///   attack    he leans back; and the camera runs away along the floor from what comes out
    ///   result    whatever was smouldering on them goes off: pop, pop, pop, bang
    ///   exit      pardon; and he drops down the hole and the lid drops on top
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class StokeTheEmbers : UdonSharpBehaviour
    {
        public const int CARD = 108;
        public const float ARRIVES = 1.7f, ATTACKS = 1.9f, LANDS = 0.9f, GOES = 1.7f, QUICK = 0.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject cellarAndToad;
        public Transform toad, tongue, mouth, face, cellar, rim, lid, boiler, door, fire, needle, valve, pipes, heap, coal;
        public Animator moves;
        public Transform[] plates;
        public ParticleSystem furnace, wall, wallSmoke, cinders, spit, ring, leak, bang, bangEmbers;
        public AudioSource hear;
        public AudioClip lidDrop, croak, slurp, pump, belch, boom, hic;

        private Vector3 _r, _way;
        private int _cue;
        private float _far, _rattle, _fed;

        private Vector3 In(float x, float y, float z) { return home + _r * x + Vector3.up * y + ahead * z; }
        private float Curve(float v) { v = Mathf.Clamp01(v); return v * v * (3f - 2f * v); }
        private void Sound(AudioClip c, Vector3 p, float v, float pitch) { if (c == null) return; hear.transform.position = p; hear.pitch = pitch; hear.PlayOneShot(c, v); }
        // Dropped into place from above: clank, and it settles.
        private void Clank(Transform it, float from, float high, float leave)
        {
            float k = Mathf.Clamp01((t - from) / 0.22f);
            Vector3 p = it.localPosition;
            p.y = high * (1f - k * k) + (k >= 1f ? 0.05f * Mathf.Exp(-(t - from - 0.22f) * 14f) : 0f) - 3f * leave * leave;
            it.localPosition = p;
            bool up = t > from;
            it.localScale = up ? Vector3.one : Vector3.zero;
        }

        public void Open()
        {
            _r = Vector3.Cross(Vector3.up, ahead);
            _way = marks[0] - home; _way.y = 0f; _far = _way.magnitude; _way = _far > 0.1f ? _way / _far : ahead;
            _cue = 0; _rattle = 0f; _fed = 0f; roll = 0f;
            cellar.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            cellar.gameObject.SetActive(!small);
            toad.localScale = Vector3.one * (small ? 0.5f : 1f);
            toad.SetPositionAndRotation(small ? home : In(0f, 0f, -0.2f), Quaternion.LookRotation(ahead));
            coal.gameObject.SetActive(false);
            cellarAndToad.SetActive(true);
            moves.speed = 0f;
        }

        public void Shut() { cellarAndToad.SetActive(false); }

        public void Play()
        {
            if (small) { Tadpole(); return; }
            float go = Mathf.Clamp01((t - (tEnd - 0.42f)) / 0.4f);
            for (int i = 0; i < plates.Length; i++) Clank(plates[i], 0.02f + 0.018f * i, 1.1f, go * (0.35f + 0.03f * i));
            Clank(rim, 0f, 0.4f, go * 0.3f);
            Clank(pipes, 0.20f, 2.6f, go); Clank(boiler, 0.30f, 3.4f, go); Clank(heap, 0.42f, 2.4f, go);
            fire.localScale = new Vector3(1f, 1f + 0.25f * Mathf.Sin(t * 21f) + 0.15f * Mathf.Sin(t * 33f), 1f);
            float press = _fed + 0.03f * Mathf.Sin(t * 26f) * _fed;
            needle.localRotation = Quaternion.AngleAxis(110f - 200f * Mathf.Clamp01(press), needle.parent.InverseTransformDirection(boiler.TransformDirection(Quaternion.Euler(0f, 118f, 0f) * Vector3.forward)));
            valve.localRotation = Quaternion.Euler(0f, 0f, t * 40f + 200f * _fed);
            Lid();
            if (t < tShow) Pop();
            else if (t < tHold) Feed(t - tShow);
            else if (t < tGo) moves.Play("Hold", 0, ((t - tHold) / 1.8f) % 1f);
            else if (t < tHit) Belch(t - tGo);
            else Down(t - tHit);
            if (_rattle > 0f) { _rattle -= Time.deltaTime; eye.y += 0.05f * Mathf.Max(0f, _rattle) * Mathf.Sin(t * 97f); }
        }

        private void Lid()
        {
            // It lifts on his head; at 0.85 s it's off, over and over, and comes down behind him; at the end it's back.
            float a = Mathf.Clamp01(t / tShow), up = 0f, z = 0f, tip = 0f;
            if (a < 0.44f) { up = 0.16f * Curve(a / 0.14f) + 0.012f * Mathf.Sin(t * 60f) * (1f - Curve((a - 0.05f) / 0.1f)); tip = 3f * Mathf.Sin(t * 50f) * (1f - Curve(a / 0.12f)); }
            else { float f = Mathf.Clamp01((a - 0.44f) / 0.40f); up = 0.16f * (1f - f) + 6.4f * f * (1f - f); z = -1.18f * f; tip = -720f * f; }
            float back = Mathf.Clamp01((t - (tEnd - 0.62f)) / 0.24f);
            if (back > 0f) { up = 1.4f * back * (1f - back) * 2f; z = -1.18f * (1f - back); tip = -720f + 360f * back; }
            Vector3 p = lid.localPosition; p.y = 0.07f + up; p.z = -0.64f + z; lid.localPosition = p;
            lid.localRotation = Quaternion.Euler(tip, 0f, 0f);
            float d = Mathf.Clamp01((t - tShow - 0.3f) / 0.25f) - Mathf.Clamp01((t - tShow - 3.15f) / 0.2f);
            door.localRotation = Quaternion.Euler(0f, -118f * Curve(d), 0f);
            if (d > 0.5f) furnace.Play(); else furnace.Stop();
        }

        private void Pop()
        {
            float k = t / tShow;
            moves.Play("Pop", 0, k * 0.999f);
            if (_cue == 0) { _cue = 1; leak.Play(); Sound(lidDrop, home, 0.35f, 1.5f); }
            if (_cue == 1 && k > 0.30f) { _cue = 2; Sound(croak, home, 0.5f, 1.2f); }
            if (_cue == 2 && k > 0.52f) { _cue = 3; Sound(pump, home, 0.8f, 1.3f); }
            if (_cue == 3 && k > 0.85f) { _cue = 4; _rattle = 0.4f; Sound(lidDrop, In(0f, 0f, -1.6f), 1f, 1f); }
            float e = Curve((k - 0.42f) / 0.3f);
            eye = In(0.35f + 0.6f * e, 0.24f + 0.55f * e, 1.55f + 1.55f * e); look = In(0f, 0.28f + 0.55f * e, -0.2f); fov = 52f;
        }

        private void Feed(float s)
        {
            float k = s / 5f;
            moves.Play("Feed", 0, k * 0.999f);
            for (int i = 0; i < 3; i++)
            {
                float a = 1.0f + 0.85f * i;
                if (_cue == 4 + i && s > a - 0.12f) { _cue++; Sound(slurp, mouth.position, 1f, 1f + 0.08f * i); }
                if (s > a && s < a + 0.25f)
                {
                    // The coal comes home on the end of it.
                    if (!coal.gameObject.activeSelf) { coal.gameObject.SetActive(true); cinders.transform.position = In(-1.05f, 0.62f, 0.66f); cinders.Emit(8); }
                    coal.position = Vector3.Lerp(In(-1.05f, 0.62f, 0.66f), mouth.position, Curve((s - a) / 0.22f));
                }
                if (s > a + 0.25f && s < a + 0.4f && coal.gameObject.activeSelf) coal.gameObject.SetActive(false);
                if (s > a + 0.45f) _fed = Mathf.Max(_fed, Mathf.Min(0.28f * (i + 1), 0.28f * i + (s - a - 0.45f) * 1.2f));
            }
            if (_cue == 7 && s > 3.7f) { _cue = 8; Sound(pump, In(0f, 1f, -0.5f), 1f, 1f); }
            if (_cue == 8 && s > 4.2f) { _cue = 9; Sound(pump, In(0f, 1f, -0.5f), 1f, 1.15f); }
            if (s > 3.8f) _fed = Mathf.Min(1.05f, _fed + Time.deltaTime * 0.25f);
            if (s < 0.95f) { eye = In(1.75f, 1.05f, 1.75f); look = In(-0.55f, 0.65f, 0.15f); fov = 52f; }
            else if (s < 1.8f) { eye = In(-0.18f, 0.46f, 1.62f); look = In(0.02f, 0.72f, 0f); fov = 60f; }                                    // from the floor, before it
            else if (s < 2.65f) { eye = In(-1.05f, 1.32f, -0.55f); look = boiler.position + Vector3.up * 1.05f; fov = 44f; }                                   // the needle
            else if (s < 3.55f) { eye = In(0.35f, 1.10f, 1.95f); look = In(-0.05f, 0.70f, -0.1f); fov = 42f; }
            else { float q = Curve((s - 3.55f) / 1.45f); eye = In(1.35f - 0.75f * q, 0.42f, 2.45f + 0.35f * q); look = In(0f, 0.72f + 0.1f * q, -0.2f); fov = 50f - 6f * q; }
        }

        private void Belch(float s)
        {
            float k = s / ATTACKS, f = Mathf.Clamp01((k - 0.40f) / 0.58f);
            moves.Play("Belch", 0, k * 0.999f);
            _fed = Mathf.Max(0f, 1.05f - f * 1.1f);
            if (_cue < 10) { _cue = 10; Sound(pump, mouth.position, 1f, 0.8f); }
            if (_cue == 10 && k > 0.39f) { _cue = 11; _rattle = 1.2f; Sound(belch, mouth.position, 1f, 1f); spit.Play(); wall.Play(); wallSmoke.Play(); }
            if (_cue == 11 && k > 0.90f) { _cue = 12; spit.Stop(); }
            Vector3 front = home + _way * (0.9f + (_far - 1.0f) * f) + Vector3.up * 0.12f;
            wall.transform.SetPositionAndRotation(front, Quaternion.LookRotation(Vector3.up, _way));
            wallSmoke.transform.position = front + Vector3.up * 0.8f - _way * 0.5f;
            if (k < 0.40f) { eye = In(1.75f, 0.62f, 2.05f); look = In(0f, 0.85f, -0.1f); fov = 46f; roll = -6f * Curve(k * 2.5f); }
            else
            {
                roll = 0f;
                eye = home + _way * Mathf.Min(_far - 0.4f, 2.6f + (_far - 1.2f) * f * 0.95f) + Vector3.Cross(Vector3.up, _way) * 0.85f + Vector3.up * 0.30f; look = Vector3.Lerp(front + Vector3.up * 0.5f, toad.position + Vector3.up * 0.8f, 0.35f * (1f - f)); fov = 66f;
            }
        }

        private void Down(float s)
        {
            Vector3 at = marks[0] + Vector3.up * girth;
            if (_cue < 13)
            {
                _cue = 13; wall.Stop(); wallSmoke.Stop(); spit.Stop(); Sound(boom, at, 1f, 1f);
            }
            // (Three little ones and the big one, as it's heard.)
            for (int i = 0; i < 4; i++)
                if (_cue == 13 + i && s >= 0.087f * i)
                {
                    _cue++;
                    Vector3 p = i == 3 ? at : at + Quaternion.Euler(0f, 130f * i, 0f) * _way * (0.5f * girth) + Vector3.up * (0.3f * i - 0.3f);
                    bang.transform.position = p; bang.Emit(i == 3 ? 46 : 9); bangEmbers.transform.position = p; bangEmbers.Emit(i == 3 ? 70 : 10);
                    _rattle = i == 3 ? 1.5f : 0.4f;
                }
            if (s < LANDS)
            {
                moves.Play("Belch", 0, 0.999f);
                eye = marks[0] - _way * (2.5f * girth) + Vector3.Cross(Vector3.up, _way) * (1.5f * girth) + Vector3.up * (0.85f + 0.4f * s); look = at; fov = 54f;
                return;
            }
            float k = Mathf.Clamp01((s - LANDS) / GOES);
            moves.Play("Hop", 0, k * 0.999f);
            if (_cue == 17 && k > 0.17f) { _cue = 18; Sound(hic, mouth.position, 1f, 1f); ring.transform.SetPositionAndRotation(mouth.position, Quaternion.LookRotation(ahead + Vector3.up * 0.6f)); ring.Emit(16); }
            if (_cue == 18 && k > 0.50f) { _cue = 19; Sound(pump, home, 0.6f, 1.4f); }
            if (_cue == 19 && t > tEnd - 0.40f) { _cue = 20; leak.Stop(); _rattle = 0.5f; Sound(lidDrop, home, 1f, 1f); }
            eye = In(-0.55f, 0.95f - 0.25f * k, 2.55f); look = In(0f, 0.75f - 0.3f * Curve((k - 0.5f) / 0.3f), -0.2f); fov = 48f;
        }

        // A minion's: a toadlet and one good mouthful.
        private void Tadpole()
        {
            float k = Mathf.Clamp01(t / tHit);
            moves.Play("Belch", 0, Mathf.Lerp(0.15f, 0.92f, k));
            toad.localScale = Vector3.one * (0.5f * Mathf.Min(1f, t * 7f) * (1f - Curve((t - tHit - 0.2f) / 0.3f)));
            float f = Mathf.Clamp01((k - 0.35f) / 0.65f);
            if (_cue == 0 && k > 0.35f) { _cue = 1; wall.Play(); Sound(belch, home, 0.6f, 1.6f); }
            wall.transform.SetPositionAndRotation(home + _way * (_far - 0.6f) * f + Vector3.up * 0.1f, Quaternion.LookRotation(Vector3.up, _way));
            if (_cue == 1 && t >= tHit) { _cue = 2; wall.Stop(); Vector3 at = marks[0] + Vector3.up * girth; bang.transform.position = at; bang.Emit(24); bangEmbers.transform.position = at; bangEmbers.Emit(26); Sound(boom, at, 0.6f, 1.3f); }
        }
    }
}
