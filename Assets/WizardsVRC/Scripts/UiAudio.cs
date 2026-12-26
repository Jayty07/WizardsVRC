using UdonSharp;
using UnityEngine;

namespace WizardsVRC
{
    /// <summary>
    /// Local (2D) interface sounds. Buttons call these from their click / pointer-enter events (wired by the scene
    /// builder from each button's name), and scripts call them for the book, cards, dialogue and so on.
    /// Each sound plays only for the player who triggered it.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class UiAudio : UdonSharpBehaviour
    {
        public AudioSource source;
        [Range(0f, 1f)] public float volume = 0.7f;
        [Tooltip("The quest and discovery jingles: much louder recordings than the clicks, so turned down further (the music plays on under them).")]
        [Range(0f, 1f)] public float jingleVolume = 0.42f;
        [Tooltip("Hover sounds closer together than this are skipped (pointer events can repeat).")]
        public float hoverGap = 0.06f;

        [Header("Buttons")]
        public AudioClip click;
        public AudioClip hover;
        public AudioClip ok;
        public AudioClip cancel;
        public AudioClip delete;
        public AudioClip nextClick;
        public AudioClip nextHover;
        public AudioClip tab;
        public AudioClip hudHover;

        [Header("Game")]
        public AudioClip bookOpen;
        public AudioClip cardHover;
        public AudioClip cardClick;
        public AudioClip spellSelect;
        public AudioClip nameSpin;
        public AudioClip popup;
        public AudioClip heal;
        [Header("Quests and exploring")]
        [Tooltip("One of a quest step's objectives counted (a monster, an object, a place).")]
        public AudioClip questProgress;
        [Tooltip("A quest step finished: on to the next.")]
        public AudioClip questObjective;
        [Tooltip("A quest finished.")]
        public AudioClip questComplete;
        [Tooltip("A new place discovered (AreaDiscovery).")]
        public AudioClip discovery;

        private float _lastHover;

        private void Play(AudioClip clip)
        {
            if (source == null || clip == null) return;
            source.PlayOneShot(clip, volume);
        }

        private void PlayJingle(AudioClip clip)
        {
            if (source == null || clip == null) return;
            source.PlayOneShot(clip, jingleVolume);
        }

        private void PlayHoverClip(AudioClip clip)
        {
            if (Time.time - _lastHover < hoverGap) return;
            _lastHover = Time.time;
            Play(clip);
        }

        public void PlayClick() { Play(click); }
        public void PlayHover() { PlayHoverClip(hover); }
        public void PlayHudHover() { PlayHoverClip(hudHover); }
        public void PlayOk() { Play(ok); }
        public void PlayCancel() { Play(cancel); }
        public void PlayDelete() { Play(delete); }
        public void PlayNextClick() { Play(nextClick); }
        public void PlayNextHover() { PlayHoverClip(nextHover); }
        public void PlayTab() { Play(tab); }
        public void PlayBookOpen() { Play(bookOpen); }
        public void PlayCardHover() { PlayHoverClip(cardHover); }
        public void PlayCardClick() { Play(cardClick); }
        public void PlaySpellSelect() { Play(spellSelect); }
        public void PlayNameSpin() { Play(nameSpin); }
        public void PlayQuestProgress() { PlayJingle(questProgress); }
        public void PlayQuestObjective() { PlayJingle(questObjective); }
        public void PlayQuestComplete() { PlayJingle(questComplete); }
        public void PlayDiscovery() { PlayJingle(discovery); }
        public void PlayPopup() { Play(popup); }
        public void PlayHeal() { Play(heal); }
    }
}
