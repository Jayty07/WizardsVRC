using UdonSharp;
using VRC.SDKBase;
using VRC.Udon.Common.Interfaces;

namespace WizardsVRC
{
    /// <summary>The stand a set of star pens lives in: click it to wipe their drawings and call the pens home, for everyone.</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.NoVariableSync)]
    public class PenStand : UdonSharpBehaviour
    {
        public StarPen[] pens;

        public override void Interact()
        {
            SendCustomNetworkEvent(NetworkEventTarget.All, nameof(WipeAll));
            if (pens != null) foreach (StarPen p in pens) if (p != null) p.PutBack();
        }

        public void WipeAll() { if (pens != null) foreach (StarPen p in pens) if (p != null) p.Wipe(); }
    }
}
