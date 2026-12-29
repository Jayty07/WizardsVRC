using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// A world object quests point at: click it (Interact step) or walk into its trigger (Explore step). Reports to
    /// <see cref="QuestManager"/> with its id; only the local player's progress changes.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class QuestTarget : UdonSharpBehaviour
    {
        public QuestManager questManager;
        public int targetId;
        [Tooltip("True: walking into the trigger counts (Explore). False: clicking counts (Interact).")]
        public bool isTrigger;
        public Text label;
        [Tooltip("Switched on once this target has been used (e.g. a relit lamp's flame).")]
        public GameObject usedVisual;
        [Tooltip("Switched off once this target has been used (e.g. a picked-up item).")]
        public GameObject hideWhenUsed;
        [Tooltip("Count only once per visit (clicking the same lamp twice doesn't count twice).")]
        public bool singleUse = true;

        private bool _used;
        private bool _inside;
        private bool _waiting;

        /// <summary>Already used, as far as your quests go (the quest guide points at the nearest one that isn't).</summary>
        public bool IsUsed() { return _used; }

        /// <summary>QuestManager: as it is in this wizard's story (a relit lamp burning, a picked-up parcel gone), or as new.</summary>
        public void SetUsed(bool used)
        {
            _used = used;
            if (usedVisual != null && usedVisual.activeSelf != used) usedVisual.SetActive(used);
            if (hideWhenUsed != null && hideWhenUsed.activeSelf == used) hideWhenUsed.SetActive(!used);
        }

        private void Start()
        {
            // A walk-in spot isn't clicked, so don't let it light up (or catch the pointer) like a button.
            if (isTrigger) DisableInteractive = true;
        }

        public override void Interact()
        {
            if (isTrigger || questManager == null || (singleUse && _used)) return;
            // Only counts (and changes look) when a quest actually needs it, so clicking early doesn't use it up. (Used first,
            // counted after: the next step may want the very same thing as new.)
            if (!questManager.WantsThing(targetId)) return;
            SetUsed(true);
            questManager.OnInteract(targetId);
        }

        public override void OnPlayerTriggerEnter(VRCPlayerApi player)
        {
            if (!isTrigger || !Utilities.IsValid(player) || !player.isLocal || questManager == null) return;
            _inside = true;
            questManager.OnExplore(targetId);
            // Your quest may come to this place while you're already standing in it: ask again now and then till you've gone.
            if (_waiting) return;
            _waiting = true;
            SendCustomEventDelayedSeconds(nameof(_StillHere), 1f);
        }

        public override void OnPlayerTriggerExit(VRCPlayerApi player)
        {
            if (Utilities.IsValid(player) && player.isLocal) _inside = false;
        }

        public void _StillHere()
        {
            _waiting = false;
            if (!_inside || questManager == null) return;
            // (Carried off some other way, a teleport or the whole place switched off: nobody says you've left.)
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || !gameObject.activeInHierarchy || (me.GetPosition() - transform.position).sqrMagnitude > 900f) { _inside = false; return; }
            questManager.OnExplore(targetId);
            _waiting = true;
            SendCustomEventDelayedSeconds(nameof(_StillHere), 1f);
        }
    }
}
