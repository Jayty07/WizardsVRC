using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// Whoever casts a spell of machines does all of it themselves, in the middle of the ring, with their own two hands. What they do is worked out on a
    /// double nobody ever sees (Tools/blender/double.py). A wizard's avatar does the same by way of two stations nobody sees either: that's the one way VRChat
    /// lets a world move somebody's avatar. A monster does it with its arms. A film says what's being done (Act), and then asks where their hands are and
    /// puts its machine in them (Put): in VR they're wherever the caster's holding them.
    /// A tool, like a camera: it knows nothing of any spell. SpellCinematic says who, and when.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SpellActor : UdonSharpBehaviour
    {
        public const int LEFT = 0, RIGHT = 1;
        /// <summary>How tall the double's eyes are (m).</summary>
        public const float EYES = 1.6f;
        /// <summary>From somebody's wrist to what they're holding (of the double's size).</summary>
        private const float PALM = 0.085f;

        [Tooltip("The double, and its clips.")]
        public Transform body;
        public Animator moves;
        [Tooltip("Its head, its chest, its hips; its hands and what they hold (left, right).")]
        public Transform head, chest, hips;
        public Transform[] hands, holds;
        [Tooltip("What a wizard's avatar does until they let fly, and from there on.")]
        public VRCStation first, second;

        /// <summary>The caster: their size against the double's, where they stand and which way they face.</summary>
        [HideInInspector] public float size = 1f;
        [HideInInspector] public Vector3 home, ahead = Vector3.forward;

        private VRCPlayerApi _who;
        private bool _wizard, _mine;
        private int _in;                    // which station they're in (0: neither)
        private Transform _beast;
        private Transform[] _arms = new Transform[2];
        private Transform[] _palms = new Transform[2];
        private Transform[] _items = new Transform[2];
        private Transform _beastHead;
        private float _beastFloor;

        /// <summary>Who it is, and where they stand. player: a wizard's id, or 0; beast: a monster's body, or null; scale: a monster's size.</summary>
        public void Meet(int player, Transform beast, Vector3 at, Vector3 facing, float scale)
        {
            Leave();
            home = at;
            ahead = facing;
            _who = player > 0 ? VRCPlayerApi.GetPlayerById(player) : null;
            _wizard = player > 0 && Utilities.IsValid(_who);
            _mine = _wizard && _who.isLocal;
            _beast = _wizard ? null : beast;
            _beastHead = null;
            if (_beast != null) _beastFloor = _beast.position.y;
            for (int i = 0; i < 2; i++) { _arms[i] = null; _palms[i] = null; _items[i] = null; }
            size = 1f;
            if (_wizard) size = Mathf.Clamp(_who.GetAvatarEyeHeightAsMeters() / EYES, 0.45f, 2.2f);
            else if (_beast != null)
            {
                size = scale;
                foreach (Transform j in _beast.GetComponentsInChildren<Transform>(true))
                {
                    string n = j.name;
                    if (n == "ArmL") _arms[LEFT] = j;
                    else if (n == "ArmR") _arms[RIGHT] = j;
                    else if (n == "PalmL") _palms[LEFT] = j;
                    else if (n == "PalmR") _palms[RIGHT] = j;
                    else if (n == "ItemL") _items[LEFT] = j;
                    else if (n == "ItemR") _items[RIGHT] = j;
                    else if (n == "Head") _beastHead = j;
                }
                if (_arms[RIGHT] != null) size = Mathf.Clamp((_arms[RIGHT].position.y - _beast.position.y) / 1.38f, 0.4f, 4f);
            }
            Quaternion turn = Quaternion.LookRotation(ahead, Vector3.up);
            body.SetPositionAndRotation(home, turn);
            body.localScale = Vector3.one * size;
            first.transform.SetPositionAndRotation(home, turn);
            second.transform.SetPositionAndRotation(home, turn);
        }

        /// <summary>It begins: they're on.</summary>
        public void Enter()
        {
            body.gameObject.SetActive(true);
            for (int i = 0; i < 2; i++) if (_items[i] != null) _items[i].localScale = Vector3.zero;      // (whatever it carries is put away)
            if (_mine) { _in = 1; first.UseStation(_who); }
        }

        /// <summary>They let fly.</summary>
        public void Fly()
        {
            if (_mine && _in == 1) { _in = 2; second.UseStation(_who); }
        }

        /// <summary>Something else took them out of a station.</summary>
        public void Out(int number) { if (_in == number) _in = 0; }

        /// <summary>It's over, or cut short: they're their own again.</summary>
        public void Leave()
        {
            if (_mine && _in > 0 && Utilities.IsValid(_who)) { if (_in == 1) first.ExitStation(_who); else second.ExitStation(_who); }
            _in = 0;
            for (int i = 0; i < 2; i++) if (_items[i] != null) _items[i].localScale = Vector3.one;
            if (body != null) body.gameObject.SetActive(false);
        }

        /// <summary>What they're doing: a clip of the double's, and how far through it they are (0 to 1).</summary>
        public void Act(string clip, float k)
        {
            moves.Play(clip, 0, Mathf.Clamp(k, 0f, 0.9999f));
            if (_beast == null) return;
            // A monster stands where the double does and faces as it does, and reaches for wherever its hands are.
            Vector3 on = hips.position, to_ = hips.rotation * Vector3.forward;
            to_.y = 0f;
            if (to_.sqrMagnitude > 0.01f) _beast.SetPositionAndRotation(new Vector3(on.x, _beastFloor, on.z), Quaternion.LookRotation(to_, Vector3.up));
            for (int i = 0; i < 2; i++)
            {
                if (_arms[i] == null || _palms[i] == null) continue;
                Vector3 now = _palms[i].position - _arms[i].position, to = holds[i].position - _arms[i].position;
                if (now.sqrMagnitude > 0.0001f && to.sqrMagnitude > 0.0001f) _arms[i].rotation = Quaternion.FromToRotation(now, to) * _arms[i].rotation;
            }
        }

        /// <summary>Where what they hold in that hand is.</summary>
        public Vector3 Palm(int side)
        {
            if (_wizard && Utilities.IsValid(_who))
            {
                Vector3 hand = _who.GetBonePosition(side == LEFT ? HumanBodyBones.LeftHand : HumanBodyBones.RightHand);
                if (hand != Vector3.zero)
                {
                    Vector3 arm = hand - _who.GetBonePosition(side == LEFT ? HumanBodyBones.LeftLowerArm : HumanBodyBones.RightLowerArm);
                    return arm.sqrMagnitude > 0.0001f && arm.sqrMagnitude < 9f ? hand + arm.normalized * (PALM * size) : hand;
                }
            }
            else if (_palms[side] != null) return _palms[side].position;
            return holds[side].position;
        }

        /// <summary>Which way it points.</summary>
        public Quaternion Grip(int side) { return holds[side].rotation; }

        /// <summary>Their head (its middle).</summary>
        public Vector3 Brow()
        {
            if (_wizard && Utilities.IsValid(_who))
            {
                Vector3 p = _who.GetBonePosition(HumanBodyBones.Head);
                if (p != Vector3.zero) return p + Vector3.up * (0.08f * size);
            }
            else if (_beastHead != null) return _beastHead.position + _beastHead.rotation * new Vector3(0f, 0.26f, 0.04f) * size;
            return head.position + Vector3.up * (0.09f * size);
        }

        /// <summary>Between their eyes.</summary>
        public Vector3 Eyes()
        {
            if (_wizard && Utilities.IsValid(_who))
            {
                Vector3 l = _who.GetBonePosition(HumanBodyBones.LeftEye), r = _who.GetBonePosition(HumanBodyBones.RightEye);
                if (l != Vector3.zero && r != Vector3.zero) return (l + r) * 0.5f;
            }
            else if (_beastHead != null) return _beastHead.position + _beastHead.rotation * new Vector3(0f, 0.30f, 0.21f) * size;
            return Brow() + head.rotation * new Vector3(0f, 0.015f, 0.06f) * size;
        }

        /// <summary>Which way their head's held.</summary>
        public Quaternion Nod() { return !_wizard && _beastHead != null ? _beastHead.rotation : head.rotation; }

        /// <summary>How far apart their eyes are, against the double's (1 if there's no telling): glasses for a face with big eyes are big glasses.</summary>
        public float Apart()
        {
            if (!_wizard || !Utilities.IsValid(_who)) return 1f;
            Vector3 l = _who.GetBonePosition(HumanBodyBones.LeftEye), r = _who.GetBonePosition(HumanBodyBones.RightEye);
            return l == Vector3.zero || r == Vector3.zero ? 1f : Mathf.Clamp(Vector3.Distance(l, r) / (0.066f * size), 0.9f, 2f);
        }

        /// <summary>Their belt.</summary>
        public Vector3 Belt()
        {
            if (_wizard && Utilities.IsValid(_who))
            {
                Vector3 p = _who.GetBonePosition(HumanBodyBones.Hips);
                if (p != Vector3.zero) return p;
            }
            return hips.position;
        }

        /// <summary>Puts a thing in their hand, as they hold it; big: how much of its own size it is.</summary>
        public void Put(Transform thing, int side, float big)
        {
            thing.SetPositionAndRotation(Palm(side), Grip(side));
            thing.localScale = Vector3.one * Mathf.Max(0.001f, size * big);
        }

        /// <summary>A place by its double's own measures: x to their right, y up, z ahead.</summary>
        public Vector3 At(float x, float y, float z) { return home + (Vector3.Cross(Vector3.up, ahead) * x + Vector3.up * y + ahead * z) * size; }
    }
}
