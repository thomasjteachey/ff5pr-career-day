"""Career Day for FINAL FANTASY V Pixel Remaster: its parts are where pr/modkit.json says and its Magicite folder loads."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import kitpath  # noqa: E402,F401
import cd_flags_export  # noqa: E402
import cd_seed  # noqa: E402
from prkit import data, magicite, mods  # noqa: E402


class CdPortVersion(unittest.TestCase):
    def test_warpshard_mirrors_only_its_own_timer_clear(self):
        import base64
        import cd_basedata
        warp = bytes.fromhex("E1 FE 01 03 13 00")
        flags = bytes.fromhex("CB 38 05 CB 39 05 CB 3A 05 CB 3B 05 CB 3C 05 CB 3D 05 CB 3E 05 CB 3F 05")
        event = warp + flags + b"\xff"
        start = len(event)
        addr = str(start + len(warp))
        pkg = {"events": [0] * 138 + [start, 2 * start], "pr_ops": {addr: {"ops": [{"mnemonic": "Wait"}]}}}
        for data in (event + event, event + event[:-2] + b"\x04\xff"):
            pkg["code"] = base64.b64encode(data).decode("ascii")
            if data.endswith(event):
                self.assertTrue(cd_basedata.warp_timer(pkg))
                self.assertTrue(cd_basedata.warp_timer(pkg))
                self.assertEqual(list(pkg["pr_ops"]), [addr])
                ops = pkg["pr_ops"][addr]["ops"]
                self.assertEqual([op["mnemonic"] for op in ops], ["Wait", "FinishTimer", "SysCall"])
                self.assertEqual(ops[-1]["operands"]["sValues"][0], "KIT:timer_reset 0")
            else:
                self.assertFalse(cd_basedata.warp_timer(pkg))
            self.assertEqual(base64.b64decode(pkg["code"]), data)

    def test_plugin_matches_porter(self):
        import re
        import cd_basedata
        here = Path(__file__).resolve().parent.parent
        cs = (here / "plugin" / "CareerDayPlugin" / "CdSeeds.cs").read_text(encoding="utf-8")
        found = re.search(r'const string CurrentVersion = "([^"]+)"', cs)
        self.assertIsNotNone(found)
        self.assertEqual(found.group(1), cd_basedata.PORT_VERSION)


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


class CdDefaults(unittest.TestCase):
    def test_website_preset_matches_the_generator(self):
        options = cd_seed.options_from_flags(cd_flags_export.export()["presets"]["Website defaults"])
        self.assertEqual(options, cd_seed.DEFAULTS)
        for option in ("free_shops", "default_abilities", "learning_abilities", "music_randomization",
                       "progressive_rewards", "grantkeyitems", "spoiler_log"):
            self.assertFalse(options[option], option)
        self.assertTrue(cd_seed.options_from(["free_shops=true"])["free_shops"])

    def test_saves_without_base_metadata_use_the_legacy_base(self):
        with tempfile.TemporaryDirectory() as folder:
            patch = Path(folder) / "cd_seed.asm"
            (patch.parent / "cd_seed.json").write_text("{}", encoding="utf-8")
            self.assertEqual(cd_seed.saved_base(patch), cd_seed.LEGACY_BASE)


class CdBasePatches(unittest.TestCase):
    """Base data built without the kit's patch catalog records no known patches: seeds lost Career Day's own maps
    (0.1.13's website base started New Game on PR map 1 and had no warp area)."""

    def test_missing_catalog_is_refused(self):
        import cd_basedata
        key = cd_basedata.KNOWN_PATCHES + "<mod>, <vanilla>)"
        self.assertEqual(cd_basedata.missing_patches({key: "[]"}, cd_seed.WEBSITE_BASE),
                         list(cd_basedata.PATCHES[cd_seed.WEBSITE_BASE]))
        self.assertEqual(cd_basedata.missing_patches({}, cd_seed.LEGACY_BASE),
                         list(cd_basedata.PATCHES[cd_seed.LEGACY_BASE]))
        found = repr([{"id": p, "data": {}} for p in cd_basedata.PATCHES[cd_seed.WEBSITE_BASE]])
        self.assertEqual(cd_basedata.missing_patches({key: found}, cd_seed.WEBSITE_BASE), [])
        self.assertEqual(cd_basedata.missing_patches({key: found}, cd_seed.LEGACY_BASE),
                         ["careerday/progressive-rewards"])

    def test_catalog_has_the_patches(self):
        """Career Day's own catalogue (data/snes_patches_careerday.json) defines every patch a base must show, and
        reads with the kit's."""
        import cd_basedata
        import patch_catalog as PCat
        PCat.add_catalog(cd_basedata.CATALOG)
        cat = PCat.read_catalog()
        self.assertEqual([e for p in cat["patches"] for e in PCat.check_entry(p)], [])
        ids = {p["id"] for p in cat["patches"] if p["catalog"] == os.path.abspath(cd_basedata.CATALOG)}
        for profile, need in cd_basedata.PATCHES.items():
            self.assertLessEqual(set(need), ids, profile)

    def test_sparse_bases_need_the_battle_records(self):
        import cd_basedata
        import ff5_battle as battle
        start, _, size = battle.COMMAND_RECORDS
        skills, count, width = battle.SKILLS
        fight = start + battle.FIGHT * size
        regions = [(fight, bytes(size)), (skills, bytes(count * width))]
        self.assertEqual(cd_basedata.missing_battle_data(regions), [])
        self.assertEqual(cd_basedata.missing_battle_data([(fight, bytes(size - 1))]), ["Fight", "passive skills"])

    def test_shipped_base_data_has_the_patches(self):
        import cd_basedata
        for profile in cd_basedata.DATA:
            path, _ = cd_basedata._data_paths(profile)
            if not os.path.isfile(path):
                continue            # ROM-derived, git-ignored: only on the maintainer's machine
            cd_basedata.verify(profile)         # and that it holds none of RPGe's wording

    def test_escapes_are_the_ones_the_bases_count(self):
        """cd_basedata.ESCAPES repeats code the shipped data leaves out: what each base ROM's battle code counts."""
        import cd_basedata
        import ff5snes as F5
        for profile, escapes in cd_basedata.ESCAPES.items():
            path = cd_basedata._rom_path(profile)
            if os.path.isfile(path):            # (the maintainer's machine)
                self.assertEqual(F5.escapes_counted(Path(path).read_bytes()), escapes, profile)


class CdRiftTablets(unittest.TestCase):
    """Event command EF (RiftTabletConditional): as many tablets as the map asks for set flags 360 and 361, fewer 361
    alone. The mod loads a need for four maps only; on any other the map's own low byte is the need."""

    TABLETS = (461, 460, 458, 459)          # $0A4D bits 5, 4, 2, 3

    def test_the_need_by_map(self):
        import cd_basedata
        with open(cd_basedata.CATALOG, encoding="utf-8") as f:
            rows = next(p["pr"]["data"]["bit_commands"]["EF"] for p in json.load(f)["patches"]
                        if "bit_commands" in p["pr"].get("data", {}))

        def run(snes_map, tablets):
            held = set(self.TABLETS[:tablets])
            for row in rows:
                if all(snes_map in c[2] if c[0] == "snes_map" else (c[0] in held) == bool(c[1]) for c in row["if"]):
                    return dict(map(tuple, row["set"]))
        need = {0xDC: 1, 0xDF: 2, 0xEC: 3, 0xF0: 4, 0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 0x64: 0x64}
        for m, n in need.items():
            for snes_map in (m, m + 256):
                for tablets in range(5):
                    self.assertEqual(run(snes_map, tablets), {360: int(tablets >= n), 361: 1}, (snes_map, tablets))


class CdHooks(unittest.TestCase):
    """The list of the code hooks Career Day installs: each is ported, with what proves it, or says why not."""

    def test_every_row_says_how_or_why(self):
        with open(Path(__file__).resolve().parent.parent / "data/port_check/mod_hooks/careerday.json", encoding="utf-8") as f:
            hooks = json.load(f)["hooks"]
        for at, row in hooks.items():
            self.assertIn(row["status"], ("ported", "partly", "not ported"), at)
            self.assertTrue(row["what"], at)
            self.assertTrue(row.get("by") if row["status"] == "ported" else row.get("reason"), at)
        # the event commands and field hooks: all in the port
        for at in ("C0A5C2", "C0A5C4", "C0A5C6", "C0A5CC", "C0046C", "C00654", "C0061E", "C02F9C", "C0BBC1", "C0BBFD"):
            self.assertEqual(hooks[at]["status"], "ported", at)

    def test_route_legs_name_no_code_address(self):
        """A leg names an event by number: a base's code moves (the Trench leg's address was one build's)."""
        with open(Path(__file__).resolve().parent.parent / "data/route_tests/careerday.json", encoding="utf-8") as f:
            legs = json.load(f)["legs"]
        ids = [leg["id"] for leg in legs]
        self.assertEqual(len(ids), len(set(ids)))
        for leg in legs:
            self.assertIn(leg.get("from", ids[0]), ids)
            for step in leg["do"] if isinstance(leg["do"], list) else [leg["do"]]:
                if step.startswith("snesev run "):
                    self.assertTrue(step.startswith("snesev run event:"), step)


class CdDialogue(unittest.TestCase):
    """The lines the port tells itself (data/cd_dialogue.json) and what a base keeps of RPGe's text: nothing."""

    def test_our_lines_are_ours(self):
        import cd_basedata
        import ff5_line_map as LM
        import snes_wording as W
        index, keys = W.load(W.path("ff5")), LM.load(min_score=0, max_keys=99)
        for profile in cd_basedata.DATA:
            for i, t in cd_basedata.line_texts(profile).items():
                self.assertIn(int(i), keys)
                if isinstance(t, int):
                    self.assertIn(t, keys, f"line {i} says line {t}, which has no PR text")
                else:
                    self.assertLess(W.share(t, index), W.COPIED, f"{profile} line {i}: {t}")

    def test_lines_pointed_at_another(self):
        """The website base points five lines' text elsewhere: at words of its own, or at another line's, where a seed
        writes a hint that people in two worlds tell. Every such line is known without vanilla's text, and none is
        settled by hand: that would hide the hint (line 2006 until 2026-12-28)."""
        import cd_basedata
        import ff5_basedata
        import ff5_line_map as LM
        import snes_basedata as BD
        import snes_line_map as SL
        import snes_rip as R
        want = {cd_seed.WEBSITE_BASE: {1241: 1242, 1868: 262, 2006: 2005, 2034: 1242}, cd_seed.LEGACY_BASE: {}}
        for profile in cd_basedata.DATA:
            path, assets = cd_basedata._data_paths(profile)
            if not os.path.isfile(path):
                continue            # ROM-derived, git-ignored: only on the maintainer's machine
            images = BD.load(path)[0]
            R.set_assets("ff5", assets)
            ff5_basedata.reset()
            try:
                van, mod, texts = LM.starts(images["vanilla"]), LM.starts(images["mod"]), LM.texts(images["mod"])
            finally:
                R.set_assets("ff5", None)
                ff5_basedata.reset()
            pointed = SL.pointed(mod, van)
            self.assertEqual(pointed, want[profile])
            self.assertEqual([i for i in mod if mod[i] != van[i] and not texts[i] and i not in pointed], [], profile)
            self.assertFalse(set(pointed) & {int(i) for i in cd_basedata.line_texts(profile)}, profile)

    def test_a_base_drops_a_renamed_line(self):
        """RPGe's sentence with a name changed isn't Career Day's line; a line it wrote is."""
        import cd_basedata
        import ff5_basedata
        from unittest import mock
        same = cd_basedata.not_ours(cd_seed.WEBSITE_BASE)
        with mock.patch.object(ff5_basedata, "shown", lambda key, raw: raw.decode()):
            self.assertTrue(same("dlg_en:412", b"No one goes near the Worus Tower!", b"No one goes near the Walse Tower!"))
            self.assertTrue(same("dlg_en:748", b"Stay but one minute!", b"Welcome!"))        # told in our words
            self.assertFalse(same("dlg_en:1195", b"The door is locked tight.", b"Steamship Key required."))
            self.assertFalse(same("item_name_en:3", b"Dagger", b"Daggers"))


if __name__ == "__main__":
    unittest.main()
