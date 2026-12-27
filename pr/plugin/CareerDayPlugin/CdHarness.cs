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
    //   cdroom ...                an Archipelago room (CdRoomHarness.cs)
    //   cdpractice ...            practice mode's places and boss refights; the rest of the run tools: the kit's `seedrun`
    static class CdHarness
    {
        static readonly HarnessSeedGen Maker = new HarnessSeedGen
        {
            Tag = "[cd]", Command = "cdgen", Gen = CdSeeds.Gen, Lib = CdSeeds.Lib, Unreadable = " (no port?)",
            Made = s => $"seed {s.SeedText} ({s.Hash}) made in {s.Seconds:0.0} s (generator + port) / {CdSeeds.Gen.Seconds:0.0} s; installed {CdSeeds.Installed}",
        };

        internal static void Register()
        {
            Harness.Register("cd", _ => Status(), "cd: Career Day's generator, seeds, installed seed and event host");
            Harness.Register("pad", _ => Pad(),
                "pad: the gamepad focus setting (kit PadFocus) and whether the installed seed still has a map_script folder");
            Harness.Register("track", Track, "track [open|text|close|menu]: the Track pages (open: as the field menu's pick; text: each page's rows, dim ones marked -)");
            Harness.Register("cdgen", Gen, "cdgen SEED [FLAGS...]: make a Career Day seed in game and install it (answers at once); `cd` reports it");
            CdRoomHarness.Register();
            Harness.Register("cdpractice", Practice, "cdpractice places [n]|warp <name>|fight <party>|won <party>|name <party>|state: practice mode's lists (won: as if that party was just beaten)");
            new RunHarness { Timer = CdRun.Timer, Tracker = CdRun.Tracker, Reset = CdRun.Reset, Pages = CdRun.Pages, Races = CdRun.Races, Dir = () => Plugin.Data.Root }.Register();
            Harness.Register("cdbgm", Bgm, "cdbgm [volume]: the playing track and mixer volume, optionally set the test mixer's gain");
        }

        static string Practice(string[] a)
        {
            var what = a.Length > 0 ? a[0] : "state";
            var rest = string.Join(" ", a.Skip(1));
            switch (what)
            {
                case "places":
                    var places = CdRun.Places().ToList();
                    if (rest != "")
                        return int.TryParse(rest, out int n) && n < places.Count ? $"cdpractice place {n}: {places[n].Name} map {places[n].Map} known {places[n].Known}" : "cdpractice: no such place";
                    return $"cdpractice: {places.Count(p => p.Known)} of {places.Count} places known, {CdRun.BossCount} bosses; unknown: {string.Join(", ", places.Where(p => !p.Known).Select(p => p.Name))}";
                case "warp": return CdRun.TestWarp(rest) ? "cdpractice: warp asked" : "error: no place " + rest;
                case "fight": CdRun.TestFight(int.Parse(rest)); return "cdpractice: fight asked";
                case "won": CdRun.Win(int.Parse(rest)); return "cdpractice: won " + (CdRun.BossName(int.Parse(rest)) ?? "no boss");
                case "name": return "cdpractice: " + (CdRun.BossName(int.Parse(rest)) ?? "no boss");
                default: return $"cdpractice: on {CdRun.Practice.On}, done {CdRun.Practice.Done}, waiting {CdRun.Practice.PendingName ?? "none"}; map {MapScripts.MapId}; {RunTimer.MainState()}";
            }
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
                   $"{(CdSeeds.RestartNeeded ? " (restart needed)" : "")}; save list {ModSaves.CurrentList()} ({ModSaves.CountSaves(ModSaves.CurrentList())} saves); event host: {SnesEventHost.State}; cdgen: {Maker.State}";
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

        static string Gen(string[] a)
        {
            if (Maker.Busy is string busy) return busy;
            if (Plugin.FlagDefs == null) return "error: no cd_flags.json";
            var seed = a.Length > 0 ? a[0] : "20261213";
            var flags = a.Length > 1 ? string.Join(" ", a.Skip(1)) : Plugin.FlagDefs.Presets.Values.FirstOrDefault() ?? "";
            return Maker.Start(seed, flags, null, "cd", ("port-sub", "port"), ("name", Plugin.ModFolder));
        }

        // each frame: the seed cdgen started, once made: loaded and installed
        internal static void Update() => Maker.Update();
    }
}
