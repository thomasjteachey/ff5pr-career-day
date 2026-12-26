using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using PrKit;
using PrKit.Multiworld;
using PrKit.Seeds;

namespace CareerDay
{
    // The Career Day screen's Archipelago page: joining a room by its link (or a server by its address), which makes and
    // installs the slot's seed, and the connection.
    sealed partial class CdScreen
    {
        internal const string RoomPage = "Archipelago";
        readonly ApJoin join = new ApJoin(CdRoom.World, () => new ApClient { Log = line => Kit.Info(line) });
        ApJoin.Joined making;             // the slot whose seed the generator makes now
        string makingLink = "";           // the link it was joined by
        int roomSlot;

        protected override int PageCount => base.PageCount + 1;
        bool IsRoomPage(int i) => i == PageCount - 1;
        protected override string PageTitle(int i) => IsRoomPage(i) ? RoomPage : base.PageTitle(i);
        protected override string PagePort(int i) => IsRoomPage(i) ? "yes" : base.PagePort(i);
        protected override List<Row> PageRows(int i) => IsRoomPage(i) ? RoomRows() : base.PageRows(i);

        bool Joining => join.Running || making != null;

        // the harness: the screen open at this page -> its rows
        internal string OpenRoomPage()
        {
            Show(true);
            page = PageCount - 1;
            cursor = 1;
            return string.Join("; ", RoomRows().Select(r => $"{(r.Header ? "# " : r.Disabled ? "- " : "")}{r.Label}{(string.IsNullOrEmpty(r.Value) ? "" : ": " + r.Value)}"));
        }

        List<Row> RoomRows()
        {
            bool title = TitleScene(), idle = title && !Joining && !Gen.Running;
            const string notHere = "Return to the title screen to join a room.";
            var rows = new List<Row>
            {
                new Row { Header = true, Label = "Archipelago (multiworld)" },
                new Row
                {
                    Label = "Join from room link", Disabled = !idle,
                    Value = join.Running ? join.Status + "..." : making != null ? $"making the seed... {Gen.Status}" : "",
                    Help = !title ? notHere : "Paste the archipelago.gg room link (Ctrl+V) and confirm: your slot's seed is made and installed, and the game connects. " +
                        "The room decides its places, starting jobs, world lock and goal; every other option is this screen's. A room with a password: enter it below first.",
                    Activate = () => StartEdit("ap_link", CdRoom.Link),
                },
            };
            if (join.Room is { } room)
            {
                roomSlot = Math.Min(roomSlot, room.Players.Count - 1);
                rows.Add(new Row
                {
                    Label = "Room slot", Indent = 1, Disabled = !idle, Value = room.Players[roomSlot].Name,
                    Help = "This room has more than one Career Day slot. Left/Right: choose yours. A: join.",
                    Step = (d, _) => roomSlot = (roomSlot + d + room.Players.Count) % room.Players.Count,
                    Activate = () => join.Pick(room.Players[roomSlot]),
                });
            }
            rows.Add(new Row { Header = true, Label = "Or a server you know the address of" });
            rows.Add(Field("Server", "ap_host", CdRoom.Host, "The server's address: archipelago.gg, localhost, an IP (host:port works too). A: type it."));
            rows.Add(Field("Port", "ap_port", CdRoom.Port.ToString(), "The room's port (the room page shows it). A: type it."));
            rows.Add(Field("Slot name", "ap_slot", CdRoom.Slot, "Your name in the multiworld. A: type it."));
            rows.Add(Field("Password", "ap_password", new string('*', CdRoom.Password.Length), "The room's password, if it has one. It isn't saved: enter it again after a restart."));
            rows.Add(new Row
            {
                Label = "Join this server", Indent = 1, Disabled = !idle || CdRoom.Slot == "",
                Help = !title ? notHere : CdRoom.Slot == "" ? "Enter your slot name first." : "Makes and installs the seed of that slot, and connects.",
                Activate = () => { makingLink = ""; join.Direct(CdRoom.Host, CdRoom.Port, CdRoom.Slot, CdRoom.Password); },
            });
            rows.Add(new Row { Header = true, Label = "Connection" });
            bool on = CdRoom.Room.Client != null;
            rows.Add(new Row
            {
                Label = on ? "Disconnect" : "Connect", Value = CdRoom.Active ? CdRoom.Room.Brief() : "the current seed isn't of a room", Disabled = !CdRoom.Active,
                Help = !CdRoom.Active ? "Join a room first." : (on ? Sentence(CdRoom.Room.Status()) + " " : "") + "While connected, your checks go out and other players' items come in (in the field). A lost connection comes back by itself.",
                Activate = () => { if (on) CdRoom.Room.Disconnect(); else CdRoom.Connect(); },
            });
            rows.Add(new Row
            {
                Label = "Connect by itself", Value = CdRoom.Room.AutoConnect ? "On" : "Off", Help = "Connects when a game of a room's seed is loaded.",
                Step = (_, __) => ToggleAuto(), Activate = ToggleAuto,
            });
            return rows;
        }

        static string Sentence(string s) => s == "" ? "" : char.ToUpperInvariant(s[0]) + s.Substring(1) + ".";

        static void ToggleAuto()
        {
            CdRoom.Room.AutoConnect = !CdRoom.Room.AutoConnect;
            CdRoom.SaveSettings();
        }

        Row Field(string label, string key, string value, string help) => new Row
        {
            Label = label, Value = value == "" ? "(none)" : value, Indent = 1, Help = help,
            Activate = () => StartEdit(key, key == "ap_password" ? CdRoom.Password : value),
        };

        protected override string EditTitle(string what) => what switch
        {
            "ap_link" => "Room link", "ap_host" => "Server", "ap_port" => "Port", "ap_slot" => "Slot name", "ap_password" => "Password", _ => null,
        };
        protected override bool EditHidden(string what) => what == "ap_password";

        protected override void Edited(string what, string text)
        {
            text = text.Trim();
            switch (what)
            {
                case "ap_link": JoinLink(text); break;
                case "ap_host": CdRoom.Host = text == "" ? "localhost" : text; break;
                case "ap_port": if (int.TryParse(text, out int port) && port > 0 && port < 65536) CdRoom.Port = port; else Say("A port is a number up to 65535."); break;
                case "ap_slot": CdRoom.Slot = text; break;
                case "ap_password": CdRoom.Password = text; break;
            }
            CdRoom.SaveSettings();
        }

        void JoinLink(string text)
        {
            if (!TitleScene() || Joining || Gen.Running) return;
            try
            {
                makingLink = ApWebRoom.RoomUri(text).AbsoluteUri;
                CdRoom.Link = makingLink;
                roomSlot = 0;
                join.Open(makingLink, CdRoom.Password);
            }
            catch (Exception e) { Say("Couldn't join: " + e.Message, 12); }
        }

        internal void JoinServer(string host, int port, string slot, string password)      // the harness, as the rows do it
        {
            Toast("Joining the room...");         // (and the screen is set up)
            CdRoom.Host = host; CdRoom.Port = port; CdRoom.Slot = slot; CdRoom.Password = password;
            makingLink = "";
            JoinState = "asking";
            join.Direct(host, port, slot, password);
        }

        internal string JoinState { get; private set; } = "none";

        // each frame: a join that ended -> its seed made (or found again), installed, and connected
        public void PollJoin()
        {
            // no seed came of it (Poll said why): its result was taken a frame ago
            if (making != null && !Gen.Running) { if (stopped++ > 1) { making = null; JoinState = "error: " + LastSaid; } }
            else stopped = 0;
            if (!join.Take(out var joined, out var error))
            {
                if (join.Room != null && JoinState != "choose") { JoinState = "choose"; Say("Choose your Career Day slot on the Room slot row."); }
                return;
            }
            if (joined == null) { Told("error: " + error, "Couldn't join the room: " + error); return; }
            if (!TitleScene()) { Told("error: not at the title", "Return to the title screen to join the room."); return; }
            try
            {
                var had = Lib.All().FirstOrDefault(s => s.SeedText == joined.Seed && s.Id.EndsWith("-test", StringComparison.Ordinal) == TestRun.Running);
                if (had != null)
                {
                    var failed = had.Id == CdSeeds.Installed ? null : Lib.Apply(had);
                    if (failed != null) Told("error: " + failed, "Couldn't install the room's seed: " + failed);
                    else Ready(had, joined);
                    return;
                }
                var file = Path.Combine(Plugin.Data.Root, "archipelago_slot.json");
                File.WriteAllText(file, joined.Slot.ToJson());
                var dir = Lib.DirFor(SeedLibrary.NewId(joined.Seed) + (TestRun.Running ? "-test" : ""));
                var refused = Gen.Start(joined.Seed, values.Serialize(), dir, ExtraArgs().Append(("ap", file)).ToArray());
                if (refused != null) { Told("error: " + refused, "Couldn't make the room's seed: " + refused); return; }
                making = joined;
                Told("making", $"Making {joined.Slot.Slot}'s seed... (you can close this screen)");
            }
            catch (Exception e) { Told("error: " + e.Message, "Couldn't join the room: " + e.Message); }
        }
        int stopped;

        protected override void SeedMade(SeedInfo s)
        {
            if (making == null || s.SeedText != making.Seed) return;
            var joined = making;
            making = null;
            Ready(s, joined);
        }

        void Ready(SeedInfo s, ApJoin.Joined joined)
        {
            CdRoom.Host = joined.Host; CdRoom.Port = joined.Port; CdRoom.Slot = joined.Slot.Slot;
            CdRoom.KeepServer(s.Dir, joined.Host, joined.Port, makingLink);
            CdRoom.SaveSettings();
            if (CdSeeds.RestartNeeded) { Told("restart", $"{joined.Slot.Slot}'s seed is installed: quit and start the game again, then New Game."); return; }
            CdRoom.Connect();
            Told("ready " + s.Id, $"{joined.Slot.Slot}'s seed is ready: start a New Game, or load one of its saves.");
        }

        void Told(string state, string text)
        {
            JoinState = state;
            Say(text, 12);
        }

        // the Track menu's page: the connection, then what came and went
        internal static ListPage RoomTrack() => new ListPage
        {
            Title = RoomPage,
            Rows = () =>
            {
                var rows = new List<Row> { new Row { Label = "Connection", Value = CdRoom.Room.Brief(), Help = (Sentence(CdRoom.Room.Status()) + " " + CdRoom.Room.LastMessage).Trim() } };
                if (CdRoom.Places is { } room)
                {
                    int taken = room.Places.Values.Count(room.Taken);
                    rows.Add(new Row { Label = "Places taken", Value = $"{taken} / {room.Places.Count}" });
                    rows.Add(new Row { Label = "Goal", Value = CdRoom.Room.GoalDone ? "reached" : room.Goal switch { "pianos" => "play the eight pianos", "exdeath2" => "defeat Exdeath in the second world", _ => "defeat Exdeath" } });
                }
                rows.Add(new Row { Header = true, Label = "Lately" });
                foreach (var line in CdRoom.Recent) rows.Add(new Row { Label = line });
                return rows;
            },
        };
    }
}
