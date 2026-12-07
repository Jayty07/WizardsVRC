namespace WizardsVRC.EditorTools.WorldData
{
    public static partial class WorldDefaults
    {
        /// <summary>
        /// World data v38, the story pass (the "WizardsVRC Main Story Remaster"): every location is a chapter that opens on
        /// a title card, a recurring cast carries the story from place to place, twelve more bosses speak as you walk
        /// up, the player is asked 21 questions, and six chapters close on the enemy talking over a black screen.
        ///
        /// This is the list the upgrade works from: a quest's save id, and the hash (WorldDataStore.RowsHash) of the
        /// dialogue one of its Talk steps, or its offer, shipped with before the pass. A saved step or offer whose rows
        /// still hash to that is unedited and takes the new rows; anything else has been rewritten and is left alone.
        /// </summary>
        public static readonly uint[,] StoryPassV38 =
        {
            { 2, 0x3F422C21u }, { 5, 0xDA80CF37u }, { 8, 0x0EC011B5u }, { 11, 0x42383F9Au }, { 12, 0xD2451743u }, { 15, 0xBF832EDFu },
            { 16, 0x187FF261u }, { 16, 0x2591F394u }, { 16, 0x934A1208u }, { 17, 0x7C2A563Du }, { 20, 0x6F49C85Cu }, { 22, 0x8044C001u },
            { 23, 0x025C8087u }, { 25, 0x770192AEu }, { 27, 0xC29A57ACu }, { 28, 0x25C63800u }, { 28, 0x3FC84587u }, { 29, 0x71A97C88u },
            { 30, 0xAE3D8661u }, { 32, 0xDE50DEBFu }, { 33, 0x5F26218Fu }, { 34, 0x5EFFA255u }, { 34, 0x8715F104u }, { 35, 0x0E297AC5u },
            { 35, 0x2A15DDD5u }, { 35, 0xF6F4B233u }, { 36, 0x42147786u }, { 38, 0x62865BF9u }, { 41, 0x9B0802CDu }, { 43, 0x1E53DD78u },
            { 44, 0xA9053418u }, { 45, 0x27A1133Cu }, { 47, 0xF1656E72u }, { 48, 0x8BBBCC9Eu }, { 51, 0x74997B6Cu }, { 52, 0x7975353Cu },
            { 53, 0x0C24E123u }, { 55, 0xD73E9278u }, { 56, 0xBF4C1BD7u }, { 59, 0x0BA075A4u }, { 59, 0xFD2D3AFAu }, { 60, 0x53FBE1E6u },
            { 61, 0x8598F208u }, { 63, 0xDEF6A71Fu }, { 64, 0x39C697EDu }, { 64, 0xF2C19651u }, { 67, 0x6625F4D3u }, { 76, 0x5E6A09A5u },
            { 76, 0x7E2909DFu }, { 77, 0xB07CF062u }, { 130, 0x2C014C86u }, { 130, 0x73E21260u }, { 132, 0xE0A4DAF5u }, { 133, 0x00A43D34u },
            { 136, 0xFBC0E6C4u }, { 137, 0x0D5D6D8Cu }, { 139, 0xDED84A9Bu }, { 140, 0x43238E58u }, { 141, 0xC36114C9u }, { 144, 0x0886C9FCu },
            { 145, 0x822BE8F6u }, { 148, 0x03553589u }, { 149, 0xE7FA89C0u }, { 150, 0x97B9FBFCu }, { 152, 0xEC67D9A6u }, { 153, 0x1314CE0Au },
            { 157, 0x61EA6AFCu }, { 161, 0xDA38AC8Eu },
        };

        /// <summary>Enemy voices the pass adds, who bring in the Dominion's dialogue music wherever they speak.</summary>
        public static readonly string[] StoryPassVoices = { "Grand General Ysolde Varkas", "The Quiet Colonel", "A Quiet Voice", "Admiral Rhessa Kell" };
    }
}
