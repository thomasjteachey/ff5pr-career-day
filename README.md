# Career Day for FINAL FANTASY V Pixel Remaster

[FFV: Career Day](https://www.bigbridge.studio/careerday/), Studio Big Bridge's open-world randomizer for
FINAL FANTASY V, played in the Steam Pixel Remaster: make seeds in the game with the website's options, play
them, switch between them. No ROM and no emulator: the mod makes the game data it works from out of your own
copy of the game on the first start.

**Beta.** Pre-releases only for now; expect rough edges. Report problems in this repository's issues.

## Play

Download `CareerDay-PR.zip` from the [releases](../../releases) and follow its README: BepInEx 6 (IL2CPP,
bleeding edge) and Magicite first, then extract the zip into the FINAL FANTASY V PR folder. Steam Deck / Linux:
add `WINEDLLOVERRIDES="winhttp=n,b" %command%` to the game's launch options.

On the title screen choose **Career Day**, pick options, make a seed and start a New Game: it begins where Career
Day's own intro puts the party. Each seed has its own list of saves: pick a seed again under Earlier seeds to go on with
its saves.

## Racing and practice

All of this is in the field menu's **Track**, and its settings are in `BepInEx/config/prmod.cd.cfg`.

- **Timer**: the run's load-free time (map and save loads don't count, so a PC and a Steam Deck race on equal terms). It
  starts at a New Game, carries on across saves and restarts, and stops at the win that ends the game: Neo Exdeath, the portal
  boss, or the first Exdeath in a seed made to end there. It splits on key items, bosses or checks, as you choose, and can
  stand in the screen's corner.
- **LiveSplit**: with its TCP server on (right-click > Control > Start TCP Server) the mod starts its timer at a New Game,
  splits for you and sets its Game Time to the load-free time.
- **Race a friend**: finish a seed and send your friend the file from `BepInEx/CareerDay/races`
  (`career-day_<seed>_<time>.run.json`: the seed and your times, no rewards). They make the same seed with the same options,
  put the file in their own `races` folder (or leave it in Downloads or on the Desktop) and pick it on this page. The timer in
  the corner then shows how far ahead or behind they are at each split, and the summary compares the whole run. A file from
  another seed, other options or another hash is refused with the reason.
- **Summary**: bosses, key items, jobs and checks in the order done, battles and party KOs, Copy for Discord, and a
  `run_summary.txt` in the seed's folder.
- **Spoilers**: the seed's spoiler log, once the run is over. A seed made with **Race seed** has none.
- **Practice**: warps to towns and dungeons and boss refights. It marks the run as practice.
- **Tracker** for a stream: `BepInEx/CareerDay/tracker.json`, and with the web server on, `http://127.0.0.1:16840/tracker.json`
  plus an overlay page for OBS at `/`. It lists key items, checks, bosses and jobs, and never what an untaken check holds.
- **Soft reset**: hold L1+R1+Start+Select, or F8, for half a second to go back to the title screen.
- **Seed of the day and of the week**, on the Career Day screen's first page: the website's options as a race seed, the same
  for everyone who makes it. Compare the hash.

## How it works

- `pr/plugin/CareerDayPlugin`: the BepInEx plugin (the in-game seed screen, the generator runner, the seed
  library; the kit's SNES event VM, monster AI and battle hosts run the seed's port). `CdRun.cs` says what counts in a run and
  how a seed ends; `cd_run.json` lists the bosses and practice mode's places.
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
# adds seeds of its own for the options that make the porter read more
python pr/tools/cd_basedata.py build pr/build/website-seeds/12345/cd_seed.asm pr/build/website-seeds/777/cd_seed.asm pr/build/website-seeds/4242/cd_seed.asm --profile website
```

The porter takes Career Day's own maps, warp flags and chest rewards from the code patches it finds in the base.
`cd_basedata.py build` scans with the kit's known-patch catalogue plus Career Day's own entries
(`pr/data/snes_patches_careerday.json`). If the scan misses any of them, the build stops, and so does
`cd_bundle.py` for a data file built without them.

What another mod could use belongs in the kit. This repository holds only what is Career Day's own, and never uses another
mod's code: see the kit's [three levels](https://github.com/thomasjteachey/ffpr-kit/blob/main/pr/docs/layers.md). CI checks it, and so
does `python kit/pr/tools/layer_check.py --repo . --base origin/main`.

## Credits and license

FFV: Career Day is by Studio Big Bridge (caerulius and contributors), MIT licensed: see `NOTICE` and the
submodule's own `LICENSE`. This port's original work is MIT licensed (`LICENSE`, `LICENSE-SCOPE.md`).
FINAL FANTASY is a trademark of Square Enix; no game files are distributed.
