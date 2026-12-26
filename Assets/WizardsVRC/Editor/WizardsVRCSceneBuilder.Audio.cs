using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Every sound in the world is a plain Unity AudioSource, with nothing of VRChat's on it: what you hear in the editor is
    /// what you hear in VRChat.
    ///
    /// The SDK would like a "VRC Spatial Audio Source" on each of them, and its Auto Fix puts one on. That part is most
    /// likely what silenced the uploaded world: by VRChat's documentation a sound with it drops off with the distance to its
    /// object (40 m, unless set otherwise) even when it's flat (2D) and "Enable Spatialization" is off, and the music, the
    /// interface and the voices stood in the middle of the map, hundreds of metres from anybody. (On 3D sounds it adds
    /// 10 dB and a falloff of its own.) So:
    ///   - a rebuild leaves every sound without it (PlainSound), and so does WizardsVRC > Fix Sound for the open scene;
    ///   - whenever the world is packed, for an upload or a Build &amp; Test, any that Auto Fix put on since is taken off again
    ///     (PlainSoundBuildStep), so pressing Auto Fix does no harm. The SDK's warning about it is only a warning;
    ///   - and the flat sounds follow your head all the same (MusicDirector), so that none of them is ever far from you.
    ///
    /// And how loud everything is (VolumeFor): the music comes first, and the rest is set against it.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        // ================================================================== how loud everything is
        // Recordings differ: one track is 15 dB louder than another. How loud each is by itself is measured
        // (Audio/Loudness.txt, written by Tools/measure_loudness.py), and its volume follows from how loud it ought to be:
        // the music the same everywhere, the ambience 10 dB under it (about half as loud), a fire or a fountain a little
        // over that when you're right beside it. In LUFS, what broadcasters go by. (These are the numbers to change the mix with.)
        private const string LoudnessPath = "Assets/WizardsVRC/Audio/Loudness.txt";
        /// <summary>The music at full music volume; and in a duel, where more goes on over it.</summary>
        private const float MusicLufs = -20f, CombatMusicLufs = -19f;
        /// <summary>An area's bed of ambience; and a spot sound (a fire, falling water) right beside it, set at the volume 0.5.</summary>
        private const float BedLufs = -30f, SpotLufs = -28f;
        /// <summary>The loudest moment of what somebody sets off: a bell, a knock, a lift's chime (HubSpeaker).</summary>
        private const float ThingLufs = -16f;
        /// <summary>The volume of a duel's own sounds (hits, spells, what the monsters say): the fight's music is heard through them.</summary>
        private const float DuelVolume = 0.9f;
        /// <summary>A recording nobody has measured is taken for an ordinary loud one.</summary>
        private const float UnmeasuredLufs = -16f;

        private sealed class Measured { public float lufs; public long bytes; }
        private static Dictionary<string, Measured> _loudness;
        private static DateTime _loudnessRead;
        private static readonly HashSet<string> _loudnessSaid = new HashSet<string>();

        /// <summary>The volume at which a clip is as loud as asked (at most 1). 'path' is its file, to see whether it's still the one that was measured.</summary>
        private static float VolumeFor(string path, float lufs)
        {
            if (File.Exists(LoudnessPath) && (_loudness == null || File.GetLastWriteTimeUtc(LoudnessPath) != _loudnessRead))
            {
                _loudnessRead = File.GetLastWriteTimeUtc(LoudnessPath);
                _loudness = new Dictionary<string, Measured>(StringComparer.OrdinalIgnoreCase);
                _loudnessSaid.Clear();
                foreach (string raw in File.ReadAllLines(LoudnessPath))
                {
                    // Name = LUFS | the file's size in bytes
                    int eq = raw.IndexOf('=');
                    if (eq <= 0 || raw.TrimStart().StartsWith("#")) continue;
                    string[] v = raw.Substring(eq + 1).Split('|');
                    var m = new Measured();
                    if (!float.TryParse(v[0].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out m.lufs)) continue;
                    if (v.Length > 1) long.TryParse(v[1].Trim(), NumberStyles.Integer, CultureInfo.InvariantCulture, out m.bytes);
                    _loudness[raw.Substring(0, eq).Trim()] = m;
                }
            }
            string name = Path.GetFileNameWithoutExtension(path);
            Measured own;
            bool known = _loudness != null && _loudness.TryGetValue(name, out own) && (own.bytes <= 0 || !File.Exists(path) || new FileInfo(path).Length == own.bytes);
            if (!known && _loudnessSaid.Add(name))
                Debug.LogWarning("[WizardsVRC] Audio: " + name + (_loudness != null && _loudness.ContainsKey(name) ? " has changed since its loudness was measured" : " hasn't had its loudness measured") +
                                 ", so it's taken for an ordinary loud recording. Run  python3 Tools/measure_loudness.py  (it needs ffmpeg) and rebuild, and it plays as loud as the rest.");
            return Mathf.Clamp01(Mathf.Pow(10f, (lufs - (known ? _loudness[name].lufs : UnmeasuredLufs)) / 20f));
        }

        // ================================================================== plain sounds
        /// <summary>
        /// Takes VRChat's Spatial Audio Source (and the spatializer) off every sound, on or off, near or far. Returns how many had it.
        /// </summary>
        public static int PlainSound(Scene scene)
        {
            int count = 0;
            foreach (var root in scene.GetRootGameObjects())
            {
                foreach (var part in root.GetComponentsInChildren<VRC.SDKBase.VRC_SpatialAudioSource>(true))
                {
                    UnityEngine.Object.DestroyImmediate(part);
                    count++;
                }
                foreach (var src in root.GetComponentsInChildren<AudioSource>(true))
                {
                    if (!src.spatialize) continue;
                    src.spatialize = false;
                    EditorUtility.SetDirty(src);
                }
            }
            return count;
        }

        /// <summary>Is this the world the builder made? (By its file or, for a copy of it, by its music.)</summary>
        public static bool IsMainWorld(Scene scene)
        {
            if (scene.path == ScenePath) return true;
            foreach (var root in scene.GetRootGameObjects())
                if (root.name == "Systems" && root.transform.Find("MusicDirector") != null) return true;
            return false;
        }

        /// <summary>
        /// The flat (2D) sounds that hang on nothing but an empty object: the areas' ambience, the interface, the voices.
        /// They can be moved, so they stay with the player (MusicDirector.flatSounds).
        /// </summary>
        private static Transform[] FlatSounds(Scene scene, Transform but)
        {
            var found = new List<Transform>();
            foreach (var root in scene.GetRootGameObjects())
                foreach (var src in root.GetComponentsInChildren<AudioSource>(true))
                {
                    Transform t = src.transform;
                    if (src.spatialBlend > 0f || t.childCount > 0 || t.IsChildOf(but) || t is RectTransform) continue;
                    if (t.GetComponent<Renderer>() != null || t.GetComponent<Collider>() != null) continue;
                    found.Add(t);
                }
            return found.ToArray();
        }

        [MenuItem("WizardsVRC/Fix Sound (take off VRC Spatial Audio)")]
        private static void FixSoundMenu()
        {
            Scene scene = SceneManager.GetActiveScene();
            int n = PlainSound(scene);
            if (n > 0) EditorSceneManager.MarkSceneDirty(scene);
            Debug.Log("[WizardsVRC] Sound: " + (n > 0 ? "took VRChat's Spatial Audio Source off " + n + " sounds. Save the scene to keep it." : "every sound is plain already; nothing to fix."));
        }
    }

    /// <summary>
    /// The last word on the sound: whenever the world is packed (an upload, a Build &amp; Test), whatever the SDK's Auto Fix put on
    /// its sounds since the rebuild is taken off the packed copy. (Not on Play: there the simulator already works with it.)
    /// </summary>
    public class PlainSoundBuildStep : UnityEditor.Build.IProcessSceneWithReport
    {
        public int callbackOrder { get { return -100; } }

        public void OnProcessScene(Scene scene, UnityEditor.Build.Reporting.BuildReport report)
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode || !WizardsVRCSceneBuilder.IsMainWorld(scene)) return;
            int n = WizardsVRCSceneBuilder.PlainSound(scene);
            Debug.Log("[WizardsVRC] Sound: packed plain" + (n > 0 ? "; VRChat's Spatial Audio Source came off " + n + " sounds that Auto Fix had put it on." : "."));
        }
    }
}
