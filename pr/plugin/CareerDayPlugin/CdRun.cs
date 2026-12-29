using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;
using BepInEx.Configuration;
using HarmonyLib;
using Last.Battle;
using Last.Management;
using PrKit;
using PrKit.Events;
using PrKit.Seeds;
using UiRow = PrKit.Seeds.SeedScreen.Row;

namespace CareerDay
{
    // Career Day's part of the kit's run tools (PrKit/Seeds: RunTimer, RunTracker, SoftReset, RunPractice, RunPages): what
    // counts in a run, when it is over, what the tracker tells and what practice mode offers. Nothing here says what a
    // check holds before it's taken, and a race seed has no spoiler log to show.
    //   bosses      won battles against cd_run.json's parties (a boss keeps its party wherever the seed puts it)
    //   key items   the seed's key items once the party has them
    //   checks      reward places once taken, by their neutral names (PortTrack)
    //   jobs        for the summary and the tracker only
    static class CdRun
    {
        sealed class Boss { public int Party, Number, Monster; public string Name; public string[] Keys; }
        sealed class Place { public int Map, Point; public string Name, Key; }

        static readonly List<Boss> bosses = new List<Boss>();
        static readonly Dictionary<int, Boss> byParty = new Dictionary<int, Boss>();
        static readonly List<(string World, List<Place> Places)> worlds = new List<(string, List<Place>)>();

        internal static readonly RunTimer Timer = new RunTimer
        {
            Tag = "[cd]", ModId = "Career Day", FileId = "career-day", Version = Plugin.Version,
            Title = $"Career Day (Pixel Remaster) {Plugin.Version}",
            Seed = Played, Lib = () => CdSeeds.Lib,
            RacesDir = () => Path.Combine(Plugin.Data.Root, "races"),
            Kinds = new[]
            {
                new RunKind { Id = "boss", Split = "Bosses", Heading = "Bosses" },
                new RunKind { Id = "key", Split = "Key items", Heading = "Key items", AtStart = true },
                new RunKind { Id = "job", Split = "Jobs", Heading = "Jobs", AtStart = true },
                new RunKind { Id = "check", Split = "Checks", Heading = "Checks" },
            },
            Done = Done,
            SplitChoices = new[] { "Key items,Bosses", "Key items", "Bosses", "Checks", "End" },
            DefaultSplits = "Key items,Bosses", EndChoice = "End", EndChoiceLabel = "The last fight only",
            EndName = "Neo Exdeath", EndNames = NameOfEnd,
            SplitsSetting = "When a split is taken (LiveSplit and the Timer page): Key items,Bosses, Key items, Bosses, Checks or End. " +
                            "The fight that ends the game is always the last split.",
            Toast = text => Plugin.Screen?.Toast(text),
            ScreenOpen = () => Plugin.Screen?.Open == true,
            KeepDrawing = () => Plugin.Screen?.KeepDrawing(),
        };

        internal static readonly RunTracker Tracker = new RunTracker
        {
            Mod = "Career Day (Pixel Remaster)", Version = Plugin.Version, Timer = Timer, Dir = () => Plugin.Data.Root,
            FileSetting = "Write the run's state (seed, time, key items, checks, bosses, jobs) to BepInEx/CareerDay/tracker.json once a second when it changes, for autotrackers.",
            Overlay = TrackerServer.OverlayPage("CD tracker",
                "'Key items '+((j.key_items||{}).owned||0)+'/'+((j.key_items||{}).total||0)+' &middot; Checks '+((j.checks||{}).done||0)+'/'+((j.checks||{}).total||0)+" +
                "'<br>Bosses '+((j.bosses||{}).defeated||0)+' &middot; Jobs '+((j.jobs||{}).found||0)"),
            Fill = Fill,
        };

        internal static readonly SoftReset Reset = new SoftReset
        {
            Tag = "[cd]", ScreenOpen = () => Plugin.Screen?.Open == true, Seconds = () => Timer.Clock.Seconds, Toast = text => Plugin.Screen?.Toast(text),
            // a scene the reset cut short mustn't go on in the next game
            AtTitle = () => { if (SnesEventRunner.Busy) Kit.Info("[cd] soft reset: " + SnesEventRunner.Stop()); },
        };

        internal static readonly RunPractice Practice = new RunPractice
        {
            Timer = Timer, Free = () => FieldFree(), CloseScreen = () => Plugin.Screen?.Show(false),
        };

        internal static readonly RunPages Pages = new RunPages
        {
            Timer = Timer, Tracker = Tracker, Practice = Practice, Say = text => Plugin.Screen?.Note(text),
            DataName = Plugin.ModFolder, ConfigName = Plugin.Guid + ".cfg",
            EndWhen = "the fight that ends the game is won", EndShort = "Neo Exdeath, the portal boss, or the first Exdeath in a seed that ends there",
            LastSplit = "The fight that ends the game is always the last split.",
            TrackerHelp = "Writes the run (seed, time, key items, checks, bosses, jobs) to BepInEx/CareerDay/tracker.json once a second when it changes. It never tells what a check holds.",
            SpoilerPath = SpoilerPath,
            NoSpoilers = () => Has(Played(), "spoiler_log") ? "This is a race seed: it has no spoiler log." : "This seed has no spoiler log.",
            PracticeIntro = "Warps and boss refights for learning routes.", PracticeRows = PracticeRows,
        };

        // the seed of the day / week: the website's defaults as a race seed (no spoiler log), the same for everyone
        internal static readonly RaceSeedRows Races = new RaceSeedRows
        {
            Lib = () => CdSeeds.Lib, Flags = RaceFlags, With = () => "these options",
            Heading = () => "Race seeds (the website's defaults, no spoiler log, from today's UTC date)",
            Make = text => Plugin.Screen?.MakeRace(text, RaceFlags()),
            Say = (text, seconds) => Plugin.Screen?.Note(text, seconds),
        };

        // --- the seed -----------------------------------------------------------------------------------------

        static SeedInfo played;

        // the seed the game plays: not one that waits for a restart
        static SeedInfo Played()
        {
            var id = CdSeeds.Started;
            if (id == "") return null;
            if (played?.Id != id) try { played = CdSeeds.Lib.Load(id); } catch (Exception e) { Hooks.WarnOnce("cd-run-seed", e); played = null; }
            return played;
        }

        static bool Has(SeedInfo s, string option) => (s?.Flags ?? "").Split(' ').Contains(option);

        static string SpoilerPath()
        {
            var s = Played();
            var p = s?.Dir == null ? null : Path.Combine(s.Dir, "cd_spoiler.txt");
            return p != null && !Has(s, "spoiler_log") && File.Exists(p) ? p : null;
        }

        static string raceFlags;

        internal static string RaceFlags()
        {
            if (raceFlags != null || Plugin.FlagDefs == null) return raceFlags ?? "";
            var v = new FlagValues(Plugin.FlagDefs);
            v.Parse(Plugin.FlagDefs.Presets["Website defaults"] + " spoiler_log");
            return raceFlags = v.Serialize();
        }

        // --- the start and the end of a run -------------------------------------------------------------------

        // The SNES game's ending is one event, and every way to finish a seed calls it from its own.
        const int Ending = 0x143;
        const int LastFight = 1924, LastFightShort = 1827, PortalFight = 1468, PortalWon = 1447, CreditsInKuzar = 1839;
        const int ExdeathParty = 496, PortalParty = 492;
        static readonly HashSet<int> lastParties = new HashSet<int> { 504, 608, 478 };   // Exdeath, Neo Exdeath, and the short way's

        const string ByPortal = "portal", ByExdeath = "exdeath", ByCredits = "credits";
        internal static string NameOfEnd(string end) =>
            end == ByPortal ? "Portal boss" : end == ByExdeath ? "Exdeath" : end == ByCredits ? "Credits in Kuza" : "Neo Exdeath";

        static SnesEventVm vm;
        static readonly HashSet<int> begun = new HashSet<int>();   // this event run's events so far
        static int startParty;                                     // the battle's party when it began (a boss's next form has its own)
        static (int Party, double Time) lastWin;
        static readonly HashSet<int> beaten = new HashSet<int>();
        static string beatenIn = "";

        static void EventBegan(int ev)
        {
            if (vm != SnesEventRunner.Vm) { vm = SnesEventRunner.Vm; begun.Clear(); }
            if (ev != Ending) { begun.Add(ev); return; }
            var end = begun.Contains(LastFight) || begun.Contains(LastFightShort) ? "" : begun.Contains(PortalWon) ? ByPortal
                    : begun.Contains(CreditsInKuzar) ? ByCredits : ByExdeath;
            bool fought = end == "" ? lastParties.Contains(lastWin.Party) : end == ByPortal ? lastWin.Party == PortalParty
                        : end == ByExdeath && lastWin.Party == ExdeathParty;
            Finish(end, fought ? lastWin.Time : (double?)null);
        }

        // at: the moment its fight was won
        internal static void Finish(string end, double? at) => Timer.Finish(end, at);

        static void Won(BattlePlugManager battle)
        {
            int party = BattleLedger.PartyId(battle) ?? 0;
            if (byParty.ContainsKey(startParty) || party == 0) party = startParty;
            Win(party);
        }

        internal static void Win(int party)
        {
            lastWin = (party, Timer.Clock.Seconds);
            // the fight that ends the game is the last split, not a boss's
            bool ends = party == PortalParty && vm == SnesEventRunner.Vm && begun.Contains(PortalFight)
                     || party == ExdeathParty && Has(Played(), "end_on_exdeath1");
            if (ends || !byParty.ContainsKey(party)) return;
            Follow();
            beaten.Add(party);
            Timer.PollNow();
        }

        // the bosses beaten belong to one run
        static void Follow()
        {
            var run = $"{CdSeeds.Started} {Timer.Clock.Runs}";
            if (run == beatenIn) return;
            beatenIn = run;
            beaten.Clear();
        }

        // --- what's done now ----------------------------------------------------------------------------------

        static bool FieldFree() => RunTimer.MainState() == "Player" && !SnesEventRunner.Busy && !PortStart.Pending;

        static bool ready;     // a New Game's start event is through, or a save's field is up

        static List<RunDone> Done()
        {
            if (!SnesEventHost.Hosting) return null;
            if (!ready && !(ready = FieldFree())) return null;
            Follow();
            PortTrack.Load();
            var done = new List<RunDone>();
            foreach (var b in bosses) if (beaten.Contains(b.Party)) done.Add(new RunDone("boss", $"{b.Party}", NameOf(b)));
            foreach (var k in PortTrack.KeyItems) if (PortTrack.Owned(k.Content)) done.Add(new RunDone("key", $"{k.Content}", PortTrack.Text(k.Key, k.Text)));
            foreach (var j in Jobs()) done.Add(new RunDone("job", $"{j.Id}", j.Name));
            foreach (var c in PortTrack.Checks) if (PortTrack.Data.Taken(c) == true) done.Add(new RunDone("check", $"{c.Slot}", NameOf(c)));
            return done;
        }

        static string NameOf(Boss b)
        {
            // The port can give a renamed monster its own key when it shared one with another boss.
            var name = b.Monster > 0 ? PortTrack.Text(Master.Get<Last.Data.Master.Monster>(b.Monster)?.MesIdName, b.Name)
                : b.Keys.Length == 0 ? b.Name : string.Join(" & ", b.Keys.Select(k => PortTrack.Text(k, "")));
            if (name == "" || name.StartsWith(" & ") || name.EndsWith(" & ")) name = b.Name;
            return b.Number > 0 ? $"{name} {b.Number}" : name;
        }

        // a check's neutral name; one with only a number, with its place
        static string NameOf(PortChecks.Check c)
        {
            var place = PortTrack.Data.PlaceText(c);
            return c.Name.StartsWith("Check ") && place != "" ? $"{place}: {c.Name}" : c.Name;
        }

        const int Freelancer = 1;

        static List<(int Id, string Name)> Jobs()
        {
            var list = new List<(int, string)>();
            var released = UserDataManager.Instance()?.ReleasedJobs;
            if (released != null) foreach (var j in released) if (j != null && j.Id != Freelancer) list.Add((j.Id, PortTrack.Text(j.MesIdName, $"Job {j.Id}")));
            return list;
        }

        // --- the tracker's JSON ---------------------------------------------------------------------------------

        static void Fill(Dictionary<string, object> root, SeedInfo s)
        {
            if (!SnesEventHost.Hosting) return;
            PortTrack.Load();
            var keys = PortTrack.KeyItems.Select(k => (Name: PortTrack.Text(k.Key, k.Text), Owned: PortTrack.Owned(k.Content))).ToList();
            root["key_items"] = new Dictionary<string, object>
            {
                ["owned"] = keys.Count(k => k.Owned), ["total"] = keys.Count,
                ["list"] = keys.Select(k => new Dictionary<string, object> { ["name"] = k.Name, ["owned"] = k.Owned }).ToList(),
            };
            // done: null when this save can't tell. Never what a check holds
            var checks = PortTrack.Checks.Select(c => (Check: c, Taken: PortTrack.Data.Taken(c))).ToList();
            root["checks"] = new Dictionary<string, object>
            {
                ["done"] = checks.Count(c => c.Taken == true), ["total"] = checks.Count,
                ["list"] = checks.Select(c => new Dictionary<string, object>
                {
                    ["slot"] = c.Check.Slot, ["name"] = c.Check.Name, ["place"] = PortTrack.Data.PlaceText(c.Check), ["done"] = c.Taken,
                }).ToList(),
            };
            var won = Timer.Clock.Of("boss").Select(e => e.Name).ToList();
            root["bosses"] = new Dictionary<string, object> { ["defeated"] = won.Count, ["list"] = won };
            var jobs = Jobs();
            root["jobs"] = new Dictionary<string, object> { ["found"] = jobs.Count, ["list"] = jobs.Select(j => j.Name).ToList() };
        }

        // --- practice ---------------------------------------------------------------------------------------------

        // the places the port has rooms for
        static bool Known(Place p) => SnesEventRunner.Package?.ByPrMap(p.Map) != null;

        static void PracticeRows(List<UiRow> rows, SeedInfo s)
        {
            foreach (var (world, places) in worlds)
            {
                rows.Add(new UiRow { Header = true, Label = "Warp: " + world });
                foreach (var p in places.Where(Known))
                {
                    var place = p;
                    var name = PortTrack.Text(place.Key, place.Name);
                    rows.Add(new UiRow { Label = name, Indent = 1, Help = "Happens once the menus are closed.", Activate = () => Practice.Do($"warp to {name}", () => Warp(place)) });
                }
            }
            rows.Add(new UiRow { Header = true, Label = "Refight a boss" });
            foreach (var b in bosses)
            {
                var boss = b;
                rows.Add(new UiRow
                {
                    Label = NameOf(boss), Indent = 1, Help = "As this seed has it. Starts once the menus are closed.",
                    Activate = () => Practice.Do($"fight {NameOf(boss)}", () => Fight(boss.Party)),
                });
            }
        }

        static void Warp(Place p)
        {
            var events = UnityEngine.Object.FindObjectOfType<MainGame>()?.eventProcedure;
            if (events == null) { Kit.Warn("[cd] practice: no field to warp from"); return; }
            var to = new Last.Map.LoadData();
            to.NextMapData(p.Map, p.Point, (Last.Map.ViewType)0);
            events.EventGotoMap(to, false, false);
        }

        static void Fight(int party) => Kit.Info("[cd] practice: " + Harness.StartBattle(party));

        // --- the plugin's calls ------------------------------------------------------------------------------------

        internal static void Init(Harmony h, ConfigFile config, string folder)
        {
            try { Read(File.ReadAllText(Path.Combine(folder, "cd_run.json"))); }
            catch (Exception e) { Kit.Error($"[cd] can't read cd_run.json: {e.Message}; bosses don't count and practice mode has no list"); }
            Timer.Init(config);
            Tracker.Init(config);
            Reset.Init(config);
            BattleLifecycle.FormationReady += b => startParty = BattleLedger.PartyId(b) ?? 0;
            BattleLifecycle.Entered += _ => startParty = 0;
            if (!BattleLifecycle.ObserveVictory(h, Won)) Kit.Warn("[cd] timer: no hook on a won battle: bosses don't count");
            SnesEventRunner.EventBegan += EventBegan;
        }

        static void Read(string json)
        {
            using var doc = JsonDocument.Parse(json);
            foreach (var b in doc.RootElement.GetProperty("bosses").EnumerateArray())
            {
                var boss = new Boss
                {
                    Party = b.GetProperty("party").GetInt32(), Name = b.GetProperty("name").GetString(),
                    Number = b.TryGetProperty("n", out var n) ? n.GetInt32() : 0,
                    Monster = b.TryGetProperty("monster", out var m) ? m.GetInt32() : 0,
                    Keys = b.TryGetProperty("key", out var k) ? k.GetString().Split(',') : Array.Empty<string>(),
                };
                bosses.Add(boss);
                byParty[boss.Party] = boss;
            }
            foreach (var w in doc.RootElement.GetProperty("practice").EnumerateArray())
                worlds.Add((w.GetProperty("world").GetString(), w.GetProperty("places").EnumerateArray().Select(p => new Place
                {
                    Map = p.GetProperty("map").GetInt32(), Point = p.GetProperty("point").GetInt32(),
                    Name = p.GetProperty("name").GetString(), Key = p.GetProperty("key").GetString(),
                }).ToList()));
        }

        static int titleCheck;
        internal static bool OnTitle { get; private set; }

        internal static void Update()
        {
            BattleLifecycle.Update();
            if (++titleCheck % 10 == 1) OnTitle = SeedScreen.TitleScene();
            if (OnTitle) ready = false;
            Timer.WatchTitle(OnTitle);
            Timer.Update(OnTitle);
            Reset.Update(OnTitle);
            Tracker.Update(OnTitle);
            Practice.Update();
        }

        // --- tests ---------------------------------------------------------------------------------------------------

        internal static IEnumerable<(string World, string Name, int Map, int Point, bool Known)> Places() =>
            worlds.SelectMany(w => w.Places.Select(p => (w.World, p.Name, p.Map, p.Point, Known(p))));
        internal static int BossCount => bosses.Count;
        internal static string BossName(int party) => byParty.TryGetValue(party, out var b) ? NameOf(b) : null;
        internal static bool TestWarp(string name)
        {
            var p = worlds.SelectMany(w => w.Places).FirstOrDefault(x => x.Name.Equals(name, StringComparison.OrdinalIgnoreCase));
            if (p == null) return false;
            Practice.Do($"warp to {p.Name}", () => Warp(p));
            return true;
        }
        internal static void TestFight(int party) => Practice.Do($"fight {BossName(party) ?? party.ToString()}", () => Fight(party));
    }
}
