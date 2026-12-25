using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// What you bump into, and what you only look at. Nothing here is a shape to see: every visible thing in the world is a
    /// model from Blender (Models), the ground of a map, water, light or a picture on a card.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Only what you bump into: a box with nothing to see.</summary>
        private static GameObject SolidBox(Transform parent, string name, Vector3 localPos, Vector3 size, Quaternion rot)
        {
            var go = Child(parent, name, localPos).gameObject;
            go.isStatic = true;
            go.transform.localRotation = rot;
            go.AddComponent<BoxCollider>().size = size;
            return go;
        }

        /// <summary>A flat picture's card, 1 x 1 m, its face to -Z, no collider (Models/Fx/Card).</summary>
        private static GameObject PictureCard()
        {
            var go = new GameObject("Picture");
            go.AddComponent<MeshFilter>().sharedMesh = Fx("Card");
            go.AddComponent<MeshRenderer>();
            return go;
        }
    }
}
