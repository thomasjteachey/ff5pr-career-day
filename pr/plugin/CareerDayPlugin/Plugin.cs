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
        public const string Version = "0.1.24";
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
            // (the PR scenario flags for the opening scenes Career Day starts after come with the port's package:
            // the kit's data/snes_native_flags.json, read by NativeStoryFlags)
            // Career Day's own saves, apart from the game's own and other mods' (PrKit/ModSaves.cs)
            ModSaves.Apply(harmony, ModFolder);
            // the installed seed's port on the kit's hosts; one controller, one input on the Steam Deck; test runs.
            // The port is ours: our kit copy hosts it, not another kit plugin's that loaded first (PortClaim).
            PortClaim.Own(ModFolder);
            SnesEventRunner.EventBegan += GhidoPassages.Bind;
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
                Screen = new CdScreen { Defs = FlagDefs, Lib = CdSeeds.Lib, Gen = CdSeeds.Gen, ModOn = () => true, Timer = CdRun.Timer };
                PadInput.Tag = "[cd]";
                PadInput.Patch(harmony);
                TitleMenuEntry.Label = "Career Day";
                TitleMenuEntry.Tag = "[cd]";
                TitleMenuEntry.Open = () => Screen.Show(true);
                TitleMenuEntry.Chosen = id =>
                {
                    CdRun.Timer.Chosen(id);
                    if (id == Last.Defaine.TitleCommandId.NewGame && CdSeeds.RestartNeeded)
                        Kit.Warn($"[cd] New Game with seed {CdSeeds.Started} still running; seed {CdSeeds.Installed} needs a restart");
                    if (id == Last.Defaine.TitleCommandId.NewGame && CdSeeds.Updating)
                        Kit.Warn($"[cd] New Game while seed {CdSeeds.Installed}'s port is still being updated: it plays the older port");
                };
                TitleMenuEntry.Patch(harmony);
                CdRun.Init(harmony, Config, folder);   // the run timer, tracker, summary, soft reset and practice mode
                // Track in the field menu: the seed's key items, locks, worlds and checks (the kit's PortTrack pages), and the run's
                FieldMenuEntry.Tag = "[cd]";
                FieldMenuEntry.Add(harmony, "Track", OpenTrack, () => PrKit.Events.SnesEventHost.Hosting);
            }
            // the rooms the remaster doesn't have, as the SNES draws them: the opening's (13), the ending's desert (118) and
            // starfield (511), the WarpShard's (510: the same starfield)
            string backdrops = Path.Combine(Data.Root, "backdrops");
            PrKit.Events.RoomBackdrops.AddFolder(backdrops);
            PrKit.Events.RoomBackdrops.Add(511, Path.Combine(backdrops, "snes_510.png"));
            // the WarpShard's warp stars (SNES NPC slots 2-10: the three over the arrival, the cross of five, one shown later) twinkle in
            // the SNES's two pictures
            for (int star = 2; star <= 10; star++)
                PrKit.Events.RoomBackdrops.AddActor(harmony, 510, star, Path.Combine(backdrops, "snes_510_star.png"), 0.2f);
            CdComfort.Apply(harmony, Config);
            CdMapPlaces.Apply(harmony);
            CdRoom.Init(Config, harmony);
            CdHarness.Register();
            var (py, script, err) = CdSeeds.Gen.Resolve();
            Kit.Info($"[cd] Career Day {Version}: {FlagDefs?.Flags.Count ?? 0} options; generator: {err ?? $"{py} {script}"}");
            AddComponent<CareerDayRunner>();
        }

        // the Track pages: the kit's (Progress, Key Items, Worlds, Checks), then the seed in play, then the run's (CdRun)
        internal static void OpenTrack()
        {
            var pages = TrackPages.Port();
            if (CdRoom.Active) pages.Add(CdScreen.RoomTrack());
            pages.Add(TrackPages.Seed(CdSeeds.Lib));
            pages.AddRange(CdRun.Pages.All());
            Screen.ShowPages("Career Day: Track", pages);
        }
    }

    // Unity calls this every frame; it ticks the features. Every plugin needs its own runner class
    // with its own name: IL2CPP registers injected classes by name, two of one name would clash.
    public class CareerDayRunner : MonoBehaviour
    {
        public CareerDayRunner(IntPtr ptr) : base(ptr) { }

        static SnesEventPackage bound;

        static void BindEvents()
        {
            var package = SnesEventRunner.Package;
            if (package == bound) return;
            bound = package;
            if (package == null) return;

            // Use the game's Event state for the whole scene. Otherwise held input
            // can walk the party away from the position the script restores.
            // Apply on load so existing seeds get the same behavior as new ones.
            SnesEventRunner.Dialect.EventState = true;
            BindTycoonGate(package);
        }

        // Tycoon's southbound step is also a floor transition. Starting the portcullis
        // after the seed event lets a held direction move onto the closed gate's layer.
        // Give the native action the step and let the kit run the seed flags afterwards.
        static void BindTycoonGate(SnesEventPackage package)
        {
            if (!package.Maps.TryGetValue(72, out var map)) return;
            var room = map.PrRooms.Find(r => r.Id == 70);
            if (room == null) return;
            for (int tile = 154; tile <= 156; tile++)
            {
                if (!room.Shows.TryGetValue(tile, out var show) || show.Script != "sc_map_20050_gate_2" ||
                    !show.Events.SetEquals(new[] { 686 })) continue;
                room.Gates[tile] = show.Events;
                room.Shows.Remove(tile);
                // The guard and his interaction object still need the room script
                // when their conversation calls the same opening event.
                room.Shows.TryAdd(101, show);
                room.Shows.TryAdd(163, show);
            }
        }

        void Update()
        {
            try
            {
                Plugin.Features?.Update();
                BindEvents();
                CdSeeds.Update();
                if (Plugin.Screen != null) CdRun.Update();
                if (Plugin.Screen != null && Plugin.Screen.Active) { Plugin.Screen.Poll(); Plugin.Screen.PollJoin(); Plugin.Screen.Update(); }
                CdRoom.Update();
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
