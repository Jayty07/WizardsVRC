using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// Tells the hubs' props where people are, so that a lamp can lean over, a book open and a cushion give when somebody
    /// comes near (Shaders/HubRig.cginc reads it; nothing here touches a single prop). The sixteen people nearest this
    /// player, looked for twice a second; where they stand, a few times a second for the others and every frame for the
    /// ones close by.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class HubFolk : UdonSharpBehaviour
    {
        private const int Most = 16;

        private VRCPlayerApi[] _all = new VRCPlayerApi[90];
        private VRCPlayerApi[] _near = new VRCPlayerApi[Most];
        private Vector4[] _at = new Vector4[Most];
        private float[] _far = new float[Most];
        private int _count;
        private int _id;
        private float _next;

        private void Start()
        {
            _id = VRCShader.PropertyToID("_UdonHubFolk");
            VRCShader.SetGlobalVectorArray(_id, _at);
        }

        private void Update()
        {
            if (Time.time >= _next)
            {
                _next = Time.time + 0.5f;
                Look();
            }
            for (int i = 0; i < _count; i++)
            {
                VRCPlayerApi p = _near[i];
                if (!Utilities.IsValid(p)) { _at[i] = Vector4.zero; continue; }
                Vector3 v = p.GetPosition();
                _at[i] = new Vector4(v.x, v.y, v.z, 1f);
            }
            VRCShader.SetGlobalVectorArray(_id, _at);
        }

        /// <summary>Picks the sixteen people nearest this player (themselves first).</summary>
        private void Look()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return;
            Vector3 here = me.GetPosition();
            int all = VRCPlayerApi.GetPlayerCount();
            if (all > _all.Length) _all = new VRCPlayerApi[all + 20];
            VRCPlayerApi.GetPlayers(_all);
            _count = 0;
            for (int i = 0; i < all; i++)
            {
                VRCPlayerApi p = _all[i];
                if (!Utilities.IsValid(p)) continue;
                float d = (p.GetPosition() - here).sqrMagnitude;
                int at = _count;
                while (at > 0 && _far[at - 1] > d) at--;
                if (at >= Most) continue;
                for (int k = Mathf.Min(_count, Most - 1); k > at; k--) { _far[k] = _far[k - 1]; _near[k] = _near[k - 1]; }
                _far[at] = d;
                _near[at] = p;
                if (_count < Most) _count++;
            }
            for (int i = _count; i < Most; i++) _at[i] = Vector4.zero;
        }
    }
}
