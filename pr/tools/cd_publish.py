"""The public Career Day repository (ff5pr-career-day): this project's Career Day parts, copied into their own git
tree, with the modding kit as its kit/ submodule.

    .venv/Scripts/python tools/cd_publish.py [OUT] [--kit COMMIT] [--build HASH]   (default: ffpr/repos/ff5pr-career-day)

Copies the Career Day plugin, its tools, test and data into OUT with the project's layout (pr/..., mods/...), writes
its README, NOTICE, .gitignore, requirements and manifest, and records two submodules: Career Day itself
(github.com/caerulius/FFVCareerDay, mods/career-day/source) at the commit this port uses, and the kit (ffpr-kit,
kit/) at --kit (a pushed kit commit: main, or a pin branch's head while the kit PRs it needs wait), else the kit
clone's checked-out commit. No ROM-derived data
file (data/cd_base.bin: made from the ROMs by tools/cd_basedata.py build, shipped only inside the player zip).
OUT's .git is left alone: commit and push from there. The checks every public copy gets are tools/repo_publish.py's,
and the release gate (tools/release_gate.py, entry "cd") runs before anything is written.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import kitpath  # noqa: E402,F401  (the kit's tools: the public repository's kit/ submodule)
except ImportError:
    pass
import repo_publish as R  # noqa: E402

DEFAULT_OUT = R.public_repo("ff5pr-career-day")
CD = os.path.join(R.PROJECT, "mods", "career-day", "source")
CD_URL = "https://github.com/caerulius/FFVCareerDay.git"
CD_TOOLS = ["cd_*.py", "career_day_data.py", "ff5_careerday_base.py", "kitpath.py"]

PARTS = [
    ("pr/plugin/CareerDayPlugin", ["**"]),
    ("pr/tools", CD_TOOLS),
    ("pr/tests", ["test_cd.py"]),
    # snes_patches_careerday.json: Career Day's own entries for the kit's known-patch catalogue (cd_basedata.CATALOG)
    ("pr/data", ["career_day.json", "cd_assets.json", "cd_assets_website.json", "snes_patches_careerday.json"]),
    ("pr/data/route_tests", ["careerday.json"]),              # gate G8: the route test's data
    ("pr/data/port_check/mod_hooks", ["careerday.json"]),     # gate G2: each hook ported or a known limit
    ("pr/docs", ["ff5-career-day-scope.md"]),
]

README = """# Career Day for FINAL FANTASY V Pixel Remaster

[FFV: Career Day](https://www.bigbridge.studio/careerday/), Studio Big Bridge's open-world randomizer for
FINAL FANTASY V, played in the Steam Pixel Remaster: make seeds in the game with the website's options, play
them, switch between them. No ROM and no emulator: the mod makes the game data it works from out of your own
copy of the game on the first start.

**Beta.** Pre-releases only for now; expect rough edges. Report problems in this repository's issues.

## Play

Download `CareerDay-PR.zip` from the [releases](../../releases) and follow its README: BepInEx 6 (Unity
IL2CPP, made with [6.0.0-be.697 win-x64](https://builds.bepinex.dev/projects/bepinex_be/697/BepInEx-Unity.IL2CPP-win-x64-6.0.0-be.697%2B5362580.zip))
and Magicite first, then extract the zip into the FINAL FANTASY V PR folder. Steam Deck / Linux: take BepInEx's
**win-x64** build there too (the game is a Windows program, and the linux-x64 build can't load into it), and
add `WINEDLLOVERRIDES="winhttp=n,b" %command%` to the game's launch options.

On the title screen choose **Career Day**, pick options, make a seed, then restart the game once (the seed's data
loads at start) and start a New Game: it begins where Career Day's own intro puts the party.

## How it works

- `pr/plugin/CareerDayPlugin`: the BepInEx plugin (the in-game seed screen, the generator runner, the seed
  library; the kit's SNES event VM, monster AI and battle hosts run the seed's port).
- `pr/tools`: the generator, run in the game with a bundled Python: Career Day's own code (the
  `mods/career-day/source` submodule, untouched) makes a seed's patch, and the kit's FF V porter turns it into
  Pixel Remaster data with no ROM (`cd_basedata.py`: the bytes the porter reads, made once from the ROMs by the
  maintainer and shipped in the player zip only).
- `kit/`: the [modding kit](https://github.com/thomasjteachey/ffpr-kit) this mod builds on (a submodule).

## Build

    git clone --recurse-submodules <this repo>

then see `kit/pr/MODDING.md`. Building the player zip needs the maintainer's ROM-derived data file
for the original progressive base (`pr/data/cd_base.bin`) and the website-default base
(`pr/data/cd_base_website.bin`). Generate the website base locally with Asar 1.91 and a clean Japanese FF V 1.0 ROM.

```sh
python pr/tools/cd_basedata.py assemble-website JP_ROM ASAR
python pr/tools/cd_seed.py --seed 12345 --out pr/build/website-seeds/12345
python pr/tools/cd_seed.py --seed 777 --out pr/build/website-seeds/777
python pr/tools/cd_seed.py --seed 4242 --out pr/build/website-seeds/4242
python pr/tools/cd_basedata.py build pr/build/website-seeds/12345/cd_seed.asm pr/build/website-seeds/777/cd_seed.asm pr/build/website-seeds/4242/cd_seed.asm --profile website
```

The porter takes Career Day's own maps, warp flags and chest rewards from the code patches it finds in the base.
`cd_basedata.py build` scans with the kit's known-patch catalogue plus Career Day's own entries
(`pr/data/snes_patches_careerday.json`). If the scan misses any of them, the build stops, and so does
`cd_bundle.py` for a data file built without them.

## Credits and license

FFV: Career Day is by Studio Big Bridge (caerulius and contributors), MIT licensed: see `NOTICE` and the
submodule's own `LICENSE`. This port's original work is MIT licensed (`LICENSE`, `LICENSE-SCOPE.md`).
FINAL FANTASY is a trademark of Square Enix; no game files are distributed.
"""

NOTICE = """This repository ports FFV: Career Day to FINAL FANTASY V Pixel Remaster.

FFV: Career Day (https://github.com/caerulius/FFVCareerDay, https://www.bigbridge.studio/careerday/)
is by Studio Big Bridge. Its code is included unmodified as the git submodule mods/career-day/source
and inside the player zip (generator/careerday), under its own license:

{license}
"""

GITIGNORE = R.GITIGNORE_COMMON + "pr/data/cd_base.bin\npr/data/cd_base_website.bin\n"


def main():
    args, dry_run = R.gate("cd")   # the release gate: an untested build stops here, before anything is written
    if dry_run:
        return
    kit_commit = None
    if "--kit" in args:
        i = args.index("--kit")
        kit_commit = subprocess.run(["git", "-C", R.KIT_REPO, "rev-parse", args[i + 1]], capture_output=True, text=True,
                                    check=True).stdout.strip()
        del args[i:i + 2]
    out = os.path.abspath(args[0] if args else DEFAULT_OUT)
    entries = list(R.collect(PARTS))
    cd_commit = R.head(CD)
    kit_commit = kit_commit or R.head(R.KIT_REPO)
    with open(os.path.join(CD, "LICENSE"), encoding="utf-8") as f:
        lic = f.read().strip()
    texts = {"README.md": README, "NOTICE": NOTICE.format(license=lic), ".gitignore": GITIGNORE,
             "pr/requirements.txt": R.REQUIREMENTS, "pr/modkit.json": R.manifest(keep=("cd",))}
    done = R.write(out, entries, texts, submodules=[("kit", R.KIT_URL, kit_commit),
                                                    ("mods/career-day/source", CD_URL, cd_commit)],
                   mit_license=True)
    print(f"CD publish: {done} -> {out}")


if __name__ == "__main__":
    main()
