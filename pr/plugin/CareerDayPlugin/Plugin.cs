using System;
using System.IO;
using BepInEx;
using BepInEx.Unity.IL2CPP;
using HarmonyLib;
using PrKit;
using PrKit.Events;
using PrKit.Seeds;
using UnityEngine;

namespace CareerDay
{
    // Career Day (the FF V open-world randomizer, github.com/caerulius/FFVCareerDay, MIT) on FINAL FANTASY V Pixel
    // Remaster: seeds made in the game by Career Day's own generator and ported with no ROM (tools/cd_seed.py, the
    // bundle tools/cd_bundle.py), played on the kit's hosts (FeatureHost: the event VM, KIT:learn/get, SNES ATB).
    //   build + install on the PC:  .venv/Scripts/python tools/kit.py deploy cd --pc
    //   player zip:                 .venv/Scripts/python tools/kit.py package cd
    [BepInPlugin(Guid, "Career Day for FINAL FANTASY V Pixel Remaster", Version)]
    public class Plugin : BasePlugin
    {
        public const string Guid = "prmod.cd";
        public const string Version = "0.1.13";
        public const string ModFolder = "CareerDay";   // its Magicite folder and its data folder (BepInEx/CareerDay)
        internal static FeatureHost Features;
        internal static ModDataDir Data;
        internal static FlagSet FlagDefs;
        internal static CdScreen Screen;

        public override void Load()
        {
            Kit.Init(Log, "Career Day");
            // built against FINAL FANTASY V's code: in another PR it stays off
            if (!Game.Require(PrGame.FF5)) return;
            var folder = Path.GetDirectoryName(typeof(Plugin).Assembly.Location) ?? ".";
            Data = new ModDataDir(ModFolder, "[cd]");
            Directory.CreateDirectory(Data.Root);
            CdSeeds.Gen.PythonSetting = Config.Bind("Generator", "Python", "",
                "python.exe for the seed generator. Empty: the bundled one (BepInEx/CareerDay/generator/python), else ProjectDir's pr/.venv.").Value.Trim();
            CdSeeds.Gen.ScriptSetting = Config.Bind("Generator", "Script", "",
                "cd_seed.py. Empty: the bundled one (generator/tools), else ProjectDir's pr/tools.").Value.Trim();
            CdSeeds.Gen.ProjectDir = Config.Bind("Generator", "ProjectDir", "",
                "The ff6-mod project folder, for a development PC without the bundle.").Value.Trim();
            CdSeeds.Lib.Keep = Config.Bind("Seeds", "Keep", 10, "How many generated seeds to keep.").Value;
            CdSeeds.Setup.Data = Data;
            CdSeeds.Init();                // set up the game's data and update the selected seed before starting the hosts
            var harmony = new Harmony(Guid);
            // Career Day begins after the Tycoon Meteor rescue and the party's first meeting with Galuf.
            NativeStoryFlags.Add(harmony, 0, 2, 0x132);
            NativeStoryFlags.Add(harmony, 0, 3, 0x010);
            NativeStoryFlags.Add(harmony, 0, 4, 0x010);
            // The approach, lookout scenes and Faris recruitment at the Pirates' Hideout are also complete.
            NativeStoryFlags.Add(harmony, 0, 7, 0x015);
            NativeStoryFlags.Add(harmony, 0, 8, 0x013);
            NativeStoryFlags.Add(harmony, 0, 9, 0x014);
            NativeStoryFlags.Add(harmony, 0, 10, 0x11C);
            NativeStoryFlags.Add(harmony, 0, 12, 0x015);
            // Career Day's own saves, apart from the game's own and other mods' (PrKit/ModSaves.cs)
            ModSaves.Apply(harmony, ModFolder);
            // the installed seed's port on the kit's hosts; one controller, one input on the Steam Deck; test runs.
            // The port is ours: our kit copy hosts it, not another kit plugin's that loaded first (PortClaim).
            PortClaim.Own(ModFolder);
            Features = new FeatureHost(Config, harmony);
            Features.Add(new SingleGamepad());
            Features.ApplyAll();
            try
            {
                FlagDefs = FlagSet.Load(File.ReadAllText(Path.Combine(folder, "cd_flags.json")));
            }
            catch (Exception e)
            {
                Kit.Error($"[cd] can't read cd_flags.json: {e.Message}; the Career Day screen is off");
            }
            if (FlagDefs != null)
            {
                Screen = new CdScreen { Defs = FlagDefs, Lib = CdSeeds.Lib, Gen = CdSeeds.Gen, ModOn = () => true };
                PadInput.Tag = "[cd]";
                PadInput.Patch(harmony);
                TitleMenuEntry.Label = "Career Day";
                TitleMenuEntry.Tag = "[cd]";
                TitleMenuEntry.Open = () => Screen.Show(true);
                TitleMenuEntry.Chosen = id =>
                {
                    if (id == Last.Defaine.TitleCommandId.NewGame && CdSeeds.RestartNeeded)
                        Kit.Warn($"[cd] New Game with seed {CdSeeds.Started} still running; seed {CdSeeds.Installed} needs a restart");
                };
                TitleMenuEntry.Patch(harmony);
                // Track in the field menu: the seed's key items, locks, worlds and checks (the kit's PortTrack pages)
                FieldMenuEntry.Tag = "[cd]";
                FieldMenuEntry.Add(harmony, "Track", OpenTrack, () => PrKit.Events.SnesEventHost.Hosting);
            }
            PrKit.Events.RoomBackdrops.Add(13, Path.Combine(Data.Root, "backdrops", "snes_013.png"));
            // The WarpShard's dedicated room uses the SNES starfield and star sprites.
            PrKit.Events.RoomBackdrops.Add(510, Path.Combine(Data.Root, "backdrops", "snes_510.png"));
            // its warp stars (SNES NPC slots 2-10: the three over the arrival, the cross of five, one shown later) twinkle in
            // the SNES's two pictures
            for (int star = 2; star <= 10; star++)
                PrKit.Events.RoomBackdrops.AddActor(harmony, 510, star, Path.Combine(Data.Root, "backdrops", "snes_510_star.png"), 0.2f);
            CdHarness.Register();
            var (py, script, err) = CdSeeds.Gen.Resolve();
            Kit.Info($"[cd] Career Day {Version}: {FlagDefs?.Flags.Count ?? 0} options; generator: {err ?? $"{py} {script}"}");
            AddComponent<CareerDayRunner>();
        }

        // the Track pages: the kit's (Progress, Key Items, Worlds, Checks), then the seed in play
        internal static void OpenTrack()
        {
            var pages = new System.Collections.Generic.List<SeedScreen.ListPage>();
            foreach (var p in PrKit.Events.PortTrack.Pages())
            {
                var rows = p.Rows;
                pages.Add(new SeedScreen.ListPage { Title = p.Title, Rows = () => rows().ConvertAll(r =>
                    new SeedScreen.Row { Label = r.Label, Value = r.Value, Help = r.Help, Header = r.Header, Disabled = r.Dim }) });
            }
            pages.Add(new SeedScreen.ListPage { Title = "Seed", Rows = SeedRows });
            Screen.ShowPages("Career Day: Track", pages);
        }

        static System.Collections.Generic.List<SeedScreen.Row> SeedRows()
        {
            var s = CdSeeds.Lib.Active;
            var rows = new System.Collections.Generic.List<SeedScreen.Row>();
            if (s == null) { rows.Add(new SeedScreen.Row { Label = "No seed", Disabled = true }); return rows; }
            rows.Add(new SeedScreen.Row { Label = "Seed", Value = s.SeedText });
            rows.Add(new SeedScreen.Row { Label = "Hash", Value = s.Hash ?? "" });
            rows.Add(new SeedScreen.Row { Label = "Options", Value = s.Flags ?? "", Help = s.Flags ?? "" });
            rows.Add(new SeedScreen.Row { Label = "Made", Value = s.Created ?? "" });
            return rows;
        }
    }

    // Unity calls this every frame; it ticks the features. Every plugin needs its own runner class
    // with its own name: IL2CPP registers injected classes by name, two of one name would clash.
    public class CareerDayRunner : MonoBehaviour
    {
        public CareerDayRunner(IntPtr ptr) : base(ptr) { }

        void Update()
        {
            try
            {
                Plugin.Features?.Update();
                if (Plugin.Screen != null && Plugin.Screen.Active) { Plugin.Screen.Poll(); Plugin.Screen.Update(); }
                CdHarness.Update();
            }
            catch (Exception e) { Hooks.WarnOnce("cd-update", e); }
        }

        void OnGUI()
        {
            Plugin.Features?.OnGUI();
            if (Plugin.Screen == null || !Plugin.Screen.Active) return;
            try { Plugin.Screen.Draw(); }
            catch (Exception e) { Hooks.WarnOnce("cd-draw", e); }
        }
    }
}
