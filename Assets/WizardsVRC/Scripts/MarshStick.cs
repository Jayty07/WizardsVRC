using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>A marshmallow on a stick: hold its end over the campfire and it goes golden, then brown, then black. Shake it (Use) for a fresh one.</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class MarshStick : UdonSharpBehaviour
    {
        public Transform tip;
        public Transform fire;
        public float reach = 1.15f;
        public float seconds = 14f;
        [Tooltip("The marshmallow's own small mesh.")]
        public Renderer sweet;
        public ParticleSystem smoke;
        private float _done;
        private MaterialPropertyBlock _block;

        private void Start() { _block = new MaterialPropertyBlock(); Paint(); }
        public override void OnPickupUseDown() { _done = 0f; Paint(); }

        private void Update()
        {
            if (tip == null || fire == null || _done >= 1.2f) return;
            float d = Vector3.Distance(tip.position, fire.position);
            if (d > reach) return;
            _done += Time.deltaTime / seconds * (1.4f - d / reach);
            Paint();
            if (_done >= 1f && smoke != null && !smoke.isPlaying) smoke.Play();
        }

        private void Paint()
        {
            if (sweet == null || _block == null) return;
            // White, gold, brown, black.
            Color c = _done < 0.45f ? Color.Lerp(new Color(1f, 0.97f, 0.93f), new Color(0.95f, 0.72f, 0.36f), _done / 0.45f)
                : _done < 0.75f ? Color.Lerp(new Color(0.95f, 0.72f, 0.36f), new Color(0.45f, 0.24f, 0.1f), (_done - 0.45f) / 0.3f)
                : Color.Lerp(new Color(0.45f, 0.24f, 0.1f), new Color(0.08f, 0.06f, 0.06f), (_done - 0.75f) / 0.25f);
            _block.SetColor("_Color", c);
            sweet.SetPropertyBlock(_block);
        }
    }
}
