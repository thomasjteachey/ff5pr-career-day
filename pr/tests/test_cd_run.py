"""The run tools' list (plugin/CareerDayPlugin/cd_run.json: the bosses that count, practice mode's places) against Career
Day's own tables and the game's, and the events CdRun.cs knows the ways a seed ends by."""
import csv
import json
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "tools"))
import kitpath  # noqa: E402,F401
import cd_flags_export  # noqa: E402
import cd_seed  # noqa: E402
import ff5_idmap  # noqa: E402
from prkit import data  # noqa: E402

PLUGIN = HERE / "plugin" / "CareerDayPlugin"
RUN = json.loads((PLUGIN / "cd_run.json").read_text(encoding="utf-8"))
CS = (PLUGIN / "CdRun.cs").read_text(encoding="utf-8")
SOURCE = HERE.parent / "mods" / "career-day" / "source"
TABLES = SOURCE / "bigbridge-web" / "careerdayapi" / "tables"
ASM = SOURCE / "projects" / "career_day" / "asm"
GAME = data.GameData("ff5")


def number(name):
    return int(re.search(rf"\b{name} = (0x[0-9A-Fa-f]+|\d+)", CS).group(1), 0)


def table(name):
    with open(Path(GAME.master_dir) / f"{name}.csv", encoding="utf-8-sig", newline="") as f:
        return {int(r["id"]): r for r in csv.DictReader(f)}


class CdRunList(unittest.TestCase):
    def test_each_boss_once(self):
        parties = [b["party"] for b in RUN["bosses"]]
        self.assertEqual(len(parties), len(set(parties)))
        names = [(b["name"], b.get("n", 0)) for b in RUN["bosses"]]
        self.assertEqual(len(names), len(set(names)))

    def test_portal_boss_uses_the_seeds_monster_name(self):
        portal = next(b for b in RUN["bosses"] if b["party"] == number("PortalParty"))
        self.assertEqual(portal["monster"], 381)
        self.assertNotIn("key", portal)

    def test_the_last_fight_is_no_boss(self):
        parties = {b["party"] for b in RUN["bosses"]}
        last = {int(x) for x in re.search(r"lastParties = new HashSet<int> \{ ([\d, ]+) \}", CS).group(1).split(",")}
        self.assertFalse(parties & last)
        self.assertLessEqual({number("ExdeathParty"), number("PortalParty")}, parties)

    def test_places(self):
        self.assertEqual([w["world"] for w in RUN["practice"]], ["World 1", "World 2", "World 3"])
        places = [p for w in RUN["practice"] for p in w["places"]]
        for field in ("map", "name"):
            values = [p[field] for p in places]
            self.assertEqual(len(values), len(set(values)), field)

    @unittest.skipUnless(TABLES.is_dir(), "Career Day's source isn't here")
    def test_every_boss_the_seed_can_move(self):
        with open(TABLES / "formation_id.csv", encoding="utf-8-sig", newline="") as f:
            moved = [int(r["idx"]) - 1 for r in csv.DictReader(f) if r["randomized_boss"] == "y"]
        self.assertEqual(len(moved), 49)
        parties = {b["party"] for b in RUN["bosses"]}
        missing = [f for f in moved if ff5_idmap.IdMap.PARTY_OF.get(f, f + 1) not in parties]
        self.assertEqual(missing, [])

    @unittest.skipUnless(ASM.is_dir(), "Career Day's source isn't here")
    def test_every_way_a_seed_ends(self):
        """each patch that runs the ending event, and the event CdRun.cs knows it by (event n's address: $C83320 + 3n)"""
        ending = "db $CD, $%02X, $%02X" % (number("Ending") & 0xFF, number("Ending") >> 8)
        files = {p.name for p in ASM.rglob("*.asm") if ending in p.read_text(encoding="utf-8", errors="replace")}
        self.assertEqual(files, {"exdeath_overwrite.asm", "boss_portal.asm", "kuzar_credits_warp.asm", "exdeathcastle2_boss_w3.asm"})
        text = {n: next(ASM.rglob(n)).read_text(encoding="utf-8", errors="replace") for n in files}
        for name in ("LastFight", "LastFightShort"):
            self.assertIn("$FF, $%02X, $%02X" % (number(name) & 0xFF, number(name) >> 8), text["exdeath_overwrite.asm"], name)
        for name, file in (("PortalWon", "boss_portal.asm"), ("CreditsInKuzar", "kuzar_credits_warp.asm")):
            self.assertIn("org $%06X" % (0xC83320 + 3 * number(name)), text[file], name)

    @unittest.skipUnless(GAME.extracted, "the game's tables aren't here")
    def test_the_game_has_them(self):
        text = (Path(GAME.message_dir) / "system_en.txt").read_text(encoding="utf-8-sig")
        words = dict(line.split("\t", 1) for line in text.splitlines() if "\t" in line)
        parties, maps, areas = table("monster_party"), table("map"), table("area")
        for b in RUN["bosses"]:
            self.assertIn(b["party"], parties, b["name"])
            if "monster" in b:
                self.assertIn(b["monster"], [int(parties[b["party"]][f"monster{i}"]) for i in range(1, 10)])
            for key in b.get("key", "").split(","):
                if key:
                    self.assertIn(key, words, b["name"])
        for w in RUN["practice"]:
            for p in w["places"]:
                self.assertEqual(areas[int(maps[p["map"]]["area_id"])]["area_name"], p["key"], p["name"])
                self.assertIn(p["key"], words, p["name"])


class CdRaceSeeds(unittest.TestCase):
    def test_the_seed_of_the_day_is_a_race_seed(self):
        """the website's defaults and spoiler_log: the options CdRun.RaceFlags makes"""
        preset = cd_flags_export.export()["presets"]["Website defaults"]
        options = cd_seed.options_from_flags(preset + " spoiler_log")
        self.assertEqual({k for k in options if options[k] != cd_seed.DEFAULTS[k]}, {"spoiler_log"})


if __name__ == "__main__":
    unittest.main()
