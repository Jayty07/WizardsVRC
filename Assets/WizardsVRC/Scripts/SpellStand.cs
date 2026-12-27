using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>One of the two unseen stations a wizard is in while they cast a spell of machines (SpellActor): it tells it if they're put out of it by something else (a respawn).</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class SpellStand : UdonSharpBehaviour
    {
        public SpellActor actor;
        public int number;

        public override void OnStationExited(VRCPlayerApi player)
        {
            if (Utilities.IsValid(player) && player.isLocal && actor != null) actor.Out(number);
        }
    }
}
