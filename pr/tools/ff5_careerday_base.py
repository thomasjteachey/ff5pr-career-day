"""Career Day test bed (dev only): JP FF V ROM + rpge.ips (headered) -> unheader -> Project Demi / Career Day base.

Our own IPS code; runs nothing from Career Day's repo. Run isolated, paths as arguments:
  pr/.venv/Scripts/python.exe -I pr/tools/ff5_careerday_base.py pr/tools "build/ff5/Final Fantasy V (Japan).sfc" \
      mods/career-day/source/utilities/CareerDayPatcher/patches build/ff5 build/career-day
"""
import sys, zlib, os
sys.path.insert(0, sys.argv[1])
import snes_patch as sp
rom, patches, out_dir, out_cd = sys.argv[2:6]
jp = open(rom, "rb").read()
assert zlib.crc32(jp) & 0xffffffff == 0xc1bc267d, "not the expected JP ROM"
rd = lambda n: open(os.path.join(patches, n), "rb").read()
rpge = sp.unheader(sp.apply_ips(b"\0" * 0x200 + jp, rd("rpge.ips")))
outs = {os.path.join(out_dir, "ffv_rpge.sfc"): rpge}
# snes_patch.load tells a patch made against a headered ROM (Career Day's base: its offsets count the
# 512-byte header; Project Demi's don't) and applies it there
for n, name in (("ffv_projectdemi_vanilla.ips", "ffv_demi.sfc"), ("ffv_careerday.ips", "careerday_base.sfc")):
    d = sp.load(os.path.join(patches, n), rpge)
    outs[os.path.join(out_cd if "career" in name else out_dir, name)] = d
for p, d in outs.items():
    open(p, "wb").write(d)
    print(f"{p}: {len(d)} bytes crc32 {zlib.crc32(d) & 0xffffffff:08x}")
