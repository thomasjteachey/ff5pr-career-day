"""Career Day's copies of the game's own files (FINAL FANTASY V PR), made on the player's machine from their own copy of
the game (the kit's tools/gamedata.py). The mod is distributed: its zip carries none of the Pixel Remaster's files, as
it carries no SNES ROM.

    python tools/cd_gamedata.py setup [--game DIR] [--magicite DIR]    the player's machine (the plugin runs it)
    python tools/cd_gamedata.py status                                  exit 0: set up for this manifest
    python tools/cd_gamedata.py recipe <build dir>                      cd_bundle.py, on this PC
    python tools/cd_gamedata.py selftest [<build dir>]                  this PC: setup = the build?

Made: BepInEx/CareerDay/generator/vanilla (the PR files the seed port reads). Layout: this file is generator/tools/
(in the bundle) or pr/tools/ (in the project).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import kitpath  # noqa: E402,F401  (the kit's tools: the public repository's kit/ submodule)
except ImportError:
    pass
import gamedata as G  # noqa: E402

FOLDER = "CareerDay"
LEFT_OUT = ["generator/vanilla"]
SPEC = G.Spec(FOLDER, LEFT_OUT, script="cd_gamedata.py", title="Career Day", game="ff5")
MARK = G.MARK


def make_recipe(gen, plugin, magicite):
    return G.make_recipe(SPEC, gen, plugin, magicite)


def status(gen=None):
    return G.status(gen or os.path.dirname(HERE))


if __name__ == "__main__":
    sys.exit(G.main(SPEC, HERE, default_build=os.path.join(os.path.dirname(HERE), "build", "CareerDay")))
