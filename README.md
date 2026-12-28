# Career Day for FINAL FANTASY V Pixel Remaster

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

On the title screen choose **Career Day**, pick options, make a seed and start a New Game: it begins where Career
Day's own intro puts the party. Each seed has its own list of saves: pick a seed again under Earlier seeds to go on with
its saves.

**Battles** go by the SNES game's own rules: hits, damage and what monsters do, with everything the seed changed in them. For
the Pixel Remaster's own battles, set **Battle rules** to PR (on the Battles page) before you make a seed. A seed keeps the
rules it was made with.

The world maps name every place from the start, in the map menu's list and as bright points on both maps, so you can see where
to go. The third world has its own map, where it used to show the second world's.

**Track**, in the field menu, follows the seed you are playing: what you have taken, the key items and the locks they open,
the worlds, and every check by its place. A check goes by the name of its spot ("Wing Raptor", "Fire Crystal 2") and tells
its reward only once you have taken it. Until then it says whether you can reach it: "in reach", or what it still needs
("needs Submarine Key and 1 more", "World 3 is shut"; the line below the list has the whole of it). **In Reach** lists only
what you can get now. Track goes by the rules Career Day's generator places key items with; they don't cover the spots that
never hold one (most townspeople's gifts and songs), and those say "no rule". A "?" is a check of a save made before Track
kept a record of what was taken. **Hints**, in a seed that has them, keeps what the fifteen hint-givers have told you so far,
with who said it and where.

## Archipelago (multiworld)

Career Day can be your game in an [Archipelago](https://archipelago.gg) multiworld: your checks hold other players' things,
and theirs hold yours. The multiworld side is a community world, **Final Fantasy V Career Day**
([junglechief87/arch_ffvcd](https://github.com/junglechief87/arch_ffvcd), written for the SNES game). This mod plays its
rooms and is no part of it; tested against version 83.3.

1. **Settings.** Make your YAML for *Final Fantasy V Career Day* with that world's template and give it to the host.
2. **The room.** The host installs the world in Archipelago, generates the multiworld and opens its room. Generating asks
   the *host* for the SNES ROMs the world names; you need none, and no patch file either: the mod asks the room itself.
3. **Join.** At the title screen choose **Career Day**, then the **Archipelago** page (the last one). Choose **Join from
   room link**, paste the link of the room's page (Ctrl+V; Steam + X opens the Steam Deck's keyboard) and confirm. If
   the room has more than one Career Day player, pick yours on **Room slot**. If it has a password, type it on
   **Password** first. Your seed is made (a minute or two), installed and connected; start a **New Game**.
   A server without a room page: fill in **Server**, **Port** and **Slot name**, then **Join this server**.
4. **Play.** A check with another player's thing says whose it is. What they find for you comes when you stand in the
   field, never in a battle, a scene or a menu. **Track > Archipelago**, in the field menu, shows the connection and
   what came and went.

The room decides what lies where, the starting jobs, the world lock, trapped chests and the goal. The screen's other
options (experience, battle speed, names, combat rules and so on) are yours: set them before you join.

- **The connection** comes back by itself. Checks taken while it is away are kept and sent later, and so are your items.
- **Older saves** are safe: what came after the save is given again, once.
- **Places the story closes** (the Tower of Walse, Castle Karnak and others) are sent when they close, so nobody waits for them.
- **Later sessions** connect when you load or start a game on that seed. The room's port may change; the mod looks it up
  by the link. The password is never saved: type it again after a restart.
- **A practice run** (Track > Practice) still sends its checks, but never reports the goal.

## How it works

- `pr/plugin/CareerDayPlugin`: the BepInEx plugin (the in-game seed screen, the generator runner, the seed
  library; the kit's SNES event VM, monster AI and battle hosts run the seed's port). `CdRun.cs` says what counts in a run and
  how a seed ends; `cd_run.json` lists the bosses and practice mode's places.
- `pr/tools`: the generator, run in the game with a bundled Python: Career Day's own code (the
  `mods/career-day/source` submodule, untouched) makes a seed's patch, and the kit's FF V porter turns it into
  Pixel Remaster data with no ROM (`cd_basedata.py`: the bytes the porter reads, made once from the ROMs by the
  maintainer and shipped in the player zip only).
- `kit/`: the [modding kit](https://github.com/thomasjteachey/ffpr-kit) this mod builds on (a submodule).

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

## Build

Needs the .NET SDK (8 or newer): the plugin runs on .NET 6 (BepInEx's runtime), but its source and the kit's are
C# 12, so the .NET 6 and 7 SDKs can't build it.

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
