using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Ember Lance: a salamander squire at his tilting yard (Tools/blender/spells/ember_lance.py, Editor/Spells/EmberLanceBuilder.cs).
    ///   arrival   a horn, the pennants go up, and out of his tent he marches, straight at the lens
    ///   display   he salutes, prods the quintain, and it comes round and fetches him one; down goes the visor, and now he's cross
    ///   attack    along the rail, first beside it through the pickets, then from over his shoulder, down the length of the lance
    ///   result    the lance goes to splinters
    ///   exit      from inside the tent: he looks at what's left of it, and bows; the flaps fall shut on the lens
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class EmberLance : UdonSharpBehaviour
    {
        public const int CARD = 100;
        public const float ARRIVES = 1.7f, ATTACKS = 2.0f, LANDS = 0.9f, GOES = 1.6f, QUICK = 0.9f;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        public GameObject show;
        public Transform squire, lance, point, head, yard, tent, flapL, flapR, post, dummy, sack;
        public Animator play;
        public Transform[] rails, poles, flags, tips, torches, bales;
        public ParticleSystem lit, streak, dust, chips, embers, blast, stars;
        public AudioSource voice;
        public AudioClip horn, bonk, visor, gallop, yell, shatter;

        private Vector3 _x, _end;
        private Quaternion _face;
        private int _said;
        private float _hitAt;

        public void Open()
        {
            _x = Vector3.Cross(Vector3.up, ahead);
            Vector3 way = marks[0] - home;
            way.y = 0f;
            _end = marks[0] - way.normalized * (1.75f + 0.45f * girth);
            _face = Quaternion.LookRotation(way.normalized);
            _said = 0;
            _hitAt = -5f;
            lance.localScale = Vector3.one;
            squire.localScale = Vector3.one * (small ? 0.55f : 1f);
            yard.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            yard.gameObject.SetActive(!small);
            show.SetActive(true);
            play.speed = 0f;
        }

        public void Shut() { show.SetActive(false); }

        private Vector3 Spot(float right, float up, float on) { return home + _x * right + Vector3.up * up + ahead * on; }

        private float Ease(float k) { k = Mathf.Clamp01(k); return k * k * (3f - 2f * k); }

        private void Hear(AudioClip clip, Vector3 where, float loud, float pitch)
        {
            if (clip == null) return;
            voice.transform.position = where;
            voice.pitch = pitch;
            voice.PlayOneShot(clip, loud);
        }

        // Shoots up straight and stiff like a flagpole, quivering.
        private void Raise(Transform it, float from, float deep, float gone)
        {
            float k = Mathf.Clamp01((t - from) / 0.28f), quiver = k >= 1f ? Mathf.Exp(-(t - from - 0.28f) * 6f) * Mathf.Sin((t - from) * 40f) : 0f;
            Vector3 p = it.localPosition;
            p.y = -deep * (1f - k) - gone * deep + 0.05f * quiver;
            it.localPosition = p;
        }

        private void Yard()
        {
            float close = Mathf.Clamp01((t - (tEnd - 0.75f)) / 0.7f);
            for (int i = 0; i < poles.Length; i++)
            {
                Raise(poles[i], 0.05f + 0.10f * i, 3.2f, Ease(close * 1.6f - 0.1f * i));
                float wind = t * (3.2f + 0.4f * i) + i * 1.7f;
                flags[i].localRotation = Quaternion.Euler(0f, 14f * Mathf.Sin(wind) - 20f, 4f * Mathf.Sin(wind * 1.3f));
                tips[i].localRotation = Quaternion.Euler(0f, 24f * Mathf.Sin(wind - 1.1f), 0f);
            }
            for (int i = 0; i < rails.Length; i++) Raise(rails[i], 0.15f + 0.09f * i, 1f, Ease(close * 2f - 0.15f * i));
            for (int i = 0; i < torches.Length; i++) Raise(torches[i], 0.3f + 0.2f * i, 1.9f, Ease(close));
            for (int i = 0; i < bales.Length; i++) Raise(bales[i], 0.35f + 0.1f * i, 0.5f, Ease(close));
            Raise(post, 0.42f, 1.9f, Ease(close));
            // The tent goes up like an umbrella.
            float up = Mathf.Clamp01(t / 0.45f);
            tent.localScale = new Vector3(Mathf.Lerp(0.15f, 1f, Ease(up)), 1f - 0.9f * Mathf.Pow(1f - up, 3f), Mathf.Lerp(0.15f, 1f, Ease(up)));
            float open = Ease((t - 0.35f) / 0.25f) * (1f - Ease((t - (tEnd - 0.42f)) / 0.22f));
            flapL.localRotation = Quaternion.Euler(0f, -86f * open, 0f);
            flapR.localRotation = Quaternion.Euler(0f, 86f * open, 0f);
            // The quintain: he pushes its shield away at 1.5 s of the display, and at 2.65 its sack has been all the way round to him.
            float s = t - tShow - 1.5f, turn = -40f;
            if (s > 0f) turn = s < 1.15f ? -40f - 464f * (0.55f * (1f - Mathf.Pow(1f - s / 1.15f, 2f)) + 0.45f * s / 1.15f) : -504f + 34f * (1f - Mathf.Exp(-(s - 1.15f) * 3f)) + 14f * Mathf.Exp(-(s - 1.15f) * 1.2f) * Mathf.Sin((s - 1.15f) * 5f);
            dummy.localRotation = Quaternion.Euler(0f, turn, 0f);
            sack.localRotation = Quaternion.Euler(0f, 0f, s > 0f && s < 1.3f ? -48f * Mathf.Sin(Mathf.Clamp01(s / 1.3f) * 3.14f) : 6f * Mathf.Sin(t * 3f) * Mathf.Exp(-Mathf.Max(0f, s)));
        }

        public void Play()
        {
            if (small) { Quick(); return; }
            Yard();
            roll = 0f;
            if (t < tShow) March();
            else if (t < tHold) Drill(t - tShow);
            else if (t < tGo) { squire.SetPositionAndRotation(home, Quaternion.LookRotation(ahead)); play.Play("Ready", 0, ((t - tHold) / 2f) % 1f); }
            else if (t < tHit) Tilt(t - tGo);
            else Bow(t - tHit);
            float shake = 0.12f * Mathf.Exp(-(t - _hitAt) * 6f);
            if (shake > 0.002f) { eye.y += shake * Mathf.Sin(t * 90f); look.y -= shake * Mathf.Sin(t * 70f); }
        }

        private void March()
        {
            float k = Mathf.Clamp01((t - 0.35f) / (tShow - 0.35f));
            squire.SetPositionAndRotation(Spot(-0.10f * (1f - k), 0f, -2.55f * (1f - k)), Quaternion.LookRotation(ahead));
            play.Play("March", 0, k * 0.999f);
            if (_said == 0) { _said = 1; Hear(horn, Spot(0f, 2f, -1f), 1f, 1f); }
            if (_said == 1 && t > 0.35f + 0.46f * 1.35f) { _said = 2; Hear(visor, head.position, 0.6f, 1.1f); }
            // Backing off before him, low.
            eye = Spot(0.42f - 0.25f * k, 0.55f + 0.35f * k, 1.15f + 1.55f * k); look = Spot(-0.1f, 1.25f - 0.15f * k, -2.4f + 2.3f * k); fov = 60f - 12f * k;
        }

        private void Drill(float s)
        {
            squire.SetPositionAndRotation(home, Quaternion.LookRotation(ahead));
            play.Play("Drill", 0, s / 5.001f);
            if (_said < 3) _said = 3;
            if (_said == 3 && s > 1.45f) { _said = 4; Hear(bonk, Spot(-0.3f, 1.2f, 1.6f), 0.8f, 1.35f); chips.transform.position = Spot(-0.35f, 1.2f, 1.75f); chips.Emit(8); }
            if (_said == 4 && s > 2.65f) { _said = 5; _hitAt = t; Hear(bonk, head.position, 1f, 0.9f); stars.transform.position = head.position + Vector3.up * 0.25f; stars.Emit(9); }
            if (_said == 5 && s > 2.95f) { _said = 6; Hear(visor, head.position, 0.9f, 0.9f); }
            if (_said == 6 && s > 3.5f) { _said = 7; lit.Play(); Hear(gallop, point.position, 0.3f, 1.6f); embers.transform.position = point.position; embers.Emit(26); }
            if (s < 1.15f) { eye = Spot(1.0f, 0.75f + 0.1f * s, 2.55f); look = Spot(0f, 1.2f, 0f); fov = 46f; }
            else if (s < 2.35f) { eye = Spot(0.55f, 2.45f, -1.15f + 0.1f * s); look = Spot(-0.55f, 0.95f, 1.15f); fov = 58f; }
            else if (s < 3.35f) { eye = Spot(-1.85f, 1.70f, -0.95f); look = Spot(-0.15f, 1.12f, 0.30f); fov = 50f; }
            else
            {
                // Nose to nose with him as the point catches; the camera sinks to the floor.
                float k = Ease((s - 3.35f) / 1.65f);
                eye = Spot(Mathf.Lerp(0.55f, -0.75f, k), Mathf.Lerp(1.30f, 0.34f, k), Mathf.Lerp(1.55f, 2.35f, k)); look = Spot(Mathf.Lerp(0f, 0.12f, k), Mathf.Lerp(1.30f, 0.95f, k), 0f); fov = Mathf.Lerp(38f, 56f, k); roll = -7f * k;
            }
        }

        private void Tilt(float s)
        {
            float k = s / ATTACKS, run = Mathf.Clamp01((k - 0.22f) / 0.78f);
            run = run * run * (1.6f - 0.6f * run);
            play.Play("Tilt", 0, k * 0.999f);
            Vector3 p = Vector3.Lerp(home, _end, run);
            squire.SetPositionAndRotation(p, Quaternion.Slerp(Quaternion.LookRotation(ahead), _face, run * 3f));
            Vector3 on = _face * Vector3.forward, side = _face * Vector3.right;
            if (_said < 8) { _said = 8; Hear(yell, head.position, 1f, 1f); }
            if (_said == 8 && k > 0.2f) { _said = 9; Hear(gallop, p, 1f, 1f); streak.Play(); dust.Play(); }
            streak.transform.position = point.position;
            dust.transform.position = p + Vector3.up * 0.05f;
            if (s < 0.95f)
            {
                // Beside the rail, its uprights going by.
                eye = p + side * 2.35f + Vector3.up * 0.62f + on * (0.9f - 0.8f * k); look = p + Vector3.up * 0.95f + on * 0.7f; fov = 50f;
            }
            else
            {
                float q = (s - 0.95f) / (ATTACKS - 0.95f);
                eye = p - on * (0.55f + 0.35f * q) + side * 0.62f + Vector3.up * (1.22f + 0.08f * Mathf.Abs(Mathf.Sin(s * 16f))); look = Vector3.Lerp(p + on * 3f + Vector3.up * 1f, marks[0] + Vector3.up * (1.05f * girth), 0.7f); fov = 58f + 16f * q;
            }
        }

        private void Bow(float s)
        {
            if (_said < 10)
            {
                _said = 10;
                _hitAt = t;
                Vector3 at = marks[0] + Vector3.up * (1.05f * girth);
                chips.transform.position = at; chips.Emit(60); embers.transform.position = at; embers.Emit(60); blast.transform.position = at; blast.Emit(46);
                lance.localScale = new Vector3(1f, 1f, 0.34f);
                lit.Stop(); streak.Stop(); dust.Stop();
                Hear(shatter, at, 1f, 1f);
            }
            Vector3 on = _face * Vector3.forward, side = _face * Vector3.right;
            float back = Ease(s / 0.5f);
            Vector3 p = _end - on * (0.55f * back);
            if (s < LANDS)
            {
                // Knocked back on his heels by it.
                play.Play("Tilt", 0, 0.999f);
                squire.SetPositionAndRotation(p + Vector3.up * (0.35f * 4f * back * (1f - back)), _face * Quaternion.Euler(-14f * Mathf.Sin(back * 3.14f), 0f, 0f));
                eye = marks[0] + side * (-2.5f * girth) - on * (1.2f * girth) + Vector3.up * (0.7f + 0.25f * s); look = marks[0] + Vector3.up * (1.0f * girth) - on * 0.55f; fov = 52f - 6f * s;
                return;
            }
            float k = Mathf.Clamp01((s - LANDS) / GOES);
            play.Play("Bow", 0, k * 0.999f);
            // (He turns to the tent for it: it's his bow, and that's where the camera is.)
            float turn = Ease(k * 5f);
            Vector3 stage = Vector3.Lerp(p, Spot(-0.1f, 0f, 1.3f), 1f);
            squire.SetPositionAndRotation(stage, Quaternion.LookRotation(-ahead) * Quaternion.Euler(0f, 24f * (1f - turn), 0f));
            eye = Spot(-0.10f, 1.02f, -2.30f); look = Spot(-0.08f, 0.98f, 1.3f); fov = 40f;
        }

        // A minion's: no yard. Half his size, he runs straight at them and is gone in a puff of embers.
        private void Quick()
        {
            Vector3 way = marks[0] - home;
            way.y = 0f;
            float far = way.magnitude, k = Mathf.Clamp01(t / tHit);
            way = far > 0.1f ? way / far : ahead;
            play.Play("Tilt", 0, Mathf.Lerp(0.2f, 0.999f, k));
            squire.SetPositionAndRotation(home + way * ((far - 1.5f * girth) * k * k), Quaternion.LookRotation(way));
            squire.localScale = Vector3.one * (0.55f * Mathf.Min(1f, t * 7f) * (1f - Ease((t - tHit - 0.1f) / 0.3f)));
            if (_said == 0) { _said = 1; lit.Play(); streak.Play(); Hear(gallop, home, 0.6f, 1.4f); }
            streak.transform.position = point.position;
            if (_said == 1 && t >= tHit) { _said = 2; lit.Stop(); streak.Stop(); Vector3 at = marks[0] + Vector3.up * girth; chips.transform.position = at; chips.Emit(24); embers.transform.position = at; embers.Emit(30); Hear(shatter, at, 0.6f, 1.25f); }
        }
    }
}
