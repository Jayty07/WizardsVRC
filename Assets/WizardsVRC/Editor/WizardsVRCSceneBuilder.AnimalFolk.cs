using System.Collections.Generic;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    /// <summary>
    /// Everyone in the world is an animal that walks upright: there are no humans. A look that doesn't already name one of
    /// the other peoples (kobolds, lizardfolk, tortoises, the Draconian, minotaur and unicorn professors) is given its animal
    /// here, as its body is built, so nobody can slip through: a character by name if it's listed (chosen for who they are),
    /// anyone else by a steady pick from the animals that suit their build. Only the animal and its coat are set: clothes,
    /// hats, tools and temper stay as the look says.
    /// The bodies themselves are modelled in Blender (Tools/blender/people.py, which has a head and tail for every kind).
    /// </summary>
    public static partial class WizardsVRCSceneBuilder
    {
        private struct Coat
        {
            public NpcSpecies kind;
            public Color fur, belly, mark;
            public Coat(NpcSpecies kind, Color fur, Color belly, Color mark) { this.kind = kind; this.fur = fur; this.belly = belly; this.mark = mark; }
        }

        private static Color Fur(float r, float g, float b) { return new Color(r, g, b); }

        private static readonly Dictionary<string, Coat> AnimalCast = new Dictionary<string, Coat>
        {
            // ---------------- the castle
            { "Headmaster", new Coat(NpcSpecies.Wolf, Fur(0.60f, 0.63f, 0.72f), Fur(0.92f, 0.93f, 0.96f), Fur(0.36f, 0.38f, 0.48f)) },         // a silver wolf, grey-mantled
            { "ProfessorIce", new Coat(NpcSpecies.Bear, Fur(0.93f, 0.94f, 0.98f), Fur(0.98f, 0.98f, 1f), Fur(0.72f, 0.80f, 0.92f)) },           // a jolly polar bear
            { "ProfessorDeath", new Coat(NpcSpecies.Vulture, Fur(0.72f, 0.52f, 0.52f), Fur(0.86f, 0.70f, 0.66f), Fur(0.93f, 0.90f, 0.82f)) },   // a courteous vulture, dressed for a funeral
            { "ProfessorBalance", new Coat(NpcSpecies.Caracal, Fur(0.80f, 0.53f, 0.30f), Fur(0.96f, 0.86f, 0.70f), Fur(0.20f, 0.13f, 0.12f)) }, // a caracal of the dunes, black-tufted ears
            { "Bramwell", new Coat(NpcSpecies.Bear, Fur(0.42f, 0.27f, 0.17f), Fur(0.68f, 0.50f, 0.34f), Fur(0.30f, 0.18f, 0.11f)) },
            { "Pell", new Coat(NpcSpecies.Hedgehog, Fur(0.78f, 0.60f, 0.42f), Fur(0.94f, 0.82f, 0.64f), Fur(0.36f, 0.24f, 0.17f)) },
            { "Wren", new Coat(NpcSpecies.Songbird, Fur(0.58f, 0.40f, 0.26f), Fur(0.93f, 0.82f, 0.64f), Fur(0.92f, 0.86f, 0.74f)) },             // a wren, of course
            { "Holloway", new Coat(NpcSpecies.Stag, Fur(0.62f, 0.38f, 0.22f), Fur(0.93f, 0.82f, 0.66f), Fur(0.34f, 0.20f, 0.12f)) },
            { "Mabel", new Coat(NpcSpecies.Cow, Fur(0.95f, 0.90f, 0.82f), Fur(0.96f, 0.74f, 0.68f), Fur(0.58f, 0.32f, 0.18f)) },
            { "Wick", new Coat(NpcSpecies.Owl, Fur(0.70f, 0.56f, 0.42f), Fur(0.97f, 0.93f, 0.84f), Fur(0.44f, 0.32f, 0.24f)) },
            { "Selwyn", new Coat(NpcSpecies.Raccoon, Fur(0.50f, 0.48f, 0.50f), Fur(0.88f, 0.86f, 0.82f), Fur(0.15f, 0.13f, 0.16f)) },            // wearing his mask all along
            { "Moss", new Coat(NpcSpecies.Rabbit, Fur(0.58f, 0.46f, 0.34f), Fur(0.93f, 0.87f, 0.76f), Fur(0.40f, 0.30f, 0.22f)) },
            // ---------------- Lantern Row and the Isle's streets
            { "Tilda", new Coat(NpcSpecies.Cat, Fur(0.60f, 0.46f, 0.32f), Fur(0.95f, 0.88f, 0.76f), Fur(0.32f, 0.22f, 0.15f)) },
            { "Marla", new Coat(NpcSpecies.Squirrel, Fur(0.76f, 0.36f, 0.16f), Fur(0.97f, 0.88f, 0.74f), Fur(0.52f, 0.22f, 0.10f)) },
            { "Pip", new Coat(NpcSpecies.Mouse, Fur(0.66f, 0.54f, 0.44f), Fur(0.94f, 0.86f, 0.78f), Fur(0.92f, 0.64f, 0.62f)) },
            { "Quill", new Coat(NpcSpecies.Puffin, Fur(0.15f, 0.15f, 0.21f), Fur(0.96f, 0.95f, 0.92f), Fur(0.96f, 0.46f, 0.14f)) },
            { "Fenwick", new Coat(NpcSpecies.Otter, Fur(0.46f, 0.33f, 0.23f), Fur(0.86f, 0.76f, 0.62f), Fur(0.32f, 0.22f, 0.16f)) },
            { "Ingrid", new Coat(NpcSpecies.Tiger, Fur(0.92f, 0.52f, 0.18f), Fur(0.98f, 0.92f, 0.82f), Fur(0.14f, 0.09f, 0.10f)) },
            { "Cole", new Coat(NpcSpecies.Ox, Fur(0.36f, 0.23f, 0.16f), Fur(0.66f, 0.52f, 0.42f), Fur(0.88f, 0.80f, 0.66f)) },
            { "Tam", new Coat(NpcSpecies.Weasel, Fur(0.72f, 0.48f, 0.26f), Fur(0.97f, 0.92f, 0.82f), Fur(0.42f, 0.26f, 0.15f)) },
            { "Briony", new Coat(NpcSpecies.Fox, Fur(0.87f, 0.42f, 0.14f), Fur(0.98f, 0.94f, 0.88f), Fur(0.20f, 0.12f, 0.10f)) },
            { "Oak", new Coat(NpcSpecies.Stag, Fur(0.42f, 0.29f, 0.17f), Fur(0.58f, 0.44f, 0.27f), Fur(0.30f, 0.44f, 0.18f)) },                  // the grove's old spirit: a stag grown of oak
            { "Orla", new Coat(NpcSpecies.Falcon, Fur(0.74f, 0.42f, 0.22f), Fur(0.96f, 0.88f, 0.74f), Fur(0.24f, 0.18f, 0.18f)) },
            { "Rhona", new Coat(NpcSpecies.Horse, Fur(0.68f, 0.69f, 0.74f), Fur(0.88f, 0.86f, 0.86f), Fur(0.97f, 0.97f, 0.97f)) },
            { "Grindle", new Coat(NpcSpecies.Toad, Fur(0.48f, 0.52f, 0.28f), Fur(0.88f, 0.84f, 0.60f), Fur(0.32f, 0.36f, 0.18f)) },
            // ---------------- Dustwind
            { "Ada", new Coat(NpcSpecies.Eagle, Fur(0.34f, 0.23f, 0.17f), Fur(0.96f, 0.95f, 0.92f), Fur(0.96f, 0.95f, 0.92f)) },
            { "Dusty", new Coat(NpcSpecies.Rabbit, Fur(0.80f, 0.64f, 0.44f), Fur(0.97f, 0.92f, 0.82f), Fur(0.24f, 0.17f, 0.13f)) },             // a jackrabbit
            { "Eli", new Coat(NpcSpecies.Badger, Fur(0.42f, 0.42f, 0.46f), Fur(0.93f, 0.91f, 0.88f), Fur(0.14f, 0.12f, 0.14f)) },
            { "Ezra", new Coat(NpcSpecies.Beaver, Fur(0.48f, 0.30f, 0.18f), Fur(0.74f, 0.56f, 0.38f), Fur(0.26f, 0.19f, 0.17f)) },
            { "Gus", new Coat(NpcSpecies.Goat, Fur(0.74f, 0.68f, 0.58f), Fur(0.93f, 0.90f, 0.82f), Fur(0.46f, 0.38f, 0.30f)) },
            { "Cobb", new Coat(NpcSpecies.Mole, Fur(0.36f, 0.32f, 0.36f), Fur(0.94f, 0.68f, 0.64f), Fur(0.24f, 0.21f, 0.25f)) },
            { "Abel", new Coat(NpcSpecies.Raven, Fur(0.16f, 0.16f, 0.22f), Fur(0.26f, 0.26f, 0.34f), Fur(0.12f, 0.12f, 0.16f)) },
            { "Hollis", new Coat(NpcSpecies.Coyote, Fur(0.70f, 0.56f, 0.40f), Fur(0.95f, 0.88f, 0.74f), Fur(0.42f, 0.32f, 0.24f)) },
            { "Mae", new Coat(NpcSpecies.Doe, Fur(0.68f, 0.48f, 0.32f), Fur(0.95f, 0.88f, 0.78f), Fur(0.95f, 0.88f, 0.78f)) },
            { "Silas", new Coat(NpcSpecies.Dog, Fur(0.62f, 0.44f, 0.28f), Fur(0.92f, 0.84f, 0.70f), Fur(0.36f, 0.24f, 0.16f)) },                // an old hound, still waiting on the platform
            // ---------------- the Dominion: its ranks are hounds, its officers whatever got them there
            { "Herald", new Coat(NpcSpecies.Hound, Fur(0.22f, 0.18f, 0.20f), Fur(0.72f, 0.42f, 0.22f), Fur(0.72f, 0.42f, 0.22f)) },
            { "Ashlock", new Coat(NpcSpecies.Dog, Fur(0.66f, 0.50f, 0.34f), Fur(0.95f, 0.89f, 0.78f), Fur(0.40f, 0.27f, 0.18f)) },              // young and floppy-eared: he never looked the part
            { "Vesper", new Coat(NpcSpecies.Fox, Fur(0.24f, 0.21f, 0.27f), Fur(0.82f, 0.81f, 0.86f), Fur(0.12f, 0.10f, 0.14f)) },               // a black vixen: "the lady in the red coat"
            { "Varkas", new Coat(NpcSpecies.Lioness, Fur(1f, 0.88f, 0.60f), Fur(1f, 0.97f, 0.88f), Fur(0.92f, 0.76f, 0.46f)) },
        };

        /// <summary>For anyone not in the cast: which animals suit a build, and the coats they come in.</summary>
        private static readonly NpcSpecies[][] AnimalsByBuild =
        {
            new[] { NpcSpecies.Fox, NpcSpecies.Dog, NpcSpecies.Cat, NpcSpecies.Raccoon, NpcSpecies.Goat, NpcSpecies.Badger, NpcSpecies.Horse, NpcSpecies.Stag, NpcSpecies.Raven, NpcSpecies.Wolf },   // average, tall
            new[] { NpcSpecies.Fox, NpcSpecies.Weasel, NpcSpecies.Cat, NpcSpecies.Rabbit, NpcSpecies.Doe, NpcSpecies.Falcon, NpcSpecies.Otter },                                                      // slim
            new[] { NpcSpecies.Bear, NpcSpecies.Badger, NpcSpecies.Beaver, NpcSpecies.Hedgehog, NpcSpecies.Cow, NpcSpecies.Walrus, NpcSpecies.Toad },                                                // stout
            new[] { NpcSpecies.Mouse, NpcSpecies.Rabbit, NpcSpecies.Squirrel, NpcSpecies.Weasel, NpcSpecies.Hedgehog, NpcSpecies.Songbird },                                                          // small
            new[] { NpcSpecies.Goat, NpcSpecies.Owl, NpcSpecies.Mole, NpcSpecies.Rabbit, NpcSpecies.Badger, NpcSpecies.Dog, NpcSpecies.Toad },                                                        // elder
            new[] { NpcSpecies.Bear, NpcSpecies.Ox, NpcSpecies.Rhino, NpcSpecies.Boar, NpcSpecies.Tiger },                                                                                           // hulking
        };

        private static Coat StockCoat(NpcSpecies kind, int h)
        {
            bool dark = h % 3 == 0;
            Color cream = Fur(0.95f, 0.88f, 0.76f), soot = Fur(0.18f, 0.14f, 0.15f);
            switch (kind)
            {
                case NpcSpecies.Fox: return new Coat(kind, dark ? Fur(0.52f, 0.50f, 0.54f) : Fur(0.86f, 0.44f, 0.17f), Fur(0.97f, 0.93f, 0.86f), soot);
                case NpcSpecies.Wolf: return new Coat(kind, dark ? Fur(0.30f, 0.29f, 0.34f) : Fur(0.56f, 0.55f, 0.57f), Fur(0.88f, 0.86f, 0.82f), Fur(0.28f, 0.26f, 0.30f));
                case NpcSpecies.Dog: return new Coat(kind, dark ? Fur(0.40f, 0.27f, 0.18f) : Fur(0.76f, 0.58f, 0.36f), cream, Fur(0.42f, 0.28f, 0.18f));
                case NpcSpecies.Cat: return new Coat(kind, dark ? Fur(0.38f, 0.38f, 0.44f) : Fur(0.82f, 0.56f, 0.30f), cream, dark ? soot : Fur(0.56f, 0.32f, 0.16f));
                case NpcSpecies.Raccoon: return new Coat(kind, Fur(0.52f, 0.50f, 0.50f), Fur(0.88f, 0.86f, 0.82f), soot);
                case NpcSpecies.Goat: return new Coat(kind, dark ? Fur(0.46f, 0.36f, 0.28f) : Fur(0.86f, 0.82f, 0.74f), Fur(0.94f, 0.91f, 0.84f), Fur(0.50f, 0.42f, 0.34f));
                case NpcSpecies.Badger: return new Coat(kind, Fur(0.44f, 0.43f, 0.46f), Fur(0.93f, 0.91f, 0.88f), soot);
                case NpcSpecies.Horse: return new Coat(kind, dark ? Fur(0.30f, 0.20f, 0.15f) : Fur(0.60f, 0.36f, 0.20f), Fur(0.80f, 0.64f, 0.50f), Fur(0.96f, 0.94f, 0.90f));
                case NpcSpecies.Stag: case NpcSpecies.Doe: return new Coat(kind, Fur(0.66f, 0.43f, 0.26f), Fur(0.94f, 0.85f, 0.72f), cream);
                case NpcSpecies.Weasel: return new Coat(kind, dark ? Fur(0.44f, 0.30f, 0.20f) : Fur(0.74f, 0.50f, 0.28f), Fur(0.97f, 0.93f, 0.84f), Fur(0.36f, 0.22f, 0.14f));
                case NpcSpecies.Rabbit: return new Coat(kind, dark ? Fur(0.48f, 0.42f, 0.40f) : Fur(0.78f, 0.66f, 0.50f), Fur(0.96f, 0.92f, 0.85f), Fur(0.42f, 0.32f, 0.26f));
                case NpcSpecies.Otter: return new Coat(kind, Fur(0.48f, 0.34f, 0.24f), Fur(0.86f, 0.76f, 0.62f), Fur(0.32f, 0.22f, 0.16f));
                case NpcSpecies.Bear: return new Coat(kind, dark ? Fur(0.22f, 0.18f, 0.18f) : Fur(0.50f, 0.33f, 0.20f), Fur(0.74f, 0.56f, 0.38f), Fur(0.30f, 0.19f, 0.12f));
                case NpcSpecies.Beaver: return new Coat(kind, Fur(0.50f, 0.32f, 0.19f), Fur(0.75f, 0.57f, 0.39f), Fur(0.27f, 0.20f, 0.17f));
                case NpcSpecies.Hedgehog: return new Coat(kind, Fur(0.80f, 0.62f, 0.44f), Fur(0.94f, 0.83f, 0.66f), Fur(0.38f, 0.26f, 0.18f));
                case NpcSpecies.Cow: case NpcSpecies.Ox: return new Coat(kind, dark ? Fur(0.26f, 0.19f, 0.17f) : Fur(0.64f, 0.38f, 0.22f), Fur(0.90f, 0.72f, 0.64f), Fur(0.94f, 0.90f, 0.82f));
                case NpcSpecies.Walrus: return new Coat(kind, Fur(0.56f, 0.40f, 0.34f), Fur(0.78f, 0.62f, 0.52f), Fur(0.42f, 0.28f, 0.24f));
                case NpcSpecies.Toad: return new Coat(kind, dark ? Fur(0.50f, 0.38f, 0.24f) : Fur(0.45f, 0.54f, 0.28f), Fur(0.88f, 0.84f, 0.62f), Fur(0.31f, 0.33f, 0.17f));
                case NpcSpecies.Mouse: return new Coat(kind, dark ? Fur(0.48f, 0.46f, 0.50f) : Fur(0.70f, 0.56f, 0.44f), Fur(0.94f, 0.88f, 0.80f), Fur(0.92f, 0.64f, 0.62f));
                case NpcSpecies.Squirrel: return new Coat(kind, dark ? Fur(0.50f, 0.48f, 0.50f) : Fur(0.74f, 0.38f, 0.18f), Fur(0.96f, 0.89f, 0.77f), Fur(0.46f, 0.22f, 0.12f));
                case NpcSpecies.Mole: return new Coat(kind, Fur(0.34f, 0.30f, 0.34f), Fur(0.94f, 0.68f, 0.64f), Fur(0.23f, 0.20f, 0.24f));
                case NpcSpecies.Rhino: return new Coat(kind, Fur(0.54f, 0.53f, 0.56f), Fur(0.70f, 0.67f, 0.66f), Fur(0.86f, 0.80f, 0.68f));
                case NpcSpecies.Boar: return new Coat(kind, Fur(0.44f, 0.30f, 0.22f), Fur(0.80f, 0.56f, 0.48f), Fur(0.26f, 0.17f, 0.13f));
                case NpcSpecies.Tiger: return new Coat(kind, Fur(0.92f, 0.54f, 0.20f), Fur(0.98f, 0.92f, 0.82f), soot);
                case NpcSpecies.Raven: return new Coat(kind, Fur(0.16f, 0.16f, 0.22f), Fur(0.27f, 0.27f, 0.36f), Fur(0.12f, 0.12f, 0.16f));
                case NpcSpecies.Falcon: return new Coat(kind, Fur(0.50f, 0.42f, 0.38f), cream, Fur(0.25f, 0.20f, 0.20f));
                case NpcSpecies.Owl: return new Coat(kind, dark ? Fur(0.54f, 0.52f, 0.52f) : Fur(0.70f, 0.53f, 0.37f), Fur(0.97f, 0.92f, 0.82f), Fur(0.42f, 0.30f, 0.22f));
                default: return new Coat(kind, dark ? Fur(0.36f, 0.46f, 0.66f) : Fur(0.62f, 0.44f, 0.28f), cream, Fur(0.92f, 0.86f, 0.74f));
            }
        }

        /// <summary>Gives a look its animal, if it hasn't one yet (see the class comment). key: the character's own name.</summary>
        private static void AnimalFolk(NpcLook L, string key)
        {
            if (L.species != NpcSpecies.Human) return;
            Coat c;
            if (!AnimalCast.TryGetValue(key ?? "", out c))
            {
                int h = StableSeed("animal_" + (key ?? ""));
                int b = L.build == NpcBuild.Slim ? 1 : L.build == NpcBuild.Stout ? 2 : L.build == NpcBuild.Small ? 3 : L.build == NpcBuild.Elder ? 4 : L.build == NpcBuild.Hulking ? 5 : 0;
                NpcSpecies[] from = AnimalsByBuild[b];
                c = StockCoat(from[h % from.Length], h / 13);
            }
            L.species = c.kind;
            L.skin = c.fur;
            L.belly = c.belly;
            L.mark = c.mark;
            L.horn = c.kind == NpcSpecies.Stag ? new Color(0.72f, 0.56f, 0.38f) : new Color(0.90f, 0.84f, 0.70f);
        }
    }
}
