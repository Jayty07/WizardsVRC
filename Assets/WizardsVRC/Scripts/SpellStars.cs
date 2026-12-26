using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// The creatures the spells call up: one for every staged spell, and the star of it from the release on, as in Wizard101
    /// (SPELL_ANIMATIONS.md). SpellCinematic runs the spell's beats and calls this for its creature's part in them:
    ///
    ///   arrival   the caster is gone from the middle of the ring; their school's stage opens there and the creature arrives on it
    ///   display   its own performance, 5 seconds of it, with a roar (or whatever it does instead) at its height
    ///   (expend   it waits, alive, while the blades, traps and shields go)
    ///   attack    it winds up and lets go halfway through: what it throws flies (SpellCinematic's bolts, in its own shapes), or
    ///             it goes itself: charges, leaps, dives, or flies right through
    ///   result    it follows through
    ///   exit      a taunt, and it leaves its own way; the stage shuts behind it
    ///
    /// Each has six clips (Arrive, Show, Idle, Attack, Strike, Leave: Tools/blender/stars_*.py), and this plays them by hand: every
    /// frame it sets how far through its clip the creature is, so each beat's clip lasts exactly as long as the beat, and every
    /// client shows the same moment. The film is shot from here too, since it has to be laid out for how big the creature is and
    /// where its face is.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SpellStars : UdonSharpBehaviour
    {
        // How a creature strikes. STAYS: it stands its ground and what it throws does the travelling. The rest go themselves.
        public const int STAYS = 0, CHARGES = 1, LEAPS = 2, DIVES = 3, PASSES = 4;
        // The beats, as bits (starMoteWhen).
        public const int ARRIVE = 1, SHOW = 2, IDLE = 4, ATTACK = 8, STRIKE = 16, LEAVE = 32;

        [Header("One entry a creature (WizardsVRCSceneBuilder.SpellStars.cs, from Models/Summons/Stars.txt)")]
        public int[] cards;
        [Tooltip("The spell's animation object it stands in, switched on while it performs.")]
        public GameObject[] holders;
        [Tooltip("What moves about the ring, and the animator that plays its clips.")]
        public Transform[] roots;
        public Animator[] anims;
        [Tooltip("Joints: the middle of its face, where what it breathes or throws comes from, and the middle of its body.")]
        public Transform[] eyes;
        public Transform[] mouths;
        public Transform[] middles;
        [Tooltip("Metres high and across, on the stage, and how much of its height the film is laid out for (a raised lance isn't).")]
        public float[] tall;
        public float[] wide;
        public float[] seen;
        [Tooltip("How far before the middle of it its face is, metres: a long one needs the camera further off.")]
        public float[] ahead;
        public int[] does;
        [Tooltip("When it cries out in its display (0-1; under 0 = it doesn't), and in its arrival.")]
        public float[] cryA;
        public float[] cryB;
        public float[] callAt;
        public AudioClip[] calls;
        public AudioClip[] cries;
        public float[] pitches;

        [Header("What comes off them (flames, snow, notes...), one after another: whose each is, in which beats (ARRIVE...), from and to when")]
        public ParticleSystem[] motes;
        public int[] moteOf;
        public int[] moteWhen;
        public float[] moteFrom;
        public float[] moteTo;

        [Header("What they throw, one after another: where each creature's begin, and how many it has")]
        public Transform[] shots;
        public int[] shotAt;
        public int[] shotCount;

        [Header("The schools' stages (indexed by look: the seven schools, General, Tech)")]
        public Transform[] stages;
        public Animator[] stageAnims;
        [Tooltip("Metres across, as modelled.")]
        public float[] stageWide;

        public AudioSource voice;

        // What the film camera should do this frame (Film), and what has just happened (Animate): SpellCinematic reads these.
        [HideInInspector] public Vector3 camPos;
        [HideInInspector] public Vector3 camLook;
        [HideInInspector] public float camShake;
        [HideInInspector] public bool arrived;
        [HideInInspector] public bool cried;

        private int _i = -1;
        private bool _on;
        private Transform _root, _eye, _mouth, _middle;
        private Animator _anim;
        // Its height, and its width; and how high the film takes it to be.
        private float _h, _w, _s, _far;
        private int _does;
        private Vector3 _home, _fwd, _right, _aim, _stop, _hit;
        private float _flip = 1f, _size = 1f;
        private bool _aoe, _cine;
        private int _targets;
        private const float STAGE = 0.06f, INSIDE = 5.6f, OUTSIDE = 9f;
        private Transform _stage;
        private Animator _stageAnim;
        private float _stageSize;
        // A stage with no creature on it (Sunfire Wyrm's, whose caster stays on it): when it opens and shuts.
        private Transform _bare;
        private Animator _bareAnim;
        private float _bareFrom, _bareTo;
        private float _t0, _tShow, _tIdle, _tAttack, _tWaveFly, _tFinal, _tFly, _tHit, _tExit, _tEnd;
        private bool _wave;
        private int _cue;
        private int _beat;
        private float _k;
        private Vector3 _at, _last, _face;
        private Vector3 _eyeNow, _midNow;
        private int _moteA, _moteB;
        private bool[] _moteOn;

        private void Start()
        {
            Hide();
        }

        /// <summary>The creature a card calls up, or -1.</summary>
        public int Find(int card)
        {
            if (cards == null) return -1;
            for (int i = 0; i < cards.Length; i++) if (cards[i] == card) return roots != null && i < roots.Length && roots[i] != null ? i : -1;
            return -1;
        }

        public bool Has(int card) { return Find(card) >= 0; }

        /// <summary>Does a card's creature go for its target itself?</summary>
        public bool GoesItself(int card)
        {
            int i = Find(card);
            return i >= 0 && does[i] != STAYS;
        }

        /// <summary>
        /// Takes the part (before Schedule). home: where it stands, on the floor; fwd: the way to its target; aim: the target (or the
        /// middle of the ones an area spell hits); stop: where it pulls up before them; hit: what its strike meets; flip: which side
        /// things lean to; stage: the school's look, or -1 for none; small: a cast with no staging, a creature half the size.
        /// </summary>
        public void Take(int card, Vector3 home, Vector3 fwd, float flip, Vector3 aim, Vector3 stop, Vector3 hit, bool aoe, int targets, int stage, float stageSize, bool small)
        {
            Hide();
            _i = Find(card);
            if (_i < 0) return;
            _root = roots[_i];
            _anim = anims[_i];
            _eye = eyes[_i];
            _mouth = mouths[_i];
            _middle = middles != null && _i < middles.Length ? middles[_i] : null;
            _size = small ? 0.55f : 1f;
            _h = tall[_i] * _size;
            _w = wide[_i] * _size;
            _s = _h * (seen != null && _i < seen.Length ? seen[_i] : 1f);
            _far = ahead != null && _i < ahead.Length ? Mathf.Max(0f, ahead[_i]) * _size : 0f;
            _does = does[_i];
            _home = home;
            _fwd = fwd;
            _right = Vector3.Cross(Vector3.up, fwd).normalized;
            _flip = flip;
            _aim = aim;
            _stop = stop;
            _hit = hit;
            _aoe = aoe;
            _targets = targets;
            _cine = !small;
            // A big one pulls up further off, so it doesn't stand in who it hits.
            Vector3 way = aim - home;
            way.y = 0f;
            float far = way.magnitude;
            float room = Mathf.Clamp(0.24f * _s + 0.17f * _w + 0.5f, 1.1f, 3.6f);
            if (far > 0.1f) _stop = aim - way / far * Mathf.Min(room, far * 0.6f);
            _stage = stage >= 0 && stages != null && stage < stages.Length ? stages[stage] : null;
            _stageAnim = _stage != null && stageAnims != null && stage < stageAnims.Length ? stageAnims[stage] : null;
            _stageSize = _stage != null ? Mathf.Max(stageSize, (_w * 0.75f + 1.2f)) / Mathf.Max(0.1f, stageWide[stage]) : 1f;
            // (Its stage is a hand's breadth thick: it stands on that.)
            if (_stage != null) _home += Vector3.up * STAGE;
            _cue = 0;
            _beat = 0;
            _at = home;
            _last = home;
            _face = fwd;
            _eyeNow = home + Vector3.up * (_h * 0.8f);
            _midNow = home + Vector3.up * (_h * 0.5f);
            _moteA = 0;
            _moteB = 0;
            if (moteOf != null)
            {
                int n = moteOf.Length;
                while (_moteA < n && moteOf[_moteA] != _i) _moteA++;
                _moteB = _moteA;
                while (_moteB < n && moteOf[_moteB] == _i) _moteB++;
                if (_moteOn == null || _moteOn.Length != n) _moteOn = new bool[n];
            }
        }

        /// <summary>
        /// When each beat begins, in the spell's own seconds. first: the wave before the strike goes at (0 = there's none); final: the
        /// strike's own wind-up begins; fly: it lets go, or sets off.
        /// </summary>
        public void Schedule(float arrive, float show, float idle, float attack, float first, float final, float fly, float hit, float exit, float end)
        {
            _t0 = arrive;
            _tShow = show;
            _tIdle = idle;
            _tAttack = attack;
            _wave = first > 0f;
            _tWaveFly = first;
            _tFinal = final;
            _tFly = fly;
            _tHit = hit;
            _tExit = exit;
            _tEnd = end;
        }

        /// <summary>
        /// Lays a stage in the middle of the ring for a spell whose rig is its own (Sunfire Wyrm), its caster still standing there:
        /// 'look' which, 'size' metres across, open from 'from' to 'to' in the spell's own seconds (BareStage plays it).
        /// </summary>
        public void LayBare(int look, Vector3 at, Vector3 fwd, float size, float from, float to)
        {
            _bare = stages != null && look >= 0 && look < stages.Length ? stages[look] : null;
            if (_bare == null) return;
            _bareAnim = stageAnims != null && look < stageAnims.Length ? stageAnims[look] : null;
            _bare.SetPositionAndRotation(at + Vector3.up * STAGE, Quaternion.LookRotation(fwd));
            _bare.localScale = Vector3.one * (size / Mathf.Max(0.1f, stageWide[look]));
            _bareFrom = from;
            _bareTo = to;
        }

        /// <summary>The bare stage at t seconds.</summary>
        public void BareStage(float t)
        {
            if (_bare == null) return;
            bool on = t >= _bareFrom && t < _bareTo;
            if (_bare.gameObject.activeSelf != on)
            {
                _bare.gameObject.SetActive(on);
                if (on && _bareAnim != null) _bareAnim.speed = 0f;
            }
            if (!on || _bareAnim == null) return;
            float open = _bareFrom + 1.1f, close = _bareTo - 0.75f;
            if (t < open) _bareAnim.Play("Arrive", 0, Mathf.Clamp(Part(t, _bareFrom, open), 0f, 0.999f));
            else if (t < close) _bareAnim.Play("Idle", 0, ((t - open) / 2.4f) % 1f);
            else _bareAnim.Play("Leave", 0, Mathf.Clamp(Part(t, close, _bareTo - 0.05f), 0f, 0.999f));
        }

        public bool Playing() { return _i >= 0; }
        public bool Goes() { return _i >= 0 && _does != STAYS; }
        public float High() { return _h; }
        public float Wide() { return _w; }
        public float Ahead() { return _far; }
        public Vector3 At() { return _at; }

        /// <summary>The middle of it, wherever it has got to.</summary>
        public Vector3 Middle() { return _middle != null && _on ? _middle.position : _at + Vector3.up * (_h * 0.5f); }

        public Vector3 Face() { return _eye != null && _on ? _eye.position : _at + Vector3.up * (_h * 0.8f); }

        /// <summary>Where what it throws or breathes leaves it.</summary>
        public Vector3 Mouth() { return _mouth != null && _on ? _mouth.position : _at + Vector3.up * (_h * 0.7f) + _fwd * (_w * 0.3f); }

        private float Ease(float x)
        {
            x = Mathf.Clamp01(x);
            return x * x * (3f - 2f * x);
        }

        private float Part(float t, float a, float b) { return Mathf.Clamp01((t - a) / Mathf.Max(0.02f, b - a)); }

        /// <summary>Its part at t seconds: where it is, how it holds itself, what comes off it, the stage under it, its voice.</summary>
        public void Animate(float t)
        {
            arrived = false;
            cried = false;
            if (_i < 0 || _root == null) return;
            if (t < _t0) return;
            if (t >= _tEnd) { Hide(); return; }
            if (!_on)
            {
                _on = true;
                if (holders[_i] != null) holders[_i].SetActive(true);
                _root.gameObject.SetActive(true);
                if (_anim != null) _anim.speed = 0f;
                if (_stage != null)
                {
                    _stage.SetPositionAndRotation(_home, Quaternion.LookRotation(_fwd));
                    _stage.localScale = Vector3.one * _stageSize;
                    _stage.gameObject.SetActive(true);
                    if (_stageAnim != null) _stageAnim.speed = 0f;
                }
            }

            // ---- which beat, and how far through its clip
            int beat;
            float k;
            string clip;
            Vector3 p = _home, face = _fwd;
            float size = 1f;
            if (t < _tShow) { beat = ARRIVE; clip = "Arrive"; k = Part(t, _t0, _tShow); }
            else if (t < _tIdle) { beat = SHOW; clip = "Show"; k = Part(t, _tShow, _tIdle); }
            else if (t < _tAttack)
            {
                // Whole turns of its idling, however long it has to wait, so that it's where it began when it strikes.
                beat = IDLE;
                clip = "Idle";
                float turns = Mathf.Max(1, Mathf.RoundToInt((_tAttack - _tIdle) / 2.4f));
                k = (Part(t, _tIdle, _tAttack) * turns) % 1f;
            }
            else if (t < _tHit)
            {
                beat = ATTACK;
                clip = "Attack";
                if (_wave && t < _tFinal)
                {
                    // The lighter one first: it lets go, and winds back again.
                    k = t < _tWaveFly ? 0.5f * Part(t, _tAttack, _tWaveFly) : 0.5f * (1f - Ease(Part(t, _tWaveFly + 0.1f, _tFinal)));
                }
                else k = t < _tFly ? 0.5f * Part(t, _wave ? _tFinal : _tAttack, _tFly) : 0.5f + 0.5f * Part(t, _tFly, _tHit);
                if (_does != STAYS && t >= _tFly)
                {
                    float x = Part(t, _tFly, _tHit);
                    Vector3 to = _does == PASSES ? new Vector3(_hit.x, _stop.y, _hit.z) : _stop;
                    float go = _does == LEAPS ? x : _does == DIVES ? x * x : Mathf.Pow(x, 1.25f);
                    p = Vector3.Lerp(_home, to, go);
                    if (_does == LEAPS) p += Vector3.up * (4f * x * (1f - x) * (1.6f + 0.35f * _h));
                    Vector3 way = to - _home;
                    way.y = 0f;
                    if (way.sqrMagnitude > 0.01f) face = way.normalized;
                }
            }
            else
            {
                bool leaving = t >= _tExit;
                beat = leaving ? LEAVE : STRIKE;
                clip = leaving ? "Leave" : "Strike";
                k = leaving ? Part(t, _tExit, _tEnd) : Part(t, _tHit, _tExit);
                if (_does != STAYS)
                {
                    Vector3 way = _stop - _home;
                    way.y = 0f;
                    if (way.sqrMagnitude > 0.01f) face = way.normalized;
                    if (_does == PASSES)
                    {
                        // On through them, up and round, and back over the ring.
                        float x = Part(t, _tHit, _tExit + 0.35f * (_tEnd - _tExit));
                        Vector3 through = new Vector3(_hit.x, _stop.y, _hit.z);
                        Vector3 beyond = through + face * (2.2f + 0.8f * _h);
                        Vector3 side = _right * (_flip * (2f + 0.7f * _h));
                        Vector3 back = _home + Vector3.up * (0.25f * _h);
                        float y = 1f - x;
                        p = through * (y * y * y) + beyond * (3f * y * y * x) + (beyond + side * 1.5f) * (3f * y * x * x) + back * (x * x * x);
                        Vector3 d = p - _last;
                        d.y = 0f;
                        if (d.sqrMagnitude > 0.0001f && x < 0.98f) face = Vector3.Slerp(_face, d.normalized, 0.3f);
                        else face = Vector3.Slerp(_face, _fwd, 0.1f);
                    }
                    else
                    {
                        p = _stop - face * ((0.35f + 0.12f * _h) * Ease(Part(t, _tHit, _tHit + 0.35f)));
                        if (leaving) face = Quaternion.Euler(0f, 165f * _flip * Ease(Part(t, _tExit, _tExit + 0.45f)), 0f) * face;
                    }
                }
            }
            // (With no staging it has no arrival and no leaving to speak of: it grows out of the air, and goes back into it.)
            if (!_cine) size = Mathf.Min(Ease((t - _t0) / 0.25f), 1f - Ease((t - (_tEnd - 0.3f)) / 0.3f));
            _beat = beat;
            _k = k;
            _last = p;
            _at = p;
            _face = face.sqrMagnitude > 0.001f ? face : _fwd;
            _root.SetPositionAndRotation(p, Quaternion.LookRotation(_face));
            _root.localScale = Vector3.one * Mathf.Max(0.01f, size * _size);
            if (_anim != null) _anim.Play(clip, 0, Mathf.Clamp(k, 0f, 0.999f));

            // ---- the stage under it
            if (_stageAnim != null)
            {
                float close = _tEnd - 0.75f;
                if (t < _tShow) _stageAnim.Play("Arrive", 0, Mathf.Clamp(Part(t, _t0, _t0 + 0.65f * (_tShow - _t0)), 0f, 0.999f));
                else if (t < close) _stageAnim.Play("Idle", 0, ((t - _tShow) / 2.4f) % 1f);
                else _stageAnim.Play("Leave", 0, Mathf.Clamp(Part(t, close, _tEnd - 0.05f), 0f, 0.999f));
            }

            Motes(beat, k);
            Voice(beat, k, t);
            // (Where its face and its middle are, run on smoothly for the film.)
            float follow = 1f - Mathf.Exp(-Time.deltaTime * (beat == ATTACK && _does != STAYS ? 30f : 9f));
            _eyeNow = Vector3.Lerp(_eyeNow, Face(), follow);
            _midNow = Vector3.Lerp(_midNow, Middle(), follow);
        }

        private void Motes(int beat, float k)
        {
            for (int m = _moteA; m < _moteB; m++)
            {
                ParticleSystem ps = motes[m];
                if (ps == null) continue;
                bool on = (moteWhen[m] & beat) != 0 && k >= moteFrom[m] && k <= moteTo[m];
                if (on == _moteOn[m]) continue;
                _moteOn[m] = on;
                if (on) ps.Play();
                else ps.Stop();
            }
        }

        private void Voice(int beat, float k, float t)
        {
            if (_cue == 0 && (beat > ARRIVE || k >= callAt[_i])) { _cue = 1; arrived = true; Say(calls[_i], 0.8f); }
            if (_cue == 1 && beat >= SHOW && (beat > SHOW || cryA[_i] < 0f || k >= cryA[_i])) { _cue = 2; if (cryA[_i] >= 0f && beat == SHOW) { cried = true; Say(cries[_i], 1f); } }
            if (_cue == 2 && beat >= SHOW && (beat > SHOW || cryB[_i] < 0f || k >= cryB[_i])) { _cue = 3; if (cryB[_i] >= 0f && beat == SHOW) { cried = true; Say(cries[_i], 1f); } }
            if (_cue == 3 && t >= _tFly) { _cue = 4; Say(calls[_i], 0.9f); }
            if (_cue == 4 && beat == LEAVE && k >= 0.18f) { _cue = 5; Say(calls[_i], 0.6f); }
        }

        private void Say(AudioClip clip, float volume)
        {
            if (voice == null || clip == null) return;
            voice.transform.position = Face();
            voice.pitch = pitches[_i] / Mathf.Sqrt(_size);
            voice.PlayOneShot(clip, volume);
        }

        // ------------------------------------------------------------------ what it throws

        /// <summary>How many of its own things it has to throw (0: SpellCinematic's plain bolts do).</summary>
        public int Shots() { return _i >= 0 && shotCount != null ? shotCount[_i] : 0; }

        /// <summary>Its i-th thing thrown, in the air at 'at', going along 'turn'.</summary>
        public void Throw(int i, Vector3 at, Quaternion turn, float size)
        {
            if (_i < 0 || shotCount == null || i >= shotCount[_i]) return;
            Transform s = shots[shotAt[_i] + i];
            if (s == null) return;
            if (!s.gameObject.activeSelf) s.gameObject.SetActive(true);
            s.SetPositionAndRotation(at, turn);
            s.localScale = Vector3.one * Mathf.Max(0.01f, size);
        }

        public void Drop(int i)
        {
            if (_i < 0 || shotCount == null || i >= shotCount[_i]) return;
            Transform s = shots[shotAt[_i] + i];
            if (s != null && s.gameObject.activeSelf) s.gameObject.SetActive(false);
        }

        /// <summary>Everything of it away.</summary>
        public void Hide()
        {
            if (_i >= 0)
            {
                for (int m = _moteA; m < _moteB; m++) if (motes[m] != null) { motes[m].Stop(); motes[m].Clear(); }
                if (_moteOn != null) for (int m = _moteA; m < _moteB && m < _moteOn.Length; m++) _moteOn[m] = false;
                for (int s = 0; s < Shots(); s++) Drop(s);
                if (_root != null) _root.gameObject.SetActive(false);
                if (holders[_i] != null) holders[_i].SetActive(false);
            }
            if (_stage != null) _stage.gameObject.SetActive(false);
            if (_bare != null) _bare.gameObject.SetActive(false);
            _bare = null;
            _i = -1;
            _on = false;
        }

        // ------------------------------------------------------------------ the film

        /// <summary>How far off the film's lens has to be for the whole of it to fill about two thirds of the picture.</summary>
        public float Fit() { return Mathf.Min(5.2f, Mathf.Max(1.30f * _s, 0.76f * _w) + 0.12f * _w + 0.3f + 0.7f * _far); }

        /// <summary>
        /// A place for the camera inside the ring, clear of the seats all round it and whoever's in them (or well outside).
        /// </summary>
        public Vector3 Clear(Vector3 p)
        {
            Vector3 o = p - _home;
            o.y = 0f;
            float r = o.magnitude;
            if (r <= INSIDE || r >= OUTSIDE) return p;
            Vector3 q = _home + o * ((r < (INSIDE + OUTSIDE) * 0.5f ? INSIDE : OUTSIDE) / r);
            return new Vector3(q.x, p.y, q.z);
        }

        private Vector3 Round(float degrees, float distance) { return Quaternion.Euler(0f, degrees * _flip, 0f) * _fwd * distance; }

        /// <summary>
        /// This frame's shot (camPos, camLook, camShake), laid out for how big it is. False: it's not the creature's moment (what it
        /// threw is in the air, or landing) and SpellCinematic shoots it. cam: the spell's own way of filming, which varies the
        /// display's three shots.
        ///   arrival   low before the stage as it opens, rising with what arrives
        ///   display   the whole of it, the camera going round; close on its face, for its cry; then from low down, looming, pushing in
        ///   attack    over its shoulder at who it's for as it winds up; then along beside it, if it goes itself
        ///   result    (if it went itself) side on, a little behind it: it, and the face of who it hit
        ///   exit      it turns its back on them: before it, for its taunt, whoever it struck behind it; then back and wide as it goes
        /// </summary>
        public bool Film(float t, int cam)
        {
            if (_i < 0) return false;
            camShake = 0f;
            Vector3 up = Vector3.up;
            float d = Fit();
            float ground = _home.y;
            // (The middle of its body, never so low that the picture's all floor.)
            Vector3 body = _midNow;
            if (body.y < ground + 0.3f * _s) body.y = ground + 0.3f * _s;
            // (And its head: whatever it does, that stays in the picture.)
            Vector3 whole = Vector3.Lerp(body, _eyeNow, 0.38f);
            if (t < _tShow)
            {
                float k = Part(t, _t0, _tShow);
                float e = Ease(k);
                camPos = _home + Round(-38f + 26f * e, d * (1.10f - 0.10f * e)) + up * ((0.16f + 0.26f * e) * _s + 0.35f);
                camLook = Vector3.Lerp(_home + up * (0.5f * _s), whole, 0.35f + 0.5f * e);
                camShake = 0.05f * Mathf.Exp(-(t - _t0) * 5f);
                return true;
            }
            if (t < _tIdle)
            {
                float k = Part(t, _tShow, _tIdle);
                // Where the close-up falls: round its first cry (or the middle).
                float cry = cryA[_i] >= 0f ? Mathf.Clamp(cryA[_i], 0.30f, 0.62f) : 0.48f;
                float a = cry - 0.13f, b = cry + 0.15f;
                if (k < a)
                {
                    float e = k / a;
                    float turn = cam == 3 ? 150f : cam == 2 ? 40f : 62f;
                    float lift = cam == 2 ? Mathf.Lerp(1.25f, 0.6f, Ease(e)) : cam == 1 ? 0.2f : 0.5f;
                    camPos = _home + Round(-12f + turn * Ease(e), d) + up * (lift * _s + 0.2f);
                    camLook = Vector3.Lerp(_home + up * (0.5f * _s), whole, 0.85f);
                }
                else if (k < b)
                {
                    // Its face. (Close, but never inside it.)
                    float e = (k - a) / (b - a);
                    float near = Mathf.Clamp(0.88f * _s, 1.4f, 4.2f) * (1f - 0.12f * e);
                    Vector3 way = Quaternion.Euler(0f, (cam == 4 ? -34f : 24f) * _flip, 0f) * _face;
                    camPos = _eyeNow + way * near - up * (0.10f * _s);
                    camLook = _eyeNow - up * (0.04f * _s);
                }
                else
                {
                    float e = Ease((k - b) / (1f - b));
                    if (cam == 4)
                    {
                        // From behind it, who it's for beyond.
                        camPos = _home - _fwd * (d * (1.0f - 0.15f * e)) + _right * (_flip * (0.5f * _w + 0.6f)) + up * (0.95f * _s);
                        camLook = Vector3.Lerp(body, _aim + up * 1.2f, 0.35f);
                    }
                    else
                    {
                        camPos = _home + Round((cam == 1 ? 30f : -30f) + 14f * e, d * (1.0f - 0.16f * e)) + up * Mathf.Max(0.35f, 0.14f * _s);
                        camLook = Vector3.Lerp(_home + up * (0.56f * _s), whole, 0.9f);
                    }
                }
                if (camPos.y < ground + 0.3f) camPos.y = ground + 0.3f;
                return true;
            }
            if (t < _tAttack) return false;
            if (t < _tFly || (_wave && t < _tFinal))
            {
                float start = _wave && t >= _tFinal ? _tFinal : _tAttack;
                float k = Ease(Part(t, start, _tFly));
                float side = _wave && t < _tFinal ? -_flip : _flip;
                // (One that climbs before it strikes is kept in the picture: further back, and looking up.)
                float high = Mathf.Max(0f, body.y - ground - 0.62f * _s);
                camPos = _home - _fwd * (d * (0.86f - 0.10f * k) + 1.25f * high) + _right * (side * (0.42f * _w + 0.9f)) + up * Mathf.Max(0.5f, 0.92f * _s + 0.5f - 0.35f * high);
                camLook = Vector3.Lerp(body, _aim + up * 1.1f, Mathf.Clamp(0.42f + 0.15f * k - 0.05f * high, 0.25f, 0.6f));
                camShake = 0.012f * k;
                return true;
            }
            if (_does == STAYS && t < _tExit) return false;
            Vector3 toward = _aim - _home;
            toward.y = 0f;
            float gap = toward.magnitude;
            toward = gap > 0.1f ? toward / gap : _fwd;
            Vector3 across = Vector3.Cross(up, toward) * _flip;
            if (t < _tHit)
            {
                // It's on its way: along beside it, a little behind, the picture opening on who it's for as it nears them.
                float k = Part(t, _tFly, _tHit);
                if (_aoe && _targets > 1)
                {
                    // At all of them: from behind it, high, and going in after it.
                    camPos = _home - toward * (d * (0.90f - 0.35f * k)) + across * (0.42f * _w + 1.5f) + up * (0.75f * _s + 1.4f);
                    camLook = Vector3.Lerp(whole, _aim + up * 0.9f, 0.35f + 0.25f * k);
                    return true;
                }
                Vector3 left = _aim - _at;
                left.y = 0f;
                float to = left.magnitude;
                // (One that leaps is high over the floor with its arms up: further off, and it's the whole of it that's looked at.)
                float leap = _does == LEAPS ? 1f : 0f;
                camPos = body + toward * (0.18f * to - 0.7f) + across * (d * (0.85f + 0.22f * leap) + 0.22f * to) + up * ((0.12f - 0.25f * leap) * _s + 0.3f);
                camLook = Vector3.Lerp(whole + up * (0.12f * leap * _s), _aim + up * (0.4f * _s + 0.5f), 0.12f + (0.33f - 0.16f * leap) * k);
                camPos.y = Mathf.Max(camPos.y, ground + 0.4f);
                return true;
            }
            if (t < _tExit)
            {
                float r = t - _tHit;
                if (_aoe && _targets > 1)
                {
                    // Everyone it went through, from the middle of the ring.
                    camPos = _home + across * 1.7f + up * 2.8f - toward * 0.4f;
                    camLook = _aim + up * 0.9f;
                    camShake = (0.05f + 0.025f * _s) * Mathf.Exp(-r * 6f);
                    return true;
                }
                Vector3 mid = Vector3.Lerp(_aim + up * 1.0f, _stop + up * (0.45f * _s), _does == PASSES ? 0.05f : 0.40f);
                camPos = mid + across * (Mathf.Max(d * 0.86f, 3.4f) + (_aoe ? 1.5f + 0.8f * Mathf.Max(0, _targets - 1) : 0f)) - toward * (1.5f + 0.25f * _w) + up * (0.22f * _s + 0.9f);
                camLook = mid;
                camShake = (0.05f + 0.025f * _s) * Mathf.Exp(-r * 6f);
                return true;
            }
            {
                float k = Part(t, _tExit, _tEnd);
                bool near = _does != STAYS && _does != PASSES;
                Vector3 here = near ? _at : _home;
                float e = Ease((k - 0.45f) / 0.55f);
                Vector3 way = near ? -toward : _fwd;
                way = Quaternion.Euler(0f, (near ? 24f : -26f) * _flip, 0f) * way;
                camPos = here + way * (d * (0.92f + 0.45f * e)) + up * (0.40f * _s + 0.4f + 0.8f * e);
                // (One that leaves by the sky is watched all the way up.)
                camLook = Vector3.Lerp(here + up * (0.55f * _s), whole, 0.65f + 0.33f * Ease(k * 2.2f));
                return true;
            }
        }
    }
}
