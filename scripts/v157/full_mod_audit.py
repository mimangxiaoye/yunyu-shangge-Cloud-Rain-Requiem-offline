import os
import re
import xml.etree.ElementTree as ET
from collections import defaultdict

BASE = r"E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules"
WORKSHOP = r"E:\SteamLibrary\steamapps\workshop\content\261550"
PREREQ_IDS = {
    "2859188632": "Bannerlord.Harmony",
    "2859232415": "Bannerlord.ButterLib",
    "2859222409": "Bannerlord.UIExtenderEx",
    "2859238197": "Bannerlord.MBOptionScreen",
}
OUT = r"C:\Users\hanji\.gemini\antigravity\brain\a5e517d8-395d-40fd-9457-31028b3e624a\scratch\full_mod_audit_report.txt"

OUR_MODS = [
    "zCaptivityEvents",
    "zCENaoxiaoqi",
    "zCENaoxiaoqiSponsor",
    "zCEDefaults",
    "zCEArenaFighterExpansion",
    "Cloud-RainRequiem_equipment",
    "Cloud-RainRequiem_MYS",
    "Cloud-RainRequiem_SHaoEn",
    "Cloud-RainRequiem_YYT",
    "HFor1.2",
    "Hom_Beatrice",
    "Hom_DaQiao",
    "Hom_DFXFZhaoYun",
    "Hom_NightFox",
    "Hom_QinLiangYu",
    "Hom_SGJianKe",
    "Hom_Tsarist",
    "Hom_ZJArcher",
]

OFFICIAL_MODS = {
    "Native", "SandBoxCore", "Sandbox", "StoryMode", "CustomBattle",
    "BirthAndDeath", "Multiplayer",
}

def parse_xml(path):
    try:
        return ET.parse(path).getroot(), None
    except Exception as e:
        return None, str(e)

report = []
def log(s=""):
    report.append(s)

# 1. SubModule.xml & 4 Prerequisites Audit
log("=== 1. SUBMODULE & 4 PREREQUISITES AUDIT ===")
mod_info = {}

for wid, expected_id in PREREQ_IDS.items():
    sm_path = os.path.join(WORKSHOP, wid, "SubModule.xml")
    if not os.path.exists(sm_path):
        log(f"[CRITICAL] Missing Workshop prerequisite SubModule.xml: {expected_id} ({sm_path})")
        continue
    root, err = parse_xml(sm_path)
    if err:
        log(f"[CRITICAL] Parse error in {sm_path}: {err}")
        continue
    mid = root.find("./Id").attrib.get("value", "") if root.find("./Id") is not None else ""
    ver = root.find("./Version").attrib.get("value", "") if root.find("./Version") is not None else ""
    deps = [(d.attrib.get("Id", ""), d.attrib.get("DependentVersion", ""), d.attrib.get("Optional", "false"))
            for d in root.findall("./DependedModules/DependedModule")]
    dlls = []
    for sm in root.findall("./SubModules/SubModule"):
        dn = sm.find("./DLLName")
        if dn is not None:
            dv = dn.attrib.get("value", "")
            full_dll = os.path.join(WORKSHOP, wid, "bin", "Win64_Shipping_Client", dv)
            dlls.append((dv, os.path.exists(full_dll)))
    mod_info[mid] = {"version": ver, "deps": deps, "dlls": dlls, "path": os.path.dirname(sm_path), "source": "Workshop"}
    log(f"  [PREREQ] {mid} {ver} | DLLs: {dlls} | Deps: {[(d[0], d[1]) for d in deps]}")

for om in os.listdir(BASE):
    sm_path = os.path.join(BASE, om, "SubModule.xml")
    if not os.path.exists(sm_path):
        continue
    if om not in OUR_MODS and om in OFFICIAL_MODS:
        root, _ = parse_xml(sm_path)
        if root is not None:
            mid = root.find("./Id").attrib.get("value", om)
            ver = root.find("./Version").attrib.get("value", "")
            mod_info[mid] = {"version": ver, "deps": [], "dlls": [], "path": os.path.join(BASE, om), "source": "Official"}
            log(f"  [OFFICIAL] {mid} {ver}")

for om in os.listdir(BASE):
    if om in PREREQ_IDS.values():
        log(f"[WARN] Local copy of prereq exists in Modules/: {om} (may conflict with Workshop)")

dup_ids = defaultdict(list)
for m in OUR_MODS:
    sm_path = os.path.join(BASE, m, "SubModule.xml")
    if not os.path.exists(sm_path):
        log(f"[CRITICAL] Missing SubModule.xml for mod folder: {m}")
        continue
    root, err = parse_xml(sm_path)
    if err:
        log(f"[CRITICAL] Parse error in {m}/SubModule.xml: {err}")
        continue
    mid = root.find("./Id").attrib.get("value", "") if root.find("./Id") is not None else ""
    ver = root.find("./Version").attrib.get("value", "") if root.find("./Version") is not None else ""
    dup_ids[mid].append(m)
    deps = [(d.attrib.get("Id", ""), d.attrib.get("DependentVersion", ""), d.attrib.get("Optional", "false"))
            for d in root.findall("./DependedModules/DependedModule")]
    dlls = []
    for sm in root.findall("./SubModules/SubModule"):
        dn = sm.find("./DLLName")
        if dn is not None:
            dv = dn.attrib.get("value", "")
            full_dll = os.path.join(BASE, m, "bin", "Win64_Shipping_Client", dv)
            dlls.append((dv, os.path.exists(full_dll)))
    xml_nodes = []
    for xn in root.findall("./Xmls/XmlNode"):
        xname = xn.find("./XmlName")
        if xname is not None:
            xp = xname.attrib.get("path", "")
            xid = xname.attrib.get("id", "")
            p_file = os.path.join(BASE, m, "ModuleData", xp + ".xml")
            p_dir = os.path.join(BASE, m, "ModuleData", xp)
            xml_nodes.append((xid, xp, os.path.exists(p_file) or os.path.exists(p_dir)))
    mod_info[mid] = {"version": ver, "deps": deps, "dlls": dlls, "xml_nodes": xml_nodes, "path": os.path.join(BASE, m), "source": "OurMod"}
    missing_dlls = [d[0] for d in dlls if not d[1]]
    missing_xmls = [(x[0], x[1]) for x in xml_nodes if not x[2]]
    if missing_dlls:
        log(f"[ERROR] {m} missing DLLs: {missing_dlls}")
    if missing_xmls:
        log(f"[ERROR] {m} missing ModuleData XmlNodes: {missing_xmls}")

for mid, folders in dup_ids.items():
    if len(folders) > 1:
        log(f"[CRITICAL] Duplicate Module Id '{mid}' in folders: {folders}")

log("\n--- Dependency Check (All Mods vs Installed) ---")
dep_issues = 0
for mid, info in sorted(mod_info.items()):
    if info["source"] not in ("OurMod", "Workshop"):
        continue
    for dep_id, dep_ver, opt in info["deps"]:
        if dep_id not in mod_info:
            ci = [k for k in mod_info if k.lower() == dep_id.lower()]
            if ci:
                log(f"[WARN] {mid} depends on '{dep_id}' (case differs from '{ci[0]}')")
            elif opt.lower() != "true":
                log(f"[ERROR] {mid} depends on MISSING module '{dep_id}' (DependentVersion={dep_ver})")
                dep_issues += 1
        elif dep_ver:
            inst_ver = mod_info[dep_id]["version"]
            if inst_ver and inst_ver != dep_ver:
                log(f"[INFO] {mid} requests {dep_id} {dep_ver}, installed is {inst_ver}")
if dep_issues == 0:
    log("  No missing hard dependencies.")

# 2. XML well-formedness
log("\n=== 2. MODULEDATA & EVENT XML WELL-FORMEDNESS ===")
xml_parse_errors = 0
for m in OUR_MODS:
    mp = os.path.join(BASE, m)
    if not os.path.isdir(mp):
        continue
    for root_dir, dirs, files in os.walk(mp):
        dirs[:] = [d for d in dirs if d not in ("_loading_variants", "_backup")]
        for f in files:
            if not f.lower().endswith(".xml"):
                continue
            fp = os.path.join(root_dir, f)
            _, err = parse_xml(fp)
            if err:
                xml_parse_errors += 1
                log(f"[ERROR] XML parse error: {os.path.relpath(fp, BASE)} -> {err}")
if xml_parse_errors == 0:
    log("  All XML files across 18 mod folders are well-formed.")

# 3. Collect assets
log("\n=== 3. COLLECTING ASSETS (IMAGES, NOTIFICATIONS, ITEMS, STRINGS) ===")
images_map = defaultdict(list)
notif_map = defaultdict(list)
for m in ("zCaptivityEvents", "zCEDefaults", "zCEArenaFighterExpansion", "zCENaoxiaoqi", "zCENaoxiaoqiSponsor"):
    mp = os.path.join(BASE, m)
    if not os.path.isdir(mp):
        continue
    for root_dir, dirs, files in os.walk(mp):
        dirs[:] = [d for d in dirs if d not in ("_loading_variants", "_backup")]
        rel_dir = os.path.relpath(root_dir, BASE).lower()
        for f in files:
            if os.path.splitext(f)[1].lower() not in (".png", ".jpg", ".jpeg", ".dds"):
                continue
            stem = os.path.splitext(f)[0]
            rel = os.path.relpath(os.path.join(root_dir, f), BASE)
            if "notifications" in rel_dir:
                notif_map[stem.lower()].append(rel)
            elif "images" in rel_dir:
                images_map[stem.lower()].append(rel)

dup_images = {k: v for k, v in images_map.items() if len(v) > 1}
log(f"  Unique image names: {len(images_map)} | Duplicate image names: {len(dup_images)}")
log(f"  Unique notification icons: {len(notif_map)}")
for k, v in sorted(dup_images.items())[:20]:
    log(f"  [DUP_IMG] '{k}': {v}")
if len(dup_images) > 20:
    log(f"  ... ({len(dup_images) - 20} more duplicate images in full report)")

item_ids = set()
item_re = re.compile(r'<Item\s+[^>]*id="([^"]+)"')
crafted_re = re.compile(r'<CraftedItem\s+[^>]*id="([^"]+)"')
for m in list(OFFICIAL_MODS) + OUR_MODS:
    mp = os.path.join(BASE, m, "ModuleData")
    if not os.path.isdir(mp):
        continue
    for root_dir, _, files in os.walk(mp):
        if "languages" in root_dir.lower():
            continue
        for f in files:
            if not f.lower().endswith(".xml"):
                continue
            fp = os.path.join(root_dir, f)
            try:
                txt = open(fp, "r", encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            if "<Item " in txt or "<CraftedItem " in txt:
                item_ids.update(item_re.findall(txt))
                item_ids.update(crafted_re.findall(txt))
log(f"  Total indexed Item/CraftedItem IDs (official + mods): {len(item_ids)}")

cns_strings = set()
eng_strings = set()
for m in ("zCaptivityEvents", "zCEDefaults", "zCEArenaFighterExpansion", "zCENaoxiaoqi", "zCENaoxiaoqiSponsor"):
    lang_dir = os.path.join(BASE, m, "ModuleData", "Languages")
    if not os.path.isdir(lang_dir):
        continue
    for root_dir, _, files in os.walk(lang_dir):
        is_cns = "cns" in root_dir.lower()
        is_eng = "english" in root_dir.lower()
        for f in files:
            if not f.lower().endswith(".xml") or f.lower() == "language_data.xml":
                continue
            r, _ = parse_xml(os.path.join(root_dir, f))
            if r is None:
                continue
            for s in r.findall(".//string"):
                sid = s.attrib.get("id")
                if sid:
                    if is_cns:
                        cns_strings.add(sid)
                    if is_eng:
                        eng_strings.add(sid)
all_strings = cns_strings | eng_strings
log(f"  Localization IDs: CNs={len(cns_strings)}, English={len(eng_strings)}, Union={len(all_strings)}")

custom_skills_defined = set()
for m in ("zCaptivityEvents", "zCEDefaults", "zCEArenaFighterExpansion", "zCENaoxiaoqi", "zCENaoxiaoqiSponsor"):
    mp = os.path.join(BASE, m)
    for root_dir, dirs, files in os.walk(mp):
        dirs[:] = [d for d in dirs if d not in ("_loading_variants", "_backup")]
        for f in files:
            if f.lower() == "cemodulecustom.xml":
                r, _ = parse_xml(os.path.join(root_dir, f))
                if r is not None:
                    for sk in r.findall(".//CESkill"):
                        sn = sk.find("Name")
                        if sn is not None and sn.text:
                            custom_skills_defined.add(sn.text.strip())
                    for sk in r.findall(".//Skill"):
                        if "Id" in sk.attrib:
                            custom_skills_defined.add(sk.attrib["Id"])
log(f"  Custom skills declared in CEModuleCustom.xml: {len(custom_skills_defined)}")

# 4. CE Events cross-reference audit
log("\n=== 4. CE EVENTS CROSS-REFERENCE AUDIT ===")
event_files = []
for m in ("zCEDefaults", "zCEArenaFighterExpansion", "zCENaoxiaoqi", "zCENaoxiaoqiSponsor"):
    ed = os.path.join(BASE, m, "Events")
    if os.path.isdir(ed):
        for f in sorted(os.listdir(ed)):
            if f.lower().endswith(".xml"):
                event_files.append((m, os.path.join(ed, f)))
req_ed = os.path.join(BASE, "zCaptivityEvents", "ModuleLoader", "CaptivityRequired", "Events")
if os.path.isdir(req_ed):
    for f in sorted(os.listdir(req_ed)):
        if f.lower().endswith(".xml"):
            event_files.append(("zCaptivityEvents/CaptivityRequired", os.path.join(req_ed, f)))

events = {}
broken_triggers = []
missing_bgs = []
missing_notifs = []
missing_items = []
bad_numbers = []
missing_cns_refs = []
missing_all_str_refs = []
skills_req = defaultdict(int)
skills_lvl = defaultdict(int)
skills_used_files = defaultdict(set)

str_ref_re = re.compile(r'\{=([^}]+)\}')
valid_num_re = re.compile(r'^(?:-?\d+|R\s+-?\d+\s+-?\d+)$')
num_tags = {"RenownTotal", "MoraleTotal", "HealthTotal", "GoldTotal", "CaptorGoldTotal",
            "RelationTotal", "SlaveryTotal", "ProstitutionTotal", "WeightedChanceOfOccurring",
            "EventWeight", "ReqHeroMinAge", "ReqHeroMaxAge", "EscapeChance"}

total_events = 0
all_event_roots = []
for mod, fp in event_files:
    r, err = parse_xml(fp)
    if r is None:
        log(f"[ERROR] Could not parse event XML: {mod}/{os.path.basename(fp)}: {err}")
        continue
    all_event_roots.append((mod, fp, r))
    for ev in r.findall(".//CEEvent"):
        total_events += 1
        ne = ev.find("Name")
        ev_name = ne.text.strip() if ne is not None and ne.text else ""
        if not ev_name:
            log(f"[WARN] Empty CEEvent Name in {mod}/{os.path.basename(fp)}")
            continue
        events.setdefault(ev_name, []).append((mod, os.path.basename(fp)))

dup_events = {k: v for k, v in events.items() if len(v) > 1}
log(f"  Event XML files: {len(event_files)} | Total CEEvent defs: {total_events} | Unique names: {len(events)} | Duplicate names: {len(dup_events)}")
for k, v in sorted(dup_events.items()):
    log(f"  [DUP_EVENT] '{k}': {v}")

for mod, fp, r in all_event_roots:
    fn = os.path.basename(fp)
    for ev in r.findall(".//CEEvent"):
        ne = ev.find("Name")
        ev_name = ne.text.strip() if ne is not None and ne.text else "<unnamed>"

        bg = ev.find("BackgroundName")
        if bg is not None and bg.text:
            bgt = bg.text.strip()
            if bgt and not bgt.startswith("{") and bgt.lower() not in images_map and bgt.lower() not in ("default", "none", "random"):
                missing_bgs.append((mod, fn, ev_name, bgt))

        nf = ev.find("NotificationName")
        if nf is not None and nf.text:
            nft = nf.text.strip()
            if nft and nft.lower() not in notif_map and nft.lower() not in images_map:
                missing_notifs.append((mod, fn, ev_name, nft))

        for t in ev.findall(".//TriggerEventName"):
            if t.text and t.text.strip():
                tn = t.text.strip()
                if tn not in events:
                    broken_triggers.append((mod, fn, ev_name, tn, "TriggerEventName"))
        for t in ev.findall(".//EventName"):
            if t.text and t.text.strip():
                tn = t.text.strip()
                if tn not in events:
                    broken_triggers.append((mod, fn, ev_name, tn, "EventName"))

        for it in ev.findall(".//ItemToGive"):
            if it.text and it.text.strip():
                for part in it.text.split(","):
                    iid = part.strip()
                    if iid and iid not in item_ids:
                        missing_items.append((mod, fn, ev_name, iid))

        for tag in num_tags:
            for el in ev.findall(f".//{tag}"):
                if el.text and el.text.strip():
                    val = el.text.strip()
                    if tag in ("WeightedChanceOfOccurring", "EventWeight", "ReqHeroMinAge", "ReqHeroMaxAge", "EscapeChance"):
                        try:
                            float(val)
                        except ValueError:
                            bad_numbers.append((mod, fn, ev_name, tag, val))
                    else:
                        if not valid_num_re.match(val):
                            bad_numbers.append((mod, fn, ev_name, tag, val))

        for sr in ev.findall(".//SkillRequired"):
            sid = sr.attrib.get("Id", "").strip()
            if sid:
                skills_req[sid] += 1
                skills_used_files[sid].add(f"{mod}/{fn}")
        for sl in ev.findall(".//Skill"):
            sid = sl.attrib.get("Id", "").strip()
            if sid:
                skills_lvl[sid] += 1
                skills_used_files[sid].add(f"{mod}/{fn}")

        for tag in ("Text", "OptionText", "Title", "NotificationText"):
            for el in ev.findall(f".//{tag}"):
                if el.text:
                    for sid in str_ref_re.findall(el.text):
                        if sid not in all_strings:
                            missing_all_str_refs.append((mod, fn, ev_name, sid))
                        elif sid not in cns_strings:
                            missing_cns_refs.append((mod, fn, ev_name, sid))

log(f"\n--- Broken Event Triggers ({len(broken_triggers)}) ---")
seen_bt = set()
for mod, fn, ev_name, tn, kind in broken_triggers:
    if (fn, ev_name, tn) in seen_bt:
        continue
    seen_bt.add((fn, ev_name, tn))
    log(f"  [BROKEN_TRIGGER] {mod}/{fn} | {ev_name} -> '{tn}' ({kind})")

log(f"\n--- Missing Background Images ({len(missing_bgs)}) ---")
bg_by_name = defaultdict(list)
for mod, fn, ev_name, bgt in missing_bgs:
    bg_by_name[bgt].append(f"{mod}/{fn}:{ev_name}")
log(f"  Unique missing BackgroundNames: {len(bg_by_name)}")
for bgt, locs in sorted(bg_by_name.items())[:40]:
    log(f"  [MISSING_BG] '{bgt}' used {len(locs)}x (e.g. {locs[0]})")
if len(bg_by_name) > 40:
    log(f"  ... ({len(bg_by_name) - 40} more)")

log(f"\n--- Missing Notification Icons ({len(missing_notifs)}) ---")
nf_by_name = defaultdict(list)
for mod, fn, ev_name, nft in missing_notifs:
    nf_by_name[nft].append(f"{mod}/{fn}:{ev_name}")
for nft, locs in sorted(nf_by_name.items()):
    log(f"  [MISSING_NOTIF] '{nft}' used {len(locs)}x (e.g. {locs[0]})")

log(f"\n--- Missing ItemToGive IDs ({len(missing_items)}) ---")
for mod, fn, ev_name, iid in sorted(set(missing_items)):
    log(f"  [MISSING_ITEM] {mod}/{fn} | {ev_name} -> '{iid}'")

log(f"\n--- Malformed Numeric Values ({len(bad_numbers)}) ---")
for mod, fn, ev_name, tag, val in bad_numbers:
    log(f"  [BAD_NUM] {mod}/{fn} | {ev_name} <{tag}>{val}</{tag}>")

VANILLA_OR_CE_SKILLS = {
    "OneHanded", "TwoHanded", "Polearm", "Bow", "Crossbow", "Throwing", "Riding", "Athletics",
    "Crafting", "Tactics", "Scouting", "Roguery", "Charm", "Leadership", "Trade", "Steward",
    "Medicine", "Engineering", "CEAttractiveness", "CESlavery", "CEProstitution",
    "CEPregnant", "CECaptive", "Mariner", "Boatswain", "Shipmaster",
}
dead_skills = []
for sid, cnt in sorted(skills_req.items()):
    if sid not in skills_lvl and sid not in custom_skills_defined and sid not in VANILLA_OR_CE_SKILLS:
        dead_skills.append((sid, cnt, sorted(skills_used_files[sid])[:3]))
log(f"\n--- Potentially Dead Skill Conditions (required but never leveled/declared) ({len(dead_skills)}) ---")
for sid, cnt, fs in dead_skills:
    log(f"  [DEAD_SKILL] '{sid}' req={cnt}x | {fs}")

log(f"\n--- Missing Localization String IDs (absent from BOTH CNs and English) ({len(missing_all_str_refs)}) ---")
str_by_id = defaultdict(list)
for mod, fn, ev_name, sid in missing_all_str_refs:
    str_by_id[sid].append(f"{mod}/{fn}")
log(f"  Unique missing string IDs: {len(str_by_id)}")
for sid, locs in sorted(str_by_id.items())[:30]:
    log(f"  [MISSING_STR] '{sid}' ({len(locs)}x, e.g. {locs[0]})")

log(f"\n--- Missing CNs Localization (present in English only): {len(set(x[3] for x in missing_cns_refs))} unique IDs ---")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(report))

print("\n".join(report))
print(f"\nSaved full report to: {OUT}")
