using System;
using System.Globalization;
using System.IO;
using System.Linq;
using PrKit;
using PrKit.Events;
using PrKit.Seeds;
using Last.Management;

namespace CareerDay
{
    // Harness commands (headless test runs):
    //   cd                        the generator, the seed library, the installed seed and the event host
    //   cdgen SEED [FLAGS...]     make a seed in game (answers at once; FLAGS: the screen's flag string, default
    //                             the website's) and install it as the screen does; `cd` reports it made or the error
    static class CdHarness
    {
        static string genId, genState = "none yet";
        static float genStarted;

        internal static void Register()
        {
            Harness.Register("cd", _ => Status(), "cd: Career Day's generator, seeds, installed seed and event host");
            Harness.Register("pad", _ => Pad(),
                "pad: the gamepad focus setting (kit PadFocus) and whether the installed seed still has a map_script folder");
            Harness.Register("track", Track, "track [open|text|close|menu]: the Track pages (open: as the field menu's pick; text: each page's rows, dim ones marked -)");
            Harness.Register("cdgen", Gen, "cdgen SEED [FLAGS...]: make a Career Day seed in game and install it (answers at once); `cd` reports it");
            Harness.Register("cdbgm", Bgm, "cdbgm [volume]: the playing track and mixer volume, optionally set the test mixer's gain");
        }

        static string Bgm(string[] args)
        {
            var audio = AudioManager.Instance;
            if (audio == null) return "cdbgm: no audio manager";
            const AudioManager.SeadCategory category = AudioManager.SeadCategory.BGM;
            if (args.Length == 1 && TestRun.Running && float.TryParse(args[0], NumberStyles.Float, CultureInfo.InvariantCulture, out float gain))
                audio.SetVolume(category, Math.Clamp(gain, 0, 1), 0);
            float mixer = audio.seadCategory?[audio.GetSeadCategory(category)]?.Volume ?? -1;
            return FormattableString.Invariant($"cdbgm: {audio.GetPlayingBgmId(0)}; mixer {mixer:0.00}; playing {audio.IsPlaying(BgmChannel.Primary)}");
        }

        static string Status()
        {
            var (py, script, err) = CdSeeds.Gen.Resolve();
            return $"cd: game data {(CdSeeds.Setup.Done ? "made" : "missing: " + (CdSeeds.Setup.Error ?? "not set up"))}; " +
                   $"generator {(err ?? Path.GetFileName(script))}{(CdSeeds.Gen.EmbeddedDir() != null ? " (in process)" : "")}; " +
                   $"seeds {CdSeeds.Lib.Count()}, active {CdSeeds.Lib.Describe(CdSeeds.Lib.Active)}; " +
                   $"started with {(CdSeeds.Started == "" ? "none" : CdSeeds.Started)}, installed {(CdSeeds.Installed == "" ? "none" : CdSeeds.Installed)}" +
                   $"{(CdSeeds.RestartNeeded ? " (restart needed)" : "")}; save list {ModSaves.CurrentList()} ({ModSaves.CountSaves(ModSaves.CurrentList())} saves); event host: {SnesEventHost.State}; cdgen: {GenState()}";
        }

        static string Pad()
        {
            var scripts = Path.Combine(MagiciteDir.FolderPath(Plugin.ModFolder), "map_script");
            return "pad: gamepads without window focus: " + PadFocus.State + "; map_script installed: " + Directory.Exists(scripts);
        }

        static string Track(string[] a)
        {
            var what = a.Length > 0 ? a[0] : "text";
            switch (what)
            {
                case "open": return FieldMenuEntry.OpenByLabel("Track") + $"; {PortTrack.State}; " + Plugin.Screen.ListText();
                case "close": Plugin.Screen?.Show(false); return "track closed";
                case "menu": return $"field menu: {FieldMenuEntry.LastEntries} entries, ours [{FieldMenuEntry.LastAdded}]";
                default: return $"track: {(Plugin.Screen?.Listing == true ? "open" : "closed")}; {PortTrack.State}; " + Plugin.Screen?.ListText();
            }
        }

        static string GenState() => genId != null ? $"generating {genId} ({UnityEngine.Time.realtimeSinceStartup - genStarted:0} s)" : genState;

        static string Gen(string[] a)
        {
            if (genId != null) return "error: a seed is being made (" + GenState() + ")";
            if (Plugin.FlagDefs == null) return "error: no cd_flags.json";
            var seed = a.Length > 0 ? a[0] : "20261213";
            var flags = a.Length > 1 ? string.Join(" ", a.Skip(1)) : Plugin.FlagDefs.Presets.Values.FirstOrDefault() ?? "";
            var id = SeedLibrary.NewId(seed) + "-test";
            var err = CdSeeds.Gen.Start(seed, flags, CdSeeds.Lib.DirFor(id), ("port-sub", "port"), ("name", Plugin.ModFolder));
            if (err != null) { genState = "error: " + err; return genState; }
            genId = id;
            genStarted = UnityEngine.Time.realtimeSinceStartup;
            return $"generating {id}; `cd` reports when it is done";
        }

        // each frame: the seed cdgen started, once made: loaded and installed
        internal static void Update()
        {
            if (genId == null || !CdSeeds.Gen.TakeResult(out bool ok, out string error, out string dir)) return;
            genId = null;
            try
            {
                if (!ok) { genState = $"error: {error}"; return; }
                var s = CdSeeds.Lib.Load(Path.GetFileName(dir));
                if (s == null) { genState = "error: the seed was made but can't be read (no port?)"; return; }
                var aerr = CdSeeds.Lib.Apply(s);
                genState = aerr != null ? "error: apply: " + aerr
                    : $"seed {s.SeedText} ({s.Hash}) made in {s.Seconds:0.0} s (generator + port) / {CdSeeds.Gen.Seconds:0.0} s; installed {CdSeeds.Installed}";
            }
            catch (Exception e) { genState = $"error: {e.GetType().Name}: {e.Message}"; }
            finally { Kit.Info("[cd] cdgen: " + genState); }
        }
    }
}
