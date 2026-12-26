using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Smoldering Brand: a badger smith and his smithy (Tools/blender/spells/smoldering_brand.py, Editor/Spells/SmolderingBrandBuilder.cs).
    ///   arrival   seen from inside his forge, through the fire: he reaches in and hauls the iron out
    ///   display   three blows on it, and every blow is a cut; then he whirls it alight round his head and the camera goes round with it
    ///   attack    up it goes, end over end; he bats it with his hammer, and the camera flies behind it
    ///   result    it stands in the ground before them, and his mark burns under them
    ///   exit      into the barrel with the hammer: steam, and nothing left behind it
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SmolderingBrand : UdonSharpBehaviour
    {
        public const int CARD = 101;
        public const float ARRIVES = 2.0f, ATTACKS = 2.1f, LANDS = 1.1f, GOES = 1.5f, QUICK = 1.0f;

        // The cue (SpellCinematic sets these, then calls Open, Play every frame, and Shut).
        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        // Where its camera is (SpellCinematic reads these).
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject all;
        public Transform smith, tip, iron, hammer;
        public Animator acts;
        public Transform smithy, forge, fire, bellows, stand, anvil, barrel, rack, block;
        public Transform[] flags, hung;
        public Transform brand, scar;
        public ParticleSystem coals, blow, scale, alight, tail, burst, burn, smoke, steam;
        public AudioSource sound;
        public AudioClip huff, clang, ting, stuck, hiss;

        private Vector3 _side, _tossed, _met, _to, _way;
        private int _cue;
        private float _jolt;

        private Vector3 At(float x, float y, float z) { return home + _side * x + Vector3.up * y + ahead * z; }
        private float Part(float a, float b) { return Mathf.Clamp01((t - a) / (b - a)); }
        private float Soft(float x) { return x * x * (3f - 2f * x); }
        // Up out of the floor, a little past where it belongs, and down on it.
        private float Up(float from, float over) { float x = Part(from, from + 0.42f); return Mathf.LerpUnclamped(-over, 0f, 1f - Mathf.Pow(1f - x, 3f) * Mathf.Cos(x * 4.4f)); }
        private void Say(AudioClip c, Vector3 at, float loud, float pitch) { if (c == null) return; sound.transform.position = at; sound.pitch = pitch; sound.PlayOneShot(c, loud); }
        private void Burn(ParticleSystem p, bool on) { if (on) p.Play(); else p.Stop(); }

        public void Open()
        {
            _side = Vector3.Cross(Vector3.up, ahead);
            _to = marks[0] + Vector3.up * (0.95f * girth);
            _way = marks[0] - home; _way.y = 0f; _way.Normalize();
            _met = At(0.05f, 1.35f, 0.85f);
            _cue = 0; _jolt = -9f; roll = 0f;
            smithy.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            smithy.gameObject.SetActive(!small);
            smith.localScale = Vector3.one * (small ? 0.5f : 1f);
            brand.gameObject.SetActive(false); scar.gameObject.SetActive(false);
            iron.localScale = Vector3.one;
            all.SetActive(true);
            acts.speed = 0f;
        }

        public void Shut()
        {
            all.SetActive(false);
        }

        public void Play()
        {
            if (small) { Small(); return; }
            Place();
            if (t < tShow) Arrive();
            else if (t < tHold) Beat(t - tShow);
            else if (t < tGo) { acts.Play("Wait", 0, ((t - tHold) / 2.4f) % 1f); Stand(0f); }
            else if (t < tHit) Bat(t - tGo);
            else if (t < tHit + LANDS) Mark(t - tHit);
            else Quench(t - tHit - LANDS);
            float j = 0.10f * Mathf.Exp(-(t - _jolt) * 7f);
            if (j > 0.002f) eye += new Vector3(Mathf.Sin(t * 83f), Mathf.Sin(t * 67f + 1f), Mathf.Sin(t * 59f + 2f)) * j;
        }

        /// <summary>The smithy comes up a piece at a time, the forge first; and goes back down the other way round.</summary>
        private void Place()
        {
            float gone = Part(tEnd - 0.55f, tEnd - 0.05f); gone = gone * gone * 3.4f;
            forge.localPosition = Vec(forge, Up(-0.30f, 3f) - gone);
            for (int i = 0; i < flags.Length; i++) flags[i].localPosition = Vec(flags[i], Up(0.03f + 0.035f * i, 0.5f) - gone * 0.2f);
            anvil.localPosition = Vec(anvil, Up(0.22f, 1.1f) - gone);
            barrel.localPosition = Vec(barrel, Up(0.34f, 1f) - gone);
            block.localPosition = Vec(block, Up(0.44f, 0.9f) - gone);
            stand.localPosition = Vec(stand, Up(0.10f, 1.5f) - gone);
            rack.localPosition = Vec(rack, Up(0.52f, 2.6f) - gone);
            float pump = t < tShow ? Mathf.Sin(t * 7f) : Mathf.Sin(t * 2.2f);
            bellows.localRotation = Quaternion.Euler(-7f + 9f * pump, 0f, 0f);
            float leap = Mathf.Lerp(0.45f, 1f, Part(1f, 1.3f)) * (1f + 0.16f * Mathf.Sin(t * 19f) + 0.3f * Mathf.Max(0f, pump)) + 1.7f * Mathf.Exp(-Mathf.Pow((t - 1.05f) * 8f, 2f));
            fire.localScale = new Vector3(1f, leap, 1f);
            float ring = 16f * Mathf.Exp(-(t - _jolt) * 1.6f);
            for (int i = 0; i < hung.Length; i++) hung[i].localRotation = Quaternion.Euler((2f + ring) * Mathf.Sin(t * (4.6f + 0.5f * i) + i), 0f, 0.6f * ring * Mathf.Sin(t * 5.2f + 2f * i));
        }

        private Vector3 Vec(Transform p, float y) { return new Vector3(p.localPosition.x, y, p.localPosition.z); }

        private void Stand(float turn) { smith.SetPositionAndRotation(home, Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, turn, 0f)); }

        private void Arrive()
        {
            float k = Part(0.15f, tShow);
            acts.Play("Stoke", 0, k * 0.999f);
            // He stands to the forge, and swings round from it to the anvil.
            float swing = Soft(Part(1.05f, 1.65f));
            smith.SetPositionAndRotation(Vector3.Lerp(At(-0.62f, 0f, 0.15f), home, swing) + Vector3.up * Up(0.08f, 2.4f), Quaternion.LookRotation(Vector3.Slerp(-_side, ahead, swing)));
            Burn(coals, true);
            if (_cue == 0) { _cue = 1; Say(huff, forge.position + Vector3.up, 0.9f, 1f); }
            if (_cue == 1 && t > 0.9f) { _cue = 2; blow.transform.position = At(-1.5f, 1.05f, 0.15f); blow.Emit(30); scale.transform.position = blow.transform.position; scale.Emit(40); Say(huff, forge.position + Vector3.up, 1f, 1.3f); }
            if (t < 1.16f)
            {
                eye = At(-2.10f + 0.10f * t, 1.40f, 0.15f); look = At(0f, 1.05f, 0.12f); fov = 68f - 6f * t;
            }
            else
            {
                float e = Soft(Part(1.16f, tShow));
                eye = At(1.75f - 0.25f * e, 0.50f + 0.35f * e, 2.95f - 0.45f * e); look = At(-0.35f + 0.3f * e, 1.25f, 0.2f); fov = 46f;
            }
        }

        private void Beat(float s)
        {
            acts.Play("Beat", 0, s / 5.001f);
            Stand(0f);
            Vector3 top = At(0.02f, 0.88f, 0.92f);
            for (int i = 0; i < 3; i++)
            {
                if (_cue != 2 + i || s < 0.80f + 0.65f * i) continue;
                _cue++;
                _jolt = t;
                blow.transform.position = top; scale.transform.position = top;
                blow.Emit(50 + 45 * i); scale.Emit(16 + 14 * i);
                Say(clang, top, 0.8f + 0.1f * i, 0.94f + 0.09f * i);
            }
            Burn(alight, s > 2.7f && s < 4.75f);
            if (_cue == 5 && s > 2.75f) { _cue = 6; Say(huff, tip.position, 1f, 0.8f); }
            if (s < 0.80f) { eye = At(0.95f, 1.02f, 2.25f - 0.25f * s); look = At(0f, 1.05f, 0.7f); fov = 48f; }
            else if (s < 1.45f) { eye = At(-0.95f, 2.25f, -1.05f); look = At(0.12f, 0.75f, 1.35f); fov = 58f; }
            else if (s < 2.10f) { eye = At(-0.42f, 0.30f, 2.20f); look = At(0.02f, 1.30f, 0.35f); fov = 62f; }
            else if (s < 2.70f) { eye = At(3.05f, 1.15f, 1.05f); look = At(-0.1f, 1.10f, 0.45f); fov = 42f; }
            else
            {
                // Round him with it.
                float e = Part(tShow + 2.7f, tHold), a = Mathf.Lerp(100f, -28f, Soft(e)) * Mathf.Deg2Rad, r = Mathf.Lerp(3.5f, 2.75f, e);
                eye = At(Mathf.Sin(a) * r, Mathf.Lerp(0.55f, 1.5f, e), Mathf.Cos(a) * r); look = At(0f, Mathf.Lerp(1.5f, 1.72f, e), 0f); fov = Mathf.Lerp(54f, 44f, e);
            }
        }

        private void Bat(float s)
        {
            acts.Play("Bat", 0, s / 2.101f);
            Stand(0f);
            Burn(alight, false);
            if (s < 0.42f) _tossed = tip.position;
            else if (iron.localScale.x > 0.5f) { iron.localScale = Vector3.zero; brand.localScale = Vector3.one; brand.gameObject.SetActive(true); tail.Play(); Say(huff, _tossed, 0.7f, 1.5f); }
            float up = Mathf.Clamp01((s - 0.42f) / 0.63f), fly = Mathf.Clamp01((s - 1.05f) / 1.05f);
            if (s >= 1.05f && _cue < 7) { _cue = 7; _jolt = t; blow.transform.position = _met; blow.Emit(120); scale.transform.position = _met; scale.Emit(30); Say(ting, _met, 1f, 1f); }
            Vector3 p = fly > 0f ? Vector3.Lerp(_met, _to, fly) + Vector3.up * (1.1f * fly * (1f - fly)) : Vector3.Lerp(_tossed, _met, up) + Vector3.up * (7.4f * up * (1f - up));
            brand.SetPositionAndRotation(p, Quaternion.LookRotation(_way) * Quaternion.Euler(fly > 0f ? s * 1500f : 200f + up * 520f, 0f, 0f));
            tail.transform.position = p;
            if (s < 0.62f)
            {
                // Down past it as it comes up at the lens.
                eye = At(0.75f, 4.6f, 1.25f); look = Vector3.Lerp(At(0f, 1.2f, 0.3f), p, 0.5f); fov = 56f; roll = 9f;
            }
            else if (s < 1.13f) { roll = 0f; eye = At(1.55f, 1.05f, 2.75f); look = Vector3.Lerp(At(0f, 1.45f, 0.4f), p, 0.35f); fov = 50f; }
            else
            {
                float back = Mathf.Lerp(1.5f, 2.6f, fly);
                eye = p - _way * (back * Mathf.Lerp(0.2f, 1f, Mathf.Clamp01(fly * 3f))) + Vector3.up * (0.45f + 0.5f * fly) + _side * Mathf.Lerp(1.7f, 0.3f, Mathf.Clamp01(fly * 2.2f)); look = Vector3.Lerp(p, _to, 0.5f); fov = 58f - 10f * fly; roll = 5f * Mathf.Sin(fly * 3.1f);
            }
        }

        private void Mark(float s)
        {
            acts.Play("Bat", 0, 0.999f);
            Vector3 foot = marks[0];
            if (_cue < 8)
            {
                _cue = 8; _jolt = t;
                tail.Stop();
                brand.SetPositionAndRotation(foot - _way * (0.95f * girth) + Vector3.up * 0.55f, Quaternion.LookRotation(Vector3.down + _way * 0.35f, _way));
                scar.SetPositionAndRotation(foot + Vector3.up * 0.03f, Quaternion.LookRotation(_way));
                scar.gameObject.SetActive(true);
                burst.transform.position = _to; burst.Emit(70);
                burn.transform.position = foot + Vector3.up * 0.1f; burn.Play(); smoke.transform.position = burn.transform.position; smoke.Play();
                Say(stuck, _to, 1f, 1f);
            }
            float w = 1f - Mathf.Exp(-s * 9f);
            scar.localScale = new Vector3(w, 1f, w) * (1.15f * girth);
            eye = foot - _way * (2.7f * girth) + _side * (1.7f * girth) + Vector3.up * (0.45f + 0.5f * s); look = foot + Vector3.up * (0.95f * girth); fov = 52f - 5f * s; roll = 0f;
        }

        private void Quench(float s)
        {
            float k = Mathf.Clamp01(s / GOES);
            acts.Play("Quench", 0, k * 0.999f);
            float drop = Part(tEnd - 0.5f, tEnd - 0.05f);
            smith.SetPositionAndRotation(home + Vector3.down * (drop * drop * 2.6f), Quaternion.LookRotation(ahead));
            if (_cue < 9) { _cue = 9; burn.Stop(); smoke.Stop(); }
            scar.localScale = new Vector3(1f, 1f, 1f) * (1.15f * girth * (1f - Soft(Mathf.Clamp01(s / 0.8f))));
            if (s > 0.8f) { scar.gameObject.SetActive(false); brand.gameObject.SetActive(false); }
            if (_cue == 9 && s > 0.86f) { _cue = 10; steam.transform.position = At(1.42f, 0.7f, 0.42f); steam.Emit(46); Say(hiss, steam.transform.position, 1f, 1f); }
            if (t > tEnd - 0.45f) coals.Stop();
            eye = At(2.75f - 0.2f * s, 1.45f, 1.95f); look = At(0.55f, 1.05f, 0.15f); fov = 50f;
        }

        /// <summary>A minion's: no smithy and no camera. He pops up half as high, and bats one at them.</summary>
        private void Small()
        {
            float s = t, hit = tHit;
            Vector3 p = home + Vector3.up * 0.7f;
            smith.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            smith.localScale = Vector3.one * (0.5f * Mathf.Min(1f, s * 6f) * (1f - Soft(Part(tEnd - 0.25f, tEnd))));
            acts.Play("Bat", 0, Mathf.Clamp(0.38f + 0.40f * s, 0f, 0.999f));
            iron.localScale = Vector3.zero;
            if (s > 0.28f && s < hit)
            {
                if (_cue < 1) { _cue = 1; brand.gameObject.SetActive(true); brand.localScale = Vector3.one * 0.6f; tail.Play(); blow.transform.position = p; blow.Emit(30); Say(ting, p, 0.7f, 1.2f); }
                float f = (s - 0.28f) / (hit - 0.28f);
                brand.SetPositionAndRotation(Vector3.Lerp(p, _to, f) + Vector3.up * (1.2f * f * (1f - f)), Quaternion.LookRotation(_way) * Quaternion.Euler(s * 1500f, 0f, 0f));
                tail.transform.position = brand.position;
            }
            if (s >= hit && _cue < 2) { _cue = 2; tail.Stop(); brand.gameObject.SetActive(false); burst.transform.position = _to; burst.Emit(40); burn.transform.position = marks[0] + Vector3.up * 0.1f; burn.Emit(20); Say(stuck, _to, 0.7f, 1.2f); }
        }
    }
}
