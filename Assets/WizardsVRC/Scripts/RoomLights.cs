using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// A room's light switch: click it to turn the room's light up, down or nearly out, for everyone (its windows and lamps go
    /// on glowing). A hub's light is painted into its corners, so this only tells the room's meshes how bright to draw it.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
    public class RoomLights : UdonSharpBehaviour
    {
        [Tooltip("Everything in the room that's drawn with the hub's own shader.")]
        public Renderer[] lit;
        [Tooltip("How bright each click makes it, round and round.")]
        public float[] levels = new float[] { 1f, 0.55f, 0.22f };
        public float fadeSeconds = 1.2f;
        public AudioSource click;

        [UdonSynced] private int _level;
        private float _shown = 1f;
        private MaterialPropertyBlock _block;

        private void Start() { _block = new MaterialPropertyBlock(); }

        /// <summary>Its switch was clicked.</summary>
        public void Use()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me) || levels == null || levels.Length == 0) return;
            if (!Networking.IsOwner(me, gameObject)) Networking.SetOwner(me, gameObject);
            _level = (_level + 1) % levels.Length;
            RequestSerialization();
            if (click != null && click.gameObject.activeInHierarchy) click.Play();
        }

        private void Update()
        {
            if (levels == null || levels.Length == 0) return;
            float want = levels[Mathf.Clamp(_level, 0, levels.Length - 1)];
            if (_shown == want || _block == null || lit == null) return;
            _shown = Mathf.MoveTowards(_shown, want, Time.deltaTime / Mathf.Max(0.05f, fadeSeconds));
            _block.SetFloat("_Bright", _shown);
            foreach (Renderer r in lit) if (r != null) r.SetPropertyBlock(_block);
        }
    }
}
