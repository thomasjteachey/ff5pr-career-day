"""Career Day's options for the in-game seed screen (the kit's FlagSet json, colon style), from tools/cd_options.py's
OFFERED list and the website's defaults: plugin/CareerDayPlugin/cd_flags.json.

    python tools/cd_flags_export.py [OUT]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import kitpath  # noqa: E402,F401  (the kit's tools: the public repository's kit/ submodule)
except ImportError:
    pass
import cd_options  # noqa: E402
import cd_seed  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "plugin", "CareerDayPlugin", "cd_flags.json")


def export():
    flags, sections = {}, []
    for section, key, label, help_, port, extra in cd_options.OFFERED:
        default = cd_options.DEFAULTS[key]
        e = {"label": label, "help": help_, "port": port}
        if cd_options.is_switch(key):
            e["type"] = "bool"
        else:
            e["type"] = extra.get("type", "int" if isinstance(default, int) else "str")
            e["default"] = cd_options.show(key, default)
            for k in ("min", "max", "choices"):
                if k in extra:
                    e[k] = extra[k]
        if "requires" in extra:
            e["requires"] = extra["requires"]
        flags[key] = e
        if not sections or sections[-1]["title"] != section:
            sections.append({"title": section, "rows": []})
        sections[-1]["rows"].append({"kind": "flag", "flag": key})
    for s in sections:
        ports = {flags[r["flag"]]["port"] for r in s["rows"]}
        s["port"] = "yes" if ports == {"yes"} else "partly"
    return {"style": "colon", "version": cd_seed.VERSION, "flags": flags, "sections": sections,
            "presets": {"Website defaults": cd_options.flags_string(cd_options.DEFAULTS)}}


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    os.makedirs(os.path.dirname(out), exist_ok=True)
    doc = export()
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")
    print(f"[cd] {len(doc['flags'])} options in {len(doc['sections'])} sections -> {out}")
