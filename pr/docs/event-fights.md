# Every event fight, played to its end

What `python -B tools/cd_fights.py` (kit `docs/port-audit.md`, "The fight runner") showed on 26 and 27 December 2026: a party of
level 99 fights by auto battle, the monsters keep their own HP, and nobody ends a battle. "Won" means that the right monsters came,
all of them were drawn in the picture, each form followed the last, the battle ended in a win by itself, nothing was paid twice,
rewards and flags came once as in the seed's ROM, and the party could walk afterwards. `(+2)`: two more events start the same fight.

- What it found, and what was done about it: `docs/ff5-career-day-scope.md`, "Every event fight".
- Every line-up that the audit's eleven seeds can bring is in the list once, with the seed it was played in.
- Escapes and losses: "Run from" had to leave the box shut and pay nothing. After "Lost" the game goes to its Game Over menu; there
  "Return to Title" and a New Game were played for each, and "Load" for event 66.
- Event 104 (Carbuncle in Karnak) is not in the list: since the event stops its own countdown, no other fight can begin there.
- The wheel in Castle Exdeath (events 1298 to 1301) is not in the list either: Career Day left it as it is in the original
  game, and the remaster's own script fights there. Its Abductor was won on the wheel, four times; Imp, Oiseaurare and
  Jackanapes were put on by hand and won.

To play them all again, or a few:

```
python -B tools/cd_fights.py --only web-12345
python -B tools/cd_fights.py --only web-12345 --fight event:1468 box
python -B tools/cd_fights.py --only web-12345 --flee --fight event:1126 box:Map_30541_10:e5
python -B tools/cd_fights.py --only web-12345 --lose --fight event:66 event:1468 event:1827 box:Map_30601_3:e14
```

## Seed web-12345: every event fight

| Fight | Where | Monsters | Then | Result |
|---|---|---|---|---|
| event 42 (+2) | Tycoon Meteorite (Map_30010) | Goblin x2 | - | won |
| event 66 | Wind Shrine (Map_30041_4) | Leviathan | - | won |
| event 72 | Tycoon Meteorite (Map_30011_1) | Antlion | Antlion | won |
| event 86 | Ship Graveyard (Map_30060) | Chimera Brain | - | won |
| event 90 | North Mountain (Map_30100) | Siren | - | won |
| event 94 | Water Tower (Map_20041_15) | Gilgamesh1 | - | won |
| event 96 | Tower of Walse (Map_30121_10) | Cray Claw | - | won |
| event 114 | Karnak Castle (Map_20070) | Catastrophe | - | won |
| event 119 | Torna Canal (Map_30050) | Cur Nakk x3, Sergeant | - | won |
| event 120 | Library of the Ancients (Map_20221_12) | Magissa | - | won |
| event 136 | Desert of Shifting Sands (Map_30170) | Tyrannosaur | - | won |
| event 164 | Ronka Ruins (Map_30191_6) | Catoblepas | - | won |
| event 168 | Ronka Ruins (Map_30191_1) | Bahamut | - | won |
| event 173 (+1) | Ronka Ruins (Map_30190) | Flame Thrower x2 | - | won |
| event 173, rarer formation | Ronka Ruins (Map_30190) | Rocket Launcher x2 | - | won |
| event 174 (+1) | Ronka Ruins (Map_30190) | Rocket Launcher x2 | - | won |
| event 174, rarer formation | Ronka Ruins (Map_30190) | Flame Thrower x2 | - | won |
| event 190 (+1) | Guardian Tree (Map_20240) | Odin | - | won |
| event 221 | Fire-Powered Ship (Map_30150) | Wendigo x4 | - | won |
| event 223 | Death Valley (Map_30450) | Halicarnassus | - | won |
| event 241 | Castle of Bal (Map_20190) | Wing Raptor | - | won |
| event 247 | Drakenvale (Map_30300) | Calofisteri | - | won |
| event 264 | Barrier Tower (Map_30360) | Atomos | - | won |
| event 427 | Underground Waterway (Map_30241_1) | Dragon Pod | Dragon Pod, Dragon Flower x3 | won |
| event 494 | Tower of Walse (Map_30121_10) | Titan | - | won |
| event 681 | Castle of Bal (Map_20191_6) | Ramuh | - | won |
| event 735 | Xezat's Fleet (Map_30320) | Garula | - | won |
| event 786 (+2) | Xezat's Fleet (Map_30320) | Gobbledygook | - | won |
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
| event 1304 | Castle Exdeath (Map_30441_19) | Omniscient | - | won |
| event 1310 | Castle Exdeath (Map_30441_22) | Exdeath | - | won |
| event 1387 | Fork Tower - White Tower (Map_30501_8) | Ifrit | - | won |
| event 1388 | Fork Tower - Black Tower (Map_30491_8) | Twintania | - | won |
| event 1401 | Island Shrine (Map_30471_16) | Phobos, Triton, Nereid | Nereid, Triton, Phobos → Phobos, Triton, Nereid | won |
| event 1456 | Pyramid of Moore (Map_30460) | Guardian x4 | - | won |
| event 1468 | World Map (Map_40006) | SomberMage | SomberMage → SomberMage | won |
| event 1474 | Great Sea Trench (Map_30611_1) | Carbuncle | - | won |
| event 1490 | Pyramid of Moore (Map_30461_16) | Odin | - | won |
| event 1626 | Istory Falls (Map_30521_9) | Gilgamesh2 | - | won |
| event 1660 (+5) | The Rift (Map_30591_7) | Alte Roite | Jura Aevis | won |
| event 1670 | The Rift (Map_30591_7) | Bone Dragon, Zombie Dragon, Golem | Golem | won |
| event 1671 | The Rift (Map_30591_7) | Famed Mimic Gogo | - | won |
| event 1677 | Interdimensional Rift (Map_30581_1) | Azulmagia | - | won |
| event 1680 (+1) | The Rift (Map_30591_10) | Gilgamesh4 | Gilgamesh4 | won |
| event 1683 | Island Shrine (Map_30471_1) | Archeoaevis | Archeoaevis → Archeoaevis → Archeoaevis → Archeoaevis | won |
| event 1684 | Istory Falls (Map_30521_1) | Byblos | - | won |
| event 1696 | The Rift (Map_30590) | Barrier x4, Necrophobe | Necrophobe → Necrophobe, Gilgamesh | won |
| event 1700 | Interdimensional Rift (Map_30601_4) | Hole x3 | Hole x2, Sandworm → Hole x2, Sandworm → Hole x2, Sandworm → Hole x2, Sandworm | won |
| event 1705 | Interdimensional Rift (Map_30570) | Ice Commander x3, Shiva | - | won |
| event 1716 | Great Sea Trench (Map_30611_13) | Purobolos x6 | - | won |
| event 1765 (+12) | Gil Cave (Map_30251_1) | Gil Turtle | - | won |
| event 1827 | Interdimensional Rift (Map_30601_5) | Exdeath | Neo Exdeath x5 | won |
| event 1864 | Fork Tower - Black Tower (Map_30491_8) | Twintania | - | won |
| event 1870 | Interdimensional Rift (Map_30571_2) | Omega | - | won |
| event 1924 | Interdimensional Rift (Map_30601_5) | Exdeath | Neo Exdeath x5 | won |
| box e15 | Tule (Map_20010) | Istory Lythos | - | won |
| box e18 | Karnak Castle (Map_20071_10) | Stroper x2 | - | won |
| box e3 | Karnak Castle (Map_20071_16) | Stroper x2 | - | won |
| box e22 | Karnak Castle (Map_20071_6) | Undead Husk x2 | - | won |
| box e9 | Barrier Tower (Map_30331_5) | Acrophies x4 | - | won |
| box e9 | Barrier Tower (Map_30351_1) | Acrophies x4 | - | won |
| box e66 | Pyramid of Moore (Map_30461_12) | Galajelly x2, Mammon x2, Mini Magician | - | won |
| box e74 | Pyramid of Moore (Map_30461_13) | Frost Bull x2, Spizzner | - | won |
| box e11 | Pyramid of Moore (Map_30461_9) | Blue Dragon x3 | - | won |
| box e10 | Island Shrine (Map_30471_13) | Mecha Head | - | won |
| box e10, rarer formation | Island Shrine (Map_30471_13) | Prototype | - | won |
| box e3 | Island Shrine (Map_30471_5) | Covert | Pantera x3 | won |
| box e3, rarer formation | Island Shrine (Map_30471_5) | Pantera | Pantera x3 | won |
| box e5 | Phoenix Tower (Map_30541_10) | Magic Pot | - | won |
| box e6 | Phoenix Tower (Map_30541_10) | Magic Pot | - | won |
| box e5 | Phoenix Tower (Map_30541_15) | Magic Pot | - | won |
| box e6 | Phoenix Tower (Map_30541_15) | Magic Pot | - | won |
| box e5 | Phoenix Tower (Map_30541_20) | Magic Pot | - | won |
| box e6 | Phoenix Tower (Map_30541_20) | Magic Pot | - | won |
| box e5 | Phoenix Tower (Map_30541_25) | Magic Pot | - | won |
| box e6 | Phoenix Tower (Map_30541_25) | Magic Pot | - | won |
| box e5 | Phoenix Tower (Map_30541_5) | Magic Pot | - | won |
| box e6 | Phoenix Tower (Map_30541_5) | Magic Pot | - | won |
| box e14 | Interdimensional Rift (Map_30601_3) | Shinryu | - | won |

## Other seeds: fights the first has not

| Fight | Where | Monsters | Then | Result |
|---|---|---|---|---|
| web-4242, event 1468 | World Map (Map_40006) | Force, Velocity, Torque | - | won |
| web-4242, box e4 | Tule (Map_20011_1) | Page 32 | Page 128 | won |
| web-4242, box e3 | Karnak Castle (Map_20071_13) | Poltergeist x2 | - | won |
| web-4242, box e7 | Karnak Castle (Map_20071_5) | Octokraken x2 | - | won |
| web-4242, box e22 | Karnak Castle (Map_20071_6) | Octokraken x2 | - | won |
| web-4242, box e9 | Barrier Tower (Map_30331_5) | Lycaon x2, Poison Eagle, Bone Dragon | - | won |
| web-4242, box e9 | Barrier Tower (Map_30351_1) | Lycaon x2, Poison Eagle, Bone Dragon | - | won |
| web-4242, box e86 | Pyramid of Moore (Map_30461_14) | Spizzner x3 | - | won |
| web-4242, box e99 | Pyramid of Moore (Map_30461_15) | Drippy x2, Bone Dragon | - | won |
| web-4242, box e11 | Pyramid of Moore (Map_30461_9) | Metamorph | - | won |
| legacy-31337, event 1468 | Pyramid of Moore (Map_30461_1) | Grand Mummy | - | won |
| legacy-31337, box e1 | Tule (Map_20011_2) | Harvester x2, Doublizard | - | won |
| legacy-31337, box e14 | Karnak Castle (Map_20071_10) | Nutkin x3 | - | won |
| legacy-31337, box e24 | Karnak Castle (Map_20071_1) | Goblin | - | won |
| legacy-31337, box e25 | Karnak Castle (Map_20071_1) | Goblin | - | won |
| legacy-31337, box e7 | Barrier Tower (Map_30331_5) | Goblin | - | won |
| legacy-31337, box e3 | Barrier Tower (Map_30371_1) | Nix x2 | - | won |
| legacy-31337, box e49 | Pyramid of Moore (Map_30461_10) | Shadow x2, Triffid | - | won |
| legacy-31337, box e52 | Pyramid of Moore (Map_30461_10) | Gorgimera x2 | - | won |
| legacy-31337, box e10 | Pyramid of Moore (Map_30461_7) | Mammon x2, Galajelly, Imp | - | won |
| legacy-31337, box e5 | Island Shrine (Map_30471_7) | Pantera | Covert x2 | won |
| legacy-20261213, box e14 | Karnak Castle (Map_20071_10) | Killer Bee x2 | - | won |
| legacy-20261213, box e24 | Karnak Castle (Map_20071_1) | Aegir x3 | - | won |
| legacy-20261213, box e7 | Barrier Tower (Map_30331_5) | Mercury Bat x5 | - | won |
| legacy-20261213, box e3 | Barrier Tower (Map_30371_1) | Mercury Bat x5 | - | won |
| legacy-20261213, box e52 | Pyramid of Moore (Map_30461_10) | King Behemoth, Gorgimera | - | won |
| web-777, box e17 | Tule (Map_20010) | Blood Slime x3 | - | won |
| web-777, box e105 | Karnak Castle (Map_20071_10) | Jackanapes | - | won |
| web-777, box e3 | Karnak Castle (Map_20071_16) | Poison Eagle x2 | - | won |
| web-777, box e8 | Karnak Castle (Map_20071_5) | Poison Eagle x2 | - | won |
| web-777, box e9 | Barrier Tower (Map_30331_5) | Kornago x3 | - | won |
| web-777, box e9 | Barrier Tower (Map_30351_1) | Kornago x3 | - | won |
| web-777, box e65 | Pyramid of Moore (Map_30461_12) | Dueling Knight x2 | - | won |
| web-777, box e88 | Pyramid of Moore (Map_30461_14) | Shield Dragon | - | won |
| web-777, box e5 | Pyramid of Moore (Map_30461_2) | Bone Dragon x2 | - | won |
| web-bosses, event 1310 | Castle Exdeath (Map_30441_22) | Exdeath | - | won |
| web-bosses, event 1468 | World Map (Map_40006) | Tetsudono | Tetsudono → Tetsudono | won |
| web-bosses, event 1680 (+1) | The Rift (Map_30591_10) | Apanda | - | won |
| web-bosses, event 1696 | The Rift (Map_30590) | Gilgamesh4 | Gilgamesh4 | won |
| web-bosses, event 1827 | Interdimensional Rift (Map_30601_5) | Halicarnassus | - | won |
| web-bosses, event 1827, rarer formation | Interdimensional Rift (Map_30601_5) | Exdeath | Neo Exdeath x5 | won |
| web-bosses, event 1924 | Interdimensional Rift (Map_30601_5) | Halicarnassus | - | won |
| web-bosses, box e1 | Tule (Map_20011_1) | Weresnake x2 | - | won |
| web-bosses, box e105 | Karnak Castle (Map_20071_10) | Lycaon | - | won |
| web-bosses, box e18 | Karnak Castle (Map_20071_10) | Goblin x3 | - | won |
| web-bosses, box e22 | Karnak Castle (Map_20071_6) | Goblin x3 | - | won |
| web-bosses, box e9 | Barrier Tower (Map_30331_5) | Magic Dragon | - | won |
| web-bosses, box e9 | Barrier Tower (Map_30351_1) | Magic Dragon | - | won |
| web-bosses, box e66 | Pyramid of Moore (Map_30461_12) | Iron Giant x2 | - | won |
| web-bosses, box e55 | Pyramid of Moore (Map_30461_15) | Cure Beast x2, Dechirer x2 | - | won |
| web-bosses, box e13 | Pyramid of Moore (Map_30461_7) | Lamia Queen, Ushabti, Rajiformes | - | won |
| web-options-5001, box e16 | Tule (Map_20010) | Doublizard x3 | - | won |
| web-options-5001, box e105 | Karnak Castle (Map_20071_10) | Gatling | - | won |
| web-options-5001, box e15 | Karnak Castle (Map_20071_10) | Gatling | - | won |
| web-options-5001, box e8 | Karnak Castle (Map_20071_5) | Ice Soldier x2 | - | won |
| web-options-5001, box e9 | Barrier Tower (Map_30331_5) | ??? x3 | - | won |
| web-options-5001, box e9 | Barrier Tower (Map_30351_1) | ??? x3 | - | won |
| web-options-5001, box e59 | Pyramid of Moore (Map_30461_12) | Lamia Queen, Ushabti, Rajiformes | - | won |
| web-options-5001, box e55 | Pyramid of Moore (Map_30461_15) | Shadow x2, Hedgehog, Python | - | won |
| web-options-5001, box e10 | Pyramid of Moore (Map_30461_6) | Metamorph | - | won |
| web-options-5002, event 1310 | Castle Exdeath (Map_30441_22) | Exdeath | - | won |
| web-options-5002, event 1468 | World Map (Map_40006) | SomberMage | SomberMage → SomberMage | won |
| web-options-5002, box e17 | Tule (Map_20010) | Treant x3 | - | won |
| web-options-5002, box e19 | Karnak Castle (Map_20071_10) | Skeleton x3 | - | won |
| web-options-5002, box e3 | Karnak Castle (Map_20071_13) | Pas de Seul | - | won |
| web-options-5002, box e3 | Karnak Castle (Map_20071_16) | Skeleton x3 | - | won |
| web-options-5002, box e9 | Barrier Tower (Map_30331_5) | Fairy Orc x3 | - | won |
| web-options-5002, box e9 | Barrier Tower (Map_30351_1) | Fairy Orc x3 | - | won |
| web-options-5002, box e11 | Pyramid of Moore (Map_30461_6) | Bone Dragon x2 | - | won |
| web-options-5002, box e11 | Pyramid of Moore (Map_30461_7) | Steel Fist | - | won |
| web-options-5002, box e11 | Pyramid of Moore (Map_30461_9) | Tonberry | Tonberry → Tonberry → Tonberry | won |
| web-options-5003, event 1468 | World Map (Map_40006) | RainSenshi | RainSenshi → RainSenshi | won |
| web-options-5003, box e19 | Tule (Map_20010) | Numb Blade | - | won |
| web-options-5003, box e3 | Karnak Castle (Map_20071_16) | Cur Nakk | - | won |
| web-options-5003, box e8 | Karnak Castle (Map_20071_5) | Cur Nakk | - | won |
| web-options-5003, box e22 | Karnak Castle (Map_20071_6) | Aegir x3 | - | won |
| web-options-5003, box e9 | Barrier Tower (Map_30331_5) | Oiseaurare, The Damned | - | won |
| web-options-5003, box e9 | Barrier Tower (Map_30351_1) | Oiseaurare, The Damned | - | won |
| web-options-5003, box e68 | Pyramid of Moore (Map_30461_13) | Wyrm, Mini Magician x2 | - | won |
| web-options-5003, box e70 | Pyramid of Moore (Map_30461_13) | Exdeath's Soul | - | won |
| web-options-5003, box e11 | Pyramid of Moore (Map_30461_6) | Berserker x3 | - | won |
| web-plain, box e105 | Karnak Castle (Map_20071_10) | Cur Nakk x2, Sorcerer | - | won |
| web-plain, box e105, rarer formation | Karnak Castle (Map_20071_10) | Gigas | - | won |
| web-plain, box e3 | Karnak Castle (Map_20071_16) | Cur Nakk x2, Sorcerer | - | won |
| web-plain, box e7 | Karnak Castle (Map_20071_5) | Sorcerer x2 | - | won |
| web-plain, box e9 | Barrier Tower (Map_30331_5) | Red Dragon | - | won |
| web-plain, box e9, rarer formation | Barrier Tower (Map_30331_5) | Yellow Dragon x2 | - | won |
| web-plain, box e9 | Barrier Tower (Map_30351_1) | Red Dragon | - | won |
| web-plain, box e68 | Pyramid of Moore (Map_30461_13) | Objet d'Art x5 | - | won |
| web-plain, box e86 | Pyramid of Moore (Map_30461_14) | The Damned x4 | - | won |
| web-plain, box e5 | Pyramid of Moore (Map_30461_2) | Archeosaur | - | won |
| web-plain, box e5, rarer formation | Pyramid of Moore (Map_30461_2) | Archeosaur, Ushabti x2 | - | won |
| web-shops, box e1 | Tule (Map_20011_2) | Page 64 | Page 128 → Page 32 | won |
| web-shops, box e25 | Karnak Castle (Map_20071_1) | Octokraken x2, Sucker | - | won |
| web-shops, box e7 | Barrier Tower (Map_30331_5) | Fairy Orc x3 | - | won |
| web-shops, box e49 | Pyramid of Moore (Map_30461_10) | Zombie Dragon | - | won |
| web-shops, box e10 | Pyramid of Moore (Map_30461_7) | Magic Dragon, Reflect Mage, Twin Lizard | - | won |
| web-shops, box e5 | Island Shrine (Map_30471_9) | Mecha Head | - | won |
| web-shops, box e5, rarer formation | Island Shrine (Map_30471_9) | Prototype | - | won |

## Run from

| Fight | Where | Monsters | Then | Result |
|---|---|---|---|---|
| event 1126 | Library of the Ancients (Map_20221_3) | Page 32 | - | got away |
| event 1126, rarer formation | Library of the Ancients (Map_20221_3) | Page 32 | - | got away |
| box e15 | Tule (Map_20010) | Istory Lythos | - | got away |
| box e9 | Barrier Tower (Map_30331_5) | Acrophies x4 | - | got away |
| box e5 | Phoenix Tower (Map_30541_10) | Magic Pot | - | got away |
| box e14 | Interdimensional Rift (Map_30601_3) | Shinryu | - | got away |

## Lost

| Fight | Where | Monsters | Then | Result |
|---|---|---|---|---|
| event 66 | Wind Shrine (Map_30041_4) | Leviathan | - | lost, New Game after it |
| event 1468 | World Map (Map_40006) | SomberMage | - | lost, New Game after it |
| event 1827 | Interdimensional Rift (Map_30601_5) | Exdeath | Neo Exdeath x5 | lost, New Game after it |
| box e14 | Interdimensional Rift (Map_30601_3) | Shinryu | - | lost, New Game after it |

