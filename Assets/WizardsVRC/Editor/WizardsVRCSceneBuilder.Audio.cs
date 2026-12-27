using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UdonSharpEditor;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Every sound in the world plays by its own AudioSource's settings: what you hear in the editor is what you hear in VRChat.
    ///
    /// The SDK wants a "VRC Spatial Audio Source" beside each of them, and offers to Auto Fix the ones without; but the one it puts
    /// on is VRChat's own idea of the sound (10 dB louder, gone 40 m away). So the builder puts one on every sound itself, set to
    /// leave it alone (DressSounds): not spatialized, the AudioSource's own falloff, next to no gain (not none: sounds with a gain
    /// of exactly 0 have been known to fall silent). That's how VRChat's page on it says to have flat music, and it leaves the
    /// SDK's panel nothing to complain of. Whenever the world is packed or played, any that aren't so (a sound added by hand, one
    /// that Auto Fix got to first) are put right in the packed copy (SoundBuildStep).
    ///
    /// The flat sounds follow your head all the same (MusicDirector), so that none of them is ever far from you, and
    /// the book's Settings have a Sound check that says what the music is doing.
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

        // ================================================================== VRChat's part on every sound
        /// <summary>
        /// Every sound with VRChat's Spatial Audio Source on it, set to keep its hands off. Returns how many had none, or one set some
        /// other way. (The Sound check's own two sounds are left without, to hear the difference: SoundCheck.)
        /// </summary>
        public static int DressSounds(Scene scene)
        {
            int count = 0;
            foreach (var root in scene.GetRootGameObjects())
                foreach (var src in root.GetComponentsInChildren<AudioSource>(true))
                {
                    if (src.name.StartsWith(BareSound)) continue;
                    var part = src.GetComponent<VRC.SDKBase.VRC_SpatialAudioSource>();
                    float far = src.spatialBlend > 0f ? src.maxDistance : 10000f;
                    if (part != null && part.enabled && !part.EnableSpatialization && part.UseAudioSourceVolumeCurve && part.Gain < 0.2f && part.Gain > 0f && Mathf.Approximately(part.Far, far) && !src.spatialize) continue;
                    if (part == null) part = src.gameObject.AddComponent<VRC.SDK3.Components.VRCSpatialAudioSource>();
                    part.enabled = true;
                    part.EnableSpatialization = false;
                    part.UseAudioSourceVolumeCurve = true;
                    part.Gain = 0.1f;
                    part.Near = 0f;
                    part.Far = far;
                    part.VolumetricRadius = 0f;
                    src.spatialize = false;
                    EditorUtility.SetDirty(part);
                    EditorUtility.SetDirty(src);
                    count++;
                }
            return count;
        }

        /// <summary>What the names of sounds without VRChat's part on them start with.</summary>
        private const string BareSound = "BareSound";

        /// <summary>
        /// The book's Sound check: four chimes, each a little higher: flat and in front of you, with VRChat's part on and (two of them)
        /// without. (Those two are switched off until they're wanted, so the SDK's panel never sees them.)
        /// </summary>
        private static SoundCheck BuildSoundCheck(Transform systems, MusicDirector music, AudioClip chime)
        {
            var go = Child(systems, "SoundCheck", Vector3.zero).gameObject;
            var check = UdonSharpUndo.AddComponent<SoundCheck>(go);
            check.music = music;
            check.chimes = new AudioSource[4];
            for (int i = 0; i < 4; i++)
            {
                var s = Child(go.transform, (i % 2 == 1 ? BareSound : "Chime") + i, Vector3.zero).gameObject.AddComponent<AudioSource>();
                s.clip = chime;
                s.playOnAwake = false;
                s.volume = 0.6f;
                s.pitch = new[] { 1f, 1.26f, 1.5f, 2f }[i];
                s.spatialBlend = i < 2 ? 0f : 1f;
                s.rolloffMode = AudioRolloffMode.Linear;
                s.minDistance = 3f;
                s.maxDistance = 20f;
                s.dopplerLevel = 0f;
                s.priority = 0;
                if (i % 2 == 1) s.gameObject.SetActive(false);
                check.chimes[i] = s;
            }
            return check;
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

        [MenuItem("WizardsVRC/Fix Sound (set up VRC Spatial Audio)")]
        private static void FixSoundMenu()
        {
            Scene scene = SceneManager.GetActiveScene();
            int n = DressSounds(scene);
            if (n > 0) EditorSceneManager.MarkSceneDirty(scene);
            Debug.Log("[WizardsVRC] Sound: " + (n > 0 ? "set VRChat's Spatial Audio Source up on " + n + " sounds. Save the scene to keep it." : "every sound is set up already; nothing to fix."));
        }
    }

    /// <summary>The last word on the sound: whenever the world is packed (an upload, a Build &amp; Test) or played, every sound in the copy is set up right.</summary>
    public class SoundBuildStep : UnityEditor.Build.IProcessSceneWithReport
    {
        public int callbackOrder { get { return -100; } }

        public void OnProcessScene(Scene scene, UnityEditor.Build.Reporting.BuildReport report)
        {
            if (!WizardsVRCSceneBuilder.IsMainWorld(scene)) return;
            int n = WizardsVRCSceneBuilder.DressSounds(scene);
            if (n > 0) Debug.Log("[WizardsVRC] Sound: " + n + " sounds weren't set up for VRChat (added by hand, or by the SDK's Auto Fix); they are now.");
        }
    }
}
