"""Build what the Career Day plugin needs besides its DLL: the seed generator a player runs in game (Python, Career
Day's own generator, our porter, the data it reads), with no ROM and none of the PR's files.

  .venv/Scripts/python tools/cd_bundle.py [OUT_DIR] [--check]   (default pr/build/CareerDay)

OUT_DIR/plugin/  -> BepInEx/CareerDay/ (the plugin's data folder)
  generator/python/       CPython copied from this PC's install (gen_bundle; no download); no pandas or numpy:
                          tools/cd_seed.py stands in for them (the website's options never call them)
  generator/tools/        the porter: the scripts cd_seed.py and cd_gamedata.py need (gen_bundle.copy_tools)
  generator/careerday/    Career Day's generator (bigbridge-web/careerdayapi; MIT, LICENSE.txt): its modules,
                          local-config.ini, tables/ and portal_boss_ai/ (what a seed reads), and the asm sources of the
                          options the website builds into its base (cd_base_options); no server, GUI or tests
  generator/data/         cd_base*.bin (tools/cd_basedata.py: the tables the port reads for each supported base),
                          cd_assets*.json (the same tool: where those tables and texts are and how the text is
                          encoded, in the kit's own asset-table form: none of the disassembly's files ship) and the
                          porter's correspondence tables (idmap, line map, song map, names, tile alignment)
  generator/vanilla/      the PR files the port reads: left out of the zip, made on the player's machine from their
                          own game (cd_gamedata.py setup; gamedata.json lists them)
  generator/bundle.json   written last: {"mod", "built"}

--check: a seed made and ported with the bundled Python alone (a fresh environment, no ROM), compared file by file
with the project's port of the same seed from the ROMs.
"""
import datetime
import glob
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
import gen_bundle as GB  # noqa: E402

# gen_bundle searches the calling mod's tool directory before the shared kit's.
GB.HERE = HERE
OUT = os.path.join(PR, "build", "CareerDay")
ENTRY_TOOLS = ["cd_seed", "cd_gamedata", "cd_basedata", "port_ff5"]
OTHER_MODS = {"bnw_plugin_data", "port_bnw", "profile_bnw", "wc_seed", "wc_live", "wc_run", "wc_romfree",
              "wc_basedata", "wc_gamedata", "wc_bundle", "wc_events", "bc_seed", "bc_live", "bc_gamedata", "bc_bundle"}
GEN_SKIP_FILES = ["server.py", "boss_testing.py", "log_analyzer.py", "ram_watch_util_supplement.py", "convert_script.py",
                  "*backup*.py", "*.exe", "*.sfc", "*.smc", "*.log"]
GEN_DIRS = ["tables", "portal_boss_ai"]
DATA = ["ff5_idmap.json", "ff5_line_map.json", "ff5_song_map.json", "ff5_names.json", "snes_tile_alignment_ff5.json",
        "snes_patches_careerday.json"]
TRACE_SEEDS = ["12345", "777", "4242"]
LEGACY_TRACE_SEED = "20261213"


def careerday(dst):
    import cd_seed
    src = cd_seed.GENERATOR
    os.makedirs(dst, exist_ok=True)
    import fnmatch
    for f in sorted(os.listdir(src)):
        p = os.path.join(src, f)
        if os.path.isfile(p) and (f.endswith(".py") or f == "local-config.ini") and \
                not any(fnmatch.fnmatch(f, x) for x in GEN_SKIP_FILES):
            shutil.copy2(p, os.path.join(dst, f))
    import cd_base_options
    for f in cd_base_options.files():         # the sources of the options the website builds into its base
        os.makedirs(os.path.dirname(os.path.join(dst, f)), exist_ok=True)
        shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
    for d in GEN_DIRS:
        GB.copytree(os.path.join(src, d), os.path.join(dst, d), skip_dirs={"__pycache__"})
    lic = os.path.join(src, "..", "..", "LICENSE")
    shutil.copy2(lic, os.path.join(dst, "LICENSE.txt"))


def traced_inputs(work):
    """(PR files, disassembly files) a seed's ROM-free port opens, over a few seeds (an audit hook)"""
    code = r"""
import os, sys, json
sys.path.insert(0, sys.argv[1])
seen = set()
def hook(ev, args):
    if ev == "open" and isinstance(args[0], str):
        seen.add(os.path.abspath(args[0]))
sys.addaudithook(hook)
import cd_seed, cd_basedata
legacy, *website = sys.argv[3:]
for s in [legacy, *website]:
    s, _, flags = s.partition("|")
    options = cd_seed.LEGACY_DEFAULTS if s == legacy else cd_seed.options_from(flags.split())
    out = os.path.join(sys.argv[2], s)
    patch, spoiler, info = cd_seed.generate(s, options, base=cd_seed.LEGACY_BASE if s == legacy else cd_seed.WEBSITE_BASE)
    asm = cd_seed.write_seed(out, patch, spoiler, info)
    cd_basedata.port_romfree(asm, "CdTrace", os.path.join(out, "port"), profile=info["base"], options=options)
print(json.dumps(sorted(seen)))
"""
    import cd_basedata
    # no cached facts (prkit.gdcache): the trace must see every game file a player's first seed reads
    env = dict(os.environ, PRKIT_NO_CACHE="1")
    p = subprocess.run([sys.executable, "-c", code, HERE, work, LEGACY_TRACE_SEED, *TRACE_SEEDS,
                        *(f"{s}|{' '.join(o)}" for s, o in cd_basedata.OPTION_SEEDS)],
                       cwd=PR, capture_output=True, text=True,
                       encoding="utf-8", env=env)
    if p.returncode:
        raise SystemExit(f"bundle: tracing the port failed: {p.stderr[-1500:]}")
    seen = json.loads(p.stdout.strip().splitlines()[-1])
    from prkit import games
    van = os.path.abspath(games.get("ff5").vanilla)
    disasm = os.path.abspath(os.path.join(PR, "build", "ff5-disasm"))
    pr_files = sorted(os.path.relpath(f, van) for f in seen if f.startswith(van + os.sep) and os.path.isfile(f))
    dis = sorted(os.path.relpath(f, disasm) for f in seen if f.startswith(disasm + os.sep) and os.path.isfile(f))
    # the porter's own data files it read (a porter change that reads a new one ships it without a list to keep): this
    # repository's data and the kit's (kit/pr/data: its tools read their tables there in the project, and from the
    # bundle's one data folder in the game)
    import prkit
    own = {}
    for root in (os.path.join(PR, "data"), os.path.join(prkit.KIT_PR, "data")):
        root = os.path.abspath(root)
        for f in seen:
            if f.startswith(root + os.sep) and os.path.isfile(f) and not f.lower().endswith((".sfc", ".smc")):
                own.setdefault(os.path.relpath(f, root), f)
    return pr_files, dis, own


def build(out=OUT):
    t0 = time.time()
    from prkit import games
    plugin = os.path.join(out, "plugin")
    magicite = os.path.join(out, "magicite", "CareerDay")
    shutil.rmtree(out, ignore_errors=True)
    gen = os.path.join(plugin, "generator")
    notes = [GB.python_runtime(os.path.join(gen, "python"))]
    needed, total = GB.copy_tools(os.path.join(gen, "tools"), ENTRY_TOOLS, OTHER_MODS)
    notes.append(f"{len(needed)} of {total} tool scripts")
    careerday(os.path.join(gen, "careerday"))
    os.makedirs(os.path.join(gen, "data"), exist_ok=True)
    import cd_basedata
    tables = []
    for profile, files in cd_basedata.DATA.items():
        for f in files:
            if not os.path.isfile(os.path.join(PR, "data", f)):
                raise SystemExit(f"bundle: missing data/{f}: build the {profile} data with tools/cd_basedata.py")
        cd_basedata.verify(profile)
        tables.extend(files)
    import prkit
    for f in DATA + tables:             # the porter's tables are the kit's (a copy in pr/data may be an older kit's)
        kits = os.path.join(prkit.KIT_PR, "data", f)
        shutil.copy2(kits if f in DATA and os.path.isfile(kits) else os.path.join(PR, "data", f),
                     os.path.join(gen, "data", f))
    pr_files, dis, own = traced_inputs(os.path.join(out, "trace"))
    shutil.rmtree(os.path.join(out, "trace"), ignore_errors=True)
    extra = sorted(f for f in own if not os.path.exists(os.path.join(gen, "data", f)))
    for f in extra:
        os.makedirs(os.path.dirname(os.path.join(gen, "data", f)), exist_ok=True)
        shutil.copy2(own[f], os.path.join(gen, "data", f))
    if extra:
        notes.append(f"data files the port read: {', '.join(extra)}")
    van = games.get("ff5").vanilla
    for rel in pr_files:
        dst = os.path.join(gen, "vanilla", rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(van, rel), dst)
    if dis:   # the ROM-free port reads the asset table (cd_assets.json); its guard refuses the disassembly's files
        raise SystemExit(f"bundle: the port opened {len(dis)} disassembly files: {dis[:4]}")
    notes.append(f"{len(pr_files)} PR files ({GB.size(os.path.join(gen, 'vanilla')) >> 20} MB, made on the player's "
                 f"machine), no disassembly files")
    GB.precompile(gen, ["python/Lib", "careerday", "tools"])
    import cd_gamedata
    os.makedirs(magicite, exist_ok=True)
    manifest = cd_gamedata.make_recipe(gen, plugin, magicite)
    with open(os.path.join(gen, "vanilla", cd_gamedata.MARK), "w", encoding="utf-8") as f:
        f.write(manifest["id"])
    notes.append(f"gamedata.json: {len(manifest['files'])} game files for a player's setup")
    GB.no_roms(out)
    with open(os.path.join(gen, "bundle.json"), "w", encoding="utf-8") as f:
        json.dump({"mod": "CareerDay",
                   "built": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}, f)
    parts = {n: GB.size(os.path.join(gen, n)) >> 20 for n in os.listdir(gen) if os.path.isdir(os.path.join(gen, n))}
    print(f"bundle: {'; '.join(notes)}; generator {GB.size(gen) >> 20} MB {parts}; {time.time() - t0:.0f} s -> {out}")


def check(out, seed="20261213", options=("exp_mult=2", "world_lock=2", "progressive_rewards=yes")):
    """A seed made and ported with the bundled Python alone = the project's ROM port of the same seed."""
    gen = os.path.join(out, "plugin", "generator")
    py = os.path.join(gen, "python", "python.exe")
    dest = os.path.join(out, "check_seed")
    shutil.rmtree(dest, ignore_errors=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "VIRTUAL_ENV"))}
    env["PYTHONIOENCODING"] = "utf-8"
    t = time.time()
    p = subprocess.run([py, "-I", "-B", os.path.join(gen, "tools", "cd_seed.py"), "--seed", seed, "--out", dest,
                        "--port", os.path.join(dest, "port"), "--name", "CdBundleCheck",
                        *(x for o in options for x in ("--set", o))],
                       cwd=os.path.join(gen, "tools"), env=env, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    print("\n".join(p.stdout.strip().splitlines()[-2:]) if p.returncode == 0 else p.stdout[-500:] + p.stderr[-1500:])
    took = time.time() - t
    ok = p.returncode == 0
    if ok:
        import cd_basedata
        import cd_seed
        import snes_patch as SP
        import snes_rip as R
        asm = os.path.join(dest, "cd_seed.asm")
        profile = cd_seed.saved_base(asm)
        van, base = cd_basedata._roms(profile)
        mine = os.path.join(out, "check_project")
        R.set_assets("ff5", cd_basedata._data_paths(profile)[1])    # as the bundle reads them: no disassembly needed
        cd_basedata._port(SP.load(asm, van, base=base), "CdBundleCheck", van, mine,
                          profile=profile, options=cd_seed.saved(asm).get("options"))
        a, b = cd_basedata.manifest(mine), cd_basedata.manifest(os.path.join(dest, "port"))
        diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        print(f"bundle parity: {len(a)} files, " + ("the project's ROM port, every one" if not diff else
                                                     f"{len(diff)} differ: {', '.join(diff[:6])}"))
        ok = not diff
        if ok:
            shutil.rmtree(mine, ignore_errors=True)
    print(f"bundle check: {'ok' if ok else 'FAILED (kept: check_seed, check_project)'} (seed + port {took:.1f} s)")
    if ok:
        shutil.rmtree(dest, ignore_errors=True)
    GB.clean_bytecode(os.path.join(gen, "tools"))
    return ok


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = os.path.abspath(args[0]) if args else OUT
    if "--check-only" not in sys.argv:
        build(out)
    if ("--check" in sys.argv or "--check-only" in sys.argv) and not check(out):
        sys.exit(1)
