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
  rewards   every reward slot of the seed obtainable, once
  snes      every event a trigger can start, on the original game in the emulator against the port's own event VM:
            flags, map, fights, rewards. Needs the mod's base ROMs (build/career-day/*.sfc: tools/cd_basedata.py
            assemble-website, and the legacy base); without them it says so and the other audits still run.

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
from audit import compare, gate, lint, native, rewards  # noqa: E402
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
    {"name": "legacy-20261213", "seed": "20261213", "legacy": True},
    {"name": "legacy-31337", "seed": "31337", "legacy": True},
]


def make(spec, dest):
    """One seed: the generator's patch and spoiler, the ROM-free port, and what the porter knew about its rewards
    (port_report.json: the report, each reward slot's address, events and reward, each key item's flags)."""
    import cd_basedata
    import cd_seed
    import ff5_events as EV
    import port_ff5 as PF
    o = dict(cd_seed.LEGACY_DEFAULTS) if spec.get("legacy") else cd_seed.options_from(spec.get("set"))
    patch, spoiler, info = cd_seed.generate(spec["seed"], o)
    asm = os.path.join(dest, "cd_seed.asm")
    with open(asm, "w", encoding="utf-8", newline="\n") as f:
        f.write(patch)
    with open(os.path.join(dest, "cd_spoiler.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(spoiler)
    kept = {}
    real = PF.Port.run

    def run(self, *a, **k):
        rep = real(self, *a, **k)
        rw = self.mod_rewards()
        slots = []
        for s in rw["slots"]:
            at = s["address"] & 0x3FFFFF
            kind, value = self.reward_of(self.mod.data[at], self.mod.data[at + 1])
            slots.append({"n": s["n"], "address": s["address"], "events": s.get("events", []),
                          "original": s.get("original"), "type": self.mod.data[at], "id": self.mod.data[at + 1],
                          "kind": kind, "value": value,
                          "chain": self.chain_of(kind, value) if kind in self.progression else None})
        keys = {str(k): {"name": d.get("name"), "bits": EV.ram_bits(*d["bit"]) if d.get("bit") else []}
                for k, d in rw["key_items"].items()}
        kept.update(report=rep, slots=slots, key_items=keys)
        return rep
    PF.Port.run = run
    cd_basedata.port_romfree(asm, "CdAudit", os.path.join(dest, "port"), profile=info["base"])
    with open(os.path.join(dest, "port_report.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(kept, f, indent=0, default=str)
    with open(os.path.join(dest, "cd_seed.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(info, spec=spec), f, indent=1)


def open_port(folder):
    from prkit import games
    return Port(folder, games.get("ff5").vanilla)


def rom_image(port):
    """The seed's SNES ROM (its base with the patch's writes) as a file beside the port, or None without the base."""
    import cd_basedata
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


def _generator():
    import cd_seed
    return cd_seed.GENERATOR


PROFILE = gate.Profile(
    "career-day", __file__, PR, SEEDS, make, open_port,
    audits={"lint": lint.run, "native": native.run, "rewards": rewards.run, "snes": snes},
    depends=[(kitpath.TOOLS, lambda f: f.endswith(".py")),
             (os.path.join(os.path.dirname(kitpath.TOOLS), "data"), lambda f: f.endswith(".json")),
             (HERE, lambda f: f.endswith(".py") and not f.startswith("cd_audit")),
             (os.path.join(PR, "data"), lambda f: f.endswith((".json", ".bin")) and "baseline" not in f),
             (_generator(), lambda f: f.endswith((".py", ".csv", ".txt", ".ini", ".json")))])

if __name__ == "__main__":
    sys.exit(gate.main(PROFILE))
