using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDK3.Components;
using VRC.SDKBase;
using VRC.Udon;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// What a hub's builder hangs on the marks its paper left (WizardsVRCSceneBuilder.HubPaper.cs): seats, mugs, mirrors,
    /// screens, light switches, doors that shut, signs, boards, toys, fires, weather. Each takes a mark and makes the thing
    /// work; what it looks like is mostly in the hub's own models already. The hubs share these and little else.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private const string HubSoundDir = "Assets/WizardsVRC/Audio/Hub";

        private static AudioClip HubSound(string name)
        {
            var c = AssetDatabase.LoadAssetAtPath<AudioClip>(HubSoundDir + "/" + name + ".wav");
            if (c == null) Debug.LogWarning("[WizardsVRC] Missing sound " + HubSoundDir + "/" + name + ".wav (Tools/make_hub_sounds.py makes them).");
            return c;
        }

        /// <summary>A sound that comes from a thing, played by its script: clear, but not over everybody's heads (0.6 is ordinary; a clip that's loud by itself is turned down by as much).</summary>
        private static AudioSource HubSpeaker(GameObject go, AudioClip clip, float volume = 0.6f, float far = 18f)
        {
            var a = go.AddComponent<AudioSource>();
            a.clip = clip;
            a.playOnAwake = false;
            a.spatialBlend = 1f;
            a.volume = clip == null ? volume : Mathf.Clamp01(VolumeFor(AssetDatabase.GetAssetPath(clip), ThingLufs) * volume / 0.6f);
            a.minDistance = 1.2f;
            a.maxDistance = far;
            a.rolloffMode = AudioRolloffMode.Linear;
            a.dopplerLevel = 0f;
            return a;
        }

        /// <summary>A place to click: nothing to see, nothing to bump into.</summary>
        private static GameObject ClickBox(Transform parent, string name, Vector3 at, Quaternion rot, Vector3 size)
        {
            var go = Child(parent, name, at).gameObject;
            go.transform.localRotation = rot;
            var b = go.AddComponent<BoxCollider>();
            b.size = size;
            b.isTrigger = true;
            return go;
        }

        private static Transform _hubWorks;

        /// <summary>
        /// A place for a script that everyone shares (who has a room, whose turn it is, where the lift is). The hub itself is
        /// switched off for whoever's out in the streets, and a switched-off object neither hears nor sends anything over the
        /// network, so these stand apart from it and are never off; what they move, light and write on is in the hub.
        /// </summary>
        private static GameObject HubWork(Transform root, string name)
        {
            string works = "HubWorks_" + root.name;
            if (_hubWorks == null || _hubWorks.name != works)
            {
                _hubWorks = new GameObject(works).transform;
                _hubWorks.position = root.position;
            }
            return Child(_hubWorks, name, Vector3.zero).gameObject;
        }

        private static T HubScript<T>(GameObject go, List<UdonSharpBehaviour> behaviours, string hint = null) where T : UdonSharpBehaviour
        {
            var s = UdonSharpUndo.AddComponent<T>(go);
            if (hint != null) SetInteractText(s, hint);
            behaviours.Add(s);
            return s;
        }

        /// <summary>A click on this object sends an event to a script.</summary>
        private static EventRelay HubClick(GameObject go, UdonSharpBehaviour target, string ev, string hint, List<UdonSharpBehaviour> behaviours)
        {
            var r = HubScript<EventRelay>(go, behaviours, hint);
            r.target = target;
            r.eventName = ev;
            return r;
        }

        // ------------------------------------------------------------------ seats, mugs

        /// <summary>Somewhere to sit on a piece of furniture that's already there (nothing, if it's to look for room to get in and out and there's none).</summary>
        private static Seat HubSeat(Transform parent, string name, Vector3 floor, Quaternion turn, float height, List<UdonSharpBehaviour> behaviours, bool lookForRoom = true)
        {
            var go = ClickBox(parent, name, floor, turn, new Vector3(0.58f, 0.5f, 0.58f));
            var box = go.GetComponent<BoxCollider>();
            box.center = new Vector3(0f, height + 0.14f, 0f);
            Transform enter = Child(go.transform, "SitHere", new Vector3(0f, height, 0f)), exit = Child(go.transform, "StandHere", new Vector3(0f, 0.08f, 0.95f));
            if (lookForRoom)
            {
                bool room = false;
                ReachOut(box);
                // Stand up where there's a floor and nothing in the way: in front, or to a side, or behind.
                foreach (Vector3 to in new[] { new Vector3(0f, 0f, 0.8f), new Vector3(0f, 0f, 0.95f), new Vector3(0.95f, 0f, 0f), new Vector3(-0.95f, 0f, 0f), new Vector3(0f, 0f, -0.95f), new Vector3(0.7f, 0f, 0.8f), new Vector3(-0.7f, 0f, 0.8f), new Vector3(0f, 0f, 1.5f), new Vector3(1.5f, 0f, 0f), new Vector3(-1.5f, 0f, 0f), new Vector3(0f, 0f, -1.5f) })
                {
                    Vector3 p = go.transform.TransformPoint(to + Vector3.up * 0.1f);
                    RaycastHit hit;
                    if (Physics.CheckCapsule(p + Vector3.up * 0.4f, p + Vector3.up * 1.6f, 0.2f, ~0, QueryTriggerInteraction.Ignore)) continue;
                    if (!Physics.Raycast(p + Vector3.up * 0.4f, Vector3.down, out hit, 1.2f, ~0, QueryTriggerInteraction.Ignore)) continue;
                    if (!CanLeave(hit.point)) continue;
                    exit.position = hit.point + Vector3.up * 0.05f;
                    room = true;
                    break;
                }
                if (!room) { Object.DestroyImmediate(go); return null; }          // (boxed in by the rest of the furniture: another one, then)
            }
            HubStation(go, enter, exit, true);
            var seat = UdonSharpUndo.AddComponent<Seat>(go);
            SetInteractText(seat, "Sit");
            behaviours.Add(seat);
            return seat;
        }

        /// <summary>
        /// Whether whoever stands up here can walk off: it isn't a nook between a table, a wall and the backs of the other chairs, with no way out but over them.
        /// (By paces of 0.4 m, no step higher than a stair: there's a way out once ninety of them have been found.)
        /// </summary>
        private static bool CanLeave(Vector3 from)
        {
            const float pace = 0.4f;
            var seen = new HashSet<long>();
            var next = new Queue<Vector3>();
            next.Enqueue(from);
            int found = 0;
            while (next.Count > 0)
            {
                Vector3 p = next.Dequeue();
                if (++found >= 90) return true;
                foreach (Vector3 way in new[] { Vector3.forward, Vector3.back, Vector3.left, Vector3.right })
                {
                    Vector3 q = p + way * pace;
                    RaycastHit hit;
                    if (!Physics.Raycast(q + Vector3.up * 0.5f, Vector3.down, out hit, 0.95f, ~0, QueryTriggerInteraction.Ignore) || hit.point.y - p.y > 0.36f) continue;
                    long key = (Mathf.RoundToInt((q.x - from.x) / pace) + 512L) * 1048576L + (Mathf.RoundToInt((q.z - from.z) / pace) + 512L) * 1024L + Mathf.RoundToInt((hit.point.y - from.y) / 0.5f) + 512L;
                    if (!seen.Add(key) || Physics.CheckCapsule(hit.point + Vector3.up * 0.6f, hit.point + Vector3.up * 1.5f, 0.2f, ~0, QueryTriggerInteraction.Ignore)) continue;
                    next.Enqueue(hit.point);
                }
            }
            return false;
        }

        /// <summary>
        /// You can't point through something solid, and a chair is: so what you point at to sit goes a little outside the chair's own body, in
        /// front of it (a long way, if it's a bunk), behind, to the sides and over its back.
        /// </summary>
        private static void ReachOut(BoxCollider box)
        {
            Transform t = box.transform;
            Vector3 lo = box.center - box.size * 0.5f, hi = box.center + box.size * 0.5f, c = box.center;
            foreach (Vector3 way in new[] { Vector3.forward, Vector3.back, Vector3.left, Vector3.right, Vector3.up })
            {
                bool up = way == Vector3.up;
                float half = Mathf.Abs(Vector3.Dot(box.size, way)) * 0.5f, most = up ? 0.9f : way == Vector3.forward ? 1f : 0.36f, far = 0f;
                Vector3 across = up ? Vector3.right * 0.2f : Vector3.Cross(Vector3.up, way) * 0.2f, along = up ? Vector3.forward * 0.2f : Vector3.up * 0.14f;
                for (int i = -1; i <= 1; i++)
                    for (int j = -1; j <= 1; j++)
                    {
                        float d = ShutIn(t.TransformPoint(c + across * i + along * j + way * (half - 0.01f)), t.TransformDirection(way));
                        if (d <= most) far = Mathf.Max(far, d);
                    }
                if (far <= 0f) continue;
                Vector3 end = c + way * (half + far + 0.03f);
                lo = Vector3.Min(lo, end);
                hi = Vector3.Max(hi, end);
            }
            box.center = (lo + hi) * 0.5f;
            box.size = hi - lo;
        }

        /// <summary>
        /// And whatever else there is to click in a hub: where it's shut up inside the body of the thing it's part of (a chime in its frame, a
        /// pen in its stand), it's made to stick out of that, the shortest way.
        /// </summary>
        private static int PokeOut(Transform root)
        {
            Physics.SyncTransforms();
            Vector3[] ways = { Vector3.forward, Vector3.back, Vector3.right, Vector3.left, Vector3.up };
            int n = 0;
            foreach (var script in root.GetComponentsInChildren<UdonSharpBehaviour>(true))
            {
                var box = script.GetComponent<BoxCollider>();
                if (box == null || script is Seat || script.GetType().GetMethod("Interact").DeclaringType == typeof(UdonSharpBehaviour)) continue;
                Transform t = box.transform;
                Vector3 size = Vector3.Scale(box.size, t.lossyScale), c = t.TransformPoint(box.center);
                var need = new float[5];
                int best = 0;
                for (int w = 0; w < 5; w++)
                {
                    Vector3 way = t.rotation * ways[w];
                    float half = Mathf.Abs(Vector3.Dot(size, ways[w])) * 0.5f;
                    Vector3 u = ways[w].y != 0f ? Vector3.right : Vector3.up, v = Vector3.Cross(ways[w], u);
                    for (int i = -1; i <= 1; i++)
                        for (int j = -1; j <= 1; j++)
                        {
                            Vector3 off = t.rotation * (Vector3.Scale(u, size) * (0.3f * i) + Vector3.Scale(v, size) * (0.3f * j));
                            need[w] = Mathf.Max(need[w], ShutIn(c + off + way * (half - 0.012f), way));
                        }
                    RaycastHit near;
                    if (need[w] <= 0f && Physics.Raycast(c + way * (half - 0.012f), way, out near, 0.3f, ~0, QueryTriggerInteraction.Ignore)) need[w] = 1.5f;       // (nobody points at it from inside a wall)
                    if (need[w] < need[best]) best = w;
                }
                if (need[best] <= 0f) continue;
                Vector3 lo = box.center - box.size * 0.5f, hi = box.center + box.size * 0.5f;
                for (int w = 0; w < 5; w++)
                {
                    if (w != best && (w == 4 || best == 4 || w / 2 != best / 2 || need[w] > need[best] + 0.12f)) continue;
                    Vector3 more = ways[w] * ((need[w] + 0.03f) / Mathf.Max(0.01f, Mathf.Abs(Vector3.Dot(t.lossyScale, ways[w]))));
                    lo = Vector3.Min(lo, lo + more);
                    hi = Vector3.Max(hi, hi + more);
                }
                box.center = (lo + hi) * 0.5f;
                box.size = hi - lo;
                n++;
            }
            return n;
        }

        /// <summary>How far it is, this way, till you're out of the solid thing that a place is inside of (0: it's inside nothing).</summary>
        private static float ShutIn(Vector3 p, Vector3 way)
        {
            const float far = 3f;
            RaycastHit hit;
            float skin = -1f, at = far;
            for (int k = 0; k < 8 && at > 0.004f; k++)          // (the last way into something solid before you get there, coming from outside)
            {
                if (!Physics.Raycast(p + way * at, -way, out hit, at, ~0, QueryTriggerInteraction.Ignore)) break;
                skin = at - hit.distance;
                at = skin - 0.003f;
            }
            if (skin < 0f) return 0f;
            return Physics.Raycast(p, way, out hit, skin, ~0, QueryTriggerInteraction.Ignore) ? 0f : skin;           // (something faces you before that: you're outside)
        }

        private static VRC.SDK3.Components.VRCStation HubStation(GameObject go, Transform enter, Transform exit, bool seated)
        {
            var station = go.AddComponent<VRC.SDK3.Components.VRCStation>();
            station.PlayerMobility = VRC.SDKBase.VRCStation.Mobility.Immobilize;
            station.seated = seated;
            station.disableStationExit = false;
            station.canUseStationFromStation = true;
            station.stationEnterPlayerLocation = enter;
            station.stationExitPlayerLocation = exit;
            return station;
        }

        /// <summary>
        /// Seats on the paper's 'seat' marks: as many as 'share' gives each kind of place (by the start of its name; the rest get
        /// 'others' each), spread out as far as they'll go. Every seat is a station of its own for VRChat to keep track of, so a
        /// castle with two thousand cushions can't have one on each.
        /// </summary>
        private static int HubSeats(Transform root, HubPaper paper, Dictionary<string, int> share, int others, List<UdonSharpBehaviour> behaviours)
        {
            Physics.SyncTransforms();
            var groups = new SortedDictionary<string, List<HubMark>>(System.StringComparer.Ordinal);
            foreach (var m in paper.Marks("seat"))
            {
                List<HubMark> l;
                if (!groups.TryGetValue(m.group, out l)) groups[m.group] = l = new List<HubMark>();
                l.Add(m);
            }
            Transform holder = Child(root, "Seats", Vector3.zero);
            int made = 0;
            foreach (var kv in groups)
            {
                int most = others, fits = 0;
                foreach (var s in share) if (kv.Key.StartsWith(s.Key) && s.Key.Length > fits) { most = s.Value; fits = s.Key.Length; }          // ("RoomLodge" goes by its own share, not by "Room"'s)
                // One by one, always the seat furthest from the ones already taken.
                var left = kv.Value;
                var gap = new List<float>();
                foreach (var m in left) gap.Add(1e9f);
                Transform place = Child(holder, kv.Key, Vector3.zero);
                for (int n = 0; n < most; n++)
                {
                    int best = -1;
                    for (int i = 0; i < left.Count; i++) if (gap[i] > 0.3f && (best < 0 || gap[i] > gap[best])) best = i;
                    if (best < 0) break;
                    HubMark at = left[best];
                    if (HubSeat(place, "Seat" + n, at.pos, Quaternion.Euler(0f, at.turn.y, 0f), at.Num("h", 0.5f), behaviours) == null) { gap[best] = 0f; n--; continue; }
                    made++;
                    for (int i = 0; i < left.Count; i++) gap[i] = Mathf.Min(gap[i], (left[i].pos - at.pos).sqrMagnitude);
                }
            }
            return made;
        }

        // ------------------------------------------------------------------ mirrors, screens, lights

        private static Material HubMirrorMat()
        {
            var shader = Shader.Find("FX/MirrorReflection");
            if (shader == null) { Debug.LogWarning("[WizardsVRC] Shader FX/MirrorReflection not found (VRChat SDK); the mirrors have no material."); return null; }
            string path = MaterialsDir + "/TavernMirror.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (m == null) { m = new Material(shader); AssetDatabase.CreateAsset(m, path); }
            return m;
        }

        /// <summary>
        /// A mirror's glass (off until someone wants it) in a frame that's already there: two kinds, only people or everything,
        /// and a gem beside it that goes from one to the next and off again. at is its middle; turn's +Z goes into the wall.
        /// </summary>
        private static MirrorCycle HubMirror(Transform parent, string name, Vector3 at, Quaternion turn, float wide, float high, Vector3 gem, List<UdonSharpBehaviour> behaviours, float reach = 16f)
        {
            Transform t = Child(parent, name, at);
            t.localRotation = turn;
            var glass = new GameObject[2];
            for (int i = 0; i < 2; i++)
            {
                var g = PictureCard();
                g.name = i == 0 ? "MirrorPeople" : "MirrorAll";
                g.transform.SetParent(t, false);
                g.transform.localPosition = new Vector3(0f, 0f, -0.03f);
                g.transform.localScale = new Vector3(wide, high, 1f);
                g.GetComponent<Renderer>().sharedMaterial = HubMirrorMat();
                var mirror = g.AddComponent<VRCMirrorReflection>();
                if (i == 0)
                {
                    // People, their reflection-only selves, and what they hold.
                    var so = new SerializedObject(mirror);
                    SetIfFound(so, "m_ReflectLayers", p => p.intValue = (1 << 9) | (1 << 18) | (1 << 13) | (1 << 17));
                    so.ApplyModifiedPropertiesWithoutUndo();
                }
                g.SetActive(false);
                glass[i] = g;
            }
            var stone = MirrorGem(t, gem);
            stone.transform.localScale = Vector3.one * 0.32f;
            var cycle = HubScript<MirrorCycle>(stone, behaviours, "Mirror (just for you)");
            cycle.mirrors = glass;
            cycle.reach = reach;
            var label = WorldText(t, "MirrorLabel", gem + new Vector3(0f, 0.3f, 0f), Quaternion.identity, new Vector2(500, 90), 0.0022f, "Mirror", 54);
            label.color = new Color(0.8f, 0.95f, 1f);
            cycle.label = label;
            return cycle;
        }

        /// <summary>
        /// A shared screen on a hub's wall (paste a link, everyone sees it): at the 'video' mark, whose +Z comes out of the
        /// picture; heard within a circle, or a box when half.x is over 0. panel: where the controls go; a lectern stands on the
        /// floor there, or a panel hangs on the wall.
        /// </summary>
        private static TavernJukebox HubScreen(Transform root, HubMark video, HubMark panel, bool lectern, string title, string hint, string song, Vector3 middle, Quaternion lies, float radius, Vector2 half,
            float height, List<UdonSharpBehaviour> behaviours)
        {
            string name = video.Say("name");
            Transform t = Child(root, "Screen_" + name, Vector3.zero);
            var card = PictureCard();
            card.name = "Picture";
            card.transform.SetParent(t, false);
            card.transform.localPosition = video.pos + video.Forward * 0.02f;
            card.transform.localRotation = Quaternion.LookRotation(-video.Forward);
            card.transform.localScale = new Vector3(video.Num("w", 6f), video.Num("h", 3.4f), 1f);
            var r = card.GetComponent<Renderer>();
            r.sharedMaterial = JukeboxScreenMat();
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            AudioSource speaker;
            var player = TavernVideoPlayer(HubWork(root, "Screen_" + name).transform, name + "Player", video.pos, r, null, out speaker);
            var jb = HubScript<TavernJukebox>(player.gameObject, behaviours);
            jb.player = player;
            jb.speaker = speaker;
            jb.defaultUrl = new VRCUrl(song ?? "");
            var centre = Child(t, "Centre", middle);
            centre.localRotation = lies;
            jb.center = centre;
            jb.radius = radius;
            jb.boxHalf = half;
            jb.height = height;
            jb.loadRange = radius + 45f;
            if (lectern) TavernVideoControls(t, jb, panel.pos, panel.Rot, false, title, hint);
            else
            {
                TavernVideoControls(t, jb, panel.pos + panel.Forward * 0.04f, Quaternion.LookRotation(-panel.Forward), true, title, hint);
                Transform board = t.Find("RoomVideoControls");
                if (board != null) board.localScale = Vector3.one * 0.0014f;
            }
            return jb;
        }

        /// <summary>A light switch: a little brass moth on a plate. It dims every part of the hub's own meshes in one room.</summary>
        private static void HubSwitch(Transform root, HubMark m, string group, List<UdonSharpBehaviour> behaviours)
        {
            var lit = new List<Renderer>();
            // (A big place is merged in squares: "Falls.0.1", "Falls.1.1"...)
            Transform meshes = root.Find("HubMeshes");
            if (meshes != null)
                foreach (Transform room in meshes)
                    if (room.name == group || room.name.StartsWith(group + ".")) lit.AddRange(room.GetComponentsInChildren<MeshRenderer>(true));
            if (lit.Count == 0) { Debug.LogWarning("[WizardsVRC] The light switch for " + group + " has nothing to dim."); return; }
            Transform t = Child(root, "Switch_" + group, m.pos);
            t.localRotation = m.Rot;
            Model(t, "Starfall/Moth0", new Vector3(0f, 0f, 0.05f), Quaternion.Euler(-90f, 0f, 0f), Vector3.one * 0.42f, "Glow", new Tint(new Color(1f, 0.83f, 0.45f), 1f));
            var click = ClickBox(t, "Click", new Vector3(0f, 0f, 0.06f), Quaternion.identity, new Vector3(0.36f, 0.36f, 0.16f));
            var s = HubScript<RoomLights>(HubWork(root, "Lights_" + group), behaviours);
            HubClick(click, s, nameof(RoomLights.Use), "Lights", behaviours);
            s.lit = lit.ToArray();
            s.click = HubSpeaker(click, HubSound("Switch"), 0.5f, 8f);
        }

        // ------------------------------------------------------------------ words

        private static Text HubSign(Transform root, Vector3 at, Quaternion reads, string text, float height = 0.42f, bool dressed = true)
        {
            var t = WorldText(root, "Sign_" + text, at, reads, new Vector2(1200, 220), height / 90f, text, 64);
            t.color = new Color(1f, 0.88f, 0.5f);
            if (dressed) DressSign(t, 0f, 170f);
            return t;
        }

        /// <summary>A panel to read (and press) on a wall or a board: its middle, the way its reader looks, its size in metres; 1000 pixels a metre.</summary>
        private static RectTransform HubBoard(Transform parent, string name, Vector3 at, Quaternion reads, Vector2 metres, Color back)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            MakeWorldCanvas(go, metres * 1000f, at, 0.001f);
            go.transform.localRotation = reads;
            var rt = (RectTransform)go.transform;
            if (back.a > 0f) Panel(rt, "Background", Vector2.zero, metres * 1000f, back);
            return rt;
        }

        private static readonly Color HubInk = new Color(0.27f, 0.18f, 0.12f), HubPage = new Color(0.95f, 0.88f, 0.72f, 0.97f);

        private static Text HubWords(RectTransform on, string name, Vector2 at, Vector2 size, string text, int px, TextAnchor anchor, Color c)
        {
            var t = Label(on, name, at, size, text, px, anchor);
            t.color = c;
            return t;
        }

        // ------------------------------------------------------------------ weather, sparkles, fires

        /// <summary>Everything in the air of a hub, from its marks: motes, steam, rain, snow, petals, embers. They stop being drawn from a distance.</summary>
        private static List<GameObject> HubAir(Transform root, HubPaper paper)
        {
            Transform air = Child(root, "Air", Vector3.zero);
            var g = Child(air, "Emitters", Vector3.zero);
            foreach (var m in paper.marks)
            {
                float r = m.Num("r", 3f);
                Color c = m.Hue("colour", Color.white);
                StreetFxSpec s = null;
                Vector3 at = m.pos;
                switch (m.kind)
                {
                    case "sparks":
                        s = new StreetFxSpec { name = "Sparks", mat = ArtFxSpark(), box = new Vector3(r * 1.6f, 0.6f, r * 1.6f), rate = 5f + r * 1.6f, life0 = 2.4f, life1 = 4.6f, size = new Vector2(0.07f, 0.17f), vel = new Vector3(0f, 0.5f, 0f), jitter = new Vector3(0.18f, 0.2f, 0.18f), noise = 0.25f, spin = 60f, c0 = c, c1 = Color.Lerp(c, Color.white, 0.6f) };
                        break;
                    case "steam":
                        s = new StreetFxSpec { name = "Steam", mat = ArtFxPuff(), box = new Vector3(r * 1.5f, 0.1f, r * 1.5f), rate = r > 2f ? 5f + r : 3f, life0 = 2.2f, life1 = r > 2f ? 6f : 3.4f, size = r > 2f ? new Vector2(0.7f, 1.4f) : new Vector2(0.16f, 0.3f), vel = new Vector3(0.05f, r > 2f ? 0.35f : 0.5f, 0f), jitter = new Vector3(0.12f, 0.1f, 0.12f), grow = 2.4f, spin = 20f, alpha = r > 2f ? 0.22f : 0.38f, c0 = new Color(0.92f, 0.95f, 1f), c1 = Color.white };
                        break;
                    case "snow":
                        s = new StreetFxSpec { name = "Snow", mat = ArtFxDot(), box = new Vector3(r * 1.7f, 0.4f, r * 1.7f), rate = 26f, life0 = 5f, life1 = 7f, size = new Vector2(0.05f, 0.11f), vel = new Vector3(0.1f, -0.85f, 0f), jitter = new Vector3(0.2f, 0.2f, 0.2f), noise = 0.3f, c0 = Color.white, c1 = new Color(0.8f, 0.92f, 1f) };
                        at += Vector3.up * 1.2f;
                        break;
                    case "rain":
                        s = new StreetFxSpec { name = "Rain", mat = ArtFxDrip(), box = new Vector3(r * 1.6f, 0.2f, r * 1.6f), rate = 34f, life0 = 0.7f, life1 = 0.9f, size = new Vector2(0.10f, 0.16f), vel = new Vector3(0f, -4.6f, 0f), jitter = new Vector3(0.05f, 0.5f, 0.05f), alpha = 0.8f, c0 = new Color(0.6f, 0.75f, 1f), c1 = new Color(0.85f, 0.92f, 1f) };
                        break;
                    case "mist":
                        s = new StreetFxSpec { name = "Mist", mat = ArtFxPuff(), box = new Vector3(r * 1.8f, 0.3f, r * 1.8f), rate = 5f, life0 = 6f, life1 = 10f, size = new Vector2(1.6f, 2.8f), vel = new Vector3(0.1f, 0.05f, 0.05f), jitter = new Vector3(0.15f, 0.04f, 0.15f), grow = 1.6f, spin = 10f, alpha = 0.2f, c0 = c, c1 = Color.Lerp(c, Color.white, 0.4f) };
                        break;
                    case "pollen":
                        s = new StreetFxSpec { name = "Pollen", mat = ArtFxDot(), box = new Vector3(r * 1.7f, 4f, r * 1.7f), rate = 10f, life0 = 5f, life1 = 9f, size = new Vector2(0.03f, 0.07f), vel = new Vector3(0.05f, -0.06f, 0.03f), jitter = new Vector3(0.12f, 0.1f, 0.12f), noise = 0.3f, c0 = c, c1 = Color.Lerp(c, Color.white, 0.5f) };
                        break;
                    case "petals":
                        s = new StreetFxSpec { name = "Petals", mat = StreetFxMat("StreetFxPetal", StreetFxDir + "/Petal.png", false), box = new Vector3(r * 1.6f, 2f, r * 1.6f), rate = r > 12f ? 12f : 4f, life0 = 9f, life1 = r > 12f ? 22f : 13f, size = new Vector2(0.14f, 0.26f), vel = new Vector3(0.25f, r > 12f ? -1.0f : -0.4f, 0.1f), jitter = new Vector3(0.35f, 0.15f, 0.35f), noise = 0.5f, spin = 80f, c0 = new Color(1f, 0.66f, 0.86f), c1 = new Color(0.82f, 0.68f, 1f) };
                        break;
                    case "fireflies":
                        s = new StreetFxSpec { name = "Fireflies", mat = ArtFxGlow(), box = new Vector3(r * 1.6f, 1.6f, r * 1.2f), rate = 4f, life0 = 4f, life1 = 8f, size = new Vector2(0.08f, 0.16f), jitter = new Vector3(0.25f, 0.12f, 0.25f), noise = 0.6f, c0 = new Color(0.9f, 1f, 0.5f), c1 = new Color(1f, 0.85f, 0.4f) };
                        break;
                    case "aurora":
                        s = new StreetFxSpec { name = "Aurora", mat = ArtFxSpark(), box = new Vector3(r * 1.7f, 12f, r * 1.7f), rate = 12f, life0 = 7f, life1 = 13f, size = new Vector2(0.18f, 0.42f), vel = new Vector3(0.2f, -0.15f, 0.1f), jitter = new Vector3(0.3f, 0.2f, 0.3f), noise = 0.4f, spin = 30f, alpha = 0.9f, c0 = new Color(0.72f, 0.86f, 1f), c1 = new Color(1f, 0.82f, 1f) };
                        break;
                }
                if (s != null) StreetFx(g, s, at);
            }
            DressFxCulling(g, 70f);
            return new List<GameObject> { g.gameObject };
        }

        /// <summary>A living fire: flames that lick, embers, its sound.</summary>
        private static AudioSource HubFire(Transform root, Vector3 at, float size)
        {
            Transform t = Child(root, "HubFire", at);
            Flames(t, Vector3.zero, size * 0.8f);
            foreach (var tr in t.GetComponentsInChildren<Transform>(true)) tr.gameObject.isStatic = false;
            var flames = new List<Transform>();
            foreach (Transform c in t) if (c.name.StartsWith("Flame")) flames.Add(c);
            StreetFx(t, new StreetFxSpec { name = "Embers", mat = ArtFxGlow(), box = new Vector3(size * 0.8f, 0.1f, size * 0.8f), rate = 7f, life0 = 1f, life1 = 2.2f, size = new Vector2(0.04f, 0.09f), vel = new Vector3(0f, 1.2f * size, 0f), jitter = new Vector3(0.2f, 0.3f, 0.2f), noise = 0.4f, c0 = new Color(1f, 0.55f, 0.15f), c1 = new Color(1f, 0.85f, 0.4f) }, new Vector3(0f, size * 0.3f, 0f));
            var fire = UdonSharpUndo.AddComponent<FireFlicker>(t.gameObject);
            fire.flames = flames.ToArray();
            fire.emberRate = 0f;
            fire.stretch = 0.22f;
            fire.speed = 6f;
            ExtraBehaviours.Add(fire);
            return AmbientPoint(t, new Vector3(0, 0.4f, 0), "Amb_Fire", 0.55f, 1.6f, 6f + size * 6f);
        }

        /// <summary>Whatever else in a hub would make a sound, as its paper says (Tools/blender/lay_sounds.py): its clocks, kettles, cauldrons, bees...</summary>
        private static void HubHeard(Transform root, HubPaper paper, List<AudioSource> sounds)
        {
            foreach (var m in paper.Marks("sound")) sounds.Add(AmbientPoint(root, m.pos, m.Say("clip"), m.Num("volume", 0.4f), m.Num("near", 1.5f), m.Num("far", 9f)));
        }
    }
}
