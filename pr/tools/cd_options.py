"""Career Day's options: the website's full list, what the in-game screen offers of it, and what a seed's options ask of
the port. tools/cd_seed.py makes seeds with them; tools/cd_flags_export.py writes the screen's file from OFFERED.

Every option of the website's form (bigbridge-web/careerday/index.html) is in OFFERED or in NOT_OFFERED with the reason
(tests/test_cd_options.py reads the form and checks it).
"""
JOBS = ["Random", "Knight", "Monk", "Thief", "Dragoon", "Ninja", "Samurai", "Berserker", "Hunter", "MysticKnight",
        "WhiteMage", "BlackMage", "TimeMage", "Summoner", "BlueMage", "RedMage", "Trainer", "Chemist", "Geomancer",
        "Bard", "Dancer", "Mimic", "Freelancer"]

# The port's own choices, asked with the seed's options and never passed to Career Day's generator: which game's battle
# clock and battle rules a seed plays by.
PORT_OPTIONS = {"atb": "snes", "combat_rules": "snes"}
# What a seed or a flag string that doesn't name an option means, where that isn't the default: Battle rules are SNES
# since 2026-12-28 (the user's choice), and what was made before they were asked (Career Day 0.1.17 and older) played by
# the remaster's. On the screen it is the row at "Off".
UNNAMED = {"combat_rules": "pr"}

# The initial form at https://www.bigbridge.studio/careerday/. The site omits the trapped-chest setting, so use
# Conductor's default for it. spoiler_log is the checkbox labeled "Do not generate spoiler log".
DEFAULTS = {
    "fjf": False, "fjf_strict": False, "fjf_num_jobs": 4,
    "job_1": "Random", "job_2": "Random", "job_3": "Random", "job_4": "Random",
    "lenna_name": "Lenna", "galuf_name": "Galuf", "cara_name": "Cara", "faris_name": "Faris",
    "starting_cara": False, "remove_ned": False, "key_items_in_mib": False, "trapped_chests": True,
    "everysteprandomencounter": False, "explv50": True, "free_shops": False, "music_randomization": False,
    "jobpalettes": False,
    "world_lock": 1, "tiering_config": True, "tiering_percentage": 5, "tiering_threshold": 1,
    "enforce_all_jobs": False, "progressive_bosses": False, "progressive_rewards": False,
    "item_randomization": False, "item_randomization_percent": 100, "abbreviated": True, "grantkeyitems": False,
    "default_abilities": False, "learning_abilities": False, "boss_exp_percent": 100, "battle_speed": 3,
    "red_color": 0, "green_color": 0, "blue_color": 0, "exp_mult": 4, "free_tablets": 0,
    "place_all_rewards": True, "hints_flag": True, "remove_flashes": True, "extra_patches": True,
    "kuzar_credits_warp": False, "end_on_exdeath1": False, "randomize_loot": "none", "loot_percent": 25,
    "portal_boss": "Random", "spoiler_log": False, "setting_string": "",
    **PORT_OPTIONS,
}

_FJF = {"requires": [{"fjf": "true"}]}
_ON = {"type": "str", "choices": ["yes", "no"]}     # on by default: a switch that is off would read as "not named"
_NAME = {"type": "str", "name": 6}

# What the in-game screen offers, as (section, key, label, help, port, extra). port: yes = the PR port carries it,
# partly = some of it (the help says what is missing).
# A flag string names the offered switches that are on and each offered value: "free_shops exp_mult:4 ..." (the kit's
# colon style). A switch it leaves out is off, and a value it leaves out keeps its default (or UNNAMED's): so an option
# that starts on is asked as yes/no, and a string made before the option was offered still means what it meant.
OFFERED = [
    ("Rewards", "place_all_rewards", "Place all rewards", "Every unique ability, item and spell is somewhere at least once.", "yes", {}),
    ("Rewards", "enforce_all_jobs", "Enforce all jobs", "Every job crystal is placed (harder seeds). Needs Place all rewards.", "yes",
     {"requires": [{"place_all_rewards": "true"}]}),
    ("Rewards", "progressive_rewards", "Progressive rewards", "Magic and abilities come in order (Fire before Fira). Shops keep their own.", "yes", {}),
    ("Rewards", "tiering_config", "Reward tiering", "Rewards follow tiers of value, better ones later.", "yes", {}),
    ("Rewards", "tiering_percentage", "Overflow percent", "Chance that a reward comes from a higher tier.", "yes",
     {"type": "int", "min": 0, "max": 100}),
    ("Rewards", "tiering_threshold", "Overflow tiers", "How many tiers up an overflow may reach.", "yes",
     {"type": "int", "min": 1, "max": 10}),
    ("Rewards", "key_items_in_mib", "Key items in monster boxes", "Some key items wait in monster-in-a-box chests.", "yes", {}),
    ("Rewards", "trapped_chests", "Random trapped chests", "Trapped chests hold random encounters.", "yes", {}),
    ("Rewards", "hints_flag", "Hints", "Fifteen townspeople give hints to where rewards are.", "yes", {}),
    ("Jobs", "default_abilities", "Random starting abilities", "Each job's own ability slots are random.", "yes", {}),
    ("Jobs", "learning_abilities", "Random job abilities", "The abilities each job learns by level are shuffled among all jobs'.", "yes", {}),
    ("Jobs", "fjf_strict", "No random abilities", "No ability is placed in a chest, event or shop.", "yes", {}),
    ("Four Job Mode", "fjf", "Four Job Mode",
     "Start with four jobs and never get more. With all four, the menu won't close while two characters have the same job.",
     "partly", {}),
    ("Four Job Mode", "fjf_num_jobs", "Number of jobs", "Fewer than four: some characters share a job.", "yes",
     {"type": "int", "min": 1, "max": 4, **_FJF}),
    *(("Four Job Mode", f"job_{n}", f"Job {n}", "The job, or a random one.", "yes",
       {"type": "str", "choices": JOBS, **_FJF}) for n in range(1, 5)),
    ("Items", "item_randomization", "Random weapons", "Weapons get random stats, magic and effects.", "partly", {}),
    ("Items", "item_randomization_percent", "Weapons changed", "The percent of weapons that change.", "yes",
     {"type": "int", "min": 1, "max": 100, "requires": [{"item_randomization": "true"}]}),
    ("Items", "randomize_loot", "Random loot",
     "Monsters' steals and drops. Match: only slots that had loot. Full: every slot. Variable: a chance per slot.", "yes",
     {"type": "str", "choices": ["none", "match", "full", "variable"]}),
    ("Items", "loot_percent", "Loot chance", "The percent chance per slot, for Variable.", "yes",
     {"type": "int", "min": 1, "max": 100, "requires": [{"randomize_loot": "variable"}]}),
    ("World", "world_lock", "Locked worlds",
     "1: worlds 2 and 3 open later. 2: only world 3 opens later. 0: every world is open from the start.", "yes",
     {"type": "int", "choices": ["1", "2", "0"]}),
    ("World", "free_tablets", "Free tablets", "How many of the four tablets you start with.", "yes", {"type": "int", "min": 0, "max": 4}),
    ("World", "grantkeyitems", "Start with key items", "Every key item is yours from the start.", "yes", {}),
    ("World", "starting_cara", "Start with Krile", "Krile is in the party in Galuf's place.", "yes", {}),
    ("World", "abbreviated", "Skip the tutorial", "Leaves out Choco's talk at the start.", "yes", _ON),
    ("World", "free_shops", "Free shops", "Everything in every shop costs nothing.", "yes", {}),
    ("World", "kuzar_credits_warp", "Credits in Kuzar", "Someone in Kuzar can take you straight to the credits.", "yes", {}),
    ("Battles", "exp_mult", "EXP multiplier", "Battle EXP and ABP x1, x2 or x4.", "yes", {"type": "int", "choices": ["1", "2", "4"]}),
    ("Battles", "everysteprandomencounter", "Battle every step",
     "Each step on dangerous ground starts a battle while encounters are on, and levels past 50 need far less EXP.", "yes", {}),
    ("Battles", "battle_speed", "Battle speed", "A new game's battle speed, 1 (fastest) to 6. 3 leaves the remaster's own.", "yes",
     {"type": "int", "min": 1, "max": 6}),
    ("Battles", "remove_flashes", "Fewer flashes",
     "Leaves out the white flashes after Omega. The remaster draws its own battle flashes (Grand Cross) either way.", "partly", _ON),
    ("Battles", "atb", "Battle clock", "SNES: gauges fill and turns come as in the SNES game. PR: the remaster's own ATB.", "yes",
     {"type": "str", "choices": ["snes", "pr"]}),
    ("Battles", "combat_rules", "Battle rules",
     "SNES: hits, damage and what monsters do are worked out as in the SNES game, with what the seed changed. PR (or off): the remaster's own battles.",
     "yes", {"type": "str", "choices": ["snes", "pr"]}),
    ("Bosses", "boss_exp_percent", "Boss EXP percent", "Bosses give EXP by their HP, times this percent.", "yes",
     {"type": "int", "min": 0, "max": 999}),
    ("Bosses", "remove_ned", "No Neo Exdeath", "Neo Exdeath leaves the boss pool; his fight becomes a Goblin.", "partly", {}),
    ("Bosses", "end_on_exdeath1", "End at the first Exdeath", "Beating Exdeath in world 2 ends the game.", "yes", {}),
    ("Bosses", "portal_boss", "Portal boss", "The custom end boss beside Neo Exdeath.", "partly",
     {"type": "str", "choices": ["Random", "DragonClan", "RainSenshi", "SomberMage", "Tetsudono"]}),
    ("Names", "lenna_name", "Lenna", "Letters and digits, up to 6.", "yes", _NAME),
    ("Names", "galuf_name", "Galuf", "Letters and digits, up to 6.", "yes", _NAME),
    ("Names", "cara_name", "Krile", "Letters and digits, up to 6. Cara is the SNES translation's name: the remaster's Krile stays.", "yes", _NAME),
    ("Names", "faris_name", "Faris", "Letters and digits, up to 6.", "yes", _NAME),
    ("Seed", "spoiler_log", "Race seed", "Writes no spoiler log. The same seed number then makes another seed than with one.", "yes", {}),
]
EXTRA = {k: extra for _, k, _, _, _, extra in OFFERED}

# The website's other options, and why the screen doesn't ask them (their defaults are used).
NOT_OFFERED = {
    "music_randomization": "Career Day's generator has its music shuffle switched off: the website's box changes nothing",
    "progressive_bosses": "off the website's form, and the generator ignores it",
    "explv50": "the website's server ignores this box and takes Battle every step's setting for it",
    "jobpalettes": "it swaps SNES palettes; the remaster's job sprites are pictures with their colors in them",
    "red_color": "the remaster has no window color setting",
    "green_color": "the remaster has no window color setting",
    "blue_color": "the remaster has no window color setting",
    "extra_patches": "always on: the remaster has L/R in every menu, the plugin the patches' Optimum and re-equip (CdComfort.cs)",
}


def is_switch(key):
    """Asked as on/off (named in a flag string when on), not as a value."""
    return isinstance(DEFAULTS[key], bool) and "choices" not in EXTRA[key]


def defines(o):
    """The asar flags the website assembles its base with (server.py patch_careerday, which reads remove_ned and explv50
    from end_on_exdeath1 and everysteprandomencounter)."""
    b = lambda k: int(bool(o[k]))  # noqa: E731
    fjf = b("fjf")
    return {"progressive": b("progressive_rewards"), "abbreviated": b("abbreviated"),
            "grantkeyitems": b("grantkeyitems"), "free_tablets": int(o["free_tablets"]), "fourjobmode": fjf,
            "fourjoblock": int(fjf == 1 and int(o["fjf_num_jobs"]) == 4), "world_lock": int(o["world_lock"]),
            "starting_cara": b("starting_cara"), "end_on_exdeath1": b("end_on_exdeath1"),
            "remove_ned": b("end_on_exdeath1"), "everysteprandomencounter": b("everysteprandomencounter"),
            "explv50": b("everysteprandomencounter"), "remove_flashes": b("remove_flashes"),
            "kuzar_credits_warp": b("kuzar_credits_warp")}


def value(key, text):
    """An option's value from text; ValueError when it isn't one."""
    like, extra = DEFAULTS[key], EXTRA.get(key, {})
    choices = {str(c).lower(): c for c in extra.get("choices", [])}
    if choices:                               # in the generator's own spelling
        if text.lower() not in choices:
            raise ValueError(f"{key} is one of {', '.join(choices.values())}, not {text!r}")
        text = choices[text.lower()]
    if isinstance(like, bool):
        if text.lower() in ("1", "true", "on", "yes"):
            return True
        if text.lower() in ("0", "false", "off", "no"):
            return False
        raise ValueError(f"{key} is yes or no, not {text!r}")
    if isinstance(like, int):
        try:
            n = int(text)
        except ValueError:
            raise ValueError(f"{key} is a number, not {text!r}") from None
        if not extra.get("min", n) <= n <= extra.get("max", n):
            raise ValueError(f"{key} is {extra['min']} to {extra['max']}, not {n}")
        return n
    if "name" in extra and not (text.isascii() and text.isalnum() and len(text) <= extra["name"]):
        raise ValueError(f"{key} is up to {extra['name']} letters and digits, not {text!r}")
    return text


def show(key, v):
    """A value as the screen and flag strings write it."""
    return ("yes" if v else "no") if isinstance(v, bool) else str(v)


def flags_string(o):
    """The offered options' flag string for options `o`."""
    out = []
    for _, k, *_rest in OFFERED:
        if is_switch(k):
            if o[k]:
                out.append(k)
        else:
            out.append(f"{k}:{show(k, o[k])}")
    return " ".join(out)


def options_from_flags(text):
    """The website's defaults with the offered options as a flag string sets them. ValueError for a word that is no option;
    one that was offered once and isn't now (NOT_OFFERED) is passed over, so old strings still work."""
    o = {**DEFAULTS, **UNNAMED}
    o.update({k: False for k in EXTRA if is_switch(k)})
    for t in (text or "").split():
        k, colon, v = t.partition(":")
        if k in NOT_OFFERED:
            continue
        if k not in EXTRA or bool(colon) == is_switch(k):
            raise ValueError(f"not an option here: {t!r}")
        o[k] = True if not colon else value(k, v)
    return o


# --- what a seed's options ask of the port -----------------------------------------------------------------------------

WORD = 0xFFFF                  # the SNES battle's EXP total is a word, its ABP a byte: a bigger product stops there
BYTE = 0xFF
# the SNES's battle speed 1 (fastest) to 6 as the remaster's setting, 4 (fastest) to 0; 3, the default, changes nothing
BATTLE_SPEED = {1: 4, 2: 3, 4: 1, 5: 1, 6: 0}


def port_settings(o):
    """{"combat", "atb", "settings"} for the FF V porter (combat.json: kit snes_port.write_combat). Options a seed was
    made without (an older Career Day's) have their defaults, or UNNAMED's."""
    o = {**DEFAULTS, **UNNAMED, **o}
    # Career Day's exp_mult scales a battle's EXP and its ABP (balancing/exp_abp_modifier.asm); 3 counts as 4
    times = {1: 1, 2: 2}.get(int(o["exp_mult"]), 4)
    settings = {"rewards": {"experience": {"times": times, "max": WORD}, "ability_points": {"times": times, "max": BYTE}}}
    if o["everysteprandomencounter"]:
        settings["encounters"] = "every_step"
    if int(o["battle_speed"]) in BATTLE_SPEED:
        settings["battle_speed"] = BATTLE_SPEED[int(o["battle_speed"])]
    if defines(o)["fourjoblock"]:
        settings["jobs"] = "one_each"
    return {"combat": o["combat_rules"], "atb": o["atb"], "settings": settings}


def patches(o):
    """The known patches (data/snes_patches_careerday.json) these options add to the shipped base."""
    out = []
    if o.get("progressive_rewards"):
        out.append("careerday/progressive-rewards")
    if o.get("fjf"):
        out.append("careerday/four-job-mode")
    return out
