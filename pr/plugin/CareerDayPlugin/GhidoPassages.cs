using System.Collections.Generic;
using PrKit.Events;
using static PrKit.Events.PrScriptBuilder;

namespace CareerDay
{
    // Ghido's five chests share one stone. The native scripts ask their own questions and move
    // the stone a second time. Mirror only the tile writes the seed actually runs, including
    // the calls on returning through a door. Bind at runtime so existing ports get the repair.
    internal static class GhidoPassages
    {
        const int Chests = 371, Switch = 370;

        internal static void Bind(int ev)
        {
            if (ev != 814 && (ev < 871 || ev > 886)) return;
            var vm = SnesEventRunner.Vm;
            var p = vm.Package;
            if (vm.SnesMap != 345 || !p.Events.TryGetValue(ev, out int at)) return;
            int room = ev == 814 || ev == 886 ? Switch : Chests;
            // The short stone and switch routines are straight-line code ending in FF.
            for (int n = 0; n < 32 && p.Byte(at) is >= 0 and < 255; n++)
            {
                var ins = vm.Decode(at);
                if (ins == null || ins.Size <= 0) break;
                if (ins.Code == 0xF3 && !p.TryOps(at, room, out _) &&
                    Tile(ev, p.Byte(at + 1), p.Byte(at + 2), p.Byte(at + 3), p.Byte(at + 4)) is { } ops)
                    p.PrOpsRoom[(at, room)] = ops;
                at += ins.Size;
            }
        }

        static SnesEventPackage.Ops Tile(int ev, int x, int y, int size, int tile)
        {
            if (ev == 814 && x == 46 && y >= 19 && y <= 21 && tile == 0x41)
                return new SnesEventPackage.Ops(); // the PR plays the entire animation on the final write
            if (ev == 886 && (x, y, size, tile) == (46, 18, 0x41, 0x41))
            {
                var wall = Puppets((31, Make("PlayAnim", r: new[] { 1.3, 0, -0.2 })),
                    (27, Make("Hide")), (28, Make("Hide")), (15, Make("Hide")));
                wall.Main.Add(Make("SetFlag", new object[] { 38 }, new[] { "ScenarioFlag2" }));
                return wall;
            }

            if (size == 0x20 && tile is 0x7E or 0x7F)
            {
                bool open = tile == 0x7E;
                SnesEventPackage.Ops Door(int blocker, int gate, int flag)
                {
                    var ops = Puppets((blocker, Make(open ? "Hide" : "Show")), (gate, Cue(open)));
                    // The center door is open by default. Its flag means closed.
                    ops.Main.Add(Flag(flag, open != (flag == 176)));
                    return ops;
                }
                return (x, y) switch
                {
                    (39, 44) => Door(41, 35, 174),
                    (29, 42) => Door(38, 37, 175),
                    (33, 41) => Door(39, 33, 176),
                    (36, 43) => Door(40, 34, 177),
                    (41, 44) => Door(42, 36, 178),
                    _ => null
                };
            }
            int chest = (x, y) switch { (32, 48) => 16, (36, 48) => 17, (34, 50) => 18,
                                        (32, 52) => 19, (36, 52) => 20, _ => 0 };
            if (chest == 0 || size != 0 || tile is not (0x02 or 0x12)) return null;
            bool empty = tile == 0x12;
            var stone = Puppets((chest, Cue(empty)));
            // 885 also closes the center on re-entry, without picking up the stone.
            if (ev != 885) stone.Main.Add(Flag(179, empty));
            return stone;
        }

        static Op Flag(int flag, bool set) => Make(set ? "SetFlag" : "ResetFlag", new object[] { flag }, new[] { "ScenarioFlag1" });
        static Op Cue(bool on) => Make("CueAnim", r: new[] { on ? 1.0 : 0.0 });

        // As in sc_e_0252 and sc_e_0254, run the visual and collision changes together.
        static SnesEventPackage.Ops Puppets(params (int Entity, Op Action)[] parts)
        {
            var ops = new SnesEventPackage.Ops();
            var body = new List<Op> { Make("Nop", kind: 2, label: "change") };
            ops.Main.Add(Make("Call", new object[] { "@change" }));
            for (int i = 0; i < parts.Length; i++)
                body.Add(Make("SetPuppet", new object[] { i, parts[i].Entity, $"@part{i}" }, kind: 2));
            body.Add(Make("ExecPuppet", new object[] { 0 }, kind: 2));
            body.Add(Make("Return", kind: 2));
            for (int i = 0; i < parts.Length; i++)
            {
                body.Add(Make("Nop", kind: 2, label: $"part{i}"));
                parts[i].Action.Kind = 2;
                body.Add(parts[i].Action);
                body.Add(Make("Exit", kind: 2));
            }
            ops.Blocks.Add(("change", body));
            return ops;
        }
    }
}
