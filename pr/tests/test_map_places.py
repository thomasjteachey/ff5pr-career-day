"""The places the world maps name from the start (plugin CdMapPlaces.cs): the ids it leaves out are the game's own points for
the places a seed has no way to."""
import csv
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import kitpath  # noqa: E402,F401
from prkit import games  # noqa: E402

CS = open(os.path.join(HERE, "..", "plugin", "CareerDayPlugin", "CdMapPlaces.cs"), encoding="utf-8").read()
MASTER = os.path.join(games.get("ff5").vanilla, "master", "Assets", "GameAssets", "Serial", "Data", "Master")
SHIP, ISLAND, TREE = 26, 39, 38                                # area.csv: Fire-Powered Ship, Deserted Island, Guardian Tree
WORLD1, WORLD2, WORLD3 = range(1, 39), range(39, 63), range(66, 105)      # gps_point_group.csv


class MapPlacesTest(unittest.TestCase):
    @unittest.skipUnless(os.path.exists(os.path.join(MASTER, "gps_point.csv")), "needs the game's extracted data")
    def test_the_ids_are_the_games_points(self):
        left_out = {int(i) for i in re.search(r"Nowhere = new HashSet<int> \{([^}]*)\}", CS).group(1).split(",")}
        with open(os.path.join(MASTER, "gps_point.csv"), encoding="utf-8-sig", newline="") as f:
            place = {int(r["id"]): int(r["area_id"]) or int(r["parent_area_id"]) for r in csv.DictReader(f)}
        at = lambda area, world: [i for i in world if place[i] == area]     # noqa: E731
        karnak, crescent = at(SHIP, WORLD1)
        self.assertEqual(left_out, {crescent, *at(SHIP, WORLD3), *at(ISLAND, WORLD2), *at(TREE, WORLD3)})
        self.assertNotIn(karnak, left_out)


if __name__ == "__main__":
    unittest.main()
