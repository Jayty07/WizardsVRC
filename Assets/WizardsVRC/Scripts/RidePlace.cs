using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// A place on something that moves (a swing, a swan boat, a carousel beast, the lift): click to get on. It tells whatever
    /// it belongs to when someone gets on or off, on everybody's side.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class RidePlace : UdonSharpBehaviour
    {
        public VRC.SDK3.Components.VRCStation station;
        public UdonSharpBehaviour ride;
        public string onBoard = "Boarded";
        public string onLeave = "Left";
        [HideInInspector] public bool taken;
        [HideInInspector] public bool mine;

        public override void Interact()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (Utilities.IsValid(me) && !taken) me.UseAttachedStation();
        }

        /// <summary>Puts you back on your feet.</summary>
        public void GetOff()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (mine && Utilities.IsValid(me) && station != null) station.ExitStation(me);
        }

        public override void OnStationEntered(VRCPlayerApi player)
        {
            taken = true;
            if (Utilities.IsValid(player) && player.isLocal) mine = true;
            if (ride != null && onBoard != "") ride.SendCustomEvent(onBoard);
        }

        public override void OnStationExited(VRCPlayerApi player)
        {
            taken = false;
            if (Utilities.IsValid(player) && player.isLocal) mine = false;
            if (ride != null && onLeave != "") ride.SendCustomEvent(onLeave);
        }
    }
}
