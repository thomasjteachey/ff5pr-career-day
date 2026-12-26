"""The options the website builds into its base ROM, as part of a seed's patch.

The website assembles Career Day's base with asar flags from the seed's options (cd_options.defines), then applies the
generator's patch. The port ships one base, made with the website's defaults, so a seed with other options carries the
difference: the sources those flags change, read with the kit's asar reader (snes_asm: no asar) once with the defaults and
once with the seed's flags. overlay() is that difference as org/db lines for the head of cd_seed.asm, empty for defaults.

Code the flags change isn't here: the port plays by its own (cd_options.port_settings, patches). The progressive tables are
in every base.
"""
import os

ASM = os.path.join("career_day", "asm")
# the flags every website base has
FIXED = {"dash": 1, "learning": 1, "pitfalls": 1, "passages": 1, "double_atb": 0, "boss_exp": 1, "vanillarewards": 0}
# the sources with data a flag changes: {file (from ASM): the flag all of it depends on, or None}
SOURCES = {
    "open_world/intro_cutscene.asm": None,              # worlds, tablets, key items, the tutorial, Krile
    "world2/exdeathcastle2_boss_w3.asm": None,          # the end at the first Exdeath, the open worlds' weaker one
    "open_world/kuzar_credits_warp.asm": "kuzar_credits_warp",
    "../../shared_asm/data_tables/exp_table_lv50_modified.asm": "explv50",
    "open_world/remove_flashes.asm": "remove_flashes",
}
INCLUDED = ("open_world/starting_flags.asm", "open_world/tutorial_event.asm")   # what those include
# Without a source, the bytes there are FF V's own. Only a source that the default base has needs them: the event after
# Omega (C9/F8FF; the source's other three bytes are battle code, which the port doesn't run).
VANILLA = {"open_world/remove_flashes.asm": {0x09F8FF: bytes.fromhex("71ce1406d01a00c5e070d08280be0a75be")}}
CODE = {"open_world/remove_flashes.asm": (0x01CB4B, 0x01CB4E)}


def files():
    """Every file the overlay reads, from the generator's folder (the bundle ships them)."""
    return [os.path.normpath(os.path.join(ASM, f)).replace(os.sep, "/") for f in (*SOURCES, *INCLUDED)]


def _written(name, flags, generator):
    """{offset: byte} a source writes with these flags ({}: the flags leave it out)"""
    try:
        import kitpath  # noqa: F401  (the kit's tools: the public repository's kit/ submodule)
    except ImportError:
        pass
    import snes_asm
    need = SOURCES[name]
    if need and not flags[need]:
        return {}
    old = os.getcwd()
    os.chdir(os.path.join(generator, ASM))
    try:
        p = snes_asm.read(f"hirom\nincsrc {name}\n", {k: str(v) for k, v in {**FIXED, **flags}.items()})
    finally:
        os.chdir(old)
    code = CODE.get(name, (0, 0))
    out = {at: b for at, b in p.written().items() if not code[0] <= at < code[1]}
    problems = [x for x in p.problems if not code[1]]
    if problems or not out:
        raise SystemExit(f"cd_base_options: can't read {name}: {problems[:3] or 'it writes nothing'}")
    return out


def changes(flags, default, generator):
    """{offset: byte}: the base with `flags`, where it differs from the one with the `default` flags."""
    out = {}
    if flags == default:
        return out
    for name in SOURCES:
        new, old = _written(name, flags, generator), _written(name, default, generator)
        if old and not new:
            new = {at + i: b for at, raw in VANILLA[name].items() for i, b in enumerate(raw)}
        out.update({at: b for at, b in new.items() if old.get(at) != b})
    return out


def overlay(flags, default, generator):
    todo = changes(flags, default, generator)
    if not todo:
        return ""
    runs = []
    for at in sorted(todo):
        if runs and runs[-1][0] + len(runs[-1][1]) == at and len(runs[-1][1]) < 16:
            runs[-1][1].append(todo[at])
        else:
            runs.append((at, [todo[at]]))
    lines = ["hirom", ";================", ";base options", ";================"]
    for at, raw in runs:
        lines += [f"org ${0xC00000 + at:06X}", "db " + ", ".join(f"${b:02X}" for b in raw)]
    return "\n".join(lines) + "\n\n"
