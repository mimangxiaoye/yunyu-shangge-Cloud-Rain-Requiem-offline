import os
import xml.etree.ElementTree as ET
from collections import defaultdict

BASE = r"E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules"
OLD_CE = r"E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\_backup_before_v148_20261222\zCaptivityEvents"

# First check if old backup had any CEModuleCustom.xml
print("=== Old backup CEModuleCustom.xml ===")
if os.path.isdir(OLD_CE):
    for root_dir, _, files in os.walk(OLD_CE):
        for f in files:
            if "custom" in f.lower():
                print("  " + os.path.join(root_dir, f))

VANILLA = {
    "OneHanded", "TwoHanded", "Polearm", "Bow", "Crossbow", "Throwing", "Riding", "Athletics",
    "Crafting", "Tactics", "Scouting", "Roguery", "Charm", "Leadership", "Trade", "Steward",
    "Medicine", "Engineering", "Mariner", "Boatswain", "Shipmaster",
}
DECLARED = set()
for p in [
    os.path.join(BASE, r"zCEArenaFighterExpansion\Settings\CEModuleCustom.xml"),
    os.path.join(BASE, r"zCaptivityEvents\ModuleLoader\CaptivityRequired\Settings\CEModuleCustom.xml"),
]:
    if os.path.exists(p):
        r = ET.parse(p).getroot()
        for s in r.findall(".//CESkill"):
            if "Id" in s.attrib:
                DECLARED.add(s.attrib["Id"])

used = defaultdict(lambda: {"min": 0, "max": 0, "req": 0, "lvl": 0})
for m in ("zCEDefaults", "zCENaoxiaoqi", "zCENaoxiaoqiSponsor", "zCEArenaFighterExpansion", "zCaptivityEvents"):
    d = os.path.join(BASE, r"zCaptivityEvents\ModuleLoader\CaptivityRequired\Events") if m == "zCaptivityEvents" else os.path.join(BASE, m, "Events")
    if not os.path.isdir(d):
        continue
    for fn in os.listdir(d):
        if not fn.endswith(".xml"):
            continue
        try:
            r = ET.parse(os.path.join(d, fn)).getroot()
        except Exception:
            continue
        for sr in r.findall(".//SkillRequired"):
            sid = sr.attrib.get("Id", "").strip()
            if not sid:
                continue
            used[sid]["req"] += 1
            for k in ("Min", "Max"):
                v = sr.attrib.get(k)
                if v is not None:
                    try:
                        iv = int(v)
                        used[sid]["min"] = min(used[sid]["min"], iv)
                        used[sid]["max"] = max(used[sid]["max"], iv)
                    except ValueError:
                        pass
        for sl in r.findall(".//Skill"):
            sid = sl.attrib.get("Id", "").strip()
            if not sid:
                continue
            used[sid]["lvl"] += 1
            v = sl.attrib.get("ByLevel")
            if v is not None:
                try:
                    iv = int(v)
                    used[sid]["max"] = max(used[sid]["max"], iv)
                except ValueError:
                    pass

missing = {k: v for k, v in used.items() if k not in VANILLA and k not in DECLARED}
print(f"\nDeclared custom skills: {sorted(DECLARED)}")
print(f"\nMissing custom skills to declare: {len(missing)}")
for k in sorted(missing):
    info = missing[k]
    print(f"  {k:30s} req={info['req']:3d} lvl={info['lvl']:3d} min={info['min']} max={info['max']}")

# Also generate Modules\zCENaoxiaoqi\Settings\CEModuleCustom.xml!
out_dir = os.path.join(BASE, r"zCENaoxiaoqi\Settings")
os.makedirs(out_dir, exist_ok=True)
out_xml = os.path.join(out_dir, "CEModuleCustom.xml")

lines = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<CECustom xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"',
    '    xsi:noNamespaceSchemaLocation="file://CECustomModal.xsd">',
    '    <CEModuleName>Yunyu Naoxiaoqi Custom Skills</CEModuleName>',
    '    <CESkills>',
]
for k in sorted(missing):
    # Use generous max level (at least 100) so multi-level progression counters like haogan/jiuliang/renown never cap
    max_lvl = max(100, missing[k]["max"] + 10)
    min_lvl = min(0, missing[k]["min"])
    lines.append(f'        <CESkill Id="{k}" Name="{k}" MinLevel="{min_lvl}" MaxLevel="{max_lvl}" />')
lines.append('    </CESkills>')
lines.append('</CECustom>')

with open(out_xml, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")

print(f"\nWrote {out_xml} with {len(missing)} CESkill entries.")
