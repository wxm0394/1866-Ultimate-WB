#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
add_frontier_settlements_batch3.py
Adds Batch 3 (+36 historically authentic 1866 Western frontier settlements)
to fill all remaining empty zones on the compact 2.5x American West map:
  - 4 New Frontier Towns:     town_placeholder_15..18  (dedicated merchants town_33..36)
  - 8 New Frontier Forts:     castle_placeholder_17..24
  - 24 New Frontier Villages: village_placeholder_31..54

Total Frontier Settlements: 60 -> 96 (18 towns + 24 forts + 54 villages).
Total Active Map Settlements: 106 -> 142 (26 towns + 36 forts + 80 villages).
"""

import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MS_DIR = os.path.join(REPO_ROOT, "ModuleSystem")
CNS_DIR = os.path.join(REPO_ROOT, "languages", "cns")
sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))
import sculpt_4x_american_west_map as sm

MARKER_START = "# === [1866-BATCH3-SETTLEMENTS-START] ==="
MARKER_END = "# === [1866-BATCH3-SETTLEMENTS-END] ==="

# 4 New Frontier Towns: (pid, en, cn, icon, lon, lat, scene_base, mnum, lord, rein, mayor_en, mayor_cn)
NEW_TOWNS = [
    (
        "town_placeholder_15", "Austin", "奥斯汀银矿城",
        "icon_usa_town|pf_town", -117.07, 39.49,
        "town_1", 33, "trp_lord_k8_2", "pt_kingdom_11_reinforcements",
        "Austin Mayor", "奥斯汀银矿城市长"
    ),
    (
        "town_placeholder_16", "Prescott", "普雷斯科特",
        "icon_usa_town|pf_town", -112.47, 34.54,
        "town_5", 34, "trp_knight_1_6", None,
        "Prescott Mayor", "普雷斯科特市长"
    ),
    (
        "town_placeholder_17", "Fort Union", "联合贸易堡",
        "icon_teepee_town|pf_town", -104.04, 45.75,
        "acw_town_sioux_falls", 35, "trp_lord_k7_2", "pt_kingdom_10_reinforcements",
        "Fort Union Factor", "联合贸易堡酋长"
    ),
    (
        "town_placeholder_18", "Fort Hays", "海斯堡",
        "icon_usa_town|pf_town", -100.45, 39.65,
        "acw_town_wichita", 36, "trp_knight_4_2", None,
        "Fort Hays Mayor", "海斯堡镇长"
    ),
]

# 8 New Frontier Forts: (pid, en, cn, icon, lon, lat, castle_scene_base, faction_id)
NEW_CASTLES = [
    ("castle_placeholder_17", "Fort Ruby",         "鲁比堡",     "icon_usa_fort|pf_castle",    -115.53, 40.07, "acw_castle_caddo",          "fac_kingdom_8"),
    ("castle_placeholder_18", "Camp Independence", "独立营地",   "icon_usa_fort|pf_castle",    -118.20, 36.80, "acw_castle_wood_lake",      "fac_kingdom_1"),
    ("castle_placeholder_19", "Fort Harney",       "哈尼堡",     "icon_usa_fort|pf_castle",    -120.20, 44.10, "acw_castle_muskogee",       "fac_kingdom_5"),
    ("castle_placeholder_20", "Fort Bidwell",      "比德韦尔堡", "icon_usa_fort|pf_castle",    -120.15, 41.86, "of1755_castle_natchez",     "fac_kingdom_5"),
    ("castle_placeholder_21", "Fort Moab",         "摩押要塞",   "icon_castle_d|pf_castle",    -109.55, 38.57, "acw_castle_kiowa_red_hills","fac_kingdom_8"),
    ("castle_placeholder_22", "Camp Verde",        "维德营地",   "icon_teepee_fort|pf_castle", -112.35, 33.40, "of1755_castle_keowee",      "fac_kingdom_3"),
    ("castle_placeholder_23", "Fort Sedgwick",     "塞奇威克堡", "icon_usa_fort|pf_castle",    -103.30, 40.95, "acw_castle_sand_hills",     "fac_kingdom_1"),
    ("castle_placeholder_24", "Fort Washakie",     "瓦沙基堡",   "icon_teepee_fort|pf_castle", -108.88, 43.00, "acw_castle_tulsa",          "fac_kingdom_7"),
]

# 24 New Frontier Villages: (pid, en, cn, icon, lon, lat, vscn, velder)
NEW_VILLAGES = [
    ("village_placeholder_31", "Pioche",          "皮奥奇银矿",   "icon_usa_village|pf_village", -114.45, 37.93,  5,  5),
    ("village_placeholder_32", "Eureka Basin",    "尤里卡盆地",   "icon_usa_village|pf_village", -115.96, 39.51,  6,  6),
    ("village_placeholder_33", "Tonopah Springs", "托诺帕泉",     "icon_usa_village|pf_village", -117.23, 38.07,  7,  7),
    ("village_placeholder_34", "Pahrump",         "帕朗普绿洲",   "icon_usa_village|pf_village", -116.00, 36.20,  8,  8),
    ("village_placeholder_35", "Owyhee Camp",     "奥怀希矿营",   "icon_usa_village|pf_village", -116.75, 43.02,  9,  9),
    ("village_placeholder_36", "Salmon River",    "萨蒙河营地",   "icon_usa_village|pf_village", -113.90, 45.18, 10, 10),
    ("village_placeholder_37", "John Day",        "约翰戴矿镇",   "icon_usa_village|pf_village", -118.95, 44.42, 11, 11),
    ("village_placeholder_38", "Lakeview",        "莱克维尤",     "icon_usa_village|pf_village", -121.15, 42.35, 12, 12),
    ("village_placeholder_39", "Flagstaff Pines", "弗拉格斯塔夫", "icon_usa_village|pf_village", -112.30, 35.30, 13, 13),
    ("village_placeholder_40", "Kanab",           "卡纳布",       "icon_usa_village|pf_village", -112.52, 37.15, 14, 14),
    ("village_placeholder_41", "Price Crossing",  "普赖斯渡口",   "icon_usa_village|pf_village", -110.81, 39.60, 15, 15),
    ("village_placeholder_42", "Durango",         "杜兰戈",       "icon_usa_village|pf_village", -107.88, 37.35, 16, 16),
    ("village_placeholder_43", "Gunnison",        "甘尼森",       "icon_usa_village|pf_village", -106.93, 38.55, 17, 17),
    ("village_placeholder_44", "Glendive",        "格伦代夫",     "icon_usa_village|pf_village", -104.71, 45.15, 18, 18),
    ("village_placeholder_45", "Billings Camp",   "比林斯营地",   "icon_usa_village|pf_village", -108.50, 45.40, 19, 19),
    ("village_placeholder_46", "Lander",          "兰德",         "icon_usa_village|pf_village", -108.73, 42.20, 20, 20),
    ("village_placeholder_47", "Rawlins",         "罗林斯",       "icon_usa_village|pf_village", -107.24, 41.65, 21, 21),
    ("village_placeholder_48", "Sterling",        "斯特林",       "icon_usa_village|pf_village", -103.21, 40.35, 22, 22),
    ("village_placeholder_49", "Goodland",        "古德兰",       "icon_usa_village|pf_village", -101.80, 40.15, 23, 23),
    ("village_placeholder_50", "Alliance",        "阿莱恩斯",     "icon_usa_village|pf_village", -102.87, 42.10, 24, 24),
    ("village_placeholder_51", "Valentine",       "瓦伦丁",       "icon_usa_village|pf_village", -100.55, 42.87, 25, 25),
    ("village_placeholder_52", "Rapid Creek",     "拉皮德溪",     "icon_usa_village|pf_village", -102.30, 44.08, 26, 26),
    ("village_placeholder_53", "Barstow",         "巴斯托",       "icon_usa_village|pf_village", -117.02, 34.90,  1,  1),
    ("village_placeholder_54", "San Quintin",     "圣金廷",       "icon_mex_village|pf_village", -115.85, 30.55,  2,  2),
]

NEW_TRADE_ROUTES = [
    ("p_town_placeholder_15", "p_town_placeholder_13"),  # Austin <-> Virginia City
    ("p_town_placeholder_15", "p_town_placeholder_07"),  # Austin <-> Salt Lake City
    ("p_town_placeholder_16", "p_town_placeholder_12"),  # Prescott <-> Santa Barbara
    ("p_town_placeholder_16", "p_town_placeholder_07"),  # Prescott <-> Salt Lake City
    ("p_town_placeholder_17", "p_town_placeholder_05"),  # Fort Union <-> Black Hills Camp
    ("p_town_placeholder_17", "p_town_placeholder_10"),  # Fort Union <-> Bozeman
    ("p_town_placeholder_18", "p_town_placeholder_03"),  # Fort Hays <-> Omaha
    ("p_town_placeholder_18", "p_town_placeholder_04"),  # Fort Hays <-> Wichita
    ("p_town_placeholder_18", "p_town_placeholder_08"),  # Fort Hays <-> Denver
]


def patch_module_parties():
    path = os.path.join(MS_DIR, "module_parties.py")
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()

    if "town_placeholder_15" in txt:
        print("module_parties.py already contains Batch 3 settlements; skipping.")
        return

    def fmt_lines(items, radius):
        out = []
        for pid, en, _cn, icon, lon, lat, *_ in items:
            x, y = sm.lonlat_to_xy(lon, lat)
            out.append(
                f'  ("{pid}", "{en}", {icon}, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, ({x:.2f}, {y:.2f}), [], {radius}),'
            )
        return "\n".join(out)

    town_lines = fmt_lines(NEW_TOWNS, 170)
    castle_lines = fmt_lines(NEW_CASTLES, 170)
    village_lines = fmt_lines(NEW_VILLAGES, 100)

    txt, n1 = re.subn(
        r'(^\s*\("town_placeholder_14",[^\n]+\n)',
        r'\1' + f"  {MARKER_START}\n{town_lines}\n  {MARKER_END}\n",
        txt, count=1, flags=re.M
    )
    txt, n2 = re.subn(
        r'(^\s*\("castle_placeholder_16",[^\n]+\n)',
        r'\1' + f"  {MARKER_START}\n{castle_lines}\n  {MARKER_END}\n",
        txt, count=1, flags=re.M
    )
    txt, n3 = re.subn(
        r'(^\s*\("village_placeholder_30",[^\n]+\n)',
        r'\1' + f"  {MARKER_START}\n{village_lines}\n  {MARKER_END}\n",
        txt, count=1, flags=re.M
    )
    assert n1 == 1 and n2 == 1 and n3 == 1, f"Anchor mismatch in module_parties.py: {n1}, {n2}, {n3}"

    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)
    print("Updated module_parties.py (+4 towns, +8 forts, +24 villages -> 96 frontier settlements).")


def patch_module_troops():
    path = os.path.join(MS_DIR, "module_troops.py")
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()

    if "town_33_armorer" in txt:
        print("module_troops.py already contains town_33..36 merchants; skipping.")
        return

    kinds = ["armorer", "weaponsmith", "tavernkeeper", "merchant", "horse_merchant", "mayor"]
    for kind in kinds:
        pat_tpl = re.compile(rf'(^\s*\["town_27_{kind}",[^\n]+\n[^\n]+\n[^\n]+\n)', flags=re.M)
        m = pat_tpl.search(txt)
        assert m, f"Could not find town_27_{kind} template"
        tpl = m.group(1)

        pat_end = re.compile(rf'(^\s*\["town_32_{kind}",[^\n]+\n[^\n]+\n[^\n]+\n)', flags=re.M)
        assert pat_end.search(txt), f"Could not find town_32_{kind} anchor"

        additions = []
        for _pid, _en, _cn, _icon, _lon, _lat, scn_base, mnum, _lord, _rein, mayor_en, _mayor_cn in NEW_TOWNS:
            block = tpl.replace(f'"town_27_{kind}"', f'"town_{mnum}_{kind}"')
            if kind == "tavernkeeper":
                block = re.sub(r'scn_[^|]+\|entry\(9\)', f'scn_{scn_base}_tavern|entry(9)', block)
            elif kind == "merchant":
                block = re.sub(r'scn_[^|]+\|entry\(9\)', f'scn_{scn_base}_store|entry(9)', block)
            elif kind == "mayor":
                block = re.sub(r'(\["town_\d+_mayor",\s*)"[^"]+"', rf'\1"{mayor_en}"', block)
            additions.append(block)

        joined = "".join(additions)
        txt, cnt = pat_end.subn(lambda mo: mo.group(1) + joined, txt, count=1)
        assert cnt == 1, f"Failed to insert town_33..36_{kind}"

    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)
    print("Updated module_troops.py (+24 contiguous merchants: town_33..36 x 6 kinds).")


def patch_module_scripts():
    path = os.path.join(MS_DIR, "module_scripts.py")
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()

    if "town_placeholder_15" in txt:
        print("module_scripts.py already contains Batch 3 settlements; skipping.")
        return

    # 1. Town slots
    town_slot_lines = [f"    {MARKER_START}"]
    for pid, _en, _cn, _icon, _lon, _lat, scn_base, mnum, *_ in NEW_TOWNS:
        town_slot_lines.extend([
            f'    (party_set_slot, "p_{pid}", 10, "scn_{scn_base}_center"),',
            f'    (party_set_slot, "p_{pid}", 11, "scn_{scn_base}_castle"),',
            f'    (party_set_slot, "p_{pid}", 12, "scn_{scn_base}_prison"),',
            f'    (party_set_slot, "p_{pid}", 13, "scn_{scn_base}_tavern"),',
            f'    (party_set_slot, "p_{pid}", 14, "scn_{scn_base}_store"),',
            f'    (party_set_slot, "p_{pid}", 16, "scn_{scn_base}_arena"),',
            f'    (party_set_slot, "p_{pid}", 17, "scn_{scn_base}_alley"),',
            f'    (party_set_slot, "p_{pid}", 18, "scn_{scn_base}_walls"),',
            f'    (party_set_slot, "p_{pid}", 20, "trp_town_{mnum}_tavernkeeper"),',
            f'    (party_set_slot, "p_{pid}", 21, "trp_town_{mnum}_weaponsmith"),',
            f'    (party_set_slot, "p_{pid}", 22, "trp_town_{mnum}_armorer"),',
            f'    (party_set_slot, "p_{pid}", 23, "trp_town_{mnum}_merchant"),',
            f'    (party_set_slot, "p_{pid}", 24, "trp_town_{mnum}_horse_merchant"),',
            f'    (party_set_slot, "p_{pid}", 25, "trp_town_{mnum}_mayor"),',
        ])
    town_slot_lines.append(f"    {MARKER_END}")
    txt, n1 = re.subn(
        r'(^\s*\(party_set_slot, "p_town_placeholder_14", 25, "trp_town_32_mayor"\),\n)',
        r'\1' + "\n".join(town_slot_lines) + "\n",
        txt, count=1, flags=re.M
    )
    assert n1 == 1

    # 2. Castle slots
    castle_slot_lines = [f"    {MARKER_START}"]
    for pid, _en, _cn, _icon, _lon, _lat, scn_base, _fac in NEW_CASTLES:
        castle_slot_lines.extend([
            f'    (party_set_slot, "p_{pid}", 10, "scn_{scn_base}_exterior"),',
            f'    (party_set_slot, "p_{pid}", 11, "scn_{scn_base}_interior"),',
            f'    (party_set_slot, "p_{pid}", 12, "scn_{scn_base}_prison"),',
        ])
    castle_slot_lines.append(f"    {MARKER_END}")
    txt, n2 = re.subn(
        r'(^\s*\(party_set_slot, "p_castle_placeholder_16", 12, "[^"]+"\),\n)',
        r'\1' + "\n".join(castle_slot_lines) + "\n",
        txt, count=1, flags=re.M
    )
    assert n2 == 1

    # 3. Village slots
    village_slot_lines = [f"    {MARKER_START}"]
    for pid, _en, _cn, _icon, _lon, _lat, vscn, velder in NEW_VILLAGES:
        village_slot_lines.extend([
            f'    (party_set_slot, "p_{pid}", 10, "scn_village_{vscn}"),',
            f'    (party_set_slot, "p_{pid}", 25, "trp_village_{velder}_elder"),',
        ])
    village_slot_lines.append(f"    {MARKER_END}")
    txt, n3 = re.subn(
        r'(^\s*\(party_set_slot, "p_village_placeholder_30", 25, "[^"]+"\),\n)',
        r'\1' + "\n".join(village_slot_lines) + "\n",
        txt, count=1, flags=re.M
    )
    assert n3 == 1

    # 4. Ownership, garrisons & trade routes
    own_lines = [f"    {MARKER_START}"]
    for pid, en, _cn, _icon, _lon, _lat, _scn, _mnum, lord, rein, *_ in NEW_TOWNS:
        own_lines.append(f'    (call_script, "script_give_center_to_lord", "p_{pid}", "{lord}", 0),')
        own_lines.append(f'    (party_set_slot, "p_{pid}", 50, 65),')
        if rein:
            own_lines.append(f'    (party_add_template, "p_{pid}", "{rein}_a"),')
            own_lines.append(f'    (party_add_template, "p_{pid}", "{rein}_b"),')
            own_lines.append(f'    (party_add_template, "p_{pid}", "{rein}_c"),')
    for pid, en, _cn, _icon, _lon, _lat, _scn, fac in NEW_CASTLES:
        own_lines.append(f'    (call_script, "script_give_center_to_faction_aux", "p_{pid}", "{fac}"),  # {en}')
    for a, b in NEW_TRADE_ROUTES:
        own_lines.append(f'    (call_script, "script_set_trade_route_between_centers", "{a}", "{b}"),')
    own_lines.append(f"    {MARKER_END}")

    txt, n4 = re.subn(
        r'(^\s*\(call_script, "script_set_trade_route_between_centers", "p_town_placeholder_14", "p_town_placeholder_07"\),\n)',
        r'\1' + "\n".join(own_lines) + "\n",
        txt, count=1, flags=re.M
    )
    assert n4 == 1

    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)
    print("Updated module_scripts.py (+56 town slots, +24 fort slots, +48 village slots, ownership & 9 trade routes).")


def regenerate_id_files():
    with open(os.path.join(MS_DIR, "module_parties.py"), "r", encoding="utf-8") as f:
        ptxt = f.read()
    m = re.search(r'^parties\s*=\s*\[', ptxt, re.M)
    party_ids = re.findall(r'^\s*\("([^"]+)"\s*,', ptxt[m.start():], re.M)
    with open(os.path.join(MS_DIR, "ID_parties.py"), "w", encoding="utf-8") as f:
        for i, pid in enumerate(party_ids):
            f.write(f"p_{pid} = {i}\n")
    print(f"Pre-regenerated ID_parties.py ({len(party_ids)} parties).")

    with open(os.path.join(MS_DIR, "module_troops.py"), "r", encoding="utf-8") as f:
        ttxt = f.read()
    m = re.search(r'^troops\s*=\s*\[', ttxt, re.M)
    troop_ids = re.findall(r'^\s*\["([^"]+)"\s*,', ttxt[m.start():], re.M)
    with open(os.path.join(MS_DIR, "ID_troops.py"), "w", encoding="utf-8") as f:
        for i, tid in enumerate(troop_ids):
            f.write(f"trp_{tid} = {i}\n")
    print(f"Pre-regenerated ID_troops.py ({len(troop_ids)} troops).")


def upsert_csv(csv_path, entries):
    existing, order = {}, []
    if os.path.exists(csv_path):
        with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.rstrip("\r\n")
                if "|" in line:
                    k, v = line.split("|", 1)
                    if k not in existing:
                        order.append(k)
                    existing[k] = v
    added = 0
    for k, v in entries:
        if k not in existing:
            order.append(k)
            added += 1
        existing[k] = v
    with open(csv_path, "w", encoding="utf-8") as f:
        for k in order:
            f.write(f"{k}|{existing[k]}\n")
    print(f"Updated {csv_path} ({len(entries)} upserted, {added} added).")


def update_cns_translations():
    party_entries = (
        [(f"p_{pid}", cn) for pid, _en, cn, *_ in NEW_TOWNS]
        + [(f"p_{pid}", cn) for pid, _en, cn, *_ in NEW_CASTLES]
        + [(f"p_{pid}", cn) for pid, _en, cn, *_ in NEW_VILLAGES]
    )
    upsert_csv(os.path.join(CNS_DIR, "parties.csv"), party_entries)

    kind_cn = {
        "armorer": "服装商",
        "weaponsmith": "枪械商",
        "tavernkeeper": "酒馆老板",
        "merchant": "杂货商",
        "horse_merchant": "马匹商人",
    }
    troop_entries = []
    for _pid, _en, cn, _icon, _lon, _lat, _scn, mnum, _lord, _rein, _mayor_en, mayor_cn in NEW_TOWNS:
        for kind, label in kind_cn.items():
            troop_entries.append((f"trp_town_{mnum}_{kind}", f"{cn}{label}"))
            troop_entries.append((f"trp_town_{mnum}_{kind}_pl", f"{cn}{label}"))
        troop_entries.append((f"trp_town_{mnum}_mayor", mayor_cn))
        troop_entries.append((f"trp_town_{mnum}_mayor_pl", mayor_cn))
    upsert_csv(os.path.join(CNS_DIR, "troops.csv"), troop_entries)


def main():
    patch_module_parties()
    patch_module_troops()
    patch_module_scripts()
    regenerate_id_files()
    update_cns_translations()
    print("SUCCESS! Batch 3 (+36 frontier settlements -> 96 frontier / 142 total active) applied cleanly.")


if __name__ == "__main__":
    main()
