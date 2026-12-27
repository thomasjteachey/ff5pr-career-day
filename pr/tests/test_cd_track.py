"""Career Day's Track menu: what it calls each check, that no name, count, rule or question mark tells a reward before it
is taken, and what it says it takes to reach one (data/cd_checks.json, tools/cd_track.py, the kit's write_track and
PrKit/Events/PortChecks.cs)."""
import json
import os
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import kitpath  # noqa: E402,F401
import cd_basedata  # noqa: E402
import cd_seed  # noqa: E402
import cd_track  # noqa: E402
from prkit import data  # noqa: E402

PR = os.path.dirname(HERE)
TABLES = os.path.join(PR, "..", "mods", "career-day", "source", "bigbridge-web", "careerdayapi", "tables", "json")
# slots the generator's own reward list (career_day.json) leaves out: the Phantom Village's (reward_events/
# miragevillage_miragevest.asm, slot 0x28) and the tablets a seed can start with
UNLISTED = {0x28, *range(144, 148)}
CAN_PORT = os.path.isfile(cd_basedata._data_paths(cd_seed.WEBSITE_BASE)[0]) and data.GameData("ff5").extracted


class Names(unittest.TestCase):
    def setUp(self):
        self.names, self.copies = cd_track.names()

    def test_every_reward_slot_has_a_name_of_its_own(self):
        with open(os.path.join(PR, "data", "career_day.json"), encoding="utf-8") as f:
            slots = {(s["address"] - 0xC0FAB0) // 2 for s in json.load(f)["reward_slots"] if 0xC0FAB0 < s["address"] < 0xC0FC00}
        self.assertGreater(len(slots), 100)
        self.assertEqual(slots - set(self.names), set())
        self.assertEqual(set(self.names) - slots, UNLISTED)
        self.assertEqual(len(set(self.names.values())), len(self.names))
        self.assertFalse([t for t in self.names.values() if not t.strip() or len(t) > 44])

    def test_the_events_that_hand_out_another_checks_reward(self):
        """exdeathcastle2_keyitems.asm moves three events' pointers (org $C83320 + 3n) to code whose reward the seed picks"""
        asm = os.path.join(PR, "..", "mods", "career-day", "source", "projects", "career_day", "asm", "world2",
                           "exdeathcastle2_keyitems.asm")
        if not os.path.isfile(asm):
            self.skipTest("Career Day's source submodule isn't checked out")
        import re
        with open(asm, encoding="utf-8", errors="replace") as f:
            moved = [int(m.group(1), 16) for m in re.finditer(r"^org \$(C83[0-9A-F]{3})\s+db \$[0-9A-F]{2}, \$04, \$F9", f.read(),
                                                              re.M | re.I)]
        self.assertEqual(sorted((a - 0xC83320) // 3 for a in moved), sorted(self.copies))


GENERATOR = os.path.isfile(os.path.join(cd_seed.GENERATOR, "tables", "json", "rewards.json"))


@unittest.skipUnless(GENERATOR, "Career Day's source submodule isn't checked out")
class Rules(unittest.TestCase):
    """What the generator's own table says each boss's key item takes, per world lock."""

    def test_the_bosses(self):
        ANTI_BARRIER, BRACELET, SUBMARINE, TRENCH = 7, 8, 6, 13
        rules = cd_track.rules({"world_lock": 1})["checks"]
        self.assertEqual(len(rules), 38)
        self.assertEqual(rules[97], {"needs": [], "world": 1})
        self.assertEqual(rules[120], {"needs": [ANTI_BARRIER, BRACELET], "world": 2})
        self.assertEqual(rules[124], {"needs": [SUBMARINE, TRENCH], "world": 3})
        for lock in (0, 2):         # the lock is the world's: a place itself takes the same
            self.assertEqual(cd_track.rules({"world_lock": lock})["checks"], rules)

    def test_the_worlds(self):
        needs = {lock: [cd_track.rules({"world_lock": lock})["worlds"][w]["needs"] for w in (2, 3)] for lock in (0, 1, 2)}
        self.assertEqual(needs, {0: [[], []], 1: [[21], [7, 8, 21]], 2: [[], [7, 8]]})
        self.assertEqual(cd_track.rules()["worlds"][2]["needs"], [21])          # the website's default is lock 1
        ends = cd_track.rules({"world_lock": 2, "end_on_exdeath1": True})["worlds"][3]
        self.assertEqual(ends, {"open": 1242, "never": cd_track.END_HERE})
        self.assertNotIn("never", cd_track.rules({"world_lock": 0, "end_on_exdeath1": True})["worlds"][3])

    def test_what_the_table_leaves_out(self):
        r = cd_track.rules()
        self.assertEqual({r["checks"][to]["world"] for to in r["behind"].values()}, {1})
        self.assertFalse(set(r["behind"]) & set(r["checks"]))
        self.assertEqual(r["shares"][0]["slots"], list(range(41, 53)))


@unittest.skipUnless(CAN_PORT, "needs the base data and the game's extracted files (the maintainer's machine)")
class Seeds(unittest.TestCase):
    """Two seeds' track.json: what is said of an untaken check is the same in both."""

    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.TemporaryDirectory()

        def port(n):
            out = os.path.join(cls.work.name, str(n))
            cls.run_seed(n, out)
            with open(os.path.join(out, "port", "track.json"), encoding="utf-8") as f:
                return json.load(f)
        with ThreadPoolExecutor(2) as pool:
            cls.tracks = list(pool.map(port, (12345, 777)))         # the second without hints (run_seed)

    @staticmethod
    def run_seed(n, out):
        import subprocess
        subprocess.run([sys.executable, os.path.join(PR, "tools", "cd_seed.py"), "--seed", str(n), "--out", out,
                        "--port-sub", "port", *(["--set", "hints_flag=false"] if n == 777 else [])], check=True, capture_output=True, cwd=PR)

    @classmethod
    def tearDownClass(cls):
        cls.work.cleanup()

    def test_only_the_reward_differs(self):
        a, b = ([{k: v for k, v in c.items() if k not in ("reward", "reward_text", "kind")} for c in t["checks"]]
                for t in self.tracks)
        self.assertEqual(a, b)
        self.assertNotEqual([c["reward_text"] for c in self.tracks[0]["checks"]],
                            [c["reward_text"] for c in self.tracks[1]["checks"]])

    def test_every_check_is_named(self):
        for t in self.tracks:
            self.assertEqual([c["slot"] for c in t["checks"] if not c["name"]], [])
            self.assertEqual(len(t["copies"]), 3)

    def test_the_hints(self):
        """the fifteen people of the generator's list, each hint by every line that says it; none in a seed without hints"""
        import csv
        hints = self.tracks[0]["hints"]
        self.assertEqual(self.tracks[1]["hints"], [])
        with open(os.path.join(cd_seed.GENERATOR, "tables", "hint_npc.csv"), encoding="utf-8-sig", newline="") as f:
            self.assertEqual(len(hints), len(list(csv.DictReader(f))))
        self.assertEqual([h["who"] for h in hints if not h["place_text"] or not h["who"]], [])
        self.assertEqual(len({(h["who"], h["place_text"]) for h in hints}), 15)      # told apart by who and where
        # every line of the seed's that is a hint belongs to one, and says the same as its first
        port = os.path.join(self.work.name, "12345", "port")
        with open(os.path.join(port, "event_vm.json"), encoding="utf-8") as f:
            pkg = json.load(f)
        story = {}
        for folder, _dirs, files in os.walk(os.path.join(port, "message")):
            if "story_mes_en.txt" in files:
                with open(os.path.join(folder, "story_mes_en.txt"), encoding="utf-8-sig") as f:
                    story = dict(x.rstrip("\r\n").split("\t", 1) for x in f if "\t" in x)
        said = {int(n): " ".join((d.get("text") or story.get(d.get("key")) or "").split()) for n, d in pkg["dialog"].items()}
        by_line = {n: h["text"] for h in hints for n in h["lines"]}
        self.assertEqual({n: t for n, t in said.items() if t.startswith("They say that ")}, by_line)
        # so does every message of the remaster's own that got one (the rooms its people and scripts still speak in)
        self.assertEqual({k: " ".join(t.split()) for k, t in story.items() if t.startswith("They say that ")},
                         {k: h["text"] for h in hints for k in h["keys"]})
        # each can be heard: from such a message, or from somebody the port answers in a room that has them
        with open(os.path.join(port, "event_dialect.json"), encoding="utf-8") as f:
            speakers = self.speakers(pkg, json.load(f))
        self.assertEqual([(h["who"], h["place_text"]) for h in hints if not h["keys"] and not set(h["lines"]) & speakers], [])

    @staticmethod
    def speakers(pkg, dialect):
        """the lines of the people the port answers in its rooms: those of their own lists, and of the events they start"""
        import base64
        import ff5_events as EV
        code, lines = base64.b64decode(pkg["code"]), set()
        for m in pkg["owned"]:
            for t in (t for room in pkg["maps"].get(str(m), {}).get("rooms", ()) for t in room.get("triggers", ()) if t[0] == "npc"):
                entry = pkg["entries"].get(str(t[3]), {})
                lines.update(entry.get("npc_list", ()))
                for event in {e for _conds, e in entry.get("cases", ()) if e > 0}:
                    for pos, op, _n in EV.walk(code, pkg["events"][event], dialect):
                        if dialect["ops"].get(f"{op:02X}", {}).get("prim") == "message":
                            lines.add(int.from_bytes(code[pos + 1:pos + 3], "little") & 0x7FFF)
        return lines

    def test_every_check_has_a_place_and_most_a_rule(self):
        t = self.tracks[0]
        self.assertEqual([c["slot"] for c in t["checks"] if not c["place_text"] or not c["worlds"]], [])
        self.assertEqual(len(t["checks"]), 110)
        self.assertEqual(sum(1 for c in t["checks"] if c["needs"] is not None), 82)
        ids = {k["id"] for k in t["key_items"]}
        self.assertEqual([c["slot"] for c in t["checks"] if set(c["needs"] or []) - ids], [])
        self.assertEqual([k["text"] for k in t["key_items"] if len(k["bits"]) != 1], [])

    def test_the_rules_we_add_hold(self):
        """a check "behind" another is in the same place, a boss's second reward goes by the boss's rule, and the sealed
        weapons' three picks a Tablet are the event code's"""
        import base64
        t = self.tracks[0]
        by = {c["slot"]: c for c in t["checks"]}
        for slot, boss in cd_track.rules()["behind"].items():
            self.assertEqual(by[slot]["place"], by[boss]["place"], slot)
        for second, boss in ((16, 127), (18, 119), (20, 123), (22, 130), (33, 124), (37, 100), (53, 132), (54, 131), (65, 122)):
            self.assertEqual((by[second]["needs"], by[second]["worlds"]), (by[boss]["needs"], by[boss]["worlds"]), second)
        with open(os.path.join(self.work.name, "12345", "port", "event_vm.json"), encoding="utf-8") as f:
            pkg = json.load(f)
        code = base64.b64decode(pkg["code"])

        def has(event, *commands):
            at = pkg["events"][event]
            return all(bytes.fromhex(c) in code[at:at + 40] for c in commands)
        self.assertTrue(has(1506, "A400", "A401", "A402"))              # a Tablet: the three picks (bits 256-258) set
        self.assertTrue(all(has(e, "A50" + str(e - 1507)) for e in (1507, 1508, 1509)))      # each pick clears one
        self.assertEqual([c for c, e in pkg["entries"]["1048636"]["cases"]], [
            [[held, 1], [256, 0], [257, 0], [258, 0], [271, 1]] for held in (131, 142, 145, 147)])   # no fourth pick


if __name__ == "__main__":
    unittest.main()
