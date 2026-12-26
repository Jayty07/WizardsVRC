using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The VRChat SDK warns about every audio source without a VRC Spatial Audio Source. Its own Auto Fix adds one that
    /// stays switched ON as a component, with its "Enable Spatialization" box OFF for 2D sources (music, interface sounds,
    /// ambience) so they keep playing flat, everywhere. This does the same after each rebuild (and from the menu):
    ///   - 2D sources: component on, Enable Spatialization off, Spatial Blend stays 0.
    ///   - 3D sources: component on, spatialized, using the AudioSource's own falloff and distances, and without the 10 dB
    ///     VRChat puts on top of every 3D sound of a world unless it's told not to (it's why fires, fountains and spells
    ///     used to be louder in VRChat than in the editor, and drowned the music).
    /// It also repairs components an older version of this fix added switched off with spatialization still on, which
    /// pulled the hub music and ambience into 3D at their source objects (so they went quiet away from them).
    ///
    /// And how loud everything is (VolumeFor): the music comes first, and the rest is set against it.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        // ================================================================== how loud everything is
        // Recordings differ: one track is 15 dB louder than another. How loud each is by itself is measured
        // (Audio/Loudness.txt, written by Tools/measure_loudness.py), and its volume follows from how loud it ought to be:
        // the music the same everywhere, the ambience 10 dB under it (about half as loud), a fire or a fountain a little
        // under it even right beside you. In LUFS, what broadcasters go by. (These are the numbers to change the mix with.)
        private const string LoudnessPath = "Assets/WizardsVRC/Audio/Loudness.txt";
        /// <summary>The music at full music volume; and in a duel, where more goes on over it.</summary>
        private const float MusicLufs = -27f, CombatMusicLufs = -26f;
        /// <summary>An area's bed of ambience; and a spot sound (a fire, falling water) right beside it, set at the volume 0.5.</summary>
        private const float BedLufs = -37f, SpotLufs = -35f;
        /// <summary>The loudest moment of what somebody sets off: a bell, a knock, a lift's chime (HubSpeaker).</summary>
        private const float ThingLufs = -22f;
        /// <summary>The volume of a duel's own sounds (hits, spells, what the monsters say): the fight's music is heard through them.</summary>
        private const float DuelVolume = 0.6f;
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

        // ================================================================== VRC Spatial Audio Sources
        /// <summary>
        /// What VRChat adds to a 3D sound, in dB. Its own default for worlds is 10. (A tenth, not nothing: a gain of exactly 0 has
        /// been reported to leave some sources silent.)
        /// </summary>
        private const float SpatialGain = 0.1f, SdkGain = 10f;

        private static Type _spatialAudioType, _spatialAudioBase;

        /// <summary>VRChat's world VRCSpatialAudioSource component type (looked up by name, so a different SDK layout still works).</summary>
        private static Type SpatialAudioType()
        {
            if (_spatialAudioType != null) return _spatialAudioType;
            foreach (var asm in AppDomain.CurrentDomain.GetAssemblies())
            {
                Type[] types;
                try { types = asm.GetTypes(); }
                catch (ReflectionTypeLoadException e) { types = e.Types; }
                foreach (var t in types)
                {
                    if (t == null || !typeof(Component).IsAssignableFrom(t)) continue;
                    if (t.Name == "VRC_SpatialAudioSource") _spatialAudioBase = t;
                    if (t.Name != "VRCSpatialAudioSource" || t.IsAbstract) continue;
                    // Prefer the worlds one over the avatars one if both are loaded.
                    bool avatars = t.Namespace != null && t.Namespace.Contains("Avatars");
                    if (_spatialAudioType == null || !avatars) _spatialAudioType = t;
                }
            }
            return _spatialAudioType;
        }

        /// <summary>The component the SDK checks for (the shared base class when it can be found).</summary>
        private static Type SpatialAudioCheckType()
        {
            SpatialAudioType();
            if (_spatialAudioBase != null && _spatialAudioType != null && _spatialAudioBase.IsAssignableFrom(_spatialAudioType)) return _spatialAudioBase;
            return _spatialAudioType;
        }

        private static void SetAudioMember(object target, string name, object value)
        {
            Type t = target.GetType();
            const BindingFlags F = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
            for (Type k = t; k != null; k = k.BaseType)
            {
                FieldInfo f = k.GetField(name, F | BindingFlags.DeclaredOnly);
                if (f != null) { f.SetValue(target, value); return; }
                PropertyInfo p = k.GetProperty(name, F | BindingFlags.DeclaredOnly);
                if (p != null && p.CanWrite) { p.SetValue(target, value, null); return; }
            }
        }

        private static object GetAudioMember(object target, string name)
        {
            const BindingFlags F = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
            for (Type k = target.GetType(); k != null; k = k.BaseType)
            {
                FieldInfo f = k.GetField(name, F | BindingFlags.DeclaredOnly);
                if (f != null) return f.GetValue(target);
                PropertyInfo p = k.GetProperty(name, F | BindingFlags.DeclaredOnly);
                if (p != null && p.CanRead) return p.GetValue(target, null);
            }
            return null;
        }

        private static bool IsFlatAudio(AudioSource src)
        {
            AnimationCurve curve = src.GetCustomCurve(AudioSourceCurveType.SpatialBlend);
            return Mathf.Abs(src.spatialBlend) < float.Epsilon && (curve == null || curve.keys.Length <= 1);
        }

        /// <summary>Gives every audio source a correctly set VRC Spatial Audio Source. Returns how many were added or repaired.</summary>
        private static int FixFlatAudio(Scene scene)
        {
            Type add = SpatialAudioType();
            Type check = SpatialAudioCheckType();
            if (add == null)
            {
                Debug.LogWarning("[WizardsVRC] Couldn't find VRChat's VRCSpatialAudioSource component; audio sources were left as they are.");
                return 0;
            }
            int count = 0;
            foreach (var root in scene.GetRootGameObjects())
                foreach (var src in root.GetComponentsInChildren<AudioSource>(true))
                {
                    var c = src.GetComponent(check) as Behaviour;
                    bool flat = IsFlatAudio(src);
                    if (c == null) c = src.gameObject.AddComponent(add) as Behaviour;
                    else if (c.enabled && (flat ? Equals(GetAudioMember(c, "EnableSpatialization"), false) : !Equals(GetAudioMember(c, "Gain"), SdkGain))) continue;   // already set up
                    if (c == null) continue;
                    c.enabled = true;
                    if (flat)
                    {
                        SetAudioMember(c, "EnableSpatialization", false);
                        src.spatialize = false;
                        src.spatialBlend = 0f;
                    }
                    else
                    {
                        SetAudioMember(c, "EnableSpatialization", true);
                        SetAudioMember(c, "UseAudioSourceVolumeCurve", true);
                        SetAudioMember(c, "Gain", SpatialGain);
                        SetAudioMember(c, "Near", src.minDistance);
                        SetAudioMember(c, "Far", src.maxDistance);
                    }
                    EditorUtility.SetDirty(c);
                    EditorUtility.SetDirty(src);
                    count++;
                }
            return count;
        }

        [MenuItem("WizardsVRC/Fix Audio Sources (VRC Spatial Audio)")]
        private static void FixFlatAudioMenu()
        {
            Scene scene = SceneManager.GetActiveScene();
            int n = FixFlatAudio(scene);
            if (n > 0) EditorSceneManager.MarkSceneDirty(scene);
            Debug.Log("[WizardsVRC] Set up a VRC Spatial Audio Source on " + n + " audio sources (2D ones with spatialization off).");
        }
    }
}
