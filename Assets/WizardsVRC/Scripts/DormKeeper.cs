using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDK3.Persistence;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// Looks after a hub's private rooms (round the castle's rim, in Archrock's cliffs) for one player: which room they have, which they're standing in,
    /// what can be seen from where they are, who they can hear through a locked door, and the stylist's board, which follows
    /// them into whichever room they enter (as do its mirror, its lamp and whatever magic drifts about in there). What the
    /// owner chooses is sent by the room (DormRoom) and saved with their character.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class DormKeeper : UdonSharpBehaviour
    {
        // What can be chosen, in the order a room's 'look' has it.
        public const int WALLS = 0, FLOOR = 1, CEILING = 2, BED = 3, DESK = 4, SHELVES = 5, HEARTH = 6, SEATS = 7, LAMPS = 8, PICTURES = 9, PET = 10, RUG = 11, CURTAINS = 12;
        public const int CLOTH = 13, WOOD = 14, LIGHT = 15, BRIGHT = 16, CREST = 17, MAGIC = 18, CHOICES = 19;
        public const int THINGS = 10;           // bed to curtains
        /// <summary>A look has one letter for each choice: the first, the second...</summary>
        public const string LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";

        public DormRoom[] rooms;
        [Tooltip("Which house stands in each fifteen degrees of the rim, clockwise from north (-1 = a gate).")]
        public int[] houseAt;
        public float rimFrom = 137f, rimTo = 148.5f, groundFloor = 6f, storey = 5.5f;
        [Tooltip("For rooms that don't stand round a rim: the plan of where they are, cell by cell (-1 = no room), storey by storey, row by row from the south-west.")]
        public int[] plan;
        public Vector3 planFrom, planCell = Vector3.one;
        public int planWide, planDeep, planHigh;
        [Tooltip("Rooms in the castle that can be shut (nobody outside hears what's said in them either).")]
        public RoomLock[] suites;

        [Header("What there is to choose from")]
        [Tooltip("For each choice: how many there are, and all their names one after another.")]
        public int[] counts;
        public string[] names;
        public string[] choiceNames;
        [Tooltip("Meshes, style by style: bed 0-7, desk 0-7...")]
        public Mesh[] things;
        [Tooltip("What you bump into of each of them, in the same order (null: nothing).")]
        public Mesh[] bodies;
        public int styles = 8;
        public Mesh[] crests;
        [Tooltip("Walls, then floors, then ceilings: which picture on the stack, metres a tile, and its tint.")]
        public int[] surfaceLayer;
        public float[] surfaceMetres;
        public Color[] surfaceTint;
        public Color[] cloths, woods, lights;
        public float[] brightness;
        public string[] themes;
        public string[] themeNames;

        [Header("What follows you from room to room")]
        public Transform kit;
        public GameObject board;
        public Light lamp;
        public GameObject[] magic;
        public Text heading, news;
        public Text[] values;
        public GameObject stylist;              // the rows (only for the room's owner)
        public GameObject takeButton, lockButton, letInButton, outButton, leaveButton, stepOutButton;
        public Text lockLabel, letInLabel;

        [Header("The key desks (where people arrive): a plan of the rooms, a button that finds you one, who's in")]
        [Tooltip("Desk by desk: a light on the plan for every room.")]
        public Image[] deskLights;
        public Text[] deskNews, deskWho, deskButton;
        public GameObject[] deskGiveUp;
        public Color freeColour = Color.green, myColour = Color.yellow, takenColour = Color.blue, lockedColour = Color.red;
        public AudioSource keys;

        public PlayerState playerState;
        public AudioSource click;

        private int _in = -1;                   // the room I'm in
        private int _mine = -1;                 // the room I have
        private int _look;                      // which room to look at next
        private float _next, _nextVoice, _save = -1f, _said = -99f;
        private MaterialPropertyBlock _block;
        private bool _started;
        private bool[] _near;                   // rooms close enough for their doors to matter
        private bool _desksStale = true;        // somebody's taken, locked or left a room since the desks were written

        private void Start()
        {
            _block = new MaterialPropertyBlock();
            _near = new bool[rooms != null ? rooms.Length : 0];
            _started = true;
            if (kit != null) kit.gameObject.SetActive(false);
        }

        // ------------------------------------------------------------------ the lists

        /// <summary>What a look has chosen for one thing.</summary>
        public int Pick(string look, int what)
        {
            if (look == null || what >= look.Length || counts == null || what >= counts.Length) return 0;
            int v = LETTERS.IndexOf(look.Substring(what, 1));
            return v < 0 || v >= counts[what] ? 0 : v;
        }

        private string With(string look, int what, int v)
        {
            v = (v % counts[what] + counts[what]) % counts[what];
            return look.Substring(0, what) + LETTERS.Substring(v, 1) + look.Substring(what + 1);
        }

        private string NameOf(int what, int v)
        {
            int at = 0;
            for (int i = 0; i < what; i++) at += counts[i];
            return at + v < names.Length ? names[at + v] : "";
        }

        /// <summary>Nothing (null) for "none", the last choice of a thing you can do without.</summary>
        public Mesh Thing(int thing, int style)
        {
            int i = thing * styles + style;
            return style >= styles || things == null || i >= things.Length ? null : things[i];
        }

        /// <summary>What you bump into of it.</summary>
        public Mesh Body(int thing, int style)
        {
            int i = thing * styles + style;
            return style >= styles || bodies == null || i >= bodies.Length ? null : bodies[i];
        }

        public Mesh Crest(int v) { return crests == null || v >= crests.Length ? null : crests[v]; }

        public MaterialPropertyBlock Colours(string look)
        {
            if (_block == null) _block = new MaterialPropertyBlock();
            Color l = lights[Pick(look, LIGHT)];
            _block.SetColor("_Tint", Color.white);
            _block.SetColor("_Fabric", cloths[Pick(look, CLOTH)]);
            _block.SetColor("_Timber", woods[Pick(look, WOOD)]);
            _block.SetColor("_Lamp", l);
            _block.SetFloat("_Dim", brightness[Pick(look, BRIGHT)]);
            return _block;
        }

        /// <summary>which: 0 the walls, 1 the floor, 2 the ceiling.</summary>
        public void Surface(MaterialPropertyBlock b, int which, int v)
        {
            int i = v;
            for (int k = 0; k < which; k++) i += counts[k];
            b.SetFloat("_Layer", surfaceLayer[i]);
            b.SetFloat("_Metres", surfaceMetres[i]);
            b.SetColor("_Tint", surfaceTint[i]);
        }

        // ------------------------------------------------------------------ where everybody is

        /// <summary>Which room a place is in (-1 = none), worked out from its bearing rather than by asking all of them.</summary>
        public int RoomAt(Vector3 p)
        {
            if (planWide > 0)
            {
                int x = Mathf.FloorToInt((p.x - planFrom.x) / planCell.x), y = Mathf.FloorToInt((p.y - planFrom.y) / planCell.y), z = Mathf.FloorToInt((p.z - planFrom.z) / planCell.z);
                if (x < 0 || y < 0 || z < 0 || x >= planWide || y >= planHigh || z >= planDeep) return -1;
                int there = plan[(y * planDeep + z) * planWide + x];
                return there >= 0 && rooms[there] != null && rooms[there].Holds(p) ? there : -1;
            }
            float r2 = p.x * p.x + p.z * p.z;
            if (r2 < rimFrom * rimFrom || r2 > rimTo * rimTo || houseAt == null) return -1;
            float b = Mathf.Atan2(p.x, p.z) * Mathf.Rad2Deg;
            int n = houseAt.Length, bay = ((Mathf.RoundToInt(b / (360f / n)) % n) + n) % n;
            int house = houseAt[bay];
            if (house < 0) return -1;
            int i = house * 2 + (p.y > groundFloor + storey - 0.4f ? 1 : 0);
            return i < rooms.Length && rooms[i] != null && rooms[i].Holds(p) ? i : -1;
        }

        /// <summary>A number for the shut room a place is in: a dorm, or 1000 on for a suite in the castle; -1 if it's in none.</summary>
        private int ShutRoomAt(Vector3 p)
        {
            int i = RoomAt(p);
            if (i >= 0) return rooms[i].Locked() ? i : -1;
            if (suites != null)
                for (int k = 0; k < suites.Length; k++)
                    if (suites[k] != null && suites[k].IsShut() && suites[k].Holds(p)) return 1000 + k;
            return -1;
        }

        private void Update()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!_started || !Utilities.IsValid(me) || rooms == null || rooms.Length == 0) return;
            // (The castle is switched off while you're out in the streets. This isn't, nor are the rooms' own scripts, so that whose is whose stays right.)
            if (rooms[0] == null || !rooms[0].frame.gameObject.activeInHierarchy) return;
            Vector3 at = me.GetPosition();
            // Two rooms a frame: is it near enough to matter, and is its door open?
            for (int k = 0; k < 2; k++)
            {
                _look = (_look + 1) % rooms.Length;
                DormRoom r = rooms[_look];
                if (r == null) continue;
                float d = Vector3.SqrMagnitude(r.frame.position - at);
                r.SetSeen(_look == _in || (d < 900f && r.Ajar() > 0f));
                _near[_look] = d < 1200f;
            }
            // Doors swing smoothly for whoever's near.
            if (planWide > 0)
            {
                for (int k = 0; k < rooms.Length; k++) if (_near[k]) rooms[k].MoveDoor(Time.deltaTime);
            }
            else if (at.x * at.x + at.z * at.z > 110f * 110f)
            {
                float b = Mathf.Atan2(at.x, at.z) * Mathf.Rad2Deg;
                int n = houseAt.Length, bay = Mathf.RoundToInt(b / (360f / n));
                for (int k = -2; k <= 2; k++)
                {
                    int h = houseAt[((bay + k) % n + n) % n];
                    if (h < 0) continue;
                    rooms[h * 2].MoveDoor(Time.deltaTime);
                    rooms[h * 2 + 1].MoveDoor(Time.deltaTime);
                }
            }
            if (Time.time >= _next)
            {
                _next = Time.time + 0.25f;
                int now = RoomAt(at);
                if (now != _in) Enter(now);
                if (_in >= 0) rooms[_in].MindTheDoor();
                if (_desksStale) { _desksStale = false; ShowDesks(); }
            }
            if (Time.time >= _nextVoice)
            {
                _nextVoice = Time.time + 0.8f;
                Voices(me, at);
                rooms[_look].CheckOwner();
            }
            if (_save >= 0f && Time.time >= _save) { _save = -1f; Save(); }
        }

        /// <summary>Someone in a shut room and someone outside it can't hear each other.</summary>
        private void Voices(VRCPlayerApi me, Vector3 at)
        {
            int mine = ShutRoomAt(at);
            VRCPlayerApi[] all = new VRCPlayerApi[VRCPlayerApi.GetPlayerCount()];
            VRCPlayerApi.GetPlayers(all);
            foreach (VRCPlayerApi p in all)
            {
                if (!Utilities.IsValid(p) || p.isLocal) continue;
                bool apart = ShutRoomAt(p.GetPosition()) != mine;
                string was = p.GetPlayerTag("apart");
                if (apart == (was == "yes")) continue;
                p.SetPlayerTag("apart", apart ? "yes" : "no");
                p.SetVoiceGain(apart ? 0f : 15f);
                p.SetVoiceDistanceFar(apart ? 0f : 25f);
            }
        }

        private void Enter(int room)
        {
            int was = _in;
            _in = room;
            if (room >= 0) rooms[room].SetSeen(true);
            if (kit == null) return;
            kit.gameObject.SetActive(room >= 0);
            if (room < 0) return;
            kit.SetPositionAndRotation(rooms[room].frame.position, rooms[room].frame.rotation);
            if (was != room) _said = -99f;
            ShowPanel();
        }

        /// <summary>A room has changed (its owner, its lock, its look): the board and the drifting magic keep up.</summary>
        public void RoomChanged(DormRoom r)
        {
            if (!_started || r == null) return;
            if (r.Mine()) _mine = r.number;
            else if (_mine == r.number) _mine = -1;
            _desksStale = true;
            if (r.number == _in) ShowPanel();
        }

        // ------------------------------------------------------------------ the key desk

        /// <summary>The desk's big button: into your own room if you have one, else a free one is yours and you're taken to it.</summary>
        public void DeskRoom()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || rooms == null || rooms.Length == 0) return;
            if (_mine < 0 || !rooms[_mine].Mine())
            {
                // (Everyone starts looking somewhere else, so two people pressing at once don't reach for the same key.)
                int n = rooms.Length, from = me.playerId * 7 % n, found = -1;
                for (int k = 0; k < n && found < 0; k++) if (rooms[(from + k) % n].Free()) found = (from + k) % n;
                if (found < 0) { DeskSay("Every room is taken just now. Somebody might let you in: press theirs."); return; }
                TakeRoom(rooms[found]);
                if (_mine != found) return;
            }
            if (keys != null) keys.Play();
            rooms[_mine].GoIn();
        }

        /// <summary>The desk's small button: hand the key back.</summary>
        public void DeskGiveUp()
        {
            if (_mine < 0 || !rooms[_mine].Mine()) return;
            Save();
            rooms[_mine].GiveUp();
            _mine = -1;
            DeskSay("Thank you. Its look is kept with your character for next time.");
        }

        private void DeskSay(string s)
        {
            ShowDesks();
            if (deskNews != null) foreach (Text t in deskNews) if (t != null) t.text = s;
        }

        private void ShowDesks()
        {
            if (deskNews == null || deskNews.Length == 0) return;
            int n = rooms.Length, free = 0, taken = 0;
            string who = "";
            for (int i = 0; i < n; i++)
            {
                DormRoom r = rooms[i];
                if (r == null) continue;
                bool mine = r.Mine();
                Color c = freeColour;
                if (r.Free()) free++;
                else
                {
                    c = mine ? myColour : r.Locked() ? lockedColour : takenColour;
                    taken++;
                    if (taken <= 15) who += (i + 1) + ".  " + r.Whose() + (r.Locked() ? "  (locked)\n" : "\n");
                }
                for (int d = 0; d < deskNews.Length; d++) if (deskLights[d * n + i] != null) deskLights[d * n + i].color = c;
            }
            if (taken > 15) who += "and " + (taken - 15) + " more";
            bool have = _mine >= 0 && rooms[_mine].Mine();
            string news = have ? "Yours is No. " + (_mine + 1) + (rooms[_mine].Locked() ? ", and it's locked." : ".") : free > 0 ? free + " of " + n + " rooms are free." : "Every room is taken just now.";
            for (int d = 0; d < deskNews.Length; d++)
            {
                if (deskNews[d] != null) deskNews[d].text = news;
                if (deskWho[d] != null) deskWho[d].text = taken > 0 ? who : "Nobody yet. Be the first!";
                if (deskButton[d] != null) deskButton[d].text = have ? "Take me to my room" : "Give me a room";
                if (deskGiveUp[d] != null) deskGiveUp[d].SetActive(have);
            }
        }

        // ------------------------------------------------------------------ taking and leaving

        public void TakeThis() { if (_in >= 0) TakeRoom(rooms[_in]); }

        public void TakeRoom(DormRoom r)
        {
            if (r == null || !r.Free()) return;
            // One room each: taking another gives up the first.
            if (_mine >= 0 && _mine != r.number && rooms[_mine].Mine()) rooms[_mine].GiveUp();
            r.Take(Saved());
            _mine = r.number;
            Say("It's yours. Make yourself at home.");
        }

        public void LeaveRoom() { DormRoom r = MyRoomHere(); if (r != null) { Save(); r.GiveUp(); _mine = -1; Say("The room is free again. Its look is kept with your character."); } }
        public void LockRoom() { DormRoom r = MyRoomHere(); if (r != null) { r.SetLocked(!r.Locked()); Say(r.Locked() ? "Locked. Nobody outside can hear you." : "Unlocked."); } }
        public void LetIn() { DormRoom r = MyRoomHere(); if (r != null) r.LetIn(); ShowPanel(); }
        public void EveryoneOut() { DormRoom r = MyRoomHere(); if (r != null) { r.EveryoneOut(); Say("Everyone's been shown out."); } }
        public void StepOut() { if (_in >= 0) rooms[_in].StepOut(); }

        private DormRoom MyRoomHere() { return _in >= 0 && rooms[_in].Mine() ? rooms[_in] : null; }

        // ------------------------------------------------------------------ the stylist's board

        public void Less0() { Step(0, -1); } public void More0() { Step(0, 1); }
        public void Less1() { Step(1, -1); } public void More1() { Step(1, 1); }
        public void Less2() { Step(2, -1); } public void More2() { Step(2, 1); }
        public void Less3() { Step(3, -1); } public void More3() { Step(3, 1); }
        public void Less4() { Step(4, -1); } public void More4() { Step(4, 1); }
        public void Less5() { Step(5, -1); } public void More5() { Step(5, 1); }
        public void Less6() { Step(6, -1); } public void More6() { Step(6, 1); }
        public void Less7() { Step(7, -1); } public void More7() { Step(7, 1); }
        public void Less8() { Step(8, -1); } public void More8() { Step(8, 1); }
        public void Less9() { Step(9, -1); } public void More9() { Step(9, 1); }
        public void Less10() { Step(10, -1); } public void More10() { Step(10, 1); }
        public void Less11() { Step(11, -1); } public void More11() { Step(11, 1); }
        public void Less12() { Step(12, -1); } public void More12() { Step(12, 1); }
        public void Less13() { Step(13, -1); } public void More13() { Step(13, 1); }
        public void Less14() { Step(14, -1); } public void More14() { Step(14, 1); }
        public void Less15() { Step(15, -1); } public void More15() { Step(15, 1); }
        public void Less16() { Step(16, -1); } public void More16() { Step(16, 1); }
        public void Less17() { Step(17, -1); } public void More17() { Step(17, 1); }
        public void Less18() { Step(18, -1); } public void More18() { Step(18, 1); }
        public void Theme0() { Theme(0); }
        public void Theme1() { Theme(1); }
        public void Theme2() { Theme(2); }
        public void Theme3() { Theme(3); }
        public void Theme4() { Theme(4); }
        public void Theme5() { Theme(5); }
        public void Theme6() { Theme(6); }
        public void Theme7() { Theme(7); }

        private void Step(int what, int by)
        {
            DormRoom r = MyRoomHere();
            if (r == null) return;
            string look = r.Look();
            Choose(r, With(look, what, Pick(look, what) + by));
        }

        private void Theme(int k)
        {
            DormRoom r = MyRoomHere();
            if (r != null && themes != null && k < themes.Length) { Choose(r, themes[k]); Say(themeNames[k] + "."); }
        }

        /// <summary>A bit of everything, for when you can't decide.</summary>
        public void Surprise()
        {
            DormRoom r = MyRoomHere();
            if (r == null) return;
            string look = "";
            for (int i = 0; i < CHOICES; i++) look += LETTERS.Substring(i == BRIGHT ? Pick(r.Look(), i) : Random.Range(0, counts[i]), 1);
            Choose(r, look);
            Say("How's that?");
        }

        private void Choose(DormRoom r, string look)
        {
            r.SetLook(look);
            if (click != null) click.Play();
            _save = Time.time + 2f;
            ShowPanel();
        }

        private void Say(string s)
        {
            _said = Time.time;
            if (news != null) news.text = s;
            ShowPanel();
        }

        public void ShowPanel()
        {
            if (_in < 0 || _in >= rooms.Length) return;
            DormRoom r = rooms[_in];
            bool mine = r.Mine(), free = r.Free();
            string look = r.Look();
            if (heading != null) heading.text = (free ? "A free room" : mine ? "Your room" : r.Whose() + "'s room") + "  (No. " + (r.number + 1) + ")";
            if (stylist != null) stylist.SetActive(mine);
            if (takeButton != null) takeButton.SetActive(free);
            if (lockButton != null) lockButton.SetActive(mine);
            if (outButton != null) outButton.SetActive(mine);
            if (leaveButton != null) leaveButton.SetActive(mine);
            if (lockLabel != null) lockLabel.text = r.Locked() ? "Unlock the door" : "Lock the door";
            bool knock = mine && r.Locked() && r.Knocking();
            if (letInButton != null) letInButton.SetActive(knock);
            if (knock && letInLabel != null) letInLabel.text = "Let " + r.caller + " in";
            if (news != null && Time.time - _said > 8f)
                news.text = knock ? r.caller + " is at the door." : free ? "Nobody has this room. Take it and it's yours to lock and to decorate." : mine ? "Everything here can be changed." : "Make yourself comfortable.";
            if (mine && values != null)
                for (int i = 0; i < values.Length && i < CHOICES; i++) if (values[i] != null) values[i].text = NameOf(i, Pick(look, i));
            if (lamp != null)
            {
                lamp.color = lights[Pick(look, LIGHT)];
                lamp.intensity = 0.9f * brightness[Pick(look, BRIGHT)];
            }
            int m = Pick(look, MAGIC);
            if (magic != null) for (int i = 0; i < magic.Length; i++) if (magic[i] != null) magic[i].SetActive(i == m - 1);
        }

        // ------------------------------------------------------------------ kept with your character

        private string Key() { return "dorm_" + (playerState != null && playerState.activeSlot >= 0 ? playerState.activeSlot : 0); }

        private string Saved()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            string s;
            if (!Utilities.IsValid(me) || playerState == null || playerState.saveManager == null || !playerState.saveManager.isReady) return "";
            return PlayerData.TryGetString(me, Key(), out s) && s != null && s.Length >= CHOICES ? s : "";
        }

        private void Save()
        {
            DormRoom r = _mine >= 0 ? rooms[_mine] : null;
            if (r == null || !r.Mine() || playerState == null || playerState.saveManager == null || !playerState.saveManager.isReady) return;
            PlayerData.SetString(Key(), r.Look());
        }
    }
}
