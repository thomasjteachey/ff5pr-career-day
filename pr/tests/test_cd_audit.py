"""The audit's check of what an event leaves behind it, on a real port: with the port's own command for a party change, a
vehicle or the party's return to view taken out, the comparison with the SNES game stops the audit; with it, it passes.
(The kit's tests/test_audit_left.py has every kind, on a made-up port.)

It needs a port the audit kept (python -B tools/cd_audit.py seeds) and its base ROM, and is skipped without them.
"""
import copy
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import kitpath  # noqa: E402,F401
import cd_audit  # noqa: E402
from audit import compare, gate  # noqa: E402
from audit.events import Events  # noqa: E402

PORT = os.path.join(cd_audit.PROFILE.work, "seeds", "web-12345")
FEW = 3             # events of a kind to play


def kept_port():
    if not os.path.exists(os.path.join(PORT, "port", "event_vm.json")):
        return None
    try:
        port = cd_audit.open_port(PORT)
        return port if cd_audit.rom_image(port) else None
    except (OSError, ValueError):
        return None


class LeftBehind(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.port = kept_port()
        if cls.port is None:
            raise unittest.SkipTest("no kept port of web-12345, or no base ROM")
        cls.jobs, cls.ev = compare.jobs(cls.port), Events(cls.port)

    def audit(self, events, without=()):
        """The rules that would stop the audit, by event; without: the places of commands whose PR ops are taken out."""
        port = copy.copy(self.port)
        port.pkg = dict(port.pkg, pr_ops={k: v for k, v in port.pkg["pr_ops"].items() if int(k) not in without})
        tmp = tempfile.mkdtemp(prefix="cd-audit-")
        self.addCleanup(shutil.rmtree, tmp, True)
        with open(os.path.join(tmp, "event_vm.json"), "w", encoding="utf-8") as f:
            json.dump(port.pkg, f)
        shutil.copy(os.path.join(self.port.port, "event_dialect.json"), tmp)
        port.port = tmp
        with mock.patch.object(compare, "jobs", lambda _port: {e: self.jobs[e] for e in events}):
            found = compare.run(port, cd_audit.rom_image(self.port), work=cd_audit.PROFILE.work, cache=cd_audit.SNES_CACHE,
                                say=lambda *_a: None)
        self.assertNotIn("unrecorded", {f["rule"] for f in found})
        return {(f["detail"]["event"], f["rule"]) for f in found if f["severity"] in gate.GATING}

    def broken(self, op, wanted, rule, called=False):
        """Events that hold a command `op` whose PR ops are `wanted` (called: or call an event that does): they pass, and
        each fails by `rule` without the ops."""
        spots = {}
        for e in sorted(self.jobs):
            at = [c.pos for x in (self.ev.calls(e) if called else [e]) for c in self.ev.cmds(x) if c.op in op
                  and wanted(json.dumps(self.port.pkg["pr_ops"].get(str(c.pos)), ensure_ascii=False))]
            if at and len(spots) < FEW:
                spots[e] = at
        self.assertTrue(spots)
        self.assertEqual(self.audit(list(spots)), set())
        self.assertEqual({e for e, r in self.audit(list(spots), {p for at in spots.values() for p in at}) if r == rule}, set(spots))

    def test_a_party_change(self):
        self.broken((0xB7,), lambda ops: any(f"KIT:member {way}5" in ops for way in "+-"), "left-party")    # Krile

    def test_a_vehicle_boarded(self):
        self.broken((0xE0, 0xE1, 0xE3), lambda ops: "乗り物に乗る" in ops, "left-riding")

    def test_the_party_shown_again(self):
        self.broken((0xBF,), lambda ops: "ShowPlayer" in ops, "left-hidden", called=True)


class NoDisassembly(unittest.TestCase):
    def test_damage_reads_the_shipped_tables(self):
        """The train's checkout has no disassembly: the ROM's tables come from the asset table beside each base."""
        import snes_rip
        self.addCleanup(snes_rip.set_assets, "ff5", None)
        for base in (cd_audit.cd_basedata.LEGACY_BASE, cd_audit.cd_basedata.WEBSITE_BASE):
            port = mock.Mock(info={"base": base})
            with mock.patch.object(cd_audit, "_judge", lambda _port: snes_rip.RipList(snes_rip.default_disasm_root("ff5"))):
                tables = cd_audit.PROFILE.audits["damage"](port)
            self.assertTrue(os.path.isfile(tables.root), tables.root)
            for name in ("weapon_prop", "armor_prop", "attack_prop", "monster_prop", "item_name_long", "monster_name"):
                self.assertLess(*tables.span(name))


if __name__ == "__main__":
    unittest.main()
