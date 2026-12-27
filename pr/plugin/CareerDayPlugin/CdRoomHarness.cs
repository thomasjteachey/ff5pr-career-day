using System;
using System.IO;
using System.Linq;
using PrKit;
using PrKit.Events;
using PrKit.Multiworld;

namespace CareerDay
{
    // Harness command for the multiworld (headless test runs): the room's server runs in the game's own process (kit
    // ApTestServer), only on this computer, so a test needs no Archipelago and no network.
    //   cdroom                          the room, the session and the server
    //   cdroom serve FILE [PASSWORD]    a server of one slot's file (tools/ap_slot.py writes one), at a free port;
    //                                   FILE sample[:OPTION...]: a made-up slot, written now (sample:goal=2:lock=0:four)
    //   cdroom join [PASSWORD]          as the page's "Join this server": the slot's seed is made, installed, connected (`cdroom` reports)
    //   cdroom send ITEM [PLAYER]       an item for us (its number or its name) from a player of that name
    //   cdroom drop | stop | back       every connection lost; the server gone; the server there again at its port
    //   cdroom heard LOCATION|ADDRESS   has the server this check? (an address as hex: C0FABA)
    //   cdroom places [WORD]            the places taken, closed or not told of; with a word, those whose line has it
    //   cdroom give ITEM                the item's own commands, with no server
    //   cdroom connect | disconnect     as the page's row
    //   cdroom page | close             the screen open at its Archipelago page, with its rows; closed
    //   cdroom forget                   the test's kept checks
    static class CdRoomHarness
    {
        static ApTestServer server;
        static string password = "";

        internal static void Register() =>
            Harness.Register("cdroom", Run, "cdroom [serve FILE|sample[:goal=2][:lock=0][:four] [PASSWORD] | join [PASSWORD] | send ITEM [PLAYER] | drop | stop | back | heard LOCATION | places [WORD] | give ITEM | " +
                "connect | disconnect | page | close | forget]: an Archipelago room, with its server in this process");

        static ApTestServer.Slot Me => server?.Slots[0];

        static string Run(string[] a)
        {
            if (!TestRun.Running) return "error: test runs only";
            switch (a.Length == 0 ? "" : a[0])
            {
                case "": return Status();
                case "serve":
                    if (a.Length < 2) return "error: cdroom serve FILE [PASSWORD]";
                    var file = Path.IsPathRooted(a[1]) ? a[1] : Path.Combine(Game.BepInExDir, a[1]);
                    if (a[1].Split(':')[0] == "sample" && Sample(file = Path.Combine(Game.BepInExDir, "cdroom_sample.json"), a[1]) is { } wrong)
                        return "error: " + wrong;
                    if (!File.Exists(file)) return "error: no file " + file;
                    server?.Stop();
                    server = ApTestServer.Of(File.ReadAllText(file));
                    server.Password = password = a.Length > 2 ? a[2] : "";
                    server.Start();
                    return $"cdroom: a server of {Me.Holds.Count} places for {Me.Name}, players {string.Join(", ", server.Slots.Select(s => s.Name))}";
                case "join":
                    if (server == null) return "error: cdroom serve first";
                    Plugin.Screen.JoinServer("localhost", server.Port, Me.Name, a.Length > 1 ? a[1] : password);
                    return "cdroom: joining (`cdroom` reports)";
                case "send":
                    if (server == null || a.Length < 2) return "error: cdroom send ITEM [PLAYER], after cdroom serve";
                    if (Item(a[1]) is not { } item) return "error: no item " + a[1];
                    var from = a.Length > 2 ? server.Slots.FirstOrDefault(s => s.Name == a[2]) : server.Slots.FirstOrDefault(s => s != Me);
                    server.Send(Me.Name, item, from?.Number ?? 0, 100 + Me.Received.Count);
                    return $"cdroom: sent {item} from {from?.Name ?? "the server"}; {Me.Received.Count} so far";
                case "drop": server?.Drop(); return "cdroom: every connection dropped";
                case "stop": server?.Stop(); return "cdroom: the server is gone";
                case "back":
                    if (server == null) return "error: cdroom serve first";
                    server.Start(server.Port);
                    return $"cdroom: the server is back at {server.Port}";
                case "heard":
                    if (server == null || a.Length < 2) return "error: cdroom heard LOCATION|ADDRESS";
                    long at = Location(a[1]);
                    return $"cdroom: {at} {(server.HasChecked(Me.Name, at) ? "heard" : "not heard")}; {Me.Checked.Count} in all";
                case "places": return Places(string.Join(" ", a.Skip(1)));
                case "give":
                    if (a.Length < 2 || CdRoom.Places == null || Item(a[1]) is not { } mine || !CdRoom.Places.Items.TryGetValue(mine, out var thing)) return "error: cdroom give ITEM";
                    return $"cdroom: {CdRoom.NameOf(thing)}: {PortGift.Read(thing.Gift)?.Give() ?? "given"}";
                case "connect": CdRoom.Connect(); return Status();
                case "disconnect": CdRoom.Room.Disconnect(); return Status();
                case "page": return "cdroom page: " + Plugin.Screen.OpenRoomPage();
                case "close": Plugin.Screen.Show(false); return "cdroom: closed";
                case "forget": CdRoom.ForgetTestFiles(); return "cdroom: forgotten";
                default: return "error: cdroom what?";
            }
        }

        // a made-up slot by the bundle's tools/ap_slot.py -> an error or null
        static string Sample(string file, string options)
        {
            var (_, script, error) = CdSeeds.Gen.Resolve();
            if (error != null) return error;
            var args = options.Split(':').Skip(1).SelectMany(o => ("--" + o).Split('=')).Prepend(file).ToList();
            var said = "";
            var code = CdSeeds.Gen.RunScript(Path.Combine(Path.GetDirectoryName(script), "ap_slot.py"), args, 60000, l => said = l ?? said, out error);
            return code == 0 ? null : error ?? $"ap_slot.py: exit {code}: {said}";
        }

        static string Status() =>
            $"cdroom: join {Plugin.Screen?.JoinState}; {CdRoom.Report()}; server {(server == null ? "none" : $"{server.PeerCount} connected, {Me.Checked.Count} checks, goal {Me.Goal}")}";

        // "352000100", or a name of the world's as room.json has it ("Knight", spaces as _)
        static long? Item(string text)
        {
            if (long.TryParse(text, out long number)) return number;
            var name = text.Replace('_', ' ');
            return CdRoom.Places?.Items.Values.FirstOrDefault(t => t.Name.Equals(name, StringComparison.OrdinalIgnoreCase))?.Id;
        }

        static long Location(string text)
        {
            if (text.Length > 6) return long.Parse(text);
            int address = Convert.ToInt32(text, 16);
            return CdRoom.Places?.Places.Values.FirstOrDefault(p => p.Address == address)?.Location ?? -1;
        }

        static string Places(string word)
        {
            if (CdRoom.Places is not { } room) return "cdroom: no room";
            string List(Func<PortRoom.Place, bool> f)
            {
                var found = room.Places.Values.Where(f).ToList();
                return $"{found.Count}{(found.Count == 0 ? "" : " [" + string.Join("; ", found.Take(12).Select(p => $"{p.Address:X6} {p.Line}")) + (found.Count > 12 ? "; ..." : "") + "]")}";
            }
            if (word != "") return $"cdroom: {word}: {List(p => p.Line.Contains(word, StringComparison.OrdinalIgnoreCase))}";
            return $"cdroom: {room.Places.Count} places; taken {List(room.Taken)}; closed {List(room.Closed)}; not told of {List(p => !p.Known)}";
        }
    }
}
