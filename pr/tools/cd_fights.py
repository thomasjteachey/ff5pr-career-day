"""Every event battle of a Career Day seed, fought in the game to its own end (kit tools/audit/fights.py).

    python -B tools/cd_fights.py [--only SEED ...] [--fight KEY ...] [--machine laptop+cd] [--workshop PR]
                                 [--whole N] [--beside SEED ...] [--every] [--flee | --lose] [--dll DLL] [--dry]
                                 [--read LOG ...]
    python -B tools/cd_fights.py --data [--only SEED ...]

    --only     the audit's seeds to play (cd_audit.py's SEEDS), else all: the first --whole of them in full (1), a later
               one only the battles no earlier seed had
    --beside   seeds played before: only the battles they don't have
    --fight    only these: event:1310, event:1310:second, box:Map_30181_4:e5, box (cd_audit.py seeds makes the seeds;
               --dry lists nothing but writes the batch and the cases)
    --flee     the party runs from each battle it may run from
    --lose     the party (level 1, no gear, no commands) falls: a launch per battle, so name them with --fight
    --read     judge a run's log again instead of playing
    --data     no game: the seeds' monsters against their ROMs, for a stat the port left as the game had it

The party: four of level 99, a Ragnarok and the best gear each, fighting by auto battle, kept on their feet. The
monsters keep their HP and nobody ends a battle. Results: build/audit/fights/results.json, the table fights.md, a sheet
of pictures per fight in shots/<seed>/ (one per line-up of the battle)."""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cd_audit  # noqa: E402  (kitpath: the kit's tools)
from audit import ff5, fights, gate  # noqa: E402

# FF V content ids: 93 Ragnarok, 239 Crystal Armor, 203 Ribbon, 252 Hermes' Sandals.
# Keep pace with SomberMage's healing on the third form without changing the battle.
PARTY = ["fixture join 2 3 4", "fixture job party 1", "fixture level party 99", "fixture give 93 4 239 4 203 4",
         "fixture optimize party", "fixture give 252 4", *(f"equip c{i} 252 5" for i in range(1, 5)), "fixture heal"]
WEAK = ["fixture join 2 3 4", "fixture level party 1", "fixture heal"]
# Ramuh: his statue asks twice (event 166), and the fight begins under the party that said yes (event 681)
AFTER = {681: (166, (0, 0))}
DRAWS = {1765: (0, 3)}      # the Gil Cave's turtle: a step in eight
ENDING_LINES = 60       # an event with this much text is the last fight's: the ending and its credits follow


def ends(_seed, ev, event):
    return len(set(ev.effects(event).lines)) > ENDING_LINES


def data(only):
    """The monsters' data of the seeds' ports (kit tools/audit/ff5.py); -> 1 with a finding that isn't low."""
    import cd_basedata
    import ff5_idmap
    import ff5snes
    import snes_rip
    vanilla = cd_audit.vanilla_rom()
    if not vanilla:
        raise SystemExit("cd_fights: --data needs the original game's ROM (cd_audit.vanilla_rom)")

    def game(path):
        with open(path, "rb") as f:
            return ff5snes.Game(f.read())
    bad = 0
    for folder in gate.seeds(cd_audit.PROFILE, only):
        port = cd_audit.open_port(folder)
        snes_rip.set_assets("ff5", cd_basedata._data_paths(port.info["base"])[1])
        found = ff5.audit(game(vanilla), lambda p: game(cd_audit.rom_image(p)), ff5_idmap.load())(port)
        found = [f for f in found if f["severity"] != "low"]
        print(f"{port.name}: {len(found)} monster value(s) left as the game had them")
        for f in found:
            print(f"  {f['text']}")
        bad += len(found)
    return 1 if bad else 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="cd_fights.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+")
    ap.add_argument("--fight", nargs="+")
    ap.add_argument("--machine", default="laptop+cd")
    ap.add_argument("--workshop", default=os.environ.get("FFPR_WORKSHOP", r"C:\Projects\Gamedev\ffpr\workshop\pr"))
    ap.add_argument("--whole", type=int, default=1)
    ap.add_argument("--beside", nargs="+", default=())
    ap.add_argument("--every", action="store_true")
    way = ap.add_mutually_exclusive_group()
    way.add_argument("--flee", action="store_true")
    way.add_argument("--lose", action="store_true")
    ap.add_argument("--dll")
    ap.add_argument("--per-launch", type=int, default=60)
    ap.add_argument("--turbo", type=int, default=4)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--read", nargs="+")
    ap.add_argument("--data", action="store_true")
    a = ap.parse_args(argv)
    if a.data:
        return data(a.only)
    if a.lose and not a.fight:
        ap.error("--lose needs --fight: each loss takes a launch")
    stats = fights.run(cd_audit.PROFILE, a.workshop, a.machine, cd_audit.rom_image, cd_audit.SNES_CACHE, WEAK if a.lose else PARTY, only=a.only,
                       wanted=a.fight, dll=a.dll, dry=a.dry, ends=ends, every=a.every, whole=a.whole, per_launch=a.per_launch,
                       read=a.read, turbo=a.turbo, way="lose" if a.lose else "flee" if a.flee else "win",
                       beside=a.beside, after=AFTER, draws=DRAWS)
    return 1 if any(s.get("fault") or s.get("not played") for s in stats) else 0


if __name__ == "__main__":
    sys.exit(main())
