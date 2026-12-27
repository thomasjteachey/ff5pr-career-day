"""An Archipelago slot's seed (tools/cd_room.py): the room's placements in Career Day's places, what each item is given by, and
the options the room decides. The slot is made up (ap_slot.py): no server, no ROM."""
import glob
import json
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, HERE)
import kitpath  # noqa: E402,F401
import ap_slot  # noqa: E402
import cd_basedata  # noqa: E402
import cd_options  # noqa: E402
import cd_room  # noqa: E402
import cd_seed  # noqa: E402
import pr_chests as PC  # noqa: E402
from prkit import data  # noqa: E402

SOURCE = unittest.skipUnless(os.path.isfile(os.path.join(cd_seed.GENERATOR, "tables", "arch_id.csv")),
                             "Career Day's source submodule isn't checked out")
CAN_PORT = os.path.isfile(cd_basedata._data_paths(cd_seed.WEBSITE_BASE)[0]) and data.GameData("ff5").extracted
MINE, BOB = ap_slot.ME, 1
HIDDEN = "hunter2-not-real"


def number(name):
    return next(n for n, (_, _, i) in cd_room.items(cd_seed.GENERATOR).items() if cd_room.plain(i) == name)


# places filled by hand: each kind of this game's own things, and another player's, in an event's place and in a chest
EVENT, CHEST, CHESTS = 0xC0FABA, 0xD13212 + 4 * 20, [0xD13212 + 4 * n for n in range(21, 27)]


def hand():
    own = ("Knight", "BuildUp", "Fire3 Black", "Walse Tower Key", "18000 Gil", "Knife")
    return {EVENT: (900, BOB), CHEST: (901, BOB), 0xC0FAB2: (number("5000 Gil"), MINE), 0xC0FBF0: (number("Knife"), MINE),
            **{a: (number(n), MINE) for a, n in zip(CHESTS, own)}}


def room(**kw):
    return cd_room.Room(ap_slot.slot(**kw), cd_room.items(cd_seed.GENERATOR))


@SOURCE
class Tables(unittest.TestCase):
    def test_the_places_are_the_worlds(self):
        self.assertEqual(len(ap_slot.places()), 366)

    def test_items(self):
        items = cd_room.items(cd_seed.GENERATOR)
        self.assertEqual(len(items), 506)
        self.assertEqual(items[352000100][0], "50")
        self.assertEqual(items[352000912][:2], ("02", "B4"))     # 18000 gil
        for t, i, name in items.values():
            if name.endswith(" Gil"):
                self.assertEqual(int(i, 16) * 10 ** int(t, 16), int(name.split()[0]))

    def test_every_closed_place_is_one_of_the_rooms(self):
        places = ap_slot.places()
        for bit, (name, inside) in cd_room.GONE.items():
            self.assertFalse(set(inside) - set(places), name)


@SOURCE
class Options(unittest.TestCase):
    def test_the_room_decides(self):
        o = room(four=False, lock=1, goal=1, trapped=True).options(dict(cd_options.DEFAULTS, progressive_rewards=True, exp_mult=4))
        self.assertFalse(o["fjf"])
        self.assertTrue(o["fjf_strict"] and o["end_on_exdeath1"] and o["trapped_chests"])
        self.assertEqual((o["world_lock"], o["progressive_rewards"], o["exp_mult"]), (2, False, 4))
        four = room(four=True, lock=2).options(dict(cd_options.DEFAULTS))
        self.assertEqual([four[f"job_{n}"] for n in range(1, 5)], ["Knight", "Bard", "Samurai", "RedMage"])
        self.assertEqual((four["fjf"], four["fjf_num_jobs"], four["world_lock"], four["end_on_exdeath1"]), (True, 4, 0, False))

    def test_refusals(self):
        slot = ap_slot.slot()
        table = cd_room.items(cd_seed.GENERATOR)
        for change, says in (({"game": "Celeste 64"}, "plays"), ({"placements": []}, "no places"),
                             ({"slotData": {**slot["slotData"], "world_lock": 7}}, "newer"),
                             ({"slotData": {**slot["slotData"], "starting crystals": ["Pilot Crystal"]}}, "jobs")):
            with self.assertRaises(SystemExit) as e:
                cd_room.Room({**slot, **change}, table).options(dict(cd_options.DEFAULTS))
            self.assertIn(says, str(e.exception))

    def test_names_a_line_can_show(self):
        self.assertEqual(cd_room.clean("<IC_ROD>Zoë\n's  thing"), "IC_ROD Zoë 's thing")
        self.assertEqual(len(cd_room.clean("x" * 200)), 40)
        self.assertEqual(cd_room.spelled("Zoë<3", set("Zoe3 ")), "Zoe 3")


@SOURCE
class Generated(unittest.TestCase):
    def test_placements(self):
        r = room(put=hand(), trapped=True)
        r.options(dict(cd_options.DEFAULTS))
        patch, _, info = cd_seed.generate("ap-test", r.options(dict(cd_options.DEFAULTS)), room=r)
        wrote = {}
        lines = [x.strip() for x in patch.split("\n")]
        for at, value in zip(lines, lines[1:]):
            if at.startswith("org $") and value.startswith("db $"):
                wrote[int(at[5:11], 16)] = value[3:].replace("$", "").replace(" ", "").split(",")
        table = r.table
        own = cd_room.native(r)
        self.assertGreater(len(own), 150)
        boxes = 0
        for a in r.at:
            if a in cd_room.RIFT:
                self.assertNotIn(a, wrote)
                continue
            t, i = wrote[a][:2]
            want = own[a][:2] if a in own else ("00", "00")
            if t.startswith("A"):              # a monster box: an item, or nothing of ours
                boxes += 1
                self.assertIn(want[0], ("40", "00"))
                self.assertEqual(i.upper(), want[1].upper())
            else:
                self.assertEqual((t.upper(), i.upper()), (want[0].upper(), want[1].upper()), hex(a))
        self.assertGreater(boxes, 10)
        self.assertEqual(wrote[cd_room.KNIFE], wrote[cd_room.BLADE])
        self.assertEqual(wrote[cd_room.PLAIN_CHEST][:2], ["02", "03"])
        self.assertEqual(table[352000100][:2], ("50", "00"))

    def test_the_same_room_makes_the_same_seed(self):
        a, b = (cd_seed.generate("ap-test", room(four=True).options(dict(cd_options.DEFAULTS)), room=room(four=True))[2]["sha256"]
                for _ in range(2))
        self.assertEqual(a, b)


@unittest.skipUnless(CAN_PORT, "needs the base data and the game's extracted files (the maintainer's machine)")
@SOURCE
class Ported(unittest.TestCase):
    """The plugin's own command line, and the port made again from the seed's folder (a newer Career Day)."""

    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.TemporaryDirectory()
        cls.doc = {**ap_slot.slot(put=hand(), trapped=True), "password": HIDDEN}     # (the plugin writes none; were it to)
        path = os.path.join(cls.work.name, "room.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cls.doc, f)
        cls.out, first = os.path.join(cls.work.name, "seed"), os.path.join(cls.work.name, "first")
        made = ["--seed", "ap-test", "--ap", path, "--flags", ""]
        cd_seed.main([*made, "--out", first])
        cls.port, cls.again = os.path.join(cls.out, "port"), os.path.join(first, "port-again")

        def run(args):         # each on its own, side by side
            p = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "..", "tools", "cd_seed.py"), *args],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            assert p.returncode == 0, p.stdout + p.stderr
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(run, ([*made, "--out", cls.out, "--port-sub", "port"],
                                ["--existing-patch", os.path.join(first, "cd_seed.asm"), "--port", cls.again])))
        with open(os.path.join(cls.port, cd_room.FILE), encoding="utf-8") as f:
            cls.room = json.load(f)
        with open(os.path.join(cls.port, "track.json"), encoding="utf-8") as f:
            cls.track = json.load(f)

    @classmethod
    def tearDownClass(cls):
        cls.work.cleanup()

    def at(self, a):
        return self.room["locations"][str(cd_room.LOCATIONS + a)]

    def test_every_place_can_be_told(self):
        known = {c["address"] & 0xFFFFFF for c in self.track["checks"] + self.track["chests"]}
        for loc in self.room["locations"].values():
            self.assertTrue("bit" in loc or loc["address"] in known, loc)

    def test_every_item_can_be_given(self):
        self.assertEqual([i["name"] for i in self.room["items"].values() if not i.get("ops")], [])
        by = {i["name"]: i for i in self.room["items"].values()}
        self.assertEqual(by["18000 Gil"]["ops"], [{"op": "GetItem", "i": [1, 18000, 0, 0, 0, 0, 0, 0], "s": []}])
        self.assertTrue(by["Knight"]["ops"][0]["s"])
        self.assertTrue(by["Kick"]["ops"][0]["s"][0].startswith("KIT:learn "))
        self.assertTrue(by["Walse Tower Key"]["bits"])

    def test_ifrit_stays(self):
        import ff5_events as EV
        fire = next(i for i in self.room["items"].values() if i["name"] == "Ifrit's Fire")
        self.assertFalse(set(EV.ram_bits(*cd_room.IFRIT)) & {b for b, _ in fire["bits"]})
        self.assertTrue(fire["bits"])

    def test_whose_item_it_was(self):
        checks = {c["address"] & 0xFFFFFF: c for c in self.track["checks"]}
        self.assertEqual((checks[EVENT]["kind"], checks[EVENT]["reward_text"]), ("other", "Bob's Hookshot"))
        self.assertEqual(self.at(CHEST)["line"], "Bob's Bombos")
        self.assertNotIn("own", self.at(CHEST))
        self.assertTrue(self.at(0xC0FBF0)["own"] and self.at(0xC0FBF0)["by_plugin"] and self.at(0xC0FBF0)["bit"] == 0x179)
        self.assertNotIn("by_plugin", self.at(CHESTS[0]))

    def test_a_chest_with_nothing_of_its_own_stays_open(self):
        """Another player's item, an ability, a job: the chest's script gives it. The game fails on a chest without a
        content, and on its line for one, before it sets the chest's flag: it holds 0 gil and opens without the line."""
        found = 0
        for path in glob.glob(os.path.join(self.port, "**", "sc_prkit_chest_*.json"), recursive=True):
            with open(path, encoding="utf-8") as f:
                ops = json.load(f)["Mnemonics"]
            with open(os.path.join(os.path.dirname(path), "entity_default.json"), encoding="utf-8") as f:
                chest = PC.entity_props(json.load(f), int(path[:-len(".json")].rsplit("_", 1)[1]), PC.is_chest)
            at = next(i for i, m in enumerate(ops) if m["mnemonic"] == "TreasureBox")
            own_line = ops[at + 1]["mnemonic"] == "Tag"
            found += own_line
            self.assertEqual(ops[at]["operands"]["iValues"][2], 1 if own_line else 0, path)
            self.assertEqual((chest["content_id"], chest["content_num"]) == (1, 0), own_line, path)
            self.assertNotEqual(chest["content_id"], 0, path)
        self.assertGreater(found, 0)

    def test_the_port_made_again_is_the_same(self):
        import snes_basedata as BD
        a, b = BD.manifest(self.port), BD.manifest(self.again)
        self.assertEqual({k for k in set(a) | set(b) if a.get(k) != b.get(k)}, set())

    def test_nothing_secret_is_kept(self):
        with ThreadPoolExecutor(8) as pool:
            def has(path):
                with open(path, "rb") as f:
                    return HIDDEN.encode() in f.read()
            files = [os.path.join(d, f) for d, _, fs in os.walk(self.out) for f in fs]
            self.assertFalse([p for p, found in zip(files, pool.map(has, files)) if found])


if __name__ == "__main__":
    unittest.main()
