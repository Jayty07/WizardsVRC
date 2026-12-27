using System.Collections.Generic;
using UdonSharp;
using UdonSharpEditor;
using UnityEngine;
using UnityEngine.UI;
using VRC.SDK3.Components;
using VRC.Udon;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Things to do that more than one hub has, wherever its paper has a mark for them: shop counters, mirrors, mugs and the
    /// bells that call them home, star pens, chimes, dice, darts, four in a row, marshmallows, fireworks, swings. Each hub's own
    /// builder (HubStarfall.cs, HubArchrock.cs...) calls the ones it wants and adds what only it has.
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Behind the counters already standing in the market halls, the bakery and the inn: somewhere to click, and a sign over it.</summary>
        private static void HubShops(Transform root, HubPaper paper)
        {
            foreach (var m in paper.Marks("shop"))
            {
                string label = m.Say("label");
                int kind = (int)m.Num("index");
                Transform t = Child(root, "Shop_" + kind, m.pos);
                t.localRotation = m.Rot;
                var click = ClickBox(t, "ShopClick", new Vector3(0f, 1f, 0.15f), Quaternion.identity, new Vector3(2.8f, 1.9f, 1.5f));
                var relay = UdonSharpEditor.UdonSharpUndo.AddComponent<EventRelay>(click);
                SetInteractText(relay, "Shop: " + label);
                ShopCounters.Add(relay);
                ShopCounterNames.Add(label);
                ShopCounterStock.Add(new Vector3Int(kind, _shopBand.x, _shopBand.y));
                HubSign(t, new Vector3(0f, 2.75f, 0.2f), Quaternion.Euler(0f, 180f, 0f), label, 0.34f);
            }
        }

        /// <summary>Every mirror: off until somebody clicks the gem beside it.</summary>
        private static void HubMirrors(Transform root, HubPaper paper, List<UdonSharpBehaviour> b)
        {
            foreach (var m in paper.Marks("mirror"))
            {
                float w = m.Num("w", 2f), h = m.Num("h", 3f);
                HubMirror(root, "Mirror_" + m.Say("group"), m.pos, m.Rot, w, h, new Vector3(-w * 0.5f - 0.35f, -h * 0.5f + 1.05f, -0.35f), b);
            }
        }

        /// <summary>Mugs on the bars and tables, and a bell on each bar to call them home.</summary>
        private static void HubMugs(Transform root, HubPaper paper, List<UdonSharpBehaviour> b)
        {
            var mugs = new List<GameObject>();
            Transform cups = Child(root, "Mugs", Vector3.zero);
            foreach (var m in paper.Marks("mug")) mugs.Add(MakeMug(cups, m.pos + new Vector3(0f, 0.02f, 0f)));
            foreach (var m in paper.Marks("bell"))
            {
                var bell = ServiceBell(root, m.pos, m.turn.y);
                var ring = HubScript<MugReset>(bell, b, "Ring for fresh mugs");
                ring.mugs = mugs.ToArray();
                ring.bell = HubSpeaker(bell, UiClip("ui_health_powerup_01"), 0.8f, 25f);
            }
        }

        /// <summary>Swings: two seats each, higher while somebody's on them.</summary>
        private static void HubSwings(Transform root, HubPaper paper, List<UdonSharpBehaviour> b)
        {
            int n = 0;
            foreach (var m in paper.Marks("swing"))
            {
                Transform t = Child(root, "Swing" + n++, m.pos);
                t.localRotation = m.Rot;
                Transform seat = Child(t, "Seat", Vector3.zero);
                Loose(Model(seat, "Starfall/SwingSeat", Vector3.zero, Quaternion.identity, Vector3.one, "Paint", m.Hue("paint", new Color(0.78f, 0.3f, 0.45f))), "SwingSeat");
                var swing = HubScript<HubSwing>(t.gameObject, b);
                swing.seat = seat;
                swing.period = 3.0f + 0.13f * n;
                foreach (float x in new[] { -0.5f, 0.5f })
                    HubPlace(seat, "Sit", new Vector3(x, -2.3f, 0.05f), 0f, true, new Vector3(0.95f, 0.8f, 0.8f), new Vector3(0f, -0.6f, 1.5f), "Swing", swing, b);
            }
        }

        // ------------------------------------------------------------------ boards

        /// <summary>Boards to read where people arrive (the way round, the rules, the time, who's here, thanks), and settings that are just for you.</summary>
        private static void HubNotices(Transform root, HubPaper paper, string title_, string guideText, string thanks, HubMats mats, List<UdonSharpBehaviour> b, List<GameObject> air, List<AudioSource> sounds)
        {
            // ---- its boards
            Transform t = Child(root, "WelcomeBoards", Vector3.zero);
            HubBoards boards = null;
            foreach (var m in paper.Marks("board"))
            {
                string what = m.Say("what");
                bool guide = what == "guide";
                Vector2 size = guide ? new Vector2(3.7f, 2.4f) : new Vector2(3.1f, 2.1f);
                float small = m.Num("w") > 0f ? m.Num("w") / size.x : 1f;          // (a mark can ask for a smaller one)
                var rt = HubBoard(t, "Board_" + what, m.pos + m.Forward * 0.07f, Quaternion.LookRotation(-m.Forward), size, HubPage);
                rt.localScale *= small;
                float w = guide ? 3500f : 2900f, top = guide ? 1000f : 860f;
                string title = guide ? title_ : what == "rules" ? "House rules" : what == "clock" ? "The time" : what == "players" ? "Who's here" : what == "dorms" ? "A room of your own" : "Thank you";
                HubWords(rt, "Title", new Vector2(0f, top), new Vector2(w, 220f), title, 150, TextAnchor.MiddleCenter, new Color(0.55f, 0.2f, 0.32f));
                string text = guide ? guideText
                    : what == "rules" ? "Be kind.\n\nAsk before you film anyone.\n\nA shut curtain or a locked door means somebody wants the room to themselves. Knock.\n\nShare the stage and the big screen.\n\nIf anyone spoils your day, block them and tell the host."
                    : what == "credits" ? thanks
                    : what == "dorms" ? "Every room in the dorms is private, and nobody's until you take it.\n\nPress Give me a room at a key desk, or walk there and click the plate beside a free door.\n\nClick the plate again to lock it, or use the board inside. Nobody can come in or hear you unless you let them.\n\nThe board inside changes everything: walls, floor, bed, lights, colours, pets, magic. Your look is kept for next time."
                    : "";
                var words = HubWords(rt, "Words", new Vector2(0f, -110f), new Vector2(w, top * 1.65f), text, guide ? 112 : what == "dorms" ? 104 : 108, what == "clock" ? TextAnchor.MiddleCenter : TextAnchor.UpperLeft, HubInk);
                words.lineSpacing = 1.05f;
                if (what != "clock" && what != "players") continue;
                if (boards == null) boards = HubScript<HubBoards>(t.gameObject, b);
                if (what == "clock") boards.clock = words; else boards.players = words;
            }

            // ---- the settings, for yourself
            var set = paper.Mark("settings");
            if (set == null) return;
            Transform st = Child(root, "Comforts", Vector3.zero);
            var panel = HubBoard(st, "ComfortsPanel", set.pos + set.Forward * 0.06f, Quaternion.LookRotation(-set.Forward), new Vector2(1.5f, 1.15f), new Color(0.13f, 0.08f, 0.06f, 0.96f));
            var c = HubScript<HubComforts>(st.gameObject, b);
            UdonBehaviour target = UdonSharpEditor.UdonSharpEditorUtility.GetBackingUdonBehaviour(c);
            HubWords(panel, "Title", new Vector2(0f, 480f), new Vector2(1400f, 110f), "Settings (just for you)", 74, TextAnchor.MiddleCenter, new Color(1f, 0.82f, 0.45f));
            string[] events = { nameof(HubComforts.ToggleMagic), nameof(HubComforts.ToggleSparkles), nameof(HubComforts.ToggleFlicker), nameof(HubComforts.ToggleSounds) };
            var labels = new Text[4];
            for (int i = 0; i < 4; i++)
            {
                var button = Button(panel, events[i], new Vector2(0f, 310f - i * 190f), new Vector2(1300f, 160f), "", new Color(0.36f, 0.2f, 0.12f), target, events[i]);
                labels[i] = button.GetComponentInChildren<Text>();
                labels[i].fontSize = 62;
            }
            HubWords(panel, "Hint", new Vector2(0f, -475f), new Vector2(1400f, 130f), "Turn off the magic and the sparkles if your computer is struggling: they're the dearest things here.", 40, TextAnchor.MiddleCenter, new Color(0.85f, 0.75f, 0.6f));
            c.magicLabel = labels[0];
            c.sparkleLabel = labels[1];
            c.flickerLabel = labels[2];
            c.soundLabel = labels[3];
            var magic = new List<Renderer>();
            foreach (var r in root.Find("HubMeshes").GetComponentsInChildren<MeshRenderer>(true)) if (r.sharedMaterial == mats.charm) magic.Add(r);
            c.magic = magic.ToArray();
            c.sparkles = air.ToArray();
            c.flickers = new[] { mats.paint, mats.tiles, mats.charm, mats.cut };
            sounds.RemoveAll(a => a == null);
            c.sounds = sounds.ToArray();
        }

        // ------------------------------------------------------------------ toys

        private static readonly float[] ChimeScale = { 0f, 2f, 4f, 7f, 9f, 12f, 14f, 16f };

        private static void HubToys(Transform root, HubPaper paper, List<UdonSharpBehaviour> b)
        {
            // ---- star chimes: eight bars to a frame, a scale that can't go wrong
            int n = 0;
            foreach (var m in paper.Marks("chimes"))
            {
                Transform t = Child(root, "Chimes" + n++, m.pos);
                t.localRotation = m.Rot;
                for (int k = 0; k < 8; k++)
                {
                    var bar = Child(t, "Bar" + k, new Vector3(-0.98f + 0.28f * k, 1.72f, 0f)).gameObject;
                    // (Hung from its top, so it swings from there; longer bars are lower notes.)
                    float s = 1.18f - 0.05f * k;
                    Loose(Model(bar.transform, "Starfall/ChimeBar", new Vector3(0f, -0.66f * s, 0f), Quaternion.identity, Vector3.one * s, "Glow", new Tint(Color.HSVToRGB(k / 9f, 0.42f, 1f), 0.6f)), "ChimeBar");
                    var box = bar.AddComponent<BoxCollider>();
                    box.center = new Vector3(0f, -0.66f * s, 0f);
                    box.size = new Vector3(0.24f, 0.9f, 0.24f);
                    box.isTrigger = true;
                    var c = HubScript<ChimeBar>(bar, b, "Ring");
                    c.note = HubSpeaker(bar, HubSound("Chime"), 0.7f, 30f);
                    c.semitones = ChimeScale[k] - 9f;
                }
            }

            // ---- pens that draw on the air
            n = 0;
            foreach (var m in paper.Marks("pens"))
            {
                Transform t = Child(root, "PenStand" + n++, m.pos);
                t.localRotation = m.Rot;
                Color[] inks = { new Color(1f, 0.95f, 0.85f), new Color(1f, 0.35f, 0.35f), new Color(1f, 0.8f, 0.25f), new Color(0.4f, 1f, 0.5f), new Color(0.4f, 0.75f, 1f), new Color(0.95f, 0.5f, 1f) };
                var pens = new List<StarPen>();
                for (int k = 0; k < inks.Length; k++)
                {
                    float a = k * Mathf.PI / 3f;
                    pens.Add(MakeStarPen(t, new Vector3(0.28f * Mathf.Cos(a), 0.95f, 0.28f * Mathf.Sin(a)) * 1.02f, inks[k], b));
                }
                var click = ClickBox(t, "Stand", new Vector3(0f, 0.45f, 0f), Quaternion.identity, new Vector3(0.8f, 0.85f, 0.8f));
                HubScript<PenStand>(click, b, "Wipe the drawings and fetch the pens").pens = pens.ToArray();
            }

            // ---- four in a row
            n = 0;
            foreach (var m in paper.Marks("fours")) HubFours(root, m, n++, b);

            // ---- dice on their table
            n = 0;
            foreach (var m in paper.Marks("dice"))
            {
                Transform t = Child(root, "Dice" + n++, m.pos + new Vector3(0f, 0.91f, 0f));
                t.localRotation = m.Rot;
                var dice = new List<Transform>();
                foreach (float x in new[] { -0.09f, 0.1f })
                {
                    var d = Child(t, "Die", new Vector3(x, 0.09f, x * 0.4f));
                    Loose(Model(d, "Starfall/Die", Vector3.zero, Quaternion.identity, Vector3.one * 1.3f, "Paint", x < 0f ? new Color(0.78f, 0.2f, 0.32f) : new Color(0.25f, 0.36f, 0.85f)), "Die");
                    dice.Add(d);
                }
                var click = ClickBox(t, "Roll", new Vector3(0f, 0.12f, 0f), Quaternion.identity, new Vector3(0.7f, 0.3f, 0.7f));
                var table = HubScript<DiceTable>(HubWork(root, t.name), b);
                HubClick(click, table, nameof(DiceTable.Use), "Roll the dice", b);
                table.dice = dice.ToArray();
                table.rattle = HubSpeaker(click, HubSound("Dice"), 0.7f, 10f);
                table.label = WorldText(t, "DiceLabel", new Vector3(0f, 0.75f, 0f), Quaternion.identity, new Vector2(900, 120), 0.0028f, "Roll", 60);
            }

            // ---- darts
            n = 0;
            foreach (var m in paper.Marks("darts")) HubDarts(root, m, n++, b);

            // ---- marshmallows for the campfire
            foreach (var m in paper.Marks("marsh"))
            {
                HubMark fire = null;
                foreach (var f in paper.Marks("fire")) if (fire == null || (f.pos - m.pos).sqrMagnitude < (fire.pos - m.pos).sqrMagnitude) fire = f;
                if (fire == null) continue;
                Transform heat = Child(root, "CampfireHeat", fire.pos + new Vector3(0f, 0.7f, 0f));
                for (int k = 0; k < 5; k++)
                {
                    float a = k * 1.2566f;
                    var stick = HubPickup(root, "Pickup_Marshmallow", m.pos + new Vector3(0.13f * Mathf.Cos(a), 1.12f, 0.13f * Mathf.Sin(a)), Quaternion.Euler(-78f, k * 72f, 0f), "Marshmallow", new Vector3(0.1f, 0.1f, 0.6f), new Vector3(0f, 0f, 0.15f), false);
                    Loose(Model(stick.transform, "Starfall/MarshStick", Vector3.zero), "Stick");
                    var sweet = FxAt(stick.transform, "Sweet", "Bubble", new Vector3(0.01f, 0f, 0.99f), Vector3.one * 0.125f, PMat("Marshmallow", new Color(1f, 0.97f, 0.93f), 1f), Quaternion.identity);
                    var s = HubScript<MarshStick>(stick, b);
                    s.tip = Child(stick.transform, "Tip", new Vector3(0f, 0f, 1f));
                    s.fire = heat;
                    s.sweet = sweet.GetComponent<Renderer>();
                }
            }

            // ---- fireworks from the crow's nest
            foreach (var m in paper.Marks("fireworks"))
            {
                Transform t = Child(root, "Fireworks", m.pos);
                var click = ClickBox(t, "Touch", new Vector3(0f, 1.05f, 0f), Quaternion.identity, new Vector3(1.1f, 1f, 0.9f));
                var f = HubScript<HubFireworks>(click, b, "Send up the fireworks");
                f.bang = HubSpeaker(click, HubSound("Firework"), 0.8f, 220f);
                var rockets = new List<ParticleSystem>();
                for (int k = 0; k < 12; k++)
                {
                    float a = k * 137.5f;
                    rockets.Add(HubRocket(t, Quaternion.Euler(0f, a, 0f) * new Vector3(0f, 26f + (k * 7) % 17, 34f + (k * 11) % 26), Color.HSVToRGB((k * 0.27f) % 1f, 0.65f, 1f)));
                }
                f.rockets = rockets.ToArray();
            }
        }

        /// <summary>Something to pick up that everyone sees move (its script and looks are added by whoever wants it).</summary>
        private static GameObject HubPickup(Transform parent, string name, Vector3 at, Quaternion turn, string hint, Vector3 box, Vector3 boxAt, bool falls = true)
        {
            var go = Child(parent, name, at).gameObject;
            go.transform.localRotation = turn;
            var col = go.AddComponent<BoxCollider>();
            col.size = box;
            col.center = boxAt;
            if (!falls) col.isTrigger = true;
            var rb = go.AddComponent<Rigidbody>();
            rb.mass = 0.2f;
            rb.useGravity = falls;
            rb.isKinematic = !falls;
            rb.interpolation = RigidbodyInterpolation.Interpolate;
            var p = go.AddComponent<VRCPickup>();
            p.InteractionText = hint;
            p.UseText = "";
            p.AutoHold = VRC.SDKBase.VRC_Pickup.AutoHoldMode.Yes;
            p.orientation = VRC.SDKBase.VRC_Pickup.PickupOrientation.Any;
            go.AddComponent<VRCObjectSync>();
            return go;
        }

        private static StarPen MakeStarPen(Transform stand, Vector3 at, Color ink, List<UdonSharpBehaviour> b)
        {
            var go = HubPickup(stand, "Pickup_StarPen", at, Quaternion.identity, "Star pen", new Vector3(0.09f, 0.5f, 0.09f), new Vector3(0f, 0.3f, 0f), false);
            Loose(Model(go.transform, "Starfall/Pen", Vector3.zero, Quaternion.identity, Vector3.one, "Glow", new Tint(ink, 1f)), "Quill");
            var nib = Child(go.transform, "Ink", Vector3.zero).gameObject;
            var trail = nib.AddComponent<TrailRenderer>();
            trail.time = 240f;
            trail.minVertexDistance = 0.012f;
            trail.startWidth = trail.endWidth = 0.012f;
            trail.numCapVertices = 2;
            trail.autodestruct = false;
            trail.emitting = false;
            trail.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            trail.receiveShadows = false;
            trail.sharedMaterial = Glow("StarInk_" + ColorUtility.ToHtmlStringRGB(ink), ink, 1.1f);
            var pen = HubScript<StarPen>(go, b);
            pen.line = trail;
            pen.sync = go.GetComponent<VRCObjectSync>();
            return pen;
        }

        private static void HubFours(Transform root, HubMark m, int n, List<UdonSharpBehaviour> b)
        {
            const float s = 0.92f, D = 0.24f;       // (the board's own scale on the paper, and how far apart its holes are)
            Transform t = Child(root, "FourInARow" + n, m.pos);
            t.localRotation = m.Rot;
            t.localScale = Vector3.one * s;
            var pieces = new GameObject[FourInARow.ACROSS * FourInARow.UP * 2];
            for (int who = 0; who < 2; who++)
                for (int x = 0; x < FourInARow.ACROSS; x++)
                    for (int y = 0; y < FourInARow.UP; y++)
                    {
                        var p = Loose(Model(t, "Starfall/FourPiece" + who, new Vector3((x - 3f) * D, 1.02f + y * D, 0f)), who == 0 ? "Star" : "Moon");
                        p.SetActive(false);
                        pieces[who * FourInARow.ACROSS * FourInARow.UP + x * FourInARow.UP + y] = p;
                    }
            var four = HubScript<FourInARow>(HubWork(root, t.name), b);
            four.pieces = pieces;
            four.drop = HubSpeaker(t.gameObject, HubSound("Tick"), 0.7f, 10f);
            var bell = Child(t, "Win", new Vector3(0f, 2f, 0f)).gameObject;
            four.win = HubSpeaker(bell, HubSound("Chime"), 0.7f, 14f);
            for (int x = 0; x < FourInARow.ACROSS; x++)
                HubClick(ClickBox(t, "Column" + x, new Vector3((x - 3f) * D, 1.65f, 0f), Quaternion.identity, new Vector3(D * 0.94f, 1.6f, 0.3f)), four, "Drop" + x, "Drop a piece", b);
            // (A bell at the end of the table clears it.)
            Model(t, "Room/DeskBell", new Vector3(1.02f, 0.84f, 0f), Quaternion.Euler(0f, 90f, 0f), Vector3.one);
            HubClick(ClickBox(t, "Clear", new Vector3(1.03f, 0.97f, 0f), Quaternion.identity, new Vector3(0.3f, 0.3f, 0.5f)), four, nameof(FourInARow.Clear), "Clear the board", b);
            foreach (float side in new[] { 0f, 180f })
            {
                var label = WorldText(t, "FourLabel", new Vector3(0f, 2.72f, 0f), Quaternion.Euler(0f, side, 0f), new Vector2(900, 120), 0.0028f, "Stars to play", 60);
                label.color = new Color(1f, 0.88f, 0.5f);
                if (side == 0f) four.label = label;
                else four.labelBack = label;
            }
        }

        private static void HubDarts(Transform root, HubMark m, int n, List<UdonSharpBehaviour> b)
        {
            Transform t = Child(root, "Darts" + n, m.pos);
            t.localRotation = m.Rot;            // (+Z comes out of the wall)
            var frame = ClickBox(t, "Board", new Vector3(0f, 0f, 0.02f), Quaternion.identity, new Vector3(2.9f, 1.3f, 0.12f));
            var board = HubScript<DartBoard>(HubWork(root, t.name), b);
            HubClick(frame, board, nameof(DartBoard.Use), "Fetch the darts", b);
            board.face = Child(t, "Face", new Vector3(0f, 0f, -0.02f));
            board.radius = 0.5f * 1.15f;
            board.label = WorldText(t, "DartLabel", new Vector3(0f, 1.05f, 0.1f), Quaternion.Euler(0f, 180f, 0f), new Vector2(1100, 220), 0.0024f, "Three darts each", 64);
            var darts = new List<ThrownDart>();
            for (int k = 0; k < 3; k++)
            {
                var go = HubPickup(t, "Pickup_Dart", new Vector3(1.75f + 0.14f * k, -0.7f, 0.35f), Quaternion.Euler(0f, 180f, 0f), "Dart", new Vector3(0.06f, 0.06f, 0.26f), Vector3.zero);
                Loose(Model(go.transform, "Starfall/Dart", Vector3.zero, 0f, 1.25f, "Paint", Color.HSVToRGB(0.02f + 0.3f * k, 0.8f, 1f)), "Dart");
                var d = HubScript<ThrownDart>(go, b);
                d.board = board;
                d.body = go.GetComponent<Rigidbody>();
                d.sync = go.GetComponent<VRCObjectSync>();
                d.thud = HubSpeaker(go, HubSound("Tick"), 0.8f, 12f);
                darts.Add(d);
            }
            board.darts = darts.ToArray();
            // A ledge for them to lie on.
            Model(t, "Room/BookPile0", new Vector3(1.9f, -0.78f, 0.35f), 10f, 1.1f);
            SolidBox(t, "DartLedge", new Vector3(1.9f, -0.76f, 0.35f), new Vector3(0.62f, 0.06f, 0.4f), Quaternion.identity);
        }

        /// <summary>One rocket's burst: sixty sparks in every direction, falling and going out. It only plays when told.</summary>
        private static ParticleSystem HubRocket(Transform parent, Vector3 at, Color c)
        {
            var go = Child(parent, "Rocket", at).gameObject;
            var ps = go.AddComponent<ParticleSystem>();
            var main = ps.main;
            main.loop = false;
            main.playOnAwake = false;
            main.duration = 0.5f;
            main.startLifetime = new ParticleSystem.MinMaxCurve(1.6f, 2.6f);
            main.startSpeed = new ParticleSystem.MinMaxCurve(9f, 13f);
            main.startSize = new ParticleSystem.MinMaxCurve(0.5f, 0.9f);
            main.startColor = new ParticleSystem.MinMaxGradient(c, Color.Lerp(c, Color.white, 0.6f));
            main.gravityModifier = 0.35f;
            main.maxParticles = 90;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            var em = ps.emission;
            em.rateOverTime = 0f;
            em.SetBursts(new[] { new ParticleSystem.Burst(0f, 80) });
            var shape = ps.shape;
            shape.shapeType = ParticleSystemShapeType.Sphere;
            shape.radius = 0.4f;
            var sz = ps.sizeOverLifetime;
            sz.enabled = true;
            sz.size = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0f, 1f, 1f, 0f));
            var r = go.GetComponent<ParticleSystemRenderer>();
            r.sharedMaterial = ArtFxSpark();
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return ps;
        }

        // ------------------------------------------------------------------ places on things that move

        private static RidePlace HubPlace(Transform on, string name, Vector3 at, float yaw, bool seated, Vector3 box, Vector3 off, string hint, UdonSharpBehaviour ride, List<UdonSharpBehaviour> b)
        {
            var go = ClickBox(on, name, at, Quaternion.Euler(0f, yaw, 0f), box);
            if (!seated) go.GetComponent<BoxCollider>().center = new Vector3(0f, box.y * 0.5f, 0f);
            Transform enter = Child(go.transform, "Here", Vector3.zero), exit = Child(go.transform, "Off", off);
            var station = HubStation(go, enter, exit, seated);
            var p = HubScript<RidePlace>(go, b, hint);
            p.station = station;
            p.ride = ride;
            return p;
        }
    }
}
