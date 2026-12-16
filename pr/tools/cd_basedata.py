"""Career Day's ROM-free seed port: the data the in-game generator ships instead of a ROM (data/cd_base.bin).

A seed is Career Day's base plus the seed's patch (tools/cd_seed.py). The FF V porter (tools/port_ff5.py) reads the
vanilla image (JP 1.0 + RPGe) and the seed's; this keeps only the bytes it reads (kit tools/snes_basedata.py traces a
port of several seeds), less:
  - code: what the porter's code scanners find (where the field code reads its tables, the known patches, Career
    Day's own event commands, reward slots and key item routines) is kept as facts (snes_basedata @fact), not code;
  - the base's bytes around the tables a seed writes (seed_tables) and whole tables a port reads a record of;
  - vanilla's text (RPGe's English isn't shipped, docs/ff5-career-day-scope.md "Text"): every vanilla string is
    zeroed, and the base's strings equal to it too, so both read as empty and the port sees them unchanged; a digest
    of each vanilla string (as the port compares it: shown) tells a seed's string that reads as vanilla's, which is
    zeroed too at seed time (snes_basedata.zero_shared / rezero). Only the lines Career Day wrote are carried.

    python tools/cd_basedata.py build [SEED.asm ...]   (dev, with the ROMs) -> data/cd_base.bin
    python tools/cd_basedata.py check [SEED.asm ...]   (dev) each seed's ROM-free port = its port from the ROMs
    python tools/cd_basedata.py romfree SEED.asm OUT  the ROM-free port alone (no ROM file may be opened)
    python tools/cd_basedata.py info

`check` is the proof: every output file byte for byte, with no ROM file opened. Seeds default to two generated ones
(tools/cd_seed.py, build/career-day-gen); check a seed build didn't trace too.
"""
import argparse
import ast
import builtins
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
try:
    import kitpath  # noqa: E402,F401  (the kit's tools: the public repository's kit/ submodule)
except ImportError:
    pass
import snes_basedata as BD  # noqa: E402

PATH = os.path.join(PR, "data", "cd_base.bin")
# where the port finds FF V's tables and text and how the text is encoded: an asset table (kit snes_rip RipList.table)
# made here from the disassembly's asset list, so the shipped generator carries none of the disassembly's files
ASSETS = os.path.join(PR, "data", "cd_assets.json")
ZEROED = "__zeroed_text__"      # facts entry: {record: digest} of the text records zeroed in both images
BASE = os.path.join(os.path.dirname(PR), "build", "career-day", "careerday_base.sfc")
WORK = os.path.join(PR, "build", "career-day-gen", "basedata")
# generated seeds (the fixture seed 6477790 isn't one: their repo's ROM was assembled with other options, so its patch
# also rewrites code, $F0/$F8; a generated seed writes data only)
SEEDS = [os.path.join(PR, "build", "career-day-gen", "s12345", "cd_seed.asm"),
         os.path.join(PR, "build", "career-day-gen", "s777", "cd_seed.asm")]


def _roms():
    import ff5snes as F5
    import snes_patch as SP
    with open(F5.vanilla_rom_path(), "rb") as f:
        van = SP.unheader(f.read())
    base = SP.load(BASE, van)
    return van, base


def _port(mod, name, van, out):
    import port_ff5 as PF
    if os.path.isdir(out):
        shutil.rmtree(out)
    p = PF.Port(mod, name, van, out=out)
    p.log = lambda *a, **k: None
    p.run()
    with open(os.path.join(out, "cd_port_version.txt"), "w", encoding="ascii") as f:
        f.write("4\n")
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


def whole_assets(offsets, van):
    """the offsets, plus the whole of every disassembly asset one of them falls in: another seed reads other records
    of the same tables (chests, monsters, items), never other tables"""
    import ff5snes as F5
    rl = F5.Game(van).rl
    spans = []
    for group in (rl.data, rl.text):
        for name in group:
            try:
                spans.append(rl.span(name))
            except (KeyError, ValueError):
                pass
    out = set(offsets)
    for s, e in spans:
        if e - s < 0x40000 and any(x in out for x in range(s, e)):
            out.update(range(s, e))
    return out


def shown(key, raw):
    """what the port compares of a text record: dialogue as the PR shows it (ff5_line_map.pr_text), names decoded"""
    import ff5snes as F5
    import ff5_line_map as LM
    stem = key.rsplit(":", 1)[0]
    rl = _rl()
    t = rl.codec(stem).decode(raw)
    return LM.pr_text(t) if stem.startswith("dlg") else t.rstrip()


def _rl():
    import ff5snes as F5
    import snes_rip as R
    if not hasattr(_rl, "rl"):
        _rl.rl = R.RipList(R.default_disasm_root(F5.GAME), langs=("en",))
    return _rl.rl


def text_records(van, mod):
    """{"<asset>:<i>": ((van start, end), (mod start, end))} of every text asset's strings"""
    rl = _rl()
    out = {}
    for stem in rl.text:
        try:
            vs, ms = rl.spans(van, stem), rl.spans(mod, stem)
        except (KeyError, ValueError, IndexError):
            continue
        for i, (a, b) in enumerate(zip(vs, ms)):
            out[f"{stem}:{i}"] = (a, b)
    return out


def build(seeds):
    import snes_patch as SP
    import snes_rip as R
    van, base = _roms()
    offsets = {"vanilla": set(), "mod": set()}
    facts = {}
    R.RipList.seen.clear()
    for seed in seeds:
        BD.reset()
        BD.record()
        mod = SP.load(seed, van, base=base)
        _port(BD.Traced(mod, "mod"), "CdBaseTrace", BD.Traced(van, "vanilla"), os.path.join(WORK, "trace"))
        for label, whos in BD.reads().items():
            for s in whos.values():
                offsets[label] |= s
        offsets["mod"] |= seed_tables(seed)
        for k, v in BD.facts().items():
            if facts.get(k, v) != v:
                raise SystemExit(f"cd_basedata: {k} differs between seeds (a seed changes code?)")
            facts[k] = v
        BD.off()
        print(f"traced {os.path.basename(os.path.dirname(seed)) or seed}: {len(offsets['mod'])} mod bytes, "
              f"{len(offsets['vanilla'])} vanilla bytes, {len(facts)} facts")
    regs = {k: BD.regions(whole_assets(v, van)) for k, v in offsets.items()}
    v, b, kept = BD.zero_shared(van, base, text_records(van, base), shown)
    n = len(kept)
    facts[ZEROED] = repr(kept)
    with open(ASSETS, "w", encoding="utf-8", newline="\n") as f:
        json.dump(_rl().table(), f, indent=0, sort_keys=True)
        f.write("\n")
    size = BD.write(PATH, {"vanilla": (len(van), regs["vanilla"], v), "mod": (len(base), regs["mod"], b)}, facts)
    total = {k: sum(e - s for s, e in r) for k, r in regs.items()}
    print(f"cd_base: vanilla {total['vanilla']} bytes in {len(regs['vanilla'])} regions, base {total['mod']} in "
          f"{len(regs['mod'])}; {n} vanilla text records zeroed; {len(facts)} facts; {size} bytes -> {PATH}; "
          f"asset table {os.path.getsize(ASSETS)} bytes -> {ASSETS}")


def manifest(folder):
    out = {}
    for r, _, fs in os.walk(folder):
        for f in fs:
            p = os.path.join(r, f)
            with open(p, "rb") as h:
                out[os.path.relpath(p, folder).replace(os.sep, "/")] = hashlib.sha256(h.read()).hexdigest()
    return out


class NoRom:
    """open() refuses SNES ROM files and the disassembly's files (the ROM-free run must read neither: the shipped
    generator has neither)"""

    def __enter__(self):
        self.real = builtins.open

        def guarded(f, *a, **k):
            if isinstance(f, (str, os.PathLike)) and str(f).lower().endswith((".sfc", ".smc")):
                raise PermissionError(f"ROM-free port opened a ROM: {f}")
            if isinstance(f, (str, os.PathLike)) and "-disasm" in str(f).replace("\\", "/").lower():
                raise PermissionError(f"ROM-free port opened a disassembly file: {f}")
            return self.real(f, *a, **k)
        builtins.open = guarded
        return self

    def __exit__(self, *exc):
        builtins.open = self.real


def port_romfree(seed, name, out, path=PATH):
    """A seed's port with no ROM: the data file's images and facts, the seed's patch on its base image."""
    import snes_patch as SP
    import snes_rip as R
    images, facts = BD.load(path)
    BD.replay(facts)
    R.set_assets("ff5", ASSETS)
    if hasattr(_rl, "rl"):
        del _rl.rl
    try:
        with NoRom():
            mod = BD.Labeled(SP.load(seed, images["vanilla"], base=images["mod"]), "mod")
            # a line the seed writes back as the base had it (and RPGe has it) reads as unchanged again
            kept = ast.literal_eval(facts.get(ZEROED, "{}"))
            mod = BD.rezero(mod, text_records(images["vanilla"], mod), kept, shown)
            return _port(mod, name, images["vanilla"], out)
    finally:
        BD.off()
        R.set_assets("ff5", None)


def check(seeds):
    import snes_patch as SP
    van, base = _roms()
    bad = 0
    for seed in seeds:
        tag = os.path.basename(os.path.dirname(seed))
        t = time.time()
        a = manifest(_port(SP.load(seed, van, base=base), "CdBaseCheck", van, os.path.join(WORK, "rom")))
        t1 = time.time()
        # a fresh process: nothing the ROM port read or cached is left (lru caches of ROM readers)
        out = os.path.join(WORK, "romfree")
        subprocess.run([sys.executable, os.path.abspath(__file__), "romfree", seed, out], check=True)
        b = manifest(out)
        t2 = time.time()
        diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        print(f"{'PASS' if not diff else 'FAIL'} {tag}: {len(a)} files, {len(diff)} differ "
              f"(ROM {t1 - t:.0f} s, ROM-free {t2 - t1:.0f} s)")
        for k in diff[:15]:
            print("   ", k, "only ROM" if k not in b else "only ROM-free" if k not in a else "differs")
        bad += bool(diff)
    return 1 if bad else 0


def info():
    imgs, facts = BD.load(PATH, sparse=True)
    for k, (size, regs) in imgs.items():
        print(f"{k}: size {size:#x}, {len(regs)} regions, {sum(len(d) for _, d in regs)} bytes")
    print(f"{len(facts)} facts; file {os.path.getsize(PATH)} bytes")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("build", "check", "info", "romfree"))
    ap.add_argument("seeds", nargs="*", help="romfree: SEED.asm OUT")
    a = ap.parse_args(argv)
    if a.cmd == "romfree":
        port_romfree(a.seeds[0], "CdBaseCheck", a.seeds[1])
        return 0
    if a.cmd == "build":
        return build(a.seeds or SEEDS)
    if a.cmd == "check":
        return check(a.seeds or SEEDS)
    return info()


if __name__ == "__main__":
    sys.exit(main())
