using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;
using VRC.SDK3.UdonNetworkCalling;
using VRC.Udon.Common.Interfaces;

namespace WizardsVRC
{
    /// <summary>
    /// One of the private rooms round the castle's rim. Anybody without a room can take a free one: it's theirs until they
    /// give it up or leave. The one whose room it is can lock it (nobody but the people they let in can come through the
    /// door, and nobody outside hears them), show everyone out, and have it look however they like: 'look' holds one letter
    /// for each thing that can be chosen (DormKeeper has the lists). Whoever's inside can always step out.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
    public class DormRoom : UdonSharpBehaviour
    {
        public DormKeeper keeper;
        public int number;
        [Tooltip("The room's own frame: the middle of the wall the door's in, at the floor, +Z into the room.")]
        public Transform frame;
        [Tooltip("What's in the room; only there when somebody could see it.")]
        public GameObject inside;
        [Tooltip("What its owner can swap, in DormKeeper's order from the bed on.")]
        public MeshFilter[] things;
        [Tooltip("What you bump into of each of those (null: it's flat, or hung up).")]
        public MeshCollider[] bodies;
        [Tooltip("The pens in the tray under the board.")]
        public StarPen[] pens;
        [Tooltip("Everything that wears the room's cloth, wood and lamplight.")]
        public Renderer[] painted;
        [Tooltip("The door, its crest and the plate: seen from outside whether or not the room is.")]
        public Renderer[] fronts;
        public Renderer walls, floors, ceiling;
        public Transform door;
        public GameObject doorway;              // what stops you when it's shut
        public MeshFilter crest;
        public Text plate;
        public Transform outside, within;
        public AudioSource knock;
        [Tooltip("How it looks until somebody's taken it.")]
        public string first = "";

        [UdonSynced] private int _whose;        // the player who has it (0 = free)
        [UdonSynced] private string _name = "";
        [UdonSynced] private string _look = "";
        [UdonSynced] private string _guests = "|";
        [UdonSynced] private bool _locked;
        [UdonSynced] private bool _open;
        private string _worn = "";
        private bool _seen;
        private float _swing = -1f;
        private float _knocked = -99f;
        [HideInInspector] public string caller = "";       // who knocked last (the owner's own client)
        [HideInInspector] public int callerId;

        // ------------------------------------------------------------------ what it is

        public bool Free() { return _whose == 0; }
        public bool Mine() { VRCPlayerApi me = Networking.LocalPlayer; return Utilities.IsValid(me) && _whose == me.playerId; }
        public bool Locked() { return _locked; }
        public string Whose() { return _name; }
        public string Look() { return _look.Length >= DormKeeper.CHOICES ? _look : first; }
        public bool Knocking() { return Time.time - _knocked < 30f; }

        /// <summary>Whether this player may come in when it's locked.</summary>
        public bool Welcome(int playerId) { return playerId == _whose || _guests.Contains("|" + playerId + "|"); }

        public bool Holds(Vector3 at)
        {
            if (frame == null) return false;
            Vector3 p = Quaternion.Inverse(frame.rotation) * (at - frame.position);
            return p.x > -5.4f && p.x < 5.4f && p.z > -0.05f && p.z < 9.3f && p.y > -0.6f && p.y < 4.9f;
        }

        // ------------------------------------------------------------------ taking it, giving it up

        /// <summary>Makes it the local player's (the keeper has checked they have no other).</summary>
        public void Take(string look)
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || !Free()) return;
            Own();
            _whose = me.playerId;
            _name = me.displayName;
            _look = look != null && look.Length >= DormKeeper.CHOICES ? look : first;
            _guests = "|";
            _locked = false;
            Send();
        }

        public void GiveUp()
        {
            if (!Mine()) return;
            Own();
            Empty();
        }

        private void Empty()
        {
            _whose = 0;
            _name = "";
            _look = "";
            _guests = "|";
            _locked = false;
            Send();
        }

        /// <summary>The keeper asks every so often: a room whose owner has left the world is free again.</summary>
        public void CheckOwner()
        {
            if (_whose == 0 || !Networking.IsOwner(gameObject)) return;
            if (!Utilities.IsValid(VRCPlayerApi.GetPlayerById(_whose))) Empty();
        }

        public void SetLook(string look)
        {
            if (!Mine() || look == _look) return;
            Own();
            _look = look;
            Send();
        }

        // ------------------------------------------------------------------ the door

        /// <summary>The door itself (either side), for anyone.</summary>
        public void DoorClicked()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            bool in_ = Holds(me.GetPosition());
            if (!_locked) { SendCustomNetworkEvent(NetworkEventTarget.Owner, nameof(SwingDoor)); return; }
            if (in_) { StepOut(); return; }
            if (Welcome(me.playerId)) { if (within != null) me.TeleportTo(within.position, within.rotation); return; }
            SendCustomNetworkEvent(NetworkEventTarget.All, nameof(Knocked), me.playerId);
        }

        /// <summary>The plate beside the door: take a free room, lock or unlock your own, knock at someone else's.</summary>
        public void PlateClicked()
        {
            if (Free()) { if (keeper != null) keeper.TakeRoom(this); }
            else if (Mine()) SetLocked(!_locked);
            else DoorClicked();
        }

        /// <summary>Pressed on the key desk's plan: into your own room, to the doorstep of any other (facing its door).</summary>
        public void Visit()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            if (Mine()) GoIn();
            else if (outside != null) me.TeleportTo(outside.position, outside.rotation * Quaternion.Euler(0f, 180f, 0f));
        }

        /// <summary>Takes its owner inside, wherever they are.</summary>
        public void GoIn()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || within == null || !Mine()) return;
            SetSeen(true);
            me.TeleportTo(within.position, within.rotation);
        }

        public void SwingDoor()
        {
            if (!Networking.IsOwner(gameObject) || _locked) return;
            _open = !_open;
            Send();
        }

        [NetworkCallable]
        public void Knocked(int playerId)
        {
            if (knock != null && knock.gameObject.activeInHierarchy) knock.Play();
            if (!Mine()) return;
            VRCPlayerApi p = VRCPlayerApi.GetPlayerById(playerId);
            if (!Utilities.IsValid(p)) return;
            _knocked = Time.time;
            caller = p.displayName;
            callerId = playerId;
            if (keeper != null) keeper.ShowPanel();
        }

        /// <summary>The owner lets in whoever knocked last.</summary>
        public void LetIn()
        {
            if (!Mine() || callerId == 0) return;
            Own();
            if (!Welcome(callerId)) _guests += callerId + "|";
            Send();
            _knocked = -99f;
            SendCustomNetworkEvent(NetworkEventTarget.All, nameof(ComeIn), callerId);
        }

        [NetworkCallable]
        public void ComeIn(int playerId)
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || me.playerId != playerId || within == null) return;
            if (Vector3.Distance(me.GetPosition(), frame.position) < 14f) me.TeleportTo(within.position, within.rotation);
        }

        public void SetLocked(bool on)
        {
            if (!Mine()) return;
            Own();
            _locked = on;
            if (on)
            {
                // Everyone in the room when it's locked is a guest.
                _open = false;
                VRCPlayerApi[] all = new VRCPlayerApi[VRCPlayerApi.GetPlayerCount()];
                VRCPlayerApi.GetPlayers(all);
                foreach (VRCPlayerApi p in all)
                    if (Utilities.IsValid(p) && !Welcome(p.playerId) && Holds(p.GetPosition())) _guests += p.playerId + "|";
            }
            Send();
        }

        /// <summary>Shows everyone but its owner out, and locks up after them.</summary>
        public void EveryoneOut()
        {
            if (!Mine()) return;
            Own();
            _guests = "|";
            _locked = true;
            _open = false;
            Send();
        }

        public void StepOut()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (Utilities.IsValid(me) && outside != null) me.TeleportTo(outside.position, outside.rotation);
        }

        /// <summary>The keeper asks while you're in here: somebody who isn't welcome in a locked room is set down on its doorstep.</summary>
        public void MindTheDoor()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (_locked && Utilities.IsValid(me) && !Welcome(me.playerId)) StepOut();
        }

        // ------------------------------------------------------------------ keeping in step

        private void Own()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (Utilities.IsValid(me) && !Networking.IsOwner(me, gameObject)) Networking.SetOwner(me, gameObject);
        }

        private void Send()
        {
            RequestSerialization();
            Show();
        }

        private void Start() { Show(); }
        public override void OnDeserialization() { Show(); }

        private void Show()
        {
            if (plate != null) plate.text = "No. " + (number + 1) + "\n" + (_whose == 0 ? "Free room\n(click to take it)" : _name + (_locked ? "\n(locked)" : "\n(come in)"));
            if (_seen) Wear();
            WearCrest();
            if (keeper != null) keeper.RoomChanged(this);
        }

        /// <summary>Whether what's inside is there to be seen (the keeper decides, by where you are).</summary>
        public void SetSeen(bool on)
        {
            if (_seen == on) return;
            _seen = on;
            // (Pens left lying about go back to their tray as the room's put away.)
            if (!on && pens != null) foreach (StarPen p in pens) if (p != null) p.TidyAway();
            if (inside != null) inside.SetActive(on);
            if (on) Wear();
        }

        /// <summary>0 shut to 1 wide open.</summary>
        public float Ajar() { return Mathf.Max(0f, _swing); }

        /// <summary>Swings the door towards where it should be (called every frame while you're near).</summary>
        public void MoveDoor(float dt)
        {
            float want = _open ? 1f : 0f;
            if (_swing < 0f) _swing = want;
            else if (_swing == want) return;
            else _swing = Mathf.MoveTowards(_swing, want, dt * 1.6f);
            float e = _swing * _swing * (3f - 2f * _swing);
            if (door != null) door.localRotation = Quaternion.Euler(0f, -90f * e, 0f);
            if (doorway != null && doorway.activeSelf != _swing < 0.35f) doorway.SetActive(_swing < 0.35f);
        }

        // ------------------------------------------------------------------ how it looks

        private void WearCrest()
        {
            if (keeper == null || crest == null) return;
            string look = Look();
            Mesh m = keeper.Crest(keeper.Pick(look, DormKeeper.CREST));
            if (crest.sharedMesh != m) crest.sharedMesh = m;
            if (fronts == null) return;
            MaterialPropertyBlock b = keeper.Colours(look);
            foreach (Renderer r in fronts) if (r != null) r.SetPropertyBlock(b);
        }

        private void Wear()
        {
            string look = Look();
            if (keeper == null || look == _worn || look.Length < DormKeeper.CHOICES) return;
            _worn = look;
            if (things != null)
                for (int i = 0; i < things.Length; i++)
                {
                    if (things[i] == null) continue;
                    Mesh m = keeper.Thing(i, keeper.Pick(look, DormKeeper.BED + i));
                    things[i].sharedMesh = m;
                    things[i].gameObject.SetActive(m != null);
                    if (bodies == null || i >= bodies.Length || bodies[i] == null) continue;
                    Mesh body = keeper.Body(i, keeper.Pick(look, DormKeeper.BED + i));
                    bodies[i].sharedMesh = body;
                    bodies[i].enabled = body != null;
                }
            MaterialPropertyBlock b = keeper.Colours(look);
            if (painted != null) foreach (Renderer r in painted) if (r != null) r.SetPropertyBlock(b);
            keeper.Surface(b, 0, keeper.Pick(look, DormKeeper.WALLS));
            if (walls != null) walls.SetPropertyBlock(b);
            keeper.Surface(b, 1, keeper.Pick(look, DormKeeper.FLOOR));
            if (floors != null) floors.SetPropertyBlock(b);
            keeper.Surface(b, 2, keeper.Pick(look, DormKeeper.CEILING));
            if (ceiling != null) ceiling.SetPropertyBlock(b);
        }
    }
}
