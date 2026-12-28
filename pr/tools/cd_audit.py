"""Career Day's offline audit: a set of seeds made and ported with no ROM and no game, then checked with the kit's
audits (kit/pr/tools/audit: gate.py is the runner, and says what each command does).

    python -B tools/cd_audit.py seeds [--force] [--only NAME ...]   make and port the seed set
    python -B tools/cd_audit.py run [--only NAME ...] [--audit A ...] [--all]
    python -B tools/cd_audit.py accept KEY "why" ... | accept --new "why"
    python -B tools/cd_audit.py list [--severity high]

The audits, on every seed:
  lint      scripts, lines and rows the port's files name that don't exist; the mod's lines with no text
  native    scripts of the remaster's that still run where the mod has its own event, or go by a story flag a
            ported game never sets (the Tycoon return); SNES triggers nothing in the room can fire
  rooms     SNES maps the player can get to that have no room, warps that arrive elsewhere, doors that lead elsewhere
            (`ways` writes a batch that asks the game itself which SNES map each shared room stands for)
  rewards   every reward slot of the seed obtainable, once
  snes      every event a trigger can start, on the original game in the emulator against the port's own event VM:
            flags, map, fights, rewards. Needs the mod's base ROMs (build/career-day/*.sfc: tools/cd_basedata.py
            assemble-website, and the legacy base); without them it says so and the other audits still run.
  damage    every weapon, monster, spell, item and job command: the same fights on the seed's SNES ROM and on the plain
            game's with the port's rows in it, both run by the game's own battle code (kit docs/rom-judge.md). Needs the
            same ROMs, and the plain game's.

A seed's port is the ROM-free one players get (cd_basedata.port_romfree). Needs the maintainer's files:
pr/games/ff5/vanilla (the game's extracted data) and data/cd_base*.bin. Known findings: data/audit/baseline.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import kitpath  # noqa: E402  (the kit's tools: the repository's kit/ submodule)
import cd_basedata  # noqa: E402
from audit import compare, ff5, gate, lint, native, party_ff5, rewards, rooms, walker  # noqa: E402
from audit.model import Port, finding  # noqa: E402

# The seed set: the website's defaults three times over (most players' seeds), each option the in-game screen offers
# switched away from its default at least once, and the legacy (progressive) base. A seed here costs seconds, so add
# one whenever a player's report came from options the set lacks.
SEEDS = [
    {"name": "web-12345", "seed": "12345"},
    {"name": "web-777", "seed": "777"},
    {"name": "web-4242", "seed": "4242"},
    {"name": "web-shops", "seed": "1001", "set": ["free_shops=true", "key_items_in_mib=true", "music_randomization=true",
                                                  "default_abilities=true", "learning_abilities=true"]},
    {"name": "web-bosses", "seed": "1002", "set": ["progressive_bosses=true", "remove_ned=true",
                                                   "portal_boss=Tetsudono", "enforce_all_jobs=true",
                                                   "boss_exp_percent=250"]},
    {"name": "web-plain", "seed": "1003", "set": ["trapped_chests=false", "tiering_config=false", "hints_flag=false",
                                                  "place_all_rewards=false", "exp_mult=1"]},
    # the options that make the porter read or do something else (cd_basedata.OPTION_SEEDS), but progressive rewards:
    # the ROM played here is the website's default base, whose code gives a chain's number as it stands. The legacy
    # base has the chains in its code, so its seeds compare them.
    *({"name": f"web-options-{seed}", "seed": seed,
       "set": [o for o in options if not o.startswith("progressive_rewards=")]}
      for seed, options in cd_basedata.OPTION_SEEDS),
    {"name": "legacy-20261213", "seed": "20261213", "legacy": True},
    {"name": "legacy-31337", "seed": "31337", "legacy": True},
]

PORT_NAME = "CdAudit"      # the mod name the audited ports carry


def make(spec, dest):
    """One seed: the generator's patch and spoiler, the ROM-free port, and what the porter knew about its rewards
    (port_report.json: the report, each reward slot's address, events and reward, each key item's flags)."""
    import cd_seed
    o = dict(cd_seed.LEGACY_DEFAULTS) if spec.get("legacy") else cd_seed.options_from(spec.get("set"))
    patch, spoiler, info = cd_seed.generate(spec["seed"], o, base=cd_seed.LEGACY_BASE if spec.get("legacy") else
                                            cd_seed.WEBSITE_BASE)
    asm = cd_seed.write_seed(dest, patch, spoiler, info)
    kept = {}
    cd_basedata.port_romfree(asm, PORT_NAME, os.path.join(dest, "port"), profile=info["base"], options=o,
                             done=lambda port: kept.update(port.seed_report()))
    with open(os.path.join(dest, "port_report.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(kept, f, indent=0, default=str)
    with open(os.path.join(dest, "cd_seed.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(info, spec=spec), f, indent=1)


def open_port(folder):
    from prkit import games
    return Port(folder, games.get("ff5").vanilla)


def rom_image(port):
    """The seed's SNES ROM (its base with the patch's writes) as a file beside the port, or None without the base."""
    import snes_asm
    base = cd_basedata._rom_path(port.info["base"])
    path = os.path.join(port.dir, "seed.sfc")
    if not os.path.exists(base):
        return None
    if not os.path.exists(path):
        with open(base, "rb") as f:
            rom = bytearray(f.read())
        for at, data in snes_asm.read_file(os.path.join(port.dir, "cd_seed.asm")).writes:
            rom[at:at + len(data)] = data
        with open(path, "wb") as f:
            f.write(rom)
    return path


# The SNES records, beside the base ROMs they were recorded from: build/career-day is one folder for every checkout
# (the train links it), and a record is named by a digest of all it depends on.
SNES_CACHE = os.path.join(PR, "..", "build", "career-day", "audit-snes")


def snes(port):
    image = rom_image(port)
    if image is None:
        # (high: a comparison that didn't run must not read as one that found nothing)
        return [finding("snes", "no-rom", port.info.get("base", "base"), "high",
                        f"the {port.info.get('base')} base ROM isn't on this machine: the SNES comparison didn't run")]
    return compare.run(port, image, work=PROFILE.work, cache=SNES_CACHE)


def vanilla_rom():
    """The original game's ROM (RPGe's translation, which the mod is a patch of), or None: the kit's own place for it
    (FF5_VANILLA_ROM, kit/build/ff5), else beside the base ROMs or in this checkout's build/ff5."""
    import ff5snes as F5
    for p in (F5.vanilla_rom_path(), os.path.join(PR, "..", "build", "career-day", F5.ROM_NAME),
              os.path.join(PR, "..", "build", "ff5", F5.ROM_NAME)):
        if os.path.exists(p):
            return p
    return None


def vanilla_triggers(port):
    """The triggers and NPCs the seed left exactly as the original game has them (kit ff5_events.vanilla_triggers),
    kept beside the port; None without the two ROMs."""
    import ff5_events as EV
    path = os.path.join(port.dir, "vanilla_triggers.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    image, van = rom_image(port), vanilla_rom()
    if image is None or van is None:
        return None
    with open(image, "rb") as f, open(van, "rb") as g:
        mod, vdata = f.read(), g.read()
    got = EV.vanilla_triggers(EV.Rom(mod, vdata), EV.Rom(vdata))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(got, f, separators=(",", ":"))
    return {str(k): v for k, v in got.items()}


def native_audit(port):
    port.vanilla_triggers = vanilla_triggers(port)
    out = native.run(port)
    if port.vanilla_triggers is None:
        # (high: without it every trigger of the original game counts as the mod's, and the list is mostly noise)
        out.append(finding("native", "no-rom", port.info.get("base", "base"), "high",
                           f"the {port.info.get('base')} base ROM or the original game's ROM isn't on this machine: "
                           "the original game's own triggers weren't told from the mod's"))
    return out


_judge = ff5.damage(rom_image, vanilla_rom)


def damage(port):
    """Every attack judged by the ROM (kit tools/audit/ff5.py), with FF V's tables and names found by the asset table the
    mod ships: a checkout of the train's has no disassembly."""
    import snes_rip
    snes_rip.set_assets("ff5", cd_basedata._data_paths(port.info["base"])[1])
    return _judge(port)


def _generator():
    import cd_seed
    return cd_seed.GENERATOR


PROFILE = gate.Profile(
    "career-day", __file__, PR, SEEDS, make, open_port,
    audits={"lint": lint.run, "native": native_audit, "rooms": rooms.run, "rewards": rewards.run, "snes": snes,
            "damage": damage},
    depends=[(kitpath.TOOLS, lambda f: f.endswith(".py")),
             (os.path.join(os.path.dirname(kitpath.TOOLS), "data"), lambda f: f.endswith(".json")),
             (HERE, lambda f: f.endswith(".py") and not f.startswith("cd_audit")),
             (os.path.join(PR, "data"), lambda f: f.endswith((".json", ".bin")) and "baseline" not in f),
             (_generator(), lambda f: f.endswith((".py", ".csv", ".txt", ".ini", ".json")))])

# What the walker saw in the game, per finding (kit tools/audit/walker.py): a finding the game showed harmless leaves
# the report, one it confirmed is high with what was seen.
EVIDENCE = os.path.join(PR, "data", "audit", "walker.json")
PROFILE.after = walker.after(EVIDENCE)
PROFILE.port_name = PORT_NAME
PROFILE.party = party_ff5


def walk(argv):
    """python -B tools/cd_audit.py walk [--only NAME ...] [--machine laptop+cd] [--workshop PR] [--limit N] [--dry]
                                        [--event N[:A,A] ...] [--trigger M:X,Y ...] [--recheck]
                                        [--starts [STATE ...]] [--logs FILE ...] [--blind] [--dll FILE]

    Plays every candidate that has no evidence yet, port by port, on a test machine (the maintainer's workshop: its
    tools/remote_batch.py runs the batch, its Extra Options FF V build hosts the port), and writes what the game did
    to data/audit/walker.json. The next `run` reads it."""
    import argparse
    ap = argparse.ArgumentParser(prog="cd_audit.py walk", description=walk.__doc__)
    ap.add_argument("--only", nargs="+", metavar="NAME")
    ap.add_argument("--machine", default="laptop+cd")
    ap.add_argument("--workshop", default=os.environ.get("PRKIT_WORKSHOP") or r"C:\Projects\Gamedev\ffpr\workshop\pr",
                    help="the workshop's pr folder (PRKIT_WORKSHOP)")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--per-launch", type=int, default=150)
    ap.add_argument("--dry", action="store_true", help="write the batches, run nothing")
    ap.add_argument("--event", nargs="+", type=walker.event_play, default=[], metavar="N[:A,A]",
                    help="SNES events to play as well, finding or not, set against the SNES's record; :A,A what the party "
                         "answers the event's questions (0 yes, 1 no)")
    ap.add_argument("--trigger", nargs="+", default=[], metavar="M:X,Y",
                    help="triggers to play as well, by SNES map and cell (any the router answers, through an object "
                         "or by cell); @FILE reads a JSON list of [map, x, y]")
    ap.add_argument("--recheck", action="store_true",
                    help="play the remaster's scripts the walker saw running and the audit no longer lists again, "
                         "instead: what is quiet now leaves walker.json")
    ap.add_argument("--starts", nargs="*", metavar="STATE",
                    help="instead: the scenes that can depend on who is in the party, from the start states a player can "
                         "arrive in (kit audit/party_ff5.plays: full, krile, trio, tower, chain; all of them without a "
                         "name; with --event only those scenes)")
    ap.add_argument("--logs", nargs="+", default=[], metavar="FILE",
                    help="with --starts: judge the run logs of the same cases again, nothing is played")
    ap.add_argument("--blind", action="store_true",
                    help="the game without a graphics device, several times as fast on a shared machine (nothing here is "
                         "judged by a picture)")
    ap.add_argument("--dll", help="the host build to use (one this command made before), not built again")
    a = ap.parse_args(argv)
    if a.starts is not None:
        walker.play_starts(PROFILE, EVIDENCE, a.workshop, a.machine, rom_image, SNES_CACHE, only=a.only,
                           per_launch=a.per_launch, dry=a.dry, names=a.starts, events=[p.event for p in a.event], dll=a.dll, logs=a.logs,
                           blind=a.blind)
        return 0
    triggers = []
    for t in a.trigger:
        if t.startswith("@"):
            with open(t[1:], encoding="utf-8") as f:
                triggers += [tuple(r) for r in json.load(f)]
        else:
            m, _, xy = t.partition(":")
            triggers.append((int(m), *(int(v) for v in xy.split(","))))
    stats = walker.walk(PROFILE, EVIDENCE, a.workshop, a.machine, rom_image, SNES_CACHE, only=a.only, limit=a.limit,
                        per_launch=a.per_launch, dry=a.dry, events=a.event, triggers=triggers, recheck=a.recheck, dll=a.dll,
                        blind=a.blind)
    for s in stats:
        print(s)
    return 0


def ways(argv):
    """python -B tools/cd_audit.py ways SEED OUT.json [--shots DIR]

    A batch for the workshop's tools/remote_batch.py (the mod's zip in CD_ZIP): the seed made in the game, then one way
    into each SNES map that shares its room with others and into each room of the port's own (kit audit/rooms.cases); a
    picture of the port's own rooms in DIR."""
    import argparse
    ap = argparse.ArgumentParser(prog="cd_audit.py ways", description=ways.__doc__)
    ap.add_argument("seed", help="a seed of the set with the website's default options (web-12345)")
    ap.add_argument("out")
    ap.add_argument("--shots", default="C:/Projects/Gamedev/ff6-mod/pr/build/shots/cd-ways")
    a = ap.parse_args(argv)
    port = open_port(next(d for d in gate.seeds(PROFILE, [a.seed])))
    number, game = next(s["seed"] for s in SEEDS if s["name"] == a.seed), port.table("map", game=True)
    fail = r"Exception|\[Error|cdgen: error"
    reqs = [{"id": "cw-setup", "from": "the zip's first start makes the PR files the port reads",
             "steps": ["titlesettle", "cd"], "pass": ["cd: game data made"], "fail": fail, "keep_going": False},
            {"id": "cw-gen", "from": f"seed {number} made in the game and hosted",
             "steps": [f"cdgen {number}", "until cdgen: (seed|error) 900 check cd every 5",
                       "until host: hosting 60 check snesev host every 2"],
             "pass": [f"cdgen: seed {number} "], "fail": fail, "keep_going": False},
            {"id": "cw-start", "from": "the New Game, past its opening",
             "steps": walker.START[2:-1], "pass": ["matched: scene field; map"], "fail": fail, "keep_going": False}]
    for c in rooms.cases(port):
        todo, passes = rooms.steps(c)
        if c["map"] not in game:
            todo[-1:-1] = ["backdrop", f"shot {a.shots}/snes_{c['snes_map']}.png"]
        way = "a scene's warp" if c["from"] is None else "from SNES map {} at ({},{})".format(*c["from"])
        reqs.append({"id": f"cw-{c['snes_map']}", "from": f"SNES map {c['snes_map']}: {way} {' '.join(c['set'])}".rstrip(),
                     "steps": todo, "pass": passes, "fail": fail, "keep_going": True})
    doc = {"name": "cd-maps", "mod": "cd", "about": "generated by Career Day's tools/cd_audit.py ways: edit that, not this",
           "runs": [{"name": "cd-maps", "kind": "kit", "game": "ff5", "graphics": True, "minutes": 15 + len(reqs) // 10,
                     "reqfile": "prkit_test.request",
                     "set": {"savesandbox": "C:/Projects/Gamedev/ff6-mod/pr/build/ff5_check/saves"}, "requests": reqs}]}
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1)
    print(f"{a.out}: {len(reqs) - 3} way(s)")
    return 0


if __name__ == "__main__":
    own = {"walk": walk, "ways": ways}.get(sys.argv[1] if len(sys.argv) > 1 else "")
    sys.exit(own(sys.argv[2:]) if own else gate.main(PROFILE))
