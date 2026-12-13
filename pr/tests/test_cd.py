"""Career Day for FINAL FANTASY V Pixel Remaster: its parts are where pr/modkit.json says and its Magicite folder loads."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from prkit import data, magicite, mods  # noqa: E402


class CdMod(unittest.TestCase):
    def setUp(self):
        self.mod = mods.get("cd")

    def test_magicite_folder_loads(self):
        if not self.mod.magicite:
            self.skipTest("no Magicite data")
        folder = self.mod.path(self.mod.magicite)
        if not os.path.isdir(folder):
            self.skipTest("not built yet: .venv/Scripts/python tools/data_cd.py")
        game = data.GameData(self.mod.game_id)
        problems, _ = magicite.validate(folder, game if game.extracted else None)
        self.assertEqual(problems, [])

    def test_plugin_project(self):
        if self.mod.plugin_project:
            self.assertTrue(os.path.isdir(self.mod.path(self.mod.plugin_project)))


if __name__ == "__main__":
    unittest.main()
