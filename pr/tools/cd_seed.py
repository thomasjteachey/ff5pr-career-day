"""Career Day seed: run Career Day's own generator (MIT; its bigbridge-web/careerdayapi) for a seed and options, the
way its website does (server.py), and write the seed's patch (asar org/db text) and spoiler. No asar, no ROM: the
generator never reads one (docs/ff5-career-day-scope.md, "Goal: seeds made in the game's menu").

    python -I -B tools/cd_seed.py --seed 12345 [--set key=value ...] --out DIR [--port DIR] [--generator DIR]
    python -I -B tools/cd_seed.py --options                  # the options and the website's defaults

--port DIR: the seed ported to a Magicite folder with no ROM (tools/cd_basedata.py: data/cd_base.bin), as the
in-game generator does. In a generator bundle (tools/cd_bundle.py) Career Day's generator is the bundle's careerday/
and the PR files the port reads its vanilla/ (made on the player's machine: cd_gamedata.py setup).

Writes DIR/cd_seed.asm (the patch, as the website's CareerDay-<seed>-patch.asm), DIR/cd_spoiler.txt and
DIR/cd_seed.json ({seed, options, defines, base, attempts, sha256}). `defines` are the asar flags the website would
assemble the base with (server.py patch_careerday). `base` identifies the shipped data used to port the patch.

The generator's modules import pandas and numpy, but its website defaults never call them (checked 2026-12-13: the
same patch with stub modules as with pandas 3.1, on Python 3.12 and 3.14). Stubs stand in when they're missing (the
game's embedded Python has neither); an option that needs them (item_randomization) is refused then.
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

PR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # pr/, or the bundle's generator/
BUNDLED = os.path.isdir(os.path.join(PR, "careerday"))
GENERATOR = (os.path.join(PR, "careerday") if BUNDLED else
             os.path.join(os.path.dirname(PR), "mods", "career-day", "source", "bigbridge-web", "careerdayapi"))
STUBS = ("pandas", "numpy")
ATTEMPTS = 25                                # server.py: up to 25 tries per seed

# The initial form at https://www.bigbridge.studio/careerday/. The site omits the trapped-chest setting,
# so use Conductor's default for it. spoiler_log is the checkbox labeled "Do not generate spoiler log".
DEFAULTS = {
    "fjf": False, "fjf_strict": False, "fjf_num_jobs": 4,
    "job_1": "Random", "job_2": "Random", "job_3": "Random", "job_4": "Random",
    "lenna_name": "Lenna", "galuf_name": "Galuf", "cara_name": "Cara", "faris_name": "Faris",
    "starting_cara": False, "remove_ned": False, "key_items_in_mib": False, "trapped_chests": True,
    "everysteprandomencounter": False, "explv50": True, "free_shops": False, "music_randomization": False,
    "jobpalettes": False,
    "world_lock": 1, "tiering_config": True, "tiering_percentage": 5, "tiering_threshold": 1,
    "enforce_all_jobs": False, "progressive_bosses": False, "progressive_rewards": False,
    "item_randomization": False, "item_randomization_percent": 100, "abbreviated": True, "grantkeyitems": False,
    "default_abilities": False, "learning_abilities": False, "boss_exp_percent": 100, "battle_speed": 3,
    "red_color": 0, "green_color": 0, "blue_color": 0, "exp_mult": 4, "free_tablets": 0,
    "place_all_rewards": True, "hints_flag": True, "remove_flashes": True, "extra_patches": True,
    "kuzar_credits_warp": False, "end_on_exdeath1": False, "randomize_loot": "none", "loot_percent": 25,
    "portal_boss": "Random", "spoiler_log": False, "setting_string": "",
}
# The original randomizer preset used with the progressive IPS base. Also used to exercise old seeds in packaging.
LEGACY_DEFAULTS = dict(DEFAULTS, starting_cara=True, remove_ned=True, key_items_in_mib=True,
                       everysteprandomencounter=True, free_shops=True, music_randomization=True,
                       progressive_rewards=True, grantkeyitems=True, default_abilities=True,
                       learning_abilities=True, kuzar_credits_warp=True, end_on_exdeath1=True, spoiler_log=True)
WEBSITE_BASE = "website"
LEGACY_BASE = "legacy"
NEEDS_PANDAS = {"item_randomization": True}

# The options the in-game screen offers (the plugin's cd_flags.json: tools/cd_flags_export.py), as
# (section, key, label, help, port, extra): options that change the base's asar defines and cosmetic options the port
# doesn't carry are left out. port: yes = the PR port carries it, partly = some of it.
# A flag string names the offered switches that are on and each offered value: "free_shops exp_mult:4 ..."
# (the kit's colon style); an offered switch it leaves out is off, an option it doesn't offer keeps the default.
OFFERED = [
    ("Rewards", "place_all_rewards", "Place all rewards", "Every unique ability, item and spell is somewhere at least once.", "yes", {}),
    ("Rewards", "enforce_all_jobs", "Enforce all jobs", "Every job crystal is placed (harder seeds). Needs Place all rewards.", "yes",
     {"requires": [{"place_all_rewards": "true"}]}),
    ("Rewards", "tiering_config", "Reward tiering", "Rewards follow tiers of value, better ones later.", "yes", {}),
    ("Rewards", "tiering_percentage", "Overflow percent", "Chance that a reward comes from a higher tier.", "yes",
     {"type": "int", "min": 0, "max": 100}),
    ("Rewards", "tiering_threshold", "Overflow tiers", "How many tiers up an overflow may reach.", "yes",
     {"type": "int", "min": 1, "max": 10}),
    ("Rewards", "key_items_in_mib", "Key items in monster boxes", "Some key items wait in monster-in-a-box chests.", "yes", {}),
    ("Rewards", "trapped_chests", "Random trapped chests", "Trapped chests hold random encounters.", "yes", {}),
    ("Rewards", "hints_flag", "Hints", "Fifteen townspeople give hints to where rewards are.", "partly", {}),
    ("Jobs", "default_abilities", "Random starting abilities", "Each job's own ability slots are random.", "yes", {}),
    ("Jobs", "learning_abilities", "Random job abilities", "The abilities each job learns by level are shuffled among all jobs'.", "yes", {}),
    ("World", "free_shops", "Free shops", "Everything in every shop costs nothing.", "yes", {}),
    ("World", "music_randomization", "Random music", "The songs are shuffled.", "yes", {}),
    ("World", "exp_mult", "EXP multiplier", "Battle EXP x1, x2 or x4.", "partly", {"type": "int", "choices": ["1", "2", "4"]}),
    ("Bosses", "progressive_bosses", "Progressive bosses", "Bosses of worlds 1 and 2 get stronger where world 2 or 3 key items are needed.",
     "partly", {}),
    ("Bosses", "boss_exp_percent", "Boss EXP percent", "Bosses give EXP by their HP, times this percent.", "yes",
     {"type": "int", "min": 0, "max": 999}),
    ("Bosses", "remove_ned", "No Neo Exdeath", "Neo Exdeath leaves the boss pool; his fight becomes a Goblin.", "partly", {}),
    ("Bosses", "portal_boss", "Portal boss", "The custom end boss beside Neo Exdeath.", "partly",
     {"type": "str", "choices": ["Random", "DragonClan", "RainSenshi", "SomberMage", "Tetsudono"]}),
]
EXTRA = {k: extra for _, k, _, _, _, extra in OFFERED}
VERSION = "0.1.0"                             # the in-game generator's (cd_seed.json "version")

def defines(o):
    # server.py reads remove_ned and explv50 from end_on_exdeath1 and everysteprandomencounter, respectively
    b = lambda k: int(bool(o[k]))  # noqa: E731
    fjf = b("fjf")
    return {"progressive": b("progressive_rewards"), "abbreviated": b("abbreviated"),
            "grantkeyitems": b("grantkeyitems"), "free_tablets": int(o["free_tablets"]), "fourjobmode": fjf,
            "fourjoblock": int(fjf == 1 and int(o["fjf_num_jobs"]) == 4), "world_lock": int(o["world_lock"]),
            "starting_cara": b("starting_cara"), "end_on_exdeath1": b("end_on_exdeath1"),
            "remove_ned": b("end_on_exdeath1"), "everysteprandomencounter": b("everysteprandomencounter"),
            "explv50": b("everysteprandomencounter"), "remove_flashes": b("remove_flashes"),
            "kuzar_credits_warp": b("kuzar_credits_warp")}


def base_for(o):
    if o["progressive_rewards"]:
        return LEGACY_BASE
    if defines(o) != defines(DEFAULTS) or o["extra_patches"] != DEFAULTS["extra_patches"]:
        raise SystemExit("cd_seed: these options require a different base. Use the website defaults for base options.")
    return WEBSITE_BASE


def _value(text, like):
    if isinstance(like, bool):
        if text.lower() in ("1", "true", "on", "yes"):
            return True
        if text.lower() in ("0", "false", "off", "no"):
            return False
        raise ValueError(f"not a yes/no: {text}")
    if isinstance(like, int):
        return int(text)
    return text


def options_from(pairs):
    o = dict(DEFAULTS)
    for p in pairs or ():
        k, _, v = p.partition("=")
        if k not in DEFAULTS:
            raise SystemExit(f"cd_seed: no option {k!r} (--options lists them)")
        o[k] = _value(v, DEFAULTS[k])
    return o


def flags_string(o):
    """the offered options' flag string for options `o` (the screen's colon style)"""
    out = []
    for _, k, *_rest in OFFERED:
        v = o[k]
        if isinstance(DEFAULTS[k], bool):
            if v:
                out.append(k)
        else:
            out.append(f"{k}:{v}")
    return " ".join(out)


def options_from_flags(text):
    """the website's defaults with the offered options as a flag string sets them"""
    o = dict(DEFAULTS)
    offered = {k for _, k, *_rest in OFFERED}
    for k in offered:
        if isinstance(DEFAULTS[k], bool):
            o[k] = False
    for t in (text or "").split():
        k, colon, v = t.partition(":")
        if k not in offered or bool(colon) == isinstance(DEFAULTS[k], bool):
            raise SystemExit(f"cd_seed: not an option here: {t!r}")
        choices = {c.lower(): c for c in EXTRA[k].get("choices", [])}
        if colon and choices:                 # the screen sends values lower-cased: the generator's spelling back
            if v.lower() not in choices:
                raise SystemExit(f"cd_seed: {k} is one of {', '.join(choices.values())}, not {v!r}")
            v = choices[v.lower()]
        o[k] = True if not colon else _value(v, DEFAULTS[k])
    return o


def _stub_missing():
    """stub modules for pandas/numpy when this Python lacks them; -> the names stubbed"""
    import importlib.util
    import types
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


def generate(seed, o, generator=GENERATOR):
    """-> (patch text, spoiler text, info); runs the generator as server.py does, in this process"""
    seed = str(seed).strip()
    stubbed = _stub_missing()
    for k, v in NEEDS_PANDAS.items():
        if o.get(k) == v and stubbed:
            raise SystemExit(f"cd_seed: {k}={v} needs {', '.join(stubbed)}, which this Python lacks")
    d = defines(o)
    base = base_for(o)
    cfg = dict(o, seed=seed)
    cfg["jobpalettes"] = o["jobpalettes"]
    old_cwd, old_path, old_mods = os.getcwd(), list(sys.path), set(sys.modules)
    logging.disable(logging.CRITICAL)
    try:
        os.chdir(generator)
        sys.path.insert(0, generator)
        from conductor import Conductor
        rng = random                              # the module, as server.py: their modules also draw from it
        saved = rng.getstate()
        rng.seed(seed)
        if o["spoiler_log"]:                      # server.py: its flag is inverted, both branches seed from seed
            rng.seed(rng.randint(0, 1000000))
        t = time.time()
        out = io.StringIO()
        for attempt in range(1, ATTEMPTS + 1):
            with contextlib.redirect_stdout(out):
                ok, (spoiler, patch) = Conductor(rng, cfg).randomize()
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


def saved_base(patch_path):
    metadata = os.path.join(os.path.dirname(patch_path), "cd_seed.json")
    try:
        with open(metadata, encoding="utf-8") as f:
            base = json.load(f).get("base", LEGACY_BASE)
    except FileNotFoundError:
        return LEGACY_BASE
    if base not in (WEBSITE_BASE, LEGACY_BASE):
        raise SystemExit(f"cd_seed: unknown seed base {base!r}")
    return base


def port_patch(patch_path, name, out, base):
    sys.path.insert(0, os.path.join(PR, "tools"))
    if BUNDLED:
        from prkit import games
        games.set_vanilla("ff5", os.path.join(PR, "vanilla"))
    import cd_basedata
    cd_basedata.port_romfree(patch_path, name, out, profile=base)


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
        port_patch(a.existing_patch, a.name, a.port, saved_base(a.existing_patch))
        return 0
    if not a.seed or not a.out:
        ap.error("--seed and --out are needed")
    if a.flags is not None and a.set:
        ap.error("--flags or --set, not both")
    o = options_from_flags(a.flags) if a.flags is not None else options_from(a.set)
    t0 = time.time()
    patch, spoiler, info = generate(a.seed, o, a.generator)
    if a.port_sub:
        a.port = os.path.join(a.out, a.port_sub)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "cd_seed.asm"), "w", encoding="utf-8", newline="\n") as f:
        f.write(patch)
    with open(os.path.join(a.out, "cd_spoiler.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(spoiler)
    print(f"[cd] seed {info['seed']}: attempt {info['attempts']}, {info['seconds']} s, patch {len(patch)} chars, "
          f"sha256 {info['sha256'][:12]}" + (f" (stubs: {', '.join(info['stubbed'])})" if info["stubbed"] else ""))
    if a.port:
        t = time.time()
        port_patch(os.path.join(a.out, "cd_seed.asm"), a.name, a.port, info["base"])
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
