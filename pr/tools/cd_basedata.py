"""Career Day's ROM-free seed port: the table data shipped for the website and legacy bases.

A seed is Career Day's base plus the seed's patch (tools/cd_seed.py). The FF V porter (tools/port_ff5.py) reads the
vanilla image (JP 1.0 + RPGe) and the seed's; this keeps only the bytes it reads (kit tools/snes_basedata.py traces a
port of several seeds), less:
  - code: what the porter's code scanners find (where the field code reads its tables, the known patches, Career
    Day's own event commands, reward slots and key item routines) is kept as facts (snes_basedata @fact), not code;
  - the base's bytes around the tables a seed writes (seed_tables) and whole tables a port reads a record of;
  - vanilla's text (RPGe's English isn't shipped, docs/ff5-career-day-scope.md "Text"): every vanilla string is
    zeroed, and the base's strings equal to it too, so both read as empty and the port sees them unchanged; a digest
    of each vanilla string (as the port compares it: shown) tells a seed's string that reads as vanilla's, which is
    zeroed too at seed time (snes_basedata.zero_shared / rezero). A line that is RPGe's with a name changed counts as
    equal (not_ours). Only the lines Career Day wrote are carried.

    python tools/cd_basedata.py build [SEED.asm ...]   (dev, with the ROMs) -> data/cd_base*.bin
    python tools/cd_basedata.py check [SEED.asm ...]   (dev) each seed's ROM-free port = its port from the ROMs
    python tools/cd_basedata.py romfree SEED.asm OUT  the ROM-free port alone (no ROM file may be opened)
    python tools/cd_basedata.py info

Use --profile website for the website base and supply patches from cd_seed.py's default settings. The legacy
profile defaults to the original fixtures (build/career-day-gen). Use --rom to select a local assembled base.
`check` compares every output file byte for byte with no ROM opened during the ROM-free port.
"""
import argparse
import ast
import base64
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
PR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
try:
    import kitpath  # noqa: E402,F401  (the kit's tools: the public repository's kit/ submodule)
except ImportError:
    pass
import ff5_basedata as FB  # noqa: E402
import snes_basedata as BD  # noqa: E402
import cd_options  # noqa: E402
import cd_track  # noqa: E402
from cd_seed import LEGACY_BASE, WEBSITE_BASE, saved  # noqa: E402

# where the port finds FF V's tables and text and how the text is encoded: an asset table (kit snes_rip RipList.table)
# made here from the disassembly's asset list, so the shipped generator carries none of the disassembly's files
DATA = {
    LEGACY_BASE: ("cd_base.bin", "cd_assets.json"),
    WEBSITE_BASE: ("cd_base_website.bin", "cd_assets_website.json"),
}
ZEROED = "__zeroed_text__"      # facts entry: {record: digest} of the text records zeroed in both images
# Career Day's lines this port tells itself, by base: in our own words (it changed what they mean but left most of
# RPGe's wording), or as another vanilla line
LINES = os.path.join(PR, "data", "cd_dialogue.json")
# Career Day's own entries for the kit's known-patch catalogue (kit tools/patch_catalog.py): registered with the kit's
# catalogue whenever a port reads the ROMs (_roms), so the porter's scan knows Career Day's code
CATALOG = os.path.join(PR, "data", "snes_patches_careerday.json")
# The known code patches the porter must find in each base: from them it takes the chest reward codes, the reward
# chains, the WarpShard's rooms (Career Day's own maps: the opening and the warp area) and the warp flags. A scan without
# CATALOG finds none of them and the base data would lose them all.
PATCHES = {
    LEGACY_BASE: ("careerday/chest-reward-types", "careerday/progressive-rewards", "careerday/warpshard",
                  "careerday/warp-flags"),
    WEBSITE_BASE: ("careerday/chest-reward-types", "careerday/warpshard", "careerday/warp-flags"),
}
KNOWN_PATCHES = "port_ff5.known_patches("   # the recorded fact's key
# How many escapes the Chicken Knife and the Brave Blade count in each base's battle code, whatever the party ran from
# (open_world.asm, "max power in battle"; kit port_ff5.port_weapon_rules): code, which the shipped data leaves out
ESCAPES = {LEGACY_BASE: {"chicken_knife": 127, "brave_blade": 0}, WEBSITE_BASE: {"chicken_knife": 255, "brave_blade": 0}}
ROM = {LEGACY_BASE: "careerday_base.sfc", WEBSITE_BASE: "careerday_website_base.sfc"}
WORK = os.path.join(PR, "build", "career-day-gen", "basedata")
# generated seeds (the fixture seed 6477790 isn't one: their repo's ROM was assembled with other options, so its patch
# also rewrites code, $F0/$F8; a generated seed writes data only)
SEEDS = [os.path.join(PR, "build", "career-day-gen", "s12345", "cd_seed.asm"),
         os.path.join(PR, "build", "career-day-gen", "s777", "cd_seed.asm")]


# Seeds with the options the website builds into its base ROM (cd_base_options), for the website profile's build, check and
# bundle trace: between them they read every table and event such a seed can. An option added there goes into one of these.
OPTION_SEEDS = (
    ("5001", ("world_lock=0", "abbreviated=no", "free_tablets=4", "grantkeyitems=yes", "starting_cara=yes",
              "progressive_rewards=yes", "everysteprandomencounter=yes", "kuzar_credits_warp=yes", "remove_flashes=no")),
    ("5002", ("world_lock=2", "end_on_exdeath1=yes", "free_tablets=2", "fjf=yes", "item_randomization=yes",
              "randomize_loot=full")),
    ("5003", ("fjf=yes", "fjf_num_jobs=2", "fjf_strict=yes", "randomize_loot=variable", "exp_mult=1", "battle_speed=1",
              "lenna_name=Reina", "cara_name=Kururu", "combat_rules=pr", "atb=pr", "spoiler_log=yes")),
)

# A seed that leaves the base's own tables and lines alone where the others write over them (no hints: the people who tell
# them say what the base has them say), for the website profile's build and check, and the audit's set (web-plain).
PLAIN_SEED = ("1003", ("trapped_chests=false", "tiering_config=false", "hints_flag=false", "place_all_rewards=false",
                       "exp_mult=1"))


def option_seeds(folder=None):
    """OPTION_SEEDS and PLAIN_SEED made in build/ -> their patches"""
    import cd_seed
    out = []
    for seed, options in (*OPTION_SEEDS, PLAIN_SEED):
        patch, spoiler, info = cd_seed.generate(seed, cd_seed.options_from(options))
        dest = os.path.join(folder or os.path.join(PR, "build", "option-seeds"), seed)
        out.append(cd_seed.write_seed(dest, patch, spoiler, info))
        with open(os.path.join(dest, "cd_seed.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(info, f, indent=1)
    return out


def assemble_website(jp_rom, asar, out):
    """Reproduce the pinned Career Day server's base locally with a clean FF V Japan 1.0 ROM and Asar 1.91."""
    import tempfile
    import zlib
    import snes_patch as SP
    from cd_seed import DEFAULTS, GENERATOR, defines

    rom = SP.unheader(Path(jp_rom).read_bytes())
    if zlib.crc32(rom) != 0xc1bc267d:
        raise SystemExit("cd_basedata: assembly needs a clean FF V Japan 1.0 ROM")
    source = Path(GENERATOR)
    patches = source / "patches"
    for patch in ("ff5_lr_menu-1.0.ips", "ff5_optimize.ips", "ff5_reequip.ips"):
        rom = SP.apply_ips(rom, (patches / patch).read_bytes())
    header = bytes.fromhex("0001008000000000aabb040000000000").ljust(512, b"\0")
    rom = SP.apply_ips(header + rom, (patches / "rpge.ips").read_bytes())
    flags = dict(dash=1, learning=1, pitfalls=1, passages=1, double_atb=0, boss_exp=1, vanillarewards=0)
    flags.update(defines(DEFAULTS))
    command = [str(Path(asar).resolve()), "--fix-checksum=off", "--no-title-check"]
    for name, value in flags.items():
        command.extend(("--define", f"{name}={value}"))
    with tempfile.TemporaryDirectory(prefix="cd-website-") as directory:
        work = Path(directory) / "base.smc"
        work.write_bytes(rom)
        subprocess.run([*command, "all_patches.asm", str(work)], cwd=source / "career_day" / "asm", check=True)
        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(SP.unheader(work.read_bytes()))
    print(f"website base -> {out}")


def _rom_path(profile):
    return os.path.join(os.path.dirname(PR), "build", "career-day", ROM[profile])


def _data_paths(profile):
    return tuple(os.path.join(PR, "data", f) for f in DATA[profile])


def _roms(profile=LEGACY_BASE, rom=None):
    import ff5snes as F5
    import patch_catalog as PCat
    import snes_patch as SP
    PCat.add_catalog(CATALOG)       # a port from the ROMs scans for Career Day's patches
    with open(F5.vanilla_rom_path(), "rb") as f:
        van = SP.unheader(f.read())
    base = SP.load(rom or _rom_path(profile), van)
    return van, base


# Raise when a change alters ported seeds: the plugin re-ports seeds whose version differs. CdSeeds.cs
# CurrentVersion must match (tests/test_cd.py checks).
# 5: blank lines a seed clears stay blank (an older port showed the shared line).
# 6: the package carries the native story flags (kit data/snes_native_flags.json) and BGM fades;
#    blanked lines come from the kit (snes_basedata.blanked).
# 7: a native story flag whose scene Career Day cut reads as set (kit: snes_native_flags.json's scene events), so the
#    remaster's own Tycoon return (sc_e_0037) no longer plays on entering Tycoon.
# 8: restore missing NPC dialogue using the kit's mappings for scripted NPCs.
# 9: event gil rewards are the SNES amounts (kit ff5_events: opcode AF gives ten times its operand; kit #144).
# 10: a new game starts with the SNES's gil: the remaster's own 500 (INIT_GIL) is cleared, the opening grants its 500
#     (kit snes_port.set_start, ff5_events.NEW_GAME_GIL). Before, a new game had 1000.
# 11: event battles fight the mod's own enemy groups (nearly every boss was another); the remaster's scenes, rewards
#     and people a mod cut are gone from its scripts; every reachable trigger, map, song, sound, line, event command
#     and start item is ported (kit PR 181).
# 12: a magic shop asks Career Day's prices, and Four Job Mode keeps the menu open while two share a job.
# 13: Track names each check without telling its reward, and knows a taken one by its event (kit write_track "name", "marks").
# 14: Track says which checks are in reach and what the others need (kit write_track "needs", "worlds", "shares"), places
#     every check, and names a random ability once it is taken.
# 15: Track keeps the hints the player has heard (kit write_track "hints").
# 16: a chest that gives a job, an ability, a progressive reward or another player's thing stays open once opened
#     (kit port_ff5.chest_scripts, own_line); a gil reward is the game's own GetItem.
# 17: doors, gate switches, story objects, vehicle landings and world music follow the seed.
# 18: the WarpShard timer flags cancel the remaster clock too.
# 19: the events say when a room they warp to is lit (kit ff5_events.LIGHT): it stays black until they have set it up.
PORT_VERSION = "19"


def line_texts(profile):
    """{line id: our words, or the vanilla line's id it says}: data/cd_dialogue.json's lines of a base."""
    with open(LINES, encoding="utf-8") as f:
        return json.load(f)["lines"].get(profile, {})


def not_ours(profile):
    """zero_shared's same(): a dialogue record that is RPGe's sentence with a name changed (the port shows the PR's own
    line for it), or one LINES tells in our words."""
    import snes_line_map as SL
    ours = line_texts(profile)

    def same(key, van, mod):
        stem, i = key.rsplit(":", 1)
        return stem.startswith("dlg") and (i in ours or SL.reworded(FB.shown(key, mod), FB.shown(key, van)))
    return same


def declared(ids):
    """[{id, data}] of CATALOG's patches a seed's options add to the shipped base (cd_options.patches)"""
    with open(CATALOG, encoding="utf-8") as f:
        by_id = {p["id"]: p for p in json.load(f)["patches"]}
    return [{"id": i, "data": by_id[i]["pr"]["data"]} for i in ids]


def warp_timer(pkg):
    """Mirror the WarpShard's timer cancellation in the PR and kit clocks."""
    import ff5_events as events

    # open_world/warp_area.asm. After warping to map 510 this event clears NPC
    # flags 538..53F instead of issuing 7C. Keep the writes and mirror the first.
    warp = bytes.fromhex("E1 FE 01 03 13 00")
    clears = b"".join(bytes((0xCB, i, 5)) for i in range(0x38, 0x40))
    code = base64.b64decode(pkg["code"])
    start = pkg["events"][138]
    pos = code.find(warp + clears, start, pkg["events"][139])
    if pos < 0:
        return False
    row = pkg["pr_ops"].setdefault(str(pos + len(warp)), {"ops": []})
    stop = events.timer_ops(0x7C, b"", (), events.pr_op)
    if row["ops"][-len(stop):] != stop:
        row["ops"].extend(stop)
    return True


def _port(mod, name, van, out, cleared_dialogue=(), profile=LEGACY_BASE, options=None, done=None, room=None):
    import cd_room
    import port_ff5 as PF
    if os.path.isdir(out):
        shutil.rmtree(out)
    ask = cd_options.port_settings(options or {})
    p = PF.Port(mod, name, van, out=out, combat=ask["combat"], atb=ask["atb"],
                declared=declared(cd_options.patches(options or {})), others=cd_room.others(room) if room else None)
    p.combat_settings = ask["settings"]
    p.escapes = ESCAPES[profile]
    p.cleared_lines = tuple(cleared_dialogue)
    p.line_texts = line_texts(profile)
    cd_track.tell(p, options)
    p.log = lambda *a, **k: None
    if room:
        cd_room.before_port(room, p)
    p.run()
    vm = Path(out) / "event_vm.json"
    if vm.is_file():
        from snes_event_common import write_json
        pkg = json.loads(vm.read_text(encoding="utf-8"))
        if warp_timer(pkg):
            write_json(str(vm), pkg)
    if room:
        cd_room.write_room(room, out)
    if done:
        done(p)
    with open(os.path.join(out, "cd_port_version.txt"), "w", encoding="ascii") as f:
        f.write(PORT_VERSION + "\n")
    return out


def seed_tables(seed, join=0x1000):
    """the base's bytes around a seed's writes: the tables a seed fills (Career Day's reward chains end where the
    seed's list does, so another seed reads a few more of the base's bytes)"""
    import snes_asm
    out = set()
    for s, e in BD.regions((o + k for o, b in snes_asm.read_file(seed).writes for k in range(len(b))), join):
        if e - s <= 0x10000:
            out.update(range(s, e))
    return out


def _trace(seed, profile, rom, table, work):
    """({image: offsets read}, facts, assets read) of one seed's port, in a process of its own (table: --assets)"""
    import snes_patch as SP
    import snes_rip as R
    if table:
        R.set_assets("ff5", table)
    van, base = _roms(profile, rom)
    BD.reset()
    BD.record()
    mod = SP.load(seed, van, base=base)
    _port(BD.Traced(mod, "mod"), "CdBaseTrace", BD.Traced(van, "vanilla"), work, profile=profile,
          options=saved(seed).get("options"))
    offsets = {k: set().union(*whos.values()) for k, whos in BD.reads().items()}
    offsets.setdefault("mod", set()).update(seed_tables(seed))
    return {k: BD.regions(v, 0) for k, v in offsets.items()}, BD.facts(), set(R.RipList.seen)


def build(seeds, profile=LEGACY_BASE, rom=None, table=None):
    import concurrent.futures as CF
    import snes_rip as R
    van, base = _roms(profile, rom)
    path, assets = _data_paths(profile)
    offsets = {"vanilla": set(), "mod": set()}
    if os.path.exists(path):        # what the seeds of an earlier build read stays in: another seed reads it again
        for label, (_size, regs) in BD.load(path, sparse=True)[0].items():
            for s, d in regs:
                offsets[label].update(range(s, s + len(d)))
    facts = {}
    R.RipList.seen.clear()
    with CF.ProcessPoolExecutor(min(3, len(seeds))) as pool:
        jobs = [pool.submit(_trace, seed, profile, rom, table, os.path.join(WORK, f"trace{n}"))
                for n, seed in enumerate(seeds)]
        traces = [j.result() for j in jobs]
    for seed, (reads, found, seen) in zip(seeds, traces):
        for label, regs in reads.items():
            for s, e in regs:
                offsets[label].update(range(s, e))
        R.RipList.seen |= seen
        for k, v in found.items():
            if facts.get(k, v) != v:
                raise SystemExit(f"cd_basedata: {k} differs between seeds (a seed changes code?)")
            facts[k] = v
        print(f"traced {os.path.basename(os.path.dirname(seed)) or seed}: {len(offsets['mod'])} mod bytes, "
              f"{len(offsets['vanilla'])} vanilla bytes, {len(facts)} facts")
    missing = missing_patches(facts, profile)
    if missing:
        import patch_catalog as PCat
        raise SystemExit(f"cd_basedata: the {profile} base lacks {', '.join(missing)}: the port's patch scan didn't "
                         f"find them (catalogues {', '.join(PCat.catalog_paths())}), so seeds would lose Career Day's own "
                         "maps, warp flags and chest rewards")
    regs = {k: BD.regions(FB.whole_assets(v, van)) for k, v in offsets.items()}
    v, b, kept = BD.zero_shared(van, base, FB.text_records(van, base), FB.shown, not_ours(profile))
    n = len(kept)
    facts[ZEROED] = repr(kept)
    with open(assets, "w", encoding="utf-8", newline="\n") as f:
        json.dump(FB.assets().table(), f, indent=0, sort_keys=True)
        f.write("\n")
    size = BD.write(path, {"vanilla": (len(van), regs["vanilla"], v), "mod": (len(base), regs["mod"], b)}, facts)
    total = {k: sum(e - s for s, e in r) for k, r in regs.items()}
    print(f"cd_base: vanilla {total['vanilla']} bytes in {len(regs['vanilla'])} regions, base {total['mod']} in "
          f"{len(regs['mod'])}; {n} vanilla text records zeroed; {len(facts)} facts; {size} bytes -> {path}; "
          f"asset table {os.path.getsize(assets)} bytes -> {assets}")


def missing_patches(facts, profile):
    """The patches PATCHES names for the profile that the recorded known_patches fact lacks (all when it is absent)."""
    found = set()
    for k, v in facts.items():
        if k.startswith(KNOWN_PATCHES):
            found |= {p["id"] for p in ast.literal_eval(v)}
    return [p for p in PATCHES[profile] if p not in found]


def base_wording(profile):
    """[(line id, share)] of a base data file's own lines that are RPGe's wording (the kit's ff5_line_map.copied)"""
    import ff5_line_map as LM
    import snes_rip as R
    path, assets = _data_paths(profile)
    before = R._ASSETS.get("ff5")
    R.set_assets("ff5", assets)
    try:
        return LM.copied(BD.load(path)[0]["mod"])
    finally:
        R.set_assets("ff5", before)


def missing_battle_data(regions):
    """Older sparse bases read omitted records as zeros. Check the Fight command and passive skills before packaging."""
    import ff5_battle as battle
    start, _, size = battle.COMMAND_RECORDS
    skills, count, width = battle.SKILLS
    required = [("Fight", start + battle.FIGHT * size, size), ("passive skills", skills, count * width)]
    return [name for name, pos, length in required
            if not any(offset <= pos and pos + length <= offset + len(data) for offset, data in regions)]


def verify(profile):
    """Refuse a base that lacks required patches or battle data, or still carries RPGe's wording."""
    path, _ = _data_paths(profile)
    images, facts = BD.load(path, sparse=True)
    missing = missing_patches(facts, profile) + missing_battle_data(images["mod"][1])
    if missing:
        raise SystemExit(f"cd_basedata: data/{os.path.basename(path)} lacks {', '.join(missing)}: rebuild it with "
                         f"tools/cd_basedata.py build --profile {profile}")
    copied = base_wording(profile)
    if copied:
        raise SystemExit(f"cd_basedata: data/{os.path.basename(path)} carries {len(copied)} lines in RPGe's words "
                         f"({', '.join(str(i) for i, _ in copied[:8])}): rebuild it with tools/cd_basedata.py build "
                         f"--profile {profile} (a line that changes what RPGe's means: data/cd_dialogue.json)")


def port_romfree(seed, name, out, *, profile=LEGACY_BASE, options=None, done=None, room=None):
    """A seed's port with no ROM: the data file's images and facts, the seed's patch on its base image. options: the
    seed's (cd_seed.json's). done(port): called with the porter once it ran. room: the multiworld slot it is a seed of
    (cd_room.Room)."""
    import snes_asm
    import snes_rip as R
    path, assets = _data_paths(profile)
    images, facts = BD.load(path)
    BD.replay(facts)
    R.set_assets("ff5", assets)
    FB.reset()
    try:
        with BD.NoRom():
            patch = snes_asm.read_file(seed)
            mod = BD.Labeled(patch.apply(images["mod"]), "mod")
            # a line the seed writes back as the base had it (and RPGe has it) reads as unchanged again
            kept = ast.literal_eval(facts.get(ZEROED, "{}"))
            records = FB.text_records(images["vanilla"], mod)
            mod = BD.rezero(mod, records, kept, FB.shown)
            # a line the seed deleted (its terminator over the line) reads as unchanged on the base: it shows blank
            cleared = [int(k.split(":")[1]) for k in BD.blanked(records, kept, patch.written(), FB.shown)
                       if k.startswith("dlg_en:")]
            return _port(mod, name, images["vanilla"], out, cleared, profile, options, done, room)
    finally:
        BD.off()
        R.set_assets("ff5", None)


def check(seeds, profile=LEGACY_BASE, rom=None):
    import snes_patch as SP
    van, base = _roms(profile, rom)
    bad = 0
    for seed in seeds:
        tag = os.path.basename(os.path.dirname(seed))
        t = time.time()
        a = BD.manifest(_port(SP.load(seed, van, base=base), "CdBaseCheck", van, os.path.join(WORK, f"rom-{profile}-{tag}"),
                           profile=profile, options=saved(seed).get("options")))
        t1 = time.time()
        # a fresh process: nothing the ROM port read or cached is left (lru caches of ROM readers)
        out = os.path.join(WORK, f"romfree-{profile}-{tag}")
        subprocess.run([sys.executable, os.path.abspath(__file__), "romfree", seed, out, "--profile", profile],
                       check=True)
        b = BD.manifest(out)
        t2 = time.time()
        diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        print(f"{'PASS' if not diff else 'FAIL'} {tag}: {len(a)} files, {len(diff)} differ "
              f"(ROM {t1 - t:.0f} s, ROM-free {t2 - t1:.0f} s)")
        for k in diff[:15]:
            print("   ", k, "only ROM" if k not in b else "only ROM-free" if k not in a else "differs")
        bad += bool(diff)
    return 1 if bad else 0


def info(profile=LEGACY_BASE):
    path, _ = _data_paths(profile)
    imgs, facts = BD.load(path, sparse=True)
    for k, (size, regs) in imgs.items():
        print(f"{k}: size {size:#x}, {len(regs)} regions, {sum(len(d) for _, d in regs)} bytes")
    print(f"{len(facts)} facts; file {os.path.getsize(path)} bytes")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("assemble-website", "build", "check", "info", "romfree"))
    ap.add_argument("seeds", nargs="*", help="romfree: SEED.asm OUT; assemble-website: JP_ROM ASAR")
    ap.add_argument("--profile", choices=tuple(DATA), default=LEGACY_BASE)
    ap.add_argument("--rom", help="override the assembled base ROM path")
    ap.add_argument("--assets", help="build/check: read FF V's tables and texts from this asset table (data/cd_assets*.json) "
                                     "instead of the disassembly (build/ff5-disasm)")
    a = ap.parse_args(argv)
    if a.assets:
        import snes_rip as R
        R.set_assets("ff5", a.assets)
    if a.cmd == "assemble-website":
        if len(a.seeds) != 2:
            ap.error("assemble-website needs JP_ROM ASAR")
        return assemble_website(*a.seeds, a.rom or _rom_path(WEBSITE_BASE))
    if a.cmd == "romfree":
        if len(a.seeds) != 2:
            ap.error("romfree needs SEED.asm OUT")
        port_romfree(a.seeds[0], "CdBaseCheck", a.seeds[1], profile=a.profile, options=saved(a.seeds[0]).get("options"))
        return 0
    if a.profile == WEBSITE_BASE and a.cmd in ("build", "check") and not a.seeds:
        ap.error(f"{a.cmd} --profile website needs one or more website seed patches")
    if a.profile == WEBSITE_BASE and a.cmd in ("build", "check"):
        a.seeds += option_seeds()
    if a.cmd == "build":
        return build(a.seeds or SEEDS, a.profile, a.rom, a.assets)
    if a.cmd == "check":
        return check(a.seeds or SEEDS, a.profile, a.rom)
    return info(a.profile)


if __name__ == "__main__":
    sys.exit(main())
