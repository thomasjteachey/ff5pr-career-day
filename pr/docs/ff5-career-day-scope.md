# Career Day (FF V) on the Pixel Remaster: scope

Scoped 2026-12-10, at the user's request: how far one button could take Career Day.

## What Career Day is

Career Day is an **open-world randomizer** by Studio Big Bridge. Bosses are shuffled; random encounters
can be toggled; nearly every reward is randomized (event rewards, chests, shops, loot); and there are
options such as a randomized weapon system with new weapon features and custom end-game bosses. Players
make seeds at bigbridge.studio/careerday. The full source is public at
https://github.com/caerulius/FFVCareerDay. It had no license until 2026-12-10, when caerulius added
the MIT license at the user's request (see Permission below).

A local read-only clone is at `mods/career-day/source` (git-ignored). Nothing from it is run.

### How a seed is made (`bigbridge-web/careerdayapi/CareerDayifier.py`)

1. Start from the player's **Japanese** FF V ROM.
2. Apply the RPGe translation (`patches/rpge.ips`, the English text base).
3. Apply the prebuilt Career Day base (`patches/ffv_careerday.ips`, built on their Project Demi
   abbreviated-cutscene hack).
4. The generator (`conductor.py` and about 40 modules, Python) picks the seed's rewards, shops,
   bosses, formations and so on from **its own CSV tables**, writes assembly, and `asar.exe` assembles
   that onto the ROM.

### What the assembly changes (`projects/career_day/asm`, 247 included files)

| Part | Size | What it is | Kit path |
| --- | ---: | --- | --- |
| `world1`–`world3` | 140 files, 7,857 lines | Event bytecode rewrites: rewards, flags, conditions, cut scenes | Event VM, with an FF V event dialect |
| `open_world` | 35 files, 9,781 lines | Job and key-item locks, NPC locks, warps between worlds, boss portal, starting flags, intro, plus QoL patches (sort, LR menu, re-equip, optimize, HP colour) | VM (events); the PR has its own optimize and sort; the rest are menus |
| `reward_events` | 31 files, 704 lines | Reward event hooks | VM |
| `core_code` | 7 files, 1,478 lines | Battle code, custom items, menu hook, conditional event relocation | Engine (battle), hand-built (menus) |
| `music`, `tables` | 5 files, 702 lines | Song and table changes | Songs: `snes_music`; tables: the data reader |
| Project Demi (`shared_asm`) | 13,206 lines | Balancing, optional content, colours, data and text tables, recovery | Data reader, VM, text |

Career Day is event-heavy, but its events are the SNES game's own event bytecode, which the kit's event
VM runs once it has an FF V dialect. It adds almost no new maps.

## Story playthrough and port version 18

New seeds use SNES battle rules by default. Regenerate older seeds to pick up the changes to story objects, gates, doors, switches, world maps and the sunken Walse countdown. The battle option saved with an older seed still applies when that seed is ported again.

Before packaging, rebuild both base files with the current porter. The bundle rejects bases that lack the Fight or passive skill records. Run the ROM comparisons for both profiles and the bundle check. A matching seed patch alone missed incomplete monster scripts and battle data in older base files.

The release gate makes two seeds at the title in one launch (`cd-gen-2`). The FF V airship hooks register once per process and read the current seed's event bits on each call. Registering them again during a live reload stopped the second seed from loading. The battle host also leaves Pantera's images alone when the last enemy dies before the split.

On seed 12345 the first run reached World 2 from New Game and stopped at Xezat's Fleet. The port now ties the ships to the two SNES world changes and their Hiryuu landings to the seed's own event. The kit's [comparison of world changes](../../kit/pr/docs/ff5-world-changes.md) covers all five surface and underwater maps. The continuing save landed on the fleet, started the attack by resting below deck and won the boss reward. In a separate run the party cleared all three guards on the way to the boss. Landing in World 2 stopped the airship music.

The same save went back to World 1. The Sandworm trigger now accepts a northbound step from the bank instead of requiring an approach through moving sand. The Catapult boarding switch follows the SNES flag for the airship at the lift. Its warp takes the party to the deck with the Cray Claw encounter. Both fights awarded their rewards. The Gohn Meteorite then gave the Big Bridge Key.

The party took the right vine in the Tower of Walse and crossed the Big Bridge. The empty chest in Castle Exdeath brought out Gilgamesh. Defeating Exdeath opened World 3. The party cleared the Pyramid, the Island Shrine and both sides of Fork Tower. Reentering World 3 through the warp room after receiving the Submarine Key enabled the dive. After the submarine entered the cave, the party reached Istory Falls on foot.

After Istory Falls and the sunken Tower of Walse, the party had 50 of 110 tracked rewards outside ordinary chests and 20 of 21 key items. That save crossed all four tablet gates in the Rift, freed the prisoner, beat Necrophobe and reached Exdeath through all five portals. The last field save still had the same rewards. The remaining key item, the Moogle Suit, is optional on this route.

The continuing save defeated Neo Exdeath and returned to the title after the credits. That test used the harness to answer the two final prompts. The route now answers them at normal speed, declines writing completed-game data and confirms the return to the title. It also tests Game Over and Load at Walse. The loss fixture sets the party to 1 HP after the battle starts because the entry event can heal the party.

A longer run uncovered a countdown left running after the party used the WarpShard to leave sunken Walse. It expired in the Rift and reloaded a save from before the fourth tablet gate. In port 18, the eight timer flag clears in the WarpShard event stop the remaster and kit timers as well. A fresh SNES run of seed 12345 collected the Third Tablet, left the tower, crossed the fourth gate and kept its progress beyond the old timeout. It beat Necrophobe, crossed the five portals, defeated Neo Exdeath and returned through the credits to the title without manual input. All 524 route stops passed. The final field save had 50 rewards and 20 key items. The route covers the progression needed for this seed.

All 99 isolated SNES fights on this seed passed, covering 75 events, 22 monster chests and two formations. The separate battle tests checked 17 monster script cases, seven scripted endings and six cases that switch between SNES and remaster rules. These totals overlap the story and do not count toward the 110 tracked rewards.

The fresh run used the port 18 build before the final title-screen timer change. Changing seeds in one launch could leave the previous time, jobs and battle count under the new seed name until the player left the title. The kit now switches the clock and summary when the active seed changes at the title.

The desktop tests use an independent copy of the Fork Tower save. A title reload in Istory Falls kept the right room and the WarpShard worked. The tablet gates refused entry with too few tablets. After defeating Necrophobe and seeing Gilgamesh, the party could walk on. A separate test crossed all the portals to the final room. They confirmed that the party can fly into the Void above Tycoon, land on the deck and enter the Rift. Other tests start inside a dungeon. Those establish individual interactions only.

The story test asks for level 99, gives the party test equipment and uses automatic battles. It places the party beside each destination and uses the game controls for the final step or interaction. It checks progression, rewards and battles. It does not measure difficulty or establish that every intervening tile can be walked.

The separate event battle test gives the party Hermes' Sandals to keep up with the healing in SomberMage's third form. Entering a room clears temporary switches, so the isolated tests for Gilgamesh and Shiva set their switches inside the room. The story route still operates the switches in play.

## Decision: both kinds of battle, behind a switch (user, 2026-12-28)

"no these aren't out of scope, they're in scope with a toggle (similar to WC)", about the battle engine and the monster
AI. This replaces the part of the 2026-12-11 decision below that left them out. Career Day gets both sides of its "Battle
rules" option, as Worlds Collide has (its Combat Rules: SNES or Pixel Remaster):

- **PR:** what 0.1.20 plays, unchanged: Career Day's data on the Pixel Remaster's own battles and monster AI.
- **SNES:** FF V's own battle rules, and the ROM's monster scripts with what the seed and Career Day change in them.

Both sides exist since 2026-12-28. The kit has the code, and the porter writes the data for every seed, whichever side it
plays, so a choice in the player's config still holds. What the SNES side does:

- **Monster AI** (`snes_ai.json`, kit `docs/ff5-monster-ai.md`): 353 of the 362 monsters run their ROM scripts, with what the
  seed and Career Day change in them: turns, counters, last words, forms, variables. Nine keep the remaster's, each with its
  reason. In 992 random battles of seed 12345 the ROM's own code and the port's took the same turns and counters.
- **Battle arithmetic** (`snes_battle.json`, kit `docs/ff5-battle-rules.md`, which lists what the remaster changed): hit, evade,
  parry, damage, criticals and a weapon's states, for each spell, weapon, command, item and monster attack that has a number
  or a chance. 8,020 of 8,020 random strikes on seed 12345's ROM came out the same.
- **The SNES ATB** is still an option of its own ("Battle clock"), on by default.

What stays the remaster's on both sides: how long states last and what they do, Chemist's mixes falling off with stone and
death, how fast songs build up, Steal, Catch, Release and Control, and no dummy targets beside NED.

**The default is SNES since 2026-12-28** ("Make SNES default", the user), as in Worlds Collide; it was PR up to 0.1.20. Seeds
keep the rules they were made with, also when a newer version ports them again: a seed's file names its option since
0.1.19, and one that doesn't (0.1.17 and older, and flag strings of that age) means PR (`cd_options.UNNAMED`). The row at
"Off" means PR too. The preset "Website defaults", the seeds of the day and week and a multiworld room's seed all take the
new default; options a player saved under a name of their own keep what they say.

**A fault of Career Day's own the SNES side shows.** The website's generator writes its description text over the end of the
scripts of Omega (253) and Shinryuu (361), and over the scripts after Omega's (254, 255, and the start of WingRaptor's, 256).
The port runs what the ROM would run where that means something, and the plain game's script where the text means nothing.
On some seeds (777) the SNES's Omega answers hits with an attack that is leftover text; the port's answers with nothing.

## Decision: the PR's combat (user, 2026-12-11; its scope replaced 2026-12-28, above)

"I want to use the PRs combat more or less for this port." Career Day's battles run on the Pixel
Remaster's own battle system, with Career Day's data on it: monster stats, steals and drops, formations
and the shuffled bosses (through `monster_party`), shops, prices, MP costs, names. Not ported: the
SNES battle engine (`core_code` battle routines) and the SNES monster AI scripts; monsters keep the
PR's own AI. "More or less" leaves room for exceptions, decided case by case, likely:

- Career Day's custom end-game bosses (portal bosses, the rebuilt Gilgamesh): new stats on a PR monster
  row work as data (all of it since 2026-12-26, see "Every event fight"), but a boss whose script Career Day rewrote
  fights with the PR script of the row it took over. Whether any need their own AI is open.
- The randomized weapon system's new weapon features: placed on PR weapon columns where the PR has an
  equivalent (`trigger_ability_id`, element, status), otherwise dropped.

So the estimate's battle-engine and AI weights (12 + 8 of 100) counted as 0 until 2026-12-28, when both were built, and the
event dialect was the remaining big step.

### Players' notes on PR combat (Career Day Discord, 2026-12-11)

A Career Day player (dryzalizer) listed what the PR's battle system changes for Career Day, after cae granted the MIT
license (what the SNES side of "Battle rules" does about each is in the kit's `docs/ff5-battle-rules.md`):

- Berserker's underflow is gone.
- Omniscient has more answers: Dance, a couple of bells, and Zuu releases count as magic, and so does Apollo's Harp.
- The two final bosses (TED, NED) play differently:
  - Aegis no longer fully blocks White Hole, and the Life Shield mix doesn't either.
  - Berserker with Thor's Hammer hits the tree hard.
  - Chemist mix buffs likely don't survive stone or death; Bard song buffs do, but build up slowly.
  - Magic evade gear can dodge Almagest.
  - Boosted rod breaking makes a Red Mage with rods strong (rods are rare in Career Day's shops).
  - There are no NED dummy targets.
- PR Monk is strong; Killer Bow can't proc with Rapid Fire.
- Auto-battle makes wear-down fights quicker.
- The PR's ATB fills each unit at its own rate, so the party's turn order varies. **Original ATB**
  (github.com/Tranquilite0/FF5PR.OriginalATB, MIT, a BepInEx plugin on the shared `Last.*` battle classes) puts
  back the SNES formula:
  - every gauge fills at the same rate from a start set by agility, weight, Haste and Slow;
  - enemy agility varies by -1 to +1;
  - a short delay when a turn comes up, set by battle speed;
  - the SNES's waits for Sing, Jump, Focus, Iainuki, Aim, Check, Scan, Recover, Revive and Mimic.

  The player suggests including it unless players want the random turn order. Ported into the kit on 2026-12-11:
  see "FF V's SNES ATB" below.

### FF V's SNES ATB (user, 2026-12-11: "Seed option, on")

Original ATB's rules are in the kit as `PrKit/Ff5/OriginalAtb.cs` (the hooks) and `OriginalAtbRules.cs` (the numbers,
tested offline in PrKit.Tests). The code is ported from Tranquilite0's MIT-licensed plugin, with its notice in the
file header and in `PrKit/Ff5/LICENSE-OriginalATB.txt`; keep both, and credit it on the mod page. It has the
plugin's defaults, with none of its options:
- Each wait is 120 - Agility + Weight / 8 (1-255). Haste and Slow divide it, and every gauge fills at one rate.
- A turn's end restarts the gauge part of the way up.
- A battle's opening adds 60 (back attack) or 90 (preemptive strike) to the surprised side's wait. The Masamune's
  holder starts full, and every gauge then moves on to the first turn.
- Monster Agility varies by -1 to +1.
- A character's turn starts with a pause: 4, 2, 1, 0.5 or 0.25 s by the battle-speed setting. It is skipped while
  the party is running.
- The SNES's command waits apply, and Sing raises its stats every 2 counts.

- **Switch:** the port's `combat.json` key `"atb"`: `"snes"` turns it on, `"pr"` leaves the PR's ATB. The FF V
  porter writes `"snes"` (`--atb pr` for off). Career Day's seed option "Battle clock" (default SNES)
  writes the key in the seed's port, see "Seed options". Harness:
  `atb [status|snes|pr|port]` gives the switch and what the hooks did. It is independent of the combat-rules
  flag.
- **Hosting:** `FeatureHost.ApplyAll` in FF V builds. One plugin per process hooks it, and only when an installed
  port's combat.json names `"atb"`. Extra Options' FF V build hosts it today.
- **Extra Options:**
  - Pause works with it:
    - Its fill hook runs at normal priority, so Pause's `Priority.Last` hold still zeroes the fill.
    - The turn-start pause is dropped while Pause holds time (the whole turn is held already). The kit's
      `BattleTimeHooks.TimeHeld()` asks the holding plugin through the AppDomain, or reads the held-frame key that
      older builds write.
    - Sing's extra count skips held frames.
  - Enemy ATB clamps the gauges, which can now start below empty.
  - Auto-Battle Speed scales every timer together.
  - Cast Bars aren't hooked in FF V (the kit's chant hook covers FF IV and VI), so there's nothing to clash with.
- **Haste and Slow mid-wait:** the game's `SetTimeMagnification` is a 6-byte setter that shares its native code, so
  it can't be hooked. The fill hook watches each unit's magnification and folds the rescale into that frame's
  fill. Held frames are skipped, so a rescale isn't lost to Pause's zeroing.
- **Test:** case `ff5-atb` of `build/batches/ff5-learn.json` (`tools/ff5_port_check.py`; until 2026-12-11 its own
  batch `ff5-atb.json` on a vanilla port), run in FF V on 2026-12-11
  (logs `build/test_logs/20261211-0339*`, `-0349*` and the latest).
  - Pause on: Pause holds the first turn, and the enemy gauge stays put while Pause counts held fills.
  - Pause off with auto battle: gauges restart at the SNES's wait, and the opening and first-turn advance run.
  - The first run, Pause off with no auto battle, timed the turn-start pause at 59 frames, the default battle
    speed's 1 s.
  - The turn-start pause also runs once at the battle's first command-menu setup, before any turn is up, as in
    the original plugin; every gauge is stopped then.
  - The pause being dropped at a later turn's menu under Pause needs a chosen command, which nothing headless
    gives, so it is untested.
- **Not yet:**
  - FF IV: Original ATB says its formula targets FF IV too, untested there, and FF IV's Agility ranges differ.
  - A weapon other than the Masamune with its first-turn property. The kit uses the PR's item. No audited seed has one; the
    `damage` audit lists it if one comes (2026-12-27: a seed whose Masamune is another weapon no longer goes first).

### The combat-rules flag (user, 2026-12-11)

"I want a flag to determine SNES combat rules or not." The kit has one switch for every SNES port,
`PrKit/CombatRules.cs`: SNES rules (the port's monster AI scripts, `snes_ai.json`, and its own
battle-engine routines, `engine_vm.json`) or the PR's own. The AI and engine hooks ask it on every call,
so a choice made after start-up holds from the next turn. Who decides, first match wins:

1. A mod's own switch, `CombatRules.Set(true | false | null)`. Career Day needs none: its seed option "Battle rules"
   (default SNES since 2026-12-28) is written in the seed's own `combat.json` (3).
2. The player's config: `[Kit] CombatRules = Port | SNES | PR` in any kit plugin's config (Port goes on
   to 3).
3. The port's default, `combat.json` (`{"rules": "pr"}`) beside its data, written by the porter:
   `kit.py port --combat snes|pr`; FF V's porter defaults to `pr`, FF IV's to `snes`.
4. No `combat.json`: SNES (the ports made before the flag keep their SNES AI and routines).

Harness: `combat [status|snes|pr|port]`; the AI and engine hosts log `[combat] ...` when they start.
FF V's two parts are `Ff5/SnesAiFf5.cs` and `Ff5/SnesRulesFf5.cs` since 2026-12-28 (the first decision above).
Harness: `snesai status`, `snesrules`.

### Legible weapon names (user, 2026-12-11)

"Career Day has some weapons that can cast a spell, but it's only called 'Fire'. Can we expand the
names and make everything more legible?" Its 612 custom weapons (`tables/custom_weapons_v2.csv`) are
named in the SNES menu as an icon plus 5 letters (`<Knif>Cure2`); the ROM's long item names
(`item_name_long`, 24 bytes, what the porter reads) say `Cure2 Knife`. The FF V porter
(`port_ff5.Port.legible_weapon`, words in `data/ff5_names.json`) now writes, for a weapon a mod changed:

- **Name:** the PR's name for the spell it casts plus its weapon noun, when the mod's name abbreviates
  that spell (`Cure2 Knife` -> `Cura Knife`, `StmcAcid Flail` -> `Stomach Acid Flail`, `Fire1 Rod` ->
  `Fire Rod`); creature killers spelled out (`Zomb Killer Bow` -> `Undead Killer Bow`); RPGe words
  swapped (`BuildUp Bell` -> `Focus Bell`, `KSword` -> `Knight Sword`). The PR's menu icon tag is kept.
- **Description:** "A knife that casts Cura on every hit." / "... on about 33% of its hits." (the
  record's proc %), "A bow that is effective against the undead."

Checked over all 612 rows written into the RPGe ROM: every spell and killer weapon gets a description
(575 after the casts were ported); three names stay Career Day's own because they don't abbreviate the spell the ROM gives
(`Fight` casts Explosion, `StrFight` Fight, `SuperAtk` Valiant Attack), and their descriptions say what
they cast. Bells (19) and the Elements weapons (10) keep the PR description of the weapon they
replace: what those formulas do in Career Day isn't decoded yet.

**The casts, on the PR's combat (2026-12-11).** The PR keeps weapon effects in `battle_extra_data`, not
the weapon table: `add_ability_weapon` (the weapon casts an ability `ability_per` % of the time; the
ability is a *proc copy* of a spell: its row with no group, MP or price, plus a content row for its
name), `change_ability_by_weapon`, `add_condition_weapon`, `weapon_prog_list` (each weapon's attack
routine), and the weapon table's `effective_species` (a `species_group`). Vanilla FF V's 10 spell procs
read off the SNES records exactly (weapon, spell, %): attack types 31-34, 37, 38, 3A, param2 = %,
param3 = spell. The FF V porter's `port_weapon_effects` (helpers in the kit's `snes_port.SnesPort`:
`battle_extra`, `clear_weapon_specials`, `proc_copy`, `set_weapon_proc`, `set_weapon_prog`,
`species_group`; the proc parts are `prkit.weapon_procs`, which FF VI's `port_procs.py` and BC's `bc_items.py`
use too: reading the game's own copies, making a copy, carrying a mod's spell changes into existing copies,
comparing entry lists) does this for every weapon whose attack the mod changed:

- clears the PR weapon's own proc, swapped act and added status (a Career Day weapon on Thief's
  Knife's row doesn't steal);
- gives it the attack routine of its SNES attack type (`data/ff5_names.json` `progs`);
- casts the mod's proc spell through vanilla's proc copy of it, or a new one (61-68 new copies over
  the 612 rows);
- makes creature killers effective against their PR species. SNES creature bits, checked against
  vanilla (Dragoon Spear, Man Eater) and the PR monster table: 01 undead, 04 beast, 08 aevis,
  10 dragon, 40 desert, 80 human; 02 (toad) and 20 (heavy) have no PR species, so those killers get
  a plain description. **Career Day's table names 80 "Drgn" and 10 "Human"**: by the ROM its
  "Drgn Killer" hits humans and its "Human Killer" dragons, so the port names them by what they do.

Spells 87 and up count when the run vote placed them (`ff5_idmap` `spell_runs`, 132 spells: their
score is a vote count, not a name score), so blue-magic procs (Condemn, Aqua Rake, L5 Doom) port too.
Bells (attack type 39) and harps (7F) keep the PR's own routine.

Checked in FF V on the PC, 2026-12-11 (PASS): case `ff5-procs` (now the second run of `build/batches/ff5-learn.json`),
where `tools/ff5_port_check.py make --fixture procs` ports a ROM whose Knife is CD's Fire Knife (power 30, Fire on 100 % of hits:
a new proc copy, ability 1176). `procs equip` puts it on, `battle 133` (Hydra, 2000 HP), and `autobattle`
keeps the headless battle going. Bartz hit for 528, then cast Fire for 143; the kit's `procs` probe counted
`ability 1176 x1`. The PR casts a proc only after a hit that lands, and not when the hit kills (power 99 one-shot
the Hydra, power 5 never landed: no cast either time). A vanilla proc weapon (24, 50 %) behaves the same:
`make_batch.py 24 82 680`. FF V builds the proc act with `isAddAbilityByWeapon` set, so the probe watches
`FunctionProvider.CreateActFunction`; it never passes `SetBattleActData(act)`.

## Routes

| Route | Possible? | What it takes |
| --- | --- | --- |
| **Test bed:** one seed (or the base patch alone) ported by `port.py --rom` | Yes | An FF V porter (below) and the user's Japanese FF V ROM in `build/ff5/` (dev only). A seed made on the site by the user, or the base built with our own IPS code: `rpge.ips` + `ffv_careerday.ips`, which runs none of their code |
| **Players:** the WC way, with the generator in game and its choices mapped onto PR data | Yes (MIT since 2026-12-10; the generator is Python and draws from its own tables) | An FF V idmap so its picks (rewards, shops, bosses, formations) land on the PR's tables. The events through the VM. Players never need a ROM |
| Players port seeds from the site | No | Every seed starts from a ROM, and players must never need one (the user, 2026-11-29 and 2026-12-03) |

## Estimate for one seed (to be measured on the test bed)

| Step | Career Day seed |
| --- | ---: |
| 2026-12-10: nothing reads FF V ROMs | ~5% |
| **2026-12-11: reader, id map and data stages** (`kit.py port --game ff5`; weights as RotDS's: data 20 x ~70%, text 10 x ~10% (names only), install 3 x ~50%; no events, maps, AI or engine) | **~17%** (~21% of the PR-combat scope, without the engine and AI weights) |
| **2026-12-11: + chests, reward slots, the FF V event dialect packaged** (same weights; data ~75%, events 20 x ~30%: every event packaged and run to its end offline, none yet checked in game; maps 10 x ~50%: Career Day adds almost no rooms, its tile changes are event commands; install 3 x ~50%) | **~29%** (~36% of the PR-combat scope) |
| **2026-12-11: + `KIT:learn` (ability rewards and chests teach; the ability screen doesn't offer them yet), the event package installed and hosted in game** (same weights; data ~76%: ability rewards port but can't be equipped yet; events 20 x ~35%: the host loads an FF V port and an owned room's object runs its event on the VM; install 3 x ~60%: the port now ships its event package) | **~30%** (~38% of the PR-combat scope) |
| **2026-12-11: + the text and song steps** (lines on the PR's own story keys, the mod's own lines as its text; songs and sounds on PR ids; a VM line checked in game; same weights; text 10 x ~55%: names, and 365 of the 547 lines the owned maps show; events 20 x ~40%: lines and songs play in game) | **~35%** (~45% of the PR-combat scope) |
| **2026-12-11: + twin maps routed** (the maps the tile alignment left without a room get their twins' rooms: owned maps with no room 127 -> 27; same weights; text 10 x ~57%: 389 of the 547 lines; events 20 x ~45%: 1,544 routed triggers, was 697; maps 10 x ~55%) | **~37%** (~47% of the PR-combat scope) |
| **2026-12-11: + object placement** (D3/D8 on the kit host's `object_pos`, scene actors tied by picture; 2,419 of the package's commands; same weights; events 20 x ~49%: 75 of the 192 D3/D8 in owned maps reach a PR object, checked in game) | **~38%** (~48% of the PR-combat scope) |
| **2026-12-11: + character puppets** (party-character NPC sprites tied to the PR's character puppets -1..-5; same weights; events 20 x ~51%: 72 of the 192 D3/D8 in owned maps reach the right PR entity, 41 of them characters, checked in game) | **~39%** (~49% of the PR-combat scope) |
| **2026-12-11: + shops, vehicles, key items** (A1 on the PR's shops, D2/C2 on its transportation, Career Day's key items as PR items plus their VM bits, the reward slot numbering fixed; same weights; data ~79%: key items port; events 20 x ~56%: shops, vehicles and key item rewards checked in game) | **~41%** (~51% of the PR-combat scope) |
| **2026-12-11: + taught abilities equippable** (FF V's job data answers "learned" for `KIT:learn`'s abilities and the ability screen sets a chosen one: Career Day's ability rewards can be used; same weights; data ~82%) | **~42%** (~52% of the PR-combat scope) |
| **2026-12-11: + party changes, reward lines, sound volume, RAM compares** (B7 on the PR's party SysCalls, DF as the PR's own "Found ...!" line, D0 on SetVolume/StopBGM/StopSE, FA/F9 as the kit VM's state compares read by the PR host; same weights; events 20 x ~62%: 101 party changes, 99 reward lines, 62 of 69 D0, 31 of 41 compares; text 10 x ~59%: the reward lines) | **~43%** (~54% of the PR-combat scope) |
| **2026-12-11: + job chests, progressive rewards** (the seed's ability and spell ids are chain slots, not fixed rewards: the port read them wrong; now `KIT:learn a>b>c` / `KIT:get a>b>c` give the chain's first the party lacks and the chest or DF line names it; job chests release the job on the PR's own call; data ~86%: 25 ability + 37 spell + 8 job chests, 5 more reward slots; events 20 x ~63%; text 10 x ~60%) | **~44%** (~55% of the PR-combat scope) |
| **2026-12-11: + the mod's facts from its bytes, one in-game checker** (the reward command, its slot table, each slot's vanilla reward, the key item dispatcher, routines and names read from the ROM's code, not Career Day's asm: a hack without source ports too; that fixed every event reward reading the next slot's reward, and vanilla's C6 job bits; 57 of 109 slots placed in PR scripts, 55 changed in 44, was 54/42/32; `tools/ff5_port_check.py` picks 17 cases from any port; same weights; data ~88%, events 20 x ~65%) | **~45%** (~56% of the PR-combat scope) |
| **2026-12-13: + seeds made in game with no ROM (M5 B1-B4)** (Career Day's own generator in the game's Python, the ROM-free port = the ROM port file for file, a player plugin and zip; same weights; install 3 x ~80%, was ~50%: the start (B5) still the PR's) | **~46%** (~57% of the PR-combat scope) |
| **2026-12-13: + New Game at Career Day's start (M5 B5)** (kit PortStart + initialize_data from the port: the party starts on the world map by Tycoon and Career Day's intro event runs on the VM; same weights; install 3 x ~95%, events 20 x ~66%) | **~47%** (~58% of the PR-combat scope) |
| **2026-12-13: + world travel (0.1.1)** (the WarpShard on a kit item-event hook; the warp area hosted with its stars; worlds 1-3 reached in game; same weights; events 20 x ~70%) | **~48%** (~59% of the PR-combat scope) |
| **2026-12-18: re-measured at 0.1.15** (seed 12345 ported by main 165108a, kit ca1f6e3; same weights, engine and AI still 0 (the PR's combat). Data 20 x ~90%: 252 of 252 chests, 58 of 110 reward slots in PR scripts, 55 shops and 18 ability shops, 21 key items, the WarpShard; text 10 x ~63%: names, and 417 of the 566 lines the owned maps show (357 on the PR's keys, 60 the mod's own; 149 have none); events 20 x ~78%: 231 SNES maps on the VM, 1,552 routed triggers, 475 warps, 541 commands as PR ops, key item locks (5 of 8 spots block), EE/EF, the opening, native story flags and the scenes Career Day cuts; open: F2, ED's world 2 vehicles, 52 reward slots outside PR scripts, twin rooms not routed by story state (Tycoon's bit 0x2B); maps 10 x ~62%: PR maps of their own for SNES maps 13 and 510, 44 arrival points, no room for SNES map 83; menus 5 x ~30%: Track and the seed screen (Career Day's LR menu, re-equip and HP colour not ported); graphics and music 12 x ~25%: 11 of 22 songs and 7 of 20 sounds on PR ids, the warp area's backdrop; install 3 x 100%: seeds made in game, taken in live, re-ported in the background, the Deck's launcher. Code hooks: 15 ported, 4 partly, 14 not, as since 0.1.2) | **~54%** (~67% of the PR-combat scope) |
| **2026-12-26: re-measured for 0.1.19** (seed 12345, website base, ported by main 6d584f4, kit ccaba54; same weights, engine and AI still 0. The counts are offline, by the audit's own reader; what was played in the game says so. Data 20 x ~97%: 252 of 252 chests, 110 of 110 reward slots given (63 in PR scripts, the rest by the mod's own events), 55 shops and 18 ability shops, 21 key items, the start's gil and items; two shop entries have no PR row (ability shop id 6, one ware of shop 27), and the magic shops' own prices ($F80000) are not read: 69 of the 89 spells for sale on seed 20261213 cost the wrong amount. Text 10 x ~98%: all 598 lines the owned maps show have their text (532 on the PR's keys, 66 of our own or the mod's); new key items and the mod's lines are English only. Events 20 x ~97%: 256 SNES maps on the VM, 2,461 routed triggers and 575 step cells, 557 warps, 710 commands as PR ops; the 1,264 events a player can start hold 20,712 commands, of which 321 are left out with a reason (nearly all pictures only, 124 of them the party's figure) and 2 are warps of an event nothing starts; 566 triggers played in the game, 555 as on the SNES, the other 11 explained; the last fight won by auto battle, and the ending played to the title (seed 12345); all 10 key item locks with a trigger block. Maps 10 x ~98%: every map a player can get to has its room (one the mod owns has none, and no way leads there), 4 own maps, all but 1 warp on their SNES cell; the 181 ways into shared and own rooms all passed in the game. Menus 5 x ~90%: Track, the seed screen with 42 of the website's 50 options and the port's 2, a save list per seed, kept equipment and Optimal's exclusions; Four Job Mode's menu lock is missing. Graphics and music 12 x ~62%: 23 of 23 songs and 21 of 21 sounds, each room its SNES map's song (half the weight, as in the row above); of the other half about a quarter, a judgment: the own maps' backdrops, but no job palettes and none of the picture commands. Install 3 x 100%. Code hooks: 26 ported, 2 partly, 5 not, each with its reason) | **~73%** (~92% of the PR-combat scope) |
| **2026-12-27: 0.1.20** (not measured again; what changed since the row above: the magic shops' own prices are read, Four Job Mode's menu lock is in, nine step triggers that started nothing now do, among them the Fork Tower's clock, scenes that end aboard a vehicle leave the party on it, party changes as the SNES makes them; Track's In Reach and Hints pages, run tools and Archipelago are extras outside the scope) | ~73% or a little more |
| **2026-12-28: + the SNES side of "Battle rules"** (the other rows as on 12-26, not measured again. Engine 12 x ~80%: hit, evade, parry, damage, criticals and a weapon's states of every spell, weapon, command, item and monster attack that has a number or a chance, by the ROM's records and sums, and the SNES ATB; the remaster's still: how long states last, Chemist's and the Bard's long effects, Steal, Catch and Control. AI 8 x ~95%: 353 of 362 monsters on their ROM scripts, with the seed's changes; nine keep the remaster's, and a script's own songs and effects aren't played) | **~90%** |
| + FF V data reader and idmap (jobs, abilities, items, monsters, shops, names; reuses `snes_rip`, `snes_patch`, `snes_font`, `snes_pr_map`) | ~30–40% |
| + FF V event dialect (the about 170 rewritten events, locks, warps) on the VM | ~55–65% |
| Ceiling, as guessed on 2026-12-10: menu hooks and QoL menus the PR lacks stay hand-built | ~80–85% |

## Beta checklist (M5, 2026-12-13; CD ~45% -> ~51%, ~56% -> ~62% of the PR-combat scope; 16 of 16 items done, v0.1.2 out; v0.1.3 Track menu)

The robust-porter plan's M5 (`docs/porter-robust-plan.md`): a beta is a seed a player makes in the game, with no
ROM, then plays. Ordered by what blocks that. Done items name their proof.

| # | Item | State |
| --- | --- | --- |
| D1 | Data, chests, rewards, jobs/abilities, key items, shops, vehicles, event VM hosted, text/songs, SNES ATB, procs | done 12-10..12: `ff5-learn` 17/17 PASS on the fixture seed (PC) |
| D2 | Kit smoke on the FF V test copies | done 12-12: `smoke-cd@laptop`, `smoke-cd@deck` PASS (vanilla FF V: no Career Day port installed) |
| D3 | M3 formation sweep on the fixture seed (`kit.py gen-batch --game ff5 --kind formations`) | done 12-12: `g4a-cd` 62 cases; flakes cd-f440/cd-f571 (keep-alive gaps); FF V script-ended bosses not covered |
| B1 | Career Day's own generator makes a seed (no ROM, no asar, no pandas): `tools/cd_seed.py`, then the dev port of that seed | done 12-13: G1 golden 6/6, G2 0 errors; `cd-genseed@laptop` 17/17 PASS (ledger 01:38:51, `build/test_logs/20261213-013238_cd-genseed@laptop.json`; the chest-box case now picks a box the test party can hit) |
| B2 | ROM-free seed port: the base's tables the porter reads, shipped as data (the `wc_base.bin` way), so a seed ports without a ROM; parity with the ROM port | done 12-13: `data/cd_base.bin` (`tools/cd_basedata.py`, kit `snes_basedata.py`), `cd_basedata.py check` 7/7 seeds = the ROM port file for file; golden 6/6 after (`build/golden/check_m5_b2.out`) |
| B3 | The seed port runs in the game's embedded Python (kit `EmbeddedPython`; the porter's tools in the bundle); time on the Deck | done on the PC 12-13: `tools/cd_bundle.py --check`: the bundle's own Python, no ROM, seed + port 11.5 s, 363 files = the project's ROM port. Deck time not measured yet |
| B4 | A Career Day player mod: plugin on the kit's seed screen (Career Day's options, the SNES ATB seed option, the combat-rules flag), generator job, the seed's port applied at new game; a `modkit.json` entry and zip (MIT notice, no ROM or PR files) | done 12-13, but for the ATB and combat-rules options: `plugin/CareerDayPlugin` (`kit.py new-mod`; the kit's seed screen with 17 of the website's options (42 since 2026-12-24, and the port's ATB and combat rules: "Seed options" below), `tools/cd_flags_export.py`; `cd_seed.py --flags`), the seed library installs a seed's port over the CareerDay Magicite folder, taken at the next start (event host and Magicite read at start; no live switch then; since 0.1.7 a seed made at the title is taken in at once, and since 0.1.19 each seed has its own save list); `modkit.json` `cd`, zip 11 MB (no ROM, PR files or python.exe; MIT notice). Since 12-13 no ff5-disasm file ships: `data/cd_assets.json`, the port's own asset table (kit `snes_rip` `snes-asset-table-1`), replaces the 33 GPL-3 files, `cd_basedata.py check` still 7/7 byte-identical with a guard that refuses any disassembly file; the generator runs in the game's own Python (EmbeddedPython), so the zip has no python.exe (737 files). `cd-plugin@laptop` 3/3 PASS (ledger 01:50:16, `build/test_logs/20261213-014802_cd-plugin@laptop.json`): the zip's first start makes the game data, `cdgen` makes seed 20261213 in game in 16 s (same patch hash 552a28b2 as the PC), the next start hosts it |
| B5 | New game into Career Day's start (its opening, starting crystal/jobs, open world) on the PR | done 12-13 on a shared kit hook (user's choice): the porter finds the event a mod's New Game runs when it differs from vanilla's (`snes_event_common.start`: event $10 calls Career Day's $26; its first warp: SNES map 0 -> PR map 1 point 22) and writes it as the package's `start` plus the port's own `initialize_data` rows (INT_START_MAP_ID / INT_MAP_POINTIN); kit `Events/PortStart` runs that event on the VM once the start map is up, dropping the PR's reserved opening script. `cd-plugin@laptop` 4/4 PASS (ledger 02:34, build 79f5082d27db): the party stands outside Tycoon on the world map, Career Day's four intro lines play, its flags/items/party are set. Golden: only ff5-careerday-seed changed (event_vm.json `start`, initialize_data.csv), re-recorded 12-13 with that reason (`build/golden/check_m5_b5.out`) |
| B6 | Release batch `cd-*-gate` (generator -> seed -> new game -> the seed's formation sweep -> chests/shops/jobs) and a `cd` entry in `data/release_gates.json` | done 12-13: `build/batches/cd-0.1.0-gate.json` = cd-make (game data, a seed made in game), cd-play (hosted, New Game at the start) and a `smoke-cd` run on the installed seed (New Game start, two battles won, the menu): `cd-0.1.0-gate@laptop` 8/8 PASS (ledger 05:2x, build 90a87e93b4bc); `release_gate.py check --mod cd` PASS (gate + smoke; test_batch ledger lines now list their runs, so a gate batch's smoke run counts). Not in it yet: the seed's own formation sweep (the sweep pattern isn't required), chests/shops/jobs cases |
| B7 | Public repo and GitHub pre-release | done 12-13 (user's OK): https://github.com/thomasjteachey/ff5pr-career-day (`tools/cd_publish.py`: MIT + NOTICE with Career Day's MIT notice and Studio Big Bridge's credit; submodules kit = ffpr-kit `cd-0.1.0-pin` (PRs #32 + #33 until they merge) and Career Day's source; no `cd_base.bin`), pre-release v0.1.0 https://github.com/thomasjteachey/ff5pr-career-day/releases/tag/v0.1.0 (`release_gate.py release --prerelease`, the zip gated as itself); no Nexus page |
| B8 | World travel: the WarpShard (0.1.0 shipped without it: the party could never leave world 1) | done 12-13: the porter reads Career Day's item hooks from its bytes (`ff5_mod_code.item_events`: item $EE runs trigger list 29 after the menu, refused on 57 maps, kept) and makes it a PR item copied from the tent (content 1691, its name and description from the mod's text: "Warp between worlds. Useable in most locations"), owned from the start by the seed's own start event. Kit `Events/ItemEvents` (ffpr-kit PR #35, merged 6a1662c): the field item menu's request for the item's script (`FieldMap` `IMenuAccessor.RequestItemScript`) runs the item's VM entry; refused maps beep; the item goes back. The warp area (SNES map 510, no PR room) is hosted in Map_30061_6 (PR map 217, patch data `room_hosts`), its four stars added as NPC objects (entities 9000-9003). Golden: only ff5-careerday-seed changed, re-recorded 12-13 for the new item, script, function group, host room and package rows (`build/golden/record_cd_warpshard.out`) |
| B9 | G2 `mod-hooks`: every code hook Career Day installs is ported or a known limit | done 12-13: `tools/snes_hooks.py` finds 33 (25 JML/JSL + 8 event-command table entries); `data/port_check/mod_hooks/careerday.json` lists 8 ported (with the port output that shows each) and 25 not or partly ported, with reasons. The v0.1.0 port FAILS it (3 errors: the WarpShard hooks C0011F, C2BB02, C2BCB1 have no `item_events`); 0.1.1's passes. `tests/test_mod_hooks.py` 8 OK (a broken and a clean fixture). The release notes' Known limits come from it (`snes_hooks.py --limits`) |
| B10 | G8 route test: New Game -> WarpShard -> warp area -> worlds 1, 2, 3 | done 12-13: `data/route_tests/careerday.json` -> `tools/route_batch.py` -> run `cd-route` in `build/batches/cd-0.1.1-gate.json`. FAILS on the v0.1.0 zip (`cd-route-on-0.1.0@laptop` 0/5, 09:01: no item events) and PASSES on 0.1.1 (`cd-0.1.1-gate@laptop` 13/13, build cded58c8acc0, `build/test_logs/20261213-093141_cd-0.1.1-gate@spread.json`). Not in it: a key-item lock (Career Day's `KeyItemLockingHook` C0046C isn't ported: a known limit). Harness gap 8 narrowed, not fixed (docs/harness-gaps.md): route legs use the VM's warps |
| B11 | Key item locks (`KeyItemLockingHook` C0/046C): the spots whose trigger conditions the seed swaps | done 12-13 (kit PR #36): `ff5_mod_code.cond_overrides` reads the hook's map/cell compares and list ranges from its bytes (14 spots); `ff5_events.Rom` appends those lists and re-points the trigger (9 spots have an event trigger; package `cond_overrides`); F7 (facing) is now a state compare (`facing`, kit host). Route test legs `trench`, `lock-closed` (no key item bit 1BA: blocking event 244), `lock-open` (bit set: the lock lets the party through) PASS in `cd-0.1.2-gate@laptop` 18/18. 12-24: a lock cell with no PR trigger object is answered by the port itself (the kit's step cells: a room's `steps` rows, a `pass` trigger on a door of the remaster's there), so Big Bridge's door (316: 47,18) and the Phoenix Tower's (434: 15,22) block (played in the game, `data/audit/walker.json`). Big Bridge's second tower (316: 13,11) and the Solitary Shrine's entrance (387: 21,58) followed once their PR rooms were paired (kit `data/ff5_room_pairs.json`), so all 10 spots with a trigger answer. The same hook for NPCs (C0/2F9C: Odin, SNES map 280, talked to from (8,7)) is read the same way (`npc_overrides`): event 166, the fight, until flag D5 is set, then event 201. The Torna Canal list (map 40) reads empty in the base (its bytes sit 2 off the hook's range) |
| B12 | Ability and crystal shops sell abilities and jobs (ShopHook, shop award, ReindexShop prices, owned skip) | done 12-13 (kit PR #36): `ff5_mod_code.ability_shops` (shop kind byte $C0 = type 7, prices $F80200, jobs from $89); `port_shops` sells a stand-in PR item per reward (copy of item 1, no use, unsellable, the seed's price) and writes `KIT:redeem` after the shop's `KIT:shop`; kit `ShopRewards.cs` trades a bought stand-in for its ability (LearnAbility, whole party) or job (ReleasedJobs + each character). Gate run `cd-shop` (SNES shop 24's event, the shop window skipped: harness gap 10): job 14 released, ability 328 taught to 4, PASS |
| B13 | Event commands EE (warp flags) and EF (Rift tablets); CC | done 12-13: kit VM `bit_cases` (a command whose effect is a case list of bit writes; the VM's own `snes_map` quantity); Career Day's rules as catalogue data (`data/snes_patches.json` `careerday/warp-flags`: EE 3 cases, EF 20). Seen in the route test (`bitcase 300000 case 2` on each world warp). CC: nothing in this build reads its stored destination (menu_hook.asm's reader is commented out), so the VM's skip is the whole effect. EF's need for tablets is loaded for four maps only; on any other the mod compares with the map's own low byte, and the rules say so since 12-24 (event 255, on world map 1, asks for one tablet; `tests/test_cd.py` CdRiftTablets). Check A: 33 hooks, 15 ported (was 8), 18 limits (was 25) |

### Key item locks, ability shops, EE/EF (v0.1.2, 2026-12-13)

What 0.1.2 adds (checklist B11-B13) and how. Kit side: ffpr-kit PR #36 (porter readers + PrKit VM/host/harness); Career Day side: the rules in
`data/snes_patches.json` (`careerday/warp-flags`), the route test (`data/route_tests/careerday.json`), G2 rows (`data/port_check/mod_hooks/careerday.json`).

- **Locks.** The hook replaces `$23`/`$26` (the trigger's condition range in the table at `$F04000`) when the map (`$0AD6`) and cell (`$0AD8`: x low, y high) match. The
  porter reads each block (CMP map, CMP cell, LDA #start / STA $23, LDA #end / STA $26) and gives the spot's trigger the mod's list. A lock only works where the PR
  room has a trigger object on that cell (the router needs one): Steamship (210), Trench (414), Falls (422), Rift (476) and Torna Canal (40) do; since 2026-12-24 the port's own
  step cells answer on 316, 387 and 434 too (B11).
- **Shops.** PR shops sell contents, not abilities or jobs, so each reward is a stand-in item named after it. The swap happens when the shop closes (the next PR op
  after `KIT:shop`), so a headless test gives the stand-ins with `fixture give` and runs the shop's event with `kitshops off`.
- **EE / EF.** Read as data, not code: their handlers are short procedures over RAM flags; `bit_commands` writes them as ordered cases. EF's map test uses the
  VM's SNES map (the trigger's); EE runs after a world warp, where the VM's map is the destination.
- **Open:** the lock-open path into the Trench page event starts its boss (pack 62) whose fight doesn't end headless even with `endfight` (harness gap 18);
  the test sets the page bit so the key item case lets the party through without it. ED's world 2 vehicle writes and F2: done 12-24, below.
- **Released** 2026-12-13: https://github.com/thomasjteachey/ff5pr-career-day/releases/tag/v0.1.2 (pre-release; zip sha256 f5c72446..., 737 files, no exe/ROM;
  gate `build/test_logs/20261213-180146_cd-0.1.2-gate@laptop.json` 18/18, build e3e9804fdcef; kit main 2d7845b = PR #36; CD repo 77740ac). Check A: 8 -> 15 ported, 25 -> 18 limits.

### Track menu (v0.1.3, 2026-12-13)

Released: https://github.com/thomasjteachey/ff5pr-career-day/releases/tag/v0.1.3 (pre-release; zip sha256 f56a0756..., no exe/ROM; gate
`build/test_logs/20261213-201800_cd-0.1.3-gate@laptop.json` 21/21, build b10ae7123fba; kit main b8408a4 = PR #37; CD repo be03622).

- **Kit.** `Seeds/FieldMenuEntry` (a mod's field menu entries above Config, Last.* types), `SeedScreen.ShowPages` (the options screen as
  read-only pages; `ListText` for tests), `Events/PortTrack` (Progress, Key Items with their locks, Worlds, Checks from `track.json`, own row
  types so builds without `Seeds/` compile), `port_ff5.write_track` (key items and the lock spots testing their bits, either polarity;
  reward slots by PR area with a done rule: job released / content owned / ability chain learned; world maps). Career Day adds a Seed page.
- **Test.** `cd-track` in `build/batches/cd-0.1.3-gate.json`: `track menu` / `track open` / `track text`, the Red Mage slot's own event on
  the VM (089FD), the row dim after. Shots show the menu's Track entry only (harness-gaps 19: `shot` misses IMGUI).
- **Open:** 35 of 110 checks have no place (seed 12345, 2026-12-26; 48 of 109 at first): their reward event is called from
  another event ("Elsewhere"); the CD golden case re-recorded for track.json
  (`build/golden/record_cd_track.out`).

### Track tells no reward before it is taken (2026-12-26, port version 13)

- **The leak.** The Checks page listed every reward under its place from the start; the harness's `track text` prints the same rows. Two
  more: a check counted as taken once the party had its reward from anywhere (a shop's Potion told a check's Potion), and "?" with
  "gil and the like" told which checks hold gil.
- **Names.** `data/cd_checks.json` names each reward slot by its spot, the same in every seed, no two alike; the porter passes it on
  (`port_ff5.Port.check_names`, track.json "name"). A port without names numbers a place's checks ("Check 1").
- **Taken.** The event VM reports each reward command it runs (`SnesEventVm.Rewarded`), and the kit keeps the slots beside each save
  (sidecar `track`, `TrackRecord`): exact for a game begun with this version. An older save is read by story bits that only a slot's own
  events write (track.json "marks", `tools/ff5_track.py`): 95 of 110 slots have one, the others show "?" in such a save until
  they are taken.
- **Not a check:** after Exdeath in the second world the player picks one of three of the seed's key items (events 0x388, 0x325, 0x3C2).
  Their reward command names the slot the seed put that item in, so it would mark and reveal that check. `cd_checks.json` "copies" lists
  the events; track.json "copies" holds where their commands are.
- **For other readers** (`PrKit/Events/PortChecks.cs`): `Name`, `Taken`, `MayShowReward` are separate; `PortTrack.CheckTaken` fires as
  a check is taken.

### Track says which checks are in reach (2026-12-26, port version 14)

- **Whose rules.** The generator only places key items at 38 boss slots, and its `rewards.json` says what each takes, with a column per
  world lock. `tools/cd_track.py` reads that table for the seed's lock: the column without a lock is what the place takes, the rest is
  what its world takes. A slot the same event gives goes by the boss's rule (13 more).
- **What we add,** each with its reason in `cd_checks.json` and a test: crystals that lie past a boss with a rule ("behind", 19), and
  the twelve sealed weapons ("shares": the event code gives three picks for each Tablet laid down).
- **28 of 110 slots have no rule** (songs, townspeople's gifts, hidden rooms). Track says "no rule" and in which worlds the place is,
  and "needs ..." only when all of those are shut. Nothing is guessed from the map.
- **Worlds.** Open is the story bit itself (0x2D8 World 2, 0x2DA World 3), which the opening clears by the seed's lock, Adamantite sets
  and beating Exdeath in World 2 sets. With "End on Exdeath 1" and a lock, World 3 "stays shut".
- **Key items** count by their own story bit (it stays when a Tablet is used up; it is all "Start with key items" sets) or by the item
  itself. Tablets given at the start count as held, and the slots that give them are no checks.
- **Places.** A check's place now follows the events a trigger calls, not only the trigger's own: 35 of 110 had none ("Elsewhere"), now
  all have one. Three are named by hand ("places"), where the remaster's room belongs to another area.
- **For other readers:** `PortChecks.WayTo(check)` answers Open, Blocked (with what is missing) or Unknown.

### Track keeps the hints heard (2026-12-26, port version 15)

- **The hints.** With Hints on the generator writes fifteen lines over those of the people in its `hint_npc.csv`. `cd_checks.json` "hints"
  lists them by dialogue line (two of them have two such lines, one has three), with who they are and their SNES map; the porter adds what
  this seed has each say (track.json "hints"). A test compares them with every line of a seed that begins as a hint does.
- **Heard** means the player was shown one of those lines: by the event VM (`SnesEventVm.Said`), or by the remaster's own people and
  scripts. The mod didn't change some rooms, so their people stay the remaster's, and the port puts the mod's line on their message. Seven
  of the fifteen speak that way: Walse, Surgate, Regole, Moore, the two in the Phantom Village's pub, and Kelger in one scene. track.json
  names those messages ("keys"), and `PortTrack` listens where the game shows one. The first in-game run missed exactly these.
- The hint's number goes into the same sidecar as the checks taken ("heard"), so it is saved, loaded and dropped with that seed's own
  saves. Until then the page tells only how many there are.
- **All fifteen can be heard.** Tycoon's chancellor had nobody to stand for him: he comes to the SNES throne room (map 76) once his gift is
  taken, and the remaster's has no one there. The port gives him an object of its own (`must_hear` in the kit's `ff5_events.py`: an NPC
  with a hint to tell whom no room of the map has an object for). A test finds a speaker for each of the fifteen.
- A seed without hints has none in track.json, and Track has no Hints page.
- In the game (2026-12-26, batch `cd-track-hints`): all fifteen talked to and on the page, one saved and loaded back alone, and a new game
  of the same seed starts with none. So the Hints option lost its `partly` mark on the seed screen.

### Archipelago (2026-12-26)

The multiworld's world is a community one for the SNES game (junglechief87/arch_ffvcd 83.3, game name `Final Fantasy V
Career Day`). It has no license, so nothing of it is here: `tools/cd_room.py` was written from what a room's server says
and from the numbers a generated room holds. A location is 342000000 + the SNES address of the reward it stands for (366:
108 reward slots, 251 chests, and the seven bosses of the Rift that Career Day itself gives nothing for); an item is
352000000 + a number of the world's own list (506, all with a command here).

**A room's seed has no patch file.** The client joins, asks the server what every place holds (`LocationScouts`) and writes
the answer to a file; `cd_seed.py --ap FILE` runs Career Day's own generator with its items dealt by that file instead of
by chance, and the options the room decides (four jobs, world lock, trapped chests, goal). The rest of the pipeline is a
seed's as ever. `port/room.json` is what the plugin plays by: each place's check, each item's script commands.

**Checks** are the ones Track keeps (`Events/PortTrack.cs`), so a place needs no list of its own. Three kinds need help:

- another player's thing in a reward slot or chest: the port shows a line with its name and gives nothing;
- the Rift's seven bosses have no reward to replace: the plugin watches their story bit, and gives or sends;
- places a story bit closes for good (`GONE` in cd_room.py: the Tower of Walse, Castle Karnak, the Fire-Powered Ship, the Wind
  Shrine, Moore's forest, Fork Tower) are sent when it is set, their own items given by the plugin.

**A chest whose script gives the reward** (a job, an ability, a progressive reward, another player's thing) held content 0
up to 0.1.19, and its flag was never set: the game fails on a chest without a content, twice (its own line, then adding
the item), before it comes to the flag. Such a chest could be opened again on the next visit, and Track never counted it.
Found here because its check never reached the server. Since port version 16 it holds 0 gil and opens without the game's
line (`TreasureBox` operand 2 = 1); its script says what it gave.

**Items** go in with the port's own commands (`Events/PortGift.cs`), only while the party stands free in the field. How many
came is kept with the save, so an older save gets the later ones again. **The goal**: Exdeath (either world's) is the ending's
start in event 1749; the eight pianos are bits 188-18F.

`cdroom` in the harness runs a room's server in the game's own process, on this computer only; `cdroom serve sample` has the
bundle's `tools/ap_slot.py` make up a slot, so the check needs no Archipelago and no file. Batch: `cd-archipelago`.

### Menus and comforts (2026-12-24)

What the SNES mod adds outside its events and battles, and where the port has it. "Website" = one of the three
third-party patches of the site's "Extra patches" option (on by default; `careerday_website_base.sfc` has them byte for
byte, `careerday_base.sfc` has none).

| On the SNES | In the port |
| --- | --- |
| **L/R menu** (website, `ff5_lr_menu-1.0`): L/R changes the character in the job, ability, equipment, status and magic menus and turns the pages of the item, equipment, magic and shop lists | The remaster's own: its menus do all of it |
| **Re-equip** (website, `ff5_reequip`): after a job or ability change only what can no longer be worn comes off; the setting "Optimum / As is" puts the best on after a job change only | Kit `Ff5/KeepEquipment`: the Re-Equip setting's "Remove All" reads "Keep" and does that; "Optimal" stays, after a job change only |
| **Optimize** (website, `ff5_optimize`): Optimum never picks Excalipoor, Blood Sword, Lilith Rod, Thornlet, Bone Mail, Cursed Ring or the cursed shield $CE | Kit `KeepEquipment`'s list, Career Day's ids in `CdComfort`; the shield isn't in the remaster |
| **Jobs and Abilities from the start** (the SNES menu, $C2/B2A0: open once any job but Freelancer is released, which the seed's first job does) | Kit `Ff5/JobMenu`. The remaster waits for a flag only its own Wind Crystal scene sets, so until 2026-12-25 both rows stayed grey for the whole game |
| **HP colour** (`ff5_hp_color`: battle HP grey at 0, yellow at 1/8 or less) | Not in Career Day: its author left the patch out (commented out in `server.py` and `all_patches.asm`; no base has its bytes) |
| **World map speed** (C0CBBE, C0106E): B runs at twice the walk; vehicles go twice their old speed, and B slows them to a quarter of that (the airship to an eighth) | Kit `WorldTravel` with Career Day's numbers in `CdComfort`, on top of the remaster's own speeds; config `[Travel] WorldMapSpeeds`. The remaster ignores the dash button there |
| No names on the SNES's map | Ours (the user, 2026-12-28): the remaster's world maps name every place from the start, not after the first visit or, for the ships, a part of the story. Kit `MapPlaces` (no story flag set) also gives world 3 its own map: the remaster picks it by story flags a seed never sets, so it showed world 2's; `CdMapPlaces` leaves out the five points a seed has no way to: the Fire-Powered Ship at Crescent (twice), the Deserted Island and world 3's Guardian Tree (twice). Harness `mapplaces`, batch `cd-known-places` |
| **Town and dungeon speed** (C0123E): everyone runs with B | The remaster's own: the dash button, or Default Speed |
| **Encounter switch** (C0CAB2), **walk speeds hidden in the config** (C2FBE9), **L+R+Select ends a battle** (C116E6) | The remaster's own switch; no such list there; combat stays the remaster's |

Checked in the game on 2026-12-25 (seed 12345): Optimal and Keep after a job change, an ability change (Equip Swords set, then
removed), each choice's help line, L/R in the magic, equipment, job, ability and status menus, paging in the item and ability
lists; speeds on foot 1.2 -> 2.4 (Default Speed on Run: the button walks), chocobos and the wind drake 1.8 -> 3.6 (0.9 held),
the ship 2.4 -> 4.8 (1.2 held), the airship 4 -> 8 (1 held). On 2026-12-26: the submarine 2.4 -> 4.8, boarded from the shore, under the sea and up again, and a
scene's own moves at the scene's speed with the button held. Not checked: the shop lists.

## Test bed (built 2026-12-10)

Built by `tools/ff5_careerday_base.py` with our own IPS code (`snes_patch`, run isolated);
nothing from their repo was run.
The script follows `CareerDayifier.py`: give the ROM a 512-byte header, apply `rpge.ips`, take the
header off, then apply the base patch. **Career Day's base patch counts the header too** (its offsets are
for a headered ROM; Project Demi's aren't), so `snes_patch.load` applies it on a headered image and drops
the header after (fixed 2026-12-11: until then every Career Day write sat 512 bytes late, and the first
ports read that shifted image).

| File | Size | CRC32 | What it is |
| --- | ---: | --- | --- |
| `build/ff5/Final Fantasy V (Japan).sfc` | 2 MB | `c1bc267d` | The user's Japanese ROM (dev only) |
| `build/ff5/ffv_rpge.sfc` | 2.5 MB | `17444605` | JP + RPGe 1.1: the vanilla baseline |
| `build/ff5/ffv_demi.sfc` | 4 MB | `6b76a343` | + `ffv_projectdemi_vanilla.ips` (Project Demi alone) |
| `build/career-day/careerday_base.sfc` | 4 MB | `66a098ce` | + `ffv_careerday.ips` (the Career Day base, before a seed) |

Two checks that the base is right now: Career Day's own asm source (`projects/career_day/asm`, read by the
kit's `snes_asm` with the site's flags) agrees with it in 96.6% of its 157,617 data bytes (the rest are tables
each seed fills: rewards, crystals, progressive tables), and the seed ROM in their repo
(`utilities/CareerDayPatcher/CareerDay-6477790.smc`) differs from it in 3,525 bytes, one seed's patch (85,385
against the shifted image).

### What the base changes (measured)

Career Day's base differs from Project Demi in **34,413 bytes** (re-measured 2026-12-11 on the corrected
image; the first count, 84,210, was the shifted one). By bank (HiROM, `$C0` + file bank), each bank named
after the asm files that `org` into it:

| Banks | Bytes | What | Kit path |
| --- | ---: | --- | --- |
| `$F0`, `$F9` | 10,782 | New event scripts in expanded banks (`open_world`, key-item locks, warps, Bal guard, Phoenix Tower, Exdeath) | Event VM (the reader must follow pointers into expanded banks) |
| `$C8`–`$C9` | 8,927 | Event scripts rewritten in place (world1–3, locks, Kuzar, Guido, cutscenes) | Event VM, FF V dialect |
| `$D8` | 7,391 | Key-item locks | To read |
| `$F8` | 3,237 | Shop prices, progressive ability and magic tables | Data reader |
| `$E1`–`$E2` | 1,341 | New text (beginner house tutorial, open-world lines) | Text |
| `$D3` | 1,263 | Colours (job palettes) | Graphics |
| `$E7` | 431 | Name and description tables for chests, shops, abilities, key items, destinations | Text / data reader |
| `$C0`–`$C2`, `$CE`, `$D0`–`$D1`, others | 1,041 | Code hooks (LR menu, walk speed, new event commands, utilities), a few table rows | Engine or plugin rules |

**About 57% of Career Day's own change is event script** (more if the `$D8` locks are event data), still
the largest part and the key step. Project Demi itself (abbreviated cutscenes, recovery, balancing) changes 55,434 bytes of
the RPGe baseline's 2.5 MB. Of those, 47,885 bytes (86%) are events in `$C8`–`$C9`. Demi also adds
1.5 MB of new banks. A port of Career Day carries Demi's changes too, since Demi is its base.

## FF V reader (started 2026-12-10)

| Piece | What it does | Status |
| --- | --- | --- |
| `snes_rip.RipList` (kit, any game) | Reads the newer disassemblies' asset lists (`tools/rip_list_<lang>.json`, `src/text/*.json`, `tools/char_table`): data asset spans, fixed-size names, pointer-table text (2-byte + offset, or 3-byte absolute), parameter codes | Done; FF IV's `Rip` format unchanged |
| `ff5snes.py` | FF V's tables on the RPGe ROM (or a mod on it): items with prices (`base x 10^n`), spells (names: magic, then RPGe's long attack names), monsters (`MonsterStats`), formations (`EncounterInfo`, boss half), shops, chests (gil, spell, item, battle), jobs and their abilities, starting party, level tables. Layouts from the disassembly's structs (`src/battle/battle_ram.inc`) and the field and menu code | Done |
| `ff5_idmap.py` -> `data/ff5_idmap.json` | SNES ids -> PR rows | Items 221 of 237, spells 219 of the 242 real ones (none known wrong), monsters 364 of 383, jobs 22 of 22, shops 57 of 64 |
| `snes_pr_map.match_runs` (kit, any game) | Places a table the PR keeps in the SNES order in runs, each with its own shift: every record votes for the shifts its name matches, takes the one its neighbours agree on, and a run doesn't spill past its end | Done (2026-12-11) |
| `snes_port.SnesPort` (kit, any game) | The game-free half of a blind porter: fitted conversions, the generic row porter, sell prices, shops, the report. `port_ff4.py` now runs on it (Ultima's port byte-identical before and after) | Done (2026-12-11) |
| `port_ff5.py`, `kit.py port --game ff5` | Weapons, armor and items (stats, prices), spells (MP), monsters (stats, attack count, elements, status immunities, kind, starting statuses, EXP, gil, steals, drops, names, a borrowed picture; the PR's copies for later forms too), formations (monsters, can't-run, AP, music, the background of the place it is fought in), shops, chests (contents, monster-in-a-box battles, boxes made and unmade), item and spell names | Done (2026-12-11) |
| `tests/test_ff5.py` | Token rules, prices, synthetic names, the RPGe ROM's tables, the map's anchors, a synthetic mod ported | 11 tests pass |

What the matching found:

- **Spells 0–86** (spellblade, white, black, time, summons): PR ability = SNES id + 90, found by vote over MP
  costs and names (all 87 agree on MP). RPGe's names differ from the PR's (Ice/Blizzard, Psych/Osmose,
  Drag/Speed, Shoat/Catoblepas), so the shift decides, not the name.
- **Spells 87 and up** move in blocks: summon effects + 82 (Chocobo Kick -> 177 ... Gungnir -> 193), dances
  + 431, blue magic and monster attacks + 253 (Condemn -> 383 ... Demon's Eye -> 488). The run vote places
  them; the songs (+ 108, only Requiem's name agrees) and a few one-off moves stay unmatched rather than
  guessed.
- **Monsters**: PR = SNES + 1 through the regular half (row 1 is Goblin; FF V keeps no blank row 1, unlike IV
  and VI); among the bosses it shifts to + 24/+ 25 because the PR adds rows.
- **Monster items**: rare steal, common steal, common drop, rare drop = the PR's steal 2, steal 1, drop 1, drop 2.
- **Formations**: PR party = SNES battle + 1 (447 of 510 hold the same monsters; the rest differ by
  unmatched monsters). AP converts 1:1, music by a table of 7 values, can't-run (flee $80) to `not_escape`.
- **Jobs** by name and stats (SNES order: strength, agility, vitality, magic).

First ports (2026-12-11):

| ROM | What the porter found |
| --- | --- |
| RPGe (vanilla) | Nothing changed, nothing written (the self-check) |
| Project Demi | No data table changes (its changes are events: abbreviated cut scenes) |
| Career Day base | One monster and one formation (re-ported 2026-12-11 on the corrected image: the first port's list, Break's MP, renamed spells, a rebuilt Gilgamesh and the rest, came from the shifted one). Its tables come from each seed's patch |
| Career Day seed 6477790 (their repo's seed ROM, as a patch on the base: `seed-6477790.asm`) | 90 monsters, 55 shops, 16 weapons, armor and items; 17 skipped: 16 shops sell spells 84-126 the id map hasn't placed (the unmatched runs: songs and a few one-offs), and shop 50 has no PR product group |

Next:

- ~~The FF V event dialect on the kit event VM~~: packaged (2026-12-11), see "The FF V event dialect" below.
- Jobs/abilities. ~~Chests~~ done (2026-12-11), see "Chests" below.
- ~~A seed's patch (`org`/`db` writes) read into the same records, for the in-menu generator.~~ Done
  (2026-12-11), see "A seed's patch" below.

## A seed's patch (2026-12-11)

How a seed is made, read off their code: the website (`bigbridge-web/careerdayapi/server.py`) assembles the
whole base, `career_day/asm/all_patches.asm`, with about 20 `--define` flags from the seed's options
(`fourjobmode`, `progressive`, `world_lock`, `free_tablets` ...), then applies the seed's patch (the
generator's `org`/`db` text, no instructions). The offline patcher (`CareerDayifier.py`) applies the prebuilt
`ffv_careerday.ips` instead, then the seed's patch.

The kit reads both without asar:

- `tools/snes_asm.py`: an asar source's data writes (org, db/dw/dl/dd, labels, !defines, if/elseif/else,
  incsrc, pad/fill, base, skip, pushpc); 65816 instructions are sized, not encoded, so labels after code land
  right. All 247 Career Day files read without a problem.
- `snes_patch.load(seed.asm, rpge, base=..., defines=...)`; on the command line
  `kit.py port --game ff5 seed.asm --base build/career-day/careerday_base.sfc` (or `--base` the asm source with
  `--define` flags, which gives the base's data with the seed's options, without its code).

Checked on their repo's seed ROM written as a patch (`build/career-day-seed/seed-6477790.asm`, 670 runs): the
base plus the patch gives the seed ROM byte for byte, and it ports. Where the seed's 3,525 changed bytes go:

| Bytes | Where | Porter |
| ---: | --- | --- |
| 1,181 | Monster stats (732), shops (403), prices (44), monster items, a formation | Read |
| 661 | Dialogue (`dlg_en`): hints, reward lines | Text step |
| 405 | Chests (`treasure_prop`) | Read (2026-12-11): with the row above, 1,586 bytes (45%) |
| 108 | Event battles (`event_battle_grp`: which boss an event starts) | Events |
| 162 | Monster AI scripts | Read (2026-12-28), for the SNES side of "Battle rules" |
| 1,007 | Career Day's own tables (`$C0` 222: the reward slots; `$F0`/`$F8` 773: option-dependent code, since their seed ROM was built with other options than the prebuilt base, and hint text) | Reward slots read (2026-12-11, "Rewards" below) |

For the in-menu generator the base's data is ported once per option set that changes it (the flags mostly
switch code, not data: four option combinations gave the same data bytes), and each seed's patch is mapped
in game through the same records.

### Chests (2026-12-11)

`port_ff5.port_chests` on the kit's `tools/pr_chests.py`, which FF VI's `port_chests.py` now runs on too (its
layout matcher moved there unchanged; WC's chest tests pass):

- **Where a SNES chest is in the PR.** The PR keeps chests as map entities (`action_id` 6: `content_id`,
  `content_num`, `flag_id`, `script_id`) with its own flag numbers and map layout, so they are matched by
  layout: per SNES map and PR room the offset most chests with the same contents agree on (FF V's is
  usually 16 px down). Layout alone placed 251 of 252 and put a few wrong: two chests with the same contents
  can swap (216 and 247, 33 and 197), and a room the PR re-laid out (SNES map 426, PR `Map_30521_8`; maps
  158-161 and 207-209 in `Map_30151`) has no offset to vote. FF V's PR numbers chest flags in the SNES order
  (flag = chest + a run's offset, reordered a little inside a map), so `pr_chests.flag_order` repairs them: a
  chest whose flag sits more than 4 off its neighbours' takes the one flag with its contents that fits, if
  that one is free or held by another such chest, repeated until nothing moves; an unmatched chest then
  takes the only free PR chest with its contents. 17 chests move; all 252 match. 5 PR chests stay unclaimed
  (flag 49 in `Map_20190`, 79 in `Map_30151_5`, 146 in `Map_30400`/`30420`/`30430`): no SNES chest has their
  contents near their flags.
- **Contents.** Gil is content 1 with the amount; items and spells their content row (the id map's). Copies of
  a chest (a place's two versions) share its flag and all change. Gil to an item or back changes the
  "obtained" line too (`T000n_03_01` gil, `T000n_01_01` the rest).
- **Monster-in-a-box.** The SNES fights event battle `$40 | flags & $3F` (`event_battle_grp`: the first
  battle 3 times in 4, else the second), then gives the reward. The PR's box is a room script:
  `Msg` "monster!", `Encount [party, other party or 0]` naming an after-battle script whose `TreasureBox
  [entity_id, 1]` opens the chest. A changed battle sets the `Encount` parties (SNES battle + 1). A chest the
  seed makes a box gets a copy of a vanilla box's two scripts (`sc_prkit_box_<room>_<obj>`), listed in
  `script.csv` and the room's `package.json`, and an `entity_id` (a plain chest may have 0; it takes the
  room's next free one: the after-battle script finds the chest by it). A box the seed makes plain loses its
  `script_id`.

Seed 6477790: 246 of the 252 chests change (267 PR entities in 137 map files), 10 box battles change, 20
entities become boxes (15 chests), 16 stop being boxes; nothing skipped. RPGe's self-check
changes nothing. Tests: `tests/test_ff5.py` (a chest made gil, a chest made a box, a box made plain),
`tests/test_pr_chests.py`; in game: case `ff5-chest-box` of `build/batches/ff5-learn.json` (`tools/ff5_port_check.py`
picks one of the port's own boxes; it was a synthetic port's until 2026-12-11).

**In game: PASS (2026-12-11).** A plain chest made a box (map 59, `Map_20041_5`): the box script starts, the battle is
won, then the chest gives the seed's item; saves unchanged. It had failed because the room never finished loading
after the warp (the harness's `warp` was fine: map 31 loaded): the kit's Magicite writer keyed the new box scripts
by their bare names, and the game asks for a new room asset by the name its package lists (`Map_20041_5/sc_...`),
so the load waited forever. `prkit/magicite.new_asset_key` now gives a new room asset that key (FF VI's porters
use the same writer); the after-battle script also gets its own `script.csv` row, as vanilla's boxes have. The
harness gained `mapload [pump]` (whether the room's load finished, its tasks) for the next stuck load.

### Rewards (2026-12-11)

Career Day gives every reward as a (type, id) pair: `$40` item, `$20` magic, `$50` job (crystal id = the SNES job),
`$60` ability (the learned-ability index), `$30` key item, `$0n` gil, bit 7 a monster box. Chests keep the pair in
the chest table's flags and value bytes; events read theirs from a table of slots at `$C0FAB2` (109 slots:
`rewards.csv`, `rewards_key_items.csv`). Neither the base nor a seed changes the job tables themselves (stats,
commands, ability lists, ABP): Career Day's jobs and abilities are rewards.

- **Recognised, not named.** The chest hook (`C0/0E3A` -> `ChestHook1`) is a patch catalogue entry
  (`data/snes_patches.json` `careerday/chest-reward-types`, base `ff5`) whose data gives the reward codes;
  `port_ff5` scans the mod against the catalogue's FF V entries, so a ROM without the hook (RPGe) reads the game's
  own way. The slots are read from the mod's bytes since 2026-12-11 ("Facts from the ROM" below); `data/career_day.json`,
  made from Career Day's MIT tables by `tools/career_day_data.py`, is only the tests' cross-check now.
- **The PR's side.** Jobs open by name: `SysCall "ジョブ開放：<job>"` (one per job; the Wind Crystal's six in
  `sc_e_0017_9`, no message of their own); items, key items and spells by `GetItem [content, n]`. Abilities are
  content too (type 4 supports, type 7 commands; `learning.csv` lists each job's in the SNES order, so the job
  lists map them: `ff5snes.learned_index` / `Port.content_of_ability`), but no script command teaches one.
- **Chests** read the codes (`ff5snes.Game.chests(codes)`): the seed's 37 magic chests port as content; its 24
  ability and 8 job chests are skipped with a note (before this they'd have been read as items), and so are key items.
- **Event slots** (`port_rewards`): each slot's vanilla reward is found in the PR's scripts (`sc_e_`, `sc_npc_`, `sc_t_`:
  the job's SysCall, a GetItem with that content and count) or as a map chest no SNES chest claimed (Bal Castle's
  moat); a reward vanilla gives in several places goes to the one beside its slot's companions. The seed's reward
  replaces the command. Seed 6477790: 54 of 109 slots found, 42 changed in 32 scripts. The rest: 38 key-item slots
  (Career Day's bosses drop them: its own events), 11 ability rewards (`KIT:learn` below), songs (the id map doesn't
  place spells 89+), Holy and Flare (no GetItem or chest has them), Cabins and potions vanilla gives in more than one
  place.
- **Caveat: the progressive option.** With `progressive_rewards`, a magic or ability id is a progression slot
  (`$F80400`/`$F80600`), resolved at run time to the first spell or ability of its chain the party lacks. The seed
  patch doesn't say which mode made it; the port reads ids as fixed rewards. (Corrected 2026-12-11: our base is
  progressive and the port now reads chains: "Job chests and progressive rewards" below.)

### Abilities: `KIT:learn` (2026-12-11)

- **How the PR keeps abilities (probed in game).** FF V's PR has no per-ability learning: a character's jobs are
  `OwnedJobData` (id, level, proficiency), and the learning table (`learning.csv`: job, level, content) says which
  level of which job teaches what. `OwnedCharacterData.LearningAbilitys` and `OwnedCharacterClient.LearningAbility`
  are the level-up list of the games without jobs: on FF V it answers "no" for content, learning-row and ability ids
  alike and the list stays empty, and an ability's content given as an item adds nothing.
- **The kit's command** (`PrKit/LearnAbility.cs`, any game; FeatureHost enables it): `SysCall "KIT:learn <content> ..."`
  teaches every owned character those abilities by content id. The kit keeps the taught list per character in a save
  sidecar (`learned`). Harness: `learned` (the taught lists, the ability screen's last drawn list, the equipped slots);
  `fixture abilities` reads `LearningAbilitys`.
- **The ability screen (FF V, `PrKit/Ff5/TaughtAbilities.cs`, 2026-12-11).** FF V answers "learned?" from job levels in
  `Serial.FF5.Management.JobInfomationData`: its `GetLearnedAbilityAllIds` / `GetLearnedJobAbilitys` lists (what the
  screen's list shows; the passive bonuses read them too) and `CanEquipped`. Postfixes add the taught contents to those
  answers, so the list offers them. Choosing one still fails: the list's confirm (`AbilityChangeController`'s
  `SelectListInit` callback, index into `allEquips`) refuses it on a job-level test of its own (the row carries no job
  or level: `911@0:0`). So for a taught row the kit sets it itself (the base's `ChangeAbility(row, slot)`, the slot from
  `SelectCommand`, then the game's `Changed` state) and skips the refusal. Nothing goes into the save's job data; the
  equipped slots are the game's own. FF V's characters have no `OwnedAbilityList` entries for job abilities (empty).
  Not checked yet: an equipped taught ability used in battle; the touch screen (`Serial.FF5.UI.Touch`).
- **The porter** (`port_ff5`): an ability reward ($60, the learned-ability index -> content through the job lists)
  becomes `KIT:learn <content>` in reward slots and the event VM's PR ops (`reward_command`). An ability chest holds
  the ability's content (the "obtained" line names it; no item is added) and gets its own script: `KIT:learn`, then
  `TreasureBox` (`new_reward_chest`; a box with an ability reward teaches after its battle). The room-script writing
  boxes and reward chests share is `chest_scripts`.
- Seed 6477790: 21 ability chests ported (`reward chests`), event PR ops 60 -> 69, reward slots changed 42 -> 50.
  Still skipped: 10 job chests (no content and no line of their own yet: a job's SysCall shows nothing), and the
  abilities no vanilla job teaches (learned indices 3, 4, 37, 47: 4 chests; 55: one slot; 3 PR ops): the innate
  commands' contents aren't mapped yet. (Both fixed 2026-12-11: they were progression slots; see "Job chests and
  progressive rewards".)
- **In game: PASS (2026-12-11)**, request `ff5-learn` in `build/batches/ff5-learn.json` (then `build/ff5_learn_test/fixture.py`, now `tools/ff5_port_check.py`:
  the seed ported whole; save 21 with job 2 released and the Wind Crystal's `ScenarioFlag1` 16 set, which turns the
  menu's Jobs and Abilities on): Career Day's ability chest in `Map_20010` (content 911, job 12 level 1) opened through
  its script runs `KIT:learn`: Bartz is taught 911 and no item is added. On the ability screen (shots in
  `build/shots/ff5_learn/`) a Thief with no Bard level is offered Hide (911, Bard level 1) and sets it in the first
  ability slot (`learned`: `1 equips [885,911,0]`).

Next for rewards: a taught ability in battle, job chests (a line of their own), the innate
commands' contents, and the progressive chains.

## The FF V event dialect (2026-12-11)

`tools/ff5_events.py` is FF V's front end for the kit's SNES event VM (`plugin/PrKit/Events`), on the FF IV
front end's model; `port_ff5.port_events` runs it in every port (`kit.py port --game ff5`) and writes
`event_vm.json` + `event_dialect.json` beside the port when the mod changes any event.

- **Dialect** (`data/snes_event_dialect_ff5.json`): the disassembly has no script encoding, so each command's size
  comes from its handler in `src/field/field-main.asm` (the first `IncEventPtrN` / `AddEventPtr` it reaches;
  `check_dialect` re-reads them and a test keeps them equal). Shapes new to the VM, all game-free data rows:
  00-6F party actions and 80-9F two-byte object actions (`operand_actions`), C7/CE/CF blocks, CD calls an event
  by index (arg kind `e`), F0 yes/no whose "no" skips 4 bytes (`no_skip`), F1 random forward jump
  (`random_skip`, `stride`), F3/F4 tile blocks sized by nibbles (`tiles_nib`).
- **Conditions**: trigger lists (`EventCond`) and NPC scripts (cases up to F0, then the NPC's own line list for A0).
  Event flags are VM bits 0-511, NPC flags 512-1535 (an NPC shows while its flag is set); a RAM test of one of
  those bits is that bit. The other RAM tests (vehicle, gil, positions) are state compares the host reads ("RAM compares"
  below); none is unread since 2026-12-24.
- **A mod's tables and commands**: tables are found where the field code reads them (`snes_event_common.relocated`):
  Career Day moved the event conditions to `$F04000`. A changed handler in the command table gets a row:
  Career Day's eight (CC destination, DE reward slot, DF reward line, EC jobs, ED conditional vehicle, EE/EF warp
  flags and tablets, F2 name check) by code; any other that jumps straight to `IncEventPtrN` as an N-byte command.
- **Package**: FF V's events reach each other only by index and branch only forward by length, so every event's
  body is copied into one code blob (`snes_event_common.pack`), wherever the ROM keeps it (Career Day's new ones
  are in `$F9`). PR rooms from `snes_tile_alignment_ff5.json`; warps (E0/E1/E3) to PR arrival points; event battles
  through `event_battle_grp` to PR parties; PR ops for commands the host lacks: C6 (a job's SysCall), AC (a spell's
  GetItem), and the mod's reward command (catalogue `careerday/chest-reward-types`, data `reward_command: DE`):
  the seed's reward in that slot as the PR's own command.
- **Checks**: RPGe walks 1,922 event bodies with no unknown command and owns no map (the self-check); the
  Career Day base owns 222 SNES maps (697 routed triggers, 325 warps). `Events.Tests sweep` runs every event
  of a package offline: all 1,939 of RPGe's and of Career Day's end, none fail. Seed 6477790: 60 commands become PR
  ops; 12 ability rewards had no PR command then (`KIT:learn` below gives them). Tests: `tests/test_ff5.py` (EventDialectTest, EventsTest,
  RewardsTest.test_event_rewards).

**In game (2026-12-11).** No FF V port had shipped its package: `port_ff5.run` wrote `event_vm.json` before the Magicite
writer cleared the folder (FF IV's porter writes it after; fixed). With it installed, Extra Options (FF V build) hosts
the VM for the port (`snesev host`: 222 owned SNES maps, routing on), and an owned room's object runs its SNES event
through the router: NPC 4 of SNES map 189 (PR room 124, `Map_20101_1`), whose event plays a song and has no line;
the request `ff5-vm-event` in `build/batches/ff5-learn.json`. (The package had no song table then; it has since the
same day: "Text and songs" below.) To pick such events, `Events.Tests sweep <dialect> <package> --plain N`
lists events that end with no line, question or unsupported command.

### Text and songs (2026-12-11)

The base's English is RPGe's and isn't shipped: a line the mod left as it was shows the PR's own translation, and only
the lines the mod wrote carry text.

- **Line map** (`tools/ff5_line_map.py` -> `data/ff5_line_map.json`, on the shared core `tools/snes_line_map.py`, which
  FF IV's `ff4_line_map.py` uses too), through the Japanese since 2026-12-24 (`tools/snes_line_map_ja.py`): a line keeps
  its number in the Japanese ROM, RPGe's and every mod's, and the PR's Japanese follows the Super Famicom's nearly
  character for character. The ROM's characters are learned from the PR's `story_mes_ja` (starting from the lines the
  English pairs), and each line gets the run of one scene's PR keys that says the same; the English only settles a tie
  or a short line. All 2,160 lines are told: 2,109 by PR keys, 51 in our own words (lines the PR dropped or merged).
  Matching by English alone had tied 1,184, about 70 of those Career Day shows to the wrong line. The maintainer's
  build needs the Japanese ROM (`FF5_JP_ROM`, or beside RPGe's); lines settled by hand are in
  `data/ff5_line_choices.json`. A line id's bit 15 is the window's place: the dialect's `dialog_mask` is 0x7FFF.
- **Porter** (`port_ff5.port_dialogue`, `dialog_rows`): the package's dialogue rows give a vanilla line the PR's keys (or
  our words) and a line the mod wrote its own text (`ff5_line_map.pr_text`: pages `<P>`, `(BARTZ)` for the hero, RPGe's
  quote marks, 0x96 as a space). A line that is RPGe's with a name changed ("the Walse Tower") counts as vanilla's
  (`snes_line_map.reworded`), one that says another vanilla line gets that line's keys (`moved`), and one whose text
  another line ran over isn't the mod's. The mod's changed lines outside the VM-owned maps go on the PR's story keys of
  their vanilla lines.
- **Lines pointed at another's text (2026-12-28).** Career Day points four lines at the text of another, where a seed with
  hints writes one that people in two worlds tell: 1241 (Kelgar) and 2034 (the man outside his house) at 1242, 1868 (Zokk)
  at 262, 2006 (the wizard in Mua) at 2005. The game reads the text by those pointers (C0/2D48, table E0/13F0), so the port
  gives such a line what the other one says (`snes_line_map.pointed`, `follow`): the hint, or the vanilla line's PR keys. It
  needs no text. Before, a seed without hints made in the game (no ROM) kept the old line of the first three: the text there
  is vanilla's, which the base data carries empty, and an empty line read as unchanged. 2006 was settled by hand, which hid
  the wizard's hint in World 3 in every seed with hints. `cd_basedata.py check` now has a seed without hints (`PLAIN_SEED`).
- **RPGe's wording isn't shipped**: lines Career Day gave a new meaning but left mostly in RPGe's words are told in ours
  (`data/cd_dialogue.json`); the base data files are zeroed of them and of the ends of longer lines under shorter ones
  (`cd_basedata.not_ours`, `snes_basedata.zero_shared`). The kit's `data/ff5_wording.bin` holds hashes of RPGe's word
  runs: the audit's `lint/wording` checks each seed port with it, `cd_basedata.verify` the base data a bundle ships.
- **Counts** (the audit's 8 seeds, 773 lines shown by the owned maps and the events they reach): before, 458 by PR keys,
  68 with text and 247 with none; now 695, 78 and 0.
- **Songs and sounds** (`tools/ff5_song_map.py` -> `data/ff5_song_map.json`, shared core `tools/snes_song_map.py`):
  the kit's checked tables decide (`SONGS`, `SOUNDS`; what the remaster's script of the same scene plays at the same
  place, else the recorded sound itself); map songs (byte 25 of MapProp), events and scenes still vote, for the ids
  nobody checked. 69 songs and 54 sounds (43 and 19 before 2026-12-24). Song 11 is silence; 45 is birds and insects at
  night, which the PR plays on its ambient channel. The audit's 8 seeds: every song, sound and sound-driver command the
  mod's reachable events and owned maps play has its PR piece (before: 18 songs, 25 sounds and 2 kinds of D0 had
  none), and `lint/audio` keeps it so. Songs 3E and 46 have none; no Career Day event or owned map plays them.
- **Room songs (2026-12-24):** an owned room plays its SNES map's song (the package's `maps[].song`), unless the event
  that brought the party there set flag 1FE, as the SNES map load does. The PR's rooms go by their own row or by a load
  script that reads the PR's story flags: 45 owned maps differ from their row (`PrKit/Events/SnesRoomSong.cs`).
- **In game: PASS (2026-12-11)**, requests `ff5-vm-event` and `ff5-vm-line` in `build/batches/ff5-learn.json`: a Tule
  NPC (SNES map 32, PR room 30) routed to the VM says its own line 212 as the PR's `N102_C00_030_01_01` ("The beast in
  the canal..."); the host's trace now names the text each line shows (`msg <key>=<text>`).
- Tests: the kit's `tests/test_ff5.py` LineMapTest, SongMapTest, RewardsTest.test_dialogue, `tests/test_snes_line_map.py`;
  `tests/test_cd.py` CdDialogue.

### Twin maps (2026-12-11)

127 of the 222 maps Career Day owns had no aligned PR room (`data/snes_tile_alignment_ff5.json` ties each PR room to
one SNES map), so their triggers and NPCs couldn't reach the VM, and 109 of the 182 lines then without text were theirs.
Most are twins: FF V keeps one place under several map numbers (before and after a story event), and the PR keeps it
as one room with story layouts. `tools/snes_map_twins.py` (shared) gives such a map the rooms of the aligned maps with
the same layout key, at the same offset, as copy rooms; FF V's keys come from the map properties
(`ff5_events.layout_keys`: bg1 + bg2 layouts + tileset, then bg1 alone), and `ff5_events.alignment()` adds them
(`alignment(twins=False)` is the tile alignment alone). Where the twins' rooms are in several PR places (a reused
interior), the place a neighbouring map (by exits) is aligned to decides; with none, the map stays without a room.
The router already tells several SNES maps in one PR room apart (the exits the party came through, the objects on the
field).

- 183 SNES maps had rooms; with twins 418. Seed 6477790: owned maps without a room 127 -> 27 (18 with twins in several
  places, 9 with none); routed triggers 697 -> 1,544, warps 325 -> 467; lines on PR keys 339 -> 363 (RPGe lines tied
  surely 962 -> 983), lines with no text 182 -> 158. `Events.Tests sweep`: all 1,939 events end. (2026-12-26, seed 12345:
  2,461 routed triggers, 557 warps, no line without text, and one owned map without a room, which nothing leads to.)
- Tests: `tests/test_ff5.py` MapTwinsTest. **In game: PASS (2026-12-11)**, request `ff5-vm-twin` in
  `build/batches/ff5-learn.json`: PR room 273 (`Map_20221_2`) stands for SNES maps 165, 169 and 493 (all copies); the
  router picks 169 (8 of its objects on the field, none of the others'), and NPC 62 routed there says line 659 as the
  PR's `N110_C00_273_02_01` ("Some books in the basement...").

#### Gates opened by more than one trigger (2026-12-29)

At Castle Tycoon the guard (entity 101) calls event 686 through 496. Only the three floor triggers
named the remaster's gate script. The guard used to set temporary bit 105 hex and play the sound
while the bars stayed down. The kit now resolves the script from the active calls at the tile write.
The existing port 18 tables suffice. Leave the castle and return to clear the temporary bit if an
old build already ran the event. The route test talks to the guard and walks north through the gate.

The 11 audit seeds contained 482–487 distinct reachable tile commands each. I compared triggers
and their callees with room scripts and collision objects. Other routes to the same script include
Surgate Castle (including the library) and the Island Shrine entrance. A shared routine alone does
not prove a blocked path. Some steps already use the right object and many tile writes only animate
a scene. When several different scripts match, the original object still decides. Commands without
a matching remaster script or explicit translation still need individual review.

Ghido's Cave showed a different failure at the same command. Putting the stone in the upper
right chest set bit 103 hex, yet the door at (4,4) stayed solid. The wall switch set A6 and
the cells at (32,16) and (32,17) still blocked the party. The native chest scripts include
their own choices and inventory state. GhidoPassages supplies only the animation, collision
and corresponding remaster flags at each matching tile write in these two rooms. The SNES
event still decides which chest gets the stone or awards a randomized reward. All 11 audit
seeds had the same 25 writes across the chest and switch routines.

The delayed snake trap on Pyramid map 420 still has untranslated graphics and actors.
The party walked back through the threshold to map 419 after the timer expired.

#### Rooms by their doors, warps on their cell (2026-12-24)

Tiles alone give a room to the wrong one of the maps that share a layout, and about 110 warps landed on the room's
nearest arrival point, up to 95 cells from the SNES's. Now, all by rule:

- **Which rooms a map has:** `snes_map_twins.settle` (kit, any game) walks the SNES exits and the PR's doors side by side
  from the world maps: the room behind a door stands for the map behind the exit. FF V's hand-made pairs for "after the
  twins" (`ff5_room_pairs.json`) went from 60 to 13, all for what doors can't tell.
- **Where a warp lands:** on the SNES cell itself, facing as the SNES says (`snes_event_common.FrontEnd.landing`); the port
  adds the arrival point (`added_points`) where the room has none there. A cell the PR closed takes the open one within
  two cells.
- **Maps with no PR room:** the ending's desert (118) and starfield (511) are maps of their own (kit
  `ff5_room_hosts.json`), as 13 and 510 are, with the SNES map as their picture (`tools/snes_room_backdrop.py` draws it
  into `plugin/CareerDayPlugin/backdrops`; the plugin shows any `snes_<map>.png` there).
- **Which of its SNES maps a room is now:** the router asks the SNES door the party left through: the exit on the
  party's last cell, or the trigger there, whose case list is evaluated on the flags as they are (flag 2B in Tycoon). The
  package lists them (`exits`, `lands`). The objects on the field decide only where no door does.
- `python -B tools/cd_audit.py run --audit rooms` lists what is left: maps without a room, warps that arrive elsewhere,
  doors that lead elsewhere.

### Object placement: D3 / D8 (2026-12-11)

D3 puts an object on a cell, facing a way (`obj`, `ddxxxxxx`, `y`); D8 puts it a step from the party (`ddoooooo`, then
x and y as signed nibbles; `$0AD8/9` is the party's cell). Both run on a new game-free kit primitive, `object_pos`
(`PrKit/Events/SnesEventPrHost.cs`): `SetPos` at the SNES cell plus the room's offset, or with `rel` at the player's
cell plus the step (`SnesEventRunner.PlayerCell`), then `LookAt` when the command has a facing. The dialect reads the
fields with arg modifiers; the kit's new one, `signed` (a two's-complement field of n bits), reads D8's steps. The
host's trace names each placement (`pos e<entity>@x,y`). The package holds 2,419 such commands (the "24,000" noted
before counted every actor command).

Most of those commands move scene actors, which start hidden somewhere else, so placing NPCs by position ties few of them
to PR objects (14 of the 192 D3/D8 in the owned maps' events). `tools/snes_room_actors.py` (shared) ties a slot that
position matching missed to the room's free NPC object that wears the same picture (the PR asset its SNES sprite most
often is, voted over the position-matched NPCs: 73% agree), first among the room's own layout (`entity_default.json`,
always on the field, where the PR parks its scene actors off the map), then nearest the cell the map's events first
put it on (`ff5_events.scene_cells`). 407 slots tied this way; owned-map D3/D8 that reach a PR object: 14 -> 75 of 192.

- **In game: PASS (2026-12-11)**, request `ff5-vm-objpos` in `build/batches/ff5-learn.json`: SNES map 206's trigger
  (36,47) in PR room 287 (`Map_30180`) runs D3 on its object 3, tied by picture to PR entity 4 (parked at
  (1907,-1843)); the entity then stands on (34,19), the PR's own cell for that scene.
- Tests: `tests/test_ff5.py` ObjectPlacementTest.
- Party characters: see below.

### Character puppets (2026-12-11)

NPC sprites $4B-$51 are the main characters' 64-tile sheets (`field-main.asm`, the NPC graphics loader); drawn from the
vanilla ROM they are mini, toad, Bartz, Lenna, Galuf, Faris and Krile. The PR's scenes move its characters as puppets
-1..-5 (`SetPuppet`; PR character ids 1-5 in `character_status.csv`), entities the game keeps for every character, so
`ff5_events.CHARACTER_SPRITES` ($4D-$51 -> 1-5, FF V's own data) ties an NPC slot wearing one of those sprites to `-c`
before position matching (which had tied them to whatever PR NPC stood nearby); a PR object at the slot's place keeps
its talk trigger. Mini and toad have no character. 1,527 slots across the package; the kit host already takes negative
entities as the scripts' own character ids, and `snesev positions` now lists the shown character puppets (`e-<c>@x,y`).
Owned-map D3/D8 that reach a PR entity: 72 of 192 (41 characters, 31 objects; the 75 before counted character slots
tied to the wrong NPC). Of the other 120, 35 move sprite 0 (leaf and sparkle effect frames; sprites 1-4 are the emote
balloons, rings and fire): the PR plays those as its own animations, not entities.

- **In game: PASS (2026-12-11)**, request `ff5-vm-char` in `build/batches/ff5-learn.json`: SNES map 122's trigger
  (47,12) event (478, run by address: its condition, event flag 16 clear, is false at the test save) runs D3 on its
  object 4, Lenna's sprite, in PR room 189 (`Map_30010`): the PR's character 2 leaves its parking cell and stands on
  (47,12) (the position mark after the command; the PR puts its party puppets back once a script ends). The same
  event's B1 (party graphics) and CC (destination) are still unsupported on the host.
- Tests: `tests/test_ff5.py` ObjectPlacementTest.test_characters.

### What an event leaves behind it (2026-12-26)

The audit's SNES comparison now also looks at the party, the vehicles, the timer, who is hidden and a dark picture at
an event's end, and at the ways a player has out of such a state (kit `docs/port-audit.md`, "What an event leaves behind it").
What it found on the seed set, all fixed in the kit:

- **Scenes that end aboard a vehicle** left the party on foot and the vehicle where it was: a warp (E0, E1, E3) names in its
  last byte's top 3 bits the vehicle the party arrives on, and the port dropped it. Such a warp now has PR ops:
  `SetVehicle` on the party's cell, then the remaster's own boarding call (`ff5_events.arrival_ops`, `BOARD`), with the
  row its scenes use on that world map (`VEHICLE_WORLDS`: chocobo 9 and airship 19 in world 3, 13 under its sea) or in the
  room that is flown through (`VEHICLE_ROOMS`: airship 12 around the flying Ronka Ruins). In an ordinary room the SNES
  party walks whatever the byte says.
- **Leaving a place by a scene while riding**: the party gets off first and the vehicle leaves the map, as the SNES hides
  the one ridden (the package's `ride_off`, `ff5_events.ride_off`).
- **D2** takes the vehicle's other rows off the maps first, so no second airship is left standing.
- **Krile (B7 04, B7 84)** stands in Galuf's slot on the SNES. A party that joins her or sends her off now ends as the SNES's
  does (a full party had no room for her: the Guardian Tree; the Fork Tower's two halves); how: "Party changes" below.
- **The party after BF 08** (the teleport onto the airship) is drawn again.
- **People an event sent off** stay off until the room loads again (the wolf of Quelb, the gate guards of Bal):
  `SnesEventRouter.SentOff`.

Played in the game on 2026-12-26 (web-12345, the events started from New Game's state): the ship, chocobo, black chocobo,
hiryuu, submarine and both airships carry the party after their scenes (events 122, 170, 192, 199, 251, 690, 740, 1094, 1229,
1230, 1349, 1718, 1761, 1842, 1851); the hiryuu, black chocobo and third world's airship also fly, and that airship lands. A
scene that takes the party into a room leaves the vehicle behind (860, 1090). Not played: Boko (row 3), and the Guardian Tree
or the Fork Tower as part of a whole game.

### Shops, vehicles and key items (2026-12-11)

- **Shops.** A1 `<shop>` -> `SysCall "KIT:shop <PR product group>"` (the idmap's group for that SNES shop; its stock
  is the port's, `port_shops`): `port_ff5`'s PR ops, now also for the `shop` primitive (`ff5_events.PR_OP_PRIMS`). The
  kit's opener moved to the shared kit (`PrKit/FieldShops.cs`, built for FF V and FF VI: FF IV's engine has no
  `OpenShopCommon`); `SnesEventRunner` enables it on both. 79 shop commands in the package, all with a group.
- **Vehicles.** D2 (show: world map, x, y, `vvvaaagg`) -> `SetVehicle [PR transportation, PR world map, x, y, 0]`; C2
  (hide) -> `LoseVehicle` for every PR row the vehicle can be (`ff5_events.VEHICLES`, `VEHICLE_GRAPHICS`,
  `VEHICLE_ROWS`: FF V's $0ADC list on `transportation.csv`; a graphic or the world map picks a variant where vanilla
  pairs one); the rows the vehicle could also be leave the maps first (2026-12-26).
  World maps align at offset 0. 20 SetVehicle, 12 LoseVehicle. Harness `fixture vehicles` lists the save's
  `OwnedTransportationList` (kit, any game). D6 (board): no event a player can start uses it
  (seed 12345), so it has no command.
- **Key items.** Career Day's key items are FF V's own list ($0A4A, high bit first, inside the event flags: VM bits
  0x1B0 on) plus a routine per key item that sets or clears story flags. The port reads both from the mod's bytes
  (`tools/ff5_mod_code.py` `key_items`: the reward command's dispatcher and each routine as it runs; until 2026-12-11
  from the asm by `tools/career_day_data.py`) as `bit`, `ram` [op, address, mask], `world_writes`. The port (`port_key_items`, before the tables are written)
  gives each its PR item: the PR's own where it has one (Adamantite, the tablets, Guardian Branch for Elder Branch,
  Galuf's Bangle for Bracelet: `KEY_ITEM_NAMES`), else a new key item (an `item.csv` key row, its content row,
  `MSG_KEY_NAME_PRKIT_nn` / `MSG_KEY_INF_PRKIT_nn`, English only): 14 new. A key item reward (DE on its slot) ->
  `GetItem [content, 1]` plus the VM bits (kit: a PR-op entry's `"bits": [[bit, 1|0]]`, applied when the host
  splices it); a key item chest -> its item in the chest and `SysCall "KIT:snesev_bits <bit>=<1|0> ..."` (kit,
  game-free) before it opens (this seed has none in chests). 39 key item rewards in the package. The
  Hiryuu Call / Submarine Key routines' world 2 vehicles: ported 2026-12-24 (ED, below). Not done: other languages' names.
- **Fixed:** DE's operand is the slot's number in the table (`$C0FAB2 + 2n`), not the data's `idx`: event slots 39
  on had read the next slot's reward.
- In game: **PASS (2026-12-11)** `ff5-vm-shop` (SNES map 152's event 104 opens SNES shop 62 -> `[kit shop] 5
  reached`), `ff5-vm-vehicle` (event 109: the ship, PR transportation 2, on map 1 at (84,79)), `ff5-vm-key` (event
  904: PR key item 1702 0 -> 1, VM bit 1B9 set); all 9 requests of `build/batches/ff5-learn.json` pass. Offline:
  `tests/test_ff5.py` HostCommandsTest, KeyItemTest (46 tests); Events.Tests sweep 1,939/1,939 end.

The "41 RAM conditions" are vanilla FF V's (Career Day adds none): FA/F9 compares on the current vehicle ($0ADC),
vehicle cells, the party sprite, a character byte and gil (>= 10,000). The VM first read them as unmet; the next section has them.

Of what was open here, the rooms, the lines without text and the songs are done (2026-12-24). Left out for good: the party's
figure (B1, 124 commands in seed 12345's events) stays the remaster's own.

### Party changes, reward lines, sound, RAM compares (2026-12-11)

- **Party changes (B7, 101 in owned events).** `B7 c`: bit 7 removes, bits 0-2 the character (bit 3 is the character
  byte's female flag, ORed in by the handler). All 101 port, as the kit's SysCall `KIT:member +ID` / `-ID`
  (`PrKit/Ff5/PartyPlaces.cs`), which does what the SNES does: Galuf and Krile are one record, so "Krile joins" puts her
  in his place with all he had; who comes back takes their old place; nobody is healed. When the one who walks for the
  party (the player's own pick) leaves, the first one there stands in until they are back: with nobody there the game
  takes no script any more. Up to 0.1.20 party changes were the remaster's own calls (`パーティ加入：<name>`), which hold
  Galuf and Krile for two members: after the Guardian Tree a party of four had no place for Krile, Galuf stayed, and the
  Fork Tower could not split the party; with Faris asleep at Tule, Krile took Faris's place and Faris never came back.
- **Who walks in a scene.** The SNES's party figure is Bartz in a scene (`B1 02`); the player of the remaster picks who
  walks, and to its scripts "the party" and that character's own figure are one: with Lenna walking, a scene that sent
  Lenna aside took the party with her and left it on the wrong cell, or off the map (events 59, 63, 96, 116, 181, 781,
  1381). In an event that plays the walker's own figure or changes the party, the first member walks, and the player's
  pick again when it is over (`PartyPlaces.Scene`). Whoever takes over inside a script is put where the last one stood
  (`PartyPlaces.Stand`): the remaster places only the figures of those who were there when it began.
- **Reward lines (DF, 99 in the package).** Career Day's DF rewrites itself as `C8 02 00` (or `04 00` after a spell)
  showing `Obtained "(ITEM_N)"!` for the reward its DE just gave. The port gives it the PR's own line: `Tag ITEM_N`
  with the reward's name key (its content row's `mes_id_name`; a job's `MSG_JOB_NAME`; a new key item's
  `MSG_KEY_NAME_PRKIT_nn`), then `Msg T0003_01_01` ("Found (ITEM_N)!"), every language the PR has; gil would show
  "Found <n> gil." (a story key per amount, `port_reward_lines`, English only; this seed has no gil slot behind a
  DF). `port_ff5.reward_line`; the reward is the one the event's last DE gave. 99 of 99.
- **Sound driver (D0, 69).** `D0 <interrupt> <value>` (`ff5-spc.asm` IntPtrs): 80/81/82 `ddddmmmm` fade both, the song
  or the sounds to volume m/15 over d x 16 frames (the event host fades what plays); F0/F1/F2 stop them; below 80 the
  driver plays a sound of its own (1A, the string of explosions) (`ff5_events.spc_ops`). All 69 of the owned maps' since
  2026-12-24 (62 before). 83-8B (tempo, pitch, balance) and F3-F5 (mono, mute) have no PR command; nothing plays them.
- **RAM compares (FA/F9, the 41).** FA/F9 compare a byte/word at `$0500 + (w & $3FFF)`, top two bits `==`, `>=`,
  `<`. The kit's event VM now takes **state compares** in case lists beside the bits (`SnesEventPackage.Compare`:
  `[quantity, op, [values]]`; game-free), which a host reads through `ISnesEventQuantities`; a compare it can't read
  is unmet, as before. The PR host (`SnesEventPrHost.Quantity`, `Last.*` only) reads `gil` (`OwendGil`), `riding`
  (the field's `transportation.CurrentTransportation.id`, 0 on foot) and `vehicle_x:<id>` / `vehicle_y:<id>` (an
  `OwnedTransportationList` row's cell; several ids: the first of them that stands on a map). FF V's map (`ff5_events.ram_compare`): gil's low word and high byte, `$0ADC`
  (the vehicle ridden -> its PR rows), `$0ADD + 4(v-1) + 2/3` (vehicle v's x/y -> its PR transportation). 31 of 41 at first,
  all since 2026-12-24 (`$0515 + $50n == 95`, a character byte, and `$0ADA == 8`, the party sprite, were the last). Trace: `compare <quantity> <op> <values> (<read value>)`.
- Tests: `tests/test_ff5.py` HostCommandsTest.test_party_and_sound, EventDialectTest.test_conditions,
  RewardsTest.test_event_rewards (DF lines, party SysCalls). Events.Tests sweep 1,939/1,939 end; PrKit.Tests 24.
- **In game: PASS (2026-12-11)**, all 12 requests of `build/batches/ff5-learn.json`: `ff5-vm-party` (event 1608's
  B7 0B brings Faris in, 1609's B7 8B takes her out: `fixture` shows both), `ff5-vm-volume` (events 1452/1453's D0
  81 10 / 81 1F as SetVolume), `ff5-vm-key` (event 904's DF after its key item: `Tag ITEM_N MSG_KEY_NAME_PRKIT_14`,
  `Msg T0003_01_01`), `ff5-vm-compare` (last: the test save rides a chocobo, so world map 2's list `0x1001F3` reads
  `riding == 3|9 (3)` and holds its first case; after `fixture dismount` it reads 0 and the next case reads PR
  transportation 5's cell). The party case leaves the party as it found it and the compare case runs last (it
  dismounts): the ability-menu case counts on the save's own state.
- B1 (party sprite) is left: the PR's `ChangePlayableCharacterCommon` (`操作キャラ変更`) changes the leader for good,
  not the sprite, and DB (back to the front character's sprite) has no PR twin.

### Job chests and progressive rewards (2026-12-11)

- **The seed's rewards are progressive.** Our base (`careerday_base.sfc`) is assembled with `!progressive = 1`
  (`$F02000` starts `STZ`, not `LDA !rewardid`): an ability or spell reward id is a slot in a table of chains
  (abilities: 8 learned-ability indices per slot at `$F80600`; spells: 4 spell ids per slot at `$F80400`; `$FF`
  ends a chain), resolved at run time to the chain's first entry the party lacks. The port had read them as fixed
  rewards, so the earlier ability chests taught the wrong ability, the "innate commands" (indices 3, 4, 37, 47, 55)
  were Escape, Steal, Red Magic, Equip Whips and Medicine, and every spell chest gave a spell numbered like its slot.
  The catalogue entry `careerday/progressive-rewards` (`data/snes_patches.json`) matches the mode and gives the
  tables' places (`progression`); `port_ff5.chain_of`, `reward_contents`.
- **Kit (game-free):** `KIT:learn a>b>c` teaches a chain's first ability some owned character lacks (taught, or
  known by the game's own rule: `LearnAbility.KnownByGame`, FF V's job levels against the learning table,
  `Ff5/TaughtAbilities.KnownByJobLevel`), the last when all have all. New `KIT:get a>b>c` (`PrKit/GiveFirst.cs`) gives
  a chain's first content the party lacks: an ability content (spells) through `OwnedAbilityClient.AddOwnedAbility`,
  else an item. Both write the given content's name to the message key `PRKIT_LEARN_PICKED`, which the script's
  line after it tags (`Tag ITEM_N PRKIT_LEARN_PICKED`).
- **Chests:** an ability or progressive spell chest's script runs the kit call, opens the chest (content 0, no
  message key: no item, no line of its own) and says "The chest contained <pick>!" (`T0001_01_01`). A job chest
  runs the PR's own crystal call, `ジョブ開放：<name>` (the game spells Geomancer `風水師`, its job name `風水士`:
  `job_syscall` takes the game's own calls, one character apart), then the same line with the job's name. Seed
  6477790: 25 ability, 37 spell and 8 job chests (7 rooms; the Freelancer chest has no PR job), `reward chests` 76.
  Reward slots and the event PR ops use the same calls; DF lines after them tag `PRKIT_LEARN_PICKED`. Still skipped:
  song chains (spells 89+ have no PR id yet: Wind Crystal slot 1), and vanilla's own give-magic command (AC) keeps
  its real spell id.
- Tests: `tests/test_ff5.py` RewardsTest.test_progression, test_job_chests, test_ability_chests (53 OK).
- **In game:** `ff5-job-chest` (Geomancer's chest in `Map_20041_5`: the line "The chest contained Geomancer!" shows
  with no blank window; the first run found the job not released, which was the 風水師 spelling) and `ff5-chain`
  (`sc_prkit_chest_20010_24`, `KIT:get 359>365>366`, opened twice) in `build/batches/ff5-learn.json`: **PASS (2026-12-11)**, all 14 requests
  (`build/test_logs/20261211-173605_ff5-learn.*`): job 10 released (`fixture jobs: released [1,10]`), the chain gives
  Poison, then Drain (`KIT:get 359>365>366 -> 359`, then `-> 365`, each "party has it: True" after), and the lines
  name them ("The chest contained Poison!" / "...Drain!", shots in `build/shots/ff5_learn/`). The first chain try
  found `new OwnedAbilityClient().AddOwnedAbility` writes nowhere the game reads (FF V's party spells are
  `UserDataManager.AbilityDictionary`): the kit now gives through the engine's own `External.Item.GetItem`. The
  quick cases run second and third: `test_batch.py build/batches/ff5-learn.json --part 1-3` checks them alone.

### Facts from the ROM, one checker (2026-12-11)

- **The mod's code, read by shape** (`tools/ff5_mod_code.py`, on the kit's `snes_disasm`; Career Day's asm is only
  the tests' cross-check now, `tests/test_ff5.py` ModCodeTest against `data/career_day.json`):
  - *Own event commands* (`own_commands`, used by `ff5_events.extensions`; `CD_KINDS` is gone): a handler that
    reads its operand, doubles it and loads a (type, id) pair from one table is a **reward** command (DE: table
    `$C0FAB0`, its type compares are the chest hook's codes, each branch's routine kept); one that rewrites itself as
    the dialogue command with a line picked by the type the reward command kept is the **reward line** (DF); one that
    rewrites itself as D2 behind a test is a conditional vehicle (ED, size from its own pointer step); one that
    stores its operand and steps the pointer by 2 is a **destination** (CC); the rest by the IncEventPtrN they end
    on (EC, EE, EF, F2: 1 byte each).
  - *Slots* (`reward_slots`): the operands the mod's events give the reward command (1..133 here: 109 slots,
    the asm tables' 108 plus `$C0FB00`; Bal Castle's shop backdoor slot no event reads); each slot's vanilla reward
    is the same vanilla event's reward command in order (AA item, AC spell, AF gil, C6 job; a run of one item, or one
    inside a CE loop, as one reward with its count: the 5 and 8 Potions). 102 of 109 agree with the asm tables; the
    rest are the tables' errors (the Water Crystal gives Red Mage, not Samurai; GoGo is Mimic), the slot they lack,
    and Fork Tower, where vanilla gives both spells in one event and Career Day splits them.
  - *Key items* (`key_items`): the reward type whose branch calls a `CMP #id / BNE / JSL` dispatcher; each routine
    run straight (LDA/LDX, the set/clear routines by their ORA/AND shape, TRB/TSB, a world test's writes) and the
    key item's own bit (`LDA $0A4A,Y / ORA masks,X`). 21 key items, names from the mod's hook on the item-name
    lookup (`C0/8AC2`: type `$30` adds `$28A0`, so `$E78100 + 24k`). Where they differ from the asm, the base's
    code isn't the source's: Walse Tower Key's routine, Adamantite's (no `$0AAF`), the Hiryuu / Submarine cells.
  - Catalogue entry `careerday/chest-reward-types` keeps only the chest codes (`reward_slots` and `reward_command`
    data dropped).
- **Fixed on the way:** DE n reads `$C0FAB0 + 2n` (the handler's own read): the port had used `$C0FAB2 + 2n`, so
  every event reward gave the next slot's reward. Vanilla's C6 operand is a bit of the job field (`$0840`, high bit
  first: `ff5_events.job_of_bit`), not a job id: event C6 commands opened the wrong jobs.
- Port of seed 6477790: rewards 57 of 109 slots in PR scripts, 55 changed in 44 scripts (was 54 / 42 / 32); 580 PR
  ops; Events.Tests sweep 1,939 / 1,939 end.
- **One checker** (`tools/ff5_port_check.py`, replacing `build/ff5_{atb,proc,chest,learn}_test/fixture.py` and their
  batches): `make` ports a mod (default the test seed; `--fixture procs` the Fire Knife port), `batch <ports...>`
  picks every case from the ports themselves (rooms, NPCs, entries and events from `event_vm.json` with its dialect
  and PR ops, chests from `sc_prkit_chest_*`, boxes from the port's map files, procs from its battle extra data)
  and writes `build/batches/ff5-learn.json`: 17 cases, each from the first port that has one; `setup` / `undo`
  install a port with the Extra Options FF V test build (`build/ff5_check/`, saves sandboxed). The picks reproduce
  the old hand-picked rooms where the rule allows (the inn NPC in SNES map 189, the D3 in map 206, the twin room
  273 by its one-map entity, events 109, 1608/1609); the twin rule takes only rooms whose every SNES map is owned
  (a not-owned map 12 took room 31 in the first try).
- **In game: PASS (2026-12-11)** 17 / 17 in three runs, saves unchanged: `ff5-learn` 15 cases (log 20261211-185937), then
  `ff5-learn-atb` (its own game: a box case leaves its `_after` script running, which blocks the next battle) and
  `ff5-learn-proctest` (log 20261211-193358). `--part 1-3` still checks the event and both chest cases alone.
- Golden gate: `port_golden.py` case ff5-careerday-seed re-recorded (the slot base fix moves rewards to other
  scripts; the DE dialect row is `mod_1` now that commands are read by shape; key item 2 is 'Ifrits Fire' as in
  CD's ROM bytes, its asm says 'Ifrit's').
- Tests: `tests.test_ff5` (ModCodeTest, 5 new) + `tests.test_pr_chests`: 58 OK.
- **Fixed 2026-12-12 (static checker `ids-unique`):** the PR reuses Tiled object ids within a room, so the chest
  step's edits also landed on another object with the chest's id (a PointIn or a staircase in Map_30521_8,
  Map_30551_4 and Map_30591_5, and the same rooms' other versions). `pr_chests.entity_props` / `set_props` now take
  `only` (an object test, `pr_chests.is_chest`), which port_ff5's chest and reward-chest steps pass. Map_30521_8's
  box gets a fresh entity_id (10) instead of the trigger's 3. port-check PASS, golden re-recorded, ledger:
  ff5-learn 17/17 PASS (20261212-010948), smoke-cd 4/4 PASS (20261212-011710).

## Deck reports, 0.1.4 (2026-12-13): hand-over

- **No input at all on the Steam Deck (fixed in 0.1.4).** The seed's `map_script` Magicite folder (the porter's Map_Script package: the game's 16 resident scripts plus the WarpShard's `sc_prkit_item_ee`) left FF V with no pad or keyboard input, title included. Found by turning parts off one at a time on the Deck (user launches): plain FF V, BepInEx alone, Magicite + Syldra all fine; the seed's data on: no input; without `map_script`: input. Kit PR 40: the porter writes no Map_Script (the kit's `ItemEvents.AfterRequest` takes the menu's request by script id; FF V never found the script anyway). Career Day 0.1.4 deletes an installed seed's `map_script` at start and skips it on install. Also in 0.1.4: kit PR 38 (merged 2dedcbd) `PadFocus`: FF V's Unity input defaults to `ResetAndDisableNonBackgroundDevices` (0), set to `IgnoreFocus` (2). Headless gates can't see real input (harness gap 21); the CD harness verb `pad` reports both.
- **Literal `\n` in the VM's own lines (fixed in kit PR 40).** `ff5_line_map` writes line breaks in the message files' form (a literal backslash-n, which the game's loader converts); the VM sets its lines straight into the game's text. `SnesEventPackage` now converts them, so seeds already made are fixed too.
- **The WarpShard's warp area is space (fixed in kit PR 40).** SNES map 510 (a starfield) has no PR room; it stands in Ship Graveyard PR map 217 (same shape). Kit `RoomBackdrops.Add(510, backdrops/snes_510.png)` hides the room's tile layers and draws the SNES map's own picture (512x1024, from the SNES map's tiles) in their place. Placement: the field draws the room through `CameraTileMap` (bottom/ground/upper layers at z 354/254/154 on Unity layer 8/24, the characters between them); the minimap has its own copy on Unity layer 18 (z 350/250/150) and `CameraMinimapViewRT`. The picture takes the bottom layer's Unity layer and z, so the characters stand on it (shot `build/shots/cd/cd-warp-area.png`). Harness: `backdrop`, `backdrop off|on`, `backdrop renderers` (cameras + renderers).
- **0.1.4 released (2026-12-14):** github.com/thomasjteachey/ff5pr-career-day/releases/tag/v0.1.4 (pre-release, sha256 64eb4316...), kit PR 40 merged main 43d0ed1, gate cd-0.1.4-gate 21/21 + smoke 4/4 on build 474e6852, CD repo 19ba823. The Deck was offline: its FF Mod Launcher (1.1.0, CD pre-releases on) installs 0.1.4 at the Career Day tile's next play. Still open: `missing primitive: warp to SNES map 13 (no PR arrival)`.
- **The warp area on the SNES vs the port (2026-12-14, user: "I'm still on the ship"):** seed 12345 in the windowless emulator (tools/snes_harness.py; ROM = careerday_base.sfc + the seed's cd_seed.asm via snes_asm, scratch only): the WarpShard flashes the world map blue, fades, and puts the party in open space at (3,19) with **three blue warp stars** three cells above, at (0,16) (3,16) (6,16): SNES map 510's NPCs 3/4/9, events 1241/1240/1242 (frames: build/shots/cd/snes-warpshard-sheet.png, snes-warp-area.png). The port draws the starfield (RoomBackdrops) but the stars are missing: the VM shows/hides the host PR room's own entities by NPC index (SnesEventPrHost.Mirror, Room.Entities), and Ship Graveyard (PR 217) has no actors for them; its minimap, place name and music stay the ship's. Next (kit feature): a hosted room spawns its SNES map's NPCs as actors of their own (SNES sprite art, kit SNES sprite bundling) and hides the host's entities; the backdrop room drops the minimap; the place name/music follow the SNES map. Not started: the week was at 94%.
- **Warp area fixed for 0.1.5 (2026-12-14, kit PR 41):** (1) the stars were there as entities 9000-9002 but hidden: the VM state started with no NPC switches, and Career Day shows them through its new-game table `init_npc_switch` (D8E000, 0x80 bytes into the NPC flags); ff5_events puts it in the package as `init_bits` and the kit runner starts a fresh (or bit-less saved) state from it. (2) Their PR look (asset 30) draws nothing: kit `RoomBackdrops.AddActor(510, 9000-9002, backdrops/snes_510_star.png, 0.2 s)` draws the SNES star (2 frames, cut from the Snes9x frames) on each, centred on the entity's own picture (`VisualInstanceBody` bounds: PR characters draw ~74 units up from the entity's position) at the entity's depth (its picture's z 353 is behind the bottom layer at 352). (3) The party lands on the SNES cell (3,19) = PR (11,15): ff5_events adds an arrival point to the host room (`added_points`, written by port_ff5, entities 9500+). (4) The field minimap (`Last.UI.UiMiniMap`, "MiniMap(Clone)", loaded after the room) is hidden while a backdrop shows. (5) Dialogue rows joined by spaces (the PR window wraps; user's Deck shot showed SNES-width lines). Shot `build/shots/cd/cd-warp-area.png` matches the SNES layout. Not done: the place name and music stay the ship's.
- **0.1.5 released (2026-12-14):** github.com/thomasjteachey/ff5pr-career-day/releases/tag/v0.1.5 (pre-release, sha256 3f47d786...), kit PR 41 merged main b0cf32c (regress PASS on 84e03d6, all mods), gate cd-0.1.5-gate 21/21 + smoke 4/4 on build 86fdb5ac, CD repo 55ee5ac, golden ff5-careerday-seed re-recorded (text join, arrival points, no Map_Script). Installed on the Deck through its FF Mod Launcher.

- **0.1.6 released (2026-12-14):** github.com/thomasjteachey/ff5pr-career-day/releases/tag/v0.1.6 (pre-release, sha256 b824c2c0...), kit PR 43 merged main 989b66f (regress PASS on 5f0f2b5, all mods), CD repo 8a65ce8; gate cd-0.1.6-gate 21/21 on the laptop. Source gap: data/snes_patches.json (room_hosts, own_map) is in neither the kit nor the CD repo; only the built facts ship.

- **0.1.7 released (2026-12-14):** github.com/thomasjteachey/ff5pr-career-day/releases/tag/v0.1.7 (pre-release, sha256 ee39dc3a...), kit PR 45 merged main d16f5d3 (regress PASS on 9640298, all mods), CD repo 96ddb48, gate cd-0.1.7-gate 24/24 on the laptop, installed on the Deck.

## User reports after 0.1.5 (2026-12-14): hand-over

- **The warp area is still the ship (user, Deck): fixed for 0.1.6 (2026-12-14, kit PR 43).** SNES map 510 now gets a PR map of its own: map 655 `Map_30061_15`, made by the kit's `tools/prkit/new_map.py` from Map_30061_6 through `SnesPort.own_map` (room_hosts 510 `own_map`: 64x64, the SNES map's 131 blocked cells). It keeps only arrival points, plays the SNES song (map property byte 25, PR bgm 69), and has no sea sound, encounters or ship NPCs. Stars are added NPC slots 2-10 (`RoomBackdrops.AddActor(510, slot, ...)`), and each one's stand-in look is hidden under it. Laptop gate `cd-0.1.6-gate.json` cd-make + cd-route 10/10: map 655, stars 9002/9003/9008 over arrival p@33,32, minimap hidden, walk left 33 -> 23 (shot build/shots/cd-warp-area-0.1.6.png).
- **New seeds need a full game restart: fixed for 0.1.7 (2026-12-14, kit PR 45).** A seed made at the title is taken in at once (`CdSeeds.Install` -> kit `LivePort.Before/After`). `MagiciteLive.Refresh` reruns Magicite's GenOurFiles/FillOurFiles on its emptied registry. `LiveData.Apply(port, generator/vanilla)` sets the tables and texts and puts back the earlier seed's rows. `FeatureHost.ReloadPort` starts the hosts when the game began with no seed, and otherwise reloads the event VM's package. Outside the title, or if any step fails, a restart is still asked for. Laptop `cd-0.1.7-gate.json` cd-make (one run, no restart): seed 1 live (301 new files, hosts started, SNES ATB hooked), seed 2 live (70 new, 47 gone, 503 rows set, VM reloaded), New Game, then the WarpShard to map 655.
- **Seed generation is slower than WC (user): faster in 0.1.8 (2026-12-15, kit PR 49).** In the profile, 36 s of a 60 s port went to opening game files that every seed shares: two chest scans and every map file for the job calls. That is now cached by kit `prkit/gdcache` beside the vanilla folder. FF V `map_events` was also rebuilt once per map. Local port 36.7 s -> 7.2 s, byte-identical. In game on the laptop a seed takes 13.4 s cold, 11.2 s warm (was 23.2 / 18.3). Released as v0.1.8 (sha256 9a9fbd62...), CD repo 65d1777, gate 24/24.

- **New Game and WarpShard arrivals (0.1.9):** Career Day's tutorial has its own black room and scripted chocobo. The start package identifies the arrival already performed by New Game, so the VM continues the tutorial on that room instead of loading it twice. The exit loads World 1 directly and places the starting airship after the destination initializes its vehicles. FF V's porter writes exact arrival points for event warps to world maps, including the WarpShard's World 1 arrival at (145,115). The star renderers track the interactive NPCs as the camera scrolls and suppress every layer of the stand-in sprite. Existing seeds are ported again from their saved patch before the event host reads them.
- **Warp star loading, opening music and jobs (0.1.10):** PrKit suppresses stand-in sprites during entity setup and before the field camera renders. FF V's scene volume commands fade the active BGM instances, preserving the player's mixer level for the next track. The porter reads the starting jobs and spells from the seed table used by event EC. The VM releases the jobs and equips the opening party after the character joins finish.
- **Opening player visibility (0.1.11):** The field camera keeps the party leader hidden from the first frame until the opening script takes over.
- **Already-completed prologue scenes (0.1.12):** Native map scripts now see the seed's completed Tycoon Meteor rescue and Pirates' Hideout prologue. The 31,108-HP Goblin records come from seed 832762995 and remain available to the shuffled boss fight that uses them.

## Seeds from Career Day's own generator, no ROM (M5 B1-B3, 2026-12-13)

- **B1, the generator:** `tools/cd_seed.py` runs Career Day's generator (`bigbridge-web/careerdayapi`, MIT) the way
  its website's `server.py` does: the form's defaults (`careerday/index.html`), the seed as a string, `random`
  seeded twice (server.py's inverted spoiler flag), up to 25 attempts. 0.3-0.9 s a seed; the same seed gives the
  same patch on Python 3.12 and 3.14. Its modules import pandas and numpy, but the website's defaults never call
  them: stub modules stand in (the patch is byte-identical with real pandas 3.1). `item_randomization` needed pandas
  and options whose asar define differs from the prebuilt base were refused; both are offered since 2026-12-24 ("Seed
  options" below). Their exes and asar are never run.
- The generator writes `while ... endif` loops (job palettes): the kit's `snes_asm` now reads `while` (closed by
  `endwhile` or `endif`) and `!x #= expr` (test in `tests/test_snes_asm.py`).
- A generated seed ports like the fixture seed: 252 chests, 57 reward slots, 1,939 events. In-game check:
  `build/batches/cd-genseed.json` (`ff5_port_check.py batch` on `build/ff5_check/CdGen12345`, seed 12345).
  `ff5_port_check` batches now carry the test save as the run's `savesandbox`, so they run on the laptop and Deck
  test copies too; the chest-box case puts the box's monsters at 1 HP (a seed's box beat the lone test character).
- **B2, ROM-free port:** `tools/cd_basedata.py` builds `data/cd_base.bin` (~350 KB) on the kit's new
  `tools/snes_basedata.py`: a port of generated seeds traced (`Traced` bytes), the bytes read kept per image
  (whole disassembly assets, the base around a seed's writes), code scanners kept as recorded **facts**
  (`@fact`: `relocated`, `own_commands`, `known_patches`, `reward_code`, `twin_rooms`, `sprite_votes`,
  `handler_sizes`), and **no RPGe text**: every vanilla string is zeroed, the base's strings equal to it too, and a
  digest of each (as the port compares it, `pr_text`) zeroes a seed's string that reads as vanilla's
  (`zero_shared` / `rezero`). The fixture seed isn't a ROM-free input (their repo's ROM was assembled with other
  options: its patch rewrites code). `cd_basedata.py check` ports each seed from the ROMs and, in a fresh process
  that may open no ROM file, from the data file: 7 seeds (5 never traced, two with other options) byte for byte.
- **B3, the bundle:** `tools/cd_bundle.py [--check]` on the kit's `gen_bundle` and `gamedata` (now any game:
  `Spec(game=...)`, `games.set_vanilla`): CPython, the porter's tools, Career Day's generator (its modules,
  `tables/`, `portal_boss_ai/`, LICENSE), `cd_base.bin` and the porter's tables, the FF V disassembly's asset list
  (GPL-3, its LICENSE with it), and the PR files the port reads, made on the player's machine
  (`tools/cd_gamedata.py setup`, from `gamedata.json`). `--check` makes and ports a seed with the bundled Python
  alone and compares it with the project's ROM port.

## Seed options (2026-12-24)

`pr/tools/cd_options.py` is the one list: what the screen asks (`OFFERED`), what it doesn't with the reason
(`NOT_OFFERED`), and what a seed's options ask of the port. `tests/test_cd_options.py` reads the website's form and fails
for an option in neither.

- **Offered:** 44 options in 9 sections, up from 17 in 4: 42 of the website's 50 and the port's own two (Battle clock,
  Battle rules), which the generator never sees.
- **Not offered (8):** music shuffle and progressive bosses (the generator ignores them), the level 50 EXP table (the
  server takes Battle every step's setting for it), job palettes (SNES palettes), three window colors (the PR has no such
  setting) and the menu patches (L/R, Optimum, re-equip: SNES menu code).
- **Options that change the website's base ROM** (asar flags: worlds, tablets, key items, tutorial, Krile, Kuzar, flashes,
  the first Exdeath's end, the level table): the player zip has one base, made with the defaults, so
  `cd_base_options.overlay` puts the difference at the head of `cd_seed.asm`, read from Career Day's own sources with the
  kit's `snes_asm`. It is empty for the defaults. Progressive rewards and Four Job Mode are code: the port names their
  known patch from the options.
- **Battle settings** go in the port's `combat.json`, for the kit's rules on the PR's own battle results: EXP x1/2/4 up to
  65,535, ABP x1/2/4 up to 255 (the SNES counters' sizes), a battle at every step, a new game's battle speed.
- **Upstream bug:** the pinned generator crashes with any free tablet (its `Reward` lost an argument its caller still
  passes), so the website makes no such seed. `cd_seed._reward` takes the argument again.
- **Four Job Mode's menu lock** (`4_job_lock.asm`): with four different jobs, the main menu stays open, with the error sound, while four are
  in the party and two of them share a job. The Tent, the Cottage, the WarpShard and Teleport are refused then too. The seed's port asks
  for it (`cd_options.port_settings`: `"jobs": "one_each"`), the kit does it (`PrKit/Ff5/OneEachJobs`, harness `jobrule`).
- **Teleport** froze the game in world 1 up to 0.1.19: the remaster's spell reads its way back from points it only put beside
  the doors of worlds 2 and 3. The kit now keeps the spot the party left the world from, as the SNES game does (`$0AF5`), in
  the save (`PrKit/Events/WorldReturn`, harness `worldreturn`). In a save made inside a dungeon by an older version the spell
  is refused, without costing MP, until the party has been on a world map again.
- **Base data:** `cd_basedata.py build` and `check` for the website base add three seeds of their own (`OPTION_SEEDS`)
  that turn on every option the porter handles differently. Such options read bytes the default seeds never do.
- **Start:** the SNES party starts with 500 gil, three Potions and the WarpShard (measured on the SNES base after the
  opening). The PR's new game adds a Memento and three Potions of its own (`INIT_ITEM_1`, `INIT_ITEM_2`); the porter now
  leaves both out.
- **Saves:** a save's jobs, key items and checks only fit the seed it was made on, and the old single list showed every
  seed's saves with the installed seed's data. Each seed now has its own list, as in Worlds Collide. Saves from before go
  to the seed installed at the time. Steam Cloud doesn't reach the lists.

### Event commands and field hooks (2026-12-24)

Kit side: the `event-commands` branch (VM, host, porter readers); here: the hook list, the route test, the batch
`cd-event-commands` (workshop `build/batches`). Played on the laptop on 2026-12-26: inns (yes, no, too little gil, the
window), the name check, vehicles, submarine, clock, sword award, rift cell and game over.

- **Count** (seed 12345, website base): of the events a player can reach, 337 commands had no primitive or no host case;
  now none is without one, a PR command or a listed reason. What is left is pictures only (party figures, circle masks,
  palettes, colour sums), listed in the kit's dialect (`LIMITS`).
- **F2, the name check:** the event asks for a name with the remaster's own window, compares it with the seed's, sets the flag
  and puts the old name back. The wanted name comes from the hook's bytes.
- **ED:** each vehicle write carries its flag test (`when`). World 2's star puts the hiryuu at (172,165), on the shore, and the submarine at (173,165), in the water beside it.
- **Added cells (`XYCoordinateHook`):** eight cells start a case list of their own (`added_triggers`): the submarine's shrine
  under world 2, the three rifts, the Castle. The hooks' flags go with the case list.
- **Objects without an id:** the rift before the door on SNES map 479 never started: the porter had tied it to the door's
  opening, which the remaster gives no entity id. Now such a trigger goes by its cell (also the step on map 338), and doors and
  scripted objects without an id go by theirs (the doors of map 207, the healing pot of map 467).
- **Torna Canal (`CanalAccessFix`):** the canal's cells start their event whatever the party rides (`step_riding`).
- **Inns (AD):** price, question, yes/no and "not enough gil" are one offer on the remaster's gil window. The 50,000 gil offer of
  Bal Castle's timer guard is in the legacy base only.
- **Clocks (D7, 7C):** the remaster's own `SetTimer` for the clocks whose end it has a scene for (Karnak, Walse, Odin), so they run
  in battle too; the kit's clock for the rest, which doesn't end a battle.
- **Game over (BF 00):** the remaster's own. BF 01 (out to the world cell last left) isn't ported: no seed reaches it.
- **Sword award:** nothing to port. The remaster sells no sword spell: learning the black magic spell brings it.
- **Left:** EC uses the Pixel Remaster's job stats (the combat rule); two warps of event 208 have no arrival in the remaster;
  the moogle suit's slot on SNES map 262 is unanswered.

### The last fight and the ending (2026-12-26)

Kit side: ffpr-kit PR 203 (`ff5_idmap.PARTY_OF`, `ff5_battle_forms.py`, `Ff5/BattleForms.cs`, `Ff5/EndingCards.cs`, `PartyStandIns.cs`).

- **Which party:** the last fight (event 1924, SNES formation 495) is the remaster's party 504: Exdeath, then Neo Exdeath
  (party 608) by its own battle script. Up to 0.1.18 the port took party 496.
- **Forms that come later:** an SNES formation can hide monsters until another one falls. The port had put them all on the
  field at once, and party 478 then never ended. Each form is a party of its own now, brought in by a battle script
  (`KIT:next_form`); the portal boss (events 1468/1447, party 492: monsters 381, 382, 383) is one of these.
- **The ending's end:** `B6 F0` (the credits) goes over to the remaster's own `sc_e_0162_47`: the staff roll, four closing
  pictures, the clear save, the title. Before, the event ended with the party standing on a map.
- **The closing pictures** take Krile, Faris, Lenna and Bartz one by one, each with a battle and a record card. Up to
  0.1.20 most games ended with Galuf still in the party; the ending's "Krile joins" then found no free place, and the first
  picture never came up, until Galuf stood in for her in the battle and on the card. Seeds made with the kit's own party
  changes ("Party changes") turn Galuf into Krile there, as the SNES does, so the picture and the card are hers whoever
  arrived. Played to the end on 2026-12-26 from a party with Galuf and from one with Krile. The stand-in stays for older seeds.
- **Testing:** `snesev walk start last 569 1 509 c30,18 secs=5400 fight=own` steps on the fight's cell and leaves the
  monsters their own HP (other walks set them to 1 HP). `keepalive fit` keeps the test's party on its feet.
- **A known log line:** when the button is pressed during a scene, the remaster's own check for something to talk to
  (`FieldPlayerKeyController.OnKeyDown`) can log a NullReferenceException. It asks each figure for its data, and the
  remaster's own party figures (`ResidentPartyEntity`, the ones a scene sets walking) have none. The kit makes no such
  figure. The press then does nothing, and the buttons work again after the scene (2026-12-26, on SNES maps 414 and 509).
  The release gate accepts exactly this error, in the two cases that press the button during a scene.

### Every event fight (2026-12-26)

`python -B tools/cd_fights.py` plays every battle of a seed in the game to its own end (kit `docs/port-audit.md`, "The
fight runner"); `--data` compares the bosses' data with the seed's ROM without the game. Each fight and its
result: `docs/event-fights.md`. What it found:

- **The last battle in the middle of the Pyramid.** Career Day has no snakes and no mummies in the Pyramid of Moore, and gave the
  snakes' battle number to its last battle. The remaster's own snakes still came out of the walls there, two of them a
  second after the party came in, and whoever they touched fought Exdeath and Neo Exdeath. The snakes, the mummies, the
  Machine Heads and others who wait outside a room for a scene of the remaster's stay away now (kit `NativeScripts.left_behind`).
- **Three monsters missing on Xezat's Fleet.** On the SNES five Gobbledygooks stand on deck once the attack has begun, and four
  of them fight. In the port one did: the others waited for a scene of the remaster's own. They stand in their places now.
- **Boss data the port lost.** Every seed gives 70 to 80 bosses another attack count; the port kept vanilla's. The rebuilt
  bosses (Omega, Shinryu, Exdeath, the portal boss) also have elements, immunities, a kind and starting statuses of their own.
- **Later forms.** The remaster keeps a row of its own for each later stage of a boss (Necrophobe, Tonberry, Metamorph,
  Zephyrus). They kept vanilla's HP, EXP and drops, so a seed's Necrophobe grew back to 44,044 HP and gave no EXP.
- **The portal boss** (event 1468) uses monster 381's current name in the timer, tracker and practice list. The original message key is shared with Liquid Flame and no longer identifies the portal boss after the port splits the names.
  It is drawn as another monster by seed (Cherie, Iron Giant, or three different ones in a trio).
  The port showed the three bosses whose rows it took. Its own colors aren't ported: the forms look alike.
- **Backgrounds.** A shuffled boss brought the background of its own home along: in a seed, more than half of the event fights were
  fought in front of another place. On the SNES the event or the map names it (`$1124`, byte 24 of a map's properties), so
  the port now goes by the place (kit `port_ff5.battle_places`). Four battles are fought in two places and have one of them.
  A monster in a box stood before a grass field in caves and towers: the port named the row of the battle's number,
  which the game's own boxes don't use. It has its room's now.
- **A boss that changes form paid for each form.** The remaster counts the form a boss left; its own have 0 EXP, a seed's
  have theirs. ArchaeAvis paid five times over, with five drops, and Gilgamesh twice (kit `PrKit/Ff5/FormRewards.cs`).
- **Bosses who raise each other paid for every fall.** Triton, Nereid and Phobos were beaten ten times in one fight and paid 66,670 EXP
  for 20,001. On the SNES each pays once, as whoever lies there at the end; so they do now (the same file).
- **The scene that never went on.** After a won fight the screen could stay dark for good, when the event faded in while the
  game still did (events 42 and 1303: the first fight at the Tycoon Meteorite was one).
- **Nothing happened until the party stepped off and on again.** FF V looks at the cell the party rests on, not only at a step
  onto it. So Ramuh's fight never began after "yes", and a ward behind a beaten boss or a scene in several parts waited for a step
  (about 60 cells). The router now looks once an event is over (dialect `cell_after_event`).
- **A lost fight's event went on.** After a battle the port waited 1800 frames for the field, then played the rest of the
  event as if the fight had been won, behind the Game Over menu or the title: whoever stayed there that long (30 s at 60 frames
  a second) got a New Game that hung before the hero's name. The event ends with its game now, by "Load" and by "Return to Title".
- **The two-cell hop.** Action 06 makes a person's next step two cells long (measured on the SNES in the fourteen events that use
  it). The port walked one cell, so after the jump pads of the Ship Graveyard and a dozen other scenes the party stood in the wrong cell
  (dialect action `leap`).
- **The party went back after a fight.** Every step a scene had made before its fight was lost: 47 events, from one cell
  (ArchaeAvis) to nine (the jump pads to the Chimera Brain). As a battle starts, the game puts the party where its scenes' view
  stands (the interpreter's entity 0), and the port never moved that one.
- **The picture stayed where a scene began.** For the same reason: the party walked off the screen, and a look around over a
  hidden party (event 1089) never came. The remaster's own scenes move the view with the party's steps and
  point the camera at it; the port's do now (dialect `view_follows_party`).
- **Walking on under a scene.** With the direction still held as the party stepped onto a trigger, it took one more step, and
  that is where it stood when the scene was over. The field now takes no input while an event runs (kit `PrKit/FieldInput.cs`).
- **Bartz beside the hidden party.** In events 96, 1089 and 1447 the SNES hides the party and moves an object of the room that
  looks like the leader. The remaster has one figure for both, and it took both's steps: after the crystal's scene in the
  Tower of Walse (96) the party stood three cells off. While both are out, the figure takes the object's steps, the party's move the view.
- **Chests that are only furniture.** Six chests in Moore's inn, Surgate Castle's basement and the Phantom Village's armor shop hold
  nothing on the SNES. The remaster never filled them in and left the flags of Castle Tycoon's first two chests on them, so
  the port gave them those chests' rewards a second time, and a monster-in-a-box among them never came back from its fight. Nobody
  can open them now (kit `pr_chests.dummies`).

### Every attack against the ROM's own battle code (2026-12-27)

`python -B tools/cd_audit.py run --audit damage` runs the SNES battle code on the seed's ROM and on the plain game's ROM with the
port's rows in it, and compares every weapon, piece of armor, monster, spell, item and job command (kit `docs/rom-judge.md`).
It reads no table a person wrote. The spells, monsters, armor, items and commands were all right already but for two bits of one
monster. The weapons were not: the seed with random weapons (`web-options-5002`) had 94 differences.

- **A random weapon was still partly the old one.** The port gave it its power, its hit rate and its spell. It kept the old
  weapon's stats, elements, elements made stronger, critical hits, the spell it casts when used as an item (and whether it
  breaks), the job command that comes in place of a blow, the creatures it is made against, and whether Magic Sword goes
  on it. All of these come from the seed now (`port_ff5.port_weapon_effects`, `port_weapon_numbers`).
- **Weapons made against toads or "heavy" monsters.** The remaster has no such kinds of monster. A seed with such a weapon gets
  them (`port_new_kinds`).
- **Six weapons the remaster treats by name.** Double Lance strikes twice, the Masamune goes first, the Wonder Rod casts one spell
  after another, and the Guardian, the Hardened Dagger and the Defender block blows, whatever the data says. Where a seed made
  another weapon of one, that is gone now (kit `PrKit/Ff5/WeaponRules.cs`, `combat.json` `weapon_rules`).
- **The Chicken Knife and the Brave Blade, in every seed.** Career Day gives both their full power from the start ("max power in
  battle", `open_world.asm`). The port went by the party's real escapes, so the knife began at next to nothing and the blade got
  weaker with each escape. They count what the mod's code counts now (`cd_basedata.ESCAPES`; a test holds it against the
  base ROMs).
- **The Life Staff and the Cursed Shield, in every seed.** FF V holds both and never gives them; Career Day does, on rows the port
  adds. The staff's row had no attack routine (the only weapon of the game without one) and none of the spell or stats a seed
  gave it, and the shield kept off what the Genji Shield does, which it was copied from. Both are the seed's own now
  (`port_ff5.add_gear`, `armor_gifts`).
- **Left:** the last battle's Exdeath (monster 14D) can dodge bows and whips one time in ten, and can't be scanned. The remaster's
  data has no word for either bit. It is the audit's one baseline entry.

## Goal: seeds made in the game's menu, the Worlds Collide way (user, 2026-12-10)

The player picks Career Day's options on a seed screen in the game and the seed is made there, as in
Worlds Collide (kit `PrKit/Seeds`: `SeedScreen`, `SeedGenerator`, `SeedLibrary`, `EmbeddedPython`).
Career Day suits this better than Worlds Collide did:

- **The generator never reads a ROM.** `conductor.randomize()` draws from its own CSV tables and
  returns `(spoiler, patch)` as text; the ROM is only touched afterwards, by `asar`. So there is no
  ROM-free step to build (Worlds Collide needed `wc_basedata.py`, Beyond Chaos `bc_basedata.py`).
- **A seed's patch is mostly byte writes**: `org $address` / `db $bytes` (about 120 and 117 templates
  in the generator), with a few code snippets (about 40 `STA` lines). In game we read those writes
  ourselves, with no `asar`, and the FF V idmap turns each address into the PR table cell or event it
  stands for. The code snippets go to the 65816 Engine, or become plugin rules if there are few.
- **The base is the same for every seed** (`ffv_careerday.ips` and the 247 asm files): ported once on
  the dev PC by `port.py --rom` and shipped as PR data (events for the VM, tables, Career Day's own
  text), never as ROM bytes.
- **Text:** Career Day's English base is the RPGe fan translation. The port uses the PR's own English
  for vanilla lines and ships only the lines Career Day wrote, so RPGe's text is not shipped.
- `tools/<mod>_seed.py` runs `conductor` in the embedded Python, isolated (as `wc_seed.py` does);
  `ai_parser.py` reads its boss AI text files from the shipped generator folder.

## Permission: granted (2026-12-10)

**caerulius added an MIT license to the repo** (commit `cfea38f`, "Copyright (c) 2026 caerulius"),
after the user asked on their Discord: "It's good in perpetuity. Go crazy." So the generator and data
built from their patch may ship, with the MIT notice kept in the mod (a `LICENSE-career-day` file in
the release and the credit). RPGe's text still isn't shipped (see Text above).

Contacts, for credit and for questions:

| Who | Where | Notes |
| --- | --- | --- |
| **Studio Big Bridge Discord**, "FFV: Career Day" | https://discord.gg/6Yw6HbK | The readme sends all questions here; the invite is live (made by cleartonic; checked 2026-12-10) |
| caerulius | github.com/caerulius (repo owner, 277 commits), twitter.com/caerulius | |
| cleartonic | github.com/cleartonic (250 commits), twitter.com/cleartonic, Discord cleartonic | |
| Studio Big Bridge | twitter.com/studiobigbridge, ko-fi.com/studiobigbridge | |

What to ask for: running their generator (Python and CSV tables) inside the mod, shipping PR data
ported from the Career Day / Project Demi base patch (events, tables, their new text), and using the
Career Day name, with credit and links to their site and Discord. Not needed: RPGe (its text isn't
shipped) or SamuraiGoroh (thanked for documentation only).

## Needed to go on

- The user's Japanese FF V ROM in `build/ff5/` (dev only; found 2026-12-10, CRC32 `c1bc267d`). Not run:
  `asar.exe`, `CareerDayGui*.exe` or the generator. The test bed uses the IPS files with our own
  patcher, or a seed the user makes on the site.
- Player releases: keep the MIT notice and credit (permission above).
- Void Divergence, the other FF V mod on the list, may be a fixed patch: a simpler first yardstick.

## Left from the architecture review (2026-12-26)

The review itself is ffpr-kit#198 and ff5pr-career-day#43. These four change what a game or a port does, so each waits
for its own check:

- **FF IV's NPC switches.** The shared router (`SnesEventRouter.Shown`) takes FF VI's first NPC switch, 0x300, when a game
  names none. FF IV's switches lie below it, so by the constants every FF IV NPC reads as "always shown" (read, not seen
  in the game). The first switch belongs in each game's event dialect. Needs an FF IV check in the game.
- **Who is in the party.** `PartyState` answers by status id, `SnesEventRunner.Host.PartyCharacters` by character id (FF VI
  only). One of them should go. Needs an FF VI check in the game.
- **The ability shop's number.** `ff5_mod_code.ABILITY_SHOP = 0xC0` is Career Day's own number in a kit file of FF V's. The
  mod should hand it in. That changes a recorded fact's key, so do it with the next rebuild of both `cd_base*.bin`.
- **One script-command writer.** `port_ff5.script_op` and `snes_event_common.pr_op` do the same job, but one writes `0` and
  the other `0.0`. Merging them changes port files, so do it with a port version bump. `ai_compile.mn` and
  `port_merchants.op` (FF VI) are further copies.

## Magic shop prices (fixed 2026-12-26, port version 12)

`ReindexShop` (`$C2/F2BF`) reads a magic shop's prices from the mod's own table at `$F80000`, and an ability shop's from
`$F80200`. Up to 0.1.19 the port read only the second one: on seed 20261213, 69 of the 89 spells for sale cost the wrong
amount and 44 of them nothing (the remaster never sells spellblade, blue magic, summons or songs). Now
`ff5_mod_code.spell_prices` finds the first table and `port_ff5.port_spell_prices` writes the ability rows' `buy`.

## The party after a shop (fixed 2026-12-26)

Up to 0.1.19 the party stayed locked in place after any shop an event opened, which is every shop in the port. The
remaster's shop leaves the field in its Event state for its own script runner to end, and the event host doesn't use that
runner. The kit's `SnesEventPrHost` now ends the state itself, and `KIT:shop` lasts until the field is back. The gate plays
it with a real shopkeeper: buy, close, walk away (`cd-0120`).
