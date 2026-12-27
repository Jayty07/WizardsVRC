using UdonSharp;
using UdonSharpEditor;
using UnityEngine;

namespace WizardsVRC.EditorTools
{
    public static partial class WizardsVRCSceneBuilder
    {
        /// <summary>Fabled Hydra: the book, a page to turn, what stands up in it (a castle; a knight; a hydra, all on pins), the worm, a paper dart, and a much thicker book.</summary>
        private static UdonSharpBehaviour BuildFabledHydra(Transform root, SpellFilm s)
        {
            var library = Child(root, "World", Vector3.zero);
            var b = UdonSharpUndo.AddComponent<FabledHydra>(root.gameObject);
            b.world = library.gameObject;
            b.book = Puppet(library, s, "Book", 2994); b.left = Joint(b.book, "Left"); b.right = Joint(b.book, "Right");
            b.leaf = Puppet(library, s, "Leaf"); b.bends = Joints(b.leaf, "Leaf", 4);
            b.castle = Puppet(library, s, "Castle"); b.layers = Joints(b.castle, "Layer", 3);
            b.hydra = Puppet(library, s, "Hydra"); b.necks = Joints(b.hydra, "Neck", FabledHydra.HEADS * 4); b.heads = Joints(b.hydra, "Head", FabledHydra.HEADS); b.jaws = Joints(b.hydra, "Jaw", FabledHydra.HEADS); b.tail = Joints(b.hydra, "Tail", 3);
            b.knight = Puppet(library, s, "Knight"); b.sword = Joint(b.knight, "Sword"); b.snipped = Thing(library, s, "Snipped", "Snipped");
            b.worm = Puppet(library, s, "Worm"); b.rings = Joints(b.worm, "Ring", 5); b.wormJaw = Joint(b.worm, "Jaw");
            b.plane = Thing(library, s, "Plane", "Plane"); b.tome = Puppet(library, s, "Tome"); b.halfL = Joint(b.tome, "HalfL"); b.halfR = Joint(b.tome, "HalfR"); b.halfL.localPosition -= Vector3.right * 0.8f; b.halfR.localPosition += Vector3.right * 0.8f;
            Color cream = Hue("#fbf1d6"), tan = Hue("#e2cda4"), green = Hue("#5fb48f"), gold = Hue("#ffd45c");
            b.dust = Fx(library, "Dust", Vector3.zero, "smoke size .3 .65 grow 2 life .5 1.1 speed .4 1.3 up .15 spin 35 ball .2 solid .9 alpha .65 most 70", tan, cream);
            b.scraps = Fx(library, "Scraps", Vector3.zero, "page size .05 .13 life .7 1.4 speed .8 2.4 gravity .25 waver .5 spin 240 ball .15 solid 1 most 70", cream, green);
            b.crumbs = Fx(library, "Crumbs", Vector3.zero, "crumb size .03 .07 life .4 .8 speed .8 1.9 gravity .8 spin 220 ball .08 solid 1 most 40", cream, tan);
            b.bangs = Fx(library, "Bangs", Vector3.zero, "bang size .22 .28 life .4 .55 speed .1 .2 up .3 ball .02 solid .95 most 4", gold, Color.white);
            b.stars = Fx(library, "Stars", Vector3.zero, "star size .13 .20 life .35 .6 speed 0 .1 spin 80 ball .02 solid .95 most 20", gold, cream);
            b.words = Fx(library, "Words", Vector3.zero, "dot size .03 .05 life .5 .8 speed .2 .5 up .3 ball .05 solid .9 most 10", tan, cream);
            b.fx = Speaker(library); b.air = Speaker(library);
            b.thump = Heard(s, "Thump"); b.page = Heard(s, "Page"); b.fwip = Heard(s, "Fwip"); b.fwips = Heard(s, "Fwips"); b.pop = Heard(s, "Pop"); b.ahem = Heard(s, "Ahem"); b.tale = Heard(s, "Tale"); b.snip = Heard(s, "Snip"); b.eek = Heard(s, "Eek"); b.chomp = Heard(s, "Chomp"); b.roar = Heard(s, "Roar"); b.fold = Heard(s, "Fold"); b.fly = Heard(s, "Fly"); b.bites = Heard(s, "Bites"); b.slam = Heard(s, "Slam"); b.creak = Heard(s, "Creak"); b.burp = Heard(s, "Burp"); b.clink = Heard(s, "Clink");
            library.gameObject.SetActive(false);
            s.star = b.hydra; s.pose = null; s.moment = 0f; s.turn = 16f;
            return b;
        }
    }
}
