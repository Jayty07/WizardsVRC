using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Winter's Bastion: somebody's home (Tools/blender/spells/winters_bastion.py, Editor/Spells/WintersBastionBuilder.cs).
    ///   arrival   it gets dark, and a hill comes up under the snow, with a village on it, and a castle over that. The windows light one by one, on a
    ///             tune; the last two of them are eyes
    ///   display   it looks about; yawns; gets its towers under it and stands up; shakes the snow off its roofs; beats on its own walls till the bell
    ///             goes; and bellows. The village would like some sleep
    ///   attack    the windows go out again one after another, all the light going the same way; the drawbridge drops; and there it all is
    ///   result    a little fort of ice, with flags on, round whoever it was
    ///   exit      it sits. The lights go out, the eyes last. It snows until there's only a hill
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class WintersBastion : UdonSharpBehaviour
    {
        public const int CARD = 121;
        public const float ARRIVES = 2.8f, ATTACKS = 2.8f, LANDS = 1.3f, GOES = 2.9f, QUICK = 0.8f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject world;
        public Transform castle, throat, beacon, eyeL, eyeR, hill, mound, fence, cover, ray, fort, walls;
        public Transform[] panes, houses, lights, pines, towers;
        public Animator stirs;
        public Renderer sky;
        public ParticleSystem snowing, shaken, dust, sparks, breath, spray, birds, twinkle, chimneys;
        public AudioSource ears, hum;
        public AudioClip tune, heave, stone, dong, shake, chain, yawn, bellow, flock, fill, beam, fortUp, settle;

        private Material _dark;
        private Vector3 _right, _aim, _line;
        private Vector3[] _houseAt = new Vector3[6], _pineAt = new Vector3[10], _towerAt = new Vector3[4];
        private int _did, _lit;
        private float _jar, _jarAt;
        private bool _once;
        private int[] _order = new int[] { 7, 9, 2, 3, 8, 10, 0, 1, 4, 5, 6 };       // (the towers' first, then across, then up)

        private Vector3 V(float x, float y, float z) { return home + _right * x + Vector3.up * y + ahead * z; }
        private float Ramp(float from, float to, float at) { float x = Mathf.Clamp01((at - from) / (to - from)); return x * x * (3f - 2f * x); }
        private float Spring(float x) { x = Mathf.Clamp01(x); return 1f - Mathf.Exp(-6f * x) * Mathf.Cos(x * 11f) * (1f - x); }
        private bool Do(int which, bool now) { if (_did != which || !now) return false; _did++; return true; }
        private void Ring(AudioClip c, Vector3 at, float loud) { if (c == null) return; ears.transform.position = at; ears.PlayOneShot(c, loud); }
        private void Jar(float how) { _jar = how; _jarAt = t; }

        public void Open()
        {
            _right = Vector3.Cross(Vector3.up, ahead);
            _aim = marks[0] + Vector3.up * (1.1f * girth);
            _line = marks[0] - home; _line.y = 0f; _line.Normalize();
            if (!_once)
            {
                _once = true;
                for (int i = 0; i < 6; i++) _houseAt[i] = houses[i].localPosition;
                for (int i = 0; i < 10; i++) _pineAt[i] = pines[i].localPosition;
                for (int i = 0; i < 4; i++) _towerAt[i] = towers[i].localPosition;
            }
            if (_dark == null) _dark = sky.material;
            _did = 0; _lit = 0; _jar = 0f; _jarAt = -10f; roll = 0f;
            hill.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            hill.gameObject.SetActive(!small);
            castle.gameObject.SetActive(false);
            cover.localScale = Vector3.one * 0.001f;
            ray.gameObject.SetActive(false);
            fort.gameObject.SetActive(false);
            sky.gameObject.SetActive(!small); sky.transform.position = home;
            for (int i = 0; i < panes.Length; i++) panes[i].localScale = Vector3.zero;
            eyeL.localScale = Vector3.zero; eyeR.localScale = Vector3.zero;
            stirs.speed = 0f;
            world.SetActive(true);
        }

        public void Shut() { world.SetActive(false); }

        public void Play()
        {
            if (small) { Flash(); return; }
            Village();
            float up = t < tShow ? -4.5f * (1f - Ramp(0.35f, 1.15f, t)) : 0f;
            float sinks = 4.8f * Ramp(tEnd - 0.40f, tEnd, t);
            hill.position = home + Vector3.down * sinks;
            float wobble = t < 1.2f && t > 0.35f ? 0.012f * Mathf.Sin(t * 70f) : 0f;
            Quaternion facing = Quaternion.LookRotation(t > tHold && t < tHit + LANDS ? Vector3.Slerp(ahead, _line, Ramp(tHold, tHold + 0.3f, t)) : ahead);
            castle.SetPositionAndRotation(home + Vector3.up * (0.24f + up - sinks) + _right * wobble, facing);
            if (t < tShow) Appears();
            else if (t < tHold) Rises(t - tShow);
            else if (t < tGo) stirs.Play("Wait", 0, ((t - tHold) / 2.8f) % 1f);
            else if (t < tHit) Beams(t - tGo);
            else if (t < tHit + LANDS) Stands(t - tHit);
            else Sleeps((t - tHit - LANDS) / GOES);
            float j = _jar * Mathf.Exp(-(t - _jarAt) * 7f);
            eye += Vector3.up * (j * Mathf.Sin(t * 59f)) + _right * (0.6f * j * Mathf.Sin(t * 47f));
        }

        private void Village()
        {
            float late = Ramp(tEnd - 0.5f, tEnd - 0.05f, t);
            _dark.SetColor("_Color", new Color(0.04f, 0.07f, 0.20f, 0.72f * Ramp(0f, 0.6f, t) * (1f - late)));
            float g = Ramp(0f, 0.5f, t);
            mound.localScale = new Vector3(0.05f + 0.95f * g, Mathf.Max(0.02f, g), 0.05f + 0.95f * g);
            fence.localPosition = Vector3.down * (0.6f * (1f - Ramp(0.3f, 0.7f, t)));
            float hop = Mathf.Max(0f, _jar * Mathf.Exp(-(t - _jarAt) * 6f) * Mathf.Abs(Mathf.Sin((t - _jarAt) * 20f))) * 1.4f;
            for (int i = 0; i < 6; i++)
            {
                houses[i].localPosition = _houseAt[i] + Vector3.up * (-0.5f * (1f - Spring((t - 0.32f - 0.06f * i) / 0.4f)) + hop * (0.7f + 0.3f * Mathf.Sin(i * 3f)));
                float on = t > 0.75f + 0.05f * i && t < tEnd - 0.95f + 0.06f * i ? 1f : 0f;
                if (t > tShow + 3.4f && t < tShow + 5.2f && Mathf.Sin(t * 13f + i * 2.1f) > 0.55f) on = 0f;      // (you can see them at the switch)
                lights[i].localScale = Vector3.one * Mathf.Max(0.01f, on);
            }
            for (int i = 0; i < 10; i++)
            {
                float u = Spring((t - 0.25f - 0.045f * i) / 0.45f);
                pines[i].localPosition = _pineAt[i] + Vector3.up * (hop * 0.6f);
                pines[i].localScale = Vector3.one * Mathf.Max(0.01f, u);
                pines[i].localRotation = Quaternion.Euler(3f * Mathf.Sin(t * 1.3f + i) + 40f * hop, 0f, 3f * Mathf.Sin(t * 1.1f + 2f * i));
            }
        }

        private void Light(int i, float size)
        {
            panes[i].localScale = Vector3.one * size;
            if (size > 0.5f) { twinkle.transform.position = panes[i].position + castle.forward * 0.05f; twinkle.Emit(1); }
        }

        private void Appears()
        {
            if (Do(0, true)) { snowing.Play(); chimneys.Play(); }
            if (Do(1, t > 0.32f)) { castle.gameObject.SetActive(true); Ring(heave, home, 1f); }
            if (Do(2, t > 0.8f)) { dust.transform.position = V(0f, 0.3f, 0.2f); dust.Emit(20); }
            if (Do(3, t > 1.13f)) { Ring(stone, home, 0.8f); Jar(0.03f); }
            if (Do(4, t > 1.17f)) { hum.transform.position = V(0f, 1.5f, 0.5f); hum.PlayOneShot(tune, 1f); }
            stirs.Play("Rise", 0, 0f);
            while (_lit < panes.Length && t > 1.18f + 0.115f * _lit) { Light(_order[_lit], 1f); _lit++; }
            if (Do(5, t > 2.60f)) { eyeL.localScale = Vector3.one; eyeR.localScale = Vector3.one; }
            if (t < 1.15f) { float e = Ramp(0f, 1.15f, t); eye = V(0.55f, 0.55f + 0.25f * e, 3.9f - 0.2f * e); look = V(-0.05f, 0.55f + 1.0f * e, 0.2f); fov = 58f; }
            else { float e = Ramp(1.15f, 2.7f, t); eye = V(0.55f - 0.45f * e, 0.80f + 0.35f * e, 3.7f - 0.5f * e); look = V(0f, 1.55f, 0.2f); fov = 56f - 6f * e; }
        }

        private void Rises(float s)
        {
            stirs.Play("Rise", 0, s / 5.001f);
            if (Do(6, s > 0.68f)) { Ring(yawn, throat.position, 1f); Ring(chain, throat.position, 0.6f); }
            if (s > 0.75f && s < 1.2f) { breath.transform.SetPositionAndRotation(throat.position, Quaternion.LookRotation(ahead + Vector3.up * 0.25f)); breath.Emit(1); }
            if (Do(7, s > 1.5f)) { Ring(heave, home, 1f); Jar(0.03f); dust.transform.position = V(0f, 0.3f, 0.1f); dust.Emit(26); }
            if (Do(8, s > 2.35f)) { Ring(stone, home, 1f); Jar(0.05f); }
            if (Do(9, s > 2.52f)) { Ring(shake, V(0f, 2.5f, 0f), 1f); }
            if (s > 2.52f && s < 3.0f) { shaken.transform.position = castle.position + Vector3.up * 2.6f; shaken.Emit(5); }
            for (int i = 0; i < 4; i++)
                if (Do(10 + i, s > (i == 0 ? 3.175f : i == 1 ? 3.375f : i == 2 ? 3.575f : 3.75f))) { Ring(stone, V(0f, 1.6f, 0.6f), 1f); Ring(dong, beacon.position, 0.55f + 0.15f * i); Jar(0.05f); dust.transform.position = V(i % 2 == 0 ? 0.45f : -0.45f, 1.5f, 0.75f); dust.Emit(7); }
            if (Do(14, s > 3.98f)) { Ring(chain, throat.position, 1f); hum.transform.position = throat.position; hum.PlayOneShot(bellow, 1f); Ring(flock, V(0f, 3f, 0f), 1f); birds.transform.position = V(0f, 3.2f, 0f); birds.Emit(16); shaken.transform.position = castle.position + Vector3.up * 2.6f; shaken.Emit(30); }
            if (s > 3.98f && s < 4.6f) { Jar(0.022f); breath.transform.SetPositionAndRotation(throat.position, Quaternion.LookRotation(ahead + Vector3.up * 0.35f)); breath.Emit(3); }
            roll = 0f;
            if (s < 0.62f) { eye = V(0.42f, 1.95f, 2.75f); look = V(0f, 1.62f, 0.5f); fov = 40f; }
            else if (s < 1.45f) { float e = Ramp(0.62f, 1.45f, s); eye = V(0.12f, 0.52f, 3.05f - 0.25f * e); look = V(0f, 1.18f, 0.5f); fov = 48f; }
            else if (s < 2.5f) { eye = V(1.75f, 0.52f, 2.55f); look = V(0f, 1.25f + 0.25f * Ramp(1.5f, 2.3f, s), 0f); fov = 62f; roll = -5f; }
            else if (s < 3.1f) { eye = V(-1.1f, 1.75f, 3.7f); look = V(0f, 1.9f, 0f); fov = 56f; }
            else if (s < 3.88f) { eye = V(0.35f, 0.95f, 3.35f); look = V(0f, 1.75f, 0f); fov = 58f; }
            else { float e = Ramp(3.88f, 5f, s); eye = V(-0.65f + 0.35f * e, 0.62f, 3.55f - 0.55f * e); look = V(0f, 2.05f - 0.1f * e, 0f); fov = 62f; roll = 4f * Mathf.Sin(s * 30f) * 0.25f; }
        }

        private void Beams(float s)
        {
            stirs.Play("Beam", 0, s / (ATTACKS + 0.001f));
            if (Do(15, s > 0.08f)) { hum.transform.position = throat.position; hum.PlayOneShot(fill, 1f); }
            // Out they go: from the towers in, and up, and all of it into its mouth.
            while (_lit > 0 && s > 0.22f + 0.085f * (panes.Length - _lit)) { _lit--; int k = _lit < 7 ? 6 - _lit : _lit; sparks.transform.SetPositionAndRotation(panes[k].position, Quaternion.LookRotation(throat.position - panes[k].position)); sparks.Emit(4); panes[k].localScale = Vector3.zero; }
            if (Do(16, s > 1.34f)) { Ring(chain, throat.position, 1f); }
            if (Do(17, s > 1.42f)) { hum.PlayOneShot(beam, 1f); Jar(0.07f); ray.gameObject.SetActive(true); dust.transform.position = V(0f, 0.3f, 0.9f); dust.Emit(20); }
            if (s > 1.42f && s < 2.62f)
            {
                float reach = Mathf.Clamp01((s - 1.42f) / 0.20f), thick = 1.25f + 0.12f * Mathf.Sin(t * 45f);
                thick *= 1f - Ramp(2.42f, 2.62f, s);
                Vector3 from = throat.position + castle.forward * 0.1f, d = _aim - from;
                ray.SetPositionAndRotation(from, Quaternion.LookRotation(d) * Quaternion.Euler(0f, 0f, t * 1100f));
                ray.localScale = new Vector3(thick, thick, d.magnitude * reach);
                spray.transform.SetPositionAndRotation(from + d * reach, Quaternion.LookRotation(-d + Vector3.up)); spray.Emit(4);
                _jar = 0.018f; _jarAt = t;
            }
            else if (ray.gameObject.activeSelf && s >= 2.62f) ray.gameObject.SetActive(false);
            Vector3 side = Vector3.Cross(Vector3.up, _line);
            float far = Vector3.Dot(marks[0] - home, _line);
            if (s < 0.8f) { float e = Ramp(0f, 0.8f, s); eye = V(1.35f - 0.3f * e, 2.1f - 0.3f * e, 3.9f - 0.3f * e); look = castle.position + Vector3.up * 1.7f; fov = 54f; roll = 0f; }
            else if (s < 1.66f) { float e = Ramp(0.8f, 1.4f, s); eye = home + _line * (3.0f - 0.35f * e) + side * 0.62f + Vector3.up * 1.15f; look = throat.position + Vector3.up * 0.35f; fov = 48f + 14f * Ramp(1.40f, 1.5f, s); }
            else { float back = Mathf.Min(3.6f * girth, far - 1.2f); eye = marks[0] - _line * back + side * (1.7f * girth) + Vector3.up * (0.9f + 0.35f * girth); look = _aim - _line * 0.4f; fov = 58f; }
        }

        private void Stands(float s)
        {
            if (Do(18, true))
            {
                ray.gameObject.SetActive(false);
                fort.SetPositionAndRotation(marks[0], Quaternion.LookRotation(-_line));
                fort.gameObject.SetActive(true);
                Ring(fortUp, marks[0], 1f); Jar(0.05f);
                spray.transform.SetPositionAndRotation(marks[0] + Vector3.up * 0.4f, Quaternion.LookRotation(Vector3.up)); spray.Emit(40);
            }
            Fort(s, 0.62f + 0.42f * girth);
            stirs.Play("Beam", 0, 0.999f);
            Vector3 side = Vector3.Cross(Vector3.up, _line);
            float far = Vector3.Dot(marks[0] - home, _line), back = Mathf.Min(3.6f * girth, far - 1.2f);
            eye = marks[0] - _line * (back - 0.2f * s) + side * ((1.7f + 0.35f * s) * girth) + Vector3.up * (0.9f + (0.35f + 0.25f * s) * girth); look = marks[0] + Vector3.up * (0.95f * girth) - _line * 0.2f; fov = 58f; roll = 0f;
        }

        private void Fort(float s, float size)
        {
            fort.localScale = Vector3.one * size;
            walls.localPosition = Vector3.down * (1.4f * (1f - Spring((s - 0.12f) / 0.3f)));
            for (int i = 0; i < 4; i++) towers[i].localPosition = _towerAt[i] + Vector3.down * (2.6f * (1f - Spring((s - 0.055f * i) / 0.32f)));
        }

        private void Sleeps(float k)
        {
            k = Mathf.Clamp01(k);
            stirs.Play("Sit", 0, Mathf.Clamp01(k / 0.9f) * 0.999f);
            if (k < 0.36f) fort.localScale = Vector3.one * ((0.62f + 0.42f * girth) * Mathf.Max(0.01f, 1f - Ramp(0.18f, 0.34f, k))); else if (fort.gameObject.activeSelf) fort.gameObject.SetActive(false);
            if (Do(19, true)) for (int i = 0; i < panes.Length; i++) Light(i, 1f);
            if (Do(20, k > 0.10f)) Ring(settle, home, 1f);
            if (Do(21, k > 0.33f)) { Jar(0.04f); dust.transform.position = V(0f, 0.3f, 0.2f); dust.Emit(30); shaken.transform.position = castle.position + Vector3.up * 2.4f; shaken.Emit(16); _lit = 0; }
            while (_did == 22 && _lit < panes.Length && k > 0.40f + 0.022f * _lit) { panes[(_lit * 4) % 11].localScale = Vector3.zero; _lit++; }
            if (Do(22, k > 0.66f)) { eyeL.localScale = Vector3.zero; eyeR.localScale = Vector3.zero; for (int i = 0; i < panes.Length; i++) panes[i].localScale = Vector3.zero; }
            if (k > 0.40f && k < 0.85f) { shaken.transform.position = home + Vector3.up * 4.6f; shaken.Emit(3); }
            float c = Ramp(0.50f, 0.90f, k);
            cover.localScale = c > 0.001f ? new Vector3(0.35f + 0.65f * c, Mathf.Max(0.01f, c), 0.35f + 0.65f * c) : Vector3.one * 0.001f;
            if (Do(23, k > 0.80f)) { snowing.Stop(); chimneys.Stop(); }
            float e = Ramp(0.05f, 0.75f, k);
            eye = V(-0.55f - 0.5f * e, 1.35f + 0.75f * e, 3.7f + 0.75f * e); look = V(0f, 1.75f - 0.35f * e, 0f); fov = 56f; roll = 0f;
        }

        // A minion's: a flash of it, and a fort you could step over.
        private void Flash()
        {
            Vector3 from = home + Vector3.up * 1.2f, d = _aim - from;
            float reach = Mathf.Clamp01(t / (tHit * 0.6f)), thick = 0.42f * (1f - Ramp(tHit * 0.8f, tHit + 0.15f, t));
            if (Do(0, true)) { Ring(beam, home, 0.5f); ray.gameObject.SetActive(true); }
            ray.SetPositionAndRotation(from, Quaternion.LookRotation(d) * Quaternion.Euler(0f, 0f, t * 1100f));
            ray.localScale = new Vector3(Mathf.Max(0.001f, thick), Mathf.Max(0.001f, thick), d.magnitude * reach);
            if (Do(1, t >= tHit)) { fort.SetPositionAndRotation(marks[0], Quaternion.LookRotation(-_line)); fort.gameObject.SetActive(true); Ring(fortUp, marks[0], 0.5f); spray.transform.position = marks[0] + Vector3.up * 0.4f; spray.Emit(10); }
            if (_did > 1) Fort(t - tHit, 0.42f * (1f - Ramp(tHit + 0.42f, tHit + 0.6f, t)) + 0.001f);
        }
    }
}
