"""Career Day's options: the screen has every option of the website's form or a reason why not, each one makes a seed, and
each reaches the port."""
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import kitpath  # noqa: E402,F401
import cd_base_options  # noqa: E402
import cd_flags_export  # noqa: E402
import cd_options as O  # noqa: E402
import cd_seed  # noqa: E402

PR = os.path.dirname(HERE)
FORM = os.path.join(PR, "..", "mods", "career-day", "source", "bigbridge-web", "careerday", "index.html")
# the form's fields that are no option of a seed: the uploaded ROM, the seed and the setting strings
FORM_ONLY = {"fileupload", "seed"}
# where the form's name differs from the server's
FORM_NAMES = {"jobpalette": "jobpalettes"}
SOURCE = unittest.skipUnless(os.path.isfile(FORM), "Career Day's source submodule isn't checked out")


def asked(key, value):
    """the defaults with one option changed, and what it needs"""
    o = {**O.DEFAULTS, key: value}
    for needs in O.EXTRA[key].get("requires", [])[:1]:
        for k, v in needs.items():
            o[k] = O.value(k, v)
    return o


def other_values(key):
    default, extra = O.DEFAULTS[key], O.EXTRA[key]
    if O.is_switch(key):
        return [not default]
    if "choices" in extra:
        return [v for v in (O.value(key, c) for c in extra["choices"]) if v != default]
    if "name" in extra:
        return ["Zed4"]
    return [extra["min"], extra["max"]]


class Options(unittest.TestCase):
    @SOURCE
    def test_every_option_of_the_website_is_answered(self):
        with open(FORM, encoding="utf-8", errors="replace") as f:
            tags = re.findall(r"<(?:input|select)\b[^>]*>", f.read())
        found = {(re.search(r'\bname="([^"]+)"', t) if 'type="radio"' in t else re.search(r'\bid="([^"]+)"', t)
                  or re.search(r'\bname="([^"]+)"', t)) for t in tags}
        names = {m.group(1) for m in found if m}
        names = {FORM_NAMES.get(n, n) for n in names if n not in FORM_ONLY and not n.startswith("settingstring")}
        self.assertGreater(len(names), 40)
        self.assertEqual(names - set(O.EXTRA) - set(O.NOT_OFFERED), set())
        # and nothing asked that is neither the website's nor the port's own
        self.assertEqual(set(O.EXTRA) - names - set(O.PORT_OPTIONS), set())
        self.assertFalse(set(O.EXTRA) & set(O.NOT_OFFERED))

    def test_the_screens_file_is_current(self):
        with open(cd_flags_export.OUT, encoding="utf-8") as f:
            self.assertEqual(json.load(f), cd_flags_export.export())

    def test_flag_strings(self):
        self.assertEqual(O.options_from_flags(O.flags_string(O.DEFAULTS)), O.DEFAULTS)
        for key in O.EXTRA:
            for v in other_values(key):
                o = {**O.DEFAULTS, key: v}
                self.assertEqual(O.options_from_flags(O.flags_string(o)), o, key)
        # a string made before the newer options keeps their defaults, and a retired one is passed over
        old = O.options_from_flags("tiering_config exp_mult:2 jobpalettes music_randomization")
        self.assertEqual((old["exp_mult"], old["abbreviated"], old["jobpalettes"], old["atb"]), (2, True, False, "snes"))
        # but Battle rules: a string that doesn't name them was made before they were asked, for the remaster's battles
        self.assertEqual((old["combat_rules"], O.DEFAULTS["combat_rules"]), ("pr", "snes"))
        for bad in ("nosuch", "exp_mult", "free_shops:yes", "exp_mult:9x", "tiering_percentage:101", "lenna_name:TooLongName"):
            with self.assertRaises(ValueError, msg=bad):
                O.options_from_flags(bad)

    def test_what_the_port_is_told(self):
        same = O.port_settings(O.DEFAULTS)
        self.assertEqual((same["combat"], same["atb"]), ("snes", "snes"))
        self.assertNotIn("encounters", same["settings"])
        self.assertNotIn("battle_speed", same["settings"])
        o = {**O.DEFAULTS, "exp_mult": 4, "everysteprandomencounter": True, "battle_speed": 1, "atb": "pr", "combat_rules": "pr"}
        told = O.port_settings(o)
        self.assertEqual((told["combat"], told["atb"]), ("pr", "pr"))
        self.assertEqual(told["settings"], {
            "rewards": {"experience": {"times": 4, "max": 65535}, "ability_points": {"times": 4, "max": 255}},
            "encounters": "every_step", "battle_speed": 4})
        # the menu lock comes with four different jobs, as in Career Day's own base (4_job_lock.asm)
        four = {**O.DEFAULTS, "fjf": True}
        self.assertEqual([O.port_settings({**four, **more})["settings"].get("jobs") for more in ({}, {"fjf_num_jobs": 3}, {"fjf": False})],
                         ["one_each", None, None])
        # a seed saved before the options were: their defaults, but the battle rules it was made for
        self.assertEqual(O.port_settings({}), {**same, "combat": "pr"})
        self.assertEqual(O.port_settings({"combat_rules": "snes"}), same)
        self.assertEqual(O.patches(O.DEFAULTS), [])
        self.assertEqual(O.patches({**O.DEFAULTS, "fjf": True, "progressive_rewards": True}),
                         ["careerday/progressive-rewards", "careerday/four-job-mode"])


@SOURCE
class Seeds(unittest.TestCase):
    def overlay(self, **changed):
        return cd_base_options.overlay(O.defines({**O.DEFAULTS, **changed}), O.defines(O.DEFAULTS), cd_seed.GENERATOR)

    def test_the_overlay_is_what_the_options_change(self):
        self.assertEqual(self.overlay(), "")
        for key, v in (("world_lock", 0), ("world_lock", 2), ("free_tablets", 4), ("grantkeyitems", True), ("abbreviated", False),
                       ("starting_cara", True), ("kuzar_credits_warp", True), ("everysteprandomencounter", True),
                       ("remove_flashes", False), ("end_on_exdeath1", True)):
            self.assertIn("org $", self.overlay(**{key: v}), key)

    def test_every_option_makes_a_seed(self):
        # the options the website's own generator reads, each alone; one seed number, so only the option differs
        base, _, _ = cd_seed.generate("99", dict(O.DEFAULTS))
        self.assertIn("org $", base)
        for key in O.EXTRA:
            values = other_values(key)
            if key.startswith("job_"):
                values = values[:1]
            for v in values:
                with self.subTest(option=key, value=v):
                    o = asked(key, v)
                    patch, _, info = cd_seed.generate("99", o)
                    self.assertEqual(info["options"], o)
                    self.assertIn("org $", patch)


if __name__ == "__main__":
    unittest.main()
