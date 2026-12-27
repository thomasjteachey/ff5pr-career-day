"""Career Day's Track menu: what it calls each check, and that no name, count or question mark tells a reward before it is
taken (data/cd_checks.json, the kit's write_track and PrKit/Events/PortChecks.cs)."""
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
from prkit import data  # noqa: E402

PR = os.path.dirname(HERE)
TABLES = os.path.join(PR, "..", "mods", "career-day", "source", "bigbridge-web", "careerdayapi", "tables", "json")
# slots the generator's own reward list (career_day.json) leaves out: the Phantom Village's (reward_events/
# miragevillage_miragevest.asm, slot 0x28) and the tablets a seed can start with
UNLISTED = {0x28, *range(144, 148)}
CAN_PORT = os.path.isfile(cd_basedata._data_paths(cd_seed.WEBSITE_BASE)[0]) and data.GameData("ff5").extracted


class Names(unittest.TestCase):
    def setUp(self):
        self.names, self.copies = cd_basedata.checks()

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
            cls.tracks = list(pool.map(port, (12345, 777)))

    @staticmethod
    def run_seed(n, out):
        import subprocess
        subprocess.run([sys.executable, os.path.join(PR, "tools", "cd_seed.py"), "--seed", str(n), "--out", out,
                        "--port-sub", "port"], check=True, capture_output=True, cwd=PR)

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


if __name__ == "__main__":
    unittest.main()
