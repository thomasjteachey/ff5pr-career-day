using System;
using System.IO;
using System.Text.Json;
using System.Threading.Tasks;
using PrKit;
using PrKit.Seeds;

namespace CareerDay
{
    // Career Day's seeds made in game (BepInEx/CareerDay/seeds/<id>/, tools/cd_seed.py: Career Day's own generator,
    // then the ROM-free port of its patch into the seed's port/ folder) on the kit's seed library. A seed's port is a
    // whole Magicite folder (tables, text, map scripts, the event VM's package, combat.json): applying one copies it
    // over the CareerDay Magicite folder. At the title screen the game takes it in at once (the kit's LivePort:
    // Magicite's registry, the tables and texts, the event VM); elsewhere, or if that fails, at its next start.
    static class CdSeeds
    {
        public const string Marker = "cd_installed.txt";   // in the Magicite folder: the seed id its port came from
        const string PortVersion = "cd_port_version.txt";
        const string CurrentVersion = "19";   // tools/cd_basedata.py PORT_VERSION (tests/test_cd.py checks they match)

        public sealed class Seed : SeedInfo
        {
            public string Port = "port";                  // the port's folder, in the seed's folder
            public string Room = "";                      // the slot it was made for in an Archipelago room
        }

        internal static readonly SeedGenerator Gen = new SeedGenerator
        {
            Tag = "cd", Script = "cd_seed.py", SeedJson = "cd_seed.json", BundleDir = () => Plugin.Data?.Generator ?? "",
            InProcess = true,   // the bundle's Python DLL in the game: the player zip has no python.exe (EmbeddedPython)
        };

        // a player's install: the PR files the port reads, made from this game on its first start (tools/cd_gamedata.py
        // with the bundled Python; the zip carries none of them)
        internal static readonly GameData Setup = new GameData
        {
            Tag = "[cd]", Title = "Career Day", Script = "cd_gamedata.py", MagiciteFolder = Plugin.ModFolder, Generator = Gen,
            Info = msg => Kit.Info(msg), Fail = msg => Kit.Error(msg),
        };

        internal static readonly SeedLibrary Lib = new SeedLibrary
        {
            Tag = "[cd]", TestTag = "[cd test]", JsonName = "cd_seed.json",
            Root = () => Plugin.Data.Seeds, BaselineDir = () => Plugin.Data.Baseline,
            ModDir = () => MagiciteDir.FolderPath(Plugin.ModFolder),
            Parse = Parse,
            // no live switching: a seed's port goes in whole (Install), so the library neither syncs files at start nor
            // brings a save's seed back on load (that would swap the port under a running game)
            ModOn = () => false,
            AfterApply = Install,
            // each seed its own saves: a save's jobs, key items and checks only fit the seed it was made on. The list
            // follows the port the game plays, not one waiting for a restart. Saves from before the lists (0.1.18 and
            // older kept one for all seeds) go to the seed that was installed then.
            SavesPerSeed = true,
            Playing = () => Started,
            UnrecordedSaves = () => Started != "" ? Started : Lib.Active?.Id,
        };

        // the seed whose port the game plays ("" none: started with it, or taken in live), and the one installed (the
        // same unless a restart is still needed)
        public static string Started { get; private set; } = "";
        public static string Installed => ReadMarker();
        public static bool RestartNeeded => Installed != Started;

        public static void Init()
        {
            string installed = ReadMarker();
            Setup.EnsureSetUp();
            DropOldScripts();
            Started = ReadMarker();
            Lib.Init();
            // Refreshing the extracted game data can replace the Magicite folder and its marker.
            string seedId = Started != "" ? Started : installed;
            if (seedId == "") seedId = Lib.Active?.Id ?? "";
            // A port from an older Career Day: one already re-ported goes in now (a copy); otherwise the generator
            // re-ports it in the background from the title screen on (up to two minutes), and Update takes it in there.
            // Until then the game plays the older port.
            if (seedId != "" && Setup.Done && !CurrentPort(MagiciteDir.FolderPath(Plugin.ModFolder)))
            {
                try
                {
                    if (Lib.Load(seedId) is Seed seed)
                    {
                        if (ReadyPort(seed) != null)
                        {
                            Install(seed);
                            Started = ReadMarker();
                        }
                        else StartUpdate(seed);
                    }
                }
                catch (Exception e) { Kit.Error($"[cd] the installed seed could not be updated: {e.Message}"); }
            }
            Kit.Info($"[cd] started with {(Started == "" ? "no seed" : "seed " + Started)}; library active: {Lib.Describe(Lib.Active)}");
        }

        static string ReadMarker()
        {
            try
            {
                var f = Path.Combine(MagiciteDir.FolderPath(Plugin.ModFolder), Marker);
                return File.Exists(f) ? File.ReadAllText(f).Trim() : "";
            }
            catch { return ""; }
        }

        static SeedInfo Parse(string id, string dir)
        {
            using var doc = JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, "cd_seed.json")));
            var r = doc.RootElement;
            var s = new Seed { Id = id, Dir = dir };
            SeedLibrary.ReadCommon(s, r);
            if (r.TryGetProperty("port", out var p) && p.ValueKind == JsonValueKind.String) s.Port = p.GetString();
            if (r.TryGetProperty("archipelago", out var room) && room.TryGetProperty("slot", out var slot)) s.Room = slot.GetString();
            return Directory.Exists(Path.Combine(dir, s.Port)) ? s : null;   // a seed without its port can't be played
        }

        // the seed's port over the Magicite folder (null: the folder goes, the game's own data at the next start)
        static void Install(SeedInfo info)
        {
            var target = MagiciteDir.FolderPath(Plugin.ModFolder);
            var source = info is Seed seed ? PortFor(seed) : null;
            bool live = LivePort.Possible && Plugin.Features != null;
            if (live) LivePort.Before(target);
            var staging = target + ".new";
            if (Directory.Exists(staging)) Directory.Delete(staging, true);
            if (info is Seed s)
            {
                Copy(source, staging);
                File.WriteAllText(Path.Combine(staging, Marker), s.Id);
            }
            if (Directory.Exists(target)) Directory.Delete(target, true);
            if (Directory.Exists(staging)) Directory.Move(staging, target);
            if (live)
            {
                var error = LivePort.After(Plugin.Features, target, Path.Combine(Plugin.Data.Generator, "vanilla"));
                if (error == null) Started = Installed;
                else Kit.Warn($"[cd] seed not taken in without a restart: {error}");
            }
            Kit.Info($"[cd] installed {(info == null ? "no seed" : "seed " + info.Id)} in {target}; " +
                     (RestartNeeded ? "it takes hold at the next start" : live ? "the game plays it now" : "the game started with it"));
        }

        static Task<string> updating;
        static Seed updatingSeed;

        // a seed's port being made again for this Career Day, or about to be (StartUpdate)
        public static bool Updating => updatingSeed != null;

        // Only noted here: Update starts the work once the title screen is up, as a seed made there is. The generator's
        // Python runs in the game's process and sets its working folder; while the game was still starting, that closed
        // it without an error line (2026-12-26 and 2027-01-01, every start with an older seed).
        static void StartUpdate(Seed seed)
        {
            updatingSeed = seed;
            Kit.Info($"[cd] seed {seed.Id}'s port is from an older Career Day: to be ported again at the title screen");
        }

        // every frame (CareerDayRunner), at the title screen: an older port is made again in the background, and goes in
        // when it's finished
        public static void Update()
        {
            if (updatingSeed == null || !LivePort.Possible) return;
            if (updating == null)
            {
                var older = updatingSeed;
                Kit.Info($"[cd] porting seed {older.Id} again in the background");
                updating = Task.Run(() => PortFor(older));
                return;
            }
            if (!updating.IsCompleted) return;
            var job = updating;
            var seed = updatingSeed;
            updating = null;
            updatingSeed = null;
            if (job.IsFaulted)
            {
                Kit.Error($"[cd] the installed seed could not be updated: {job.Exception?.GetBaseException().Message}");
                return;
            }
            if (Installed != seed.Id) return;   // another seed was chosen meanwhile
            try { Install(seed); }
            catch (Exception e) { Kit.Error($"[cd] the installed seed could not be updated: {e.Message}"); }
        }

        static bool CurrentPort(string path)
        {
            var version = Path.Combine(path, PortVersion);
            return File.Exists(version) && File.ReadAllText(version).Trim() == CurrentVersion;
        }

        // the seed's port for this Career Day if one is made already, else null
        static string ReadyPort(Seed seed)
        {
            var original = Path.Combine(seed.Dir, seed.Port);
            if (CurrentPort(original)) return original;
            var updated = Path.Combine(seed.Dir, "port-v" + CurrentVersion);
            return CurrentPort(updated) ? updated : null;
        }

        static string PortFor(Seed seed)
        {
            if (ReadyPort(seed) is string ready) return ready;
            var updated = Path.Combine(seed.Dir, "port-v" + CurrentVersion);
            var (_, script, error) = Gen.Resolve();
            if (error != null) throw new InvalidOperationException(error);
            var patch = Path.Combine(seed.Dir, "cd_seed.asm");
            var code = Gen.RunScript(script, new[] { "--existing-patch", patch, "--port", updated, "--name", Plugin.ModFolder },
                120000, line => Kit.Info(line), out error);
            if (error != null || code != 0 || !CurrentPort(updated))
                throw new InvalidOperationException(error ?? $"seed port failed ({code})");
            return updated;
        }

        // Ports made before 0.1.4 carried a Map_Script package (the folder map_script): through Magicite it left FF V
        // with no pad or keyboard input on the Steam Deck, title screen included (2026-12-13). The kit's item hook
        // doesn't need it, so it goes from the installed folder at start (Magicite reads the folder after this
        // plugin's Load) and isn't copied from an older seed's port.
        const string OldScripts = "map_script";

        static void DropOldScripts()
        {
            try
            {
                var d = Path.Combine(MagiciteDir.FolderPath(Plugin.ModFolder), OldScripts);
                if (!Directory.Exists(d)) return;
                Directory.Delete(d, true);
                Kit.Info("[cd] the installed seed's map_script removed (it stopped pad input on the Steam Deck)");
            }
            catch (Exception e) { Kit.Warn("[cd] the installed seed's map_script not removed: " + e.Message); }
        }

        static bool Skipped(string rel) =>
            rel == OldScripts || rel.StartsWith(OldScripts + Path.DirectorySeparatorChar) || rel.StartsWith(OldScripts + "/");

        static void Copy(string from, string to)
        {
            foreach (var dir in Directory.GetDirectories(from, "*", SearchOption.AllDirectories))
                if (!Skipped(Path.GetRelativePath(from, dir)))
                    Directory.CreateDirectory(Path.Combine(to, Path.GetRelativePath(from, dir)));
            Directory.CreateDirectory(to);
            foreach (var f in Directory.GetFiles(from, "*", SearchOption.AllDirectories))
                if (!Skipped(Path.GetRelativePath(from, f)))
                    File.Copy(f, Path.Combine(to, Path.GetRelativePath(from, f)), true);
        }
    }
}
