using UdonSharp;
using UnityEngine;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// Data-driven quests for the local player. The scene builder fills the quest tables (one entry per quest, steps
    /// flattened as quest * MAX_STEPS + step). A quest's stage lives in <see cref="CharacterData.questProgress"/>[questId]:
    /// 0 = not started, 1..stepCount = the current step (1-based), stepCount + 1 = complete. Step progress ("3 of 5")
    /// lives in <see cref="CharacterData.questCounters"/>. Both save with the character.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class QuestManager : UdonSharpBehaviour
    {
        public const int MAX_STEPS = 8;

        public const int STEP_TALK = 0;      // param = npc id
        public const int STEP_DEFEAT = 1;    // param = monster id, count = how many
        public const int STEP_COLLECT = 2;   // param = monster id that drops the quest item, count = how many
        public const int STEP_INTERACT = 3;  // param = QuestTarget id, count = how many of them
        public const int STEP_EXPLORE = 4;   // param = QuestTarget id (trigger)
        public const int STEP_BOSS = 5;      // param = monster id of the boss to defeat

        /// <summary>NPC ids: 0-6 the professors (by School), 7 the Headmaster, NPC_OWN_PROFESSOR = the player's own professor.</summary>
        public const int NPC_HEADMASTER = 7;
        public const int NPC_OWN_PROFESSOR = 100;
        /// <summary>Street NPCs start at 8 (index into streetNpcCutscenes = id - NPC_STREET_FIRST).</summary>
        public const int NPC_STREET_FIRST = 8;
        public const int NPC_TILDA = 8;
        /// <summary><see cref="NpcMarker"/> results.</summary>
        public const int MARKER_NONE = 0;
        public const int MARKER_NEW = 1;
        public const int MARKER_TALK = 2;
        /// <summary>questSpell value meaning "the player's own school's quest-tier spell".</summary>
        public const int SPELL_OWN_SCHOOL_QUEST = -1;

        public const int QUEST_PROPHECY = 0;
        public const int QUEST_TRIAL = 1;
        /// <summary>The trial (the L38 school quest; its spell is tier 9). The other school quests (L7, 12, 18, 28, 48) are world data.</summary>
        public const int TRIAL_LEVEL = 38;

        public PlayerState playerState;
        public CutscenePlayer cutscenePlayer;
        public PlayerHUD hud;
        public CardDatabase cardDatabase;
        public NewSpellPopup popup;
        [Tooltip("Tells you when a reward had no room in your backpack, and when it's handed over.")]
        public NotificationCenter notifications;
        public ItemDatabase itemDatabase;
        [Tooltip("Plays a chime as objectives count, a brighter one as a step finishes, and a fanfare when a quest is done.")]
        public UiAudio uiAudio;

        [Header("Cutscenes")]
        /// <summary>Indexed by <see cref="School"/>.</summary>
        public Cutscene[] professorCutscenes;
        public Cutscene headmasterReport;
        public Cutscene headmasterHint;
        public Cutscene headmasterIdle;
        /// <summary>One cutscene per street NPC (index = npc id - NPC_STREET_FIRST): what they say when no quest needs them.</summary>
        public Cutscene[] streetNpcCutscenes;
        /// <summary>Optional dialogue per quest, played by the giver when the quest is offered (null = their default lines).</summary>
        public Cutscene[] questOfferCutscenes;
        /// <summary>Optional dialogue per Talk step (quest * MAX_STEPS + step), played when that step is handed in.</summary>
        public Cutscene[] stepCutscenes;

        [Header("Street NPCs (index = npc id - NPC_STREET_FIRST): where they stand, their name and the place it's in")]
        public Transform[] streetNpcTargets;
        public string[] streetNpcNames;
        public string[] streetNpcPlaces;

        [Header("Names (indexed by School)")]
        public string[] schoolNames;
        public string[] professorNames;

        [Header("Quest table (indexed by quest id)")]
        public string[] questTitles;
        public string[] questDescriptions;
        public string[] questRewards;
        public int[] questXp;
        public int[] questGold;
        public int[] questItems;
        /// <summary>Spell learned on completion (0 = none, SPELL_OWN_SCHOOL_QUEST = own school's quest spell).</summary>
        public int[] questSpells;
        /// <summary>Quest that must be complete first (-1 = none).</summary>
        public int[] questPrereqs;
        public int[] questMinLevels;
        [Tooltip("School a quest is only offered to (-1 = everyone), per quest.")]
        public int[] questSchools;
        /// <summary>1 = starts by itself once available; 0 = starts when you talk to questGivers[q].</summary>
        public int[] questAutoStart;
        public int[] questGivers;
        public int[] questStepCounts;
        [Tooltip("The order quests come in (the story's, by level): when nothing's in hand, the guide leads to whoever has the first of these.")]
        public int[] questOrder;

        [Header("Extra requirements (all must be complete)")]
        [Tooltip("Index into requireIds where quest q's extra requirements start (a world finale needs every storyline).")]
        public int[] questRequireStart;
        public int[] questRequireCount;
        public int[] requireIds;

        [Header("Worlds (each a goal set out in the area, 10+ storylines leading to it, and a finale)")]
        public string[] worldNames;
        public string[] worldGoals;
        public string[] worldLevelRanges;
        /// <summary>Quest that sets out the world's goal (-1 = none).</summary>
        public int[] worldGoalQuests;
        /// <summary>The world's finale (needs every storyline); finishing it opens the next world.</summary>
        public int[] worldFinales;
        [Tooltip("Index into storylineEnds where world w's storylines start.")]
        public int[] worldStorylineStart;
        public int[] worldStorylineCount;
        /// <summary>Last quest of each storyline (flattened per world).</summary>
        public int[] storylineEnds;
        public string[] storylineNames;

        [Header("Steps (quest * MAX_STEPS + step)")]
        public int[] stepTypes;
        public int[] stepParams;
        public int[] stepCounts;
        public string[] stepTexts;
        public string[] stepTargetNames;
        public Transform[] stepTargets;

        [Header("Guide targets")]
        /// <summary>Indexed by <see cref="School"/>.</summary>
        public Transform[] professorTargets;
        public Transform headmasterTarget;
        [Tooltip("Every quest object in the world (the builder fills this): for 'use several of these' steps the guide " +
                 "points at the nearest one that hasn't been used yet.")]
        public QuestTarget[] questTargets;
        [Tooltip("Every ring a monster is fought in (which monster, and where): the guide points at the nearest one in the place you're in.")]
        public int[] monsterSpotIds;
        public Transform[] monsterSpots;

        // The conversation going on: who it's with (an npc id), and the quest it's about (-1: none in particular).
        private int _talkingNpc = -1;
        private int _talkingQuest = -1;
        private bool _ticking;
        private bool _owed;
        private int _levelSeen = -1;
        private string _trackerSeen = "";

        // ------------------------------------------------------------------ hooks

        /// <summary>Sent by CharacterSelectUI after a character is created or loaded.</summary>
        public void OnCharacterActivated()
        {
            if (!HasCharacter()) return;
            _talkingNpc = -1;
            _talkingQuest = -1;
            _offerAt = -10f;
            _nearestFor = -1;
            _levelSeen = playerState.current.level;
            // Things as this wizard left them: the lamps they lit are lit, everyone else's are dark.
            ShowThings();
            FindOwed();
            CheckAutoStarts();
            if (hud != null) hud.Refresh();
            if (_ticking) return;
            _ticking = true;
            SendCustomEventDelayedSeconds(nameof(_LookRound), 1f);
        }

        /// <summary>
        /// Once a second: a level gained any other way than in a fight (exploring, a bounty) starts the quests that waited for
        /// it, a reward your backpack had no room for is handed over once it has, and the tracker's words are kept true.
        /// </summary>
        public void _LookRound()
        {
            if (!HasCharacter()) { _ticking = false; return; }
            SendCustomEventDelayedSeconds(nameof(_LookRound), 1f);
            int level = playerState.current.level;
            if (level != _levelSeen)
            {
                _levelSeen = level;
                _offerAt = -10f;
                CheckAutoStarts();
            }
            if (_owed) GiveOwed();
            string was = _trackerSeen;
            if (GetTrackerText() != was && hud != null) hud.Refresh();
        }

        /// <summary>Sent by BattleClient when the local player wins a fight: counts defeats, boss kills and quest-item drops.</summary>
        public void OnBattleWon(BattleManager battle)
        {
            if (!HasCharacter()) return;
            CheckAutoStarts();
            if (battle == null) return;
            for (int s = BattleManager.SIDE; s < BattleManager.SLOTS; s++)
            {
                int monster = battle.MonsterAt(s);
                if (monster == 0) continue;
                for (int q = 0; q < QuestCount(); q++)
                {
                    if (!IsActive(q)) continue;
                    int i = StepIndex(q);
                    int type = stepTypes[i];
                    if (stepParams[i] != monster) continue;
                    if (type == STEP_DEFEAT || type == STEP_BOSS) Advance(q, 1);
                    else if (type == STEP_COLLECT)
                    {
                        // Quest items only drop from the monster: 60% per kill, always on the last one needed.
                        int have = playerState.current.questCounters[q];
                        if (have >= stepCounts[i] - 1 || Random.Range(0, 100) < 60) Advance(q, 1);
                    }
                }
            }
        }

        /// <summary>Is one of your quests at a step that uses this quest object?</summary>
        public bool WantsThing(int targetId)
        {
            if (!HasCharacter()) return false;
            for (int q = 0; q < QuestCount(); q++)
            {
                if (!IsActive(q)) continue;
                int i = StepIndex(q);
                if (stepTypes[i] == STEP_INTERACT && stepParams[i] == targetId) return true;
            }
            return false;
        }

        /// <summary>A QuestTarget was clicked.</summary>
        public bool OnInteract(int targetId) { return Progress(STEP_INTERACT, targetId); }

        /// <summary>The player walked into a QuestTarget trigger.</summary>
        public void OnExplore(int targetId) { Progress(STEP_EXPLORE, targetId); }

        public void TalkFire() { TalkProfessor(0); }
        public void TalkIce() { TalkProfessor(1); }
        public void TalkStorm() { TalkProfessor(2); }
        public void TalkLife() { TalkProfessor(3); }
        public void TalkDeath() { TalkProfessor(4); }
        public void TalkMyth() { TalkProfessor(5); }
        public void TalkBalance() { TalkProfessor(6); }

        public void TalkHeadmaster() { TalkNpc(NPC_HEADMASTER); }
        public void TalkTilda() { TalkNpc(NPC_TILDA); }

        private void TalkProfessor(int school) { TalkNpc(school); }

        // ------------------------------------------------------------------ conversations

        /// <summary>
        /// Talk to somebody (a professor, the Headmaster or a zone's <see cref="QuestNpc"/>). A conversation is about one thing:
        /// the step that needs them, else a quest they have to give, else nothing much (their usual lines). When it ends that
        /// one thing is settled: the step is handed in, or the quest is yours. After a step is handed in, whatever they have for
        /// you next follows straight on.
        /// </summary>
        public void TalkNpc(int npc)
        {
            if (Busy() || !HasCharacter()) return;
            _talkingNpc = npc;
            _talkingQuest = BusinessWith(npc);
            Cutscene cs = WordsFor(_talkingQuest);
            if (cs == null) cs = UsualLines(npc);
            if (cs == null) FinishTalk();
            else cutscenePlayer.Play(cs);
        }

        // (Sent by the scenes when they end or are skipped.)
        public void OnProfessorFinished() { FinishTalk(); }
        public void OnHeadmasterFinished() { FinishTalk(); }
        public void OnStreetNpcFinished() { FinishTalk(); }

        private void FinishTalk()
        {
            int npc = _talkingNpc, q = _talkingQuest;
            _talkingNpc = -1;
            _talkingQuest = -1;
            if (npc < 0 || !HasCharacter()) return;
            for (int guard = 0; guard < 8; guard++)
            {
                // A quest taken is enough for one conversation; after handing something in there may be more to say.
                if (q < 0 || !Settle(q, npc)) return;
                q = BusinessWith(npc);
                Cutscene cs = WordsFor(q);
                if (cs == null) continue;
                _talkingNpc = npc;
                _talkingQuest = q;
                cutscenePlayer.Play(cs);
                return;
            }
        }

        /// <summary>What there is to settle with this person: a quest whose step needs them (the one you're tracking first), else one they'd give you. -1: nothing.</summary>
        private int BusinessWith(int npc)
        {
            int own = (int)playerState.current.school;
            int tracked = GetTrackedQuest();
            if (NeedsTalk(tracked, npc, own)) return tracked;
            int n = QuestCount();
            for (int q = 0; q < n; q++) if (NeedsTalk(q, npc, own)) return q;
            for (int k = 0; k < n; k++)
            {
                int q = InOrder(k);
                if (Offers(q, npc, own)) return q;
            }
            return -1;
        }

        /// <summary>Is this quest at a step that wants you to talk to them?</summary>
        private bool NeedsTalk(int q, int npc, int own)
        {
            if (!IsActive(q)) return false;
            int i = StepIndex(q);
            return stepTypes[i] == STEP_TALK && NpcMatches(stepParams[i], npc, own);
        }

        /// <summary>Would they give you this quest now?</summary>
        private bool Offers(int q, int npc, int own)
        {
            return q >= 0 && questAutoStart[q] == 0 && NpcMatches(questGivers[q], npc, own) && !IsStarted(q) && Available(q);
        }

        /// <summary>Hands in the step or takes the quest the conversation was about. True if a step was handed in.</summary>
        private bool Settle(int q, int npc)
        {
            int own = (int)playerState.current.school;
            if (NeedsTalk(q, npc, own)) { Advance(q, 1); return true; }
            if (Offers(q, npc, own))
            {
                // The quest you've just taken is the one the arrow leads to.
                SetStage(q, 1);
                SetTracked(q);
                if (uiAudio != null) uiAudio.PlayQuestObjective();
            }
            return false;
        }

        /// <summary>What's said about a quest when it's handed over or its step handed in (null: nothing of its own).</summary>
        private Cutscene WordsFor(int q)
        {
            if (q < 0) return null;
            if (!IsStarted(q)) return questOfferCutscenes != null && q < questOfferCutscenes.Length ? questOfferCutscenes[q] : null;
            int i = StepIndex(q);
            return stepCutscenes != null && i < stepCutscenes.Length ? stepCutscenes[i] : null;
        }

        /// <summary>What somebody says when there's nothing written for the occasion.</summary>
        private Cutscene UsualLines(int npc)
        {
            if (npc == NPC_HEADMASTER)
            {
                if (NeedsTalk(QUEST_PROPHECY, npc, npc)) return headmasterReport;
                return IsActive(QUEST_PROPHECY) ? headmasterHint : headmasterIdle;
            }
            if (npc >= 0 && npc < NPC_HEADMASTER) return professorCutscenes != null && npc < professorCutscenes.Length ? professorCutscenes[npc] : null;
            int k = npc - NPC_STREET_FIRST;
            return streetNpcCutscenes != null && k >= 0 && k < streetNpcCutscenes.Length ? streetNpcCutscenes[k] : null;
        }

        /// <summary>MARKER_TALK if an active quest wants you to talk to this NPC, MARKER_NEW if they have a quest to give.</summary>
        public int NpcMarker(int npc)
        {
            if (!HasCharacter()) return MARKER_NONE;
            int own = (int)playerState.current.school;
            int result = MARKER_NONE;
            for (int q = 0; q < QuestCount(); q++)
            {
                if (IsActive(q))
                {
                    int i = StepIndex(q);
                    if (stepTypes[i] == STEP_TALK && NpcMatches(stepParams[i], npc, own)) return MARKER_TALK;
                }
                else if (result == MARKER_NONE && Offers(q, npc, own)) result = MARKER_NEW;
            }
            return result;
        }

        // ------------------------------------------------------------------ quest log

        public int QuestCount() { return questTitles != null ? questTitles.Length : 0; }

        // ------------------------------------------------------------------ worlds

        public int WorldCount() { return worldNames != null ? worldNames.Length : 0; }

        /// <summary>The world the player is in: the first whose finale isn't done (the last world once all are).</summary>
        public int CurrentWorld()
        {
            int n = WorldCount();
            if (n == 0 || !HasCharacter()) return -1;
            for (int w = 0; w < n; w++)
                if (worldFinales == null || w >= worldFinales.Length || worldFinales[w] < 0 || !IsComplete(worldFinales[w])) return w;
            return n - 1;
        }

        public int StorylinesTotal(int w)
        {
            return worldStorylineCount != null && w >= 0 && w < worldStorylineCount.Length ? worldStorylineCount[w] : 0;
        }

        public int StorylinesDone(int w)
        {
            int total = StorylinesTotal(w);
            if (total == 0 || worldStorylineStart == null || storylineEnds == null) return 0;
            int a = worldStorylineStart[w], done = 0;
            for (int k = 0; k < total && a + k < storylineEnds.Length; k++) if (IsComplete(storylineEnds[a + k])) done++;
            return done;
        }

        /// <summary>
        /// "Starfall Isle (Lv 1-13)\nGoal: ...\nStorylines finished 3 / 10" for the quest log, or "" without worlds.
        /// Before the goal has been set out it only names the world.
        /// </summary>
        public string WorldSummary()
        {
            int w = CurrentWorld();
            if (w < 0) return "";
            string t = NameAt(worldNames, w);
            string lv = NameAt(worldLevelRanges, w);
            if (lv.Length > 0) t += "  (" + lv + ")";
            int goalQuest = worldGoalQuests != null && w < worldGoalQuests.Length ? worldGoalQuests[w] : -1;
            if (goalQuest >= 0 && !IsComplete(goalQuest)) return t;
            t += "\nGoal: " + NameAt(worldGoals, w);
            int finale = worldFinales != null && w < worldFinales.Length ? worldFinales[w] : -1;
            if (finale >= 0 && IsComplete(finale)) return t + "\nComplete!";
            t += "\nStorylines finished " + StorylinesDone(w).ToString() + " / " + StorylinesTotal(w).ToString();
            if (finale >= 0 && Available(finale) && !IsStarted(finale)) t += "  -  the finale awaits!";
            return t;
        }

        public bool IsStarted(int questId) { return GetStage(questId) > 0; }

        public bool IsComplete(int questId)
        {
            return questId >= 0 && questId < QuestCount() && GetStage(questId) > questStepCounts[questId];
        }

        public bool IsActive(int questId) { return IsStarted(questId) && !IsComplete(questId); }

        /// <summary>Prerequisite done and level reached.</summary>
        public bool Available(int questId)
        {
            return HasCharacter() && questId >= 0 && questId < QuestCount() && playerState.current.level >= questMinLevels[questId] && ReadyBut(questId);
        }

        /// <summary>Is everything done that has to come before this quest (whatever your level)?</summary>
        private bool ReadyBut(int questId)
        {
            int pre = questPrereqs[questId];
            if (pre >= 0 && !IsComplete(pre)) return false;
            if (questRequireStart != null && questRequireCount != null && requireIds != null && questId < questRequireStart.Length && questId < questRequireCount.Length)
            {
                int a = questRequireStart[questId], n = questRequireCount[questId];
                for (int k = 0; k < n && a + k < requireIds.Length; k++)
                    if (requireIds[a + k] >= 0 && !IsComplete(requireIds[a + k])) return false;
            }
            return questSchools == null || questId >= questSchools.Length || questSchools[questId] < 0 || questSchools[questId] == (int)playerState.current.school;
        }

        public string GetTitle(int questId) { return NameAt(questTitles, questId); }
        public string GetDescription(int questId) { return NameAt(questDescriptions, questId); }
        public string GetRewardText(int questId) { return NameAt(questRewards, questId); }

        /// <summary>The current step, e.g. "Defeat Gloom Wisps (2 / 3)".</summary>
        public string GetObjectiveText(int questId)
        {
            if (IsComplete(questId)) return "Complete!";
            if (!IsActive(questId)) return "";
            int i = StepIndex(questId);
            string text = Fill(stepTexts[i]);
            if (stepCounts[i] > 1) text += " (" + playerState.current.questCounters[questId].ToString() + " / " + stepCounts[i].ToString() + ")";
            return text;
        }

        private int _nearestFor = -1;
        private Transform _nearest;
        private float _nearestAt = -10f;

        /// <summary>The nearest unused quest object with this id in the area you're in (null if none is around).</summary>
        private Transform NearestOpenTarget(int targetId)
        {
            if (questTargets == null) return null;
            if (targetId == _nearestFor && Time.time - _nearestAt < 0.4f) return _nearest;
            Transform was = targetId == _nearestFor ? _nearest : null;
            _nearestFor = targetId;
            _nearestAt = Time.time;
            _nearest = null;
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return null;
            Vector3 pos = me.GetPosition();
            float best = float.MaxValue;
            // (Only what's in the place you're in: everything elsewhere is switched off.)
            for (int k = 0; k < questTargets.Length; k++)
            {
                QuestTarget t = questTargets[k];
                if (t == null || t.targetId != targetId || t.IsUsed() || !t.gameObject.activeInHierarchy) continue;
                // (The one it already leads to keeps a lead, so the arrow doesn't change its mind halfway there.)
                float d = Vector3.Distance(t.transform.position, pos) - (t.transform == was ? 15f : 0f);
                if (d < best) { best = d; _nearest = t.transform; }
            }
            return _nearest;
        }

        private int _spotFor = -1;
        private Transform _spot;
        private float _spotAt = -10f;

        /// <summary>The nearest ring in the place you're in where this monster is fought (null if none is around).</summary>
        private Transform NearestSpot(int monster)
        {
            if (monsterSpots == null || monsterSpotIds == null) return null;
            if (monster == _spotFor && Time.time - _spotAt < 1.3f) return _spot;
            Transform was = monster == _spotFor ? _spot : null;
            _spotFor = monster;
            _spotAt = Time.time;
            _spot = null;
            VRCPlayerApi me = Networking.LocalPlayer;
            if (!Utilities.IsValid(me)) return null;
            Vector3 pos = me.GetPosition();
            float best = float.MaxValue;
            for (int k = 0; k < monsterSpotIds.Length && k < monsterSpots.Length; k++)
            {
                if (monsterSpotIds[k] != monster) continue;
                Transform t = monsterSpots[k];
                if (t == null || !t.gameObject.activeInHierarchy) continue;
                // (The one it already leads to keeps a lead, so the arrow doesn't waver halfway between two.)
                float d = Vector3.Distance(t.position, pos) - (t == was ? 15f : 0f);
                if (d < best) { best = d; _spot = t; }
            }
            return _spot;
        }

        /// <summary>Where the current step happens (used by the guide arrow); null if there is no place to go.</summary>
        public Transform GetObjectiveTarget(int questId)
        {
            if (!IsActive(questId)) return null;
            int i = StepIndex(questId);
            if (stepTypes[i] == STEP_INTERACT || stepTypes[i] == STEP_EXPLORE)
            {
                Transform open = NearestOpenTarget(stepParams[i]);
                if (open != null) return open;
            }
            if (stepTypes[i] == STEP_TALK)
            {
                Transform who = PersonAt(stepParams[i]);
                if (who != null) return who;
            }
            if (stepTypes[i] == STEP_DEFEAT || stepTypes[i] == STEP_COLLECT || stepTypes[i] == STEP_BOSS)
            {
                Transform ring = NearestSpot(stepParams[i]);
                if (ring != null) return ring;
            }
            return stepTargets != null && i < stepTargets.Length ? stepTargets[i] : null;
        }

        public string GetObjectiveTargetName(int questId)
        {
            if (!IsActive(questId)) return "";
            int i = StepIndex(questId);
            return Fill(stepTargetNames != null && i < stepTargetNames.Length ? stepTargetNames[i] : "");
        }

        /// <summary>Where somebody stands (an npc id), or null.</summary>
        private Transform PersonAt(int npc)
        {
            if (npc == NPC_OWN_PROFESSOR) npc = (int)playerState.current.school;
            if (npc == NPC_HEADMASTER) return headmasterTarget;
            if (npc >= 0 && npc < NPC_HEADMASTER) return professorTargets != null && npc < professorTargets.Length ? professorTargets[npc] : null;
            int k = npc - NPC_STREET_FIRST;
            return streetNpcTargets != null && k >= 0 && k < streetNpcTargets.Length ? streetNpcTargets[k] : null;
        }

        private string PersonName(int npc)
        {
            if (npc == NPC_OWN_PROFESSOR) npc = (int)playerState.current.school;
            if (npc == NPC_HEADMASTER) return "Headmaster Greymantle";
            if (npc >= 0 && npc < NPC_HEADMASTER) return NameAt(professorNames, npc);
            return NameAt(streetNpcNames, npc - NPC_STREET_FIRST);
        }

        // ------------------------------------------------------------------ what to do next

        private int _offer = -1;
        private float _offerAt = -10f;

        private int InOrder(int k) { return questOrder != null && questOrder.Length == QuestCount() ? questOrder[k] : k; }

        /// <summary>With no quest in hand at all, the next one somebody has for you (-1: you have one in hand, or nobody has any).</summary>
        public int NextOffer()
        {
            if (!HasCharacter()) return -1;
            if (Time.time - _offerAt < 1f) return _offer;
            _offerAt = Time.time;
            _offer = -1;
            int n = QuestCount();
            for (int q = 0; q < n; q++) if (IsActive(q)) return -1;
            for (int k = 0; k < n; k++)
            {
                int q = InOrder(k);
                if (questAutoStart[q] != 0 || questStepCounts[q] == 0 || IsStarted(q) || !Available(q) || PersonAt(questGivers[q]) == null) continue;
                _offer = q;
                return q;
            }
            return -1;
        }

        /// <summary>The level your next quest waits for (0: none does).</summary>
        private int NextLevel()
        {
            int least = 0, level = playerState.current.level;
            for (int q = 0; q < QuestCount(); q++)
            {
                if (questStepCounts[q] == 0 || questMinLevels[q] <= level || IsStarted(q) || (least > 0 && questMinLevels[q] >= least)) continue;
                if (ReadyBut(q)) least = questMinLevels[q];
            }
            return least;
        }

        /// <summary>Where the guide leads: the tracked quest's step or, with nothing in hand, whoever has the next quest. Null: nowhere.</summary>
        public Transform GuideTarget()
        {
            int q = GetTrackedQuest();
            if (q != CharacterData.NO_TRACKED_QUEST) return GetObjectiveTarget(q);
            q = NextOffer();
            return q >= 0 ? PersonAt(questGivers[q]) : null;
        }

        /// <summary>What the guide calls it.</summary>
        public string GuideTargetName()
        {
            int q = GetTrackedQuest();
            if (q != CharacterData.NO_TRACKED_QUEST) return GetObjectiveTargetName(q);
            q = NextOffer();
            return q >= 0 ? PersonName(questGivers[q]) + " (new quest)" : "";
        }

        // ------------------------------------------------------------------ tracking

        /// <summary>The tracked quest if it is still active, otherwise <see cref="CharacterData.NO_TRACKED_QUEST"/>.</summary>
        public int GetTrackedQuest()
        {
            if (!HasCharacter()) return CharacterData.NO_TRACKED_QUEST;
            int q = playerState.current.trackedQuest;
            return q >= 0 && q < QuestCount() && IsActive(q) ? q : CharacterData.NO_TRACKED_QUEST;
        }

        /// <summary>Track a quest (or pass <see cref="CharacterData.NO_TRACKED_QUEST"/> to stop tracking).</summary>
        public void SetTracked(int questId)
        {
            if (!HasCharacter()) return;
            playerState.current.trackedQuest = questId;
            playerState.MarkDirty();
            playerState.SaveNow();
            if (hud != null) hud.Refresh();
        }

        /// <summary>
        /// Text for the HUD quest tracker: the tracked quest and its step. With no quest in hand, who has the next one, or the
        /// level it waits for. Empty when you've stopped tracking the ones you have.
        /// </summary>
        public string GetTrackerText()
        {
            _trackerSeen = "";
            if (!HasCharacter()) return "";
            int q = GetTrackedQuest();
            if (q != CharacterData.NO_TRACKED_QUEST) _trackerSeen = GetTitle(q) + "\n- " + GetObjectiveText(q);
            else if (FirstActiveQuest(-1) != CharacterData.NO_TRACKED_QUEST) _trackerSeen = "";          // (put away on purpose)
            else
            {
                q = NextOffer();
                if (q >= 0)
                {
                    int k = questGivers[q] - NPC_STREET_FIRST;
                    string place = streetNpcPlaces != null && k >= 0 && k < streetNpcPlaces.Length ? streetNpcPlaces[k] : "";
                    _trackerSeen = "Somebody needs a wizard\n- Talk to " + PersonName(questGivers[q]) + (place.Length > 0 ? " (" + place + ")" : "");
                }
                else
                {
                    int level = NextLevel();
                    if (level > 0) _trackerSeen = "Until your next quest\n- Reach level " + level.ToString();
                }
            }
            return _trackerSeen;
        }

        // ------------------------------------------------------------------ abandoning

        /// <summary>True if this quest can be abandoned (it's active, and it isn't the opening prophecy or the trial).</summary>
        public bool CanAbandon(int questId)
        {
            return HasCharacter() && questId != QUEST_PROPHECY && questId != QUEST_TRIAL && IsActive(questId);
        }

        /// <summary>True if the quest starts by itself (story quests): abandoning it starts it over instead of handing it back.</summary>
        public bool RestartsWhenAbandoned(int questId)
        {
            return questId >= 0 && questId < QuestCount() && questAutoStart[questId] != 0;
        }

        /// <summary>
        /// Abandons an active quest: its progress and step counters are wiped from your save, so it counts as never
        /// started. A quest someone gives you is offered again by its giver (who checks your saved quests); a story quest
        /// that starts by itself starts over from its first step. Nothing it already rewarded is taken back (it gives its
        /// rewards only when finished), and quest objects it used come back.
        /// </summary>
        public bool Abandon(int questId)
        {
            if (!CanAbandon(questId)) return false;
            playerState.current.questCounters[questId] = 0;
            SetStage(questId, RestartsWhenAbandoned(questId) && Available(questId) ? 1 : 0);
            ShowThings();
            return true;
        }

        // ------------------------------------------------------------------ things in the world

        /// <summary>
        /// Puts every quest object as it is in this wizard's story: used (the lamp lit, the parcel gone) once the step it was for
        /// is behind them, as new while a step still wants it.
        /// </summary>
        private void ShowThings()
        {
            if (questTargets == null) return;
            int most = -1;
            for (int k = 0; k < questTargets.Length; k++) if (questTargets[k] != null) most = Mathf.Max(most, questTargets[k].targetId);
            if (most < 0) return;
            int[] how = new int[most + 1];          // 1 used, 2 wanted now
            for (int q = 0; q < QuestCount(); q++)
            {
                int stage = GetStage(q);
                if (stage == 0) continue;
                int steps = questStepCounts[q];
                for (int s = 0; s < steps && s < stage; s++)
                {
                    int i = q * MAX_STEPS + s;
                    if (stepTypes[i] != STEP_INTERACT) continue;
                    int id = stepParams[i];
                    if (id < 0 || id > most) continue;
                    if (s + 1 == stage) how[id] = 2;
                    else if (how[id] == 0) how[id] = 1;
                }
            }
            for (int k = 0; k < questTargets.Length; k++)
                if (questTargets[k] != null && !questTargets[k].isTrigger) questTargets[k].SetUsed(how[questTargets[k].targetId] == 1);
        }

        // ------------------------------------------------------------------ progression

        /// <summary>Advances every active step of this type and param; true if any did.</summary>
        private bool Progress(int type, int param)
        {
            if (!HasCharacter()) return false;
            bool any = false;
            for (int q = 0; q < QuestCount(); q++)
            {
                if (!IsActive(q)) continue;
                int i = StepIndex(q);
                if (stepTypes[i] == type && stepParams[i] == param) { Advance(q, 1); any = true; }
            }
            if (any) _nearestAt = -10f;          // (that one's used: on to the next)
            return any;
        }

        /// <summary>Adds to the current step's counter; moves to the next step (or completes the quest) when it is full.</summary>
        private void Advance(int q, int amount)
        {
            CharacterData c = playerState.current;
            int i = StepIndex(q);
            int have = c.questCounters[q] + amount;
            if (have < stepCounts[i])
            {
                c.questCounters[q] = (byte)have;
                playerState.MarkDirty();
                playerState.SaveNow();
                if (hud != null) hud.Refresh();
                if (uiAudio != null) uiAudio.PlayQuestProgress();
                return;
            }
            c.questCounters[q] = 0;
            int stage = GetStage(q) + 1;
            bool things = stepTypes[i] == STEP_INTERACT;
            if (stage > questStepCounts[q]) Complete(q, stage);
            else
            {
                SetStage(q, stage);
                if (uiAudio != null) uiAudio.PlayQuestObjective();
                things = things || stepTypes[i + 1] == STEP_INTERACT;
            }
            if (things) ShowThings();
        }

        /// <summary>
        /// Debug buttons (DebugTools): finishes quest q's current step as if its objective were done (a quest you could take
        /// but haven't started starts instead). Finishing the last step completes it with its rewards. False if nothing happened.
        /// </summary>
        public bool DebugAdvance(int q)
        {
            if (!HasCharacter() || q < 0 || q >= QuestCount()) return false;
            if (!IsStarted(q))
            {
                if (!Available(q)) return false;
                SetStage(q, 1);
                return true;
            }
            if (!IsActive(q)) return false;
            int i = StepIndex(q);
            Advance(q, Mathf.Max(1, stepCounts[i] - playerState.current.questCounters[q]));
            return true;
        }

        private void Complete(int q, int stage)
        {
            CharacterData c = playerState.current;
            bool tracked = c.trackedQuest == q;
            c.gold += questGold[q];
            // No room for the reward? It's kept for you: a finished quest's counter says it's still owed (it saves with the rest).
            bool full = questItems[q] > 0 && !c.AddItem(questItems[q], 1);
            c.questCounters[q] = (byte)(full ? 1 : 0);
            int spell = questSpells[q];
            if (spell == SPELL_OWN_SCHOOL_QUEST && cardDatabase != null) spell = cardDatabase.QuestSpell((int)c.school);
            bool learned = spell > 0 && c.Learn(spell);
            c.AddXp(questXp[q]);
            SetStage(q, stage);
            CheckAutoStarts();
            _levelSeen = c.level;
            if (tracked) SetTracked(FirstActiveQuest(q));
            if (full) { _owed = true; TellOwed(q); }
            if (uiAudio != null) uiAudio.PlayQuestComplete();
            if (learned && popup != null) popup.Show(spell);
        }

        private void CheckAutoStarts()
        {
            for (int q = 0; q < QuestCount(); q++)
            {
                if (questAutoStart[q] == 0 || IsStarted(q) || !Available(q)) continue;
                SetStage(q, 1);
                if (stepTypes[q * MAX_STEPS] == STEP_INTERACT) ShowThings();
            }
        }

        // ---- rewards there was no room for

        private void FindOwed()
        {
            _owed = false;
            for (int q = 0; q < QuestCount() && !_owed; q++) _owed = IsOwed(q);
        }

        private bool IsOwed(int q) { return questItems[q] > 0 && playerState.current.questCounters[q] > 0 && IsComplete(q); }

        private void GiveOwed()
        {
            CharacterData c = playerState.current;
            bool left = false;
            for (int q = 0; q < QuestCount(); q++)
            {
                if (!IsOwed(q)) continue;
                if (!c.AddItem(questItems[q], 1)) { left = true; continue; }
                c.questCounters[q] = 0;
                playerState.MarkDirty();
                playerState.SaveNow();
                if (notifications != null) notifications.Post(NotificationCenter.KIND_GEAR, "Your quest reward", ItemName(questItems[q]), questItems[q]);
            }
            _owed = left;
        }

        private void TellOwed(int q)
        {
            if (notifications != null) notifications.Post(NotificationCenter.KIND_GEAR, "Your backpack is full", ItemName(questItems[q]) + " is kept for you: make room and it's yours.", 0);
        }

        private string ItemName(int item) { return itemDatabase != null ? itemDatabase.GetName(item) : "Your reward"; }

        // ------------------------------------------------------------------ helpers

        private int StepIndex(int q) { return q * MAX_STEPS + Mathf.Clamp(GetStage(q) - 1, 0, MAX_STEPS - 1); }

        private bool NpcMatches(int wanted, int npcId, int ownSchool)
        {
            return wanted == npcId || (wanted == NPC_OWN_PROFESSOR && npcId == ownSchool);
        }

        /// <summary>Replaces {professor} and {school} with the player's own professor / school.</summary>
        private string Fill(string text)
        {
            if (text == null) return "";
            int s = (int)playerState.current.school;
            if (text.IndexOf("{professor}") >= 0) text = text.Replace("{professor}", NameAt(professorNames, s));
            if (text.IndexOf("{school}") >= 0) text = text.Replace("{school}", NameAt(schoolNames, s));
            return text;
        }

        private bool Busy()
        {
            return cutscenePlayer == null || cutscenePlayer.IsPlaying();
        }

        private bool HasCharacter()
        {
            return playerState != null && playerState.HasCharacter() && playerState.current != null;
        }

        public int GetStage(int questId)
        {
            if (!HasCharacter() || questId < 0 || questId >= CharacterData.QUEST_SLOTS) return 0;
            return playerState.current.questProgress[questId];
        }

        private void SetStage(int questId, int stage)
        {
            CharacterData c = playerState.current;
            c.questProgress[questId] = (byte)stage;
            int tracked = c.trackedQuest;
            bool trackedActive = tracked >= 0 && tracked < QuestCount() && IsActive(tracked);
            if (IsActive(questId) && !trackedActive) c.trackedQuest = questId;
            else if (!trackedActive) c.trackedQuest = FirstActiveQuest(questId);
            _offerAt = -10f;
            _nearestFor = -1;
            _spotFor = -1;
            playerState.MarkDirty();
            playerState.SaveNow();
            if (hud != null) hud.Refresh();
        }

        /// <summary>The quest to carry on with: one that follows from the one just done, else the first in hand in the story's order.</summary>
        private int FirstActiveQuest(int after)
        {
            int first = CharacterData.NO_TRACKED_QUEST;
            for (int k = 0; k < QuestCount(); k++)
            {
                int q = InOrder(k);
                if (!IsActive(q)) continue;
                if (after >= 0 && questPrereqs[q] == after) return q;
                if (first == CharacterData.NO_TRACKED_QUEST) first = q;
            }
            return first;
        }

        private string NameAt(string[] names, int i)
        {
            return names != null && i >= 0 && i < names.Length ? names[i] : "?";
        }
    }
}
