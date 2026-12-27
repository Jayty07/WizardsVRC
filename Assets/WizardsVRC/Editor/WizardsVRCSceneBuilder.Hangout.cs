using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor.Events;
using UnityEditor;
using UnityEngine.Events;
using UnityEngine.UI;
using UnityEngine;
using VRC.SDK3.Components;
using VRC.SDK3.Video.Components;
using VRC.SDKBase;
using VRC.Udon;
using WizardsVRC.EditorTools.WorldData;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// The working parts every place to hang out has, wherever a hub's builder puts it (WizardsVRCSceneBuilder.HubFittings.cs,
    /// HubThings.cs): chairs you can sit in, mugs everyone sees moved and the bell that brings them back, a mirror's switch, a
    /// synced video player with its screen and its controls (TavernJukebox), and shafts of light.
    /// Angles in the helpers below: 0 = east, 90 = north.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private static Vector3 TDir(float deg) { float a = deg * Mathf.Deg2Rad; return new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)); }
        private static Vector3 TPolar(Vector3 c, float r, float deg, float y) { Vector3 d = TDir(deg); return new Vector3(c.x + d.x * r, c.y + y, c.z + d.z * r); }
        /// <summary>Rotation whose +Z points outwards at that angle (a wall piece's thickness runs along the radius).</summary>
        private static Quaternion TFacing(float deg) { return Quaternion.LookRotation(TDir(deg)); }
        private static float AngleGap(float a, float b) { return Mathf.Abs(Mathf.DeltaAngle(a, b)); }


        /// <summary>A brass snail of a bell to click (Models/Room/DeskBell) on a counter's top.</summary>
        private static GameObject ServiceBell(Transform parent, Vector3 at, float yaw)
        {
            var bell = Loose(Model(parent, "Room/DeskBell", at, yaw), "Bell");
            var col = bell.AddComponent<SphereCollider>();
            col.radius = 0.28f;
            col.center = new Vector3(0, 0.18f, 0);
            return bell;
        }

        /// <summary>A pewter mug of something foamy: a pickup everyone sees moved (VRCObjectSync), put back by the bar bell.</summary>
        private static GameObject MakeMug(Transform parent, Vector3 pos)
        {
            var go = new GameObject("Pickup_Mug");
            go.transform.SetParent(parent, false);
            go.transform.localPosition = pos;
            Model(go.transform, "Room/Mug", Vector3.zero, pos.x * 90f).isStatic = false;
            var col = go.AddComponent<BoxCollider>();
            col.center = new Vector3(0, 0.1f, 0);
            col.size = new Vector3(0.2f, 0.21f, 0.2f);
            var rb = go.AddComponent<Rigidbody>();
            rb.mass = 0.4f;
            rb.interpolation = RigidbodyInterpolation.Interpolate;
            rb.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic;
            var pickup = go.AddComponent<VRCPickup>();
            pickup.InteractionText = "Mug";
            pickup.AutoHold = VRC.SDKBase.VRC_Pickup.AutoHoldMode.Yes;
            pickup.orientation = VRC.SDKBase.VRC_Pickup.PickupOrientation.Any;
            go.AddComponent<VRCObjectSync>();
            return go;
        }

        private static void SetInteractText(UdonSharpBehaviour b, string text)
        {
            UdonBehaviour backing = UdonSharpEditorUtility.GetBackingUdonBehaviour(b);
            if (backing != null) backing.interactText = text;
        }

        private static bool Near(List<Vector3> pts, Vector3 p, float dist)
        {
            if (pts == null) return false;
            foreach (var v in pts)
            {
                float dx = v.x - p.x, dz = v.z - p.z;
                if (dx * dx + dz * dz < dist * dist) return true;
            }
            return false;
        }

        /// <summary>
        /// A VRChat video player with its speaker (fills the room, faded in by TavernJukebox): onto 'screen' (material
        /// override) or into 'rt' (every screen showing that texture). Not autoplaying; it loops.
        /// </summary>
        private static VRCUnityVideoPlayer TavernVideoPlayer(Transform parent, string name, Vector3 pos, Renderer screen, RenderTexture rt, out AudioSource speaker)
        {
            var go = Child(parent, name, pos).gameObject;
            speaker = go.AddComponent<AudioSource>();
            speaker.playOnAwake = false;
            speaker.loop = false;
            speaker.volume = 0f;
            speaker.spatialBlend = 0f;
            speaker.dopplerLevel = 0f;
            speaker.priority = 64;
            var video = go.AddComponent<VRCUnityVideoPlayer>();
            var so = new SerializedObject(video);
            SetIfFound(so, "autoPlay", p => p.boolValue = false);
            SetIfFound(so, "loop", p => p.boolValue = true);
            if (rt != null)
            {
                SetIfFound(so, "renderMode", p => p.intValue = 0);   // into a render texture
                SetIfFound(so, "targetTexture", p => p.objectReferenceValue = rt);
            }
            else
            {
                SetIfFound(so, "renderMode", p => p.intValue = 1);   // material override on a renderer
                SetIfFound(so, "targetMaterialRenderer", p => p.objectReferenceValue = screen);
                SetIfFound(so, "targetMaterialProperty", p => p.stringValue = "_MainTex");
            }
            SetIfFound(so, "maximumResolution", p => p.intValue = 720);
            SetIfFound(so, "videoURL.url", p => p.stringValue = "");
            var audioProp = so.FindProperty("targetAudioSources");
            if (audioProp != null)
            {
                audioProp.arraySize = 1;
                audioProp.GetArrayElementAtIndex(0).objectReferenceValue = speaker;
            }
            so.ApplyModifiedPropertiesWithoutUndo();
            return video;
        }

        /// <summary>
        /// The controls: a link field and Play, Pause, Default song (where there is one) or Stop, Mute and volume, on a
        /// panel at 'pos' (+Z of 'rot' = the way you look at it). 'compact' is the small desk panel in a room.
        /// </summary>
        private static void TavernVideoControls(Transform t, TavernJukebox jukebox, Vector3 pos, Quaternion rot, bool compact, string title, string hint)
        {
            UdonBehaviour target = UdonSharpEditorUtility.GetBackingUdonBehaviour(jukebox);
            Vector3 deskPos = pos;
            Quaternion deskRot = rot;
            float scale = compact ? 0.0006f : 0.0012f;
            if (!compact)
            {
                // A lectern a frog holds up: its desk leans back 35 degrees, and the panel lies on it.
                Model(t, "Room/ControlDesk", pos, rot, Vector3.one);
                SolidBox(t, "JukeboxLectern", pos + new Vector3(0, 0.6f, 0), new Vector3(0.7f, 1.2f, 0.6f), rot);
                deskRot = rot * Quaternion.Euler(35f, 0f, 0f);
                deskPos = pos + rot * new Vector3(0, 1.3f, 0.05f) + deskRot * new Vector3(0, 0, -0.02f);
            }
            var canvasGo = new GameObject(compact ? "RoomVideoControls" : "JukeboxControls", typeof(RectTransform));
            canvasGo.transform.SetParent(t, false);
            MakeWorldCanvas(canvasGo, new Vector2(900, 540), deskPos, scale);
            canvasGo.transform.localRotation = deskRot;
            var cr = (RectTransform)canvasGo.transform;
            Panel(cr, "Background", Vector2.zero, new Vector2(900, 540), new Color(0.13f, 0.08f, 0.06f, 0.96f));
            Label(cr, "Title", new Vector2(0, 225), new Vector2(860, 60), title, 38, TextAnchor.MiddleCenter).color = new Color(1f, 0.82f, 0.45f);
            jukebox.statusLabel = Label(cr, "Status", new Vector2(0, 168), new Vector2(860, 50), "Nothing playing", 24, TextAnchor.MiddleCenter);
            jukebox.urlField = UrlField(cr, "Link", new Vector2(-95, 92), new Vector2(650, 72), target);
            Button(cr, "PlayLink", new Vector2(335, 92), new Vector2(170, 72), "Play", new Color(0.25f, 0.45f, 0.2f), target, nameof(TavernJukebox.OnUrlEntered));
            bool song = jukebox.defaultUrl != null && !string.IsNullOrEmpty(jukebox.defaultUrl.Get());
            if (!song) Button(cr, "Stop", new Vector2(-285, 0), new Vector2(270, 76), "Stop", JukeboxButton, target, nameof(TavernJukebox.StopForEveryone));
            else Button(cr, "Default", new Vector2(-285, 0), new Vector2(270, 76), "Default song", JukeboxButton, target, nameof(TavernJukebox.PlayDefault));
            var pause = Button(cr, "Pause", new Vector2(0, 0), new Vector2(270, 76), "Pause", JukeboxButton, target, nameof(TavernJukebox.TogglePause));
            jukebox.pauseLabel = pause.GetComponentInChildren<Text>();
            var mute = Button(cr, "Mute", new Vector2(285, 0), new Vector2(270, 76), "Mute (you)", JukeboxButton, target, nameof(TavernJukebox.ToggleMute));
            jukebox.muteLabel = mute.GetComponentInChildren<Text>();
            Button(cr, "VolDown", new Vector2(-285, -95), new Vector2(270, 76), "Volume -", JukeboxButton, target, nameof(TavernJukebox.VolumeDown));
            jukebox.volumeLabel = Label(cr, "Volume", new Vector2(0, -95), new Vector2(290, 76), "Your volume: 45%", 24, TextAnchor.MiddleCenter);
            Button(cr, "VolUp", new Vector2(285, -95), new Vector2(270, 76), "Volume +", JukeboxButton, target, nameof(TavernJukebox.VolumeUp));
            Label(cr, "Hint", new Vector2(0, -205), new Vector2(860, 90), hint, 18, TextAnchor.MiddleCenter).color = new Color(0.85f, 0.75f, 0.6f);
        }

        /// <summary>The floating gem you click to switch a mirror on or off.</summary>
        private static GameObject MirrorGem(Transform parent, Vector3 at)
        {
            var gem = FxAt(parent, "MirrorToggle", "Mote", at, Vector3.one * 0.5f, PMat("MirrorGem", new Color(0.6f, 0.9f, 1f), 1f, new Color(0.3f, 0.55f, 0.7f)), Quaternion.identity);
            gem.AddComponent<SphereCollider>().radius = 0.5f;
            return gem;
        }

        /// <summary>
        /// An upholstered chair (or a bench without a back, or a couch when wide) you can sit in: a VRCStation facing 'facing'
        /// and a Seat behaviour.
        /// </summary>
        private static void MakeChair(Transform parent, string name, Vector3 floorPos, Vector3 facing, Color cushion,
            List<UdonSharpBehaviour> behaviours, float width, bool back)
        {
            facing.y = 0f;
            if (facing.sqrMagnitude < 0.001f) facing = Vector3.forward;
            var go = Child(parent, name, floorPos);
            go.localRotation = Quaternion.LookRotation(facing.normalized);
            const float seatH = 0.48f;
            string kind = !back ? "GardenBench" : width < 0.75f ? "SideChair" : width < 1.1f ? "ArmChair" : "Couch";
            float made = !back ? 1.3f : width < 0.75f ? 0.65f : width < 1.1f ? 0.85f : 1.5f;
            Model(go, "Room/" + kind, Vector3.zero, Quaternion.identity, new Vector3(width / made, 1f, 1f), "Paint", cushion);
            var box = go.gameObject.AddComponent<BoxCollider>();
            box.center = new Vector3(0, back ? 0.5f : 0.25f, -0.04f);
            box.size = new Vector3(width + 0.2f, back ? 1.0f : 0.5f, 0.66f);
            var enter = Child(go, "SitHere", new Vector3(0, seatH, 0.04f));
            var exit = Child(go, "StandHere", new Vector3(0, 0.05f, 0.8f));
            var station = go.gameObject.AddComponent<VRC.SDK3.Components.VRCStation>();
            station.PlayerMobility = VRC.SDKBase.VRCStation.Mobility.Immobilize;
            station.seated = true;
            station.disableStationExit = false;
            station.canUseStationFromStation = true;
            station.stationEnterPlayerLocation = enter;
            station.stationExitPlayerLocation = exit;
            var seat = UdonSharpUndo.AddComponent<Seat>(go.gameObject);
            SetInteractText(seat, "Sit");
            behaviours.Add(seat);
        }

        // ================================================================== light

        private static Mesh _shaftMesh;

        /// <summary>An additive material for sunbeams and the crystal's beam (LightShaft.png: soft sides, fading down its length).</summary>
        private static Material ShaftMat(string name, Color tint)
        {
            string texPath = TexturesDir + "/LightShaft.png";
            var importer = AssetImporter.GetAtPath(texPath) as TextureImporter;
            if (importer != null && (importer.wrapMode != TextureWrapMode.Clamp || importer.filterMode != FilterMode.Bilinear || !importer.alphaIsTransparency))
            {
                importer.textureType = TextureImporterType.Default;
                importer.wrapMode = TextureWrapMode.Clamp;
                importer.filterMode = FilterMode.Bilinear;
                importer.alphaIsTransparency = true;
                importer.mipmapEnabled = true;
                importer.SaveAndReimport();
            }
            var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(texPath);
            if (tex == null) Debug.LogWarning("[WizardsVRC] Missing " + texPath + " (run Tools/make_light_shaft.py).");
            string path = MaterialsDir + "/" + name + ".mat";
            Shader sh = Shader.Find("Legacy Shaders/Particles/Additive");
            if (sh == null) sh = Shader.Find("Unlit/Transparent");
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(sh);
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.shader = sh;
            mat.mainTexture = tex;
            if (mat.HasProperty("_TintColor")) mat.SetColor("_TintColor", tint);
            else mat.color = tint;
            EditorUtility.SetDirty(mat);
            return mat;
        }

        /// <summary>
        /// A shaft of light from 'from' to 'to', 'width' across: three soft additive planes crossing along its length (so it
        /// reads from any side), brightest where it starts. Positions in parent's space.
        /// </summary>
        private static GameObject LightShaft(Transform parent, string name, Vector3 from, Vector3 to, float width, Material mat)
        {
            if (_shaftMesh == null)
            {
                var v = new List<Vector3>();
                var uv = new List<Vector2>();
                var tri = new List<int>();
                for (int k = 0; k < 3; k++)
                {
                    float a = k * 60f * Mathf.Deg2Rad;
                    Vector3 side = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * 0.5f;
                    int i = v.Count;
                    v.Add(-side); v.Add(side); v.Add(side + Vector3.down); v.Add(-side + Vector3.down);
                    uv.Add(new Vector2(0f, 1f)); uv.Add(new Vector2(1f, 1f)); uv.Add(new Vector2(1f, 0f)); uv.Add(new Vector2(0f, 0f));
                    tri.AddRange(new[] { i, i + 1, i + 2, i, i + 2, i + 3 });
                }
                _shaftMesh = new Mesh { name = "LightShaft" };
                _shaftMesh.SetVertices(v);
                _shaftMesh.SetUVs(0, uv);
                _shaftMesh.SetTriangles(tri, 0);
                _shaftMesh.RecalculateNormals();
                _shaftMesh.RecalculateBounds();
            }
            Vector3 d = to - from;
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.localPosition = from;
            go.transform.localRotation = Quaternion.FromToRotation(Vector3.down, d.normalized);
            go.transform.localScale = new Vector3(width, d.magnitude, width);
            go.AddComponent<MeshFilter>().sharedMesh = _shaftMesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = false;
            return go;
        }

        // ================================================================== the jukebox

        /// <summary>The tavern's default song (a plain watch link: VRChat can't follow YouTube's radio playlists, so it loops).</summary>
        private const string TavernDefaultSong = "https://www.youtube.com/watch?v=3CJ8G-IWS00";

        private static readonly Color JukeboxButton = new Color(0.36f, 0.2f, 0.12f);

        private static void SetIfFound(SerializedObject so, string path, System.Action<SerializedProperty> set)
        {
            var p = so.FindProperty(path);
            if (p != null) set(p);
            else Debug.LogWarning("[WizardsVRC] The tavern's video player has no '" + path + "' field in this SDK; check it by hand.");
        }

        /// <summary>A VRChat link field (VRCUrlInputField). Enter sends OnUrlEntered.</summary>
        private static VRCUrlInputField UrlField(RectTransform parent, string name, Vector2 pos, Vector2 size, UdonBehaviour target)
        {
            RectTransform rt = Rect(parent, name, pos, size);
            var bg = rt.gameObject.AddComponent<Image>();
            bg.color = new Color(0.95f, 0.9f, 0.8f);
            var field = rt.gameObject.AddComponent<VRCUrlInputField>();
            field.targetGraphic = bg;

            Text placeholder = Label(rt, "Placeholder", Vector2.zero, size - new Vector2(30, 10), "Paste a YouTube link...", 24, TextAnchor.MiddleLeft);
            placeholder.color = new Color(0.45f, 0.38f, 0.32f);
            placeholder.fontStyle = FontStyle.Italic;
            Text text = Label(rt, "Text", Vector2.zero, size - new Vector2(30, 10), "", 24, TextAnchor.MiddleLeft);
            text.color = new Color(0.15f, 0.1f, 0.08f);
            text.horizontalOverflow = HorizontalWrapMode.Overflow;
            text.supportRichText = false;
            field.textComponent = text;
            field.placeholder = placeholder;
            field.lineType = VRCUrlInputField.LineType.SingleLine;
            UnityEventTools.AddStringPersistentListener(field.onEndEdit, new UnityAction<string>(target.SendCustomEvent), nameof(TavernJukebox.OnUrlEntered));
            return field;
        }

        private static Material JukeboxScreenMat()
        {
            string path = MaterialsDir + "/TavernScreen.mat";
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            var shader = Shader.Find("Unlit/Texture");
            if (mat == null)
            {
                mat = new Material(shader);
                AssetDatabase.CreateAsset(mat, path);
            }
            mat.shader = shader;
            // Black until a video plays (an untextured Unlit/Texture would show white).
            string texPath = MaterialsDir + "/TavernScreenBlank.asset";
            var blank = AssetDatabase.LoadAssetAtPath<Texture2D>(texPath);
            if (blank == null)
            {
                blank = new Texture2D(4, 4, TextureFormat.RGB24, false);
                var px = new Color[16];
                for (int i = 0; i < px.Length; i++) px[i] = new Color(0.03f, 0.02f, 0.02f);
                blank.SetPixels(px);
                blank.Apply();
                AssetDatabase.CreateAsset(blank, texPath);
            }
            mat.mainTexture = blank;
            EditorUtility.SetDirty(mat);
            return mat;
        }
    }
}
