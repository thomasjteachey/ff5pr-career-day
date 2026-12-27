"""A Career Day seed for one player's slot in an Archipelago room (a multiworld), made without the room's ROM patch: a
connected player may ask the server what each of the slot's places holds, and that, with the slot's own options, is all a
seed needs. The plugin asks (kit PrKit/Multiworld ApSlot) and hands it over as a file: tools/cd_seed.py --ap FILE.

  FILE  {"game", "seed", "slot", "player", "slotData": {...}, "placements": [{"location", "locationName", "item",
         "itemName", "player", "playerName", "game", "flags"}]}

Career Day's own generator (MIT) still makes the seed: the start, shops, bosses, monsters, prices, hints' addresses. What
the room decides replaces its choices (seed_class): the starting jobs and what each place holds. Then the port writes
room.json beside track.json (write_room), which is what the plugin plays by: each location's place, each item's commands.

The world it is played with ("Final Fantasy V Career Day", github.com/junglechief87/arch_ffvcd) has no license, so nothing
of it is here. What the two must agree on are numbers: a location is LOCATIONS + the address of its reward in the SNES
game, an item is ITEMS + its number in Career Day's own tables/arch_id.csv, and the few in EXTRA_ITEMS, GIL and RIFT.

Not everything that world expects of its ROM is so in Career Day's own. What it adds or keeps open is made up for:
  RIFT   seven bosses of the Rift that give nothing in Career Day: their places are taken by the story bit each sets,
         and what the room put there is given by the plugin.
  GONE   places that close for good: once the bit is set, what was left there is sent (and, if it is this game's own,
         given), so nobody waits for an item no one can reach.
  Ifrit  stays in the Library when Ifrit's Fire comes from elsewhere (KEEP).
  The sword and the knife in Moore are one place: whichever is taken gives the same.
"""
import csv
import json
import os
import unicodedata

import cd_options

GAME = "Final Fantasy V Career Day"
FILE = "room.json"
SAVED = "cd_room.json"                  # the plugin's file, kept in the seed's folder: a new port of the seed reads it again
ITEMS, LOCATIONS = 352_000_000, 342_000_000
# items past arch_id.csv: number -> (type, id) as Career Day's reward tables write them
EXTRA_ITEMS = {200: ("Magic", "00", "Fire Sword Magic"), 254: ("Magic", "36", "Drag Time Magic")}
# gil: item number 900 on
GIL = dict(enumerate((100, 300, 1000, 5000, 9900, 8000, 4400, 10000, 5000, 8000, 5000, 9000, 18000, 2500, 4900, 9500, 9000,
                      8000, 10000, 12000, 12000, 9000, 12000, 5000, 15000, 20000, 25000), 900))
TYPES = {"Item": "40", "Magic": "20", "Crystal": "50", "Ability": "60", "Key Item": "30"}
KINDS = {"40": "item", "20": "spell", "50": "job", "60": "ability", "30": "key"}
WORLDS = {0: 1, 1: 2, 2: 0}             # the slot's world_lock -> Career Day's option of that name
GOALS = {0: "exdeath", 1: "exdeath2", 2: "pianos"}

RIFT = {0xC0FBF0: (0x179, "Calofisteri"), 0xC0FBF2: (0x174, "Apanda"), 0xC0FBF4: (0x173, "Apocalypse"),
        0xC0FBF6: (0x172, "Catastrophe"), 0xC0FBF8: (0x175, "Halicarnassus"), 0xC0FBFA: (0x177, "Twintania"),
        0xC0FBFC: (0x178, "Necrophobe")}
PIANOS = tuple(range(0x188, 0x190))     # the story bits of the eight pianos
SLOTS = 0xC0FAB0                        # the reward table: slot n's pair is at SLOTS + 2n
BLADE, KNIFE = 0xC0FB28, 0xC0FB2A       # Moore's old man: one place in a room
PLAIN_CHEST = 0xD1323A                  # 300 gil in a chest that is no place of the room
IFRIT_FIRE, IFRIT = 0x02, (0x0A86, 0x80)     # the key item whose routine sends Ifrit away, and his NPC bit


def chests(first, last):
    return tuple(range(first, last + 1, 4))


# story bit -> (what closed, the places inside)
GONE = {
    0x017: ("The Wind Shrine", (0xC0FAF4,)),
    0x030: ("The Fire-Powered Ship", (0xC0FB7C, *chests(0xD13336, 0xD1334A), *chests(0xD1337E, 0xD13386))),
    0x1E4: ("Castle Karnak", chests(0xD132F6, 0xD1332E)),
    0x1E3: ("The Tower of Walse", chests(0xD132E2, 0xD132EE)),
    0x075: ("The Great Forest of Moore", (0xC0FB36, *chests(0xD1344A, 0xD13472))),
    0x1F2: ("Fork Tower", chests(0xD1351E, 0xD1352A)),
}


class Room:
    """The plugin's file, read. .at {address: placement}, .table {item number: (type, id, name)} (items)"""

    def __init__(self, raw, table):
        if raw.get("game") != GAME:
            raise SystemExit(f"cd_seed: this room's slot plays {raw.get('game')!r}, not {GAME}")
        self.seed, self.slot, self.player = str(raw.get("seed", "")), raw["slot"], int(raw["player"])
        self.data, self.table = raw.get("slotData") or {}, table
        self.at = {p["location"] - LOCATIONS: p for p in raw["placements"]}
        if not self.at:
            raise SystemExit("cd_seed: the room lists no places for this slot")
        self.goal = GOALS.get(int(self.data.get("goal", 0)), "exdeath")
        self.commands, self.names = {}, {}      # item number -> its commands in this port, the key of the game's own name for it

    @property
    def jobs(self):
        """The starting jobs, as Career Day names them"""
        return [str(n).split(" ")[0] for n in self.data.get("starting crystals") or []]

    def mine(self, p):
        return p["player"] == self.player

    def options(self, o):
        """The seed's options: the room's where it decides, else the player's."""
        four, lock = bool(self.data.get("four_job")), int(self.data.get("world_lock", 0))
        if lock not in WORLDS:
            raise SystemExit(f"cd_seed: the room's world_lock {lock} is newer than this Career Day")
        o = dict(o, fjf=four, fjf_num_jobs=4, fjf_strict=True, world_lock=WORLDS[lock], end_on_exdeath1=self.goal == "exdeath2",
                 trapped_chests=bool(self.data.get("trapped_chests")), progressive_rewards=False, key_items_in_mib=False,
                 grantkeyitems=False, free_tablets=0, kuzar_credits_warp=False, item_randomization=False,
                 enforce_all_jobs=False, spoiler_log=True)          # (spoiler_log: "write none": the room has its own)
        jobs = self.jobs
        if len(jobs) < (4 if four else 1) or not set(jobs) <= set(cd_options.JOBS[1:]):
            raise SystemExit(f"cd_seed: the room's starting jobs aren't Career Day's: {', '.join(jobs) or 'none'}")
        o.update({f"job_{n}": jobs[n - 1] if four else "Random" for n in range(1, 5)})
        return o


def load(path, generator):
    with open(path, encoding="utf-8-sig") as f:
        return Room(json.load(f), items(generator))


def beside(patch_path, generator):
    """The room of a seed folder's patch, or None for a seed of its own"""
    path = os.path.join(os.path.dirname(patch_path), SAVED)
    return load(path, generator) if os.path.exists(path) else None


def save(path, folder):
    """The plugin's file, kept in the seed's folder. It holds what the room placed: no address, no password."""
    with open(path, encoding="utf-8-sig") as f:
        raw = json.load(f)
    keep = {k: raw[k] for k in ("game", "seed", "slot", "player", "slotData", "placements") if k in raw}
    with open(os.path.join(folder, SAVED), "w", encoding="utf-8", newline="\n") as f:
        json.dump(keep, f, ensure_ascii=False, separators=(",", ":"))


def items(generator):
    """{item number in a room: (reward type, reward id, name)}, all as Career Day's tables have them (hex text)"""
    out = {}
    with open(os.path.join(generator, "tables", "arch_id.csv"), encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            out[ITEMS + int(r["arch_id"])] = (TYPES[r["item_type"]], r["item_id"], r["name"])
    for n, (kind, i, name) in EXTRA_ITEMS.items():
        out.setdefault(ITEMS + n, (TYPES[kind], i, name))
    for n, amount in GIL.items():
        power = 0
        value = amount
        while value > 0xFF:             # an amount is a byte times a power of ten
            value, power = value // 10, power + 1
        out[ITEMS + n] = (f"{power:02X}", f"{value:02X}", f"{amount} Gil")
    return out


SUFFIXES = (" Item", " Crystal", " Ability", " Magic")


def plain(name):
    """An item's name without the word that says its kind"""
    for s in SUFFIXES:
        if name.endswith(s):
            return name[:-len(s)]
    return name


def clean(text, limit=40):
    """A name from the room as the game's lines can show it: no control characters, no markup, not longer than a line"""
    text = "".join(c if c.isprintable() and c not in "<>" else " " for c in str(text))
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit - 1].rstrip() + "\u2026"


def spelled(text, letters):
    """A name in the letters the SNES game has (its hints): accents dropped, anything else left out"""
    flat = "".join(c for c in unicodedata.normalize("NFKD", str(text)) if not unicodedata.combining(c))
    return " ".join("".join(c if c in letters else " " for c in flat).split()) or "someone"


def owner_line(room, p):
    """What a line calls something that is not this game's to give: "Bob's Hookshot"."""
    name = clean(p["itemName"])
    return name if room.mine(p) else f"{clean(p['playerName'], 20)}'s {name}"


def native(room):
    """{address: (type, id, name)} of the places Career Day gives by itself: this slot's own items in its own places. The
    rest of the room's places here give nothing and say whose item it was (others)."""
    out = {a: room.table[p["item"]] for a, p in room.at.items() if room.mine(p) and p["item"] in room.table and a not in RIFT}
    if BLADE in out:
        out[KNIFE] = out[BLADE]
    return out


def others(room):
    """{address: line} for the port (kit port_ff5.Port's others)"""
    mine = native(room)
    out = {a: owner_line(room, p) for a, p in room.at.items() if a not in mine and a not in RIFT}
    if BLADE in out:
        out[KNIFE] = out[BLADE]
    return out


# --- the generator -------------------------------------------------------------------------------------------------------

class Placed:
    """What a room put in a place, as Career Day's Reward writes and lists a collectible"""
    tier = 1

    def __init__(self, reward_type, reward_id, name):
        self.reward_type, self.patch_id = reward_type, reward_id
        self.name = self.type = "Archipelago"
        self.collectible_name = self.reward_name = self.shop_name = name


def seed_class(conductor, room):
    """Career Day's Conductor with the room's choices in place of its own"""
    mine = native(room)

    class RoomConductor(conductor.Conductor):
        def get_crystals(self):
            if self.fjf:                             # job_1 to job_4: Room.options
                return super().get_crystals()
            jobs = self.CM.get_all_of_type(conductor.Crystal)
            start = next(c for c in jobs if c.collectible_name == room.jobs[0])
            i = self.RE.randrange(len(start.starting_spell_list))
            spell = start.starting_spell_list[i]
            start.starting_spell, start.starting_spell_id = (spell, start.starting_spell_ids[i]) if spell else ("None", "FF")
            for c in (*jobs, *self.CM.get_all_of_type(conductor.Ability)):       # the room has placed them all
                self.CM.add_to_placement_history(c, "No")
            here = {i for t, i, _ in mine.values() if t == "50"}
            return start, [c for c in jobs if c is not start and c.reward_id in here]

        def randomize_key_items(self):
            """Every place, not only the key ones"""
            for r in self.RM.rewards:
                at = int(r.address, 16)
                if at in mine:
                    t, i, name = mine[at]
                    got = self.CM.get_by_id_and_type(i, t)
                    if got:
                        self.CM.add_to_placement_history(got, r)
                elif at in room.at or at == KNIFE and BLADE in room.at:
                    t, i, name, got = "00", "00", "", None
                elif at == PLAIN_CHEST:
                    t, i, name, got = "02", "03", "300 Gil", None
                else:                                # a place this room hasn't: something from the generator's own bag
                    got = self.CM.get_random_collectible(self.RE, monitor_counts=True, of_type=conductor.Item,
                                                         reward_loc_tier=r.tier, next_reward=r, tiering_config=True,
                                                         tiering_percentage=self.tiering_percentage,
                                                         tiering_threshold=self.tiering_threshold)
                r.set_collectible(got or Placed(t, i, name))
            # a place the generator's own list leaves out (the second blade in Moore) is written here
            listed = {int(r.address, 16) for r in self.RM.rewards}
            more = {a: mine.get(a, ("00", "00")) for a in (*room.at, KNIFE) if a not in listed and a not in RIFT}
            self.exdeath_patch = self.exdeath_choice() + "".join(f"\norg ${a:06X} \ndb ${v[0]}, ${v[1]}" for a, v in more.items()) + "\n"
            return int(self.conductor_config["NUM_KEY_ITEMS"])

        def exdeath_choice(self):
            """After Exdeath in the second world the player picks one of three of the seed's own key items (else other
            rewards of its own) out of the place it is in; the place still has it. The event names a place by its number
            in the reward table, so a chest can't be one."""
            def number(r):
                n, odd = divmod(int(r.address, 16) - SLOTS, 2)
                return n if not odd and 0 <= n < 0x100 else None
            picks = [r for r in self.RM.rewards if r.exdeath_address and int(r.address, 16) in mine and number(r) is not None]
            self.RE.shuffle(picks)
            picks.sort(key=lambda r: (r.collectible.reward_type != "30", "Tablet" in r.collectible.reward_name))
            named = {}
            for r in picks:
                name = "".join(c for c in plain(r.collectible.reward_name) if c in self.TP.text_dict2)[:24]
                named.setdefault(name, f"{number(r):02X}")
            while named and len(named) < 3:          # (two at least of one name can't be told apart: say which)
                name, at = next(iter(named.items()))
                named[f"{name[:20]} ({len(named) + 1})"] = at
            return self.TP.run_exdeath_rewards(dict(list(named.items())[:3])) if named else ""

        def randomize_rewards_by_areas(self):
            """Only which chests are monster boxes: one with an item, or another player's (the box gives the item id)"""
            if not self.trapped_chests:
                return
            for box in self.MIBM.monsters_in_boxes:
                free = [r for r in self.RM.rewards if r.area == box.area and r.reward_style in ("chest", "mib_key")
                        and r.mib_type is None and r.collectible.reward_type in ("40", "00")
                        and int(r.address, 16) != PLAIN_CHEST]
                own = [r for r in free if r.address == box.monster_chest_id]
                if free:
                    self.RE.choice(own or free).mib_type = box.monster_chest_data
                    box.processed = True

        def assign_hints(self):
            """Fifteen townspeople: where this world's own key items are, what others wait for here, and where neither is"""
            rewards = [(r, room.at.get(int(r.address, 16))) for r in self.RM.rewards]
            rewards = [(r, p) for r, p in rewards if p]
            letters = {c for c in self.TP.text_dict2 if len(c) == 1}
            keys = [f"They say that {r.area}|holds the {plain(r.collectible.reward_name)}." for r, _ in rewards
                    if r.collectible.reward_type == "30"]
            asked = [(r, p) for r, p in rewards if p["flags"] & 1 and not room.mine(p)]
            sought = [f"They say that {r.area}|holds {spelled(p['playerName'], letters)[:16]}'s|{spelled(p['itemName'], letters)[:30]}."
                      for r, p in asked]
            wanted = {r.area for r, p in rewards if p["flags"] & 1 or r.collectible.reward_type in ("30", "50")}
            barren = [f"They say that {a}|holds nothing anyone seeks." for a in sorted({r.area for r, _ in rewards} - wanted)]
            for lines in (keys, sought, barren):
                self.RE.shuffle(lines)
            lines = keys[:5] + sought[:5] + barren[:5]
            lines += (keys[5:] + sought[5:] + barren[5:])[:15 - len(lines)]
            lines += ["They say that other worlds|hold what this one lacks."] * (15 - len(lines))
            self.RE.shuffle(lines)
            out = "\n; Hints\n"
            for spot, line in zip(self.DM.files["hints"].values(), lines):
                room_for = int(spot["end"], 16) - int(spot["start"], 16)
                out += f"org ${spot['start']}\n{self.TP.run_encrypt_text_string_hints(line[:room_for])}, $00\n"
            return out, ""

    return RoomConductor


# --- the port ------------------------------------------------------------------------------------------------------------

def before_port(room, port):
    """What a room's game changes in the port (cd_basedata._port, before it runs)"""
    real = port.key_item_reward

    def key_item_reward(k):
        got = real(k)
        if got and k == IFRIT_FIRE:
            import ff5_events as EV
            stays = set(EV.ram_bits(*IFRIT))
            got = {**got, "bits": [b for b in got["bits"] if b[0] not in stays]}
        return got
    port.key_item_reward = key_item_reward

    given = port.items_given
    port.items_given = lambda: given() | {int(i, 16) for t, i, _ in room.table.values() if t == "40"}   # (gear FF V never gives)
    lines = port.port_reward_lines

    def port_reward_lines():
        # every item another player can send, while the port can still add what the remaster lacks to its tables
        for number, (t, i, _) in room.table.items():
            got = commands(port, t, i)
            if got:
                room.commands[number] = got
                room.names[number] = name_key(port, t, int(i, 16))
        return lines()
    port.port_reward_lines = port_reward_lines


def name_key(port, reward_type, value):
    """The system-text key of the remaster's own name for a reward (None: gil)"""
    kind = KINDS.get(reward_type)
    if kind == "ability":               # (its line names what the kit taught: here it is asked before)
        cs = port.reward_contents(kind, value)
        return port.mm.table("content").rows[cs[0]]["mes_id_name"] if cs else None
    return port.reward_name_key(kind, value) if kind else None


def commands(port, reward_type, reward_id):
    """The port's own commands for a reward: {"ops": [...], "bits": [[bit, 1|0]]}, or None where the remaster has none"""
    value = int(reward_id, 16)
    kind = KINDS.get(reward_type, "gil")
    if kind == "gil":
        value *= 10 ** int(reward_type, 16)
    if kind == "key":
        return port.key_item_reward(value)
    op = port.reward_command(kind, value)
    return {"ops": [op], "bits": []} if op else None


def write_room(room, out):
    """room.json: what the plugin plays the room by. An item's commands are the ones the port gives that reward by."""
    given = native(room)
    gone = {a: bit for bit, (_, places) in GONE.items() for a in places}
    places = {}
    for a, p in sorted(room.at.items()):
        row = {"address": a, "item": p["item"], "line": owner_line(room, p)}
        if room.mine(p):
            row["own"] = True
        if a in RIFT:
            row["bit"], row["name"] = RIFT[a]
        if a in gone:
            row["gone"] = gone[a]
        if room.mine(p) and a not in given:
            row["by_plugin"] = True             # the place gives nothing by itself
        places[str(LOCATIONS + a)] = row
    listed = {}
    for number, (t, i, name) in sorted(room.table.items()):
        got, kind = room.commands.get(number), KINDS.get(t, "gil")
        listed[str(number)] = {"name": plain(name), "kind": kind,
                               **({"key": room.names[number]} if room.names.get(number) else {}),
                               **({"school": plain(name).split()[-1]} if kind == "spell" else {}),
                               **({"ops": [short(o) for o in got["ops"]], "bits": got["bits"]} if got else {})}
    doc = {"about": "an Archipelago room's slot, as this port plays it (tools/cd_room.py; CareerDayPlugin/CdRoom.cs)",
           "game": GAME, "seed": room.seed, "slot": room.slot, "player": room.player, "goal": room.goal, "pianos": list(PIANOS),
           "also": {str(KNIFE): BLADE}, "closed": {str(bit): name for bit, (name, _) in GONE.items()},
           "locations": places, "items": listed}
    with open(os.path.join(out, FILE), "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
    return doc


def short(op):
    """A script command as the plugin runs it: its name and operands"""
    values = op.get("operands", {})
    return {"op": op["mnemonic"], "i": values.get("iValues", []), "s": [s for s in values.get("sValues", []) if s]}
