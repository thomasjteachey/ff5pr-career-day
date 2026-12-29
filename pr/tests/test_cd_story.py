"""Finale and checkpoint coverage for the website story run."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import cd_story as cd  # noqa: E402


class StoryTest(unittest.TestCase):
    def test_loss_is_prepared_in_battle_before_the_game_over_load(self):
        route = cd.story.Route.read(cd.ROUTE)
        doc = cd.story.batch("test", route, [], ["load SLOT"], [], "shots", {}, first="water")
        steps = doc["runs"][0]["requests"][1]["steps"]
        i = steps.index("snesev play fall e4 secs=240")
        self.assertEqual(steps[i + 1], "until battle phase Play 90 every 0.5")
        self.assertEqual(steps[i + 2:i + 6], [f"unithp p{n} 1 0" for n in range(4)])
        self.assertIn("check fights menu every", steps[i + 6])
        self.assertIn("check fights menu load", steps[i + 8])

    def test_title_loads_the_last_field_save_but_never_saves_over_it(self):
        route = cd.story.Route.read(cd.ROUTE)
        doc = cd.story.batch("test", route, [], ["load SLOT"], [], "shots", {}, first="void")
        self.assertEqual(cd.prepare(doc), ["void", "title"])
        _, rift, title = doc["runs"][0]["requests"]
        self.assertEqual(rift["steps"][-1], "save " + str(route.slot(route.leg("void"))))
        self.assertFalse(any(s.startswith("save ") for s in title["steps"]))
        win = next(i for i, step in enumerate(title["steps"]) if "end judgment Win" in step)
        self.assertEqual(title["steps"][win + 1:win + 3], ["fights on", "turbo 10"])
        self.assertNotIn("fights on auto", title["steps"][win + 1:])
        prompt = title["steps"].index("until script sc_e_0162_54 60 every 1")
        self.assertEqual([s for s in title["steps"][prompt + 1:] if s.startswith(("press ", "turbo "))],
                         ["turbo off", "press right 6", "press action", "press left 6", "press action"])
        restart = cd.story.batch("test", route, [], ["load SLOT"], [], "shots", {}, first="title")
        self.assertEqual(restart["runs"][0]["requests"][0]["steps"][0],
                         "load " + str(route.slot(route.leg("void"))))

    def test_target_the_barriers_only_in_their_own_battle(self):
        route = cd.story.Route.read(cd.ROUTE)
        doc = cd.story.batch("test", route, [], ["load SLOT"], [], "shots", {}, first="end")
        cd.prepare(doc, route.settings["barriers"])
        steps = doc["runs"][0]["requests"][1]["steps"]
        self.assertEqual(steps.count("autobattle off"), 1)
        i = steps.index("autobattle off")
        self.assertIn(" c22,30 ", steps[i - 3])
        self.assertIn("monster 477", steps[i + 1])
        self.assertEqual(steps[i + 2], "fights on auto")

    def test_a_win_and_a_return_to_title_are_both_required(self):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "test.log"
            transcript = log.with_suffix(".harness.txt")
            log.write_text("", encoding="utf8")
            self.assertIn("victory", cd.ending(log))
            log.write_text('[fight] {"case":"last","party":504,"over":true,"end":"Win"}\n', encoding="utf8")
            self.assertIn("missing", cd.ending(log))
            line = "[10:00:00]   ~ matched: title window \\(\n"
            transcript.write_text(line + "[10:01:00] --- title\n", encoding="utf8")
            self.assertIn("no return", cd.ending(log))
            transcript.write_text("[10:01:00] --- title\n" + line + "[11:00:00] --- title: steps ok\n", encoding="utf8")
            self.assertIsNone(cd.ending(log))
