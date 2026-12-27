# Every event fight, played to its end

What `python -B tools/cd_fights.py` (kit `docs/port-audit.md`, "The fight runner") showed on 2026-12-26: a party of level 99
fights by auto battle, the monsters keep their own HP, and nobody ends a battle. "Won" means that the right monsters came, all
of them were drawn in the picture, each form followed the last, the battle ended in a win by itself, rewards and flags came
once as in the seed's ROM, and the party could walk afterwards. `(+2)`: two more events start the same fight.

The laptop the test game runs on went off the network at 22:50 that day, in the middle of the replays. Until they are done:

- **35 fights of web-12345 are not played** (8 event fights, 25 boxes, 2 battles of the port's own), and 5 must be played again.
- **Three fixes are tested only without the game**: a trigger under a standing party runs once an event is over (Ramuh, the
  ward behind Necrophobe), a boss that changes form pays once (ArchaeAvis, Gilgamesh), a battle has its place's background.
- **No loss and no escape is played.** Four losses and seven escapes are picked: events 66, 1468, 1827 and the Shinryu box to
  lose; events 1126 (both formations), four boxes and battle 114 to run from.
- Left out on purpose: the seeds web-777, web-shops, web-plain and legacy-20261213, whose fights differ only in the regular monsters of
  their boxes.

To go on, in the order of what matters:

```
python -B tools/cd_fights.py --only web-12345 --fight event:681 event:1696 event:1303 event:1304 event:1683 event:104 event:494 event:86 event:221 event:427
python -B tools/cd_fights.py --only web-12345 --fight event:1468 event:1670 event:1684 event:1700 event:1705 event:1716 event:1765 event:1827 event:1864 event:1870 event:1924 event:164 event:1490 box party
python -B tools/cd_fights.py --only web-12345 --flee --fight event:1126 box:Map_20010:e15 box:Map_20161_3:e5 box:Map_30541_10:e5 box:Map_30601_3:e14 party:114
python -B tools/cd_fights.py --only web-12345 --lose --fight event:66 event:1468 event:1827 box:Map_30601_3:e14
```

## Seed web-12345: every event fight

| Fight | Where | Monsters | Then | Result |
|---|---|---|---|---|
| event 42 (+2) | Tycoon Meteorite (Map_30010) | Goblin x2 | - | won |
| event 66 | Wind Shrine (Map_30041_4) | Leviathan | - | won |
| event 72 | Tycoon Meteorite (Map_30011_1) | Antlion | Antlion | won |
| event 86 | Ship Graveyard (Map_30060) | Chimera Brain | - | won; the runner found no way to step off the jump pads |
| event 90 | North Mountain (Map_30100) | Siren | - | won |
| event 94 | Water Tower (Map_20041_15) | Gilgamesh1 | - | won |
| event 96 | Tower of Walse (Map_30121_10) | Cray Claw | - | won |
| event 104 (+1) | Karnak (Map_20061_1) | Carbuncle | - | replay: the runner left before the countdown began the fight |
| event 114 | Karnak Castle (Map_20070) | Catastrophe | - | won |
| event 119 | Torna Canal (Map_30050) | Cur Nakk x3, Sergeant | - | won |
| event 120 | Library of the Ancients (Map_20221_12) | Magissa | - | won |
| event 136 | Desert of Shifting Sands (Map_30170) | Tyrannosaur | - | won |
| event 164 | Ronka Ruins (Map_30191_6) | Catoblepas | - | won; replay for its place's background |
| event 168 | Ronka Ruins (Map_30191_1) | Bahamut | - | won |
| event 173 (+1) | Ronka Ruins (Map_30190) | Flame Thrower x2 | - | won |
| event 173, rarer formation | Ronka Ruins (Map_30190) | Rocket Launcher x2 | - | won |
| event 174 (+1) | Ronka Ruins (Map_30190) | Rocket Launcher x2 | - | won |
| event 174, rarer formation | Ronka Ruins (Map_30190) | Flame Thrower x2 | - | won |
| event 190 (+1) | Guardian Tree (Map_20240) | Odin | - | won |
| event 221 | Fire-Powered Ship (Map_30150) | Wendigo x4 | - | won; no step after it, a vehicle left behind (fixed in kit #217) |
| event 223 | Death Valley (Map_30450) | Halicarnassus | - | won |
| event 241 | Castle of Bal (Map_20190) | Wing Raptor | - | won |
| event 247 | Drakenvale (Map_30300) | Calofisteri | - | won |
| event 264 | Barrier Tower (Map_30360) | Atomos | - | won |
| event 427 | Underground Waterway (Map_30241_1) | Dragon Pod | Dragon Pod, Dragon Flower x3 | won; replay: the runner stood in a bad place for the step |
| event 494 | Tower of Walse (Map_30121_10) | Titan | - | replay: the runner said yes, and the fight follows a no |
| event 681 | Castle of Bal (Map_20191_6) | Ramuh | - | replay: nothing began after "yes" (fixed, not seen in the game) |
| event 735 | Xezat's Fleet (Map_30320) | Garula | - | won |
| event 786 (+1) | World Map (Map_40017) | Gobbledygook | - | won |
| event 790 | Xezat's Fleet (Map_30320) | Gobbledygook | - | won |
| event 827 | Castle Exdeath (Map_30221_6) | Gilgamesh3 | Gilgamesh3, Enkidu | won |
| event 1049 (+3) | Western Valley (Map_40001) | Goblin x2 | - | won |
| event 1090 | Guardian Tree (Map_30431_1) | Apanda | - | won |
| event 1111 | Fire-Powered Ship (Map_30151_21) | Melusine | - | won |
| event 1121 | Library of the Ancients (Map_20221_8) | Abductor | - | won |
| event 1126 | Library of the Ancients (Map_20221_3) | Page 32 | Page 64 | won |
| event 1126, rarer formation | Library of the Ancients (Map_20221_3) | Page 32 | Page 64 → Page 128 → Page 256 → Page 128 → Page 64 → Page 32 | won |
| event 1183 (+1) | Ronka Ruins (Map_30190) | Flame Thrower x2 | - | won |
| event 1183, rarer formation | Ronka Ruins (Map_30190) | Rocket Launcher x2 | - | won |
| event 1184 (+1) | Ronka Ruins (Map_30190) | Rocket Launcher x2 | - | won |
| event 1184, rarer formation | Ronka Ruins (Map_30190) | Flame Thrower x2 | - | won |
| event 1196 | Karnak Meteorite (Map_30141_2) | Adamantoise | - | won |
| event 1198 | Walse Meteorite (Map_30130) | Soul Cannon, Launcher x2 | - | won |
| event 1201 | Walse Meteorite (Map_30131_2) | Gargoyle x2 | - | won |
| event 1203 | Karnak Meteorite (Map_30141_2) | Adamantoise | - | won |
| event 1204 | Walse Meteorite (Map_30130) | Soul Cannon, Launcher x2 | - | won |
| event 1205 | Walse Meteorite (Map_30131_2) | Gargoyle x2 | - | won |
| event 1219 | Karnak Castle (Map_20071_7) | Minotaur | - | won |
| event 1273 | North Mountain (Map_30110) | Karlabos | - | won |
| event 1303 | Castle Exdeath (Map_30441_17) | Liquid Flame | Liquid Flame → Liquid Flame → Liquid Flame → Liquid Flame | won |
| event 1304 | Castle Exdeath (Map_30441_19) | Omniscient | - | replay: Omniscient begins again at every blow with a weapon; the runner now uses magic |
| event 1310 | Castle Exdeath (Map_30441_22) | Exdeath | - | won |
| event 1387 | Fork Tower - White Tower (Map_30501_8) | Ifrit | - | won |
| event 1388 | Fork Tower - Black Tower (Map_30491_8) | Twintania | - | won |
| event 1401 | Island Shrine (Map_30471_16) | Phobos, Triton, Nereid | Nereid, Triton, Phobos → Phobos, Triton, Nereid → Nereid, Triton, Phobos → Triton, Phobos, Nereid | won |
| event 1456 | Pyramid of Moore (Map_30460) | Guardian x4 | - | won |
| event 1468 | World Map (Map_40006) | SomberMage | SomberMage → SomberMage | won |
| event 1474 | Great Sea Trench (Map_30611_1) | Carbuncle | - | won |
| event 1490 | Pyramid of Moore (Map_30461_16) | Odin | - | won; replay for its spell (the party knew it already) |
| event 1626 | Istory Falls (Map_30521_9) | Gilgamesh2 | - | won |
| event 1660 (+5) | The Rift (Map_30591_7) | Alte Roite | Jura Aevis | won |
| event 1670 | The Rift (Map_30591_7) | Bone Dragon, Zombie Dragon, Golem | Golem | won; replay for its place's background |
| event 1671 | The Rift (Map_30591_7) | Famed Mimic Gogo | - | won |
| event 1677 | Interdimensional Rift (Map_30581_1) | Azulmagia | - | won |
| event 1680 (+1) | The Rift (Map_30591_10) | Gilgamesh4 | Gilgamesh4 | won |
| event 1683 | Island Shrine (Map_30471_1) | Archeoaevis | Archeoaevis → Archeoaevis → Archeoaevis → Archeoaevis | won |
| event 1684 | Istory Falls (Map_30521_1) | Byblos | - | won |
| event 1696 | The Rift (Map_30590) | Barrier x4, Necrophobe | - | replay: the run hung before it |
| event 1700 | Interdimensional Rift (Map_30601_4) | Hole x3 | - | **not played** |
| event 1705 | Interdimensional Rift (Map_30570) | Ice Commander x3, Shiva | - | **not played** |
| event 1716 | Great Sea Trench (Map_30611_13) | Purobolos x6 | - | **not played** |
| event 1765 (+12) | Gil Cave (Map_30251_1) | Gil Turtle | - | **not played** |
| event 1827 | Interdimensional Rift (Map_30601_5) | Exdeath | - | **not played** |
| event 1864 | Fork Tower - Black Tower (Map_30491_8) | Twintania | - | **not played** |
| event 1870 | Interdimensional Rift (Map_30571_2) | Omega | - | **not played** |
| event 1924 | Interdimensional Rift (Map_30601_5) | Exdeath | - | **not played** |
| box e15 | Tule (Map_20010) | Istory Lythos | - | **not played** |
| box e22 | Karnak Castle (Map_20071_6) | Undead Husk x2 | - | **not played** |
| box e18 | Karnak Castle (Map_20071_10) | Stroper x2 | - | **not played** |
| box e3 | Karnak Castle (Map_20071_16) | Stroper x2 | - | **not played** |
| box e5 | Moore (Map_20161_3) | Istory Lythos | - | **not played** |
| box e3 | Surgate Castle (Map_20171_4) | Istory Lythos | - | **not played** |
| box e3 | Phantom Village (Map_20201_6) | Istory Lythos | - | **not played** |
| box e9 | Barrier Tower (Map_30331_5) | Acrophies x4 | - | **not played** |
| box e9 | Barrier Tower (Map_30351_1) | Acrophies x4 | - | **not played** |
| box e11 | Pyramid of Moore (Map_30461_9) | Blue Dragon x3 | - | **not played** |
| box e66 | Pyramid of Moore (Map_30461_12) | Galajelly x2, Mammon x2, Mini Magician | - | **not played** |
| box e74 | Pyramid of Moore (Map_30461_13) | Frost Bull x2, Spizzner | - | **not played** |
| box e3 | Island Shrine (Map_30471_5) | Covert | - | **not played** |
| box e10 | Island Shrine (Map_30471_13) | Mecha Head | - | **not played** |
| box e5 | Phoenix Tower (Map_30541_5) | Magic Pot | - | **not played** |
| box e6 | Phoenix Tower (Map_30541_5) | Magic Pot | - | **not played** |
| box e5 | Phoenix Tower (Map_30541_10) | Magic Pot | - | **not played** |
| box e6 | Phoenix Tower (Map_30541_10) | Magic Pot | - | **not played** |
| box e5 | Phoenix Tower (Map_30541_15) | Magic Pot | - | **not played** |
| box e6 | Phoenix Tower (Map_30541_15) | Magic Pot | - | **not played** |
| box e5 | Phoenix Tower (Map_30541_20) | Magic Pot | - | **not played** |
| box e6 | Phoenix Tower (Map_30541_20) | Magic Pot | - | **not played** |
| box e5 | Phoenix Tower (Map_30541_25) | Magic Pot | - | **not played** |
| box e6 | Phoenix Tower (Map_30541_25) | Magic Pot | - | **not played** |
| box e14 | Interdimensional Rift (Map_30601_3) | Shinryu | - | **not played** |
| battle 114 | Island Shrine (Map_30471_13) | Prototype | - | **not played** |
| battle 428 | Island Shrine (Map_30471_5) | Pantera | - | **not played** |

## Other seeds: fights the first has not

| Fight | Where | Monsters | Then | Result |
|---|---|---|---|---|
| web-bosses, event 1310 | Castle Exdeath (Map_30441_22) | Exdeath | - | won |
| web-options-5002, event 1310 | Castle Exdeath (Map_30441_22) | Exdeath | - | won |
| web-4242, event 1468 | World Map (Map_40006) | Force, Velocity, Torque | - | won; places and the step after it not measured |
| legacy-31337, event 1468 | Pyramid of Moore (Map_30461_1) | Grand Mummy | - | won; places not measured, and a random battle came on the step after it |
| web-bosses, event 1468 | World Map (Map_40006) | Tetsudono | Tetsudono → Tetsudono | won |
| web-options-5002, event 1468 | World Map (Map_40006) | SomberMage | SomberMage → SomberMage | won, then dark for good (fixed; seen fixed in events 42 and 1303) |
| web-bosses, event 1680 (+1) | The Rift (Map_30591_10) | Apanda | - | won |
| web-bosses, event 1696 | The Rift (Map_30590) | Gilgamesh4 | Gilgamesh4 | won |
| web-bosses, event 1827 | Interdimensional Rift (Map_30601_5) | Halicarnassus | - | won |
| web-bosses, event 1827, rarer formation | Interdimensional Rift (Map_30601_5) | Exdeath | Neo Exdeath x5 | won |
| web-bosses, event 1924 | Interdimensional Rift (Map_30601_5) | Halicarnassus | - | won |
| web-4242, box e4 | Tule (Map_20011_1) | Page 32 | Page 128 | won; places and the step after it not measured |
| legacy-31337, box e1 | Tule (Map_20011_2) | Harvester x2, Doublizard | - | won; places and the step after it not measured |
| legacy-31337, box e24 | Karnak Castle (Map_20071_1) | Goblin | - | won; places and the step after it not measured |
| legacy-31337, box e25 | Karnak Castle (Map_20071_1) | Goblin | - | won; places and the step after it not measured |
| web-4242, box e7 | Karnak Castle (Map_20071_5) | Octokraken x2 | - | won; places and the step after it not measured |
| web-4242, box e22 | Karnak Castle (Map_20071_6) | Octokraken x2 | - | won; places and the step after it not measured |
| legacy-31337, box e14 | Karnak Castle (Map_20071_10) | Nutkin x3 | - | won; places and the step after it not measured |
| web-4242, box e3 | Karnak Castle (Map_20071_13) | Poltergeist x2 | - | won; places and the step after it not measured |
| legacy-31337, box e7 | Barrier Tower (Map_30331_5) | Goblin | - | won; places and the step after it not measured |
| web-4242, box e9 | Barrier Tower (Map_30331_5) | Lycaon x2, Poison Eagle, Bone Dragon | - | won; places and the step after it not measured |
| web-4242, box e9 | Barrier Tower (Map_30351_1) | Lycaon x2, Poison Eagle, Bone Dragon | - | won; places and the step after it not measured |
| legacy-31337, box e3 | Barrier Tower (Map_30371_1) | Nix x2 | - | won; places and the step after it not measured |
| legacy-31337, box e10 | Pyramid of Moore (Map_30461_7) | Mammon x2, Galajelly, Imp | - | won; places and the step after it not measured |
| web-4242, box e11 | Pyramid of Moore (Map_30461_9) | Metamorph | - | won; places and the step after it not measured |
| legacy-31337, box e49 | Pyramid of Moore (Map_30461_10) | Shadow x2, Triffid | - | won; places and the step after it not measured |
| legacy-31337, box e52 | Pyramid of Moore (Map_30461_10) | Gorgimera x2 | - | won; places and the step after it not measured |
| web-4242, box e86 | Pyramid of Moore (Map_30461_14) | Spizzner x3 | - | won; places and the step after it not measured |
| web-4242, box e99 | Pyramid of Moore (Map_30461_15) | Drippy x2, Bone Dragon | - | won; places and the step after it not measured |

