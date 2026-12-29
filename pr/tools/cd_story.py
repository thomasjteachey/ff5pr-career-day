"""The story run: one Career Day seed played from New Game to the credits and back to the title, in an order a player can
follow, on the player's own zip (kit tools/audit/story.py says how, and what a route file holds).

    python -B tools/cd_story.py --zip ZIP [--to LEG] [--machine laptop+cd] [--workshop PR]
    python -B tools/cd_story.py --zip ZIP --from LEG [--to LEG]      from the save the run itself made before that leg
    python -B tools/cd_story.py --zip ZIP --only LEG@BASE,LEG@BASE   try legs by themselves, each from the save BASE left
    python -B tools/cd_story.py --dry | --read LOG ...               only write the batch | judge logs again

The route: data/story/<seed>.route. It is for that seed alone, made with the website's default options: another seed has
its bosses and its key items elsewhere. The run's saves: build/audit/story/saves (a New Game starts an empty folder), its
pictures: build/audit/story/shots/<leg>.png, its verdict: build/audit/story/report.txt.

What the run gives the party, and nothing else: levels and gear (PARTY), auto battle, no fall in battle, no random
battles. The bosses keep their HP. No flag, item, member or vehicle of the story's comes from the run."""
import argparse
import glob
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import cd_audit  # noqa: E402  (kitpath: the kit's tools)
from audit import fights, gate, story  # noqa: E402

ROUTE = os.path.join(PR, "data", "story", "web-12345.route")
WORK = os.path.join(cd_audit.PROFILE.work, "story")
SAVES = os.path.join(WORK, "saves")
# FF V content ids: 93 Ragnarok, 239 Crystal Armor, 203 Ribbon; job 1: Freelancer, who can wear them
PARTY = ["fixture level party 99", "fixture job party 1", "fixture give 93 4 239 4 203 4", "fixture optimize party", "fixture heal"]
# the player zip's first start makes its files from the game; then the seed, as the seed screen makes it
SEED = ["titlesettle", "cd", "cdgen {seed}", "until cdgen: (seed|error) 900 check cd every 5", "until host: hosting 60 check snesev host every 2"]
START = [*SEED, "newgame", r"until \[snesev\] start: New Game on map 1: 120 check logfile",
         "until (naming: entered|unknown command) 120 check naming Butz every 2",
         "until (naming: closed|unknown command) 40 check naming every 2 repeat press action",
         "until done: 120 check snesev status every 2 repeat press action",
         "until scene field; map 1;(?!.*title window) 90 every 2 repeat press action", "sleep 3"]
LOAD = [*SEED, "fixture saves {saves}", "load SLOT title", r"until scene field; map \d+;(?!.*title window) 90 every 1", "sleep 3"]
# from wherever a leg ended back to a save: the shoulder buttons' soft reset, then the title's load
AGAIN = ["seedrun reset", "until reset title 60 check seedrun status every 1", r"until title window \( 60 every 1", "seedrun status",
         "sleep 2", "load SLOT title", r"until scene field; map \d+;(?!.*title window) 90 every 1", "sleep 3"]
# the remaster's own: confirm pressed in a scene
HARMLESS = ("[OnKeyDown]",)


def steps(rows, seed):
    """START or LOAD for a seed. The save list goes by the seed's name, which each start makes anew: the run's own saves
    are in the last one its runs made (it has the ones before it too)."""
    made = [d for d in glob.glob(os.path.join(SAVES, "CareerDay", f"*-{seed}-test")) if len(os.listdir(d)) > 1]
    last = os.path.basename(max(made)) if made else "none"
    return [s.replace("{seed}", seed).replace("{saves}", last) for s in rows]


def names(port):
    """The words a route's wants may use: "key Bracelet", as the line of the record that says so."""
    with open(os.path.join(port.dir, "port_report.json"), encoding="utf-8") as f:
        keys = json.load(f)["key_items"]
    return {f"key {k['name']}": f"bit +{b:X}" for k in keys.values() for b in k["bits"][:1]}


def seed_port(name):
    """The route's seed as the audit makes it (cd_audit.py seeds --only NAME)."""
    folders = gate.seeds(cd_audit.PROFILE, [name])
    if not folders:
        raise SystemExit(f"cd_story: make the route's seed first: cd_audit.py seeds --only {name}")
    return cd_audit.open_port(folders[0])


def prepare(doc, barrier_fight=None):
    """The last battle and the credits can take longer than a whole dungeon. No field save at the title."""
    run = doc["runs"][0]
    ids = [r["id"] for r in run["requests"] if r["id"] != "start"]
    if barrier_fight:
        for req in run["requests"]:
            steps = req["steps"]
            for index, s in enumerate(steps):
                if s.startswith("snesev play " + barrier_fight + " "):
                    # In party 502 auto-battle keeps targeting Necrophobe at 1 HP.
                    # Aim at the two remaining Barriers until Gilgamesh arrives.
                    steps[index + 1:index + 1] = [
                        r"until monster 386 0/\d+, monster 386 0/ 300 every 1",
                        "fights on", "autobattle off",
                        "until monster 477 480 every 0.8 repeat press action ; press left ; press action",
                        "fights on auto",
                    ]
                    break
    if "title" in ids:
        run["minutes"] += 90
        req = next(r for r in run["requests"] if r["id"] == "title")
        if req["steps"][-1].startswith("save "):
            req["steps"].pop()
        req.setdefault("pass", []).append(r'\[fight\] \{.*"case":"last".*"party":504,"end":"Win","over":true')
    return ids


def ending(log):
    """A win alone does not show that the closing scenes ran and returned control to the title."""
    last = fights.read_log(log).get("last", {})
    if not any(f["party"] == 504 and f["end"] == "Win" for f in last.get("fights", [])):
        return "no completed victory over the final boss"
    transcript = os.path.splitext(log)[0] + ".harness.txt"
    if not os.path.isfile(transcript):
        return "missing title screen transcript"
    with open(transcript, encoding="utf8", errors="replace") as f:
        tail = f.read().rsplit("] --- title\n", 1)[-1]
    if r"matched: title window \(" not in tail or "] --- title: steps ok" not in tail:
        return "no return to the title"
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(prog="cd_story.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--route", default=ROUTE)
    ap.add_argument("--from", dest="first")
    ap.add_argument("--to", dest="last")
    ap.add_argument("--only", type=lambda s: s.split(","), help="LEG@BASE,...: legs to try by themselves, each from the save the leg BASE left")
    ap.add_argument("--zip", help="the player zip to install (kit.py package cd)")
    ap.add_argument("--machine", default="laptop+cd")
    ap.add_argument("--workshop", default=os.environ.get("FFPR_WORKSHOP", r"C:\Projects\Gamedev\ffpr\workshop\pr"))
    ap.add_argument("--turbo", type=int, default=1)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--read", nargs="+")
    a = ap.parse_args(argv)
    route = story.Route.read(a.route)
    port = seed_port(route.settings["port"])
    planned = []
    logs = a.read
    if not logs:
        if not (a.zip or a.dry):
            ap.error("--zip: the player zip of the build to play")
        fresh = not a.only and (not a.first or route.legs[0].id == a.first)
        if fresh and not a.dry and os.path.isdir(SAVES):
            shutil.rmtree(SAVES + "-before", ignore_errors=True)       # (the last run's, kept until the next New Game)
            shutil.move(SAVES, SAVES + "-before")
        os.makedirs(SAVES, exist_ok=True)
        seed = route.settings["seed"]
        shots = os.path.join(WORK, "shots").replace("\\", "/")
        frame = {"batch": {"mod": "cd", "preflight": "cd"}, "run": {"game": "ff5", "reqfile": "prkit_test.request"}}
        if a.only:
            doc = story.tries("cd-story", route, a.only, steps(LOAD, seed), AGAIN, shots, frame)
        else:
            doc = story.batch("cd-story", route, steps(START, seed), steps(LOAD, seed) if a.first else [],
                              PARTY, shots, frame, a.first, a.last, a.turbo)
        planned = prepare(doc, route.settings.get('barriers'))
        logs = story.play(doc, WORK, a.workshop, a.machine, SAVES, {"CD_ZIP": os.path.abspath(a.zip)} if a.zip else {}, a.dry,
                          whole=not a.only)
        if a.dry:
            return 0
    seen = {}
    for log in logs:
        seen.update(story.read_log(log))
    text, faults = story.table(port, route, seen, names(port), HARMLESS)
    left = [s.id for leg in route.legs if not planned or leg.id in planned for s in leg.stops if s.id not in seen]
    if planned and left:
        faults += 1
    if any(s.id in seen for leg in route.legs if leg.id == "title" for s in leg.stops):
        why = ending(logs[-1]) if logs else "no log"
        text += "\n  " + ("FAULT " + why if why else "Won the last battle and reached the title.")
        faults += int(bool(why))
    text += f"\n\n{len(seen)} stop(s) played, {faults} fault(s)" + (f", {len(left)} not played (from {left[0]})" if left else "")
    with open(os.path.join(WORK, "report.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text + "\n")
    print(text)
    return 1 if faults or not seen else 0


if __name__ == "__main__":
    sys.exit(main())
