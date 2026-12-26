"""A made-up slot of an Archipelago room, as the plugin writes one for tools/cd_seed.py --ap (kit PrKit/Multiworld ApSlot):
every place of the world, filled from Career Day's own item list and with two other players' things. No server, no ROM.
It ships in the bundle, for the harness only: `cdroom serve sample` plays one in the game on any test machine.

    python tools/ap_slot.py OUT.json [--four] [--lock 0|1|2] [--goal 0|1|2] [--trapped] [--seed N]
"""
import argparse
import csv
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cd_room as R  # noqa: E402
from cd_seed import GENERATOR  # noqa: E402

PLAYERS = {1: ("Bob", "A Link to the Past"), 2: ("Lenna", R.GAME), 3: ("Zoë<3", "Celeste 64")}
ME = 2
THINGS = {1: ("Hookshot", "Bombos", "Progressive Sword"), 3: ("Dash Refills", "Strawberry")}


def places(generator=GENERATOR):
    """{address: name} of every place the world has"""
    with open(os.path.join(generator, "tables", "rewards.csv"), encoding="utf-8-sig", newline="") as f:
        at = {int(r["address"], 16): f"{r['area']} - {r['description']}" for r in csv.DictReader(f)}
    for gone in (R.KNIFE, R.PLAIN_CHEST):
        at.pop(gone)
    return {**at, **{a: name for a, (_, name) in R.RIFT.items()}}


def slot(four=False, lock=1, goal=0, trapped=False, seed=1, put=None):
    """-> the file's document. put: {address: (item number or name, player)} places some things by hand"""
    rng = random.Random(seed)
    table, at = R.items(GENERATOR), places()
    keys = [n for n, (t, _, _) in table.items() if t in ("30", "50", "20", "60")]
    other = [n for n, (t, _, _) in table.items() if t not in ("30", "50", "20", "60")]
    rng.shuffle(keys)
    # what stays in this world, about two in three; the rest goes to the others, whose things take its place
    spots = sorted(at)
    rng.shuffle(spots)
    mine = keys[: len(spots) // 3] + rng.choices(other, k=len(spots) // 3)
    out = {}
    for i, a in enumerate(spots):
        who = ME if i < len(mine) else rng.choice((1, 3))
        item = mine[i] if who == ME else 900 + rng.randrange(3)
        out[a] = (item, who)
    out.update(put or {})
    rows = []
    for a in sorted(at):
        item, who = out[a]
        name = table[item][2] if who == ME else THINGS[who][item % len(THINGS[who])]
        rows.append({"location": R.LOCATIONS + a, "locationName": at[a], "item": item, "itemName": name, "player": who,
                     "playerName": PLAYERS[who][0], "game": PLAYERS[who][1],
                     "flags": int(who != ME and rng.random() < .4 or who == ME and table[item][0] in ("30", "50"))})
    jobs = ["Knight Crystal", "Bard Crystal", "Samurai Crystal", "RedMage Crystal"] if four else ["Ninja Crystal"]
    return {"game": R.GAME, "seed": f"made-up-{seed}", "slot": PLAYERS[ME][0], "player": ME,
            "slotData": {"four_job": int(four), "world_lock": lock, "progression_checks": 0, "trapped_chests": int(trapped),
                         "goal": goal, "starting crystals": jobs, "starting abilities": []},
            "placements": rows}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out")
    ap.add_argument("--four", action="store_true")
    ap.add_argument("--trapped", action="store_true")
    ap.add_argument("--lock", type=int, default=1)
    ap.add_argument("--goal", type=int, default=0)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(slot(a.four, a.lock, a.goal, a.trapped, a.seed), f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
