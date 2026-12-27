using System.Collections.Generic;
using PrKit.Seeds;

namespace CareerDay
{
    // The Career Day screen: the kit's options screen with Career Day's options (cd_flags.json: tools/cd_flags_export.py,
    // the website's options supported by the port). A seed is any text, as on the website.
    sealed partial class CdScreen : SeedScreen
    {
        public CdScreen()
        {
            Name = "Career Day";
            Tag = "[cd screen]";
        }

        public override string Title => "Career Day";
        public override string SeedHelp =>
            "The same seed and options make the same game as Career Day's own generator. A: type a seed. Left/right: a new random seed.";
        public override string PresetHelp => "\"Website defaults\" sets every option as Career Day's website starts. Change any on the pages after this one (L/R).";
        public override string FlagsHelp => "A: edit as text (\"free_shops exp_mult:4 ...\"; Ctrl+V pastes).";
        public override string GenerateHelp => "Makes the seed (Career Day's generator, then the port to the Pixel Remaster: under a minute). " +
                                               "Then start a New Game with it.";
        public override string PortNote => "Options marked * work partly in the Pixel Remaster port so far. Every option still goes into Career Day's own seed.";
        public override string RandomSeed() => new System.Random().Next(1, 1_000_000_000).ToString();
        public override bool LooksLikeFlags(string text) => text.Contains(":") || text.Contains("_");

        protected override string SeedLabel(SeedInfo s) => s is CdSeeds.Seed { Room: not "" } r ? $"Archipelago: {r.Room}" : base.SeedLabel(s);

        protected override void OnActiveSeed(SeedInfo seed)
        {
            // Open a named preset with its current options. The saved seed still plays with its original flags.
            if (presetName == "Website defaults" && Defs.Presets.TryGetValue(presetName, out var flags))
                values.Parse(flags);
        }

        // the seed of the day / week, and what the run tools say (CdRun)
        protected override IEnumerable<Row> MoreMainRows() => CdRun.Races.Rows(CdRun.OnTitle, Gen.Running);
        internal void MakeRace(string seed, string flags) => MakeSeed(seed, flags);
        internal void Note(string text, float seconds = 6) => Say(text, seconds);

        // ExtraArgs: the port goes into the seed's own folder (cd_seed.py --port-sub)
        public override (string Name, string Value)[] ExtraArgs() => new[] { ("port-sub", "port"), ("name", Plugin.ModFolder) };

        public override string AppliedText(SeedInfo s, bool fresh) =>
            CdSeeds.RestartNeeded
                ? $"Seed {Lib.Describe(s)} is installed: quit and start the game again, then start a New Game."
                : $"Seed {Lib.Describe(s)} is the game's: start a New Game.";
    }
}
