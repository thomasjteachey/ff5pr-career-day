"""What the kit's Track pages are told of a Career Day seed (port_ff5.write_track): a name for each check that tells no
reward, and what it takes to reach it. The rules are the generator's own (tables/json/rewards.json: what its logic asks
of each boss's key item, for the seed's world lock); data/cd_checks.json holds the names and what the generator doesn't
say, each with its reason there. A check no rule speaks of gets none, and Track says so.
"""
import csv
import json
import os

import cd_options
import cd_seed

CHECKS = os.path.join(cd_seed.PR, "data", "cd_checks.json")
REWARDS = 0xC0FAB0              # the reward table: slot n is read at + 2n
LOCKS = {0: "required_key_items", 1: "required_key_items_lock1", 2: "required_key_items_lock2"}   # conductor.py's columns
END_HERE = "this seed ends with Exdeath in World 2"


def _data():
    with open(CHECKS, encoding="utf-8") as f:
        return json.load(f)


def _numbered(d):
    return {int(k): v for k, v in d.items()}


def names(d=None):
    """({reward slot: the Track menu's name for it}, [events that hand out another slot's reward])"""
    d = d or _data()
    return _numbered(d["names"]), tuple(d["copies"])


def _plain(name):
    return "".join(c for c in name.lower() if c.isalnum())


def generator_rules(lock, generator=None):
    """({slot: {"needs": [key item ids], "world": n}}, {world 2 or 3: [key item ids that open it]}): each boss's key item
    as the generator's logic has it. A row's column for the seed's lock is what the place itself needs and what the world
    needs; the column without a lock is the place's alone."""
    tables = os.path.join(generator or cd_seed.GENERATOR, "tables")
    with open(os.path.join(tables, "key_items.csv"), encoding="utf-8-sig", newline="") as f:
        ids = {_plain(r["readable_name"]): int(r["keyitem_id"], 16) for r in csv.DictReader(f)}
    with open(os.path.join(tables, "json", "rewards.json"), encoding="utf-8-sig") as f:
        rows = [r for r in json.load(f).values() if r["reward_style"] == "key" and r["address"].upper().startswith("C0")]

    def needs(row, column):
        return {ids[_plain(x)] for x in (row[column] or "").strip("[]").split(",") if x.strip()}
    checks, worlds = {}, {}
    for r in rows:
        own, world = needs(r, LOCKS[0]), int(float(r["world"]))
        checks[(int(r["address"], 16) - REWARDS) // 2] = {"needs": sorted(own), "world": world}
        worlds.setdefault(world, set()).add(frozenset(needs(r, LOCKS[lock]) - own))
    mixed = {w: v for w, v in worlds.items() if len(v) != 1}
    if mixed or worlds.pop(1) != {frozenset()}:
        raise ValueError(f"the generator's rules don't give each world one lock: {mixed or worlds}")
    return checks, {w: sorted(next(iter(v))) for w, v in worlds.items()}


def rules(options=None, generator=None):
    """The access rules of a seed made with these options, as the kit's porter takes them (port_ff5.Port.check_rules)"""
    o, d = {**cd_options.DEFAULTS, **(options or {})}, _data()
    checks, opens = generator_rules(int(o["world_lock"]), generator)
    worlds = {w: {**r, "needs": opens[w]} for w, r in _numbered(d["worlds"]).items()}
    if o["end_on_exdeath1"] and opens[3]:
        worlds[3] = {"open": worlds[3]["open"], "never": END_HERE}
    return {"checks": checks, "behind": _numbered(d["behind"]), "shares": d["shares"], "worlds": worlds,
            "places": _numbered(d["places"]), "hints": d["hints"]}


def tell(port, options=None):
    """Career Day's names and rules -> the porter"""
    port.check_names, port.check_copies = names()
    port.check_rules = rules(options)
