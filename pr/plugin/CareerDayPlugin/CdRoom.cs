using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using BepInEx.Configuration;
using PrKit;
using PrKit.Events;
using PrKit.Multiworld;
using PrKit.Seeds;
using UnityEngine;

namespace CareerDay
{
    // Archipelago (multiworld) games of Career Day. The world is the community's ("Final Fantasy V Career Day",
    // github.com/junglechief87/arch_ffvcd), used as it is on its host; its players' patch is for a ROM, so here a slot's seed
    // is made from what the room's server says of it (kit ApJoin/ApSlot -> tools/cd_room.py). The client, the room page and the
    // session's rules are the kit's (PrKit/Multiworld); this is what Career Day knows:
    //  places  room.json, beside the installed port: each location's reward slot, chest or story bit (kit PortRoom). They
    //          are looked at twice a second, so a check counts however it was taken, in a loaded save too
    //  items   given in the field, where nothing talks, fights or is open, by the port's own reward commands (kit PortGift).
    //          How many came is kept with the save (sidecar "room"): an older save gets the later ones again
    //  own     a place gives this world's own items by itself; the plugin gives those of the Rift's bosses, which hold nothing
    //          in Career Day, and what was left in a place that closed for good
    //  goal    the ending's credits begin (Exdeath, in the second world or the third), or all eight pianos played
    // The server, the port and the room's link are kept in the seed's folder; a password is never kept.
    static class CdRoom
    {
        internal const string Game = "Final Fantasy V Career Day";
        internal static readonly ApGame World = new ApGame(Game, "Career Day");
        const float LookEvery = 0.5f;

        static ConfigEntry<string> hostCfg, slotCfg, linkCfg;
        static ConfigEntry<int> portCfg;
        static ConfigEntry<bool> autoCfg;

        // what the screen's fields say (the last ones used)
        internal static string Host = "localhost", Slot = "", Link = "", Password = "";
        internal static int Port = 38281;

        internal static readonly Session Room = new Session();
        internal static PortRoom Places { get; private set; }          // the installed seed's room, or null
        static RoomRecord record = new RoomRecord();
        static readonly HashSet<string> told = new HashSet<string>();
        static readonly List<string> log = new List<string>();        // what came and went, newest last (the Track page)
        static string toldFor;
        static float nextLook, freeSince = -1;

        public static void Init(ConfigFile cfg, HarmonyLib.Harmony h)
        {
            hostCfg = cfg.Bind("Archipelago", "Host", Host, "The Archipelago server (archipelago.gg, localhost, an address; host:port works too).");
            portCfg = cfg.Bind("Archipelago", "Port", Port, "The server's port (the room page shows it).");
            slotCfg = cfg.Bind("Archipelago", "Slot", Slot, "Your slot's name in the multiworld.");
            linkCfg = cfg.Bind("Archipelago", "LastRoomLink", Link, "The last room link entered on the Archipelago page.");
            autoCfg = cfg.Bind("Archipelago", "AutoConnect", true, "Connect by itself when a game of an Archipelago seed is loaded.");
            Host = hostCfg.Value; Port = portCfg.Value; Slot = slotCfg.Value; Link = linkCfg.Value; Room.AutoConnect = autoCfg.Value;
            SaveSidecars.Add(h, "room", () => Places == null ? null : record.For(CdSeeds.Started).Serialize(),
                             text => record = RoomRecord.Parse(text), () => record = new RoomRecord());
            SnesEventPrHost.EndingBegan += () => { if (Active && Places.Goal != "pianos") Won("the ending"); };
        }

        internal static void SaveSettings()
        {
            if (TestRun.Running || hostCfg == null) return;            // a test run never writes the player's settings
            hostCfg.Value = Host; portCfg.Value = Port; slotCfg.Value = Slot; linkCfg.Value = Link; autoCfg.Value = Room.AutoConnect;
        }

        internal static bool Active => Places != null;
        static string SeedDir => CdSeeds.Started == "" ? null : Path.Combine(Plugin.Data.Seeds, CdSeeds.Started);

        // --- the installed seed's room -------------------------------------------------------------------------------

        static (string Seed, DateTime Written, PortChecks Track) readFrom;

        // room.json of the port the game plays, again when another seed is installed (or its track.json was read again)
        static void Refresh()
        {
            var file = new FileInfo(Path.Combine(MagiciteDir.FolderPath(Plugin.ModFolder), PortRoom.File));
            if (CdSeeds.Started == "" || CdSeeds.RestartNeeded || !file.Exists || !PortTrack.Load())
            {
                Places = null;
                readFrom = default;
                return;
            }
            var now = (CdSeeds.Started, file.LastWriteTimeUtc, PortTrack.Data);
            if (now == readFrom) return;
            bool another = readFrom.Seed != now.Started;
            readFrom = now;
            try
            {
                Places = PortRoom.Parse(File.ReadAllText(file.FullName), PortTrack.Data);
                Places.Bit = b => SnesEventRunner.State?.Bit(b) ?? false;
                int unknown = Places.Places.Values.Count(p => !p.Known);
                Kit.Info($"[ap] {CdSeeds.Started}: slot {Places.Slot}, {Places.Places.Count} places{(unknown > 0 ? $" ({unknown} nothing tells of)" : "")}, goal {Places.Goal}");
                if (another) ReadServer();
            }
            catch (Exception e) { Places = null; Hooks.WarnOnce("cd-room " + CdSeeds.Started, e); }
        }

        // where the seed's room is: "host port [link]" in its folder
        const string ServerFile = "archipelago_server.txt";
        static string link = "";

        static void ReadServer()
        {
            link = "";
            try
            {
                var file = SeedDir == null ? null : Path.Combine(SeedDir, ServerFile);
                if (file == null || !File.Exists(file)) return;
                var words = File.ReadAllText(file).Split(' ', StringSplitOptions.RemoveEmptyEntries);
                if (words.Length < 2 || !int.TryParse(words[1], out int port)) return;
                Host = words[0]; Port = port; Slot = Places.Slot;
                if (words.Length > 2 && ApWebRoom.IsRoomLink(words[2])) link = words[2].Trim();
            }
            catch (Exception e) { Hooks.WarnOnce("cd-room-server", e); }
        }

        internal static void KeepServer(string dir, string host, int port, string room)
        {
            link = ApWebRoom.IsRoomLink(room) ? ApWebRoom.RoomUri(room).AbsoluteUri : "";
            try { if (dir != null) File.WriteAllText(Path.Combine(dir, ServerFile), $"{host.Replace(" ", "")} {port} {link}".Trim() + "\n"); }
            catch (Exception e) { Hooks.WarnOnce("cd-room-server", e); }
        }

        // --- each frame (CareerDayRunner) ------------------------------------------------------------------------------

        public static void Update()
        {
            float now = Time.realtimeSinceStartup;
            bool look = now >= nextLook;
            if (look)
            {
                nextLook = now + LookEvery;
                Refresh();
            }
            Room.Update(now);
            if (!Active) return;
            if (toldFor != CdSeeds.Started) { toldFor = CdSeeds.Started; told.Clear(); log.Clear(); }
            if (!InGame) { freeSince = -1; return; }
            if (!Free) freeSince = -1;
            else if (freeSince < 0) freeSince = now;
            if (look) Look(freeSince >= 0 && now - freeSince >= ApSession.SettleSeconds);
        }

        // a game is loaded, past the start of a new one (the port's own opening gives the party its first things)
        static bool InGame => !SeedScreen.TitleScene() && SnesEventHost.Loaded && !PortStart.Pending &&
                              (Last.Management.UserDataManager.Instance()?.OwnedCharacterList?.Count ?? 0) > 0;

        // ... and the party stands in the field, with nothing open, talking or fighting
        static bool Free => Plugin.Screen?.Open != true && FieldMaps.Active != null &&
                            FieldMaps.MainGameState == Last.Management.SubSceneManagerMainGame.State.Player && !SnesEventRunner.Busy && !MapScripts.Busy;

        static void Look(bool free)
        {
            foreach (var p in Places.Places.Values)
            {
                bool mayGive = free && p.Own && (p.ByPlugin || p.Gone >= 0);
                if (told.Contains(p.Key) && !mayGive) continue;
                bool taken = Places.Taken(p), closed = free && !taken && Places.Closed(p);
                if ((taken || closed) && told.Add(p.Key) && !Room.Known(p.Key))
                {
                    Log($"{(p.Own ? "Found" : "Sent")} {p.Line}{(p.Name != null ? $" ({p.Name})" : "")}");
                    Room.Checked(p.Key);
                    // a place that shows no line of its own
                    if (!p.Own && (closed || p.Bit >= 0)) Say(closed ? $"{ClosedName(p)} is closed: {p.Line} was sent." : $"{p.Name} held {p.Line}!");
                }
                // an own item no place gives: kept with the save, so loading an older one gives it again
                if (!mayGive || !Places.PluginGives(p) || record.For(CdSeeds.Started).Given.Contains(p.Key)) continue;
                record = record.For(CdSeeds.Started);
                record.Given.Add(p.Key);
                var name = Hand(p.Item, out var error);
                if (error != null) Kit.Warn($"[ap] own item {p.Item} at {p.Key}: {error}");
                else Say(p.Bit >= 0 ? $"{p.Name} held {name}!" : $"{ClosedName(p)} is closed: you have {name} from it.");
            }
            if (Places.Goal == "pianos" && Places.PianosDone) Won("the eight pianos");
        }

        static string ClosedName(PortRoom.Place p) => Places.ClosedBy.TryGetValue(p.Gone, out var name) ? name : "That place";

        static void Won(string how)
        {
            if (Room.GoalDone || CdRun.Practice.On) return;     // a practice run wins nothing
            Room.Goal();
            Log("Goal reached: " + how);
            Kit.Info("[ap] goal: " + how);
            if (Places.Goal == "pianos") Say("You reached your goal!");
        }

        // --- items ---------------------------------------------------------------------------------------------------

        // gives one of the world's items -> what to call it
        static string Hand(long item, out string error)
        {
            error = "not an item of this port";
            if (Places == null || !Places.Items.TryGetValue(item, out var thing)) return $"item {item}";
            var name = NameOf(thing);
            var gift = PortGift.Read(thing.Gift);
            if (gift == null) return name;
            error = gift.Give();
            return name;
        }

        // the game's own name for it, with its kind where the name alone doesn't say it
        internal static string NameOf(PortRoom.Thing t)
        {
            string Text(string field) => t.Gift.TryGetProperty(field, out var v) ? v.GetString() : null;
            var name = PortTrack.Text(Text("key"), t.Name);
            return t.Kind switch
            {
                "job" => $"the {name} job",
                "ability" => $"the {name} ability",
                "spell" => $"{name} ({Text("school")})",
                _ => name,
            };
        }

        // --- the connection --------------------------------------------------------------------------------------------

        internal static void Connect()
        {
            Refresh();
            if (!Active) { Say("Archipelago: join a room first (the Career Day screen's Archipelago page)."); return; }
            Room.Connect();
        }

        // what came and went, for the Track page
        internal static IEnumerable<string> Recent => Enumerable.Reverse(log);

        static void Log(string line)
        {
            log.Add(line);
            if (log.Count > 30) log.RemoveAt(0);
        }

        static void Say(string text) => Plugin.Screen?.Toast(text);

        internal static string Report() =>
            $"room {(Active ? $"{Places.Slot} of {Places.Seed}, goal {Places.Goal}" : "none")}; taken {(Active ? Places.Places.Values.Count(Places.Taken) : 0)}; " +
            $"in game {InGame}, free {Free}; given here {record.Given.Count}; {Room.Report()}";

        internal static void ForgetTestFiles()
        {
            try { if (SeedDir != null) File.Delete(Path.Combine(SeedDir, "archipelago_checks-test.json")); } catch (Exception) { }
        }

        // what the kit's session (PrKit/Multiworld/ApSession.cs) needs to know of this game
        internal sealed class Session : ApSession
        {
            protected override string Seed => Active ? CdSeeds.Started : null;
            protected override string SlotName => Places?.Slot ?? "";
            protected override string PendingFile =>
                SeedDir is { } dir ? Path.Combine(dir, TestRun.Running ? "archipelago_checks-test.json" : "archipelago_checks.json") : null;
            protected override bool Playing => InGame;
            protected override bool CanReceive => Free;
            protected override int Applied
            {
                get => record.For(CdSeeds.Started).Applied;
                set { record = record.For(CdSeeds.Started); record.Applied = value; }
            }
            protected override ApClient NewClient()
            {
                var room = link;
                return new ApClient
                {
                    Game = Game, Host = Host, Port = Port, Slot = SlotName, Password = Password, Log = line => Kit.Info(line),
                    FindPort = room == "" ? null : () => ApWebRoom.PortOf(ApWebRoom.RoomUri(room)),
                };
            }
            protected override long LocationId(ApClient c, string key) => long.Parse(key);
            protected override string NameOf(string key) =>
                Places != null && Places.Places.TryGetValue(key, out var p) ? p.Name ?? Client?.LocationName(Game, p.Location) ?? key : key;
            protected override IEnumerable<string> DoneInSave() => Places.Places.Values.Where(Places.Taken).Select(p => p.Key);
            protected override void Show(string text) => Say(text);
            protected override void Log(string line) => Kit.Info(line);
            protected override void Warn(string what, Exception e) => Hooks.WarnOnce("ap " + what, e);

            // sent before, in this session or an earlier one
            internal bool Known(string key) => Pending.Contains(key) || Client?.Checked.Contains(long.Parse(key)) == true;

            protected override string Give(ApClient c, ApClient.NetItem i)
            {
                if (ApClient.FoundHere(i, c.MySlot)) return null;     // its place gave it (or gives it, in this save)
                var name = Hand(i.Item, out var error);
                if (error != null)
                {
                    Kit.Warn($"[ap] received {c.OurItemName(i.Item)} ({i.Item}): {error}");
                    return null;
                }
                var from = i.Player == c.MySlot || i.Player == 0 ? "" : $" from {c.PlayerOf(i.Player).Alias}";
                Kit.Info($"[ap] received {c.OurItemName(i.Item)} ({i.Item}){from}");
                CdRoom.Log($"Received {name}{from}");
                return $"Received {name}{from}!";
            }
        }
    }
}
