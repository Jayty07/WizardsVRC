using UdonSharp;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDKBase;

namespace WizardsVRC
{
    /// <summary>
    /// Four in a row on an upright board, seven columns by six: stars against moons, whoever clicks a column next drops a
    /// piece in it. Four in a line wins; the lever at the foot clears the board.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
    public class FourInARow : UdonSharpBehaviour
    {
        public const int ACROSS = 7, UP = 6;
        [Tooltip("The pieces, column by column from the bottom: first all 42 stars, then all 42 moons.")]
        public GameObject[] pieces;
        public Text label;
        public Text labelBack;
        public AudioSource drop;
        public AudioSource win;

        [UdonSynced] private string _board = "";
        [UdonSynced] private int _last = -1;
        private string _shown = "";
        private Transform _falling;
        private Vector3 _home;
        private float _speed;

        private void Start() { Show(); }
        public override void OnDeserialization() { Show(); }

        public void Drop0() { Drop(0); }
        public void Drop1() { Drop(1); }
        public void Drop2() { Drop(2); }
        public void Drop3() { Drop(3); }
        public void Drop4() { Drop(4); }
        public void Drop5() { Drop(5); }
        public void Drop6() { Drop(6); }

        /// <summary>Whose piece is in a cell: 0 nobody's, 1 a star, 2 a moon.</summary>
        public int At(int x, int y)
        {
            int i = x * UP + y;
            if (x < 0 || y < 0 || x >= ACROSS || y >= UP || i >= _board.Length) return 0;
            return _board[i] == '1' ? 1 : _board[i] == '2' ? 2 : 0;
        }

        public int Played()
        {
            int n = 0;
            for (int i = 0; i < _board.Length; i++) if (_board[i] != '0') n++;
            return n;
        }

        private void Drop(int x)
        {
            if (Winner() != 0) return;
            if (_board.Length != ACROSS * UP) _board = "000000000000000000000000000000000000000000";
            int y = 0;
            while (y < UP && At(x, y) != 0) y++;
            if (y >= UP) return;
            Mine();
            int i = x * UP + y;
            _board = _board.Substring(0, i) + (Played() % 2 == 0 ? "1" : "2") + _board.Substring(i + 1);
            _last = i;
            RequestSerialization();
            Show();
        }

        public void Clear()
        {
            Mine();
            _board = "000000000000000000000000000000000000000000";
            _last = -1;
            RequestSerialization();
            Show();
        }

        private void Mine()
        {
            VRCPlayerApi me = Networking.LocalPlayer;
            if (Utilities.IsValid(me) && !Networking.IsOwner(me, gameObject)) Networking.SetOwner(me, gameObject);
        }

        /// <summary>1 or 2 if somebody has four in a line, 3 if the board is full, 0 otherwise.</summary>
        public int Winner()
        {
            for (int x = 0; x < ACROSS; x++)
                for (int y = 0; y < UP; y++)
                {
                    int who = At(x, y);
                    if (who == 0) continue;
                    if (Line(x, y, 1, 0, who) || Line(x, y, 0, 1, who) || Line(x, y, 1, 1, who) || Line(x, y, 1, -1, who)) return who;
                }
            return Played() >= ACROSS * UP ? 3 : 0;
        }

        private bool Line(int x, int y, int dx, int dy, int who)
        {
            for (int k = 1; k < 4; k++) if (At(x + dx * k, y + dy * k) != who) return false;
            return true;
        }

        private void Show()
        {
            if (pieces == null || pieces.Length < ACROSS * UP * 2) return;
            Land();
            bool more = _board.Length == _shown.Length && _last >= 0 && _last < _board.Length && _shown[_last] == '0' && _board[_last] != '0';
            for (int i = 0; i < ACROSS * UP; i++)
            {
                int who = At(i / UP, i % UP);
                if (pieces[i] != null) pieces[i].SetActive(who == 1);
                if (pieces[ACROSS * UP + i] != null) pieces[ACROSS * UP + i].SetActive(who == 2);
            }
            if (more)
            {
                // The new one falls in from the top.
                GameObject p = pieces[(_board[_last] == '2' ? ACROSS * UP : 0) + _last];
                GameObject top = pieces[(_last / UP) * UP + UP - 1];
                if (p != null && top != null)
                {
                    _falling = p.transform;
                    _home = _falling.localPosition;
                    _falling.localPosition = new Vector3(_home.x, top.transform.localPosition.y + 0.25f, _home.z);
                    _speed = 0f;
                }
            }
            _shown = _board;
            int w = Winner();
            string say = w == 1 ? "Stars win!" : w == 2 ? "Moons win!" : w == 3 ? "A draw" : Played() % 2 == 0 ? "Stars to play" : "Moons to play";
            if (label != null) label.text = say;
            if (labelBack != null) labelBack.text = say;
            if (more && w != 0) Sound(win);
        }

        private void Sound(AudioSource a) { if (a != null && a.gameObject.activeInHierarchy) a.Play(); }

        private void Land()
        {
            if (_falling != null) _falling.localPosition = _home;
            _falling = null;
        }

        private void Update()
        {
            if (_falling == null) return;
            _speed += 9f * Time.deltaTime;
            Vector3 p = _falling.localPosition;
            p.y -= _speed * Time.deltaTime;
            if (p.y <= _home.y)
            {
                Land();
                Sound(drop);
                return;
            }
            _falling.localPosition = p;
        }
    }
}
