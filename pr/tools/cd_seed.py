"""Career Day seed: run Career Day's own generator (MIT; its bigbridge-web/careerdayapi) for a seed and options, the
way its website does (server.py), and write the seed's patch (asar org/db text) and spoiler. No asar, no ROM: the
generator never reads one (docs/ff5-career-day-scope.md, "Goal: seeds made in the game's menu").

    python -I -B tools/cd_seed.py --seed 12345 [--set key=value ...] --out DIR [--port DIR] [--generator DIR]
    python -I -B tools/cd_seed.py --options                  # the options and the website's defaults
    python -I -B tools/cd_seed.py --seed NAME --ap FILE --out DIR --port-sub port      # a multiworld slot's seed (tools/cd_room.py)

--port DIR: the seed ported to a Magicite folder with no ROM (tools/cd_basedata.py: data/cd_base.bin), as the
in-game generator does. In a generator bundle (tools/cd_bundle.py) Career Day's generator is the bundle's careerday/
and the PR files the port reads its vanilla/ (made on the player's machine: cd_gamedata.py setup).

Writes DIR/cd_seed.asm (the patch: what the options change in the base, then the generator's, as the website's CareerDay-<seed>-patch.asm), DIR/cd_spoiler.txt and
DIR/cd_seed.json ({seed, options, defines, base, attempts, sha256}). `defines` are the asar flags the website would
assemble the base with (server.py patch_careerday). `base` identifies the shipped data used to port the patch.

The options are tools/cd_options.py's; the ones the website builds into its base ROM go to the head of the patch
(tools/cd_base_options.py), and `sha256` is the generator's part alone, as the website's file.

The generator's modules import pandas and numpy, but no option calls them (checked 2026-12-24: tests/test_cd_options.py
makes a seed of every option with stub modules; 2026-12-13: the same patch as with pandas 3.1, on Python 3.12 and 3.14).
Stubs stand in when they're missing (the game's embedded Python has neither).
Run it isolated (-I -B): their code runs in this process, with its folder as the working folder, and writes nothing.
"""
import argparse
import contextlib
import hashlib
import io
import json
import logging
import os
import random
import sys
import time
import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cd_options  # noqa: E402
import cd_room  # noqa: E402
from cd_options import DEFAULTS, defines, flags_string  # noqa: E402

PR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # pr/, or the bundle's generator/
BUNDLED = os.path.isdir(os.path.join(PR, "careerday"))
GENERATOR = (os.path.join(PR, "careerday") if BUNDLED else
             os.path.join(os.path.dirname(PR), "mods", "career-day", "source", "bigbridge-web", "careerdayapi"))
STUBS = ("pandas", "numpy")
ATTEMPTS = 25                                # server.py: up to 25 tries per seed

# The original randomizer preset used with the progressive IPS base. Also used to exercise old seeds in packaging: they
# play by the remaster's battle rules (cd_options.UNNAMED).
LEGACY_DEFAULTS = dict({**DEFAULTS, **cd_options.UNNAMED}, starting_cara=True, remove_ned=True, key_items_in_mib=True,
                       everysteprandomencounter=True, free_shops=True, music_randomization=True,
                       progressive_rewards=True, grantkeyitems=True, default_abilities=True,
                       learning_abilities=True, kuzar_credits_warp=True, end_on_exdeath1=True, spoiler_log=True)
WEBSITE_BASE = "website"
LEGACY_BASE = "legacy"

VERSION = "0.1.0"                             # the in-game generator's (cd_seed.json "version")


def options_from(pairs):
    o = dict(DEFAULTS)
    for p in pairs or ():
        k, _, v = p.partition("=")
        if k not in DEFAULTS:
            raise SystemExit(f"cd_seed: no option {k!r} (--options lists them)")
        o[k] = _checked(cd_options.value, k, v)
    return o


def options_from_flags(text):
    return _checked(cd_options.options_from_flags, text)


def _checked(f, *args):
    try:
        return f(*args)
    except ValueError as e:
        raise SystemExit(f"cd_seed: {e}") from None


def _stub_missing():
    """stub modules for pandas/numpy when this Python lacks them; -> the names stubbed"""
    import importlib.util
    done = []
    for name in STUBS:
        if name in sys.modules or importlib.util.find_spec(name) is not None:
            continue
        m = types.ModuleType(name)

        def missing(attr, _n=name):
            raise RuntimeError(f"Career Day's generator called {_n}.{attr}: this option needs {_n}")
        m.__getattr__ = missing
        sys.modules[name] = m
        done.append(name)
    return done


def _reward(real):
    """Their Reward, taking a record of its own again: Conductor hands each free tablet's to it as a fourth argument, which
    this version's Reward no longer takes (so the website makes no seed with free tablets)."""
    def reward(index, collectibles, data, record=None):
        if record is not None:
            data = types.SimpleNamespace(files={"rewards": {index: record}})
        return real(index, collectibles, data)
    return reward


def generate(seed, o, generator=GENERATOR, base=WEBSITE_BASE, room=None):
    """-> (patch text, spoiler text, info); runs the generator as server.py does, in this process. base: the shipped data
    the seed is ported on (LEGACY_BASE only to exercise seeds of an older Career Day). room: a multiworld slot's placements
    (cd_room.Room) in place of the generator's own"""
    seed = str(seed).strip()
    stubbed = _stub_missing()
    d = defines(o)
    cfg = {k: v for k, v in o.items() if k not in cd_options.PORT_OPTIONS}
    cfg["seed"] = seed
    old_cwd, old_path, old_mods = os.getcwd(), list(sys.path), set(sys.modules)
    logging.disable(logging.CRITICAL)
    try:
        os.chdir(generator)
        sys.path.insert(0, generator)
        import conductor
        conductor.Reward = _reward(conductor.Reward)
        maker = cd_room.seed_class(conductor, room) if room else conductor.Conductor
        rng = random                              # the module, as server.py: their modules also draw from it
        saved = rng.getstate()
        rng.seed(seed)
        if o["spoiler_log"]:                      # server.py: its flag is inverted, both branches seed from seed
            rng.seed(rng.randint(0, 1000000))
        t = time.time()
        out = io.StringIO()
        for attempt in range(1, ATTEMPTS + 1):
            with contextlib.redirect_stdout(out):
                ok, (spoiler, patch) = maker(rng, cfg).randomize()
            if ok:
                break
        else:
            raise SystemExit(f"cd_seed: no seed after {ATTEMPTS} attempts (as the website: FAILED GENERATION)")
        rng.setstate(saved)
    finally:
        os.chdir(old_cwd)
        sys.path[:] = old_path
        for m in set(sys.modules) - old_mods:
            if m not in STUBS:
                sys.modules.pop(m, None)
        logging.disable(logging.NOTSET)
    info = {"seed": seed, "options": o, "defines": d, "base": base, "attempts": attempt, "seconds": round(time.time() - t, 2),
            "stubbed": stubbed, "sha256": hashlib.sha256(patch.encode("utf-8")).hexdigest()}
    return patch, spoiler, info


def seed_file(patch, info, generator=GENERATOR):
    """cd_seed.asm: the generator's patch, after what the seed's options change in the website's base"""
    if info["base"] != WEBSITE_BASE:
        return patch
    import cd_base_options
    return cd_base_options.overlay(info["defines"], defines(DEFAULTS), generator) + patch


def write_seed(folder, patch, spoiler, info, generator=GENERATOR):
    """the seed's patch and spoiler in its folder -> the patch's path"""
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "cd_seed.asm")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(seed_file(patch, info, generator))
    if not info["options"]["spoiler_log"]:    # the website's "Do not generate spoiler log"
        with open(os.path.join(folder, "cd_spoiler.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write(spoiler)
    return path


def saved(patch_path):
    """a seed folder's cd_seed.json ({} without one)"""
    try:
        with open(os.path.join(os.path.dirname(patch_path), "cd_seed.json"), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def saved_base(patch_path):
    base = saved(patch_path).get("base", LEGACY_BASE)
    if base not in (WEBSITE_BASE, LEGACY_BASE):
        raise SystemExit(f"cd_seed: unknown seed base {base!r}")
    return base


def port_patch(patch_path, name, out, base, options=None, generator=GENERATOR):
    if BUNDLED:
        from prkit import games
        games.set_vanilla("ff5", os.path.join(PR, "vanilla"))
    import cd_basedata
    cd_basedata.port_romfree(patch_path, name, out, profile=base, options=options, room=cd_room.beside(patch_path, generator))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seed")
    ap.add_argument("--set", action="append", metavar="KEY=VALUE")
    ap.add_argument("--out")
    ap.add_argument("--generator", default=GENERATOR)
    ap.add_argument("--flags", help="the in-game screen's flag string (OFFERED options; colon style)")
    ap.add_argument("--port", metavar="DIR", help="also port the seed (ROM-free) to this Magicite folder")
    ap.add_argument("--port-sub", metavar="NAME", help="... to OUT/NAME (the plugin: its seed folder's port)")
    ap.add_argument("--name", default="CareerDay", help="the port's mod name")
    ap.add_argument("--ap", metavar="FILE", help="what an Archipelago room placed for a slot (the plugin asks the room's server)")
    ap.add_argument("--existing-patch", metavar="ASM", help="port a saved seed again without generating it")
    ap.add_argument("--options", action="store_true")
    a = ap.parse_args(argv)
    if a.options:
        for k, v in DEFAULTS.items():
            print(f"{k} = {v}")
        return 0
    if a.existing_patch:
        if not a.port:
            ap.error("--existing-patch needs --port")
        port_patch(a.existing_patch, a.name, a.port, saved_base(a.existing_patch), saved(a.existing_patch).get("options"), a.generator)
        return 0
    if not a.seed or not a.out:
        ap.error("--seed and --out are needed")
    if a.flags is not None and a.set:
        ap.error("--flags or --set, not both")
    o = options_from_flags(a.flags) if a.flags is not None else options_from(a.set)
    room = cd_room.load(a.ap, a.generator) if a.ap else None
    if room:
        o = room.options(o)
    t0 = time.time()
    patch, spoiler, info = generate(a.seed, o, a.generator, room=room)
    if a.port_sub:
        a.port = os.path.join(a.out, a.port_sub)
    path = write_seed(a.out, patch, spoiler, info, a.generator)
    if room:
        cd_room.save(a.ap, a.out)
        info["archipelago"] = {"seed": room.seed, "slot": room.slot, "goal": room.goal}
    print(f"[cd] seed {info['seed']}: attempt {info['attempts']}, {info['seconds']} s, patch {len(patch)} chars, "
          f"sha256 {info['sha256'][:12]}" + (f" (stubs: {', '.join(info['stubbed'])})" if info["stubbed"] else ""))
    if a.port:
        t = time.time()
        port_patch(path, a.name, a.port, info["base"], o, a.generator)
        print(f"[cd] ported (no ROM) in {time.time() - t:.1f} s -> {a.port}")
        info["port"] = os.path.relpath(a.port, a.out) if a.port_sub else a.port
    # the kit's seed library reads these (SeedLibrary.ReadCommon); written last: a seed folder with it is finished
    info.update(flags=flags_string(o), hash=info["sha256"][:8], version=VERSION, files=[],
                created=time.strftime("%Y-%m-%d %H:%M"), seconds=round(time.time() - t0, 1))
    with open(os.path.join(a.out, "cd_seed.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(info, f, indent=1)
    return 0


def run(argv=None):
    """main, with its refusals as the "[cd] error: ..." line the plugin's generator reports"""
    try:
        return main(argv)
    except SystemExit as e:
        if isinstance(e.code, str):
            print(f"[cd] error: {e.code.removeprefix('cd_seed: ')}", flush=True)
            return 1
        raise


if __name__ == "__main__":
    sys.exit(run())
