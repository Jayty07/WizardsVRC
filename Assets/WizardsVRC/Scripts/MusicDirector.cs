using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// Background music, local to each player: one track per situation, crossfaded as you move between them.
    ///   - Combat: while you're in a duel (any street, the arena). Starts from the top every fight.
    ///   - Character creation: on the character select screen and in the character creator.
    ///   - Hub: in Starfall Castle's grounds and the keep.
    ///   - Areas: any street, town, tower or secret-boss place with its own track (Zone > Music in the world data).
    ///     Walking into its box fades its track in and the old one out, with the same crossfade as the rest.
    ///   - Dialogue: while a cutscene line or a tower leader's greeting is spoken by someone on the list (the Dominion),
    ///     their theme plays instead of the area's, then the area's comes back.
    /// What's playing is credited wherever a label is given (over the HUD, on the map, on the title stage): the track's
    /// line from Audio/Music/MusicCredits.txt, e.g. "WildStar OST - Character Creation". SceneFade can duck everything
    /// (a scene fading out holds the current track while it goes quiet; the new place's track comes in as it fades back).
    /// The awakening dream has its own sounds, so nothing plays until its creator opens. Tracks pause when faded out and
    /// carry on where they left off, unless marked to restart. The player's music volume (book settings) scales it all.
    /// In a room with a screen or a jukebox the music makes way for whatever's on it, for as long as it's on and you can hear it,
    /// and it steps back while somebody speaks a recorded line.
    /// The tracks (and, one after the other, every other flat sound in the world) stay by your head: a flat sound should be
    /// heard wherever its object is, but some of VRChat's settings make it fade with the distance to that. Report says what
    /// the music's doing and why (the book's Sound check).
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class MusicDirector : UdonSharpBehaviour
    {
        public const int NONE = -1, HUB = 0, COMBAT = 1, CREATION = 2, FIRST_AREA = 3;

        [Header("Tracks (HUB, COMBAT, CREATION, then one per area track)")]
        public AudioSource[] sources;
        [Tooltip("Each track's volume at full music volume (evens out how loud the recordings are).")]
        public float[] trackVolume;
        [Tooltip("Start from the beginning each time the track comes back (otherwise it carries on).")]
        public bool[] restart;

        [Header("What's going on")]
        public PlayerState playerState;
        public CharacterCreator creator;
        public AwakeningSequence awakening;
        public CutscenePlayer cutscenes;
        [Tooltip("Every boss tower floor (their leader's greeting counts as dialogue).")]
        public TowerFloor[] towerFloors;

        [Header("Speakers with their own theme")]
        [Tooltip("Speaker names as they appear over dialogue (e.g. Dominion Herald).")]
        public string[] dialogueSpeakers;
        [Tooltip("Which track (index into Sources) plays while each of them speaks.")]
        public int[] dialogueTrack;

        [Header("Where the hub track plays")]
        [Tooltip("World-space boxes: the castle grounds, the keep.")]
        public Vector3[] hubMin;
        public Vector3[] hubMax;
        [Tooltip("Every screen and jukebox (the commons, the theatre, the saloon...): while one plays something you can hear, there's no other music where it's heard.")]
        public TavernJukebox[] jukeboxes;

        [Header("Areas with their own track")]
        [Tooltip("World-space boxes (a street, its boss tower, a town...). The first box you're in wins.")]
        public Vector3[] areaMin;
        public Vector3[] areaMax;
        [Tooltip("Which track (index into Sources) plays in each box.")]
        public int[] areaTrack;
        [Tooltip("What each box is, for the Inspector.")]
        public string[] areaNames;

        [Header("Heard everywhere")]
        [Tooltip("What holds the world's other flat (2D) sounds: the areas' ambience, the interface, the voices. They stay by your head too.")]
        public Transform[] flatSounds;
        [Tooltip("The voices of recorded lines: the music steps back while one speaks.")]
        public AudioSource[] voices;
        [Range(0f, 1f)] public float underVoice = 0.45f;

        public float fadeInSeconds = 2f;
        public float fadeOutSeconds = 1.2f;

        [Header("Now playing")]
        [Tooltip("Each track's credit (same order as Sources), e.g. WildStar OST - Character Creation. Blank = not credited.")]
        public string[] trackCredits;
        [Tooltip("Labels that show what's playing (the HUD's, the map's, the title stage's).")]
        public Text[] nowPlayingLabels;
        [Tooltip("Put before the credit.")]
        public string nowPlayingPrefix = "\u266A ";

        private float[] _level;
        private bool[] _started;
        // A track can take a moment to start: Play / UnPause is asked at most once a second, and if an UnPause
        // didn't get it going the next try is a fresh Play.
        private float[] _retry;
        private bool[] _unpauseTried;
        private int _want = NONE;
        private float _next;
        private float _master = 1f;
        // SceneFade's duck: everything scaled by it; while a scene is fading out the track choice is held.
        private float _duck = 1f;
        private bool _hold;
        private bool _snap;
        private float _under = 1f;
        private int _nextFlat;
        private string _credited = null;

        private void Start()
        {
            int n = sources != null ? sources.Length : 0;
            _level = new float[n];
            _started = new bool[n];
            _retry = new float[n];
            _unpauseTried = new bool[n];
            for (int i = 0; i < n; i++)
                if (sources[i] != null) { sources[i].volume = 0f; sources[i].loop = true; sources[i].spatialBlend = 0f; }
        }

        /// <summary>The player's music volume, 0 to 1 (InventoryBook's setting).</summary>
        public void SetMasterVolume(float v)
        {
            _master = Mathf.Clamp01(v);
        }

        /// <summary>
        /// SceneFade: scales all music (0 silent .. 1 normal). While 'hold' is set (the scene is fading out or dark) the
        /// track playing now is kept, so it fades with the picture instead of being swapped; when the hold ends in silence
        /// the tracks are re-chosen at once, so only the new place's music comes back.
        /// </summary>
        public void SetDuck(float level, bool hold)
        {
            _duck = Mathf.Clamp01(level);
            if (_hold && !hold && _duck <= 0.05f) _snap = true;
            _hold = hold;
        }

        /// <summary>The credit of the track playing now ("" when nothing is, or it has none).</summary>
        public string NowPlaying()
        {
            if (_want < 0 || _master <= 0.001f || trackCredits == null || _want >= trackCredits.Length) return "";
            string c = trackCredits[_want];
            return c == null ? "" : c;
        }

        private void ShowCredit()
        {
            string c = NowPlaying();
            if (c == _credited) return;
            _credited = c;
            if (nowPlayingLabels == null) return;
            string text = c.Length > 0 ? nowPlayingPrefix + c : "";
            for (int i = 0; i < nowPlayingLabels.Length; i++)
                if (nowPlayingLabels[i] != null) nowPlayingLabels[i].text = text;
        }

        private void Update()
        {
            if (sources == null || _level == null) return;
            StayByTheHead();
            if (_snap)
            {
                // Back from a dark scene: whatever was playing before is dropped outright.
                _snap = false;
                _want = Choose();
                for (int i = 0; i < _level.Length; i++) if (i != _want) _level[i] = 0f;
                _next = Time.time + 0.25f;
                ShowCredit();
            }
            else if (Time.time >= _next)
            {
                _next = Time.time + 0.25f;
                if (!_hold) _want = Choose();
                ShowCredit();
            }
            float dt = Time.deltaTime;
            _under = Mathf.MoveTowards(_under, SomebodySpeaks() ? underVoice : 1f, dt * 1.5f);
            for (int i = 0; i < sources.Length; i++)
            {
                AudioSource s = sources[i];
                if (s == null) continue;
                bool on = i == _want && _master > 0.001f;
                float target = on ? 1f : 0f;
                float rate = on ? 1f / Mathf.Max(0.05f, fadeInSeconds) : 1f / Mathf.Max(0.05f, fadeOutSeconds);
                _level[i] = Mathf.MoveTowards(_level[i], target, rate * dt);
                if (s.isPlaying) _unpauseTried[i] = false;
                else if (on && Time.time >= _retry[i])
                {
                    if (_started[i] && !Restarts(i) && !_unpauseTried[i]) { s.UnPause(); _unpauseTried[i] = true; }
                    else { s.Play(); _unpauseTried[i] = false; }
                    _started[i] = true;
                    _retry[i] = Time.time + 1f;
                }
                float tv = trackVolume != null && i < trackVolume.Length ? trackVolume[i] : 0.3f;
                s.volume = _level[i] * tv * _master * _duck * _under;
                if (!on && _level[i] <= 0f && s.isPlaying)
                {
                    if (Restarts(i)) { s.Stop(); _started[i] = false; }
                    else s.Pause();
                }
            }
        }

        /// <summary>The music every frame, the other flat sounds one a frame (each comes round about once a second).</summary>
        private void StayByTheHead()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            Vector3 head = me.GetTrackingData(VRCPlayerApi.TrackingDataType.Head).position;
            transform.position = head;
            if (flatSounds == null || flatSounds.Length == 0) return;
            _nextFlat++;
            if (_nextFlat >= flatSounds.Length) _nextFlat = 0;
            Transform t = flatSounds[_nextFlat];
            if (t != null && t.gameObject.activeInHierarchy) t.position = head;
        }

        private bool SomebodySpeaks()
        {
            if (voices == null) return false;
            for (int i = 0; i < voices.Length; i++)
                if (voices[i] != null && voices[i].isPlaying) return true;
            return false;
        }

        /// <summary>What the music is doing, in words, and whether anything is really coming out of it (the book's Sound check).</summary>
        public string Report()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (sources == null || _level == null || !Utilities.IsValid(me)) return "The music hasn't started yet.";
            if (_master <= 0.001f) return "The music is off: press the Music button on this page.";
            if (_want < 0 || _want >= sources.Length) return ScreenHeard(me.GetPosition()) ? "The music makes way for the screen that's playing here." : "There's no music in this spot.";
            AudioSource s = sources[_want];
            if (s == null || s.clip == null) return "This place's track is missing from the world.";
            string track = NowPlaying();
            if (track.Length == 0) track = s.clip.name;
            if (!s.isPlaying) return track + " should be playing here, but isn't.";
            if (_wave == null) _wave = new float[256];
            s.GetOutputData(_wave, 0);
            float loudest = 0f;
            for (int i = 0; i < _wave.Length; i++) loudest = Mathf.Max(loudest, Mathf.Abs(_wave[i]));
            string at = " (volume " + Mathf.RoundToInt(s.volume * 100f) + "%)";
            return loudest > 0.0002f ? track + " is playing" + at + ". If you can't hear it, look at VRChat's own World volume." : track + " is playing" + at + ", but no sound is coming out of it.";
        }
        private float[] _wave;

        private bool Restarts(int i)
        {
            return restart != null && i < restart.Length && restart[i];
        }

        private int Choose()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return NONE;
            if (playerState != null && playerState.inCombat) return COMBAT;
            int talk = DialogueTrack();
            if (talk >= 0) return talk;
            if (creator != null && creator.IsOpen()) return CREATION;
            if (awakening != null && awakening.IsRunning()) return NONE;
            if (playerState != null && !playerState.HasCharacter()) return CREATION;
            Vector3 p = me.GetPosition();
            if (ScreenHeard(p)) return NONE;
            int area = AreaTrack(p);
            if (area >= 0) return area;
            if (InHub(p)) return HUB;
            return NONE;
        }

        /// <summary>The theme of whoever is speaking to the player right now, or -1.</summary>
        private int DialogueTrack()
        {
            if (dialogueSpeakers == null || dialogueTrack == null || dialogueSpeakers.Length == 0) return -1;
            if (cutscenes != null && cutscenes.IsPlaying())
            {
                int t = SpeakerTrack(cutscenes.CurrentSpeaker());
                if (t >= 0) return t;
            }
            if (towerFloors != null)
                for (int i = 0; i < towerFloors.Length; i++)
                {
                    TowerFloor f = towerFloors[i];
                    if (f == null || !f.IsTalking()) continue;
                    int t = SpeakerTrack(f.speaker);
                    if (t >= 0) return t;
                }
            return -1;
        }

        private int SpeakerTrack(string speaker)
        {
            if (string.IsNullOrEmpty(speaker)) return -1;
            for (int i = 0; i < dialogueSpeakers.Length && i < dialogueTrack.Length; i++)
            {
                if (dialogueSpeakers[i] != speaker) continue;
                int t = dialogueTrack[i];
                if (t >= 0 && sources != null && t < sources.Length) return t;
            }
            return -1;
        }

        /// <summary>The track of the first area box the player stands in, or -1.</summary>
        private int AreaTrack(Vector3 p)
        {
            if (areaMin == null || areaMax == null || areaTrack == null) return -1;
            for (int i = 0; i < areaMin.Length && i < areaMax.Length && i < areaTrack.Length; i++)
            {
                Vector3 a = areaMin[i], b = areaMax[i];
                if (p.x >= a.x && p.x <= b.x && p.y >= a.y && p.y <= b.y && p.z >= a.z && p.z <= b.z)
                {
                    int t = areaTrack[i];
                    if (t >= 0 && sources != null && t < sources.Length) return t;
                    return -1;
                }
            }
            return -1;
        }

        private bool InHub(Vector3 p)
        {
            if (hubMin == null || hubMax == null) return false;
            for (int i = 0; i < hubMin.Length && i < hubMax.Length; i++)
            {
                Vector3 a = hubMin[i], b = hubMax[i];
                if (p.x >= a.x && p.x <= b.x && p.y >= a.y && p.y <= b.y && p.z >= a.z && p.z <= b.z) return true;
            }
            return false;
        }

        /// <summary>Is there a song on a screen or a jukebox here, that this player can hear?</summary>
        private bool ScreenHeard(Vector3 p)
        {
            if (jukeboxes == null) return false;
            for (int i = 0; i < jukeboxes.Length; i++)
            {
                TavernJukebox j = jukeboxes[i];
                if (j != null && j.IsHeard() && j.Contains(p)) return true;
            }
            return false;
        }
    }
}
