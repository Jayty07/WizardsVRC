using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Sunfire Wyrm: the eastern dragon that spell summons, the whole of its flight, and the film of it (SPELL_ANIMATIONS.md;
    /// its court is Tools/blender/spells/sunfire_wyrm.py, and Editor/Spells/SunfireWyrmBuilder.cs puts it together).
    ///
    ///   arrival   it comes out of the caster's chest, jaws wide, in a gout of flame; under them a sun opens in the floor
    ///   display   it twirls round them three times, climbing: the sun's rays lift as it goes by, and each time round a gong
    ///             goes, a ring of fire runs out and two lamps catch. It sweeps out and down to the floor behind them and
    ///             rears up over their shoulder, another sun coming up behind it; and as it roars that one opens
    ///   attack    it flies at its target and through it (through every target in turn round the rim of the ring, for
    ///             a cast that hits them all), loops round, pulls up before them and breathes fire on them
    ///   result    the fire goes on pouring over them as the spell's hit lands, and the floor under them runs
    ///   exit      it burns away from the tail up, and the suns go in
    /// and from the moment it is out until it is gone it sheds fire: flames off its back the whole way along, embers
    /// with them, more from its mane. Its caster never leaves the middle of the ring (STAYS).
    ///
    /// How it flies: every place it goes is a waypoint (Plan), the waypoints are joined by a smooth curve and walked
    /// into points a fixed distance apart, each with an 'up' carried along the curve so the body never flips (it
    /// rolls upright at a steady rate and leans into its turns), and the head's distance along the curve is a
    /// function of time (HeadDistance). Each body segment sits a fixed distance behind the head on the same curve,
    /// swaying, facing the one ahead. Tools/sunfire_wyrm_flight.py is this file in Python, to check the numbers and
    /// to draw it.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SunfireWyrm : UdonSharpBehaviour
    {
        public const int CARD = 111;
        public const float ARRIVES = 1.7f, ATTACKS = 3.6f, LANDS = 1.5f, GOES = 2.1f, QUICK = 1.5f;
        // The caster stays where they are, in the middle of it; and it's told of the cast as the charge starts (Ready), to lay out its flight.
        public const bool STAYS = true;

        [HideInInspector] public Vector3 home, ahead;
        [HideInInspector] public Vector3[] marks;
        [HideInInspector] public int count;
        [HideInInspector] public float girth = 1f, stature = 1f, t, tShow, tHold, tGo, tHit, tEnd;
        [HideInInspector] public bool small;
        [HideInInspector] public Vector3 eye, look;
        [HideInInspector] public float fov = 50f, roll;

        private const int MAX_WAY = 96;
        private const int DENSE = 1500;
        private const int SUB = 8;
        private const int MAX_TARGETS = 4;
        private const int TWIRLS = 3;

        [Header("The dragon (built by WizardsVRCSceneBuilder.Wyrm.cs; +Z is forward for every part)")]
        [Tooltip("Everything that is the dragon: switched on while it is out.")]
        public GameObject dragon;
        [Tooltip("Its head: the pivot is the back of the skull.")]
        public Transform head;
        [Tooltip("Its lower jaw (a child of the head): swung open about its X axis.")]
        public Transform jaw;
        [Tooltip("Its body, neck to tail.")]
        public Transform[] segments;
        [Tooltip("Each segment's scale across and along at size 1, and its radius (where the flames on its back start).")]
        public float[] segmentAcross;
        public float[] segmentAlong;
        public float[] segmentRadius;
        [Tooltip("In the head (at size 1): where its breath leaves, and where its mane burns.")]
        public Vector3 mouthPoint = new Vector3(0f, -0.03f, 0.86f);
        public Vector3 manePoint = new Vector3(0f, 0.3f, -0.25f);

        [Header("How it is put together")]
        [Tooltip("Metres between body segments, and from the head's pivot to the first, at size 1.")]
        public float spacing = 0.38f;
        public float neck = 0.34f;
        [Tooltip("How far its jaw swings open (degrees).")]
        public float jawOpenDegrees = 38f;
        [Tooltip("How fast it rights itself (degrees of roll for each metre flown), and how far it leans into a turn.")]
        public float rollPerMetre = 70f;
        public float bank = 0.55f;

        [Header("Its fire (particle systems that only emit when told)")]
        [Tooltip("The flames it sheds all the time, and that whoever it burns goes up in.")]
        public ParticleSystem flames;
        public ParticleSystem embers;
        [Tooltip("Its breath: a cone of flame along the emitter's forward axis, and a brighter, faster jet inside it.")]
        public ParticleSystem breath;
        public ParticleSystem breathCore;
        [Tooltip("Flames a second, the whole dragon out, at size 1.")]
        public float flameRate = 150f;

        [Header("Its voice")]
        public AudioSource voice;
        public AudioClip roarSound;
        public AudioClip breathSound;

        [Header("Its court (Tools/blender/spells/sunfire_wyrm.py)")]
        public GameObject world;
        public Transform court, disc, gate, mast, sun, wave;
        public Transform[] rays, lamps, coals, beams, melts;
        public Renderer night;
        [Tooltip("What lights in the caster before it's out; the lamps' flames; what goes up as it goes through someone; sparks along the floor; the glare round the sun behind; what the floor throws up as it lands.")]
        public ParticleSystem chestLight, lampFire, burst, sparks, glare, spatter, hoop;
        public AudioSource bells;
        public AudioClip gong1, gong2, gong3, outSound, pastSound, opensSound, throughSound, landsSound, goneSound;

        // ------------------------------------------------------------------ the curve
        private Vector3[] _way = new Vector3[MAX_WAY];
        private float[] _wayS = new float[MAX_WAY];
        private int _wayCount;
        private Vector3[] _pt = new Vector3[DENSE];
        private Vector3[] _upv = new Vector3[DENSE];
        private int _count;
        private float _step = 0.15f;
        // The walk along the spline (a few waypoints a frame, through the charge).
        private int _bi;
        private Vector3 _bPrev, _bUp, _bTan;
        private float _bCarry;
        private bool _planned, _built;
        // Waypoints that matter: where it rests, each target, where it hovers; each lap of the caster.
        private int _markRest, _markHover;
        private int[] _markTarget = new int[MAX_TARGETS];
        private int[] _markLap = new int[TWIRLS];
        private float _sRest, _sHover, _sEnd;
        private float[] _sTarget = new float[MAX_TARGETS];
        private float[] _sLap = new float[TWIRLS];

        // ------------------------------------------------------------------ the cast
        private Vector3 _o, _f, _r, _toward, _side, _centre, _rest, _hover;
        private float _flip = 1f, _body = 1f, _wrap = 1f, _size = 1f, _chest = 1f, _spread, _dist;
        private Vector3[] _target = new Vector3[MAX_TARGETS];
        private float[] _targetAng = new float[MAX_TARGETS];
        private float[] _targetRad = new float[MAX_TARGETS];
        private int _targetCount;
        private float _tUnl, _tDisp, _tExp, _tBar, _tStrike, _tExit, _tAfter, _tRest, _tRoar, _tHover, _draw;

        // ------------------------------------------------------------------ as it flies
        private bool _shown;
        private float _sHead;
        private Vector3 _headAt, _headFwd = Vector3.forward, _mouthAt;
        private bool[] _segOn;
        private Vector3[] _segAt;
        private Vector3[] _segUp;
        private Vector3[] _segScale;
        private float[] _segBack;
        private int _segCount;
        private int _cue;
        private int _emitIx, _burnNext;
        private float _shedAcc, _maneAcc, _breathAcc, _coreAcc, _roarAcc;
        private bool[] _lit = new bool[MAX_TARGETS];
        private float[] _burnAcc = new float[MAX_TARGETS];

        private void Start()
        {
            _gateAt = gate.localPosition;
            _mastAt = mast.localPosition;
            Hide();
        }

        // ------------------------------------------------------------------ the cues

        /// <summary>The charge has started, and everyone's place is known: it works its way out, a little each frame.</summary>
        public void Ready()
        {
            if (small) PlanSmall();
            else
            {
                Plan(home, ahead, 1f, stature, girth, marks[0], marks, count);
                Schedule(0f, tShow, tHold, tGo, tHit, tHit + LANDS, tEnd);
            }
            SendCustomEventDelayedFrames(nameof(LayOn), 2);
        }

        public void LayOn()
        {
            if (_built || !_planned) return;
            BuildSome(5);
            if (!_built) SendCustomEventDelayedFrames(nameof(LayOn), 1);
        }

        public void Open()
        {
            if (!_planned) Ready();
            if (!_built) BuildSome(1000);
            _laps = 0; _through = 0; _part = 0; _ridden = false; _jolt = 0f; _spin = 0f; _whirl = 14f; _waveAt = -10f; _wick = 0; _wickAcc = 0f; roll = 0f;
            if (_lift == null || _lift.Length != rays.Length) _lift = new float[rays.Length];
            for (int i = 0; i < _lift.Length; i++) _lift[i] = 0f;
            for (int i = 0; i < melts.Length; i++) { _meltAt[i] = -1f; melts[i].gameObject.SetActive(false); }
            for (int i = 0; i < coals.Length; i++) coals[i].localScale = Vector3.one * 0.01f;
            if (_sky == null) _sky = night.material;
            court.gameObject.SetActive(!small);
            night.gameObject.SetActive(!small);
            night.transform.position = home;
            wave.gameObject.SetActive(false);
            court.SetPositionAndRotation(home - Vector3.up * 0.015f, Quaternion.LookRotation(ahead));
            court.localScale = Vector3.one * _wrap;
            world.SetActive(true);
        }

        public void Shut()
        {
            Hide();
            world.SetActive(false);
        }

        public void Play()
        {
            float dt = Time.deltaTime;
            Animate(t, dt);
            Pass();
            if (small) return;
            Floor(dt);
            Lens(dt);
        }

        /// <summary>How many times it has been round the caster.</summary>
        private int Laps()
        {
            if (!_built) return 0;
            int n = 0;
            for (int j = 0; j < TWIRLS; j++) if (_sHead >= _sLap[j]) n++;
            return n;
        }

        /// <summary>How many of its targets its head has gone through.</summary>
        private int Passed()
        {
            if (!_built) return 0;
            int n = 0;
            for (int k = 0; k < _targetCount; k++) if (_sHead >= _sTarget[k]) n++;
            return n;
        }

        /// <summary>A burst of its flames at a point (on a target as it goes through them).</summary>
        private void Scorch(Vector3 at)
        {
            if (flames == null) return;
            flames.transform.position = at;
            flames.transform.localScale = Vector3.one * (1.4f * _size);
            flames.Emit(10);
        }

        private void Hide()
        {
            _planned = false;
            _built = false;
            _shown = false;
            if (dragon != null && dragon.activeSelf) dragon.SetActive(false);
            if (voice != null && voice.isPlaying) voice.Stop();
        }

        // ------------------------------------------------------------------ the court it's called up in

        private Material _sky;
        private float[] _lift;
        private float[] _meltAt = new float[MAX_TARGETS];
        private int _laps, _through, _part, _wick;
        private float _jolt, _spin, _whirl, _waveAt, _waveFor = 0.8f, _waveWide = 2f, _wickAcc;
        private bool _ridden;
        private Vector3 _gateAt, _mastAt;

        private void Bell(AudioClip clip, Vector3 at, float volume)
        {
            if (clip == null) return;
            bells.transform.position = at;
            bells.PlayOneShot(clip, volume);
        }

        private void Ring(float wide, float seconds) { _waveAt = t; _waveWide = wide; _waveFor = seconds; }

        /// <summary>The two suns, the lamps, the ring of fire and the ground under whoever it burns.</summary>
        private void Floor(float dt)
        {
            Vector3 up = Vector3.up;
            float leaves = Ease((t - (tEnd - 0.75f)) / 0.6f), here = 1f - leaves;
            bool roaring = t >= _tRoar && t < tHold;
            float glow = 0.46f * Ease(t / 0.5f) * (1f - Ease((t - (tEnd - 0.6f)) / 0.6f));
            if (t >= _tRoar) glow *= 1f - 0.75f * Mathf.Exp(-(t - _tRoar) * 1.8f);
            _sky.SetColor("_Color", new Color(0.13f, 0.045f, 0.07f, glow));

            // ---- what happens once
            if (_part == 0) { _part = 1; chestLight.transform.position = _o + up * (1.3f * _body); chestLight.Emit(14); Bell(outSound, _o + up * (1.3f * _body), 1f); _jolt = 0.05f; }
            int laps = Laps();
            if (laps > _laps)
            {
                // Round once more: a gong, a ring of fire along the floor, two more of the lamps.
                _laps = laps;
                Bell(laps == 1 ? gong1 : laps == 2 ? gong2 : gong3, gate.position + up * 2f, 1f);
                Ring((2.2f + 0.45f * laps) * _wrap, 0.75f);
                _whirl = 60f + 45f * laps;
                sparks.transform.position = _o + up * 0.1f;
                sparks.transform.localScale = Vector3.one * _wrap;
                sparks.Emit(12 + 6 * laps);
            }
            if (_part == 1 && t >= _tRest - 1.25f) { _part = 2; Bell(opensSound, mast.position, 0.9f); }
            if (_part == 2 && t >= _tRoar) { _part = 3; _whirl = 420f; _jolt = 0.05f; Ring(5.6f * _wrap, 1.0f); glare.Play(); sparks.transform.position = _o + up * 0.1f; sparks.Emit(50); }
            if (_part == 3 && t >= tGo) { _part = 4; Bell(pastSound, _headAt, 1f); Ring(3.4f * _wrap, 0.7f); _jolt = 0.03f; }
            if (_part == 4 && t >= tHit)
            {
                _part = 5; _jolt = 0.09f;
                Bell(landsSound, _centre, 1f);
                for (int k = 0; k < _targetCount; k++)
                {
                    Vector3 c = _target[k];
                    burst.transform.position = c + up * (0.7f * _chest); burst.transform.localScale = Vector3.one * (0.8f + 0.4f * _chest); burst.Emit(30);
                    spatter.transform.position = c + up * 0.15f; spatter.Emit(22);
                    hoop.transform.position = c + up * _chest; hoop.Emit(1);
                }
            }
            if (_part == 5 && t >= _tExit) { _part = 6; Bell(goneSound, _headAt, 1f); glare.Stop(); }

            // ---- the sun in the floor: it comes round as it opens; its rays lift as the wyrm goes over them, and fall back
            float e = Ease(t / 0.34f) * here;
            disc.localScale = new Vector3(Mathf.Max(0.01f, e), 1f, Mathf.Max(0.01f, e));
            disc.localRotation = Quaternion.Euler(0f, -100f * (1f - Ease(t / 0.5f)) + 100f * leaves, 0f);
            Vector3 off = court.InverseTransformPoint(_headAt);
            float where = Mathf.Atan2(off.x, off.z) * Mathf.Rad2Deg, low = t < _tRest ? Mathf.Clamp01((2.7f - off.y) / 1.2f) : 0f;
            for (int i = 0; i < rays.Length; i++)
            {
                float a = 360f * i / rays.Length, d = Mathf.DeltaAngle(a, where);
                _lift[i] = Mathf.Max(low * Mathf.Exp(-d * d / 420f), _lift[i] - dt * 2.1f);
                if (roaring) _lift[i] = Mathf.Max(_lift[i], 0.35f + 0.10f * Mathf.Sin(t * 34f + i));
                rays[i].localScale = Vector3.one * Mathf.Max(0.01f, Ease((t - 0.16f - 0.016f * i) / 0.3f) * here);
                rays[i].localRotation = Quaternion.AngleAxis(-30f * _lift[i], Quaternion.Euler(0f, a, 0f) * Vector3.right);
            }

            // ---- the lamps come up out of the floor, and catch two by two from the front
            int lit = Mathf.Min(coals.Length, _laps * 2);
            for (int i = 0; i < lamps.Length; i++)
            {
                Vector3 p = lamps[i].localPosition;
                p.y = -0.85f * (1f - Ease((t - 0.35f - 0.06f * i) / 0.45f) * here);
                lamps[i].localPosition = p;
                int pair = i < 3 ? 2 - i : i - 3;          // 0 = the two in front
                float on = pair < _laps ? 1f : 0f;
                coals[i].localScale = Vector3.one * Mathf.Max(0.01f, Mathf.MoveTowards(coals[i].localScale.x, on * here, dt * 5f) * (0.97f + 0.05f * Mathf.Sin(t * 19f + 2f * i)));
            }
            _wickAcc += dt * 26f * lit * here;
            while (_wickAcc >= 1f)
            {
                _wickAcc -= 1f;
                _wick = (_wick + 1) % coals.Length;
                int pair = _wick < 3 ? 2 - _wick : _wick - 3;
                if (pair >= _laps) continue;
                lampFire.transform.position = coals[_wick].position + up * (0.12f * _wrap);
                lampFire.Emit(1);
            }

            // ---- the sun behind: up out of the ground with its clouds; higher as the wyrm rears; its rays out as it roars
            gate.localPosition = _gateAt + Vector3.down * (3.7f * (1f - Ease((t - 0.3f) / 1.0f) * here));
            mast.localPosition = _mastAt + up * (1.6f * Ease((t - (_tRest - 1.25f)) / 1.2f) * (1f - Ease((t - _tExit) / 0.9f)));
            _whirl = Mathf.Lerp(_whirl, t >= _tRoar && t < _tExit ? 38f : 14f, 1f - Mathf.Exp(-dt * 2.2f));
            _spin += _whirl * dt;
            sun.localRotation = Quaternion.AngleAxis(_spin, Vector3.forward);
            float open = t >= _tRoar ? Mathf.Clamp01((t - _tRoar) / 0.22f) * (1f + 0.35f * Mathf.Sin(Mathf.Clamp01((t - _tRoar) / 0.6f) * Mathf.PI)) * (1f - Ease((t - _tExit) / 0.6f)) : 0f;
            for (int i = 0; i < beams.Length; i++) beams[i].localScale = Vector3.one * Mathf.Max(0.02f, (0.18f + 0.82f * open) * (1f + 0.05f * open * Mathf.Sin(t * 12f + 2.1f * i)));
            glare.transform.position = mast.position;

            // ---- the ring of fire
            float w = (t - _waveAt) / _waveFor;
            bool running = w >= 0f && w < 1f;
            if (wave.gameObject.activeSelf != running) wave.gameObject.SetActive(running);
            if (running)
            {
                float r = Mathf.Lerp(0.5f * _wrap, _waveWide, 1f - (1f - w) * (1f - w));
                wave.SetPositionAndRotation(_o + up * 0.01f, Quaternion.Euler(0f, 70f * w, 0f));
                wave.localScale = new Vector3(r, 1.35f * (1f - w * w), r);
            }

            // ---- the floor runs under whoever the fire's on
            for (int k = 0; k < _targetCount; k++)
            {
                if (_meltAt[k] < 0f)
                {
                    if (!_lit[k] && t < tHit) continue;
                    _meltAt[k] = t;
                    melts[k].SetPositionAndRotation(_target[k] + up * 0.01f, Quaternion.Euler(0f, 70f * k, 0f));
                    melts[k].gameObject.SetActive(true);
                }
                float m = Mathf.Clamp01((t - _meltAt[k]) / 0.7f), g = (1f - (1f - m) * (1f - m)) * here * (0.75f + 0.45f * _chest);
                melts[k].localScale = new Vector3(Mathf.Max(0.01f, g), Mathf.Max(0.01f, g * (0.35f + 0.65f * Ease((t - tHit) / 0.12f))), Mathf.Max(0.01f, g));
            }
        }

        /// <summary>Through each of them in turn.</summary>
        private void Pass()
        {
            int passed = Passed();
            while (_through < passed)
            {
                Vector3 at = _target[_through] + Vector3.up * _chest;
                _through++;
                Scorch(at);
                burst.transform.position = at;
                burst.transform.localScale = Vector3.one * (small ? 0.5f : 0.6f + 0.4f * _chest);
                burst.Emit(small ? 12 : 22);
                hoop.transform.position = at;
                hoop.Emit(1);
                sparks.transform.position = _target[_through - 1] + Vector3.up * 0.1f;
                sparks.Emit(small ? 5 : 14);
                Bell(throughSound, at, _through == 1 ? (small ? 0.6f : 0.9f) : 0.6f);
                _jolt = 0.05f;
            }
        }

        // ------------------------------------------------------------------ the film

        /// <summary>
        /// Arrival: right before their chest, so that it comes out at the lens; then back, and round, as it swings into its first coil. Display: low, drifting
        /// round against its turns; from straight over them, the whole coil going round on the sun; low beside them as it comes down behind; low before
        /// them, looking up at them both as it rears; up into its face for the roar, the sun open behind it. Attack: over the lens; riding on its neck, till it's
        /// nearly on them; wide, for its going through them and round; then beside it, its head at one side and whoever it burns at the other.
        /// Result: in on them. Exit: before it, looking up as it goes.
        /// </summary>
        private void Lens(float dt)
        {
            Vector3 up = Vector3.up, head = _headAt;
            float W = _wrap, B = _body;
            Vector3 chest = _o + up * (1.3f * B);
            roll = 0f;
            if (t < 0.55f)
            {
                float e = t / 0.55f;
                eye = _o + _f * ((1.75f + 0.75f * e) * W) - _r * (0.45f * W) + up * (1.02f * B); look = Vector3.Lerp(chest, head, 0.3f * e); fov = 46f + 24f * e; roll = -7f * e;
            }
            else if (t < tShow)
            {
                float e = Ease((t - 0.55f) / (tShow - 0.55f));
                eye = _o + _f * ((2.9f + 2.0f * e) * W) - _r * (1.5f * W) + up * ((0.75f + 0.25f * e) * B); look = Vector3.Lerp(chest, head, 0.42f); fov = 60f;
            }
            else if (t < tShow + 1.15f)
            {
                float a = Mathf.Lerp(-20f, 42f, (t - tShow) / 1.15f) * Mathf.Deg2Rad;
                eye = _o + (_f * Mathf.Cos(a) - _r * Mathf.Sin(a)) * (4.9f * W) + up * ((0.45f + 0.35f * (t - tShow)) * B); look = _o + up * (1.35f * B + 0.2f * W); fov = 58f;
            }
            else if (t < _tRest - 1.65f)
            {
                // From over them: which way is up turns against it.
                float k = (t - tShow - 1.15f) / Mathf.Max(0.1f, _tRest - 1.65f - tShow - 1.15f);
                eye = _o + up * ((7.4f - 0.9f * k) * W) - _f * (0.9f * W); look = _o + up * 0.6f; fov = 58f; roll = Mathf.Lerp(-28f, 34f, k);
            }
            else if (t < _tRest - 0.45f)
            {
                float e = Ease((t - (_tRest - 1.65f)) / 1.2f);
                eye = _o - _f * ((0.7f - 2.2f * e) * W) - _r * ((4.9f - 0.8f * e) * W) + up * (0.55f * B); look = Vector3.Lerp(Vector3.Lerp(chest, head, 0.62f), Vector3.Lerp(_o + up * (1.5f * B), _rest, 0.7f), e); fov = 58f;
            }
            else if (t < tHold)
            {
                float e = Ease((t - _tRoar + 0.12f) / 0.35f);
                eye = Vector3.Lerp(_o + _f * (3.5f * W) - _r * (3.7f * W) + up * (1.15f * B), _rest + _f * (2.8f * W) - _r * (2.2f * W) - up * (0.35f * W), e); look = Vector3.Lerp(Vector3.Lerp(_o + up * (1.5f * B), _rest, 0.72f) - _f * (0.7f * W), head - _r * 0.35f + up * 0.10f, e); fov = Mathf.Lerp(56f, 52f, e);
                if (t >= _tRoar) _jolt = Mathf.Max(_jolt, 0.014f);
            }
            else if (!_ridden && t < _tHover && _sHead < _sRest + 3.0f * _size)
            {
                // It goes: over the caster's head and over the lens.
                eye = _o + _toward * (4.3f * W) - _side * (0.8f * W) + up * (0.75f * B); look = head; fov = 58f;
            }
            else if (!_ridden && t < _tHover && _sHead < _sTarget[0] - 2.3f * _size)
            {
                float s = _sHead - 2.0f * _size;
                Vector3 lean = UpAt(_sHead);
                eye = At(s) + up * (1.0f * _size); look = At(_sHead + 2.6f * _size) + up * 0.15f; fov = 68f;
                Vector3 across = Vector3.Cross(up, (look - eye).normalized);
                roll = Mathf.Clamp(-30f * Vector3.Dot(lean, across), -16f, 16f);
            }
            else if (t < _tHover - 0.1f)
            {
                _ridden = true;
                float follow = 0.2f + 0.25f * Ease((t - tGo) / Mathf.Max(0.2f, _tHover - tGo));
                Vector3 wide;
                if (_spread < 0.5f)
                {
                    // One of them: side on, the caster at one end of the picture and them at the other.
                    Vector3 mid = _o + _toward * (0.5f * _dist);
                    eye = mid - _side * (0.75f * _dist + 1.6f) - _toward * 0.8f + up * 2.2f; wide = mid + up * 1.9f;
                }
                else { eye = _o - _toward * (3.7f * W) + up * (4.1f * W + 0.45f * _spread); wide = _o + _toward * (0.5f * _dist + 1.1f) + up * 0.6f; }     // (this side of the sun)
                look = Vector3.Lerp(wide, head, follow); fov = 60f;
            }
            else
            {
                float big = Mathf.Max(1f, 0.45f + 0.55f * _chest);
                Vector3 burnt = _spread < 0.5f ? _target[0] + up * _chest : _centre + up;
                float reach = Vector3.Distance(_hover, burnt);
                Vector3 beside = Vector3.Lerp(_hover, burnt, 0.52f) - _side * (1.6f + 0.72f * reach) + up * 0.1f, between = Vector3.Lerp(_hover, burnt, 0.5f);
                // (Several: from off its other shoulder, where its body isn't, with all of them before it.)
                if (_spread >= 0.5f) beside = _hover - _toward * 1.3f - _side * 3.1f + up * 0.75f;
                fov = 60f;
                if (t < tHit) { eye = beside; look = between; _jolt = Mathf.Max(_jolt, 0.010f); }
                else if (t < _tExit)
                {
                    float e = Ease((t - tHit) / 0.5f);
                    if (_spread < 0.5f) { eye = Vector3.Lerp(beside, burnt - _toward * (3.0f * big) - _side * (2.9f * big) + up * (0.35f * big), 0.35f + 0.65f * e); look = Vector3.Lerp(between, burnt, 0.45f + 0.45f * e); }
                    else { eye = beside + _toward * (0.8f * e) + up * 0.3f; look = Vector3.Lerp(between, burnt, 0.5f + 0.4f * e); }
                }
                else
                {
                    float w = Mathf.Clamp01((t - _tExit) / Mathf.Max(0.1f, tEnd - _tExit));
                    eye = _hover + _toward * (2.9f + 0.4f * w) - _side * (1.7f + 1.3f * w) + up * (0.2f - 1.0f * w); look = Vector3.Lerp(_hover + up * 0.4f, head, 0.8f);
                }
            }
            _jolt *= Mathf.Exp(-dt * 6f);
            Vector3 shake = up * (_jolt * Mathf.Sin(t * 71f)) + _r * (_jolt * Mathf.Sin(t * 57f + 1f));
            eye += shake; look -= shake;
        }

        // ------------------------------------------------------------------ a minion's: a wyrmling

        /// <summary>One turn before whoever calls it, through whoever it's for, and out: a tenth of the wyrm.</summary>
        private void PlanSmall()
        {
            Vector3 up = Vector3.up;
            Plan(home, ahead, 1f, 1f, girth, marks[0], marks, count);      // (who's who, and how its lengths go; its way is laid again below)
            _size = 0.40f;
            for (int i = 0; i < _segCount; i++)
            {
                float across = i < segmentAcross.Length ? segmentAcross[i] : 0.5f, along = i < segmentAlong.Length ? segmentAlong[i] : 0.59f;
                _segScale[i] = new Vector3(across, across, along) * _size;
                _segBack[i] = (neck + i * spacing) * _size;
            }
            _wayCount = 0;
            Way(_o + up * 0.35f);
            for (int k = 0; k <= 8; k++) { float a = (45f * k - 40f) * Mathf.Deg2Rad; Way(_o + (_f * Mathf.Cos(a) + _r * Mathf.Sin(a)) * 0.55f + up * (0.6f + 0.13f * k)); }
            _markRest = _wayCount - 1;
            for (int j = 0; j < TWIRLS; j++) _markLap[j] = _wayCount - 1;
            for (int k = 0; k < _targetCount; k++)
            {
                Vector3 way = _target[k] - (k == 0 ? _o : _target[k - 1]); way.y = 0f; way.Normalize();
                Way(_target[k] - way * 1.0f + up * (_chest + 0.35f));
                _markTarget[k] = _wayCount;
                Way(_target[k] + up * _chest);
                if (k == _targetCount - 1) { Way(_target[k] + way * 1.0f + up * (_chest + 0.5f)); Way(_target[k] + way * 0.9f + up * (_chest + 1.9f)); Way(_target[k] - way * 0.2f + up * (_chest + 2.7f)); Way(_target[k] - way * 1.2f + up * (_chest + 3.0f)); }
            }
            _markHover = _wayCount - 1;
            BeginWalk();
            _tUnl = 0f; _tDisp = 0f; _tExp = 0f; _tRest = 0f; _tBar = 0f; _tRoar = 1000000f; _tStrike = tHit; _tExit = tHit; _tHover = tEnd; _tAfter = tEnd; _draw = 0f;
        }

        // ------------------------------------------------------------------ laying out the flight

        /// <summary>
        /// Lays the whole flight out for a cast: 'origin' the caster's feet in the middle of the ring, 'fwd' the way they
        /// face, 'flip' which way it twirls (+1 or -1), 'body' the caster's size, 'targetScale' how big whoever it hits
        /// is, 'targets' the floor points of everyone an area cast hits ('count' of them; none = just 'aim').
        /// </summary>
        private void Plan(Vector3 origin, Vector3 fwd, float flip, float body, float targetScale, Vector3 aim, Vector3[] targets, int count)
        {
            Vector3 up = Vector3.up;
            _o = origin;
            fwd.y = 0f;
            _f = fwd.sqrMagnitude > 0.0001f ? fwd.normalized : Vector3.forward;
            _flip = flip < 0f ? -1f : 1f;
            _r = Vector3.Cross(up, _f) * _flip;                  // the side it turns towards
            _body = Mathf.Clamp(body, 0.5f, 3f);
            _wrap = Mathf.Max(1f, 0.5f + 0.5f * _body);          // how wide it has to go to get round the caster
            _size = Mathf.Min(_wrap, 1.5f);                      // how big the dragon itself is
            _chest = 1.0f * Mathf.Clamp(targetScale, 0.5f, 3f);
            _targetCount = 0;
            if (targets != null)
                for (int i = 0; i < count && i < targets.Length && _targetCount < MAX_TARGETS; i++) _target[_targetCount++] = targets[i];
            if (_targetCount == 0) { _target[0] = aim; _targetCount = 1; }
            float size = _size, wrap = _wrap;
            _wayCount = 0;

            // ---- out of the caster's chest, forward, and round into the first coil
            float r0 = 1.55f * wrap, r1 = 1.7f * wrap;
            float h0 = 0.75f * size, h1 = 1.9f * _body + 1.3f * size;
            float a0 = 60f;
            float lift = 1.42f * _body;
            Way(_o + up * (1.25f * _body) + _f * (0.2f * _body));
            Way(_o + _f * (0.85f * wrap) + _r * (0.08f * wrap) + up * lift);
            Way(_o + _f * (1.3f * wrap) + _r * (0.5f * wrap) + up * (0.65f * lift + 0.35f * h0));
            Way(Polar(_f, _r, 38f, 1.5f * wrap, 0.3f * lift + 0.7f * h0));
            // ---- three turns round them, climbing
            int steps = TWIRLS * 12;
            for (int k = 0; k <= steps; k++)
            {
                float f = k / (float)steps;
                if (k > 0 && k % 12 == 0) _markLap[k / 12 - 1] = _wayCount;
                Way(Polar(_f, _r, a0 + 360f * TWIRLS * f, Mathf.Lerp(r0, r1, f), Mathf.Lerp(h0, h1, f)));
            }
            // ---- on round to the back, sweeping out and down to the floor behind them
            float a1 = a0 + 360f * TWIRLS;
            float coil = 1.15f * size;                           // the floor coil's radius
            float back = r1 + 1.6f * size;                       // how far behind the caster its middle is
            float low = 0.34f * size;
            Vector3 c = _o - _f * back;
            for (int k = 1; k <= 6; k++)
            {
                float f = k / 6f;
                Way(Polar(_f, _r, a1 + 120f * f, r1 + (back + coil - r1) * Mathf.Pow(f, 1.3f), Mathf.Lerp(h1, low, Ease(f))));
            }
            // ---- a quarter of a coil on the floor, coming round to face the caster's back
            Way(c + (_f * Mathf.Cos(225f * Mathf.Deg2Rad) + _r * Mathf.Sin(225f * Mathf.Deg2Rad)) * coil + up * low);
            Way(c + (_f * Mathf.Cos(270f * Mathf.Deg2Rad) + _r * Mathf.Sin(270f * Mathf.Deg2Rad)) * coil + up * low);
            // ---- and it rears up over their shoulder: there it rests
            Way(c - _r * (coil * 0.95f) + _f * (0.75f * size) + up * (low + 0.55f * size));
            Vector3 high = c - _r * (coil * 0.7f) + _f * (1.25f * size) + up * (low + 1.6f * size);
            Way(high);
            _rest = _o - _f * (0.55f * wrap + 0.55f * size) - _r * (0.3f * size) + up * (1.9f * _body + 1.35f * size);
            Way(_rest * 0.45f + high * 0.55f + up * (0.25f * size) - _f * (0.1f * size));
            _markRest = _wayCount;
            Way(_rest);
            float restH = _rest.y - _o.y;

            // ---- the attack
            Vector3 sum = Vector3.zero;
            for (int k = 0; k < _targetCount; k++) sum += _target[k];
            _centre = sum / (float)_targetCount;
            Vector3 to = _centre - _o;
            to.y = 0f;
            _dist = to.magnitude;
            _toward = _dist > 0.5f ? to / _dist : _f;
            _side = Vector3.Cross(up, _toward) * _flip;
            _spread = 0f;
            for (int k = 0; k < _targetCount; k++) _spread = Mathf.Max(_spread, Mathf.Abs(Vector3.Dot(_target[k] - _o, _side)));
            float hoverH = Mathf.Max(2.6f, 1.9f * _body + 1.0f);
            float top = hoverH + 1.4f;
            if (_targetCount == 1)
            {
                Vector3 t = _target[0];
                _hover = _o + _toward * Mathf.Max(1.5f * size, _dist - 4.4f) + up * hoverH;
                Way(_o + _toward * (1.3f * wrap) + up * (restH - 0.15f));
                Way(t - _toward * 2.8f + up * (_chest + 0.7f));
                _markTarget[0] = _wayCount;
                Way(t + up * _chest);
                // over the top of them and back, then a turn down on to its mark
                Way(t + _toward * 1.2f + up * (_chest + 0.9f));
                Way(t + _toward * 1.5f + _side * 0.25f + up * (_chest + 2.5f));
                Way(t + _toward * 0.4f + _side * 0.6f + up * (_chest + 3.9f));
                Way(t - _toward * 1.9f + _side * 1.4f + up * (_chest + 4.0f));
                Way(_hover + (-_toward * 0.2f + _side * 2.2f + up * 1.4f) * size);
                Way(_hover + (-_toward * 0.98f + _side * 1.88f + up * 1.05f) * size);
                Way(_hover + (-_toward * 1.3f + _side * 1.1f + up * 0.7f) * size);
                Way(_hover + (-_toward * 0.98f + _side * 0.32f + up * 0.35f) * size);
            }
            else
            {
                // Round the rim through each of them in turn, the way it twirled, then spiralling in over the caster.
                for (int k = 0; k < _targetCount; k++)
                {
                    Vector3 d = _target[k] - _o;
                    d.y = 0f;
                    _targetAng[k] = Signed(_toward, d, up) * _flip;
                    _targetRad[k] = d.magnitude;
                }
                for (int i = 1; i < _targetCount; i++)
                    for (int j = i; j > 0 && _targetAng[j] < _targetAng[j - 1]; j--)
                    {
                        float fa = _targetAng[j]; _targetAng[j] = _targetAng[j - 1]; _targetAng[j - 1] = fa;
                        float fr = _targetRad[j]; _targetRad[j] = _targetRad[j - 1]; _targetRad[j - 1] = fr;
                        Vector3 fv = _target[j]; _target[j] = _target[j - 1]; _target[j - 1] = fv;
                    }
                _hover = _o + _toward * (1.5f * size) + up * hoverH;
                float ang0 = _targetAng[0], rad0 = _targetRad[0];
                Way(Polar(_toward, _side, ang0 * 0.75f - 15f, 1.2f * wrap, restH - 0.1f));
                Way(Polar(_toward, _side, ang0 - 30f, rad0 * 0.5f, 0.55f * restH + 0.45f * _chest));
                Way(Polar(_toward, _side, ang0 - 9f, Mathf.Max(1f, rad0 - 1f), _chest + 0.6f));
                for (int k = 0; k < _targetCount; k++)
                {
                    _markTarget[k] = _wayCount;
                    Way(_target[k] + up * _chest);
                    if (k + 1 < _targetCount && _targetAng[k + 1] - _targetAng[k] > 28f)
                        Way(Polar(_toward, _side, 0.5f * (_targetAng[k] + _targetAng[k + 1]), 0.5f * (_targetRad[k] + _targetRad[k + 1]), _chest + 0.2f));
                }
                float aL = _targetAng[_targetCount - 1], rL = _targetRad[_targetCount - 1];
                Way(Polar(_toward, _side, aL + 16f, rL - 0.3f, _chest + 1.0f));
                Way(Polar(_toward, _side, aL + 42f, rL * 0.74f, _chest + 1.0f + (top - _chest - 1.0f) * 0.6f));
                Way(Polar(_toward, _side, aL + 85f, rL * 0.52f, top));
                Way(Polar(_toward, _side, aL + 130f, rL * 0.36f, top - 0.2f));
                Way(Polar(_toward, _side, aL + 175f, Mathf.Max(rL * 0.27f, 1.7f * wrap), hoverH + 0.7f));
            }
            _markHover = _wayCount;
            Way(_hover);
            // ---- and away: up off its mark as it burns out
            Way(_hover + _toward * 1.0f + up * 0.5f);
            Way(_hover + _toward * 1.3f + up * 1.9f);
            Way(_hover + _toward * 0.6f + up * 3.2f);

            // ---- its body: how far behind the head each segment rides, and how big it is
            _segCount = segments != null ? segments.Length : 0;
            if (_segOn == null || _segOn.Length != _segCount)
            {
                _segOn = new bool[_segCount];
                _segAt = new Vector3[_segCount];
                _segUp = new Vector3[_segCount];
                _segScale = new Vector3[_segCount];
                _segBack = new float[_segCount];
            }
            for (int i = 0; i < _segCount; i++)
            {
                float across = segmentAcross != null && i < segmentAcross.Length ? segmentAcross[i] : 0.5f;
                float along = segmentAlong != null && i < segmentAlong.Length ? segmentAlong[i] : 0.59f;
                _segScale[i] = new Vector3(across, across, along) * size;
                _segBack[i] = (neck + i * spacing) * size;
                _segOn[i] = false;
                _segAt[i] = _o;
                _segUp[i] = up;
                if (segments[i] != null) segments[i].gameObject.SetActive(false);
            }
            if (head != null) head.gameObject.SetActive(false);

            BeginWalk();
            _planned = true;
            _shown = false;
            _cue = 0;
            _sHead = 0f;
            _headAt = _o + up * (1.25f * _body);
            _headFwd = _f;
            _mouthAt = _headAt;
            _emitIx = 0;
            _burnNext = _segCount - 1;
            _shedAcc = 0f;
            _maneAcc = 0f;
            _breathAcc = 0f;
            _coreAcc = 0f;
            _roarAcc = 0f;
            for (int k = 0; k < MAX_TARGETS; k++) { _lit[k] = false; _burnAcc[k] = 0f; }
        }

        /// <summary>
        /// When it does what (seconds from the start of the cast): the release, the display's start and end, the attack's
        /// start, the hit, the exit, and the end of the unleash.
        /// </summary>
        private void Schedule(float tUnl, float tDisp, float tExp, float tBar, float tStrike, float tExit, float tAfter)
        {
            _tUnl = tUnl;
            _tDisp = tDisp;
            _tExp = tExp;
            _tBar = tBar;
            _tStrike = tStrike;
            _tExit = tExit;
            _tAfter = tAfter;
            float show = tExp - tDisp;
            _tRest = tDisp + 0.80f * show;
            _tRoar = tDisp + 0.84f * show;
            float attack = tStrike - tBar;
            _tHover = tStrike - Mathf.Min(0.9f, Mathf.Max(0.45f, 0.24f * attack));
            // It draws its head back just before it goes (if it has had time to settle).
            _draw = tBar - _tRest > 0.5f ? 0.45f * _size : 0f;
        }

        private void Way(Vector3 p)
        {
            if (_wayCount < MAX_WAY) _way[_wayCount++] = p;
        }

        /// <summary>A point 'r' out from the caster at 'deg' round from 'ahead' towards 'side', 'h' above their feet.</summary>
        private Vector3 Polar(Vector3 ahead, Vector3 side, float deg, float r, float h)
        {
            float a = deg * Mathf.Deg2Rad;
            return _o + (ahead * Mathf.Cos(a) + side * Mathf.Sin(a)) * r + Vector3.up * h;
        }

        private void BeginWalk()
        {
            float est = 0f;
            for (int i = 0; i + 1 < _wayCount; i++) est += Vector3.Distance(_way[i], _way[i + 1]);
            _step = Mathf.Max(0.15f, est * 1.08f / (DENSE - 8));
            _pt[0] = _way[0];
            _upv[0] = Vector3.up;
            _count = 1;
            for (int i = 0; i < _wayCount; i++) _wayS[i] = 0f;
            _bi = 0;
            _bPrev = _way[0];
            _bCarry = 0f;
            _bUp = Vector3.up;
            _bTan = (_way[1] - _way[0]).normalized;
            _built = false;
        }

        /// <summary>Walks the next 'segs' waypoints' worth of the curve into points '_step' apart.</summary>
        private void BuildSome(int segs)
        {
            int n = _wayCount;
            while (segs > 0 && _bi < n - 1)
            {
                int i = _bi;
                Vector3 p0 = _way[i > 0 ? i - 1 : 0], p1 = _way[i], p2 = _way[i + 1], p3 = _way[i + 2 < n ? i + 2 : n - 1];
                // A Catmull-Rom span from p1 to p2.
                Vector3 a = (p3 - p0) * 0.5f + (p1 - p2) * 1.5f;
                Vector3 b = p0 - p1 * 2.5f + p2 * 2f - p3 * 0.5f;
                Vector3 c = (p2 - p0) * 0.5f;
                for (int k = 1; k <= SUB; k++)
                {
                    float u = k / (float)SUB;
                    Vector3 q = ((a * u + b) * u + c) * u + p1;
                    float d = Vector3.Distance(q, _bPrev);
                    while (_bCarry + d >= _step && d > 0.00001f && _count < DENSE)
                    {
                        _bPrev = Vector3.Lerp(_bPrev, q, (_step - _bCarry) / d);
                        AddPoint(_bPrev);
                        d = Vector3.Distance(q, _bPrev);
                        _bCarry = 0f;
                    }
                    _bCarry += d;
                    _bPrev = q;
                }
                _wayS[i + 1] = (_count - 1) * _step + _bCarry;
                _bi++;
                segs--;
            }
            if (_bi < n - 1) return;
            _built = true;
            _sRest = _wayS[_markRest];
            _sHover = _wayS[_markHover];
            _sEnd = (_count - 1) * _step;
            for (int k = 0; k < _targetCount; k++) _sTarget[k] = _wayS[_markTarget[k]];
            for (int j = 0; j < TWIRLS; j++) _sLap[j] = _wayS[_markLap[j]];
        }

        /// <summary>One more point on the walked curve, and its 'up': the last one's carried along, rolling upright as it goes.</summary>
        private void AddPoint(Vector3 p)
        {
            Vector3 tan = (p - _pt[_count - 1]).normalized;
            Vector3 u = _bUp - tan * Vector3.Dot(_bUp, tan);
            u = u.sqrMagnitude > 0.00000001f ? u.normalized : _bUp;
            float level = 1f - Mathf.Abs(tan.y);
            if (level > 0.12f)
            {
                // Upright, leaning into the turn; it rolls there at a steady rate (not at all where it climbs or dives).
                Vector3 want = Vector3.up - tan * tan.y + (tan - _bTan) * (bank / _step);
                want -= tan * Vector3.Dot(want, tan);
                if (want.sqrMagnitude > 0.00000001f)
                {
                    float ang = Signed(u, want, tan);
                    float lim = rollPerMetre * _step * Mathf.Min(1f, (level - 0.12f) * 3f);
                    u = (Quaternion.AngleAxis(Mathf.Clamp(ang, -lim, lim), tan) * u).normalized;
                }
            }
            _bUp = u;
            _bTan = tan;
            _pt[_count] = p;
            _upv[_count] = u;
            _count++;
        }

        private Vector3 At(float s)
        {
            float x = s / _step;
            int k = Mathf.FloorToInt(x);
            if (k > _count - 2) k = _count - 2;
            if (k < 0) k = 0;
            return Vector3.Lerp(_pt[k], _pt[k + 1], x - k);
        }

        private Vector3 UpAt(float s)
        {
            int k = Mathf.FloorToInt(s / _step + 0.5f);
            if (k > _count - 1) k = _count - 1;
            if (k < 0) k = 0;
            return _upv[k];
        }

        /// <summary>Degrees from a to b about 'axis'.</summary>
        private float Signed(Vector3 a, Vector3 b, Vector3 axis)
        {
            float ang = Vector3.Angle(a, b);
            return Vector3.Dot(Vector3.Cross(a, b), axis) < 0f ? -ang : ang;
        }

        private float Ease(float x)
        {
            x = Mathf.Clamp01(x);
            return x * x * (3f - 2f * x);
        }

        /// <summary>How far along (0-1) after 'k' of the time: speeding up over the first 'a', steady, slowing over the last 'd'.</summary>
        private float Trap(float k, float a, float d)
        {
            k = Mathf.Clamp01(k);
            float area = 1f - a * 0.5f - d * 0.5f;
            if (k < a) return k * k / (2f * a) / area;
            if (k < 1f - d) return (k - a * 0.5f) / area;
            return 1f - (1f - k) * (1f - k) / (2f * d) / area;
        }

        /// <summary>How far along the curve its head is at 't'.</summary>
        private float HeadDistance(float t)
        {
            if (t <= _tUnl) return 0f;
            if (small) return t < tHit ? _sTarget[_targetCount - 1] * Mathf.Pow(t / tHit, 1.35f) : Mathf.Min(_sEnd, _sTarget[_targetCount - 1] + 8.5f * (t - tHit));
            if (t < _tRest) return _sRest * Trap((t - _tUnl) / Mathf.Max(0.05f, _tRest - _tUnl), 0.10f, 0.30f);
            if (t < _tBar) return _sRest - _draw * Ease((t - (_tBar - 0.35f)) / 0.35f);
            if (t < _tHover)
            {
                float s0 = _sRest - _draw;
                return s0 + (_sHover - s0) * Trap((t - _tBar) / Mathf.Max(0.05f, _tHover - _tBar), 0.30f, 0.35f);
            }
            if (t < _tExit) return _sHover;
            float k = Mathf.Clamp01((t - _tExit) / Mathf.Max(0.05f, _tAfter - _tExit));
            return _sHover + (_sEnd - _sHover) * (1f - (1f - k) * (1f - k));
        }

        /// <summary>Where its fire goes: swept along its targets and back (one target: round it a little).</summary>
        private Vector3 BreathAim(float t)
        {
            if (_targetCount <= 1)
            {
                float w = (t - _tHover) * 5f;
                return _target[0] + Vector3.up * (_chest * (0.8f + 0.25f * Mathf.Sin(w * 1.3f))) + _side * (0.35f * Mathf.Sin(w));
            }
            float span = Mathf.Max(0.2f, _tExit - _tHover);
            float u = 0.5f - 0.5f * Mathf.Cos(2f * Mathf.PI * 1.5f * (t - _tHover) / span);
            float x = u * (_targetCount - 1);
            int k = Mathf.Min(Mathf.FloorToInt(x), _targetCount - 2);
            if (k < 0) k = 0;
            return Vector3.Lerp(_target[k], _target[k + 1], x - k) + Vector3.up * (_chest * 0.9f);
        }

        /// <summary>What's left of segment i (-1 = the head) once the fire has got 'burn' segments along from the tail.</summary>
        private float Burnt(int i, float burn)
        {
            if (burn <= 0f) return 1f;
            return Mathf.Clamp01(1f - (burn - (_segCount - 1 - i)) / 3f);
        }

        // ------------------------------------------------------------------ every frame

        /// <summary>
        /// Every frame from the release, 't' seconds on: it flies.
        /// </summary>
        private void Animate(float t, float dt)
        {
            if (!_planned) return;
            if (!_built) return;
            if (t < _tUnl || t >= _tAfter)
            {
                if (_shown)
                {
                    _shown = false;
                    if (dragon != null) dragon.SetActive(false);
                }
                return;
            }
            Vector3 up = Vector3.up;
            float size = _size;
            if (!_shown)
            {
                _shown = true;
                if (dragon != null) dragon.SetActive(true);
                if (head != null) head.gameObject.SetActive(true);
            }

            // ---- the head
            float s = HeadDistance(t);
            _sHead = s;
            Vector3 p = At(s);
            Vector3 d = At(s + 0.7f * size) - p;
            if (d.sqrMagnitude < 0.0025f) d = p - At(s - 0.3f * size);
            d = d.sqrMagnitude > 0.00000001f ? d.normalized : _headFwd;
            Vector3 u = UpAt(s);
            float open = 0.06f;
            // Out of the chest: jaws wide as it bursts out.
            open = Mathf.Max(open, 0.7f * (1f - Ease((t - _tUnl) / 0.7f)));
            float hold = 0f;
            Vector3 aim = d;
            if (t >= _tRest && t < _tBar)
            {
                // Come to rest: it looks out over the caster at whoever it is about to burn, and roars.
                hold = Ease((t - _tRest) / 0.4f) * (1f - Ease((t - (_tBar - 0.2f)) / 0.2f));
                Vector3 look = (_centre + up * 1.2f - p).normalized;
                float roar = t >= _tRoar ? Ease((t - _tRoar) / 0.18f) * (1f - Ease((t - (_tExp - 0.22f)) / 0.22f)) : 0f;
                aim = (look + up * (0.55f * roar)).normalized;
                open = Mathf.Max(open, roar);
                p += up * (0.07f * size * Mathf.Sin(t * 2.6f)) + _r * (0.05f * size * Mathf.Sin(t * 1.7f));
            }
            else if (t >= _tBar && t < _tHover)
            {
                // Jaws open as it goes through them.
                for (int k = 0; k < _targetCount; k++)
                    open = Mathf.Max(open, 0.75f * Mathf.Exp(-Mathf.Abs(s - _sTarget[k]) / (1.6f * size)));
            }
            else if (t >= _tHover)
            {
                hold = Ease((t - _tHover) / 0.25f);
                if (t < _tExit)
                {
                    aim = (BreathAim(t) - p).normalized;
                    open = Mathf.Max(open, 0.85f + 0.12f * Mathf.Sin(t * 31f));
                    p += up * (0.06f * size * Mathf.Sin(t * 3.1f)) - aim * (0.05f * size * Mathf.Sin(t * 23f));
                }
                else
                {
                    // Burning away: its head lifts to the sky.
                    float k = Mathf.Clamp01((t - _tExit) / Mathf.Max(0.05f, _tAfter - _tExit));
                    aim = ((BreathAim(_tExit) - p).normalized * (1f - k) + up * (1.4f * k)).normalized;
                    open = Mathf.Max(open, 0.5f * (1f - k));
                }
            }
            if (hold > 0f) d = Vector3.Lerp(d, aim, hold).normalized;
            Vector3 level = up - d * d.y;
            if (hold > 0f && level.sqrMagnitude > 0.04f) u = Quaternion.AngleAxis(Signed(u, level, d) * hold, d) * u;
            u -= d * Vector3.Dot(u, d);
            u = u.sqrMagnitude > 0.00000001f ? u.normalized : up;
            float burn = t < _tExit ? 0f : (t - _tExit) / Mathf.Max(0.05f, _tAfter - _tExit) * (_segCount + 7);
            float headScale = Mathf.Clamp(s / (0.7f * size), 0.05f, 1f) * Burnt(-1, burn);
            Quaternion headRot = Quaternion.LookRotation(d, u);
            _headAt = p;
            _headFwd = d;
            _mouthAt = p + headRot * (mouthPoint * (size * headScale));
            if (head != null)
            {
                bool headOn = headScale > 0.01f;
                if (head.gameObject.activeSelf != headOn) head.gameObject.SetActive(headOn);
                head.SetPositionAndRotation(p, headRot);
                head.localScale = Vector3.one * Mathf.Max(0.01f, size * headScale);
            }
            if (jaw != null) jaw.localRotation = Quaternion.Euler(open * jawOpenDegrees, 0f, 0f);
            if (voice != null) voice.transform.position = p;

            // ---- the body: each segment a fixed distance behind the head on the curve, swaying, looking at the one ahead
            Vector3 ahead = p;
            int showing = 0;
            for (int i = 0; i < _segCount; i++)
            {
                Transform seg = segments[i];
                if (seg == null) continue;
                float si = s - _segBack[i];
                float k = si > 0f ? Mathf.Min(1f, si / (0.7f * size)) * Burnt(i, burn) : 0f;
                bool on = k > 0.01f;
                if (_segOn[i] != on)
                {
                    _segOn[i] = on;
                    seg.gameObject.SetActive(on);
                }
                if (si <= 0f) continue;
                Vector3 sp = At(si);
                Vector3 su = UpAt(si);
                Vector3 sd = At(si + 0.2f) - sp;
                Vector3 across = Vector3.Cross(su, sd).normalized;
                float sway = (0.03f + 0.11f * (i + 1f) / _segCount) * size;
                float ph = t * 5.5f - i * 0.55f;
                sp += across * (sway * Mathf.Sin(ph)) + su * (sway * 0.5f * Mathf.Cos(ph * 0.8f));
                Vector3 dir = ahead - sp;
                dir = dir.sqrMagnitude > 0.00000001f ? dir.normalized : d;
                if (hold > 0f && i < 6)
                {
                    // While its head is still, its neck straightens up behind it.
                    Vector3 lv = up - dir * dir.y;
                    if (lv.sqrMagnitude > 0.04f) su = Quaternion.AngleAxis(Signed(su, lv, dir) * hold * (1f - i / 6f), dir) * su;
                }
                su -= dir * Vector3.Dot(su, dir);
                su = su.sqrMagnitude > 0.00000001f ? su.normalized : up;
                ahead = sp;
                _segAt[i] = sp;
                _segUp[i] = su;
                if (!on) continue;
                if (k > 0.3f) showing++;
                seg.SetPositionAndRotation(sp, Quaternion.LookRotation(dir, su));
                seg.localScale = _segScale[i] * k;
            }

            Cues(t);
            Shed(t, dt, p, headRot, headScale, showing, burn);
            Breathe(t, dt);
        }

        /// <summary>Its voice, and the gouts of flame as it bursts out and as it roars.</summary>
        private void Cues(float t)
        {
            if (_cue == 0)
            {
                // It bursts out of the caster: a gout of flame ahead of it.
                _cue = 1;
                Gout(_o + Vector3.up * (1.25f * _body), Quaternion.LookRotation(_f + Vector3.up * 0.2f), 0.5f * _size, 40);
                if (voice != null && roarSound != null) voice.PlayOneShot(roarSound, 0.5f);
            }
            if (_cue == 1 && t >= _tRoar)
            {
                _cue = 2;
                if (voice != null && roarSound != null) voice.PlayOneShot(roarSound, 1f);
            }
            if (_cue == 2 && t >= _tHover)
            {
                _cue = 3;
                if (voice != null && breathSound != null) voice.PlayOneShot(breathSound, 0.9f);
            }
        }

        private void Gout(Vector3 at, Quaternion rot, float scale, int count)
        {
            if (breath == null || count <= 0) return;
            breath.transform.SetPositionAndRotation(at, rot);
            breath.transform.localScale = Vector3.one * scale;
            breath.Emit(count);
        }

        /// <summary>
        /// It is always shedding fire: flames off its back the whole way along (each in turn, so the whole of it burns
        /// however few a frame brings), embers with them, more from its mane; and as it burns away each length of it
        /// goes up in a puff.
        /// </summary>
        private void Shed(float t, float dt, Vector3 p, Quaternion headRot, float headScale, int showing, float burn)
        {
            if (flames == null) return;
            float size = _size;
            Vector3 maneAt = p + headRot * (manePoint * size);
            _shedAcc += dt * flameRate * size * (showing + 1) / (_segCount + 1f);
            int n = Mathf.FloorToInt(_shedAcc);
            _shedAcc -= n;
            if (n > 40) n = 40;
            for (int e = 0; e < n; e++)
            {
                _emitIx = (_emitIx + 7) % (_segCount + 1);
                int i = _emitIx;
                if (i == _segCount)
                {
                    if (headScale > 0.3f)
                    {
                        flames.transform.position = maneAt;
                        flames.transform.localScale = Vector3.one * size;
                        flames.Emit(1);
                    }
                    continue;
                }
                if (!_segOn[i]) continue;
                float r = segmentRadius != null && i < segmentRadius.Length ? segmentRadius[i] : 0.2f;
                flames.transform.position = _segAt[i] + _segUp[i] * (r * size * 0.9f);
                flames.transform.localScale = Vector3.one * (size * (0.55f + 1.7f * r));
                flames.Emit(1);
                if (i % 3 == 0 && embers != null)
                {
                    embers.transform.position = _segAt[i];
                    embers.transform.localScale = Vector3.one * size;
                    embers.Emit(1);
                }
            }
            if (headScale > 0.3f)
            {
                _maneAcc += dt * 30f;
                int m = Mathf.FloorToInt(_maneAcc);
                _maneAcc -= m;
                if (m > 0)
                {
                    flames.transform.position = maneAt;
                    flames.transform.localScale = Vector3.one * size;
                    flames.Emit(m);
                }
            }
            while (_burnNext >= 0 && Burnt(_burnNext, burn) < 0.5f)
            {
                flames.transform.position = _segAt[_burnNext];
                flames.transform.localScale = Vector3.one * (size * 1.2f);
                flames.Emit(5);
                if (embers != null)
                {
                    embers.transform.position = _segAt[_burnNext];
                    embers.transform.localScale = Vector3.one * size;
                    embers.Emit(3);
                }
                _burnNext--;
            }
        }

        /// <summary>
        /// Its roar (a gout from its jaws for as long as it lasts), and its breath: from when it pulls up before its
        /// targets until the exit, a cone of flame from its mouth to wherever BreathAim points, sized to reach; whoever
        /// the fire has reached burns until it stops.
        /// </summary>
        private void Breathe(float t, float dt)
        {
            float size = _size;
            if (t >= _tRoar && t < _tExp && breath != null)
            {
                _roarAcc += dt * 70f;
                int n = Mathf.FloorToInt(_roarAcc);
                _roarAcc -= n;
                Gout(_mouthAt, Quaternion.LookRotation(_headFwd), 0.32f * size, n);
            }
            if (t < _tHover || t >= _tExit) return;
            Vector3 aim = BreathAim(t);
            Vector3 to = aim - _mouthAt;
            float reach = to.magnitude;
            if (reach < 0.1f) return;
            Quaternion rot = Quaternion.LookRotation(to / reach);
            if (breath != null)
            {
                _breathAcc += dt * 200f;
                int n = Mathf.FloorToInt(_breathAcc);
                _breathAcc -= n;
                Gout(_mouthAt, rot, reach / 5.8f, n);
            }
            if (breathCore != null)
            {
                _coreAcc += dt * 80f;
                int n = Mathf.FloorToInt(_coreAcc);
                _coreAcc -= n;
                if (n > 0)
                {
                    breathCore.transform.SetPositionAndRotation(_mouthAt, rot);
                    breathCore.transform.localScale = Vector3.one * (reach / 5.4f);
                    breathCore.Emit(n);
                }
            }
            if (flames == null) return;
            bool arrived = t - _tHover > 0.3f;
            for (int k = 0; k < _targetCount; k++)
            {
                if (arrived && !_lit[k])
                {
                    Vector3 off = aim - _target[k];
                    off.y = 0f;
                    if (off.sqrMagnitude < 2.56f) _lit[k] = true;
                }
                if (!_lit[k]) continue;
                _burnAcc[k] += dt * 34f;
                int n = Mathf.FloorToInt(_burnAcc[k]);
                _burnAcc[k] -= n;
                for (int e = 0; e < n; e++)
                {
                    flames.transform.position = _target[k] + new Vector3(Random.Range(-0.45f, 0.45f), 0.2f + Random.value * 1.5f, Random.Range(-0.45f, 0.45f));
                    flames.transform.localScale = Vector3.one * 1.25f;
                    flames.Emit(1);
                }
            }
        }
    }
}
