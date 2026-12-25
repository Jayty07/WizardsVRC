using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// Bonk: a box with nine holes. Press start and tin moles pop up out of them, faster and faster; click one before he's gone
    /// and that's a point. Leave the round ones with a fuse alone. One plays at a time and everybody sees the same game: only
    /// when it began, which moles have been hit and the score are sent, and every player's own clock works out the rest.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
    public class HubBonk : UdonSharpBehaviour
    {
        public const int GOES = 44;
        [Tooltip("What stands in each hole, nine of them (it's moved up and down), and its two looks: a mole, and something you shouldn't hit.")]
        public Transform[] stands;
        public GameObject[] moles, fuses;
        [Tooltip("How far up they come (m), and how long the first of them stays and the last (s).")]
        public float rise = 0.34f, slow = 1.25f, quick = 0.55f;
        public Text label, best;
        public AudioSource bell, clang, fizz;

        [UdonSynced] private double _began;         // the server's clock when this game began (0 = nobody has played)
        [UdonSynced] private int _seed;
        [UdonSynced] private int _hitA, _hitB;      // which goes were hit: bit by bit, the first 22 and the rest
        [UdonSynced] private int _score;
        [UdonSynced] private string _who = "";
        [UdonSynced] private int _best;
        [UdonSynced] private string _bestWho = "";
        private int _seenA, _seenB, _saidScore = -1;
        private bool _on;
        private float _until;
        private Vector3[] _rest;

        private void Start()
        {
            if (stands == null) return;
            _rest = new Vector3[stands.Length];
            for (int i = 0; i < stands.Length; i++) if (stands[i] != null) _rest[i] = stands[i].localPosition;
            for (int i = 0; i < stands.Length; i++) Put(i, 0f, false);
            Idle();
        }

        /// <summary>When a go begins, counted from the start of the game (each a little shorter than the last).</summary>
        private float From(int go) { return go * slow + (quick - slow) * go * (go - 1) * 0.5f / (GOES - 1); }
        private float Lasts(int go) { return Mathf.Lerp(slow, quick, go / (GOES - 1f)); }

        private int Roll(int go, int salt)
        {
            int h = _seed * 1103 + go * 7919 + salt * 104729;
            h ^= h >> 13;
            h = h * 1274126177;
            h ^= h >> 16;
            return h & 0x7fffffff;
        }

        /// <summary>Which hole it is this go (never the same twice running), and whether it's one to leave alone.</summary>
        private int Hole(int go)
        {
            int h = Roll(go, 1) % 9;
            if (go > 0 && h == Roll(go - 1, 1) % 9) h = (h + 4) % 9;
            return h;
        }
        private bool Fuse(int go) { return go > 4 && Roll(go, 2) % 6 == 0; }
        private bool WasHit(int go) { return go < 22 ? (_hitA & (1 << go)) != 0 : (_hitB & (1 << (go - 22))) != 0; }

        private float Clock() { return _began <= 0.0 ? 1e6f : (float)(Networking.GetServerTimeInSeconds() - _began); }
        private bool Playing() { return Clock() < From(GOES); }

        public void Begin()
        {
            if (Playing()) return;
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            if (!Networking.IsOwner(me, gameObject)) Networking.SetOwner(me, gameObject);
            _seed = Random.Range(1, 100000);
            _hitA = 0;
            _hitB = 0;
            _score = 0;
            _who = me.displayName;
            _began = Networking.GetServerTimeInSeconds() + 1.2;
            RequestSerialization();
            Look();
        }

        // (A click can only send an event by its name, so there's one for each hole.)
        public void Hit0() { Hit(0); }
        public void Hit1() { Hit(1); }
        public void Hit2() { Hit(2); }
        public void Hit3() { Hit(3); }
        public void Hit4() { Hit(4); }
        public void Hit5() { Hit(5); }
        public void Hit6() { Hit(6); }
        public void Hit7() { Hit(7); }
        public void Hit8() { Hit(8); }

        private void Hit(int hole)
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Playing()) { Begin(); return; }
            if (!Utilities.IsValid(me) || !Networking.IsOwner(me, gameObject)) return;      // (somebody else's game)
            float t = Clock();
            for (int go = 0; go < GOES; go++)
            {
                float u = t - From(go), l = Lasts(go);
                if (u < 0f) return;
                if (u > l + 0.12f || Hole(go) != hole || WasHit(go)) continue;               // (a moment's grace)
                if (go < 22) _hitA |= 1 << go; else _hitB |= 1 << (go - 22);
                _score = Fuse(go) ? Mathf.Max(0, _score - 3) : _score + 1;
                if (_score > _best) { _best = _score; _bestWho = me.displayName; }
                RequestSerialization();
                Look();
                return;
            }
        }

        public override void OnDeserialization() { Look(); }

        /// <summary>What's new since we last looked: a bonk to hear, a score to show.</summary>
        private void Look()
        {
            for (int go = 0; go < GOES; go++)
            {
                bool now = WasHit(go), was = go < 22 ? (_seenA & (1 << go)) != 0 : (_seenB & (1 << (go - 22))) != 0;
                if (now && !was) Play(Fuse(go) ? fizz : clang);
            }
            _seenA = _hitA;
            _seenB = _hitB;
            if (best != null) best.text = _best > 0 ? "Best: " + _bestWho + ", " + _best : "";
        }

        private void Update()
        {
            if (stands == null || stands.Length < 9 || stands[0] == null || !stands[0].gameObject.activeInHierarchy) return;
            float t = Clock();
            bool on = t < From(GOES);
            if (on && !_on) { Play(bell); _saidScore = -1; }
            if (!on && _on)
            {
                Play(bell);
                for (int i = 0; i < 9; i++) Put(i, 0f, false);
                Say(_who + ": " + _score + (_score >= _best && _score > 0 ? "\nThe best yet!" : _score > 24 ? "\nThe moles want a word" : _score > 12 ? "\nNot bad at all" : "\nThe moles are laughing"));
                _until = Time.time + 9f;
            }
            _on = on;
            if (!on)
            {
                if (_until > 0f && Time.time > _until) Idle();
                return;
            }
            if (t < 0f) { Say("Ready..."); return; }
            for (int i = 0; i < 9; i++)
            {
                // Up out of it, a look round, and down again; a hit sends him down at once.
                float up = 0f;
                bool fuse = false;
                for (int go = 0; go < GOES; go++)
                {
                    float u = t - From(go), l = Lasts(go);
                    if (u < 0f) break;
                    if (u > l || Hole(go) != i || WasHit(go)) continue;
                    up = Mathf.Clamp01(Mathf.Min(u / (l * 0.18f), (l - u) / (l * 0.22f)));
                    fuse = Fuse(go);
                }
                Put(i, up, fuse);
            }
            if (_score != _saidScore) { _saidScore = _score; Say(_who + "\n" + _score); }
        }

        private void Put(int i, float up, bool fuse)
        {
            if (stands[i] == null || _rest == null) return;
            stands[i].localPosition = _rest[i] + Vector3.up * (up * rise);
            bool seen = up > 0.01f;
            if (moles != null && i < moles.Length && moles[i] != null && moles[i].activeSelf != (seen && !fuse)) moles[i].SetActive(seen && !fuse);
            if (fuses != null && i < fuses.Length && fuses[i] != null && fuses[i].activeSelf != (seen && fuse)) fuses[i].SetActive(seen && fuse);
        }

        private void Idle() { _until = 0f; Say("BONK!\n(click a hole to start)"); }
        private void Say(string s) { if (label != null) label.text = s; }
        private void Play(AudioSource a) { if (a != null && a.gameObject.activeInHierarchy) a.Play(); }
    }
}
