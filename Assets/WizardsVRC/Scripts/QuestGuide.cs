using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// Leads the local player to the tracked quest's objective (or, with no quest in hand, to whoever has the next one): an
    /// arrow floating in front of them with the name and how far it is, little lights running ahead along the ground, and a
    /// beam of light on the place itself. It goes the way you'd walk it, round the houses and up the stairs (WayFinder). If
    /// the goal is in another area (another street, a tower, the keep) it leads to the door on the way there. Hidden during
    /// cutscenes and battles.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class QuestGuide : UdonSharpBehaviour
    {
        public PlayerState playerState;
        public QuestManager questManager;
        public CutscenePlayer cutscenePlayer;
        [Tooltip("Every encounter's client; the guide hides while the player is in any fight.")]
        public BattleClient[] battleClients;

        public Transform arrow;
        public Transform labelRoot;
        public Text label;
        public Transform beacon;

        [Header("The way there")]
        [Tooltip("Knows how to walk from one place in a zone to another. Without it the arrow points straight at the goal.")]
        public WayFinder ways;
        [Tooltip("Little lights that run ahead of you along the way.")]
        public Transform[] lights;
        [Tooltip("How far apart they are (m), how fast they run (m/s), and how high over the ground.")]
        public float lightGap = 1.7f;
        public float lightSpeed = 1.5f;
        public float lightHeight = 0.18f;

        [Header("Areas (a room, a street, a town, a tower), the smallest first: each is a place reached through a door from another")]
        public float[] areaMinY;
        public float[] areaMaxY;
        [Tooltip("Optional, per area: its ground rectangle (x, z). An open world's districts share a height band, so they're told " +
                 "apart by where they lie; leave empty (or min > max) to go by height alone.")]
        public Vector2[] areaMinXZ;
        public Vector2[] areaMaxXZ;
        [Tooltip("The door, tunnel, arch or sigil that leads into the area (it stands in the area's parent).")]
        public Transform[] areaEntrances;
        [Tooltip("The way out of the area, back to its parent (none: you're brought out when you're done there).")]
        public Transform[] areaExits;
        [Tooltip("Optional, per area: where the beam of light stands when the way in or out is hidden inside a tunnel (before its mouth). " +
                 "None: on the door itself.")]
        public Transform[] areaEntranceBeams;
        public Transform[] areaExitBeams;
        public string[] areaEntranceNames;
        public string[] areaExitNames;
        [Tooltip("Area each area's entrance stands in (-1 = the castle). A later world's streets are entered from its town, " +
                 "and the town from the portal room, so the arrow leads you there step by step.")]
        public int[] areaParents;

        [Header("Legacy single interior (used only when no areas are set)")]
        [Tooltip("Anything above this height is inside the keep interior.")]
        public float interiorMinY = 100f;
        public Transform interiorExit;
        public string interiorExitName = "Door to the Courtyard";
        public Transform keepEntrance;
        public string keepEntranceName = "Headmaster's Tower door";

        public bool guideEnabled = true;
        public float arriveDistance = 3f;
        public float arrowDistance = 0.8f;
        public float arrowDrop = 0.45f;
        public float followSpeed = 10f;

        public void ToggleGuide() { guideEnabled = !guideEnabled; }
        public bool IsGuideEnabled() { return guideEnabled; }

        // (For the book's map.)
        /// <summary>Is the arrow leading anywhere just now? Goal() says where: the objective, or the door on the way to it.</summary>
        public bool HasGoal() { return _hasGoal; }
        public Vector3 Goal() { return _goal; }
        /// <summary>Where the beam of light stands: on the goal, or before the mouth of the tunnel it's in.</summary>
        public Vector3 Beam() { return _beam; }
        /// <summary>...and does it know the way there on foot (ways.route)?</summary>
        public bool IsLed() { return _hasGoal && _led; }
        /// <summary>The door into the place this is in, or null out in the open (the castle).</summary>
        public Transform DoorTo(Vector3 p)
        {
            int area = areaMinY != null ? AreaOf(p) : -1;
            return area >= 0 && Has(areaEntrances, area) ? areaEntrances[area] : null;
        }

        private void Start()
        {
            Show(arrow, false);
            Show(labelRoot, false);
            Show(beacon, false);
        }

        // How finely the way ahead is laid out for the lights, and how much of it.
        private const float PACE = 0.8f;
        private const int PACES = 20;
        // What the lights lie on: everything solid but players, pick-ups, UI and walk-through layers.
        private const int Ground = ~((1 << 2) | (1 << 5) | (1 << 9) | (1 << 10) | (1 << 12) | (1 << 13) | (1 << 17) | (1 << 18));

        private float _nextFind;
        private bool _hasGoal;
        private bool _led;
        // The way to a new goal is still being worked out: nothing's shown till it's known (it soon is), nor for longer than this.
        private const float PATIENCE = 2f;
        private bool _finding;
        private bool _near;
        private float _goalSince;
        private Vector3 _wayTo;
        private Vector3 _toward;
        private float _far;
        private string _hint = "";
        private string _shownHint = "";
        private Vector3[] _path = new Vector3[PACES + 1];
        private int _paces;
        private float _pathLeft;
        private bool _lit;
        private Vector3 _goal;
        private Vector3 _beam;
        private string _goalName = "";
        private int _shownMetres = -1;
        private string _shownName = "";

        private void Update()
        {
            VRCPlayerApi local = Networking.LocalPlayer;
            if (!Utilities.IsValid(local)) return;
            // Where to point is worked out a few times a second (finding the nearest quest object and the way between
            // areas walks a lot of data); the arrow itself follows your head every frame.
            if (Time.time >= _nextFind)
            {
                _nextFind = Time.time + 0.25f;
                _hasGoal = FindGoal(local);
                if (_hasGoal)
                {
                    FindWay(local.GetPosition());
                    _near = IsThere(local.GetPosition());
                }
            }
            if (!_hasGoal)
            {
                _led = false;
                _wayTo = new Vector3(0f, -99999f, 0f);          // (whatever comes next is new)
                Show(arrow, false);
                Show(labelRoot, false);
                Show(beacon, false);
                PlaceLights(false);
                return;
            }
            Vector3 feet = local.GetPosition();
            Vector3 goal = _goal;
            if (beacon != null)
            {
                Show(beacon, true);
                beacon.position = _beam;
            }

            bool near = _near && Vector3.Distance(feet, goal) < arriveDistance + 2.5f;
            bool shown = !near && !_finding;
            Show(arrow, shown);
            Show(labelRoot, shown);
            PlaceLights(_led && shown);
            if (!shown) return;

            VRCPlayerApi.TrackingData head = local.GetTrackingData(VRCPlayerApi.TrackingDataType.Head);
            Vector3 forward = head.rotation * Vector3.forward;
            forward.y = 0f;
            if (forward.sqrMagnitude < 0.001f) forward = Vector3.forward;
            forward.Normalize();
            // Where to walk next; up a stair the arrow tips up with it.
            Vector3 toGoal = _toward - feet;
            float slope = toGoal.y;
            toGoal.y = 0f;
            if (toGoal.sqrMagnitude < 0.01f) toGoal = forward;
            else toGoal.y = _led ? Mathf.Clamp(slope, -0.7f * toGoal.magnitude, 0.7f * toGoal.magnitude) : 0f;

            float t = Mathf.Clamp01(Time.deltaTime * followSpeed);
            Vector3 pos = head.position + forward * arrowDistance + Vector3.down * arrowDrop;
            arrow.position = Vector3.Lerp(arrow.position, pos, t);
            arrow.rotation = Quaternion.Slerp(arrow.rotation, Quaternion.LookRotation(toGoal.normalized, Vector3.up), t);
            if (labelRoot != null)
            {
                labelRoot.position = arrow.position + Vector3.up * 0.12f;
                labelRoot.rotation = Quaternion.LookRotation(forward, Vector3.up);
            }
            // The words only change when the metres do.
            int metres = Mathf.RoundToInt(_led ? _far : Vector3.Distance(feet, goal));
            if (label != null && (metres != _shownMetres || _goalName != _shownName || _hint != _shownHint))
            {
                _shownMetres = metres;
                _shownName = _goalName;
                _shownHint = _hint;
                label.text = _goalName + "\n" + metres.ToString() + " m" + _hint;
            }
        }

        // ------------------------------------------------------------------ the way there

        /// <summary>
        /// Are you there? Within a few steps of it, that is, and not with a wall between (or a floor); a bell over your head will
        /// do too, if there's nothing left to walk but straight up to it.
        /// </summary>
        private bool IsThere(Vector3 feet)
        {
            Vector3 d = _goal - feet;
            float far = d.magnitude;
            bool last = !_led || ways.IsLast();
            if (far >= arriveDistance) return last && _led && Mathf.Abs(d.y) < 3.6f && new Vector2(d.x, d.z).magnitude < arriveDistance;
            if (last || far < 1.3f) return true;
            RaycastHit hit;
            Vector3 eye = feet + Vector3.up * 1.5f;
            Vector3 look = _goal + Vector3.up * 1.2f - eye;
            float seen = look.magnitude;
            return !Physics.Raycast(eye, look, out hit, seen, Ground, QueryTriggerInteraction.Ignore) || hit.distance > seen - 1.3f;
        }

        /// <summary>Which way to walk to get to the goal, how far it is that way, and whether it goes up or down from here.</summary>
        private void FindWay(Vector3 feet)
        {
            if ((_goal - _wayTo).sqrMagnitude > 1f)
            {
                _wayTo = _goal;
                _goalSince = Time.time;
            }
            _led = ways != null && ways.Lead(feet, _goal);
            _finding = !_led && ways != null && ways.IsBusy() && Time.time < _goalSince + PATIENCE;
            if (_led)
            {
                _toward = ways.aim;
                _far = ways.left;
                LayPath(feet);
                return;
            }
            _toward = _goal;
            float over = _goal.y - feet.y;
            _hint = over > 3f ? ", above you" : over < -3f ? ", below you" : "";
        }

        /// <summary>The next stretch of the way, a pace at a time, laid on the ground: _path[0] is where you stand.</summary>
        private void LayPath(Vector3 feet)
        {
            _pathLeft = _far;
            _path[0] = feet;
            _paces = 0;
            Vector3 at = feet;
            int next = 0;
            RaycastHit hit;
            float y = feet.y;
            while (_paces < PACES && next < ways.routeCount)
            {
                // On along the route by one pace (round a corner if there's one).
                float go = PACE;
                while (next < ways.routeCount)
                {
                    float d = Vector3.Distance(at, ways.route[next]);
                    if (d > go) { at = Vector3.MoveTowards(at, ways.route[next], go); go = 0f; break; }
                    go -= d;
                    at = ways.route[next];
                    next++;
                }
                if (go > 0.3f) break;
                Vector3 q = at;
                q.y = Mathf.Max(y, at.y) + 1.1f;
                if (Physics.Raycast(q, Vector3.down, out hit, 3.2f, Ground, QueryTriggerInteraction.Ignore)) q.y = hit.point.y;
                else q.y = at.y;
                y = q.y;
                _paces++;
                _path[_paces] = q;
            }
            float rise = _path[_paces].y - feet.y;
            _hint = rise > 1.4f ? ", up" : rise < -1.4f ? ", down" : "";
        }

        /// <summary>The lights run along the way ahead, small as they set out and small again as they go. They keep their place on the ground as you walk.</summary>
        private void PlaceLights(bool on)
        {
            if (lights == null || lights.Length == 0 || (!on && !_lit)) return;
            _lit = on;
            float end = _paces * PACE;
            // (Counted from the goal, so your own walking doesn't move them.)
            float first = Mathf.Repeat(_pathLeft + Time.time * lightSpeed, lightGap);
            for (int i = 0; i < lights.Length; i++)
            {
                Transform t = lights[i];
                if (t == null) continue;
                float ahead = first + i * lightGap;
                bool here = on && ahead < end - 0.1f;
                if (t.gameObject.activeSelf != here) t.gameObject.SetActive(here);
                if (!here) continue;
                int k = Mathf.Min(_paces - 1, Mathf.FloorToInt(ahead / PACE));
                t.position = Vector3.Lerp(_path[k], _path[k + 1], ahead / PACE - k) + Vector3.up * (lightHeight + 0.05f * Mathf.Sin((ahead + i) * 2.4f));
                float size = Mathf.Clamp01((ahead - 0.9f) / 1.2f) * Mathf.Clamp01((end - ahead) / 2.5f);
                t.localScale = Vector3.one * Mathf.Max(0.01f, size);
                // (Flat as they are, they turn their faces to you.)
                Vector3 face = t.position - _path[0];
                face.y = 0f;
                if (face.sqrMagnitude > 0.01f) t.rotation = Quaternion.LookRotation(face);
            }
        }

        /// <summary>The point the arrow leads to right now (the target, or the door on the way to its area). False = none.</summary>
        private bool FindGoal(VRCPlayerApi local)
        {
            Transform target = FindTarget();
            if (target == null) return false;
            Vector3 goal = target.position;
            Transform beam = null;
            string goalName = questManager.GuideTargetName();
            Vector3 feet = local.GetPosition();
            if (areaMinY != null && areaMinY.Length > 0)
            {
                // Different areas: leave yours through its exit, or (from the castle) head for the goal area's door.
                int pa = AreaOf(feet);
                int ga = AreaOf(goal);
                if (pa != ga)
                {
                    // The goal's area, or the one on the way to it, whose entrance is in your area: head for that door.
                    // Otherwise leave yours (its exit leads back toward the castle).
                    int step = ga;
                    int guard = 0;
                    while (step >= 0 && ParentOf(step) != pa && guard < 8) { step = ParentOf(step); guard++; }
                    if (step >= 0 && ParentOf(step) == pa && Has(areaEntrances, step))
                    {
                        goal = areaEntrances[step].position;
                        goalName = NameAt(areaEntranceNames, step);
                        if (Has(areaEntranceBeams, step)) beam = areaEntranceBeams[step];
                    }
                    else if (pa >= 0 && Has(areaExits, pa))
                    {
                        goal = areaExits[pa].position;
                        goalName = NameAt(areaExitNames, pa);
                        if (Has(areaExitBeams, pa)) beam = areaExitBeams[pa];
                    }
                    else return false;          // (nowhere to go from here: you'll be brought out)
                }
            }
            else
            {
                bool playerInside = feet.y > interiorMinY;
                bool goalInside = goal.y > interiorMinY;
                if (playerInside && !goalInside && interiorExit != null) { goal = interiorExit.position; goalName = interiorExitName; }
                else if (!playerInside && goalInside && keepEntrance != null) { goal = keepEntrance.position; goalName = keepEntranceName; }
            }

            _goal = goal;
            _beam = beam != null ? beam.position : goal;
            _goalName = goalName;
            return true;
        }

        private Transform FindTarget()
        {
            if (!guideEnabled || questManager == null || playerState == null || !playerState.HasCharacter()) return null;
            if (cutscenePlayer != null && cutscenePlayer.IsPlaying()) return null;
            // In a fight (asking each of the world's rings would be hundreds of calls).
            if (playerState.inCombat) return null;
            return questManager.GuideTarget();
        }

        private int ParentOf(int area)
        {
            return areaParents != null && area >= 0 && area < areaParents.Length ? areaParents[area] : -1;
        }

        /// <summary>Index of the area containing a position (its height band, and its ground rectangle if it has one), or -1 for the castle.</summary>
        private int AreaOf(Vector3 p)
        {
            for (int i = 0; i < areaMinY.Length; i++)
            {
                if (areaMaxY == null || i >= areaMaxY.Length || p.y < areaMinY[i] || p.y >= areaMaxY[i]) continue;
                if (areaMinXZ != null && areaMaxXZ != null && i < areaMinXZ.Length && i < areaMaxXZ.Length && areaMinXZ[i].x <= areaMaxXZ[i].x &&
                    (p.x < areaMinXZ[i].x || p.x > areaMaxXZ[i].x || p.z < areaMinXZ[i].y || p.z > areaMaxXZ[i].y)) continue;
                return i;
            }
            return -1;
        }

        private bool Has(Transform[] arr, int i) { return arr != null && i >= 0 && i < arr.Length && arr[i] != null; }

        private string NameAt(string[] arr, int i) { return arr != null && i >= 0 && i < arr.Length ? arr[i] : ""; }

        private void Show(Transform t, bool on)
        {
            if (t != null && t.gameObject.activeSelf != on) t.gameObject.SetActive(on);
        }
    }
}
