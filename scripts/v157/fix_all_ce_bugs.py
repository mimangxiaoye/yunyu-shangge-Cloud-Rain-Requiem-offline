import os
import re
import shutil
import xml.etree.ElementTree as ET
from collections import defaultdict

BASE = r"E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules"
BAK = r"E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\_backup_before_v148_20261222\ce_bugfix_backup"
os.makedirs(BAK, exist_ok=True)

# Index all existing images (lowercase -> exact stem)
images_map = {}
for m in ("zCaptivityEvents", "zCEDefaults", "zCEArenaFighterExpansion", "zCENaoxiaoqi", "zCENaoxiaoqiSponsor"):
    mp = os.path.join(BASE, m)
    for root_dir, dirs, files in os.walk(mp):
        dirs[:] = [d for d in dirs if d not in ("_loading_variants", "_backup")]
        if "images" not in root_dir.lower():
            continue
        for f in files:
            stem, ext = os.path.splitext(f)
            if ext.lower() in (".png", ".jpg", ".jpeg", ".dds"):
                images_map.setdefault(stem.lower(), stem)

def best_placeholder(missing_name):
    ml = missing_name.lower()
    # Special case: FightingPit1 -> FightingPit01
    if ml == "fightingpit1" and "fightingpit01" in images_map:
        return images_map["fightingpit01"]
    # Try stripping trailing A/B or matching same prefix with highest number
    m = re.match(r'^([a-z_]+?)(\d+)[a-z]?$', ml)
    if m:
        prefix = m.group(1)
        candidates = [v for k, v in images_map.items() if k.startswith(prefix) and k != ml]
        if candidates:
            # Prefer exact prefix + digit
            num_cands = []
            for c in candidates:
                cm = re.match(r'^' + re.escape(prefix) + r'(\d+)$', c.lower())
                if cm:
                    num_cands.append((int(cm.group(1)), c))
            if num_cands:
                target_num = int(m.group(2))
                num_cands.sort(key=lambda x: abs(x[0] - target_num))
                return num_cands[0][1]
            return sorted(candidates)[0]
    # Generic fallback
    if "default_female" in images_map:
        return images_map["default_female"]
    return "ztj1"

# First pass: collect ALL event names (including to-be-kept)
event_dirs = [
    ("zCEDefaults", os.path.join(BASE, "zCEDefaults", "Events")),
    ("zCEArenaFighterExpansion", os.path.join(BASE, "zCEArenaFighterExpansion", "Events")),
    ("zCENaoxiaoqi", os.path.join(BASE, "zCENaoxiaoqi", "Events")),
    ("zCENaoxiaoqiSponsor", os.path.join(BASE, "zCENaoxiaoqiSponsor", "Events")),
    ("zCaptivityEvents/CaptivityRequired", os.path.join(BASE, "zCaptivityEvents", "ModuleLoader", "CaptivityRequired", "Events")),
]

all_events = set()
for mod, d in event_dirs:
    for f in os.listdir(d):
        if not f.lower().endswith(".xml"):
            continue
        r = ET.parse(os.path.join(d, f)).getroot()
        for ev in r.findall(".//CEEvent"):
            n = ev.find("Name")
            if n is not None and n.text:
                all_events.add(n.text.strip())

# Define cross-file duplicate removals (file_rel -> set of event names to remove)
CROSS_FILE_DUP_REMOVE = {
    r"zCEDefaults\Events\DefaultCaptiveRequiredGeneral.xml": {
        "CE_taken_prisoner_sexual",
        "CE_advanced_sexual_capture",
    },
    r"zCEDefaults\Events\DefaultAnimationProstitutionMenus.xml": {
        "CE_prostitution_siege_menu_1",
        "CE_prostitution_siege_menu_2",
        "CE_prostitution_siege_menu_3",
        "CE_prostitution_waiting_menu",
        "CE_prostitution_waiting_menu_2",
        "CE_prostitution_waiting_menu_3",
        "CE_prostitution_waiting_menu_4",
        "CE_prostitution_waiting_menu_5",
    },
}

# Known typo mapping for broken triggers
TRIGGER_REMAP = {
    "SJ_jjiayuanRandomEventsFemaleNight7": "SJ_jiayuanRandomEventsFemaleNight7",
    "SJ_jiayuanRandomEventsFemaleNight8": "SJ_jjiayuanRandomEventsFemaleNight8",
    "jiayuanRandomEventsFemale_night_start": "jiayuanRandomEventsFemaleNightstart",
}

def backup_file(full_path):
    rel = os.path.relpath(full_path, BASE)
    dst = os.path.join(BAK, rel)
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(full_path, dst)

stats = {
    "files_modified": 0,
    "one_handed_fixed": 0,
    "dup_events_removed": 0,
    "broken_triggers_remapped": 0,
    "broken_triggers_removed": 0,
    "missing_bgs_replaced": 0,
}
bg_replacements = {}

# Process editable mod folders (do NOT alter zCaptivityEvents/CaptivityRequired unless needed, check first)
for mod in ("zCEDefaults", "zCEArenaFighterExpansion", "zCENaoxiaoqi", "zCENaoxiaoqiSponsor", "zCaptivityEvents"):
    if mod == "zCaptivityEvents":
        d = os.path.join(BASE, mod, "ModuleLoader", "CaptivityRequired", "Events")
    else:
        d = os.path.join(BASE, mod, "Events")
    if not os.path.isdir(d):
        continue

    for fn in sorted(os.listdir(d)):
        if not fn.lower().endswith(".xml"):
            continue
        fp = os.path.join(d, fn)
        rel = os.path.relpath(fp, BASE)
        raw = open(fp, "r", encoding="utf-8").read()
        orig_raw = raw
        changed = False

        # 1. Fix 'One Handed' -> 'OneHanded'
        if 'Id="One Handed"' in raw:
            cnt = raw.count('Id="One Handed"')
            raw = raw.replace('Id="One Handed"', 'Id="OneHanded"')
            stats["one_handed_fixed"] += cnt
            changed = True
            print(f"[SKILL] {rel}: 'One Handed' -> 'OneHanded' ({cnt}x)")

        # Parse via regex-safe block splitting for XML preservation (keep comments & formatting!)
        # Actually ElementTree modifies comments/formatting; let's use targeted regex/DOM carefully:
        # First check if this file has duplicates, broken triggers, or missing BGs
        tree = ET.ElementTree(ET.fromstring(raw.encode("utf-8")))
        root = tree.getroot()

        # Check need for duplicate removal
        cross_rm = CROSS_FILE_DUP_REMOVE.get(rel, set())
        seen_in_file = set()
        dup_in_file = []
        for ev in root.findall("CEEvent"):
            ne = ev.find("Name")
            if ne is None or not ne.text:
                continue
            ename = ne.text.strip()
            if ename in cross_rm:
                dup_in_file.append(("cross", ename, ev))
            elif ename in seen_in_file:
                dup_in_file.append(("same", ename, ev))
            else:
                seen_in_file.add(ename)

        # Check broken triggers
        bad_trigs = []
        for t in root.findall(".//TriggerEventName"):
            if t.text and t.text.strip() and t.text.strip() not in all_events:
                bad_trigs.append(t.text.strip())
        for t in root.findall(".//EventName"):
            if t.text and t.text.strip() and t.text.strip() not in all_events:
                bad_trigs.append(t.text.strip())

        # Check missing BGs
        bad_bgs = []
        for bg in root.findall(".//BackgroundName"):
            if bg.text:
                bgt = bg.text.strip()
                if bgt and not bgt.startswith("{") and bgt.lower() not in images_map and bgt.lower() not in ("default", "none", "random"):
                    bad_bgs.append(bgt)

        if not dup_in_file and not bad_trigs and not bad_bgs and not changed:
            continue

        # Apply DOM edits cleanly
        for kind, ename, ev in dup_in_file:
            root.remove(ev)
            stats["dup_events_removed"] += 1
            changed = True
            print(f"[DUP_{kind.upper()}] {rel}: removed duplicate CEEvent '{ename}'")

        # Remap or remove broken triggers
        for opt in root.findall(".//Option"):
            for te_node in list(opt.findall("TriggerEventName")):
                tn = (te_node.text or "").strip()
                if tn and tn not in all_events:
                    if tn in TRIGGER_REMAP and TRIGGER_REMAP[tn] in all_events:
                        te_node.text = TRIGGER_REMAP[tn]
                        stats["broken_triggers_remapped"] += 1
                        print(f"[TRIG_MAP] {rel}: '{tn}' -> '{TRIGGER_REMAP[tn]}'")
                    else:
                        opt.remove(te_node)
                        stats["broken_triggers_removed"] += 1
                        print(f"[TRIG_DEL] {rel}: removed dead TriggerEventName '{tn}'")
                    changed = True

            tes = opt.find("TriggerEvents")
            if tes is not None:
                for te in list(tes.findall("TriggerEvent")):
                    en = te.find("EventName")
                    tn = (en.text or "").strip() if en is not None else ""
                    if tn and tn not in all_events:
                        if tn in TRIGGER_REMAP and TRIGGER_REMAP[tn] in all_events:
                            en.text = TRIGGER_REMAP[tn]
                            stats["broken_triggers_remapped"] += 1
                            print(f"[TRIG_MAP] {rel}: '{tn}' -> '{TRIGGER_REMAP[tn]}'")
                        else:
                            tes.remove(te)
                            stats["broken_triggers_removed"] += 1
                            print(f"[TRIG_DEL] {rel}: removed dead TriggerEvent '{tn}'")
                        changed = True
                if len(list(tes.findall("TriggerEvent"))) == 0:
                    opt.remove(tes)

        # Replace missing backgrounds
        for bg in root.findall(".//BackgroundName"):
            if bg.text:
                bgt = bg.text.strip()
                if bgt and not bgt.startswith("{") and bgt.lower() not in images_map and bgt.lower() not in ("default", "none", "random"):
                    rep = best_placeholder(bgt)
                    bg.text = rep
                    bg_replacements[bgt] = rep
                    stats["missing_bgs_replaced"] += 1
                    changed = True

        if changed:
            backup_file(fp)
            ET.register_namespace("xsi", "http://www.w3.org/2001/XMLSchema-instance")
            out_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            with open(fp, "wb") as fh:
                fh.write(out_bytes)
            stats["files_modified"] += 1

print("\n=== SUMMARY ===")
for k, v in stats.items():
    print(f"  {k}: {v}")
print("\n=== BACKGROUND PLACEHOLDER MAPPING ===")
for k, v in sorted(bg_replacements.items()):
    print(f"  {k} -> {v}")
