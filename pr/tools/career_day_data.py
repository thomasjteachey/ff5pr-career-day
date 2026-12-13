"""Career Day's reward tables from its MIT source: data/career_day.json, the cross-check for tools/ff5_mod_code.py.

The port doesn't read this: it reads the same facts from the mod's bytes (tools/ff5_mod_code.py: the reward
command's table, each slot's vanilla reward, the key item dispatcher and routines, the names), so a hack without
source ports too. tests/test_ff5.py ModCodeTest compares the two (where they differ, the base's code isn't the
source's, or the source's tables are wrong).

Career Day gives every reward (a crystal's jobs, a summon, a song, Kuzar's weapons, a boss's key item) from a
table of (type, id) pairs, one slot per reward, which its events read: `rewards.csv` names each slot (address,
place, what vanilla gives there), `rewards_key_items.csv` the key items its bosses drop. A seed writes the pairs.
This keeps, per slot, what the port needs: its address, place and description, and the vanilla reward resolved
through the mod's own id tables (crystal, magic, item names) to (kind, id[, count]).

Key items: each id's name, and what getting it does, read from the mod's asm (its reward dispatcher,
`reward_manager.asm`, calls one routine per key item in `key_items.asm`): the key item's own bit ($0A4A, high bit
first: the menu's list) and the routine's RAM writes, as ["set" | "clear", address, mask] (an `UnsetKeyItemBits`
ANDs the byte with its mask: every other bit clears); writes the routine makes only in one world (vehicle data)
as {"world": n, "writes": [[address, value], ...]}.

    python tools/career_day_data.py [--source mods/career-day/source]    # writes data/career_day.json
"""
import argparse
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import kitpath  # noqa: E402,F401  (the kit's tools: the public repository's kit/ submodule)
except ImportError:
    pass
PR = os.path.dirname(HERE)
SOURCE = os.path.join(os.path.dirname(PR), "mods", "career-day", "source")
TABLES = ("bigbridge-web", "careerdayapi", "tables")
ASM = ("bigbridge-web", "careerdayapi")
KEY_ITEM_RAM = 0x0A4A          # !eventflags: the owned key items, high bit first
OUT = os.path.join(PR, "data", "career_day.json")


def rows(src, name):
    with open(os.path.join(src, *TABLES, name), encoding="utf-8-sig", errors="replace") as f:
        return list(csv.DictReader(f))


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def build(src):
    names = {}
    for kind, table, col in (("job", "crystal_id.csv", "crystal_id"), ("spell", "magic_id.csv", "magic_id"),
                             ("item", "item_id.csv", "item_id")):
        for r in rows(src, table):
            names.setdefault(norm(r["readable_name"]), (kind, int(r[col], 16)))
    # vanilla's crystal names (the table says Mediator, the slots its old name)
    names.setdefault("trainer", names.get("mediator"))
    slots, unresolved = [], []
    for r in rows(src, "rewards.csv") + rows(src, "rewards_key_items.csv"):
        if r["address"].upper().startswith("D1") or any(s["address"] == int(r["address"], 16) for s in slots):
            continue                       # a chest (the chest table's own entry), or a slot both files list
        s = {"idx": int(r["idx"]), "address": int(r["address"], 16), "style": r["reward_style"],
             "area": r["area"], "description": r["description"]}
        o = names.get(norm(r["original_reward"]))
        if o is None:                      # the slot's short name: "Epee" (Epee Sword), "Lamia Harp" (Lamia's Harp)
            k = norm(r["original_reward"])
            near = {v for n, v in names.items() if n.startswith(k) or n.replace("s", "") == k.replace("s", "")}
            o = near.pop() if len(near) == 1 else None
        if r["original_reward"].startswith("New"):
            s["original"] = None           # the mod's own reward: nothing in vanilla there
        elif o:
            s["original"] = {"kind": o[0], "id": o[1]}
            m = re.match(r"(\d+) (\w+)", r["description"])     # "5 potions (from NPC)", not "12 Kuzar Events"
            if m and o[0] == "item" and norm(m.group(2)).rstrip("s") in norm(r["original_reward"]):
                s["original"]["count"] = int(m.group(1))
        else:
            s["original"] = {"name": r["original_reward"]}
            unresolved.append(r["original_reward"])
        slots.append(s)
    names = {int(r["keyitem_id"], 16): r["readable_name"] for r in rows(src, "key_items.csv")}
    effects = key_item_effects(src)
    key_items = {k: {"name": n, "bit": [KEY_ITEM_RAM + (k >> 3), 0x80 >> (k & 7)], **effects.get(k, {})}
                 for k, n in sorted(names.items())}
    return {"about": "Career Day (Studio Big Bridge, github.com/caerulius/FFVCareerDay, MIT): reward slots and "
                     "key items, made by tools/career_day_data.py",
            "reward_slots": slots, "key_items": key_items}, unresolved


def asm_lines(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return [l.split(";")[0].strip() for l in f]


def key_item_effects(src):
    """{key item id: {"ram": [[op, address, mask]], "world": {...}}} from the dispatcher and the routines."""
    base = os.path.join(src, *ASM)
    disp = asm_lines(os.path.join(base, "shared_asm", "shared_core", "reward_manager.asm"))
    routine, cmp = {}, None
    for l in disp:
        m = re.match(r"CMP #\$([0-9A-Fa-f]{2})$", l)
        if m:
            cmp = int(m.group(1), 16)
            continue
        m = re.match(r"JSL (KeyItem\w+)$", l)
        if m and cmp is not None:
            routine.setdefault(m.group(1), cmp)
            cmp = None
    out, cur, a, x, world = {}, None, None, None, None
    for l in asm_lines(os.path.join(base, "career_day", "asm", "open_world", "key_items.asm")):
        m = re.match(r"(KeyItem\w+):$", l)
        if m:
            if m.group(1) in routine:
                cur, a, x, world = out.setdefault(routine[m.group(1)], {"ram": []}), None, None, None
            elif m.group(1).endswith("Finish"):
                world = None                       # the world test's branch target: unconditional again
            continue
        if cur is None or not l:
            continue
        up = l.upper()
        if up == "RTL":
            cur = None
            continue
        m = re.match(r"LDA \$000A2D$", up)
        if m:
            world = "?"
            continue
        m = re.match(r"CMP #\$([0-9A-F]{2})$", up)
        if m and world == "?":
            world = {"world": int(m.group(1), 16), "writes": []}
            cur.setdefault("world_writes", []).append(world)
            continue
        m = re.match(r"LDA #\$([0-9A-F]{2})$", up)
        if m:
            a = int(m.group(1), 16)
            continue
        m = re.match(r"LDX #\$([0-9A-F]{4})$", up)
        if m:
            x = int(m.group(1), 16)
            continue
        m = re.match(r"STA \$([0-9A-F]{4})$", up)
        if m and isinstance(world, dict):
            world["writes"].append([int(m.group(1), 16), a])
            continue
        if up == "JSL SETKEYITEMBITS":
            cur["ram"].append(["set", 0x0A00 + x, a])
        elif up == "JSL UNSETKEYITEMBITS":
            cur["ram"].append(["clear", 0x0A00 + x, 0xFF & ~a])
        else:
            m = re.match(r"(TRB|TSB) \$([0-9A-F]{4})$", up)
            if m:
                cur["ram"].append(["clear" if m.group(1) == "TRB" else "set", int(m.group(2), 16), a])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--source", default=SOURCE)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    data, unresolved = build(a.source)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"{a.out}: {len(data['reward_slots'])} reward slots, {len(data['key_items'])} key items; "
          f"unresolved vanilla rewards: {unresolved}")


if __name__ == "__main__":
    main()
