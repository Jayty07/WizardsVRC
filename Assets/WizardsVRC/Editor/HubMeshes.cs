using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// A hub's finished meshes, kept together in one file (Assets/WizardsVRC/Generated/Hubs/&lt;hub&gt;.asset, made on your
    /// machine, never uploaded to the repo): thousands of models merged into a few hundred pieces with their light painted in.
    /// Making them takes a minute or two, so a rebuild uses them again as long as nothing they were made from has changed.
    /// Kept as binary whatever the project's setting (as text they'd be three times the size and slow to load).
    /// </summary>
    [PreferBinarySerialization]
    public class HubMeshes : ScriptableObject
    {
        /// <summary>A fingerprint of everything the meshes were made from.</summary>
        public string madeFrom;
        public List<Mesh> meshes = new List<Mesh>();
    }
}
