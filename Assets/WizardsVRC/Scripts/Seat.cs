using UdonSharp;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// A chair, stool or bench seat: click it to sit (uses the VRCStation on the same object). While you sit, nobody carries
    /// you off for being somewhere there's no way out of on foot (LocationKeeper).
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class Seat : UdonSharpBehaviour
    {
        public LocationKeeper keeper;

        public override void Interact()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (Utilities.IsValid(me)) me.UseAttachedStation();
        }

        public override void OnStationEntered(VRCPlayerApi player)
        {
            if (keeper != null && Utilities.IsValid(player) && player.isLocal) keeper.SatDown();
        }

        public override void OnStationExited(VRCPlayerApi player)
        {
            if (keeper != null && Utilities.IsValid(player) && player.isLocal) keeper.GotUp();
        }
    }
}
